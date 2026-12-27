"""Does a linked page support its point? A model names a passage, and this code finds it on the page, or drops the link."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Collection

from debate.schemas import LinkChecks, Point, Support

MIN_LETTERS, MIN_WORDS, MIN_SIGNS = 15, 5, 8  # one of these must be reached: "Rating: False" alone says too little
MAX_PASSAGE = 600  # characters: a whole page is not a passage
CONTEXT = 300  # how far the shown text may grow on each side to complete a sentence

# Scripts that write without spaces, where each character counts as a word: Thai, Lao, Burmese, Khmer, Japanese, Chinese.
_NO_SPACES = r"\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff"
# \w leaves out the signs that Indian languages, Arabic and accents add to a letter.
_SIGNS = "".join(re.escape(c) for c in map(chr, range(0x300, 0xD800)) if unicodedata.category(c)[0] == "M")
_INVISIBLE = "\u00ad\u200b\u200c\u200d\u2060\ufeff"  # soft hyphens and the like, inside words
_TOKEN = re.compile(
    r"(?P<skip>\[\d{1,3}\]|\]\((?:[^()\s]|\([^()\s]*\))*\))"  # a footnote number, or the address of a Markdown link
    r"|(?<!\w)[-\u2212]?\d+(?:[.,]\d+)*|\d+(?:[.,]\d+)*"  # a number with its sign, thousands and decimals
    rf"|[{_NO_SPACES}]|(?:[^\W_{_NO_SPACES}]|[{_SIGNS}{_INVISIBLE}])+")
# Left out when comparing: invisible characters, and the vowel marks that Arabic may or may not write.
_IGNORED = re.compile(f"[{_INVISIBLE}\u0640\u064b-\u065f\u0670]")
_SENTENCE_END = re.compile(r"[.!?](?=\s)|[\u3002\uff01\uff1f\u0964]|\n\s*\n")
_ABBREVIATION = re.compile(
    r"(?:\b(?:dr|mr|mrs|ms|prof|st|no|nos|vs|etc|inc|ltd|co|corp|jr|sr|gen|sen|rep|gov|lt|col|capt|rev|hon|dept|est|approx|fig|al"
    r"|jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec)|\b[^\W\d_])$", re.I)


def _tokens(text: str) -> list[tuple[str, int, int]]:
    """Each word with its place. Case, punctuation, spaces and line breaks do not matter; every word and number does."""
    found = []
    for m in _TOKEN.finditer(text):
        word = _IGNORED.sub("", unicodedata.normalize("NFKC", m[0]).casefold())
        if word[:1].isdigit() or word[:1] in "-\u2212":
            word = re.sub(r",(?=\d{3}(?!\d))", "", word).replace("\u2212", "-")
        if word and not m["skip"]:
            found.append((word, m.start(), m.end()))
    return found


def _sentence_ends(page: str, start: int, stop: int) -> list[int]:
    """Where sentences end. In doubt they go on: showing too much is safe, and losing "It is not true that" is not."""
    ends = []
    for m in _SENTENCE_END.finditer(page, start, stop):
        rest = page[m.end():m.end() + 20].lstrip()
        if m[0] != "." or not (_ABBREVIATION.search(page[max(0, m.start() - 12):m.start()]) or rest[:1].islower()):
            ends.append(m.end())
    return ends


def _long_enough(words: list[str]) -> bool:
    signs = sum(bool(re.match(f"[{_NO_SPACES}]", word)) for word in words)
    return signs >= MIN_SIGNS or len(words) - signs >= MIN_WORDS or sum(map(len, words)) >= MIN_LETTERS


def find_passage(passage: str, page: str) -> str | None:
    """The whole sentence(s) of the page that hold this passage, or None if it is not there word for word.

    The page's own text is returned, not the model's, and complete sentences: half of "It is not true that ..."
    would say the opposite. A very long sentence is cut, which "\u2026" shows.
    """
    wanted = [word for word, _, _ in _tokens(passage)]
    if len(passage) > MAX_PASSAGE or not _long_enough(wanted):
        return None
    found = _tokens(page)
    words = [word for word, _, _ in found]
    size = len(wanted)
    at = next((i for i in range(len(words) - size + 1) if words[i:i + size] == wanted
               and found[i + size - 1][2] - found[i][1] <= 2 * MAX_PASSAGE), None)
    if at is None:
        return None
    start, end = found[at][1], found[at + size - 1][2]
    near = [(a, b) for _, a, b in found if a >= start - CONTEXT and b <= end + CONTEXT]  # whole words only
    before, after = _sentence_ends(page, near[0][0], start), _sentence_ends(page, end, near[-1][1] + 2)
    first, last = before[-1] if before else near[0][0], after[0] if after else near[-1][1]
    shown = " ".join(page[first:last].split())
    if not before and near[0][0] != found[0][1]:
        shown = "\u2026 " + shown
    if not after and (near[-1][1] != found[-1][2] or page.endswith("\u2026")):  # a page we cut ends with it: see web.clip
        shown += " \u2026"
    return shown


def _bare(url: str) -> str:
    return url.strip().rstrip("/")


def apply_checks(points: list[Point], urls: list[str], pages: dict[str, str], checks: LinkChecks,
                 extra: Collection[str] = ()) -> list[Point]:
    """Keep the links whose passage is really on the page. `urls` are the pages in the order they were numbered, from 1.

    "direct" stays in source_urls with its passage; "related" is listed only in `support`; the rest goes. A link the
    checker said nothing about stays in source_urls without a passage, which means "not checked". `extra` are the pages
    that the program opened, not the researcher.
    """
    opened = {_bare(url) for url in extra}
    answers = {}
    for check in checks.checks:
        if 1 <= check.page <= len(urls):
            answers.setdefault((check.point, urls[check.page - 1]), []).append(check)
    result = []
    for number, point in enumerate(points, 1):
        kept, support = [], []
        for url in point.source_urls:
            if (number, url) not in answers:
                kept.append(url)
                continue
            for check in answers[number, url]:
                passage = find_passage(check.passage, pages[url]) if check.fit != "none" else None
                if passage:
                    origin = "opened" if _bare(url) in opened else "cited"
                    support.append(Support(url=url, fit=check.fit, passage=passage, origin=origin))
                    if check.fit == "direct":
                        kept.append(url)
                    break
        cited = {_bare(url) for url in point.source_urls}
        for (asked, url), found in answers.items():  # a page the point did not name counts only with real, direct proof
            if asked == number and _bare(url) not in cited:
                passage = next((p for c in found if c.fit == "direct" and (p := find_passage(c.passage, pages[url]))), None)
                if passage:
                    kept.append(url)
                    support.append(Support(url=url, fit="direct", passage=passage, origin="other"))
        result.append(point.model_copy(update={"source_urls": kept, "support": support}))
    return result


_BULLET = r"(?:[*\u2022\u25aa\u25e6\u2013-]|\d{1,2}[.)])[ \t]+"


def own_quotes(points: list[Point], checks: LinkChecks, page: int, text: str) -> list[Point]:
    """Give each point the sentence of the user's own text it relies on. The text was number `page` in the request.

    A new bullet ends a sentence. Another line break does not: text copied from a PDF breaks anywhere, and half a sentence
    can say the opposite.
    """
    spaced = re.sub(rf"\n(?=[ \t]*{_BULLET})", "\n\n", text) + "\n"  # the last sentence needs an end too
    quotes: dict[int, str] = {}
    for check in checks.checks:
        if check.page == page and check.fit == "direct" and check.point not in quotes:
            if found := find_passage(check.passage, spaced):
                quotes[check.point] = re.sub(rf"^{_BULLET}", "", found)
    return [p.model_copy(update={"own_text": quotes.get(n, "")}) for n, p in enumerate(points, 1)]
