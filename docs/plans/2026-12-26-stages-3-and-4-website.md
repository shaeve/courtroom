# Stages 3 and 4: The Website - Implementation Plan

> A work plan, kept as it was written at the time. The project was still called DebateGraph, and some things were built differently or changed later. [PROJECT_GUIDE.md](../PROJECT_GUIDE.md) describes the project as it is now.

**Goal:** Someone with the invite code opens the site, starts a debate, watches it run, and reads and shares the result, on the free default model or on their own model and key.

**Architecture:** One FastAPI app serves the API and the page. One background thread runs one debate at a time through `debate.runner.run` and writes progress to a database (SQLite here, Postgres when hosted). The page is plain HTML, CSS and JavaScript with no build step, and asks for progress every two seconds.

**Tech Stack:** Python 3.12-3.14, FastAPI, uvicorn, SQLAlchemy Core, `psycopg` (hosted only). No JavaScript packages.

**Spec:** `docs/plans/2026-12-25-web-app-design.md` and the mockup `docs/plans/mockups/web-app.html`

## Before starting
New branch `stages-3-and-4-website` from `stage-2-research-and-models`. Everything here is built with the fake model, so it needs no AI calls and does not wait for the daily reset. The real debates that close stages 1 and 2 run alongside.

## Where this plan changes the design (needs the owner's yes)

