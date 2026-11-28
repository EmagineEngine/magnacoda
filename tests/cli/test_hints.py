"""? typed alone at a question: hints, then the same question again (questions.py); at the scan
options questions, help's scan hints section."""

import re

import click
from click.testing import CliRunner

from magnacoda import cli, questions
from magnacoda.browser import redirects
from magnacoda.cli import main, scan_cmd
from magnacoda.help_sections import help_file_text, load_help, scan_hints
from magnacoda.pager import reference
from magnacoda.pager.screen import section_matches
from tests.cli.test_screen import _fake_run


def _asked(typed: str, question) -> tuple[object, str]:
    """What `question()` returns with `typed` as the answers, and everything it printed."""

    @click.command()
    def command() -> None:
        click.echo(repr(question()))

    result = CliRunner().invoke(command, input=typed)
    return result, result.output


def test_question_mark_gives_automatic_hints_and_asks_again():
    result, out = _asked(
        "?\n\n",
        lambda: questions.ask("Add a shortcut to", type=click.Choice(["menu", "skip"]), default="skip"),
    )
    assert "You can type: menu, skip.\nEnter takes skip.\nq or Ctrl+C cancels." in out
    assert out.count("Add a shortcut to") == 2 and out.rstrip().endswith("'skip'")

    _, out = _asked("?\ny\n", lambda: questions.ask_yes_no("Update now?", default=True))
    assert "You can type y or n.\nEnter takes yes.\nq or Ctrl+C cancels." in out and "True" in out


def test_where_enter_cancels_the_hints_say_so():
    _, out = _asked("?\n2\n", lambda: cli._pick_number("Type a number", 3))
    assert "You can type a number from 1 to 3.\nEnter, q or Ctrl+C cancels." in out


def test_a_written_hint_comes_first():
    hint = "A has the fewest criteria and AAA the most. Few sites meet all of AAA."
    _, out = _asked(
        "?\n\n", lambda: questions.ask("WCAG level", type=click.Choice(["A", "AA"]), default="AA", hint=hint)
    )
    assert f"{hint}\nYou can type: A, AA." in out


def test_the_wizard_gives_its_written_hints():
    typed = "https://example.com/\n?\n\n\n\n\nn\n"
    out = " ".join(CliRunner().invoke(main, ["wizard"], input=typed).output.split())
    assert "Few sites meet all of AAA. You can type: A, AA, AAA. Enter takes AA." in out


def _scan(monkeypatch, tmp_path, args, typed):
    seen: list = []
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "run_scan", _fake_run(seen))
    monkeypatch.setattr(cli, "_is_interactive", lambda: True)
    monkeypatch.setattr(redirects, "check_address", lambda url, **kw: None)
    monkeypatch.setenv("MAGNACODA_PAGER", "off")
    return CliRunner().invoke(main, ["scan", *args], input=typed).output, seen


def test_question_mark_gives_scan_hints_at_the_options_and_examples_at_the_address(monkeypatch, tmp_path):
    out, seen = _scan(monkeypatch, tmp_path, ["example.com"], "?\ndefaults\n")
    assert scan_hints() in out and seen
    out, seen = _scan(monkeypatch, tmp_path, [], "?\nexample.com\ndefaults\n")
    assert "such as example.com, example.com/about," in out and scan_hints() not in out and seen


def test_an_address_with_a_question_mark_is_scanned(monkeypatch, tmp_path):
    out, seen = _scan(monkeypatch, tmp_path, ["example.com/?a=b"], "defaults\n")
    assert seen and seen[0].url == "https://example.com/?a=b" and scan_hints() not in out


def test_every_option_the_scan_hints_name_is_a_scan_option():
    named = set(re.findall(r"(?<![\w-])(--?[a-z][\w-]*)", reference.sections(help_file_text())["scan hints"]))
    options = {
        opt for param in scan_cmd.params for opt in (*param.opts, *getattr(param, "secondary_opts", []))
    }
    assert named and named <= options, named - options


def test_help_hints_names_the_scan_hints_and_help_scan_still_the_scan_section():
    names = load_help()[0]
    assert (
        section_matches(names, "hints") == section_matches(names, "scan hints") == [names.index("scan hints")]
    )
    assert section_matches(names, "scan") == [names.index("scan")]
