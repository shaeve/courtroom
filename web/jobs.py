"""Runs a few debates at once in the background, keeps the others in line, and saves their progress."""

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
MAX_RUNNING = 3  # at once, in all copies of the site together
MAX_WAITING = 10  # in line behind them
LOOK_AGAIN = 5  # seconds between looks at the line, when nothing here ended: another copy may have finished one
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
    """Every place is taken and the line is full, or the site is closing."""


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


@dataclass
class _Running:
    reserved: int = 0  # of the site's free calls
    stop: threading.Event = field(default_factory=threading.Event)
    calls: CallCounter = field(default_factory=CallCounter)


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
        self._changed = threading.Condition()  # guards the next six
        self._running: dict[str, _Running] = {}
        self._line: list[tuple[str, DebateRequest]] = []  # only in memory, because a request can hold a visitor's key
        self._unsure: dict[str, tuple[int, bool]] = {}  # began, but the database's answer was lost
        self._over: set[str] = set()  # ended here, though the last save may have failed
        self._keeper: threading.Thread | None = None  # looks after the line while there is one
        self._closing = False
        self._version = 0  # goes up with every start and end
        self._known: tuple | None = None  # what the database said, and until when that holds
        self._asking = threading.Lock()
        self._pause = float("-inf")  # after a failure, the database is left alone until then
        self._backup, self._backup_pause = backup, float("-inf")
        self._deleted = float("-inf")  # when old debates were last deleted
        store.ours = lambda: {*list(self._running), *(debate_id for debate_id, _ in list(self._line))}

    def place(self, debate_id: str) -> int | None:
        """Its number in line, from 1, or None if it does not wait here."""
        return next((n for n, (waiting, _) in enumerate(list(self._line), 1) if waiting == debate_id), None)

    def waiting(self) -> int:
        return len(self._line)

    def working(self) -> bool:
        """May a running debate give back some of the site's free calls?"""
        return any(job.reserved for job in list(self._running.values()))

    def status(self) -> tuple[int, bool]:
        """Calls left today, and whether a new debate would have to wait.

        Open pages ask this all day, and a free database must be allowed to sleep. So it is asked again only when
        a debate here started or ended, on a new day, after 10 seconds while debates run, and after an hour.
        Only one page at a time waits for the database; the others get the last answer, or an error if there is none.
        """
        moment, known = (self._version, today()), self._known
        if (known is None or known[0] != moment or now() > known[1]) and self._asking.acquire(blocking=False):
            try:
                if now() < self._pause:
                    raise DatabaseTimeout("The database did not answer a moment ago.")
                self._store.interrupt_unfinished()
                if now() - self._deleted >= 3600:  # the database is awake anyway
                    self._store.delete_old()
                    self._deleted = now()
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
        return self._with_provider(left), bool(self._line) or max(running, len(self._running)) >= MAX_RUNNING

    def backup_ready(self) -> bool:
        """Can debates run on the backup model when the main model's free calls are gone?"""
        return self._backup and now() >= self._backup_pause

    def _with_provider(self, left: int) -> int:
        theirs = self._provider_calls_left()
        if theirs is None:
            return left
        promised = sum(max(0, job.reserved - job.calls.count) for job in list(self._running.values()))  # not sent yet
        return min(left, max(0, theirs - promised))

    def start(self, request: DebateRequest) -> str:
        """Start a debate or put it in line, and return its id. Raises Busy or NoCallsLeft."""
        with self._changed:
            self._version += 1  # whatever happens now, the page should hear the latest
            self._refuse_if_closing()
            self._clean_up()  # first, so that a failure reserves nothing
            self._store.delete_old()
            turn = self._turn(request) if not self._line or self._may_pass(request) else None
            self._refuse_if_closing()  # the database may have been slow
            if turn is None:
                return self._join_line(request)
            reserve, use_backup = turn
            debate_id = self._store.create(request.topic, request.mode, reserve, self._limit)
            if debate_id is None:  # taken by another copy of the site just now
                raise NoCallsLeft(self._store.calls_left(self._limit))
            self._launch(debate_id, request, reserve, use_backup)
            return debate_id

    def _refuse_if_closing(self) -> None:
        if self._closing:
            raise Busy

    def _may_pass(self, request: DebateRequest) -> bool:
        """With a visitor's own key, if places are free and the whole line waits only for the site's free calls."""
        if not request.ai or len(self._running) >= MAX_RUNNING or any(waiting.ai for _, waiting in self._line):
            return False
        try:
            return self._turn(self._line[0][1]) is None
        except NoCallsLeft:
            return True

    def _clean_up(self) -> None:
        """Debates that ended here are over, even if that could not be saved."""
        self._store.interrupt_unfinished(self._over)
        self._over.clear()

    def _turn(self, request: DebateRequest) -> tuple[int, bool] | None:
        """How many calls to reserve and whether to use the backup, or None if it must wait. Raises NoCallsLeft."""
        running = max(self._store.running(), len(self._running))
        if running >= MAX_RUNNING:
            return None
        if request.ai:
            return 0, False
        reserve = calls_needed(request.mode)
        left = self._with_provider(self._store.calls_left(self._limit))
        if left >= reserve:
            return reserve, False
        if self.backup_ready():
            return 0, True  # these calls are not the main model's
        if self.working() or self._store.running(holding_calls=True):  # they give back the calls they do not use
            return None
        raise NoCallsLeft(left)

    def _join_line(self, request: DebateRequest) -> str:
        if len(self._line) >= MAX_WAITING:
            raise Busy
        debate_id = self._store.create(request.topic, request.mode, 0, self._limit, "waiting")
        self._line.append((debate_id, request))
        if self._keeper is None:
            self._keeper = threading.Thread(target=self._keep_line, daemon=True)
            self._keeper.start()
        self._changed.notify_all()
        return debate_id

    def _keep_line(self) -> None:
        reported = time.monotonic()
        with self._changed:
            while self._line and not self._closing:
                try:
                    if time.monotonic() - reported >= BEAT:
                        self._store.still_waiting([debate_id for debate_id, _ in self._line])
                        reported = time.monotonic()
                    self._start_from_line()
                except Exception as exc:  # noqa: BLE001 - without this thread, everybody would wait forever
                    log.warning("The line has to wait: %s", type(exc).__name__)
                if self._line:
                    self._changed.wait(LOOK_AGAIN)
            self._keeper = None

    def _start_from_line(self) -> None:
        """In order. Only one that waits for the site's free calls is passed by one that does not need them."""
        short = False  # someone further ahead waits for the site's calls, so nobody else may take them
        for waiting in list(self._line):
            if len(self._running) >= MAX_RUNNING:  # known without asking the database
                return
            if self._over:
                self._clean_up()
            debate_id, request = waiting
            if short and not request.ai:
                continue
            try:
                turn = self._unsure.get(debate_id) or self._turn(request)
            except NoCallsLeft:
                self._store.fail(debate_id, USED_UP, 0)
                begun = None
            else:
                if turn is None:
                    short = True
                    continue
                self._unsure[debate_id] = turn
                begun = self._store.begin(debate_id, turn[0], self._limit)
                del self._unsure[debate_id]
                if begun is False:  # the calls were taken by another copy just now
                    short = True
                    continue
            self._line.remove(waiting)
            self._version += 1
            if begun:
                self._launch(debate_id, request, *turn)

    def _launch(self, debate_id: str, request: DebateRequest, reserved: int, use_backup: bool) -> None:
        self._version += 1
        job = self._running[debate_id] = _Running(reserved)

        def work() -> None:
            try:
                self._work(debate_id, request, job.stop, job.calls, use_backup)
            finally:
                with self._changed:
                    del self._running[debate_id]
                    self._over.add(debate_id)
                    self._version += 1
                    self._changed.notify_all()

        threading.Thread(target=work, daemon=True).start()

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
            switched = getattr(exc, "left_main_because", "")
            if used_up and (use_backup or switched):
                self._backup_pause = now() + BACKUP_PAUSE
            if switched in ("too slow", "busy"):  # then the main model's calls are not used up
                used_up = False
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
        """Until nothing runs or waits here, but no longer than this."""
        with self._changed:
            self._changed.wait_for(lambda: not self._running and not self._line, seconds)

    def shutdown(self) -> None:
        """The host is stopping us. A model call that was already sent is not waited for: see __main__.py."""
        self._closing = True  # before the lock, so that nobody who queues for it starts anything
        with self._changed:
            waiting = [debate_id for debate_id, _ in self._line]
            self._line.clear()
            for job in self._running.values():
                job.stop.set()
            self._changed.notify_all()
        self.wait(5)
        try:
            with self._changed:
                working = dict(self._running)
                over = [*waiting, *working, *self._over]
            for debate_id, job in working.items():
                self._store.alive(debate_id, job.calls.count)  # the calls made since the last sign of life
            self._store.interrupt_unfinished(over)
        except SQLAlchemyError:  # its silence tells the next start
            log.warning("The last debates could not be marked interrupted.")


def calls_needed(mode: str) -> int:
    return worst_case_calls(DEPTH, mode, ROUNDS) + SPARE_CALLS
