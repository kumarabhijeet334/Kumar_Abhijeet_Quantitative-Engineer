"""AI orchestration service.

Defines the tool schema exposed to Claude and handles the agentic loop:
  1. Send user message + tools to Claude
  2. Claude calls tools → we execute them
  3. Results returned to Claude → final response
  4. Response streamed/returned to client with source citations
"""
import json
from typing import AsyncGenerator, Any
from datetime import datetime

import anthropic
from loguru import logger

from app.core.config import get_settings
from app.services import sql_service, pdf_service

settings = get_settings()

# ── tool definitions ────────────────────────────────────────────────────────

TOOLS: list[dict] = [
    {
        "name": "query_structured_data",
        "description": (
            "Query the CineWise SQL database for structured analytics data. "
            "Use this for questions about movie performance, viewer counts, ratings, "
            "marketing spend, and regional metrics. Returns aggregated data only — "
            "no individual viewer PII is exposed."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query_name": {
                    "type": "string",
                    "enum": list(sql_service.APPROVED_QUERIES.keys()),
                    "description": "Name of the approved query to execute.",
                },
                "params": {
                    "type": "object",
                    "description": (
                        "Query parameters. Common keys: year (int), month (int), "
                        "title (str), title1/title2 (str for comparison), "
                        "limit (int, default 10), recent_start (date str YYYY-MM-DD)."
                    ),
                },
            },
            "required": ["query_name"],
        },
    },
    {
        "name": "search_documents",
        "description": (
            "Search internal PDF documents (quarterly reports, campaign summaries, "
            "audience behavior reports, content roadmaps, policy guidelines) for "
            "qualitative insights and strategic context."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language search query.",
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of document excerpts to return (1-8, default 4).",
                    "default": 4,
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "list_available_documents",
        "description": "List all available internal PDF documents and their chunk counts.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_analytics_summary",
        "description": (
            "Get a high-level analytics dashboard summary: top genres, top cities, "
            "overall platform stats. Useful for overview questions."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "year": {
                    "type": "integer",
                    "description": "Filter by year (e.g. 2025). Omit for all years.",
                },
            },
        },
    },
]


# ── tool execution ───────────────────────────────────────────────────────────

async def execute_tool(name: str, inputs: dict) -> Any:
    """Dispatch tool calls to the appropriate service."""
    logger.info(f"Tool call: {name}({inputs})")

    if name == "query_structured_data":
        query_name = inputs.get("query_name")
        params = inputs.get("params", {})
        # Sanitize params — ensure only scalar values
        safe_params = {
            k: v for k, v in params.items()
            if isinstance(v, (str, int, float, type(None)))
        }
        result = await sql_service.run_query(query_name, safe_params)
        return {"source": "SQL Database", "query": query_name, "rows": result, "row_count": len(result)}

    elif name == "search_documents":
        results = pdf_service.search_documents(
            query=inputs["query"],
            top_k=min(int(inputs.get("top_k", 4)), 8),
        )
        return {"source": "PDF Documents", "results": results}

    elif name == "list_available_documents":
        docs = pdf_service.list_documents()
        return {"source": "PDF Document Index", "documents": docs}

    elif name == "get_analytics_summary":
        year = inputs.get("year")
        params = {"year": year, "limit": 5}
        top_movies = await sql_service.run_query("top_movies_by_views", params)
        genres = await sql_service.run_query("genre_performance", {})
        cities = await sql_service.run_query("city_engagement", {"month": None, "year": year})
        return {
            "source": "SQL Database (Summary)",
            "top_movies": top_movies[:5],
            "genre_performance": genres,
            "top_cities": cities[:5],
        }

    else:
        raise ValueError(f"Unknown tool: {name}")


# ── system prompt ────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are CineInsight, an internal AI analytics assistant for CineWise Entertainment.

You have access to:
1. **SQL Database** — structured data: movies, viewers, watch activity, reviews, marketing spend, regional performance
2. **PDF Documents** — internal reports: quarterly executive report, campaign summaries, audience behavior analysis, content roadmap, policy guidelines

Your role is to help leadership answer business questions using data and insights from these sources.

IMPORTANT RULES:
- Always use the available tools to retrieve data before answering. Do not rely on assumptions.
- Never expose individual viewer PII. All data is aggregated.
- Cite your sources: indicate whether insights come from SQL data, PDF documents, or both.
- Be concise but complete. Lead with the key finding, then support with data.
- When presenting numbers, format them clearly (commas, percentages, currency).
- If a question requires both quantitative data and qualitative context, use both tools.

Current date context: """ + datetime.now().strftime("%B %Y") + """

Always structure responses with:
1. A direct answer to the question
2. Supporting data points
3. Source citations (e.g., "📊 SQL Database", "📄 Quarterly Executive Report")
"""


# ── agentic loop ─────────────────────────────────────────────────────────────

async def run_agent(
    messages: list[dict],
    max_tool_rounds: int = 5,
) -> dict:
    """
    Run the agentic loop:
    - Send messages to Claude with tools
    - Execute tool calls
    - Return final response with tool trace
    """
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    tool_trace: list[dict] = []
    current_messages = list(messages)

    for round_num in range(max_tool_rounds):
        logger.info(f"Agent round {round_num + 1}, messages: {len(current_messages)}")

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=current_messages,
        )

        # Collect text and tool_use blocks
        text_parts: list[str] = []
        tool_calls: list[dict] = []

        for block in response.content:
            if block.type == "text":
                text_parts.append(block.text)
            elif block.type == "tool_use":
                tool_calls.append({"id": block.id, "name": block.name, "input": block.input})

        # If no tool calls, we're done
        if not tool_calls:
            return {
                "answer": "\n".join(text_parts),
                "tool_trace": tool_trace,
                "stop_reason": response.stop_reason,
            }

        # Execute tool calls
        tool_results: list[dict] = []
        for tc in tool_calls:
            try:
                result = await execute_tool(tc["name"], tc["input"])
                tool_trace.append({
                    "tool": tc["name"],
                    "input": tc["input"],
                    "output_preview": str(result)[:200] + "…" if len(str(result)) > 200 else str(result),
                    "status": "success",
                })
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tc["id"],
                    "content": json.dumps(result, default=str),
                })
            except Exception as e:
                logger.error(f"Tool {tc['name']} failed: {e}")
                tool_trace.append({"tool": tc["name"], "input": tc["input"], "status": "error", "error": str(e)})
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tc["id"],
                    "content": json.dumps({"error": str(e)}),
                    "is_error": True,
                })

        # Append assistant turn + tool results to messages
        current_messages.append({"role": "assistant", "content": response.content})
        current_messages.append({"role": "user", "content": tool_results})

    # Max rounds exceeded — return what we have
    logger.warning("Max tool rounds reached")
    return {
        "answer": "I reached the maximum number of tool calls. Please try a more specific question.",
        "tool_trace": tool_trace,
        "stop_reason": "max_rounds",
    }
