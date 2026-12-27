"""Render a finished run as a Markdown report: full debate, or a one-sided detailed chart."""

from __future__ import annotations

import re
from urllib.parse import quote

from debate.schemas import Point, compute_tally, match_rulings, without_strength
from debate.state import DebateState

_URL_SAFE = "%/:?#@!$&'*+,;=~"  # everything a link may contain, except ( ) | < > and spaces
# At the start of a line, also in a list or a quote: a heading, a line that makes the one above a heading, a code block.
_BLOCK = re.compile(r"(?m)^((?:[ \t>]|[-*+](?=[ \t])|\d+[.)](?=[ \t]))*)(#{1,6}(?=\s|$)|=+[ \t]*$|-+[ \t]*$|`{3,}|~{3,})")
_OUTCOME_ICON = {"stands": "stands", "weakened": "weakened", "refuted": "refuted"}


def _text(text: str) -> str:
    """Text from the AI or the web may contain HTML, links, images or headings, which Markdown viewers would obey."""
    text = re.sub(r"\r\n?", "\n", text).replace("\\", "\\\\").replace("<", "&lt;").replace("[", "\\[").replace("]", "\\]")
    return _BLOCK.sub(r"\1\\\2", text)


def _cell(text: str) -> str:
    return _text(text).replace("|", "/").replace("\n", " ").strip()


def _link(label: object, url: str) -> str:
    if not url.lower().startswith(("http://", "https://")):
        return _cell(url)
    return f"[{label}]({quote(url, safe=_URL_SAFE)})"


def _points_table(points: list[Point]) -> str:
    if not points:
        return "_No points found._\n"
    rows = ["| # | Point | Detail | Evidence | Strength | Sources |", "|---|---|---|---|---|---|"]
    for i, p in enumerate(points, 1):
        passages = {s.url: s.passage for s in p.support if s.fit == "direct"}
        sources = "<br>".join(_link(n, u) + (f": \u201c{_cell(passages[u])}\u201d" if u in passages else " (read, not checked)")
                              for n, u in enumerate(p.source_urls, 1)) or "unverified"
        related = [s.url for s in p.support if s.fit == "related"]
        if related:
            sources += "<br>related page: " + ", ".join(_link(n, u) for n, u in enumerate(related, 1))
        if p.search_only_urls:
            sources += "<br>search only: " + ", ".join(_link(n, u) for n, u in enumerate(p.search_only_urls, 1))
        if p.own_text:
            sources += f"<br>from the pasted text, not independently checked: \u201c{_cell(p.own_text)}\u201d"
        rows.append(f"| {i} | **{_cell(p.title)}** | {_cell(p.detail)} | {_cell(p.evidence)} | {p.strength}/10 | {sources} |")
    return "\n".join(rows) + "\n"


def _no_page_read(points: list[Point]) -> str:
    if not points or any(p.source_urls for p in points):
        return ""
    if any(p.own_text for p in points):
        return ("> **Warning: No point is backed by a web page.** Quotes from the pasted text show only what that text says. "
                "Check the rest yourself.\n")
    return ("> **Warning: No point is backed by a page that supports it.** The facts below may come from the AI's memory or from "
            "search results. Check them yourself.\n")


def _fact_checks(state: DebateState) -> str:
    """Titles and links only: the pages belong to their publishers."""
    if state["plan"].kind != "claim":
        return ""
    checks = state.get("fact_checks") or []
    rows = []
    for c in checks:
        title = _cell(c["title"])
        rows.append(f"- {_link(title, c['url'])}" + ("" if c["text"] else " (not read)"))
    body = "\n".join(rows) or "_No published fact-check was found. That does not make the claim true or false._"
    return f"## Published fact-checks found\n\n{body}\n"


