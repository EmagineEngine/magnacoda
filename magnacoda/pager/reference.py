"""A command reference for the pager, laid out like a man page: a program's help, its news.

The text is ordinary Markdown, of which only a few forms are understood:

- `## name` starts a section; the name is short and isn't shown above it (`sections`).
- `### Label` is shown as a plain line.
- A list item that starts with a term in backticks (or several, `a`, `b`) is a command or option.
  The term gets a line of its own, broken only after a `|` when it's wider than the screen, and the
  text indented under it is its description. Text after the term on the same line is shown beside
  it instead, lined up with the other such items up to the next line of plain text, across labels,
  and wrapped within that column; when the column would be too narrow, under the term instead.
- HTML comments are notes to editors and never shown. *Italic* and **bold** are left for the pager
  to style (emphasis.py).

Standard library only.
"""

from __future__ import annotations

import re
import textwrap

_SECTION_HEADER = re.compile(r"^##\s+([A-Za-z][\w -]*?)\s*$")
_LABEL = re.compile(r"^###\s+(.*?)\s*#*\s*$")
_TERM = re.compile(r"^[-*]\s+(`[^`]+`(?:,\s*`[^`]+`)*)\s*(.*)$")  # one term, or several: `a`, `b`
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_TERM_INDENT = "  "  # a term line: never wrapped
_DESCRIPTION_INDENT = "      "
_BESIDE_GAP = 3  # spaces between the longest term and a description written beside it
_BESIDE_ROOM = 24  # narrower than this, a description goes under its term instead of beside it
_TERM_BREAK_INDENT = "    "  # the rest of a term broken after a |
_LEAD = re.compile(r"^(\s*)(\d+\.\s+|[-*]\s+)?")


def sections(text: str) -> dict[str, str]:
    """{name: text} for each `## name` section, in order, names in lower case; anything above the
    first section (such as a title) and HTML comments dropped."""
    found: dict[str, list[str]] = {}
    current: list[str] | None = None
    for line in _COMMENT.sub("", text).splitlines():
        header = _SECTION_HEADER.match(line)
        if header:
            current = found.setdefault(header.group(1).lower(), [])
        elif current is not None:
            current.append(line.rstrip())
    return {name: "\n".join(lines) for name, lines in found.items()}


def layout(text: str, width: int | None = None) -> str:
    """The text as terminal lines, before wrapping: labels, then term lists like man pages. With
    `width`, descriptions beside their terms are wrapped within their column, or go under the term when
    that column would be too narrow."""
    out: list[str] = []
    beside: list[tuple[int, str, str]] = []  # (index in out, term, text) for the current list

    def line_up() -> None:
        if beside:
            column = max(len(term) for _, term, _ in beside) + _BESIDE_GAP
            room = None if width is None else width - len(_TERM_INDENT) - column
            for index, term, text in beside:
                if room is None:
                    out[index] = _TERM_INDENT + term.ljust(column) + text
                elif room >= _BESIDE_ROOM:
                    lines = textwrap.wrap(text, room, break_long_words=False, break_on_hyphens=False)
                    below = "\n" + " " * (len(_TERM_INDENT) + column)
                    out[index] = _TERM_INDENT + term.ljust(column) + below.join(lines)
                else:
                    out[index] = _TERM_INDENT + term + "\n" + _DESCRIPTION_INDENT + text
            beside.clear()

    in_item = False
    for line in _COMMENT.sub("", text).splitlines():
        if not line.strip():
            in_item = False
            out.append("")
            continue
        term = _TERM.match(line)
        if term:
            while out and not out[-1]:
                out.pop()
            name = term.group(1).replace("`", "")
            if term.group(2):
                beside.append((len(out), name, term.group(2)))
            out.append(_TERM_INDENT + name)
            in_item = True
            continue
        if in_item and line[:1].isspace():
            out.append(_DESCRIPTION_INDENT + line.strip())
            continue
        in_item = False
        label = _LABEL.match(line)
        if not label:
            line_up()
        out.append(label.group(1) if label else line.strip())
    line_up()
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip("\n")


def _wrap(text: str, width: int) -> list[str]:
    """Word-wrap laid-out text without breaking words, keeping indents and hanging indents; term
    lines are left whole."""
    out: list[str] = []
    for line in text.split("\n"):
        match = _LEAD.match(line)
        assert match is not None  # every group in _LEAD is optional, so it always matches
        indent, marker = match.group(1), match.group(2) or ""
        body = line[match.end() :]
        if not body.strip():
            out.append(line)
            continue
        if indent == _TERM_INDENT and not marker:
            out.extend(_break_term(line, width))
            continue
        out.extend(
            textwrap.wrap(
                body,
                width=max(width, 20),
                initial_indent=indent + marker,
                subsequent_indent=indent + " " * len(marker),
                break_long_words=False,
                break_on_hyphens=False,
            )
        )
    return out


def _break_term(line: str, width: int) -> list[str]:
    """A term line, whole when it fits; otherwise broken after a | (`--fail-on [none|minor|...`), the
    rest indented. Lines already laid out beside a description, and terms with no |, stay whole."""
    if len(line) <= width or "|" not in line or "   " in line.strip():
        return [line]
    lines: list[str] = []
    current = ""
    for piece in re.split(r"(?<=\|)", line):
        if current and len(current) + len(piece) > width:
            lines.append(current)
            current = _TERM_BREAK_INDENT + piece
        else:
            current += piece
    return [*lines, current]


def render(text: str, width: int) -> list[str]:
    """One section as screen lines `width` wide."""
    return _wrap(layout(text, width), width)
