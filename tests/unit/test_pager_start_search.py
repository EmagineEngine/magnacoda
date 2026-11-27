"""Opening the viewer on a search (`search DOC WORDS`), and the places printed where there's no viewer."""

from magnacoda.pager import found_in
from magnacoda.pager.formats import MARKDOWN
from magnacoda.pager.screen import Action, PagerState


def _state() -> PagerState:
    sections = [("One", ["nothing here"] * 30), ("Two", ["a needle", *["hay"] * 30, "another needle"])]
    return PagerState(sections, height=12)


def test_it_lands_on_the_first_match_and_n_and_p_go_through_the_rest():
    state = _state()
    assert state.start_search("Needle")
    assert (state.index, state.match, state.search) == (1, 0, "Needle")
    assert state.handle("n") is Action.REDRAW and state.match == 1 and state.top > 0
    state.handle("p")
    assert state.match == 0 and state.top == 0


def test_no_match_leaves_the_page_as_it_was():
    state = _state()
    assert not state.start_search("pin") and not state.search and state.index == 0


def test_found_in_gives_each_paragraph_with_its_section():
    intro = "Nothing.\n\nOne *Playwright*\nline wrapped."
    sections = [("Intro", intro), ("Setup", "- install playwright\n- other")]
    assert found_in(sections, "playwright line", MARKDOWN) == [("Intro", "One Playwright line wrapped.")]
    assert [name for name, _ in found_in(sections, "playwright", MARKDOWN)] == ["Intro", "Setup"]
