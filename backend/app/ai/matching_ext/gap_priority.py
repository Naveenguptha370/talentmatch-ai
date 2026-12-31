"""Rank missing job skills by required flag and weight."""
from typing import Any, Dict, List


def rank_missing_skills(job_skills: List[Dict[str, Any]], matched_names: List[str]) -> List[Dict[str, Any]]:
    matched = {m.lower() for m in matched_names}
    gaps = [js for js in job_skills if js["skill_name"].lower() not in matched]
    gaps.sort(key=lambda s: (not s.get("is_required", True), -float(s.get("weight", 1.0))))
    return gaps
