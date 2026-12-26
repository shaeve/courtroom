"""A scripted chat model + fake tools so the whole graph can run offline, deterministically."""

from __future__ import annotations

import re
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import tool
from pydantic import Field

from debate.schemas import DebatePlan, GateDecision, LinkCheck, LinkChecks, Point, PointList, Ruling, Verdict

REAL_URL = "https://example.com/a"
MADE_UP_URL = "https://made-up.example/zzz"
SEARCH_ONLY_URL = "https://example.com/search-only"
LINKED_URL = "https://example.com/linked-inside-page"


@tool(response_format="content_and_artifact")
def web_search(query: str):
    """Fake search."""
    text = f"[1] Result for {query}\n    {REAL_URL}\n    snippet\n[2] Other\n    {SEARCH_ONLY_URL}\n    snippet"
    return text, {"ok": True, "urls": [REAL_URL, SEARCH_ONLY_URL]}


@tool(response_format="content_and_artifact")
def fetch_page(url: str):
    """Fake page fetch: the made-up URL fails, every other page links to LINKED_URL."""
    if url == MADE_UP_URL:
        return f"Cannot fetch {url}: 404", {"ok": False, "urls": []}
    text = f"page text for {url}, see also {LINKED_URL}"
    return text, {"ok": True, "urls": [url], "text": text}


@tool(response_format="content_and_artifact")
def calculator(expression: str):
    """Fake calculator."""
    return "42", {"ok": True, "urls": []}


FAKE_TOOLS = [web_search, fetch_page, calculator]


class ScriptedModel(BaseChatModel):
    """Behaves like an LLM: searches once, then answers; structured calls return canned schemas.

    When researching (the task lists starting queries) it also reads REAL_URL, as the prompt asks.
    """

    tools_bound: bool = False
    winner_side: str = "pro"  # which side's points 'stand' (the other side is refuted)
    continue_gate_rounds: int = 1  # gate says 'continue' for this many rounds, then 'stop'
    shared: dict = Field(default_factory=lambda: {"gate_calls": 0, "structured": []})

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools: Any, **kwargs: Any) -> "ScriptedModel":
        return self.model_copy(update={"tools_bound": True})

    def _generate(self, messages: list[BaseMessage], stop=None, run_manager=None, **kwargs: Any) -> ChatResult:
        called = {m.name for m in messages if isinstance(m, ToolMessage)}
        researching = any("Suggested starting queries" in str(m.content) for m in messages)
        if self.tools_bound and "web_search" not in called:
            msg = AIMessage(content="", tool_calls=[{"name": "web_search", "args": {"query": "evidence"}, "id": "call_1"}])
        elif self.tools_bound and researching and "fetch_page" not in called:
            msg = AIMessage(content="", tool_calls=[{"name": "fetch_page", "args": {"url": REAL_URL}, "id": "call_2"}])
        else:
            msg = AIMessage(content=f"Dossier/argument citing {REAL_URL} and {MADE_UP_URL}.")
        return ChatResult(generations=[ChatGeneration(message=msg)])

    def with_structured_output(self, schema: Any, **kwargs: Any):
        return RunnableLambda(lambda msgs: self._structured(schema, msgs))

    # ------------------------------------------------------------------ canned structured outputs
    def _structured(self, schema: Any, messages: list[BaseMessage]):
        name = schema.__name__
        self.shared["structured"].append(name)
        if name == "DebatePlan":
            return DebatePlan(
                kind="claim", proposition="Hot water cures the flu.", pro_label="The claim is TRUE",
                con_label="The claim is FALSE or misleading", criteria=["evidence", "mechanism"],
                pro_queries=["hot water flu cure"], con_queries=["hot water flu myth"],
            )
        if name == "PointList":
            side = "PRO" if "Side: The claim is TRUE" in messages[-1].content else "CON"
            return PointList(points=[
                Point(title=f"{side} point {i}", detail="d", evidence="e", source_urls=[REAL_URL, MADE_UP_URL], strength=s)
                for i, s in enumerate([5, 9, 7], 1)
            ])
        if name == "LinkChecks":  # every page supports every point that cites it, with its first line
            text = messages[-1].content
            lines = {int(n): line for n, line in re.findall(r"^PAGE (\d+): .*\n(.*)$", text, re.M)}
            return LinkChecks(checks=[
                LinkCheck(point=int(point), page=page, passage=lines[page], about="a", fit="direct")
                for point, pages in re.findall(r"^POINT (\d+) \(cites page ([\d, ]+)\)", text, re.M)
                for page in map(int, pages.split(", "))
            ])
        if name == "GateDecision":
            self.shared["gate_calls"] += 1
            more = self.shared["gate_calls"] <= self.continue_gate_rounds
            return GateDecision(should_continue=more, reason="scripted", focus_for_next_round="the key gap" if more else "")
        if name == "Verdict":
            text = messages[-1].content
            rulings = []
            sections = {
                "pro": re.search(r"PRO points:\n(.*?)\n\nCON points:", text, re.S).group(1),
                "con": re.search(r"CON points:\n(.*?)\n\nRebuttal transcript:", text, re.S).group(1),
            }
            for side, section in sections.items():
                for title in re.findall(r"^\d+\. (.+?) \[strength", section, flags=re.M):
                    outcome = "stands" if side == self.winner_side else "refuted"
                    rulings.append(Ruling(side=side, title=title, outcome=outcome, weight=5, reason="scripted"))
            return Verdict(
                winner=self.winner_side, confidence=0.8, summary="Scripted summary.", claim_rating="false",
                rulings=rulings, strongest_pro_point="p", strongest_con_point="c",
                key_uncertainties=["u"], next_steps=["n"],
            )
        raise AssertionError(f"unexpected schema {name}")


class AlwaysToolsModel(BaseChatModel):
    """Never stops asking for tools unless unbound - used to test the tool budget."""

    tools_bound: bool = False

    @property
    def _llm_type(self) -> str:
        return "always-tools"

    def bind_tools(self, tools: Any, **kwargs: Any) -> "AlwaysToolsModel":
        return self.model_copy(update={"tools_bound": True})

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        n = sum(isinstance(m, ToolMessage) for m in messages)
        if self.tools_bound:
            msg = AIMessage(content="", tool_calls=[{"name": "web_search", "args": {"query": "q"}, "id": f"call_{n}"}])
        else:
            msg = AIMessage(content="forced final answer")
        return ChatResult(generations=[ChatGeneration(message=msg)])


class BatchModel(AlwaysToolsModel):
    """Requests `calls` (name, args) all at once on its first turn, then answers. Records every request it receives."""

    calls: list = Field(default_factory=list)
    requests: list = Field(default_factory=list)  # shared with the bound copy, because model_copy is shallow

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.requests.append(list(messages))
        if self.tools_bound and not any(isinstance(m, ToolMessage) for m in messages):
            calls = [{"name": n, "args": a, "id": f"call_{i}"} for i, (n, a) in enumerate(self.calls)]
            msg = AIMessage(content="", tool_calls=calls)
        else:
            msg = AIMessage(content="final answer")
        return ChatResult(generations=[ChatGeneration(message=msg)])
