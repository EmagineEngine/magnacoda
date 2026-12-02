import pytest

from magnacoda.browser.blocking import let_through

PAGE = "https://www.example.com/shop"


@pytest.mark.parametrize(
    ("method", "kind", "url", "allowed"),
    [
        ("GET", "fetch", "https://www.example.com/api/menu", True),
        ("GET", "xhr", "https://api.example.com/menu", True),
        ("GET", "script", "https://cdn.other.net/dialog.js", True),
        ("GET", "fetch", "https://tracker.other.net/collect", False),
        ("POST", "fetch", "https://www.example.com/api/subscribe", False),
        ("GET", "document", "https://www.example.com/other", False),
        ("GET", "fetch", "https://notexample.com/api", False),
    ],
)
def test_only_what_shows_a_menu_or_dialog_gets_through(method, kind, url, allowed):
    assert let_through(method, kind, url, PAGE) is allowed
