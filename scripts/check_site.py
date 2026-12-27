"""Check the website after it went online.

    python -m scripts.check_site https://your-site.up.railway.app             no AI calls
    python -m scripts.check_site https://your-site.up.railway.app --debate    one real debate, up to 34 free AI calls

A site that sleeps may need two minutes to wake up.
"""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Iterator

import httpx

WAKE_SECONDS, DEBATE_SECONDS, POLL_SECONDS = 180, 11 * 60, 5
TOPIC = "Is remote work better for new graduates?"
PROTECTIONS = ("content-security-policy", "x-content-type-options", "referrer-policy")
Result = tuple[bool, str]


def _ask(site: httpx.Client, method: str, path: str, **options) -> httpx.Response:
    """A lost connection counts as "503, not available"."""
    try:
        return site.request(method, path, **options)
    except httpx.TransportError:
        return httpx.Response(503, json={"message": "No connection."})


def _data(reply: httpx.Response) -> dict:
    try:
        data = reply.json()
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def check(site: httpx.Client) -> Iterator[Result]:
    """Everything that can be checked without an AI call."""
    start = time.monotonic()
    while not (awake := _ask(site, "GET", "/health").status_code == 200) and time.monotonic() - start < WAKE_SECONDS:
        time.sleep(3)
    yield awake, f"The site answers (after {time.monotonic() - start:.0f} s)"
    if not awake:
        return
    page = _ask(site, "GET", "/")
    yield page.status_code == 200 and "Courtroom" in page.text, "The page loads"
    yield all(name in page.headers for name in PROTECTIONS), "The browser protection headers are there"
    script = _ask(site, "GET", "/static/app.js")
    yield script.headers.get("content-type", "").startswith("text/javascript"), "The page's script is served"
    hidden = [_ask(site, "GET", path).status_code for path in ("/docs", "/redoc", "/openapi.json")]
    yield hidden == [404] * 3, "The technical documentation pages are off"
    yield _ask(site, "GET", "/api/debates/no-such-debate").status_code == 404, "The storage answers"
    refused = _ask(site, "POST", "/api/debates", json={"topic": "", "mode": "both"})  # must not start a debate
    yield refused.status_code == 422, "A broken request is refused"
    reply = _ask(site, "GET", "/api/status")
    status = _data(reply)
    now = "every place is taken" if status.get("busy") else "open" if status.get("open") else "used up for a full debate today"
    yield reply.status_code == 200 and "open" in status, f"The status is known: {now}"


def debate(site: httpx.Client, topic: str) -> Iterator[Result]:
    """One real debate, from the start to the downloaded report."""
    started = _ask(site, "POST", "/api/debates", json={"topic": topic, "mode": "both"})
    if started.status_code != 201:
        again = " It may be running all the same: wait 10 minutes before you try again." if started.status_code >= 500 else ""
        yield False, f"The debate did not start: {_data(started).get('message', started.status_code)}{again}"
        return
    path, start, told, now = f"/api/debates/{started.json()['id']}", time.monotonic(), 0, {}
    yield True, f"The debate started: {str(site.base_url).rstrip('/')}/d/{started.json()['id']}"
    while time.monotonic() - start < DEBATE_SECONDS:
        now = _data(_ask(site, "GET", path)) or now
        for step, detail in now.get("steps", [])[told:]:
            told += 1
            yield True, f"{time.monotonic() - start:4.0f} s  {step}  {detail}"
        if now.get("status", "running") not in ("waiting", "running"):
            break
        time.sleep(POLL_SECONDS)
    done = now.get("status") == "done"
    yield done, f"It ended as: {now.get('status', 'unknown')} {now.get('message') or ''}".rstrip()
    if done:
        for side in ("pro", "con"):
            points = now["result"][side]
            supported = sum(any(s["fit"] == "direct" for s in p["support"]) for p in points)
            yield supported > 0, f"{side.upper()}: {supported} of {len(points)} points have a page that supports them"
        yield _ask(site, "GET", f"{path}/report.md").text.startswith("# Trial report"), "The report can be downloaded"


def main(arguments: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("address")
    parser.add_argument("--debate", action="store_true", help="also run one real debate (up to 34 AI calls)")
    given = parser.parse_args(arguments)
    address = httpx.URL(given.address)
    if address.scheme != "https" and not (address.scheme == "http" and address.host in ("127.0.0.1", "localhost")):
        raise SystemExit("The address must start with https://, so that nobody can read visitors' AI keys on their way.")
    failed = 0
    with httpx.Client(base_url=given.address, timeout=90) as site:
        def show(results: Iterator[Result]) -> None:
            nonlocal failed
            for ok, text in results:
                failed += not ok
                print("ok     " if ok else "FAILED ", text, flush=True)

        show(check(site))
        if given.debate and not failed:
            show(debate(site, TOPIC))
    print("Everything passed." if not failed else f"{failed} failed.")
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
