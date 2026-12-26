"""Finding and reading web pages. Tavily when its key is set, with ddgs as the backup search."""

from __future__ import annotations

import ipaddress
import os
import re
import socket
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import httpcore
import httpx

TAVILY_URL = "https://api.tavily.com"
FIRECRAWL_SCRAPE_URL = "https://api.firecrawl.dev/v2/scrape"
MAX_DOWNLOAD_BYTES = 2_000_000
MAX_REDIRECTS = 3
USER_AGENT = "Mozilla/5.0 (compatible; CourtroomBot/1.0)"
PRIVATE_ADDRESS = "Refusing to fetch a private, loopback or link-local address."
_told: set[str] = set()  # reasons already reported, so a debate with ten searches says it once


class NotAllowed(ValueError):
    """Our own rules forbid this address."""


@dataclass(frozen=True)
class Hit:
    title: str
    url: str
    text: str


def _tavily(path: str, payload: dict, key: str, timeout: float) -> dict:
    resp = httpx.post(f"{TAVILY_URL}{path}", headers={"Authorization": f"Bearer {key}"}, json=payload, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def _search_tavily(query: str, sites: Sequence[str], limit: int, key: str) -> list[Hit]:
    payload = {"query": query, "search_depth": "basic", "max_results": limit}  # basic costs 1 credit, advanced 2
    if sites:
        payload["include_domains"] = list(sites)
    rows = _tavily("/search", payload, key, timeout=20)["results"]
    return [Hit(r.get("title") or "", r["url"], r.get("content") or "") for r in rows]


def _search_ddgs(query: str, limit: int) -> list[Hit]:
    from ddgs import DDGS
    from ddgs.exceptions import DDGSException

    try:
        rows = DDGS().text(query, max_results=limit)
    except DDGSException as exc:
        if "No results" in str(exc):
            return []
        raise
    return [Hit(r.get("title") or "", r["href"], r.get("body") or "") for r in rows or [] if r.get("href")]


def on_site(url: str, sites: Sequence[str]) -> bool:
    host = urlparse(url).hostname or ""
    return any(host == site or host.endswith("." + site) for site in sites)


def search(query: str, sites: Sequence[str] = (), limit: int = 6) -> list[Hit]:
    """Results from the first engine that answers. `sites` keeps only those domains. Raises if every engine fails."""
    key = os.getenv("TAVILY_API_KEY", "").strip()
    hits = None
    if key:
        try:
            hits = _search_tavily(query, sites, limit, key)
        except Exception as exc:  # noqa: BLE001 - a wrong key or used-up credits must not end the debate
            status = getattr(getattr(exc, "response", None), "status_code", type(exc).__name__)
            _tell(f"Tavily search is not available ({status}); using the backup search.")
    if hits is None:
        hits = _search_ddgs(query, limit)
    return [h for h in hits if not sites or on_site(h.url, sites)]


def _tell(message: str) -> None:
    if message not in _told:
        _told.add(message)
        print(message, file=sys.stderr)


# ---------------------------------------------------------------- reading pages

class _TextExtractor(HTMLParser):
    _SKIP = {"script", "style", "noscript", "svg", "nav", "footer", "header", "form", "iframe"}

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):  # noqa: ANN001
        if tag in self._SKIP:
            self._skip_depth += 1
        elif tag in {"p", "br", "li", "h1", "h2", "h3", "h4", "tr", "div"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):  # noqa: ANN001
        if tag in self._SKIP and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data):  # noqa: ANN001
        if not self._skip_depth and data.strip():
            self.parts.append(data.strip() + " ")


def html_to_text(html: str) -> str:
    parser = _TextExtractor()
    parser.feed(html)
    text = "".join(parser.parts)
    return re.sub(r"\n\s*\n+", "\n\n", re.sub(r"[ \t]+", " ", text)).strip()


def _is_public(address: str) -> bool:
    ip = ipaddress.ip_address(address)
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.is_site_local or ip in ipaddress.ip_network("::/96"):  # old forms that Python calls global
            return False
        if ip in ipaddress.ip_network("64:ff9b::/96"):  # an IPv4 address behind a translator: check that one
            ip = ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)
    return ip.is_global


def validate_public_url(url: str) -> str | None:
    """Return an error string if the URL is unsafe to fetch, else None."""
    try:
        parsed = urlparse(url)
        port = parsed.port or (443 if parsed.scheme == "https" else 80)  # .port raises if out of range
    except ValueError as exc:
        return f"Invalid URL ({exc})."
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return "Only absolute http(s) URLs are allowed."
    try:
        infos = socket.getaddrinfo(parsed.hostname, port)
    except (OSError, ValueError):  # ValueError covers host names that cannot be encoded
        return f"Could not resolve host '{parsed.hostname}'."
    if not all(_is_public(info[4][0]) for info in infos):
        return PRIVATE_ADDRESS
    return None


