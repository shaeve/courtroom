"""A reusable tool-calling agent built from raw LangGraph primitives.

    START -> agent --(tool_calls?)--> tools --(budget left)--> agent -> ... -> END
                                        \\--(budget used up)--> finalize -> END

This is the classic ReAct loop written explicitly (StateGraph + ToolNode +
conditional edges) so the control flow, the tool budget and the final-answer
fallback are all visible and testable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence, TypeVar
from urllib.parse import urlsplit

from langchain_core.exceptions import OutputParserException
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import BaseTool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from pydantic import BaseModel, ValidationError

from debate.config import TESTED_METHODS, VISITOR_FORMAT, get_structured_method
from debate.retry import call_model, check_stop

Schema = TypeVar("Schema", bound=BaseModel)

FINALIZE_NUDGE = (
    "Tool budget reached. Do not call any more tools. "
    "Write your final answer now using what you have."
)

UNUSABLE_NUDGE = (
    "Your last reply could not be used: it was empty, or its tool request was not valid JSON. "
    "Send a valid tool request or write your answer."
)

NOT_RUN = {"ok": False, "urls": [], "ran": False}  # record on calls we refused
SEARCH_LIMIT_REPLY = (
    "Not run: you have used all your searches. The rest of your tool budget is for reading: "
    "use fetch_page on the best results you already have."
)


def _was_run(message: ToolMessage) -> bool:
    return not (isinstance(message.artifact, dict) and message.artifact.get("ran") is False)


def _calls_run(messages: Sequence[BaseMessage]) -> int:
    return sum(isinstance(m, ToolMessage) and _was_run(m) for m in messages)


def _turns_used(messages: Sequence[BaseMessage]) -> int:
    """Every model reply is a turn, useful or not, so a confused model cannot loop or use extra calls."""
    return sum(isinstance(m, AIMessage) or (isinstance(m, HumanMessage) and m.content == UNUSABLE_NUDGE) for m in messages)


def _searches_run(messages: Sequence[BaseMessage]) -> int:
    return sum(isinstance(m, ToolMessage) and m.name == "web_search" and _was_run(m) for m in messages)


def build_tool_agent(llm: BaseChatModel, tools: Sequence[BaseTool], max_tool_calls: int = 4,
                     search_limit: int | None = None, max_turns: int | None = None):
    """Compile a tool-calling agent subgraph with hard caps on tool calls and on model replies.

    If a batch is bigger than the remaining budget, the first calls that fit run and the rest are
    answered with "not run". Every call that runs uses budget, even one that fails. `search_limit`
    caps web_search on its own, so a model cannot spend everything on searching and read nothing.
    `max_turns` caps the model's replies before the forced final answer: each is a paid call, while
    running tools is not, so one turn may ask for several. Default: as many turns as tool calls.
    """
    max_turns = max_tool_calls if max_turns is None else max_turns
    model_with_tools = llm.bind_tools(list(tools))
    tool_node = ToolNode(list(tools))

    def agent(state: MessagesState, config: RunnableConfig):
        try:
            reply = call_model(model_with_tools, state["messages"], config)
        except ValidationError:  # tool arguments that are JSON but not an object
            return {"messages": [HumanMessage(content=UNUSABLE_NUDGE)]}
        if not reply.tool_calls and (reply.invalid_tool_calls or not text_of(reply)):
            return {"messages": [HumanMessage(content=UNUSABLE_NUDGE)]}
        if reply.invalid_tool_calls:  # run the good requests; an unanswered broken one would upset the provider
            reply = reply.model_copy(update={"invalid_tool_calls": []})
        return {"messages": [reply]}

    def run_tools(state: MessagesState, config: RunnableConfig):
        check_stop(config)
        request = state["messages"][-1]
        left = max_tool_calls - _calls_run(state["messages"])
        searches_left = max_tool_calls if search_limit is None else search_limit - _searches_run(state["messages"])
        fits, refused = [], []
        for call in request.tool_calls:
            if call["name"] == "web_search" and searches_left <= 0:
                refused.append((call, SEARCH_LIMIT_REPLY))
            elif len(fits) >= left:
                refused.append((call, "Not run: tool budget reached."))
            else:
                fits.append(call)
                searches_left -= call["name"] == "web_search"
        results = []
        if fits:
            results = tool_node.invoke({"messages": [request.model_copy(update={"tool_calls": fits})]}, config)["messages"]
        # Providers expect an answer to every requested call, including the ones we did not run.
        not_run = [
            ToolMessage(content=reason, tool_call_id=call["id"], name=call["name"], status="error", artifact=NOT_RUN)
            for call, reason in refused
        ]
        return {"messages": results + not_run}

    def finalize(state: MessagesState, config: RunnableConfig):
        messages = list(state["messages"])
        if isinstance(messages[-1], AIMessage):  # a request we never answered (zero budget)
            messages = messages[:-1]
        messages.append(HumanMessage(content=FINALIZE_NUDGE))
        return {"messages": [call_model(llm, plain_text_history(messages), config)]}

    def no_calls_left(state: MessagesState) -> bool:
        return _calls_run(state["messages"]) >= max_tool_calls

    def no_turns_left(state: MessagesState) -> bool:
        return _turns_used(state["messages"]) >= max_turns

    def after_agent(state: MessagesState) -> str:
        last = state["messages"][-1]
        if isinstance(last, HumanMessage):  # the reply was unusable
            return "finalize" if no_turns_left(state) else "agent"
        if not last.tool_calls:
            return END
        return "finalize" if no_calls_left(state) else "tools"

    def after_tools(state: MessagesState) -> str:
        return "finalize" if no_calls_left(state) or no_turns_left(state) else "agent"

    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent)
    graph.add_node("tools", run_tools)
    graph.add_node("finalize", finalize)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", after_agent, {"tools": "tools", "agent": "agent", "finalize": "finalize", END: END})
    graph.add_conditional_edges("tools", after_tools, {"agent": "agent", "finalize": "finalize"})
    graph.add_edge("finalize", END)
    return graph.compile()


def text_of(message: BaseMessage) -> str:
    """Flatten a message's content (string or content blocks) to plain text."""
    content = message.content
    if isinstance(content, str):
        return content.strip()
    parts = []
    for block in content:
        if isinstance(block, str):
            parts.append(block)
        elif isinstance(block, dict) and block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "\n".join(parts).strip()


