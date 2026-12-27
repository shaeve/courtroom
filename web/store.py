"""Saved debates and the daily allowance of model calls. SQLite on a computer, Postgres when hosted."""

from __future__ import annotations

import secrets
import threading
import time
from collections.abc import Callable, Collection, Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, NamedTuple

from sqlalchemy import JSON, Column, Connection, Float, Integer, MetaData, String, Table, Text, and_, create_engine, delete, func, or_, select, update
from sqlalchemy.dialects import postgresql, sqlite

KEEP_DAYS = 30
OPEN = ("waiting", "running")
IN_LINE = ("waiting", "interrupted")  # what a debate in line can look like
SILENT = 90  # seconds without a sign of life, after which a running debate counts as dead
now = time.time  # replaced in tests

_tables = MetaData()
_debates = Table(
    "debates", _tables,
    Column("id", String(40), primary_key=True),
    Column("topic", Text, nullable=False),
    Column("mode", String(8), nullable=False),
    Column("status", String(12), nullable=False),  # waiting, running, done, failed or interrupted
    Column("steps", JSON, nullable=False),
    Column("result", JSON),
    Column("report", Text),
    Column("message", Text),
    Column("day", String(10), nullable=False),
    Column("reserved", Integer, nullable=False),
    Column("used", Integer, nullable=False),
    Column("created", Float, nullable=False),
    Column("seen", Float, nullable=False),  # the last sign of life
)
_days = Table("days", _tables, Column("day", String(10), primary_key=True), Column("calls", Integer, nullable=False))


class Debate(NamedTuple):
    id: str
    topic: str
    mode: str
    status: str
    steps: list[list[str]]
    result: dict[str, Any] | None
    report: str | None
    message: str | None
    created: float


def database_url(url: str) -> str:
    """Hosts hand out postgres:// addresses; SQLAlchemy also wants to know which driver to use."""
    for start in ("postgres://", "postgresql://"):
        if url.startswith(start):
            return "postgresql+psycopg://" + url.removeprefix(start)
    return url


def today() -> str:
    """The day changes at 00:00 UTC, as it does at OpenRouter."""
    return datetime.fromtimestamp(now(), timezone.utc).date().isoformat()


def _clean(value: Any) -> Any:
    """Postgres refuses the NUL character, which would lose a whole finished debate."""
    if isinstance(value, str):
        return value.replace("\0", "")
    if isinstance(value, dict):
        return {k: _clean(v) for k, v in value.items()}
    return [_clean(v) for v in value] if isinstance(value, (list, tuple)) else value


