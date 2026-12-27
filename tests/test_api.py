"""The web API: who may start a debate, and what a stranger can and cannot do."""

import logging
import os
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from web import __main__ as site_main
from web import app as app_module
from web.app import create_app
from web.jobs import Busy, NoCallsLeft
from web.store import Store

ROOT = Path(__file__).parent.parent

KEY = "visitor-secret-key-1"
AI = {"source": "groq", "model": "some/model", "key": KEY, "roles": {"judge": "other/model"}, "answer_format": "json_schema"}


class FakeJobs:
    def __init__(self):
        self.requests, self.error, self.left, self.busy, self.backup = [], None, 50, False, False
        self.places, self.active = {}, False

    def start(self, request):
        if self.error:
            raise self.error
        self.requests.append(request)
        return self.store.create(request.topic, request.mode, 0, 0)

    def status(self):
        return self.left, self.busy

    def backup_ready(self):
        return self.backup

    def place(self, debate_id):
        return self.places.get(debate_id)

    def waiting(self):
        return len(self.places)

    def working(self):
        return self.active

    def shutdown(self):
        pass


@pytest.fixture
def site(tmp_path):
    jobs = FakeJobs()
    jobs.store = Store(f"sqlite:///{tmp_path}/site.db")
    client = TestClient(create_app(jobs.store, jobs))
    client.jobs = jobs
    return client


def _start(site, **changes):
    return site.post("/api/debates", json={"topic": "Is it true?", "mode": "both"} | changes)


def test_anyone_can_start_a_debate(site):
    reply = _start(site, topic="  Is it\n true? ")
    assert reply.status_code == 201
    debate = site.get(f"/api/debates/{reply.json()['id']}").json()
    assert (debate["topic"], debate["status"], debate["steps"]) == ("Is it true?", "running", [])
    assert site.jobs.requests[0].ai is None


@pytest.mark.parametrize("changes", [
    {"topic": ""}, {"topic": "   "}, {"topic": "x" * 2001}, {"mode": "all"}, {"depth": "deep"}, {"max_rounds": 9},
    {"ai": AI | {"source": "nowhere"}}, {"ai": AI | {"key": ""}}, {"ai": AI | {"model": ""}}, {"ai": AI | {"roles": {"boss": "x"}}},
    {"ai": AI | {"key": "line\nbreak"}}, {"ai": AI | {"key": "k\u00e9y-123456"}}, {"ai": AI | {"answer_format": "odd"}}])
def test_bad_input_is_refused_without_repeating_it(site, changes):
    reply = _start(site, **changes)
    assert reply.status_code == 422 and site.jobs.requests == []
    assert KEY not in reply.text and set(reply.json()) == {"message"}


def test_a_visitors_ai_reaches_the_debate(site):
    assert _start(site, ai=AI).status_code == 201
    ai = site.jobs.requests[0].ai
    assert (ai.spec, ai.key, ai.roles, ai.answer_format) == ("groq:some/model", KEY, {"judge": "groq:other/model"}, "json_schema")


@pytest.mark.parametrize("link", ["https://www.instagram.com/p/abc/", "instagram.com/reel/xyz", " https://instagr.am/p/1 "])
def test_an_instagram_link_asks_for_the_text(site, link):
    reply = _start(site, topic=link)
    assert reply.status_code == 422 and "Paste the text of the post" in reply.json()["message"]
    assert _start(site, topic=f"This post says onions cure flu {link}").status_code == 201


@pytest.mark.parametrize("error, status, words", [(Busy(), 409, "line is full"), (NoCallsLeft(5), 429, "used up")])
def test_busy_and_used_up_are_explained(site, error, status, words):
    site.jobs.error = error
    reply = _start(site)
    assert reply.status_code == status and words in reply.json()["message"]


def test_a_waiting_trial_says_its_place(site):
    one = site.jobs.store.create("x", "both", 0, 50, "waiting")
    site.jobs.places[one] = 2
    reply = site.get(f"/api/debates/{one}").json()
    assert (reply["status"], reply["place"]) == ("waiting", 2)
    assert site.get("/api/status").json()["waiting"] == 1
    assert site.get(f"/api/debates/{_start(site).json()['id']}").json()["place"] is None


def test_the_site_is_open_while_running_trials_may_give_calls_back(site):
    site.jobs.left, site.jobs.active = 0, True
    status = site.get("/api/status").json()
    assert status["open"] and status["one_sided"]


