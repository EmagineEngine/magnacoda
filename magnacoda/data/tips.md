# *magnacoda* tips

<!--
The tips shown under the list of commands, the first time `menu` shows it in a session: one per session, in the order below, then from the top again. Edit freely; no code changes are needed.

HOW IT IS READ
  * Anything inside an HTML comment, like this one, is a note to editors. It is never shown.
  * Each tip is one list item starting with `- `, written as ONE long line; it is wrapped to the terminal width when shown, indented under its "Tip:" label.
  * `code` is shown in bold, without its backticks; **bold** and *italic* markers are dropped.
  * Write for people using *magnacoda*: short, plain words, one idea per tip. Keep the menu tip first and the wizard second: they are the first tips a new user sees.
-->

- Type `menu` any time to see the commands, or `clear` for a fresh page.
- Not sure which options you need? Type `wizard`: it asks a few plain questions and builds the scan for you.
- Using a screen reader? Type `screenreader on`, so text arrives all at once and help prints instead of paging.
- Type `help`, then press g and type a section's number or name to go straight to it.
- In the help viewer, `/` searches all of it, not just the section showing.
- Not sure what a question wants? Type ? and press Enter for hints, or type help. At the scan's options question, ? lists the most used options.
- You can type just example.com or localhost:3000 as the page to scan: *magnacoda* fills in https:// or http:// (see the url-rules section of help).
- `docs` shows the whole manual, one section at a time; `docs scan` opens it at the scan options.
- `review` lists the scans you saved in this folder; pick a scan by number to review it in your browser, with its pictures and boxes to tick.
- `view FILE` shows any Markdown or text file, such as a scan's checklist.md, in the help viewer.
- Every scan checks dark mode too, in a few seconds, and the summary says which problems show up in only one of the two modes.
- Check the mobile layout too: add `--screen both` to scan a page at desktop and mobile sizes.
- Every scan is kept in `magnacoda-scans` in your Documents folder; `review` lists the saved scans.
- At the start of the wizard, type `recent` to pick one of your recent scans and change just the URL.
- At the end of the wizard you can save a scan as a favorite; `fav` lists your favorites.
- `news` shows updates, what's new in each, and news about *magnacoda*. Your first shell of the day also tells you when there's something new.
- `help` has an advanced section, with options for unusual pages: waiting longer, one theme only, an exact screen size.
- Don't want to be asked for options when you scan with only an address? Set `confirm = off` under [scan] in preferences.ini.
- In help, press c to read it in other colors, like an old monitor's, or dark on light like print.
- In help, the README or the manual, press w to read the section you're on on the magnacoda website.
- Don't want these tips? Set `tips = off` under [display] in preferences.ini.
