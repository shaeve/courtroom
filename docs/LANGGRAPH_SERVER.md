# Running Courtroom as a local LangGraph server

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

## What the local server sends out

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
