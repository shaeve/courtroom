# More Points With a Supporting Page - Implementation Plan

Status: **done. Task 3, the measurement, met three of four targets but found too many weak links, so task 2 was taken out again on 28 December. Task 1 stays** (see the accuracy test).

**Goal:** More points end up with a page that really supports them, without accepting weaker proof and without more AI calls.

**Architecture:** Two steps in code between "the points are written" and "the links are checked". First, the program itself opens pages that a point cites but nobody opened. Then the existing link check looks at every page its side opened, not only the ones a point happened to cite. The proof stays the same: a passage must be on the page, word for word.

**Tech Stack:** what the project has already. No new packages.

## What goes wrong today

Every point in the saved trials, sorted by what happened to its source:

| | Ten test claims (85 points) | First live trial (10 points) |
|---|---|---|
| Supported by a passage on the page | 43 (51%) | 2 |
| Page seen only in search results, never opened | 7 | **7** |
| Page opened, but only about something similar | 12 | 0 |
| No link left | 23 | 1 |

- **Seen but never opened** was the whole problem of PRO in the live trial: all 5 of its points cite such pages. The model wrote from the search summaries. It used 8 tools in the whole trial, of the 18 it was allowed.
- **No link left** has two causes that the saved files do not tell apart: the model gave no link, or the check refused it. The check only looks at the pages a point cites. If a point cites the wrong one of three opened pages, the right one is never tried.

## Rules for this change

- At most 34 AI calls for a quick trial, as today. No new AI call anywhere.
- The program opens only addresses that a search really returned, through `read_page`, which keeps the protection against private addresses.
- A page that fails to open never ends a trial.
- The passage rule in `debate/support.py` (`find_passage`) is not touched.
- Tests need no network and no key.

## Task 1: Open the pages that points cite

**Files:** create `debate/sources.py`; change `debate/graph.py` (`make_research_node`), `scripts/make_test_report.py`; test `tests/test_more_sources.py`.

**Interface:** `open_cited(points: list[Point], read: Callable[[str], str]) -> dict[str, str]` returns address -> text (at most `MAX_PAGE_CHARS`) of the pages that could be read. Constants `MAX_EXTRA_PAGES = 4` for each side and `EXTRA_SECONDS = 20` for all of them together.

- Only points without an opened page count, strongest first. Each gets its first search-only address, then second addresses are taken while there is room. The same address is opened once.
- The pages are read at the same time. What is not there after 20 seconds is left out, and the trial goes on without waiting for it.
- `research` then moves a page that was opened from `search_only_urls` to `source_urls`, before `check_links`.
- `build_graph` gets `page_reader`, like `fact_checker`: the real `read_page` only with the real tools, otherwise none, so tests stay offline.

Tests, written first:
- [ ] `test_a_cited_page_that_nobody_opened_is_opened_and_checked`: a point that cites a search result ends with that address in `source_urls` and its passage in `support`.
- [ ] `test_at_most_four_pages_are_opened_for_a_side_strongest_points_first`
- [ ] `test_a_point_that_has_an_opened_page_needs_no_other`
- [ ] `test_an_invented_address_is_never_opened`: the reader is not called for it.
- [ ] `test_a_page_that_fails_or_takes_too_long_changes_nothing`: the point keeps its search-only label, and the trial ends normally.
- [ ] `test_an_opened_page_that_says_something_else_gives_no_support`: the check answers "none", and the point stays unverified.
- [ ] `test_opening_pages_uses_no_ai_call`
- [ ] Run all tests, commit.

## Task 2: Check every opened page, not only the cited one

**Files:** change `debate/graph.py` (`check_links`, `_check_request`), `debate/support.py` (`apply_checks`), `debate/prompts.py` (`CHECK_LINKS`), `debate/schemas.py` (descriptions in `LinkCheck` and `LinkChecks`); test `tests/test_support.py`, `tests/test_more_sources.py`.

- The check gets all points and all pages its side opened, at most `MAX_CHECKED_PAGES = 8`, cited pages first. Points without any link are included, and it still runs if no point has a link.
- The checker answers for each cited page, and also names any other page that directly supports a point.
- `apply_checks` adds an uncited page only if the answer is **direct** and the passage is found on the page. "Related" never adds a page, so weak links do not pile up.
- This reverses a rule on purpose. `test_a_page_the_point_did_not_cite_is_not_added` becomes the first two tests below.

Tests, written first:
- [ ] `test_an_uncited_page_is_added_only_with_a_real_direct_passage`
- [ ] `test_an_uncited_related_page_is_not_added`
- [ ] `test_a_point_without_any_link_can_still_find_its_page`
- [ ] `test_at_most_eight_pages_are_checked_cited_ones_first`
- [ ] `test_the_worst_case_number_of_calls_is_unchanged`: still 28 and 34.
- [ ] Run all tests, commit.

## Task 3: Measure it

The same ten claims and the topic of the live trial, once each on Gemini, saved in a new folder. The old results stay.

- [ ] `scripts/score_claims.py` gets `--into NAME` for the folder, and saves for every supported point how it got its page: cited and opened by the model (as today), opened by the program (task 1), or found among the other pages (task 2). So each run shows by itself what the change added.
- [ ] Real use: about 180 Gemini calls and about 70 Tavily searches, spread over two days, because we stay under 60 searches a day. Free, with billing off.
- [ ] Read every newly added link next to its passage. An AI assistant does this first; the owner looks at them too.

**What counts as success, fixed before the runs:**

| Question | Kept if |
|---|---|
| Points with a supporting page on the ten claims (51% today) | At least 65% |
| New links that do not really support their point | At most 1 in 10 |
| Claims rated wrong (0 today) | Still 0 |
| Time for one trial (69.5 s on average today) | At most 90 s on average |

If task 2 adds more than 1 wrong link in 10, it is taken out again and task 1 stays. The result is written down either way, also if it is worse. Ten claims with one run each remain a small sample.

## Task 4: Documents and release

- [ ] Update the project guide, study guide, accuracy test, README and the site's Guide page wherever they explain how sources are checked.
- [ ] Commit locally. The owner approves the push, and the live site is checked with one trial.

## What this does not do

- **It does not find support for everything.** If a side has no good evidence, its points should stay unverified.
- **It does not change how the judge weighs points.** In the live trial, points without a source still "stood" with a weight of 7. That is a separate decision.
- **It does not make the AI research longer.** Reminding it to use its whole budget would cost AI calls. That is the next idea if 65% is not reached.

## Risks

- More pages in the check mean a longer request: up to 64,000 characters for each side, instead of only the cited pages. A free model could be slower or refuse it. If the check fails, the links stay and say "not checked", as today.
- Pages that refuse our reader are read through Tavily, which can use a few more of the 1,000 free monthly credits.
