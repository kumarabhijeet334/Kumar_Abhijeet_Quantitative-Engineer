# CineWise — Secure AI Analytics Assistant

> An AI-powered internal analytics platform for a fictional entertainment company. Answers business questions by combining structured SQL data, PDF internal documents, and CSV spreadsheets — with a clean chat UI and visual dashboard.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React + Vite)                  │
│  ┌──────────────┐  ┌─────────────────┐  ┌────────────────────┐ │
│  │  Login Page  │  │  Chat Assistant │  │ Analytics Dashboard│ │
│  │  JWT Auth    │  │  (AI + Sources) │  │  (Recharts)        │ │
│  └──────────────┘  └────────┬────────┘  └────────────────────┘ │
└───────────────────────────────┼─────────────────────────────────┘
                                │ REST API (Bearer JWT)
┌───────────────────────────────▼─────────────────────────────────┐
│                      BACKEND (FastAPI + Python)                  │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                   API Routers                                ││
│  │  /api/auth/token  /api/chat/query  /api/analytics/*         ││
│  └────────────────────────────┬────────────────────────────────┘│
│                                │                                 │
│  ┌─────────────────────────────▼────────────────────────────────┐│
│  │              AI Orchestration (ai_service.py)                ││
│  │                                                              ││
│  │  User Query → Claude Sonnet 4 → Tool Calls → Execute → Loop ││
│  │                                                              ││
│  │  Tools:                                                      ││
│  │   ├── query_structured_data    → sql_service.py              ││
│  │   ├── search_documents         → pdf_service.py              ││
│  │   ├── list_available_documents → pdf_service.py              ││
│  │   └── get_analytics_summary    → sql_service.py (multi)      ││
│  └────────────┬────────────────────────┬─────────────────────┐ ││
│               │                        │                      │ ││
│  ┌────────────▼────────┐  ┌────────────▼──────┐  ┌──────────▼┐││
│  │  SQL Service        │  │  PDF Service       │  │  CSV Data ││││
│  │  (SQLAlchemy async) │  │  (PyPDF + Keyword  │  │  (Ingested│││
│  │  Approved queries   │  │   Search)          │  │  to SQLite│││
│  │  only — no raw SQL  │  │  5 internal docs   │  │  on start)│││
│  └─────────────────────┘  └────────────────────┘  └───────────┘││
│                                                                  │
│  Data: SQLite (movies, viewers, watch_activity, reviews,         │
│         marketing_spend, regional_performance)                   │
└──────────────────────────────────────────────────────────────────┘
```

### Key Design Decisions

| Decision | Choice | Rationale |
|---|---|---|
| AI model | Claude Sonnet 4 | Best reasoning for multi-tool use |
| Database | SQLite + SQLAlchemy async | Zero-setup, async, easy migration path to Postgres |
| Auth | JWT (HS256) + OAuth2 password flow | Stateless, simple, production-extensible |
| PDF retrieval | Keyword chunking | No external vector DB dependency; sufficient for demo |
| SQL access model | Pre-approved named queries only | Prevents SQL injection and data boundary violations |
| Frontend | React + Vite + Tailwind + Recharts | Fast setup, great DX, production-grade |
| Containerization | Docker + Docker Compose | One-command deployment |

---

## Quick Start

### Option A — Docker (recommended)

```bash
git clone <your-repo-url> cinewise
cd cinewise

# Copy and fill in your API key
cp backend/.env.example backend/.env
# Edit backend/.env and set ANTHROPIC_API_KEY=sk-ant-...

# Launch everything
docker compose up --build
```

Open http://localhost:3000

### Option B — Local Development

**Backend**
```bash
cd backend

# Create virtualenv
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure env
cp .env.example .env
# Edit .env — set ANTHROPIC_API_KEY

# Generate demo data (only needed first time)
python generate_data.py
python generate_pdfs.py

# Start server
uvicorn main:app --reload --port 8000
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

---

## Demo Credentials

| Username | Password | Role |
|---|---|---|
| analyst | demo1234 | analyst |
| admin | admin1234 | admin |

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `ANTHROPIC_API_KEY` | **Required.** Your Anthropic API key | — |
| `SECRET_KEY` | JWT signing secret (min 32 chars) | dev key |
| `DATABASE_URL` | SQLAlchemy async DB URL | SQLite local |
| `CSV_DATA_DIR` | Path to CSV files | `./app/data/csv` |
| `PDF_DATA_DIR` | Path to PDF files | `./app/data/pdf` |
| `ALLOWED_ORIGINS` | Comma-separated CORS origins | localhost:3000 |
| `LOG_LEVEL` | Loguru log level | INFO |

---

## Project Structure

```
cinewise/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py          # JWT login endpoint
│   │   │   ├── chat.py          # AI chat endpoint
│   │   │   └── analytics.py     # Direct data endpoints
│   │   ├── core/
│   │   │   ├── config.py        # Settings (pydantic-settings)
│   │   │   ├── database.py      # SQLAlchemy + CSV ingestion
│   │   │   ├── logging.py       # Loguru setup
│   │   │   └── security.py      # JWT + password hashing
│   │   ├── services/
│   │   │   ├── ai_service.py    # Claude tool loop orchestration
│   │   │   ├── sql_service.py   # Parameterized query registry
│   │   │   └── pdf_service.py   # PDF loading + keyword search
│   │   └── data/
│   │       ├── csv/             # 6 generated CSV files
│   │       ├── pdf/             # 5 generated PDF reports
│   │       └── db/              # SQLite database (auto-created)
│   ├── main.py                  # FastAPI app entry point
│   ├── generate_data.py         # CSV data generator
│   ├── generate_pdfs.py         # PDF document generator
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── LoginPage.jsx    # Auth UI
│   │   │   ├── ChatPanel.jsx    # AI chat UI with tool trace
│   │   │   └── DashboardPanel.jsx # Charts + analytics
│   │   ├── hooks/
│   │   │   └── useAuth.jsx      # Auth context
│   │   ├── lib/
│   │   │   └── api.js           # Axios client
│   │   ├── App.jsx              # Root component + nav
│   │   ├── main.jsx
│   │   └── index.css
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
└── README.md
```

---

## API Reference

### Auth
```
POST /api/auth/token
  Body (form): username, password
  Returns: { access_token, token_type, username, role }
```

### Chat
```
POST /api/chat/query
  Auth: Bearer <token>
  Body: { messages: [{role, content}] }
  Returns: { answer, tool_trace, stop_reason }
```

### Analytics (all require Bearer token)
```
GET /api/analytics/top-movies?year=2025&limit=10
GET /api/analytics/genre-performance
GET /api/analytics/city-engagement?month=5&year=2025
GET /api/analytics/marketing-channels?year=2025
GET /api/analytics/trending?recent_start=2025-01-01
GET /api/analytics/sentiment
GET /api/analytics/movie/{title}
GET /api/analytics/documents
GET /api/analytics/documents/search?q=stellar+run
```

---

## Example Questions the System Answers

1. **Which titles performed best in 2025?**
   Uses `top_movies_by_views` query + quarterly report PDF

2. **Why is Stellar Run trending recently?**
   Uses `trending_analysis` + `movie_detail` queries + audience behavior PDF

3. **Compare Dark Orbit vs Last Kingdom.**
   Uses `compare_movies` query + document search

4. **Which city had the strongest engagement last month?**
   Uses `city_engagement` query

5. **What explains weak comedy performance?**
   Uses `genre_performance` + `sentiment_by_genre` queries + campaign PDF + executive report PDF

6. **What recommendations would you give for leadership?**
   Uses analytics summary + content roadmap PDF + executive report PDF

---

## Security Architecture

### Authentication
- JWT tokens signed with HS256, configurable expiry
- Passwords hashed with bcrypt
- OAuth2 password flow (extensible to OAuth2 with real IdP)

### Data Access Control
- **No raw SQL from AI:** Claude never writes SQL. It selects from a registry of pre-approved named queries
- **PII protection:** No individual viewer data returned. All SQL returns aggregated results (GROUP BY)
- **Input sanitization:** Tool inputs validated as scalar types only before query execution
- **Principle of least privilege:** AI tools expose only Level 1/2 data per internal policy

### Transport
- CORS restricted to configured origins
- All endpoints require valid JWT (except `/health` and `/demo-credentials`)
- Structured logging of all AI tool calls for audit trail

---

## Assumptions & Tradeoffs

| Area | Assumption / Tradeoff |
|---|---|
| **Database** | SQLite used for simplicity. Production should use PostgreSQL with connection pooling |
| **PDF retrieval** | Keyword-based chunking instead of vector embeddings. Simpler setup, lower recall on semantic queries. Upgrade path: ChromaDB or Qdrant |
| **Auth users** | Hardcoded demo users. Production: integrate with LDAP / SSO / user database |
| **Data generation** | Random synthetic data with intentional patterns (Stellar Run trending, Comedy underperforming) |
| **PDF documents** | Generated programmatically to match the business scenario described in the task |
| **AI model** | Claude Sonnet 4 for best multi-tool reasoning. Can be swapped for other Anthropic models |
| **Conversation history** | Full history sent each turn (stateless backend). Long conversations will hit context limits — production should implement summarization |
| **Security** | Demo `/demo-credentials` endpoint should be removed in production |

---

## Development Notes

- **Logging:** All requests, tool calls, and errors logged via Loguru to `logs/` directory
- **Error handling:** All service calls wrapped in try/catch with graceful error messages
- **Validation:** Pydantic models validate all request/response schemas
- **Code style:** Type hints throughout, docstrings on all public functions
