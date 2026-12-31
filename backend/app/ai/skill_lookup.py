"""Lookup utilities over SKILL_TAXONOMY."""
from typing import List, Optional
from app.ai.taxonomy import SKILL_TAXONOMY


def resolve_canonical_skill(raw: str) -> Optional[str]:
    needle = raw.strip().lower()
    for canonical, (_cat, aliases) in SKILL_TAXONOMY.items():
        if needle == canonical.lower() or needle in [a.lower() for a in aliases]:
            return canonical
    return None


def list_skills_by_category(category: str) -> List[str]:
    return sorted(k for k, (cat, _a) in SKILL_TAXONOMY.items() if cat == category)
