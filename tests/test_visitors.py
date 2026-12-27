"""What must hold before strangers use the engine: isolation from the owner's settings, and stopping quickly."""

import threading
import time

import pytest

from debate import config, retry, runner
from debate.agents import build_tool_agent, structured_method
from debate.config import get_llms
from debate.providers import SOURCES
from debate.report import render_markdown
from debate.retry import SideStop, Stopped, call_model
from debate.schemas import DebatePlan, Point, Ruling, Support, Turn, Verdict
from debate.usage import CallCounter
from tests.fakes import FAKE_TOOLS
from tests.test_cli import _worst_case
from tests.conftest import ADDRESS_SETTING
from tests.test_providers import CALLER, _fail, services  # noqa: F401

REAL_ADDRESSES = {name: source.address for name, source in SOURCES.items()}


@pytest.mark.parametrize("name", SOURCES)
def test_a_visitors_calls_ignore_the_owners_address_and_organisation(services, monkeypatch, name):
    assert REAL_ADDRESSES[name].startswith("https://")
    monkeypatch.setenv(ADDRESS_SETTING[name], "http://127.0.0.1:9")  # the owner's own proxy: nobody listens
    monkeypatch.setenv("OPENAI_ORG_ID", "org-OWNER")
    monkeypatch.setenv("OPENAI_PROJECT_ID", "proj-OWNER")
    monkeypatch.setenv("OPENAI_CUSTOM_HEADERS", "X-Own: OWNER-header")
    monkeypatch.setenv("ANTHROPIC_CUSTOM_HEADERS", "X-Own: OWNER-header")
    monkeypatch.setenv("GOOGLE_GENAI_USE_VERTEXAI", "true")
    _fail(get_llms(f"{name}:m", None, CALLER)[0])
    assert CALLER in services.seen[0]
    assert len(services.seen) == 1 and "OWNER" not in services.seen[0]


def test_a_visitors_answer_format_is_theirs(monkeypatch):
    monkeypatch.setenv("DEBATE_STRUCTURED_METHOD", "function_calling")
    assert structured_method(get_llms("openrouter:x/y", None, CALLER)[0]) is None
    main, roles = get_llms("openrouter:x/y", {"judge": "openrouter:x/z"}, CALLER, "json_schema")
    assert structured_method(main) == "json_schema"
    assert structured_method(roles["judge"]) is None  # only the main model was tested


@pytest.fixture
def run(openrouter, monkeypatch):
    real = runner.build_graph
    monkeypatch.setattr(runner, "build_graph", lambda **kw: real(tools=FAKE_TOOLS, **kw))
    monkeypatch.setenv("DEBATE_MODEL", "openrouter:main/model:free")
    openrouter.script = _worst_case
    return lambda **kw: runner.run("q", calls=CallCounter(), depth="quick", max_rounds=1, **kw)


def test_when_one_side_fails_the_other_stops_too(openrouter, run):
    """PRO is refused for good while CON is told to wait a minute and try again."""
    pro_failed = threading.Event()

    def script(request):
        text = str(request["messages"][0]["content"])
        if "You are the PRO" in text:
            pro_failed.set()
            return 400
        if "You are the CON" in text:
            pro_failed.wait(5)
            time.sleep(2)  # until PRO's refusal has arrived, also on a busy computer
            openrouter.headers = {"retry-after": "50"}
            return 429
        return _worst_case(request)

    openrouter.script = script
    with pytest.raises(Exception, match="slow down") as caught:
        run()
    assert not isinstance(caught.value, Stopped)  # the user sees the real reason
    assert sum("You are the CON" in str(r["messages"][0]["content"]) for r in openrouter.requests) == 1


def test_a_stopped_debate_makes_no_more_calls(openrouter, run):
    stop = threading.Event()
    with pytest.raises(Stopped):
        run(stop=stop, on_update=lambda node, update: stop.set())
    assert len(openrouter.requests) == 1  # only the framing, which had already been sent


