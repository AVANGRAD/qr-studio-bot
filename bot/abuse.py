from __future__ import annotations

import time
from collections import defaultdict, deque

_MAX_KEYS = 4096


class SlidingWindowLimiter:
    def __init__(self, limit: int, window: float) -> None:
        self.limit = limit
        self.window = window
        self._events: dict[str, deque[float]] = defaultdict(deque)

    def _evict(self) -> None:
        if len(self._events) < _MAX_KEYS:
            return
        oldest = next(iter(self._events))
        del self._events[oldest]

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        events = self._events.get(key)
        if events is None:
            self._evict()
            events = deque()
            self._events[key] = events
        while events and now - events[0] >= self.window:
            events.popleft()
        if not events:
            self._events.pop(key, None)
            events = deque()
            self._events[key] = events
        if len(events) >= self.limit:
            return False
        events.append(now)
        return True

    def reset(self) -> None:
        self._events.clear()
