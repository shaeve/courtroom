"""Shared graph state.

`transcript`, `gate_log` and `tool_calls_total` use additive reducers so the
parallel pro/con nodes can both write in the same superstep without
overwriting each other. Writing None resets them: a server reuses one thread for several
questions, and an old debate must not leak into the next. `pro_points` / `con_points` are written by exactly one
node each, so they need no reducer.
"""

from __future__ import annotations

from typing import Annotated, Literal, TypedDict

from debate.schemas import DebatePlan, Point, Turn, Verdict


def add_or_reset(old, new):
    """Additive reducer; None empties the value."""
    return type(old)() if new is None else old + new


class DebateInput(TypedDict, total=False):
    """The only keys a remote caller may set when the graph is hosted."""

    question: str
    mode: Literal["both", "pros", "cons"]
    max_rounds: int


class DebateState(TypedDict, total=False):
    # input
    question: str
    mode: Literal["both", "pros", "cons"]
    max_rounds: int

    # moderator framing
    plan: DebatePlan
    plan_approved: bool

    # published fact-checks for a claim: url, title, text (empty if only seen in search results)
    fact_checks: list[dict]

    # each side's independently researched list of points
    pro_points: list[Point]
    con_points: list[Point]

    # rebuttal loop
    round: int
    focus: str
    continue_debate: bool
    transcript: Annotated[list[Turn], add_or_reset]
    gate_log: Annotated[list[str], add_or_reset]

    # output
    verdict: Verdict
    tool_calls_total: Annotated[int, add_or_reset]
