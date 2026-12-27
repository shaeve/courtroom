"""Runs one debate at a time in the background and saves its progress."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from typing import Any

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.exc import TimeoutError as DatabaseTimeout

from debate.errors import explain
from debate.report import render_markdown
from debate.retry import is_used_up
from debate.runner import SPARE_CALLS, RunResult, run, worst_case_calls
from debate.schemas import Point, compute_tally, match_rulings
from debate.state import DebateState
from debate.usage import CallCounter, CallLimitReached
from web.store import Store, today

DEPTH, ROUNDS = "quick", 1  # not a visitor's choice: they decide the cost
TIME_LIMIT = 600  # seconds
SAVE_WAITS = (1, 5, 20)  # seconds between tries to save a finished debate
BEAT = 30  # seconds between signs of life; web/store.py gives a debate up after 90 silent ones
BACKUP_PAUSE = 3600  # seconds; Google does not say how much is left, so a used-up backup is tried again later
now = time.monotonic  # replaced in tests
TOO_LONG = "This trial took longer than 10 minutes, so it was stopped. Please try again later."
TOO_BUSY = "The AI was busy too often to finish this trial. Please try again later."
USED_UP = "Today's free trials are used up. Try again tomorrow, or use your own AI key in Settings."
NOT_RESPONDING = "The AI service isn't responding. Nothing you did wrong. Please try again later."
log = logging.getLogger("web")


class Busy(Exception):
    """Another debate is running."""


class NoCallsLeft(Exception):
    """Today's free calls do not cover this debate."""

    def __init__(self, left: int) -> None:
        super().__init__(left)
        self.left = left


@dataclass(frozen=True)
class Ai:
    """A visitor's own choice. The key lives here, in memory, for one debate."""

    spec: str
    key: str = field(repr=False)
    roles: dict[str, str] = field(default_factory=dict)
    answer_format: str | None = None


@dataclass(frozen=True)
class DebateRequest:
    topic: str = field(repr=False)
    mode: str = "both"
    ai: Ai | None = None


def _count(points: list) -> str:
    return "1 point" if len(points) == 1 else f"{len(points)} points"


def _step(node: str, update: dict[str, Any]) -> tuple[str, str] | None:
    if node == "frame":
        return "framed", update["plan"].proposition
    if node == "fact_check":
        found = len(update["fact_checks"])
        return "fact_check", "1 page found" if found == 1 else f"{found} pages found"
    if node in ("pro_research", "con_research"):
        side = node.partition("_")[0]
        return side, _count(update[f"{side}_points"])
    return (node, "") if node in ("pro_rebut", "con_rebut", "judge") else None


def _result(state: DebateState, run_result: RunResult, calls: int) -> dict[str, Any]:
    """What the page needs, as plain data."""
    pro, con, verdict = state.get("pro_points") or [], state.get("con_points") or [], state.get("verdict")
    rulings = match_rulings(verdict, pro, con)[0] if verdict else []

    def point(side: str, p: Point) -> dict[str, Any]:
        ruling = next((r for r in rulings if r.side == side and r.title == p.title), None)
        return {"title": p.title, "detail": p.detail, "evidence": p.evidence, "strength": p.strength,
                "verified": p.source_urls, "search_only": p.search_only_urls,
                "support": [s.model_dump() for s in p.support], "own_text": p.own_text,
                "ruling": ruling and {"outcome": ruling.outcome, "weight": ruling.weight, "reason": ruling.reason}}

    turns = sorted(state.get("transcript") or [], key=lambda t: (t.round, t.side))
    return {
        "plan": state["plan"].model_dump(include={"kind", "proposition", "pro_label", "con_label"}),
        "pro": [point("pro", p) for p in pro],
        "con": [point("con", p) for p in con],
        "verdict": verdict and verdict.model_dump(exclude={"rulings"}),
        "tally": verdict and compute_tally(verdict, pro, con).model_dump(),
        "rebuttals": [{"side": t.side, "text": t.content, "tools": sorted(set(t.tools_used))} for t in turns],
        "fact_checks": [{"url": c["url"], "title": c["title"], "read": bool(c["text"])} for c in state.get("fact_checks") or []],
        "model": run_result.model,
        "finished_by": run_result.finished_by,
        "roles": run_result.roles,
        "calls": calls,
    }


