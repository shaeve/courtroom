# First real runs

What happened when the project first ran with a real AI model and live web search. **This says nothing about accuracy:** a handful of runs cannot measure that.

## 25 Dec 2026: model check (15 calls)

| Free model on OpenRouter | Result |
|---|---|
| `nvidia/nemotron-3.5-super-vl:free` | Uses tools. Verdict works with `json_schema`; with `function_calling` it returned a broken list |
| `z-ai/glm-5.3:free` | Not tested: overloaded at the provider (429) on every try |
| `prime-intellect/intellect-4:free` | Not tested: overloaded at the provider (429) on every try |

OpenRouter did not count the 8 refused calls against the daily 50.

## 25 Dec 2026: debate 1

"Is it true that drinking hot water cures the flu?" with Nemotron, `--depth quick --rounds 1`, `DEBATE_STRUCTURED_METHOD=json_schema`.

| | |
|---|---|
| Finished | Yes, in 288 seconds, with 12 model calls and no errors |
| Points | 5 for each side |
| Verdict | CON, 82% confidence, claim "false"; a ruling on all 10 points |
| **Verified sources** | **0 of 10 points** |

**Good:** the live search worked. The PRO side admitted its case was weak instead of inventing evidence. The judge named the missing sources as its main uncertainty.

**Weak:**
- **No page was opened.** Both researchers used their tool budget on searches. The prompt never tells them how big the budget is. Every point is therefore marked "unverified". Fixed before debate 2.
- PRO's points name studies but carry no links.
- Checked by hand: of the 4 links given, 2 open and match their description (BMJ and PubMed Central); 2 sites (ScienceDirect and The Lancet) refuse automated readers.

## 25 Dec 2026: debate 2, a viral rumour

"Viral Instagram post: NASA has confirmed the whole Earth will go dark for six days. Is it true?" Same model and settings, after half the tool budget was reserved for reading pages.

| | |
|---|---|
| Finished | Yes, in 199 seconds, with 11 model calls and no errors |
| Points | PRO 1 (it only says that no evidence was found), CON 5 |
| Verdict | CON, 98% confidence, claim "false" |
| **Verified sources** | **2 of 6 points**, both resting on one page: NASA's own denial |

**Checked by hand:** the NASA quote is accurate. Of the 7 pages linked in the report, 4 open for our page reader; Reuters, USA Today and AFP refuse it.

**Weak:**
- One verified page is thin. The Snopes and PolitiFact pages could have been read but were not.
- "No supporting evidence found" was listed and counted as a PRO point. It is not one.
- The judge ruled on that point twice. The duplicate was caught and not counted.

## 25 Dec 2026: more free models

| Free model | Result |
|---|---|
| `particle-ai/particle-1:free` | Verdict works in both formats. Tools not tested: overloaded on all 4 tries |
| `google/gemma-4-31b-it:free` | Not tested: overloaded on every try |
| `z-ai/glm-5.3:free`, `prime-intellect/intellect-4:free` | Tried again: still overloaded |

**Default chosen: Nemotron 3.5 Super.** It is the only one that passed the tools check and a verdict format, and it finished both debates. This is a choice by what worked on one day, not a quality ranking. No backup has passed yet; Particle 1 is the closest.

## 25 Dec 2026: fact-check lookup on five other rumours (no AI calls)

| Rumour | Tavily: sites found / pages read | DuckDuckGo |
|---|---|---|
| WhatsApp will start charging a monthly fee | 4 / 2 | 0 |
| 5G towers spread COVID-19 | 5 / 2 | 0 |
| The Great Wall is visible from the Moon | 1 / 1 | 0 |
| Onions left in a room absorb flu germs | 3 / 2 | 0 |
| RBI has banned 10 rupee coins | 2 / 2 | 0 |

**So the Tavily key matters.** The two pages for the RBI rumour were about related claims (selling old coins, and 2,000 rupee notes), not this exact one. The lookup finds candidates; it does not settle a claim.

