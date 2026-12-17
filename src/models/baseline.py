from src.schema import ScoredPost, SentimentLabel, SocialPost

POSITIVE_WORDS = {
    "awesome", "great", "good", "love", "fast", "clean", "best", "happy", "win", "smooth",
}
NEGATIVE_WORDS = {
    "bad", "terrible", "broke", "broken", "crash", "crashed", "slow", "buggy", "hate", "lag",
}


def score_compound(text: str) -> float:
    tokens = [tok.strip(".,!?;:").lower() for tok in text.split()]
    if not tokens:
        return 0.0
    pos = sum(1 for t in tokens if t in POSITIVE_WORDS)
    neg = sum(1 for t in tokens if t in NEGATIVE_WORDS)
    return max(-1.0, min(1.0, round(((pos - neg) / len(tokens)) * 3.0, 4)))


def classify_compound(compound_score: float) -> SentimentLabel:
    if compound_score >= 0.05:
        return "positive"
    if compound_score <= -0.05:
        return "negative"
    return "neutral"


def score_post(post: SocialPost, clean_text: str) -> ScoredPost:
    compound = score_compound(clean_text)
    return ScoredPost(
        post_id=post.post_id,
        platform=post.platform,
        created_at=post.created_at,
        clean_text=clean_text,
        compound_score=compound,
        sentiment=classify_compound(compound),
    )
