"""The learned estimate: how long each part of a scan takes on this computer, compared with the built-in
figures (estimate.py), so the estimate before a scan comes closer over time.

After each scan that had an estimate, each part's measured time is divided by its built-in estimate,
and that factor is kept: the last 20 for each part, for this computer as a whole (not per site). Once a
part has 5, the median of them corrects its estimate; until then the built-in figure stands. A fixed
rule, the same every time; `learn_estimates = off` under [scan] in preferences.ini turns it off.

Kept next to the history, in estimates.json, and deleted with it (uninstall's settings, history and
saved logins).
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

from magnacoda import preferences
from magnacoda.userdir import config_dir, write_private

KEEP = 20  # the last this many factors per part
NEEDED = 5  # before a part's estimate is corrected
_LOWEST, _HIGHEST = 0.2, 5.0  # a factor beyond these is a fluke (a computer asleep mid-scan, say)
_SHORTEST = 1.0  # parts estimated below this many seconds are too short to measure well


def path() -> Path:
    return config_dir() / "estimates.json"


def _read() -> dict:
    try:
        data = json.loads(path().read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeError):
        return {}
    return data if isinstance(data, dict) else {}


def _factors() -> dict[str, list[float]]:
    parts = _read().get("parts", {})
    if not isinstance(parts, dict):
        return {}
    return {
        name: [float(f) for f in values if isinstance(f, int | float)]
        for name, values in parts.items()
        if isinstance(values, list)
    }


def corrections() -> tuple[dict[str, float], int]:
    """The factor for each part that has enough measurements, and how many scans they come from (the
    most any part has); nothing when learning is off."""
    if not preferences.load().learn_estimates:
        return {}, 0
    factors = _factors()
    ready = {name: statistics.median(values) for name, values in factors.items() if len(values) >= NEEDED}
    scans = max((len(factors[name]) for name in ready), default=0)
    return ready, scans


def record(estimated: dict[str, float], measured: dict[str, float]) -> None:
    """Keep this scan's factor for each part both name (built-in estimates, per scan). Never raises."""
    if not preferences.load().learn_estimates:
        return
    factors = _factors()
    for name, expected in estimated.items():
        took = measured.get(name)
        if not took or expected < _SHORTEST:
            continue
        factor = took / expected
        if _LOWEST <= factor <= _HIGHEST:
            factors[name] = [*factors.get(name, []), round(factor, 3)][-KEEP:]
    try:
        write_private(path(), json.dumps({"parts": factors}, indent=1) + "\n")
    except OSError:
        pass
