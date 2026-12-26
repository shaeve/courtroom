"""Error messages that are safe to show: one line, with no keys in them."""

from __future__ import annotations

import json
import os
from collections.abc import Sequence

from pydantic import ValidationError

from debate.providers import SOURCES
from debate.retry import status_of


def hide_keys(text: str, secrets: Sequence[str] = ()) -> str:
    """Replace `secrets` and the value of every *_API_KEY setting. Libraries sometimes print the headers they send."""
    owned = [value for name, value in os.environ.items() if name.endswith("_API_KEY")]
    for value in (*secrets, *owned):
        for part in value.split():
            if len(part) >= 6:
                text = text.replace(part, "[hidden]")
    return text


def _provider_detail(exc: Exception) -> str:
    """OpenRouter says only "Provider returned error" and puts the reason deeper in the reply."""
    try:
        detail = json.loads(getattr(exc, "body", ""))["error"]["metadata"]["raw"]
    except (ValueError, TypeError, KeyError):
        return ""
    return f" - {detail}" if isinstance(detail, str) else ""


def explain(exc: Exception, secrets: Sequence[str] = ()) -> str:
    """One line for the user. `secrets` are keys that are not in the environment, such as a caller's own."""
    # Pydantic's full text also prints the rejected input, so only its message is used.
    text = exc.errors()[0]["msg"] if isinstance(exc, ValidationError) else str(exc) + _provider_detail(exc)
    line = f"{type(exc).__name__}: {' '.join(hide_keys(text, secrets).split())[:500]}"
    module = type(exc).__module__
    setting = next((s.key_setting for name, s in SOURCES.items() if name in module), None)
    if status_of(exc) == 401 and setting and not secrets:  # a caller with their own key cannot change our .env
        line += f" (Is {setting} in .env correct?)"
    return line
