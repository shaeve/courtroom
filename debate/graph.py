"""The debate workflow, orchestrated with LangGraph.

mode = "both"  (full debate)

    START -> frame -> [approve_plan?] -+-> pro_research (tool agent: search + read pages) -+
                                       |                                                  |
                                       +-> con_research (tool agent: search + read pages) +-> lists_ready
                                                                                               |
                          +--------------------------------------------------------------------+
                          v
                   pro_rebut || con_rebut (parallel, may fact-check with tools) -> gate (moderator)
                          ^                                                          |
                          +------------------(continue)-----------------------------+
                                                                                     +--(stop)--> judge -> END

mode = "pros" or "cons": only that side's research node runs (deeper, longer list) and the graph ends - a
detailed one-sided chart with no debate and no judge.
"""

from __future__ import annotations

import logging
import re
import threading
import uuid
from typing import Any, Callable, Mapping, Sequence

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import BaseTool
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from debate import factcheck, prompts
from debate.agents import _norm, ask_structured, build_tool_agent, run_agent, verify_sources
from debate.config import DEPTHS, DETAILED_CHART_MIN_POINTS, ROLES, get_llms, get_max_rounds, get_role_specs, max_searches
from debate.schemas import DebatePlan, GateDecision, LinkChecks, Point, PointList, Turn, Verdict, match_rulings
from debate.retry import SideStop, Stopped
from debate.sources import open_cited, read_public, with_opened
from debate.state import DebateInput, DebateState
from debate.support import apply_checks, own_quotes
from debate.tools import ALL_TOOLS, _untrusted
from debate.usage import CallLimitReached

log = logging.getLogger("debate")

# State types that may be deserialized from a checkpoint. Keep langgraph.json in step (a test checks it).
CHECKPOINT_TYPES = [("debate.schemas", name) for name in ("DebatePlan", "Point", "Support", "Turn", "Verdict", "Ruling")]


def default_checkpointer() -> MemorySaver:
    """In-memory checkpointer that explicitly allow-lists our state types (safe msgpack deserialization).

    Swap for SqliteSaver / PostgresSaver to make debates resumable across restarts.
    """
    return MemorySaver(serde=JsonPlusSerializer(allowed_msgpack_modules=CHECKPOINT_TYPES))


LONG_INPUT = 300  # characters; a longer input is also passed on in full, because one sentence cannot hold it
MAX_TOPIC = 2000
OWN_TEXT = "THE USER'S OWN TEXT"  # stands where a web page has its address
MAX_CHECKED_PAGES = 8  # for each side, in one request
NO_REBUTTAL = "(The model returned no rebuttal.)"
SIDE_LABEL = {"pro": "pro_label", "con": "con_label"}
SIDE_QUERIES = {"pro": "pro_queries", "con": "con_queries"}


def _plan_block(state: DebateState) -> str:
    plan = state["plan"]
    criteria = "\n".join(f"- {c}" for c in plan.criteria)
    return (
        f"Topic type: {plan.kind}\nProposition: {plan.proposition}\n"
        f"PRO argues: {plan.pro_label}\nCON argues: {plan.con_label}\nCriteria:\n{criteria}"
        + _full_text_block(state["question"])
    )


def _full_text_block(question: str) -> str:
    """A longer input in full, for everyone who argues or judges. A short one is already covered by the proposition."""
    if len(question) <= LONG_INPUT:
        return ""
    text = question if len(question) <= MAX_TOPIC else question[:MAX_TOPIC] + " (cut off here)"
    return f"\n\n{prompts.FULL_TEXT}\n{_untrusted(text)}"


def _stops_the_other_side(node):
    """PRO and CON run together. If one fails for good, the other should not go on waiting and spending calls."""
    def run(state: DebateState, config: RunnableConfig):
        try:
            return node(state, config)
        except Exception as exc:
            stop = config["configurable"].get("stop")
            if stop:
                stop.fail(exc)
            raise
    return run


def _fact_check_block(checks: list[dict]) -> str:
    """Text to add to a request, or nothing."""
    if not checks:
        return ""
    blocks = [f"{c['title']}\nURL: {c['url']}\n{c['text'] or '(page not read)'}" for c in checks]
    return f"\n\n{prompts.FACT_CHECKS}\n" + _untrusted("\n\n".join(blocks))


