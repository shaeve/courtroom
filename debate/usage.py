"""Counting model calls."""

from __future__ import annotations

import threading

from langchain_core.callbacks import BaseCallbackHandler

from debate.retry import NotSent


class CallLimitReached(RuntimeError):
    pass


class CallCounter(BaseCallbackHandler):
    """Counts every request sent to a chat model, including ones that fail. PRO and CON run in parallel, so it locks.

    With a limit, the request after the last allowed one is stopped before it is sent.
    """

    raise_error = True  # otherwise LangChain logs our error and sends the request anyway

    def __init__(self, limit: int | None = None) -> None:
        self.count = 0
        self.limit = limit
        self._lock = threading.Lock()

    def on_chat_model_start(self, *args, **kwargs) -> None:
        with self._lock:
            if self.limit is not None and self.count >= self.limit:
                raise CallLimitReached(f"This run reached its limit of {self.limit} model calls.")
            self.count += 1

    def on_llm_error(self, error: BaseException, **kwargs) -> None:
        if isinstance(error, NotSent):  # LangChain reports the start before it waits for the speed limit
            with self._lock:
                self.count -= 1
