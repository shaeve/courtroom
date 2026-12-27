"""Search and page reading, against a fake web API on this machine."""

import socket
from types import SimpleNamespace

import pytest

from debate import web
from debate.tools import fetch_page, web_search

KEY = "tvly-placeholder"
STORY = "<p>Rs 2,000 notes remain legal tender, the Reserve Bank of India said on Monday. They can still be exchanged at its offices.</p>"
RESULT = {"title": "T", "url": "https://www.snopes.com/a", "content": "C", "score": 0.9}


def _call(tool, **args):
    """Text and record, as the agent loop receives them."""
    message = tool.invoke({"type": "tool_call", "id": "1", "name": tool.name, "args": args})
    return message.content, message.artifact


@pytest.fixture
def backup(monkeypatch):
    """Stands in for ddgs; `rows` is what it finds, or an exception."""
    state = SimpleNamespace(rows=[{"title": "B", "href": "https://backup.test/", "body": "b"}], queries=[])

    def text(query, max_results):
        state.queries.append(query)
        if isinstance(state.rows, Exception):
            raise state.rows
        return state.rows

    monkeypatch.setattr("ddgs.DDGS", lambda: SimpleNamespace(text=text))
    return state


def test_tavily_is_used_when_a_key_is_set(web_api, backup, monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", f" {KEY} ")
    web_api.replies["/search"] = (200, {"results": [RESULT]})
    assert web.search("q") == [web.Hit("T", "https://www.snopes.com/a", "C")]
    path, headers, body = web_api.requests[0]
    assert headers["Authorization"] == f"Bearer {KEY}" and backup.queries == []
    assert (body["query"], body["search_depth"], body["max_results"]) == ("q", "basic", 6)
    assert "include_domains" not in body


def test_sites_limit_the_search(web_api, backup, monkeypatch):
    backup.rows = [{"title": "", "href": u, "body": ""} for u in
                   ("https://snopes.com/1", "https://www.snopes.com/2", "https://notsnopes.com/3", "https://snopes.com.evil.test/4")]
    assert [h.url for h in web.search("q", sites=("snopes.com",))] == ["https://snopes.com/1", "https://www.snopes.com/2"]
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    web_api.replies["/search"] = (200, {"results": [RESULT, RESULT | {"url": "https://elsewhere.test/"}]})
    assert [h.url for h in web.search("q", sites=("snopes.com",))] == ["https://www.snopes.com/a"]
    assert web_api.requests[0][2]["include_domains"] == ["snopes.com"]


@pytest.mark.parametrize("reply", [(401, {}), (429, {}), (432, {}), (433, {}), (500, {}), (200, "not json"), (200, []), (200, {"results": None})])
def test_a_refused_key_falls_back(web_api, backup, monkeypatch, capsys, reply):
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    web_api.replies["/search"] = reply
    assert [web.search("q")[0].url for _ in range(2)] == ["https://backup.test/"] * 2
    told = capsys.readouterr().err
    assert told.count("using the backup search") == 1 and KEY not in told


def test_nothing_found_is_not_a_failure(backup):
    from ddgs.exceptions import DDGSException

    backup.rows = DDGSException("No results found.")
    assert web.search("q") == []
    assert _call(web_search, query="q") == ("No results found.", {"ok": True, "urls": []})


def test_both_engines_failing_is_a_normal_tool_error(web_api, backup, monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    web_api.replies["/search"] = (500, {})
    backup.rows = RuntimeError(f"boom {KEY}")
    text, record = _call(web_search, query="q")
    assert text.startswith("Search failed") and record == {"ok": False, "urls": []}
    assert KEY not in text


# ---------------------------------------------------------------- reading pages

@pytest.fixture
def lookups(monkeypatch):
    """Name lookups answered from a list, one per lookup; the last answer repeats. Plain addresses pass through."""
    real, answers = socket.getaddrinfo, []

    def fake(host, port, *args, **kwargs):
        if str(host).replace(".", "").isdigit():
            return real(host, port, *args, **kwargs)
        address = answers.pop(0) if len(answers) > 1 else answers[0]
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, port))]

    monkeypatch.setattr(socket, "getaddrinfo", fake)
    return answers


@pytest.fixture
def this_machine_is_public(monkeypatch):
    """Only 127.0.0.1 counts as public, so the fake pages can be read while every other rule stays real."""
    monkeypatch.setattr(web, "_is_public", lambda address: address == "127.0.0.1")


def test_connects_only_to_the_address_that_was_checked(web_api, lookups):
    """A site can answer both checks with a public address and the connection itself with a private one."""
    web_api.pages["/"] = (200, {}, "<p>secret</p>")
    lookups += ["93.184.216.34", "93.184.216.34", "127.0.0.1"]
    text, record = _call(fetch_page, url=web_api.url.replace("127.0.0.1", "rebind.test") + "/")
    assert not record["ok"] and "secret" not in text and web_api.visits == []


def test_a_redirect_to_a_private_address_is_refused(web_api, this_machine_is_public):
    web_api.pages["/"] = (302, {"location": "http://127.0.0.2:9/"}, "")
    text, record = _call(fetch_page, url=web_api.url + "/")
    assert not record["ok"] and "private" in text


