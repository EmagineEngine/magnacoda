"""login, logout and scan --login (saving the login itself: tests/integration/test_login.py)."""

from click.testing import CliRunner

from magnacoda import cli
from magnacoda.browser import login
from magnacoda.cli import main


def _run(args, monkeypatch, interactive=False, input=None):
    opened = []
    monkeypatch.setattr(cli, "_is_interactive", lambda: interactive)

    def fake_save(url, path):
        opened.append(url)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}")

    monkeypatch.setattr(login, "save_login", fake_save)
    monkeypatch.setattr(login, "open_with_login", lambda url, path: opened.append(url))
    result = CliRunner().invoke(main, args, input=input)
    return " ".join(result.output.split()), opened


def test_login_saves_by_site_for_scan_login(monkeypatch):
    out, opened = _run(["login", "www.example.com/login"], monkeypatch)
    assert opened == ["https://www.example.com/login"]
    assert login.saved_sites() == ["example.com"]
    assert "scan example.com --login" in out and "logout example.com" in out


def test_login_to_a_file_of_your_own(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    out, _ = _run(["login", "example.com", "-o", "mine.json"], monkeypatch)
    assert (tmp_path / "mine.json").exists() and login.saved_sites() == []
    assert f"Saved to {tmp_path.resolve() / 'mine.json'}" in out


def test_login_asks_before_replacing_and_scripts_never_replace(monkeypatch):
    _run(["login", "example.com"], monkeypatch)
    out, opened = _run(["login", "example.com"], monkeypatch)
    assert opened == [] and "There's already a saved login for example.com" in out
    _, opened = _run(["login", "example.com"], monkeypatch, interactive=True, input="\n")
    assert opened == ["https://example.com"]


def test_logout_deletes_and_can_open_the_site_to_sign_out(monkeypatch):
    for site in ("a.test", "b.test", "c.test"):
        _run(["login", site], monkeypatch)
    out, opened = _run(["logout"], monkeypatch, interactive=True, input="2\ny\n")
    assert opened == ["https://b.test"] and "Deleted the saved login for b.test." in out
    out, _ = _run(["logout", "all"], monkeypatch)
    assert login.saved_sites() == [] and "Deleted all 2 saved logins." in out


def test_scan_login_needs_a_saved_login(monkeypatch):
    out, _ = _run(["scan", "example.com", "--login"], monkeypatch)
    assert "No saved login for example.com. To save one, type magnacoda login example.com." in out
