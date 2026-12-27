"""A different model for each agent, checked by which model each real request asks for."""

import pytest

from debate import config, runner
from debate.usage import CallCounter
from tests.conftest import tool_request
from tests.fakes import FAKE_TOOLS
from tests.test_cli import _worst_case

MAIN = "openrouter:main/m"
ROLES = {role: f"openrouter:{role}/m" for role in ("pro", "con", "judge", "moderator")}


def _role(request) -> str:
    """Who is asking, from the request itself."""
    choice = request.get("tool_choice")
    name = choice["function"]["name"] if isinstance(choice, dict) else None
    text = " ".join(str(m["content"]) for m in request["messages"])
    if name in ("DebatePlan", "GateDecision"):
        return "moderator"
    if name == "Verdict":
        return "judge"
    return "pro" if "You are the PRO" in text or "for the PRO side" in text else "con"


@pytest.fixture
def used(openrouter, monkeypatch):
    """Runs a two-round debate and returns {role: models that answered for it}."""
    real = runner.build_graph
    monkeypatch.setattr(runner, "build_graph", lambda **kw: real(tools=FAKE_TOOLS, **kw))
    monkeypatch.setenv("DEBATE_MODEL", MAIN)

    def script(request):
        if isinstance(request.get("tool_choice"), dict) and request["tool_choice"]["function"]["name"] == "GateDecision":
            return tool_request("GateDecision", {"should_continue": True, "reason": "r", "focus_for_next_round": ""})
        return _worst_case(request)

    openrouter.script = script

    def go(**kw):
        openrouter.requests.clear()
        openrouter.keys.clear()
        result = runner.run("q", calls=CallCounter(), depth="quick", max_rounds=2, **kw)
        models = {}
        for request in openrouter.requests:
            models.setdefault(_role(request), set()).add(request["model"])
        return models, result

    return go


def test_one_model_plays_every_role_by_default(used):
    models, result = used()
    assert models == {role: {"main/m"} for role in ROLES} and result.roles == {}


def test_each_role_can_have_its_own_model(used, monkeypatch):
    for role, spec in ROLES.items():
        monkeypatch.setenv(f"DEBATE_{role.upper()}_MODEL", spec)
    models, result = used()
    assert models == {role: {f"{role}/m"} for role in ROLES} and result.roles == ROLES


def test_roles_that_are_not_set_use_the_main_model(used, monkeypatch):
    monkeypatch.setenv("DEBATE_JUDGE_MODEL", ROLES["judge"])
    models, _ = used()
    assert models == {"pro": {"main/m"}, "con": {"main/m"}, "moderator": {"main/m"}, "judge": {"judge/m"}}


def test_a_caller_can_choose_roles_and_never_gets_the_owners(used, openrouter, monkeypatch):
    monkeypatch.setenv("DEBATE_PRO_MODEL", "openrouter:owner/pro")
    models, _ = used(spec="openrouter:mine/m", api_key="caller-key-1", roles={"judge": "openrouter:mine/judge"})
    assert models == {"pro": {"mine/m"}, "con": {"mine/m"}, "moderator": {"mine/m"}, "judge": {"mine/judge"}}
    assert {key for _, key in openrouter.keys} == {"Bearer caller-key-1"}


@pytest.mark.parametrize("roles, message", [
    ({"judge": "groq:x"}, "same source"),  # the caller's one key belongs to one source
    ({"boss": "openrouter:x/y"}, "pro, con, judge, moderator")])
def test_a_wrong_role_choice_is_refused_before_anything_is_sent(used, openrouter, roles, message):
    with pytest.raises(ValueError, match=message):
        used(spec="openrouter:mine/m", api_key="caller-key-1", roles=roles)
    assert openrouter.requests == []


def test_roles_without_the_callers_own_model_are_refused(used, openrouter):
    with pytest.raises(ValueError, match="own model"):
        used(roles={"judge": "openrouter:x/y"})
    assert openrouter.requests == []


def test_all_models_of_one_debate_share_one_speed_limit(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "placeholder")
    for key in (None, "caller-key-1"):
        main, roles = config.get_llms(MAIN, ROLES, key)
        assert main.rate_limiter and {id(m.rate_limiter) for m in (main, *roles.values())} == {id(main.rate_limiter)}
        assert (main.rate_limiter is config.SPEEDS["openrouter"]) == (key is None)


def test_the_backup_plays_every_role(used, openrouter, monkeypatch):
    monkeypatch.setenv("DEBATE_JUDGE_MODEL", ROLES["judge"])
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", "openrouter:backup/m")
    ready = openrouter.script
    openrouter.script = lambda request: 429 if request["model"] == "main/m" else ready(request)
    _, result = used()
    assert result.model == "openrouter:backup/m" and result.roles == {}
    assert {r["model"] for r in openrouter.requests[3:]} == {"backup/m"}


def test_a_hosted_debate_uses_the_role_settings_too(monkeypatch):
    from debate import graph

    asked = []
    monkeypatch.setenv("DEBATE_JUDGE_MODEL", ROLES["judge"])
    monkeypatch.setenv("OPENROUTER_API_KEY", "placeholder")
    real = graph.get_llms
    monkeypatch.setattr(graph, "get_llms", lambda *a: asked.append(real(*a)) or asked[-1])
    graph.build_graph(hosted=True)
    assert asked[0][1]["judge"].model_name == "judge/m"
