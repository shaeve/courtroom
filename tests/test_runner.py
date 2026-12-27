"""One debate from start to finish: retries, the call limit and the backup model."""

import threading

import pytest

from debate import retry, runner
from debate.config import DEPTHS
from debate.usage import CallCounter, CallLimitReached
from tests.conftest import tool_request
from tests.fakes import FAKE_TOOLS, REAL_URL
from tests.test_cli import _worst_case


def _greedy(request):
    """Uses every call a debate can make: always wants a tool, and gets every structured answer wrong the first time."""
    choice = request.get("tool_choice")
    if isinstance(choice, dict):
        name = choice["function"]["name"]
        if "did not fit the required format" not in str(request["messages"][-1]["content"]):
            return tool_request(name, {"nonsense": 1})
        if name == "GateDecision":
            return tool_request(name, {"should_continue": True, "reason": "r", "focus_for_next_round": ""})
        if name == "PointList":  # with a link, so that it is checked
            return tool_request(name, {"points": [{"title": "t", "detail": "d", "evidence": "e", "source_urls": [REAL_URL], "strength": 5}]})
    elif request.get("tools"):
        return tool_request("fetch_page", {"url": REAL_URL})
    return _worst_case(request)


@pytest.fixture
def run(openrouter, monkeypatch):
    """Runs through runner.run with the real client; `models` can hold a main and a backup model."""
    real = runner.build_graph
    monkeypatch.setattr(runner, "build_graph", lambda **kw: real(tools=FAKE_TOOLS, **kw))
    monkeypatch.setenv("DEBATE_MODEL", "openrouter:main/model:free")

    def go(depth="quick", mode="both", rounds=1, calls=None, **kw):
        return runner.run("q", depth=depth, mode=mode, max_rounds=rounds, calls=calls or CallCounter(), **kw)

    return go


@pytest.mark.parametrize("depth, mode, rounds, expected", [
    ("quick", "both", 1, 28), ("quick", "both", 2, 34), ("quick", "pros", 1, 15), ("standard", "cons", 1, 27)])
def test_worst_case_matches_a_real_run(openrouter, run, depth, mode, rounds, expected):
    openrouter.script = _greedy
    calls = CallCounter()
    assert run(depth, mode, rounds, calls).state["plan"]
    assert len(openrouter.requests) == calls.count == expected == runner.worst_case_calls(depth, mode, rounds)


def test_every_depth_has_a_worst_case():
    assert [runner.worst_case_calls(d, "both", 1) for d in DEPTHS] == [28, 44, 76]


def test_the_call_over_the_limit_is_never_sent(openrouter, run, monkeypatch):
    monkeypatch.setattr(runner, "worst_case_calls", lambda *args: 1)  # 7 with the spare calls
    openrouter.script = _greedy
    calls = CallCounter()
    with pytest.raises(CallLimitReached, match="7"):
        run(calls=calls)
    assert len(openrouter.requests) == calls.count == 7  # PRO and CON were running side by side


@pytest.mark.parametrize("status", [429, 503])
def test_a_busy_model_is_retried_and_recovers(openrouter, run, waits, status):
    openrouter.replies = [status, status]
    openrouter.script = _worst_case
    calls = CallCounter()
    assert run(calls=calls).state["verdict"]
    assert waits == [5, 15] and calls.count == len(openrouter.requests) == 21


def test_it_gives_up_after_two_retries(openrouter, run, waits):
    openrouter.script = lambda request: 429
    with pytest.raises(Exception, match="slow down"):
        run()
    assert len(openrouter.requests) == 3 and waits == [5, 15]


@pytest.mark.parametrize("status, message", [(401, "bad key"), (400, "bad request"), (429, "Rate limit exceeded: free-models-per-day")])
def test_errors_that_waiting_cannot_fix_are_not_retried(openrouter, run, waits, status, message):
    openrouter.script = lambda request: status
    openrouter.error = {"code": status, "message": message}
    with pytest.raises(Exception, match=message.split(":")[0]):
        run()
    assert len(openrouter.requests) == 1 and waits == []


@pytest.mark.parametrize("asked, waited", [("2", [2, 2]), ("60", [60, 60]), ("61", []), ("soon", [5, 15])])
def test_the_waiting_time_the_service_asks_for_is_respected(openrouter, run, waits, asked, waited):
    openrouter.script = lambda request: 429
    openrouter.headers = {"retry-after": asked}
    with pytest.raises(Exception, match="slow down"):
        run()
    assert waits == waited


def test_a_timeout_is_not_retried():
    import httpx

    assert retry.wait_before_retry(httpx.ReadTimeout("slow"), 0) is None  # it already took two minutes


def _busy_main(request):
    return 429 if request["model"] == "main/model:free" else _worst_case(request)


