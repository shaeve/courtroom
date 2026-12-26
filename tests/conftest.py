"""Shared fixtures. No test may use the owner's settings or keys, or leave this machine."""

import dataclasses
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine

import debate.config  # loads .env now, so that what it set can be cleared below
from debate.providers import SOURCES
from web import store as store_module


def clear_owner_settings(env) -> None:
    """Remove keys, provider addresses and tracing, so no test can use them or leave this machine."""
    for name in list(env):
        if name.startswith(("DEBATE_", "LANGSMITH_", "LANGCHAIN_", "OPENROUTER_", "SITE_")) or name.endswith(
            ("_API_KEY", "_AUTH_TOKEN", "_BASE_URL", "_API_BASE", "_API_URL")
        ) or name in ("DATABASE_URL", "DAILY_CALL_LIMIT"):
            del env[name]
    env["LANGSMITH_TRACING"] = "false"


ADDRESS_SETTING = {"openrouter": "OPENROUTER_API_BASE", "groq": "GROQ_API_BASE", "google_genai": "GOOGLE_GEMINI_BASE_URL",
                   "anthropic": "ANTHROPIC_BASE_URL", "openai": "OPENAI_BASE_URL"}


def point_to(monkeypatch, name: str, url: str) -> None:
    """Send a source's calls to `url`, both the owner's (from the environment) and a visitor's (the fixed address)."""
    monkeypatch.setenv(ADDRESS_SETTING[name], url)
    monkeypatch.setitem(SOURCES, name, dataclasses.replace(SOURCES[name], address=url))


clear_owner_settings(os.environ)  # once, before any test: LangSmith remembers the first values it reads


def tool_request(name: str, arguments: dict | str) -> dict:
    """An OpenRouter reply that asks for one tool. A string is sent as is, so it can be broken JSON."""
    text = arguments if isinstance(arguments, str) else json.dumps(arguments)
    return {"role": "assistant", "content": None,
            "tool_calls": [{"id": "call_1", "type": "function", "function": {"name": name, "arguments": text}}]}


@pytest.fixture
def openrouter(monkeypatch):
    """The real OpenRouter client, set up by our own get_llm, against a fake API on this machine.

    `replies` are served in order: a message dict, an int for an HTTP error, or {"body": ...} for a whole
    200 body. When it is empty, `script(request)` makes the reply. `trickle` seconds of blank bytes come first.
    """
    api = SimpleNamespace(replies=[], requests=[], script=None, model=None, trickle=0, error=None, headers={}, keys=[])

    class FakeAPI(BaseHTTPRequestHandler):
        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["content-length"])))
            api.requests.append(request)
            api.keys.append((request["model"], self.headers["Authorization"]))
            reply = api.replies.pop(0) if api.replies else api.script(request)
            status = reply if isinstance(reply, int) else 200
            data = {"error": api.error or {"code": status, "message": "slow down"}} if status != 200 else {
                "id": "1", "object": "chat.completion", "created": 1, "model": "fake", "system_fingerprint": None,
                "choices": [{"index": 0, "finish_reason": "stop", "message": reply}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
            }
            if isinstance(reply, dict) and "body" in reply:
                data = reply["body"]
            body = json.dumps(data).encode()
            self.send_response(status)
            self.send_header("content-type", "application/json")
            for name, value in api.headers.items():
                self.send_header(name, value)
            if not api.trickle:
                self.send_header("content-length", str(len(body)))
            self.end_headers()
            try:
                for _ in range(int(api.trickle * 10)):
                    self.wfile.write(b" ")
                    time.sleep(0.1)
                self.wfile.write(body)
            except OSError:
                pass  # the client gave up

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeAPI)
    threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
    monkeypatch.setenv("OPENROUTER_API_KEY", "placeholder")
    point_to(monkeypatch, "openrouter", f"http://127.0.0.1:{server.server_port}")
    monkeypatch.setattr(debate.config, "OPENROUTER_SPEED", None)  # full speed: nothing real is being called
    api.model = debate.config.get_llm("openrouter:fake/model:free")
    yield api
    server.shutdown()
    server.server_close()


@pytest.fixture
def web_api(monkeypatch):
    """Stands in for Tavily. `replies[path]` is (status, body); `requests` holds (path, headers, body).

    It also serves pages: `pages[path]` is (status, headers, html), and `visits` lists what was asked for.
    """
    from debate import web

    api = SimpleNamespace(replies={}, requests=[], pages={}, visits=[], url=None)

    class FakeAPI(BaseHTTPRequestHandler):
        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["content-length"])))
            api.requests.append((self.path, self.headers, request))
            status, reply = api.replies[self.path]
            body = (reply if isinstance(reply, str) else json.dumps(reply)).encode()
            self.send_response(status)
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            api.visits.append(self.path)
            status, headers, html = api.pages[self.path]
            self.send_response(status)
            for name, value in ({"content-type": "text/html", "content-length": str(len(html))} | headers).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(html.encode())

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeAPI)
    threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
    api.url = f"http://127.0.0.1:{server.server_port}"
    monkeypatch.setattr(web, "TAVILY_URL", api.url)
    monkeypatch.setattr(web, "_told", set())
    yield api
    server.shutdown()
    server.server_close()


@pytest.fixture(autouse=True)
def no_real_fact_check_search(monkeypatch):
    """A graph built with the real tools would otherwise search the web."""
    monkeypatch.setattr("debate.factcheck.search", lambda *args, **kwargs: [])


@pytest.fixture(autouse=True)
def waits(monkeypatch):
    """Retries wait no time in tests; the waits they asked for are listed here."""
    asked = []
    monkeypatch.setattr("debate.retry.sleep", lambda seconds, stop=None: asked.append(seconds))
    return asked


@pytest.fixture(params=["sqlite", "postgres"] if os.getenv("TEST_DATABASE_URL") else ["sqlite"])
def store_url(request, tmp_path):
    """An empty database. With TEST_DATABASE_URL set, every test that uses it also runs on that Postgres."""
    if request.param == "sqlite":
        return f"sqlite:///{tmp_path}/site.db"
    url = os.environ["TEST_DATABASE_URL"]
    assert url.partition("?")[0].endswith("test"), "The tests empty this database, so its name must end in 'test'."
    engine = create_engine(store_module.database_url(url))
    store_module._tables.drop_all(engine)
    engine.dispose()
    return url


@pytest.fixture
def store(store_url):
    store = store_module.Store(store_url)
    yield store
    store._engine.dispose()
