"""Shared payload factory helpers for backend test expansion."""
from typing import Any, Dict, List


def make_job_payload(title: str = "Software Engineer", company: str = "Acme", skills: List[str] | None = None, **overrides: Any) -> Dict[str, Any]:
    base: Dict[str, Any] = {
        "title": title,
        "company": company,
        "description": f"Build reliable software systems at {company} as a {title}.",
        "location": "Remote",
        "is_remote": True,
        "employment_type": "full-time",
        "experience_min": 1,
        "experience_max": 5,
        "skills": [{"skill_name": s, "is_required": True, "weight": 1.0} for s in (skills or ["Python", "SQL"])],
    }
    base.update(overrides)
    return base
