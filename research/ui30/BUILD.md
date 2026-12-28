# Build plan: one screen, one score, nothing vanishes (25 Dec 2026)
Read BRIEF.md (rules 1-8; you may now edit ONLY the files you own below), this file, and the reports named for you. Owner's words: full book name, a total that moves, no grey panels, nothing appearing and vanishing, no long text, useful top to bottom.
A copy of every file as it was: research/ui30/build/static_before and before_py. Merge patches by LINES, never copy whole files. Another builder owns every other file: if you need a change there, message its owner's need in your report under "Needs from others"; do not edit it.
Tests first: copy the ready tests to tests/ (names ending _25dec), see them fail, then fix. Existing tests that assert old wording or old hiding may be updated, each one named in the report with why. Never weaken a test about wrong identity, wrong day or a stale value shown as fresh.
Ports 8841-8846 (builder number). Rig: research/ui30/rig (README when ready). No engine start, no replay, no gateway on live ports, no commit, no `graphify update`.

## Decisions already taken
- The score's formula and weights stay. Repairs approved for building: exact strike and expiry for the forecast, age limits per reading, old trade's data cleared before scoring, typed forecaster numbers. CALL.version goes 3 to 4 ONCE.
- **OFF until the owner says yes** (build each as one named constant, default = today's behaviour): `SOLD_BOOKS_COUNT=true`, `CANCELLED_QUEUE_RULE=false`, `ANCHOR_BLOCKS_GRADE=true`. Not built: next-book fill prices, five bids from the engine, more fields at the signal.
- Words. Held: HOLD / SPLIT / AGAINST. Flat: TAKE / NO CLEAR LEAD / STAY AWAY. The word steadies by doc194/05 (5 points past a line at once, else 10 s); the number is never held back. The six-row grade word "Mixed" is not printed.
- One total on the page. The six-row score lives only in the fold as "Market evidence" and as one tile.
- Points on tiles are whole numbers that add up exactly to the printed total (doc 05 paste.js).
- An old value stays in its place with its age; never blank, never `display:none`, never a grey filter. After 60 s without data: value stays, marked OLD with the clock time, no word (HOLD etc.) beside it. Never carried to another contract or fill. After a sale the card shows the receipt, then stays as the last trade until the next signal.
- States: LIVE, WAITING, OLD, PAUSED, NOT NOW, FAILED (doc194/02 panel-state.js). Use this helper everywhere; do not add a second one.
- The big rupee figure is the ACCOUNT's own result after charges. Rules are untouched and still read rule prices.
- Nothing the owner asked for is deleted: it goes into a closed fold. Straddle opens by itself on expiry day.
- Text at least 12 px, contrast 4.5:1, nothing cut off from 1280 to 2560 wide. Colour is never the only sign. `prefers-reduced-motion` respected.

## Page order (agent 09, held and flat in the same places and heights)
one-line header (with BOUGHT / SOLD flash pinned under it) · #liveCard (heading = complete book name; contract; total score with word, scale bar, trail; account profit; stop-paid-now-target bar with NEAR STOP; net-if-sold line and cost in and out; time left) · nine tiles · three small cards · today's trades · lights (chart calls, chart puts, next minute, four AVWAP lights) · one remark (last three in the fold) · accounts · closed folds.
Flat: the same card shows the two live books and how near each is to a signal ("PULLBACK · PUT · 25 points away"), skipped signals with the reason, "Buys until 14:45", and the best candidate marked NOT BOUGHT.
Targets at 1366x768: first screen at most 60 words and 40 numbers; whole page at most 2,300 px and 250 words with folds shut.

## Interfaces (fixed; do not change alone)
`ApexBooks.name(code) .short(code) .what(code) .text(sentence)` from book-names.js, loaded first.
`ApexInsights.view()` returns a frozen object, and `document` gets event `apex:view` after every change:
 {key, held, fill, strike, side, expiry, at, ageMs, state, total (true, one decimal or null), shown (text), word, tone:'for'|'split'|'against'|'none', answered, possible, thin, note, rows:[{id,name,points,value,state,ageMs}] (always the same nine, same order), sale:{net,units,of,ageMs}|null, cost:{rs,points}|null, avwap:[{label,state}], stocks:{line}, queue:{line}}
`ApexTrade.view()` (app.js), event `apex:trade`:
 {status:'flat'|'pending'|'held'|'sold'|'closed', src, strike, side, expiry, lots, units, paid, now, netRs, netPct, bestRs, stop, stopKind, target, floor, near:'stop'|'target'|null, heldS, leavesInS, fill, ageMs, state, waits:[{src,side,points,text,used}], skipped:[{at,src,side,why}], buysUntil, receipt:{text,detail}|null, today:{rs,won,lost}}
Both must keep working when the other is missing. live-card.js only draws; it computes no score and no rule.

## Owners
B1: insight-model.js, insight-flows.js, insight-levels.js, insight-stocks.js, insight-research.js, insights.js, insights.css, dashboard-health.js, panel-state.js, panel-state.css; reports doc194/01-08,10,14 and agents/03,04,05,08.
B2: apex/book_names.py, apex/static/book-names.js, tests/test_book_names.py, display strings in Python (conductor.py names, voice.py names, false remarks and flood in cmt_*.py, commentary.py, decision_commentary.py, tradecard/*.py, config.py account labels, scorecard.py), engine publish extras in engine_main.publish and pred.panel (waits distance, buys-until, exact-strike forecasts), helpers breadth_live.py, dashboard_anchors.py; agents/06,08,15,18, doc194/03. Engine files: labels and published display fields only; parity must stay ALL MATCH; measure step time before and after.
B3: app.js; agents/03,06,13,17,18, doc194/01,12.
B4: live-card.js, live-card.css, score-trail.js, score-trail.css (new); agents/05,07,09,10,11,12.
B5: panels.js, voice.js, commentary.js, held.js, session-panel.js, session-panel.css, twins.css; agents/02,03,15,16,17, doc194/02.
B6: index.html, style.css, preview_server.py, run_apex.py (asset list only), docs/188; agents/02,09,13-18.
Report: research/ui30/build/Bn.md, under 60 lines: what was built, tests, needs from others, not done. Final message at most 12 lines.
