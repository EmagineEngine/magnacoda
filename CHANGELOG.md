# Changelog

All notable changes to this project are documented in this file.

## [0.1.12] - 2026-12-02

### Deeper scans, easier help

#### Scanning

- Scans now test menus and dialogs. They open each menu or dialog, check what's inside, and check that it tells screen readers when it's open and works with the keyboard.
- You can limit the menu and dialog checks. `--menus` sets how many buttons and links a scan clicks to look for menus and dialogs. `--menus none` skips them, which saves time when you've changed only content.
- Non-text contrast is checked. Scans flag form field borders and inline SVG icons that don't stand out from the background (WCAG 1.4.11).
- The time estimate fits your computer. After five scans, it's based on your own scan times, and says when it has adjusted.

#### Questions and help

- Help is one word away. `help` typed at any question opens the help for the command you're running, then asks the question again.
- Hints read well in a narrow window. The scan hints and the option lists in help no longer break mid-column.

#### Setup and updates

- Development builds are easy to spot. If you run a development build, `update` says so and shows the command that switches to the latest release.
- A missing browser is easier to fix. When a scan can't find its browser, it says plainly what to run.

## [0.1.11] - 2026-11-28

### Help where you need it

#### Scanning

- For easier scanning of pages behind a login, `login` saves your login to a site, so `scan --login` can scan pages behind it. `logout` deletes it.
- Building a custom scan is easier. At the scan's options question, you can add options over several answers before starting.
- In-context help is available. `?` typed alone at any question gives hints for it; at the scan questions it shows the most used options.

#### Help and the docs

- Searching the docs is easier. Enter `search DOC WORDS` to open a document at the first place that has the words you typed; `help COMMAND` opens at that command.
- Navigating the documentation is easier. A mention of another section, such as the url-rules section or `docs starting`, is a link: `Tab`, then `Enter`.
- For easier reference, you can press `w` in the help viewer to open the same page on the magnacoda.dev website.

#### The review page

- Review page wording is clearer and interactive. A ticked item's wording says it's done: **Fixed**, **Checked by hand**.
- The review page is more accessible. On a phone, it shows each problem found as a card, with nothing to scroll sideways.
- The review page asks for human judgment on wide data tables. When a data table is wider than the window, the checklist asks a person to judge it, since WCAG lets a table scroll.

## [0.1.10] - 2026-11-20

### Maintenance release

#### Changed

- The review page opens with Findings and the checklist closed, and says what each part holds, so the checklist is easy to find.

#### Fixed

- In a narrow window, the menu, the questions and the scan's progress break between words.

## [0.1.9] - 2026-11-16

### Smoother scans

#### Changed

- After the time estimate, a scan asks whether to start when it has no faster settings to offer.
- Every question ends with the prompt's chevron, in its color, to show where to type. In screen reader mode it stays a colon.
- `scan` on its own asks for the page and any options, and offers favorites and recent scans as the wizard does. A long list is offered for viewing, not printed.
- `scan example.com` asks the same options question as `scan` and then the address. A page's saved scans are listed when you type `recent` or `fav`.
- In the wizard, picking a recent or favorite scan no longer asks for its page again.
- The menu lists `wizard` before `scan`.
- Pressing Enter alone at the prompt gets an answer every third time.
- The shell's text has a little space at the left and right edges of the window.
- On the `news` page, the up and down arrows pick a news item without `Tab` first.
- `news` always lists this version's notes, then earlier versions' notes and up to five news items by date, ten in all. It links to all the news on the website.
- The wizard ends with a question for any other options, which can be typed after the address; Enter keeps a saved scan's own.
- `update` also downloads the browser a new version needs, and a scan that finds its browser missing offers to download it.
- A message that something unexpected went wrong is now one short line. `errors` shows the details, and `errors on` always does.

#### Fixed

- On Windows, the review page's Done button no longer ends with an error.
- On Windows, bold text in the classic console is readable on a light background.

## [0.1.8] - 2026-11-10

### Maintenance release

#### Changed

