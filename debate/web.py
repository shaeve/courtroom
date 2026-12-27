"""Finding and reading web pages. Tavily when its key is set, with ddgs as the backup search."""

from __future__ import annotations

import codecs
import ipaddress
import os
import re
import socket
import sys
import time
import zlib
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
SHORT = 100  # letters: an HTML page with less may need a browser to show its text
PAGE_SECONDS = 30  # for one page in all, however slowly it answers
TEXT_TYPES = re.compile(r"text/(?!event-stream)|application/(json|xml|xhtml\+xml|[\w.-]+\+(json|xml))$")
# The page names its encoding. Others are read as UTF-8, because Python also knows some that take minutes to decode.
ENCODINGS = re.compile(r"(utf-(8|8-sig|16|16-le|16-be)|ascii|iso8859-\d+|cp\d+|gb2312|gbk|gb18030|big5|shift_jis|euc_(jp|kr)|koi8-[ru])$")
USER_AGENT = "Mozilla/5.0 (compatible; CourtroomBot/1.0)"
PRIVATE_ADDRESS = "Refusing to fetch a private, loopback or link-local address."
_told: set[str] = set()  # reasons already reported, so a debate with ten searches says it once


class PageError(ValueError):
    """A page we could not read. The message is always our own words: a page must not reach the model through it."""


class NotAllowed(PageError):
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
    """Not forms as a whole: some sites put the entire page in one. A forgotten closing tag inside a menu does not matter."""

    _FURNITURE = {"nav", "footer", "header"}
    _SKIP = _FURNITURE | {"script", "style", "noscript", "svg", "iframe", "button", "select", "textarea"}
    _MAIN = {"main", "article"}

    def __init__(self) -> None:
        super().__init__()
        self.title: list[str] = []
        self.parts: list[str] = []
        self._skipping, self._depth = "", 0  # the tag that hides text now, and how many of it are open
        self._in_title, self._in_main = False, 0

    def handle_starttag(self, tag, attrs):  # noqa: ANN001
        if tag in self._MAIN:
            self._in_main += 1
            if self._skipping in self._FURNITURE:  # a menu that was never closed
                self._skipping = ""
        if self._skipping:
            self._depth += tag == self._skipping
        elif tag in self._SKIP and not (tag == "header" and self._in_main):  # an article's own header holds its headline
            self._skipping, self._depth = tag, 1
        elif tag == "title":
            self._in_title = True
        elif tag in {"p", "br", "li", "h1", "h2", "h3", "h4", "tr", "div"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):  # noqa: ANN001
        if tag in self._MAIN:
            self._in_main = max(0, self._in_main - 1)
        elif tag == "title":
            self._in_title = False
        if tag == self._skipping:
            self._depth -= 1
            if not self._depth:
                self._skipping = ""

    def handle_data(self, data):  # noqa: ANN001
        if not self._skipping and data.strip():
            (self.title if self._in_title else self.parts).append(data.strip() + " ")


def html_to_text(html: str, title: bool = True) -> str:
    parser = _TextExtractor()
    parser.feed(html)
    parser.close()
    text = "".join([*parser.title, "\n", *parser.parts] if title else parser.parts)
    return re.sub(r"\n\s*\n+", "\n\n", re.sub(r"[ \t]+", " ", text)).strip()


def clip(text: str, limit: int) -> str:
    """The beginning of a text. "\u2026" shows that more follows, and no word is cut in half."""
    if len(text) <= limit:
        return text
    cut = text[:limit] if text[limit].isspace() else re.sub(r"\S{1,40}$", "", text[:limit])
    return cut.rstrip() + " \u2026"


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


class _Timed(httpcore.NetworkStream):
    """A connection that ends at a fixed moment. The usual timeout starts again with every byte."""

    def __init__(self, stream: httpcore.NetworkStream, end: float) -> None:
        self._stream, self._end = stream, end

    def _left(self, timeout: float | None) -> float:
        left = self._end - time.monotonic()
        if left <= 0:
            raise httpcore.ReadTimeout("The page took too long.")
        return left if timeout is None else min(left, timeout)

    def read(self, max_bytes, timeout=None):  # noqa: ANN001
        return self._stream.read(max_bytes, self._left(timeout))

    def write(self, buffer, timeout=None):  # noqa: ANN001
        self._stream.write(buffer, self._left(timeout))

    def close(self) -> None:
        self._stream.close()

    def start_tls(self, ssl_context, server_hostname=None, timeout=None):  # noqa: ANN001
        return _Timed(self._stream.start_tls(ssl_context, server_hostname, self._left(timeout)), self._end)

    def get_extra_info(self, info):  # noqa: ANN001
        return self._stream.get_extra_info(info)


