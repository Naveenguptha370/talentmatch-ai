"""Evaluate overlap between candidate target salary and job range."""
from typing import Optional


def salary_fit_score(target_min: Optional[int], job_min: Optional[int], job_max: Optional[int]) -> float:
    if not target_min or not (job_min or job_max):
        return 100.0
    ceiling = job_max or job_min or 0
    if ceiling >= target_min:
        return 100.0
    return round(max(0.0, (ceiling / target_min) * 100.0), 1)
