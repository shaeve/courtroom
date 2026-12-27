"""The background runner: a few debates at once and a line behind them, saved step by step."""

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest
from langchain_core.exceptions import OutputParserException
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
    assert point["support"] == [{"url": point["verified"][0], "fit": "direct", "passage": point["support"][0]["passage"], "origin": "cited"}]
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


class Trials:
    """Pretend trials that each run until they are told to end."""

    def __init__(self, monkeypatch):
        self.began, self._ends, self._lock = [], {}, threading.Lock()
        _fake_run(monkeypatch, self._run)

    def _end(self, topic):
        with self._lock:
            return self._ends.setdefault(topic, threading.Event())

    def _run(self, topic, *, stop, **kwargs):
        self.began.append((topic, kwargs))
        end = self._end(topic)
        while not end.wait(0.01):
            if stop.is_set():
                raise Stopped("stopped")
        raise RuntimeError("x")

    def end(self, *topics):
        for topic in topics:
            self._end(topic).set()

    @property
    def topics(self):
        return [topic for topic, _ in self.began]


def _until(condition):
    end = time.monotonic() + 10
    while not condition():
        assert time.monotonic() < end, "This did not happen in time."
        time.sleep(0.01)


def _start(jobs, *topics, ai=None):
    return [jobs.start(DebateRequest(topic, "both", ai)) for topic in topics]


@pytest.fixture
def trials(monkeypatch):
    monkeypatch.setattr(jobs_module, "LOOK_AGAIN", 0.05)
    return Trials(monkeypatch)


def test_three_run_at_once_and_the_rest_wait_in_order(store, trials):
    jobs = Jobs(store, daily_limit=1000)
    ids = _start(jobs, "a", "b", "c", "d", "e")
    _until(lambda: len(trials.began) == 3)
    assert sorted(trials.topics) == ["a", "b", "c"] and store.calls_left(1000) == 1000 - 3 * 34  # those in line reserve nothing
    assert [store.get(i).status for i in ids] == ["running"] * 3 + ["waiting"] * 2
    assert [jobs.place(i) for i in ids] == [None, None, None, 1, 2]
    trials.end("b")
    _until(lambda: len(trials.began) == 4)
    assert trials.topics[-1] == "d" and jobs.place(ids[4]) == 1
    _until(lambda: store.get(ids[3]).status == "running")
    trials.end("a", "c", "d", "e")
    jobs.wait(10)
    assert trials.topics[-1] == "e" and {store.get(i).status for i in ids} == {"failed"}
    assert store.calls_left(1000) == 1000


def test_nobody_overtakes_the_line(store, trials, monkeypatch):
    monkeypatch.setattr(jobs_module, "MAX_RUNNING", 1)
    jobs = Jobs(store, daily_limit=1000)
    _start(jobs, "a", "b", "c")
    trials.end("a", "b", "c")
    jobs.wait(10)
    assert trials.topics == ["a", "b", "c"]


def test_a_smaller_trial_does_not_take_the_calls_someone_waits_for(store, trials):
    """60 calls: a holds 34, b needs 34, and c would fit into the 26 that are left."""
    jobs = Jobs(store, daily_limit=60)
    _start(jobs, "a", "b")
    jobs.start(DebateRequest("c", "pros"))
    time.sleep(0.3)
    assert trials.topics == ["a"] and jobs.waiting() == 2
    trials.end("a", "b", "c")
    jobs.wait(10)
    assert trials.topics == ["a", "b", "c"]


def test_a_full_line_turns_people_away(store, trials, monkeypatch):
    monkeypatch.setattr(jobs_module, "MAX_WAITING", 2)
    jobs = Jobs(store, daily_limit=1000)
    _start(jobs, "a", "b", "c", "d", "e")
    with pytest.raises(Busy):
        jobs.start(DebateRequest("f", "both"))
    jobs.shutdown()


