"""The learned estimate (learned.py, estimate.measured): factors kept per part, used from the fifth."""

import dataclasses

import pytest

from magnacoda import estimate, learned, preferences

LOAD = "the accessibility checks"


def _scans(*took: float, expected: float = 10.0) -> None:
    for seconds in took:
        learned.record({LOAD: expected, "AI": 0.5}, {LOAD: seconds, "AI": 3.0})


def test_a_part_is_corrected_only_from_its_fifth_scan():
    _scans(20, 20, 20, 20)
    assert learned.corrections() == ({}, 0)
    _scans(5)
    assert learned.corrections() == ({LOAD: 2.0}, 5)  # the median of 2, 2, 2, 2, 0.5


def test_only_the_last_20_count_and_flukes_and_short_parts_are_left_out():
    _scans(*[30] * 20, 10, 10, 100)  # 100 s for 10 is a fluke; the AI part is too short to measure
    factors, scans = learned.corrections()
    assert scans == 20 and factors == {LOAD: 3.0}
    assert len(learned._factors()[LOAD]) == 20 and "AI" not in learned._factors()


def test_learning_off_keeps_and_uses_nothing(monkeypatch):
    load = preferences.load
    monkeypatch.setattr(preferences, "load", lambda: dataclasses.replace(load(), learn_estimates=False))
    _scans(20, 20, 20, 20, 20)
    assert not learned.path().exists() and learned.corrections() == ({}, 0)


def test_a_damaged_file_is_a_fresh_start():
    learned.path().parent.mkdir(parents=True, exist_ok=True)
    learned.path().write_text("not json")
    assert learned.corrections() == ({}, 0)
    _scans(20)
    assert learned._factors() == {LOAD: [2.0]}


def test_each_step_counts_toward_its_part_until_the_next_begins():
    timeline = [
        ("loading the page", 0.0),
        ("waiting for the page to settle", 2.0),
        ("running the accessibility checks", 3.0),
        ("finding the CSS behind the problems", 7.0),
        ("loading the page", 8.0),
        ("running the accessibility checks", 10.0),
    ]
    assert estimate.measured(timeline, 14.0, scans=2) == pytest.approx(
        {"loading the page": 2.5, "the accessibility checks": 4.0}
    )


def test_factors_correct_the_parts_they_name():
    probe = estimate.PageProbe(
        startup=2.0, settle=0.6, elements=2000, images=0, forms=1, fields=3, focusable=60, hover=4,
        toggles=5, speed=1.0,
    )  # fmt: skip
    plain = estimate.estimate(probe, estimate.Choices())
    learned_ = estimate.estimate(probe, estimate.Choices(), {LOAD: 2.0, "not a part": 9.0})
    assert learned_.parts[LOAD] == pytest.approx(plain.parts[LOAD] * 2)
    assert learned_.total == pytest.approx(plain.total + plain.parts[LOAD])
