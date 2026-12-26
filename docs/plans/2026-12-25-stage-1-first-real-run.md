# Stage 1: First Real Run Implementation Plan

> A work plan, kept as it was written at the time. The project was still called DebateGraph, and some things were built differently or changed later. [PROJECT_GUIDE.md](../PROJECT_GUIDE.md) describes the project as it is now.

**Goal:** Run real debates from the command line on a free OpenRouter model, fix what breaks, and choose the model for the website.

**Architecture:** OpenRouter plugs into the existing `provider:model` setting. The graph does not change. We add a call counter, a clear error message and a small script that tests a model with a few calls before we spend a whole debate on it.

**Tech Stack:** Python 3.13, LangGraph, LangChain, `langchain-openrouter` 0.3.x, pytest.

**Spec:** `docs/plans/2026-12-25-web-app-design.md` (this plan covers "Build order", stage 1 only)

## Global Constraints

- Follow every rule of the project. Git is local-only: never push, never add a remote.
- Tests need no network, no API key and no real model. Existing 88 tests stay green.
- Never print, log or commit a key. The owner puts `OPENROUTER_API_KEY` in `.env`; do not open or display that file.
- OpenRouter free limit: 20 calls a minute, 50 a day. Never plan more than 50 real calls in one day.
- Every new test function needs a line in `TESTS` in `scripts/make_test_report.py`, or the report script stops.
- Never invent results. Record what really happened, including failures.

## Facts already checked offline (25 Dec 2026, langchain-openrouter 0.3.1)

- `init_chat_model("openrouter:<model>")` returns `ChatOpenRouter`; its `_llm_type` is `openrouter-chat`; `timeout` is in **milliseconds** and defaults to none.
- `max_retries` defaults to 2 (hidden retries for up to 300 seconds). **Corrected during the build:** `max_retries=0` stops retries for 429 only; server errors (5xx) are then retried by the client underneath for up to an hour, so `get_llm` also switches that off.
- Both answer formats work with `ask_structured`: `function_calling` (default, forces a tool) and `json_schema`.
- The package rejects a reply with no `system_fingerprint` field, so a fake server must send one (`null` is fine).
- Worst case, measured against a fake server: 19 calls for a `quick` full debate with 1 round, 11 for a one-sided run. Badly formatted replies can add up to 5 and 2, giving 24 and 13.
- A callback with `on_chat_model_start` counts exactly the requests sent.

## Review Focus

1. **The daily limit runs out mid-debate:** a one-line explanation, not a page of code errors (Task 2).
2. **No key, or a wrong one:** the message names `OPENROUTER_API_KEY` and never shows its value (Task 2).
3. **The model sends a tool request with broken JSON:** the run carries on instead of crashing (Task 1).
4. **The model never answers:** the call gives up after 2 minutes (Task 1).
5. **The free model has been withdrawn:** the check script reports that model as failed and moves to the next (Task 3).

---

### Task 1: Connect OpenRouter

**Files:**
- Modify: `requirements.txt` (`langchain-openrouter>=0.3`), `.env.example`, `debate/config.py`, `debate/agents.py`, `scripts/make_test_report.py` (also add the package to `PACKAGES`)
- Create: `tests/test_openrouter.py`

**Interfaces:**
- Produces: `get_llm(spec: str | None = None) -> BaseChatModel` (same signature), `get_structured_method() -> str | None` in `debate/config.py`, and an `openrouter` pytest fixture in `tests/test_openrouter.py` that yields `(model, replies, requests)` like the `claude` fixture in `tests/test_structured.py`.

- [ ] **Step 1: Set up the project's own environment.** Create `.venv` with Python 3.13 (`.venv/` is already ignored by git), install `requirements.txt`, run the 88 tests. Expected: 88 passed.
- [ ] **Step 2: Write the failing tests**

