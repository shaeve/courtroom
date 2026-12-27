"""The AI services we can use. Each key is passed to its own client, never through the environment."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass

from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.rate_limiters import BaseRateLimiter

from debate.openrouter import LIMIT_SECONDS, openrouter_model


@dataclass(frozen=True)
class Source:
    label: str
    key_setting: str
    key_url: str
    address: str  # where a visitor's calls go; the owner's own may be changed with the library's usual settings
    tested: bool = False  # True only after a model from it passed scripts/check_model.py with a real key
    suggested: tuple[str, ...] = ()  # models that passed; empty until one has


SOURCES = {
    "openrouter": Source("OpenRouter", "OPENROUTER_API_KEY", "https://openrouter.ai/settings/keys",
                         "https://openrouter.ai/api/v1", tested=True,
                         suggested=("nvidia/nemotron-3.5-super-vl:free",)),
    "groq": Source("Groq", "GROQ_API_KEY", "https://console.groq.com/keys", "https://api.groq.com"),
    "google_genai": Source("Google Gemini", "GOOGLE_API_KEY", "https://aistudio.google.com/apikey",
                           "https://generativelanguage.googleapis.com", tested=True, suggested=("gemini-3.5-flash-lite",)),
    "anthropic": Source("Claude", "ANTHROPIC_API_KEY", "https://console.anthropic.com/settings/keys", "https://api.anthropic.com"),
    "openai": Source("ChatGPT", "OPENAI_API_KEY", "https://platform.openai.com/api-keys", "https://api.openai.com/v1"),
}


def _drop_owner_headers(client, setting: str) -> None:
    """Both clients add the headers listed in this setting ("Name: value" lines) to every call."""
    owners = {line.partition(":")[0].strip().lower() for line in os.getenv(setting, "").splitlines()}
    client._custom_headers = {k: v for k, v in client._custom_headers.items() if k.lower() not in owners}


def build_model(spec: str, api_key: str | None = None, speeds: Mapping[str, BaseRateLimiter] | None = None) -> BaseChatModel:
    """A model from "source:model name". Without `api_key`, the owner's key from the environment is used."""
    name, _, model = spec.partition(":")
    if name not in SOURCES or not model:
        raise ValueError(f"Write the model as source:model, not {spec!r}. Sources: {', '.join(SOURCES)}.")
    key = (api_key or os.getenv(SOURCES[name].key_setting) or "").strip()  # a stray space makes a key unusable
    if not key:
        raise ValueError(f"{SOURCES[name].key_setting} must be set. Get a key at {SOURCES[name].key_url}")
    # A visitor's calls ignore every setting of the owner's, such as a proxy address or an organisation.
    options = {"base_url": SOURCES[name].address} if api_key else {}
    if api_key and name == "google_genai":
        options["vertexai"] = False
    limiter = (speeds or {}).get(name)
    if name == "openrouter":
        return openrouter_model(spec, limiter, key, **options)
    # Hidden retries are off: debate/retry.py does them, so that each one is counted. Google counts tries, not retries.
    retries = 1 if name == "google_genai" else 0
    llm = init_chat_model(spec, api_key=key, timeout=LIMIT_SECONDS, max_retries=retries, rate_limiter=limiter, **options)
    if api_key and name == "openai":
        llm.root_client.organization = llm.root_client.project = None
        _drop_owner_headers(llm.root_client, "OPENAI_CUSTOM_HEADERS")
    if api_key and name == "anthropic":
        _drop_owner_headers(llm._client, "ANTHROPIC_CUSTOM_HEADERS")
    return llm
