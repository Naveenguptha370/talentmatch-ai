"""Check candidate preferred locations against job location."""
from typing import List


def location_matches(preferred: List[str], job_location: str, is_remote: bool) -> bool:
    if is_remote:
        return True
    if not preferred:
        return True
    jl = job_location.lower()
    return any(p.strip().lower() in jl for p in preferred if p.strip())
