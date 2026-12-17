from datetime import datetime
from pathlib import Path
import sqlite3
from typing import Any
from src.schema import ScoredPost, SentimentLabel

DEFAULT_DB_PATH = Path("data/processed/sentiment.db")


class SQLiteSentimentStore:
    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS scored_posts (
                    post_id TEXT NOT NULL,
                    model_name TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    clean_text TEXT NOT NULL,
                    compound_score REAL NOT NULL,
                    sentiment TEXT NOT NULL,
                    PRIMARY KEY (post_id, model_name)
                )
                """
            )
            conn.commit()

    def upsert_scored_posts(self, posts: list[ScoredPost], *, model_name: str) -> int:
        if not posts:
            return 0
        rows = [
            (
                p.post_id,
                model_name,
                p.platform,
                p.created_at.isoformat(),
                p.clean_text,
                p.compound_score,
                p.sentiment,
            )
            for p in posts
        ]
        with self._connect() as conn:
            conn.executemany(
                """
                INSERT INTO scored_posts (
                    post_id, model_name, platform, created_at, clean_text, compound_score, sentiment
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(post_id, model_name) DO UPDATE SET
                    platform = excluded.platform,
                    created_at = excluded.created_at,
                    clean_text = excluded.clean_text,
                    compound_score = excluded.compound_score,
                    sentiment = excluded.sentiment
                """,
                rows,
            )
            conn.commit()
        return len(rows)

    def list_posts(
        self,
        *,
        platform: str | None = None,
        sentiment: SentimentLabel | None = None,
        model_name: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if platform:
            clauses.append("platform = ?")
            params.append(platform)
        if sentiment:
            clauses.append("sentiment = ?")
            params.append(sentiment)
        if model_name:
            clauses.append("model_name = ?")
            params.append(model_name)
        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT post_id, model_name, platform, created_at, clean_text, compound_score, sentiment
            FROM scored_posts
            {where_sql}
            ORDER BY created_at DESC, post_id ASC
            LIMIT ? OFFSET ?
        """
        params.extend([limit, offset])
        with self._connect() as conn:
            cur = conn.execute(sql, params)
            return [
                {
                    "post_id": row["post_id"],
                    "model_name": row["model_name"],
                    "platform": row["platform"],
                    "created_at": datetime.fromisoformat(row["created_at"]),
                    "clean_text": row["clean_text"],
                    "compound_score": float(row["compound_score"]),
                    "sentiment": row["sentiment"],
                }
                for row in cur.fetchall()
            ]

    def get_summary(
        self,
        *,
        platform: str | None = None,
        model_name: str | None = None,
    ) -> dict[str, Any]:
        clauses: list[str] = []
        params: list[Any] = []
        if platform:
            clauses.append("platform = ?")
            params.append(platform)
        if model_name:
            clauses.append("model_name = ?")
            params.append(model_name)
        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            totals = conn.execute(
                f"SELECT COUNT(*) AS total_posts, COALESCE(AVG(compound_score), 0.0) AS avg_score FROM scored_posts {where_sql}",
                params,
            ).fetchone()
            counts: dict[str, int] = {"positive": 0, "neutral": 0, "negative": 0}
            for row in conn.execute(
                f"SELECT sentiment, COUNT(*) AS cnt FROM scored_posts {where_sql} GROUP BY sentiment",
                params,
            ).fetchall():
                counts[str(row["sentiment"])] = int(row["cnt"])
            breakdown: list[dict[str, Any]] = []
            for row in conn.execute(
                f"""
                SELECT platform, sentiment, COUNT(*) AS cnt, AVG(compound_score) AS avg_score
                FROM scored_posts
                {where_sql}
                GROUP BY platform, sentiment
                ORDER BY platform ASC, sentiment ASC
                """,
                params,
            ).fetchall():
                breakdown.append(
                    {
                        "platform": str(row["platform"]),
                        "sentiment": str(row["sentiment"]),
                        "count": int(row["cnt"]),
                        "avg_compound_score": round(float(row["avg_score"]), 4),
                    }
                )
        return {
            "total_posts": int(totals["total_posts"]) if totals else 0,
            "avg_compound_score": round(float(totals["avg_score"]), 4) if totals else 0.0,
            "counts": counts,
            "breakdown": breakdown,
        }
