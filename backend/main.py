"""CineWise AI Analytics Assistant — FastAPI application entry point."""
import os
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

# Ensure app package is importable
sys.path.insert(0, os.path.dirname(__file__))

from app.core.config import get_settings
from app.core.database import init_db
from app.services.pdf_service import load_pdfs
from app.api import auth, chat, analytics

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    os.makedirs("logs", exist_ok=True)
    logger.info("Starting CineWise AI Analytics Backend...")

    # Initialize database and ingest CSVs
    await init_db()

    # Pre-load PDF documents into memory
    chunk_count = load_pdfs()
    logger.info(f"PDF store: {chunk_count} chunks loaded")

    logger.info("Backend ready.")
    yield
    logger.info("Backend shutting down.")


app = FastAPI(
    title="CineWise AI Analytics Assistant",
    description=(
        "Secure AI-powered internal analytics assistant for CineWise Entertainment. "
        "Combines SQL database, PDF documents, and CSV data to answer business questions."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "CineWise Analytics Backend"}


@app.get("/api/demo-credentials")
async def demo_credentials():
    """Return demo login credentials for evaluation purposes."""
    return {
        "note": "Demo credentials — remove in production",
        "users": [
            {"username": "analyst", "password": "demo1234", "role": "analyst"},
            {"username": "admin", "password": "admin1234", "role": "admin"},
        ],
    }
