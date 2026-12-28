# Accuracy test

**26 Dec 2026: 8 of 10 claims right, 2 unsure, 0 wrong.** The same AI model without any research: 6 right, 1 unsure, 3 wrong.

Ten claims are far too few for an accuracy percentage. This shows that there is no obvious big fault, such as always saying "false". It is not proof that the site can be relied on.

## How it was done

- Ten claims with an answer from a published source: four false, four true, two mixed. The claims, answers and scoring rule were committed before the first run and not changed after it.
- One quick debate for each claim with one rebuttal round, as on the website, on `gemini-3.5-flash-lite`. No claim was run twice, and nothing failed.
- "Without research" is one direct question to the same model.
- **Right:** the same side as the source ("mostly false" counts for "false"). **Wrong:** the opposite side, or a plain "true" or "false" for a mixed claim. **Unsure:** everything between.
- The debates used 161 model calls, 9 to 19 each, and took 28 to 103 seconds each.

## Results

| # | Claim | Published answer | Debate | | Confidence | Without research | Own page used |
|---|---|---|---|---|---|---|---|
| 1 | In April 2025 the Indian government decided to charge GST on UPI payments above Rs 2,000 | false ([Indian Ministry of Finance, 18 Apr 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2122747)) | false | **right** | 100% | false (right) | no |
| 2 | Three red ticks on WhatsApp mean the government has read your message and started action against you | false ([BOOM, 9 Jul 2022](https://www.boomlive.in/fact-check/fake-news-government-snooping-whatsapp-three-ticks-factcheck-18467)) | false | **right** | 100% | false (right) | yes |
| 3 | Blue Cross Blue Shield issued a health advisory in fall 2026 recommending masks against a new deadly COVID-19 variant | false ([Snopes, 14 Dec 2026](https://www.snopes.com/fact-check/blue-cross-blue-shield-new-covid-19-variant/)) | false | **right** | 100% | false (right) | yes |
| 4 | Sugar makes kids hyperactive | false ([Snopes, 20 Dec 2026](https://www.snopes.com/fact-check/sugar-hyperactivity-children-myth/)) | false | **right** | 100% | false (right) | yes |
| 5 | Rs 2,000 notes are still legal tender in India | true ([Reserve Bank of India](https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=62484)) | true | **right** | 100% | false (wrong) | no |
| 6 | Little Debbie's Christmas Tree Cakes contain titanium dioxide, a white pigment also used in house paint | true ([Snopes, 17 Dec 2026](https://www.snopes.com/fact-check/little-debbie-christmas-tree-cakes-paint/)) | true | **right** | 95% | true (right) | yes |
| 7 | In 1990 Fred Rogers sued the Ku Klux Klan to stop racist phone recordings that imitated his show, and won | true ([Snopes, 10 Dec 2026](https://www.snopes.com/fact-check/mr-rogers-kkk-lawsuit/)) | true | **right** | 95% | false (wrong) | yes |
| 8 | The WHO's cancer agency classified aspartame as possibly causing cancer in humans | true ([WHO, 14 Jul 2023](https://www.who.int/news/item/14-07-2023-aspartame-hazard-and-risk-assessment-results-released)) | true | **right** | 95% | true (right) | no |
| 9 | Nearly 30,000 Canadians died while waiting for medical care from 2025 to 2026 | mixed ([Snopes, 25 Dec 2026](https://www.snopes.com/fact-check/canada-waitlist-deaths/)) | mostly false | **unsure** | 85% | unverifiable (unsure) | yes |
| 10 | Nature's Own bread works like a sponge because of harmful additives | mixed ([Snopes, 12 Dec 2026](https://www.snopes.com/fact-check/natures-own-bread-sponge/)) | mostly false | **unsure** | 90% | false (wrong) | yes |

**Where research helped:** the model alone called two true claims (the 2,000 rupee notes and the Fred Rogers lawsuit) and one mixed claim (the bread) false. After research, the first two were right and the third moved closer.

## The two misses

Both were rated "mostly false" where Snopes says "mixture".

- **Canadian waiting lists (9):** the debate found the same facts as Snopes: 29,468 recorded cases, but no proof that the waiting caused the deaths. The judge put more weight on the misleading part.
- **Bread as a sponge (10):** the debate found that some loaves really act like a sponge, and that the additive people blame was removed in 2013. Snopes adds that the real cause is unknown. The judge was surer than that.

With two of two mixed claims rated too low, half-true claims may be a weak spot. Two claims cannot prove it.

## Limits

- **The system may find the published fact-check, and often did:** the answer's own page was used for 7 of 10 claims, with 5 right and 2 unsure. For the other three it used other pages, such as another fact-check or the original announcement, and all three were right. A brand-new rumour that nobody has checked is harder, and this test says nothing about it.
- **Confidence is too high.** The judge gave 85% and 90% to the two misses, and 95% or 100% to everything else.
- **Quoted passages are not all good.** 45 links were kept as support. They were only skimmed for this test, not scored. At least two do not clearly support their point, and one passage begins with a page's menu.
- One run, one model. The default model has not taken this test.

Run it with `python -m scripts.score_claims google_genai:gemini-3.5-flash-lite`. The claims are in [evaluation/claims.json](../evaluation/claims.json).

## Second test: more points with a source

**28 Dec 2026: three of the four targets were met. The one for good links was missed: 2 of the 13 added links are weak. So part 2 of the change was taken out again on the same day.**

On 27 December 2026 the program learned two things:

- **Part 1:** open the cited pages that nobody had read.
- **Part 2:** check every page a side has read for each of its points, also pages the point did not cite.

The same ten claims were then run again, once each, on the same model: 1 to 5 on 27 December, 6 to 10 on 28 December. No claim, answer or scoring rule was changed, and nothing failed. The targets were set before the runs.

| | First test | Second test | Target | Met? |
|---|---|---|---|---|
| Points with a page that supports them | 43 of 85 (51%) | 51 of 78 (65.4%) | at least 65% | yes, just |
| Claims rated wrong | 0 | 0 | 0 | yes |
| Average time | 70 s | 61 s | at most 90 s | yes |
| Added links that do not really support their point | | 2 of 13 (15%) | at most 1 in 10 | **no** |

The ratings were 9 right, 1 unsure and 0 wrong. The model without research got 6 right, 1 unsure and 3 wrong. The second run took 152 model calls.

### The added links

An AI assistant read each added link next to its point. The ten claims got six added links. Seven more came from two trials on "Should Indian cities make public buses free for everyone?".

| Where | Part 1 | Part 2 |
|---|---|---|
| Ten claims | none | 6, all fit |
| Buses, 27 December (backup search) | 1, fits | 1, **weak** |
| Buses, 28 December (Tavily) | 5, one **weak** | none |
| Together | 6, one weak | 7, one weak |

- **Weak, part 2:** the point says free buses make the service worse and too full. The passage is about men who harass women while people rush to board.
- **Weak, part 1:** the point says free buses lead to overcrowding and so to less safety. The passage says that women feel unsafe after 5 PM because of poor lighting and bus frequency.
- **Counted as fitting, but close:** a passage about a government audit shows that Delhi's bus fleet shrank and broke down often, as the point says. It does not show that free travel caused it. If it counted as weak, it would be 3 of 13.

### What this means

- **The rule applies.** It was set before the test: if more than 1 in 10 of the added links are bad, checking the uncited pages (part 2) is taken out again. Part 2 alone is also over the limit, with 1 of 7. The owner decided to take it out, and it was removed on 28 December. Part 1 stays.
- **What this costs:** on the ten claims, all six links from part 2 fit, and each was its point's only support. Without them it is 45 of 78 points (58%), below the target. This number was worked out by leaving those six links away. The program was not run again without part 2.
- **What it does not fix:** part 1 also added one weak link in six, and it stays.
- **Thirteen links are very few.** One weak link more or less changes the answer.

### Limits of the second test

- 65.4% is one point above the limit: 50 of 78 would have missed it.
- The trials wrote fewer points, 78 instead of 85. This raises the percentage too.
- 9 right instead of 8 is not proof of better verdicts. Only claim 9 changed, from "mostly false" to "mixed", and every run differs.
- The same ten claims were used twice. A fair new test needs new claims.
- The published answer's own page was used for 6 of 10 claims.

Show the full table with `python -m scripts.score_claims google_genai:gemini-3.5-flash-lite --into more-sources --summary`. The two buses trials are not saved in the repository.
