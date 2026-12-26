# Stage 5: Going Online - Implementation Plan

> A work plan, kept as it was written at the time. The project was still called DebateGraph, and some things were built differently or changed later. [PROJECT_GUIDE.md](../PROJECT_GUIDE.md) describes the project as it is now.

**Goal:** Anyone with the invite code can use the site from any phone or computer, on free services, without the owner's computer being on.

**Architecture:** The website that already exists (`python -m web`, one process) runs on Render. Its debates are saved in a Postgres database at Neon, because Render's free disk is wiped at every restart. The owner pushes the code to GitHub by hand; GitHub runs the tests on Linux with a real Postgres; Render takes only versions whose tests passed.

**Tech Stack:** Render free web service (Python, no Docker), Neon free Postgres, GitHub Actions. No new Python packages in the app.

**Spec:** `docs/plans/2026-12-25-web-app-design.md`, section "Stages", row 5

## What free really gives (official pages read 26 Dec 2026; these change often)

| Service | Free limit | What it means here |
|---|---|---|
| Render | 0.1 processor, 512 MB memory | Our peak was 234 MB. Starting needs about 2.8 s of computing here, so perhaps 30 s there |
| Render | Sleeps after 15 minutes without a visit; about a minute to wake | The first visitor may wait 1 to 2 minutes. A debate takes 10 minutes at most, so sleep cannot cut one off |
| Render | 750 hours and 5 GB of traffic a month; may restart at any time | Enough for one site. A restart interrupts a running debate |
| Neon | 1 GB, 100 compute hours and 5 GB of traffic a month; sleeps after 5 minutes | Enough, if idle pages do not keep it awake (Task 1) |
| OpenRouter | 50 calls a day, 1,000 once 10 credits have ever been bought | A debate reserves 30 and uses about 12, so **about 2 full debates a day**, or about 80 |
| Tavily | 1,000 credits a month; a search costs 1 | Roughly 10 to 15 per debate (estimate). Enough for 2 debates a day; it becomes the limit if OpenRouter is raised |

Not stated on the pages read: whether Singapore is offered on Render's free plan, whether Neon asks for a card, and how Render passes on a visitor's address.

## Where this plan changes the design (needs the owner's yes)

| Design said | Plan does | Why |
|---|---|---|
| Dockerfile | Render's own Python | One thing less to maintain. The free plan supports it directly |
| Five wrong codes block a visitor for 15 minutes | No blocking. A hosted site refuses to start unless the code has at least 16 characters | Behind a host, visitors can share or fake an address, so one person could lock everyone out. A long random code cannot be guessed anyway |
| A restart marks every running debate "interrupted" | Only debates that gave no sign of life for 90 seconds | During an update Render runs the old and new copies together for over a minute. The new one must not start a second debate or give back calls the old one is still using. When the old copy is shut down, its debate is still interrupted, so the guide says: update when no debate is running |

## Global Constraints
- Every rule of the project. The owner pushes, creates accounts and types keys, with a written guide.
- `HOST=0.0.0.0`; Render sets `PORT`. Health checks go to `/health`, which must not touch the database, and must answer within 5 seconds.
- Secrets are typed into Render's page only: `OPENROUTER_API_KEY`, `TAVILY_API_KEY`, `SITE_INVITE_CODE`, `DATABASE_URL`. In `render.yaml` they are `sync: false`.
- OpenRouter's terms: the account holder must be 18 or older, users must also follow the terms, and reselling access is forbidden. The site stays free and invite-only.
- Still `quick` depth, one round, one debate at a time.

## Review Focus
1. Two copies of the site at once during an update: no second debate starts, and no calls are reserved or returned twice. (Task 1)
2. The database is asleep or slow when the first visitor arrives: a short wait, not an error. (Task 1)
3. A setting is missing or wrong at the host: the site refuses to start and the log names the setting, never its value. (Task 2)
4. A visitor opens the site while it sleeps, or on the day the free calls or credits have run out. (Tasks 1, 4)
5. A key or the invite code ends up in the repository, a build log or a public page. (Tasks 2, 3)

---

### Task 1: Make the site ready for a host
**Files:** Modify `web/store.py`, `web/jobs.py`, `web/app.py`, `web/limits.py`, `web/__main__.py`, `web/static/app.js`, their tests, `.env.example`.
**Produces:** `Store.alive(debate_id, used)`; `Store.interrupt_unfinished()` ends only debates silent for `SILENT = 90` seconds; `Settings(invite_code, hosted)`.

- [x] Failing tests:
  - A running debate reports every 30 seconds with its call count. A second `Store` on the same database does not interrupt it; after 90 silent seconds it does, and returns only the unused calls.
  - While another copy's debate is alive, `Jobs.start` raises `Busy`.
  - A clean shutdown still marks its own debate "interrupted" at once.
  - 20 wrong codes in a row are each answered 401, and the right code still works.
  - Hosted (`SITE_HOSTED=1`): start is refused with a clear message without `DATABASE_URL`, with SQLite, with a code under 16 characters, or with a sample code. The message never contains the value.
  - `/api/status` asks the database at most once every 10 seconds.
  - With 19 to 29 calls left, the status says that one-sided debates are still possible, and the page shows it.
  - A reply to an unexpected error has the security headers and our own message.
  - Tracing is off in the website even if `LANGSMITH_API_KEY` is set.