- The start waits up to two seconds for the day's update check, so a new version is announced right away.
- In the shell, a command can start with a period, as in Node's shell (`.help`, `.exit`).
- On Windows, links in the help viewer are clickable in VS Code's and PyCharm's terminals.

#### Fixed

- On Windows, the classic console and Git Bash show the right colors with a light color scheme.

## [0.1.7] - 2026-11-09

### Maintenance release

#### Changed

- In the help viewer's `g` list, the arrow keys pick a section without `Tab`, and `/` searches the whole document.
- The docs are easier to use. The guide to writing add-ons is its own document, `view add-ons.md`, and `view contributing.md` is shorter.

## [0.1.6] - 2026-11-05

### At home on Windows

#### Fixed

- On Windows, the shortcut opens Windows Terminal, when installed, instead of the classic console.
- On Windows, the help viewer shows full colors and shades code under default colors.
- Checklist ticks show as `[x]` in the classic Windows console, whose fonts lack `✓`.

## [0.1.5] - 2026-11-05

### A plain command line

#### Changed

- The shell starts with a short welcome.
- Color in the shell is kept to a minimum, *magnacoda* on the command list and `»` in the prompt.
- The `menu` command lists the commands below what's on screen, with a tip the first time; `clear` and `cls` start a fresh page.
- Each command's output has a blank line above and below.
- At numbered lists, Enter cancels, and `scan` says how to cancel before its first question.
- Stopping a review in the terminal ends the review page, too.
- After help closes on a resized window, the screen stays as it is; `refresh_after_resize` under `[pager]` brings back the fresh page.
- Tips start again at the first one after an update.

#### Fixed

- On a Mac, the shortcut shows once in Launchpad, opens one window in front, and closes it when you leave.
- On Windows, the shell's colors show, matched to the terminal's background.
- Saying no to Chromium no longer ends `setup` before the shortcut question.

#### Removed

- The title screen, `--title` and the `title` preference.

## [0.1.4] - 2026-11-03

### Keeping up to date

#### Added

- `uninstall` removes *magnacoda* and its shortcuts, and asks before deleting settings, Chromium or saved scans.
- News and updates show on the title screen, and leaving the shell offers an available update.
- `update` shows what's new before installing.

#### Changed

- `news` lists its items by number, starting with what's new in a newer version; `news 2` opens the second.
- In section lists, Tab starts picking, `›` marks the pick, and the arrows go on from what typing highlights.
- The wizard says how to cancel.

## [0.1.3] - 2026-11-01

### Maintenance release

#### Added

- A title screen when the shell starts (`--title`; `title` in preferences).
- The logo on the review page.

#### Fixed

- An option typed alone in the shell no longer starts a second shell.

## [0.1.2] - 2026-11-01

### A smoother start, and smarter AI

#### Added

- `recheck FOLDER` rechecks one scan straight away. Scripts and AI agents get three rechecks before handing over to a person (`[recheck] limit` in preferences).
- A full example of working with an AI coding agent and *magnacoda*'s AI (`docs full example`).
- The contributing guide comes with *magnacoda* (`view CONTRIBUTING.md`).

#### Changed

- The first run offers setup, and setup offers the wizard.
- `--ai semantic` reads pages more like a screen reader does, so it raises fewer false alarms.
- `recheck` leaves the AI's suggestions for a person to judge instead of counting them as fixed.

#### Fixed

- Images hidden from screen readers no longer show up as missing their text alternative.
- Code examples in numbered steps stay in their step in the help viewer.

## [0.1.1] - 2026-10-31

### Easier updates

#### Changed

- The `update` command now upgrades installations of *magnacoda* that were made with uv, along with any add-ons installed with *magnacoda*. This matches the `update` command's upgrade behavior for pipx.
- Works with Playwright 1.64, so a new install scans with Chromium 156 and Firefox 157.
- The README's installation steps start with uv on Windows, macOS and Linux, since it brings its own Python. pipx follows as the alternative.
- The *magnacoda* logo now stays readable when GitHub's appearance setting differs from the browser's light or dark mode. The slogan under it is now text rather than part of the image, so screen readers read it and it follows the page's colors.

