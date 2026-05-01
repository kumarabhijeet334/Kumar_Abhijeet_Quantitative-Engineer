"""Chat API — main AI query endpoint."""
from typing import Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException
from loguru import logger

from app.core.security import get_current_user
from app.services.ai_service import run_agent

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(..., min_length=1)
    # Optional context filters (passed as system hints, not SQL injection vectors)
    year_filter: Optional[int] = None
    genre_filter: Optional[str] = None


class ToolTraceItem(BaseModel):
    tool: str
    input: dict
    output_preview: str
    status: str
    error: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    tool_trace: list[dict]
    stop_reason: str


@router.post("/query", response_model=ChatResponse)
async def chat_query(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Main AI chat endpoint. Accepts a conversation history and returns
    an AI-generated answer with tool trace.
    """
    logger.info(f"Chat query from {current_user['username']}: {request.messages[-1].content[:80]}")

    # Convert to anthropic message format
    messages = [{"role": m.role, "content": m.content} for m in request.messages]

    try:
        result = await run_agent(messages)
        return ChatResponse(**result)
    except Exception as e:
        logger.error(f"Chat query failed: {e}")
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")
