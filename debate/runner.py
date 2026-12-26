"""One debate from start to finish, with a limit on model calls and a backup model. Used by the CLI and the website."""

from __future__ import annotations

import sys
import threading
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from debate.config import DEPTHS, ROLES, get_backup_spec, get_llms, get_max_rounds, get_model_spec, get_role_specs
from debate.graph import build_graph, run_debate
from debate.retry import is_busy, is_used_up
from debate.state import DebateState
from debate.usage import CallCounter

SPARE_CALLS = 6  # room for retries, so a few busy replies cannot end a debate that needs every call


@dataclass
class RunResult:
    state: DebateState
    model: str
    roles: dict[str, str]  # only the roles that had a model of their own


def worst_case_calls(depth: str, mode: str, rounds: int) -> int:
    """The most model calls a run can need without retries: every turn used, and every structured answer wrong the first time."""
    cfg = DEPTHS[depth]
    framing, extracting, checking = 2, 2, 2
    if mode != "both":
        return framing + (2 * cfg.research_turns + 1) + extracting + checking  # one side gets double the turns
    research = 2 * (cfg.research_turns + 1 + extracting + checking)
    rebuttals = 2 * rounds * (cfg.rebuttal_tool_calls + 1)
    gates, judge = 2 * (rounds - 1), 4
    return framing + research + rebuttals + gates + judge


def run(
    question: str,
    *,
    calls: CallCounter,
    mode: str = "both",
    depth: str = "standard",
    max_rounds: int | None = None,
    on_update: Callable[[str, dict[str, Any]], None] | None = None,
    on_interrupt: Callable[[dict[str, Any]], Any] | None = None,
    spec: str | None = None,
    api_key: str | None = None,
    roles: Mapping[str, str] | None = None,
    answer_format: str | None = None,
    stop: threading.Event | None = None,
    use_backup: bool = False,
) -> RunResult:
    """Run a debate. `calls` counts every try, and is also right when this raises.

    A caller can bring their own model and key, and models from the same source for some roles. That run then uses
    nothing else: no owner's key, role models or backup. `answer_format` is what the model check found to work.
    `use_backup` starts on the owner's backup model at once, for when the main model is known to be used up.
    Setting `stop` ends the run before its next model call, with retry.Stopped.
    """
    if bool(spec) != bool(api_key):
        raise ValueError("Give both a model and its key, or neither.")
    if roles and not spec:
        raise ValueError("Models for single roles need your own model and key too.")
    for role, name in (roles or {}).items():
        if role not in ROLES:
            raise ValueError(f"Unknown role {role!r}. Roles: {', '.join(ROLES)}.")
        if name.partition(":")[0] != spec.partition(":")[0]:
            raise ValueError(f"The {role} model must come from the same source as your key.")
    rounds = max(1, max_rounds or get_max_rounds())  # the graph always runs one
    calls.limit = worst_case_calls(depth, mode, rounds) + SPARE_CALLS
    main, backup = get_model_spec(), get_backup_spec()
    if use_backup and (spec or not backup):
        raise ValueError("Set DEBATE_BACKUP_MODEL, and give no model of your own, to start on the backup.")
    specs = [spec] if spec else [backup] if use_backup else [s for s in (main, backup) if s]
    stop = stop or threading.Event()
    started = False

    def note(node: str, update: dict[str, Any]) -> None:
        nonlocal started
        started = True
        if on_update:
            on_update(node, update)

    for i, name in enumerate(specs):
        # The backup plays every role: it steps in when we do not know which of the others still work.
        own = dict(roles or {}) if spec else {} if i or use_backup else get_role_specs()
        llm, role_llms = get_llms(name, own, api_key, answer_format)
        graph = build_graph(llm=llm, role_llms=role_llms, depth=depth,
                            human_review=on_interrupt is not None)
        try:
            state = run_debate(question, graph=graph, mode=mode, max_rounds=rounds, on_update=note,
                               on_interrupt=on_interrupt, callbacks=[calls], stop=stop)
            return RunResult(state, name, own)
        except Exception as exc:
            # Only before the first step is done: later, a new model would have to start the debate again.
            if started or i + 1 == len(specs) or not (is_busy(exc) or is_used_up(exc)):
                raise
            print(f"{name} is {'busy' if is_busy(exc) else 'used up for today'}; using the backup model {specs[i + 1]}.", file=sys.stderr)
    raise AssertionError("unreachable")
