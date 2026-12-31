"""Validate user-supplied external profile URLs safely."""
from urllib.parse import urlparse
from typing import Optional


def is_safe_http_url(raw: Optional[str]) -> bool:
    if not raw:
        return True
    parsed = urlparse(raw.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
