"""The judge must rule on every point; code checks it, retries once, then warns."""

import re

import httpx
import pytest
from langchain_core.exceptions import OutputParserException
from langchain_core.utils.function_calling import convert_to_openai_tool

from debate import prompts
from debate.graph import build_graph, run_debate
from debate.report import render_markdown
from debate.retry import Stopped
from debate.schemas import DebatePlan, Point, PointList, Ruling, Verdict, compute_tally, match_rulings
from debate.usage import CallLimitReached
from tests.fakes import FAKE_TOOLS, ScriptedModel


class FaultyJudge(ScriptedModel):
    """Drops the ruling on 'PRO point 2' and/or adds an invented one, for the first `bad_calls` verdicts."""

    bad_calls: int = 99
    skip: bool = True
    invent: bool = False

    def _structured(self, schema, messages):
        result = super()._structured(schema, messages)
        if schema is Verdict:
            briefs = self.shared.setdefault("briefs", [])
            briefs.append(messages[-1].content)
            if len(briefs) <= self.bad_calls:
                if self.skip:
                    result.rulings = [r for r in result.rulings if r.title != "PRO point 2"]
                if self.invent:
                    result.rulings.append(_ruling("con", "Invented point", weight=10))
        return result


def _ruling(side, title, outcome="stands", weight=5):
    return Ruling(side=side, title=title, outcome=outcome, weight=weight, reason="r")


def _point(title):
    return Point(title=title, detail="d", evidence="e", strength=5)


def _verdict(*rulings):
    return Verdict(winner="tie", confidence=0.5, summary="s", rulings=list(rulings), strongest_pro_point="p",
                   strongest_con_point="c", key_uncertainties=[], next_steps=[])


def _debate(model):
    state = run_debate("x", graph=build_graph(llm=model, tools=FAKE_TOOLS, depth="quick"), max_rounds=1)
    return state, compute_tally(state["verdict"], state["pro_points"], state["con_points"]), render_markdown(state)


def test_complete_verdict_is_not_retried_and_has_no_warning():
    model = FaultyJudge(bad_calls=0)
    state, tally, report = _debate(model)
    assert len(model.shared["briefs"]) == 1
    assert not state["verdict"].incomplete and tally.unruled == 0
    assert "Incomplete verdict" not in report


def test_skipped_point_is_retried_once_with_the_missing_title():
    model = FaultyJudge(bad_calls=1)
    state, tally, report = _debate(model)
    first, second = model.shared["briefs"]
    assert "missed" not in first and "- PRO: PRO point 2" in second
    assert "- PRO: PRO point 1" not in second  # only the missing ones are listed
    assert not state["verdict"].incomplete and tally.unruled == 0
    assert "Incomplete verdict" not in report


def test_still_missing_after_retry_marks_verdict_incomplete_and_warns():
    model = FaultyJudge()
    state, tally, report = _debate(model)
    assert len(model.shared["briefs"]) == 2  # one retry, never more
    assert state["verdict"].incomplete and state["verdict"].unruled_points == ["PRO: PRO point 2"]
    assert tally.unruled == 1 and tally.pro_standing == 2
    assert "Incomplete verdict" in report and "PRO: PRO point 2" in report


def test_invented_title_is_not_counted_and_is_flagged():
    model = FaultyJudge(skip=False, invent=True)
    state, tally, report = _debate(model)
    assert len(model.shared["briefs"]) == 1  # every real point was covered, so no retry
    assert not state["verdict"].incomplete
    assert tally.con_weighted == 0 and tally.con_standing == 0 and tally.majority == "pro"
    assert "not counted" in report and "Invented point" in report


def test_invented_title_does_not_hide_a_skipped_point():
    state, tally, _ = _debate(FaultyJudge(skip=True, invent=True))
    assert state["verdict"].unruled_points == ["PRO: PRO point 2"] and tally.unruled == 1


def test_a_worse_retry_does_not_replace_the_first_verdict():
    class WorseSecondTime(FaultyJudge):
        def _structured(self, schema, messages):
            result = super()._structured(schema, messages)
            if schema is Verdict and len(self.shared["briefs"]) == 2:
                result.rulings = []
            return result

    state, tally, _ = _debate(WorseSecondTime())
    assert len(state["verdict"].rulings) == 5 and tally.unruled == 1


