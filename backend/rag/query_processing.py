import re

CONTROL_CHARS = re.compile(
    r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]"
)
MULTI_SPACE = re.compile(r"\s+")

def preprocess_query(query: str) -> str:
    query = query.lower().strip()
    query = CONTROL_CHARS.sub("", query)
    query = MULTI_SPACE.sub(" ", query)
    return query