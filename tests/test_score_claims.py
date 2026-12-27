"""The accuracy test: its scoring rule, and that results cannot be mixed, lost or polished."""

import json
from collections import Counter

import pytest

from debate.schemas import DebatePlan, Point, Support, Verdict
from scripts import score_claims
from scripts.score_claims import details, load_claims, run_all, score, summary

MODEL = "google_genai:some-model"
CLAIMS = [{"id": 1, "claim": "One", "published": "false", "source": "https://a.example/x", "source_name": "A"},
          {"id": 2, "claim": "Two", "published": "true", "source": "https://b.example/y", "source_name": "B"}]


@pytest.mark.parametrize("published, right, unsure, wrong", [
    ("false", ["false", "mostly false"], ["mixed", "unverifiable", None], ["mostly true", "true"]),
    ("true", ["true", "mostly true"], ["mixed", "unverifiable", None], ["mostly false", "false"]),
    ("mixed", ["mixed"], ["mostly true", "mostly false", "unverifiable", None], ["true", "false"])])
def test_every_rating_is_scored_by_the_fixed_rule(published, right, unsure, wrong):
    assert len(right + unsure + wrong) == 7
    for word, ratings in (("right", right), ("unsure", unsure), ("wrong", wrong)):
        assert {score(published, rating) for rating in ratings} == {word}


def test_the_claims_file_is_balanced_and_sourced():
    claims = load_claims()
    assert Counter(c["published"] for c in claims) == {"false": 4, "true": 4, "mixed": 2}
    assert [c["id"] for c in claims] == list(range(1, 11)) and all(c["source"].startswith("https://") and c["source_name"] for c in claims)


@pytest.fixture
def go(tmp_path):
    """Runs both claims with a pretend debate; `replies` are its results or exceptions, in order."""
    asked = []

    def start(*replies, claims=CLAIMS, used=lambda: 0):
        queue = list(replies)

        def debate(claim):
            asked.append(claim)
            reply = queue.pop(0) if queue else {}
            if isinstance(reply, Exception):
                raise reply
            return {"model": MODEL, "rating": "false", "own_page_used": True, "calls": 3, "confidence": 0.9} | reply

        run_all(claims, tmp_path, MODEL, debate=debate, alone=lambda claim: "true", credits=used)
        return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(tmp_path.glob("claim-*.json"))]

    start.asked, start.folder = asked, tmp_path
    return start


def test_finished_claims_are_kept_and_not_asked_again(go):
    with pytest.raises(RuntimeError):
        go({}, RuntimeError("quota"), RuntimeError("quota"))
    assert go.asked == ["One", "Two", "Two"]  # a technical failure is tried once more
    results = go({"rating": "true"})
    assert go.asked == ["One", "Two", "Two", "Two"]
    assert [(r["rating"], r["without_research"]) for r in results] == [("false", "true"), ("true", "true")]
    assert len(results[1]["failures"]) == 2 and results[0]["failures"] == []


def test_a_failure_is_recorded_without_its_details(go):
    results = go(RuntimeError("secret-key-value"), {})
    assert results[0]["failures"] == ["RuntimeError"] and "secret" not in str(results)


def test_results_of_changed_claims_are_never_mixed(go):
    go()
    with pytest.raises(ValueError, match="changed"):
        go(claims=[CLAIMS[0] | {"published": "true"}, CLAIMS[1]])


def test_a_debate_on_another_model_is_refused(go):
    with pytest.raises(ValueError, match="other/model"):
        go({"model": "other/model"})
    assert not list(go.folder.glob("claim-*.json"))


def test_the_run_stops_when_its_search_credits_are_spent(go):
    counts = iter([40, 40, 40 + score_claims.MAX_CREDITS])
    with pytest.raises(RuntimeError, match="credits"):
        go(used=lambda: next(counts))
    assert go.asked == ["One"]


def _state(kind="claim", rating="false", url="https://a.example/x/"):
    point = Point(title="T", detail="d", evidence="e", source_urls=[url], strength=5, support=[Support(url=url, fit="direct", passage="words")])
    return {
        "question": "One", "mode": "both", "pro_points": [], "con_points": [point], "fact_checks": [], "transcript": [], "gate_log": [],
        "plan": DebatePlan(kind=kind, proposition="p", pro_label="a", con_label="b", criteria=["c"], pro_queries=[], con_queries=[]),
        "verdict": Verdict(winner="con", confidence=0.9, summary="s", claim_rating=rating, rulings=[], strongest_pro_point="",
                           strongest_con_point="", key_uncertainties=[], next_steps=[])}


def test_the_details_say_whether_the_answers_own_page_was_used():
    assert details(_state(), CLAIMS[0])["own_page_used"] and not details(_state(url="https://other.example"), CLAIMS[0])["own_page_used"]
    listed = _state(url="https://other.example") | {"fact_checks": [{"url": "http://www.a.example/x", "title": "t", "text": "read"}]}
    assert details(listed, CLAIMS[0])["own_page_used"]
    listed["fact_checks"][0]["text"] = ""  # found, but not read
    assert not details(listed, CLAIMS[0])["own_page_used"]


def test_a_claim_taken_for_a_question_has_no_rating():
    assert details(_state(kind="open", rating=None), CLAIMS[0])["rating"] is None


def test_the_summary_counts_instead_of_giving_percentages(go):
    go({"rating": "false"}, {"rating": "mixed", "own_page_used": False})
    text = summary(CLAIMS, go.folder)
    assert "1 of 2 right, 1 unsure, 0 wrong" in text and "Without research: 1 of 2 right, 0 unsure, 1 wrong" in text
    assert "own page was used for 1 of 2" in text and "[A](https://a.example/x)" in text


def test_a_result_says_how_many_points_have_a_page_and_where_it_came_from():
    state = _state()
    state["pro_points"] = state["con_points"]
    bare = Point(title="B", detail="d", evidence="e", strength=5)
    state["con_points"] = [bare, bare.model_copy(update={"support": [Support(url="https://c.example", fit="direct", passage="w", origin="opened")]})]
    found = details(state, CLAIMS[0])
    assert found["points"] == {"total": 3, "supported": 2} and [link["origin"] for link in found["links"]] == ["cited", "opened"]


def test_supported_points_are_added_up_also_for_older_results(go):
    old = "| 1 | **T** | d | e | 5/10 | [1](https://a.example): \u201cwords\u201d |\n| 2 | **U** | d | e | 5/10 | unverified |"
    go({"points": {"total": 10, "supported": 7}}, {"report": f"## Pros - x\n\n{old}\n\n## Judge's rulings\n\n| 1 | no point |"})
    assert "Points with a supporting page: 8 of 12 (67%)." in summary(CLAIMS, go.folder)


def test_only_so_many_claims_are_run_at_once(tmp_path):
    asked = []
    for _ in range(2):
        run_all(CLAIMS, tmp_path, MODEL, debate=lambda claim: asked.append(claim) or {"model": MODEL, "rating": "false"}, alone=lambda claim: "true",
                credits=lambda: 0, most=1)
    assert asked == ["One", "Two"]


@pytest.mark.parametrize("name", ["../x", "a/b", "", "C:x"])
def test_the_folder_name_stays_inside_the_results(name):
    with pytest.raises(SystemExit):
        score_claims.main([MODEL, "--summary", "--into", name])
