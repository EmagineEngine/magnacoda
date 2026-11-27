"""w in the viewer: open the section showing on the web, after asking."""

from magnacoda import documents
from magnacoda.help_sections import ADDON_MARK, web_pages
from magnacoda.pager.screen import Action, PagerState

PAGES = {"One": "https://site.test/doc/one"}


def _state() -> PagerState:
    return PagerState([("One", ["text"] * 20), ("Two", ["more"])], height=12, web_pages=PAGES)


def test_w_asks_and_y_opens_the_page_keeping_the_hint_rows():
    state = _state()
    rows = state.status_rows(100)
    assert state.handle("w") is Action.REDRAW
    asking = state.status_rows(100)
    assert asking[0].startswith("Read on the web?") and asking[1:] == rows[1:]
    assert state.handle("y") is Action.OPEN_LINK and state.opening == PAGES["One"]


def test_enter_or_any_other_key_says_no_and_does_nothing_else():
    for key in ("enter", "q"):
        state = _state()
        state.handle("w")
        assert state.handle(key) is Action.REDRAW and not state.asking_web and state.index == 0


def test_a_section_with_no_page_says_so_and_a_document_with_none_has_no_w():
    state = _state()
    state.index = 1
    state.handle("w")
    assert state.status_rows(100)[0] == "This section isn't on the web."
    assert PagerState([("One", ["text"])], height=12).handle("w") is Action.NOTHING


def test_magnacodas_own_documents_have_pages_on_magnacoda_dev_and_other_files_none(tmp_path):
    sections = [("Introduction", ""), ("Starting *magnacoda*", ""), ("URL rules", "")]
    pages = web_pages(documents.locate("manual.md"), sections, "Introduction")
    assert pages == {
        "Introduction": "https://magnacoda.dev/manual",
        "Starting *magnacoda*": "https://magnacoda.dev/manual/starting-magnacoda",
        "URL rules": "https://magnacoda.dev/manual/url-rules",
    }
    help_pages = web_pages(documents.locate("help.md"), [("scan", ""), ("fav" + ADDON_MARK, "")], "")
    assert help_pages == {"scan": "https://magnacoda.dev/help/scan"}
    assert web_pages(tmp_path / "README.md", sections, "Introduction") == {}


def test_w_takes_cs_place_in_short_hints_and_a_small_window_shows_every_key_as_a_letter():
    state = _state()
    state.colors = [("own", ""), ("green", "")]
    assert "w web" in state.status_rows(70)[0] and "c colors" not in state.status_rows(70)[0]
    assert state.status_rows(30)[0] == "1/2 g / w c ← → Esc"