def test_matching_ignores_case_numbering_and_strength_suffix_but_not_side():
    pro, con = [_point("Cuts  costs"), _point("2.5 million jobs")], [_point("Is slow")]
    verdict = _verdict(_ruling("pro", "1. cuts costs [strength 5/10]"), _ruling("pro", "2.5 Million jobs"), _ruling("pro", "Is slow"))
    matched, unmatched, unruled = match_rulings(verdict, pro, con)
    assert len(matched) == 2 and [r.title for r in unmatched] == ["Is slow"] and unruled == ["CON: Is slow"]


def test_duplicate_rulings_count_once():
    tally = compute_tally(_verdict(_ruling("pro", "A"), _ruling("pro", "A"), _ruling("con", "B")), [_point("A")], [_point("B")])
    assert tally.pro_standing == 1 and tally.majority == "tie" and tally.unruled == 0


def test_two_points_with_the_same_title_need_two_rulings():
    assert compute_tally(_verdict(_ruling("pro", "A")), [_point("A"), _point("A")], []).unruled == 1


def test_judge_model_cannot_mark_its_own_coverage():
    assert "unruled_points" not in str(convert_to_openai_tool(Verdict))


def test_title_copied_with_its_detail_still_matches():
    """Seen with a real free model: it wrote 'Saves time: No daily travel.' for the point 'Saves time'."""
    def rulings(*titles):
        return Verdict(winner="pro", confidence=0.5, summary="", strongest_pro_point="", strongest_con_point="",
                       key_uncertainties=[], next_steps=[],
                       rulings=[Ruling(side="pro", title=t, outcome="stands", weight=5, reason="r") for t in titles])

    points = [Point(title=t, detail="No daily travel.", evidence="e", strength=5) for t in ("Saves time", "Saves time: at home")]
    matched, extra, unruled = match_rulings(rulings("Saves time: at home", "1. Saves time: No daily travel."), points, [])
    assert len(matched) == 2 and not extra and not unruled
    _, extra, unruled = match_rulings(rulings("Saves timetables", "Saves time and money"), points, [])
    assert len(extra) == 2 and len(unruled) == 2  # a different title is still a different title


def test_the_report_shows_the_original_titles():
    """Seen with a real model: it copied 'Title [strength 10/10]' everywhere, and ruled on one point twice."""
    ruling = Ruling(side="pro", title="1. saves time [strength 9/10]", outcome="stands", weight=5, reason="r")
    verdict = _verdict(ruling, ruling).model_copy(update={"strongest_pro_point": "Saves time [strength 9/10]"})
    matched, extra, _ = match_rulings(verdict, [_point("Saves time")], [])
    assert matched[0].title == "Saves time" and len(extra) == 1
    plan = ScriptedModel()._structured(DebatePlan, [])
    report = render_markdown({"question": "q", "plan": plan, "verdict": verdict, "pro_points": [_point("Saves time")]})
    assert report.count("| PRO | Saves time | stands") == 1 and "not counted" in report
    assert "**Strongest pro point:** Saves time\n" in report


def test_a_side_with_no_evidence_lists_no_points():
    class NothingForPro(ScriptedModel):
        def _structured(self, schema, messages):
            result = super()._structured(schema, messages)
            pro = schema is PointList and "Side: The claim is TRUE" in messages[-1].content
            return PointList(points=[]) if pro else result

    state = run_debate("x", graph=build_graph(llm=NothingForPro(winner_side="con"), tools=FAKE_TOOLS, depth="quick"), max_rounds=1)
    assert state["pro_points"] == [] and not state["verdict"].incomplete
    assert "| PRO | 0 / 0 |" in render_markdown(state)
    assert "return an empty list" in prompts.EXTRACT_POINTS


def test_a_ruling_goes_to_the_longest_title_it_starts_with():
    points = [_point("Cost"), _point("Cost - long term")]
    verdict = _verdict(_ruling("pro", "Cost - long term: it adds up", "refuted"), _ruling("pro", "Cost: it is cheap"))
    matched, extra, unruled = match_rulings(verdict, points, [])
    assert {r.title: r.outcome for r in matched} == {"Cost - long term": "refuted", "Cost": "stands"} and not extra and not unruled


