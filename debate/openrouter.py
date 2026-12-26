"""The OpenRouter client, set up to protect a small free allowance and to fail clearly."""

from __future__ import annotations

import time

import httpx
from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.rate_limiters import BaseRateLimiter

LIMIT_SECONDS = 120  # for the reply to start, and again for the whole reply to arrive


class ProviderError(RuntimeError):
    """An error OpenRouter reported inside a reply that otherwise looked successful."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class _TimedStream(httpx.SyncByteStream):
    """httpx only limits the gap between bytes, so a reply that trickles in could last forever."""

    def __init__(self, stream: httpx.SyncByteStream) -> None:
        self._stream = stream
        self._deadline = time.monotonic() + LIMIT_SECONDS

    def __iter__(self):
        for chunk in self._stream:
            if time.monotonic() > self._deadline:
                raise httpx.ReadTimeout("The model took too long to send its reply.")
            yield chunk

    def close(self) -> None:
        self._stream.close()


def _check_reply(response: httpx.Response) -> None:
    """Read the reply within the time limit and raise any error hidden in a 200 response."""
    response.stream = _TimedStream(response.stream)
    response.read()
    if response.status_code != 200:
        return  # the client already reports these
    try:
        body = response.json()
    except ValueError:
        return
    if not isinstance(body, dict):
        return
    choices = [c for c in body.get("choices") or [] if isinstance(c, dict)]
    for part in (body, *choices):
        error = part.get("error")
        if error:
            known = isinstance(error, dict)
            raise ProviderError(str(error.get("message") if known else error), error.get("code") if known else None)


def openrouter_model(spec: str, rate_limiter: BaseRateLimiter | None, api_key: str, **options) -> BaseChatModel:
    from openrouter.utils import BackoffStrategy, RetryConfig

    model = init_chat_model(
        spec, api_key=api_key, max_retries=0, timeout=LIMIT_SECONDS * 1000, rate_limiter=rate_limiter, **options)
    client = model.client.sdk_configuration
    # max_retries=0 only means "no setting": the client below it then retries server errors for up to an hour.
    client.retry_config = RetryConfig("none", BackoffStrategy(0, 0, 1, 0), False)
    client.client.event_hooks["response"].append(_check_reply)
    return model
