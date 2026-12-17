import re

URL_PATTERN = re.compile(r"https?://\S+|www\.\S+")
MENTION_PATTERN = re.compile(r"@[A-Za-z0-9_]+")
CAMEL_PATTERN = re.compile(r"([a-z])([A-Z])")
ELONGATION_PATTERN = re.compile(r"(.)\1{2,}")
WHITESPACE_PATTERN = re.compile(r"\s+")


def clean_social_text(text: str) -> str:
    cleaned = URL_PATTERN.sub(" ", text)
    cleaned = MENTION_PATTERN.sub("@user", cleaned)
    cleaned = re.sub(
        r"#([A-Za-z0-9_]+)",
        lambda m: CAMEL_PATTERN.sub(r"\1 \2", m.group(1)),
        cleaned,
    )
    cleaned = ELONGATION_PATTERN.sub(r"\1\1", cleaned)
    return WHITESPACE_PATTERN.sub(" ", cleaned).strip()
