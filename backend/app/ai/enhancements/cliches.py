"""Flag generic resume buzzwords lacking supporting evidence."""
from typing import List

CLICHES = ["hardworking", "team player", "go-getter", "synergy", "think outside the box", "detail-oriented self-starter", "ninja", "rockstar"]


def detect_cliches(text: str) -> List[str]:
    low = text.lower()
    return [c for c in CLICHES if c in low]
