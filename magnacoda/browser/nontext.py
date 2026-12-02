"""1.4.11 Non-text Contrast, where computed styles allow measuring it; axe-core doesn't.

- Form fields whose border is what marks their edge: text fields, selects, text areas, and checkboxes and
  radio buttons the page draws itself (`appearance: none`). A field whose fill already stands out from the
  background is fine; so is one that looks the way the browser draws it.
- Inline SVG icons that carry meaning: the only content of a link or button, or named themselves. The
  icon's best color counts, so a multi-color icon fails only when no part of it stands out.

Disabled controls are exempt, as WCAG says; the field that has the focus shows its focus style, so it's
skipped. Icon fonts, icons in images or CSS backgrounds, anything over a background image or gradient,
focus indicators and charts stay on the checklist.

Runs before anything changes the page, and again in dark mode.
"""

from __future__ import annotations

from typing import Any

from playwright.sync_api import Page

from magnacoda.browser.features import PAGE_HELPERS
from magnacoda.findings.contrast import _parse_hex, contrast_ratio
from magnacoda.findings.models import FeatureExample, NonTextProblem, NonTextResult

NEEDED = 3.0
LIMIT = 60  # of each kind, per page

_SCRIPT = (
    """
([limit, within]) => {
    const root = within ? document.querySelector(within) : document;
    if (!root) return { fields: [], icons: [] };
"""
    + PAGE_HELPERS
    + """
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 1;
    const ctx = canvas.getContext('2d', { willReadFrequently: true });
    // Any CSS color (rgb, oklch, color(), a name) as [r, g, b, a], through the canvas.
    const rgba = (value) => {
        if (!value || value === 'transparent' || value === 'none') return [0, 0, 0, 0];
        ctx.clearRect(0, 0, 1, 1);
        ctx.fillStyle = '#000';
        ctx.fillStyle = value;
        ctx.fillRect(0, 0, 1, 1);
        const d = ctx.getImageData(0, 0, 1, 1).data;
        return [d[0], d[1], d[2], d[3] / 255];
    };
    const over = (top, below) => {
        const a = top[3];
        return [0, 1, 2].map((i) => top[i] * a + below[i] * (1 - a)).concat(1);
    };
    const hex = (c) => '#' + c.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
    // The page's base color (white, or dark where the page opts into dark mode), and its color scheme.
    const probe = document.createElement('div');
    probe.style.color = 'Canvas';
    document.documentElement.appendChild(probe);
    const canvasColor = rgba(getComputedStyle(probe).color);
    probe.remove();
    const dark = canvasColor[0] + canvasColor[1] + canvasColor[2] < 384;
    // The solid color behind an element, from its ancestors' backgrounds; null over an image or gradient.
    const behind = (el) => {
        const layers = [];
        for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
            const cs = getComputedStyle(n);
            if (cs.backgroundImage !== 'none') return null;
            const c = rgba(cs.backgroundColor);
            if (c[3] > 0) layers.push(c);
            if (c[3] >= 1) break;
        }
        return layers.reverse().reduce((below, top) => over(top, below), canvasColor);
    };
    const shown = (el, box) => {
        const cs = getComputedStyle(el);
        return box.width >= 4 && box.height >= 4 && cs.display !== 'none' && cs.visibility !== 'hidden'
            && Number(cs.opacity) > 0;
    };

    // The browser's own look, from a blank page with the same color scheme.
    const frame = document.createElement('iframe');
    frame.setAttribute('aria-hidden', 'true');
    frame.style.cssText = 'position:absolute;left:-9999px;top:0;width:300px;height:100px;border:0';
    document.body.appendChild(frame);
    const blank = frame.contentDocument;
    blank.open();
    blank.write('<!doctype html><html><body></body></html>');
    blank.close();
    blank.documentElement.style.colorScheme = dark ? 'dark' : 'light';
    const LOOK = ['appearance', 'backgroundColor', 'backgroundImage'];
    for (const side of ['Top', 'Right', 'Bottom', 'Left'])
        for (const part of ['Color', 'Style', 'Width']) LOOK.push('border' + side + part);
    const browserLook = (el) => {
        const twin = blank.createElement(el.localName);
        if (el.localName === 'input') twin.type = el.type;
        blank.body.appendChild(twin);
        const theirs = getComputedStyle(twin), ours = getComputedStyle(el);
        const same = LOOK.every((p) => theirs[p] === ours[p]);
        twin.remove();
        return same;
    };

    const fields = [];
    let fieldCount = 0;
    const skip = ['hidden', 'submit', 'button', 'reset', 'image', 'file', 'range', 'color'];
    for (const el of root.querySelectorAll('input, select, textarea')) {
        if (fieldCount >= limit) break;
        if (el.localName === 'input' && skip.includes(el.type)) continue;
        if (el.disabled || el.getAttribute('aria-disabled') === 'true') continue;
        if (el === document.activeElement) continue;  // shows its focus style, not its usual border
        const cs = getComputedStyle(el);
        const box = el.getBoundingClientRect();
        if (!shown(el, box)) continue;
        const option = el.type === 'checkbox' || el.type === 'radio';
        if (option && cs.appearance !== 'none') continue;  // the browser draws it
        if (browserLook(el)) continue;
        if (cs.backgroundImage !== 'none') continue;
        const back = behind(el.parentElement);
        if (!back) continue;
        const sides = [];
        for (const side of ['Top', 'Right', 'Bottom', 'Left']) {
            const style = cs['border' + side + 'Style'];
            if (style === 'none' || style === 'hidden' || parseFloat(cs['border' + side + 'Width']) < 0.5)
                continue;
            sides.push(hex(over(rgba(cs['border' + side + 'Color']), back)));
        }
        fieldCount++;
        fields.push({
            selector: selectorFor(el), hint: hintFor(el), html: htmlOf(el),
            sides, fill: hex(over(rgba(cs.backgroundColor), back)), behind: hex(back),
        });
    }
    frame.remove();

    const icons = [];
    const shapes = 'path, circle, rect, ellipse, line, polyline, polygon, text, use';
    for (const svg of root.querySelectorAll('svg')) {
        if (icons.length >= limit) break;
        if (svg.parentElement && svg.parentElement.closest('svg')) continue;
        const box = svg.getBoundingClientRect();
        if (!shown(svg, box) || box.width > 96 || box.height > 96) continue;
        const control = svg.closest('a[href], button, [role="button"], [role="link"], summary');
        const iconOnly = control && !control.innerText.trim();
        const named = svg.getAttribute('aria-hidden') !== 'true' && (svg.getAttribute('role') === 'img'
            || svg.hasAttribute('aria-label') || svg.hasAttribute('aria-labelledby')
            || svg.querySelector(':scope > title'));
        if (!iconOnly && !named) continue;
        if (control && (control.disabled || control.getAttribute('aria-disabled') === 'true')) continue;
        const back = behind(svg);
        if (!back) continue;
        const colors = new Set();
        let unknown = false;
        for (const shape of svg.querySelectorAll(shapes)) {
            const cs = getComputedStyle(shape);
            if (cs.display === 'none' || cs.visibility === 'hidden') continue;
            let opacity = 1;
            for (let n = shape; n && n !== svg.parentElement; n = n.parentElement)
                opacity *= Number(getComputedStyle(n).opacity);
            const paints = [[cs.fill, Number(cs.fillOpacity)]];
            if (parseFloat(cs.strokeWidth) >= 0.5) paints.push([cs.stroke, Number(cs.strokeOpacity)]);
            for (const [paint, alpha] of paints) {
                if (paint.startsWith('url(')) { unknown = true; continue; }
                const c = rgba(paint);
                if (c[3] * alpha * opacity <= 0) continue;
                c[3] *= alpha * opacity;
                colors.add(hex(over(c, back)));
            }
        }
        if (unknown || !colors.size) continue;
        icons.push({
            selector: selectorFor(svg), hint: hintFor(control && iconOnly ? control : svg),
            html: htmlOf(svg), colors: Array.from(colors), behind: hex(back),
        });
    }
    return { fields, icons };
}
"""
)


