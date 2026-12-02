import pytest
from click.testing import CliRunner
from rich.console import Console

from magnacoda import cli, news
from magnacoda.cli import main


@pytest.mark.parametrize(
    ("typed", "said"),
    [
        ("shell", "Already in the magnacoda shell"),
        ("scan not-a-url", "No website or computer named 'not-a-url' was found."),
        ("scan http://x --ai bogus", "not one of"),
        ('scan "unterminated', "unable to parse"),
        ("--help", "Only inside the shell:"),
    ],
)
def test_a_mistake_says_what_went_wrong_and_the_session_goes_on(typed, said):
    result = CliRunner().invoke(main, ["shell"], input=f"{typed}\nexit\n")
    assert result.exit_code == 0 and said in result.output


@pytest.mark.parametrize("typed", ["", "\n\n   \nexit\n"])  # Ctrl+D at once; blank lines first
def test_the_shell_ends_cleanly_without_exit_and_skips_blank_lines(typed):
    assert CliRunner().invoke(main, ["shell"], input=typed).exit_code == 0


def test_the_shell_starts_with_a_welcome_and_no_list_of_commands():
    result = CliRunner().invoke(main, ["shell"], input="exit\n")
    assert result.exit_code == 0
    assert "Welcome to magnacoda v" in result.output and 'Type "menu" to get started.' in result.output
    assert "Commands:" not in result.output and "Tip:" not in result.output


@pytest.mark.parametrize(
    ("outcome", "version", "said"),
    [
        ("latest", "", "You have the latest version."),
        ("update", "0.9.0", "Update to v0.9.0 available (type update)."),
        ("dev", "", "This is a development build ("),
        ("timeout", "", "Update check timed out. magnacoda will check again at next launch."),
        ("failed", "", "Couldn't check for updates. magnacoda will check again at next launch."),
    ],
)
def test_the_start_says_what_the_daily_update_check_found(monkeypatch, outcome, version, said):
    monkeypatch.setattr(news, "start_check_due", lambda: True)
    monkeypatch.setattr(news, "start_check", lambda: news.StartCheck(outcome, version))
    result = CliRunner().invoke(main, ["shell"], input="exit\n")
    assert result.exit_code == 0 and "Checking for updates..." in result.output and said in result.output
    assert result.output.index("Welcome to") < result.output.index("Checking for updates...")


@pytest.mark.parametrize(
    ("line", "plain"),
    [
        (".help", "help"),
        (".exit", "exit"),
        (".scan x", "scan x"),
        ("./here", "./here"),
        ("..", ".."),
        (".5", ".5"),
    ],
)
def test_a_leading_period_before_a_word_is_dropped(line, plain):
    assert cli._without_dot(line) == plain


def test_dot_commands_work_in_the_shell_like_the_plain_ones():
    result = CliRunner().invoke(main, ["shell"], input=".menu\n.exit\n")
    assert result.exit_code == 0 and "Commands:" in result.output
    assert "No such command" not in result.output and "Unknown" not in result.output


@pytest.mark.parametrize("columns", ["30", "44"])
def test_the_menu_wraps_at_whole_words_and_between_commands_in_a_narrow_window(monkeypatch, columns):
    monkeypatch.setenv("COLUMNS", columns)
    output = CliRunner().invoke(main, ["shell"], input="menu\nexit\n").output
    start = output.index("magnacoda accessibility")
    banner = output[start : output.index("\n\n", start)].splitlines()
    assert all(len(line) <= int(columns) for line in banner) and len(banner) > 2
    assert all(line.startswith("  ") for line in banner[1:] if not line.startswith("Commands:"))
    assert not any(line.strip().startswith("·") or line.strip().endswith("·") for line in banner)
    words = " ".join(line.strip() for line in banner).replace(" · ", " ").split()
    assert words[-8:] == ["wizard", "scan", "help", "setup", "review", "update", "about", "menu"]
    assert "command, or exit to leave." in " ".join(words)


@pytest.mark.parametrize("exit_word", ["exit", "quit", "q"])
def test_shell_accepts_any_exit_word(exit_word):
    result = CliRunner().invoke(main, ["shell"], input=f"{exit_word}\n")
    assert result.exit_code == 0


def test_errors_before_any_error_says_there_is_nothing_to_show():
    result = CliRunner().invoke(main, ["shell"], input="errors\nexit\n")
    assert "No errors are saved: nothing unexpected has gone wrong" in result.output


