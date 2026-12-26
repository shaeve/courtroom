# Courtroom

**Put a rumour, a decision or a question on trial.** Two AI researchers argue opposite sides with evidence from the live web, and an AI judge rules on every point. It is a multi-agent debate system built on LangGraph, with a website and a command line.

![The start page](docs/images/website-start.png)

Give it anything: an idea you are struggling to decide on, a rumour or possible fake news, a research question, or a just-for-fun topic.

- A **PRO agent** and a **CON agent** each research the live web **independently** (search, then read full pages) and list their points with sources.
- They then **rebut** each other, fact-checking with tools.
- An **LLM judge** is asked to rule on every single point (stands / weakened / refuted) and **declares which side is in the majority**. A deterministic tally computed in code is shown next to the judge's call.
- Want depth on one side only? `--mode pros` or `--mode cons` skips the debate and produces a longer, detailed one-sided chart.

## Quick start

```bash
pip install -r requirements.txt
cp .env.example .env        # add OPENROUTER_API_KEY: the default model is free

# Full debate + judge
python main.py "Is it true that drinking hot water cures the flu?" --out reports/report.md

# Long, detailed charts for one side only
python main.py "Should I start a drone-based thermal inspection startup?" --mode pros --depth deep --out reports/pros.md
python main.py "Should I start a drone-based thermal inspection startup?" --mode cons --depth deep --out reports/cons.md

# Pause after the moderator frames the topic so you can approve or edit it
python main.py "Pineapple belongs on pizza" --review
```

| Flag | Meaning |
|---|---|
| `--mode both\|pros\|cons` | Full debate with judge (default), or a one-sided detailed chart (15+ points) |
| `--depth quick\|standard\|deep` | Model replies (4 / 10 / 24) and tool uses (8 / 16 / 30) per researcher, and points per list (5 / 8 / 12) |
| `--rounds N` | Max rebuttal rounds (default 2); the moderator can stop earlier |
| `--review` | Human-in-the-loop: approve, edit or abort the framed proposition |
| `--out file.md` | Save the Markdown report (missing folders are created; `reports/` is ignored by git) |

Topic types are handled automatically. For a **claim** (fake-news check), PRO argues "the claim is TRUE", CON argues "FALSE or misleading", and the verdict includes a rating (true / mostly true / mixed / mostly false / false / unverifiable). For **decisions** and **open** topics, PRO is in favour and CON is against.

## Choose the AI model

The default is a free model on OpenRouter, `nvidia/nemotron-3.5-super-vl:free`, because it passed our checks and finished real debates ([what happened](docs/FIRST_REAL_RUNS.md)). To use another one, change two lines in `.env`: `DEBATE_MODEL` (as `source:model`, for example `anthropic:claude-sonnet-5-5`) and that source's key.

| Source | `DEBATE_MODEL` starts with | Key setting | Run for real? |
|---|---|---|---|
| OpenRouter | `openrouter:` | `OPENROUTER_API_KEY` | Yes, the default model |
| Groq | `groq:` | `GROQ_API_KEY` | Not yet |
| Google Gemini | `google_genai:` | `GOOGLE_API_KEY` | Yes, `gemini-3.5-flash-lite`. Google says it uses what is sent on its free tier to improve its products |
| Claude | `anthropic:` | `ANTHROPIC_API_KEY` | Not yet |
| ChatGPT | `openai:` | `OPENAI_API_KEY` | Not yet |

"Not yet" means tested only against a fake service on this computer. If the main model is too busy, or its free calls are used up, when a debate starts, `DEBATE_BACKUP_MODEL` plays every role, if you set one. A debate never changes models halfway.

One model plays every role by default. Give an agent its own with `DEBATE_PRO_MODEL`, `DEBATE_CON_MODEL`, `DEBATE_JUDGE_MODEL` or `DEBATE_MODERATOR_MODEL`. The most useful change is a different judge, because a model may favour arguments written in its own style. Keep PRO and CON on the same model: if one side has a stronger model, it can win on skill and not on evidence.

Models differ a lot, so check one before relying on it; this makes at most 6 calls per model:

```bash
python scripts/check_model.py source:model
```

