# Mender of page: notes as I go (started 25 Dec 20:35; state 26 Dec 00:30)

Work folder: `research/ui30/break/mend_page/`. `root/` = working copy (page + tests), `root0/` = page as it was at 20:15,
`before/` = every installed file as it was before each of my installs (app_2217.js, app_2246.js, app_2307.js, mk_*.py, css_*.py ...).
Exact replacements, each run on the copy first, then on the real tree: `m1.py` ... `m6.py` (app.js and others),
`m*_tests.py` (tests that follow), `m4_gen.py` (mk.py and css.py), `install2.py` ... `install6.py` (whole-file swaps, apex.fsutil.replace).
Tests on a root: `sh mend_page/runtests.sh [ROOT]` (27 node files). Header: `node mend_page/head9.mjs "flat&warm=60" check PREFIX`
(nine widths x nine sets of the longest texts), `... watch WIDTH SECONDS` (counts what comes or goes), `py -3.13 mend_page/rows9.py LOG PREFIX`
(the small lines' glyph rows). Pictures: `mend_page/pics/`. Server 8873 and Chrome 9873 were mine; both are stopped at the end.

## Installed (all logged in MENDED.md under "Installed by the mender of page")
- 22:17: rows 35/105/177, 62 (second half), panels 10/246, K6-11, K2-2, K2-3, K2-5, K6-12, K2-10, row 40, rows 60/96, panel 222,
  panel 59, K6-15, K6-7, K6-6, K2-1 (page half), K2-6, K2-9.
- 22:46: panel 235 and panel 3 (first form, replaced at 00:06), panel 175 #labif, K6-14, K2-3 short form (folds.js).
- 23:07: K5-4, K5-7, K5-17 with K4-1, K5-11, K5-15 (in part), K5-14 (= K6-15), K4-9, K4-10, K4-11, K4-12.
- 00:06: K2-17 (grade A, caused by my 22:46 header): the futures' high and low and the VIX word hang under their tiles and take no room
  in the header's line; K2-19 (no VIX change counted from the page's first reading), K2-18 first half, K2-14, K2-11.
- 00:12: K2-18 second half (prices count for the day's high and low only after the engine's first ones).
- 00:20: K2-22 (the card says a pause in words; K2's own three replacements, `m6.py`).
- Real tree after 00:06, after 00:12 and after 00:20, each time: 27 node files pass, lab contract 138, Python 105 passed 1 skipped.
- 00:31: my server on 8873 stopped, no Chrome left. Nothing of mine is half-installed: mk.py and css.py make the installed files.

## Left, with the reason
- K4-4 (B): "account paid", "rule price", "top quote" are the engine's own words, shared with insights.js and many tests.
- K5-16 (C): takes two lights off the first screen of docs/194, untried: the owner's call. K4-7 (C): untried, cost partly in other files.
- K5-15, the word "RAW": the proposed "No-rules book" is not what the event is. Health-table file names: dashboard-health.js.
- Row 3, the VIX change itself: the engine sends "vix_prev": None (engine_main.py 4121). The page shows it by itself once it comes.

## Tests whose expectation changed (the old behaviour is what the owner or a tester called wrong)
- peer171, acceptance171, dashboard_169, doc194_missing_cases_25dec (+ its twin in research/ui30/check): strip hidden when flat -> one line.
- ideas184_accounts (139, 222, 350): "full-size prices" under every result -> tooltip; 3 x "with this trade" -> "today" (K5-4).
- ideas186_accounts: 2 x "with this trade" -> "today". panels_25dec line 59: a warning at once -> after the standing remark's minute (K5-7).
- lab_payload_contract_test.js 128, 180: the forecaster's WAIT / HOLD printed -> not printed (row 40).
- mend_page2_25dec.cjs (my own, 22:46): three cases pinned the two boxes in the line and the VIX change from the first reading (K2-17, K2-19).

## Not mine
- live-card.js: K2-1 card half, K6-10, K2-15, K2-16. insights.js: K2-20. dashboard-health.js: "Peers inactive", file names.
- engine_main.py: "vix_prev": None (K2-19), "account paid ... (buy top quote)". core.py: commentary may still name HOLD.
