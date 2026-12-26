"""Can a model run a debate? It must use a tool, and fill our hardest answer format: the judge's verdict."""

from __future__ import annotations

import threading
from collections.abc import Sequence

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from debate import prompts
from debate.agents import ask_structured, build_tool_agent, run_agent
from debate.config import STRUCTURED_METHODS
from debate.errors import explain
from debate.graph import _format_points  # the judge must see exactly what it sees in a debate
from debate.schemas import Point, Verdict, match_rulings
from debate.tools import calculator
from debate.usage import CallCounter

PRO = [Point(title="Saves commuting time", detail="No daily travel.", evidence="none", strength=7)]
CON = [Point(title="Less contact with colleagues", detail="Fewer chance meetings.", evidence="none", strength=5)]
BRIEF = f"""kind: open
Proposition: Working from home suits most office workers.

PRO points:
{_format_points(PRO)}

CON points:
{_format_points(CON)}

Rebuttal transcript:
(none)"""


def _check_tools(llm: BaseChatModel, config: dict) -> None:
    run = run_agent(build_tool_agent(llm, [calculator], 1), "Use the calculator tool for every sum. Then state the result.",
                    "What is 17 * 23?", config)
    if run.tools_used != ["calculator"]:
        raise ValueError("the model did not use the calculator")
    if "391" not in run.text:
        raise ValueError("the model used the calculator but did not state the result")


def _check_verdict(llm: BaseChatModel, config: dict, method: str) -> None:
    messages = [SystemMessage(content=prompts.JUDGE), HumanMessage(content=BRIEF)]
    verdict = ask_structured(llm, Verdict, messages, config, method=method)
    _, _, unruled = match_rulings(verdict, PRO, CON)
    if unruled:
        raise ValueError(f"the verdict skipped {len(unruled)} of 2 points")


def check_model(llm: BaseChatModel, secrets: Sequence[str] = (), stop: threading.Event | None = None) -> dict:
    """At most 6 calls. `secrets` are hidden in the errors; setting `stop` ends it before the next call."""
    counter = CallCounter(limit=6)  # a busy model is retried, so the limit needs enforcing
    config = {"callbacks": [counter], "configurable": {"stop": stop}}
    checks = {"tools": lambda: _check_tools(llm, config)}
    checks |= {m: (lambda m=m: _check_verdict(llm, config, m)) for m in STRUCTURED_METHODS}
    result, errors = {}, []
    for name, check in checks.items():
        try:
            check()
            result[name] = True
        except Exception as exc:  # whatever a provider raises, the other checks still run
            result[name] = False
            errors.append(f"{name}: {explain(exc, secrets)}")
    return result | {"calls": counter.count, "errors": errors}
