import _thread
import json
import signal
import sys
import threading
import time

import pytest

import debate.config
import main
from debate import runner
from debate.graph import build_graph
from tests.conftest import tool_request
from tests.fakes import FAKE_TOOLS, ScriptedModel


def _use(monkeypatch, model):
    monkeypatch.setattr(runner, "get_llms", lambda *args: (model, {}))
    monkeypatch.setattr(runner, "build_graph", lambda **kw: build_graph(tools=FAKE_TOOLS, **kw))


def test_out_creates_missing_parent_folders(tmp_path, monkeypatch):
    out = tmp_path / "reports" / "nested" / "report.md"
    _use(monkeypatch, ScriptedModel())
    monkeypatch.setattr(sys, "argv", ["main.py", "x", "--depth", "quick", "--rounds", "1", "--out", str(out)])
    assert main.main() == 0
    assert "## Verdict:" in out.read_text(encoding="utf-8")


def _run_cli(monkeypatch, model, *args):
    _use(monkeypatch, model)
    monkeypatch.setattr(sys, "argv", ["main.py", "x", "--depth", "quick", "--rounds", "1", *args])
    return main.main()


def _worst_case(request):
    """Always wants another tool, and a judge that rules on nothing: the most calls a debate can make."""
    choice = request.get("tool_choice")
    if isinstance(choice, dict):
        name = choice["function"]["name"]
        return tool_request(name, {
            "DebatePlan": {"kind": "open", "proposition": "p", "pro_label": "a", "con_label": "b", "criteria": ["c"],
                           "pro_queries": ["q"], "con_queries": ["q"]},
            "PointList": {"points": [{"title": "t", "detail": "d", "evidence": "e", "source_urls": [], "strength": 5}]},
            "LinkChecks": {"checks": []},
            "Verdict": {"winner": "tie", "confidence": 0.5, "summary": "s", "claim_rating": None, "rulings": [],
                        "strongest_pro_point": "", "strongest_con_point": "", "key_uncertainties": [], "next_steps": []},
        }[name])
    if request.get("tools"):
        return tool_request("calculator", {"expression": "1+1"})
    return {"role": "assistant", "content": "done"}


def test_calls_shown_match_the_requests_really_sent(openrouter, monkeypatch, capsys):
    openrouter.script = _worst_case
    assert _run_cli(monkeypatch, openrouter.model) == 0
    assert len(openrouter.requests) == 19
    assert "Model calls: 19" in capsys.readouterr().out


def test_failed_run_is_explained_in_one_line(openrouter, monkeypatch, capsys):
    openrouter.script = lambda request: 429 if len(openrouter.requests) > 1 else _worst_case(request)
    assert _run_cli(monkeypatch, openrouter.model) == 1
    err = capsys.readouterr().err
    assert "Stopped after" in err and "slow down" in err and "Traceback" not in err


def test_debug_setting_adds_the_full_error(openrouter, monkeypatch, capsys):
    monkeypatch.setenv("DEBATE_DEBUG", "1")
    openrouter.script = lambda request: 429
    assert _run_cli(monkeypatch, openrouter.model) == 1
    assert "Traceback" in capsys.readouterr().err


def test_missing_key_names_the_setting(monkeypatch, capsys):
    monkeypatch.setenv("DEBATE_MODEL", "openrouter:x/y:free")
    monkeypatch.setattr(sys, "argv", ["main.py", "x"])
    assert main.main() == 1
    err = capsys.readouterr().err
    assert "OPENROUTER_API_KEY" in err and "Traceback" not in err


@pytest.mark.parametrize("ending", [" ", "\r"])
@pytest.mark.parametrize("debug", ["0", "1"])
def test_a_key_is_never_printed(openrouter, monkeypatch, capsys, ending, debug):
    secret = "placeholder-secret-value"
    monkeypatch.setenv("OPENROUTER_API_KEY", secret + ending)
    monkeypatch.setenv("DEBATE_DEBUG", debug)
    openrouter.script = lambda request: {"body": {"error": {"code": 500, "message": f"bad key {secret}"}}}
    assert _run_cli(monkeypatch, debate.config.get_llm("openrouter:x/y:free")) == 1
    out = capsys.readouterr()
    assert secret not in out.out + out.err and "[hidden]" in out.err
    assert len(openrouter.requests) == 3  # the stray character was removed, so the request could be sent (and retried)


def test_a_wrong_key_names_the_setting(openrouter, monkeypatch, capsys):
    openrouter.script = lambda request: 401
    assert _run_cli(monkeypatch, openrouter.model) == 1
    assert "OPENROUTER_API_KEY" in capsys.readouterr().err


def test_a_researcher_with_nothing_to_say_stops_the_debate(openrouter, monkeypatch, capsys):
    blank = {"role": "assistant", "content": ""}
    openrouter.script = lambda r: _worst_case(r) if isinstance(r.get("tool_choice"), dict) else blank
    assert _run_cli(monkeypatch, openrouter.model) == 1
    assert "researcher returned no text" in capsys.readouterr().err


