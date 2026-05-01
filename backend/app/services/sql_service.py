"""SQL query service — executes pre-approved parameterized queries only.

Security model: The AI never writes raw SQL. Instead it calls named tool
functions that map to parameterized queries defined here. This prevents
SQL injection and limits data exposure to Level 1/2 data only.
"""
from typing import Any, Optional
from sqlalchemy import text
from app.core.database import AsyncSessionLocal
from loguru import logger


# ── approved query registry ────────────────────────────────────────────────

APPROVED_QUERIES: dict[str, str] = {
    # Top N movies by views in a given year
    "top_movies_by_views": """
        SELECT m.title, m.genre, m.release_year,
               COUNT(wa.activity_id) AS total_views,
               ROUND(AVG(CASE WHEN wa.completed = 'True' THEN 1.0 ELSE 0.0 END) * 100, 1) AS completion_pct,
               ROUND(AVG(r.rating), 2) AS avg_rating
        FROM movies m
        LEFT JOIN watch_activity wa ON m.movie_id = wa.movie_id
        LEFT JOIN reviews r ON m.movie_id = r.movie_id
        WHERE (:year IS NULL OR m.release_year = :year)
        GROUP BY m.movie_id, m.title, m.genre, m.release_year
        ORDER BY total_views DESC
        LIMIT :limit
    """,

    # Genre performance summary
    "genre_performance": """
        SELECT m.genre,
               COUNT(DISTINCT m.movie_id) AS title_count,
               COUNT(wa.activity_id) AS total_views,
               ROUND(AVG(CASE WHEN wa.completed = 'True' THEN 1.0 ELSE 0.0 END) * 100, 1) AS avg_completion_pct,
               ROUND(AVG(r.rating), 2) AS avg_rating,
               SUM(ms.spend_usd) AS total_marketing_spend
        FROM movies m
        LEFT JOIN watch_activity wa ON m.movie_id = wa.movie_id
        LEFT JOIN reviews r ON m.movie_id = r.movie_id
        LEFT JOIN marketing_spend ms ON m.movie_id = ms.movie_id
        GROUP BY m.genre
        ORDER BY total_views DESC
    """,

    # Movie detail with stats
    "movie_detail": """
        SELECT m.title, m.genre, m.release_year, m.budget_usd, m.runtime_min, m.director, m.rating_mpaa,
               COUNT(DISTINCT wa.activity_id) AS total_views,
               ROUND(AVG(CASE WHEN wa.completed = 'True' THEN 1.0 ELSE 0.0 END) * 100, 1) AS completion_pct,
               ROUND(AVG(r.rating), 2) AS avg_rating,
               COUNT(DISTINCT r.review_id) AS review_count,
               SUM(ms.spend_usd) AS total_marketing_spend
        FROM movies m
        LEFT JOIN watch_activity wa ON m.movie_id = wa.movie_id
        LEFT JOIN reviews r ON m.movie_id = r.movie_id
        LEFT JOIN marketing_spend ms ON m.movie_id = ms.movie_id
        WHERE LOWER(m.title) = LOWER(:title)
        GROUP BY m.movie_id
    """,

    # Regional engagement by city
    "city_engagement": """
        SELECT rp.city,
               SUM(rp.views) AS total_views,
               ROUND(AVG(rp.avg_watch_pct), 1) AS avg_watch_pct,
               SUM(rp.revenue_usd) AS total_revenue,
               COUNT(DISTINCT rp.movie_id) AS titles_watched
        FROM regional_performance rp
        WHERE (:month IS NULL OR rp.month = :month)
          AND (:year IS NULL OR rp.year = :year)
        GROUP BY rp.city
        ORDER BY total_views DESC
    """,

    # Marketing spend by channel
    "marketing_by_channel": """
        SELECT ms.channel,
               SUM(ms.spend_usd) AS total_spend,
               SUM(ms.impressions) AS total_impressions,
               SUM(ms.clicks) AS total_clicks,
               ROUND(CAST(SUM(ms.clicks) AS REAL) / NULLIF(SUM(ms.impressions), 0) * 100, 2) AS ctr_pct
        FROM marketing_spend ms
        WHERE (:year IS NULL OR ms.year = :year)
        GROUP BY ms.channel
        ORDER BY total_spend DESC
    """,

    # Trending analysis: views in recent period vs earlier
    "trending_analysis": """
        SELECT m.title,
               SUM(CASE WHEN wa.watch_date >= :recent_start THEN 1 ELSE 0 END) AS recent_views,
               SUM(CASE WHEN wa.watch_date < :recent_start THEN 1 ELSE 0 END) AS older_views,
               ROUND(
                   (SUM(CASE WHEN wa.watch_date >= :recent_start THEN 1.0 ELSE 0.0 END) /
                    NULLIF(SUM(CASE WHEN wa.watch_date < :recent_start THEN 1.0 ELSE 0.0 END), 0) - 1) * 100,
               1) AS growth_pct
        FROM movies m
        JOIN watch_activity wa ON m.movie_id = wa.movie_id
        WHERE (:title IS NULL OR LOWER(m.title) = LOWER(:title))
        GROUP BY m.movie_id, m.title
        ORDER BY recent_views DESC
        LIMIT :limit
    """,

    # Audience demographics for a movie
    "movie_demographics": """
        SELECT v.age_group, v.gender, v.subscription_tier,
               COUNT(wa.activity_id) AS view_count,
               ROUND(AVG(wa.watch_duration_min), 1) AS avg_watch_min
        FROM watch_activity wa
        JOIN viewers v ON wa.viewer_id = v.viewer_id
        JOIN movies m ON wa.movie_id = m.movie_id
        WHERE LOWER(m.title) = LOWER(:title)
        GROUP BY v.age_group, v.gender, v.subscription_tier
        ORDER BY view_count DESC
        LIMIT 20
    """,

    # Sentiment breakdown
    "sentiment_by_genre": """
        SELECT m.genre,
               SUM(CASE WHEN r.sentiment = 'Positive' THEN 1 ELSE 0 END) AS positive,
               SUM(CASE WHEN r.sentiment = 'Neutral' THEN 1 ELSE 0 END) AS neutral,
               SUM(CASE WHEN r.sentiment = 'Negative' THEN 1 ELSE 0 END) AS negative,
               COUNT(*) AS total_reviews
        FROM reviews r
        JOIN movies m ON r.movie_id = m.movie_id
        GROUP BY m.genre
        ORDER BY total_reviews DESC
    """,

    # Compare two movies
    "compare_movies": """
        SELECT m.title, m.genre, m.release_year,
               COUNT(DISTINCT wa.activity_id) AS total_views,
               ROUND(AVG(CASE WHEN wa.completed = 'True' THEN 1.0 ELSE 0.0 END) * 100, 1) AS completion_pct,
               ROUND(AVG(r.rating), 2) AS avg_rating,
               SUM(ms.spend_usd) AS marketing_spend
        FROM movies m
        LEFT JOIN watch_activity wa ON m.movie_id = wa.movie_id
        LEFT JOIN reviews r ON m.movie_id = r.movie_id
        LEFT JOIN marketing_spend ms ON m.movie_id = ms.movie_id
        WHERE LOWER(m.title) IN (LOWER(:title1), LOWER(:title2))
        GROUP BY m.movie_id, m.title, m.genre, m.release_year
    """,
}


async def run_query(query_name: str, params: Optional[dict] = None) -> list[dict[str, Any]]:
    """Execute an approved query and return results as list of dicts."""
    if query_name not in APPROVED_QUERIES:
        raise ValueError(f"Unknown query: '{query_name}'. Only approved queries may be executed.")

    sql = APPROVED_QUERIES[query_name]
    params = params or {}

    logger.debug(f"Running query '{query_name}' with params {params}")

    async with AsyncSessionLocal() as session:
        result = await session.execute(text(sql), params)
        rows = result.mappings().all()
        return [dict(row) for row in rows]
