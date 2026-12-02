from magnacoda.browser.nontext import judge
from magnacoda.findings.contrast import _parse_hex, contrast_ratio
from magnacoda.findings.fix_templates import template_fix
from magnacoda.findings.normalize import nontext_findings


def _field(sides, fill="#ffffff", behind="#ffffff"):
    return {
        "selector": "#f",
        "hint": "Email",
        "html": "<input>",
        "sides": sides,
        "fill": fill,
        "behind": behind,
    }


def _icon(colors, behind="#ffffff"):
    return {"selector": "#i", "hint": "Close", "html": "<svg>", "colors": colors, "behind": behind}


def test_a_field_fails_only_when_neither_its_fill_nor_any_border_stands_out():
    result = judge(
        {
            "fields": [
                _field(["#dddddd"]),
                _field(["#dddddd", "#767676"]),  # one strong side marks the edge
                _field(["#eeeeee"], fill="#595959"),  # the fill does
                _field([]),  # no edge drawn at all
            ]
        }
    )
    assert result.fields == 4
    assert [(p.kind, p.color, p.ratio) for p in result.problems] == [("field-border", "#dddddd", 1.36)]


def test_an_icon_fails_only_when_none_of_its_colors_stands_out():
    result = judge({"icons": [_icon(["#eeeeee", "#222222"]), _icon(["#444444"], behind="#222222")]})
    assert result.icons == 2
    assert [(p.kind, p.color, p.behind) for p in result.problems] == [("icon", "#444444", "#222222")]


def test_findings_give_the_colors_and_a_fix_that_reaches_3_to_1():
    result = judge({"fields": [_field(["#cccccc"])], "icons": [_icon(["#cccccc"])]})
    findings = nontext_findings(result, "https://example.com/", 0)
    assert [(f.rule_id, f.wcag_criteria) for f in findings] == [
        ("magnacoda/field-border-contrast", ["1.4.11"]),
        ("magnacoda/icon-contrast", ["1.4.11"]),
    ]
    assert "1.61:1" in findings[0].description and "#cccccc on #ffffff" in findings[0].description
    for finding, prop in zip(findings, ("border-color", "fill"), strict=True):
        fix = template_fix(finding)
        suggested = fix.corrected_snippet.split(f"{prop}: ")[1].rstrip(";")
        assert contrast_ratio(_parse_hex(suggested), (255, 255, 255)) >= 3