def _opened_pages_block(pages: dict[str, str]) -> str:
    """Text to add to a request, or nothing. A dossier may name its sources and leave out their addresses."""
    if not pages:
        return ""
    return f"{prompts.OPENED_PAGES}\n" + _untrusted("\n".join(f"{url}\n  {begins}" for url, begins in pages.items())) + "\n\n"


def _linked(points: list[Point]) -> bool:
    """Does any point link to a page that was opened?"""
    return any(p.source_urls for p in points)


def _page_text(url: str, texts: dict[str, str]) -> str:
    """What was read at this address. Capitals can matter in an address, so a loose match comes last."""
    exact = {known.strip().rstrip("/"): text for known, text in texts.items() if text}
    return exact.get(url.strip().rstrip("/")) or {_norm(known): text for known, text in exact.items()}.get(_norm(url), "")


def _check_request(points: list[Point], urls: list[str], pages: dict[str, str], own: str = "") -> str:
    """The points with the numbers of the pages they cite, then all pages. The user's own text is the last page, for every point."""
    last = [str(len(urls) + 1)] if own else []
    cited = {n: ", ".join([str(urls.index(u) + 1) for u in p.source_urls if u in urls] + last) for n, p in enumerate(points, 1)}
    if own:
        urls, pages = [*urls, OWN_TEXT], pages | {OWN_TEXT: own}
    claims = "\n\n".join(f"POINT {n} (cites {'page ' + cited[n] if cited[n] else 'no page'}): {p.title}\n{p.detail}\nEvidence: {p.evidence}"
                         for n, p in enumerate(points, 1))
    fake = re.compile(r"^\s*(?=(?:END OF )?PAGE \d|POINT \d)", re.I | re.M)  # a page must not look like several
    texts = "\n\n".join(f"PAGE {n}: {url}\n{fake.sub('> ', pages[url])}\nEND OF PAGE {n}" for n, url in enumerate(urls, 1))
    return f"{claims}\n\n{_untrusted(texts)}"


def _format_points(points: list[Point]) -> str:
    if not points:
        return "(none)"
    out = []
    for i, p in enumerate(points, 1):
        direct = [s.url for s in p.support if s.fit == "direct"]
        related = [s.url for s in p.support if s.fit == "related"]
        unchecked = [url for url in p.source_urls if url not in direct]
        src = f"VERIFIED sources (the page was read and a passage on it supports the point): {', '.join(direct)}" if direct else "NO VERIFIED SOURCE"
        if unchecked:
            src += f"\n   READ pages (it was not checked whether it supports the point): {', '.join(unchecked)}"
        if related:
            src += f"\n   RELATED pages (they do not prove the point): {', '.join(related)}"
        if p.search_only_urls:
            src += f"\n   SEARCH-ONLY sources (seen in results, page NOT read): {', '.join(p.search_only_urls)}"
        if p.support:
            src += "\n   Passages:\n" + _untrusted("\n".join(f"{s.url}: {s.passage}" for s in p.support))
        if p.own_text:
            src += "\n   THE USER'S TEXT SAYS (not independently checked):\n" + _untrusted(p.own_text)
        out.append(f"{i}. {p.title} [strength {p.strength}/10]\n   {p.detail}\n   Evidence: {p.evidence}\n   {src}")
    return "\n".join(out)


