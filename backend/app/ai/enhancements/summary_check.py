"""Evaluate conciseness and skill grounding of a professional summary."""
from typing import Dict, List


def check_summary(summary_text: str, skills: List[str]) -> Dict[str, object]:
    words = summary_text.split()
    low = summary_text.lower()
    grounded = [s for s in skills if s.lower() in low]
    return {
        "present": bool(words),
        "word_count": len(words),
        "optimal_length": 20 <= len(words) <= 75,
        "skills_referenced": grounded[:8],
    }
