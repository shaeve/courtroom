"""Model and runtime configuration (env-driven)."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass

from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.rate_limiters import BaseRateLimiter

from debate.providers import build_model
from debate.speed import EvenlySpaced, PerMinute

load_dotenv()

# The free model that passed our checks and finished real debates (docs/FIRST_REAL_RUNS.md).
DEFAULT_MODEL = "openrouter:nvidia/nemotron-3.5-super-vl:free"
# Models that failed with the usual answer format in our own checks, and the one that worked.
TESTED_METHODS = {DEFAULT_MODEL.removeprefix("openrouter:"): "json_schema"}


def _speeds() -> dict[str, BaseRateLimiter]:
    """For each source: OpenRouter's free models allow 20 calls a minute, and Gemini's free tier 15."""
    return {"openrouter": EvenlySpaced(requests_per_second=18 / 60, check_every_n_seconds=0.1, max_bucket_size=1),
            "google_genai": PerMinute(14)}


SPEEDS = _speeds()  # shared by all debates on the owner's keys, because the services count per account
ROLES = ("pro", "con", "judge", "moderator")
VISITOR_FORMAT = "visitor_answer_format"
STRUCTURED_METHODS = ("function_calling", "json_schema")


def get_model_spec() -> str:
    return os.getenv("DEBATE_MODEL") or DEFAULT_MODEL


def get_backup_spec() -> str | None:
    """Takes over when the main model is too slow, too busy or used up for today, also in the middle of a debate. Unset by default."""
    return os.getenv("DEBATE_BACKUP_MODEL") or None


def get_role_specs() -> dict[str, str]:
    """Roles with a model of their own, from DEBATE_PRO_MODEL and so on. The others use the main model."""
    return {role: spec for role in ROLES if (spec := os.getenv(f"DEBATE_{role.upper()}_MODEL"))}


def get_llms(spec: str | None = None, role_specs: Mapping[str, str] | None = None, api_key: str | None = None,
             answer_format: str | None = None) -> tuple[BaseChatModel, dict[str, BaseChatModel]]:
    """The main model (default from DEBATE_MODEL) and the roles' own, with the caller's key or else the owner's.

    `answer_format` is for a visitor's main model. All from one source share a speed limit, because services count calls per account.
    """
    speeds = SPEEDS
    if api_key and speeds:  # someone else's allowance, so it should not wait for ours
        speeds = _speeds()
    main = build_model(spec or get_model_spec(), api_key, speeds)
    roles = {role: build_model(name, api_key, speeds) for role, name in (role_specs or {}).items()}
    if api_key:  # DEBATE_STRUCTURED_METHOD is the owner's; a visitor's format is the one that passed for their model
        for llm in (main, *roles.values()):
            llm.metadata = {**(llm.metadata or {}), VISITOR_FORMAT: answer_format if llm is main else None}
    return main, roles


def get_llm(spec: str | None = None, api_key: str | None = None) -> BaseChatModel:
    """One chat model from "source:model"."""
    return get_llms(spec, None, api_key)[0]


def get_structured_method() -> str | None:
    """How to ask for schema-shaped answers; models differ in what they support. None = not set."""
    method = os.getenv("DEBATE_STRUCTURED_METHOD") or None
    if method and method not in STRUCTURED_METHODS:
        raise ValueError(f"DEBATE_STRUCTURED_METHOD must be one of {', '.join(STRUCTURED_METHODS)}, not {method!r}.")
    return method


def get_max_rounds() -> int:
    text = os.getenv("DEBATE_MAX_ROUNDS", "").strip() or "2"
    if not text.isdecimal():
        raise ValueError(f"DEBATE_MAX_ROUNDS must be a whole number such as 2, not {text!r}.")
    return int(text)


@dataclass(frozen=True)
class Depth:
    """How hard each researcher works."""

    research_turns: int  # model replies per side during research; these are what cost money
    research_tool_calls: int  # search/read calls per side during research; free, and several fit in one turn
    rebuttal_tool_calls: int  # fact-check calls per side per rebuttal round
    points: int  # target number of points per list


DEPTHS = {
    "quick": Depth(research_turns=4, research_tool_calls=8, rebuttal_tool_calls=1, points=5),
    "standard": Depth(research_turns=10, research_tool_calls=16, rebuttal_tool_calls=3, points=8),
    "deep": Depth(research_turns=24, research_tool_calls=30, rebuttal_tool_calls=5, points=12),
}
# Single-side "detailed chart" modes ask for a longer list than a debate does.
DETAILED_CHART_MIN_POINTS = 15


def max_searches(budget: int) -> int:
    """At most half of an agent's tool uses (rounded up) may be searches; the rest is for reading pages."""
    return (budget + 1) // 2
