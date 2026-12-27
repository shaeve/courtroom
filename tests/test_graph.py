from langchain_core.messages import ToolMessage

from debate import prompts
from debate.agents import build_tool_agent, run_agent
from debate.graph import build_graph, run_debate
from debate.report import render_markdown
from debate.schemas import Ruling, Verdict, compute_tally
from tests.fakes import FAKE_TOOLS, MADE_UP_URL, REAL_URL, AlwaysToolsModel, ScriptedModel, web_search


def _graph(model=None, **kw):
    return build_graph(llm=model or ScriptedModel(), tools=FAKE_TOOLS, depth="quick", **kw)


# ---------------------------------------------------------------- tool-calling loop

def test_tool_agent_calls_tools_and_collects_urls():
    agent = build_tool_agent(ScriptedModel(), FAKE_TOOLS, max_tool_calls=3)
    run = run_agent(agent, "You are the PRO researcher in a debate.", "go")
    assert run.tools_used == ["web_search"]
    assert REAL_URL in run.urls_seen


def test_tool_budget_forces_final_answer():
    agent = build_tool_agent(AlwaysToolsModel(), [web_search], max_tool_calls=2)
    result = agent.invoke({"messages": [("user", "go")]})
    tool_msgs = [m for m in result["messages"] if isinstance(m, ToolMessage)]
    assert len(tool_msgs) == 2
    assert result["messages"][-1].content == "forced final answer"


# ---------------------------------------------------------------- full debate

def test_full_debate_pro_wins():
    model = ScriptedModel(winner_side="pro", continue_gate_rounds=1)
    state = run_debate("Does hot water cure the flu?", graph=_graph(model), mode="both", max_rounds=3)

    assert state["plan"].kind == "claim"
    # both sides researched independently and produced sorted lists
    assert [p.strength for p in state["pro_points"]] == [9, 7, 5]
    assert len(state["con_points"]) == 3
    # fabricated URLs are stripped; only URLs the tools really returned survive
    for p in state["pro_points"] + state["con_points"]:
        assert p.source_urls == [REAL_URL]
        assert MADE_UP_URL not in p.source_urls
    # round 1 continued, round 2 stopped -> 2 rounds x 2 sides
    assert len(state["transcript"]) == 4
    assert len(state["gate_log"]) == 2 and "continue" in state["gate_log"][0] and "stop" in state["gate_log"][1]
    # judge ruled on every point and majority is computed deterministically
    assert len(state["verdict"].rulings) == 6
    tally = compute_tally(state["verdict"])
    assert tally.majority == "pro" and tally.pro_standing == 3 and tally.con_standing == 0
    assert state["verdict"].winner == "pro"
    assert state["tool_calls_total"] >= 6  # 2 research + 4 rebuttal tool calls ran in parallel branches


def test_con_can_win():
    state = run_debate("x", graph=_graph(ScriptedModel(winner_side="con", continue_gate_rounds=0)), max_rounds=3)
    assert state["verdict"].winner == "con"
    assert compute_tally(state["verdict"]).majority == "con"
    assert len(state["transcript"]) == 2  # gate stopped after round 1


def test_max_rounds_is_a_hard_cap():
    model = ScriptedModel(continue_gate_rounds=99)
    state = run_debate("x", graph=_graph(model), max_rounds=2)
    assert len(state["transcript"]) == 4
    assert "max rounds" in state["gate_log"][-1]


# ---------------------------------------------------------------- one-sided modes

def test_pros_only_mode_has_no_debate_or_judge():
    state = run_debate("x", graph=_graph(), mode="pros")
    assert len(state["pro_points"]) == 3
    assert "con_points" not in state and "verdict" not in state and not state["transcript"]
    assert "Pros" in render_markdown(state)


def test_cons_only_mode():
    state = run_debate("x", graph=_graph(), mode="cons")
    assert len(state["con_points"]) == 3 and "pro_points" not in state and "verdict" not in state


# ---------------------------------------------------------------- human-in-the-loop

def test_human_review_edit_resumes_with_new_proposition():
    seen = {}

    def reviewer(payload):
        seen.update(payload)
        return "Edited proposition."

    state = run_debate("x", graph=_graph(human_review=True), on_interrupt=reviewer, max_rounds=1)
    assert seen["type"] == "approve_plan"
    assert state["plan"].proposition == "Edited proposition."
    assert "verdict" in state


def test_human_review_abort_stops_before_research():
    model = ScriptedModel()
    state = run_debate("x", graph=_graph(model, human_review=True), on_interrupt=lambda p: False)
    assert state["plan_approved"] is False
    assert "verdict" not in state and "pro_points" not in state
    assert "PointList" not in model.shared["structured"]


# ---------------------------------------------------------------- tally + report

def _verdict(rulings):
    return Verdict(
        winner="tie", confidence=0.5, summary="s", rulings=rulings, strongest_pro_point="p",
        strongest_con_point="c", key_uncertainties=[], next_steps=[],
    )


def test_tally_weights_and_tie():
    r = lambda side, outcome, w: Ruling(side=side, title="t", outcome=outcome, weight=w, reason="r")  # noqa: E731
    assert compute_tally(_verdict([r("pro", "stands", 5), r("con", "stands", 5)])).majority == "tie"
    assert compute_tally(_verdict([r("pro", "weakened", 10), r("con", "stands", 6)])).majority == "con"
    assert compute_tally(_verdict([])).majority == "tie"


def test_report_contains_expected_sections():
    state = run_debate("x", graph=_graph(), max_rounds=1)
    md = render_markdown(state)
    for section in ("## Verdict:", "### Majority count", "## Pros", "## Cons", "## Judge's rulings", "## Rebuttal transcript"):
        assert section in md
    assert "Claim rating" in md and REAL_URL in md


def test_an_edited_proposition_is_also_what_both_sides_search_for():
    graph = build_graph(llm=ScriptedModel(), tools=FAKE_TOOLS, human_review=True, depth="quick")
    plan = run_debate("q", graph=graph, max_rounds=1, on_interrupt=lambda payload: "Cats are better than dogs")["plan"]
    assert plan.proposition == "Cats are better than dogs" == plan.pro_queries[0] == plan.con_queries[0]
    assert len(plan.pro_queries) == len(plan.con_queries) == 1


def test_the_moderator_must_keep_the_meaning():
    text = " ".join(prompts.MODERATOR_FRAME.split())
    assert "Keep the user's meaning" in text and "never add or drop a 'not'" in text
