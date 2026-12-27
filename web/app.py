"""The web API and the page. Limits come from here and from web/jobs.py, never from the visitor's request."""

from __future__ import annotations

import json
import logging
import mimetypes
import re
import threading
from contextlib import asynccontextmanager
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from debate.config import get_llms
from debate.graph import LONG_INPUT, MAX_TOPIC
from debate.model_check import check_model
from debate.providers import SOURCES
from web.jobs import USED_UP, Ai, Busy, DebateRequest, Jobs, NoCallsLeft, calls_needed
from web.limits import Guard
from web.store import Debate, Store

HERE = Path(__file__).parent
log = logging.getLogger("web")
mimetypes.add_type("text/javascript", ".js")  # Windows may say text/plain, which browsers refuse to run
CHECK_SECONDS = 75  # then no new call is sent; one that was already sent may take 2 minutes more
CHECKS_AT_ONCE = 3
MESSAGES = {
    "topic": f"Write a topic of 1 to {MAX_TOPIC:,} characters.",
    "ai": "Check the AI settings: a source, a model name and an API key are needed.",
}
PASTE_TEXT = "Instagram posts can't be opened from here. Paste the text of the post instead."
_INSTAGRAM_LINK = re.compile(r"(https?://)?(www\.)?(instagram\.com|instagr\.am)/\S*", re.IGNORECASE)

Topic = Annotated[str, StringConstraints(max_length=MAX_TOPIC)]
ModelName = Annotated[str, StringConstraints(pattern=r"^[!-~]{1,200}$")]  # printable, no spaces
Key = Annotated[str, StringConstraints(pattern=r"^[!-~]{8,400}$")]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")  # a visitor cannot choose depth, rounds or anything else that costs


class AiChoice(_Strict):
    source: Literal["openrouter", "groq", "google_genai", "anthropic", "openai"]
    model: ModelName
    key: Key
    roles: dict[Literal["pro", "con", "judge", "moderator"], ModelName] = {}
    answer_format: Literal["function_calling", "json_schema"] | None = None

    def to_ai(self) -> Ai:
        roles = {role: f"{self.source}:{model}" for role, model in self.roles.items()}
        return Ai(f"{self.source}:{self.model}", self.key, roles, self.answer_format)


class NewDebate(_Strict):
    topic: Topic
    mode: Literal["both", "pros", "cons"]
    ai: AiChoice | None = None


class NewCheck(_Strict):
    ai: AiChoice


def _load_examples() -> dict[str, dict]:
    """Real saved runs, chosen by the owner."""
    return {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in sorted((HERE / "examples").glob("*.json"))}


def _next_reset() -> str:
    tomorrow = datetime.now(timezone.utc).date() + timedelta(days=1)
    return datetime.combine(tomorrow, time(), timezone.utc).isoformat()