class _CheckedBackend(httpcore.SyncBackend):
    """Connects only to an address that passed the check, and only for as long as one page may take.

    Checking a name and then connecting by name are two lookups, and a hostile site can answer them
    differently. Here one lookup serves both. The request keeps the name, so certificates still work.
    """

    def __init__(self) -> None:
        self._end = time.monotonic() + PAGE_SECONDS

    def connect_tcp(self, host, port, timeout=None, local_address=None, socket_options=None):  # noqa: ANN001
        try:
            addresses = list(dict.fromkeys(i[4][0] for i in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)))
        except OSError as exc:
            raise httpcore.ConnectError(f"Could not resolve host '{host}'.") from exc
        if not addresses or not all(_is_public(a) for a in addresses):
            raise httpcore.ConnectError(PRIVATE_ADDRESS)
        for address in addresses[:-1]:  # for example, no IPv6 on this network: try the next one
            try:
                return self._connect(address, port, timeout, local_address, socket_options)
            except (httpcore.ConnectError, httpcore.ConnectTimeout):
                continue
        return self._connect(addresses[-1], port, timeout, local_address, socket_options)

    def _connect(self, address, port, timeout, *options):  # noqa: ANN001, ANN002
        left = self._end - time.monotonic()
        if left <= 0:
            raise httpcore.ConnectTimeout("The page took too long.")
        return _Timed(super().connect_tcp(address, port, min(left, timeout or left), *options), self._end)


def _checked_client() -> httpx.Client:
    transport = httpx.HTTPTransport()
    # httpx has no public option for this. trust_env=False: a proxy would do its own, unchecked, lookup.
    transport._pool = httpcore.ConnectionPool(ssl_context=httpx.create_ssl_context(), network_backend=_CheckedBackend())
    return httpx.Client(transport=transport, trust_env=False, timeout=20, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"},
                        follow_redirects=False)


def _body(resp: httpx.Response) -> bytes:
    """At most MAX_DOWNLOAD_BYTES, before and after unpacking: a few hundred bytes can unpack to gigabytes."""
    packed = resp.headers.get("content-encoding", "").strip().lower()
    if packed not in ("", "identity", "gzip"):  # we asked for gzip or nothing
        raise PageError("its compression is not supported")
    body = b""
    for chunk in resp.iter_raw(65_536):
        body += chunk
        if len(body) > MAX_DOWNLOAD_BYTES:
            break
    if packed == "gzip":
        try:
            return zlib.decompressobj(wbits=31).decompress(body, MAX_DOWNLOAD_BYTES)
        except zlib.error as exc:
            raise PageError("its compression is broken") from exc
    return body[:MAX_DOWNLOAD_BYTES]


def _encoding(resp: httpx.Response) -> str:
    try:
        name = codecs.lookup(resp.charset_encoding or "utf-8").name
    except (LookupError, ValueError):
        return "utf-8"
    return name if ENCODINGS.match(name) else "utf-8"


def why(exc: Exception) -> str:
    """The reason in our own words. Status lines, headers and addresses are written by the page's owner."""
    if isinstance(exc, PageError):
        return str(exc)
    if isinstance(exc, httpx.HTTPStatusError):
        return f"the site answered with error {exc.response.status_code}"
    if isinstance(exc, httpx.TimeoutException):
        return "the page took too long"
    return PRIVATE_ADDRESS if PRIVATE_ADDRESS in str(exc) else "the connection failed"


def _get_page(url: str) -> tuple[str, bool]:
    """The page as it was sent, and whether it is HTML."""
    current = url
    with _checked_client() as client:
        for _ in range(MAX_REDIRECTS + 1):
            error = validate_public_url(current)
            if error and current != url and error != PRIVATE_ADDRESS:
                error = "it leads to an address that cannot be read"
            if error:
                raise NotAllowed(error)
            with client.stream("GET", current) as resp:
                if resp.is_redirect and resp.headers.get("location"):
                    current = urljoin(current, resp.headers["location"])
                    continue
                resp.raise_for_status()
                ctype = resp.headers.get("content-type", "").partition(";")[0].strip().lower()
                if ctype and not TEXT_TYPES.match(ctype):
                    raise PageError("not a text page")  # a PDF, for example, would decode to junk
                text = _body(resp).decode(_encoding(resp), errors="replace")
                return text, "html" in ctype or "<html" in text[:500].lower()
    raise PageError("too many redirects")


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
    short = ""
    try:
        page, is_html = _get_page(url)
        body = html_to_text(page, title=False) if is_html else page.strip()
        text = html_to_text(page) if is_html else body
        if len(body) >= SHORT or (body and not is_html):
            return text
        short = text if body else ""  # "Loading..." perhaps: the other reader may see more
        problem: Exception = PageError("no readable text")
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
    if short:
        return short
    raise problem
