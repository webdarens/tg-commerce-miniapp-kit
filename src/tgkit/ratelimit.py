from __future__ import annotations

import time
from collections import defaultdict, deque


class SlidingWindowLimiter:
    """Per-user sliding-window rate limiter for bot updates and Mini App endpoints."""

    def __init__(self, max_requests: int = 20, window_sec: float = 60.0) -> None:
        self.max_requests = max_requests
        self.window_sec = window_sec
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str, now: float | None = None) -> bool:
        t = time.monotonic() if now is None else now
        bucket = self._hits[key]
        cutoff = t - self.window_sec
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= self.max_requests:
            return False
        bucket.append(t)
        return True