def create_app(store: Store, jobs: Jobs) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        try:
            store.interrupt_unfinished()
            store.delete_old()
        except SQLAlchemyError as exc:  # the pages still work, and say what is wrong
            log.error("The database in DATABASE_URL did not answer (%s). It may be down, its free month may be used up, "
                      "or the address may be wrong.", type(exc).__name__)
        yield
        jobs.shutdown()

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.state.jobs = jobs
    app.add_middleware(Guard)
    checking, examples = threading.BoundedSemaphore(CHECKS_AT_ONCE), _load_examples()

    def find(debate_id: str) -> Debate:
        debate = store.get(debate_id)
        if debate is None:
            raise HTTPException(404, "This trial doesn't exist, or it was deleted after 30 days.")
        return debate

    @app.exception_handler(StarletteHTTPException)
    def http_error(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        return JSONResponse({"message": exc.detail}, exc.status_code)

    @app.exception_handler(SQLAlchemyError)
    def storage_error(_: Request, exc: SQLAlchemyError) -> JSONResponse:
        log.error("The database failed: %s", type(exc).__name__)
        return JSONResponse({"message": "The site's storage isn't answering. Please try again in a few minutes."}, 503)

    @app.exception_handler(RequestValidationError)
    def bad_input(_: Request, exc: RequestValidationError) -> JSONResponse:
        """Our own words only: the standard reply repeats the input, which can hold a key."""
        fields = [str(part) for error in exc.errors() for part in error["loc"][1:2]]
        message = next((MESSAGES[f] for f in fields if f in MESSAGES), "Something in the request isn't right.")
        return JSONResponse({"message": message}, 422)

    @app.post("/api/debates", status_code=201)
    def start(new: NewDebate) -> dict[str, str]:
        topic = " ".join(new.topic.split())
        if len(topic) > LONG_INPUT:  # lines and bullets matter in a longer text
            lines = "\n".join(" ".join(line.split()) for line in new.topic.strip().splitlines())
            topic = re.sub(r"\n{3,}", "\n\n", lines)
        if not topic:
            raise HTTPException(422, MESSAGES["topic"])
        if _INSTAGRAM_LINK.fullmatch(topic):
            raise HTTPException(422, PASTE_TEXT)
        try:
            return {"id": jobs.start(DebateRequest(topic, new.mode, new.ai and new.ai.to_ai()))}
        except Busy:
            raise HTTPException(409, "Every place is taken and the line is full. Try again in a few minutes.") from None
        except NoCallsLeft as exc:
            if new.mode == "both" and exc.left >= calls_needed("pros"):
                raise HTTPException(429, "Not enough free AI calls are left for a full trial today. "
                                         "Pros only or Cons only still works, or use your own AI key in Settings.") from None
            raise HTTPException(429, USED_UP) from None

    @app.get("/api/debates/{debate_id}")
    def read(debate_id: str) -> dict:
        return find(debate_id)._asdict() | {"report": None, "place": jobs.place(debate_id)}

    @app.get("/api/debates/{debate_id}/report.md")
    def report(debate_id: str) -> Response:
        text = find(debate_id).report
        if text is None:
            raise HTTPException(404, "There is no report for this trial yet.")
        return Response(text, media_type="text/markdown; charset=utf-8",
                        headers={"content-disposition": 'attachment; filename="trial-report.md"'})

    @app.post("/api/check")
    def check(new: NewCheck) -> dict:
        if not checking.acquire(blocking=False):
            raise HTTPException(409, "Other connection tests are running. Try again in a minute.")
        stop = threading.Event()
        timer = threading.Timer(CHECK_SECONDS, stop.set)
        timer.daemon = True
        timer.start()
        try:
            ai = new.ai.to_ai()
            found = check_model(get_llms(ai.spec, None, ai.key)[0], [ai.key], stop)
        finally:
            timer.cancel()
            checking.release()
        answer_format = next((f for f in ("json_schema", "function_calling") if found[f]), None)
        return {"ok": bool(found["tools"] and answer_format), "answer_format": answer_format,
                "calls": found["calls"], "errors": found["errors"]}

    @app.get("/api/status")
    def status() -> dict:
        left, busy = jobs.status()
        more = jobs.backup_ready() or jobs.working()  # running trials give back the calls they do not use
        return {"open": more or left >= calls_needed("both"), "one_sided": more or left >= calls_needed("pros"), "busy": busy,
                "waiting": jobs.waiting(), "resets_at": _next_reset()}

    @app.get("/api/sources")
    def sources() -> list[dict]:
        return [{"id": name, "label": s.label, "tested": s.tested, "suggested": list(s.suggested), "key_url": s.key_url}
                for name, s in SOURCES.items()]

    @app.get("/api/examples")
    def list_examples() -> list[dict]:
        return [{"id": name, "topic": e["topic"], "kind": e["result"]["plan"]["kind"]} for name, e in examples.items()]

    @app.get("/api/examples/{name}")
    def read_example(name: str) -> dict:
        if name not in examples:
            raise HTTPException(404, "This example doesn't exist.")
        return examples[name] | {"id": name, "status": "done", "steps": [], "message": None}

    @app.api_route("/health", methods=["GET", "HEAD"])
    async def health() -> dict[str, bool]:
        return {"ok": True}

    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

    @app.api_route("/", methods=["GET", "HEAD"])
    @app.get("/d/{debate_id}")
    @app.get("/e/{debate_id}")
    def page(debate_id: str = "") -> FileResponse:
        return FileResponse(HERE / "static" / "index.html")

    return app
