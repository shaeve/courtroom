"""Saved debates and the daily allowance of model calls."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.exc import SQLAlchemyError

from web import store as store_module
from web.store import SILENT, Store


@pytest.fixture
def clock(monkeypatch):
    """Time in seconds, starting at 25 Dec 2026 23:00 UTC."""
    now = [1798239600.0]
    monkeypatch.setattr(store_module, "now", lambda: now[0])
    return now


def _new(store, reserve=30, limit=50):
    return store.create("topic", "both", reserve, limit)


def test_calls_are_reserved_and_the_unused_ones_come_back(store):
    first = _new(store)
    assert store.calls_left(50) == 20 and _new(store) is None
    store.finish(first, {"a": 1}, "report", used=12)
    assert store.calls_left(50) == 38
    second = _new(store)
    store.fail(second, "It broke.", used=5)
    assert store.calls_left(50) == 33
    saved = store.get(second)
    assert (saved.status, saved.message, saved.result) == ("failed", "It broke.", None)
    assert store.get(first).result == {"a": 1} and store.get(first).report == "report"


def test_two_starts_in_the_same_moment_cannot_pass_the_limit(store):
    with ThreadPoolExecutor(8) as pool:
        made = [i for i in pool.map(lambda _: _new(store, reserve=20), range(8)) if i]
    assert len(made) == 2 and store.calls_left(50) == 10


def test_a_debate_is_only_settled_once(store):
    one = _new(store)
    store.finish(one, {}, "", used=10)
    store.fail(one, "late", used=0)
    assert store.get(one).status == "done" and store.calls_left(50) == 40


def test_a_new_day_starts_full_and_late_refunds_go_to_the_old_day(store, clock):
    one = _new(store)
    clock[0] += 2 * 3600  # past midnight UTC
    assert store.calls_left(50) == 50
    store.finish(one, {}, "", used=10)
    assert store.calls_left(50) == 50


def test_debates_on_a_visitors_key_reserve_nothing(store):
    assert _new(store, reserve=0) and store.calls_left(50) == 50
    assert store.create("t", "both", 0, 0)  # even when the site's own calls are used up


def test_steps_are_kept_in_order(store):
    one = _new(store)
    store.progress(one, "framed", "The proposition", used=1)
    store.progress(one, "pro", "5 points", used=6)
    assert store.get(one).steps == [["framed", "The proposition"], ["pro", "5 points"]]


def test_a_debate_that_reports_is_left_alone_by_another_copy_of_the_site(store, store_url, clock):
    """While a host updates the site, the old and the new copy run together."""
    one, other = _new(store), Store(store_url)
    for _ in range(4):
        clock[0] += 60
        store.alive(one, used=3)
        other.interrupt_unfinished()
        assert other.running() and other.get(one).status == "running" and other.calls_left(50) == 20
    clock[0] += SILENT + 1
    assert not other.running()
    other.interrupt_unfinished()
    assert other.get(one).status == "interrupted" and other.calls_left(50) == 47


def test_reading_a_debate_that_went_silent_calls_it_interrupted(store, clock):
    """After a crash nobody else would tell the visitor who is waiting."""
    one = _new(store)
    clock[0] += SILENT + 1
    assert store.get(one).status == "interrupted" and store.calls_left(50) == 50


def test_a_copy_ends_its_own_debate_at_once(store):
    mine, theirs = _new(store, 20), _new(store, 20)
    store.interrupt_unfinished(own=[mine])
    assert store.get(mine).status == "interrupted" and store.get(theirs).status == "running"


def test_a_late_result_replaces_interrupted_and_counts_its_calls_once(store, clock):
    """The database was away for a while, so the debate looked dead."""
    one = _new(store)
    store.alive(one, used=5)
    clock[0] += SILENT + 1
    store.interrupt_unfinished()
    store.alive(one, used=7)  # it goes on, unaware: no longer the number that was charged
    store.progress(one, "judge", "", used=8)
    assert store.calls_left(50) == 45
    store.fail(one, "late", used=9)
    store.fail(one, "late", used=9)
    assert store.get(one).status == "interrupted" and store.calls_left(50) == 41
    store.finish(one, {"a": 1}, "report", used=12)
    store.finish(one, {"a": 2}, "report", used=30)
    assert (store.get(one).status, store.get(one).result) == ("done", {"a": 1}) and store.calls_left(50) == 38


def test_a_restart_marks_running_debates_and_returns_their_unused_calls(store, store_url, clock):
    running, done = _new(store, 20), _new(store, 20)
    store.finish(done, {}, "", used=20)
    store.progress(running, "framed", "", used=7)
    clock[0] += SILENT + 1
    again = Store(store_url)
    again.interrupt_unfinished()
    assert again.get(running).status == "interrupted" and again.get(done).status == "done"
    assert again.calls_left(50) == 23


def test_old_debates_are_deleted(store, clock):
    old = _new(store, 0)
    clock[0] += 29 * 86400
    recent = _new(store, 0)
    clock[0] += 2 * 86400
    store.delete_old()
    assert store.get(old) is None and store.get(recent)


def test_a_waiting_debate_reserves_its_calls_when_it_begins(store, clock):
    one = store.create("x", "both", 0, 50, "waiting")
    assert store.get(one).status == "waiting" and not store.running() and store.calls_left(50) == 50
    clock[0] += 60
    store.still_waiting([one])
    assert store.begin(one, 60, 50) is False and store.get(one).status == "waiting"
    assert store.begin(one, 34, 50) and store.running() == 1 and store.calls_left(50) == 16
    assert store.get(one).created == clock[0]  # the time limit and the page's clock count from here
    assert store.begin(one, 34, 50) and store.calls_left(50) == 16  # asked again after a lost answer: reserved only once
    store.fail(one, "m", 4)
    assert store.calls_left(50) == 46


def test_a_waiting_debate_that_went_silent_is_interrupted(store, clock):
    one, two = (store.create("x", "both", 0, 50, "waiting") for _ in range(2))
    clock[0] += 91
    assert store.get(one).status == "interrupted"
    store.interrupt_unfinished()
    assert store.get(two).status == "interrupted" and store.calls_left(50) == 50


def test_a_waiting_debate_comes_back_if_its_copy_of_the_site_still_has_it(store, clock):
    """Another copy ended it, because the database had been away for too long."""
    one, two, gone = (store.create("x", "both", 0, 50, "waiting") for _ in range(3))
    clock[0] += 91
    store.interrupt_unfinished()
    store.still_waiting([one])
    assert store.get(one).status == "waiting" and store.get(two).status == "interrupted"
    assert store.begin(two, 34, 50) and store.get(two).status == "running" and store.calls_left(50) == 16
    store.fail(gone, "m", 0)
    done = _new(store, 0)
    store.finish(done, {}, "", 0)
    assert store.begin(done, 0, 50) is None and store.get(done).status == "done"


def test_a_copy_does_not_give_up_its_own_debates(store, clock):
    running, waiting, other = _new(store), store.create("x", "both", 0, 50, "waiting"), _new(store, 0)
    store.ours = lambda: {running, waiting}
    clock[0] += 200  # no sign of life could be saved
    store.interrupt_unfinished()
    assert [store.get(i).status for i in (running, waiting, other)] == ["running", "waiting", "interrupted"]
    store.interrupt_unfinished(own=[running])  # unless the caller says that it is over
    assert store.get(running).status == "interrupted"


def test_nobody_can_read_a_debate_after_its_30_days(store, clock):
    one = _new(store)
    store.finish(one, {}, "", 1)
    clock[0] += 29 * 86400
    assert store.get(one)
    clock[0] += 2 * 86400
    assert store.get(one) is None


def test_ids_cannot_be_guessed(store):
    ids = {_new(store, 0) for _ in range(50)}
    assert len(ids) == 50 and min(map(len, ids)) >= 22


def test_a_hosted_postgres_address_is_understood():
    assert str(store_module.database_url("postgres://u@h/d?sslmode=require")) == "postgresql+psycopg://u@h/d?sslmode=require"
    assert store_module.database_url("postgresql://u@h/d").startswith("postgresql+psycopg://")


def test_database_errors_do_not_repeat_what_was_being_saved(store):
    store.calls_left(50)  # makes the tables
    with store._engine.begin() as db:
        db.exec_driver_sql("DROP TABLE debates")
    with pytest.raises(SQLAlchemyError) as error:
        store.create("PRIVATE TOPIC", "both", 0, 0)
    assert "PRIVATE TOPIC" not in str(error.value)


def test_a_character_postgres_refuses_is_removed(store):
    one = store.create("a\0b", "both", 0, 0)
    store.progress(one, "framed", "c\0d", used=0)
    store.finish(one, {"pro": [{"title": "e\0f"}]}, "g\0h", used=0)
    saved = store.get(one)
    assert (saved.topic, saved.steps, saved.result, saved.report) == ("ab", [["framed", "cd"]], {"pro": [{"title": "ef"}]}, "gh")


def test_a_silent_postgres_is_given_up_on_quickly(monkeypatch):
    seen = {}
    monkeypatch.setattr(store_module, "create_engine", lambda url, **options: seen.update(options) or create_engine("sqlite://"))
    Store("postgres://u@h/d")
    assert seen["connect_args"]["tcp_user_timeout"] <= 15_000 and seen["connect_args"]["keepalives_idle"] <= 30  # a lost connection
    assert seen["connect_args"]["connect_timeout"] <= 10  # a sleeping database needs a few seconds to wake
    assert seen["connect_args"]["prepare_threshold"] is None  # prepared statements break behind a connection pooler
    assert seen["pool_timeout"] <= 5 and seen["hide_parameters"]


def test_a_result_is_kept_when_the_debate_is_ended_in_the_same_moment(store):
    """Another request marks it interrupted between the reading and the writing."""
    one, done = _new(store), []

    @event.listens_for(store._engine, "before_cursor_execute")
    def meanwhile(connection, cursor, statement, *rest):
        if statement.startswith("UPDATE debates") and not done:
            done.append(1)
            store_module.Store(store._engine.url.render_as_string(hide_password=False)).interrupt(one, used=5)

    store.finish(one, {"a": 1}, "report", used=12)
    assert done and store.get(one).result == {"a": 1} and store.calls_left(50) == 38


def test_a_database_that_was_away_at_the_start_is_used_when_it_returns(tmp_path):
    store = Store(f"sqlite:///{tmp_path}/later/site.db")
    with pytest.raises(SQLAlchemyError):
        store.calls_left(50)
    (tmp_path / "later").mkdir()
    assert store.calls_left(50) == 50
