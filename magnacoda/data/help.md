# *magnacoda* help

<!--
This file is everything shown by `help` and `--help`.
Edit it freely; no code changes are needed. It is ordinary Markdown, so it also reads well in Typora or on GitHub, but only the few forms below are understood.

HOW IT IS READ
  * Anything inside an HTML comment, like this one, is a note to editors. It is never shown.
  * A level-2 heading, `## name`, starts a section. The name is short (a few words at most); it is shown in lower case in the pager's key hints and in its numbered section list (the `g` key), not above the section itself.
    `help` pages through the sections in the order they appear here; when paging is off it prints them all, in the same order.
    The first section must be "overview": `help` opens on it.
    Anything above the first section (such as the title) is never shown.
  * A level-3 heading, `### Label`, is shown as a plain line: `Label`.
  * Write each paragraph as ONE long line. It is wrapped to the terminal width when shown, so do not break lines by hand.
  * A list item that starts with a term in backticks is a command, option or example:
        - `--level [A|AA|AAA]`
          Conformance level. Default: AA.
          The term is never wrapped, so keep it short. Put its description on the next line, indented 2 spaces; descriptions are wrapped.
          Text on the same line after the term (- `scan URL` Scan a page) is shown beside it instead, lined up with the other items in that list. It is never wrapped, so keep it short, too.
  * **bold**, *italic* and `code` are styled in the pager; printed, they show as written.

ON THE WEBSITE
This file is also the help on magnacoda.dev, one page per section. Two kinds of comment mark what differs there, and the app ignores both:
  * A comment holding only the word cli, then a comment holding only /cli: what is between them is shown here but left off the website. Use it for keys and other things about this viewer.
  * A comment that starts with web: shows the rest of its text on the website only.
References such as `docs starting`, `help scan` or the url-rules section become links, in the help viewer and on the website, so write them as usual.

KEEP IT COMPLETE
This is the only help: commands have no --help of their own. If you add or rename a scan flag or a command, update the matching section below (tests check that every scan flag and every command is mentioned).
-->

## overview

*magnacoda* is a WCAG 2 accessibility scanner for developers and content managers comfortable in a terminal. It explains what it finds and how to fix it, so you can act on the results right away and learn as you go.

- Open a terminal and run *magnacoda* with no arguments to start an interactive shell. Let the **wizard** ask a few plain-language questions and build the scan for you. To learn how to open a terminal on your computer, type `docs starting`.
- Or scan a page directly from the command line with `magnacoda scan URL [OPTIONS]`. The URL can be short, such as example.com or localhost:3000: *magnacoda* fills in the rest.
- To use the AI tiers you can provide your own Anthropic API key (`setup` can save the key for you), or use Claude Code if it is installed and logged into your Claude subscription.
- AI works with *magnacoda* both ways: your AI coding agent can run *magnacoda*, and *magnacoda* can use AI itself. To see both in one round of work on a page, type `docs full example`.

<!-- cli -->In the help viewer, press `g` to **go** to a section, or `Space` to go to the next page and learn about the **wizard**.

The help viewer shows its keys at the bottom of the screen. To open a page this help mentions, such as `docs starting`, press `o`, type it and press `Enter`. For other commands, first press `q` or `Esc` to close the help viewer.<!-- /cli --><!-- web: The **wizard**, next, is the easiest place to start. -->

## wizard

### The guided wizard

This is the easiest way to start, and you don't need to know any options. Type `wizard` in the shell.

The wizard asks for the page's address, then a few questions: the WCAG level, AI reasoning, and which screens to test (a desktop and a phone, unless you choose only one). Dark mode is checked, without asking. Each question is explained in a line and has a default, which you accept by pressing `Enter`.

Before scanning, the wizard shows the full command it built, so you can learn the options over time. It also estimates how long the scan will take and offers settings that make it faster, or asks whether to start when there are none to offer. Nothing runs until you say so.

Next time, the wizard will ask whether to start a new scan or a recent scan. If you type recent, you can pick a scan by number to run it again, or answer yes to "Change anything?" to use it on a new address.

## url-rules

### URL rules

When you type the URL, *magnacoda* fills in https:// or http:// if you omit it, and always reports which address it will scan. History and saved scans keep the full address.

- `https://example.com`
  A full address is used exactly as typed. file:///path/page.html scans a file on your computer.
- `example.com`
  Becomes https://example.com. If that cannot connect, *magnacoda* tries http://example.com once, as browsers do (but without --cookie or --extra-http-header, to avoid sending unencrypted private data).