#### Fixed

- `update` recognizes a uv install kept in a folder of its own (`UV_TOOL_DIR`). It used to try pip there, which failed.

## [0.1.0] - 2026-10-30

### The first public release

#### Added

- First public release: a command-line accessibility scanner for a single page URL.
  - Licensed under the Functional Source License, Version 1.1, MIT Future License (FSL-1.1-MIT): free to use, change and share for anything but a competing commercial product or service, and each version becomes MIT-licensed two years after release. An additional permission (`LICENSE-ADDITIONAL-PERMISSION.md`) allows consultants and agencies to use it in client work. Contributions come under the terms in CONTRIBUTING (sign-off on each commit).
  - Detects WCAG 2 issues with axe-core running in a real browser (Chromium or Firefox, via Playwright), including JavaScript-rendered pages and single-page apps.
  - Optional AI reasoning through your own Anthropic API key, or through your Claude Code login so a Claude subscription can be used (`--ai-engine`): plain-language explanations for the top 10 findings, and a second pass for issues axe-core can't detect.
  - Fix suggestions for every finding, from offline templates or AI-written fixes.
  - For problems caused by CSS (links without underlines, low contrast, removed focus outlines, clipped text, small targets), where the style is set: the rule, file and line, and with a source map the original file you edit.
  - Desktop and mobile in one report (`--screen both`, the wizard's default; the phone is a Pixel 8 Pro), with problems found on only one screen pointed out, and dark mode checked on every scan in seconds (contrast, images, keyboard focus; skipped when the page looks the same in dark mode).
  - A checklist of every WCAG criterion in scope, showing what was checked automatically and what still needs a human.
  - Every scan is saved in its own folder (checklist, results and screenshots) in `magnacoda-scans` in your Documents folder, wherever *magnacoda* starts, and ends with a short summary; `--show-findings` shows the full findings in the terminal, `-o FILE` writes a copy of the results for CI, and CI exit codes come from `--fail-on`.
  - An interactive shell, a guided wizard that can start from a recent scan, and a sectioned `help` command that pages like `man`; press `g` and type a section's number or name, `o` to open another document (the manual, the license, a `.md` file of your own), or `/` to find a word or phrase.
  - `shortcut` adds *magnacoda* to the app menu, Start menu (with `Ctrl+Alt+M`) or Applications folder, the desktop, or both; `setup` offers it.
  - Support for add-ons: packages that add commands, wizard steps and after-scan actions (see CONTRIBUTING).
  - `recheck` (and a Recheck fixes button on the review page) tests a saved scan's Fix items again in seconds and updates its checklist in place, also behind a login (the scan's saved login file, or `--cookie`, `--extra-http-header`, `--storage-state`).
  - A file name typed as the address (README.md) is pointed to `view` instead of being scanned as a website.
  - An address that redirects to another site is checked before the scan and asked about at the terminal; the report is of the page actually scanned, with where it came from. A page that moves on to another by itself after a delay fails 2.2.1 Timing Adjustable.
  - In the checklist, each element has one box for its checks (each Fix keeps its own), elements with exactly the same items are listed together as a stack, and an image with no text alternative asks whether it's purely decorative.
  - The review page shows the findings first, open, and the checklist after, closed, each with its count on the line that opens it, and ends with a back-to-top link.
  - `review` returns to the list of saved scans after each one, until you press Enter to leave it.
  - Fix suggestions name what axe-core found on the element, such as the tags a list may not contain, and show code as code.
  - The daily check for updates and news names your version of *magnacoda* and nothing else; news.magnacoda.dev keeps only daily totals of its checks.
  - Radio buttons and checkboxes that share a name are listed once in the checklist, as one question with its options, and a group whose question isn't named for screen readers is listed to fix.
  - axe-core runs apart from the page's own scripts (in Chromium), so pages whose old JavaScript libraries change built-in functions can be scanned.
  - Running a favorite also says how long the scan will take and offers faster settings.
  - Leaving the shell says one of a few words of encouragement, in turn, instead of the same thank-you.
  - A short list of scan options, with the rarely needed ones (browser, exact screen size, one theme only, `--wait` for slow pages, the AI model) in an advanced section of `help`; AI-written fixes come with `--ai`, and an unknown option gets a one-line error.
  - On a long run, the spinner says about how much time is left, and a saved scan ends briefly: what it found, where it's saved, and what to type next.
  - A scan that exits with code 1 because of `--fail-on` says so, and how many problems caused it; one that can't finish says why, and that exit code 2 means nothing was checked. An unexpected failure gives a one-line message instead of a traceback (`-v` shows the details).
  - The wizard asks fewer questions: fix suggestions, output format and fail-on (for scripts and CI) are left at their defaults.
  - The wizard checks the page first and says about how long the scan will take, offering settings that make it faster.
  - `--quick` (or `quick = on` in preferences.ini) leaves out the slowest page tests, about 10 seconds a scan.
  - A saved scan ends with a short summary of what it found (the findings are on its review page; `--show-findings` shows them on screen, too) and the command to open it, on a line of its own.
  - `review`: list the scans saved in a folder and review one in your browser, with its pictures and a box to tick on every item (saved into the checklist), or in the help viewer with `--no-browser`.
  - A repeat scan of the same page keeps the items you checked in the previous one; failures found again start unticked.
  - On a page with no audio, video or embedded player, the audio and video criteria are listed as not applicable, already ticked.
  - Hover content, expand and collapse buttons, mouse-only controls and single-key shortcuts are tried (WCAG 1.4.13, 4.1.2, 2.1.1, 2.1.4), content that moves by itself without a pause button is found (2.2.2), and each video's Check items say whether it has an audio description track.
  - The layout is tried at 320 px wide, with WCAG's text spacing and at 200% zoom, for WCAG 1.4.10, 1.4.12 and 1.4.4: elements that make the page scroll sideways and text that gets cut off are listed to fix.
  - Tab is pressed through the page, for WCAG 2.4.7, 2.4.11, 2.1.2, 3.2.1 and 2.4.1: focus that can't be seen, focus hidden under a banner, keyboard traps, changes on focus and a skip link that doesn't work are listed to fix, and the focus order is noted for a person to judge.
  - Password fields are tried for pasting and password managers (WCAG 3.3.8), and fields that seem to ask for the visitor's own details without a matching `autocomplete` value are listed with the value to add (1.3.5).
  - Forms are sent empty, for WCAG 3.3.1, 3.3.3 and 4.1.3: missing error text, error text not tied to its field, and errors screen readers aren't told about are listed to fix, and the messages are shown for a person to judge.
  - Form fields are tried for WCAG 3.2.2 On Input: a field that sends the form, loads another page, opens a window or moves the focus just because its value changed is listed to fix (nothing is sent to the site while this runs).
  - A spinner, with what the scan is doing, while it runs (`spinner = off` in preferences.ini for screen readers).
  - Requires certifi 2026.10.19 or later, which no longer trusts the compromised eMudhra emSign certificates.
  - When a screen reader is running, the shell and wizard offer once to turn off typed-out text, the spinner and paging; `screenreader on` and `off` do it any time.
  - Flags elements that are hidden visually but still reachable by keyboard and screen readers, such as a honeypot form field.
  - Each saved scan gets its own folder, with screenshots of the page's images shown in the checklist next to their alt text.
  - `readme` and `docs`: the README, which gets you started, and the full manual (`docs/manual.md`), in the terminal one section at a time; `view FILE` shows any Markdown or text file the same way. `help` lists every option in a line, and `docs scan` explains them.
  - A tip under the shell's banner each time it starts (`tips = off` in `preferences.ini` turns them off).
  - Favorites, an add-on that comes with *magnacoda*: save scans from the wizard, start them again from its start-up list, and list or delete them with `favorites`.
  - `magnacoda setup` to install the browser and save your API key.
  - Update notices and news: a once-a-day check (which can be turned off) for new versions and news, shown on the shell's banner and by `news`; `update` installs a new version.
