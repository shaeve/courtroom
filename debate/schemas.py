"""Pydantic schemas used for structured LLM outputs and shared state."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator
from pydantic.json_schema import SkipJsonSchema

Side = Literal["pro", "con"]


class DebatePlan(BaseModel):
    """Moderator output: any input (idea, claim, fake-news check, fun topic) as a debatable proposition."""

    kind: Literal["claim", "decision", "open"] = Field(
        description="'claim' = a factual statement or rumour to fact-check; 'decision' = an idea or choice the user "
        "is weighing; 'open' = a general or just-for-fun debate topic."
    )
    proposition: str = Field(description="One-sentence, debatable statement of the topic.")
    pro_label: str = Field(
        description="What PRO argues, short. claim: 'The claim is TRUE'. decision/open: 'In favour'."
    )
    con_label: str = Field(
        description="What CON argues, short. claim: 'The claim is FALSE or misleading'. decision/open: 'Against'."
    )
    criteria: list[str] = Field(description="3-5 criteria both sides must address.", min_length=1)
    pro_queries: list[str] = Field(description="3-5 web search queries to find the strongest evidence for PRO.")
    con_queries: list[str] = Field(description="3-5 web search queries to find the strongest evidence for CON.")


class Support(BaseModel):
    """A linked page with a passage that code found on it. Never written by a model."""

    url: str
    fit: Literal["direct", "related"]
    passage: str
    # cited: the researcher read and named it. opened: named, but the program had to open it. other: read, but found by the check.
    origin: Literal["cited", "opened", "other"] = "cited"


class Point(BaseModel):
    """One argument in a side's list, with the evidence behind it."""

    title: str = Field(description="Short headline of the point (max ~12 words).")
    detail: str = Field(description="2-4 sentences explaining the point and why it matters.")
    evidence: str = Field(description="The specific fact, number, quote-free paraphrase or example backing it.")
    source_urls: list[str] = Field(default_factory=list, description="URLs the evidence came from.")
    # Filled in by verify_sources, never by the model, so it is hidden from the schema the model sees.
    search_only_urls: SkipJsonSchema[list[str]] = Field(default_factory=list)
    # Filled in by debate/support.py. A link in source_urls that has no entry here was read but not checked.
    support: SkipJsonSchema[list[Support]] = Field(default_factory=list)
    # The sentence of the user's own long text that the point relies on, found by code. It is never proof.
    own_text: SkipJsonSchema[str] = ""
    strength: int = Field(ge=1, le=10, description="How strong the point is, honestly rated by its author.")


class PointList(BaseModel):
    points: list[Point]


class LinkCheck(BaseModel):
    """The checker's answer for one point and one page."""

    point: int = Field(description="Number of the point.")
    page: int = Field(description="Number of the page.")
    passage: str = Field(description="One passage copied word for word from that page, 5 to 40 words, that supports the point. Empty if there is none.")
    about: str = Field(description="What the passage itself is about, in at most 12 words. Name the exact things it mentions.")
    fit: Literal["direct", "related", "none"] = Field(
        description="direct: the passage alone states the point's main claim about the same things, even if smaller details are missing. "
        "related: a similar or neighbouring subject, or only background. none: no passage.")

    @field_validator("passage", "about", mode="before")
    @classmethod
    def _null_is_empty(cls, value: object) -> object:
        return "" if value is None else value


class LinkChecks(BaseModel):
    checks: list[LinkCheck] = Field(description="One entry for EVERY point and page that it cites, and one for any other page that directly supports a point.")


class GateDecision(BaseModel):
    """Moderator output after each rebuttal round: keep debating or hand over to the judge."""

    should_continue: bool = Field(description="True only if another round would surface NEW arguments or evidence.")
    reason: str = Field(description="One short sentence justifying the decision.")
    focus_for_next_round: str = Field(default="", description="If continuing, the unresolved point to address next.")


class Ruling(BaseModel):
    """Judge's ruling on a single point after the whole debate."""

    side: Side
    title: str = Field(description="Title of the point being ruled on (copy it from the list).")
    outcome: Literal["stands", "weakened", "refuted"]
    weight: int = Field(ge=1, le=10, description="How much this point should matter to the final decision.")
    reason: str = Field(description="One sentence: why it stands, was weakened, or was refuted.")


