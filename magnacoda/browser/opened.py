"""Open what the page's controls open (menus, dialogs, panels), test inside, and close it again.

Anything that might open something is tried, whether or not it's marked up to say so: buttons, links to
`#`, `<summary>`, and custom controls Tab reaches; last, links to this same page with other `?...` values,
which a script may open in place (one that really loads a page is stopped). Then:

- 4.1.2: aria-expanded must change with what it opens, and be there at all (dialogs excepted); something
  that opens content in place must be a button, not a link or an element with no role; what looks like a
  dialog (an overlay, or something that takes the focus) needs a dialog role.
- 2.4.3: a dialog takes the focus, keeps Tab inside while it covers the page, and gives the focus back
  to its control when Escape closes it; Tab (or the arrow keys, in a `role="menu"`) goes from the control
  into what it opened.
- Inside what opened, the caller's checks run (axe-core and contrast; see orchestrator.py).
- Notes, not failures: aria-haspopup and aria-controls left out, and dialogs Escape doesn't close (ARIA
  practice, not WCAG).

Runs with requests blocked, except what a menu or dialog loads to show itself (blocking.let_through).
One level deep (nothing inside what opened is opened), at most LIMIT controls and BUDGET_S seconds.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from playwright.sync_api import Page

from magnacoda.browser.blocking import blocked
from magnacoda.browser.features import PAGE_HELPERS
from magnacoda.browser.hover import VISIBILITY_HELPERS
from magnacoda.browser.theme import fingerprint
from magnacoda.findings.models import FeatureExample, InteractionResult, PageNote, PageProblem
from magnacoda.preferences import DEFAULT_MENUS, MENUS_MAX

LIMIT = DEFAULT_MENUS
SECONDS_EACH = 4.0  # the time allowed per control (about 3.8 s measured), past what BUDGET_S covers
QUERY_LIMIT = 5  # of those, links to this page with other ?... values (pagination, filters, panels)
BUDGET_S = 40.0
_SETTLE_MS = 400  # time for a menu to animate in, or fetch what it shows
_MARK = "data-magnacoda-opener"
OPENED = "data-magnacoda-opened"  # on what the current control opened, while it's open
WITHIN = f"[{OPENED}]"
# A submenu: the controls inside what opened, and what each of them opens (one level further, menus only).
_SUB_MARK = "data-magnacoda-subopener"
INNER = "data-magnacoda-opened-inner"
_PREVIOUS = "data-magnacoda-opened-before"  # the submenu opened before this one, to see if it stayed open

# Called with what opened (a CSS selector) and the control that opened it, while it's open.
Inside = Callable[[str, FeatureExample], None]

_FIND_SCRIPT = (
    """
