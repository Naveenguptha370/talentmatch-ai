"""Count how often extracted canonical skills appear across a resume."""
import re
from typing import Dict, List


def count_skill_mentions(text: str, skills: List[str]) -> Dict[str, int]:
    low = text.lower()
    return {s: len(re.findall(rf"(?<![a-z0-9]){re.escape(s.lower())}(?![a-z0-9])", low)) for s in skills}
