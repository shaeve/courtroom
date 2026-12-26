"""Run the claims in evaluation/claims.json for real and compare the ratings with their published answers.

    python -m scripts.score_claims google_genai:gemini-3.5-flash-lite      one debate for each claim, up to 34 calls each
    python -m scripts.score_claims google_genai:gemini-3.5-flash-lite --summary      only show the saved results

Results are saved after each claim, and a new start goes on where the last one stopped. Never change a claim, an answer or
the scoring rule once there are results. The key comes from the source's usual setting, such as GOOGLE_API_KEY.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

import httpx
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from debate import runner
from debate.agents import ask_structured
from debate.config import get_llm
from debate.providers import SOURCES
from debate.report import render_markdown
from debate.retry import is_used_up
from debate.state import DebateState
from debate.usage import CallCounter

FOLDER = Path(__file__).resolve().parent.parent / "evaluation"
MAX_CREDITS = 150  # Tavily, for the whole test
Rating = Literal["true", "mostly true", "mixed", "mostly false", "false", "unverifiable"]
RIGHT = {"false": ("false", "mostly false"), "true": ("true", "mostly true"), "mixed": ("mixed",)}
WRONG = {"false": ("true", "mostly true"), "true": ("false", "mostly false"), "mixed": ("true", "false")}


class Guess(BaseModel):
    claim_rating: Rating = Field(description="How accurate the claim is.")


def score(published: str, rating: str | None) -> Literal["right", "unsure", "wrong"]:
    return "right" if rating in RIGHT[published] else "wrong" if rating in WRONG[published] else "unsure"


def load_claims() -> list[dict]:
    return json.loads((FOLDER / "claims.json").read_text(encoding="utf-8"))


def _address(url: str) -> str:
    parts = urlsplit(url.lower())
    return parts.netloc.removeprefix("www.") + parts.path.rstrip("/") + "?" + parts.query


def details(state: DebateState, claim: dict) -> dict:
    """What is worth keeping of a finished debate. Pages appear only as short quoted passages."""
    points = [(side, p) for side in ("pro", "con") for p in state.get(f"{side}_points") or []]
    checks = [c for c in state.get("fact_checks") or [] if c["text"]]
    used = {url for _, p in points for url in [*p.source_urls, *(s.url for s in p.support)]} | {c["url"] for c in checks}
    verdict = state["verdict"]
    return {
        "kind": state["plan"].kind, "rating": verdict.claim_rating, "winner": verdict.winner, "confidence": verdict.confidence,
        "summary": verdict.summary, "own_page_used": _address(claim["source"]) in {_address(url) for url in used},
        "fact_checks_read": [c["url"] for c in checks],
        "links": [{"side": side, "point": p.title, **s.model_dump()} for side, p in points for s in p.support],
        "report": render_markdown(state),
    }


def run_all(claims: list[dict], folder: Path, model: str, *, debate: Callable[[str], dict], alone: Callable[[str], str | None],
            credits: Callable[[], int]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    mark = hashlib.sha256(json.dumps(claims, sort_keys=True).encode()).hexdigest()
    begun = folder / "begun.json"
    if not begun.exists():
        begun.write_text(json.dumps({"claims": mark, "model": model, "credits": credits(), "failures": {}}), encoding="utf-8")
    start = json.loads(begun.read_text(encoding="utf-8"))
    if (start["claims"], start["model"]) != (mark, model):
        raise ValueError(f"The claims or the model changed after the first result in {folder}. Use a new folder for a new test.")
    for claim in claims:
        file = folder / f"claim-{claim['id']:02}.json"
        if file.exists():
            continue
        if credits() - start["credits"] >= MAX_CREDITS:
            raise RuntimeError(f"The {MAX_CREDITS} search credits for this test are used up.")
        failures = start["failures"].setdefault(str(claim["id"]), [])
        for last in (False, True):
            try:
                guess = alone(claim["claim"])
                result = debate(claim["claim"])
                break
            except Exception as exc:
                failures.append(type(exc).__name__)  # the message could hold a key
                begun.write_text(json.dumps(start), encoding="utf-8")
                if last or is_used_up(exc):
                    raise
        if result["model"] != model:
            raise ValueError(f"The debate ran on {result['model']}, not on {model}.")
        saved = {"id": claim["id"], "claim": claim["claim"], "without_research": guess, "failures": failures} | result
        file.write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        print(f"{claim['id']}. {score(claim['published'], result['rating'])}: {result['rating']} (published: {claim['published']})", flush=True)


def summary(claims: list[dict], folder: Path) -> str:
    rows = ["| # | Claim | Published answer | Debate | | Confidence | Without research | Own page used |", "|---|---|---|---|---|---|---|---|"]
    debates, alone, own, done = Counter(), Counter(), 0, 0
    for claim in claims:
        file = folder / f"claim-{claim['id']:02}.json"
        if not file.exists():
            continue
        r = json.loads(file.read_text(encoding="utf-8"))
        result, guess = score(claim["published"], r["rating"]), score(claim["published"], r["without_research"])
        debates[result] += 1
        alone[guess] += 1
        own += r["own_page_used"]
        done += 1
        rows.append(f"| {claim['id']} | {claim['claim']} | {claim['published']} ([{claim['source_name']}]({claim['source']})) | {r['rating'] or 'no rating'} | "
                    f"**{result}** | {r['confidence']:.0%} | {r['without_research']} ({guess}) | {'yes' if r['own_page_used'] else 'no'} |")

    def line(name: str, c: Counter) -> str:
        return f"{name}: {c['right']} of {done} right, {c['unsure']} unsure, {c['wrong']} wrong."

    return "\n".join([line("Debates", debates), "", line("Without research", alone), "",
                      f"The published answer's own page was used for {own} of {done} claims.", "", *rows]) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("model")
    parser.add_argument("--summary", action="store_true", help="only show the saved results")
    args = parser.parse_args()
    claims, folder = load_claims(), FOLDER / "results" / args.model.replace(":", "_").replace("/", "_")
    if not args.summary:
        key = os.environ[SOURCES[args.model.partition(":")[0]].key_setting].strip()
        llm = get_llm(args.model)

        def alone(claim: str) -> str:
            messages = [SystemMessage(content="Rate how accurate the claim is, from what you know."), HumanMessage(content=claim)]
            return ask_structured(llm, Guess, messages).claim_rating

        def debate(claim: str) -> dict:
            calls, began = CallCounter(), time.monotonic()
            run = runner.run(claim, calls=calls, depth="quick", max_rounds=1, spec=args.model, api_key=key)  # as on the website
            about = next(c for c in claims if c["claim"] == claim)
            return {"model": run.model, "calls": calls.count, "seconds": round(time.monotonic() - began)} | details(run.state, about)

        def credits() -> int:
            reply = httpx.get("https://api.tavily.com/usage", headers={"Authorization": f"Bearer {os.environ['TAVILY_API_KEY'].strip()}"}, timeout=20)
            return reply.raise_for_status().json()["account"]["plan_usage"]

        run_all(claims, folder, args.model, debate=debate, alone=alone, credits=credits)
    print(summary(claims, folder))


if __name__ == "__main__":
    main()
