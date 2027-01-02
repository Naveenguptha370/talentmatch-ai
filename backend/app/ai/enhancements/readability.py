"""Simple sentence-length readability heuristic for resumes."""
import re
from typing import Dict


def estimate_readability(text: str) -> Dict[str, object]:
    sentences = [s for s in re.split(r"[.!?\n]+", text) if s.strip()]
    words = text.split()
    avg_words = round(len(words) / max(1, len(sentences)), 1)
    label = "concise" if avg_words <= 18 else "moderate" if avg_words <= 26 else "dense"
    return {"sentences": len(sentences), "words": len(words), "avg_words_per_line": avg_words, "style": label}
