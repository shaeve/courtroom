"""The background runner: one debate at a time, saved step by step."""

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest
from sqlalchemy import event, select
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from debate import runner
from debate.retry import Stopped
from tests.fakes import FAKE_TOOLS, ScriptedModel
from web import jobs as jobs_module
from web import store as store_module
from web.jobs import Ai, Busy, DebateRequest, Jobs, NoCallsLeft
from web.store import Store

KEY = "visitor-secret-key-1"
AI = Ai("openrouter:mine/m", KEY, {"judge": "openrouter:mine/j"}, "json_schema")


@pytest.fixture
def jobs(store, monkeypatch):
    """The real runner and graph with a fake model."""
    real = runner.build_graph
    monkeypatch.setattr(runner, "get_llms", lambda *args: (ScriptedModel(), {}))
    monkeypatch.setattr(runner, "build_graph", lambda **kw: real(
        tools=FAKE_TOOLS, fact_checker=lambda claim: [{"url": "https://www.snopes.com/x", "title": "T", "text": "page"}], **kw))
    return Jobs(store, daily_limit=50)


def _finish(jobs, store, request):
    debate_id = jobs.start(request)
    jobs.wait(20)
    return store.get(debate_id)


def test_a_finished_debate_is_saved_completely(jobs, store):
    debate = _finish(jobs, store, DebateRequest("Is it true?", "both"))
    result = debate.result
    assert debate.status == "done" and debate.report.startswith("# Trial report")
    names = [name for name, _ in debate.steps]
    assert names[:2] == ["framed", "fact_check"] and names[-1] == "judge"
    assert (set(names[2:4]), set(names[4:6])) == ({"pro", "con"}, {"pro_rebut", "con_rebut"})  # each pair runs together
    assert dict(debate.steps)["pro"] == "3 points"
    point = result["pro"][0]
    assert {"title", "detail", "evidence", "strength", "verified", "search_only", "support", "own_text", "ruling"} == set(point)
    assert point["support"] == [{"url": point["verified"][0], "fit": "direct", "passage": point["support"][0]["passage"]}]
    assert point["support"][0]["passage"].startswith("page text for")
    assert point["ruling"]["outcome"] == "stands" and result["con"][0]["ruling"]["outcome"] == "refuted"
    assert result["verdict"]["winner"] == "pro" and result["tally"]["majority"] == "pro"
    assert result["fact_checks"] == [{"url": "https://www.snopes.com/x", "title": "T", "read": True}]  # not a copy of the page
    assert [r["side"] for r in result["rebuttals"]] == ["con", "pro"] and result["model"] and result["calls"] >= 0


def test_a_trial_that_the_backup_finished_is_saved_once_and_says_so(jobs, store, monkeypatch):
    class SlowModel(ScriptedModel):
        def with_structured_output(self, *args, **kwargs):
            raise httpx.ReadTimeout("The model took too long to send its reply.")

    monkeypatch.setenv("DEBATE_MODEL", "openrouter:main/m")
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", "google_genai:backup")
    monkeypatch.setattr(runner, "get_llms", lambda name, *args: (ScriptedModel(), {"judge": SlowModel()} if "main" in name else {}))
    debate = _finish(jobs, store, DebateRequest("Is it true?", "both"))
    assert debate.status == "done" and debate.result["verdict"]["winner"] == "pro"
    assert (debate.result["model"], debate.result["finished_by"]) == ("openrouter:main/m", "google_genai:backup")
    names = [name for name, _ in debate.steps]
    assert len(names) == len(set(names)) and names[-1] == "judge"


def test_a_one_sided_chart_is_saved_without_a_verdict(jobs, store):
    result = _finish(jobs, store, DebateRequest("x", "pros")).result
    assert result["pro"] and result["con"] == [] and result["verdict"] is None and result["tally"] is None


def _fake_run(monkeypatch, run):
    monkeypatch.setattr(jobs_module, "run", run)


def test_only_one_debate_runs_at_a_time(jobs, store, monkeypatch):
    go = threading.Event()

    def slow(*args, **kwargs):
        go.wait(10)
        raise RuntimeError("x")

    _fake_run(monkeypatch, slow)
    first = jobs.start(DebateRequest("a", "both"))
    with pytest.raises(Busy):
        jobs.start(DebateRequest("b", "both"))
    assert store.calls_left(50) == 16  # reserved once
    go.set()
    jobs.wait(10)
    assert store.get(first).status == "failed" and store.calls_left(50) == 50
    jobs.start(DebateRequest("c", "both"))  # free again
    jobs.wait(10)


