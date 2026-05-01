"""Analytics API — direct data access endpoints for charts and dashboards."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from loguru import logger

from app.core.security import get_current_user
from app.services import sql_service, pdf_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/top-movies")
async def top_movies(
    year: Optional[int] = Query(None, description="Filter by release year"),
    limit: int = Query(10, ge=1, le=50),
    current_user: dict = Depends(get_current_user),
):
    data = await sql_service.run_query("top_movies_by_views", {"year": year, "limit": limit})
    return {"data": data, "source": "SQL Database"}


@router.get("/genre-performance")
async def genre_performance(current_user: dict = Depends(get_current_user)):
    data = await sql_service.run_query("genre_performance", {})
    return {"data": data, "source": "SQL Database"}


@router.get("/city-engagement")
async def city_engagement(
    month: Optional[int] = Query(None, ge=1, le=12),
    year: Optional[int] = Query(None),
    current_user: dict = Depends(get_current_user),
):
    data = await sql_service.run_query("city_engagement", {"month": month, "year": year})
    return {"data": data, "source": "SQL Database"}


@router.get("/marketing-channels")
async def marketing_channels(
    year: Optional[int] = Query(None),
    current_user: dict = Depends(get_current_user),
):
    data = await sql_service.run_query("marketing_by_channel", {"year": year})
    return {"data": data, "source": "SQL Database"}


@router.get("/trending")
async def trending(
    recent_start: str = Query("2025-01-01", description="Start date for 'recent' period (YYYY-MM-DD)"),
    title: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=20),
    current_user: dict = Depends(get_current_user),
):
    data = await sql_service.run_query("trending_analysis", {
        "recent_start": recent_start,
        "title": title,
        "limit": limit,
    })
    return {"data": data, "source": "SQL Database"}


@router.get("/sentiment")
async def sentiment(current_user: dict = Depends(get_current_user)):
    data = await sql_service.run_query("sentiment_by_genre", {})
    return {"data": data, "source": "SQL Database"}


@router.get("/movie/{title}")
async def movie_detail(title: str, current_user: dict = Depends(get_current_user)):
    data = await sql_service.run_query("movie_detail", {"title": title})
    return {"data": data, "source": "SQL Database"}


@router.get("/documents")
async def list_documents(current_user: dict = Depends(get_current_user)):
    docs = pdf_service.list_documents()
    return {"data": docs, "source": "PDF Document Store"}


@router.get("/documents/search")
async def search_documents(
    q: str = Query(..., min_length=2),
    top_k: int = Query(5, ge=1, le=10),
    current_user: dict = Depends(get_current_user),
):
    results = pdf_service.search_documents(q, top_k)
    return {"data": results, "source": "PDF Document Store"}