```python
def test_openrouter_has_no_hidden_retries_and_a_time_limit(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "placeholder")
    a, b = get_llm("openrouter:x/y:free"), get_llm("openrouter:x/z:free")
    assert a.max_retries == 0 and a.request_timeout == 120_000
    assert a.rate_limiter is not None and a.rate_limiter is b.rate_limiter  # one shared speed limit

def test_too_many_requests_is_sent_once(openrouter):          # fake server answers 429
    with pytest.raises(Exception, match="slow down"):
        model.invoke("q")
    assert len(requests) == 1

@pytest.mark.parametrize("method, field", [("function_calling", "tool_choice"), ("json_schema", "response_format")])
def test_answer_format_can_be_chosen(openrouter, monkeypatch, method, field):
    monkeypatch.setenv("DEBATE_STRUCTURED_METHOD", method)
    assert ask_structured(model, GateDecision, ASK) == GateDecision(**GOOD)
    assert field in requests[0]

def test_unknown_answer_format_is_refused(monkeypatch):
    monkeypatch.setenv("DEBATE_STRUCTURED_METHOD", "magic")
    with pytest.raises(ValueError, match="DEBATE_STRUCTURED_METHOD"):
        get_structured_method()

def test_broken_tool_request_does_not_crash_the_agent(openrouter):   # tool call whose arguments are "{not json"
    run = run_agent(build_tool_agent(model, FAKE_TOOLS, 2), "s", "t")
    assert run.tool_calls == 0
```

- [ ] **Step 3: Run them.** `python -m pytest tests/test_openrouter.py -q`. Expected: the settings tests fail (`get_structured_method` does not exist).
- [ ] **Step 4: Implement.**
  - `get_llm`: when the spec starts with `openrouter:`, pass `max_retries=0`, `timeout=120_000` and one module-level `InMemoryRateLimiter` set to 18 calls a minute with `max_bucket_size=1`. Other providers are unchanged.
  - `get_structured_method`: returns `DEBATE_STRUCTURED_METHOD`, or `None` when unset or empty; raises `ValueError` naming the setting for anything except `function_calling` or `json_schema`.
  - `ask_structured`: use that value when set; otherwise keep today's behaviour.
  - `.env.example`: add empty `OPENROUTER_API_KEY=` and a commented `DEBATE_STRUCTURED_METHOD`.
- [ ] **Step 5: Run the whole suite.** Expected: all pass.
- [ ] **Step 6: Commit** "Support OpenRouter models without hidden retries".

---

### Task 2: Count calls and explain failures

**Files:**
- Create: `debate/usage.py`
- Modify: `debate/graph.py` (`run_debate`), `main.py`, `scripts/make_test_report.py`
- Test: `tests/test_cli.py`

**Interfaces:**
- Produces: `class CallCounter(BaseCallbackHandler)` with `count: int`, safe for parallel branches (use a lock); `run_debate(..., callbacks: list | None = None)`.

