from datetime import datetime
import os
from pathlib import Path
from fastapi import FastAPI, Query
from pydantic import BaseModel
from src.schema import SentimentLabel
from src.storage.sqlite_store import DEFAULT_DB_PATH, SQLiteSentimentStore


class PostRecordResponse(BaseModel):
    post_id: str
    model_name: str
    platform: str
    created_at: datetime
    clean_text: str
    compound_score: float
    sentiment: SentimentLabel


class BreakdownItemResponse(BaseModel):
    platform: str
    sentiment: str
    count: int
    avg_compound_score: float


class SummaryResponse(BaseModel):
    total_posts: int
    avg_compound_score: float
    counts: dict[str, int]
    breakdown: list[BreakdownItemResponse]


def _resolve_db_path(db_path: Path | None = None) -> Path:
    if db_path is not None:
        return Path(db_path)
    env_val = os.getenv("SENTIMENT_DB_PATH")
    return Path(env_val) if env_val else DEFAULT_DB_PATH


def create_app(db_path: Path | None = None) -> FastAPI:
    resolved_path = _resolve_db_path(db_path)
    app = FastAPI(title="Social Sentiment Pulse API", version="0.1.0")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "db_path": str(resolved_path)}

    @app.get("/posts", response_model=list[PostRecordResponse])
    def list_posts(
        platform: str | None = Query(default=None),
        sentiment: SentimentLabel | None = Query(default=None),
        model_name: str | None = Query(default=None),
        limit: int = Query(default=50, ge=1, le=500),
        offset: int = Query(default=0, ge=0),
    ) -> list[PostRecordResponse]:
        store = SQLiteSentimentStore(resolved_path)
        rows = store.list_posts(
            platform=platform,
            sentiment=sentiment,
            model_name=model_name,
            limit=limit,
            offset=offset,
        )
        return [PostRecordResponse(**row) for row in rows]

    @app.get("/summary", response_model=SummaryResponse)
    def summary(
        platform: str | None = Query(default=None),
        model_name: str | None = Query(default=None),
    ) -> SummaryResponse:
        store = SQLiteSentimentStore(resolved_path)
        return SummaryResponse(**store.get_summary(platform=platform, model_name=model_name))

    return app


app = create_app()
