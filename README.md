# Courtroom

**Put a rumour, a decision or a question on trial.**

[![Tests](https://github.com/shaeve/courtroom/actions/workflows/tests.yml/badge.svg)](https://github.com/shaeve/courtroom/actions/workflows/tests.yml)

**[Open the live site](https://courtroom-production.up.railway.app)** (free, no sign-up; everyone shares a small daily allowance, and the first page can take a while if the site was asleep)

![A real trial: "Rs 2,000 notes are still legal tender in India", rated true, with quoted sources](docs/images/website-result.png)

*A real trial from the [accuracy test](docs/ACCURACY_TEST.md), shown in today's design. The same AI model without research called this true claim false.*

Two AI researchers argue opposite sides with evidence from the live web. They answer each other, and an AI judge rules on every point. Code then checks that quoted sources are real and recounts the verdict.

> It summarises the evidence it finds. It can be wrong, so do not rely on it for medical, legal or money decisions.

**Contents:** [Features](#features) | [Use it](#use-it) | [Set it up](#set-it-up-on-your-computer) | [Settings](#settings) | [Common problems](#fix-common-problems) | [How it works](#how-it-works) | [Results](#results) | [Put it online](#put-it-online) | [Limitations](#limitations) | [Full project guide](docs/PROJECT_GUIDE.md)

## Features

- **Two independent researchers.** A PRO and a CON agent each search the web, read pages and list their points. They cannot see each other's work until both are done.
- **Rebuttals and a judge.** Each side answers the other. The judge marks every point as *stands*, *weakened* or *refuted*, and names the side with the stronger case.
- **Sources you can check.** A link counts only if the page was really opened and a quoted passage is on it, word for word.
- **Reviews your own text.** Paste up to 2,000 characters, such as a project description, and each point shows the sentence it relies on. That is a quote, not proof, and a pasted rumour never backs itself.
- **Known rumours are looked up first** on 12 fact-checking and news sites.
- **Honest about doubt.** "Unverifiable" and "tie" are allowed answers. Missing sources, skipped points and a recount that disagrees with the judge are shown.
- **Free by default**, with your own choice of AI service, model and key, also for each agent.
- **Three ways to use it:** website, command line, LangGraph server.

## Use it

1. Open **New** and write a claim, a decision or a question, or paste a text of up to 2,000 characters. Say exactly what you mean, with names, places and dates.
2. Choose **Full trial**, or only one side's points, and press **Start the trial**. It usually takes one to a few minutes, and you can close the page meanwhile.
3. Read the verdict, then the points of both sides. Open the quoted pages before you rely on a point.

| Start a trial | Watch it run |
|---|---|
| ![The start page](docs/images/website-start.png) | ![The steps of a running trial](docs/images/website-live.png) |

| Label on a point | What it means |
|---|---|
| Supports this | The page was opened, and the quoted passage is on it word for word. An AI judged that it fits |
| Related page | About something similar, but no proof |
| Search result only | The page was not read, for example because it could not be opened |
| From the pasted text | A quote from your own text. Nobody checked whether it is true |
| No supporting source | Treat the point as an opinion |
| Stands, Weakened, Refuted | The judge's ruling on the point |

The percentage is the judge's confidence in its own verdict, not the chance that it is right. The site's **Guide** page explains the rest.

## Set it up on your computer

You need [Python](https://www.python.org/downloads/) 3.12 to 3.14, [Git](https://git-scm.com/downloads) and a free [OpenRouter key](https://openrouter.ai/settings/keys). A free [Tavily key](https://app.tavily.com) makes the search much better.

**1. Get the code**

```bash
git clone https://github.com/shaeve/courtroom.git
cd courtroom
```

**2. Make a virtual environment and turn it on**

```bash
python -m venv .venv
```

| System | Command to turn it on |
|---|---|
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| Windows (Command Prompt) | `.venv\Scripts\activate.bat` |
| macOS or Linux | `source .venv/bin/activate` |

**3. Install the packages**

```bash
pip install -r requirements.txt
```

**4. Add your keys.** Copy `.env.example` to a new file named `.env`, and write your keys after `OPENROUTER_API_KEY=` and `TAVILY_API_KEY=`. Git ignores `.env`, so the keys stay on your computer.

**5. Start the website**

```bash
python -m web
```

Open <http://127.0.0.1:8000>. To look at the pages first, without keys or AI calls, run `python -m scripts.demo_site` and open <http://127.0.0.1:8123>.

### Other ways to run it

```bash
python main.py "Is it true that drinking hot water cures the flu?" --depth quick --rounds 1 --out reports/report.md
python main.py "Should I learn Python before JavaScript?" --mode pros     # one side only
python main.py "Pineapple belongs on pizza" --review                     # approve or edit the topic first
```

| Flag | Meaning |
|---|---|
| `--mode both\|pros\|cons` | Full debate with judge (default), or a one-sided detailed chart (up to 15 points) |
| `--depth quick\|standard\|deep` | Model replies (4 / 10 / 24) and tool uses (8 / 16 / 30) per researcher, and points per list (5 / 8 / 12) |
| `--rounds N` | Max rebuttal rounds (default 2); the moderator can stop earlier |
| `--review` | Human-in-the-loop: approve, edit or abort the framed proposition |
| `--out file.md` | Save the Markdown report (missing folders are created; `reports/` is ignored by git) |

Topic types are handled automatically. For a **claim** (fake-news check), PRO argues "the claim is TRUE", CON argues "FALSE or misleading", and the verdict includes a rating (true / mostly true / mixed / mostly false / false / unverifiable). For **decisions** and **open** topics, PRO is in favour and CON is against.

It also runs as a LangGraph server with a visual interface: [docs/LANGGRAPH_SERVER.md](docs/LANGGRAPH_SERVER.md).

## Settings

### Choose the AI model

The default is a free model on OpenRouter, `nvidia/nemotron-3.5-super-vl:free`, because it passed our checks and finished real debates ([what happened](docs/FIRST_REAL_RUNS.md)). To use another one, change two lines in `.env`: `DEBATE_MODEL` (as `source:model`, for example `anthropic:claude-sonnet-5-5`) and that source's key.

| Source | `DEBATE_MODEL` starts with | Key setting | Run for real? |
|---|---|---|---|
| OpenRouter | `openrouter:` | `OPENROUTER_API_KEY` | Yes, the default model |
| Groq | `groq:` | `GROQ_API_KEY` | Not yet |
| Google Gemini | `google_genai:` | `GOOGLE_API_KEY` | Yes, `gemini-3.5-flash-lite`. Google says it uses what is sent on its free tier to improve its products |
| Claude | `anthropic:` | `ANTHROPIC_API_KEY` | Not yet |
| ChatGPT | `openai:` | `OPENAI_API_KEY` | Not yet |

"Not yet" means tested only against a fake service on this computer. If the main model is too slow, too busy or its free calls are used up, `DEBATE_BACKUP_MODEL` takes over, if you set one. In the middle of a debate it goes on from the step that failed and keeps the finished points, and the result names both models.

One model plays every role by default. Give an agent its own with `DEBATE_PRO_MODEL`, `DEBATE_CON_MODEL`, `DEBATE_JUDGE_MODEL` or `DEBATE_MODERATOR_MODEL`. The most useful change is a different judge, because a model may favour arguments written in its own style. Keep PRO and CON on the same model: if one side has a stronger model, it can win on skill and not on evidence.

Models differ a lot, so check one before relying on it; this makes at most 6 calls per model:

```bash
python scripts/check_model.py source:model
```

If only one answer format works, set `DEBATE_STRUCTURED_METHOD` to it. OpenRouter's free allowance was 50 calls a day when checked on 25 Dec 2026. A `--depth quick --rounds 1` debate needs up to 28, plus at most 6 spare calls for retries when the model is busy. That limit of 34 is enforced in code, and every run prints how many calls it used.

### Other settings

| Setting | Meaning | If not set |
|---|---|---|
| `TAVILY_API_KEY` | Much better search | DuckDuckGo |
| `DEBATE_BACKUP_MODEL` | Takes over when the main model is too slow, busy or used up, also in the middle of a debate | No backup |
| `DEBATE_MAX_ROUNDS` | Most rebuttal rounds on the command line | 2 |
| `DAILY_CALL_LIMIT` | Model calls a day for the website, on your key | 50 |
| `DATABASE_URL` | Where the website saves trials | `website.db` |

[.env.example](.env.example) lists them all.

### Limits of the website

Three trials at once, with up to 10 more waiting in line. Each has `quick` depth with one rebuttal round and 10 minutes at most. All of them together share `DAILY_CALL_LIMIT` model calls a day on the owner's key; set it no higher than your real allowance. Then `DEBATE_BACKUP_MODEL` takes over, if it is set. Visitors can use their own key: it stays in their browser tab and is never saved by the site. Trials are kept for 30 days, and anyone with a trial's link can read it. The code calls a trial a "debate".

## Fix common problems

| Problem | Fix |
|---|---|
| An error names a key, such as `OPENROUTER_API_KEY` | Check that line in `.env`, then start the program again |
| "Today's free trials are used up" | OpenRouter's free calls come back at 00:00 UTC (5:30 am in India). Or use your own key in Settings |
| The model is busy | Wait a few minutes, or set `DEBATE_BACKUP_MODEL` |
| Few or no sources | Set `TAVILY_API_KEY` |
| The model's answers cannot be read | Run `python scripts/check_model.py source:model`, and set `DEBATE_STRUCTURED_METHOD` to the format that works |
| PowerShell refuses to turn on the environment | Use the Command Prompt line instead |
| Port 8000 is taken | Set `PORT` to another number |

## How it works

```mermaid
flowchart TD
    T([Your topic]) --> M[Moderator<br/>writes one clear statement]
    M -->|claim| F[Look up published<br/>fact-checks]
    M -->|decision or question| P & C
    F --> P[PRO researcher<br/>searches, reads pages]
    F --> C[CON researcher<br/>searches, reads pages]
    P --> K[Check: is the quote<br/>really on the page?]
    C --> K
    K --> R[Both sides rebut]
    R --> G{Another round<br/>useful?}
    G -->|yes| R
    G -->|no| J[Judge rules<br/>on every point]
    J --> V([Verdict, recounted by code])
```

Built with LangGraph and LangChain (agents), FastAPI (website), SQLite or Postgres (saved trials), and plain HTML, CSS and JavaScript. Each researcher is an agent that decides for itself what to search and read, within limits set in code:

```mermaid
flowchart LR
    A[AI model] -->|asks for a tool| B[web_search<br/>fetch_page<br/>calculator]
    B -->|result| A
    A -->|done| D([Its findings])
    B -->|budget used up| E[Must answer now] --> D
```

The [project guide](docs/PROJECT_GUIDE.md#7-architecture) has the detailed architecture: every step, the data flow, and what happens when something fails.

### Why it was built this way

| Decision | Reason |
|---|---|
| Two separate researchers | One researcher would give both sides the same view |
| Code looks up every quoted passage | A model can invent a quote; a text search cannot |
| The moderator checks the links, not the side | A side may defend the links it chose |
| Code recounts the verdict | Models are unreliable at counting. A disagreement is shown, not hidden |
| Fixed limits on rounds, tools and model calls | A run can never go on, or cost, without end |
| Web pages are treated as untrusted | A page may contain instructions. Private network addresses are blocked too |

### The files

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
web/jobs.py             Three debates at once and a waiting line, saved step by step
web/store.py            Saved debates and the daily allowance (SQLite or Postgres)
web/limits.py           Request size, browser security headers, unexpected errors
web/static/             The pages: plain HTML, CSS and JavaScript, no packages
scripts/demo_site.py         The website with a pretend AI
scripts/check_model.py       Tries a model with a few calls before a full debate
scripts/score_claims.py      Scores verdicts against ten claims with published answers
scripts/make_test_report.py  Runs the tests and rewrites docs/TEST_REPORT.md
evaluation/             The ten claims, their results, and one trial recorded step by step
docs/PROJECT_GUIDE.md   The whole project explained, from the basics to every decision
tests/                  Offline tests using a scripted fake chat model
```

## Results

Ten claims with published answers, chosen and fixed before testing, one run each on Gemini 3.5 Flash Lite:

| | Right | Unsure | Wrong |
|---|---|---|---|
| **Courtroom** | **8** | 2 | **0** |
| The same model without research | 6 | 1 | 3 |

**Ten claims are too few for an accuracy percentage:** the 95% range is about 49% to 94%. For 7 of the 10, the published answer's own page was among the sources. Details: [docs/ACCURACY_TEST.md](docs/ACCURACY_TEST.md).

### How the results improved

| Problem seen in a real run | Change | After it |
|---|---|---|
| No page was opened: 0 of 10 points had a verified source | Half of each agent's tools are kept for reading | 2 of 6 points verified in the next run |
| Links were lost: 0 of 10 points | The model gets a list of the pages it opened, and is asked once more | 7 of 7 points linked |
| A real link was about something else | A supporting passage must be found on the page | 10 of 11 kept links clearly fit |

These are different topics and small samples, so they show that the faults were fixed, not how much better the verdicts became.

## Tests

```bash
python -m pytest -q
```

The tests run the real graph with a scripted chat model and fake tools, so they need no API key or network. They cover the tool-calling loop and budget, two-level source evidence (verified / search only), parallel fan-out and join, the round gate and hard cap, both one-sided modes, human-review resume and abort, the majority tally, judge coverage and its retry, malformed tool input, and the SSRF guard. They do not test a real LLM, real search results or live pages.

Latest results, test by test: [docs/TEST_REPORT.md](docs/TEST_REPORT.md). `python scripts/make_test_report.py` reruns the tests and rewrites it.

## Put it online

The live site runs on Railway from the `Dockerfile`, with its database at Neon. GitHub runs all tests, also against a real Postgres, on every push. [docs/GOING_ONLINE.md](docs/GOING_ONLINE.md) has every step for a site of your own.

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

- **It can be wrong.** Do not rely on it for medical, legal or money decisions.
- **Accuracy is barely measured.** In one test of ten claims with published answers, 8 came out right, 2 unsure and none wrong; the same model without research got 6 right and 3 wrong ([details and limits](docs/ACCURACY_TEST.md)). That is too few for a percentage, it was one model, and most of the claims had already been fact-checked.
- Web search uses Tavily if you set its free key, otherwise DuckDuckGo via `ddgs`, which finds far fewer fact-checks. Results are unranked by source quality. The agents are prompted to prefer primary sources and fact-checkers, but the judge can only assess what the research found.
- A debate with only two sides cannot capture every nuance; treat the verdict as a structured summary of the evidence, not ground truth.
- `MemorySaver` is in-memory. Swap in `SqliteSaver` / `PostgresSaver` (via `build_graph(checkpointer=...)`) for resumable debates.
- The judge is too sure of itself: it gave 85% and 90% confidence to its two misses. Both were half-true claims.
- Sources are not ranked, so a company blog can count like a medical journal.
- Three trials run at once, and there is no limit for each visitor, so one person can fill the places and the line. A restart ends the trials in line.
- Scale per-agent budgets with `--depth`; `deep` can make dozens of LLM and tool calls per run.

## Documents

| Document | Content |
|---|---|
| [Project guide](docs/PROJECT_GUIDE.md) | Everything, from the basics to every decision |
| [Accuracy test](docs/ACCURACY_TEST.md) | The ten claims in full |
| [First real runs](docs/FIRST_REAL_RUNS.md) | What happened, including what went wrong |
| [Test report](docs/TEST_REPORT.md) | Every automatic test |
| [Going online](docs/GOING_ONLINE.md) | Hosting, step by step |
| [LangGraph server](docs/LANGGRAPH_SERVER.md) | Running it with LangGraph's own server and Studio |
| [Study guide](docs/STUDY_GUIDE.md) | A shorter guide, closer to the code |
| [Plans](docs/plans/) | The design and the work plans, as written at the time |

## Licence

[MIT](LICENSE): you may use, change and share this project if you keep the licence text. The passages quoted from web pages in `evaluation/` and `docs/` belong to their publishers.
