"""Run the site: python -m web"""

from __future__ import annotations

import logging
import os
import sys
import time

import httpx
import uvicorn
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from debate.config import get_backup_spec, get_llm, get_llms, get_model_spec  # loads .env
from web.app import create_app
from web.jobs import Jobs
from web.store import Store

log = logging.getLogger("web")


class OpenRouterAllowance:
    """How many free calls OpenRouter says are left today, asked at most every 20 seconds. None if it cannot be told."""

    def __init__(self) -> None:
        self._asked, self._left = float("-inf"), None

    def __call__(self) -> int | None:
        spec = get_model_spec()
        if not (spec.startswith("openrouter:") and spec.endswith(":free")):
            return None
        if time.monotonic() - self._asked > 20:
            self._asked = time.monotonic()
            try:
                key = os.environ["OPENROUTER_API_KEY"].strip()
                reply = httpx.get("https://openrouter.ai/api/v1/key", headers={"Authorization": f"Bearer {key}"}, timeout=5)
                self._left = int(reply.raise_for_status().json()["data"]["free_model_daily_requests"]["remaining"])
            except Exception:  # noqa: BLE001 - our own count still applies
                self._left = None
        return self._left


def _database_url() -> str:
    """The database address, after checking what a host needs. Raises ValueError with the name of a wrong setting, never its value."""
    hosted = os.getenv("SITE_HOSTED", "").strip() not in ("", "0")
    url = os.getenv("DATABASE_URL", "").strip()
    if hosted:
        if not url.startswith(("postgres://", "postgresql://")):
            raise ValueError("DATABASE_URL must be a Postgres address that starts with postgresql://. "
                             "Without one, every debate is lost when the host restarts the site.")
        get_llms()  # names the missing key now, not in the first visitor's debate
        if not os.getenv("TAVILY_API_KEY", "").strip():
            log.warning("TAVILY_API_KEY is not set, so the weaker free search is used.")
    return url or "sqlite:///website.db"


def _open_store(url: str) -> Store:
    """Raises ValueError if the address can never work. A database that is only away does not stop the site."""
    try:
        store = Store(url)
        store.prepare()
        return store
    except OperationalError as exc:
        if "password authentication" not in str(exc):
            return store  # web/app.py logs it and the pages explain it
        reason = "the user name or password is wrong"
    except (SQLAlchemyError, ValueError) as exc:  # their text can hold the address with its password
        reason = type(exc).__name__
    raise ValueError(f"The database in DATABASE_URL can't be opened: {reason}. Copy the address again from the database's own page.")


def _number(name: str, default: int) -> int:
    text = os.getenv(name, "").strip() or str(default)
    if not text.isdecimal() or int(text) == 0:
        raise ValueError(f"{name} must be a whole number above 0, such as {default}.")
    return int(text)


def main() -> None:
    logging.basicConfig()  # warnings only: the search libraries log every address, and those hold the visitors' topics
    for name in ("web", "debate", "uvicorn"):
        logging.getLogger(name).setLevel(logging.INFO)
    # LangSmith would receive visitors' topics. This name is read before the other three that can switch it on.
    os.environ["LANGSMITH_TRACING_V2"] = "false"
    try:
        url = _database_url()
        limit, port = _number("DAILY_CALL_LIMIT", 50), _number("PORT", 8000)
        backup = get_backup_spec()
        if backup:
            get_llm(backup)  # names a missing key now, not when the main model runs out
        store = _open_store(url)
    except ValueError as exc:
        raise SystemExit(f"The site did not start. {exc}") from None
    # No access log: the address of a debate is its private link. A host kills a stopping site after about 30 seconds.
    uvicorn.run(create_app(store, Jobs(store, limit, OpenRouterAllowance(), bool(backup))), host=os.getenv("HOST") or "127.0.0.1",
                port=port, access_log=False, timeout_graceful_shutdown=10)


if __name__ == "__main__":
    main()
    # Python would wait for model calls that were already sent, up to two minutes. Their debates are saved as interrupted.
    logging.shutdown()
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)
