from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

SentimentLabel = Literal["positive", "neutral", "negative"]


class SocialPost(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    post_id: str = Field(..., min_length=1)
    platform: str = Field(..., min_length=1)
    author_handle: str = Field(..., min_length=1)
    created_at: datetime
    text: str = Field(..., min_length=1)


class ScoredPost(BaseModel):
    post_id: str
    platform: str
    created_at: datetime
    clean_text: str
    compound_score: float = Field(..., ge=-1.0, le=1.0)
    sentiment: SentimentLabel
