# Already mended by the coordinator (read before you mend or report)

> **COORDINATOR, 21:45, for every mender: the words on the total stay as they are.** HOLD / SPLIT / AGAINST (held) and TAKE / NO CLEAR LEAD / STAY AWAY (not held) were asked for by the owner.
> Tester K5's proposal to rename them (K5-1: MOSTLY FOR / SPLIT / MOSTLY AGAINST) goes to the owner's decision list: do NOT make that change. The small changes beside it may be made
> ("best candidate" -> "best score now", "NEXT CANDIDATE, NOT BOUGHT" -> "BEST SCORE NOW, NOT BOUGHT", the foot line that says the total sells nothing).

Whoever mends: do NOT mend these again. Check each on the real page; if one is still wrong, say so with a picture.
Whoever tests: a fault of this list seen BEFORE the time given may be gone now. Look again before reporting it.

## Installed 25 Dec 19:43 (files: apex/static/live-card.js, score-trail.js, insights.js)
Exact replacements: `research/ui30/break/mend_coord/mend_a.py` (page) and `mend_tests.py` (three older checks that pinned the fault).
New checks: `tests/mend_25dec.cjs`, 23 cases, one per fault, each failed before the mend. State before: `research/ui30/build/before_mend_1945/`.
Picture, signal to purchase: `research/ui30/break/mend_coord/pics/pending_16s.png`.

| fault | what the owner sees now |
|---|---|
| K1-1 | from a signal to its purchase the box of that book says "signal now", the other "waits its turn" |
| K1-2 | from a signal to its purchase the total, the tiles and the other side are those of the option of the signal (was a dash for 0.5 to 12 s) |
| K1-3 | "since bought" only when the first total came within 1.5 s of the purchase; otherwise "since the first full score" or "since the first score" |
| K1-4 | the small text "at the +20 line" is gone (it came and went) |
| K1-5 | while flat the strike shown follows the Nifty to the next one only after 10 s, at once when it is two strikes away |
| K1-6 | a pause says "data check", not the engine's whole sentence |
| K1-8 | the futures levels are kept for every option: no "waiting" after a strike change; their age is said from 10 s on |
| K1-11 | "If sold now" is never above PROFIT NOW less the charge of selling |
| K1-12, K3-2 | after a silence of over 3 s the old total stands with its age until as many answers are back as before, 5 s at most |
| K1-13 | the line of the score counts with the printed total |
| K3-4, 64 | "If sold now" says its age from 3 s on |
| K3-7 | page opened after the sale: "LAST SEEN hh:mm" beside the total when it is more than 10 s older than the sale |
| K3-8 | distance to a level = difference of the two printed prices |
| K3-11 | highest and lowest of the line move with the total |
| K3-14 | "n of 9 answered" stands once |
| K3-15 | a target that is passed says "reached" |
| K3-16 | a stop is taken for a Nifty level only above 5,000 |
| K3-17, panel 46 | a sale waiting for its price: "SELLING, WAITING FOR A PRICE", "BEING SOLD", no order to hold, no "leaves in 0s" |
| K3-18, 24 | "expires TODAY" on the last day |
| K3-19 | "If sold now: not known yet" instead of "only 845 of 845" |
| 152 | under the pointer on the total: what it is, that it buys and sells nothing, and how far the missing answers can still move it |

## Installed 25 Dec 20:16 (files: apex/static/app.js, live-card.js) and 19:58 (apex/engine_main.py, one line of the publication)
Exact replacements: `research/ui30/break/mend_coord/mend_b.py` and `mend_tests_b.py` (two older checks in tests/trade_view_25dec.cjs that pinned the fault).
New checks: `tests/mend_page_25dec.cjs`, 10 cases; `tests/test172_held.py` has the data-pause case. State before: `research/ui30/build/before_mend_2030/` and `before_mend_1945/engine_main.py`.
Pictures: `research/ui30/break/mend_coord/pics/sale.png` (held), `sale_46s.png`, `sale_112s.png` (a minute after the sale).

| fault | what the owner sees now |
|---|---|
| K3-3, K1-9, K3-20 | the per cent stays beside the result after the sale, also a minute later and on a page opened after it |
| K3-9 | per cent = profit over the price paid, the same base while held and after the sale |
| K1-10 | no "best" until the best has paid the charge of buying; in a data pause the best stands still with the price, so nothing is "given back" on a price that did not move |
| K3-5 + K3-6 | a data pause in which the guard lets stops act (exits_ok): the engine publishes the held price and the page shows it as live. PARITY has still to run (engine_main.py) |
| K3-10 | the top line takes the open result from the card: one figure |
| K3-12 | NEAR STOP / NEAR TARGET within 4 % of the entry price (voice.py 572); a stop on the Nifty keeps its quarter of the way |
| K3-13 | a result of a few paise is "₹0" without sign; accounts table no "-₹0" |

