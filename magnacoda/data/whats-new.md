# What's new in *magnacoda*

<!--
The notes shown by `news` (section "whats-new") for the version that is installed, and announced once on the shell banner after someone upgrades ("what's new in 0.4.0 - type news"). A first install isn't announced.

HOW IT IS READ
  * Anything inside an HTML comment, like this one, is a note to editors. It is never shown.
  * "## X.Y.Z" starts the notes for that release (with its date, as in "## 0.4.0 - 2026-11-10", which the `news` list shows). Add a section, newest first, before tagging each release; a version without a section shows no notes and isn't announced.
  * Write for people who use *magnacoda*, not for developers: what they can do now, in plain words, one long line per paragraph. Terms and lists work as in help.md.
  * Keep each entry to one short sentence, two at most, about what it does for people. Leave the details to the manual and help.
  * Under the version, a "### Theme" heading names what the release is about in a few words (the website's news list shows it after the version). Then "#### Group" headings, such as Scanning, Help and the docs, The review page, with the related entries together. CHANGELOG.md uses the same theme, groups and order.
-->

## 0.1.12 - 2026-12-02

### Deeper scans, easier help

#### Scanning

- Scans open the page's menus and dialogs, check what's inside them, and check that each menu or dialog tells screen readers when it's open and works with the keyboard.
- `--menus` sets how many buttons and links a scan clicks to look for menus and dialogs. `--menus none` skips them, which saves time when you've changed only content.
- Scans check that form field borders and inline SVG icons stand out from the background (WCAG 1.4.11).
- After five scans, the time estimate is based on how long scans take on your computer.

#### Questions and help

- `help` typed at any question opens the help for the command you're running, then asks the question again.
- In a narrow window, the scan hints and the option lists in help no longer break mid-column.

#### Setup and updates

- If you run a development build, `update` says so and shows the command that switches to the latest release.
- When a scan can't find its browser, it says plainly what to run.

## 0.1.11 - 2026-11-28

### Help where you need it

#### Scanning

- `login` saves your login to a site, so `scan --login` can scan pages behind it. `logout` deletes it.
- At the scan's options question, you can add options over several answers before starting.
- `?` typed alone at any question gives hints for it; at the scan questions, the most used options.

#### Help and the docs

- `search manual WORDS` opens the manual at the first place that has the words, and `help login` opens at that command.
- In help, a mention of another section, such as the url-rules section or `docs starting`, is a link: `Tab`, then `Enter`.
- In the help viewer, `w` opens the section you're reading on magnacoda.dev.

#### The review page

- A ticked item says it's done: **Fixed**, **Checked by hand**.
- On a phone, each problem found is a card, with nothing to scroll sideways.
- A data table wider than the window is no longer a problem to fix: the checklist asks a person to judge it, since WCAG lets a table scroll.

## 0.1.10 - 2026-11-20

### Maintenance release

- The review page opens with Findings and the checklist closed, and says what each part holds, so the checklist is easy to find.
- In a narrow window, the menu, the questions and the scan's progress break between words.

## 0.1.9 - 2026-11-16

### Smoother scans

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
- On Windows, the review page's Done button no longer ends with an error.
- On Windows, bold text in the classic console is readable on a light background.

## 0.1.8 - 2026-11-10

### Maintenance release

- The start waits up to two seconds for the day's update check, so a new version is announced right away.
- In the shell, a command can start with a period, as in Node's shell (`.help`, `.exit`).
- On Windows, links in the help viewer are clickable in VS Code's and PyCharm's terminals.
- On Windows, the classic console and Git Bash show the right colors with a light color scheme.

## 0.1.7 - 2026-11-09

### Maintenance release

- In the help viewer's `g` list, the arrow keys pick a section without `Tab`, and `/` searches the whole document.
- The docs are easier to use. The guide to writing add-ons is its own document, `view add-ons.md`, and `view contributing.md` is shorter.

## 0.1.6 - 2026-11-05

### At home on Windows

- On Windows, the shortcut opens Windows Terminal. Remake it with `shortcut remove`, then `shortcut`.
- The help viewer now shows its full colors and code shading on Windows.
- The classic Windows console shows ticks as `[x]`, since its fonts lack `✓`.

## 0.1.5 - 2026-11-05

### A plain command line

- `menu`
  Lists the commands. `clear` starts a fresh page.
- A short welcome replaces the title screen.
- Blank lines set off each command's output.
- Enter cancels at numbered lists.
- Stopping a review ends its browser page, too.
- Mac shortcuts open one window and close it after.
- Colors show on Windows, too.
- Setup offers a shortcut even when you skip Chromium.

## 0.1.4 - 2026-11-03

### Keeping up to date

- `news`
  Numbered, starting with what's new in a newer version. Type a number to read an item.
- `uninstall`
  Removes *magnacoda* and its shortcuts, and asks before deleting your settings, Chromium or scans.
- News and updates show on the title screen, and `update` shows what's new before installing.
- In a section list (`g`), the arrows go on from what your typing highlights.

## 0.1.3 - 2026-11-01

### Maintenance release

- `--title`
  Shows the title screen. Set how often with `title` in preferences.
- The review page shows the *magnacoda* logo.
- An option typed alone in the shell no longer opens a second shell.

## 0.1.2 - 2026-11-01

### A smoother start, and smarter AI

- `setup`
  Offered the first time you open *magnacoda*, and it then offers to start the wizard.
- `--ai semantic`
  The AI reads your page more like a screen reader does, so it raises fewer false alarms.
- `recheck FOLDER`
  Rechecks one scan straight away. Scripts and AI agents get three rechecks before handing over to you.
- `docs full example`
  One round of work with your AI coding agent and *magnacoda*'s AI, from scan to review.
- `view CONTRIBUTING.md`
  The guide to contributing and add-ons now comes with *magnacoda*.
- Images hidden from screen readers no longer show up as missing their text alternative.
- Code examples in numbered steps stay in their step, closer to the left edge.

## 0.1.1 - 2026-10-31

### Easier updates

- `update`
  If you installed *magnacoda* with uv, `update` now upgrades it for you, along with any add-ons, instead of showing a command to run yourself. It still asks first.

## 0.1.0 - 2026-10-30

### The first public release

Scan a web page for WCAG 2 accessibility issues in a real browser, with plain-language explanations and fix suggestions.

- `wizard`
  Let the wizard build your scan: it asks a few questions, then shows the command it made.
- `favorites`
  See the scans you saved from the wizard, restart one from its first question, or delete the ones you no longer need.
- `help`
  Read all of the help, one screen at a time: press `g` to go to a section, `o` to open another document, or `/` to find a word.
- `news`
  Check for updates, read these notes, and see the news about *magnacoda*.
- `screenreader on`, `screenreader off`
  Choose how *magnacoda* shows text. With `screenreader on`, text appears at once, a plain line replaces the spinner during a scan, and help prints as a single page. With `screenreader off`, text flows down the page, a spinner shows a scan's progress, and help comes one page at a time.
- `shortcut`
  Install shortcuts to open *magnacoda* from your app menu or Start menu, or from your desktop.
- `readme`, `docs`
  Read the README and the full manual, one section at a time, without leaving *magnacoda*.
