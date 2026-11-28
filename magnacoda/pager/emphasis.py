"""*Italic* and **bold** in text that isn't laid out as Markdown (help, news), for the pager.

The emphasis is marked before the text is wrapped, with one private character at each end, and
turned into the terminal's styles after, so a phrase that wraps onto the next line stays styled.
Printed instead of paged, the asterisks are just left out. Standard library only.
"""

from __future__ import annotations

import re

_EMPHASIS = re.compile(r"(\*\*|\*)(?=\S)(.+?)(?<=\S)\1")
_BOLD_ON, _BOLD_OFF, _ITALIC_ON, _ITALIC_OFF = "", "", "", ""
_CODES = {_BOLD_ON: "\x1b[1m", _BOLD_OFF: "\x1b[22m", _ITALIC_ON: "\x1b[3m", _ITALIC_OFF: "\x1b[23m"}


def plain(text: str) -> str:
    """The text without its emphasis markers, and links as their text."""
    return _LINK.sub(r"\1", _EMPHASIS.sub(r"\2", text))


def mark(text: str) -> str:
    """The text with each *italic* and **bold** marked for style(), ready to be wrapped."""

    def marked(match: re.Match[str]) -> str:
        on, off = (_BOLD_ON, _BOLD_OFF) if match.group(1) == "**" else (_ITALIC_ON, _ITALIC_OFF)
        return on + match.group(2) + off

    return _EMPHASIS.sub(marked, text)


def style(lines: list[str]) -> list[str]:
    """Wrapped lines with their marks turned into styles. A style still on at the end of a line is
    turned off there and on again at the start of the next, so nothing spills over the screen."""
    bold = italic = False
    out = []
    for line in lines:
        styled = ("\x1b[1m" if bold else "") + ("\x1b[3m" if italic else "")
        for char in line:
            if char in (_BOLD_ON, _BOLD_OFF):
                bold = char == _BOLD_ON
            elif char in (_ITALIC_ON, _ITALIC_OFF):
                italic = char == _ITALIC_ON
            styled += _CODES.get(char, char)
        out.append(styled + ("\x1b[22;23m" if bold or italic else ""))
    return out


# [text](address) in text that isn't Markdown (help): the text stays, marked before wrapping with one
# private character at each end, the first standing for the address (its place in the list), so a link
# that wraps onto the next line is still one link; link_style() turns the marks into hyperlinks after.
_LINK = re.compile(r"\[([^\]\n]+)\]\(([^)\n]+)\)")
_LINK_OFF, _FIRST, _LAST = "\ue020", 0xE100, 0xE8FF
_OPEN, _CLOSE = "\x1b]8;;{url}\x1b\\\x1b[4m", "\x1b[24m\x1b]8;;\x1b\\"


def mark_links(text: str) -> tuple[str, list[str]]:
    """The text with each [text](address) marked for link_style(), and the addresses in order."""
    addresses: list[str] = []

    def marked(match: re.Match[str]) -> str:
        if _FIRST + len(addresses) > _LAST:
            return match.group(1)
        addresses.append(match.group(2))
        return chr(_FIRST + len(addresses) - 1) + match.group(1) + _LINK_OFF

    return _LINK.sub(marked, text), addresses


def link_style(lines: list[str], addresses: list[str]) -> list[str]:
    """Wrapped lines with their link marks turned into underlined hyperlinks; a link still open at the
    end of a line is closed there and opened again at the start of the next."""
    url = ""
    out = []
    for line in lines:
        styled = _OPEN.format(url=url) if url else ""
        for char in line:
            if _FIRST <= ord(char) < _FIRST + len(addresses):
                url = addresses[ord(char) - _FIRST]
                styled += _OPEN.format(url=url)
            elif char == _LINK_OFF:
                styled += _CLOSE
                url = ""
            else:
                styled += char
        out.append(styled + (_CLOSE if url else ""))
    return out