def test_an_unexpected_error_is_one_short_message_and_errors_shows_it(monkeypatch):
    from magnacoda import cli

    def broken() -> str:
        raise RuntimeError("boom")

    monkeypatch.setattr(cli, "about_text", broken)
    result = CliRunner().invoke(main, ["shell"], input="about\nDetails\nexit\n")  # details: the older name
    out = " ".join(result.output.split())
    assert "Something went wrong. Please report it at magnacoda.dev/contact" in out
    assert "Type errors to see the details." in out and "Error: boom Type" not in out
    assert out.count("Traceback") == 1  # only the one `errors` shows
    assert "From: about" in out and "RuntimeError: boom" in out and "magnacoda " in out


def test_a_scan_that_crashes_in_the_shell_is_saved_without_cookie_values(monkeypatch, tmp_path):
    from magnacoda import cli

    monkeypatch.chdir(tmp_path)

    def broken(config, *, consent_given=False):
        raise RuntimeError("Target page, context or browser has been closed")

    monkeypatch.setattr(cli, "run_scan", broken)
    lines = "scan http://example.test --cookie session=secret123\nerrors\nexit\n"
    out = " ".join(CliRunner().invoke(main, ["shell"], input=lines).output.split())
    assert "Something went wrong." in out and "Type errors to see the details." in out and "-v" not in out
    assert "Traceback" in out and "From: scan http://example.test --cookie" in out
    assert "secret123" not in out


def test_errors_on_and_off_change_the_setting(tmp_path):
    from magnacoda import preferences

    assert CliRunner().invoke(main, ["errors", "on"]).exit_code == 0
    assert preferences.load().show_errors is True
    assert CliRunner().invoke(main, ["errors", "off"]).exit_code == 0
    assert preferences.load().show_errors is False


@pytest.mark.integration
def test_shell_runs_a_real_scan_then_keeps_prompting(fixture_server):
    lines = f"scan {fixture_server}/clean_page.html --fail-on none\nexit\n"
    result = CliRunner().invoke(main, ["shell"], input=lines)
    assert result.exit_code == 0
    assert "Found no problems the automated checks can see" in result.output


@pytest.mark.parametrize(
    ("args", "installed", "shown"),
    [
        (["shell"], False, True),
        (["shell"], True, False),
        ([], True, False),  # magnacoda alone starts the shell
        (["shell", "--force-setup-notice"], True, True),
        (["--force-setup-notice"], True, True),
    ],
)
def test_the_chromium_notice_shows_when_it_is_missing_or_asked_for(monkeypatch, args, installed, shown):
    monkeypatch.setattr(cli, "_chromium_probably_installed", lambda: installed)
    result = CliRunner().invoke(main, args, input="exit\n")
    assert result.exit_code == 0 and "Welcome to magnacoda" in result.output  # the shell, not a scan
    assert ("Chromium isn't installed yet" in result.output) is shown


@pytest.mark.parametrize(("answer", "runs_setup"), [("\n", True), ("n\n", False)])
def test_at_a_terminal_the_first_shell_offers_to_run_setup(monkeypatch, answer, runs_setup):
    import click

    monkeypatch.setattr(cli, "_chromium_probably_installed", lambda: False)
    monkeypatch.setattr(cli, "_is_interactive", lambda: True)
    ran = []
    monkeypatch.setitem(main.commands, "setup", click.Command("setup", callback=lambda: ran.append(True)))

    result = CliRunner().invoke(main, ["shell"], input=answer + "exit\n")

    assert "Set it up now? [Y/n]" in result.output and result.exit_code == 0
    assert "run setup first" not in result.output  # it's offered, not asked for
    assert ran == ([True] if runs_setup else [])


@pytest.mark.parametrize(
    ("installed", "args"), [(True, ["shell"]), (False, ["shell", "--force-setup-notice"])]
)
def test_the_shell_offers_setup_only_when_chromium_is_missing(monkeypatch, installed, args):
    monkeypatch.setattr(cli, "_chromium_probably_installed", lambda: installed)
    monkeypatch.setattr(cli, "_is_interactive", lambda: True)
    assert "Set it up now?" not in CliRunner().invoke(main, args, input="exit\n").output