def test_the_line_and_its_keys_are_only_in_memory(store, trials, caplog):
    caplog.set_level(logging.DEBUG)
    jobs = Jobs(store, daily_limit=0)
    ids = _start(jobs, "a", "b", "c", "d", ai=AI)
    with store._engine.begin() as db:
        saved = str(db.execute(select(store_module._debates)).all())
    assert "waiting" in saved and KEY not in saved and KEY not in caplog.text
    trials.end("a")
    _until(lambda: len(trials.began) == 4)
    assert trials.began[-1][1]["api_key"] == KEY and jobs.place(ids[3]) is None
    trials.end("b", "c", "d")
    jobs.wait(10)


def test_shutting_down_ends_the_line_too(store, trials):
    jobs = Jobs(store, daily_limit=1000)
    ids = _start(jobs, "a", "b", "c", "d", "e")
    jobs.shutdown()
    assert [store.get(i).status for i in ids] == ["interrupted"] * 5 and store.calls_left(1000) == 1000
    assert sorted(trials.topics) == ["a", "b", "c"]
    with pytest.raises(Busy):
        jobs.start(DebateRequest("f", "both"))


def test_someone_in_line_waits_for_calls_that_may_come_back(store, trials):
    """50 calls cover one trial at a time. Its unused calls are then enough for the next one."""
    jobs = Jobs(store, daily_limit=50)
    first, second = _start(jobs, "a", "b")
    _until(lambda: trials.topics == ["a"])
    assert jobs.place(second) == 1
    trials.end("a", "b")
    jobs.wait(10)
    assert trials.topics == ["a", "b"] and store.calls_left(50) == 50


def test_someone_in_line_is_told_when_the_calls_are_gone(store, trials):
    left = [50]
    jobs = Jobs(store, daily_limit=1000, provider_calls_left=lambda: left[0])
    ids = _start(jobs, "a", "b", "c", "d")
    left[0] = 3
    trials.end("a", "b", "c")
    jobs.wait(10)
    last = store.get(ids[3])
    assert last.status == "failed" and "used up" in last.message and "d" not in trials.topics


def test_a_visitors_own_key_need_not_wait_for_the_sites_calls(store, trials):
    jobs = Jobs(store, daily_limit=50)
    _start(jobs, "a", "b")  # b waits for the site's free calls
    _start(jobs, "mine", ai=AI)
    _until(lambda: "mine" in trials.topics)
    assert "b" not in trials.topics
    trials.end("a", "b", "mine")
    jobs.wait(10)


def test_the_line_survives_a_database_failure(store, trials, monkeypatch):
    jobs = Jobs(store, daily_limit=1000)
    ids = _start(jobs, "a", "b", "c", "d")
    _until(lambda: len(trials.began) == 3)
    _broken(monkeypatch, store, "begin", 2)
    trials.end("a", "b", "c", "d")
    jobs.wait(10)
    assert trials.topics[-1] == "d" and store.get(ids[3]).status == "failed"


def test_an_unexpected_error_does_not_block_the_line(store, trials, monkeypatch):
    left = [lambda: 1000]
    jobs = Jobs(store, daily_limit=1000, provider_calls_left=lambda: left[0]())
    _start(jobs, "a", "b", "c", "d")
    left[0] = lambda: left.__setitem__(0, lambda: 1000) or 1 / 0  # fails once
    trials.end("a", "b", "c", "d")
    jobs.wait(5)
    assert trials.topics[-1] == "d"


def test_an_ended_trial_that_could_not_be_saved_frees_its_place(store, trials, monkeypatch):
    monkeypatch.setattr(jobs_module, "SAVE_WAITS", ())
    jobs = Jobs(store, daily_limit=1000)
    ids = _start(jobs, "a", "b", "c", "d")
    _until(lambda: len(trials.began) == 3)
    _broken(monkeypatch, store, "fail", 1)
    trials.end("a")
    _until(lambda: "d" in trials.topics)
    assert store.get(ids[0]).status == "interrupted"
    trials.end("b", "c", "d")
    jobs.wait(10)


