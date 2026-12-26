# Stage 2: Better Research, Any Model, No Surprise Failures - Implementation Plan

> A work plan, kept as it was written at the time. The project was still called DebateGraph, and some things were built differently or changed later. [PROJECT_GUIDE.md](../PROJECT_GUIDE.md) describes the project as it is now.

**Goal:** A rumour gets checked against published fact-checks and pages that were really read, on any supported AI source, and a busy free model no longer ends the run.

**Architecture:** Web access moves out of `tools.py` into `debate/web.py` (search and page reading, each with a fallback). A new `fact_check` graph step reads published fact-checks once, in code, and gives them to both sides. A new `debate/runner.py` owns retries' call limit and the backup model, and is used by the CLI now and the web service in stage 3.

**Tech Stack:** Python 3.12-3.14, LangGraph, LangChain, httpx, Tavily REST API (no extra package), `langchain-groq`, `langchain-google-genai`.

**Spec:** `docs/plans/2026-12-25-web-app-design.md`

## Before starting
Stage 1 must be closed: debate 3 run, decision recorded in `docs/FIRST_REAL_RUNS.md`. Work on a new branch `stage-2-research-and-models`, created from the stage 1 branch.

## Where this plan changes the design (needs the owner's yes)

| Design said | Plan does | Why |
|---|---|---|
| Fact-checks through Google's API, with a Google key | Tavily, limited to a list of fact-check sites | One key instead of two. Google's pages do not state cost or limits, and its general API terms restrict storing and displaying results |
| Daily call limit in stage 2 | A limit per debate now; the daily total in stage 3 | The daily total needs the database, which arrives in stage 3 |
| Settings for keys | Code support now, the Settings page in stage 4 | As already ordered in the design |

## Facts this plan relies on (checked 25 Dec 2026)
- Tavily free plan: 1,000 credits a month, no card, 100 requests a minute. Basic search 1 credit. Extract 1 credit per 5 pages read; failed pages are free. Bad key 401; limit reached 429, 432 or 433.
- `POST https://api.tavily.com/search`, `POST https://api.tavily.com/extract`, header `Authorization: Bearer <key>`. Search results: `results[].title/url/content`. Extract: `results[].raw_content` and `failed_results[]`, both to be checked even on a 200.
- Tried on this computer: the current search (ddgs) found a fact-check for 1 of 3 known rumours. A httpcore network backend that connects only to a checked address works over HTTPS and blocks localhost. A LangChain callback with `raise_error = True` stops a call before it is sent.
- Gemini's free tier uses submitted data to improve Google's products. Groq's structured-outputs page says they cannot be combined with tools in one request (we never combine them). Groq's free limits for our models could not be confirmed.

## Global Constraints
- Every rule of the project. In particular: tests offline with no keys; tools never raise; web text is wrapped with `_untrusted`; limits live in code; local commits only.
- Worst case stays **24 calls** for `quick`, one round, and **13** one-sided. Retries come out of the same allowance.
- Never print, log or store a key, including a key passed in by a caller.
- At most 50 real free-model calls and 60 Tavily credits a day while building.
- Every new test function gets an entry in `TESTS` in `scripts/make_test_report.py`.

## Review Focus
1. Tavily key present but wrong or used up: the debate continues on the old search and the user is told once. (Task 1)
2. A site's address changes between check and connection. (Task 2)
3. A fact-check page contains instructions aimed at the AI. (Task 3)
4. A caller's own key appears in an error message. (Task 6)
5. The free model fails halfway: the run stops clearly and does not restart from zero on the backup. (Task 5)

---

### Task 1: Tavily search with the current search as backup

**Files:** Create `debate/web.py`, `tests/test_web.py`. Modify `debate/tools.py`, `.env.example`, `tests/conftest.py`.

**Interfaces - Produces:**
- `@dataclass(frozen=True) class Hit: title: str; url: str; text: str`
- `search(query: str, sites: Sequence[str] = (), limit: int = 6) -> list[Hit]` (raises if every engine fails)
- `web_search` keeps its name, arguments and record format.
- Test fixture `web_api`: a loopback server standing in for Tavily, with `requests` and `reply(path, status, json)`.

