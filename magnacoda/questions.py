"""Questions with consistent spacing: a blank line before and after. Public for add-ons.

The same rules at every question: Ctrl+C or q cancels (click.Abort: "Cancelled."; clear does too, as
Cleared, and the shell starts a fresh page), Enter takes what the brackets show ([Y/n], a default), and
? alone prints hints and asks again, and help opens the help where it covers the running command (or the
section a question names, `help_section`), then asks again. The hints say what the question takes, what
Enter does, where help goes and how to cancel; a question can add a sentence of its own (`hint`) or give
hints of its own instead (`hints`).
Call printed() after printing, so a question doesn't add a second blank line.

Every question ends with the shell prompt's chevron, in the same blue, so the place to type looks the
same everywhere. In screen reader mode it ends with a colon, which is read as a pause and not by name.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from typing import Any

import click
from click.types import convert_type
from rich.console import Console

from magnacoda import teletype
from magnacoda.wrapping import wrap_for_stream

_last_blank = True
CANCEL_WORDS = ("q",)  # typed alone at any question, like Ctrl+C
CLEAR_WORDS = ("clear", "cls")  # cancel too, and the shell starts a fresh page, as clear does there
HINTS_WORD = "?"  # typed alone at any question: hints, then the question again
HELP_WORDS = ("help", "--help", "-h")  # typed alone at any question: the help, then the question again
CANCEL_HINT = "Ctrl+C or q cancels at any time, ? for hints, or type help."
CHEVRON = "»"
_accent: str | None = None  # the chevron's color as a Rich style ("" for none), once it is known


def set_accent(style: str) -> None:
    """The color the shell found for its own prompt's chevron, so the terminal isn't asked twice."""
    global _accent
    _accent = style


def _suffix() -> str:
    """What a question ends with, just before the answer is typed."""
    from magnacoda import name_color, screenreader  # here: screenreader imports this module

    global _accent
    if screenreader.mode_on():
        return ": "
    console = Console()
    if _accent is None:
        found = name_color.style(console, name_color.background(console))
        _accent = found.removeprefix(name_color.PLAIN).strip()
    if not _accent or not console.is_terminal:
        return f" {CHEVRON} "
    with console.capture() as drawn:
        console.print(f"[{_accent}]{CHEVRON}[/{_accent}]", end="")
    return f" {drawn.get()} "


def printed(message: str) -> None:
    """Note a message that was just printed as one or more whole lines."""
    global _last_blank
    _last_blank = message == "" or message.endswith("\n")


def _space_above() -> None:
    global _last_blank
    if not _last_blank:
        click.echo()
    _last_blank = True


def _space_below() -> None:
    global _last_blank
    click.echo()
    _last_blank = True


def _intro(intro: str | None, err: bool) -> None:
    if not intro:
        return
    stream = sys.stderr if err else sys.stdout
    text = wrap_for_stream(intro, stream)
    if err:
        click.echo(text, err=True)
    else:
        teletype.write(stream, text + "\n")  # typed out in the shell, like magnacoda's other text


_GLUE = "\u00a0"  # textwrap doesn't break here


def _wrapped(text: str, stream: Any) -> str:
    """The question wrapped to the terminal at whole words. Its last word stays on one line with the
    chevron, which click adds after it, and a last word in brackets ("[Y/n]", "[skip]") also keeps the
    word before it. Worked out each time it's asked, so it follows a resized window; piped output is
    left alone."""
    head, _, last = text.rpartition(" ")
    if head and last.startswith("["):
        head, _, before = head.rpartition(" ")
        last = f"{before}{_GLUE}{last}"
    glued = f"{head} {last}{_GLUE}{CHEVRON}" if head else f"{last}{_GLUE}{CHEVRON}"
    return wrap_for_stream(glued, stream).removesuffix(_GLUE + CHEVRON).replace(_GLUE, " ")


def _shown(text: str, kwargs: dict[str, Any]) -> str:
    """What click would show before the chevron: the text, the choices in parentheses and the default in
    brackets. Built here so the whole question can be wrapped; click is then told not to add them."""
    kind = kwargs.get("type")
    if kwargs.pop("show_choices", True) and isinstance(kind, click.Choice):
        text += f" ({', '.join(map(str, kind.choices))})"
    default = kwargs.get("default")
    if kwargs.pop("show_default", True) and default is not None:
        text += f" [{default}]"
    return text


class Cleared(click.Abort):
    """Cancelled with clear (or cls)."""


class _HintsAsked(Exception):
    """? was typed alone."""


class _HelpAsked(Exception):
    """help was typed alone."""


def _check_cancel(value: Any) -> None:
    """Raise click.Abort for a cancel word, Cleared for a clear word, _HintsAsked for ?, _HelpAsked for
    help."""
    word = value.strip().lower() if isinstance(value, str) else None
    if word in CLEAR_WORDS:
        raise Cleared
    if word in CANCEL_WORDS:
        raise click.Abort
    if word == HINTS_WORD:
        raise _HintsAsked
    if word in HELP_WORDS:
        raise _HelpAsked


def _takes(kind: Any) -> str:
    """What a question of this click type takes, as a sentence, or "" when the question says it."""
    if isinstance(kind, click.Choice):
        return f"You can type: {', '.join(map(str, kind.choices))}."
    if isinstance(kind, click.IntRange) and kind.min is not None and kind.max is not None:
        return f"You can type a number from {kind.min} to {kind.max}."
    if kind is int or isinstance(kind, click.types.IntParamType):
        return "You can type a number."
    return ""


def _on_enter(given: Callable[[Any], Any], default: Any, hidden: bool) -> str:
    """What Enter does, found by trying it: cancels, takes the default, or (for an answer that's
    needed) nothing to say."""
    if default is None:
        return ""
    try:
        taken = given(default)
    except click.Abort:
        return "Enter cancels"
    except click.UsageError:
        return ""
    if taken in ("", None) or hidden:
        return ""
    return f"Enter takes {taken}"


def _help_place(section: str | None) -> str | None:
    """Where help opens: the question's own section, else the running command's (None: the overview)."""
    from magnacoda import help_sections  # here: it imports the pager, which a question rarely needs

    if section:
        return section
    context = click.get_current_context(silent=True)
    return help_sections.place(context.command.name if context and context.command else None)


def _automatic_hints(takes: str, enter: str, section: str | None = None) -> str:
    """One line: what the question takes, what Enter does, where help goes, and how to cancel."""
    place = _help_place(section)
    helps = f"help opens the {place} help." if place else "help opens the help."
    if enter == "Enter cancels":
        return " ".join(part for part in (takes, helps, "Enter, q or Ctrl+C cancels.") if part)
    return " ".join(
        part for part in (takes, f"{enter}." if enter else "", helps, "q or Ctrl+C cancels.") if part
    )


def _prompt_with_hints(
    hints: Callable[[], str],
    err: bool,
    again: str | None = None,
    intro: str | None = None,
    section: str | None = None,
    **prompt: Any,
) -> Any:
    """click.prompt, again after hints (a blank line above and below, then `again`) each time ? is typed,
    and after the help (then `intro`, since the help took the screen) each time help is typed."""
    while True:
        try:
            return click.prompt(err=err, **prompt)
        except _HintsAsked:
            click.echo(err=err)
            click.echo(wrap_for_stream(hints(), sys.stderr if err else sys.stdout), err=err)
            click.echo(err=err)
            _intro(again, err)
        except _HelpAsked:
            from magnacoda import help_sections

            help_sections.show_help(click.get_current_context(), _help_place(section))
            _intro(intro, err)


def ask(
    text: str,
    *,
    intro: str | None = None,
    err: bool = False,
    hint: str = "",
    hints: Callable[[], str] | None = None,
    keep_intro: bool = False,
    help_section: str | None = None,
    **kwargs: Any,
) -> Any:
    """click.prompt with the standard spacing; `intro` (wrapped to the terminal) is shown just above.
    q cancels, as Ctrl+C does; ? prints `hint` and the automatic hints, or `hints()` instead of both,
    and with `keep_intro` the intro again, just above the question."""
    _space_above()
    _intro(intro, err)
    given = kwargs.pop("value_proc", None) or convert_type(kwargs.get("type"), kwargs.get("default"))

    def value_proc(value: Any) -> Any:
        _check_cancel(value)
        return given(value)

    def automatic() -> str:
        enter = _on_enter(given, kwargs.get("default"), bool(kwargs.get("hide_input")))
        automatic = _automatic_hints(_takes(kwargs.get("type")), enter, help_section)
        return "\n".join(part for part in (hint, automatic) if part)

    shown = _wrapped(_shown(text, kwargs), sys.stderr if err else sys.stdout)
    answer = _prompt_with_hints(
        hints or automatic,
        err,
        again=intro if keep_intro else None,
        intro=intro,
        section=help_section,
        text=shown,
        value_proc=value_proc,
        prompt_suffix=_suffix(),
        show_default=False,
        show_choices=False,
        **kwargs,
    )
    _space_below()
    return answer


def ask_yes_no(
    text: str,
    *,
    intro: str | None = None,
    default: bool = False,
    err: bool = False,
    hint: str = "",
    help_section: str | None = None,
) -> bool:
    """A yes/no question shown as click.confirm shows it ([Y/n]: Enter takes the capital), with the
    standard spacing; q cancels, as Ctrl+C does; ? prints `hint` and the automatic hints."""
    _space_above()
    _intro(intro, err)

    def value_proc(value: str) -> bool:
        _check_cancel(value)
        answer = value.strip().lower()
        if not answer:
            return default
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        raise click.BadParameter("type y or n, or press Enter.")

    suffix = "[Y/n]" if default else "[y/N]"

    def hints() -> str:
        automatic = _automatic_hints(
            "You can type y or n.", f"Enter takes {'yes' if default else 'no'}", help_section
        )
        return f"{hint}\n{automatic}" if hint else automatic

    answer: bool = _prompt_with_hints(
        hints,
        err,
        intro=intro,
        section=help_section,
        text=_wrapped(f"{text} {suffix}", sys.stderr if err else sys.stdout),
        default="",
        show_default=False,
        value_proc=value_proc,
        prompt_suffix=_suffix(),
    )
    _space_below()
    return answer
