import pytest

from debate.tools import calculator, fetch_page, html_to_text, safe_eval, validate_public_url


def test_calculator_basic():
    assert safe_eval("(1200 * 0.18) / 12") == pytest.approx(18)
    assert "= 18" in calculator.invoke({"expression": "(1200 * 0.18) / 12"})


@pytest.mark.parametrize("bad", ["__import__('os').system('id')", "open('x')", "2 ** 100000", "a + 1"])
def test_calculator_rejects_unsafe(bad):
    assert calculator.invoke({"expression": bad}).startswith("Error")


def test_calculator_result_too_large_to_format_is_an_error_not_a_crash():
    assert calculator.invoke({"expression": "(10**100)**4"}).startswith("Error")


@pytest.mark.parametrize(
    "huge",
    ["(10**100)**100", "(10**100)**30 * (10**100)**30", "((((10**100)**100)**100)**100)**100", "(-(10**100))**100"],
)
def test_calculator_refuses_huge_results_before_computing_them(huge):
    with pytest.raises(ValueError, match="too large"):
        safe_eval(huge)
    assert calculator.invoke({"expression": huge}).startswith("Error")


def test_calculator_still_allows_large_intermediate_values():
    assert safe_eval("(10**100)**5 / (10**100)**4") == pytest.approx(1e100)
    assert safe_eval("2 ** -2") == 0.25
    assert safe_eval("1.05 ** 30") == pytest.approx(4.321942)


@pytest.mark.parametrize(
    "url",
    ["file:///etc/passwd", "ftp://example.com/x", "http://127.0.0.1:8000/", "http://localhost/admin", "http://169.254.169.254/latest/meta-data", "not a url"],
)
def test_fetch_guard_blocks_unsafe_urls(url):
    assert validate_public_url(url) is not None


@pytest.mark.parametrize("url", ["http://example.com:99999/", "http://127.0.0.1:99999/", "http://[bad/", f"http://{'a' * 70}.com/"])
def test_fetch_page_malformed_url_is_an_error_not_a_crash(url):
    assert fetch_page.invoke({"url": url}).startswith("Cannot fetch: ")


def test_html_to_text_strips_scripts_and_nav():
    html = "<html><nav>MENU</nav><script>evil()</script><h1>Title</h1><p>Body text.</p></html>"
    text = html_to_text(html)
    assert "Title" in text and "Body text." in text
    assert "evil" not in text and "MENU" not in text


@pytest.mark.parametrize("expression, shown", [
    ("8123456789 - 1", "= 8123456788"), ("1/3", "= 0.333333333333"), ("0.1 + 0.2", "= 0.3"), ("1234567.89 * 2", "= 2469135.78")])
def test_calculator_does_not_round_away_digits(expression, shown):
    assert calculator.invoke({"expression": expression}).endswith(shown)


@pytest.mark.parametrize("expression", ["(-8)**0.5", "1e308 * 10"])
def test_calculator_refuses_results_that_are_no_ordinary_number(expression):
    assert calculator.invoke({"expression": expression}).startswith("Error")


@pytest.mark.parametrize("expression", ["50% + 10", "50 % -3"])
def test_a_percent_sign_is_not_silently_a_remainder(expression):
    text = calculator.invoke({"expression": expression})
    assert "Error" in text and "/100" in text
    assert calculator.invoke({"expression": "17 % 5"}).endswith("= 2")