def test_a_wait_ends_as_soon_as_the_debate_is_stopped(monkeypatch):
    monkeypatch.undo()  # the real waiting
    stop = threading.Event()
    threading.Timer(0.2, stop.set).start()

    class Busy(RuntimeError):
        status_code = 429

    class Model:
        def invoke(self, *args):
            raise Busy("slow down")

    done = threading.Event()

    def wait():
        with pytest.raises(Stopped):
            call_model(Model(), [], {"configurable": {"stop": stop}})
        done.set()

    threading.Thread(target=wait, daemon=True).start()
    assert done.wait(3)  # the wait it asked for was 5 seconds


def test_text_from_outside_cannot_break_the_report():
    bad = "<!-- hide | the rest [Read more](https://x.example) ![i](https://x.example/i.png)"
    link = "https://example.org/a_(b)|c d"
    point = Point(title=bad, detail=bad, evidence=bad, source_urls=[link, "javascript:alert(1)"], search_only_urls=[link],
                  support=[Support(url=link, fit="direct", passage=bad)], strength=5)
    verdict = Verdict(winner="tie", confidence=0.5, summary=bad, rulings=[Ruling(side="pro", title=bad, outcome="stands", weight=5, reason=bad)],
                      strongest_pro_point=bad, strongest_con_point=bad, key_uncertainties=[bad], next_steps=[bad])
    report = render_markdown({
        "question": bad, "mode": "both", "pro_points": [point], "con_points": [], "verdict": verdict, "gate_log": [bad],
        "plan": DebatePlan(kind="claim", proposition=bad, pro_label=bad, con_label=bad, criteria=["c"], pro_queries=[], con_queries=[]),
        "transcript": [Turn(side="pro", round=1, content=bad)], "fact_checks": [{"title": bad, "url": link, "text": ""}]})
    assert "<!--" not in report and link not in report
    assert "[Read more](" not in report and "![" not in report and "(javascript:" not in report
    assert report.count("(https://example.org/a_%28b%29%7Cc%20d)") == 3



def _limited(limiter):
    """A real chat model whose limiter is full, and a stop signal that comes while it waits."""
    from langchain_core.language_models.fake_chat_models import FakeListChatModel

    class Model(FakeListChatModel):
        def _call(self, *args, **kwargs):
            sent.append(1)
            return super()._call(*args, **kwargs)

    sent, stop, calls = [], threading.Event(), CallCounter()
    model = Model(responses=["hi"], rate_limiter=limiter)
    threading.Timer(0.3, stop.set).start()
    start = time.monotonic()
    with pytest.raises(Stopped):
        retry.call_model(model, "hello", {"configurable": {"stop": SideStop(stop)}, "callbacks": [calls]})
    return sent, calls.count, time.monotonic() - start


@pytest.mark.parametrize("source", ["openrouter", "google_genai"])
def test_waiting_for_the_speed_limit_ends_when_the_debate_is_stopped(source):
    limiter = config._speeds()[source]
    if source == "google_genai":
        for _ in range(limiter.calls):
            limiter.acquire()
    else:
        limiter.requests_per_second = 1 / 60  # the first call has to wait for a minute
    sent, counted, seconds = _limited(limiter)
    assert not sent and counted == 0 and seconds < 3


def test_a_stopped_debate_opens_no_more_pages():
    from langchain_core.messages import AIMessage, HumanMessage
    from langchain_core.tools import tool

    stop, opened = threading.Event(), []

    @tool
    def fetch_page(url: str) -> str:
        """Read."""
        opened.append(url)
        return "text"

    class Asks:
        def bind_tools(self, tools):
            return self

        def invoke(self, messages, config=None):
            stop.set()  # the time runs out while the model answers
            return AIMessage("", tool_calls=[{"name": "fetch_page", "args": {"url": "u"}, "id": "1"}])

    with pytest.raises(Stopped):
        build_tool_agent(Asks(), [fetch_page]).invoke({"messages": [HumanMessage("x")]}, {"configurable": {"stop": stop}})
    assert not opened