def structured_method(llm: BaseChatModel) -> str | None:
    """Judged by the model that will answer, because the moderator can be a different one. None = provider default."""
    visitor = VISITOR_FORMAT in (llm.metadata or {})
    chosen = llm.metadata[VISITOR_FORMAT] if visitor else get_structured_method()
    if llm._llm_type == "anthropic-chat":
        return chosen or "json_schema"
    return chosen or TESTED_METHODS.get(getattr(llm, "model_name", None))


def ask_structured(
    llm: BaseChatModel, schema: type[Schema], messages: list[BaseMessage], config: RunnableConfig | None = None,
    method: str | None = None,
) -> Schema:
    """Get a reply as `schema`, retrying once if the reply does not fit it.

    Newer Claude models do not support forced tool calling, LangChain's default for Anthropic, so
    they get a JSON schema instead. Number ranges are only hints to the API and are enforced here
    by Pydantic, which is why a retry is still needed.
    """
    method = method or structured_method(llm)
    options = {"method": method} if method else {}
    model = llm.with_structured_output(schema, **options)

    def attempt(request: list[BaseMessage]) -> Schema:
        reply = call_model(model, request, config)
        if reply is None:
            raise OutputParserException(f"The model returned no {schema.__name__}.")
        return reply

    try:
        return attempt(messages)
    except (OutputParserException, ValidationError) as exc:
        problem = f"Your previous reply did not fit the required format. Answer again and fix this problem:\n{str(exc)[:1000]}"
        return attempt([*messages, HumanMessage(content=problem)])


def plain_text_history(messages: Sequence[BaseMessage]) -> list[BaseMessage]:
    """Rewrite a tool-calling history as plain text messages.

    Some providers reject tool blocks when a request defines no tools, and block formats differ
    between providers. Neighbouring messages with the same role are merged, because some providers
    also require human and AI turns to alternate.
    """
    flat: list[BaseMessage] = []
    for m in messages:
        text = text_of(m)
        if isinstance(m, ToolMessage):
            kind, text = HumanMessage, f"Result of tool {m.name}:\n{text}"
        elif isinstance(m, AIMessage):
            asked = [f"(I asked for tool {call['name']} with {call['args']})" for call in m.tool_calls]
            kind, text = AIMessage, "\n".join(part for part in [text, *asked] if part)
        else:
            kind = SystemMessage if isinstance(m, SystemMessage) else HumanMessage
        if not text:
            continue
        if flat and type(flat[-1]) is kind:
            text = f"{flat.pop().content}\n\n{text}"
        flat.append(kind(content=text))
    return flat


