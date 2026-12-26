import json
import sys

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