def test_a_missing_rebuttal_is_shown_in_the_report(openrouter, monkeypatch, capsys):
    def script(request):
        if isinstance(request.get("tool_choice"), dict):
            return _worst_case(request)
        rebutting = "OPPONENT's points" in json.dumps(request)
        return {"role": "assistant", "content": "" if rebutting else "dossier"}

    openrouter.script = script
    assert _run_cli(monkeypatch, openrouter.model) == 0
    assert "(The model returned no rebuttal.)" in capsys.readouterr().out


@pytest.mark.parametrize("bad", ["folder", "file/r.md"])
def test_a_report_path_that_cannot_work_is_refused_before_any_call(tmp_path, monkeypatch, capsys, bad):
    (tmp_path / "folder").mkdir()
    (tmp_path / "file").write_text("keep me")
    monkeypatch.setattr(main, "run", lambda *args, **kwargs: pytest.fail("a run was started"))
    monkeypatch.setattr(sys, "argv", ["main.py", "x", "--out", str(tmp_path / bad)])
    assert main.main() == 2
    err = capsys.readouterr().err
    assert "--out" in err and "Traceback" not in err and (tmp_path / "file").read_text() == "keep me"


def test_a_failed_run_leaves_the_old_report_alone(tmp_path, openrouter, monkeypatch):
    (tmp_path / "r.md").write_text("old")
    openrouter.script = lambda request: 400
    assert _run_cli(monkeypatch, openrouter.model, "--out", str(tmp_path / "r.md")) == 1
    assert (tmp_path / "r.md").read_text() == "old"
    assert _run_cli(monkeypatch, openrouter.model, "--out", str(tmp_path / "new.md")) == 1
    assert not (tmp_path / "new.md").exists()


def test_a_report_that_cannot_be_written_is_printed(tmp_path, monkeypatch, capsys):
    real = main.Path.write_text
    monkeypatch.setattr(main.Path, "write_text", lambda self, *a, **k: (_ for _ in ()).throw(OSError("disk full"))
                        if self.name == "r.md" else real(self, *a, **k))
    assert _run_cli(monkeypatch, ScriptedModel(), "--out", str(tmp_path / "r.md")) == 1
    said = capsys.readouterr()
    assert "## Verdict:" in said.out and "disk full" in said.err


def test_any_language_can_be_printed_to_a_file(tmp_path):
    """Windows gives a redirected program an old encoding without Hindi letters."""
    import os
    import subprocess

    code = "import main; main._any_language(); print('\\u0939\\u093f\\u0928\\u094d\\u0926\\u0940')"
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, env=os.environ | {"PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"})
    assert done.returncode == 0 and "हिन्दी" in done.stdout.decode("utf-8")


@pytest.mark.parametrize("typed, answer", [("", True), ("y", True), ("Yes ", True), ("n", False), ("NO", False), ("No tax on tea", "No tax on tea")])
def test_yes_and_no_are_answers_and_not_topics(monkeypatch, typed, answer):
    monkeypatch.setattr("builtins.input", lambda prompt: typed)
    assert main._ask_human({"kind": "claim", "proposition": "p", "pro_label": "a", "con_label": "b"}) == answer


@pytest.mark.parametrize("value", ["0", "-1", "two", "1.5"])
def test_a_wrong_number_of_rounds_is_refused(monkeypatch, capsys, value):
    monkeypatch.setattr(sys, "argv", ["main.py", "x", "--rounds", value])
    with pytest.raises(SystemExit) as stopped:
        main.main()
    assert stopped.value.code == 2 and "whole number above 0" in capsys.readouterr().err
    if value != "0":  # which gives the one round there always is
        monkeypatch.setenv("DEBATE_MAX_ROUNDS", value)
        with pytest.raises(ValueError, match="DEBATE_MAX_ROUNDS"):
            debate.config.get_max_rounds()


def test_a_blank_number_of_rounds_means_the_default(monkeypatch):
    monkeypatch.setenv("DEBATE_MAX_ROUNDS", " ")
    assert debate.config.get_max_rounds() == 2


def test_ctrl_c_stops_both_sides_at_once(monkeypatch, capsys):
    class Interrupted(ScriptedModel):
        def _generate(self, messages, *args, **kwargs):
            if self.tools_bound:
                with lock:
                    sent.append(1)
                    if len(sent) == 2:  # both sides are at work
                        _thread.interrupt_main(signal.SIGINT)
                time.sleep(0.5)
            return super()._generate(messages, *args, **kwargs)

    sent, lock = [], threading.Lock()
    began = time.monotonic()
    assert _run_cli(monkeypatch, Interrupted()) == 130
    assert time.monotonic() - began < 5 and "Stopped after" in capsys.readouterr().err
    time.sleep(1)  # long enough for the next calls, if there were any
    assert len(sent) == 2
