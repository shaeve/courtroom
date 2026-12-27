"""Which tool calls count as evidence: fetched pages, search-only results, and neither."""

from types import SimpleNamespace

import pytest
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool

from debate import tools as real_tools
from debate import web
from debate.agents import build_tool_agent, run_agent, verify_sources
from debate.graph import _format_points, build_graph, run_debate
from debate.report import render_markdown
from debate.schemas import Point, PointList
from tests.fakes import FAKE_TOOLS, LINKED_URL, MADE_UP_URL, REAL_URL, SEARCH_ONLY_URL, BatchModel, ScriptedModel


def _point(*urls):
    return Point(title="t", detail="d", evidence="e", source_urls=list(urls), strength=5)


def _run(*calls, tools=FAKE_TOOLS, budget=10):
    return run_agent(build_tool_agent(BatchModel(calls=list(calls)), tools, budget), "system", "task")


def _classify(run, *urls):
    p = verify_sources([_point(*urls)], run.urls_fetched, run.urls_in_search)[0]
    return p.source_urls, p.search_only_urls


def test_fetched_url_is_verified():
    run = _run(("web_search", {"query": "q"}), ("fetch_page", {"url": REAL_URL}))
    assert _classify(run, REAL_URL) == ([REAL_URL], [])


def test_url_only_in_search_results_is_not_verified():
    run = _run(("web_search", {"query": "q"}), ("fetch_page", {"url": REAL_URL}))
    assert _classify(run, SEARCH_ONLY_URL) == ([], [SEARCH_ONLY_URL])


def test_link_inside_a_fetched_page_counts_as_neither():
    run = _run(("fetch_page", {"url": REAL_URL}))
    assert _classify(run, LINKED_URL) == ([], [])


def test_invented_url_whose_fetch_fails_counts_as_neither():
    run = _run(("fetch_page", {"url": MADE_UP_URL}))
    assert _classify(run, MADE_UP_URL) == ([], [])
    assert run.tools_used == []  # a failed fetch is not fact-checking
    assert run.tool_calls == 1  # but it did run


def test_search_result_whose_fetch_fails_stays_search_only():
    @tool(response_format="content_and_artifact")
    def fetch_page(url: str):
        """Always fails."""
        return "Cannot fetch: 403", {"ok": False, "urls": []}

    run = _run(("web_search", {"query": "q"}), ("fetch_page", {"url": REAL_URL}), tools=[FAKE_TOOLS[0], fetch_page])
    assert _classify(run, REAL_URL) == ([], [REAL_URL])
    assert run.tools_used == ["web_search"]


def test_unknown_tool_and_tool_without_a_record_count_for_nothing():
    @tool
    def plain(x: str) -> str:
        """Returns text only, with no success record."""
        return REAL_URL

    run = _run(("nope", {}), ("plain", {"x": "1"}), tools=[plain])
    assert run.tools_used == [] and not run.urls_fetched and not run.urls_in_search


def test_model_cannot_set_search_only_urls_itself():
    assert "search_only_urls" not in str(convert_to_openai_tool(PointList))
    claimed = _point().model_copy(update={"search_only_urls": [MADE_UP_URL]})
    assert verify_sources([claimed], set(), set())[0].search_only_urls == []


def test_judge_and_report_show_the_two_levels_separately():
    class SearchOnlyCiter(ScriptedModel):
        def _structured(self, schema, messages):
            result = super()._structured(schema, messages)
            if schema is PointList:
                result.points[1].source_urls = [SEARCH_ONLY_URL]
            if schema.__name__ == "Verdict":
                self.shared["judge_brief"] = messages[-1].content
            return result

    model = SearchOnlyCiter()
    state = run_debate("x", graph=build_graph(llm=model, tools=FAKE_TOOLS, depth="quick"), max_rounds=1)
    brief = model.shared["judge_brief"]
    assert f"VERIFIED sources (the page was read and a passage on it supports the point): {REAL_URL}" in brief
    assert f"SEARCH-ONLY sources (seen in results, page NOT read): {SEARCH_ONLY_URL}" in brief
    report = render_markdown(state)
    assert f"unverified<br>search only: [1]({SEARCH_ONLY_URL})" in report


def test_point_without_sources_is_labelled_for_the_judge():
    assert "NO VERIFIED SOURCE" in _format_points([_point()])


# ---------------------------------------------------------------- the real tools' success records (no network)

def _artifact(tool_, **args):
    return tool_.invoke({"name": tool_.name, "args": args, "id": "1", "type": "tool_call"}).artifact


def test_real_fetch_page_reports_success_and_failure(monkeypatch):
    monkeypatch.delenv("FIRECRAWL_API_KEY", raising=False)
    monkeypatch.setattr(real_tools, "validate_public_url", lambda url: None)
    monkeypatch.setattr(web, "_get_page", lambda url: (f"Body. See {LINKED_URL}", False))
    record = _artifact(real_tools.fetch_page, url=REAL_URL)
    assert (record["ok"], record["urls"]) == (True, [REAL_URL])
    monkeypatch.setattr(web, "_get_page", lambda url: ("   ", False))
    assert _artifact(real_tools.fetch_page, url=REAL_URL) == {"ok": False, "urls": []}

    def boom(url):
        raise RuntimeError("404")

    monkeypatch.setattr(web, "_get_page", boom)
    assert _artifact(real_tools.fetch_page, url=REAL_URL) == {"ok": False, "urls": []}


def test_real_fetch_page_reports_blocked_url_as_failure():
    assert _artifact(real_tools.fetch_page, url="http://127.0.0.1/") == {"ok": False, "urls": []}


@pytest.mark.parametrize(
    "results, expected",
    [([{"title": "T", "href": REAL_URL, "body": f"snippet {LINKED_URL}"}], {"ok": True, "urls": [REAL_URL]}),
     ([], {"ok": True, "urls": []}), (None, {"ok": False, "urls": []})],
)
def test_real_web_search_reports_result_urls_only(monkeypatch, results, expected):
    def text(query, max_results):
        if results is None:
            raise RuntimeError("rate limited")
        return results

    monkeypatch.setattr("ddgs.DDGS", lambda: SimpleNamespace(text=text))
    assert _artifact(real_tools.web_search, query="q") == expected


def test_real_calculator_reports_success_and_failure():
    assert _artifact(real_tools.calculator, expression="1 + 1")["ok"] is True
    assert _artifact(real_tools.calculator, expression="1 / 0")["ok"] is False
