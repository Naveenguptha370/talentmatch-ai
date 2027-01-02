"""Lightweight title token overlap helper."""
import re


def title_similarity(candidate_headline: str, job_title: str) -> float:
    a = set(re.findall(r"[a-z0-9+#]+", candidate_headline.lower()))
    b = set(re.findall(r"[a-z0-9+#]+", job_title.lower()))
    if not a or not b:
        return 0.0
    return round((len(a & b) / len(b)) * 100.0, 1)