def test_nobody_waits_for_calls_that_cannot_come_back(store, trials):
    """A trial on a visitor's own key holds none of the site's calls."""
    jobs = Jobs(store, daily_limit=0)
    _start(jobs, "mine", ai=AI)
    with pytest.raises(NoCallsLeft):
        jobs.start(DebateRequest("free", "both"))
    assert not jobs.working()
    trials.end("mine")
    jobs.wait(10)


def test_a_line_for_free_calls_does_not_block_a_visitors_own_key(store, trials, monkeypatch):
    monkeypatch.setattr(jobs_module, "MAX_WAITING", 2)
    jobs = Jobs(store, daily_limit=50)
    _start(jobs, "a", "b", "c")  # b and c wait for calls, two places are empty
    (mine,) = _start(jobs, "mine", ai=AI)
    assert jobs.place(mine) is None and jobs.waiting() == 2
    _start(jobs, "mine too", ai=AI)
    with pytest.raises(Busy):  # now every place is taken
        jobs.start(DebateRequest("third", "both", AI))
    trials.end("a", "b", "c", "mine", "mine too")
    jobs.wait(10)


def test_the_providers_number_does_not_know_what_we_have_promised(store, trials):
    jobs = Jobs(store, daily_limit=1000, provider_calls_left=lambda: 40)  # nothing was sent yet, so it stays 40
    first, second = _start(jobs, "a", "b")
    assert jobs.place(first) is None and jobs.place(second) == 1 and jobs.status()[0] == 6
    trials.end("a", "b")
    jobs.wait(10)
    assert trials.topics == ["a", "b"]


def test_shutdown_does_not_queue_behind_a_slow_database(store, trials, monkeypatch):
    jobs = Jobs(store, daily_limit=1000)
    real = store.delete_old
    monkeypatch.setattr(store, "delete_old", lambda: (time.sleep(1), real()))
    turned_away = []

    def start(n):
        try:
            jobs.start(DebateRequest(str(n), "both", AI))
        except Busy:
            turned_away.append(n)

    threads = [threading.Thread(target=start, args=(n,)) for n in range(6)]
    for thread in threads:
        thread.start()
    time.sleep(0.2)
    began = time.monotonic()
    jobs.shutdown()
    assert time.monotonic() - began < 3
    for thread in threads:
        thread.join(5)
    assert len(turned_away) == 6 and not trials.topics


def test_a_place_in_line_survives_a_long_database_failure(store, trials, monkeypatch):
    jobs = Jobs(store, daily_limit=1000)
    ids = _start(jobs, "a", "b", "c", "d")
    later = time.time() + 200
    monkeypatch.setattr(store_module, "now", lambda: later)  # no sign of life could be saved for 200 seconds
    assert store.get(ids[3]).status == "waiting" and store.get(ids[0]).status == "running"
    trials.end("a", "b", "c", "d")
    jobs.wait(10)
    assert trials.topics[-1] == "d"


def test_a_start_whose_confirmation_got_lost_still_runs(store, trials, monkeypatch):
    jobs = Jobs(store, daily_limit=1000)
    ids = _start(jobs, "a", "b", "c", "d")
    real, lost = store.begin, []

    def begin(*args):
        reply = real(*args)
        if not lost:
            lost.append(1)
            raise OperationalError("s", {}, Exception("connection lost"))
        return reply

    monkeypatch.setattr(store, "begin", begin)
    trials.end("a", "b", "c", "d")
    jobs.wait(10)
    assert lost and trials.topics[-1] == "d" and store.get(ids[3]).status == "failed" and store.calls_left(1000) == 1000


def test_a_backup_that_runs_out_in_the_middle_is_paused_too(store, monkeypatch):
    class Refused(Exception):
        status_code = 429

    def refuse(*args, **kwargs):
        exc = Refused("limit: requests per day")
        exc.left_main_because = "too slow"
        raise exc

    _fake_run(monkeypatch, refuse)
    jobs = Jobs(store, daily_limit=50, backup=True)
    debate = _finish(jobs, store, DebateRequest("x", "both"))
    assert not jobs.backup_ready()
    assert "isn't responding" in debate.message  # the main model was only slow, so "used up" would be wrong


