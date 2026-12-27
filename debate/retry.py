"""Calling a model, with a short wait and another try when the service is only busy."""

from __future__ import annotations

import re
import threading
import time
from contextvars import ContextVar
from typing import Any

BUSY = {408, 429, 500, 502, 503, 504, 529}  # 529 is Claude's "Overloaded"
NO_CREDIT = 402
USED_UP = ("per-day", "per day", "perday", "insufficient_quota")  # looks busy, but waiting a minute will not help
LOST_CONNECTION = {"NetworkError", "RemoteProtocolError"}  # by name: some clients use httpx, others httpx2
TOO_SLOW = {"TimeoutException", "APITimeoutError"}
WAITS = (5, 15)  # seconds before the first and second retry, unless the service names its own
MAX_WAIT = 60


class Stopped(RuntimeError):
    """The debate was stopped: its time is up, or the other side failed for good."""


class NotSent(Stopped):
    """Stopped while a call waited for the speed limit, so the service never got it."""


# The running call's stop signal, for the speed limits: LangChain asks them itself and tells them nothing.
current_stop: ContextVar[Any] = ContextVar("current_stop", default=None)


def sleep(seconds: float, stop: threading.Event | SideStop | None = None) -> None:  # replaced in tests
    if stop:
        stop.wait(seconds)
    else:
        time.sleep(seconds)


def _sources(exc: Exception) -> list[Any]:
    """Every place a client may keep the status and headers. Google's client wraps the real error."""
    cause = exc.__cause__
    return [exc, getattr(exc, "response", None), cause, getattr(cause, "response", None)]


def status_of(exc: Exception) -> int | None:
    for source in _sources(exc):
        for name in ("status_code", "code"):
            value = getattr(source, name, None)
            if isinstance(value, int):
                return value
    return None


class SideStop:
    """Ends both sides when one fails for good, or when `outer` is set. `outer` itself stays as it is, so the debate can go on."""

    def __init__(self, outer: threading.Event) -> None:
        self._outer, self._own = outer, threading.Event()
        self.cause: Exception | None = None  # the other side only reports that it was stopped

    def fail(self, exc: Exception) -> None:
        if self.cause is None and not isinstance(exc, Stopped):
            self.cause = exc
        self._own.set()

    def is_set(self) -> bool:
        return self._own.is_set() or self._outer.is_set()

    def wait(self, seconds: float) -> None:
        end = time.monotonic() + seconds
        while not self.is_set() and (left := end - time.monotonic()) > 0:
            self._own.wait(min(left, 0.5))


def _is_a(exc: BaseException | None, names: set[str]) -> bool:
    while exc is not None:
        if any(kind.__name__ in names for kind in type(exc).__mro__):
            return True
        exc = exc.__cause__
    return False


def is_too_slow(exc: Exception) -> bool:
    """True after a timeout. The same model is not asked again: that has already cost two minutes."""
    return _is_a(exc, TOO_SLOW)


def _says_used_up(exc: Exception) -> bool:
    text = f"{exc} {getattr(exc, 'body', '')}".lower()
    return any(sign in text for sign in USED_UP)


def is_busy(exc: Exception) -> bool:
    """True if the same request may work soon. A used-up daily allowance looks the same but is not."""
    return (_is_a(exc, LOST_CONNECTION) or status_of(exc) in BUSY) and not _says_used_up(exc)


def is_used_up(exc: Exception) -> bool:
    """True if today's allowance or the credit is gone."""
    status = status_of(exc)
    return status == NO_CREDIT or (status in BUSY and _says_used_up(exc))


def _asked_wait(exc: Exception) -> float | None:
    """The wait the service asks for, from its headers or, for Gemini, from its message."""
    for source in _sources(exc):
        headers = getattr(source, "headers", None) or {}
        try:
            asked = float(headers.get("retry-after"))
        except (AttributeError, TypeError, ValueError):
            continue
        if asked >= 0:  # not negative and not nan
            return asked
    found = re.search(r"retrydelay\W+(\d+(?:\.\d+)?)s", str(exc), re.IGNORECASE)
    return float(found[1]) if found else None


def wait_before_retry(exc: Exception, retries_done: int) -> float | None:
    """Seconds to wait, or None if this error should not be retried."""
    if retries_done >= len(WAITS) or not is_busy(exc):
        return None
    asked = _asked_wait(exc)
    if asked is None:
        return WAITS[retries_done]
    return asked if asked <= MAX_WAIT else None


def check_stop(config) -> threading.Event | SideStop | None:
    """The debate's stop signal, or nothing if it has none. Raises Stopped if it is set."""
    stop = ((config or {}).get("configurable") or {}).get("stop")
    if stop and stop.is_set():
        raise Stopped("The debate was stopped.")
    return stop


def call_model(runnable, messages, config=None):
    """Every try is a real call, so callbacks (and the call limit) see each one."""
    retries = 0
    while True:
        stop = check_stop(config)
        token = current_stop.set(stop)
        try:
            return runnable.invoke(messages, config)
        except Exception as exc:
            wait = wait_before_retry(exc, retries)
            if wait is None:
                raise
        finally:
            current_stop.reset(token)
        sleep(wait, stop)
        retries += 1
