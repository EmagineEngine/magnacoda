import datetime
import importlib.util
import re
from pathlib import Path

import pytest

_PATH = Path(__file__).resolve().parents[2] / "scripts" / "check_release_notes.py"
_spec = importlib.util.spec_from_file_location("check_release_notes", _PATH)
assert _spec and _spec.loader
notes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(notes)

TODAY = datetime.date(2026, 12, 2)
READY_NEW = "<!-- ## 0.1.12 in a comment -->\n\n## 0.1.12 - 2026-12-02\n\n### Theme\n\n- Entry.\n"
READY_LOG = "# Changelog\n\n## [0.1.12] - 2026-12-02\n\n### Theme\n"


def test_dated_notes_with_a_theme_are_ready():
    assert notes.problems("0.1.12", READY_NEW, READY_LOG, TODAY) == []


@pytest.mark.parametrize(
    ("whats_new", "changelog", "expected"),
    [
        ("## 0.1.12\n\n### Theme\n", READY_LOG, "no date in whats-new.md"),
        (READY_NEW, "## [0.1.12]\n", "no date in CHANGELOG.md"),
        ("## 0.1.11 - 2026-11-28\n", READY_LOG, "no heading in whats-new.md"),
        ("## 0.1.12 - 2026-12-02\n\n- Entry.\n", READY_LOG, 'no "### Theme" heading'),
        (READY_NEW.replace("12-02", "12-09"), READY_LOG.replace("12-02", "12-09"), "is in the future"),
        (READY_NEW, READY_LOG.replace("12-02", "12-01"), "different dates"),
    ],
)
def test_notes_that_are_not_ready_say_what_is_missing(whats_new, changelog, expected):
    found = notes.problems("0.1.12", whats_new, changelog, TODAY)
    assert any(expected in line for line in found), found


def test_the_current_notes_pass_for_the_latest_release():
    text = re.sub(r"<!--.*?-->", "", notes.WHATS_NEW.read_text(encoding="utf-8"), flags=re.DOTALL)
    latest = re.search(r"^## (\d+\.\d+\.\d+) - ", text, re.MULTILINE).group(1)
    assert notes.main([f"v{latest}"]) == 0


def test_pre_releases_are_not_checked():
    assert notes.main(["v0.2.0rc1"]) == 0