If only one answer format works, set `DEBATE_STRUCTURED_METHOD` to it. OpenRouter's free allowance was 50 calls a day when checked on 25 Dec 2026. A `--depth quick --rounds 1` debate needs up to 28, plus at most 6 spare calls for retries when the model is busy. That limit of 34 is enforced in code, and every run prints how many calls it used.

## Run the website

```bash
python -m web            # then open http://127.0.0.1:8000
```

No login or code: anyone who can open the site can start a trial (a debate, in the code), on the free default model until the day's calls are used up, or on their own key. Anyone with a trial's private link can read it.

![The result of a real debate about a viral claim](docs/images/website-result.png)

*A real result, on Gemini. It was saved before pages were checked for support, so its links say "Page read"; new ones say "Supports this" and quote the page.*

- **Pages:** start a trial, watch it live, read the result, saved trials, Settings, and a Guide that explains how to use the site, what each label means and what it can't do. Light and dark, phone and computer.
- **Settings:** a visitor can use their own source, model and key, and a different model for each agent. The key stays in their browser tab, is sent only for a test or their own debates, and is never saved by the site.
- **Limits, enforced on the server:** one debate at a time, `quick` depth with one rebuttal round, 10 minutes, and `DAILY_CALL_LIMIT` model calls a day on your key (default 50). A full debate reserves 34 calls and gives back what it does not use, so 50 calls allow at least one. After that, new debates run on `DEBATE_BACKUP_MODEL` if it is set, until that service refuses; the site itself does not count or limit those calls.
- **Storage:** debates are saved in `website.db` for 30 days. Set `DATABASE_URL` for Postgres.
- **Not online yet.** It is ready for free hosting on Render and Neon: [docs/GOING_ONLINE.md](docs/GOING_ONLINE.md) has every step. The tests also pass on Linux and with a real Postgres, but no host has run it yet.

To look at the pages without using any AI calls, run `python -m scripts.demo_site`.

## Run it as a local server

`langgraph.json` and `debate/server.py` let a LangGraph server run the graph, with a visual interface (Studio) and an API. Use a **Python 3.12 or 3.13** virtual environment. Python 3.15 does not work yet: the server needs `grpcio-tools` 1.81.1, which has no ready-made Windows build for it. (3.14 passed the same offline checks, but LangGraph does not list it as supported.)

```bash
python -m venv .venv                  # "python" must be 3.12 or 3.13: check with python --version
.venv\Scripts\activate                # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt "langgraph-cli[inmem]"
langgraph dev
```

| Graph | What it does |
|---|---|
| `debate` | Runs start to finish. Input: `question`, optional `mode` and `max_rounds` |
| `debate_review` | The same, but pauses for you to approve, edit or abort the proposition |

A run needs only `{"question": "..."}`. The defaults match the CLI: full debate, `standard` depth, 2 rounds. Four things differ from the CLI:

- **Depth is fixed per server, not per run.** Set `DEBATE_DEPTH` (`quick`, `standard` or `deep`) before starting it. This stops a caller from choosing the most expensive setting.
- **Rounds are capped.** A caller can ask for fewer than `DEBATE_MAX_ROUNDS`, never more.
- **Review is a separate graph.** Use `debate_review` instead of `--review`. Resume with a new proposition as text, `true` to approve, or `false` to abort.
- **Output is the raw debate state.** The Markdown report is CLI only.

The server starts without an API key; the key is needed only when a run begins. The same files are meant for LangSmith hosting, which has not been tried. There, set API keys as secrets in the host's settings. The project adds no login or spending limit of its own, so do not expose the server publicly without both.

### What the local server sends out

Checked with langgraph-cli 0.5.2 and langgraph-api 0.20.7 by logging every outside connection:

| Destination | When | Turn it off |
|---|---|---|
| LangSmith (traces, including your topics and the debate text) | Only if tracing is on. **If `LANGSMITH_API_KEY` is set, the server turns tracing on by itself** | `LANGSMITH_TRACING=false` |
| LangGraph CLI usage analytics (OS, Python and CLI version, command name) | At every start, by default | `LANGGRAPH_CLI_NO_ANALYTICS=1` |
| PyPI (version check) | At every start, by default | `LANGGRAPH_NO_VERSION_CHECK=true` |

