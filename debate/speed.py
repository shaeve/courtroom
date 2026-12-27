"""Speed limits for the AI services. A debate that is stopped does not go on waiting for its turn."""

from __future__ import annotations

import asyncio
import threading
import time
from collections import deque

from langchain_core.rate_limiters import BaseRateLimiter, InMemoryRateLimiter

from debate.retry import NotSent, current_stop

WINDOW = 61  # seconds; one more than a minute, because a call reaches the service a little later than we count it
now, sleep = time.monotonic, time.sleep  # replaced in tests


def _pause(seconds: float) -> None:
    stop = current_stop.get()
    if not stop:
        return sleep(seconds)
    stop.wait(seconds)
    if stop.is_set():
        raise NotSent("The debate was stopped.")


class EvenlySpaced(InMemoryRateLimiter):
    """LangChain's limiter, which spaces out every call."""

    def acquire(self, *, blocking: bool = True) -> bool:
        while not super().acquire(blocking=False):
            if not blocking:
                return False
            _pause(self.check_every_n_seconds)
        return True


class PerMinute(BaseRateLimiter):
    """At most `calls` in any minute, for everybody who shares it. A burst is fine, for services that count the last minute."""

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
            _pause(wait)
        return True

    async def aacquire(self, *, blocking: bool = True) -> bool:
        while wait := self._wait():
            if not blocking:
                return False
            await asyncio.sleep(wait)
        return True
