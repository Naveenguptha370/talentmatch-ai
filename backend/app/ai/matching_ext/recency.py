"""Compute gentle freshness decay factor for job recommendation sorting."""
from datetime import datetime, timezone


def freshness_factor(posted_date: datetime, half_life_days: int = 30) -> float:
    dt = posted_date if posted_date.tzinfo else posted_date.replace(tzinfo=timezone.utc)
    age_days = max(0.0, (datetime.now(timezone.utc) - dt).total_seconds() / 86400.0)
    return round(1.0 / (1.0 + age_days / max(1, half_life_days)), 4)
