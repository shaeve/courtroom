"""Protections that sit in front of the API: request size, browser security headers and unexpected errors."""

from __future__ import annotations

import json
import logging
import traceback

MAX_BODY = 10_000  # bytes
log = logging.getLogger("web")

HEADERS = {
    "content-security-policy": "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
                               "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    "x-content-type-options": "nosniff",
    "referrer-policy": "no-referrer",  # a private link must not be told to the sites it points to
    "permissions-policy": "camera=(), microphone=(), geolocation=()",
}


class Guard:
    """Refuses large requests before they are read into memory, adds the security headers to every reply, and answers when our code fails."""

    def __init__(self, app) -> None:  # noqa: ANN001
        self._app = app

    async def __call__(self, scope, receive, send) -> None:  # noqa: ANN001
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        answered = False

        async def send_with_headers(message) -> None:  # noqa: ANN001
            nonlocal answered
            if message["type"] == "http.response.start":
                answered = True
                extra = HEADERS | {"cache-control": "no-store" if scope["path"].startswith("/api/") else "no-cache"}
                names = {name.encode() for name in extra}
                kept = [(name, value) for name, value in message["headers"] if name.lower() not in names]
                message = {**message, "headers": kept + [(k.encode(), v.encode()) for k, v in extra.items()]}
            await send(message)

        async def refuse(status: int, text: str) -> None:
            await send_with_headers({"type": "http.response.start", "status": status, "headers": [(b"content-type", b"application/json")]})
            await send({"type": "http.response.body", "body": json.dumps({"message": text}).encode()})

        body, more = b"", scope["method"] not in ("GET", "HEAD")
        while more:
            part = await receive()
            if part["type"] == "http.disconnect":
                return
            body, more = body + part.get("body", b""), part.get("more_body", False)
            if len(body) > MAX_BODY:
                await refuse(413, "That request is too large.")
                return
        given = False

        async def receive_again() -> dict:
            nonlocal given
            if given or scope["method"] in ("GET", "HEAD"):
                return await receive()
            given = True
            return {"type": "http.request", "body": body, "more_body": False}

        try:
            await self._app(scope, receive_again, send_with_headers)
        except Exception as exc:  # noqa: BLE001
            place = traceback.extract_tb(exc.__traceback__)[-1]  # not the error's text, which can hold a key or a topic
            log.error("Unexpected %s at %s:%s", type(exc).__name__, place.filename, place.lineno)
            if not answered:
                await refuse(500, "Something went wrong on the site. Please try again.")
