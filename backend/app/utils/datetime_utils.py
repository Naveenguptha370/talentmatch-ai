"""Timezone-aware UTC datetime utilities."""
from datetime import datetime, timezone


def ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def is_expired(expires_at: datetime, now: datetime | None = None) -> bool:
    ref = ensure_utc(now) if now else datetime.now(timezone.utc)
    return ensure_utc(expires_at) < ref
