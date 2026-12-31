"""Normalize extracted contact strings for consistent display."""
import re
from typing import Optional


def normalize_url(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    cleaned = raw.strip().rstrip(".,;")
    if not cleaned.startswith(("http://", "https://")):
        cleaned = f"https://{cleaned}"
    return cleaned


def normalize_phone(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    digits = re.sub(r"[^\d+]", "", raw.strip())
    return digits if len(re.sub(r"\D", "", digits)) >= 7 else None