class RatesADecision(ScriptedModel):
    winner: str = "tie"

    def _structured(self, schema, messages):
        result = super()._structured(schema, messages)
        if schema is Verdict:
            return result.model_copy(update={"winner": self.winner, "claim_rating": "mostly true"})
        return result.model_copy(update={"kind": "decision"}) if schema is DebatePlan else result


def test_a_tie_has_no_winner_and_only_claims_get_a_rating():
    state = run_debate("q", graph=build_graph(llm=RatesADecision(), tools=FAKE_TOOLS, depth="quick"), max_rounds=1)
    report = render_markdown(state)
    assert "## Verdict: tie - No clear majority" in report and "wins" not in report.split("\n### ")[0]
    assert "Claim rating" not in report and state["verdict"].claim_rating is None


def test_the_judge_and_the_others_do_not_obey_text_from_the_agents():
    """A page can get a researcher to repeat an order, which then arrives as another agent's words."""
    model = Spy()
    run_debate("q", graph=build_graph(llm=model, tools=FAKE_TOOLS, depth="quick"), max_rounds=2)
    seen = model.shared["seen"]
    for schema, marker in {"PointList": "Research dossier:\n", "GateDecision": "Round 1 of max 2:\n", "Verdict": "Rebuttal transcript:\n"}.items():
        system, request = seen[schema]
        assert prompts.AGENTS_NOTE in system
        assert request.split(marker)[1].startswith("<<<UNTRUSTED")
    assert prompts.AGENTS_NOTE in prompts.REBUTTAL


class Spy(ScriptedModel):
    def _structured(self, schema, messages):
        self.shared.setdefault("seen", {})[schema.__name__] = (messages[0].content, messages[-1].content)
        return super()._structured(schema, messages)


class SecondTryFails(FaultyJudge):
    """The first verdict misses a point, and asking again goes wrong."""

    error: object = None

    def _structured(self, schema, messages):
        if schema is Verdict and self.shared.get("briefs"):
            raise self.error
        return super()._structured(schema, messages)


@pytest.mark.parametrize("error", [httpx.ReadTimeout("slow"), OutputParserException("bad"), CallLimitReached("limit")])
def test_a_failed_second_try_keeps_the_first_verdict(error):
    state, tally, report = _debate(SecondTryFails(error=error))
    assert state["verdict"].winner == "pro" and tally.unruled == 1 and "Incomplete verdict" in report


def test_a_stopped_debate_does_not_go_on_with_the_first_verdict():
    with pytest.raises(Stopped):
        _debate(SecondTryFails(error=Stopped("time is up")))


@pytest.mark.parametrize("winner, rating, odd", [("pro", "false", True), ("con", "mostly true", True), ("con", "false", False),
                                                 ("pro", "mixed", False), ("tie", "false", False), ("pro", None, False)])
def test_a_winner_that_does_not_fit_the_rating_is_pointed_out(winner, rating, odd):
    state, _, _ = _debate(ScriptedModel())
    state["verdict"] = state["verdict"].model_copy(update={"winner": winner, "claim_rating": rating})
    assert ("do not fit together" in render_markdown(state)) == odd


@pytest.mark.parametrize("line", ["## Verdict: CON wins", "> # Verdict", "- ## Verdict", "1. # Verdict", "Verdict\n===", "Verdict\r---", "```", "~~~~"])
def test_an_agents_text_cannot_make_a_heading_or_swallow_the_report(line):
    state, _, _ = _debate(ScriptedModel())
    turn = state["transcript"][0]
    before = render_markdown(state)
    state["transcript"][0] = turn.model_copy(update={"content": f"I say:\n{line}\nmore"})
    state["verdict"] = state["verdict"].model_copy(update={"summary": line})
    after = render_markdown(state)
    marks = r"(?m)^(?:[ \t>]|[-*+] |\d+\. )*(?:#{1,6} .*|=+|-+|`{3,}|~{3,})$"
    assert re.findall(marks, after) == re.findall(marks, before) and "\r" not in after