class Store:
    def __init__(self, url: str) -> None:
        url = database_url(url)
        # A sleeping database needs seconds to wake. Prepared statements break behind a connection pooler.
        # The rest notices a lost connection within about 15 seconds instead of many minutes.
        postgres = {"connect_timeout": 10, "prepare_threshold": None, "tcp_user_timeout": 15_000, "keepalives_idle": 10,
                    "keepalives_interval": 5, "keepalives_count": 2} if url.startswith("postgresql") else {}
        # Hosts close idle connections, so each is tested before use. Errors must not repeat topics or private links.
        self._engine = create_engine(url, pool_pre_ping=True, pool_timeout=5, hide_parameters=True, connect_args=postgres)
        self._ready, self._preparing = False, threading.Lock()
        # The debates that this copy of the site still has. Silence cannot mean that it lost them.
        self.ours: Callable[[], Collection[str]] = tuple

    def prepare(self) -> None:
        """Make the tables. Done before the first use, so that the site can start while its database is away."""
        with self._preparing:
            if not self._ready:
                _tables.create_all(self._engine)
                self._ready = True

    @contextmanager
    def _db(self) -> Iterator[Connection]:
        self.prepare()
        with self._engine.begin() as db:
            yield db

    def create(self, topic: str, mode: str, reserve: int, limit: int, status: str = "running") -> str | None:
        """Save a new debate and reserve its calls, or return None if too few are left today. One in line reserves none yet."""
        day, debate_id = today(), secrets.token_urlsafe(16)
        with self._db() as db:
            if not self._reserve(db, day, reserve, limit):
                return None
            db.execute(_debates.insert().values(id=debate_id, topic=_clean(topic), mode=mode, status=status, steps=[], day=day,
                                                reserved=reserve, used=0, created=now(), seen=now()))
        return debate_id

    @staticmethod
    def _reserve(db: Connection, day: str, calls: int, limit: int) -> bool:
        if not calls:
            return True
        insert = (postgresql if db.dialect.name == "postgresql" else sqlite).insert
        db.execute(insert(_days).values(day=day, calls=0).on_conflict_do_nothing())
        # One statement both checks and takes, so two starts in the same moment cannot pass the limit.
        return bool(db.execute(update(_days).where(_days.c.day == day, _days.c.calls + calls <= limit)
                               .values(calls=_days.c.calls + calls)).rowcount)

    def begin(self, debate_id: str, reserve: int, limit: int) -> bool | None:
        """A waiting debate's turn. False if too few calls are left, None if it is over or deleted.

        Only the copy of the site that has it in line may ask. So "running" means that the answer to its first try was
        lost, and "interrupted" that another copy gave it up during a long database failure.
        """
        day = today()
        with self._db() as db:
            begun = db.execute(update(_debates).where(_debates.c.id == debate_id, _debates.c.status.in_(IN_LINE)).values(
                status="running", day=day, reserved=reserve, created=now(), seen=now()))
            if not begun.rowcount:
                status = db.execute(select(_debates.c.status).where(_debates.c.id == debate_id)).scalar()
                return True if status == "running" else None
            if not self._reserve(db, day, reserve, limit):
                db.rollback()
                return False
        return True

    def still_waiting(self, debate_ids: Collection[str]) -> None:
        with self._db() as db:
            db.execute(update(_debates).where(_debates.c.id.in_(debate_ids), _debates.c.status.in_(IN_LINE)).values(status="waiting", seen=now()))

    def progress(self, debate_id: str, step: str, detail: str, used: int) -> None:
        """Only the debate's own thread writes its steps, so reading and then writing is safe.

        A debate that was marked interrupted keeps its count: that is what the day was charged.
        """
        with self._db() as db:
            steps = db.execute(select(_debates.c.steps).where(_debates.c.id == debate_id)).scalar_one()
            db.execute(update(_debates).where(_debates.c.id == debate_id, _debates.c.status == "running").values(
                steps=[*steps, [step, _clean(detail)]], used=used, seen=now()))

    def alive(self, debate_id: str, used: int) -> None:
        """A sign of life, so that no other copy of the site ends this debate."""
        with self._db() as db:
            db.execute(update(_debates).where(_debates.c.id == debate_id, _debates.c.status == "running").values(used=used, seen=now()))

    def finish(self, debate_id: str, result: dict[str, Any], report: str, used: int) -> None:
        self._settle(debate_id, used, status="done", result=result, report=report)

    def fail(self, debate_id: str, message: str, used: int) -> None:
        self._settle(debate_id, used, status="failed", message=message)

    def interrupt(self, debate_id: str, used: int) -> None:
        self._settle(debate_id, used, status="interrupted")

    def _settle(self, debate_id: str, used: int, **values: Any) -> None:
        """Close a debate and give back the calls it did not use. Does nothing the second time.

        A long database failure can make a working debate look dead. So one marked "interrupted" may still get its
        result, and is charged for the calls it made since.
        """
        values = _clean(values)
        with self._db() as db:
            while True:
                row = db.execute(select(_debates).where(_debates.c.id == debate_id)).first()
                if row is None or row.status not in (*OPEN, "interrupted"):
                    return
                spent = max(used, row.used)
                change = values if row.status in OPEN or values["status"] == "done" else {}
                closed = db.execute(update(_debates).where(_debates.c.id == debate_id, _debates.c.status == row.status,
                                                           _debates.c.used == row.used).values(used=spent, **change))
                if closed.rowcount:  # otherwise somebody changed it in between: look again
                    break
            held = row.reserved if row.status == "running" else min(row.used, row.reserved)
            unused = held - min(spent, row.reserved)
            db.execute(update(_days).where(_days.c.day == row.day).values(calls=_days.c.calls - unused))

    def running(self, holding_calls: bool = False) -> int:
        """How many debates run, in this and other copies of the site. Or only those that hold some of the site's calls."""
        with self._db() as db:
            return db.execute(select(func.count()).where(_debates.c.status == "running", _debates.c.seen >= now() - SILENT,
                                                         _debates.c.reserved >= int(holding_calls))).scalar_one()

    def interrupt_unfinished(self, own: Collection[str] = ()) -> None:
        """End what went silent, and `own`, which the caller knows are over. During an update another copy may still be working."""
        silent = and_(_debates.c.seen < now() - SILENT, _debates.c.id.not_in(self.ours()))
        over = or_(silent, _debates.c.id.in_(own))
        with self._db() as db:
            rows = db.execute(select(_debates.c.id, _debates.c.used).where(_debates.c.status.in_(OPEN), over)).all()
        for row in rows:
            self.interrupt(row.id, row.used)

    def get(self, debate_id: str) -> Debate | None:
        with self._db() as db:
            row = db.execute(select(_debates).where(_debates.c.id == debate_id)).first()
        if row and row.created < now() - KEEP_DAYS * 86400:  # it may take a while until somebody deletes it
            return None
        if row and row.status in OPEN and debate_id not in self.ours() and row.seen < now() - SILENT:
            self.interrupt(debate_id, row.used)
            return self.get(debate_id)
        return Debate(*[getattr(row, name) for name in Debate._fields]) if row else None

    def calls_left(self, limit: int) -> int:
        with self._db() as db:
            taken = db.execute(select(_days.c.calls).where(_days.c.day == today())).scalar()
        return max(0, limit - (taken or 0))

    def delete_old(self) -> None:
        with self._db() as db:
            db.execute(delete(_debates).where(_debates.c.created < now() - KEEP_DAYS * 86400))