def test_the_backup_takes_over_when_the_main_model_is_busy_at_the_start(openrouter, run, monkeypatch, capsys):
    openrouter.script = _busy_main
    with pytest.raises(Exception, match="slow down"):
        run()  # no backup set
    openrouter.requests.clear()
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", "openrouter:backup/model:free")
    calls = CallCounter()
    result = run(calls=calls)
    assert result.model == "openrouter:backup/model:free" and result.state["verdict"]
    assert calls.count == len(openrouter.requests) == 22  # the refused calls still count
    assert {r["model"] for r in openrouter.requests[3:]} == {"backup/model:free"}
    assert "is busy" in capsys.readouterr().err


def test_the_backup_takes_over_when_the_main_model_is_used_up(openrouter, run, monkeypatch):
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", "openrouter:backup/model:free")
    openrouter.error = {"code": 429, "message": "Rate limit exceeded: free-models-per-day"}
    openrouter.script = _busy_main
    assert run().model == "openrouter:backup/model:free"
    assert [r["model"] for r in openrouter.requests].count("main/model:free") == 1


def test_the_backup_can_be_asked_for_at_once(openrouter, monkeypatch):
    monkeypatch.setenv("DEBATE_MODEL", "openrouter:main/model:free")
    monkeypatch.setenv("DEBATE_JUDGE_MODEL", "openrouter:judge/model:free")
    with pytest.raises(ValueError, match="DEBATE_BACKUP_MODEL"):
        runner.run("q", calls=CallCounter(), use_backup=True)
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", "openrouter:backup/model:free")
    openrouter.script = lambda request: 401
    with pytest.raises(Exception, match="slow down"):
        runner.run("q", calls=CallCounter(), use_backup=True)
    assert {r["model"] for r in openrouter.requests} == {"backup/model:free"}


MAIN, BACKUP = "openrouter:main/model:free", "openrouter:backup/model:free"


def _asked_for(request):
    """The form a request wants filled in, or None for a researcher's or rebutter's turn."""
    choice = request.get("tool_choice")
    return choice["function"]["name"] if isinstance(choice, dict) else None


def _slow_judge(openrouter):
    """The main model answers everything, but its verdict trickles in for longer than the time limit."""
    def script(request):
        slow = request["model"] == "main/model:free" and _asked_for(request) == "Verdict"
        openrouter.trickle = 4 if slow else 0
        return _worst_case(request)
    return script


@pytest.fixture
def short_limit(monkeypatch):
    monkeypatch.setattr("debate.openrouter.LIMIT_SECONDS", 1.5)  # ordinary replies need far less, also on a busy machine


def test_the_backup_finishes_a_debate_whose_judge_is_too_slow(openrouter, run, monkeypatch, short_limit, capsys):
    openrouter.script = _slow_judge(openrouter)
    with pytest.raises(Exception, match="too long"):
        run()  # no backup set
    openrouter.requests.clear()
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", BACKUP)
    calls, steps = CallCounter(), []
    result = run(calls=calls, on_update=lambda node, update: steps.append(node))
    assert result.state["verdict"] and result.state["pro_points"] and result.state["con_points"]
    assert (result.model, result.finished_by) == (MAIN, BACKUP)
    theirs = [_asked_for(r) for r in openrouter.requests if r["model"] == "backup/model:free"]
    assert theirs and set(theirs) == {"Verdict"}  # nothing that was finished is done again
    assert calls.count == len(openrouter.requests) and calls.limit == 34  # one limit for both models together
    assert len(steps) == len(set(steps)) and steps[-1] == "judge"
    assert "too slow" in capsys.readouterr().err


@pytest.mark.parametrize("message", ["slow down", "Rate limit exceeded: free-models-per-day"])
def test_the_backup_takes_over_when_a_researcher_fails(openrouter, run, monkeypatch, message):
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", BACKUP)
    openrouter.error = {"code": 429, "message": message}
    openrouter.script = lambda request: 429 if request["model"] == "main/model:free" and _asked_for(request) != "DebatePlan" \
        else _worst_case(request)
    steps = []
    result = run(on_update=lambda node, update: steps.append(node))
    assert result.state["verdict"] and result.finished_by == BACKUP
    assert [_asked_for(r) for r in openrouter.requests].count("DebatePlan") == 1
    assert len(steps) == len(set(steps)) and {"pro_research", "con_research", "judge"} <= set(steps)


def test_the_side_that_finished_keeps_its_points(openrouter, run, monkeypatch):
    """CON is done before PRO fails. Its step must be neither repeated nor reported twice."""
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", BACKUP)
    steps, con_done = [], threading.Event()

    def note(node, update):
        steps.append(node)
        if node == "con_research":
            con_done.set()

    def script(request):
        if request["model"] == "main/model:free" and _asked_for(request) is None and "You are the PRO researcher" in str(request["messages"][0]):
            assert con_done.wait(10)
            return 429
        return _worst_case(request)

    openrouter.script = script
    result = run(on_update=note)
    assert result.finished_by == BACKUP and result.state["con_points"]
    assert steps.count("con_research") == steps.count("pro_research") == 1
    first_backup = next(i for i, r in enumerate(openrouter.requests) if r["model"] == "backup/model:free")
    assert not any("You are the CON researcher" in str(r["messages"][0]) for r in openrouter.requests[first_backup:])


