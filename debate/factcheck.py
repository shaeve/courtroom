"""Published fact-checks for a claim, found by code so that no AI call or tool budget is spent on it."""

from __future__ import annotations

import re

from debate.web import Hit, clip, on_site, read_page, search

FACT_CHECK_SITES = (
    "snopes.com", "politifact.com", "factcheck.org", "fullfact.org", "factcheck.afp.com", "reuters.com",
    "apnews.com", "leadstories.com", "altnews.in", "boomlive.in", "factly.in", "africacheck.org",
)
NEWS_SITES = ("reuters.com", "apnews.com")  # most of their pages are ordinary news
MAX_RESULTS = 5
MAX_READ = 2
MAX_CHARS = 4000


def _is_fact_check(hit: Hit) -> bool:
    return not on_site(hit.url, NEWS_SITES) or bool(re.search(r"fact[\s-]*check", f"{hit.title} {hit.url}", re.IGNORECASE))


def find_fact_checks(claim: str) -> list[dict]:
    """One entry per site: url, title, and the page's text if it is among the first two we could read. Never raises."""
    try:
        hits = search(claim, FACT_CHECK_SITES, MAX_RESULTS)
    except Exception:  # noqa: BLE001 - the debate can do without
        return []
    found: list[dict] = []
    sites_seen, read = set(), 0
    for hit in hits:
        site = next(s for s in FACT_CHECK_SITES if on_site(hit.url, [s]))
        if site in sites_seen or not _is_fact_check(hit):
            continue
        sites_seen.add(site)
        text = ""
        if read < MAX_READ:
            try:
                text = clip(read_page(hit.url), MAX_CHARS)
                read += 1
            except Exception:  # noqa: BLE001, S110 - still worth listing as a search result
                pass
        found.append({"url": hit.url, "title": hit.title or hit.url, "text": text})
    return found
