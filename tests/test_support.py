"""Does a linked page support its point? The model names a passage; code finds it on the page or throws the link away."""

import pytest
from langchain_core.utils.function_calling import convert_to_openai_tool

from debate import tools, web
from debate.schemas import LinkCheck, LinkChecks, Point, PointList, Support
from debate.support import apply_checks, find_passage
from debate.tools import MAX_PAGE_CHARS, fetch_page

A, B = "https://a.example/one", "https://b.example/two"
PAGE = ("Menu\nHome\nHealth experts have rubbished claims\nwarning against \u201ceating\u201d banana with milk. A study of 1,200 people "
        "found no harm at all. It is not true that the mixture is a cause of poisoning. Hot water is ineffective against the common flu virus.")


@pytest.mark.parametrize("passage, shown", [
    ("A study of 1,200 people found no harm", "A study of 1,200 people found no harm at all."),
    ('claims warning  AGAINST "eating" banana with milk', "claims warning against \u201ceating\u201d banana with milk."),
    ("the mixture is a cause of poisoning", "It is not true that the mixture is a cause of poisoning.")])  # the whole sentence, so nothing is twisted
def test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence(passage, shown):
    assert find_passage(passage, PAGE).endswith(shown)


@pytest.mark.parametrize("passage", [
    "A study of 1,300 people found no harm", "the mixture is the cause of poisoning", "effective against the common flu virus",
    "", "...", "no harm", "A study of 1,200 people ... is a cause of poisoning", "x " * 500])
def test_a_changed_short_or_joined_passage_does_not_count(passage):
    assert find_passage(passage, PAGE) is None


def test_languages_without_spaces_work():
    page = "\u80cc\u666f\u3002\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2\uff0c\u9019\u662f\u7f3a\u4e4f\u79d1\u5b78\u6839\u64da\u7684\u4e0d\u5be6\u8aaa\u6cd5\u3002\u7d50\u8ad6"
    assert find_passage("\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2 , \u9019\u662f\u7f3a\u4e4f\u79d1\u5b78\u6839\u64da", page).startswith("\u7db2\u50b3")
    hindi = "\u092f\u0939 \u0926\u093e\u0935\u093e \u092a\u0942\u0930\u0940 \u0924\u0930\u0939 \u0938\u0947 \u0917\u0932\u0924 \u0939\u0948\u0964 \u0926\u0942\u0938\u0930\u093e \u0935\u093e\u0915\u094d\u092f\u0964"
    assert find_passage("\u0926\u093e\u0935\u093e \u092a\u0942\u0930\u0940 \u0924\u0930\u0939 \u0938\u0947 \u0917\u0932\u0924 \u0939\u0948", hindi) == hindi.split(" \u0926\u0942\u0938")[0]
    assert find_passage("\u0926\u093e\u0935\u0947 \u092a\u0942\u0930\u0940 \u0924\u0930\u0939 \u0938\u0947 \u0917\u0932\u0924 \u0939\u0948", hindi) is None  # one vowel sign changed


def test_a_page_without_sentences_is_not_copied_whole():
    shown = find_passage("one two three four five six", "wordy " * 900 + "one two three four five six " + "wordy " * 900)
    assert "one two three four five six" in shown and len(shown) < 700
    assert set(shown.strip("\u2026").split()) == {"wordy", "one", "two", "three", "four", "five", "six"}  # no word is cut in half


def _point(*urls):
    return Point(title="t", detail="d", evidence="e", source_urls=list(urls), search_only_urls=["https://c.example"], strength=5)


def _apply(point, *checks):
    checks = LinkChecks(checks=[LinkCheck(point=p, page=n, passage=passage, about="x", fit=fit) for p, n, passage, fit in checks])
    return apply_checks([point], [A, B], {A: PAGE, B: "Another page about something else entirely, with its own words."}, checks)[0]


GOOD = "A study of 1,200 people found no harm at all."


def test_a_supported_link_stays_with_its_passage():
    point = _apply(_point(A), (1, 1, GOOD, "direct"))
    assert point.source_urls == [A] and point.support == [Support(url=A, fit="direct", passage=GOOD)]
    assert point.search_only_urls == ["https://c.example"]


def test_a_related_page_is_kept_apart():
    point = _apply(_point(A), (1, 1, GOOD, "related"))
    assert point.source_urls == [] and [s.fit for s in point.support] == ["related"]


@pytest.mark.parametrize("check", [(1, 1, "", "none"), (1, 1, GOOD, "none"), (1, 1, "words that are not on this page", "direct"), (1, 2, GOOD, "direct")])
def test_a_link_without_a_real_passage_is_removed(check):
    point = _apply(_point(A if check[1] == 1 else B), check)
    assert point.source_urls == [] and point.support == []


def test_a_skipped_link_stays_unchecked_and_odd_numbers_are_ignored():
    point = _apply(_point(A, B), (1, 1, GOOD, "direct"), (7, 1, GOOD, "direct"), (1, 9, GOOD, "direct"), (0, 0, GOOD, "direct"), (-1, -1, GOOD, "direct"))
    assert point.source_urls == [A, B] and [s.url for s in point.support] == [A]


def test_an_uncited_page_is_added_only_with_a_real_direct_passage():
    point = _apply(_point(B), (1, 2, "", "none"), (1, 1, GOOD, "direct"))
    assert point.source_urls == [A] and point.support == [Support(url=A, fit="direct", passage=GOOD, origin="other")]
    assert _apply(_point(B), (1, 1, "words that are not on this page", "direct")).support == []