## Installed 25 Dec 21:25 by the coordinator (file: run_apex.py, outside every mender's group)
| fault | what the owner sees now |
|---|---|
| K6-9 | The start says "looking through the project's text files for stray credentials, this can take a minute or two ..." and the look itself is many times faster (the pattern is tried only where one of its six words stands; same answers in the same order, texts with the four odd letters go the old way). New checks: `tests/test_scan_speed_25dec.py`, 4 cases (speed and the line failed before). |
| K6-5 | research/ui30/STATE.md, way back: the new files must stay in apex/static (the start's file check asks for them) |

## Not mended yet
See `EXTRA.md` in this folder: everything proven and still open, by group. The coordinator goes on with the rows of the group "page" on a copy
and installs in one go; every install is added above with its time. If a line you want to change is not as you expect, read this file again first.

## Installed by the mender of score
Exact replacements: `research/ui30/break/mend_score/m*.py`. New checks: `tests/mend_score_25dec.cjs`, each failed before its mend. Files as they were: `mend_score/before/`.

| time | fault | what the owner sees now |
|---|---|---|
| 20:50 | K2-4 (insights.js) | a delay that stands at the limit of 5 s (laptop clock about 6 s slow) no longer flips the total and the card between Live and PAUSED: once over the limit the score stays PAUSED until the delay is back within 4.5 s. The limit of 5 s itself is unchanged |
| 21:03 | row 78 (insights.js) | fold Entry review, line "Its own record": after the sums one more part, "losing trades · TAKE 2, average −₹2,201, worst −₹3,401", for each word that has losses and whose counted trades all have their money |
| 21:12 | row 179 (dashboard-health.js) | the status line under the page also compares the heading of the card with the complete name of the book that holds the trade; another name for 1.5 s: "WRONG BOOK NAME ON SCREEN" (nothing new while the name is right) |
| 21:12 | rows 45, 160 (dashboard-health.js) | fold "Dashboard status", line "One call, checked word for word": "word changed n times · shortest 2.5s", for each trade (looked at about once a second) |
| 21:12 | row 16 (dashboard-health.js) | the counts of what was in view are also kept in the browser by day; the next day the fold "Dashboard status" ends with "The day before · date" and that day's lines. Counted from the first session with this file on |
| 21:24 | row 62, first half (insight-model.js) | nothing yet on the page: the comparison of books now carries its reason (`peerView(s).why`: no list sent, list old, list for another trade, trade cannot be checked, book list does not match). app.js 2427/2455 has to print it in the place of "Current positions unavailable" |
| 21:37 | K2-7 (insights.js) | a kept picture of the score that lacks its small lines (an older page wrote it, or the store is damaged) is no longer taken back after F5: the total comes within the first publications, as on a fresh page. Before: no total for this trade until it ended, a warning with every publication |
| 21:54 | dead style rules (insights.css 137-182) | nothing changes on the page: twelve rules that squeezed the jump list of the old header are gone (20 lines). style.css 2402, 2408, 2409 set the same properties on the same elements with more weight; in the browser at ten widths from 1536 to 360 the header was the same with and without them |
| 22:13 | K2-8, score half (insights.js) | small card MARKET: words about the stocks that are no longer renewed carry their own age ("MARKET · 21 s old") while the total beside them is fresh. Before, they stood up to a minute as if new |
| 22:13 | row 137, score half (insights.js) | no trade open, score live: the card says "Buying and selling now costs about ₹648" in the place of "No money in a trade" (the observer's walk through offers and bids for the whole quantity, charges both ways). Only from an observer packet at most 4.5 s old; without one the old words stand. After `mend_card/for_score.py`, with that limit added |
| 22:18 | K6-13 (session_evidence.cjs) | nothing on the page: the recorder's day file no longer names the Lab as late while its copy on disk is within the 22 s up to which the recorder itself takes it (renewed every 15 s, read every 5 s). Older than that it is missing, and said so, as before |
| 22:21 | K2-12 (insights.js) | new tab without a trade: "+100 TOO FEW ANSWERS" no longer flashes for a moment. After a start or a pause each option waits for its own three answers (at most 5 s); before, the first option that had them ended the wait for both |

## Installed by the mender of python
Exact replacements: `research/ui30/break/mend_python/mend_py.py`. New checks: `tests/test_mend_python_25dec.py`, 22 cases: the 17 that show a fault failed before its mend, 5 guard what stays. Files as they were: `mend_python/before/`. Notes: `mend_python.md`.
Python only: a gateway or an engine takes these at its next start. Parity: see the last row.

| time | fault | what the owner sees now |
|---|---|---|
| 21:57 | K6-3 (decision_commentary.py) | from 28 Dec, trade held and Nifty's price over 10 s old: Opening range says "Nifty's price is old. The option's own stop still sells this trade." and "… only a sale at a Nifty level has to wait."; Pullback says nothing about Nifty (it sells on the option's price alone). Before 28 Dec, and when the option's own price is old too, the old words stand ("Only the clock can sell this trade …"): there they are true |
| 21:57 | P-1, found while mending K6-3 (same lines) | an index price the engine does not trust was "The last Nifty price is 9000000000 seconds old". Now: "Nifty's price is not trusted. …" and "Until a trusted Nifty price comes, …" |
| 21:57 | K6-1 (evidence_recorder.py) | one late answer of Node at the start no longer costs the day its observer: Node gets 15 s (was 3), and a check that failed is asked again every 30 s (gateway log: "Node.js runtime check failed. Trying again"). A Node that is missing or too old is still said once and not asked again |
| 21:57 | K6-2 (evidence_recorder.py) | beside heavy jobs the observer is no longer started and stopped again and again: the first write waits up to 45 s for Node to start, every later write keeps its 8 s. Two older checks (tests/test171_ipc.py, tests/test_ops169.py) pinned 8 s for a worker that had taken nothing yet: one line each, they now set "has taken one" |
| 21:57 | K1-7 (conductor.py) | list of signals not taken: a signal the account took and then gave up has its line now, with a plain reason ("no new price came in time", "the engine was too slow to buy in time", "market data was interrupted", "the kill switch was on", "the money was not enough for one lot"). Before it left the screen without a line. The account's log keeps the book's own words; no rule, fill or order is touched |
| 21:57 | K6-4 (tests/test_faults_25dec.py) | nothing on the page: the check that the live fixes wait for the owner's date runs again (it stopped on an import) |
| 22:04 | parity (research/summit16dec/parity.py, started 21:59) | nothing on the page: it printed "conductor_summit: MATCH", "conductor_alpha: MATCH", "ALL MATCH 153 s", on engine_main.py of 19:57 (the coordinator's line for K3-5), conductor.py of 21:57 (K1-7), voice.py and summit_odds.py as they stand |

## Installed by the mender of card
Exact replacements: `research/ui30/break/mend_card/edit_copy.py`. New checks: six cases in `tests/mend_25dec.cjs`, each failed before its mend. Files as they were: `mend_card/before/`. Notes: `mend_card.md`.

| time | fault | what the owner sees now |
|---|---|---|
| 21:56 | K2-1 (card half, live-card.js) | page opened or reloaded while the engine is away: the card says "Waiting for data · NOT KNOWN YET · WAITING" with dashes, no longer "No trade open · NOT BOUGHT · Live · None yet today · No money in a trade". The held trade itself still comes back only with the engine: app.js 205 (group page) refuses the old publication |
| 21:56 | K2-8 (live-card.js) | in a data pause the small card says "MARKET · 14 s old" from 10 s on, like the levels beside it. It is the age of the score; the line's own age needs insights.js (`mend_card/for_score.py`) |
| 21:56 | K2-9, "three ages" (live-card.js) | in a data pause the money box has one age, beside PROFIT NOW. "If sold now" says its own age only beside a fresh price, or when it is 10 s older than the price. That the profit's age is 3 s too young is app.js 2701 (group page), not mended |
| 21:56 | row 151 (live-card.js) | under the pointer on PAID: "PAID is an estimate: not the order book's prices for the whole quantity." or "PAID: the order book's prices for the whole quantity." |
| 21:56 | K5-8 (live-card.js) | after the close the big figure is the day: "TODAY AFTER CHARGES +₹18,631 · 2 won · 2 lost", under it "Last trade −₹2,054". Before, the last trade stood big and the day small |
| 21:56 | row 137 (card half only) | NOTHING NEW ON THE SCREEN YET. The card prints "Buying and selling now costs about ₹648" in the place of "No money in a trade" as soon as the score's view carries the figure: two replacements in insights.js, `mend_card/for_score.py` (tried on a copy, picture `mend_card/pics/flat_new_1366.png`) |
| 21:56 | K6-10 (live-card.js, the same mend as K2-1) | before the engine has spoken the card's light says WAITING and the card "Waiting for data · NOT KNOWN YET", no green "Live" beside the red ENGINE STALE line |

## Installed by the mender of page
Exact replacements: `research/ui30/break/mend_page/m1.py` (app.js), `m1_tests.py` (tests that pinned the old behaviour). New checks: `tests/mend_page2_25dec.cjs` (21 cases, each failed on the page of 20:15). Files as they were: `mend_page/before/`.

| time | fault | what the owner sees now |
|---|---|---|
| 22:17 | rows 35, 105, 177 (app.js) | fold Market evidence: the strip "Conductor books" no longer empties and vanishes after a sale, in a pause or while flat. It keeps its place and says one line: "Conductor books · no trade on", or "not compared now" while a held trade cannot be compared |
| 22:17 | row 62, second half (app.js) | the same strip says why a comparison is missing: "Conductor books · unavailable: the list is for another trade" (or: no list of books sent, the list of books is old, the book list does not match) |
| 22:17 | panels 10, 246 (app.js) | a stopped recorder, frozen quotes or the slow feed mode turn the header light red and stand in red in the place of "Live" ("Recorder stopped", "Frozen quotes", "Feed slow mode"), after standing 5 s; the whole line is the tooltip. Drops and packet errors, which never go back, stay in the fold |
| 22:17 | K6-11 (app.js) | the header light is red, not green, beside "No new data" and the red line |
| 22:17 | K2-2 (app.js) | LAPTOP CLOCK IS SLOW comes below -1 s and goes only above -0.5 s: it no longer blinks when the clock stands at the limit (270 changes in 22 minutes on 24 Dec, now 1) |
| 22:17 | K2-3 (app.js) | when the score is paused for the delay the strip says so: "LAPTOP CLOCK IS SLOW, THE SCORE IS PAUSED" (clock over 5 s slow) or "SCORE PAUSED: prices look 5 s late or more ..." (with the score's own limits, 5 s and 4.5 s) |
| 22:17 | K2-5 (app.js) | in a data gap the header word stays "No new data"; it no longer flips to "Live · paused" twice a second |
| 22:17 | K6-12 (app.js) | before 09:15 the header says "Live" in white; the red "Live · paused" that came and went all morning is gone |
| 22:17 | K2-10 (app.js) | after the close the header says "Session over", not "Live" beside "closed" |
| 22:17 | row 40 (app.js) | fold Forecast: the forecaster's own HOLD, WATCH, PROTECT GAINS, UNDER PRESSURE and WAIT are no longer printed, large or small. Its label, confidence and reason stay; the small row shows the first part of the reason ("In profit by 11.2"). A lean (CALLS FAVOURED ...) stays |
| 22:17 | rows 60/96 (app.js) | Today's paper trades: a sold trade without a readable result is named: "3 trades · 1 not counted · 1 won ..." on a book's line; on the account's line in the tooltip of its rule-price figure (the account's own sums already say "unknown") |
| 22:17 | panel 222 (app.js) | Straddle watch: a page opened on a day without a spike says "No spike yet today ..." under the table head instead of nothing |
| 22:17 | panel 59 (app.js) | Today's paper trades: "full-size prices" no longer stands under every result. Only another basis (best-price estimate, unpriced ...) is printed; the usual one is the tooltip |
| 22:17 | K6-15 (app.js) | after the sale of a trade that never paid its charges no "best -Rs 214": no best at all, as while it was held |
| 22:17 | K6-7 (app.js) | a page that cannot keep up throws away copies that waited over 1.5 s longer than the quickest one, so it no longer draws old prices one by one as "Live" (K6's tested text) |
| 22:17 | K6-6 (app.js) | a tab left open over a new start of the system loads the page again by itself after it reconnects (compares its build stamp with /api/build) |
| 22:17 | K2-1, page half (app.js) | a page opened while the engine is away, or after it ended for the day, shows the last publication of the day (the held trade, the day's trades) with the red line, instead of "No trade open". The card's own words for "nothing received yet" are live-card.js (not mine) |
| 22:17 | K2-6 (app.js) | after the price stream reconnects the list of options is read again: "Market prices" no longer shows another option's price after a restart of the whole system |
| 22:17 | K2-9 (app.js) | a page opened inside a data pause shows how old the held price is, not "OLD" without a time |
| 22:46 | row 235 (mk.py, css.py -> index.html, style.css; app.js) | the header shows the futures' high and low of the day again, two small lines beside the Nifty figure: "Fut H 25,515.80 / L 25,393.00" (the tooltip says they are the futures'; empty on a new day until the first futures price). The header stays one line: measured at nine widths from 1280 to 2560 with the longest values, 0 faults. When the line is full the links go first, then the VIX change, last the high and low, each whole. Pictures: `mend_page/pics/m2_held_1366.png` (1366x768), `m2_flat_1920.png` (1920x1080) |
| 22:46 | row 3 (same files) | beside the VIX figure stands its change since yesterday's close (or since the first reading) in colour, and the word FEAR at the fear level; the 5-minute change is the tooltip. They were written under the figure, where the one-line header hides them |
| 22:46 | row 175 (app.js, css.py -> style.css) | fold Forecast: the box "if Nifty moves" is filled. One row for the held option: "If Nifty moves · in 5 min  -20 -Rs 6,858 · -10 -Rs 3,530 · flat -Rs 163 · +10 +Rs 3,256 · +20 +Rs 6,714" (the forecaster's what-if against the bid now, times the units held; the tooltip says estimate, before charges). With no trade on: "shown while a trade is on" |
| 22:46 | K6-14 (mk.py -> index.html) | the page no longer waits for the outside font server before it draws (the font style sheet does not block the first drawing; the fonts come in when they arrive) |
| 22:46 | K2-3, short form (folds.js) | when the strip is full, the short form of the laptop note keeps "SCORE PAUSED: prices look 5 s late or more." (it was emptied to nothing) |

Second batch: `mend_page/m2.py` (app.js, folds.js), `research/ui30/build/B6_work/mk.py` and `css.py` (index.html and style.css are built by them; the old ones are in `mend_page/before/`), `install2.py`. `tests/mend_page2_25dec.cjs` has 27 cases now.

| time | fault | what the owner sees now |
|---|---|---|
| 23:07 | K5-4 (app.js) | header with a trade on: the day's figure says "today" ("+Rs 27,130 today"), no longer "with this trade". A green figure stood over a losing trade and read like the trade's own result; the tooltip still gives the open trade and the closed trades apart |
| 23:07 | K5-7 (commentary.js) | the remark row: a remark stands its minute, a warning too (a fresh warning replaced it at once: 27 texts in 225 s). When the minute is over the warning comes first. The words are FOR and AGAINST, no longer GOOD and WARNING |
| 23:07 | K5-17, K4-1 (css.py -> style.css; app.js) | fold Remarks, box LAST TRADE: "+Rs 20,810 / after charges" on two lines, no longer cut to "after cha". Events list: the tag "Holding up" in the place of "Premium growing", which was cut to "PREMIUM GRO..." |
| 23:07 | K5-11 (app.js) | the strip for an option that holds up: "OPTION HOLDING UP 25300 PUT costs 98.1 now, 90.3 at 10:16, with Nifty at the same 25334 · not your option" (or "your option"; nothing about it with no trade on) |
| 23:07 | K5-14 (app.js) | the same line as K6-15, installed 22:17: no "best" below zero after the sale |
| 23:07 | K5-15, in part (app.js) | folds: the trade band, the trigger text and the events list say CALL and PUT, not CE and PE. Left: "RAW bought" (see problems) and the file names in the health table (dashboard-health.js, not mine) |
| 23:07 | K4-10 (app.js, css.py -> style.css) | fold Market evidence: the nine chips under the fourteen heavyweights have a label, "Other bank and finance stocks · since the close" |
| 23:07 | K4-11 (commentary.js) | fold Remarks, time line: "best +10.20 pts"; the tooltip says option points over the rule's entry price |
| 23:07 | K4-12 (mk.py -> index.html) | the tooltip of the Nifty figure no longer names a champion book: "Nifty index (spot)." |
| 23:07 | K4-9 (css.py -> style.css) | fold About this trade, box Day direction: the small red PUT is a shade lighter (contrast 4.6, was 4.4) |

Third batch: `mend_page/m3.py` (app.js, commentary.js), `m3_tests.py` (three tests follow, see below), mk.py and css.py, `install3.py`. `tests/mend_page2_25dec.cjs` has 35 cases.
Expectations changed with it: `tests/ideas184_accounts.cjs` (3 lines) and `tests/ideas186_accounts.cjs` (2 lines) "with this trade" -> "today" (K5-4); `tests/panels_25dec.cjs` line 59 "a warning at once" -> after the standing remark's minute (K5-7).

| time | fault | what the owner sees now |
|---|---|---|
| 00:06 | K2-17 A, with rows 235 and 3 anew (mk.py, css.py -> index.html, style.css; app.js) | the header's links no longer come and go. "Trades" and "Scores" stand at 1366, "Trade", "Trades", "Scores" at 1536, all six at 1920, with the longest figures too (as before 22:46, and as panel 4 of the list says). The futures' high and low are one small line under the Nifty figure: "Fut H 25,515.80 L 25,393.00". It hangs under the tile and takes no room in the header's line. As two boxes in the line (22:46) they took the room the links had to spare: with long figures no link was left at 1366, and one came and went with every digit. This replaces the 22:46 rows of 235 and 3 |
| 00:06 | K2-19 (app.js) | no VIX change in the header for now. The figure of 22:46 was counted from the first VIX the page saw and began at 0.00 again with every F5 (opened 15:27: "+0.01" on a day that stood at -0.36). Under the VIX figure stands the word FEAR when the VIX is at 24 or above. The change since yesterday's close comes back by itself, in the same place, once the engine sends that close (engine_main.py sends "vix_prev": None; not a page file) |
| 00:06 | K2-18 (app.js) | "Fut H" and the fold's high and low are the engine's, counted from 09:15. A page opened before the open no longer keeps a price from before the open as the day's high (24 Dec: "H 25,555.00" until 15:30, true 25,515.80). Before 09:15 the small line in the header is empty |
| 00:06 | K2-14 (app.js) | on an expiry day after 15:30 the header stays "Live" with its green light: the expiring options have ended, that is not "Frozen quotes". Before 15:30, on other days and for a stopped recorder the red word comes as before; the fold still lists the ended options |
| 00:06 | K2-11 (app.js) | in the closing auction (15:30 to 15:45) the label of the index reads "Nifty, auction": the figure is an estimate then. It costs no link at any of nine widths |
| 00:12 | K2-18 A, second half (app.js; K2 raised it to A at 23:45) | a price counts for the day's high and low only once the engine has sent its first ones (09:15). Before that neither the header nor the fold "Market prices" shows a high and low: a stray price before the open (21 Dec 09:00:00: "H 28,195.00", the day's own high 25,793.2) no longer stands as the day's. From 09:15 a new high still shows at once, between two publications (`mend_page/m5.py`, `install5.py`) |
| 00:20 | K2-22 B (app.js; the three replacements are tester K2's own) | the card says a pause in words: "Not buying now · waiting for fresh futures prices" where it said "feed stale: futures quote 346 s old" (09:15:00 to 09:15:20 on 10 of 13 days); "prices are stopped or just back", "the engine stood still for a moment", "a price that cannot be right" for the engine's other reasons. Seen on the page in a data gap (`mend_page/m6.py`, `install6.py`; `tests/mend_page2_25dec.cjs` has 39 cases) |

Fourth batch: `mend_page/m4_gen.py` (mk.py, css.py), `m4.py` (app.js), `m4_tests.py`, `install4.py` (the four files swapped within 18 ms). `tests/mend_page2_25dec.cjs` has 38 cases.
Three of my own cases of 22:46 changed with it: they pinned the two boxes in the header's line and a VIX change counted from the page's first reading; tester K2 proved both wrong (K2-17, K2-19).
Proof: `mend_page/run/head_check_m4.txt` (nine widths x nine sets of the longest texts: 81 without a fault, the links as panel 4 says), `mend_page/rows9.py` (the small line's glyph rows on 18 header strips), a watch of 70 s at 1536 and 60 s at 1366 on a held trade (nothing came or went; on the page of 22:46 "Scores" went twice at 1536), pictures `mend_page/pics/m4_held_1366.png` (1366x768) and `m4_flat_1920.png` (1920x1080).

## Installed by the second mender of score
Exact replacements: `research/ui30/break/mend_score2/m*.py` (argument: the root of a tree). New checks: `tests/mend_score2_25dec.cjs`, 16 cases; each failed before its mend, but the one guard case of K4-8 (another trade's tables never stay), which fails when its condition is taken out. Files as they were at 22:53: `mend_score2/before/`. Notes: `mend_score2.md`.

| time | fault | what the owner sees now |
|---|---|---|
| 23:20 | K4-5 (insights.js, session-panel.js, dashboard-health.js) | fold Market evidence, title line of the six rows: "25450 Put +9.46 pts · no score yet · 3 of 6 rows answered · 45 of 50 stocks priced · 10:14:13" (with a score: "25450 Put +34 · Well supported · 6 of 6 rows answered · 46 of 50 stocks counted · ..."). "Tab", "observed", "covered", "factors" are gone. Details box: "Points so far · no score yet", "Too little evidence · +1.5 on 12 of 100 points", "56% of the points answered"; the six small cards say "14/15 answered". Every sentence and table of the six rows and of the six inner folds says CALL and PUT ("25450 PUT bid +0.25", "Δ CALL"), no CE or PE. Fold System and events, status line: "10:14:02 IST · data 0.4 s old · six rows: no score yet, 53 of the 75 points needed · other books compared" (was "Tab 0.3s · Coverage 56.00/75 · Peers complete") |
| 23:33 | K4-3 (insights.js) | header, the Panels list: each entry carries the heading that stands on the page. "System and events" (was "Dashboard status"), "How the six-row score works" (was "Score method"), "Where the points came from" (was "Points by factor"), "The six rows (one of the nine readings)", "Details · the six rows", "Ten hero contracts", "Comparison books", "Today's paper trades", "OI money map", "What the two live books wait for" (was "Trigger"), and so on for all 55. Every entry still reaches its panel; the header did not move (the list box is 82 px wide at every size) |
| 23:38 | K4-6 (dashboard-health.js) | fold System and events: after "Use original view" (Panels list) the button "Show scores" stands at the right end of the status row; a click brings the six rows back and the button goes. It never appeared before. The list entry "Show market evidence" and the header link "Scores" do the same as before |
| 23:58 | K4-8 (insights.js) | fold Market evidence > Details, an opened row: when its reading is missing for a moment the row says "Unavailable · 15 points held back" as before, and the tables of its last reading stay at its end under an amber line "Snapshot of 10:13:56 IST · no usable reading since". The AVWAP row kept 2,695 of 3,154 px (it fell to 185); the queue row 797 of 938 (it fell to 381). Tables of another trade or another option never stay; a row that has a reading shows only its own |
| 00:06 (26 Dec) | row 151, second half (insights.js) | nothing new on the screen yet: the score's view now names the basis of the price paid (view().cost.basis: 'sweep' the order book's offers for the whole quantity, 'touch' the best offer, 'ltp' the last traded price, or null). The pointer on PAID says which it is once the card takes `mend_score2/for_card.py` (live-card.js one line, tests/mend_25dec.cjs two lines; tried on a copy, the card's tests pass) |
| 00:17 (26 Dec) | insights.css line 10 and lines 196-197 (216-217 before the first mender's cut) | nothing changes on the screen. Three rules about the header's link list are out: they gave no element a value (style.css 2419 wins over the first, 2418 and 2425 say the same as the other two). In the browser at seven widths, 1920 to 390, every element of the list computes the same and stands in the same place with the rules taken out |
| 00:29 (26 Dec) | K4-5, the same fact in one more place (insights.js) | fold Market evidence > Details, the first badge under the six cards: "31 more points needed for a score" (was "Need 31 more coverage pts"), and "75 of 100 points answered, or more" (was "Coverage ≥ 75 (grade needs more)") |

## Installed by the second mender of card

| time | fault | what the owner sees now |
|---|---|---|
| 23:40 | K5-2 (live-card.js) | the card before 09:15: heading "Market not open yet", "No option yet", the total a dash with WAITING, nine tiles with a dash, no "+16 TOO FEW ANSWERS", no "OLD 09:09:17", no PAUSED; under SIGNALS NOT TAKEN TODAY "Not buying now · the market is not open yet" as before. From 09:15 until the first total with at least three answers (24 Dec: 09:17:34): "No trade open", "No option yet · waiting for the first answers", dash, WAITING, "2 of 6 answered"; the levels and the market card go on. Then the card as before. At the right "Buys from 09:25" comes only when the page gives that time (replacement for app.js in mend_card2/for_page.py); until then "Not buying now" |
| 00:02 | K2-13 (live-card.js) | beside "If sold now, after charges −₹7,703" the words "· 3 s old" no longer come and go on a healthy page: the age of the bids is said from 6 s on ("· 6 s old", "· 14 s old"). The age of the price beside the money is as before |
| 00:05 | K5-3 (live-card.js) | the pill in the second row of the card says what happens and at which price: "⚠ NEAR STOP · SELLS AT 138.65", "◆ PROFIT LOCKED · SELLS AT 167.76" (was "NEAR PROFIT LOCK"), "◎ NEAR TARGET · SELLS AT NIFTY 25,312.6". Fits at 1280, 1366 and 1920; the colour of the frame is as before |
| 00:08 | K5-12 (score-trail.js, score-trail.css) | over the line of the total there is one arrow, the last minute, big and coloured: "▼ 6 in the last minute" (or "Just bought", "● Steady for a minute", "Final"). Beside it at the right, small and without arrow or colour, the change since the purchase: "−4 since the first score", "+9 since bought", "0 since the first full score". Two arrows that point two ways cannot appear any more. The total the count started from ("was +31", "on 7 answers") stands under the pointer. Both fit on the one line at 1280, 1366 and 1920 (before, the last minute was pushed off the line at 1280 and 1366) |
| 00:09 | K5-9 (live-card.js, live-card.css) | flat, signal and just sold: the two boxes of the books carry the complete names, the same as the heading: "Pullback after a strong Nifty move" and "Break of the first 45 minutes' range" (were PULLBACK, OPENING RANGE). When name and words do not fit one line (1280: both boxes; 1366: the right one) the words stand on a second line inside the same box; nothing is cut and the card keeps its height at 1280, 1366 and 1920 |
| 00:14 | K5-18 (live-card.js) | while nothing is held the words beside the option are "best score now" (were "best candidate"); after a sale the small card under the tiles is headed "BEST SCORE NOW, NOT BOUGHT" (was "NEXT CANDIDATE, NOT BOUGHT"). After the close that small card offers no option: it shows LAST TRADE with its result |
| 00:17 | K5-6 (live-card.js, live-card.css) | a tile of 1 to 3 points ("Market evidence ▲ +3", "Option forecast ▼ −1") stands on a pale ground with a thin coloured edge; sign, arrow and the colour of the number stay. Tiles of 4 and more are filled as before, nought is as before. A colour, no opacity |
| 00:21 | K5-10 (live-card.js) | the label over the money while a trade is held is "RESULT NOW" whether it is ahead or behind (was "PROFIT NOW" over −₹8,880). After the sale it stays "RESULT AFTER CHARGES" |
| 00:26 | K2-15, K2-16 (live-card.js) | after the last purchase time a box of a book that has no words from the engine says "not buying now" (was a dash), a book that has traded says "done for today"; before the open the dash stays. In a pause of the score, the words about buyers and sellers in the small MARKET card say how old they are ("Buyers lifting the ask · 43 s old") from 10 s on |
| 00:31 | K2-15 again (live-card.js) | before the open (09:00 to 09:15) the two boxes of the books say "not buying now" as well, as they do after the last purchase time; the dash is gone from both windows the tester named |
| 00:38 | stop figure, new (live-card.js) | beside the STOP and the PROFIT LOCK label of the bar stands what a sale at that price would leave after all charges, to ten rupees: "STOP 138.65 · −₹13,360", "PROFIT LOCK 167.76 · +₹13,580". It stands still while the price moves and is counted anew when the stop moves. No figure when the stop is a Nifty level or an estimate, or when the charges are not known. Labels do not overlap at 1280, 1366, 1920 with NOW close to the stop |
| 00:42 | tiles without an answer (live-card.js) | a tile that has no answer yet shows only the dash, no longer the word "waiting" under it nine times; that answers are awaited stands once, under the word of the total ("4 of 6 answered", or WAITING). After the close with no total kept the nine tiles show the dash and the total says NOT KEPT. "after the buy", "not now", "not working" and a silent reading's "no answer" after a sale stay |
| 00:44 | K5-13 (live-card.css) | in a window of 700 to 1100 px (the laptop at zoom 150 %) the total and the rupees stand side by side and the line of the total below them: the rupees are on the first screen (card 600 px high, was 784; at 1024x768 the whole card with the stop bar is on the first screen). At 150 % the stop bar is still below the first screen. Nothing changes at 1280 and wider |

## Coordinator, 26 Dec 00:52
| time | fault | what changed |
|---|---|---|
| 00:52 | K2-21 (tests/ideas182_panels.cjs lines 35 and 63) | nothing on the screen. Two expectations follow the decision of K4-5 (the page says CALL and PUT where it said CE and PE): `(CE|PE)` -> `(CALL|PUT)`, `25000 CE · held` -> `25000 CALL · held`. The file as it was: research/ui30/final/ideas182_panels.before.cjs |

## Doc 197 completion pass · 26 Dec 2026 · IST

Scope is Doc 196 §4. Detailed measurements, exceptions and screenshots are in [the verification report](../check197/REPORT.md). Times below are the installation times, not exchange timestamps.

| Time | Item in section 4.2 | What the owner sees |
|---|---|---|
| 10:36 | 1 · K2-23 | Reloading a flat tab during a quote pause can bring back the chosen option and last answered total with its age. A different date, mode, champion, policy, expiry, trade count or sale identity cannot borrow that selection. Before a first sufficient score the card waits. |
| 10:36 | 2 · K2-20 | A strike coming back on a continuous stream can show its fresh reading immediately. A real gap still waits up to five seconds for the answers to recover. |
| 10:38 | 3 · K2-19 | The header gets yesterday’s India VIX close from the existing registry and quote snapshot. If the registry or previous close is absent, no daily move is invented. The rules comparison printed ALL MATCH at 10:39. |
| 10:39 | 4 | The card gives the configured buying start, such as “Buys from 09:25”, until the window opens. |
| 10:40–10:41 | 5 · K4-3 and K4-5 | Live books lists the other books read, separates an unconfirmed list and spells out the option sides. Thirteen accessibility labels match the headings. |
| 10:40 | 6 · row 151 | The PAID tooltip distinguishes a whole-quantity order book price, the best offer, the last traded price and an unspecified estimate. |
| 10:40–10:44 | 7 · K4-5 | CALL and PUT replace exchange codes on visible price tiles, agreement, Side watch, forecast, Greeks, straddle, shadow and order-flow displays. Internal contract keys are unchanged. |
| 10:40–10:56 | 8 · K4-4 | The paper purchase, signal price and best price are named separately. Event descriptions also translate the original account vocabulary. |
| 10:41 | 9 · K4-7 | Chrome can skip layout and paint for offscreen inner detail blocks, remembering their measured height. Summaries and direct live regions stay in layout. This does not guarantee a maximum delay. |
| 10:40–10:56 | 10 · K5-15 | The events use the no-rules book name. The panel delivery table uses readable source names. The forecast calls its unfiltered threshold by name and source history expands book codes. |
| 10:41 | 11 | Waiting on purpose before opening or for the first total is distinguished from a missing displayed score. Feed, observer, stale and wrong-trade faults still warn. |
| 10:40 | 12 | The empty option line uses “waiting for the first answers”. |
| 10:40 | 13 | The total no longer runs into its caption’s text box. The compact layout also keeps NO CLEAR LEAD clear of the amount at 700 px. |
| 10:40 | 14 | BOOKED TODAY is the result on closed trades. Today in the header includes the open result. The possible sale after charges is a separate estimate. |
| 10:48 | 15 · diagnosis | The fixture can show saved trades alongside missing opening-range and pullback history. No simulated readiness was added to the live page. |
| 11:01 | 16 · verification | With stock data waiting, the queue sentence was seen marked “18 s old”. No matching Well supported grade appeared in either saved day’s observer readings. The grade rules remain unchanged. |

## Mon 28 Dec, 04:20 to 04:40 — after the audit of documents 198 to 213

Full record: [docs/214](../../../docs/214_AUDIT_OF_DOCS_198_TO_213_AND_MENDS_28DEC.md). Page points only:

| Time | Point | What changed |
| --- | --- | --- |
| 04:23 | docs/196 point 17 | The first of the four lights under a CALL says "15m put below" while waiting. Under a PUT it says "15m call below". |
| 04:23 | events list | The tags read "No rules buy" and "No rules sell" and fit their 122 px column. |
| 04:23 | docs/196 point 8 | The session panel says "signal price" in four places. The engine's own sentence still says "rule price". |
| 04:23 | observer | The day file may grow to 192 MiB. The page shows the same figure. |
| 04:23 | Live books strip | The label read by screen readers says "Live books compared with the trade". |
| 04:23 | generators | mk.py and css.py hold the three hand edits of 28 Dec and produce the installed index.html and style.css exactly. |
| 04:21 | comparison page | Switched off: one plain sentence and no reload. Switched on with no report yet: "No report for this session yet." No text under 12 px and no document number. |

Still open on the page: the grade words of the six rows blink (no holding rule), and the new strip at the top of Market evidence uses developer words. Both wait for the owner's decision on Saturday's new grade rule.