def test_an_unknown_debate_is_not_found(site):
    for path in ("/api/debates/nope", "/api/debates/nope/report.md"):
        assert site.get(path).status_code == 404


def test_the_report_can_be_downloaded_when_it_is_ready(site):
    debate_id = _start(site).json()["id"]
    assert site.get(f"/api/debates/{debate_id}/report.md").status_code == 404
    site.jobs.store.finish(debate_id, {"pro": []}, "# Report \u20b9", 0)
    reply = site.get(f"/api/debates/{debate_id}/report.md")
    assert reply.text == "# Report \u20b9" and "attachment" in reply.headers["content-disposition"]
    assert reply.headers["content-type"].startswith("text/markdown")
    assert site.get(f"/api/debates/{debate_id}").json()["result"] == {"pro": []}


def test_status_says_whether_free_debates_are_open(site):
    status = site.get("/api/status").json()
    assert status["open"] and not status["busy"] and status["resets_at"].endswith("00:00:00+00:00")
    for left, full, one_sided in ((34, True, True), (33, False, True), (21, False, True), (20, False, False)):
        site.jobs.left = left
        status = site.get("/api/status").json()
        assert (status["open"], status["one_sided"]) == (full, one_sided)
    site.jobs.backup = True
    status = site.get("/api/status").json()
    assert status["open"] and status["one_sided"]


def test_a_full_debate_that_does_not_fit_suggests_a_one_sided_one(site):
    site.jobs.error = NoCallsLeft(25)
    assert "Pros only" in _start(site).json()["message"]
    assert "Pros only" not in _start(site, mode="pros").json()["message"]


def test_sources_are_listed_with_what_was_really_tested(site):
    sources = {s["id"]: s for s in site.get("/api/sources").json()}
    assert list(sources) == ["openrouter", "groq", "google_genai", "anthropic", "openai"]
    assert sources["openrouter"]["tested"] and not sources["groq"]["tested"] and sources["groq"]["label"] == "Groq"


def test_the_model_check_uses_only_the_visitors_key(site, monkeypatch):
    seen = []
    monkeypatch.setattr(app_module, "get_llms", lambda *args: seen.append(args) or ("model", {}))
    monkeypatch.setattr(app_module, "check_model", lambda llm, secrets, stop: {
        "tools": True, "function_calling": False, "json_schema": True, "calls": 3, "errors": ["no"]})
    assert site.post("/api/check", json={}).status_code == 422
    reply = site.post("/api/check", json={"ai": AI}).json()
    assert reply == {"ok": True, "answer_format": "json_schema", "calls": 3, "errors": ["no"]}
    assert seen == [("groq:some/model", None, KEY)]


def test_a_long_topic_is_accepted_whole(site):
    text = ("word " * 400).strip()
    assert _start(site, topic=text).status_code == 201 and site.jobs.requests[0].topic == text


def test_a_long_topic_keeps_its_lines(site):
    text = "My  project \r\n\n\n\n* one\n*   two\n" + "word " * 80
    assert _start(site, topic=text).status_code == 201
    assert site.jobs.requests[0].topic == "My project\n\n* one\n* two\n" + ("word " * 80).strip()


@pytest.mark.parametrize("size, status", [(9_000, 422), (11_000, 413)])
def test_large_requests_are_refused(site, size, status):
    assert _start(site, topic="x" * size).status_code == status


def test_a_large_request_without_a_stated_size_is_refused_too(site):
    def parts():
        for _ in range(20):
            yield b" " * 1000

    assert site.post("/api/debates", content=parts(), headers={"content-type": "application/json"}).status_code == 413


def test_every_reply_has_the_security_headers(site):
    for path in ("/", "/api/status", "/nothing-here", "/api/debates/nope"):
        headers = site.get(path).headers
        policy = headers["content-security-policy"]
        assert "default-src 'none'" in policy and "script-src 'self'" in policy and "unsafe" not in policy
        assert headers["x-content-type-options"] == "nosniff" and headers["referrer-policy"] == "no-referrer"
        assert "frame-ancestors 'none'" in policy
    assert site.get("/api/status").headers["cache-control"] == "no-store"


def test_the_documentation_pages_are_off(site):
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert site.get(path).status_code == 404


def test_neither_key_nor_topic_is_logged(site, caplog):
    caplog.set_level(logging.DEBUG)
    _start(site, topic="private topic", ai=AI)
    _start(site, topic="private topic", ai=AI | {"source": "nowhere"})
    assert KEY not in caplog.text and "private topic" not in caplog.text


