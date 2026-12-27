"""The page's files: nothing from outside, nothing that could run a stranger's text. The behaviour is checked in a browser."""

import re
from pathlib import Path

import pytest

from scripts import demo_site
from web import jobs

STATIC = Path(__file__).parent.parent / "web" / "static"
FILES = sorted(p.name for p in STATIC.iterdir())


def _read(name):
    return (STATIC / name).read_text(encoding="utf-8")


def test_the_page_has_its_files():
    assert FILES == ["app.js", "index.html", "render.js", "style.css"]


@pytest.mark.parametrize("name", FILES)
def test_nothing_is_loaded_from_outside(name):
    outside = [a for a in re.findall(r"(?:https?:)?//[\w.-]+\.\w+", _read(name)) if "www.w3.org/2000/svg" not in a and a != "//www.w3.org"]
    assert [a for a in outside if a != "http://www.w3.org"] == []


@pytest.mark.parametrize("name", FILES)
def test_text_can_never_become_code(name):
    text = _read(name)
    for danger in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function", "srcdoc", "javascript:"):
        assert danger not in text
    assert "<style" not in text and not re.search(r"\sstyle=|\son\w+=\"", text)
    assert not re.search(r"<script(?![^>]*\ssrc=)", text)


def test_the_page_is_labelled_for_phones_and_screen_readers():
    page = _read("index.html")
    assert '<html lang="en">' in page and "width=device-width" in page and "<noscript>" in page
    assert 'aria-label="Main"' in page and 'aria-live="polite"' in page


def test_conditional_parts_never_print_false():
    """`condition && element` given straight to the browser shows the word "false" on the page."""
    assert not re.search(r"replaceChildren\([^;]*?&&", _read("app.js"))


@pytest.mark.parametrize("name, kind", [("app.js", "text/javascript"), ("style.css", "text/css")])
def test_files_are_served_with_their_type(name, kind):
    """Windows can call .js plain text, and browsers then refuse to run it."""
    with demo_site.client() as site:
        assert site.get(f"/static/{name}").headers["content-type"].startswith(kind)
        assert "app.js" in site.get("/d/any-id").text


def test_the_demo_site_runs_a_whole_debate_without_any_ai():
    with demo_site.client(delay=0) as site:
        reply = site.post("/api/debates", json={"topic": "x", "mode": "both"})
        site.app.state.jobs.wait(20)
        debate = site.get(f"/api/debates/{reply.json()['id']}").json()
    assert debate["status"] == "done" and debate["result"]["verdict"] and debate["result"]["rebuttals"]


def test_the_pages_ask_for_no_code():
    assert not [name for name in FILES if "invite" in _read(name).lower()]


def test_visitors_read_trial_and_never_debate():
    """Only what people see. Addresses, saved lists and names in the code keep the old word, so old links still work."""
    for name in ("app.js", "render.js"):
        texts = re.findall(r'"[^"\n]*"|`[^`\n]*`', _read(name))
        shown = [re.sub(r"\$\{[^}]*\}|/api/debates", "", t) for t in texts if t != '"debates"']
        assert [t for t in shown if "debate" in t.lower()] == []
    assert "debate" not in _read("index.html").lower()
    assert "Start the trial" in _read("app.js")
    for text in (jobs.TOO_LONG, jobs.TOO_BUSY, jobs.USED_UP):
        assert "debate" not in text.lower() and "trial" in text


def test_the_guide_explains_every_label_and_the_limits():
    page = _read("index.html")
    assert 'href="/#guide"' in page and "About" not in page
    guide = _read("app.js").split("async function guidePage")[1].split("\n}\n")[0]
    for part in ("Supports this", "Related page", "Page read, not checked", "Search result only", "No supporting source", "Stands", "Weakened", "Refuted",
                 "Unverifiable", "judge's confidence", "API key", "30 days", "It can be wrong", "private people", "not a real court"):
        assert part in guide, part


def test_old_links_to_the_about_page_open_the_guide():
    assert '"#about": guidePage' in _read("app.js")


def test_the_page_shows_which_statement_was_judged():
    """The moderator rewrites every topic, so the rating can be about a different sentence."""
    assert _read("render.js").count("statement(debate.topic, r.plan.proposition)") == 2  # full and one-sided trials
    assert "statement(debate.topic, new Map(debate.steps)" in _read("app.js")  # and while it runs


def test_every_request_has_a_time_limit():
    assert _read("app.js").count("fetch(") == 1 and "AbortSignal.timeout" in _read("app.js")


def test_a_reply_that_breaks_off_is_a_lost_connection_and_not_an_empty_answer():
    """An empty answer looked like a trial that had stopped, and the page asked no more."""
    code = _read("app.js")
    assert "if (reply.ok || e.name" in code
    assert re.search(r"try \{ if \(mine !== view \|\| await look\(\)\) return; \} catch", code)  # and asking goes on after any error


def test_answers_that_come_late_do_not_act_on_another_page():
    code = _read("app.js")
    assert "if (mine !== view || !sameAi(current(), now)) return;" in code  # a test of a key that was deleted since
    assert "if (mine === view || onStartPage()) open(" in code  # a trial that starts after the visitor went elsewhere


def test_a_verdict_that_contradicts_itself_is_pointed_out():
    assert "do not fit together" in _read("render.js")
