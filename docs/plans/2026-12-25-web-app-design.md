# DebateGraph web app: design

> A work plan, kept as it was written at the time. The project was still called DebateGraph, and some things were built differently or changed later. [PROJECT_GUIDE.md](../PROJECT_GUIDE.md) describes the project as it is now.

Status: **approved by the owner on 25 Dec 2026.** Nothing here is built yet. Corrected after approval: one-sided runs need up to 13 calls, not 9, because they get double the research budget.

**Changed on 26 Dec 2026:** the owner removed the invite code. Anyone who can open the site can start a debate; read every mention of the code below as history.

## What and why

A website where someone types a topic, watches the PRO and CON agents debate it live, and gets a verdict with sources. It should run on free services, and be good enough to use, share and show in interviews.

**Goals**
- A visitor with an invite code can run a debate from a phone or computer, with no setup.
- Running cost is zero, with no possible surprise bill.
- The AI provider can be changed with one setting.

**Not in this version:** user accounts, payments, accuracy claims, editing the topic before the debate starts (stays in the CLI as `--review`), `standard` and `deep` depth on the website.

**It has failed if** visitors see a frozen page or raw errors, one visitor can use up everything without a clear message, or the site claims to give the truth.

## Decided by the owner
- Free AI provider, starting with OpenRouter, switchable later.
- A complete system with a frontend that users can use.
- Free services everywhere by default, using the best free model available. Users can choose another source, model and key in Settings.
- It must be able to judge rumours seen on social media.
- The owner pushes to GitHub and connects the host.

## Limits that shape the design (checked 25 Dec 2026; they change often)

| Service | Free limit | What it means here |
|---|---|---|
| OpenRouter free models | 20 calls a minute, 50 a day; 1,000 a day once about $10 of credit has been bought | Very few debates a day |
| Render free web service | Sleeps after 15 idle minutes, wakes in about a minute, loses local files, reported 512 MB memory | Results must be stored elsewhere; memory must be measured |
| Neon free Postgres | 1 GB per project, no card, no expiry | Holds the saved debates |
| Tavily search | 1,000 credits a month, no card | Replaces the scraper that cloud hosts often get blocked from |

**Calls per debate at `quick` depth**, worst case, including every built-in second try:

| Run | Calls | Per day at 50 | Per day at 1,000 |
|---|---|---|---|
| Full debate, 1 rebuttal round | 24 | 2 | 41 |
| Pros only or cons only | 13 | 3 | 76 |

How 24 is reached: framing 1, research 2 x 6, rebuttals 2 x 2, judge 2, second tries for badly formatted replies 5. The website therefore uses **one** rebuttal round (the CLI keeps two).

## Approaches considered

| Approach | For | Against |
|---|---|---|
| **A. One small Python web app that serves the API and the page (recommended)** | One thing to deploy, fits free hosting, full control of limits and look | We write the job handling ourselves |
| B. LangGraph server plus a separate React site | Streaming and storage built in | Two deployments, needs its own database and Redis, heavy for free hosting, still needs login and limits |
| C. Streamlit | Fastest to build | Looks like a demo, weak control over access, limits and long jobs |

## What the visitor sees

```
+--------------------------------------------------+
| DebateGraph                 1 debate left today  |
|                                                  |
| What should we debate?                           |
| [ Is remote work better for new graduates?     ] |
| (Full debate)  (Pros only)  (Cons only)          |
| Invite code [ ******** ]           [ Start ]     |
|                                                  |
| Or read an example:  Example 1 | 2 | 3           |
+--------------------------------------------------+

+--------------------------------------------------+
| Topic framed            done                     |
| PRO researching         done, 5 points           |
| CON researching         working...               |
| Rebuttals               waiting                  |
| Judge                   waiting                  |
+--------------------------------------------------+

+--------------------------------------------------+
| CON has the stronger case      confidence 0.72   |
| PRO  5 points | CON  5 points                    |
| (each point: strength, ruling, sources labelled  |
|  verified / search only / unverified)            |
| Rulings | Uncertainties | Next steps             |
| > Show the full rebuttals                        |
| [Copy private link] [Download report]            |
| A summary of the evidence found, not the truth.  |
+--------------------------------------------------+
```

- Each debate has a private link with an unguessable address. Anyone with the link can read it; there is no public list. The browser remembers its own recent debates.
- **Three example debates** can be read without a code, so the site is worth visiting even when the daily limit is used up. They are real saved runs chosen by the owner, never invented.
- Works on phones, with a keyboard, and in light and dark mode.
- The page says that topics are sent to outside AI and search services, that free AI models may store them, and that private information should not be entered.

### Look

The owner chose a reference on 25 Dec 2026: cream page on a sand background, thin black lines, square corners, orange and yellow blocks, typewriter-style text with plain headings, a narrow icon menu on the left and an orange bar along the bottom. We borrow the style, not the reference's logo, pictures or text.

Clickable mockup, waiting for the owner's opinion: `docs/plans/mockups/web-app.html`. PRO is always orange and CON always yellow, and each is also named in words. The bottom bar shows a running debate while the visitor is on another page. Fonts are served by our own site, so visitors' browsers contact no font service. The dark version is still to be drawn.

## How it works

```
Browser --> web app (FastAPI) --> one background debate --> OpenRouter, Tavily, web pages
                 |                        |
                 +------ database <-------+
```

| Request | Purpose |
|---|---|
| `POST /api/debates` | Check code and limits, start a debate, return its id |
| `GET /api/debates/{id}` | Progress so far, then the result |
| `GET /api/debates/{id}/report.md` | Download the report |
| `GET /api/status` | Debates left today, busy or not |
| `GET /health` | For the host |