def test_the_chromium_notice_comes_at_the_start_and_under_the_commands_instead_of_a_tip(monkeypatch):
    monkeypatch.setattr(cli, "_chromium_probably_installed", lambda: False)
    output = CliRunner().invoke(main, ["shell"], input="menu\nexit\n").output
    assert output.count("Chromium isn't installed yet") == 2 and "Tip:" not in output
    assert (
        output.index("Welcome to") < output.index("Chromium isn't installed yet") < output.index("Commands:")
    )
    assert output.index("Commands:") < output.rindex("Chromium isn't installed yet")


@pytest.mark.parametrize(("word", "banners"), [("menu", 1), ("Menu", 1), ("clear", 0), ("CLS", 0)])
def test_menu_shows_the_commands_and_clear_does_not_in_any_capitalization(word, banners):
    result = CliRunner().invoke(main, ["shell"], input=f"{word}\nexit\n")
    assert result.output.count("accessibility scanner - type a command") == banners


FEED = "\x1b[H"  # a page feed ends by moving to the top of the fed (empty) screen
ERASE = ("\x1b[2J", "\x1b[3J")  # clearing the screen or the scrollback: never in the teletype style


def _after_start(output: str) -> str:
    """What follows the page feed the shell starts with."""
    fed, rest = output.split(FEED, 1)
    assert fed.strip("\n") == ""
    return rest


def test_the_shell_starts_on_a_fresh_page_without_color(monkeypatch):
    _terminal_shell(monkeypatch)
    env = {"FORCE_COLOR": "1", "TERM": "xterm"}
    output = CliRunner().invoke(main, ["shell"], input="exit\n", env=env).output
    output = _after_start(output)
    assert output.startswith("Welcome to \x1b[3mmagnacoda") and FEED not in output
    start = output.split("exit")[0]
    assert "\x1b[3mmagnacoda\x1b[0m v" in start  # the name in italics
    assert "\x1b[3" not in start.replace("\x1b[3m", "") and "\x1b[H" not in start  # no color, no page


def test_only_the_prompts_arrow_is_blue(monkeypatch):
    from magnacoda import name_color

    prompts = []
    monkeypatch.setattr(name_color, "background", lambda console: "#1e1e1e")
    monkeypatch.setattr(name_color, "style", lambda console, background: "bold #6cb6ff")
    monkeypatch.setattr(cli.Console, "input", lambda self, prompt="": prompts.append(prompt) or "exit")
    CliRunner().invoke(main, ["shell"])
    assert prompts == ["[italic]magnacoda[/italic] [#6cb6ff]»[/#6cb6ff] "]


def test_each_commands_output_has_one_blank_line_above_and_below_and_enter_alone_none():
    output = CliRunner().invoke(main, ["shell"], input="errors\n\nbogus\nmenu\nexit\n").output
    prompt = "magnacoda » "
    assert f"{prompt}\nNo errors are saved: nothing unexpected has gone wrong.\n\n{prompt}" in output
    assert f"{prompt}{prompt}" in output  # Enter alone: the next prompt, nothing between
    assert "\nError: bogus isn't" in output and "type scan bogus.\n\n" + prompt in output  # errors too
    assert "\n\n\n" not in output  # never two blank lines


def test_the_help_viewers_screen_does_not_count_as_output():
    tail = cli._Tail(("<ENTER>", "<LEAVE>"))
    tail.noted("magnacoda » help\n\n")
    tail.noted("<ENTER>a whole page of help without a blank line at the end<LEAVE>")
    assert cli._Tail._CODES.sub("", tail.text).endswith("help\n\n")


def test_launch_clear_is_skipped_when_output_is_not_a_terminal():
    result = CliRunner().invoke(main, ["shell"], input="exit\n")
    assert "\x1b[" not in result.output


def _terminal_shell(monkeypatch):
    from rich.console import Console

    monkeypatch.setattr(Console, "is_terminal", property(lambda self: True))


def test_output_continues_below_without_a_new_banner_per_command(monkeypatch):
    _terminal_shell(monkeypatch)
    output = _after_start(CliRunner().invoke(main, ["shell"], input="--version\n--version\nexit\n").output)
    assert FEED not in output  # commands print below, like a printer
    assert "accessibility scanner - type a command" not in output
    assert output.index("Welcome to") < output.index("magnacoda, version")
    assert output.count("magnacoda, version") == 2


def test_clear_feeds_a_page_without_erasing_and_menu_prints_below(monkeypatch):
    _terminal_shell(monkeypatch)
    output = _after_start(CliRunner().invoke(main, ["shell"], input="--version\nclear\nmenu\nexit\n").output)
    assert output.count(FEED) == 1 and output.count("accessibility scanner - type a command") == 1
    assert output.index("magnacoda, version") < output.index(FEED) < output.index("accessibility scanner")
    assert not any(code in output for code in ERASE)  # earlier output stays in the scrollback


