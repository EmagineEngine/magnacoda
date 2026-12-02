"""The wizard's time estimate (estimate.py and cli._offer_faster): what it says, and the settings it
offers to make a scan faster. The page check itself is faked; tests/integration runs it for real."""

import dataclasses

import click
from click.testing import CliRunner

from magnacoda import cli, estimate, preferences
from magnacoda.cli import main
from tests.cli.test_wizard import _answers

PROBE = estimate.PageProbe(
    startup=2.0, settle=0.6, elements=2000, images=4, forms=1, fields=3, focusable=60, hover=4, toggles=5,
    speed=1.0,
)  # fmt: skip


def test_the_estimate_adds_up_the_parts_for_each_scan():
    thorough = estimate.estimate(PROBE, estimate.Choices(scans=4, ai="explain"))
    assert thorough.total == thorough.per_scan * 4 and thorough.parts["AI"] == 30.0
    quick = estimate.estimate(PROBE, estimate.Choices(scans=4, quick=True, ai="explain"))
    assert "moving content, menus and dialogs, hovering and single keys" not in quick.parts
    assert quick.total < thorough.total
    assert estimate.duration(42) == "about 40 seconds" and estimate.duration(100) == "about 1 min 40 s"
    assert estimate.duration(2) == "about 5 seconds" and estimate.duration(120) == "about 2 min"


def _wizard(monkeypatch, picks: str, probe=PROBE, **answers):
    """The wizard, then "Run this scan now?" yes; the scan then checks the page (faked) and asks."""
    from magnacoda.browser import redirects
    from tests.cli.test_screen import _fake_run

    seen, scanned = [], []
    monkeypatch.setattr(estimate, "probe_page", lambda config: seen.append(config) or probe)
    load = preferences.load
    monkeypatch.setattr(preferences, "load", lambda: dataclasses.replace(load(), quick=False, estimate=True))
    monkeypatch.setattr(cli, "_is_interactive", lambda: True)
    monkeypatch.setattr(cli, "run_scan", _fake_run(scanned))
    monkeypatch.setattr(redirects, "check_address", lambda url, **kw: None)
    text = _answers(**{"confirm": "y", **answers}) + picks + "\n"
    result = CliRunner().invoke(main, ["wizard"], input=text)
    return " ".join(result.output.split()), seen, scanned


