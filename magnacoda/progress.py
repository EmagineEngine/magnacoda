"""Progress steps for the spinner: the scan calls step(...), the CLI subscribes with listening(...), and
timing(...) notes when each began, for the learned estimate (learned.py)."""

from __future__ import annotations

import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager

_listener: Callable[[str], None] | None = None


def step(text: str) -> None:
    """Announce what the scan is doing now (lower case, no full stop: "loading the page")."""
    if _listener is not None:
        _listener(text)
    if _timeline is not None:
        _timeline.append((text, time.monotonic()))


@contextmanager
def listening(listener: Callable[[str], None]) -> Iterator[None]:
    global _listener
    previous, _listener = _listener, listener
    try:
        yield
    finally:
        _listener = previous


_timeline: list[tuple[str, float]] | None = None


@contextmanager
def timing() -> Iterator[list[tuple[str, float]]]:
    """Every step announced inside, with when it began (time.monotonic), for the learned estimate."""
    global _timeline
    previous, _timeline = _timeline, []
    try:
        yield _timeline
    finally:
        _timeline = previous
