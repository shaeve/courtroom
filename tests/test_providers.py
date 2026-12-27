"""Choosing the AI source, model and key. Every real client talks to a fake API on this machine."""

import json
import socket
import threading
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

import pytest

from debate import runner
from debate.config import get_llm
from debate.errors import explain
from debate.providers import SOURCES
from debate.retry import is_busy, is_used_up, wait_before_retry
from debate.speed import PerMinute
from debate.usage import CallCounter
from tests.conftest import point_to
from tests.fakes import FAKE_TOOLS
from tests.test_cli import _worst_case

OWNER, CALLER = "owner-secret-key-1", "caller-secret-key-2"



@pytest.fixture
def services(monkeypatch):
    """All sources answer `status` from one local server, and the owner has a key for each of them."""
    api = SimpleNamespace(status=503, seen=[], message="unavailable", headers={})

    class FakeAPI(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["content-length"]))
            api.seen.append(f"{self.path}\n{self.headers}")
            body = json.dumps({"error": {"code": api.status, "message": api.message, "status": "X"}}).encode()
            self.send_response(api.status)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(body)))
            for name, value in api.headers.items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeAPI)
    threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
    monkeypatch.setattr("debate.config.SPEEDS", {})
    for name, source in list(SOURCES.items()):
        point_to(monkeypatch, name, f"http://127.0.0.1:{server.server_port}")
        monkeypatch.setenv(source.key_setting, OWNER)
    yield api
    server.shutdown()
    server.server_close()


def _fail(model) -> Exception:
    with pytest.raises(Exception) as caught:
        model.invoke("hello")
    return caught.value


@pytest.mark.parametrize("name", SOURCES)
def test_every_source_sends_the_callers_key_and_not_the_owners(services, name):
    _fail(get_llm(f"{name}:some-model", api_key=CALLER))
    assert CALLER in services.seen[0] and OWNER not in services.seen[0]
    services.seen.clear()
    _fail(get_llm(f"{name}:some-model"))
    assert OWNER in services.seen[0]


@pytest.mark.parametrize("status", [429, 503])  # Google's client wraps these two differently
@pytest.mark.parametrize("name", SOURCES)
def test_no_source_retries_behind_our_back(services, name, status):
    services.status = status
    error = _fail(get_llm(f"{name}:some-model", api_key=CALLER))
    assert len(services.seen) == 1
    assert is_busy(error)  # so our own, counted, retries take over


@pytest.mark.parametrize("name", SOURCES)
def test_a_callers_key_is_hidden_in_errors(services, name):
    services.status, services.message = 401, f"bad key {CALLER}"
    error = _fail(get_llm(f"{name}:some-model", api_key=CALLER))
    assert not is_busy(error)
    text = explain(error, secrets=[CALLER])
    assert CALLER not in text and "[hidden]" in text


@pytest.mark.parametrize("name", SOURCES)
def test_a_missing_key_names_the_setting(monkeypatch, name):
    monkeypatch.delenv(SOURCES[name].key_setting, raising=False)
    with pytest.raises(ValueError, match=SOURCES[name].key_setting):
        get_llm(f"{name}:some-model")


@pytest.mark.parametrize("spec", ["nowhere:model", "some-model", "openrouter:"])
def test_an_unknown_source_lists_the_known_ones(spec):
    with pytest.raises(ValueError, match="openrouter, groq, google_genai, anthropic, openai"):
        get_llm(spec)


def test_only_a_tested_source_says_so():
    assert [name for name, source in SOURCES.items() if source.tested] == ["openrouter", "google_genai"]
    assert SOURCES["google_genai"].suggested == ("gemini-3.5-flash-lite",)  # the fast one of the two that passed
    assert all(source.suggested == () for source in SOURCES.values() if not source.tested)


@pytest.fixture
def run(openrouter, monkeypatch):
    real = runner.build_graph
    monkeypatch.setattr(runner, "build_graph", lambda **kw: real(tools=FAKE_TOOLS, **kw))
    openrouter.script = _worst_case
    return lambda **kw: runner.run("q", calls=CallCounter(), depth="quick", max_rounds=1, **kw)


def test_a_callers_key_is_not_in_state_or_checkpoints(openrouter, run, monkeypatch):
    savers = []
    make = runner.build_graph
    monkeypatch.setattr(runner, "build_graph", lambda **kw: savers.append(g := make(**kw)) or g)
    result = run(spec="openrouter:x/y", api_key=CALLER)
    saver = savers[0].checkpointer
    assert result.state["verdict"] and saver.blobs
    assert CALLER not in repr(result.state) + repr(dict(saver.storage)) + repr(dict(saver.blobs)) + repr(dict(saver.writes))


def test_two_runs_with_different_keys_do_not_mix(openrouter, run):
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda n: run(spec=f"openrouter:model/{n}", api_key=f"key-number-{n}"), (1, 2)))
    assert set(openrouter.keys) == {("model/1", "Bearer key-number-1"), ("model/2", "Bearer key-number-2")}


