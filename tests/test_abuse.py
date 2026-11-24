from __future__ import annotations

import time

from bot.abuse import _MAX_KEYS, SlidingWindowLimiter


def test_sliding_window_evicts_old_keys() -> None:
    limiter = SlidingWindowLimiter(limit=5, window=60)
    for index in range(5000):
        limiter.allow(f"ip-{index}")
    assert len(limiter._events) <= _MAX_KEYS


def test_sliding_window_prunes_expired_events() -> None:
    limiter = SlidingWindowLimiter(limit=5, window=0.01)
    assert limiter.allow("a")
    first = limiter._events["a"][0]
    time.sleep(0.02)
    assert limiter.allow("a")
    events = limiter._events["a"]
    assert len(events) == 1
    assert events[0] > first
