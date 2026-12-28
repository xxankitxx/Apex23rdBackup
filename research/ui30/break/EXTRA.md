# Proven and still open, 25 Dec 19:45 (testers K1 and K3, and the sceptic of the lists). Full texts: `faults_all.json` (collect.py makes it anew).

## page (app.js, index.html, style.css, folds.js) — the coordinator is on these, on a copy
- (K3-3, K3-20, K1-9, K3-9, K1-10, K3-5, K3-6, K3-10, K3-12, K3-13 are mended: see MENDED.md, 20:16.)
- Rows of doc194_checks.csv: 40 forecast fold prints its own HOLD/WAIT while a trade is on (app.js 3347, 3404: print the card's word while held);
  35/105/177 strip "Conductor books" vanishes when flat (app.js 2428: one status line; tests/peer171.cjs follows); 60/96 unreadable trades left out
  of the day's sum without a word (app.js 2308: "n not counted"); 10/246 RECORDER STOPPED, FROZEN, FEED SLOW MODE do not turn the header light
  (app.js 392-399, 428); 175 #labif never filled; 222 swSig starts null (app.js 2181); 59 "full-size prices" in every row (app.js 2646);
  235 the day's high and low back in sight in the header (the owner asked for it on 19 Oct); 3 VIX change and FEAR hidden (style.css 2390);
  won and lost in one order everywhere, losing count first (the owner's standing rule for reports).
- K6-7: a page that lags behind its own stream still says Live (compare arrival time with gateway_time_s; over 4.5 s behind the best of the session = stale).
- K6-6: a tab left open keeps yesterday's page (after a reconnect, reload by itself when the served page is newer; gateway.py 208 `_index_html()`).
- K2: the red line LAPTOP CLOCK IS SLOW blinks at exactly 2 s (app.js 405: one threshold to show, a lower one to hide).

## card (live-card.js/.css, score-trail.js/.css)
- 151 price basis as tooltip on PAID; 97 room to the next level in rupees as tooltip; 137 while flat: what buying and selling now would cost
  (`research/ui30/doc194/13_work/hurdle.cjs`, `cashHurdle`) in the place of "No money in a trade".
- K2 (in work): three ages for one price in a pause; MARKET small card has no age.

## score (insights.js/.css, insight-*.js, dashboard-health.js, session_evidence.cjs)
- 16 counts of what was in view: localStorage by day, keep the day before (dashboard-health.js 24, 31). 45/160 shortest time a word stood. 179 the health line
  also compares book name and call version. 78 own record with average and worst loss (insights.js 143-164). 62 reason why the peer list is missing.
  13 seconds to the first answer after a strike change. 58 least distance of two levels.
- 101/103/156 what would change the reading: one short line in a fold, or the owner's no.

## python
- K1-7: conductor.py 408 NOT_TAKEN + "release", "unaffordable" (screen list only; parity after it).
- K6-1: one slow `node --version` (over 3 s) at the start = no observer all day (evidence_recorder.py): try again.
- K6-3: from Monday "Only the clock can sell this trade…" is wrong when Nifty's price is over 10 s old (decision_commentary.py `_pair_holding`).
- K6-4: tests/test_faults_25dec.py imports by a relative name: name the module "apex.cfg_as_shipped".
- 120 truefill reason words: leave.

## at the end, whoever is last
- Parity once more (`research/summit16dec/parity.py` must say ALL MATCH): voice.py, engine_main.py and summit_odds.py changed after the last run.
- `tests/test_page_scripts.py` (all page checks), `graphify update .`

## From tester K6 (handed in 21:09), full text and ready replacements in K6.md and K6/page_fixes.py
- card: K6-10 (B) green "Live" on the card before the engine has spoken, live-card.js 158.
- score: K6-13 (C) the day file calls the forecaster late in a third of its rows, session_evidence.cjs 701.
- page: K6-14 (B) outside font server silent = empty page for half a minute, index.html 9 (made by mk.py); K6-11 (C) and K6-12 (C) header light and "Live · paused" before 09:15, app.js 392 and 597; K6-15 (C) "best −₹214" after the sale of a trade that never paid its charges, app.js 2730; K6-7 (A) and K6-6 (B) were on the list already.
- python: K6-3, K6-1, K6-2, K6-4 are with the mender of python (mend_python.md). K6-9 and K6-5: done by the coordinator (MENDED.md, 21:25).
