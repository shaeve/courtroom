"""Found in the first live trial: 7 of 10 points cited pages that nobody had opened, so nothing could support them."""

import time

import pytest

from debate import sources
from debate.graph import build_graph, run_debate
from debate.runner import SPARE_CALLS, worst_case_calls
from debate.schemas import LinkCheck, LinkChecks, Point, PointList
from debate.sources import MAX_EXTRA_PAGES, open_cited, with_opened
from debate.usage import CallCounter
from tests.fakes import FAKE_TOOLS, MADE_UP_URL, REAL_URL, SEARCH_ONLY_URL, ScriptedModel


def _point(strength=5, opened=(), seen=()):
    return Point(title="t", detail="d", evidence="e", source_urls=list(opened), search_only_urls=list(seen), strength=strength)


def _pages(*names):
    return [f"https://{name}.example" for name in names]


class CitesSearchResult(ScriptedModel):
    """Every point cites a page that was only seen in the search results, and an invented one."""

    cites: list = [SEARCH_ONLY_URL, MADE_UP_URL]
    fit: str = "direct"

    def _structured(self, schema, messages):
        if schema is PointList:
            return PointList(points=[Point(title="Same title", detail="d", evidence="e", source_urls=self.cites, strength=5)])
        if schema is LinkChecks:
            self.shared.setdefault("checks", []).append(messages[-1].content)
            if self.fit != "direct":
                return LinkChecks(checks=[LinkCheck(point=1, page=1, passage="", about="", fit=self.fit)])
        return super()._structured(schema, messages)


def _run(model, read, callbacks=None):
    return run_debate("x", graph=build_graph(model, tools=FAKE_TOOLS, depth="quick", page_reader=read), max_rounds=1, callbacks=callbacks)


def test_a_cited_page_that_nobody_opened_is_opened_and_checked():
    asked = []

    def read(url):
        asked.append(url)
        return "Hot water does nothing at all against the flu virus.\nMore text."

    point = _run(CitesSearchResult(), read)["pro_points"][0]
    assert point.source_urls == [SEARCH_ONLY_URL] and point.search_only_urls == []
    assert [(s.fit, s.origin, s.passage) for s in point.support] == [("direct", "opened", "Hot water does nothing at all against the flu virus.")]
    assert asked == [SEARCH_ONLY_URL] * 2  # once for each side, and never the invented address


def test_an_opened_page_that_says_something_else_gives_no_support():
    point = _run(CitesSearchResult(fit="none"), lambda url: "Something else entirely.")["pro_points"][0]
    assert point.source_urls == point.search_only_urls == [] and point.support == []


def test_a_page_that_fails_changes_nothing():
    def read(url):
        raise ValueError("403")

    state = _run(CitesSearchResult(), read)
    assert state["verdict"] and state["pro_points"][0].search_only_urls == [SEARCH_ONLY_URL] and not state["pro_points"][0].source_urls


def test_a_page_that_takes_too_long_is_left_out(monkeypatch):
    monkeypatch.setattr(sources, "EXTRA_SECONDS", 0.2)
    slow, quick = _pages("slow", "quick")
    began = time.monotonic()
    found = open_cited([_point(seen=[slow]), _point(seen=[quick])], lambda url: time.sleep(3) or "late" if url == slow else "in time")
    assert found == {quick: "in time"} and time.monotonic() - began < 2


def test_at_most_four_pages_are_opened_for_a_side_strongest_points_first():
    a, b, c, d, e, f = _pages(*"abcdef")
    points = [_point(3, seen=[a, b]), _point(9, seen=[c, d]), _point(6, seen=[c, e, f])]
    assert MAX_EXTRA_PAGES == 4 and list(open_cited(points, lambda url: "text")) == [c, a, d, e]  # each point's first page, then second ones


def test_a_point_that_has_an_opened_page_needs_no_other():
    a, b = _pages("a", "b")
    assert open_cited([_point(opened=[a], seen=[b])], lambda url: pytest.fail("opened")) == {}


def test_only_what_the_check_can_use_is_kept():
    a, b = _pages("a", "b")
    assert open_cited([_point(seen=[a, b])], lambda url: "x" * 9000 if url == a else "  ") == {a: "x" * 8000}


def test_an_opened_page_moves_to_the_read_ones():
    a, b = _pages("a", "b")
    point = with_opened([_point(seen=[a + "/", b])], {a: "text"})[0]
    assert (point.source_urls, point.search_only_urls) == ([a + "/"], [b])


def test_a_private_address_is_refused_before_any_reader_sees_it(monkeypatch):
    monkeypatch.setattr(sources.web, "read_page", lambda url: pytest.fail("read"))
    with pytest.raises(ValueError):
        sources.read_public("http://127.0.0.1/secret")


def test_opening_pages_uses_no_ai_call():
    counts = []
    for read in (None, lambda url: "Hot water does nothing at all against the flu virus."):
        calls = CallCounter()
        _run(CitesSearchResult(), read, [calls])
        counts.append(calls.count)
    assert counts[0] == counts[1]


def test_the_worst_case_number_of_calls_is_unchanged():
    assert worst_case_calls("quick", "both", 1) == 28 and worst_case_calls("quick", "both", 1) + SPARE_CALLS == 34