- [ ] **Step 1: Failing tests**
  - `test_tavily_is_used_when_a_key_is_set`: request goes to `/search` with `Bearer`, `search_depth == "basic"`, `max_results == 6`; hits map from `title/url/content`.
  - `test_sites_limit_the_search`: `sites=("snopes.com",)` sends `include_domains == ["snopes.com"]`; with no key, hits outside those sites (and their subdomains) are removed.
  - `test_a_refused_key_falls_back` for 401, 429, 432, 433, 500 and a reply that is not JSON: the ddgs stand-in answers.
  - `test_both_engines_failing_is_a_normal_tool_error`: `web_search` returns `ok: False` and does not raise.
  - `test_the_tavily_key_is_never_in_tool_output`.
- [ ] **Step 2:** Run `pytest tests/test_web.py -q`. Expected: import error for `debate.web`.
- [ ] **Step 3:** Implement `search`. Timeout 20 s. When Tavily refuses, write one line per run to stderr: `Tavily search is not available (<status>); using the backup search.`
- [ ] **Step 4:** Run the whole suite. Expected: all pass.
- [ ] **Step 5:** Commit `Search with Tavily, falling back to ddgs`.

### Task 2: Safer page reading, with a second reader

**Files:** Modify `debate/web.py`, `debate/tools.py`, `tests/test_web.py`, `tests/test_tools.py`.

**Interfaces - Produces:** `read_page(url: str) -> str` (raises on failure). `validate_public_url` stays importable from `tools.py`.

Order: Firecrawl if its key is set, then plain HTTP, then Tavily Extract if its key is set.

- [ ] **Step 1: Failing tests**
  - `test_connects_only_to_the_address_that_was_checked`: name lookup returns a public address first and `127.0.0.1` second; the loopback server receives no request.
  - `test_private_addresses_are_refused_at_connect_time`, also after a redirect.
  - `test_proxy_settings_cannot_bypass_the_check`: with `HTTP_PROXY` set, the proxy gets no request.
  - `test_a_page_that_refuses_us_is_read_by_the_second_reader` for 403 and for an empty page.
  - `test_login_and_payment_pages_are_not_worked_around`: 401 and 402 fail without a second try.
  - `test_failed_results_in_a_200_reply_count_as_failure`.