@pytest.mark.parametrize("mode, needed", [("both", 34), ("pros", 21)])
def test_a_debate_starts_only_if_enough_calls_are_left(store, monkeypatch, mode, needed):
    _fake_run(monkeypatch, lambda *a, **k: 1 / 0)
    with pytest.raises(NoCallsLeft):
        Jobs(store, daily_limit=needed - 1).start(DebateRequest("x", mode))
    with pytest.raises(NoCallsLeft):  # the command line used the same allowance
        Jobs(store, daily_limit=50, provider_calls_left=lambda: needed - 1).start(DebateRequest("x", mode))
    jobs = Jobs(store, daily_limit=needed, provider_calls_left=lambda: None)  # unknown: trust our own count
    jobs.start(DebateRequest("x", mode))
    jobs.wait(10)


def test_a_visitors_own_ai_is_used_and_costs_the_site_nothing(store, monkeypatch):
    seen = {}

    def run(question, **kw):
        seen.update(kw, question=question)
        raise RuntimeError(f"bad key {KEY}")

    _fake_run(monkeypatch, run)
    request = DebateRequest("x", "both", AI)
    jobs = Jobs(store, daily_limit=0)
    debate = _finish(jobs, store, request)
    assert (seen["spec"], seen["api_key"], seen["roles"], seen["answer_format"]) == (AI.spec, KEY, AI.roles, "json_schema")
    assert (seen["depth"], seen["max_rounds"], seen["question"]) == ("quick", 1, "x")
    assert KEY not in debate.message and "[hidden]" in debate.message and KEY not in repr(request)


def test_the_key_is_nowhere_in_the_database_or_log(store, monkeypatch, caplog):
    caplog.set_level(logging.DEBUG)
    _fake_run(monkeypatch, lambda *a, **k: (_ for _ in ()).throw(RuntimeError(f"bad key {KEY}")))
    _finish(Jobs(store, daily_limit=0), store, DebateRequest("private topic", "both", AI))
    with store._engine.begin() as db:
        saved = str(db.execute(select(store_module._debates)).all())
    assert "private topic" in saved and KEY not in saved
    assert KEY not in caplog.text and "private topic" not in caplog.text


def test_a_site_error_is_explained_simply_and_logged_for_the_owner(store, monkeypatch, caplog):
    _fake_run(monkeypatch, lambda *a, **k: (_ for _ in ()).throw(RuntimeError("internal detail")))
    debate = _finish(Jobs(store, daily_limit=50), store, DebateRequest("x", "both"))
    assert "internal detail" not in debate.message and "try again later" in debate.message.lower()
    assert "internal detail" in caplog.text


def test_a_debate_that_takes_too_long_is_stopped(store, monkeypatch):
    def slow(*args, stop, **kwargs):
        assert stop.wait(10)
        raise Stopped("stopped")

    _fake_run(monkeypatch, slow)
    monkeypatch.setattr(jobs_module, "TIME_LIMIT", 0.2)
    debate = _finish(Jobs(store, daily_limit=50), store, DebateRequest("x", "both"))
    assert debate.status == "failed" and "10 minutes" in debate.message


def test_shutting_down_stops_the_debate_and_calls_it_interrupted(store, monkeypatch):
    started = threading.Event()

    def slow(*args, stop, **kwargs):
        started.set()
        assert stop.wait(10)
        raise Stopped("stopped")

    _fake_run(monkeypatch, slow)
    jobs = Jobs(store, daily_limit=50)
    debate_id = jobs.start(DebateRequest("x", "both"))
    started.wait(5)
    jobs.shutdown()
    assert store.get(debate_id).status == "interrupted"


def _broken(monkeypatch, store, name, times):
    """The database refuses this many calls of one method, then works again."""
    real, left = getattr(store, name), [times]

    def flaky(*args, **kwargs):
        if left[0]:
            left[0] -= 1
            raise OperationalError("statement with PRIVATE", {}, Exception("connection lost"))
        return real(*args, **kwargs)

    monkeypatch.setattr(store, name, flaky)


def test_a_debate_survives_a_short_database_failure(jobs, store, monkeypatch):
    monkeypatch.setattr(jobs_module, "SAVE_WAITS", (0, 0, 0))
    _broken(monkeypatch, store, "progress", 3)
    _broken(monkeypatch, store, "finish", 2)
    assert _finish(jobs, store, DebateRequest("x", "both")).status == "done"