def _ratio(color: str, behind: str) -> float:
    fg, bg = _parse_hex(color), _parse_hex(behind)
    return contrast_ratio(fg, bg) if fg and bg else 21.0


def judge(found: dict[str, Any]) -> NonTextResult:
    """The measured fields and icons, and which fall below 3:1.

    A field fails when its fill doesn't stand out from the background and no border side does either; a
    field with neither a border nor a distinct fill has no edge to measure. An icon fails when none of its
    colors stands out.
    """
    result = NonTextResult()
    for field in found.get("fields", []):
        result.fields += 1
        if not field["sides"] or _ratio(field["fill"], field["behind"]) >= NEEDED:
            continue
        best = max(field["sides"], key=lambda c: _ratio(c, field["behind"]))
        _note(result, field, "field-border", best)
    for icon in found.get("icons", []):
        result.icons += 1
        _note(result, icon, "icon", max(icon["colors"], key=lambda c: _ratio(c, icon["behind"])))
    return result


def _note(result: NonTextResult, item: dict[str, Any], kind: str, color: str) -> None:
    ratio = _ratio(color, item["behind"])
    if ratio < NEEDED:
        result.problems.append(
            NonTextProblem(
                element=FeatureExample(selector=item["selector"], hint=item["hint"]),
                kind=kind,  # type: ignore[arg-type]
                color=color,
                behind=item["behind"],
                ratio=round(ratio, 2),
                html=item["html"],
            )
        )


def check_nontext_contrast(page: Page, within: str | None = None) -> NonTextResult:
    """Measure field borders and inline SVG icons against what's behind them (1.4.11); with `within`, only
    inside the element that CSS selector finds."""
    try:
        found = page.evaluate(_SCRIPT, [LIMIT, within])
    except Exception:  # noqa: BLE001 - a page that can't be measured is left to the checklist
        return NonTextResult()
    return judge(found)