def build_graph(
    llm: BaseChatModel | None = None,
    role_llms: Mapping[str, BaseChatModel] | None = None,
    tools: Sequence[BaseTool] | None = None,
    checkpointer: BaseCheckpointSaver | None = None,
    human_review: bool = False,
    depth: str = "standard",
    hosted: bool = False,
    fact_checker: Callable[[str], list[dict]] | None = None,
    page_reader: Callable[[str], str] | None = None,
):
    """Assemble and compile the debate graph. Pass fake models/tools in tests.

    `llm` plays every role that `role_llms` does not name ("pro", "con", "judge", "moderator").
    hosted=True is for LangGraph servers: the server supplies storage, callers may set only the
    DebateInput keys, and DEBATE_MAX_ROUNDS becomes a ceiling they cannot raise.
    Published fact-checks are looked up, and cited pages opened, for real only with the real tools; fake tools need a
    fake fact_checker and page_reader.
    """
    if llm is None:
        llm, role_llms = get_llms(None, get_role_specs())
    llms = {role: (role_llms or {}).get(role, llm) for role in ROLES}
    if fact_checker is None:
        fact_checker = factcheck.find_fact_checks if tools is None else lambda claim: []
    if page_reader is None and tools is None:
        page_reader = read_public
    tools = list(tools) if tools is not None else list(ALL_TOOLS)
    cfg = DEPTHS[depth]

    # One tool-calling agent per role. "Detailed" researchers get double the budget for one-sided charts.
    budgets = {detailed: cfg.research_tool_calls * (2 if detailed else 1) for detailed in (False, True)}
    turns = {detailed: cfg.research_turns * (2 if detailed else 1) for detailed in (False, True)}
    researchers = {
        (side, detailed): build_tool_agent(llms[side], tools, budget, max_searches(budget), turns[detailed])
        for side in ("pro", "con")
        for detailed, budget in budgets.items()
    }
    rebutters = {
        side: build_tool_agent(llms[side], tools, cfg.rebuttal_tool_calls, max_searches(cfg.rebuttal_tool_calls))
        for side in ("pro", "con")
    }

    # ---- nodes -----------------------------------------------------------------

    def frame(state: DebateState, config: RunnableConfig):
        question = state["question"]
        system = prompts.MODERATOR_FRAME + (f"\n\n{prompts.FRAME_LONG}" if len(question) > LONG_INPUT else "")
        plan = ask_structured(
            llms["moderator"], DebatePlan, [SystemMessage(content=system), HumanMessage(content=question)], config
        )
        update = {"plan": plan, "round": 0, "plan_approved": not human_review, "focus": "", "fact_checks": []}
        # Clear whatever an earlier debate on this thread left behind (None resets the additive keys).
        update |= {key: None for key in ("transcript", "gate_log", "tool_calls_total")}
        update |= {key: None for key in ("pro_points", "con_points", "verdict") if key in state}
        return update

    def approve_plan(state: DebateState):
        """Pause the graph; a human can approve, edit the proposition, or abort."""
        plan = state["plan"]
        answer = interrupt(
            {"type": "approve_plan", "kind": plan.kind, "proposition": plan.proposition,
             "pro_label": plan.pro_label, "con_label": plan.con_label, "criteria": plan.criteria}
        )
        if answer is False:
            return {"plan_approved": False}
        if isinstance(answer, str) and answer.strip():
            new = answer.strip()  # and no longer the searches for the old one
            return {"plan": plan.model_copy(update={"proposition": new, "pro_queries": [new], "con_queries": [new]}), "plan_approved": True}
        return {"plan_approved": True}

    def fact_check(state: DebateState):
        return {"fact_checks": fact_checker(state["plan"].proposition)}

    def check_links(side: str, points: list[Point], texts: dict[str, str], extra: set[str], own: str, config: RunnableConfig) -> list[Point]:
        """Keep only the links whose page supports the point, and find quotes from the user's own text.

        By the moderator, because the side chose the links itself.
        """
        first: dict[str, str] = {}  # one spelling for each address
        # What the model says about support or quotes itself counts for nothing.
        points = [p.model_copy(update={"support": [], "own_text": "", "source_urls": list(dict.fromkeys(first.setdefault(u.strip().rstrip("/"), u) for u in p.source_urls))})
                  for p in points]
        pages = {url: text for url in first.values() if (text := _page_text(url, texts))}
        cited = {_norm(url) for url in pages}
        pages |= {url: text for url, text in texts.items() if text and _norm(url) not in cited}  # models name the wrong page now and then
        pages = dict(list(pages.items())[:MAX_CHECKED_PAGES])
        urls = list(pages)
        if not points or not (urls or own):
            return points
        system = prompts.CHECK_LINKS + (f"\n\n{prompts.CHECK_OWN_TEXT}" if own else "")
        try:
            checks = ask_structured(llms["moderator"], LinkChecks, [
                SystemMessage(content=system), HumanMessage(content=_check_request(points, urls, pages, own))], config)
        except (Stopped, CallLimitReached):
            raise
        except Exception as exc:  # noqa: BLE001 - the debate is worth more than the check, and the links say "not checked"
            log.warning("The links of %s could not be checked: %s", side.upper(), type(exc).__name__)
            return points
        return own_quotes(apply_checks(points, urls, pages, checks, extra), checks, len(urls) + 1, own)

    def make_research_node(side: str):
        def research(state: DebateState, config: RunnableConfig):
            plan, mode = state["plan"], state.get("mode", "both")
            detailed = mode != "both"
            n_points = max(cfg.points, DETAILED_CHART_MIN_POINTS) if detailed else cfg.points
            label = getattr(plan, SIDE_LABEL[side])
            system = prompts.RESEARCHER.format(
                SIDE=side.upper(), label=label, proposition=plan.proposition, points=n_points,
                turns=turns[detailed], budget=budgets[detailed], searches=max_searches(budgets[detailed]),
            )
            task = (
                f"{_plan_block(state)}\n\nSuggested starting queries:\n"
                + "\n".join(f"- {q}" for q in getattr(plan, SIDE_QUERIES[side]))
            )
            checks = state.get("fact_checks") or []
            task += _fact_check_block(checks)
            run = run_agent(researchers[(side, detailed)], system, task, config)
            if not run.text:  # extracting points from nothing would invent a debate
                raise ValueError(f"The {side.upper()} researcher returned no text, so there is nothing to debate.")

            pages = {c["url"]: c["title"] for c in checks if c["text"]} | run.pages  # code opened the first ones for both sides
            request = [
                SystemMessage(content=prompts.EXTRACT_POINTS.format(points=n_points, side=side.upper())),
                HumanMessage(content=f"Proposition: {plan.proposition}\nSide: {label}\n\n{_opened_pages_block(pages)}"
                                     f"Research dossier:\n{_untrusted(run.text)}"),
            ]

            def extract(messages: list[BaseMessage]) -> list[Point]:
                found = ask_structured(llms[side], PointList, messages, config).points
                return verify_sources(found, set(pages), run.urls_in_search | {c["url"] for c in checks})

            points = extract(request)
            if points and pages and not _linked(points):  # models forget the links now and then: one retry, on the spare calls
                first = AIMessage(content=PointList(points=points).model_dump_json())
                try:
                    again = extract([*request, first, HumanMessage(content=prompts.LINKS_RETRY)])
                except (Stopped, CallLimitReached):
                    raise
                except Exception as exc:  # noqa: BLE001 - the first list is still good
                    log.warning("Asking %s for its links again failed: %s", side.upper(), type(exc).__name__)
                    again = []
                if _linked(again) and len(again) >= len(points):
                    points = again
                else:
                    log.warning("%s opened %d pages, but no point links to one.", side.upper(), len(pages))
            points = sorted(points, key=lambda p: -p.strength)[:n_points]
            # A claim is never quoted: a pasted rumour would seem to support itself.
            own = state["question"][:MAX_TOPIC] if plan.kind != "claim" and len(state["question"]) > LONG_INPUT else ""
            extra = open_cited(points, page_reader) if page_reader else {}
            points = with_opened(points, extra)
            texts = {c["url"]: c["text"] for c in checks if c["text"]} | run.texts | extra
            points = check_links(side, points, texts, set(extra), own, config)
            return {f"{side}_points": points, "tool_calls_total": run.tool_calls}

        return research

    def lists_ready(state: DebateState):
        return {"round": 0}

    def make_rebuttal_node(side: str):
        other = "con" if side == "pro" else "pro"

        def rebut(state: DebateState, config: RunnableConfig):
            plan = state["plan"]
            this_round = state.get("round", 0) + 1
            mine, theirs = state.get(f"{side}_points", []), state.get(f"{other}_points", [])
            parts = [_plan_block(state), f"YOUR points:\n{_format_points(mine)}", f"OPPONENT's points:\n{_format_points(theirs)}"]
            last = [t.content for t in state.get("transcript", []) if t.side == other and t.round == this_round - 1]
            if last:
                parts.append("Opponent's last rebuttal:\n" + _untrusted("\n\n".join(last)))
            if state.get("focus"):
                parts.append(f"Moderator focus for this round: {state['focus']}")
            system = prompts.REBUTTAL.format(SIDE=side.upper(), label=getattr(plan, SIDE_LABEL[side]))
            run = run_agent(rebutters[side], system, "\n\n".join(parts), config)
            turn = Turn(side=side, round=this_round, content=run.text or NO_REBUTTAL, tools_used=run.tools_used)  # type: ignore[arg-type]
            return {"transcript": [turn], "tool_calls_total": run.tool_calls}

        return rebut

    def gate(state: DebateState, config: RunnableConfig):
        completed = state.get("round", 0) + 1
        cap = state.get("max_rounds") or get_max_rounds()
        if hosted:
            cap = min(cap, get_max_rounds())
        if completed >= cap:
            return {"round": completed, "continue_debate": False, "gate_log": [f"round {completed}: stop (max rounds {cap})"]}
        recent = "\n\n".join(f"[{t.side.upper()}] {t.content}" for t in state["transcript"] if t.round == completed)
        decision = ask_structured(
            llms["moderator"], GateDecision,
            [SystemMessage(content=prompts.GATE),
             HumanMessage(content=f"{_plan_block(state)}\n\nRound {completed} of max {cap}:\n{_untrusted(recent)}")],
            config,
        )
        return {
            "round": completed,
            "continue_debate": decision.should_continue,
            "focus": decision.focus_for_next_round if decision.should_continue else "",
            "gate_log": [f"round {completed}: {'continue' if decision.should_continue else 'stop'} - {decision.reason}"],
        }

    def judge(state: DebateState, config: RunnableConfig):
        transcript = "\n\n".join(
            f"Round {t.round} - {t.side.upper()}:\n{t.content}"
            for t in sorted(state["transcript"], key=lambda t: (t.round, t.side))
        )
        brief = (
            f"{_plan_block(state)}\n\nPRO points:\n{_format_points(state.get('pro_points', []))}\n\n"
            f"CON points:\n{_format_points(state.get('con_points', []))}\n\nRebuttal transcript:\n{_untrusted(transcript)}"
            + _fact_check_block(state.get("fact_checks") or [])
        )

        quoted = any(p.own_text for p in state.get("pro_points", []) + state.get("con_points", []))
        system = prompts.JUDGE + (f"\n\n{prompts.JUDGE_OWN_TEXT}" if quoted else "")

        def rule(text: str) -> Verdict:
            verdict = ask_structured(
                llms["judge"], Verdict, [SystemMessage(content=system), HumanMessage(content=text)], config
            )
            _, _, unruled = match_rulings(verdict, state.get("pro_points", []), state.get("con_points", []))
            rating = verdict.claim_rating if state["plan"].kind == "claim" else None  # a decision is not true or false
            return verdict.model_copy(update={"unruled_points": unruled, "claim_rating": rating})

        verdict = rule(brief)
        if verdict.incomplete:  # one retry, then report the gap instead of hiding it
            missing = "\n".join(f"- {point}" for point in verdict.unruled_points)
            try:
                retry = rule(f"{brief}\n\n{prompts.JUDGE_RETRY}\n{missing}")
            except Stopped:
                raise
            except Exception as exc:  # noqa: BLE001 - even the call limit: an incomplete verdict is better than none
                log.warning("Asking the judge again failed: %s", type(exc).__name__)
                retry = verdict
            if len(retry.unruled_points) < len(verdict.unruled_points):
                verdict = retry
        return {"verdict": verdict}

    # ---- routing ---------------------------------------------------------------

    def after_plan(state: DebateState):
        if not state.get("plan_approved", True):
            return END
        return "fact_check" if state["plan"].kind == "claim" else start_research(state)

    def start_research(state: DebateState):
        return {"both": ["pro_research", "con_research"], "pros": "pro_research", "cons": "con_research"}[
            state.get("mode", "both")
        ]

    def after_frame(state: DebateState):
        return "approve_plan" if human_review else after_plan(state)

    def after_research(state: DebateState):
        return "lists_ready" if state.get("mode", "both") == "both" else END

    def after_gate(state: DebateState):
        return ["pro_rebut", "con_rebut"] if state.get("continue_debate") else "judge"

    # ---- wiring ----------------------------------------------------------------

    g = StateGraph(DebateState, input_schema=DebateInput if hosted else None)
    g.add_node("frame", frame)
    g.add_node("approve_plan", approve_plan)
    g.add_node("fact_check", fact_check)
    g.add_node("pro_research", _stops_the_other_side(make_research_node("pro")))
    g.add_node("con_research", _stops_the_other_side(make_research_node("con")))
    g.add_node("lists_ready", lists_ready)
    g.add_node("pro_rebut", _stops_the_other_side(make_rebuttal_node("pro")))
    g.add_node("con_rebut", _stops_the_other_side(make_rebuttal_node("con")))
    g.add_node("gate", gate)
    g.add_node("judge", judge)

    g.add_edge(START, "frame")
    g.add_conditional_edges("frame", after_frame, ["approve_plan", "fact_check", "pro_research", "con_research", END])
    g.add_conditional_edges("approve_plan", after_plan, ["fact_check", "pro_research", "con_research", END])
    g.add_conditional_edges("fact_check", start_research, ["pro_research", "con_research"])
    g.add_conditional_edges("pro_research", after_research, ["lists_ready", END])
    g.add_conditional_edges("con_research", after_research, ["lists_ready", END])
    g.add_edge("lists_ready", "pro_rebut")
    g.add_edge("lists_ready", "con_rebut")
    g.add_edge(["pro_rebut", "con_rebut"], "gate")  # join: gate waits for BOTH debaters
    g.add_conditional_edges("gate", after_gate, ["pro_rebut", "con_rebut", "judge"])
    g.add_edge("judge", END)

    if hosted:
        return g.compile()
    return g.compile(checkpointer=checkpointer or default_checkpointer())


