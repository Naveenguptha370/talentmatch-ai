"""Measure percentage of resume bullets containing measurable outcomes."""
import re
from typing import Dict, List

METRIC_RE = re.compile(r"\b\d+(?:\.\d+)?%|\$\d+[\d,]*[kmb]?|\b\d+x\b|\b\d+\+\s*(?:users|clients|requests|services|team)", re.IGNORECASE)


def analyze_quantification(bullets: List[str]) -> Dict[str, object]:
    if not bullets:
        return {"total": 0, "quantified": 0, "pct": 0.0}
    count = sum(1 for b in bullets if METRIC_RE.search(b))
    return {"total": len(bullets), "quantified": count, "pct": round((count / len(bullets)) * 100.0, 1)}
