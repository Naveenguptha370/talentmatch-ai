"""Extract clean handles from LinkedIn and GitHub URLs."""
import re
from typing import Optional


def extract_github_username(url: Optional[str]) -> Optional[str]:
    if not url:
        return None
    m = re.search(r"github\.com/([A-Za-z0-9-]+)", url, re.IGNORECASE)
    return m.group(1) if m else None


def extract_linkedin_slug(url: Optional[str]) -> Optional[str]:
    if not url:
        return None
    m = re.search(r"linkedin\.com/in/([A-Za-z0-9-]+)", url, re.IGNORECASE)
    return m.group(1) if m else None
