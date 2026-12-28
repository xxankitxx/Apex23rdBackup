# The mender of the card (25 Dec 2026, from 20:30)

My files: apex/static/live-card.js, live-card.css, score-trail.js, score-trail.css, tests/live_card_25dec.cjs, tests/mend_25dec.cjs.
Work folder: `research/ui30/break/mend_card/`. Test server 8871, Chrome 9871 (both mine, stopped at the end).
- `copy/`: the page and its tests, where every change was tried first. `runtests.sh [ROOT]`: the eight node tests that read the card's files.
- `edit_copy.py ROOT`: every change to live-card.js as an exact replacement. `new_cases.js` + `put_cases.py`: the six new cases in tests/mend_25dec.cjs.
- `install.py`: puts a tried file in place in one go, only if the real file is still the one I copied. `before/`: the files as they were.
- `for_score.py ROOT`: exact replacements for insights.js (not my file), tried on my copy only.
- Pictures: `pics/`. Tests after the install: `run/real_tests_2156.txt`.

## Installed 21:56 (live-card.js, tests/mend_25dec.cjs; each new case failed before its mend)
| fault | cause | what the owner sees now |
|---|---|---|
| K2-1 A, card half; K6-10 B | a trade view that has not had its first publication was read as "flat, live" | page opened while the engine is away, or before it has spoken: "Waiting for data · NOT KNOWN YET · WAITING", dashes, no "No trade open · NOT BOUGHT · Live · None yet today · No money in a trade" (`pics/k21_new.png`, `pics/noengine_new.png`) |
| K2-8 B | the small card MARKET never said an age | data pause: "MARKET · 14 s old" from 10 s on (`pics/gap20_new_31s.png`); the age is the score's until insights.js gives the line's own |
| K2-9 C, EXTRA "three ages" | the money box printed the price's age and the bids' age | pause: one age in the box, beside PROFIT NOW. "If sold now" says its own age only beside a fresh price or when 10 s older than the price |
| row 151 | no word on how PAID was found | pointer on PAID: "PAID is an estimate: not the order book's prices for the whole quantity." or "PAID: the order book's prices for the whole quantity." |
| K5-8 B | after the close the last trade stood big, the day small | after the close: "TODAY AFTER CHARGES +₹18,631 · 2 won · 2 lost · Last trade −₹2,054" (`pics/closed_new.png`) |
| row 137, card half | the card had nowhere to take the figure from | nothing yet. With `for_score.py` in insights.js: "Buying and selling now costs about ₹648" in the place of "No money in a trade" (`pics/flat_new_1366.png`, my copy) |

## Not mine, with the exact place
- K2-1 page half: app.js 205 refuses a first publication older than 4.5 s, so the held trade stays away until the engine writes again (K2's replacement in K2.md).
- K2-9 as K2 wrote it at 21:36 (B): the profit's age is 3 s too young in a gap, and "OLD" without a time after F5 in a pause: app.js 2701, K2's replacement in K2.md.
- Row 137 value, the stocks line's own age (K2-8): insights.js, `for_score.py` (11 node tests of insights.js pass on my copy with it).
- Row 97 (room to the next level in rupees): the card has no delta and no option price at a level; the figure must come in view().levels from insights.js.
- Row 151, top quote or rule price: view().cost carries only `est`; insights.js 282 would have to pass `r.fillIn`.

## Left, and why
- K5-1 (TAKE / HOLD read as orders): the score's words, insight-model.js, pinned by nine test files.
- K5-18 ("best candidate", "NEXT CANDIDATE, NOT BOUGHT" -> "best score now"): pinned in live_card_25dec.cjs; I may change an expectation only where the owner called the old words wrong. Two word changes, live-card.js 79 and 183.
- K5-2 (totals before 09:15 and in the first minutes): the score's view carries a total from one answer; K5's trial hard-codes "09:15" and "Buys from 09:25" in the card and hides totals under three answers (a limit of the score).
- K5-3 ("NEAR STOP · SELLS AT 138.65"), K5-5 (two sentences in the foot): add words to the first screen. K5's replacements stand in K5/try_fix.py 2 and 6.
- K5-6 (pale tile for 1 to 3 points): a new limit at 3 that the tile would cross back and forth; K5's CSS uses opacity, which tests/test_live_card_25dec.py forbids.
- K5-9 (one name for a book): the short names in the two rows are pinned in live_card_25dec.cjs; the full names are longer.
- K5-10 ("LOSS NOW"): the label would flip at every crossing of zero; app.js says PROFIT NOW too.
- K5-12 (two arrows): which arrow leads is the owner's choice; the first text was re-worded this evening (K1, K3 mends).
- K5-13 (window under 1100 px): not done, outside 1280 to 2560.
- faults_all.json, group card: all 14 stand in MENDED.md already.

## State at 22:11
Tests on the real tree after the install: live_card_25dec 50, mend_25dec 29, mend_page_25dec 10, even_price_195 11, giveback_195 14, health_card_25dec 14, dashboard_169 16,
doc194_missing_cases_25dec 10, pytest tests/test_live_card_25dec.py 2 passed. The installed page looked at: flat, after the close, held (no console error).
My server and my Chrome are stopped, ports 8871 and 9871 free. `copy/` holds insights.js WITH `for_score.py` applied (the proof of row 137); the real insights.js is untouched.
