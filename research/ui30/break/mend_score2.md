# Second mender of the group "score" (25 Dec 2026 22:50 to 26 Dec 00:35)

Work folder `research/ui30/break/mend_score2/`. `m1_words.py` .. `m6_css.py` are the exact replacements (argument: the root of a
tree; each writes its file in one go with apex.fsutil.replace and was tried first on a copy). `before/` holds my files as they
stood at 22:53. `look.mjs` with `p*.mjs` is what the browser was asked (test server 8872, own Chrome folder, both stopped and
removed). `pics/` the pictures, `logs/` every test run. New checks: `tests/mend_score2_25dec.cjs`, 16 cases.
To take one mend back: put the old text of its `m*.py` in the place of the new one. Nothing is committed.
## Installed, in the order given (each has its line in MENDED.md)
| time | item | file | how it was shown |
|---|---|---|---|
| 23:20 | K4-5 B | insights.js, session-panel.js, dashboard-health.js | page before `pics/b1_*`, after `pics/a1_*` (held, flat; 1366, 1280); 7 cases |
| 00:29 | K4-5, badge | insights.js | "31 more points needed for a score"; one line added to a K4-5 case |
| 23:33 | K4-3 B | insights.js | all 55 entries walked on the page, each reaches its panel; header at 1366, 1280, 1920; 3 cases |
| 23:38 | K4-6 C | dashboard-health.js | button seen and clicked on the page at three sizes (`pics/a3_*`); 1 case |
| 23:58 | K4-8 C | insights.js | harness: the tables went (372 to 0 characters); page: AVWAP row keeps 2,695 of 3,154 px (`pics/a4_*`); 3 cases |
| 00:06 | row 151, half 2 | insights.js | view().cost.basis; 1 case; the tooltip itself is `for_card.py` |
| 00:17 | css | insights.css | three rules out; in the browser at seven widths nothing computes or stands differently; 1 case |

## What each one is
- K4-5. The title line of the six rows, the head of the Details box, the six small cards, the first badge under them and the
  status line under System and events say their facts in plain words (see MENDED.md for the words). `esc` of insights.js and of
  session-panel.js writes CALL and PUT for the exchange's CE and PE, in one place, where the text is printed: the model's
  sentences, keys and records are untouched. After it no CE or PE stood in any box of mine, held and flat, every fold open.
- K4-3. The fixed names in `links` are the page's headings; a section takes its own h2, and only one without a heading its
  aria-label; a label that app.js writes later ("Trigger" became "What the two live books wait for") is taken when the list opens.
- K4-6. Cause: with the live card in the page `original` and `collapsed` are false by design, and the button's rule was built
  from them. The button now also comes while the six rows are put away (`c.original`).
- K4-8. Cause: `explain()` builds an opened row anew; a missing reading brings none or fewer tables. The tables the last reading
  had and this one lacks stay at the end of the row under "Snapshot of 10:13:56 IST · no usable reading since", for the same
  option and trade only (`paintedFor.key`). A guard case proves that another trade's tables never stay (it fails when the
  condition is taken out). The sentences and badges of the reading do not stay, so a row still loses a few hundred pixels.
- Row 151. `cost.basis` is 'sweep', 'touch', 'ltp' or null; `est` is unchanged.
- css. Line 10 loses to style.css 2419; lines 196-197 (216-217 before the first cut) are word for word style.css 2418 and 2425.

## Expectations that followed the decision (m1_tests.py), and nothing else was weakened
- tests/dashboard_169.cjs: `/Peers complete/` four times. Two now ask for `/other books compared/`; the two that said "not
  there" now also ask for `/other books not compared/`.
- tests/acceptance171.cjs line 114: `/stale mark/i` is `/six rows: no score, the held price is old/`.

## For the others (not installed by me)
- `for_page.py` (app.js, index.html): the strip of the books says PUT / CALL; thirteen aria-labels say what the page says.
  Tried on a copy; the nine test files of the strip and the list pass with it. It also names what waits for the coordinator:
  the words "Conductor books · 1/1 verified" (three tests pin them, and my list names the strip by them).
- `for_card.py` (live-card.js, tests/mend_25dec.cjs): the pointer on PAID says which price it is. Tried on a copy; its tests pass.

## Left as it is, and why
- In Details: the three badges ("Leaning for · +14 on 44 covered · ungraded", "44 of 100 covered"), the paragraph ("The
  readings cover ...", "The observed balance ...") and "Conflict 0%". They are the model's own sentences (insight-model.js
  `dials`, `describe`), pinned by tests/ideas182_model.cjs and read by the observer too. Entry review ("pts on 56 covered",
  "Session observer", "Tab") and the caption of "Where the points came from" likewise. Not named in the item.
- "Observer timeout / waiting / stale" on the status line; "45/50 fresh" on the Nifty 50 card; view_example.json (not mine) lacks `cost.basis`.

## Not checked
- The six-row score present ("Well supported") was seen only in the made-up cases, not on the page: the test day gave no score.
- The list itself opened by hand: a headless browser does not draw the list of a select; its names were read from the page.
- K4-8 on the page: the AVWAP reading was taken away for some seconds, not by a busy laptop. Header link hovered and current: not looked at.
- No pytest file was run (tests/test_page_scripts.py starts every .cjs, so the new file is picked up there). No graphify update.
