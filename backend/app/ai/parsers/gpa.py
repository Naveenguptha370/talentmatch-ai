"""Extract GPA values from resume education text."""
import re
from typing import Optional


def extract_gpa(text: str) -> Optional[str]:
    m = re.search(r"\bgpa[:\s]*([0-9]\.[0-9]{1,2}(?:\s*/\s*(?:4\.0|5\.0|10\.0))?)", text, re.IGNORECASE)
    return m.group(1).strip() if m else None