Set these in the terminal before starting the server, not in `.env`, which is read too late for some of them. In PowerShell:

```powershell
$env:LANGSMITH_TRACING = "false"
$env:LANGGRAPH_CLI_NO_ANALYTICS = "1"
$env:LANGGRAPH_NO_VERSION_CHECK = "true"
langgraph dev
```

`langgraph dev` also opens Studio, a web page hosted at smith.langchain.com that talks to your local server from your browser. Add `--no-browser` to use only the API. Your model provider and web searches are still contacted during real runs.

## How it works

```mermaid
flowchart TD
    S([START]) --> F[frame<br/>moderator: classify topic,<br/>write proposition + search queries]
    F --> H{--review?}
    H -->|yes| A[approve_plan<br/>interrupt: human approves/edits/aborts]
    H -->|no| K{claim?}
    A --> K
    K -->|yes| FC[fact_check<br/>look the claim up on<br/>fact-checking sites]
    K -->|no| R{mode}
    FC --> R
    R -->|both| PR[pro_research<br/>tool-calling agent]
    R -->|both| CR[con_research<br/>tool-calling agent]
    R -->|pros| PR
    R -->|cons| CR
    PR -->|pros / cons mode| E([END: one-sided chart])
    CR -->|pros / cons mode| E
    PR -->|both| L[lists_ready]
    CR -->|both| L
    L --> PB[pro_rebut<br/>fact-checks with tools]
    L --> CB[con_rebut<br/>fact-checks with tools]
    PB --> G[gate<br/>moderator: continue or stop?]
    CB --> G
    G -->|continue| PB
    G -->|continue| CB
    G -->|stop| J[judge<br/>structured Verdict with a ruling per point]
    J --> E2([END])
```

Each research agent is its own LangGraph subgraph:

```
agent --(tool_calls?)--> tools (web_search / fetch_page / calculator) --(budget left)--> agent ... --> final answer
                           \--(budget used up)--> finalize (forced plain-text answer)
```

### Design decisions

- **Independent research.** PRO and CON never see each other's evidence until the rebuttal phase, so neither is anchored by the other. They run in parallel (fan-out) and the gate waits for both (join).
- **Structured everywhere it matters.** Moderator plan, point lists, gate decision and verdict are Pydantic schemas via `with_structured_output`, not free text parsing. Claude models use the JSON-schema method, and a reply that does not fit the schema is retried once.
- **No invented sources.** After extraction, a cited URL is kept only if `fetch_page` really read that page. URLs that only appeared in search results are listed separately as `search only`, and any other URL (invented, failed to load, or just linked inside a page) is dropped. Then one more model call copies a passage from each cited page that supports the point. Code looks it up on the page, word for word: without a real passage the link is removed, and a page that is only related is labelled so. If this check fails, the links stay and say `not checked`. The judge and the reader see the passage. Points left without a verified source are shown as `unverified`. The passage is certain to be on the page; that it fits the point is an AI's judgement.
- **Majority is auditable.** The judge is asked to rule on every point with a weight, and code checks that it did: missing points trigger one retry, and if any are still missing the report carries an "Incomplete verdict" warning. `compute_tally` counts surviving points and weighted score in plain code, ignores rulings that match no real point, and reports how many points went unruled. It checks the judge's arithmetic and coverage, not its judgement. If it disagrees with the judge's declared winner, the report says so instead of hiding it.
- **Known rumours are looked up first.** For a claim, code searches fact-checking sites before the research and gives both sides and the judge what they published.
- **Bounded loops.** A hard limit on model calls per CLI debate, per-agent budgets for model turns and tool uses (if an agent asks for more calls at once than it has left, only the ones that fit run, and the report credits only tools that ran and succeeded), a hard round cap, and an LLM gate that stops early when both sides repeat themselves.
- **Untrusted web content.** Tool output is wrapped as data, prompts tell agents never to follow instructions found in pages, and `fetch_page` blocks non-http(s) URLs and private/loopback/link-local addresses (including on redirects).

## Project layout

