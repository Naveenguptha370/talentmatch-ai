import pytest
from fastapi import HTTPException
from app.core.rate_limit import SlidingWindowRateLimiter


def test_sliding_window_blocks_and_resets():
    rl = SlidingWindowRateLimiter()
    rl.check("k1", max_requests=2, window_seconds=60)
    rl.check("k1", max_requests=2, window_seconds=60)
    with pytest.raises(HTTPException) as exc:
        rl.check("k1", max_requests=2, window_seconds=60)
    assert exc.value.status_code == 429
    rl.reset()
    rl.check("k1", max_requests=2, window_seconds=60)