def test_health(site):
    assert site.get("/health").json() == {"ok": True}


def test_a_database_failure_is_explained(site, monkeypatch):
    def broken(*args):
        raise OperationalError("SELECT", {}, Exception("down"))

    monkeypatch.setattr(site.jobs.store, "get", broken)
    reply = site.get("/api/debates/x")
    assert reply.status_code == 503 and "storage" in reply.json()["message"] and "content-security-policy" in reply.headers


@pytest.mark.parametrize("path", ["/", "/health"])
def test_a_host_may_check_with_head(site, path):
    assert site.head(path).status_code == 200


class _KeyReply:
    def __init__(self, data):
        self._data = data

    def raise_for_status(self):
        return self

    def json(self):
        return self._data


@pytest.mark.parametrize("data, left", [({"data": {"free_model_daily_requests": {"remaining": 7}}}, 7), ({"data": {}}, None)])
def test_openrouters_own_count_is_asked_for_free_models_only(monkeypatch, data, left):
    asked = []
    monkeypatch.setenv("OPENROUTER_API_KEY", "sample")
    monkeypatch.setattr(site_main.httpx, "get", lambda *a, **k: asked.append(a) or _KeyReply(data))
    monkeypatch.setenv("DEBATE_MODEL", "openrouter:a/b:free")
    allowance = site_main.OpenRouterAllowance()
    assert allowance() == allowance() == left and len(asked) == 1  # the answer is kept for a while
    monkeypatch.setenv("DEBATE_MODEL", "openrouter:a/paid")
    assert allowance() is None


def test_an_unexpected_error_has_our_message_and_headers(site, caplog):
    site.jobs.error = RuntimeError(f"unexpected {KEY}")
    reply = _start(site, ai=AI)
    assert reply.status_code == 500 and "went wrong" in reply.json()["message"] and "content-security-policy" in reply.headers
    assert "RuntimeError" in caplog.text and KEY not in caplog.text


HOSTED = {"SITE_HOSTED": "1", "DATABASE_URL": "postgresql://u:PRIVATE@127.0.0.1:1/d", "OPENROUTER_API_KEY": "sample"}


@pytest.fixture
def started(monkeypatch, tmp_path):
    """Runs the real start with these settings and returns what the server was given."""
    monkeypatch.chdir(tmp_path)  # the default database is a file in the current folder
    def start(**env):
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        given = {}
        monkeypatch.setattr(site_main, "Store", lambda url: given.update(url=url) or Store(url))
        monkeypatch.setattr(site_main.uvicorn, "run", lambda app, **options: given.update(options, app=app))
        site_main.main()
        return given

    monkeypatch.setenv("LANGSMITH_TRACING", "false")  # so that what main() changes is put back afterwards
    monkeypatch.setenv("LANGSMITH_TRACING_V2", "false")
    return start


def test_a_hosted_site_starts_with_all_its_settings(started):
    given = started(**HOSTED, HOST="0.0.0.0", PORT="10000")
    assert (given["url"], given["host"], given["port"], given["access_log"]) == (HOSTED["DATABASE_URL"], "0.0.0.0", 10000, False)
    assert given["timeout_graceful_shutdown"] <= 15  # the host kills us after 30 seconds


@pytest.mark.parametrize("name, value", [
    ("DATABASE_URL", ""), ("DATABASE_URL", "sqlite:///PRIVATE.db"), ("DATABASE_URL", "psql 'postgresql://u:PRIVATE@h/d'"),
    ("OPENROUTER_API_KEY", "")])
def test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value(started, name, value):
    with pytest.raises(SystemExit) as stop:
        started(**HOSTED | {name: value})
    assert name in str(stop.value) and "PRI" not in str(stop.value)


def test_an_unreadable_database_address_is_explained_without_showing_it(started):
    with pytest.raises(SystemExit) as stop:
        started(**HOSTED | {"DATABASE_URL": "postgresql://u:PRI:VATE@h:PRIVATE/d"})
    assert "DATABASE_URL" in str(stop.value) and "PRIVATE" not in str(stop.value) and stop.value.__suppress_context__


def test_a_refused_database_password_stops_the_start(started, monkeypatch):
    def refused(self):
        raise OperationalError("", {}, Exception('password authentication failed for user "PRIVATE"'))

    monkeypatch.setattr("web.store.Store.prepare", refused)
    with pytest.raises(SystemExit) as stop:
        started(**HOSTED)
    assert "password is wrong" in str(stop.value) and "PRIVATE" not in str(stop.value)