([limit, mark, queryLimit, within]) => {
"""
    + PAGE_HELPERS
    + VISIBILITY_HELPERS
    + """
    const notToggles = new RegExp('\\\\b(next|prev|previous|slide|close|dismiss|submit|send|search|'
        + 'log ?in|sign ?in|copy)\\\\b|[‹›←→]', 'i');
    const selector = '[aria-expanded], [aria-haspopup]:not([aria-haspopup="false"]), [aria-controls], '
        + 'button, [role="button"], summary, a[href^="#"], a[href=""], a[href^="javascript:"], '
        + '[tabindex]:not([tabindex^="-"])';
    const native = 'a[href], button, input, select, textarea, iframe, summary';
    const root = within ? document.querySelector(within) : document;
    if (!root) return [];
    const found = [];
    let more = 0;  // candidates past the limit, for "tested 15 of 48"
    const take = () => { if (found.length < limit) return true; more++; return false; };
    for (const el of root.querySelectorAll(selector)) {
        if (!shown(el) || el.disabled || el.getAttribute('aria-disabled') === 'true') continue;
        if (el.closest('[role="tablist"], [role="dialog"], [role="alertdialog"], dialog, '
            + '[aria-modal="true"]')) continue;
        const role = el.getAttribute('role') || '';
        if (role && !['button', 'link'].includes(role)) continue;  // tabs, options, switches: not openers
        const plain = el.matches('[tabindex]') && !el.matches(native) && !role;
        if (plain && getComputedStyle(el).cursor !== 'pointer') continue;  // a region, not a control
        const href = el.localName === 'a' ? el.getAttribute('href') : null;
        if (href && href.length > 1 && href.startsWith('#')) {
            const target = document.getElementById(decodeURIComponent(href.slice(1)));
            if (target && shown(target)) continue;  // a jump within the page, such as a skip link
        }
        const declared = el.hasAttribute('aria-expanded') || el.hasAttribute('aria-haspopup')
            || el.hasAttribute('aria-controls');
        if (!declared && el.localName !== 'summary') {
            if (el.localName === 'button' && el.form && el.type !== 'button') continue;  // sends a form
            if (el.hasAttribute('aria-pressed')) continue;
            const text = [el.getAttribute('aria-label'), el.innerText, el.title].join(' ');
            if (notToggles.test(text)) continue;
        }
        if (el.parentElement && el.parentElement.closest('[' + mark + ']')) continue;  // inside another one
        if (!take()) continue;
        el.setAttribute(mark, String(found.length));
        found.push({
            selector: selectorFor(el), hint: hintFor(el), html: htmlOf(el), tag: el.localName, role,
            expanded: el.getAttribute('aria-expanded'),
            haspopup: el.hasAttribute('aria-haspopup') && el.getAttribute('aria-haspopup') !== 'false',
            controls: (el.getAttribute('aria-controls') || '').split(/\\s+/).filter(Boolean)[0] || null,
            query: false,
        });
    }
    // Last, links to this same page with other ?... values: a script may open them in place. One that
    // really loads the page is stopped, and the next control is tried.
    const here = new URL(location.href);
    let queries = 0;
    for (const el of within ? [] : document.querySelectorAll('a[href]')) {
        if (queries >= queryLimit) break;
        if (el.hasAttribute(mark) || !shown(el) || (el.target && el.target !== '_self')) continue;
        if (el.closest('[role="dialog"], [role="alertdialog"], dialog, [aria-modal="true"]')) continue;
        let url;
        try { url = new URL(el.href); } catch (e) { continue; }
        if (url.origin !== here.origin || url.pathname !== here.pathname || !url.search
            || url.search === here.search) continue;
        queries++;
        if (!take()) continue;
        el.setAttribute(mark, String(found.length));
        found.push({
            selector: selectorFor(el), hint: hintFor(el), html: htmlOf(el), tag: 'a',
            role: el.getAttribute('role') || '', expanded: el.getAttribute('aria-expanded'),
            haspopup: el.hasAttribute('aria-haspopup'), controls: null, query: true,
        });
    }
    return { found, more };
}
"""
)

_BEFORE_SCRIPT = (
    """
([index, mark, opened]) => {
"""
    + VISIBILITY_HELPERS
    + """
    document.querySelectorAll('[' + opened + ']').forEach((el) => el.removeAttribute(opened));
    snapshot();
    const el = document.querySelector('[' + mark + '="' + index + '"]');
    return el ? el.getAttribute('aria-expanded') : null;
}
"""
)

# What the click opened: marked, and described. null if nothing new appeared.
_OPENED_SCRIPT = (
    """
