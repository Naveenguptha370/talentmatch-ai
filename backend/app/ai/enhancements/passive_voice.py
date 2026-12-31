"""Detect passive/weak phrasing cues in resume bullets."""
import re
from typing import List

PASSIVE_CUES = [r"\bresponsible for\b", r"\btasked with\b", r"\bwas involved in\b", r"\bworked on\b", r"\bhelped to\b"]


def find_passive_bullets(bullets: List[str]) -> List[str]:
    hits: List[str] = []
    for b in bullets:
        low = b.lower()
        if any(re.search(p, low) for p in PASSIVE_CUES):
            hits.append(b)
    return hits