class Verdict(BaseModel):
    """Judge output: ruling per point and the declared winner."""

    winner: Literal["pro", "con", "tie"]
    confidence: float = Field(ge=0.0, le=1.0)
    summary: str = Field(description="3-5 sentence balanced conclusion explaining why this side won.")
    claim_rating: Literal["true", "mostly true", "mixed", "mostly false", "false", "unverifiable"] | None = Field(
        default=None, description="Only for kind='claim': how accurate the claim is."
    )
    rulings: list[Ruling] = Field(description="One ruling for EVERY point from both lists.")
    strongest_pro_point: str
    strongest_con_point: str
    key_uncertainties: list[str] = Field(description="What would change the verdict if it turned out differently.")
    next_steps: list[str] = Field(description="Concrete next steps for the user (verify, decide, read).")
    # Points without a ruling, as "SIDE: title". Set by the judge node, never by the model, so hidden from its schema.
    unruled_points: SkipJsonSchema[list[str]] = Field(default_factory=list)

    @property
    def incomplete(self) -> bool:
        return bool(self.unruled_points)

    @property
    def contradicts_itself(self) -> bool:
        """PRO always argues that a claim is true, so a winner and a rating can clash."""
        return (self.winner, (self.claim_rating or "").removeprefix("mostly ")) in {("pro", "false"), ("con", "true")}


class Turn(BaseModel):
    """One rebuttal contribution, plus the tools used to fact-check."""

    side: Side
    round: int
    content: str
    tools_used: list[str] = Field(default_factory=list)


class Tally(BaseModel):
    """Deterministic majority count computed from the judge's rulings (not by the LLM)."""

    pro_standing: int
    con_standing: int
    pro_weighted: float
    con_weighted: float
    majority: Literal["pro", "con", "tie"]
    unruled: int | None = None  # points the judge never ruled on; None = not checked (no point lists given)


OUTCOME_CREDIT = {"stands": 1.0, "weakened": 0.5, "refuted": 0.0}


def without_strength(title: str) -> str:
    return re.sub(r"\s*\[strength \d+/10\]\s*$", "", title, flags=re.I)


def _title_key(title: str) -> str:
    """Forgive what a judge may copy along with a title: case, spacing, list number, strength suffix."""
    title = re.sub(r"^\s*\d+[.)]\s+", "", title)
    return " ".join(without_strength(title).split()).casefold()


def _names_point(ruling_title: str, point_title: str) -> bool:
    """True if the judge copied the title and then carried on with the point's detail ("title: detail")."""
    ruling, point = _title_key(ruling_title), _title_key(point_title)
    return ruling.startswith(point) and ruling[len(point):].startswith((":", " - ", " \u2013 ", " \u2014 ", " ["))


def match_rulings(
    verdict: Verdict, pro_points: list[Point], con_points: list[Point]
) -> tuple[list[Ruling], list[Ruling], list[str]]:
    """Pair each point with one ruling on the same side and title.

    Returns (matched rulings, unmatched rulings, unruled points as "SIDE: title"). Unmatched rulings
    are invented titles, duplicates, or rulings filed under the wrong side.
    """
    open_points = [("pro", p.title) for p in pro_points] + [("con", p.title) for p in con_points]
    paired: dict[int, Ruling] = {}  # by position, with the point's own title
    same_title = lambda a, b: _title_key(a) == _title_key(b)  # noqa: E731
    for fits in (same_title, _names_point):  # exact titles first, so a longer title is never taken by a shorter one
        for i, ruling in enumerate(verdict.rulings):
            fitting = [p for p in open_points if p[0] == ruling.side and fits(ruling.title, p[1])]
            point = max(fitting, key=lambda p: len(p[1]), default=None)  # "Cost - long term: ..." is not about "Cost"
            if i not in paired and point:
                open_points.remove(point)
                paired[i] = ruling.model_copy(update={"title": point[1]})
    matched = [paired[i] for i in sorted(paired)]
    unmatched = [r for i, r in enumerate(verdict.rulings) if i not in paired]
    return matched, unmatched, [f"{side.upper()}: {title}" for side, title in open_points]


def compute_tally(
    verdict: Verdict,
    pro_points: list[Point] | None = None,
    con_points: list[Point] | None = None,
    tie_margin: float = 0.05,
) -> Tally:
    """Count points that survived (stands = 1, weakened = 0.5) and weight them by importance.

    Given the point lists, only rulings that match a real point count, and unruled points are reported.
    """
    rulings, unruled = verdict.rulings, None
    if pro_points is not None or con_points is not None:
        rulings, _, missing = match_rulings(verdict, pro_points or [], con_points or [])
        unruled = len(missing)
    pro_w = con_w = 0.0
    pro_n = con_n = 0
    for r in rulings:
        credit = OUTCOME_CREDIT[r.outcome]
        if r.side == "pro":
            pro_w += credit * r.weight
            pro_n += r.outcome == "stands"
        else:
            con_w += credit * r.weight
            con_n += r.outcome == "stands"
    total = pro_w + con_w
    if total == 0 or abs(pro_w - con_w) / total < tie_margin:
        majority = "tie"
    else:
        majority = "pro" if pro_w > con_w else "con"
    return Tally(
        pro_standing=pro_n, con_standing=con_n, pro_weighted=pro_w, con_weighted=con_w, majority=majority, unruled=unruled
    )