def render_markdown(state: DebateState) -> str:
    plan, mode = state["plan"], state.get("mode", "both")
    out = [
        "# Trial report\n",
        "**Input:** " + "<br>".join(_text(line) for line in state["question"].splitlines()) + "\n",  # one paragraph: no headings
        f"**Type:** {plan.kind} &nbsp;|&nbsp; **Proposition:** {_text(plan.proposition)}\n",
    ]

    if mode in ("pros", "cons"):
        side = "pro" if mode == "pros" else "con"
        label = plan.pro_label if side == "pro" else plan.con_label
        out.append(f"## {'Pros' if side == 'pro' else 'Cons'}: {_text(label)}\n")
        out.append(_no_page_read(state.get(f"{side}_points", [])))
        out.append(_points_table(state.get(f"{side}_points", [])))
        out.append(_fact_checks(state))
        out.append(f"_Total tool calls: {state.get('tool_calls_total', 0)}. One-sided chart: no other side or judge was run._\n")
        return "\n".join(out)

    verdict = state["verdict"]
    pro_points, con_points = state.get("pro_points", []), state.get("con_points", [])
    tally = compute_tally(verdict, pro_points, con_points)
    matched, unmatched, unruled = match_rulings(verdict, pro_points, con_points)
    winner_label = {"pro": plan.pro_label, "con": plan.con_label, "tie": "No clear majority"}[verdict.winner]
    result = "tie" if verdict.winner == "tie" else f"{verdict.winner.upper()} wins"
    out.append(f"## Verdict: {result} - {_text(winner_label)} (confidence {verdict.confidence:.0%})\n")
    if unruled:
        out.append(
            f"> **Warning: Incomplete verdict.** The judge gave no ruling on {tally.unruled} of "
            f"{len(pro_points) + len(con_points)} points, even after a retry. They are missing from the count below, so treat "
            f"the result with caution. Unruled: {'; '.join(_cell(p) for p in unruled)}\n"
        )
    out.append(_no_page_read(pro_points + con_points))
    if verdict.claim_rating:
        out.append(f"**Claim rating:** {verdict.claim_rating.upper()}\n")
    if verdict.contradicts_itself:
        out.append(f"> Note: the judge chose **{verdict.winner.upper()}** but rated the claim **{verdict.claim_rating.upper()}**. "
                   "These do not fit together, so read the rulings before you rely on either.\n")
    out.append(f"{_text(verdict.summary)}\n")

    out.append("### Majority count\n")
    out.append("| | Points standing | Weighted score |\n|---|---|---|")
    out.append(f"| PRO | {tally.pro_standing} / {len(state.get('pro_points', []))} | {tally.pro_weighted:.1f} |")
    out.append(f"| CON | {tally.con_standing} / {len(state.get('con_points', []))} | {tally.con_weighted:.1f} |")
    out.append(f"\nPoints without a ruling: {tally.unruled}\n")
    if tally.majority != verdict.winner:
        out.append(
            f"> Note: the point-by-point tally favours **{tally.majority.upper()}**, but the judge declared "
            f"**{verdict.winner.upper()}**. Read the judge's summary and rulings to see why.\n"
        )

    out.append(f"## Pros - {_text(plan.pro_label)}\n")
    out.append(_points_table(state.get("pro_points", [])))
    out.append(f"## Cons - {_text(plan.con_label)}\n")
    out.append(_points_table(state.get("con_points", [])))

    out.append(_fact_checks(state))
    out.append("## Judge's rulings\n")
    out.append("| Side | Point | Outcome | Weight | Reason |\n|---|---|---|---|---|")
    for r in matched:
        out.append(f"| {r.side.upper()} | {_cell(r.title)} | {_OUTCOME_ICON[r.outcome]} | {r.weight}/10 | {_cell(r.reason)} |")
    out.append("")
    if unmatched:
        titles = "; ".join(f"{r.side.upper()}: {_cell(r.title)}" for r in unmatched)
        out.append(f"> Note: these rulings match no listed point (invented, duplicate or wrong side), so they were not counted: {titles}\n")
    out.append(f"**Strongest pro point:** {_text(without_strength(verdict.strongest_pro_point))}\n")
    out.append(f"**Strongest con point:** {_text(without_strength(verdict.strongest_con_point))}\n")
    out.append("### Key uncertainties\n" + "\n".join(f"- {_text(u)}" for u in verdict.key_uncertainties) + "\n")
    out.append("### Next steps\n" + "\n".join(f"{i}. {_text(s)}" for i, s in enumerate(verdict.next_steps, 1)) + "\n")

    out.append("## Rebuttal transcript\n")
    for t in sorted(state.get("transcript", []), key=lambda t: (t.round, t.side)):
        tools = f" _(fact-checked with: {', '.join(t.tools_used)})_" if t.tools_used else ""
        out.append(f"### Round {t.round} - {t.side.upper()}{tools}\n\n{_text(t.content)}\n")
    out.append("## Moderator log\n" + "\n".join(f"- {_text(line)}" for line in state.get("gate_log", [])) + "\n")
    out.append(f"_Total tool calls: {state.get('tool_calls_total', 0)}._\n")
    return "\n".join(out)