def test_an_uncited_related_page_is_not_added():
    point = _apply(_point(B), (1, 1, GOOD, "related"))
    assert point.source_urls == [B] and point.support == []  # B was not mentioned, so it stays "not checked"


def test_an_uncited_page_is_added_once():
    point = _apply(_point(), (1, 1, GOOD, "related"), (1, 1, GOOD, "direct"), (1, 1, GOOD, "direct"))
    assert point.source_urls == [A] and len(point.support) == 1


def test_the_model_cannot_claim_support_itself():
    assert "support" not in str(convert_to_openai_tool(PointList)["function"]["parameters"]["properties"]["points"])


def test_the_page_a_model_read_is_kept_for_the_check(monkeypatch):
    monkeypatch.setattr(web, "read_page", lambda url: "word " * 5000)
    monkeypatch.setattr(tools, "validate_public_url", lambda url: None)  # needs the internet
    record = fetch_page.invoke({"type": "tool_call", "id": "1", "name": "fetch_page", "args": {"url": A}}).artifact
    assert record["text"] == ("word " * 5000)[:MAX_PAGE_CHARS].rstrip() + " \u2026"  # only what the model saw


CLAIM = "bananas with milk cause fatal poisoning"


@pytest.mark.parametrize("page", [
    f"Intro. It is not true, according to Dr. Smith, that {CLAIM}. End.",
    f"Intro. There is no evidence from the U.S. health agencies that {CLAIM}. End.",
    f"Intro. So {CLAIM}, says Dr. Smith's fake quote, which is a hoax. End.",
    f"Intro. It is false (see approx. five studies) that {CLAIM}. End."])
def test_an_abbreviation_does_not_cut_a_denial_away(page):
    assert find_passage(CLAIM, page) == page.removeprefix("Intro. ").removesuffix(" End.")


def test_a_passage_that_had_to_be_cut_says_so():
    long = "and so on " * 60
    shown = find_passage(CLAIM, f"It is false, {long} that {CLAIM} {long} says a hoax.")
    assert shown.startswith("\u2026 ") and shown.endswith(" \u2026")
    assert "\u2026" not in find_passage(CLAIM, CLAIM)  # the page begins and ends here


@pytest.mark.parametrize("passage, page", [
    ("It was tested and found to be safe", "It was tested [1] and found [23] to be safe."),
    ("The study found no harm in people", "The [study](https://x.example/abc_(d)?e=1) found **no harm** in people."),
    ("Die Lebensmittel sind nicht giftig", "Die Lebens\u00admittel sind nicht\u200b giftig."),
    ("\u0647\u0630\u0627 \u0627\u0644\u0627\u062f\u0639\u0627\u0621 \u063a\u064a\u0631 \u0635\u062d\u064a\u062d", "\u0647\u0630\u0627 \u0627\u0644\u0627\u062f\u0651\u0650\u0639\u0627\u0621 \u063a\u064a\u0631 \u0635\u062d\u064a\u062d"),
    ("about 1200 people were asked today", "about 1,200 people were asked today"),
    ("\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2", "\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2\u3002"),
    ("It is not a hoax.", "It is not a hoax.")])
def test_marks_a_reader_does_not_see_do_not_matter(passage, page):
    assert find_passage(passage, page)


@pytest.mark.parametrize("passage, page", [
    ("It fell by 3-5 percent in total", "It fell by 3.5 percent in total"),
    ("prices changed by 5 percent last year", "prices changed by -5 percent last year"),
    ("prices changed by 35 percent last year", "prices changed by 3.5 percent last year"),
    ("bananas with milk are perfectly safe", "bananas " + "\u2605" * 4000 + " with milk are perfectly safe")])
def test_other_numbers_and_scattered_words_do_not_count(passage, page):
    assert find_passage(passage, page) is None


@pytest.mark.parametrize("first", [(1, 1, "words that are not on this page", "direct"), (1, 1, "", "none")])
def test_a_second_answer_with_a_real_passage_counts(first):
    assert _apply(_point(A), first, (1, 1, GOOD, "direct")).source_urls == [A]


def test_a_missing_passage_may_be_null():
    assert LinkCheck.model_validate({"point": 1, "page": 1, "passage": None, "about": None, "fit": "none"}).passage == ""


def test_a_sentence_cut_by_the_page_limit_is_shown_as_cut(monkeypatch):
    start = "Filler sentence here. " * 400
    end = "A post says vitamin C cures the common cold, which is false."
    page = start[:MAX_PAGE_CHARS - 50] + ". " + end + " More text follows here." * 20
    monkeypatch.setattr(web, "read_page", lambda url: page)
    monkeypatch.setattr(tools, "validate_public_url", lambda url: None)
    text = fetch_page.invoke({"type": "tool_call", "id": "1", "name": "fetch_page", "args": {"url": A}}).artifact["text"]
    assert "false" not in text and find_passage("A post says vitamin C cures the common", text).endswith(" \u2026")


@pytest.mark.parametrize("text, limit, clipped", [("one two", 7, "one two"), ("one two three", 9, "one two \u2026"), ("one two three", 7, "one two \u2026"),
                                                  ("One. Two three", 6, "One. \u2026")])
def test_a_cut_text_ends_with_a_whole_word_and_a_sign(text, limit, clipped):
    assert web.clip(text, limit) == clipped