- `localhost:3000`
  Local addresses are recast as http:// addresses. Examples are localhost, 127.0.0.1, home or office network addresses such as 192.168.1.20, and names ending in .localhost, .local or .test.
- `mysite`
  A one-word name, such as a name you have added to your computer's *hosts* file, becomes http://mysite, if a computer by that name is found. Otherwise *magnacoda* will report that no computer was found, under the assumption that it was a mistyped command; you can force the scan by typing http://mysite.
- `mysite:8080`
  A one-word name with a port always gets recast as http://mysite:8080.
- `FILENAME.md`
  A file name can look like a web address. In this case, .md is Moldova's domain. If a file by that name is in the current folder, *magnacoda* doesn't run the scan. Instead it explains how to read the file, scan it, or scan a website with the same name.
- `1`
  A number on its own is never an address. Therefore, if a number on its own is input at the shell's prompt, *magnacoda* will provide a short explanation.

If an address redirects to another site (example.com to example.org) and you're at the terminal, *magnacoda* asks whether to scan the other site (the site *forwarded to*) instead. When *magnacoda* is running as part of CI or scripts where there is no opportunity to prompt the user, it scans the page that was *reached*, and mentions the page it was redirected from.

## usage

*magnacoda* can be used from the command line or from within its shell.

To learn how to open a terminal on your computer, type `docs starting`.

### Usage (outside the shell):

- `magnacoda [OPTIONS]`
  Start the interactive shell.
- `magnacoda scan URL [OPTIONS]`
  Scan a page.
- `magnacoda COMMAND [ARGS]`
  Run one command: scan, wizard, setup, shortcut, screenreader, errors, review, recheck, login, logout, shell, news, update, uninstall, about, help, readme, docs, search or view.

The commands and options sections list what's available.

### Usage (inside the shell):

The shell is *magnacoda*'s REPL (read-eval-print loop). To start it, type `magnacoda` on its own; then you type commands without `magnacoda` in front, as often as you like.

When the shell starts, it says which version you have, and any news or updates. If Chromium isn't installed yet, it asks whether to set it up now. Type `menu` for the list of commands. The first time in a session, a short tip appears below the commands, a different tip each session. You can turn tips off with `tips = off` under `[display]` in preferences.ini.

- `wizard`, `scan`, `help`
  Commands are single words, and capitalization doesn't matter, so `help` and `Help` both work.
- `--screen mobile`
  Options start with dashes and fine-tune a command, mostly scan, as in `scan example.com --screen mobile`. The scan section lists all of the options.
- `?`
  At any question, gives hints for it, then asks again. At the *magnacoda* prompt, it (playfully) offers a way forward.
- `q`, `Ctrl+C`, `clear`
  Cancel any question.
- `Enter`
  Takes what the brackets show: a default, or the capital letter in `[Y/n]` or `[y/N]`.
- `Ctrl+Shift++`, `Ctrl+-`
  Your terminal's zoom makes the text bigger or smaller (in Windows Terminal, `Ctrl++`; on macOS, `Cmd++`). To start bigger every time, choose a larger font in your terminal's settings.

Like an old terminal printer, the shell never erases anything. Each command's output prints below the last, and older text scrolls up into your terminal's *scrollback*, so you can always bring it back into view with a spin of the mouse wheel or a swipe of the touchpad.

## commands

### Commands (inside the shell, or after entering the shell with `magnacoda`):

- `scan URL [OPTIONS]`
  Scan a page for WCAG accessibility issues. Every scan flag is listed in the scan section of `help`.
- `wizard`
  Answer a few questions, see the equivalent command, then run the scan. The wizard section tells you more.
- `setup`
  Install the Playwright Chromium browser and choose how the AI tiers run: with your Claude plan through Claude Code, or with an Anthropic API key, which it can save for you. To delete a saved key later, type `setup --forget-key`.
- `shortcut`, `shortcut remove`
  Add a shortcut to your app menu (on Windows, the Start menu, where `Ctrl+Alt+M` opens it too; on macOS, Applications), your desktop, or both. `uninstall` removes the shortcuts, too.
- `screenreader on`, `screenreader off`
  With a screen reader, `on` turns off what reads poorly with a screen reader: text typed out a little at a time, the spinner and paging. `off` turns those back on, and `screenreader` alone says which are on.