def run_debate(
    question: str,
    *,
    graph=None,
    mode: str = "both",
    max_rounds: int | None = None,
    thread_id: str | None = None,
    on_update: Callable[[str, dict[str, Any]], None] | None = None,
    on_interrupt: Callable[[dict[str, Any]], Any] | None = None,
    callbacks: list | None = None,
    stop: threading.Event | None = None,
    resume: bool = False,
) -> DebateState:
    """Run to completion, streaming node updates and handling human-review interrupts.

    on_update(node_name, update) is called after every node finishes.
    on_interrupt(payload) must return the resume value (True / False / edited str).
    callbacks are LangChain callback handlers, for example a CallCounter.
    Setting `stop` ends the run before its next model call.
    `resume` goes on with the debate that failed on `thread_id`: finished steps are kept, only the failed ones run again.
    The graph must then have the same steps and checkpointer; its models may be different.
    """
    side_stop = SideStop(stop or threading.Event())
    graph = graph or build_graph(human_review=on_interrupt is not None)
    config: RunnableConfig = {"configurable": {"thread_id": thread_id or str(uuid.uuid4()), "stop": side_stop}, "callbacks": callbacks or []}
    payload: Any = None if resume else {
        "question": question,
        "mode": mode,
        "max_rounds": max_rounds or get_max_rounds(),
        "transcript": [],
        "gate_log": [],
    }
    while True:
        interrupted = None
        try:
            for chunk in graph.stream(payload, config, stream_mode="updates"):
                for node, update in chunk.items():
                    if node == "__interrupt__":
                        interrupted = update[0].value
                    elif node != "__metadata__" and on_update and update is not None:
                        on_update(node, update)
        except Stopped:
            if side_stop.cause:
                raise side_stop.cause
            raise
        if interrupted is None:
            break
        if on_interrupt is None:
            raise RuntimeError("Graph paused for human review but no on_interrupt handler was given.")
        payload = Command(resume=on_interrupt(interrupted))
    return graph.get_state(config).values