def test_the_wizard_says_how_long_and_offers_faster_settings(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    out, seen, _ = _wizard(monkeypatch, "", url="example.com", screen="both", ai="explain")
    assert seen[0].url == "https://example.com" and seen[0].screen == "desktop"  # as the first scan sees it
    assert out.index("Run this scan now?") < out.index("Estimated time: about")  # the scan says it
    assert "(desktop and mobile, about" in out
    assert "1. Quick scan" in out and "2. No menus and dialogs" in out and "3. Desktop only" in out
    assert "4. Light mode only, not dark mode" in out and "5. No AI" in out


def test_picking_settings_runs_the_scan_with_them_and_history_keeps_them(monkeypatch, tmp_path):
    from magnacoda import history

    monkeypatch.chdir(tmp_path)
    out, seen, scanned = _wizard(monkeypatch, "1 3\n", url="example.com", screen="both")
    assert "--quick" in out.split("Equivalent command:")[-1]
    assert len(seen) == 1  # the page is checked once, not again for the faster scan
    assert scanned and all(config.quick for config in scanned) and len(scanned) == 1  # desktop only
    assert "--quick" in history.read()[0].command


def test_a_page_that_cannot_be_checked_does_not_stop_the_scan(monkeypatch, tmp_path):
    from magnacoda.browser import redirects
    from magnacoda.exceptions import NavigationError
    from tests.cli.test_screen import _fake_run

    def fail(config):
        raise NavigationError("Could not load https://example.com: connection refused")

    monkeypatch.chdir(tmp_path)
    scanned: list = []
    monkeypatch.setattr(estimate, "probe_page", fail)
    load = preferences.load
    monkeypatch.setattr(preferences, "load", lambda: dataclasses.replace(load(), estimate=True))
    monkeypatch.setattr(cli, "_is_interactive", lambda: True)
    monkeypatch.setattr(cli, "run_scan", _fake_run(scanned))
    monkeypatch.setattr(redirects, "check_address", lambda url, **kw: None)
    answers = _answers(url="example.com", confirm="y") + "\n"  # Enter: start the scan
    out = " ".join(CliRunner().invoke(main, ["wizard"], input=answers).output.split())
    assert "Couldn't check the page first" in out and "connection refused" in out
    assert "Start the scan? [Y/n]" in out and scanned


def test_several_numbers_may_be_separated_by_spaces_or_commas():
    @click.command()
    def ask() -> None:
        click.echo(f"PICKED={estimate._pick_numbers('Which', 3)}")

    for typed in ("1 3", "1,3", "1, 3", " 3 , 1 "):
        assert "PICKED=[0, 2]" in CliRunner().invoke(ask, input=f"{typed}\n").output, typed


def _typed_scan(monkeypatch, typed: str):
    """`scan example.com` with a person there: the defaults at the options question, then `typed`."""
    from magnacoda.browser import redirects
    from tests.cli.test_screen import _fake_run

    seen: list = []
    monkeypatch.setattr(estimate, "probe_page", lambda config: PROBE)
    load = preferences.load
    monkeypatch.setattr(preferences, "load", lambda: dataclasses.replace(load(), quick=False, estimate=True))
    monkeypatch.setattr(cli, "_is_interactive", lambda: True)
    monkeypatch.setattr(cli, "run_scan", _fake_run(seen))
    monkeypatch.setattr(redirects, "check_address", lambda url, **kw: None)
    result = CliRunner().invoke(main, ["scan", "example.com"], input=f"defaults\n{typed}\n")
    return " ".join(result.output.split()), seen


def test_a_typed_scan_says_how_long_and_offers_faster_settings_too(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    out, seen = _typed_scan(monkeypatch, "")  # Enter: run as-is
    assert "Options »" in out and "Estimated time: about" in out
    assert "[run as-is]" in out and seen and seen[0].quick is False
    out, seen = _typed_scan(monkeypatch, "1\n")  # the quick scan, then run it as it now is
    assert "--quick" in out.split("Equivalent command:")[-1] and seen[0].quick is True


def test_a_short_scan_has_nothing_to_speed_up_so_it_asks_whether_to_start(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    small = dataclasses.replace(PROBE, startup=0.5, settle=0.1, elements=20, images=0, forms=0, fields=0,
                                focusable=3, hover=0, toggles=0)  # fmt: skip
    monkeypatch.setattr(estimate, "probe_page", lambda config: small)
    for answer, runs in (("", True), ("n", False)):
        seen: list = []
        load = preferences.load
        monkeypatch.setattr(preferences, "load", lambda load=load: dataclasses.replace(load(), estimate=True))
        monkeypatch.setattr(cli, "_is_interactive", lambda: True)
        from magnacoda.browser import redirects
        from tests.cli.test_screen import _fake_run

        monkeypatch.setattr(cli, "run_scan", _fake_run(seen))
        monkeypatch.setattr(redirects, "check_address", lambda url, **kw: None)
        result = CliRunner().invoke(main, ["scan", "example.com"], input=f"defaults\n{answer}\n")
        out = " ".join(result.output.split())
        assert "Estimated time" in out and "To go faster" not in out and "Start the scan? [Y/n]" in out
        assert bool(seen) is runs and ("Nothing was scanned." in out) is not runs


def test_faster_settings_are_offered_by_the_time_that_is_shown(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    for total, offered in ((18.0, True), (17.0, False)):  # shown as about 20 and about 15 seconds
        fixed = estimate.Estimate(per_scan=total, total=total)
        monkeypatch.setattr(estimate, "estimate", lambda probe, choices, factors=None, fixed=fixed: fixed)
        out, _ = _typed_scan(monkeypatch, "")
        assert ("To go faster" in out) is offered and ("Start the scan?" in out) is not offered, total


def test_the_estimate_counts_only_the_controls_the_scan_opens():
    many = dataclasses.replace(PROBE, toggles=40)

    def part(menus):
        parts = estimate.estimate(many, estimate.Choices(menus=menus)).parts
        return parts["moving content, menus and dialogs, hovering and single keys"]

    assert part(0) < part(15) < part(None)


def test_a_page_with_more_controls_than_the_scan_opens_asks_about_the_rest(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    many = dataclasses.replace(PROBE, toggles=40)
    out, _, scanned = _wizard(monkeypatch, "y\n\n", probe=many, url="example.com")
    assert (
        "The page has 40 buttons and links that might open a menu or dialog; the scan clicks the first 15."
        in out
    )
    assert "Click all 40? It takes about" in out and "longer." in out
    assert scanned and scanned[0].menus is None  # all
    assert "--menus all" in out.split("Equivalent command:")[-1]


def test_menus_none_is_one_of_the_faster_settings(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    _, _, scanned = _wizard(monkeypatch, "2\n", url="example.com")
    assert scanned and scanned[0].menus == 0


def test_a_learned_estimate_says_so_and_each_scan_is_measured_against_the_built_in_figures(
    monkeypatch, tmp_path
):
    from magnacoda import learned

    monkeypatch.chdir(tmp_path)
    for _ in range(5):
        learned.record({"the accessibility checks": 10.0}, {"the accessibility checks": 20.0})
    recorded = []
    monkeypatch.setattr(learned, "record", lambda built_in, measured: recorded.append(built_in))
    out, _, scanned = _wizard(monkeypatch, "\n", url="example.com")
    assert "(adjusted from your last 5 scans)." in out and scanned
    plain = estimate.estimate(PROBE, estimate.Choices(dark=True))
    assert recorded == [plain.parts]  # not the adjusted figures
