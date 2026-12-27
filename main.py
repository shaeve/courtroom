"""CLI.

  python main.py "Is it true that drinking hot water cures the flu?"            # full debate + judge
  python main.py "Should I start a drone startup?" --mode pros --out pros.md     # long pros chart only
  python main.py "Pineapple on pizza" --mode cons --depth deep                   # long cons chart only
"""

from __future__ import annotations

import argparse
import os
import sys
import threading
import traceback
from collections.abc import Callable
from concurrent.futures import Future
from functools import partial
from pathlib import Path
from typing import TypeVar

from debate.errors import explain, hide_keys
from debate.report import render_markdown
from debate.runner import run
from debate.usage import CallCounter

T = TypeVar("T")
INTERRUPTED = 130  # what shells expect after Ctrl+C


def _progress(node: str, update: dict) -> None:
    if node == "frame":
        plan = update["plan"]
        print(f"[moderator] {plan.kind}: {plan.proposition}")
    elif node == "fact_check":
        print(f"[fact-check lookup] {len(update['fact_checks'])} published fact-check(s) found")
    elif node in ("pro_research", "con_research"):
        side = node.split("_")[0]
        n = len(update[f"{side}_points"])
        print(f"[{side} researcher] {n} points listed ({update.get('tool_calls_total', 0)} tool calls)")
    elif node in ("pro_rebut", "con_rebut"):
        turn = update["transcript"][0]
        tools = f", fact-checked with {', '.join(turn.tools_used)}" if turn.tools_used else ""
        print(f"[{turn.side}] round {turn.round} rebuttal done{tools}")
    elif node == "gate":
        print(f"[moderator] {update['gate_log'][0]}")
    elif node == "judge":
        v = update["verdict"]
        print(f"[judge] winner: {v.winner.upper()} ({v.confidence:.0%} confidence)")
        if v.incomplete:
            print(f"[judge] WARNING: verdict incomplete, no ruling on {len(v.unruled_points)} point(s)")


def _ask_human(payload: dict) -> object:
    print("\n--- Human review ---")
    print(f"Type: {payload['kind']}\nProposition: {payload['proposition']}")
    print(f"PRO: {payload['pro_label']}\nCON: {payload['con_label']}")
    answer = input("Enter = approve, type a new proposition to edit it (the sides and criteria above stay), 'n' = abort: ").strip()
    if answer.lower() in ("n", "no"):
        return False
    return True if answer.lower() in ("", "y", "yes") else answer


def _rounds(text: str) -> int:
    if not text.isdecimal() or int(text) == 0:
        raise argparse.ArgumentTypeError("give a whole number above 0")
    return int(text)


def _any_language() -> None:
    """Windows gives a program whose output goes to a file an old encoding, which stops at the first Hindi letter."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def _check_out(path: Path) -> str:
    """What is wrong with the report's path, or nothing. Leaves an old report as it is."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        existed = path.exists()
        with path.open("a", encoding="utf-8"):
            pass
        if not existed:
            path.unlink()
    except OSError as exc:
        return exc.strerror or type(exc).__name__
    return ""


def _interruptible(work: Callable[[], T]) -> T:
    """Do `work` in another thread, because Windows cannot interrupt the wait for two researchers with Ctrl+C."""
    done: Future = Future()

    def go() -> None:
        try:
            done.set_result(work())
        except BaseException as exc:  # noqa: BLE001 - it is raised again below
            done.set_exception(exc)

    thread = threading.Thread(target=go, daemon=True)
    thread.start()
    while thread.is_alive():
        thread.join(0.2)
    return done.result()


def main() -> int:
    _any_language()
    parser = argparse.ArgumentParser(description="Pro vs Con multi-agent debate with web research (LangGraph).")
    parser.add_argument("question", help="Any idea, claim/rumour to fact-check, question, or fun topic.")
    parser.add_argument("--mode", choices=["both", "pros", "cons"], default="both",
                        help="both = full debate + judge (default); pros / cons = one long detailed chart only.")
    parser.add_argument("--depth", choices=["quick", "standard", "deep"], default="standard", help="Research effort.")
    parser.add_argument("--rounds", type=_rounds, default=None, help="Max rebuttal rounds (default: DEBATE_MAX_ROUNDS or 2).")
    parser.add_argument("--review", action="store_true", help="Pause after framing to approve or edit the proposition.")
    parser.add_argument("--out", type=Path, default=None, help="Write the Markdown report to this file.")
    args = parser.parse_args()
    if args.out and (problem := _check_out(args.out)):  # before any paid model call
        print(f"--out: cannot write a report to {args.out} ({problem}). Give the name of a file.", file=sys.stderr)
        return 2

    calls, stop = CallCounter(), threading.Event()
    try:
        result = _interruptible(partial(
            run,
            args.question,
            calls=calls,
            mode=args.mode,
            depth=args.depth,
            max_rounds=args.rounds,
            on_update=_progress,
            on_interrupt=_ask_human if args.review else None,
            stop=stop,
        ))
    except KeyboardInterrupt:
        stop.set()
        print(f"Stopped after {calls.count} model calls.", file=sys.stderr)
        return INTERRUPTED
    except Exception as exc:
        if os.getenv("DEBATE_DEBUG") == "1":
            print(hide_keys(traceback.format_exc()), file=sys.stderr)
        print(f"Stopped after {calls.count} model calls: {explain(exc)}", file=sys.stderr)
        return 1
    state = result.state
    own = "".join(f", {role}: {name}" for role, name in result.roles.items())
    if result.finished_by:
        own += f", finished by {result.finished_by}"
    print(f"Model: {result.model}{own}\nModel calls: {calls.count} (limit {calls.limit})")
    if not state.get("plan_approved", True):
        print("Aborted at human review.")
        return 1

    report = render_markdown(state)
    if args.out:
        try:
            args.out.write_text(report, encoding="utf-8")
        except OSError as exc:  # the calls are spent, so do not lose the result
            print("\n" + report)
            print(f"The report could not be written to {args.out} ({exc}), so it is printed above.", file=sys.stderr)
            return 1
        print(f"\nReport written to {args.out}")
    else:
        print("\n" + report)
    return 0


if __name__ == "__main__":
    code = main()
    if code == INTERRUPTED:  # leave without waiting for calls that were already sent
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(code)
    sys.exit(code)