Run before Reuters and AP pages were limited to their fact-checks, so a count could now be lower.

## 26 Dec 2026: debate 3, the first through the website

"Is remote work better for new graduates?" with Nemotron, `quick`, one round, run with `python -m web`.

| | |
|---|---|
| Finished | Yes, in 255 seconds, with 12 model calls and no errors |
| Points | 5 for each side, a ruling on all 10 |
| Verdict | CON, only 35% confidence |
| **Points with any source link** | **0 of 10** |

**Good:** the website worked from start to result. The judge noticed that nothing had a source and lowered its confidence.

**Weak: the sources were lost.** The researcher's report was not kept, so what happened in this run cannot be proved. The most likely cause was tested on its own, with 9 more calls:

| Test | Points with the right link |
|---|---|
| One researcher again, unchanged | 4 of 4 (it wrote the addresses in its report) |
| The same report with the addresses removed, today's instruction | 0 of 4: the same failure |
| As above, plus a list of the pages really opened | 0 of 4: the instruction says to copy addresses from the report only |
| As above, with that instruction corrected | 4 of 4, no extra call |

So when the researcher names its sources but does not write the addresses, every link is lost. Each test was run once.

## 26 Dec 2026: fixing the lost links

| Run | Calls | Points linked to an opened page | Verdict |
|---|---|---|---|
| Debate 4: debate 3 again, with the list of opened pages and the corrected instruction | 12 | CON 5 of 5, **PRO 0 of 5** | CON, 60% confidence |
| The extracting step alone, three times on one report | 4 | 4 of 4, 3 of 4, and 0 of 4; asked once more, the last one gave 4 of 4 | - |
| Both researchers again, with "ask once more" added; stopped before the rebuttals | 11 | **7 of 7** (CON needed the second request) | - |

**Debate 4's verdict was not fair:** PRO had opened 3 pages, but its links were lost, and the judge marks unsourced points down. Do not use debates 3 or 4 as examples.

**Checked without AI:** 8 pages linked in debate 4 and the last run open for our reader. Every fact looked up on them was there, including 9 figures (such as 55%, 31%, 87% and 60,000). That is a spot check of names and numbers, not of whether each page proves its point.

**Still weak:** several of these sources are company blogs or press releases, not studies. Nothing scores the quality of a source yet. The complete debate has not been repeated since "ask once more" was added.

## 26 Dec 2026: Gemini, on the owner's free key

| Model | Short check |
|---|---|
| `gemini-3.5-flash-lite` | Passed everything, 4 calls in 18 seconds |
| `gemini-3.6-flash` | Passed everything, but slow: 4 calls in 92 seconds |
| `gemini-helium`, `gemini-4-hydrogen` | No answer within 45 seconds to a one-line request; the check did not finish |
| `gemini-3.8-flash` | Overloaded at Google (503); the check did not finish |

**Debate 5, a known hoax:** "UNESCO has declared India's national anthem the best in the world", through the website with `gemini-3.5-flash-lite` as a visitor's own key.

| | |
|---|---|
| Finished | Yes, in 24 seconds, with 10 model calls |
| Verdict | CON, claim "false", 100% confidence. **Correct** |
| Points | PRO 0 (it found nothing to support the claim, and conceded), CON 4 |
| Linked to an opened page | 4 of 4 (Snopes and Factly) |

**Checked by reading both pages:** they rate the claim false, and Snopes has the denial by UNESCO's Sue Williams and the 2008 origin.

**Weak:** some details in the points are on neither linked page: that UNESCO's mandate excludes such rankings, that politicians shared the claim, and that Vishvas News also checked it. So "page read" shows that a page was opened, not that it supports every detail. And 100% confidence is more than any debate should claim.

This is an easy case, because fact-checkers had already settled it. One correct verdict does not measure accuracy, and it says nothing about the default model.

## 26 Dec 2026: debate 6, the automatic switch to Gemini