([index, mark, opened, controls]) => {
"""
    + PAGE_HELPERS
    + VISIBILITY_HELPERS
    + """
    const el = document.querySelector('[' + mark + '="' + index + '"]');
    const seen = window.__magnacodaSeen || new WeakSet();
    const dialogs = 'dialog[open], [role="dialog"], [role="alertdialog"]';
    let box = Array.from(document.querySelectorAll(dialogs)).find((d) => shown(d) && !seen.has(d));
    if (!box && controls) {
        const target = document.getElementById(controls);
        if (target && shown(target) && !seen.has(target)) box = target;
    }
    // A tooltip or a message such as "Copied!" says something happened; it isn't what the control opens.
    const passing = '[role="tooltip"], [role="status"], [role="alert"], [aria-live]';
    const news = fresh(40, 16).filter((n) => !n.closest(passing) && !n.querySelector(passing));
    if (!box) box = news[0];
    if (!box) return null;
    const inner = box.matches(dialogs) ? box : box.querySelector(dialogs);
    if (inner && shown(inner)) box = inner;
    box.setAttribute(opened, '');

    const view = window.innerWidth * window.innerHeight;
    const fixed = (n) => {
        for (; n && n !== document.body; n = n.parentElement) {
            if (getComputedStyle(n).position === 'fixed') return true;
        }
        return false;
    };
    const area = (n) => { const r = n.getBoundingClientRect(); return r.width * r.height; };
    // An overlay: fixed in the window and big, or shown over a new backdrop that covers most of it.
    const overlay = (fixed(box) && area(box) >= view * 0.2)
        || news.some((n) => n !== box && !n.contains(box) && fixed(n) && area(n) >= view * 0.8)
        || (fixed(box.parentElement) && area(box.parentElement) >= view * 0.8);
    const focusInside = box.contains(document.activeElement);
    const dialogRole = box.matches(dialogs);
    const menuRole = Boolean(box.matches('[role="menu"], [role="listbox"]')
        || box.querySelector('[role="menu"], [role="listbox"]'));
    const items = box.querySelectorAll(
        'a[href], button, input, select, textarea, [tabindex]:not([tabindex^="-"])');
    const dialog = dialogRole || (!menuRole && (overlay || (focusInside && fixed(box))));
    return {
        hint: hintFor(box) || 'more content', dialog, dialogRole, menuRole, overlay, focusInside,
        modal: box.matches(':modal') || box.getAttribute('aria-modal') === 'true' || overlay,
        items: Array.from(items).filter(shown).length,
        expanded: el ? el.getAttribute('aria-expanded') : null,
    };
}
"""
)

_FOCUS_SCRIPT = """
([index, mark, opened]) => {
    const box = document.querySelector('[' + opened + ']');
    const el = document.querySelector('[' + mark + '="' + index + '"]');
    const now = document.activeElement;
    return {
        inside: Boolean(box && box.contains(now)),
        // Past the last element of a modal dialog the focus may go to the browser itself: not out.
        escaped: Boolean(box && now && now !== document.body && !box.contains(now)),
        onControl: Boolean(el && (el === now || el.contains(now))),
        open: Boolean(box && box.isConnected && box.getBoundingClientRect().height > 0
            && getComputedStyle(box).visibility !== 'hidden' && getComputedStyle(box).display !== 'none'),
    };
}
"""

_UNMARK_OPENED = f"() => document.querySelectorAll('{WITHIN}').forEach((e) => e.removeAttribute('{OPENED}'))"

# Before the next submenu opens: the one open now becomes "the one before".
_KEEP_SCRIPT = f"""() => {{
    document.querySelectorAll('[{_PREVIOUS}]').forEach((e) => e.removeAttribute('{_PREVIOUS}'));
    document.querySelectorAll('[{INNER}]').forEach((e) => {{
        e.removeAttribute('{INNER}');
        e.setAttribute('{_PREVIOUS}', '');
    }});
}}"""

# Whether the submenu opened before is still showing, and whether it covers the first item of the new one.
_LEFT_OPEN_SCRIPT = (
    """
([inner, previous]) => {
"""
    + PAGE_HELPERS
    + VISIBILITY_HELPERS
    + """
    const before = document.querySelector('[' + previous + ']');
    const now = document.querySelector('[' + inner + ']');
    if (!before || !shown(before) || (now && (before.contains(now) || now.contains(before)))) return null;
    let covers = false;
    const first = now && now.querySelector('a[href], button, [tabindex]:not([tabindex^="-"])');
    if (first && shown(first)) {
        const r = first.getBoundingClientRect();
        const points = [[r.left + 1, r.top + 1], [r.right - 1, r.top + 1], [r.left + 1, r.bottom - 1],
            [r.right - 1, r.bottom - 1], [(r.left + r.right) / 2, (r.top + r.bottom) / 2]];
        covers = points.every(([x, y]) => {
            const hit = document.elementFromPoint(x, y);
            return hit && before.contains(hit) && !now.contains(hit);
        });
    }
    return { hint: hintFor(before) || 'the one before', covers };
}
"""
)

_STILL_SHOWN_SCRIPT = (
    "(attributes) => {"
    + VISIBILITY_HELPERS
    + " return attributes.some((a) => Array.from(document.querySelectorAll('[' + a + ']')).some(shown)); }"
)

# A close button inside what opened, to put the page back when Escape and the control don't.
_CLOSE_SCRIPT = """
(opened) => {
    const box = document.querySelector('[' + opened + ']');
    if (!box) return false;
    const close = /\\b(close|dismiss|cancel|done|ok)\\b|^\\s*[×✕✖x]\\s*$/i;
    for (const b of box.querySelectorAll('button, [role="button"], a[href^="#"]')) {
        const text = [b.getAttribute('aria-label'), b.innerText, b.title].join(' ');
        if (close.test(text)) { b.click(); return true; }
    }
    return false;
}
"""


@dataclass
class _Tries:
    """What's left of the limit and time, shared by the controls and the submenus inside what they open."""

    left: int
    until: float
    ran_out: bool = False

    def take(self) -> bool:
        if self.left <= 0:
            return False
        if time.monotonic() > self.until:
            self.ran_out = True
            return False
        self.left -= 1
        return True