def _norm(url: str) -> str:
    """The same for spellings of one address: http or https, www or not, a place on the page. Capitals in a path do matter."""
    url = url.strip()
    try:
        parts = urlsplit(url)
        host, port = (parts.hostname or "").removeprefix("www."), parts.port
    except ValueError:
        return url
    if parts.scheme.lower() not in ("http", "https"):
        return url
    where = f"{host}:{port}" if port and port not in (80, 443) else host
    place = f"#{parts.fragment}" if parts.fragment.startswith(("/", "!")) else ""  # some sites keep the page's name there
    return where + parts.path.rstrip("/") + (f"?{parts.query}" if parts.query else "") + place


def verify_sources(points: list, urls_fetched: set[str], urls_in_search: set[str]) -> list:
    """Split each point's cited URLs by what the tools really did (anti-hallucination).

    source_urls keeps only pages that were fetched successfully; search_only_urls gets those that
    merely appeared in search results. Anything else is dropped. Both list the address the tool used, once.
    """
    fetched = {_norm(u): u for u in urls_fetched}
    searched = {_norm(u): u for u in urls_in_search if _norm(u) not in fetched}
    checked = []
    for p in points:
        checked.append(p.model_copy(update={
            "source_urls": list(dict.fromkeys(fetched[_norm(u)] for u in p.source_urls if _norm(u) in fetched)),
            "search_only_urls": list(dict.fromkeys(searched[_norm(u)] for u in p.source_urls if _norm(u) in searched)),
        }))
    return checked


@dataclass
class AgentRun:
    text: str
    tools_used: list[str] = field(default_factory=list)  # tools that ran AND succeeded, in order
    tool_calls: int = 0  # every call that ran, including failures
    urls_fetched: set[str] = field(default_factory=set)  # pages fetch_page really read
    pages: dict[str, str] = field(default_factory=dict)  # the same pages, with how each one begins
    texts: dict[str, str] = field(default_factory=dict)  # and what the model saw of them
    urls_in_search: set[str] = field(default_factory=set)  # URLs web_search returned as results

    @property
    def urls_seen(self) -> set[str]:
        """Both levels together. Not proof of anything: use urls_fetched to decide what is verified."""
        return self.urls_fetched | self.urls_in_search


def run_agent(agent, system: str, task: str, config: RunnableConfig | None = None) -> AgentRun:
    """Run a compiled tool agent; also report what its tools really did.

    Only tool RESULTS count, never the model's requests: a request may name an invented URL,
    fail, or never run at all.
    """
    result = agent.invoke({"messages": [SystemMessage(content=system), HumanMessage(content=task)]}, config)
    messages = result["messages"]
    # Only the last reply: text sent along with an earlier tool request ("Let me search") is not an answer.
    run = AgentRun(text=next((text_of(m) for m in reversed(messages) if isinstance(m, AIMessage)), ""))
    requested = {call["id"] for m in messages if isinstance(m, AIMessage) for call in m.tool_calls}
    for m in messages:
        if not isinstance(m, ToolMessage) or m.tool_call_id not in requested or not _was_run(m):
            continue
        run.tool_calls += 1
        record = m.artifact if isinstance(m.artifact, dict) else {}
        if m.status == "error" or not record.get("ok"):
            continue
        name = m.name  # not looked up by id: some models number every turn's calls from 0 again
        run.tools_used.append(name)
        if name == "fetch_page":
            run.urls_fetched.update(record.get("urls", []))
            run.pages.update(dict.fromkeys(record.get("urls", []), record.get("begins", "")))
            run.texts.update(dict.fromkeys(record.get("urls", []), record.get("text", "")))
        elif name == "web_search":
            run.urls_in_search.update(record.get("urls", []))
    return run