class Jobs:
    def __init__(self, store: Store, daily_limit: int, provider_calls_left: Callable[[], int | None] = lambda: None,
                 backup: bool = False) -> None:
        """`provider_calls_left` asks the AI service itself, because the command line uses the same allowance.

        With `backup`, debates that the main model's free calls no longer cover run on the owner's backup model.
        """
        self._store, self._limit, self._provider_calls_left = store, daily_limit, provider_calls_left
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()
        self._closing = False
        self._latest: str | None = None  # the debate this copy of the site started last
        self._known: tuple | None = None  # what the database said, and until when that holds
        self._asking = threading.Lock()
        self._pause = float("-inf")  # after a failure, the database is left alone until then
        self._calls = CallCounter()
        self._backup, self._backup_pause = backup, float("-inf")

    @property
    def _busy(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def status(self) -> tuple[int, bool]:
        """Calls left today, and whether a debate is running.

        Open pages ask this all day, and a free database must be allowed to sleep. So it is asked again only when
        a debate here started or ended, on a new day, after 10 seconds while a debate runs, and after an hour.
        Only one page at a time waits for the database; the others get the last answer, or an error if there is none.
        """
        moment, known = (self._latest, self._busy, today()), self._known
        if (known is None or known[0] != moment or now() > known[1]) and self._asking.acquire(blocking=False):
            try:
                if now() < self._pause:
                    raise DatabaseTimeout("The database did not answer a moment ago.")
                self._store.interrupt_unfinished()
                left, running = self._store.calls_left(self._limit), self._store.running()
                self._known = known = (moment, now() + (10 if running else 3600), left, running)
            except SQLAlchemyError:
                if now() >= self._pause:
                    self._pause = now() + 15
                raise
            finally:
                self._asking.release()
        if known is None:
            raise DatabaseTimeout("The database has not answered yet.")
        _, _, left, running = known
        return self._with_provider(left), running or self._busy

    def backup_ready(self) -> bool:
        """Can debates run on the backup model when the main model's free calls are gone?"""
        return self._backup and now() >= self._backup_pause

    def _with_provider(self, left: int) -> int:
        theirs = self._provider_calls_left()
        return left if theirs is None else min(left, theirs)

    def start(self, request: DebateRequest) -> str:
        """Start a debate and return its id. Raises Busy or NoCallsLeft."""
        with self._lock:
            self._known = None  # whatever happens now, the page should hear the latest
            if self._busy or self._closing:
                raise Busy
            # Our own last debate is over, even if that could not be saved. First, so that a failure reserves nothing.
            self._store.interrupt_unfinished(self._latest)
            if self._store.running():  # in another copy, while the host updates the site
                raise Busy
            self._store.delete_old()
            reserve = 0 if request.ai else calls_needed(request.mode)
            left = self._with_provider(self._store.calls_left(self._limit)) if reserve else 0
            use_backup = left < reserve
            if use_backup:
                if not self.backup_ready():
                    raise NoCallsLeft(left)
                reserve = 0  # these calls are not the main model's
            debate_id = self._store.create(request.topic, request.mode, reserve, self._limit)
            if debate_id is None:  # taken by another copy of the site just now
                raise NoCallsLeft(self._store.calls_left(self._limit))
            self._latest, self._stop, self._calls = debate_id, threading.Event(), CallCounter()
            self._thread = threading.Thread(target=self._work, args=(debate_id, request, self._stop, self._calls, use_backup), daemon=True)
            self._thread.start()
            return debate_id

    def _work(self, debate_id: str, request: DebateRequest, stop: threading.Event, calls: CallCounter, use_backup: bool) -> None:
        too_long, over, ai = threading.Event(), threading.Event(), request.ai

        def time_is_up() -> None:
            too_long.set()
            stop.set()

        def save_step(node: str, update: dict[str, Any]) -> None:
            step = _step(node, update)
            if step:
                try:
                    self._store.progress(debate_id, *step, used=calls.count)
                except SQLAlchemyError:  # the debate matters more than its progress
                    log.warning("A step could not be saved.")

        def report_alive() -> None:
            while not over.wait(BEAT):
                try:
                    self._store.alive(debate_id, calls.count)
                except SQLAlchemyError:
                    log.warning("The database did not answer.")

        threading.Thread(target=report_alive, daemon=True).start()
        timer = threading.Timer(TIME_LIMIT, time_is_up)
        timer.daemon = True
        timer.start()
        own = {"spec": ai.spec, "api_key": ai.key, "roles": ai.roles, "answer_format": ai.answer_format} if ai else {"use_backup": use_backup}
        try:
            result = run(request.topic, calls=calls, mode=request.mode, depth=DEPTH, max_rounds=ROUNDS,
                         on_update=save_step, stop=stop, **own)
            save = partial(self._store.finish, debate_id, _result(result.state, result, calls.count),
                           render_markdown(result.state), calls.count)
        except Exception as exc:  # noqa: BLE001 - whatever happens, the visitor gets an answer
            reason = explain(exc, [ai.key] if ai else [])
            log.warning("A debate stopped after %d calls: %s", calls.count, reason)
            used_up = not ai and is_used_up(exc)
            if used_up and use_backup:
                self._backup_pause = now() + BACKUP_PAUSE
            if too_long.is_set():
                message = TOO_LONG
            elif isinstance(exc, CallLimitReached):
                message = TOO_BUSY
            elif used_up:
                message = USED_UP
            else:
                message = f"Your AI service answered: {reason}" if ai else NOT_RESPONDING
            save = partial(self._store.interrupt, debate_id, calls.count) if self._closing else \
                partial(self._store.fail, debate_id, message, calls.count)
        finally:
            timer.cancel()
        try:
            self._save(save)  # outside the except block, so an error here cannot print the first one, which may hold a key
        finally:
            over.set()

    def _save(self, save: Callable[[], None]) -> None:
        for wait in (*SAVE_WAITS, None):
            try:
                save()
                return
            except SQLAlchemyError:
                if wait is None:  # the next start cleans it up
                    log.error("A finished debate could not be saved.")
                else:
                    time.sleep(wait)

    def wait(self, seconds: float) -> None:
        if self._thread:
            self._thread.join(seconds)

    def shutdown(self) -> None:
        """The host is stopping us. A model call that was already sent is not waited for."""
        with self._lock:
            self._closing = True
        self._stop.set()
        self.wait(5)
        try:
            if self._latest:
                self._store.alive(self._latest, self._calls.count)  # the calls made since the last sign of life
            self._store.interrupt_unfinished(self._latest)
        except SQLAlchemyError:  # its silence tells the next start
            log.warning("The last debate could not be marked interrupted.")


def calls_needed(mode: str) -> int:
    return worst_case_calls(DEPTH, mode, ROUNDS) + SPARE_CALLS
