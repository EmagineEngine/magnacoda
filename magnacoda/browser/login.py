"""Saved logins: `login` opens a visible browser window at a page; once the person logs in and closes it,
the session (cookies and local storage) is saved, by default in the settings folder for `scan --login`.
`logout` deletes them, after optionally opening the site with the session so the person can sign out."""

from __future__ import annotations

import os
import re
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import BrowserContext, sync_playwright
from playwright.sync_api import Error as PlaywrightError

from magnacoda.browser.launcher import _ctrl_c_ends_the_browser
from magnacoda.exceptions import BrowserNotInstalledError, MagnacodaError
from magnacoda.userdir import config_dir


def logins_dir() -> Path:
    return config_dir() / "logins"


def site_of(url: str) -> str:
    """The name a login is saved under: the host, without www. (example.com and www.example.com share one)."""
    host = (urlsplit(url if "//" in url else "//" + url).hostname or url).lower()
    return re.sub(r"[^a-z0-9.-]", "_", host.removeprefix("www."))


def saved_login(site: str) -> Path:
    return logins_dir() / f"{site}.json"


def saved_sites() -> list[str]:
    folder = logins_dir()
    return sorted(p.stem for p in folder.glob("*.json")) if folder.is_dir() else []


def save_login(url: str, path: Path, *, headless: bool = False) -> None:
    """Open `url` in a visible Chromium window, wait until every tab is closed, save the session to `path`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    _window(url, headless=headless, save_to=path)
    os.chmod(path, 0o600)  # a live login: readable by its owner only


def open_with_login(url: str, path: Path, *, headless: bool = False) -> None:
    """Open `url` with the saved session, so the person can sign out there; return once the window closes."""
    _window(url, headless=headless, storage_state=path)


def _window(
    url: str, *, headless: bool, save_to: Path | None = None, storage_state: Path | None = None
) -> None:
    with _ctrl_c_ends_the_browser(), sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(headless=headless)
        except PlaywrightError as exc:
            if "Executable doesn't exist" in str(exc):
                raise BrowserNotInstalledError("Chromium isn't installed yet.") from exc
            if "DISPLAY" in str(exc) or "X server" in str(exc):
                raise MagnacodaError("This needs a screen to open a browser window on.") from exc
            raise
        try:
            context = browser.new_context(storage_state=storage_state)
            page = context.new_page()
            try:
                page.goto(url)
            except PlaywrightError:
                pass  # the person can still type another address in the window
            _wait_until_closed(context)
            if save_to:
                context.storage_state(path=save_to)
        finally:
            browser.close()


def _wait_until_closed(context: BrowserContext) -> None:
    """Until the person has closed every tab (or the whole window)."""
    while open_pages := [p for p in context.pages if not p.is_closed()]:
        open_pages[0].wait_for_event("close", timeout=0)
