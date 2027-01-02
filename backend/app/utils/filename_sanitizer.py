"""Sanitize uploaded filenames against path traversal and control chars."""
import re
from pathlib import Path


def sanitize_filename(raw: str, fallback: str = "resume.pdf") -> str:
    base = Path(raw or "").name
    cleaned = re.sub(r"[^A-Za-z0-9._ -]", "", base).strip(". ")
    return cleaned[:180] if cleaned else fallback
