"""The real website with a pretend AI: for looking at the pages without using any AI or search calls.

    python -m scripts.demo_site        then open http://127.0.0.1:8123 with the code "sample-code"

Everything it shows is a sample. Put "fail", "slow" or "hostile" in the topic to see those cases.
"""

from __future__ import annotations

import tempfile
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any
from unittest.mock import patch

import uvicorn
from fastapi import FastAPI

from debate import runner
from debate.schemas import DebatePlan, LinkChecks, Point, PointList, Ruling, Verdict
from tests.fakes import FAKE_TOOLS, MADE_UP_URL, REAL_URL, SEARCH_ONLY_URL, ScriptedModel
from web import app as web_app
from web import jobs
from web.store import Store

SAMPLE = "Sample text. One or two sentences that explain the point and why it matters to someone who has to decide."
TITLES = {"PRO": ["Wider choice of first jobs", "Lower living costs", "More control over the day"],
          "CON": ["Less learning from colleagues", "Harder to build a network", "Home may be a poor place to work"]}
HOSTILE = '<img src=x onerror=alert(1)> ' + "averyverylongword" * 8


class DemoModel(ScriptedModel):
    delay: float = 1.0

    def _generate(self, *args: Any, **kwargs: Any):
        time.sleep(self.delay)
        return super()._generate(*args, **kwargs)

    def _structured(self, schema: Any, messages: list):
        time.sleep(self.delay)
        text = str(messages[-1].content)
        if "slow" in text:
            time.sleep(10 * self.delay)
        if schema is DebatePlan:
            if "fail" in text:
                raise RuntimeError("Sample failure")
            word = " hostile" if "hostile" in text else ""
            return DebatePlan(kind="claim" if "claim" in text else "decision", proposition=f"This is a sample proposition{word}.",
                              pro_label="In favour", con_label="Against", criteria=["c"], pro_queries=["q"], con_queries=["q"])
        if schema is LinkChecks and TITLES["CON"][0] in text:
            checks = super()._structured(schema, messages).checks
            return LinkChecks(checks=[c.model_copy(update={"fit": "related"}) if c.point == 3 else c for c in checks])
        if schema is PointList:
            side = "PRO" if "Side: In favour" in text else "CON"
            links = [[REAL_URL], [SEARCH_ONLY_URL, MADE_UP_URL], [REAL_URL, SEARCH_ONLY_URL]]
            points = [Point(title=t, detail=SAMPLE, evidence="Sample evidence.", source_urls=u, strength=s)
                      for t, u, s in zip(TITLES[side], links, (8, 6, 5), strict=True)]
            if "hostile" in text:
                points[0] = points[0].model_copy(update={"title": HOSTILE, "detail": HOSTILE})
            return PointList(points=points)
        if schema is Verdict:
            outcomes = {"PRO": ("stands", "weakened", "refuted"), "CON": ("stands", "stands", "weakened")}
            rulings = [Ruling(side=s.lower(), title=HOSTILE if "hostile" in text and i == 0 else t, outcome=o, weight=6,
                              reason="Sample reason for this ruling.")
                       for s in ("PRO", "CON") for i, (t, o) in enumerate(zip(TITLES[s], outcomes[s], strict=True))]
            return Verdict(winner="con", confidence=0.72, claim_rating="mostly false" if "claim" in text else None, rulings=rulings,
                           summary="Sample text. The judge's short summary goes here, in two or three plain sentences.",
                           strongest_pro_point=TITLES["PRO"][0], strongest_con_point=TITLES["CON"][0],
                           key_uncertainties=["Sample question that could change the result."], next_steps=["Sample next step."])
        return super()._structured(schema, messages)


@contextmanager
def _app(delay: float) -> Iterator[FastAPI]:
    real_graph = runner.build_graph
    checked = {"tools": True, "function_calling": False, "json_schema": True, "calls": 3, "errors": []}
    graph = lambda **kw: real_graph(  # noqa: E731
        tools=FAKE_TOOLS, fact_checker=lambda claim: [{"url": REAL_URL, "title": "Sample fact-check", "text": "page"}], **kw)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder, \
            patch.object(runner, "get_llms", lambda *args: (DemoModel(delay=delay, continue_gate_rounds=0), {})), \
            patch.object(runner, "build_graph", graph), patch.object(web_app, "check_model", lambda *args: checked):
        store = Store(f"sqlite:///{folder}/demo.db")
        app = web_app.create_app(store, jobs.Jobs(store, daily_limit=1000))
        yield app


@contextmanager
def client(delay: float = 0):
    from fastapi.testclient import TestClient

    with _app(delay) as app, TestClient(app) as site:
        yield site


if __name__ == "__main__":
    with _app(delay=1.0) as demo:
        uvicorn.run(demo, host="127.0.0.1", port=8123, access_log=False)