@pytest.mark.parametrize(
    ("typed", "first_words"),
    [
        ("about", "Author:"),
        ("wizard\nq", "Page to scan"),
        ("review", "No saved scans"),
        ("Scan", "Missing argument 'URL'."),
        ("update", "development install"),
        ("setup", "Chromium"),
    ],
)
def test_commands_stack_below_the_last_without_a_new_page_or_the_banner(
    monkeypatch, tmp_path, typed, first_words
):
    monkeypatch.chdir(tmp_path)
    _terminal_shell(monkeypatch)
    output = _after_start(CliRunner().invoke(main, ["shell"], input=f"--version\n{typed}\nexit\n").output)
    assert FEED not in output and "accessibility scanner - type a command" not in output
    assert output.index("magnacoda, version") < output.index(first_words)
    assert not any(code in output for code in ERASE)


def test_piped_sessions_never_clear_or_print_the_banner_for_a_section():
    result = CliRunner().invoke(main, ["shell"], input="about\nabout\nexit\n")
    assert "\x1b[" not in result.output
    assert "accessibility scanner - type a command" not in result.output


def test_banner_words_use_the_normal_color_and_only_the_dots_are_dim():
    env = {"FORCE_COLOR": "1", "TERM": "xterm"}
    output = CliRunner().invoke(main, ["shell"], input="menu\nexit\n", env=env).output
    assert "or exit to leave." in output  # normal color: dim gray can be too faint to read
    assert "\x1b[1mCommands:\x1b[0m wizard \x1b[2m·\x1b[0m scan" in output  # bold label, dim dots only
    assert "\x1b[2mwizard" not in output


def test_notices_are_indented_set_apart_and_use_bold_not_a_color():
    env = {"FORCE_COLOR": "1", "TERM": "xterm", "COLUMNS": "80"}
    output = CliRunner().invoke(main, ["shell", "--force-setup-notice"], input="exit\n", env=env).output
    lines = output.splitlines()
    first = next(i for i, line in enumerate(lines) if "Chromium isn't installed yet" in line)
    assert lines[first - 1] == "" and lines[first].startswith(
        "    \x1b[1mChromium isn't installed yet\x1b[0m"
    )
    notice = lines[first : lines.index("", first)]
    assert len(notice) > 1 and all(line.startswith("    ") and line == line.rstrip() for line in notice)
    assert "\x1b[33m" not in output  # no yellow (or any fixed color) for notices


def test_an_old_windows_console_feeds_a_page_with_cls_and_gets_no_control_codes(monkeypatch):
    import io

    from magnacoda import teletype

    ran = []
    monkeypatch.setattr(teletype.os, "system", lambda command: ran.append(command) or 0)
    out = io.StringIO()
    teletype.page_feed(Console(file=out, force_terminal=True, legacy_windows=True))
    assert ran == ["cls"] and "\x1b" not in out.getvalue()  # no ←[ codes left on screen


def test_a_modern_console_feeds_one_screen_of_blank_lines_then_goes_to_the_top(monkeypatch):
    import io

    from magnacoda import teletype

    monkeypatch.setattr(teletype.os, "system", lambda command: pytest.fail("must not run cls"))
    out = io.StringIO()
    teletype.page_feed(Console(file=out, force_terminal=True, legacy_windows=False, height=30))
    assert out.getvalue() == "\n" * 30 + "\x1b[H"


def test_the_windows_console_setup_does_nothing_elsewhere():
    from magnacoda import winconsole

    assert winconsole.enable_virtual_terminal() is True  # not Windows: nothing to switch on


@pytest.mark.parametrize("typed", ["magnacoda", "Magnacode", "MAGNACONDA"])
def test_typing_the_program_name_inside_the_shell_names_the_real_paths(typed):
    output = CliRunner().invoke(main, ["shell"], input=f"{typed}\nexit\n").output
    assert "Obvious paths: help, scan URL, wizard." in output
    assert "Error" not in output and "Did you mean" not in output


