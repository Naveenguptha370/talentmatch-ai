"""Recommend ideal page/word targets based on career stage."""
from typing import Dict


def recommend_length(years_experience: float) -> Dict[str, object]:
    if years_experience < 4:
        return {"pages": 1, "min_words": 250, "max_words": 600}
    if years_experience < 10:
        return {"pages": 2, "min_words": 450, "max_words": 950}
    return {"pages": 2, "min_words": 600, "max_words": 1200}
