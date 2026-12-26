# Quotes From Pasted Text - Implementation Plan

Status: **built on 27 December 2026**, on the branch `long-topics`. Results: [FIRST_REAL_RUNS.md](../FIRST_REAL_RUNS.md). One change from the plan: a quote ends at a new bullet or an empty line, not at every line break, because text copied from a PDF breaks in the middle of sentences.

**Goal:** When someone pastes their own text and asks for an opinion on it, each point shows the exact sentence of that text it relies on, without presenting it as proof.

**Architecture:** The link check already asks a model for a passage and lets code find it on the page. The pasted text becomes one more page in that same request. Its quotes are kept apart from web sources everywhere: in the data, for the judge and on the page.

**Tech Stack:** what the project has already. No new packages.

## Why

A real trial of a pasted project description (1,300 characters) ended with 10 points and no source at all. Nearly every point used facts from the text, but no web page describes that project, so all of them were marked as unverified.

A small try-out on those 10 saved points, with two AI calls and the existing `find_passage`:

| | PRO | CON |
|---|---|---|
| Quote found word for word in the text | 5 of 5 | 5 of 5 |
| The quote states what the point relies on ("direct") | 5 | 2 |
| Same subject only ("related") | 0 | 3 |

One text and one model: this shows that the idea can work, not how often it does. The three "related" ones are right to be left out: they are about hiring in general, not about the text.

## Rules for this change

1. **A text never proves itself.** For a claim, such as a pasted rumour, nothing is quoted and nothing changes. Otherwise a rumour would "support" itself.
2. A quote says only what the text says. It never counts as a supporting page, and the warning about missing pages stays.
3. Only for texts over 300 characters (`LONG_INPUT`). Short topics send exactly the same requests as today.
4. No new AI call: at most 34 for a quick trial, as today.
5. Code finds the quote with `find_passage`, unchanged. What is not there word for word is dropped.
6. Tests need no network and no key.

## Task 1: Keep the line breaks of a long text

**Files:** `web/app.py`, `web/static/style.css`, `debate/report.py`; tests in `tests/test_api.py`, `tests/test_long_topics.py`.

The site joins all lines into one, so a heading or bullet runs into the next sentence, and so does its quote.

- Over 300 characters: spaces inside a line are still tidied, line breaks stay, and several empty lines become one. Up to 300: as today.
- `find_passage` ends a sentence only at an empty line, so the text is handed to it with every line break doubled. The function itself does not change.
- "Show the full text" and the downloaded report show the lines.

Tests: `test_a_long_topic_keeps_its_lines`, `test_a_short_topic_is_still_one_line`, `test_a_quote_stops_at_its_own_line`.

## Task 2: Find the quotes

**Files:** `debate/schemas.py`, `debate/graph.py` (`check_links`, `_check_request`), `debate/support.py`, `debate/prompts.py`; test `tests/test_own_text.py`.

**Interface:** `Point.own_text: str = ""`, hidden from the model like `support`. `own_quotes(points, checks, page_number, text) -> list[Point]` in `support.py`.

- For a decision or an open question with a long text, the text is the last numbered page of the request, headed "THE USER'S OWN TEXT", for every point. The check then also runs when no web page was opened.
- Only a "direct" answer whose passage is found fills `own_text`. At most one quote for each point.
- The prompt says: a point about something the text does not mention, or about the world in general, gets "none".
- If the check fails, the points stay as they are, as today.

Tests: `test_a_point_shows_the_sentence_it_relies_on`, `test_an_invented_quote_is_dropped`, `test_a_related_quote_is_not_shown`, `test_a_pasted_rumour_never_supports_itself`, `test_a_short_topic_sends_the_same_check`, `test_the_text_is_checked_even_if_no_page_was_opened`, `test_a_quote_is_never_a_verified_source`, `test_quotes_need_no_extra_call`.

## Task 3: Tell the judge what a quote is worth

**Files:** `debate/prompts.py` (`JUDGE`), `debate/graph.py` (`_format_points`).

- The point lists show the quote as "THE USER'S TEXT SAYS (not independently checked)", marked as untrusted.
- New rule for the judge: a quote is enough for what the user did or has. It is not enough for general statements, such as what employers want; those still need a verified source.

Tests: `test_the_judge_sees_the_quote_as_unchecked`, `test_the_judge_rule_appears_only_with_quotes`.

## Task 4: Show it

**Files:** `web/jobs.py`, `web/static/render.js`, `web/static/app.js` (Guide), `debate/report.py`, `scripts/demo_site.py`.

    PRO  Rigorous Data Hygiene                                9 of 10
    [Stands]  [From the pasted text]
    | "Found and removed train/test leakage by excluding 194 test posts ..."
    | From the pasted text, not independently checked

- "Pasted text" and not "your text", because others can open the link.
- The label looks different from "Supports this". Older saved trials look the same as before.
- If no web page supports any point, the warning becomes: "No point is backed by a web page. Quotes from the pasted text show only what that text says."

Tests: the saved result and the report hold the quote; the page never calls it a source. Checked by hand in the demo site, also at phone width.

## Task 5: Check it for real, then the documents

- All tests, then two real trials with Gemini: the same project text again, and a pasted rumour that must show **no** quote from itself.
- **Good enough if:** every shown quote is in the text and is what its point relies on (each one read by hand), the rumour shows none, and neither trial needs more than 34 calls. The results are written down either way.
- Update the project guide (explanation, test counts, and new use cases in "Future scope"), the README, the website's Guide page and the project notes.
- Commit locally. The owner approves the push.

## Good to know

- **The code meets the source fixes that are still being tested** (branch `more-sources`): both change `check_links`. This is built on `long-topics` and joined with them after their test on 28 December. The ten test claims are short, so this change does not touch that test.
- **The model may still choose a weak quote.** Code proves only that the sentence is in the text.
- **Nobody checks whether the text is true.** If someone writes that they reached 89%, the quote shows that they wrote it.
- **More points may "stand"** in reviews of someone's own work, because the judge no longer treats their facts as invented. That is intended, and general statements stay strict.