def open_and_test(
    page: Page, result: InteractionResult, inside: Inside | None = None, limit: int | None = LIMIT
) -> None:
    """Open what each control opens (up to `limit`; None: all), check it and what's inside, and close it."""
    if limit == 0:
        _untested(result, " *Menus and dialogs weren't opened (`--menus none`).* Check them yourself.")
        return
    most = MENUS_MAX if limit is None else limit
    marks = (_MARK, OPENED, _SUB_MARK, INNER, _PREVIOUS)
    with blocked(page, marks, fetches=True) as watch:
        try:
            found = page.evaluate(_FIND_SCRIPT, [most, _MARK, min(QUERY_LIMIT, most), None])
        except Exception:  # noqa: BLE001
            return
        controls: list[dict[str, Any]] = found["found"]
        started = time.monotonic()
        tries = _Tries(left=most, until=started + max(BUDGET_S, most * SECONDS_EACH))
        done = 0
        for index, control in enumerate(controls):
            if not tries.take():
                break
            done += 1
            watch.clear()
            if not _try_one(page, result, index, control, inside, watch, tries):
                break  # the page didn't go back to how it was: the rest would be tested on the wrong page
        result.tested["toggles"] = most - tries.left
        if result.tested["toggles"]:  # for the time estimate (estimate.py)
            result.seconds["toggles"] = round((time.monotonic() - started) / result.tested["toggles"], 2)
        _note_untested(result, done, len(controls) + found["more"], tries.ran_out)


def _note_untested(result: InteractionResult, done: int, total: int, ran_out: bool) -> None:
    """Say on 4.1.2's Check item when not every control was tried, and why."""
    if done >= total:
        return
    why = "before the time ran out" if ran_out else "as `--menus` allows"
    _untested(
        result,
        f" *{done} of the {total} buttons and links that might open a menu or dialog were clicked, {why}.*"
        " Check the others yourself, or scan again with `--menus all`.",
    )


def _untested(result: InteractionResult, text: str) -> None:
    result.notes.append(PageNote(element=FeatureExample(selector=""), num="4.1.2", note=text))


def _try_one(  # noqa: PLR0913 - one control's whole story, in order
    page: Page,
    result: InteractionResult,
    index: int,
    control: dict[str, Any],
    inside: Inside | None,
    watch: Any,
    tries: _Tries,
) -> bool:
    """Test one control; False if what it opened couldn't be closed again."""
    locator = page.locator(f'[{_MARK}="{index}"]')
    element = FeatureExample(selector=control["selector"], hint=control["hint"])
    focus_args = [index, _MARK, OPENED]
    try:
        locator.hover(timeout=2000)  # first, so a tooltip the pointer brings up isn't taken for it
        page.wait_for_timeout(250)
        colors = fingerprint(page)
        expanded_before = page.evaluate(_BEFORE_SCRIPT, [index, _MARK, OPENED])
        address = page.url
        locator.click(timeout=2000)
        page.wait_for_timeout(_SETTLE_MS)
        opened = page.evaluate(_OPENED_SCRIPT, [index, _MARK, OPENED, control["controls"]])
    except Exception:  # noqa: BLE001 - a control that can't be clicked is just skipped
        return True
    if watch.events:  # it tried to load another page: a link, not something that opens in place
        return True
    # A script changed the address without loading a page: what it shows has an address of its own, so a
    # link is right for it, and going back puts the page back.
    moved = page.url != address
    if opened is None:  # nothing new: perhaps it closed something, or switched the theme, so click it back
        try:
            if moved:
                page.evaluate("() => history.back()")
                page.wait_for_timeout(_SETTLE_MS)
                return True
            expanded = page.evaluate(_BEFORE_SCRIPT, [index, _MARK, OPENED])
            if expanded != expanded_before or fingerprint(page) != colors:
                locator.click(timeout=2000)
                page.wait_for_timeout(_SETTLE_MS)
            page.keyboard.press("Escape")
        except Exception:  # noqa: BLE001
            pass
        return True

    problem, note = _reporters(result, element, control)
    _judge(control, opened, expanded_before, moved, problem, note)
    _check_inside(inside, WITHIN, element)
    if opened["dialog"]:
        _dialog_keys(page, opened, focus_args, problem, note)
    else:
        if opened["items"] and not opened["focusInside"]:
            _menu_keys(page, opened, focus_args, problem)
        _submenus(page, result, inside, watch, tries)
    if not _put_back(page, locator, focus_args, changed=True, moved=moved):
        return False
    try:  # a submenu that lives outside the menu may still be showing
        return not page.evaluate(_STILL_SHOWN_SCRIPT, [INNER, _PREVIOUS])
    except Exception:  # noqa: BLE001
        return True


