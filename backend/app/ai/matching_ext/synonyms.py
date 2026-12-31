"""Expand canonical skill names to include taxonomy aliases for query search."""
from typing import Set
from app.ai.taxonomy import SKILL_TAXONOMY


def expand_skill_terms(skill: str) -> Set[str]:
    low = skill.strip().lower()
    for canonical, (_cat, aliases) in SKILL_TAXONOMY.items():
        all_terms = {canonical.lower(), *(a.lower() for a in aliases)}
        if low in all_terms:
            return all_terms
    return {low}