def _fetch_with_firecrawl(url: str, api_key: str) -> str:
    resp = httpx.post(
        FIRECRAWL_SCRAPE_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"url": url, "formats": ["markdown"], "onlyMainContent": True},
        timeout=60,
    )
    resp.raise_for_status()
    data = resp.json().get("data") or {}
    markdown = data.get("markdown") or ""
    if not markdown:
        raise ValueError("Firecrawl returned no content")
    return markdown


class _CheckedBackend(httpcore.SyncBackend):
    """Connects only to an address that passed the check.

    Checking a name and then connecting by name are two lookups, and a hostile site can answer them
    differently. Here one lookup serves both. The request keeps the name, so certificates still work.
    """

    def connect_tcp(self, host, port, timeout=None, local_address=None, socket_options=None):  # noqa: ANN001
        try:
            addresses = list(dict.fromkeys(i[4][0] for i in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)))
        except OSError as exc:
            raise httpcore.ConnectError(f"Could not resolve host '{host}'.") from exc
        if not addresses or not all(_is_public(a) for a in addresses):
            raise httpcore.ConnectError(PRIVATE_ADDRESS)
        for address in addresses[:-1]:  # for example, no IPv6 on this network: try the next one
            try:
                return super().connect_tcp(address, port, timeout, local_address, socket_options)
            except (httpcore.ConnectError, httpcore.ConnectTimeout):
                continue
        return super().connect_tcp(addresses[-1], port, timeout, local_address, socket_options)


def _checked_client() -> httpx.Client:
    transport = httpx.HTTPTransport()
    # httpx has no public option for this. trust_env=False: a proxy would do its own, unchecked, lookup.
    transport._pool = httpcore.ConnectionPool(ssl_context=httpx.create_ssl_context(), network_backend=_CheckedBackend())
    return httpx.Client(transport=transport, trust_env=False, timeout=20, headers={"User-Agent": USER_AGENT},
                        follow_redirects=False)


def _fetch_plain(url: str) -> str:
    current = url
    with _checked_client() as client:
        for _ in range(MAX_REDIRECTS + 1):
            error = validate_public_url(current)
            if error:
                raise NotAllowed(error)
            with client.stream("GET", current) as resp:
                if resp.is_redirect and resp.headers.get("location"):
                    current = urljoin(current, resp.headers["location"])
                    continue
                resp.raise_for_status()
                ctype = resp.headers.get("content-type", "").lower()
                if ctype and not any(kind in ctype for kind in ("text/", "html", "json", "xml")):
                    raise ValueError(f"not a text page ({ctype})")  # a PDF, for example, would decode to junk
                body = b""
                for chunk in resp.iter_bytes():
                    body += chunk
                    if len(body) > MAX_DOWNLOAD_BYTES:
                        break
                text = body.decode(resp.encoding or "utf-8", errors="replace")
                return html_to_text(text) if "html" in ctype or "<html" in text[:500].lower() else text
    raise ValueError("Too many redirects")


def _fetch_with_tavily(url: str, key: str) -> str:
    rows = _tavily("/extract", {"urls": [url], "extract_depth": "basic", "format": "text"}, key, timeout=30)["results"]
    return rows[0].get("raw_content") or ""  # a page it could not read is missing from the results


def _may_ask_another_reader(exc: Exception) -> bool:
    """Not for addresses we refuse, and not for pages that ask for a login or payment."""
    status = exc.response.status_code if isinstance(exc, httpx.HTTPStatusError) else None
    return not isinstance(exc, NotAllowed) and PRIVATE_ADDRESS not in str(exc) and status not in (401, 402)


def read_page(url: str) -> str:
    """The page's text, never empty. Firecrawl if its key is set, then plain HTTP, then Tavily. Raises on failure."""
    firecrawl = os.getenv("FIRECRAWL_API_KEY", "").strip()
    if firecrawl:
        try:
            return _fetch_with_firecrawl(url, firecrawl)
        except Exception:  # noqa: BLE001, S110 - the next reader may manage
            pass
    try:
        text = _fetch_plain(url).strip()
        if text:
            return text
        problem: Exception = ValueError("no readable text")
    except Exception as exc:  # noqa: BLE001
        problem = exc
    tavily = os.getenv("TAVILY_API_KEY", "").strip()
    if tavily and _may_ask_another_reader(problem):
        try:
            text = _fetch_with_tavily(url, tavily).strip()
        except Exception:  # noqa: BLE001 - report the page's own problem, which says more
            text = ""
        if text:
            return text
    raise problem
