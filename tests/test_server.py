"""The hosting entry point: what differs when a LangGraph server runs the graph instead of the CLI."""

import importlib
import json
import sys
from pathlib import Path

import pytest
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

import main
from debate import graph as graph_module
from debate import runner, server
from debate.graph import CHECKPOINT_TYPES, build_graph
from tests.fakes import FAKE_TOOLS, ScriptedModel

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "langgraph.json").read_text(encoding="utf-8"))
THREAD = {"configurable": {"thread_id": "1"}}


@pytest.fixture
def offline(monkeypatch):
    """Server factories with a fake model and tools; storage is attached as the platform would."""
    model = ScriptedModel(continue_gate_rounds=99)
    monkeypatch.setattr(graph_module, "get_llms", lambda *args: (model, {}))
    monkeypatch.setattr(graph_module, "ALL_TOOLS", FAKE_TOOLS)
    monkeypatch.setenv("DEBATE_MAX_ROUNDS", "2")
    monkeypatch.delenv("DEBATE_DEPTH", raising=False)

    def make(factory):
        graph = factory()
        assert graph.checkpointer is None  # the server refuses graphs that bring their own
        graph.checkpointer = MemorySaver()
        return graph

    return make


def test_langgraph_json_points_at_real_factories():
    assert set(CONFIG["graphs"]) == {"debate", "debate_review"}
    for target in CONFIG["graphs"].values():
        path, name = target.split(":")
        module = importlib.import_module(path.removeprefix("./").removesuffix(".py").replace("/", "."))
        assert callable(getattr(module, name))


def test_langgraph_json_allows_the_same_state_types_as_the_cli():
    allowed = CONFIG["checkpointer"]["serde"]["allowed_msgpack_modules"]
    assert [tuple(item) for item in allowed] == CHECKPOINT_TYPES


def test_langgraph_json_contains_no_secrets():
    assert "env" not in CONFIG  # keys come from .env locally and from the host's secret settings when deployed


def test_hosted_debate_runs_from_a_question_alone(offline):
    state = offline(server.debate).invoke({"question": "x"}, THREAD)
    assert state["verdict"].winner == "pro" and len(state["transcript"]) == 4


@pytest.mark.parametrize("asked", [1000, 0, None, -5])
def test_hosted_callers_cannot_exceed_the_round_limit(offline, asked):
    state = offline(server.debate).invoke({"question": "x", "max_rounds": asked}, THREAD)
    assert max(t.round for t in state["transcript"]) <= 2


def test_hosted_callers_can_only_set_the_public_inputs(offline):
    graph = offline(server.debate)
    assert set(graph.get_input_jsonschema()["properties"]) == {"question", "mode", "max_rounds"}
    state = graph.invoke({"question": "x", "max_rounds": 1, "focus": "injected", "tool_calls_total": 999}, THREAD)
    assert state.get("focus", "") == "" and state["tool_calls_total"] < 999


def test_hosted_review_pauses_and_resumes(offline):
    graph = offline(server.debate_review)
    paused = graph.invoke({"question": "x", "max_rounds": 1}, THREAD)
    assert paused["__interrupt__"][0].value["type"] == "approve_plan" and "pro_points" not in paused
    state = graph.invoke(Command(resume="Edited proposition."), THREAD)
    assert state["plan"].proposition == "Edited proposition." and "verdict" in state


def test_second_debate_on_the_same_thread_starts_clean(offline):
    graph = offline(server.debate)
    first = graph.invoke({"question": "a", "max_rounds": 1}, THREAD)
    second = graph.invoke({"question": "b", "max_rounds": 1}, THREAD)
    assert len(second["transcript"]) == 2 and len(second["gate_log"]) == 1
    assert second["tool_calls_total"] == first["tool_calls_total"]


def test_one_sided_run_does_not_keep_an_old_verdict(offline):
    graph = offline(server.debate)
    graph.invoke({"question": "a", "max_rounds": 1}, THREAD)
    state = graph.invoke({"question": "b", "mode": "pros"}, THREAD)
    assert state["pro_points"] and not state.get("con_points") and not state.get("verdict")


def test_depth_comes_from_the_environment(monkeypatch):
    seen = []
    monkeypatch.setattr(server, "build_graph", lambda **kw: seen.append(kw["depth"]))
    monkeypatch.delenv("DEBATE_DEPTH", raising=False)
    server.debate()
    monkeypatch.setenv("DEBATE_DEPTH", "deep")
    server.debate()
    assert seen == ["standard", "deep"]


def test_question_only_run_uses_the_cli_defaults(offline, monkeypatch, capsys):
    monkeypatch.delenv("DEBATE_MAX_ROUNDS", raising=False)
    built = []

    def recording(**kw):
        built.append(kw["depth"])
        return build_graph(**kw)

    monkeypatch.setattr(runner, "build_graph", recording)
    monkeypatch.setattr(runner, "get_llms", lambda *args: graph_module.get_llms())
    monkeypatch.setattr(server, "build_graph", recording)
    final = {}
    render = main.render_markdown
    monkeypatch.setattr(main, "render_markdown", lambda state: final.update(state) or render(state))
    monkeypatch.setattr(sys, "argv", ["main.py", "x"])
    assert main.main() == 0

    hosted = offline(server.debate).invoke({"question": "x"}, THREAD)
    assert built == ["standard", "standard"]
    assert {t.round for t in hosted["transcript"]} == {t.round for t in final["transcript"]} == {1, 2}
    for key in ("pro_points", "con_points", "verdict", "tool_calls_total"):
        assert hosted[key] == final[key]


def test_hosted_abort_ends_without_research(offline):
    graph = offline(server.debate_review)
    graph.invoke({"question": "x"}, THREAD)
    state = graph.invoke(Command(resume=False), THREAD)
    assert state["plan_approved"] is False and "pro_points" not in state and "verdict" not in state


def test_cli_graph_keeps_its_own_checkpointer():
    assert isinstance(build_graph(llm=ScriptedModel(), tools=FAKE_TOOLS).checkpointer, MemorySaver)