| Design said | Plan does | Why |
|---|---|---|
| Stage 3, then stage 4 | One plan, service first, pages second | The owner asked for them together |
| One model in Settings | One model, plus an optional model for PRO, CON, judge and moderator, all from the same source and key | The owner asked for it. One key belongs to one source |
| "2 debates left" at the top | "Free debates: open" or "back at 5:30 am" (visitor's own time) | A debate reserves 30 calls but uses about 12, so a count shown in advance would often be wrong |
| Our own count of today's calls | The lower of our count and OpenRouter's own remaining number | Command-line runs use the same 50 calls |
| At most 6 calls for "Test connection" | The same, and only with the visitor's own key | Otherwise anyone could use up the site's calls |

## Global Constraints
- Every rule of the project: tests offline with no keys, limits in code, local commits only.
- `quick` depth and **one** rebuttal round, always. Topic 1 to 300 characters. The server refuses unknown fields.
- Reserve `worst_case_calls + SPARE_CALLS` (30, or 19 one-sided) before a debate on the site's key; give back what was not used. The day changes at 00:00 UTC, as at OpenRouter.
- One debate at a time. Ten minutes at most per debate. Results deleted after 30 days, examples kept.
- A visitor's key: request body only, in memory for that run, never in the database, an address, a log or a reply.
- Text from the AI or the web reaches the page only as text (`textContent`), never as HTML. Links only `http` and `https`, with `rel="noopener noreferrer nofollow"`.
- No outside fonts, scripts or trackers. PRO is orange and CON is yellow, and both are also named in words.
- Every new test gets an entry in `scripts/make_test_report.py`.

## Review Focus
1. Two people press Start in the same second: one starts, the other is told the site is busy, and calls are reserved once. (Tasks 2, 3)
2. The host restarts mid-debate: the debate shows "interrupted", and the reserved calls are not lost for the day. (Task 3)
3. A visitor's key appears in an error, a log or the database. (Tasks 1, 4)
4. A point's title or link contains HTML or a `javascript:` address. (Tasks 5, 6)
5. The visitor loses signal or closes the tab during a debate, then opens the link again. (Task 6)

---

### Task 1: Make the engine safe for visitors
**Files:** Modify `debate/providers.py`, `debate/config.py`, `debate/runner.py`, `debate/retry.py`, `debate/report.py`. Test: existing files.
**Produces:** `run(..., stop: threading.Event | None = None)`; `Stopped(RuntimeError)`.
- [ ] Failing tests: with a caller's key, the owner's `*_BASE_URL`, `OPENAI_ORG_ID` and `DEBATE_STRUCTURED_METHOD` are ignored; when PRO fails for good, CON makes no more calls and does not finish its waits; setting `stop` ends a run before its next call; a report title `<!-- x` and a link containing `)` or `|` do not break the report.
- [ ] Implement, run the suite, commit `Prepare the engine for visitors`.

### Task 2: Saved debates and the daily allowance
**Files:** Create `web/__init__.py`, `web/store.py`, `tests/test_store.py`. Modify `requirements.txt`.
**Produces:** `Store(url)` with `create(topic, mode, reserve, own_key) -> str | None` (None = not enough calls left), `progress(id, step)`, `finish(id, result, used)`, `fail(id, message, used)`, `get(id) -> Debate | None`, `calls_left(limit) -> int`, `interrupt_unfinished()`, `delete_old(days=30)`. Ids come from `secrets.token_urlsafe(16)`.
- [ ] Failing tests: two reservations at once cannot exceed the limit; unused calls come back; a failed debate gives back what it did not use; a new UTC day starts at the full limit; own-key debates reserve nothing; after a restart, unfinished debates are "interrupted" and their reservation is returned except calls already counted; old debates go and examples stay.
- [ ] Implement with one SQLAlchemy code path for both databases, run, commit `Save debates and count daily calls`.
- Cannot be proven offline: Postgres itself. Checked by hand in stage 5.

### Task 3: The background runner
**Files:** Create `web/jobs.py`, `tests/test_jobs.py`.
**Consumes:** `runner.run`, `Store`. **Produces:** `Jobs(store, run=runner.run)` with `start(request: DebateRequest) -> Started | Busy | NoCallsLeft` and `shutdown()`.
- [ ] Failing tests: a finished debate is saved with its points, rulings, rebuttals, sources, fact-checks and the models used; steps appear in order (framed, PRO n points, CON n points, rebuttals, judge); a second start is refused while one runs; ten minutes stops a run with a plain message; an error is stored through `explain(exc, secrets=[key])`; the key is in no database row.
- [ ] Implement, run, commit `Run debates in the background`.

### Task 4: The API and its protections
**Files:** Create `web/app.py`, `web/limits.py`, `web/__main__.py`, `tests/test_api.py`. Modify `.env.example` (`SITE_INVITE_CODE`, `DAILY_CALL_LIMIT=50`, `DATABASE_URL`).
**Produces:** `create_app(store, jobs, settings) -> FastAPI`; `python -m web`.

| Request | Answers |
|---|---|
| `POST /api/debates` `{topic, mode, code, ai?: {source, model, key, roles?}}` | 201 with id; 401 wrong code; 409 busy; 422 bad input; 429 no calls left or too many wrong codes |
| `GET /api/debates/{id}` | status, steps, result; 404 unknown |
| `GET /api/debates/{id}/report.md` | the Markdown report |
| `POST /api/check` `{code, ai}` | result of the model check, at most 6 calls, visitor's key only |
| `GET /api/status`, `GET /api/sources`, `GET /health` | open or not and the reset time; sources with "tested" or "not tested"; ok |

- [ ] Failing tests: each answer above; the code is compared with `hmac.compare_digest`; five wrong codes from one visitor in 15 minutes stop further tries; the site refuses to start without an invite code; an Instagram link is answered with "Paste the text of the post instead"; a request over 10 KB is refused; security headers and a strict `Content-Security-Policy` are on every reply; neither the key nor the topic is in the captured logs; the API's own documentation pages are off.
- [ ] Implement, run, commit `Add the web API`.
- [ ] Measure memory with a debate running. Expected: well under 512 MB. Record the number.

### Task 5: The pages: start, live, result
**Files:** Create `web/static/index.html`, `style.css`, `app.js`, `render.js`; `scripts/demo_site.py` (the real app with the fake model, for looking at pages without AI calls); `tests/test_pages.py`.
- [ ] Start page, live page and result page as in the mockup, with real data: points with strength, ruling and source label; rebuttals; open questions and next steps; fact-checks found; incomplete-verdict and tally warnings; copy link; download.
- [ ] Every message in the design's error table, plus: still working after five minutes; not found; interrupted, with "Start again".
- [ ] Offline tests: no outside address in any static file; no `innerHTML`; no inline script.
- [ ] Look at each page in the browser at 375 and 1280 px wide with the demo site, including a point whose title is `<img src=x onerror=alert(1)>` and a `javascript:` link. Commit `Add the debate pages`.

### Task 6: Settings, saved debates, dark mode, phones, keyboard
**Files:** Modify the static files. Create `web/examples/` (read from JSON files).
- [ ] Settings: source, model, key, optional model per agent, Test connection. The key is kept in `sessionStorage` and never in the address. "Site default, free" clears it.
- [ ] Saved: this browser's own debates, from `localStorage`. Examples: real saved runs only; the section is hidden until there is one.
- [ ] Closing the tab or losing signal, then returning, shows the current state. A dropped connection says "Reconnecting" and tries again.
- [ ] Dark mode follows the device. Everything works with the keyboard, has a visible focus mark, readable contrast (at least 4.5 to 1) and labels for screen readers.
- [ ] Check in the browser in light and dark at both widths. Commit `Add Settings, saved debates and dark mode`.

### Task 7: Finish
- [ ] One real debate through the site on this computer, once at least 30 free calls are left. Record it in `docs/FIRST_REAL_RUNS.md`.
- [ ] Save the owner's chosen real debates as examples.
- [ ] Update README, study guide and test report. Send new screenshots.
- [ ] Fresh whole-branch review, one fix pass, full suite.

## What the owner decides or provides
- A yes to this plan, including the five changes above.
- An invite code, typed into `.env` by the owner.
- Which real debates to show as examples.
- Fonts: the plan uses fonts already on the visitor's device. The mockup's DM Sans and DM Mono can be added later as files, if wanted.

## Not in this plan
Putting the site online (stage 5), user accounts, payments, more than one debate at a time, reading screenshots of posts.