@pytest.mark.parametrize(
    ("typed", "said"),
    [
        ("xyzzy", "Nothing happens."),
        ("LOOK", "maze of twisty"),
        ("i", "carrying one magnacoda shell"),
        ("n", "can't go"),
        ("West", "can't go"),
    ],
)
def test_adventure_words_get_an_answer_and_the_real_paths(typed, said):
    output = CliRunner().invoke(main, ["shell"], input=f"{typed}\nexit\n").output
    assert said in output and "Obvious paths: help, scan URL, wizard." in output
    assert "Error" not in output


def test_the_lines_come_in_turn_then_nothing_happens_for_good():
    from magnacoda.cli import _ALREADY_HERE

    output = CliRunner().invoke(main, ["shell"], input="magnacoda\n" * 7 + "exit\n").output
    said = [part.split("\n")[0] for part in output.split("magnacoda » \n")[1:8]]  # input is not echoed here
    expected = [line.format(name="magnacoda") for line in _ALREADY_HERE]
    assert said == [*expected, "Nothing happens.", "Nothing happens."]


def test_a_command_typed_with_the_program_name_in_front_runs_as_it_would_outside(monkeypatch):
    from magnacoda import cli
    from tests.cli.test_screen import _fake_run

    seen: list = []
    monkeypatch.setattr(cli, "run_scan", _fake_run(seen))
    output = (
        CliRunner()
        .invoke(main, ["shell"], input="magnacoda scan https://a.test -y\nmagnacode shell\nexit\n")
        .output
    )
    assert [config.url for config in seen] == ["https://a.test"]
    assert "Already in the magnacoda shell." in output


def test_a_scan_from_saved_settings_prints_below_without_a_page(monkeypatch, tmp_path):
    from magnacoda import cli, history
    from magnacoda.browser import redirects
    from tests.cli.test_screen import _fake_run

    monkeypatch.chdir(tmp_path)
    _terminal_shell(monkeypatch)
    monkeypatch.setattr(cli, "run_scan", _fake_run([]))
    monkeypatch.setattr(cli, "_is_interactive", lambda: True)
    monkeypatch.setattr(redirects, "check_address", lambda url, **kw: None)
    history.ensure_file()
    history.history_path().write_text(
        history.HEADER + "- 2026-10-17 09:00 `scan https://example.com --level AAA --ai off`\n"
    )
    # scan example.com: its recent scans, the first, Enter (no changes)
    output = CliRunner().invoke(main, ["shell"], input="scan example.com\nrecent\n1\n\nexit\n").output
    assert "Recent scans of example.com" in output and FEED not in _after_start(output)


def test_q_and_ctrl_c_at_the_prompt_ask_before_leaving(monkeypatch):
    monkeypatch.setattr(cli, "_is_interactive", lambda: True)
    typed = iter(["q", KeyboardInterrupt, "q"])

    def fake_input(self, prompt=""):
        line = next(typed)
        if line is KeyboardInterrupt:
            raise KeyboardInterrupt
        return line

    monkeypatch.setattr(cli.Console, "input", fake_input)
    # q: n stays; Ctrl+C: q stays; q: y leaves
    result = CliRunner().invoke(main, ["shell"], input="n\nq\ny\n")
    assert result.output.count("Leave magnacoda? [y/N]") == 3 and result.exit_code == 0


def test_exit_and_quit_leave_at_once(monkeypatch):
    monkeypatch.setattr(cli, "_is_interactive", lambda: True)
    for word in ("exit", "quit"):
        result = CliRunner().invoke(main, ["shell"], input=f"{word}\n")
        assert "Leave magnacoda?" not in result.output and result.exit_code == 0


def test_other_launch_options_typed_in_the_shell_start_no_second_shell():
    result = CliRunner().invoke(main, ["shell"], input="--force-setup-notice\nexit\n")
    assert "works when you start magnacoda" in result.output and result.output.count("Welcome to") == 1


def test_enter_alone_says_nothing_happens_every_third_time():
    output = CliRunner().invoke(main, ["shell"], input="\n" * 7 + "--version\nexit\n").output
    assert output.count("Nothing happens.") == 2  # after the third and the sixth
    assert "Obvious paths" not in output
    assert CliRunner().invoke(main, ["shell"], input="\n\nexit\n").output.count("Nothing happens.") == 0


def test_question_mark_at_the_prompt_whispers_menu_and_odd_words_get_no_scan_offer():
    output = CliRunner().invoke(main, ["shell"], input="?\n#!\nexit\n").output
    assert "A voice whispers: menu" in output and "Commands:" not in output
    assert "#! isn't a magnacoda command" in output and "scan #!" not in output