```
main.py                 CLI
langgraph.json          Config for LangGraph servers
debate/server.py        Hosting entry point: graph factories for `langgraph dev` / LangSmith
debate/graph.py         StateGraph: nodes, parallel fan-out/join, conditional routing, interrupt, checkpointing
debate/agents.py        Reusable tool-calling agent subgraph (ToolNode + budget) and URL verification
debate/tools.py         web_search, fetch_page, calculator
debate/web.py           Search (Tavily, else DuckDuckGo) and page reading (Firecrawl, plain HTTP, Tavily), SSRF-guarded
debate/factcheck.py     Looks a claim up on known fact-checking sites
debate/runner.py        Runs one debate: call limit and backup model
debate/providers.py     The five AI sources
debate/retry.py         Short waits and retries when a model is busy
debate/schemas.py       Pydantic models: DebatePlan, Point, Ruling, Verdict, Tally
debate/state.py         TypedDict state with additive reducers for parallel writes
debate/prompts.py       Role prompts
debate/report.py        Markdown report renderer
web/app.py              The website's API and pages
web/jobs.py             One background debate at a time, saved step by step
web/store.py            Saved debates and the daily allowance (SQLite or Postgres)
web/limits.py           Request size, browser security headers, unexpected errors
web/static/             The pages: plain HTML, CSS and JavaScript, no packages
scripts/demo_site.py         The website with a pretend AI
scripts/check_model.py       Tries a model with a few calls before a full debate
scripts/score_claims.py      Scores verdicts against ten claims with published answers
scripts/make_test_report.py  Runs the tests and rewrites docs/TEST_REPORT.md
evaluation/             The ten claims and their results
tests/                  Offline tests using a scripted fake chat model
```

## Tests

```bash
python -m pytest -q
```

The tests run the real graph with a scripted chat model and fake tools, so they need no API key or network. They cover the tool-calling loop and budget, two-level source evidence (verified / search only), parallel fan-out and join, the round gate and hard cap, both one-sided modes, human-review resume and abort, the majority tally, judge coverage and its retry, malformed tool input, and the SSRF guard. They do not test a real LLM, real search results or live pages.

Latest results, test by test: [docs/TEST_REPORT.md](docs/TEST_REPORT.md). `python scripts/make_test_report.py` reruns the tests and rewrites it.

## Skills demonstrated

| Skill | Where |
|---|---|
| **Agentic AI / tool-calling** | `agents.py`: an LLM autonomously decides when to call `web_search`, `fetch_page`, `calculator`, reads results and decides what to do next |
| **LangGraph** | `graph.py`: `StateGraph`, conditional edges, parallel branches and join edges, subgraphs, reducers, `interrupt` / `Command(resume=...)`, checkpointer, streaming updates |
| **LangChain** | `init_chat_model` (provider-agnostic), `@tool`, `ToolNode`, `with_structured_output`, message types |
| **Multi-step decision chaining** | frame -> research -> rebut -> gate decides whether to continue -> judge |
| **Workflow orchestration** | Multi-agent supervisor-style routing with a moderator, a gate and a judge; bounded loops |
| **LLM-as-a-judge** | Per-point structured rulings plus an independent deterministic tally |
| **Human-in-the-loop** | `--review` pauses the graph and resumes it with the human's decision |
| **Safe tool design** | SSRF guard, prompt-injection framing for web content, sandboxed calculator (AST, no `eval`) |

## Limitations

- **Accuracy is barely measured.** In one test of ten claims with published answers, 8 came out right, 2 unsure and none wrong; the same model without research got 6 right and 3 wrong ([details and limits](docs/ACCURACY_TEST.md)). That is too few for a percentage, it was one model, and most of the claims had already been fact-checked.
- Web search uses Tavily if you set its free key, otherwise DuckDuckGo via `ddgs`, which finds far fewer fact-checks. Results are unranked by source quality. The agents are prompted to prefer primary sources and fact-checkers, but the judge can only assess what the research found.
- A debate with only two sides cannot capture every nuance; treat the verdict as a structured summary of the evidence, not ground truth.
- `MemorySaver` is in-memory. Swap in `SqliteSaver` / `PostgresSaver` (via `build_graph(checkpointer=...)`) for resumable debates.
- Scale per-agent budgets with `--depth`; `deep` can make dozens of LLM and tool calls per run.