"Eating bananas and milk together is poisonous", started as an ordinary visitor without a key, while OpenRouter had 3 free calls left. The site moved to `gemini-3.5-flash-lite` by itself, and OpenRouter's count stayed at 3.

| | |
|---|---|
| Finished | Yes, in 49 seconds, with 15 model calls |
| Verdict | CON, claim "false", 95% confidence. **Correct** |
| Points | PRO 2, CON 5, all linked to a page that was opened |

**Checked without AI, by looking for key words on the 5 linked pages:** the AFP fact-check and the details of the rat study are there. **One CON link does not fit:** Africa Check's guide talks about eggs with bananas, not milk, lactose or bloating. The Taiwanese page fits only loosely: it is about bananas with taro, but it does say that viral food combinations do not cause poisoning. (Corrected later the same day: this said at first that both links were wrong.)

**This is the main weakness now.** In debates 5 and 6 the verdicts were right, but a "page read" link did not always support its point. Nothing in the code checked that. The next section does.

## 26 Dec 2026: does a linked page support its point?

Since this day one more model call names a passage for every link. Code looks the passage up on the page, and a link without a real passage is removed. Everything below was judged by an AI assistant, reading each passage beside its point. It is a small sample, not an accuracy score.

**First try, too strict.** Two debates (UNESCO, bananas with milk) on `gemini-3.5-flash-lite`: no wrong link was kept, but several true passages were only called "related", such as the rat study under a point about that same study. The instruction was then changed to allow missing small details.

**Same pages again with the new instruction, two runs each** (one of the ten calls failed at Google): the true passages were mostly accepted. The two links known to be wrong, UNESCO's mandate and Africa Check's eggs, were refused every time they were checked.

**Four fresh debates with the new instruction**, the last one through the website, which switched to Gemini by itself. All four verdicts were "false", which is correct. The last two claims were never used to adjust the instruction.

| Claim | Calls, seconds | Links kept as support | Shown as "related" | Removed |
|---|---|---|---|---|
| UNESCO chose India's anthem | 13, 113 | 4 | 3 | 0 |
| Bananas with milk are poisonous | 21, 119 | 2 | 6 | 1 |
| NASA confirmed six dark days | 11, 59 | 2 | 3 | 0 |
| Drinking bleach cures COVID-19 | 13, 49 | 3 | 0 | not recorded |

- **Of the 11 links kept, 10 clearly support their point.** One does so only in part: a passage that names the blog Daily Buzz Live, under a point that calls it a clickbait site.
- **About 3 good links were only called "related"**, for example Healthline's sentence that there is no evidence of harm from bananas with milk. They are still shown, with their passage.
- Two points about bleach had no link left. The site says so, and does not show which links were removed.
- The first three debates ran at the same time, so their seconds are longer than usual.

**The default model** (`nvidia/nemotron-3.5-super-vl:free`) got the day's last 3 free calls, on saved pages: two good answers, more generous than Gemini's, and one that ran out of time. When that happens in a debate, the links stay and say "not checked". It has not yet done the check in a complete debate.

**After a review,** the search for passages was improved (whole sentences around "Dr." and "U.S.", footnote numbers, short Chinese sentences). The saved pages were tried once more on Gemini: both known wrong links were refused again. The answers differ a little from run to run: the 2008 origin of the UNESCO hoax was "supports" under one point and "related" under a similar one.

## The first trial on the live site (27 December)

"Is remote work better for new graduates?" on <https://courtroom-production.up.railway.app>, hosted at Railway. The site used its backup model, `gemini-3.5-flash-lite`.

- 26 seconds, 15 model calls, 8 tool uses. CON won with 85% confidence; the recount agreed (25.5 against 37 points of strength).
- **PRO: 0 of 5 points have a page that supports them. CON: 2 of 5**, both from one article about research by the New York Fed. The report shows which points have no source.
- Search, page reading, the AI service and the database all worked from the host. OpenRouter's model has not yet been tried there.

## Quotes from a pasted text (27 December)

