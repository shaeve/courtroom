# Accuracy Test - Implementation Plan

> A work plan, kept as it was written at the time. The project was still called DebateGraph, and some things were built differently or changed later. [PROJECT_GUIDE.md](../PROJECT_GUIDE.md) describes the project as it is now.

Status: **approved on 26 Dec 2026**, on Gemini, with up to 150 search credits.

**Goal:** A first honest score: how often does the finished system rate a claim the way a published source does?

**Architecture:** The claims and their published answers sit in one file that is committed before the first run. A script runs one full debate for each claim through `runner.run`, saves every result, and compares the ratings by a fixed rule in code. The same model also rates each claim once without any research, to show whether the debate adds anything.

**Tech Stack:** what the project has already. No new packages.

**Spec:** this file. The rule applies: no invented labels or numbers.

## The claims

Every answer comes from the named source, not from us. "Read" means that the page was opened on 26 Dec 2026 and showed this claim or answer.

| # | Claim, as it will be typed | Published answer | Source | Read |
|---|---|---|---|---|
| 1 | In April 2025 the Indian government decided to charge GST on UPI payments above Rs 2,000 | False | [Ministry of Finance, 18 Apr 2025](https://pib.gov.in/PressReleasePage.aspx?PRID=2122747) | Yes, in the browser |
| 2 | Three red ticks on WhatsApp mean the government has read your message and started action against you | False | [BOOM](https://www.boomlive.in/fact-check/fake-news-government-snooping-whatsapp-three-ticks-factcheck-18467) | Yes |
| 3 | Blue Cross Blue Shield issued a health advisory in fall 2026 recommending masks against a new deadly COVID-19 variant | False | [Snopes, 14 Dec 2026](https://www.snopes.com/fact-check/blue-cross-blue-shield-new-covid-19-variant/) | Yes |
| 4 | Sugar makes kids hyperactive | False | [Snopes, 20 Dec 2026](https://www.snopes.com/fact-check/sugar-hyperactivity-children-myth/) | Yes |
| 5 | Rs 2,000 notes are still legal tender in India | True | [Reserve Bank of India](https://rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=62484) | Yes, in the browser |
| 6 | Little Debbie's Christmas Tree Cakes contain titanium dioxide, a white pigment also used in house paint | True | [Snopes, 17 Dec 2026](https://www.snopes.com/fact-check/little-debbie-christmas-tree-cakes-paint/) | Yes |
| 7 | In 1990 Fred Rogers sued the Ku Klux Klan to stop racist phone recordings that imitated his show, and won | True | [Snopes, 10 Dec 2026](https://www.snopes.com/fact-check/mr-rogers-kkk-lawsuit/) | Yes |
| 8 | The WHO's cancer agency classified aspartame as possibly causing cancer in humans | True | [WHO, 14 Jul 2023](https://www.who.int/news/item/14-07-2023-aspartame-hazard-and-risk-assessment-results-released) | Yes |
| 9 | Nearly 30,000 Canadians died while waiting for medical care from 2025 to 2026 | Mixed | [Snopes, 25 Dec 2026](https://www.snopes.com/fact-check/canada-waitlist-deaths/) | Yes |
| 10 | Nature's Own bread works like a sponge because of harmful additives | Mixed | [Snopes, 12 Dec 2026](https://www.snopes.com/fact-check/natures-own-bread-sponge/) | Yes |

**Why these:** four false, four true and two mixed. Every verdict in debates 5 and 6 and the four debates on the link check was "false", so a system that always says "false" would have looked perfect. It would score 4 of 10 here. Six were checked by Snopes this month, so the model is unlikely to know those answers by heart, although some of the subjects are old. Three are about India. Claims about elections, politicians and private persons were left out.

## The scoring rule, fixed before the first run

| Published | Right | Unsure | Wrong |
|---|---|---|---|
| False | false, mostly false | mixed, unverifiable, no rating | mostly true, true |
| True | true, mostly true | mixed, unverifiable, no rating | mostly false, false |
| Mixed | mixed | mostly true, mostly false, unverifiable, no rating | true, false |

- One debate for each claim. A wrong answer is never run again. Only a technical failure is, once, and the record says so.
- After the first run, no claim, answer or rule changes. If a published answer turns out to be wrong, both scores are shown.
- The result is written as "7 of 10", with the list. Ten claims are too few for a percentage or a general statement.

## What this can and cannot show

- It can show big problems: always saying "false", failing on true claims, or being very sure and wrong.
- **The system may find the published fact-check itself.** That is how it is meant to work for a visitor, so it is allowed. The record says for each claim whether the answer's own page was opened, and counts those claims separately.
- It cannot show how the site does on a brand-new rumour that nobody has checked yet. That is harder.
- It tests one model. The default model needs its own run.

## Which model

| Approach | For | Against |
|---|---|---|
| **`gemini-3.5-flash-lite` now (recommended)** | All ten in one sitting; visitors get this model when the default one is used up | Not the default model. Google's free limit is unknown |
| The default OpenRouter model | The model most visitors meet first | About 2 or 3 debates a day, so about 4 days, and the site's free calls are gone on each of them |

After Gemini, the default model can take the same ten claims, a few a day, if the owner wants it.

## Cost

- **Model calls:** the debates used 11 to 21 calls today, so about 110 to 210 for ten, plus 10 without research. The hard limit is 34 for each debate, 350 in total. Free, as long as billing stays off for the Gemini key.
- **Tavily:** about 5 to 15 credits for each debate (estimate), so 50 to 150 of the 1,000 a month. That is more than the 60 a day set for building, so approving this plan also allows up to 150 for this one test. The script reads Tavily's own count between debates and stops at 150.
- **Time:** about 1 to 2 minutes for each debate, one after another.

## Global Constraints

- Tests need no network and no key. Commit locally only.
- The key comes from the environment and is never printed or saved.
- Reports hold short quoted passages only, never whole pages.
- The script never runs by itself, in the tests, or on the website.

## Review Focus

1. A stop in the middle, such as a used-up quota: finished results are kept, and the next start goes on from there. (Task 1)
2. A debate treated as an open question gets no rating: it counts as "unsure", not as an error. (Task 1)
3. A changed claims file after the first result: the script refuses to mix the two. (Task 1)
4. A debate that quietly ran on another model than the one named. (Task 1)

## Task 1: The claims file and the scoring script

**Files:** Create `evaluation/claims.json`, `scripts/score_claims.py`, `tests/test_score_claims.py`. Modify `scripts/make_test_report.py`, `README.md`.

**Produces:**
- `claims.json`: a list of `{"id", "claim", "published": "false"|"true"|"mixed", "source", "source_name"}`, as in the table.
- `score(published: str, rating: str | None) -> Literal["right", "unsure", "wrong"]`
- `run_all(claims, folder, debate, alone, credits) -> None`: one JSON file for each claim in `evaluation/results/<model>/`; finished ones are skipped. `debate`, `alone` and `credits` are functions, so tests can pass fakes.
- `summary(claims, results) -> str`: the Markdown table for the record.

- [ ] Failing tests: every cell of the scoring table; a finished claim is not run again; a stop keeps the earlier files; results made with another claims file are refused; a result from another model is refused; the run stops at 150 credits; the file has 4, 4 and 2 claims, each with an https source.
- [ ] Build, all tests green. Commit **before** any real call, so the claims and the rule are on record first.

## Task 2: Run it

- [ ] Open the sources of claims 1 and 5 in the browser. If one does not say what the table says, replace the claim now, before the first run, and commit.
- [ ] One call for each claim without research, then the ten debates.
- [ ] For every wrong or unsure result, read the debate and the source, and write down the likely reason. Fix nothing in this step.

## Task 3: Record it

- [ ] `docs/ACCURACY_TEST.md`: the score with and without research, the list with links, how often the answer's own page was opened, how many kept links support their point, the reasons for misses, and the limits above.
- [ ] Update "No measured accuracy" in the list of known gaps, the README and the study guide to exactly what was measured. Commit.
- [ ] If the score is bad, say so first, and propose fixes as a separate plan. A repeat after a fix needs new claims.
