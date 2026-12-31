from datetime import datetime, timedelta, timezone
from app.utils.datetime_utils import ensure_utc, is_expired


def test_ensure_utc_and_expiry():
    naive = datetime(2026, 1, 1, 12, 0)
    assert ensure_utc(naive).tzinfo == timezone.utc
    now = datetime.now(timezone.utc)
    assert is_expired(now - timedelta(minutes=5), now) is True
    assert is_expired(now + timedelta(minutes=5), now) is False
