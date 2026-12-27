"""A speed limit that allows a burst, for services that count the calls of the last minute."""

from __future__ import annotations

import asyncio
import threading
import time
from collections import deque

from langchain_core.rate_limiters import BaseRateLimiter

WINDOW = 61  # seconds; one more than a minute, because a call reaches the service a little later than we count it
now, sleep = time.monotonic, time.sleep  # replaced in tests


class PerMinute(BaseRateLimiter):
    """At most `calls` in any minute, for everybody who shares it. LangChain's own limiter spaces out every call instead."""

    def __init__(self, calls: int) -> None:
        self.calls = calls
        self._sent: deque[float] = deque(maxlen=calls)
        self._lock = threading.Lock()

    def _wait(self) -> float:
        """Take a place and return 0, or return how long to wait before asking again."""
        with self._lock:
            moment = now()
            if len(self._sent) == self.calls and (left := self._sent[0] + WINDOW - moment) > 0:
                return left
            self._sent.append(moment)
            return 0

    def acquire(self, *, blocking: bool = True) -> bool:
        while wait := self._wait():
            if not blocking:
                return False
            sleep(wait)
        return True

    async def aacquire(self, *, blocking: bool = True) -> bool:
        while wait := self._wait():
            if not blocking:
                return False
            await asyncio.sleep(wait)
        return True
