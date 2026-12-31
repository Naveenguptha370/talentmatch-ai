"""Normalize match score lists for comparative recruiter ranking."""
from typing import List


def min_max_normalize(scores: List[float]) -> List[float]:
    if not scores:
        return []
    lo, hi = min(scores), max(scores)
    if hi == lo:
        return [100.0 for _ in scores]
    return [round(((s - lo) / (hi - lo)) * 100.0, 1) for s in scores]