def test_a_debate_that_could_not_be_saved_is_cleaned_up_by_the_next_start(store, monkeypatch, capfd, caplog):
    """And the key does not leak through the double error."""
    monkeypatch.setattr(jobs_module, "SAVE_WAITS", (0,))
    _fake_run(monkeypatch, lambda *a, api_key="", **k: (_ for _ in ()).throw(RuntimeError(f"bad key {api_key}")))
    jobs = Jobs(store, daily_limit=50)
    _broken(monkeypatch, store, "fail", 2)
    stuck = _finish(jobs, store, DebateRequest("x", "both"))
    _broken(monkeypatch, store, "fail", 2)
    stuck_too = _finish(jobs, store, DebateRequest("x", "both", AI))
    assert stuck.status == stuck_too.status == "running"
    jobs.start(DebateRequest("y", "both"))
    jobs.wait(10)
    assert store.get(stuck.id).status == store.get(stuck_too.id).status == "interrupted" and store.calls_left(50) == 50
    out = "".join(capfd.readouterr()) + caplog.text
    assert KEY not in out and stuck.id not in out and "could not be saved" in out


def test_nothing_is_reserved_if_cleaning_up_fails(store, monkeypatch):
    _broken(monkeypatch, store, "delete_old", 1)
    with pytest.raises(OperationalError):
        Jobs(store, daily_limit=50).start(DebateRequest("x", "both"))
    assert store.calls_left(50) == 50


def test_many_starts_at_the_same_moment_start_one_debate(store, monkeypatch):
    go, gate, started = threading.Event(), threading.Barrier(8), []
    _fake_run(monkeypatch, lambda *a, **k: go.wait(10) and 1 / 0)
    jobs = Jobs(store, daily_limit=1000)
    slow = store.create
    monkeypatch.setattr(store, "create", lambda *a: time.sleep(0.05) or slow(*a))  # widens the gap a missing lock leaves

    def press(_):
        gate.wait()
        try:
            started.append(jobs.start(DebateRequest("x", "both")))
        except Busy:
            pass

    with ThreadPoolExecutor(8) as pool:
        list(pool.map(press, range(8)))
    go.set()
    jobs.wait(10)
    assert len(started) == 1


def test_a_debate_reports_while_it_works_so_no_other_copy_ends_it(store, store_url, monkeypatch):
    go = threading.Event()
    _fake_run(monkeypatch, lambda *a, **k: go.wait(10) and 1 / 0)
    monkeypatch.setattr(jobs_module, "BEAT", 0.05)
    monkeypatch.setattr(store_module, "SILENT", 2)
    jobs, other = Jobs(store, daily_limit=100), Jobs(Store(store_url), daily_limit=100)
    debate_id = jobs.start(DebateRequest("x", "both"))
    time.sleep(2.5)  # one long step, without any progress
    with pytest.raises(Busy):
        other.start(DebateRequest("y", "both"))
    assert other.status() == (66, True) and store.get(debate_id).status == "running"
    go.set()
    jobs.wait(10)
    monkeypatch.setattr(other, "_known", None)
    assert store.get(debate_id).status == "failed" and other.status() == (100, False)


def test_reporting_survives_a_database_failure(store, monkeypatch):
    go = threading.Event()
    _fake_run(monkeypatch, lambda *a, **k: go.wait(10) and 1 / 0)
    monkeypatch.setattr(jobs_module, "BEAT", 0.05)
    monkeypatch.setattr(store_module, "SILENT", 2)
    _broken(monkeypatch, store, "alive", 3)
    jobs = Jobs(store, daily_limit=50)
    debate_id = jobs.start(DebateRequest("x", "both"))
    time.sleep(2.5)
    assert store.get(debate_id).status == "running"
    go.set()
    jobs.wait(10)


def test_an_idle_page_does_not_keep_the_database_awake(store, monkeypatch):
    """The page asks every 30 seconds. A free database that never sleeps uses up its month in half the time."""
    asked, clock, go = [], [1000.0], threading.Event()
    event.listen(store._engine, "begin", lambda connection: asked.append(1))
    monkeypatch.setattr(jobs_module, "now", lambda: clock[0])
    _fake_run(monkeypatch, lambda *a, **k: go.wait(10) and 1 / 0)
    jobs = Jobs(store, daily_limit=50)
    assert jobs.status() == (50, False)
    first = len(asked)
    for _ in range(20):
        clock[0] += 30
        assert jobs.status() == (50, False)
    assert len(asked) == first
    jobs.start(DebateRequest("x", "both"))
    assert jobs.status() == (16, True)  # known at once
    go.set()
    jobs.wait(10)
    assert jobs.status() == (50, False)


