"""Opens the pages that points cite but nobody read, so that the link check has something to check. No AI calls."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from itertools import zip_longest

from debate import web
from debate.agents import _norm
from debate.schemas import Point
from debate.tools import MAX_PAGE_CHARS

MAX_EXTRA_PAGES = 4  # for each side
EXTRA_SECONDS = 20  # for all of them together


def read_public(url: str) -> str:
    """Like fetch_page: a private address is refused before any reader hears of it."""
    problem = web.validate_public_url(url)
    if problem:
        raise ValueError(problem)
    return web.read_page(url)


def _wanted(points: list[Point]) -> list[str]:
    """Each point's first unread page, strongest points first, then second pages while there is room."""
    waiting = [p.search_only_urls for p in sorted(points, key=lambda p: -p.strength) if not p.source_urls]
    found: dict[str, str] = {}
    for urls in zip_longest(*waiting):
        for url in filter(None, urls):
            found.setdefault(_norm(url), url)
    return list(found.values())[:MAX_EXTRA_PAGES]


def open_cited(points: list[Point], read: Callable[[str], str]) -> dict[str, str]:
    """The text of the cited pages that could be read in time. Their addresses came from a real search (verify_sources)."""
    wanted, texts = _wanted(points), {}

    def load(url: str) -> None:
        try:
            text = read(url)[:MAX_PAGE_CHARS]
        except Exception:  # noqa: BLE001 - the point simply keeps its "search only" label
            return
        if text.strip():
            texts[url] = text

    # Daemon threads: a page that hangs must hold up neither the trial nor the end of the program.
    threads = [threading.Thread(target=load, args=(url,), daemon=True) for url in wanted]
    for thread in threads:
        thread.start()
    end = time.monotonic() + EXTRA_SECONDS
    for thread in threads:
        thread.join(max(0, end - time.monotonic()))
    ready = dict(texts)  # a late page must not appear halfway through the check
    return {url: ready[url] for url in wanted if url in ready}


def with_opened(points: list[Point], texts: dict[str, str]) -> list[Point]:
    """Pages that were opened now count as read."""
    opened = {_norm(url) for url in texts}
    return [p.model_copy(update={
        "source_urls": p.source_urls + [u for u in p.search_only_urls if _norm(u) in opened],
        "search_only_urls": [u for u in p.search_only_urls if _norm(u) not in opened]}) for p in points]