- `errors`, `errors on`, `errors off`
  When something goes wrong that *magnacoda* didn't expect, you see one short message and the details are saved. `errors` shows them. To report a problem, go to magnacoda.dev/contact (in the shell, `details` does the same as `errors`). Cookie and header values are left out. `errors on` shows the details as it happens too, and `errors off` goes back to the short message. It sets `show_errors` under `[display]` in `preferences.ini`, and `MAGNACODA_DEBUG` set in your shell does the same for one run.
- `review [FOLDER] [--no-browser]`
  List your saved scans, newest first, so you can pick a scan by number and review it in your browser. To look in another folder, add the folder's name; to read the checklist in the help viewer instead of your browser, add `--no-browser` (the checklist also opens there when there's no browser). The help viewer only shows the checklist; to tick items, use your browser or a Markdown editor. For more, type `docs reviewing`.
- `recheck [FOLDER]`
  Once you've fixed some problems, pick the scan, as with review, and *magnacoda* tests just those problems again, in a few seconds. Each fix it confirms is ticked in the checklist. To recheck one scan without choosing, give its folder. For more, type `docs reviewing`.
- `login URL`
  Open a browser window at a page that needs a login. Log in and close the window, and your login is saved for `scan URL --login`. For more, type `docs scan`.
- `logout`, `logout SITE`, `logout all`
  Delete a saved login. It can first open the site so you can sign out there, too.
- `news`, `news 2`
  Show available updates and the news about *magnacoda*, numbered, starting with what's new in a newer version or in this one, then earlier versions and the news by date. To read an item, type its number and press Enter, or add the number to the command. When there's something new, your first shell of the day mentions it: a newer version every day until you install it, news on up to three days.
- `update`
  Update *magnacoda*, and any add-ons published on PyPI, to the latest version. It shows you what's new and what it will run, and asks first (`update --yes` doesn't ask). When an update is waiting, leaving the shell offers it, once a day. For more, type `docs updates`.
- `uninstall`
  Remove *magnacoda* and its shortcuts. It asks first, and asks whether to delete your settings, Chromium and saved scans, too. The uninstall section tells you more.
- `about`
  Show the author, copyright, website, repository, version and license, and where to report problems.
- `help`, `help NAME`
  Browse all of the help, one screen at a time. You can type `help scan`, and it opens at the scan section; `help login` opens at that command. The keys are shown at the bottom of the screen; for more, type `readme help`.
- `readme`, `readme NAME`
  Read the README, which gets you started, in this same viewer. You can type `readme quick start`, and it opens at that section.
- `docs`, `docs NAME`
  Read the manual in this same viewer. It has the details: every scan option, what the results show, settings, CI and AI. You can type `docs scan`, and it opens at the scan options; `manual` works, too. The manual and README match your version of *magnacoda*. The copies on magnacoda.dev describe the latest release.
- `view FILE`, `view FILE NAME`
  Read any Markdown or text file in the help viewer, such as a scan's `checklist.md`. Add a section's name to open it there. The documents that come with *magnacoda*, such as `CONTRIBUTING.md`, open from any folder.
- `search DOC WORDS`, `search WORDS`
  Open a document at the first place that has the words, such as `search manual playwright`; `n` and `p` go through the rest. Without a document's name, it lists the documents to choose from.

### Only inside the shell:

- `menu`
  Show the commands, below whatever is on screen.
- `clear`, `cls`
  Start a fresh page, the way a printer does. What was on screen scrolls up into the scrollback, where nothing is erased.
- `exit / quit / q`
  Leave the shell (`Ctrl+D` also works). `q` and `Ctrl+C` ask first, since they're easy to press once too often.

## options

### Options (when launching):

- `--help`
  Show the help, the same as the `help` command.
- `--version`
  Show the version number.

## scan

### Options for scan

When launching:

- `magnacoda scan URL [OPTIONS]`

From inside the shell:

- `scan URL [OPTIONS]`

### With only an address, or none

- `scan`
  Asks for the address.
- `scan example.com`
  Shows the defaults and asks for options, which add up over several answers. Type one or more options, or `defaults`. `Enter` cancels. Scanned it before? Type `recent` or `fav` for its saved scans.
- `?`
  At the address, shows URL examples. Once the address is given, lists the most used options (the scan hints section).
- `q`, `clear`
  Cancels any question. Same as `Ctrl+C`.

The address can be short; the url-rules section explains how.

### What to check

- `--level [A|AA|AAA]`
  Conformance level. Default: AA.
- `--wcag-version [2.0|2.1|2.2]`
  WCAG version. Default: 2.2.