def test_the_backup_takes_over_when_the_first_reply_is_too_slow(openrouter, run, monkeypatch, short_limit):
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", BACKUP)

    def script(request):
        openrouter.trickle = 4 if request["model"] == "main/model:free" else 0
        return _worst_case(request)

    openrouter.script = script
    result = run()
    assert result.state["verdict"] and (result.model, result.finished_by) == (BACKUP, "")


def test_no_switch_once_the_debate_was_stopped(openrouter, run, monkeypatch, short_limit, capsys):
    """The website's ten minutes are over, so a new model must not start."""
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", BACKUP)
    stop, slow = threading.Event(), _slow_judge(openrouter)

    def script(request):
        if _asked_for(request) == "Verdict":
            stop.set()
        return slow(request)

    openrouter.script = script
    with pytest.raises(Exception, match="too long"):  # the real reason, not that the backup was stopped
        run(stop=stop)
    assert "using the backup" not in capsys.readouterr().err
    assert {r["model"] for r in openrouter.requests} == {"main/model:free"}


def test_a_visitors_slow_model_never_moves_to_the_owners_backup(openrouter, run, monkeypatch, short_limit):
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", BACKUP)
    openrouter.script = _slow_judge(openrouter)
    with pytest.raises(Exception, match="too long"):
        run(spec=MAIN, api_key="caller-key-1")
    assert {r["model"] for r in openrouter.requests} == {"main/model:free"}


def test_a_failed_side_stops_the_other_but_not_the_debate():
    outer = threading.Event()
    stop, error = retry.SideStop(outer), ValueError("the reason")
    assert not stop.is_set()
    stop.fail(error)
    stop.fail(retry.Stopped("the other side"))
    assert stop.is_set() and stop.cause is error and not outer.is_set()
    stop.wait(60)  # returns at once
    ended = retry.SideStop(outer)
    outer.set()
    assert ended.is_set() and ended.cause is None
    ended.wait(60)


def test_a_wrong_key_halfway_does_not_switch_models(openrouter, run, monkeypatch):
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", BACKUP)
    openrouter.script = lambda request: 401 if len(openrouter.requests) > 1 else _worst_case(request)
    with pytest.raises(Exception, match="slow down"):
        run()
    assert {r["model"] for r in openrouter.requests} == {"main/model:free"}


def test_a_wrong_key_does_not_switch_models(openrouter, run, monkeypatch):
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", "openrouter:backup/model:free")
    openrouter.script = lambda request: 401
    with pytest.raises(Exception, match="slow down"):
        run()
    assert len(openrouter.requests) == 1


@pytest.mark.parametrize("asked", ["-1", "nan", "soon"])
def test_an_odd_requested_wait_is_ignored(openrouter, run, waits, asked):
    openrouter.headers = {"retry-after": asked}
    openrouter.replies = [429]
    openrouter.script = _worst_case
    assert run().state["verdict"] and waits == [5]


@pytest.mark.parametrize("rounds", [0, -1])
def test_there_is_always_one_round_and_room_for_it(openrouter, run, monkeypatch, rounds):
    monkeypatch.setenv("DEBATE_MAX_ROUNDS", str(rounds))
    openrouter.script = _greedy
    assert run(rounds=rounds).state["verdict"]
    assert len(openrouter.requests) == 28


def test_recovered_retries_do_not_use_up_the_debate(openrouter, run):
    """Even a debate that needs every call can finish after six busy replies, and no more than six."""
    def busy_first(times):
        seen = []

        def script(request):
            seen.append(1)
            return 429 if len(seen) % 2 and len(seen) < 2 * times else _greedy(request)  # one at a time, so each recovers
        return script

    openrouter.script = busy_first(6)
    calls = CallCounter()
    assert run(mode="pros", calls=calls).state["pro_points"]
    assert calls.count == calls.limit == 15 + 6
    openrouter.script = busy_first(7)
    with pytest.raises(CallLimitReached, match="21"):
        run(mode="pros")


def test_a_failed_backup_says_why_the_main_model_was_left(openrouter, run, monkeypatch):
    monkeypatch.setenv("DEBATE_BACKUP_MODEL", "openrouter:backup/model:free")
    openrouter.script = lambda request: 429  # busy, then the backup is busy too
    with pytest.raises(Exception, match="slow down") as caught:
        run()
    assert caught.value.left_main_because == "busy"
