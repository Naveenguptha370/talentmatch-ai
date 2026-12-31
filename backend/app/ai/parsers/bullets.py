"""Split raw section text into clean bullet strings."""
import re
from typing import List


def split_bullets(block: str) -> List[str]:
    lines = [re.sub(r"^[\s•·▪◦*-]+", "", ln).strip() for ln in block.splitlines()]
    return [ln for ln in lines if len(ln) >= 6]
