import argparse
from dataclasses import dataclass, field
import json
from pathlib import Path
from src.ingest.sample_loader import load_sample_posts
from src.models.baseline import score_post
from src.preprocess.cleaner import clean_social_text
from src.schema import ScoredPost
from src.storage.sqlite_store import SQLiteSentimentStore


@dataclass
class PipelineSummary:
    scored_posts: list[ScoredPost] = field(default_factory=list)
    ingested_count: int = 0
    upserted_count: int = 0


def run_pipeline(
    *,
    sample_path: Path | None = None,
    db_path: Path | None = None,
    model_name: str = "baseline",
) -> PipelineSummary:
    posts = load_sample_posts(sample_path) if sample_path else load_sample_posts()
    scored = [score_post(p, clean_social_text(p.text)) for p in posts]
    upserted = 0
    if db_path is not None:
        upserted = SQLiteSentimentStore(db_path).upsert_scored_posts(scored, model_name=model_name)
    return PipelineSummary(scored_posts=scored, ingested_count=len(posts), upserted_count=upserted)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run social sentiment pipeline")
    parser.add_argument("--input", type=Path, default=None)
    parser.add_argument("--db-path", type=Path, default=None)
    parser.add_argument("--model", type=str, default="baseline")
    args = parser.parse_args()
    summary = run_pipeline(sample_path=args.input, db_path=args.db_path, model_name=args.model)
    print(json.dumps({"ingested_count": summary.ingested_count, "upserted_count": summary.upserted_count}))


if __name__ == "__main__":
    main()
