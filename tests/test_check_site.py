"""The checker for the live site, tried on the demo site."""

import httpx
import pytest

from scripts import check_site, demo_site


@pytest.fixture
def site():
    with demo_site.client() as client:
        yield client


def _failed(results):
    return [text for ok, text in results if not ok]


def test_a_healthy_site_passes_without_starting_a_debate(site):
    results = list(check_site.check(site))
    assert _failed(results) == [] and len(results) >= 8
    assert site.app.state.jobs.status() == (1000, False)


@pytest.mark.parametrize("path, reply, words", [
    ("/health", httpx.Response(502), "answer"), ("/", httpx.Response(200, text="<title>Courtroom</title>"), "protection"),
    ("/openapi.json", httpx.Response(200, json={}), "documentation"), ("/static/app.js", httpx.Response(200, text="x"), "script"),
    ("/api/debates", httpx.Response(500), "broken request"), ("/api/debates/no-such-debate", httpx.Response(503, json={}), "storage"),
    ("/api/status", httpx.Response(500), "status")])
def test_each_fault_is_found(site, monkeypatch, path, reply, words):
    real = site.request
    monkeypatch.setattr(site, "request", lambda method, url, **kw: reply if url == path else real(method, url, **kw))
    monkeypatch.setattr(check_site, "WAKE_SECONDS", 0)
    assert any(words in text.lower() for text in _failed(check_site.check(site)))


def test_a_sleeping_site_is_waited_for(site, monkeypatch):
    real, tries = site.request, []

    def waking(method, url, **kw):
        tries.append(url)
        if len(tries) == 1:
            raise httpx.ReadTimeout("asleep")
        return httpx.Response(503) if len(tries) == 2 else real(method, url, **kw)

    monkeypatch.setattr(site, "request", waking)
    monkeypatch.setattr(check_site.time, "sleep", lambda seconds: None)
    assert _failed(check_site.check(site)) == []


def test_a_whole_debate_is_followed_to_its_report(site, monkeypatch):
    monkeypatch.setattr(check_site, "POLL_SECONDS", 0.05)
    results = list(check_site.debate(site, "x"))
    assert _failed(results) == [] and "2 of 3" in str(results)  # points of each side with a supporting page


def test_links_that_were_never_checked_are_not_called_support(site, monkeypatch):
    monkeypatch.setattr(check_site, "POLL_SECONDS", 0.05)
    monkeypatch.setattr("debate.graph.apply_checks", lambda points, *rest: points)
    assert "0 of 3" in str(_failed(check_site.debate(site, "x")))


def test_a_failed_debate_and_a_refused_one_are_reported(site, monkeypatch):
    monkeypatch.setattr(check_site, "POLL_SECONDS", 0.05)
    assert "isn't responding" in str(_failed(check_site.debate(site, "fail")))
    refused = _failed(check_site.debate(site, ""))
    assert "did not start: Write a topic" in str(refused)


@pytest.mark.parametrize("address", ["http://example.com", "example.com", "ftp://example.com",
                                     "http://localhost.example.com", "http://127.0.0.1@example.com"])
def test_an_address_without_encryption_is_refused(address):
    with pytest.raises(SystemExit, match="https"):
        check_site.main([address, "--debate"])


def test_a_start_without_an_answer_does_not_invite_a_second_try(site, monkeypatch):
    def slow(*args, **kwargs):
        raise httpx.ReadTimeout("slow")

    monkeypatch.setattr(site, "request", slow)
    assert "may be running" in str(_failed(check_site.debate(site, "x")))
