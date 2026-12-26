"""The files a host reads: exact versions, automatic tests and the Render settings."""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
SECRETS = {"OPENROUTER_API_KEY", "GOOGLE_API_KEY", "TAVILY_API_KEY", "DATABASE_URL"}


def _names(file):
    lines = (ROOT / file).read_text(encoding="utf-8").splitlines()
    return {re.split(r"[\[<>=~!; ]", line)[0].lower().replace("_", "-"): line for line in lines if line and not line.startswith("#")}


def test_every_package_has_an_exact_version_at_the_host():
    wanted, locked = _names("requirements.txt"), _names("requirements.lock")
    assert set(wanted) - {"pytest"} <= set(locked) and "pytest" not in locked
    assert "psycopg-binary" in locked  # the Postgres driver itself
    assert all(re.fullmatch(r"[A-Za-z0-9_.-]+==[\w.]+", line) for line in locked.values())


@pytest.fixture
def service():
    services = yaml.safe_load((ROOT / "render.yaml").read_text(encoding="utf-8"))["services"]
    assert len(services) == 1
    return services[0]


def test_the_host_runs_the_site_on_the_free_plan(service):
    assert (service["type"], service["runtime"], service["plan"]) == ("web", "python", "free")
    assert service["startCommand"] == "python -m web" and "requirements.lock" in service["buildCommand"]
    assert service["healthCheckPath"] == "/health" and service["autoDeployTrigger"] == "checksPass"
    fixed = {e["key"]: str(e["value"]) for e in service["envVars"] if "value" in e}
    assert fixed == {"SITE_HOSTED": "1", "HOST": "0.0.0.0", "DEBATE_BACKUP_MODEL": "google_genai:gemini-3.5-flash-lite"}  # what stands here overwrites what the owner sets at Render


def test_secrets_are_asked_for_and_never_written_down(service):
    secrets = [e for e in service["envVars"] if "value" not in e]
    assert {e["key"] for e in secrets} == SECRETS and all(e == {"key": e["key"], "sync": False} for e in secrets)


def test_the_automatic_tests_use_the_same_versions_and_no_secrets():
    text = (ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8")
    job = yaml.safe_load(text)["jobs"]["tests"]
    commands = " ".join(step.get("run", "") for step in job["steps"])
    assert "requirements.lock" in commands and "pytest" in commands and "secrets." not in text
    assert job["env"]["TEST_DATABASE_URL"].endswith("test") and "postgres" in job["services"]
    assert (ROOT / ".python-version").read_text(encoding="utf-8").strip() == "3.13"
    assert yaml.safe_load(text)["permissions"] == {"contents": "read"}
