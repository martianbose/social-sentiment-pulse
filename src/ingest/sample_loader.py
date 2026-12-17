from pathlib import Path
import json
from src.schema import SocialPost

DEFAULT_SAMPLE_PATH = Path(__file__).resolve().parents[2] / "data" / "raw" / "sample_posts.jsonl"


def load_sample_posts(path: Path = DEFAULT_SAMPLE_PATH) -> list[SocialPost]:
    posts: list[SocialPost] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            raw = line.strip()
            if not raw:
                continue
            posts.append(SocialPost.model_validate(json.loads(raw)))
    return posts
