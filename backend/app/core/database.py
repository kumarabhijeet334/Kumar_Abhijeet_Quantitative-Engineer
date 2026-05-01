"""SQLAlchemy async database setup and CSV ingestion."""
import os
import csv
from pathlib import Path

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text
from loguru import logger

from app.core.config import get_settings

settings = get_settings()

engine = create_async_engine(settings.database_url, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

CREATE_TABLES = """
CREATE TABLE IF NOT EXISTS movies (
    movie_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    genre TEXT,
    release_year INTEGER,
    budget_usd INTEGER,
    runtime_min INTEGER,
    director TEXT,
    rating_mpaa TEXT
);

CREATE TABLE IF NOT EXISTS viewers (
    viewer_id INTEGER PRIMARY KEY,
    age_group TEXT,
    gender TEXT,
    city TEXT,
    subscription_tier TEXT,
    signup_date TEXT
);

CREATE TABLE IF NOT EXISTS watch_activity (
    activity_id INTEGER PRIMARY KEY,
    viewer_id INTEGER,
    movie_id INTEGER,
    watch_date TEXT,
    watch_duration_min INTEGER,
    completed TEXT,
    device TEXT
);

CREATE TABLE IF NOT EXISTS reviews (
    review_id INTEGER PRIMARY KEY,
    viewer_id INTEGER,
    movie_id INTEGER,
    rating REAL,
    review_date TEXT,
    sentiment TEXT
);

CREATE TABLE IF NOT EXISTS marketing_spend (
    spend_id INTEGER PRIMARY KEY,
    movie_id INTEGER,
    channel TEXT,
    month INTEGER,
    year INTEGER,
    spend_usd INTEGER,
    impressions INTEGER,
    clicks INTEGER
);

CREATE TABLE IF NOT EXISTS regional_performance (
    perf_id INTEGER PRIMARY KEY,
    movie_id INTEGER,
    city TEXT,
    month INTEGER,
    year INTEGER,
    views INTEGER,
    avg_watch_pct REAL,
    revenue_usd INTEGER
);
"""


async def init_db():
    """Create tables and ingest CSVs if tables are empty."""
    os.makedirs(Path(settings.database_url.split("///")[1]).parent, exist_ok=True)
    async with engine.begin() as conn:
        for stmt in CREATE_TABLES.strip().split(";"):
            stmt = stmt.strip()
            if stmt:
                await conn.execute(text(stmt))
    await _ingest_csvs()
    logger.info("Database initialized.")


async def _ingest_csvs():
    csv_dir = Path(settings.csv_data_dir)
    table_map = {
        "movies.csv": "movies",
        "viewers.csv": "viewers",
        "watch_activity.csv": "watch_activity",
        "reviews.csv": "reviews",
        "marketing_spend.csv": "marketing_spend",
        "regional_performance.csv": "regional_performance",
    }
    async with AsyncSessionLocal() as session:
        for filename, table in table_map.items():
            filepath = csv_dir / filename
            if not filepath.exists():
                logger.warning(f"CSV not found: {filepath}")
                continue
            result = await session.execute(text(f"SELECT COUNT(*) FROM {table}"))
            count = result.scalar()
            if count and count > 0:
                logger.info(f"Table {table} already has {count} rows, skipping ingest.")
                continue
            with open(filepath, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            if not rows:
                continue
            cols = list(rows[0].keys())
            placeholders = ", ".join(f":{c}" for c in cols)
            col_names = ", ".join(cols)
            stmt = text(f"INSERT OR IGNORE INTO {table} ({col_names}) VALUES ({placeholders})")
            await session.execute(stmt, rows)
            await session.commit()
            logger.info(f"Ingested {len(rows)} rows into {table}.")


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
