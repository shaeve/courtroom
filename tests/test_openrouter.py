"""OpenRouter: settings that protect the small free allowance, and the choice of answer format."""

import json
import time

import pytest
from langchain_core.messages import HumanMessage

from debate import openrouter as openrouter_module
from debate.agents import ask_structured, build_tool_agent, run_agent
from debate.agents import structured_method
from debate.config import DEFAULT_MODEL, get_llm, get_llms, get_role_specs, get_structured_method
from debate.errors import explain
from debate.schemas import GateDecision
from tests.conftest import clear_owner_settings, tool_request
from tests.fakes import FAKE_TOOLS

GOOD = {"should_continue": False, "reason": "settled", "focus_for_next_round": ""}


def test_openrouter_has_no_hidden_retries_and_a_time_limit(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "placeholder")
    a, b = get_llm("openrouter:x/y:free"), get_llm("openrouter:x/z:free")
    assert a.max_retries == 0 and a.request_timeout == 120_000  # milliseconds
    assert a.rate_limiter is not None and a.rate_limiter is b.rate_limiter  # one shared speed limit
    assert a.rate_limiter.requests_per_second * 60 <= 20 and a.rate_limiter.max_bucket_size == 1
    assert a.client.sdk_configuration.retry_config.strategy == "none"


@pytest.mark.parametrize("status", [429, 500, 503])
def test_a_refused_request_is_sent_once(openrouter, status):
    openrouter.script = lambda request: status
    with pytest.raises(Exception, match="slow down"):
        openrouter.model.invoke("q")
    assert len(openrouter.requests) == 1


@pytest.mark.parametrize("method, reply, field, absent", [
    ("function_calling", tool_request("GateDecision", GOOD), "tool_choice", "response_format"),
    ("json_schema", {"role": "assistant", "content": json.dumps(GOOD)}, "response_format", "tool_choice"),
])
def test_answer_format_can_be_chosen(openrouter, monkeypatch, method, reply, field, absent):
    monkeypatch.setenv("DEBATE_STRUCTURED_METHOD", method)
    openrouter.replies.append(reply)
    assert ask_structured(openrouter.model, GateDecision, [HumanMessage("q")]) == GateDecision(**GOOD)
    assert openrouter.requests[0].get(field) and not openrouter.requests[0].get(absent)


def test_unknown_answer_format_is_refused(monkeypatch):
    assert get_structured_method() is None
    monkeypatch.setenv("DEBATE_STRUCTURED_METHOD", "magic")
    with pytest.raises(ValueError, match="DEBATE_STRUCTURED_METHOD"):
        get_structured_method()


BLANK = {"role": "assistant", "content": ""}
TEXT = {"role": "assistant", "content": "final answer"}


@pytest.mark.parametrize("bad", [tool_request("web_search", "{not json"), tool_request("web_search", "[1]"), BLANK])
def test_unusable_reply_is_sent_back_and_the_agent_carries_on(openrouter, bad):
    openrouter.replies += [bad, tool_request("web_search", {"query": "q"}), TEXT]
    run = run_agent(build_tool_agent(openrouter.model, FAKE_TOOLS, 3), "s", "t")
    assert run.tools_used == ["web_search"] and run.tool_calls == 1 and run.text == "final answer"
    assert "could not be used" in json.dumps(openrouter.requests[1])


def test_unusable_replies_use_up_the_budget_instead_of_looping(openrouter):
    openrouter.script = lambda r: tool_request("web_search", "{not json") if r.get("tools") else TEXT
    run = run_agent(build_tool_agent(openrouter.model, FAKE_TOOLS, 2), "s", "t")
    assert len(openrouter.requests) == 3  # two unusable replies, then the final answer without tools
    assert run.tool_calls == 0 and run.tools_used == [] and run.text == "final answer"


@pytest.mark.parametrize("body", [
    {"error": {"code": 502, "message": "provider is overloaded"}},
    {"id": "1", "choices": [], "error": {"code": 502, "message": "provider is overloaded"}},
    {"id": "1", "choices": [{"index": 0, "error": {"code": 502, "message": "provider is overloaded"}, "message": BLANK}]},
])
def test_an_error_inside_a_normal_reply_is_reported(openrouter, body):
    openrouter.script = lambda request: {"body": body}
    with pytest.raises(openrouter_module.ProviderError, match="provider is overloaded"):
        openrouter.model.invoke("q")
    assert len(openrouter.requests) == 1


def test_a_reply_that_trickles_in_forever_is_cut_off(openrouter, monkeypatch):
    monkeypatch.setattr(openrouter_module, "LIMIT_SECONDS", 0.5)
    openrouter.trickle, openrouter.script = 4, lambda request: TEXT
    start = time.monotonic()
    with pytest.raises(Exception, match="too long"):
        openrouter.model.invoke("q")
    assert time.monotonic() - start < 2 and len(openrouter.requests) == 1


def test_tests_cannot_see_the_owners_settings():
    env = {"LANGSMITH_TRACING": "true", "LANGSMITH_ENDPOINT": "x", "LANGCHAIN_TRACING_V2": "true", "DEBATE_MODEL": "x",
           "OPENROUTER_API_KEY": "x", "ANTHROPIC_AUTH_TOKEN": "x", "OPENAI_BASE_URL": "x", "SITE_HOSTED": "1", "DATABASE_URL": "x", "PATH": "keep"}
    clear_owner_settings(env)
    assert env == {"PATH": "keep", "LANGSMITH_TRACING": "false"}


def test_a_crowded_free_model_is_explained(openrouter):
    raw = "x/y:free is temporarily rate-limited upstream. Please retry shortly"
    openrouter.script = lambda request: 429
    openrouter.error = {"message": "Provider returned error", "code": 429, "metadata": {"raw": raw}}
    with pytest.raises(Exception) as caught:
        openrouter.model.invoke("q")
    assert raw in explain(caught.value)


def test_the_default_model_is_free_and_uses_the_format_it_passed_with(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "placeholder")
    assert DEFAULT_MODEL.startswith("openrouter:") and DEFAULT_MODEL.endswith(":free")
    assert get_llm().model_name == DEFAULT_MODEL.removeprefix("openrouter:")
    assert structured_method(get_llm()) == "json_schema"
    monkeypatch.setenv("DEBATE_STRUCTURED_METHOD", "function_calling")
    assert structured_method(get_llm()) == "function_calling"  # the owner's choice wins


def test_the_format_follows_the_model_that_answers_not_the_main_setting(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "placeholder")
    monkeypatch.setenv("DEBATE_MODEL", DEFAULT_MODEL)
    monkeypatch.setenv("DEBATE_MODERATOR_MODEL", "openrouter:x/y:free")
    main, roles = get_llms(None, get_role_specs())
    assert structured_method(main) == "json_schema" and structured_method(roles["moderator"]) is None


def test_a_missing_openrouter_key_is_named(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(Exception, match="OPENROUTER_API_KEY"):
        get_llm()
