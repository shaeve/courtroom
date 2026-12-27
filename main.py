"""CLI.

  python main.py "Is it true that drinking hot water cures the flu?"            # full debate + judge
  python main.py "Should I start a drone startup?" --mode pros --out pros.md     # long pros chart only
  python main.py "Pineapple on pizza" --mode cons --depth deep                   # long cons chart only
"""

from __future__ import annotations

import argparse
import os
import sys
import traceback
from pathlib import Path

from debate.errors import explain, hide_keys
from debate.report import render_markdown
from debate.runner import run
from debate.usage import CallCounter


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
    answer = input("Enter = approve, type a new proposition to edit it, 'n' = abort: ").strip()
    if answer.lower() == "n":
        return False
    return answer or True


def main() -> int:
    parser = argparse.ArgumentParser(description="Pro vs Con multi-agent debate with web research (LangGraph).")
    parser.add_argument("question", help="Any idea, claim/rumour to fact-check, question, or fun topic.")
    parser.add_argument("--mode", choices=["both", "pros", "cons"], default="both",
                        help="both = full debate + judge (default); pros / cons = one long detailed chart only.")
    parser.add_argument("--depth", choices=["quick", "standard", "deep"], default="standard", help="Research effort.")
    parser.add_argument("--rounds", type=int, default=None, help="Max rebuttal rounds (default: DEBATE_MAX_ROUNDS or 2).")
    parser.add_argument("--review", action="store_true", help="Pause after framing to approve or edit the proposition.")
    parser.add_argument("--out", type=Path, default=None, help="Write the Markdown report to this file.")
    args = parser.parse_args()
    if args.out:  # before the run, so a bad path fails before any paid model call
        args.out.parent.mkdir(parents=True, exist_ok=True)

    calls = CallCounter()
    try:
        result = run(
            args.question,
            calls=calls,
            mode=args.mode,
            depth=args.depth,
            max_rounds=args.rounds,
            on_update=_progress,
            on_interrupt=_ask_human if args.review else None,
        )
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
        args.out.write_text(report, encoding="utf-8")
        print(f"\nReport written to {args.out}")
    else:
        print("\n" + report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
