"""Hosting entry point: the graph factories named in langgraph.json.

A LangGraph server (`langgraph dev`, or LangSmith hosting) calls these and brings its own storage.
Remote callers are less trusted than someone at the CLI, so depth and the round limit come from the
server's environment, not from the request.
"""

from __future__ import annotations

import os

from debate.graph import build_graph


def _depth() -> str:
    return os.getenv("DEBATE_DEPTH") or "standard"  # same default as the CLI


def debate():
    """Full debate or one-sided chart, start to finish."""
    return build_graph(depth=_depth(), hosted=True)


def debate_review():
    """The same, but pauses for a human to approve, edit or abort the framed proposition."""
    return build_graph(depth=_depth(), hosted=True, human_review=True)
