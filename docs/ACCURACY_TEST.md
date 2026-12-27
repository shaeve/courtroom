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

## Second test: more points with a source (half done)

On 27 December 2026 the program learned to open cited pages that nobody had read, and to check every read page for each point. The same ten claims are being run again, once each. Only claims 1 to 5 are done:

| Claims 1 to 5 | Before | After |
|---|---|---|
| Points with a page that supports them | 19 of 39 | 21 of 32 |
| Claims rated wrong | 0 | 0 |
| Average time | 61 s | 49 s |

- The trials also wrote fewer points, so the number of supported points hardly rose. One run for each claim says little, because every run differs.
- In these five trials only the second part added links: four. All four fit their point.
- One more trial, on free buses in Indian cities and with another search service, used the first part too. The two links it added were its only support for 10 points. One fit well and one was weak.
- The rule set before the test still holds: if more than 1 in 10 of the added links are bad, checking the uncited pages is taken out again.
