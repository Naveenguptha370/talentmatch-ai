"""Score action-verb strength across resume experience bullets."""
import re
from typing import Dict, List
from app.ai.taxonomy import ACTION_VERBS


def score_action_verbs(bullets: List[str]) -> Dict[str, object]:
    if not bullets:
        return {"total": 0, "strong_starts": 0, "ratio": 0.0}
    verb_set = set(ACTION_VERBS)
    strong = sum(1 for b in bullets if re.split(r"\s+", b.strip().lower())[0] in verb_set)
    return {"total": len(bullets), "strong_starts": strong, "ratio": round(strong / len(bullets), 2)}
