# Source Support Check - Implementation Plan

> A work plan, kept as it was written at the time. The project was still called DebateGraph, and some things were built differently or changed later. [PROJECT_GUIDE.md](../PROJECT_GUIDE.md) describes the project as it is now.

Status: **waiting for the owner's approval.** Nothing here is built.

**Goal:** A link next to a point means that the page supports the point, not only that somebody opened it.

**Architecture:** After a side's points are extracted, one extra model call gets the points and the text of the pages they cite. For each link it copies one passage from the page and says how well it fits. Code then looks for that passage in the page: a passage that is not there word for word counts as nothing.

**Tech Stack:** what the project has already. No new packages.

**Spec:** this file. The problem is recorded in `docs/FIRST_REAL_RUNS.md`, debates 5 and 6.

## What was tried first (26 Dec 2026, 7 calls to `gemini-3.5-flash-lite`)

The check ran on the saved points of debates 5 and 6, with the pages read again.

| Version | UNESCO's mandate, not on the page | Eggs and banana page, cited for milk | Good links kept |
|---|---|---|---|
| Copy a passage, or nothing | Caught | **Missed** | All |
| Also say what the passage is about, and whether it fits | Caught, 2 of 2 | Caught as "related", 2 of 2 | All but one: a Snopes page cited for "several fact-checkers agree" lost its link |

The Taiwanese page stayed: it does say that food combinations going around online do not cause poisoning, so that link is looser than it should be, not wrong. This was tried on two debates and one model. It says nothing yet about the default model.

## Approaches

| Approach | For | Against |
|---|---|---|
| **A separate check, with passages looked up by code (chosen)** | Caught the wrong links above; code can prove the passage is real | One more call for each side |
| The extracting step gives the passages itself | No extra call | The model that chose the link would judge its own choice, and the longer task is easier to get wrong |
| Compare words in code, without AI | Free and predictable | Cannot see that a page about eggs does not fit a point about milk, and fails across languages |

## What a visitor sees

| Now | After |
|---|---|
| Page read: snopes.com | **Supports this: snopes.com**, with the passage below it |
| Page read: africacheck.org | **Related page: africacheck.org**, dashed |
| Page read: a page without a fitting passage | No link. If none is left: "No supporting source" |
| - | If the check itself fails: "Page read, not checked" |

The judge gets the same labels and passages, and is told to treat only supported points as verified.

## Global Constraints

- No network or keys in tests. Commit locally only. Tests first, and watched failing.
- The two levels already there stay honest: a page nobody opened can never be called supported.
- Page text is untrusted: it is wrapped as such, and a passage is shown as plain text only.
- A passage is at most 40 words. Whole pages are never saved in a debate or sent to the browser.
- Debates saved before this change must still open.
- A failed check never ends a debate.
- `Support` is stored in the debate's state, so it joins `CHECKPOINT_TYPES` in `debate/graph.py` and `langgraph.json`. The check is asked through `ask_structured`, and `tests/fakes.py` learns to answer it.

## Cost

One more call for each side, and one retry if its format is wrong. A full debate reserves **34** calls instead of 30, and a one-sided one **21** instead of 19. It really uses about 2 more. Two full debates a day on OpenRouter still fit if the first uses at most 16; after that Gemini takes over.

## Review Focus

1. A passage changed by one word, or taken from another page, must not count. (Task 1)
2. The same passage with other quotes, dashes, spaces or line breaks must count. (Task 1)
3. A page whose text tells the checker to approve everything: the passage must still be on the page, and it is shown to the reader. (Task 1)
4. The checker skips a link, invents a point number, or fails completely. (Task 2)
5. Old saved debates, in which links have no passage. (Task 3)

## Task 1: Judge the passages in code

**Files:** Create `debate/support.py`, `tests/test_support.py`. Modify `debate/schemas.py`, `debate/tools.py`, `debate/agents.py`.

**Produces:**
- `Support(url: str, fit: Literal["direct", "related", "unchecked"], passage: str)` in `schemas.py`; `Point.support: SkipJsonSchema[list[Support]]`, never filled by the model.
- `LinkCheck(point: int, page: int, passage: str, about: str, fit: Literal["direct", "related", "none"])` and `LinkChecks(checks: list[LinkCheck])`.
- `on_page(passage: str, page: str) -> bool` and `apply_checks(points, urls, pages, checks) -> list[Point]`.
- `fetch_page`'s record gains `"text"`, the clipped text the model saw; `AgentRun.texts: dict[str, str]`.

- [ ] Failing tests: an exact passage counts; other quotes, dashes, case and line breaks count; one changed word, a passage from another page, an empty one and one under 5 words do not.
- [ ] Failing tests: "direct" keeps the link in `source_urls` with its passage; "related" moves it out of `source_urls`; "none", or a passage that is not on the page, removes it; a link the checker skipped is "unchecked"; unknown numbers are ignored.
- [ ] Build it, run the tests, commit.

## Task 2: Put the check into the debate

**Files:** Modify `debate/graph.py`, `debate/prompts.py`, `debate/runner.py`; tests in `tests/test_source_links.py`, `tests/test_graph.py`, `tests/test_runner.py`.

**Consumes:** `apply_checks`. **Produces:** the prompt `CHECK_LINKS`; `worst_case_calls` of 28 and 15 for quick depth, so 34 and 21 with the spare calls.

- [ ] Failing tests: the checker sees only the pages that are cited, wrapped as untrusted; no call is made if no point has a link; a check that fails twice leaves "unchecked" and the debate finishes.
- [ ] Failing tests: the judge sees the passage beside each supported link and "related" pages apart; the worst case matches the calls really made.
- [ ] Build it, update the numbers 30 and 19 in the site, README and guides, rewrite the two "Known gaps" about verified links, run all tests, commit.

## Task 3: Show it

**Files:** Modify `web/jobs.py`, `web/static/render.js`, `web/static/style.css`, `debate/report.py`, `scripts/demo_site.py`, `scripts/check_site.py`; tests in `tests/test_jobs.py`, `tests/test_report.py`.

- [ ] Failing tests: a saved point has its links, fits and passages; the report shows the same; a hostile passage stays plain text; an old saved debate without them still opens.
- [ ] Build it, look at it in the browser in light and dark, on a phone and a computer, and commit.

## Task 4: Try it for real

- [ ] Repeat the UNESCO and banana debates on Gemini. Read every linked page and count: supported links that are right, and good links that were lost.
- [ ] Run the default model's debate after its calls reset, and count the same.
- [ ] Record both in `docs/FIRST_REAL_RUNS.md`, whatever they show. If the default model cannot do the check reliably, stop and tell the owner before anything else.
- [ ] One fresh reviewer reads the whole change; fix what matters.

## What this does not do

- It does not rate whether a **website** is trustworthy. A company blog can support a point word for word.
- It does not measure accuracy. That is the test of 10 claims, which comes next.
- Links in the rebuttals stay unchecked, as now.
