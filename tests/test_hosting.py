"""The files a host reads: exact versions, automatic tests, the image and the Render settings."""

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


def test_the_image_is_built_and_tried_with_every_push():
    steps = yaml.safe_load((ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8"))["jobs"]["image"]["steps"]
    commands = " ".join(step.get("run", "") for step in steps)
    assert "docker build" in commands and "--memory 512m" in commands and "scripts.check_site" in commands


def test_the_image_holds_the_site_and_no_secret():
    lines = [line for line in (ROOT / "Dockerfile").read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")]
    version = (ROOT / ".python-version").read_text(encoding="utf-8").strip()
    assert lines[0] == f"FROM python:{version}-slim"
    assert lines[-1] == 'CMD ["python", "-m", "web"]' and "USER site" in lines
    assert "RUN pip install --no-cache-dir -r requirements.lock" in lines
    copied = [line.split()[1:-1] for line in lines if line.startswith(("COPY", "ADD"))]
    assert copied == [["requirements.lock"], ["debate"], ["web"]]  # never the whole folder: it can hold .env and saved trials
    fixed = dict(line.removeprefix("ENV ").split("=", 1) for line in lines if line.startswith("ENV "))
    assert fixed == {"SITE_HOSTED": "1", "HOST": "0.0.0.0", "PYTHONUNBUFFERED": "1", "DEBATE_BACKUP_MODEL": "google_genai:gemini-3.5-flash-lite"}


def test_a_new_major_version_of_a_package_is_not_taken_by_itself():
    for name, line in _names("requirements.txt").items():
        assert re.search(r">=[\d.]+,<\d", line), name


def test_every_imported_package_is_named():
    """A package that only comes along with another one can disappear."""
    files = [p for folder in ("debate", "web", "scripts") for p in (ROOT / folder).glob("*.py")]
    imported = {n for p in files for n in re.findall(r"^\s*(?:import|from) (httpx|httpcore|uvicorn|sqlalchemy|fastapi|ddgs)\b", p.read_text(encoding="utf-8"), re.M)}
    assert imported <= set(_names("requirements.txt"))


def test_the_readme_install_is_tried_on_the_oldest_and_newest_python():
    job = yaml.safe_load((ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8"))["jobs"]["install"]
    assert job["strategy"]["matrix"]["python"] == ["3.12", "3.14"]
    commands = " ".join(step.get("run", "") for step in job["steps"])
    assert "pip install -r requirements.txt" in commands and "pytest" in commands