def test_a_slow_database_does_not_hold_up_every_page(store, monkeypatch):
    clock, go, asked = [1000.0], threading.Event(), []
    monkeypatch.setattr(jobs_module, "now", lambda: clock[0])
    jobs = Jobs(store, daily_limit=50)
    real = store.calls_left
    monkeypatch.setattr(store, "calls_left", lambda limit: asked.append(1) or go.wait(10) and real(limit))
    with ThreadPoolExecutor(1) as pool:
        first = pool.submit(jobs.status)
        while not asked:
            time.sleep(0.01)
        with pytest.raises(SQLAlchemyError):  # nothing is known yet, and it says so at once
            jobs.status()
        go.set()
        assert first.result(10) == (50, False)
        go.clear()
        clock[0] += 3601
        second = pool.submit(jobs.status)
        while len(asked) < 2:
            time.sleep(0.01)
        assert jobs.status() == (50, False)  # the last known answer
        go.set()
        second.result(10)


def test_a_failing_database_is_not_asked_by_every_page(store, monkeypatch):
    clock = [1000.0]
    monkeypatch.setattr(jobs_module, "now", lambda: clock[0])
    jobs = Jobs(store, daily_limit=50)
    _broken(monkeypatch, store, "calls_left", 1)
    for _ in range(5):
        with pytest.raises(SQLAlchemyError):
            jobs.status()
    clock[0] += 16
    assert jobs.status() == (50, False)


def test_shutting_down_counts_the_calls_made_since_the_last_sign_of_life(store, monkeypatch):
    go, started = threading.Event(), threading.Event()

    def stuck(*args, calls, **kwargs):
        calls.count = 9
        started.set()
        go.wait(10)
        raise Stopped("stopped")

    _fake_run(monkeypatch, stuck)
    jobs = Jobs(store, daily_limit=50)
    monkeypatch.setattr(jobs, "wait", lambda seconds: None)  # the model call outlasts the wait
    debate_id = jobs.start(DebateRequest("x", "both"))
    started.wait(5)
    jobs.shutdown()
    assert store.get(debate_id).status == "interrupted" and store.calls_left(50) == 41
    go.set()
    jobs._thread.join(10)


def test_shutting_down_without_a_database_is_quiet(store, monkeypatch):
    _broken(monkeypatch, store, "interrupt_unfinished", 1)
    Jobs(store, daily_limit=50).shutdown()


class UsedUp(Exception):
    status_code = 429

    def __str__(self):
        return "Quota exceeded: GenerateRequestsPerDayPerProjectPerModel-FreeTier"


def test_new_debates_switch_to_the_backup_when_the_free_calls_run_out(store, monkeypatch):
    seen = []
    _fake_run(monkeypatch, lambda *a, **k: seen.append(k) or 1 / 0)
    jobs = Jobs(store, daily_limit=50, provider_calls_left=lambda: left[0], backup=True)
    for left, switched in (([34], False), ([33], True), ([0], True)):
        assert jobs.backup_ready()
        jobs.start(DebateRequest("x", "both"))
        jobs.wait(10)
        assert seen[-1].get("use_backup", False) is switched and "spec" not in seen[-1]
    assert jobs.backup_ready() and store.calls_left(50) == 50  # an ordinary failure does not end the backup


def test_the_backup_takes_none_of_the_main_models_calls(store, monkeypatch):
    go = threading.Event()
    _fake_run(monkeypatch, lambda *a, **k: go.wait(10) and 1 / 0)
    jobs = Jobs(store, daily_limit=20, backup=True)
    jobs.start(DebateRequest("x", "both"))
    assert store.calls_left(20) == 20
    go.set()
    jobs.wait(10)


def test_a_used_up_backup_is_left_alone_for_an_hour(store, monkeypatch):
    clock = [1000.0]
    monkeypatch.setattr(jobs_module, "now", lambda: clock[0])
    _fake_run(monkeypatch, lambda *a, **k: (_ for _ in ()).throw(UsedUp()))
    jobs = Jobs(store, daily_limit=0, backup=True)
    debate = _finish(jobs, store, DebateRequest("x", "both"))
    assert "used up" in debate.message and "own AI key" in debate.message
    assert not jobs.backup_ready()
    with pytest.raises(NoCallsLeft):
        jobs.start(DebateRequest("x", "both"))
    clock[0] += 3601
    assert jobs.backup_ready()


def test_a_visitors_used_up_key_does_not_end_the_backup(store, monkeypatch):
    _fake_run(monkeypatch, lambda *a, **k: (_ for _ in ()).throw(UsedUp()))
    jobs = Jobs(store, daily_limit=0, backup=True)
    debate = _finish(jobs, store, DebateRequest("x", "both", AI))
    assert debate.message.startswith("Your AI service answered") and jobs.backup_ready()