- [ ] **Step 2:** Run them. Expected: FAIL (the first shows today's known gap).
- [ ] **Step 3:** Implement `class _CheckedBackend(httpcore.SyncBackend)` overriding `connect_tcp`: look up once, refuse unless every address is global, connect to a checked address. Give `httpx.Client` a transport whose pool uses it, with `trust_env=False`. The host name stays in the request, so HTTPS certificates are still checked.
- [ ] **Step 4:** Whole suite passes. Read `https://example.com` once for real. Expected: "Example Domain".
- [ ] **Step 5:** Commit `Close the DNS-rebinding gap and add a second page reader`. Remove that known gap from the list.

### Task 3: Look up published fact-checks for every claim

**Files:** Create `debate/factcheck.py`, `tests/test_factcheck.py`. Modify `debate/graph.py`, `debate/state.py`, `debate/prompts.py`, `debate/report.py`.

**Interfaces:**
- Consumes: `search`, `read_page`.
- Produces: `FACT_CHECK_SITES: tuple[str, ...]`; `find_fact_checks(claim: str) -> list[dict]` with keys `url`, `title`, `text` (empty if the page could not be read). At most 5 results, at most 2 pages read, 4,000 characters each. Never raises.
- State key `fact_checks: list[dict]` (plain dicts, so `CHECKPOINT_TYPES` is unchanged), reset by `frame`.
- `build_graph(..., fact_checker: Callable[[str], list[dict]] | None = find_fact_checks)`; tests pass a fake.

Sites: snopes.com, politifact.com, factcheck.org, fullfact.org, factcheck.afp.com, reuters.com, apnews.com, leadstories.com, altnews.in, boomlive.in, factly.in, africacheck.org.

Flow: `frame -> (approve_plan) -> fact_check -> research`. It runs only for `kind == "claim"`, uses no AI call and no tool budget, and both sides receive the same text.

- [ ] **Step 1: Failing tests**
  - `test_both_sides_get_the_same_fact_checks`
  - `test_only_claims_are_looked_up`: no lookup for `decision` or `open`.
  - `test_a_fact_check_page_that_was_read_counts_as_verified`; one only seen in results counts as search only.
  - `test_fact_check_text_is_wrapped_as_untrusted`, including text that tries to fake the closing marker.
  - `test_a_failed_lookup_does_not_stop_the_debate`
  - `test_an_edited_proposition_is_the_one_looked_up` (with `--review`)
  - `test_old_fact_checks_do_not_leak_into_the_next_debate` on a reused thread.
  - `test_fact_check_lookup_uses_no_model_calls`: the count is unchanged.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. Prompt note for researchers: `Published fact-checks found for this claim are below. They may be about a different version of the claim: check the date and wording before relying on them.` The report lists titles and links only, under "Published fact-checks found", or says none were found.
- [ ] **Step 4:** Whole suite passes. **Step 5:** Commit `Look up published fact-checks for claims`.

### Task 4: Read more pages with the same number of AI calls

**Files:** Modify `debate/agents.py`, `debate/config.py`, `debate/graph.py`, `debate/prompts.py`, `debate/schemas.py`, `tests/test_budget.py`, `tests/test_judge.py`.

**Interfaces - Produces:** `Depth` gains `research_turns: int`; `build_tool_agent(llm, tools, max_tool_calls, search_limit=None, max_turns=None)`. `None` means `max_tool_calls`, today's behaviour. Every model reply counts as a turn, including unusable and fully refused ones.

| Depth | Turns | Tool uses (was) |
|---|---|---|
| quick | 4 | 8 (4) |
| standard | 10 | 16 (10) |
| deep | 24 | 30 (24) |

- [ ] **Step 1: Failing tests**
  - `test_turns_stop_a_model_that_asks_for_one_page_at_a_time`: quick makes at most 5 calls (4 turns and the final answer).
  - `test_several_pages_can_be_read_in_one_turn`: 8 tool uses in 2 turns all run.
  - `test_worst_case_calls_are_unchanged`: `AlwaysToolsModel` through the whole graph gives 24, and 13 one-sided.
  - `test_a_side_with_no_evidence_lists_no_points`: an empty list goes through rebuttal, judge and report.
  - `test_the_report_shows_the_original_titles`: a ruling titled `X [strength 10/10]` is shown as `X`.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. Researcher prompt: `You have {turns} turns and {budget} tool uses. Ask for several pages in one turn.` Extraction prompt: `If the dossier found no evidence for this side, return an empty list. "No evidence was found" is not a point.` `match_rulings` returns matched rulings with the point's own title.
- [ ] **Step 4:** Whole suite passes. **Step 5:** Commit `Read more pages per AI call`.

### Task 5: Call limit, retries and a backup model

**Files:** Create `debate/runner.py`, `tests/test_runner.py`. Modify `debate/usage.py`, `debate/agents.py`, `debate/config.py`, `main.py`, `.env.example`.

**Interfaces - Produces:**
- `worst_case_calls(depth: str, mode: str, rounds: int) -> int`. Both sides: `2 + 2*(turns+3) + 2*rounds*(rebuttal_tool_calls+1) + 2*(rounds-1) + 4`. One side: `2 + (2*turns+3)`.
- `CallCounter(limit: int | None = None)`, `raise_error = True`; raises `CallLimitReached` before call `limit + 1` is sent.
- `call_model(runnable, messages, config, wait=time.sleep)`: up to 2 retries for 408, 429, 500, 502, 503, 504. Waits for `Retry-After`, otherwise 5 then 15 seconds. Used at all three places that call a model.
- `run(question, *, mode, depth, max_rounds, on_update=None, on_interrupt=None) -> RunResult(state, calls, model)`
- `DEBATE_BACKUP_MODEL` (unset by default: no backup has passed the model check yet).

Rules: never retry when `Retry-After` is over 60 seconds or the message says the daily allowance is used up. Never retry a timeout (it already took 2 minutes). The backup is used only if the first step, framing, fails because the model is busy; the calls already made still count.

- [ ] **Step 1: Failing tests**
  - `test_worst_case_matches_a_real_run` for quick, standard and deep, one-sided and two rounds, measured with `AlwaysToolsModel`.
  - `test_the_call_over_the_limit_is_never_sent` (checked on the loopback server, with both sides running).
  - `test_a_busy_model_is_retried_and_recovers`; `test_it_gives_up_after_two_retries`: exactly 3 requests.
  - `test_a_used_up_daily_allowance_is_not_retried`; `test_a_long_wait_is_not_retried`; `test_a_wrong_key_is_not_retried`.
  - `test_the_backup_takes_over_when_the_main_model_is_busy_at_the_start`
  - `test_a_failure_halfway_does_not_restart_on_the_backup`
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement; `main.py` uses `run` and prints which model answered.
- [ ] **Step 4:** Whole suite passes. **Step 5:** Commit `Limit calls per debate, retry busy models and support a backup`.

### Task 6: Choose the AI source, model and key

**Files:** Create `debate/providers.py`, `tests/test_providers.py`. Modify `debate/config.py`, `debate/errors.py`, `debate/runner.py`, `scripts/check_model.py`, `requirements.txt`, `.env.example`, `README.md`.

**Interfaces - Produces:**
- `SOURCES: dict[str, Source]` for `openrouter`, `groq`, `google_genai`, `anthropic`, `openai`; `Source(label, key_setting, key_url, suggested: tuple[str, ...], tested: bool)`. Only `openrouter` starts as tested. `suggested` stays empty for a source until one of its models has passed the check.
- `get_llm(spec: str | None = None, api_key: str | None = None)`; `run(..., spec=None, api_key=None)`.
- `explain(exc, secrets: Sequence[str] = ())`, same for `hide_keys`.

- [ ] **Step 1: Failing tests** (each real client against a loopback server)
  - `test_every_source_sends_the_callers_key_and_not_the_owners`
  - `test_no_source_retries_behind_our_back`: a 503 gives exactly 1 request before our own retries.
  - `test_a_callers_key_is_hidden_in_errors`
  - `test_a_callers_key_is_not_in_state_or_checkpoints`
  - `test_two_runs_with_different_keys_do_not_mix` (in parallel)
  - `test_a_missing_key_names_the_setting` for every source
  - `test_an_unknown_source_lists_the_known_ones`
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Install and add `langchain-groq` and `langchain-google-genai`. Pass keys as arguments, never through `os.environ`. Import each client only when it is used.
- [ ] **Step 4:** Whole suite passes. Record memory with each client loaded (hosting limit: 512 MB). **Step 5:** Commit `Choose any supported AI source, model and key`.

### Task 7: Real runs and honest records

**Files:** `docs/FIRST_REAL_RUNS.md`, `README.md`, `docs/DebateGraph_Study_Guide.md`, `docs/DebateGraph_Test_Report.md` (by script).

- [ ] **Step 1:** Fact-check lookup for 5 known rumours, with Tavily and without. Record how many were found by each. Uses no AI calls.
- [ ] **Step 2:** Repeat the NASA debate, then run one local or recent rumour and one true claim that sounds false. Spread over days if needed. The true claim matters: a tool that always answers "false" would look good on hoaxes.
- [ ] **Step 3:** Open every page the reports call verified, and record whether it supports its point.
- [ ] **Step 4:** Run `scripts/check_model.py` on Particle 1 and other free models. Set the backup only to one that passes. Test Groq and Gemini only if the owner adds those keys.
- [ ] **Step 5:** Update the documents and known gaps; run `python scripts/make_test_report.py`. Commit.

**Stage 2 is done when:** all tests pass; the repeated NASA debate has verified sources from at least two different sites; no debate used more calls than its limit; and every number in the documents comes from a recorded run.