def test_old_debates_are_deleted_while_nobody_starts_one(store, monkeypatch):
    jobs, clock, deleted = Jobs(store, daily_limit=50), [0.0], []
    monkeypatch.setattr(jobs_module, "now", lambda: clock[0])
    monkeypatch.setattr(store, "delete_old", lambda: deleted.append(clock[0]))
    for clock[0] in (0.0, 60.0, 3700.0):
        jobs.status()
    assert deleted == [0.0, 3700.0]


def test_a_waiting_trial_reports_that_it_is_alive(store, trials, monkeypatch):
    monkeypatch.setattr(jobs_module, "BEAT", 0.05)
    monkeypatch.setattr(store_module, "SILENT", 2)
    jobs = Jobs(store, daily_limit=1000)
    ids = _start(jobs, "a", "b", "c", "d")
    time.sleep(2.5)
    store.interrupt_unfinished()  # as another copy of the site would
    assert store.get(ids[3]).status == "waiting"
    trials.end("a", "b", "c", "d")
    jobs.wait(10)
    assert trials.topics[-1] == "d"


def test_the_places_count_for_all_copies_of_the_site(store, store_url, trials):
    one, other = Jobs(store, daily_limit=1000), Jobs(Store(store_url), daily_limit=1000)
    _start(one, "a", "b")
    _start(other, "c", "d")
    _until(lambda: len(trials.began) == 3)
    time.sleep(0.2)
    assert "d" not in trials.topics
    trials.end("a", "b", "c", "d")
    one.wait(10)
    other.wait(10)
    assert trials.topics[-1] == "d"


def test_the_status_says_when_new_trials_must_wait(store, trials):
    jobs = Jobs(store, daily_limit=1000)
    assert not jobs.status()[1] and not jobs.working()
    _start(jobs, "a", "b")
    assert not jobs.status()[1] and jobs.working() and jobs.waiting() == 0
    _start(jobs, "c")
    assert jobs.status()[1]
    _start(jobs, "d")
    assert jobs.status()[1] and jobs.waiting() == 1
    trials.end("a", "b", "c", "d")
    jobs.wait(10)
    assert not jobs.status()[1] and not jobs.working()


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


def test_many_starts_at_the_same_moment_start_only_three(store, monkeypatch):
    go, gate, started, ran = threading.Event(), threading.Barrier(8), [], []
    _fake_run(monkeypatch, lambda *a, **k: ran.append(1) or go.wait(10) and 1 / 0)
    monkeypatch.setattr(jobs_module, "MAX_WAITING", 0)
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
    assert len(started) == len(ran) == 3


def test_a_debate_reports_while_it_works_so_no_other_copy_ends_it(store, store_url, monkeypatch):
    go = threading.Event()
    _fake_run(monkeypatch, lambda *a, **k: go.wait(10) and 1 / 0)
    monkeypatch.setattr(jobs_module, "BEAT", 0.05)
    monkeypatch.setattr(store_module, "SILENT", 2)
    monkeypatch.setattr(jobs_module, "MAX_RUNNING", 1)
    monkeypatch.setattr(jobs_module, "MAX_WAITING", 0)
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
    monkeypatch.setattr(jobs_module, "MAX_RUNNING", 1)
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
    Jobs.wait(jobs, 10)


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


def test_a_reply_that_does_not_fit_the_form_is_not_logged(store, monkeypatch, caplog):
    """LangChain's error repeats the reply, and the reply repeats the topic."""
    caplog.set_level(logging.DEBUG)
    error = OutputParserException('Failed to parse DebatePlan from completion {"proposition": "private topic"}')
    _fake_run(monkeypatch, lambda *a, **k: (_ for _ in ()).throw(error))
    _finish(Jobs(store, daily_limit=50), store, DebateRequest("x", "both"))
    assert "private topic" not in caplog.text and "did not fit the form" in caplog.text