- `--screen [desktop|mobile|both]`
  A desktop screen, a phone, or both in one scan. Default: desktop.
- `--quick`, `--thorough`
  Leave out, or run, the slowest tests (10 to 60 seconds a scan). Default: thorough.
- `--menus [NUMBER|all|none]`
  How many buttons and links that might open a menu or dialog to click. `none` skips them, as after editing only content. Default: 15.

### AI reasoning (needs your own Anthropic API key, or Claude Code logged in to your Claude subscription)

- `--ai [off|explain|semantic]`
  How much AI to use. `off`: none. `explain`: the AI explains the 10 most important problems and how to fix them. `semantic`: the same, and the AI also reads the page's alt text, headings and link text to judge whether they make sense, which rule checks can't. Default: off.
- `-y, --yes`
  Accept the AI data-sharing question in advance (for scripts).

### Output and CI

- `--show-findings`
  Also show the full findings here.
- `-o, --output PATH`
  Also write the results as JSON to this file; `-o -` prints the JSON instead.
- `--fail-on [none|minor|moderate|serious|critical]`
  Exit with code 1 at or above this severity. Default: serious.
- `-v, --verbose`
  More detail; repeat for more.

### Pages behind a login

- `--login`
  Scan as your saved login for that site (made with `login`).
- `--storage-state PATH`
  Start from a login file of your own (`login -o FILE` makes a login file).
- `--cookie NAME=VALUE`
  Set a cookie before loading the page. Repeat for several.
- `--extra-http-header KEY=VALUE`
  Send an extra HTTP header. Repeat for several.

### Pages that need help to load

- `--wait-for-selector TEXT`
  Wait until this CSS selector appears.
- `--ignore-https-errors`
  Continue past invalid or self-signed certificates.

The advanced section has the rarely needed options. For more about each option, type `docs scan`.

## scan hints

### Scan hints

Type any of these on one line, as in --level AAA --screen both.
### What to check

- `--level [A|AA|AAA]` Conformance level. Default: AA.
- `--wcag-version [2.0|2.1|2.2]` WCAG version. Default: 2.2.
- `--screen [desktop|mobile|both]` Screen size. Default: desktop.
- `--color-scheme [light|dark|both]` Theme to scan. Default: both.
- `--quick`, `--thorough` Leave out, or run, the slowest tests.
- `--menus [NUMBER|all|none]` Menus and dialogs to open. Default: 15.
### AI reasoning

- `--ai [off|explain|semantic]` How much AI to use. Default: off.
### Output

- `--show-findings` Show the full findings here, too.
- `-o, --output PATH` Also save the results as JSON.
- `--fail-on [none|minor|moderate|serious|critical]`
  Exit with code 1 at or above this. Default: serious.
### Pages behind a login

- `--login` Scan as your saved login (see login).
- `--storage-state PATH` Use a login file of your own.
- `--cookie NAME=VALUE` Set a cookie first. Repeat for more.
- `--extra-http-header KEY=VALUE` Send a header. Repeat for more.
### Pages that need help to load

- `--wait SECONDS` Give a slow page longer to load.
- `--wait-for-selector TEXT` Wait until this CSS selector appears.
- `--ignore-https-errors` Accept an invalid certificate.

Type help for more.

## advanced

### Advanced scan options

- `--wait SECONDS`
  Give a slow page this much longer to load and settle.
- `--color-scheme [light|dark|both]`
  Scan one theme only, fully. Default: both.
- `--device TEXT`
  Emulate one Playwright device, such as `iPhone 13`.
- `--viewport WIDTHxHEIGHT`
  Exact window size. Desktop is 1280x720.
- `--user-agent TEXT`
  Send this User-Agent string.
- `--browser [chromium|firefox|webkit]`
  Browser engine. Default: chromium.
- `--headful`
  Show the browser window.
- `--include-best-practice`
  Also check axe-core's best-practice rules.
- `--ai-model TEXT`
  Claude model for the AI tiers. Default: claude-sonnet-5.
- `--ai-engine [auto|api|claude-code]`
  API key, Claude subscription, or your choice in setup. Default: auto.
- `--scans-dir PATH`
  Save this scan here instead of your scans folder (`magnacoda-scans` in Documents, unless preferences.ini says otherwise).

For more about each option, type `docs advanced`.

## examples

### Example options (when launching):

- `magnacoda --help`
  Show the help without starting the shell.

### Example commands (in the shell):

- `scan https://example.com`
  Scan a page (from outside the shell, start with `magnacoda`).