def _reporters(
    result: InteractionResult, element: FeatureExample, control: dict[str, Any]
) -> tuple[Callable[..., None], Callable[..., None]]:
    def problem(kind: str, detail: str = "") -> None:
        result.problems.append(PageProblem(element=element, kind=kind, detail=detail, html=control["html"]))

    def note(text: str, num: str = "4.1.2") -> None:
        result.notes.append(PageNote(element=element, num=num, note=text))

    return problem, note


def _judge(
    control: dict[str, Any],
    opened: dict[str, Any],
    expanded_before: str | None,
    moved: bool,
    problem: Callable[..., None],
    note: Callable[..., None],
) -> None:
    """The markup a control needs for what it turned out to open."""
    what = f'"{opened["hint"]}"'
    if control["expanded"] is not None and opened["expanded"] == expanded_before:
        problem("expanded-stale", str(expanded_before))
    elif control["expanded"] is None and not opened["dialog"] and control["tag"] != "summary" and not moved:
        problem("toggle-no-expanded", what)
    if control["tag"] == "a" and control["role"] != "button" and not moved:
        problem("opener-is-link", what)
    elif control["tag"] not in ("button", "summary", "a") and not control["role"]:
        problem("opener-no-role", what)
    if opened["dialog"] and not opened["dialogRole"]:
        problem("dialog-no-role", what)
    if (opened["dialogRole"] or opened["menuRole"]) and not control["haspopup"]:
        kind = "dialog" if opened["dialogRole"] else "menu"
        note(f'It opens a {kind} but has no `aria-haspopup="{kind}"`, so screen readers don\'t say so '
             "beforehand. ARIA practice, not a WCAG requirement.")  # fmt: skip
    if not opened["dialog"] and control["expanded"] is not None and not control["controls"]:
        note("It has no `aria-controls` naming what it opens. ARIA practice, not a WCAG requirement; only "
             "some screen readers use it.")  # fmt: skip


def _check_inside(inside: Inside | None, within: str, element: FeatureExample) -> None:
    if inside is None:
        return
    try:
        inside(within, element)
    except Exception:  # noqa: BLE001 - checks that fail inside leave the rest to run
        pass