def test_without_its_database_the_site_still_opens_and_says_so(started, caplog):
    """The free site sleeps, so most visits start it. Its month of free database time may be used up."""
    app = started(**HOSTED | {"DATABASE_URL": "postgresql://u:PRIVATE@127.0.0.1:1/d"})["app"]
    with TestClient(app) as site:
        assert site.get("/").status_code == site.get("/health").status_code == 200
        assert "storage" in site.get("/api/status").json()["message"]
    assert "DATABASE_URL" in caplog.text and "PRIVATE" not in caplog.text


@pytest.mark.parametrize("name", ["DAILY_CALL_LIMIT", "PORT"])
@pytest.mark.parametrize("value", ["1,000", "PRIVATE", "-5", "0"])
def test_a_setting_that_is_not_a_number_is_named(started, name, value):
    with pytest.raises(SystemExit) as stop:
        started(**{name: value})
    assert name in str(stop.value) and (value == "0" or value not in str(stop.value))


def test_no_address_a_debate_visits_is_logged(tmp_path):
    """The search libraries log every address they ask for, and a search holds the visitor's topic."""
    code = ("import logging, os\nfrom web import __main__ as m\nm.uvicorn.run = lambda *a, **k: None\nm.main()\n"
            "for name in ('primp', 'httpx', 'httpx2', 'ddgs'): logging.getLogger(name).info('PRIVATE topic')\n"
            "for name in ('web', 'uvicorn', 'debate'): logging.getLogger(name).info('kept ' + name)")
    env = os.environ | {"DATABASE_URL": f"sqlite:///{tmp_path}/s.db", "PYTHONPATH": str(ROOT)}
    out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=60)
    assert "PRIVATE" not in out.stderr and all(f"kept {name}" in out.stderr for name in ("web", "uvicorn", "debate"))


def test_on_a_computer_the_site_needs_no_settings(started):
    given = started()
    assert given["url"] == "sqlite:///website.db" and given["host"] == "127.0.0.1"
    assert not given["app"].state.jobs.backup_ready()


def test_a_backup_model_is_checked_at_the_start_and_used(started, monkeypatch):
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", "google_genai:some-model")
    with pytest.raises(SystemExit, match="GOOGLE_API_KEY"):
        started()
    assert started(GOOGLE_API_KEY="sample")["app"].state.jobs.backup_ready()


def test_the_website_never_sends_traces(started, monkeypatch):
    from langsmith import utils

    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "true")
    started(LANGSMITH_API_KEY="sample", LANGSMITH_TRACING="true", LANGSMITH_TRACING_V2="true")
    utils.get_env_var.cache_clear()
    assert not utils.tracing_is_enabled()
    utils.get_env_var.cache_clear()


def test_the_examples_are_complete_real_trials(site):
    listed = site.get("/api/examples").json()
    assert listed and set(listed[0]) == {"id", "topic", "kind"}
    for entry in listed:
        example = site.get(f"/api/examples/{entry['id']}").json()
        result = example["result"]
        assert example["status"] == "done" and example["mode"] == "both" and result["verdict"]["summary"] and result["model"]
        assert result["pro"] and result["con"] and all(p["ruling"] for p in result["pro"] + result["con"])
        linked = [s for p in result["pro"] + result["con"] for s in p["support"]]
        assert linked and all(s["passage"] and s["url"].startswith("https://") for s in linked)
    assert site.get("/api/examples/nothing").status_code == 404


def test_three_connection_tests_can_run_at_once(site, monkeypatch):
    go, running = threading.Event(), threading.Semaphore(0)
    monkeypatch.setattr(app_module, "get_llms", lambda *args: ("model", {}))

    def slow(llm, secrets, stop):
        running.release()
        go.wait(10)
        return {"tools": True, "function_calling": False, "json_schema": True, "calls": 3, "errors": []}

    monkeypatch.setattr(app_module, "check_model", slow)
    with ThreadPoolExecutor(3) as pool:
        first = [pool.submit(site.post, "/api/check", json={"ai": AI}) for _ in range(3)]
        assert all(running.acquire(timeout=5) for _ in range(3))
        assert site.post("/api/check", json={"ai": AI}).status_code == 409
        go.set()
        assert [f.result().status_code for f in first] == [200] * 3
    assert site.post("/api/check", json={"ai": AI}).status_code == 200