- `help`
  Browse all of the help, one screen at a time. You can type `help scan`, and it opens at the scan section.
- `setup`
  Install Chromium and save your Anthropic API key (one-time).
- `setup --forget-key`
  Delete the saved Anthropic API key.

### Example scans

Below are example scans initiated from outside the *magnacoda* shell, from your terminal's prompt. For most people learning to use *magnacoda* it's easier to run scans from inside the shell. These examples still apply; simply omit `magnacoda` from the start of the scan. 

- `magnacoda scan https://example.com --screen both`
  Test the page on a desktop screen and a phone.
- `magnacoda scan https://example.com -o results.json --fail-on serious`
  Machine-readable output for CI; fails the build on serious+ issues.
- `magnacoda scan https://example.com --ai explain`
  Plain-language explanations for the top 10 findings (needs your own Anthropic API key, or Claude Code).
- `magnacoda scan https://example.com --storage-state login.json`
  Scan a page behind a login, from a saved Playwright login session.

## add-ons

### Add-ons

An add-on is a separate Python package that adds to *magnacoda*: new commands, help sections, settings, or a choice at the start of the wizard. *magnacoda* comes with one add-on, favorites, which saves the scans you run often. Others can be installed alongside it.

Anyone can write an add-on, so they vary in quality and in how they're written. *magnacoda* makes it clear when content comes from an add-on:

- The shell's banner lists their commands on a line of their own, "Add-on commands."
- In the help, their sections come after *magnacoda*'s own. Each is marked "(add-on)" in the section list<!-- cli --> (press `g`)<!-- /cli -->, with a line under its title naming the add-on, its version and its author.
- The about screen (`about`) lists every add-on in use, with its version and its commands.
- When you update *magnacoda* (`update`), add-ons published on PyPI are updated with it. Chromium is downloaded again too, if it was installed, so the next scan finds its browser.

To install an add-on, add it to the same install as *magnacoda*: with uv, `uv tool install magnacoda --with NAME`, or with pipx, `pipx inject magnacoda NAME`.

### Make it do more: write an add-on

If you'd like *magnacoda* to do something it doesn't yet, write an add-on. Changes to *magnacoda*'s own code would have to be re-applied for every new version of *magnacoda*, but not so with an add-on, since it is a package of its own. It stays installed when you update *magnacoda*, and you can share the add-on with others or publish it on PyPI.

Anyone can build an add-on, which is just a small Python package with a file of "hooks." A simple example rings the terminal bell when a scan finishes. For that example and instructions on how to create your own add-ons, see "Writing an add-on" in the contributing guide, at https://magnacoda.dev/add-ons

## uninstall

### Uninstalling

Type `uninstall`. Nothing changes until you've answered its questions:

- Uninstall *magnacoda*? Answer `y` to go on.
- Also delete your settings, history and saved logins? These are your preferences, scan history, favorites, saved logins and any saved API key.
- Delete Chromium? Other programs that use Playwright may also use it.
- Delete your saved scans? Once deleted, they're gone.

Each question is only asked when there's something to delete, and Enter answers no, so you keep your files unless you say otherwise. Then it lists what it will do and asks once more. It removes the shortcuts and what you chose, then *magnacoda* itself, and closes. On Windows, *magnacoda* itself is removed in a new window once it has stopped.

In a script, `uninstall --yes` removes *magnacoda* and its shortcuts without asking. To delete the rest too, add `--settings`, `--chromium` or `--scans`.

If *magnacoda* won't start, you can uninstall it by hand. The steps are at https://magnacoda.dev/uninstall

## more info

### Where to find more

- `readme`, `readme NAME`
  The README: installing, the wizard, the shell and the help viewer.
- `docs`, `docs NAME`
  The manual<!-- cli -->, in this same viewer<!-- /cli -->: every option and feature, settings, CI setup, and how *magnacoda* compares with other tools. Start at a section by naming it (docs ci)<!-- cli -->, or press `g` for its contents<!-- /cli -->.
- `news`
  Updates, what's new in each, and news about *magnacoda*.
- `about`
  The website and repository addresses, the author, the license and your add-ons.

The website is magnacoda.dev.

## about the name

### About the name

*magna* is Latin for "great," and a *coda* is the passage that brings a piece of music to its close. The name began with the Magna Carta, the charter of 1215 remembered as a first step toward rights that belong to everyone. Access to the web is one of those rights today. Accessibility is part of what makes code finished, and great: *magnacoda*.
