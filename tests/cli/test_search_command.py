"""search, help COMMAND, and the search offered when help, docs or readme has no such section."""

import pytest
from click.testing import CliRunner

from magnacoda import cli, help_sections
from magnacoda.cli import main


@pytest.fixture
def opened(monkeypatch):
    """What the viewer was asked to show: (title bar, start section, start search)."""
    shown = []
    monkeypatch.setenv("MAGNACODA_PAGER", "on")
    monkeypatch.setattr(help_sections, "pager_available", lambda **_: True, raising=False)

    def fake_show(sections, options, *args, **kwargs):
        shown.append((options.title_bar, kwargs.get("start_at"), kwargs.get("start_search", "")))

    monkeypatch.setattr(help_sections, "show", fake_show)
    return shown


def _run(args, monkeypatch, interactive=False, input=None):
    monkeypatch.setattr(cli, "_is_interactive", lambda: interactive)
    result = CliRunner().invoke(main, args, input=input)
    return result, " ".join(result.output.split())


def test_search_doc_words_opens_that_document_on_its_first_match(monkeypatch, opened):
    result, _ = _run(["search", "docs", "playwright"], monkeypatch)
    assert result.exit_code == 0 and opened[0][2] == "playwright" and opened[0][0].endswith("Manual")


def test_a_first_word_that_names_no_document_is_part_of_the_search(monkeypatch, opened):
    _, out = _run(["search", "saved", "login"], monkeypatch, interactive=True, input="1\n")
    assert "Search which document for 'saved login'?" in out
    assert opened[0][2] == "saved login" and opened[0][0].endswith("Help")


def test_enter_at_the_list_cancels(monkeypatch, opened):
    result, _ = _run(["search", "login"], monkeypatch, interactive=True, input="\n")
    assert result.exit_code != 0 and not opened


def test_no_match_says_so_without_opening(monkeypatch, opened):
    result, out = _run(["search", "manual", "zzqq"], monkeypatch)
    assert result.exit_code == 1 and out == "No 'zzqq' in the manual." and not opened


def test_with_paging_off_it_prints_the_matching_lines_under_their_sections(monkeypatch):
    monkeypatch.setenv("MAGNACODA_PAGER", "off")
    _, out = _run(["search", "help", "logout", "all"], monkeypatch)
    assert out.startswith("commands logout, logout SITE, logout all") and "overview" not in out


def test_help_command_opens_the_commands_section_at_its_entry(monkeypatch, opened):
    names, _ = help_sections.load_help()
    for command in ("login", "logout", "q", "cls", "view"):
        _run(["help", command], monkeypatch)
    assert {start for _, start, _ in opened} == {names.index("commands")}


def test_every_command_has_an_entry_in_help():
    entries = help_sections.command_entries(help_sections.load_help()[1]["commands"])
    hidden = {name for name, command in main.commands.items() if command.hidden} | {"shell"}
    assert set(main.commands) - hidden <= set(entries)


def test_no_such_section_offers_a_search_to_someone_at_the_keyboard(monkeypatch, opened):
    _, out = _run(["docs", "zzqq", "playwright"], monkeypatch, interactive=True, input="\n")
    assert "Manual has no section named 'zzqq playwright'. Search the manual for it instead?" in out
    assert "No 'zzqq playwright' in the manual." in out


def test_yes_searches_and_no_lists_the_sections(monkeypatch, opened):
    _run(["help", "saved login"], monkeypatch, interactive=True, input="y\n")
    assert opened[-1][2] == "saved login"
    result, out = _run(["readme", "zzqq"], monkeypatch, interactive=True, input="n\n")
    assert result.exit_code == 1 and "Its sections:" in out


def test_scripts_get_the_error_and_no_question(monkeypatch, opened):
    result, out = _run(["help", "zzqq"], monkeypatch)
    assert result.exit_code == 1 and "Search" not in out and "Its sections:" in out