def test_a_callers_run_never_falls_back_to_the_owners_models(openrouter, run, monkeypatch):
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", "openrouter:owner/backup")
    monkeypatch.setenv("DEBATE_MODERATOR_MODEL", "openrouter:owner/moderator")
    openrouter.script = lambda request: 429
    with pytest.raises(Exception, match="slow down"):
        run(spec="openrouter:x/y", api_key=CALLER)
    assert set(openrouter.keys) == {("x/y", f"Bearer {CALLER}")}


@pytest.mark.parametrize("half", [{"spec": "openrouter:x/y"}, {"api_key": CALLER}])
def test_a_caller_must_bring_both_a_model_and_a_key(openrouter, run, half):
    with pytest.raises(ValueError, match="both"):
        run(**half)
    assert openrouter.requests == []


@pytest.mark.parametrize("name", SOURCES)
def test_a_lost_connection_is_tried_again(monkeypatch, name):
    with socket.socket() as unused:
        unused.bind(("127.0.0.1", 0))
        port = unused.getsockname()[1]
    point_to(monkeypatch, name, f"http://127.0.0.1:{port}")
    assert is_busy(_fail(get_llm(f"{name}:some-model", api_key=CALLER)))


@pytest.mark.parametrize("name", SOURCES)
def test_an_overloaded_service_is_tried_again(services, name):
    services.status = 529  # Claude's own "Overloaded" status
    assert is_busy(_fail(get_llm(f"{name}:some-model", api_key=CALLER)))


@pytest.mark.parametrize("name", SOURCES)
def test_the_requested_wait_is_found_for_every_source(services, name):
    services.status, services.headers = 429, {"retry-after": "34"}
    assert wait_before_retry(_fail(get_llm(f"{name}:some-model", api_key=CALLER)), 0) == 34


def test_geminis_requested_wait_is_read_from_its_message(services):
    services.status, services.message = 429, "Quota exceeded. 'retryDelay': '34s'"
    assert wait_before_retry(_fail(get_llm("google_genai:some-model", api_key=CALLER)), 0) == 34


@pytest.mark.parametrize("name, message", [
    ("google_genai", "GenerateRequestsPerDayPerProjectPerModel-FreeTier"), ("openai", "insufficient_quota")])
def test_a_used_up_allowance_is_not_tried_again(services, name, message):
    services.status, services.message = 429, message
    error = _fail(get_llm(f"{name}:some-model", api_key=CALLER))
    assert not is_busy(error) and is_used_up(error)
    services.message = "slow down"
    error = _fail(get_llm(f"{name}:some-model", api_key=CALLER))
    assert is_busy(error) and not is_used_up(error)


@pytest.mark.parametrize("name", [name for name in SOURCES if name != "google_genai"])  # Google answers 400 with its own text
def test_a_wrong_key_names_the_real_setting(services, name):
    services.status = 401
    error = _fail(get_llm(f"{name}:some-model"))
    assert f"Is {SOURCES[name].key_setting} in .env correct?" in explain(error)
    assert ".env" not in explain(error, secrets=[CALLER])  # a caller cannot change the owner's file


def test_a_burst_is_allowed_but_never_more_than_the_minute_holds(monkeypatch):
    clock, sent = [0.0], []
    monkeypatch.setattr("debate.speed.now", lambda: clock[0])
    monkeypatch.setattr("debate.speed.sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds))
    speed = PerMinute(14)
    for _ in range(56):  # four full minutes, more than three debates need
        assert speed.acquire()
        sent.append(clock[0])
    assert sent[13] == 0  # one debate's calls need not wait
    assert all(later - first > 60 for first, later in zip(sent, sent[14:]))  # no minute holds a 15th
    assert sent[-1] < 200
    assert not speed.acquire(blocking=False)


def test_many_threads_share_the_minute(monkeypatch):
    speed = PerMinute(14)
    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(lambda _: speed.acquire(blocking=False), range(50))) == 14


def test_all_debates_on_the_owners_gemini_key_share_one_speed_limit(monkeypatch):
    """Google's free tier refused three debates at once: 15 calls a minute."""
    monkeypatch.setenv("GOOGLE_API_KEY", "placeholder")
    spec = "google_genai:gemini-3.5-flash-lite"
    one, two = get_llm(spec), get_llm(spec)
    assert one.rate_limiter is two.rate_limiter and one.rate_limiter.calls < 15
    theirs = get_llm(spec, api_key=CALLER)
    assert theirs.rate_limiter and theirs.rate_limiter is not one.rate_limiter


def test_no_credit_left_counts_as_used_up_so_the_backup_can_take_over(services):
    services.status, services.message = 402, "Insufficient credits"
    error = _fail(get_llm("openrouter:some-model"))
    assert is_used_up(error) and not is_busy(error)


@pytest.mark.parametrize("shown", ["sk-proj-****WXYZ", "sk-proj-********************WXYZ", "sk-ab...WXYZ", "gsk_ab***yz", "****WXYZ", "AIzaSy\u2026WXYZ"])
def test_a_partly_hidden_key_is_hidden_completely(shown):
    text = explain(RuntimeError(f"Incorrect API key provided: {shown}. See the docs ... or ask."))
    assert "WXYZ" not in text and "yz" not in text and "[hidden]" in text and text.endswith("See the docs ... or ask.")
