import json
import stat
from pathlib import Path

import pytest
from playwright.sync_api import BrowserContext

from magnacoda.browser import login


def test_saves_the_session_once_the_window_is_closed(
    fixture_server: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def person_closes_the_window(context: BrowserContext) -> None:
        context.pages[0].wait_for_load_state()
        context.pages[0].close()

    monkeypatch.setattr(login, "_wait_until_closed", person_closes_the_window)
    out = tmp_path / "login.json"
    login.save_login(f"{fixture_server}/signed-in.html", out, headless=True)
    state = json.loads(out.read_text())
    assert [c["name"] for c in state["cookies"]] == ["session"]
    assert state["origins"][0]["localStorage"] == [{"name": "signed_in", "value": "yes"}]
    assert stat.S_IMODE(out.stat().st_mode) == 0o600