- [ ] **Step 1: Write the failing tests** (reuse Task 1's fake server for the first)

```python
def test_counter_matches_the_requests_really_sent(openrouter):
    assert counter.count == len(requests) == 19   # quick, 1 round, model always wants tools, judge skips points

def test_cli_reports_calls_used(...):
    assert "Model calls: " in capsys.readouterr().out

def test_cli_explains_a_failed_run(...):          # the model raises RuntimeError("slow down") during research
    assert main.main() == 1
    err = capsys.readouterr().err
    assert "Stopped after" in err and "slow down" in err and "Traceback" not in err

def test_cli_missing_key_names_the_setting(...):  # DEBATE_MODEL=openrouter:x/y:free, no key set
    assert main.main() == 1
    assert "OPENROUTER_API_KEY" in capsys.readouterr().err
```

- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.** Attach the counter through the run config. `main()` prints `Model calls: N` after a run. On an exception it prints `Stopped after N model calls: <error type>: <message>` to stderr and returns 1; with `DEBATE_DEBUG=1` it also prints the full traceback. `Ctrl+C` keeps its normal behaviour.
- [ ] **Step 4: Run the whole suite.** Expected: all pass.
- [ ] **Step 5: Commit** "Show model calls used and explain failed runs".

---

### Task 3: A cheap check for each candidate model

**Files:**
- Create: `scripts/check_model.py`, `tests/test_check_model.py`
- Modify: `scripts/make_test_report.py`, `README.md` (one short paragraph)

**Interfaces:**
- Consumes: `get_llm`, `ask_structured`, `build_tool_agent`, `run_agent`, `CallCounter`.
- Produces: `check_model(llm: BaseChatModel) -> dict` with keys `tools: bool`, `function_calling: bool`, `json_schema: bool`, `calls: int`, `errors: list[str]`; command `python scripts/check_model.py <spec> [<spec> ...]`.

What it checks: (a) the model calls the real `calculator` tool for a sum and then writes an answer, with a budget of 1; (b) it fills the `Verdict` schema, our hardest one, for a tiny made-up debate of two points, once per answer format. At most 6 calls per model.

- [ ] **Step 1: Write the failing tests**

```python
def test_check_reports_a_working_model():      # scripted model
    r = check_model(good); assert r["tools"] and r["function_calling"] and r["json_schema"]
    assert r["calls"] <= 6 and r["errors"] == []

def test_check_reports_failures_without_stopping():   # the model raises on every call
    r = check_model(broken); assert not (r["tools"] or r["function_calling"] or r["json_schema"])
    assert len(r["errors"]) == 3
```

- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.** Print one table row per model. A model that cannot even be created counts as failed and the next one is tried.
- [ ] **Step 4: Run the whole suite.** Expected: all pass.
- [ ] **Step 5: Commit** "Add a script that checks a model before a full debate".

---

### Task 4: Real runs (needs the owner's key)

**Files:**
- Create: `docs/FIRST_REAL_RUNS.md`
- Reports go to `reports/`, which git ignores.

**Before starting:** check that `.env` exists, is ignored by git (`git check-ignore .env`) and that a key is set, by asking Python for yes or no. Never display it. Set `LANGSMITH_TRACING=false`.

- [ ] **Step 1 (day 1, up to 18 calls): check three models.** `z-ai/glm-5.3:free`, `nvidia/nemotron-3.5-super-vl:free`, `prime-intellect/intellect-4:free`. All three advertise tool calls and structured answers. If one is gone, pick another from https://openrouter.ai/api/v1/models that advertises both. If OpenRouter refuses because of data settings, stop and tell the owner which account setting it names; the owner decides.
- [ ] **Step 2 (day 1, up to 24 calls): first debate** with the best model.
  `python main.py "Is it true that drinking hot water cures the flu?" --depth quick --rounds 1 --out reports/r1.md`
- [ ] **Step 3: Read the report critically.** Do both sides have points? Are sources labelled correctly, and do two of them open and relate to the point? Did the judge rule on every point? How many calls and minutes? Write it down, good or bad.
- [ ] **Step 4: Fix each bug separately.** First a failing offline test that reproduces it, then the smallest fix, then the whole suite, then a commit. If a fix needs a change to the graph or the schemas, stop and ask the owner.
- [ ] **Step 5 (day 2, up to 48 calls): two more debates**, same options: "Should I start a drone inspection startup?" and "Is remote work better for new graduates?"

If a day's calls run out, stop and continue the next day. Do not create extra accounts or keys.

---

### Task 5: Decide and record

**Files:**
- Modify: `docs/FIRST_REAL_RUNS.md`, `.env.example`, the list of known gaps, `README.md`, `docs/DebateGraph_Study_Guide.md` (honesty note, 6.3 item 1, Q37), `docs/DebateGraph_Test_Report.md` (by script only)

- [ ] **Step 1: Write the result** in `docs/FIRST_REAL_RUNS.md`: models tried, date, calls, minutes, every bug and fix, and what is still weak. No accuracy claim: three debates prove nothing about accuracy.
- [ ] **Step 2: Decide.** Go ahead if one model completed all three debates with points on both sides and a complete verdict in at least two. Otherwise tell the owner and offer: other free models, about $10 of OpenRouter credit, or a paid model.
- [ ] **Step 3: Update the statements that are no longer true** ("never run with a real model"), saying exactly what was run.
- [ ] **Step 4:** Commit, run `python scripts/make_test_report.py`, commit the report.

## Not in this stage
The daily limit, retries, Tavily and safer page fetching (stage 2); the web service, website and deployment (stages 3 to 5).