- The page asks for progress every two seconds. This replaces the live event stream in the saved prompts: it is simpler, and closing the tab, losing signal or a proxy timeout does no harm.
- One debate runs at a time. A second visitor is told the site is busy.
- The database is Postgres when hosted and SQLite on the owner's computer. It holds debates and daily usage only.
- If the host restarts mid-debate, that debate is marked "interrupted" and the page offers to start again. It is not resumed.
- Debates are deleted after 30 days, except the examples.

## Limits and safety, all enforced in code

1. **Daily call limit** (`DAILY_CALL_LIMIT`, default 50). The worst case is reserved before a debate starts and the unused part is given back. Every request counts, including retries. The provider library's own hidden retries are switched off.
2. **Speed limit:** at most 20 model calls a minute; the debate waits its turn.
3. **Invite code** stored as a setting, compared safely, with limited wrong attempts per visitor. Changing it locks everyone out at once.
4. **Input limits:** topic up to 300 characters, `quick` depth, one round. The server ignores anything else a caller sends.
5. **Temporary failures:** up to two retries with a growing wait, only inside the reserved calls. A time limit of 10 minutes per debate.
6. **Web content is untrusted:** all text is escaped, links must be http or https, and strict browser security headers are set.
7. **Safer page fetching:** close the known gap where a site's address can change between the check and the connection. Required before going public.
8. **Keys** live only in the host's settings. They are never logged, stored or shown. Topics are not logged.

| When this happens | The visitor sees |
|---|---|
| Daily limit reached | "Today's free debates are used up. Try again tomorrow, or read an example." |
| Someone else is running one | "One debate is running. Try again in a few minutes." |
| Wrong code | "That invite code isn't right." |
| AI service fails after retries | "The AI service isn't responding. Nothing you did wrong. Try again later." |
| Site waking up | A short wait of about a minute, shown by the host |

## Choosing the AI (owner's request, 25 Dec 2026)

**It works with no setup:** the site uses the best free model we have tested. Anyone with a paid key can switch.

**Settings page**

```
AI source   ( Site default, free )  OpenRouter  Groq  Google Gemini  Claude  ChatGPT
Model       [ suggested models for that source, or type any model name ]
API key     [ ******************** ]
PRO / CON / Judge / Moderator   [ same as above | another model from this source ]
            [ Test connection ]   Works: uses tools, gives a complete verdict
```

- One OpenRouter key also reaches Claude, ChatGPT and Gemini models, so it is the simplest paid option.
- **Test connection** is the model check we already have (at most 6 calls). It also picks the answer format that works.
- **A visitor's key stays in their browser tab** and is sent only with their own debate. The server keeps it in memory for that run and never saves or logs it. Closing the tab forgets it. The page says this next to the box.
- Debates on a visitor's own key do not use up the site's daily free debates. The invite code, one-debate-at-a-time rule and web safety rules still apply.
- The owner changes the site default with `DEBATE_MODEL` and that source's key.
- **Backup model:** free models are sometimes overloaded, so the site keeps a second tested free model and switches to it before a debate starts. If both are busy, the visitor is told.

New packages: `langchain-groq`, `langchain-google-genai`. Any other source LangChain supports can be added the same way. Each source is listed only after the model check has passed with a real key for it. A source nobody has tested is labelled "not tested".

## Checking rumours (owner's request, 25 Dec 2026)

The visitor pastes the text of a post, for example from Instagram. Posts themselves usually sit behind a login, so the site does not open Instagram links; if someone pastes one, it asks for the text instead.

Better research, in this order:
1. **Read, not only search:** half of each researcher's tool budget is reserved for opening pages (built 25 Dec 2026).
2. **Fact-check lookup:** for every claim, code looks up published fact-checks before the debate and gives both sides the same pages. Proposed in the stage 2 plan: use Tavily limited to fact-check sites, instead of Google's API, so that no second key is needed.
3. **Better search:** Tavily, with the current search as backup.
4. **More reading per AI call:** opening pages costs no AI calls, so the tool budget can grow while the limit on AI turns stays.
5. **Honest answers:** if good evidence cannot be found, the rating is "unverifiable". The site never forces a true or false.

Reading a screenshot of a post is a possible later addition.

## Build order

Each stage is usable, tested and committed locally before the next begins.

| Stage | Result | Needed from the owner |
|---|---|---|
| 1. First real run | OpenRouter works from the CLI; bugs from the first real debate fixed; a model chosen | OpenRouter key in `.env` |
| 2. Reliability and research | Daily limits, retries, backup model, choice of AI source, Tavily, fact-check lookup, safer page fetching | Tavily key in `.env`; optionally Google and Groq keys |
| 3. Web service | API, background debates, saved results, invite code | Nothing |
| 4. Website | The pages above and the Settings page, checked in a browser on phone and desktop sizes | Opinion on the look |
| 5. Deployment | Dockerfile, pinned versions, automatic tests file, step-by-step guide, check script for the live site | Push the code; connect Render and Neon |

Stage 1 comes first because everything depends on it: if free models cannot follow the debate format, the provider decision must be revisited before a website is built.

## Testing

- The existing 88 tests stay green. All new tests run offline with the fake model, no keys and no network.
- New tests cover: reserving and returning calls, refusing at the limit, one debate at a time, wrong codes, restarts, retries that succeed and that give up, unsafe text in results, and keys never appearing in logs or stored data.
- Real runs are done by hand, using at most the free daily limit.

## Risks

| Risk | Response |
|---|---|
| Free models give weak arguments or break the format | Found in stage 1. Try others, or use a paid model |
| 512 MB is not enough memory | Measured in stage 3, before the website is built |
| 2 full debates a day is too few | Examples stay readable; about $10 of OpenRouter credit raises it to about 41 |
| Free limits change | All limits are settings |

## Left to the builder
File layout, table design, exact colours and wording, and the test structure.