def test_proxy_settings_cannot_bypass_the_check(web_api, lookups, monkeypatch):
    monkeypatch.setenv("HTTP_PROXY", web_api.url)
    lookups.append("10.0.0.1")
    monkeypatch.setattr(web, "validate_public_url", lambda url: None)  # leaves only the check made while connecting
    assert not _call(fetch_page, url="http://inside.test/")[1]["ok"]
    assert web_api.visits == []


def test_a_page_is_read_directly_when_possible(web_api, this_machine_is_public, monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    web_api.pages["/"] = (200, {}, f"<p>Body text.</p>{STORY}")
    text, record = _call(fetch_page, url=web_api.url + "/")
    assert "Body text." in text and record["ok"] and web_api.requests == []


@pytest.mark.parametrize("page", [(403, {}, ""), (200, {}, "<script>app()</script>")])
def test_a_page_that_refuses_us_is_read_by_the_second_reader(web_api, this_machine_is_public, monkeypatch, page):
    url = web_api.url + "/"
    web_api.pages["/"] = page
    web_api.replies["/extract"] = (200, {"results": [{"url": url, "raw_content": "Read for us"}], "failed_results": []})
    assert not _call(fetch_page, url=url)[1]["ok"]  # no key, no second reader
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    text, record = _call(fetch_page, url=url)
    assert "Read for us" in text and "UNTRUSTED" in text and record == {"ok": True, "urls": [url], "begins": "Read for us", "text": "Read for us"}
    assert web_api.requests[0][2]["urls"] == [url]


@pytest.mark.parametrize("status", [401, 402])
def test_login_and_payment_pages_are_not_worked_around(web_api, this_machine_is_public, monkeypatch, status):
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    web_api.pages["/"] = (status, {}, "")
    assert not _call(fetch_page, url=web_api.url + "/")[1]["ok"]
    assert web_api.requests == []


@pytest.mark.parametrize("reply", [
    (200, {"results": [], "failed_results": [{"url": "u", "error": "no"}]}), (200, {"results": [{"raw_content": " "}]}),
    (200, "not json"), (432, {}),
])
def test_a_failed_second_reader_is_a_normal_tool_error(web_api, this_machine_is_public, monkeypatch, reply):
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    web_api.pages["/"] = (403, {}, "")
    web_api.replies["/extract"] = reply
    text, record = _call(fetch_page, url=web_api.url + "/")
    assert record == {"ok": False, "urls": []} and "403" in text and KEY not in text


def test_a_file_that_is_not_text_goes_to_the_second_reader(web_api, this_machine_is_public, monkeypatch):
    web_api.pages["/study"] = (200, {"content-type": "application/pdf"}, "%PDF-1.7 junk")
    url = web_api.url + "/study"
    text, record = _call(fetch_page, url=url)
    assert not record["ok"] and "%PDF" not in text  # without a second reader, it was not read
    monkeypatch.setenv("TAVILY_API_KEY", "placeholder")
    web_api.replies["/extract"] = (200, {"results": [{"url": url, "raw_content": "The study's text"}]})
    text, record = _call(fetch_page, url=url)
    assert record["ok"] and "The study's text" in text


@pytest.mark.parametrize("address, public", [
    ("64:ff9b::a00:1", False), ("64:ff9b::808:808", True),  # IPv4 10.0.0.1 and 8.8.8.8 behind a translator
    ("fec0::1", False), ("::127.0.0.1", False), ("2606:4700::1111", True)])
def test_private_addresses_in_unusual_forms_are_refused(address, public):
    assert web._is_public(address) is public


@pytest.mark.parametrize("html", [
    f"<title>Ministry</title><form id='aspnetForm'><input>{STORY}<button>Search</button></form>",
    f"<title>News</title><nav><form><input></nav>{STORY}",
    f"<title>News</title><nav><ul><li>Home</ul><article>{STORY}</article>"])
def test_forms_and_unclosed_menus_do_not_hide_the_page(html):
    text = web.html_to_text(html)
    assert "remain legal tender" in text and "Search" not in text and "Home" not in text


def test_the_headline_of_an_article_is_kept_and_the_sites_own_header_is_not():
    text = web.html_to_text(f"<header>Site name</header><article><header><h1>The headline</h1></header>{STORY}</article><footer>Imprint</footer>")
    assert "The headline" in text and "Site name" not in text and "Imprint" not in text


def _pages(monkeypatch, page, second):
    """`page` is what our reader finds, `second` what Tavily finds."""
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    monkeypatch.setattr(web, "_get_page", lambda url: (page, True))
    asked = []
    monkeypatch.setattr(web, "_fetch_with_tavily", lambda url, key: asked.append(url) or second)
    return asked


def test_a_page_with_only_a_title_is_given_to_the_second_reader(monkeypatch):
    page = "<title>News app</title><div id=root>Loading...</div><script>x()</script>"
    asked = _pages(monkeypatch, page, "The whole story, read by the second reader.")
    assert web.read_page("https://a.example/") == "The whole story, read by the second reader." and len(asked) == 1
    _pages(monkeypatch, page, "")
    assert "Loading" in web.read_page("https://a.example/")  # a short page is better than none
    _pages(monkeypatch, "<title>News app</title><script>x()</script>", "")
    with pytest.raises(web.PageError, match="no readable text"):
        web.read_page("https://a.example/")
    assert _pages(monkeypatch, STORY, "other") == [] and "legal tender" in web.read_page("https://a.example/")