Two trials on this computer with `gemini-3.5-flash-lite`, quick depth, one round. The limits were fixed before: every quote exact and fitting, none for the rumour, at most 34 calls.

| Pasted text | Seconds | Calls | Points | Quotes from the text | Result |
|---|---|---|---|---|---|
| A project description: good for a beginner's profile? | 33 | 14 | 10 | 6 | PRO, 65% |
| A forwarded message: hot lemon water kills cancer cells | 37 | 11 | 8 | 0 | False, 100% |

- All 6 quotes are in the text word for word (checked by code). Read by hand, 5 state exactly what their point uses. The sixth, under a CON point, shows the fine-tuning it criticises, but not its guess that this took weeks.
- 2 of the 10 project points also had a web page that supports them. One of those passages begins in the middle of a page's list.
- The report gave the project a claim rating ("mostly true"), which only claims should have. The website does not show it.

## Bugs found and fixed

| Found | Fix |
|---|---|
| A ruling titled "title: detail" was not matched to its point | That form is accepted now |
| "Provider returned error" hid the real reason | The reason inside the reply is shown |
| Every tool use went on searching, so no page was read | At most half of the tools may be searches |
| Links to opened pages were lost between the report and the points | The model gets the list of opened pages, and is asked once more |

## The last debate of stage 1 (27 December): it failed

"Is remote work better for new graduates?" once more with the default model, Nemotron, through the website on this computer: `quick`, one round. It was meant to show the fixed links in a complete debate.

| | |
|---|---|
| Finished | **No.** The model took longer than the 2 minutes allowed for one reply |
| How far it came | Both sides had 5 points (after 290 seconds) and had answered each other (after 321 seconds). Only the judge was left |
| Model calls | 16, of the day's 50 free ones |
| Verdict, sources | None. The points were not saved, so no link or figure could be checked |

It was not repeated, as agreed before the run.

**What it shows:**
- One slow reply near the end loses the whole debate. A timeout is not tried again, and the backup model only steps in when the first step fails.
- The default model is slow. The four debates it did finish took 11 or 12 calls each, and the first three took 199 to 288 seconds. This one had passed 321 seconds before the judge began.

## Decision for stage 1 (27 December)

The rule set on 25 December: go ahead if one model completes three debates, with points on both sides and a complete verdict in at least two.

- **Go for the project.** `gemini-3.5-flash-lite` completed all ten claims of the [accuracy test](ACCURACY_TEST.md), and this same remote-work question on the live site.
- **No-go for relying on Nemotron alone.** It completed four of five debates and so meets the rule on paper. But its verdicts on this question rested on few or no working links, and it has never completed a debate with the check of quoted passages. It should not run without a backup.

**Changed later the same day:** the backup now also takes over in the middle of a debate, from the step that failed. This was tested with pretend models only, not yet in a real debate. **Still open:** whether Gemini should become the default model.

## Three real debates at once (27 December)

The website on this computer, `gemini-3.5-flash-lite`, `quick`, one round. Two claims and one decision, started in the same moment.

| | First try | Second try |
|---|---|---|
| Finished | **None of 3** | All 3 |
| Time | Refused after 54 to 59 seconds | 188, 188 and 194 seconds |
| Model calls | 10, 10 and 11 when they stopped | 16, 17 and 15 |
| Why | Gemini's free tier allows 15 calls a minute, and each debate only knew its own calls | All debates now share a limit of 14 calls a minute |

Results of the second try:

| Topic | Verdict | Points with a page that supports them |
|---|---|---|
| Goldfish have a memory of only three seconds | False | 6 of 6 |
| The Great Wall of China is visible from the Moon with the naked eye | False | 5 of 7 |
| Should a fresh graduate take a startup job over a large company job? | Con | 0 of 10 |

The second try used the free fallback search instead of Tavily, because the day's search credits were nearly used up. So its sources say nothing about the usual quality. It was one run: it shows that three can finish together, not that they always will.