- [x] Implement. New column `seen` in `debates`; there is no hosted data yet, so the local `debates.db` is simply recreated under a new name and the old file is left alone. Postgres connections use `prepare_threshold=None`, so that a connection pooler cannot break them. Remove `WrongCodes`.
- [x] Run everything, commit `Make the site ready for a host`.

### Task 2: Real Postgres, real Linux, exact versions
**Files:** Create `requirements.lock`, `.python-version`, `.github/workflows/tests.yml`, `render.yaml`. Modify `tests/test_store.py`, `tests/test_jobs.py`.

- [x] Run the store and job tests against SQLite and, when `TEST_DATABASE_URL` is set, Postgres too. Check them here on a throwaway Postgres on this computer (`pixeltable-pgserver`, in a separate environment, never in `requirements.txt`).
- [x] `requirements.lock`: exact versions for Linux and Python 3.13, without `pytest`. Test: every package in `requirements.txt` is in it.
- [x] `tests.yml`: on every push, Python 3.13 on Linux, a Postgres service, install from the lock file, whole test suite. No secrets.
- [x] `render.yaml`: `plan: free`, `runtime: python`, `region: singapore`, `healthCheckPath: /health`, `autoDeployTrigger: checksPass`, `SITE_HOSTED=1`, `HOST=0.0.0.0`, `DAILY_CALL_LIMIT=50`, and the four secrets as `sync: false`. Test: the file loads and no secret has a value. Check the key names against Render's current page while writing it.
- [x] Install and run the site from the lock file on Linux here (Ubuntu in WSL, or Docker limited to `--cpus 0.1 --memory 512m` if the owner starts Docker Desktop). Expected: it starts, `/health` answers, the demo debate finishes. Record start time and memory.
- [x] Commit `Add exact versions, automatic tests and the Render file`.

### Task 3: Guide, checker and safety look before publishing
**Files:** Create `docs/GOING_ONLINE.md`, `scripts/check_site.py`, `tests/test_check_site.py`. Modify the About page.

- [x] `python -m scripts.check_site https://...`: without a code it checks health, the pages, the security headers, that the documentation pages are off, that a wrong code gives 401, and how long each took. With `--debate` it asks for the code without showing it, runs one real debate and reports the steps. Test it against the demo site.
- [x] About page: the site uses OpenRouter, Tavily and the chosen AI company; use it lawfully and by their terms; don't use it to harm or judge private people.
- [x] `GOING_ONLINE.md`: every click for the owner (list below), how to change a key, how to go back to the previous version, how to switch the site off, and what to do when it says "used up".
- [x] Search all commits for keys, `.env` files and private text once more. First look on 26 Dec: no key-like text in any commit, no `.env`, and the author address is GitHub's hidden one.
- [x] Commit `Add the guide and the live site checker`.

**Built differently from the text above, after measuring and a fresh review:** the status asks the database only when something can have changed (every 10 seconds would keep Neon awake all month); a site whose database is away still opens and says so; `DAILY_CALL_LIMIT` is not in `render.yaml`, because that file would overwrite the owner's own number.

### Task 4: Review, then go online together
- [x] Fresh reviewer for the whole branch, one fix pass, full suite.
- [x] The owner chooses how the local branches become `main`. (26 Dec: moved forward, history kept.)
- [ ] The owner pushes, and connects Neon and Render with the guide. Problems found there are fixed.
- [ ] Run `check_site`, then one real debate. Open it on a phone. Restart the site once and check that the debate is still there.
- [ ] Watch memory, start time and calls for the first days. Record the real numbers in the guide.

## Before the link is shared with anyone
These use free calls, about two debates a day, and can run while Tasks 1 to 3 are built:
1. The complete remote-work debate with working links (planned for 27 Dec, 5:37 am).
2. The NASA rumour again, one recent Indian rumour, and one true claim that sounds false. Every "page read" link opened by hand.
3. The owner reads those results and picks the ones to show as examples.

If the verdicts on the rumours are wrong, the site does not go online until we know why.

## What the owner does (about 30 minutes)
1. Create a repository on GitHub, private if preferred, and push. Private works with Render too.
2. Create a free Neon account and a database, and copy its direct connection address.
3. Create a free Render account, choose "Blueprint", pick the repository, and type in the four secrets.
4. Make a long invite code with the command in the guide, and keep it private.
5. Confirm being 18 or older, as OpenRouter requires of the account holder.

## Costs
Nothing, with the limits above. Optional later: $10 of OpenRouter credit once, for about 80 debates a day in place of 2 (Tavily then becomes the limit), or a paid Render plan so that the site never sleeps (its pages mention "from $7 a month").

## Not in this plan
User accounts, payments, an own domain name, more than one debate at a time, reading screenshots of posts, rating the quality of sources.
