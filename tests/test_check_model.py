"""The script that tries a model with a few calls before a whole debate is spent on it."""

import json

from scripts import check_model
from tests.conftest import tool_request

VERDICT = {"winner": "pro", "confidence": 0.6, "summary": "s", "claim_rating": None, "strongest_pro_point": "a",
           "strongest_con_point": "b", "key_uncertainties": [], "next_steps": [],
           "rulings": [{"side": "pro", "title": "Saves commuting time", "outcome": "stands", "weight": 7, "reason": "r"},
                       {"side": "con", "title": "Less contact with colleagues", "outcome": "weakened", "weight": 5, "reason": "r"}]}


def _good(request):
    if isinstance(request.get("tool_choice"), dict):
        return tool_request("Verdict", VERDICT)
    if request.get("response_format"):
        return {"role": "assistant", "content": json.dumps(VERDICT)}
    if request.get("tools"):
        return tool_request("calculator", {"expression": "17 * 23"})
    return {"role": "assistant", "content": "The answer is 391."}


def test_working_model_passes_every_check(openrouter):
    openrouter.script = _good
    result = check_model.check_model(openrouter.model)
    assert result == {"tools": True, "function_calling": True, "json_schema": True, "calls": 4, "errors": []}
    assert len(openrouter.requests) == 4


def test_failures_are_reported_without_stopping(openrouter):
    openrouter.script = lambda request: 500
    result = check_model.check_model(openrouter.model)
    assert not (result["tools"] or result["function_calling"] or result["json_schema"])
    assert len(result["errors"]) == 3 and result["calls"] <= 6


def test_answer_without_using_the_tool_fails_the_tool_check(openrouter):
    openrouter.script = lambda r: _good(r) if r.get("response_format") or isinstance(r.get("tool_choice"), dict) else {
        "role": "assistant", "content": "391"}
    assert check_model.check_model(openrouter.model)["tools"] is False


def test_verdict_that_skips_a_point_fails(openrouter):
    partial = VERDICT | {"rulings": VERDICT["rulings"][:1]}
    openrouter.script = lambda r: {"role": "assistant", "content": json.dumps(partial)} if r.get("response_format") else _good(r)
    result = check_model.check_model(openrouter.model)
    assert result["function_calling"] is True and result["json_schema"] is False


def test_a_model_that_cannot_be_created_does_not_stop_the_next(openrouter, monkeypatch, capsys):
    def get_llm(spec):
        if spec == "bad":
            raise ValueError("no such model")
        return openrouter.model

    openrouter.script = _good
    monkeypatch.setattr(check_model, "get_llm", get_llm)
    assert check_model.main(["bad", "good"]) == 0
    out = capsys.readouterr().out
    assert "no such model" in out and "| good | yes | yes | yes | 4 |" in out
