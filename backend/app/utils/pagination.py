"""Shared offset/limit clamping helper for REST list endpoints."""
from typing import Tuple


def clamp_pagination(page: int = 1, page_size: int = 20, max_size: int = 100) -> Tuple[int, int]:
    safe_size = max(1, min(page_size, max_size))
    safe_page = max(1, page)
    return (safe_page - 1) * safe_size, safe_size
