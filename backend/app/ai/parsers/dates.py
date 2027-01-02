"""Normalize month-year date tokens from resume timelines."""
import re
from typing import Optional

MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}


def parse_month_year(raw: str) -> Optional[str]:
    m = re.search(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(19\d{2}|20\d{2})", raw, re.IGNORECASE)
    if not m:
        return None
    return f"{m.group(2)}-{MONTHS[m.group(1).lower()]:02d}"
