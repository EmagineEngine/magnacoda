"""Check that a release's notes are ready: a dated heading for the version in whats-new.md and CHANGELOG.md,
a date that isn't in the future, and a "### Theme" heading under the version in whats-new.md.

The release workflow runs it first, so a tag on a commit whose notes are undated stops before anything is
built or published (the 0.1.11 tag first went out that way). Pre-releases (v0.2.0rc1) aren't checked.

    python scripts/check_release_notes.py v0.1.12
"""

from __future__ import annotations

import datetime
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WHATS_NEW = ROOT / "magnacoda" / "data" / "whats-new.md"
CHANGELOG = ROOT / "CHANGELOG.md"


def problems(version: str, whats_new: str, changelog: str, today: datetime.date) -> list[str]:
    """What's wrong with the notes for `version` (X.Y.Z), as plain sentences; empty when they're ready."""
    whats_new = re.sub(r"<!--.*?-->", "", whats_new, flags=re.DOTALL)
    v = re.escape(version)
    found: list[str] = []
    dates: list[tuple[str, str]] = []

    heading = re.search(rf"^## {v} - (\d{{4}}-\d{{2}}-\d{{2}})\s*$", whats_new, re.MULTILINE)
    if heading:
        dates.append(("whats-new.md", heading.group(1)))
        after = whats_new[heading.end() :].lstrip("\n")
        if not after.startswith("### "):
            found.append(f'{version} has no "### Theme" heading under it in whats-new.md.')
    elif re.search(rf"^## {v}\s*$", whats_new, re.MULTILINE):
        found.append(f"{version} has no date in whats-new.md (it should read ## {version} - YYYY-MM-DD).")
    else:
        found.append(f"{version} has no heading in whats-new.md.")

    entry = re.search(rf"^## \[{v}\] - (\d{{4}}-\d{{2}}-\d{{2}})\s*$", changelog, re.MULTILINE)
    if entry:
        dates.append(("CHANGELOG.md", entry.group(1)))
    elif re.search(rf"^## \[{v}\]\s*$", changelog, re.MULTILINE):
        found.append(f"{version} has no date in CHANGELOG.md (it should read ## [{version}] - YYYY-MM-DD).")
    else:
        found.append(f"{version} has no heading in CHANGELOG.md.")

    for name, text in dates:
        try:
            day = datetime.date.fromisoformat(text)
        except ValueError:
            found.append(f"{version}'s date in {name}, {text}, isn't a real date.")
            continue
        if day > today + datetime.timedelta(days=1):  # a day's grace for time zones
            found.append(f"{version}'s date in {name}, {text}, is in the future.")
    if len({text for _, text in dates}) > 1:
        found.append(f"{version} has different dates in whats-new.md and CHANGELOG.md.")
    return found


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Give the release's tag, such as v0.1.12.", file=sys.stderr)
        return 2
    version = argv[0].removeprefix("v")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        print(f"{argv[0]} is a pre-release or not a version tag, so its notes aren't checked.")
        return 0
    found = problems(
        version,
        WHATS_NEW.read_text(encoding="utf-8"),
        CHANGELOG.read_text(encoding="utf-8"),
        datetime.date.today(),
    )
    for line in found:
        print(line, file=sys.stderr)
    if not found:
        print(f"The notes for {version} are dated and ready.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