def _submenus(
    page: Page, result: InteractionResult, inside: Inside | None, watch: Any, tries: _Tries
) -> None:
    """Open each control inside the open menu in turn, without closing the one before: opening the next
    usually closes it. One left open is noted; one that covers the new submenu's first item is a problem."""
    try:
        subs: list[dict[str, Any]] = page.evaluate(_FIND_SCRIPT, [max(tries.left, 0), _SUB_MARK, 0, WITHIN])[
            "found"
        ]
    except Exception:  # noqa: BLE001
        return
    before = ""  # the control whose submenu opened last
    for index, control in enumerate(subs):
        if not tries.take():
            break
        locator = page.locator(f'[{_SUB_MARK}="{index}"]')
        element = FeatureExample(selector=control["selector"], hint=control["hint"])
        watch.clear()
        try:
            page.evaluate(_KEEP_SCRIPT)
            expanded_before = page.evaluate(_BEFORE_SCRIPT, [index, _SUB_MARK, INNER])
            address = page.url
            locator.click(timeout=2000)
            page.wait_for_timeout(_SETTLE_MS)
            opened = page.evaluate(_OPENED_SCRIPT, [index, _SUB_MARK, INNER, control["controls"]])
        except Exception:  # noqa: BLE001
            continue
        if watch.events or opened is None or opened["dialog"]:
            continue  # a link, nothing new, or a dialog from a menu (left to the outer close)
        problem, note = _reporters(result, element, control)
        _judge(control, opened, expanded_before, page.url != address, problem, note)
        _check_inside(inside, f"[{INNER}]", element)
        if opened["items"] and not opened["focusInside"]:
            _menu_keys(page, opened, [index, _SUB_MARK, INNER], problem)
        try:
            left = page.evaluate(_LEFT_OPEN_SCRIPT, [INNER, _PREVIOUS])
        except Exception:  # noqa: BLE001
            left = None
        which = f'the submenu of "{before}"' if before else f'"{left["hint"]}"' if left else ""
        if left and left["covers"]:
            problem("submenu-covered", which)
        elif left:
            note(f"Opening it left {which} open. Not a WCAG failure by itself, as long as nothing covers "
                 "what's in use.", "2.4.11")  # fmt: skip
        before = control["hint"] or control["selector"]


def _dialog_keys(page: Page, opened: dict, focus_args: list, problem: Callable, note: Callable) -> None:
    what = f'"{opened["hint"]}"'
    try:
        if not opened["focusInside"]:
            page.wait_for_timeout(800)  # some dialogs move the focus only once they've faded in
            opened["focusInside"] = page.evaluate(_FOCUS_SCRIPT, focus_args)["inside"]
        if not opened["focusInside"]:
            problem("dialog-focus-not-moved", what)
        elif opened["modal"]:
            for _ in range(min(opened["items"] + 2, 12)):
                page.keyboard.press("Tab")
                if page.evaluate(_FOCUS_SCRIPT, focus_args)["escaped"]:
                    problem("dialog-focus-escapes", what)
                    break
        page.keyboard.press("Escape")
        page.wait_for_timeout(_SETTLE_MS)
        state = page.evaluate(_FOCUS_SCRIPT, focus_args)
        if state["open"]:
            note("Escape doesn't close the dialog it opens. ARIA practice, not a WCAG requirement, as long "
                 "as there's a close button the keyboard can reach.")  # fmt: skip
        elif opened["focusInside"] and not state["onControl"]:
            problem("focus-not-returned", what)
    except Exception:  # noqa: BLE001
        pass


def _menu_keys(page: Page, opened: dict, focus_args: list, problem: Callable) -> None:
    """From the control, Tab (or Down, in a role="menu") should go into what it opened."""
    try:
        if not page.evaluate(_FOCUS_SCRIPT, focus_args)["onControl"]:
            return  # the click left the focus elsewhere: nothing to judge from
        page.keyboard.press("ArrowDown" if opened["menuRole"] else "Tab")
        page.wait_for_timeout(100)
        if not page.evaluate(_FOCUS_SCRIPT, focus_args)["inside"]:
            problem("opened-out-of-order", f'"{opened["hint"]}"')
    except Exception:  # noqa: BLE001
        pass


def _put_back(page: Page, locator: Any, focus_args: list, changed: bool, moved: bool = False) -> bool:
    """Close what opened: back to the address before (if a script changed it), Escape, the control again,
    then a close button inside. False if it stays open."""

    def still_open() -> bool:
        try:
            return bool(page.evaluate(_FOCUS_SCRIPT, focus_args)["open"])
        except Exception:  # noqa: BLE001
            return False

    if not changed:
        return True
    attempts: list[Callable[[], object]] = [
        lambda: page.evaluate("() => history.back()") if moved else None,
        lambda: page.keyboard.press("Escape"),
        lambda: locator.click(timeout=2000),
        lambda: page.evaluate(_CLOSE_SCRIPT, OPENED),
    ]
    for attempt in attempts:
        if not still_open():
            break
        try:
            attempt()
            page.wait_for_timeout(_SETTLE_MS)
        except Exception:  # noqa: BLE001
            continue
    else:
        if still_open():
            return False
    try:
        page.evaluate(_UNMARK_OPENED)
    except Exception:  # noqa: BLE001
        pass
    return True
