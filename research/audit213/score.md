# Audit 213 · score (28 Dec, 03:05 to 03:42 IST)

Baseline = the page files of 26 Dec 10:32 (`research/ui30/doc194/07_work/copy/apex/static/`, before ChatGPT's first install at 10:36)
and the observer of 26 Dec 00:34. Copies, diffs and every script named below are in `research/audit213/score/`. Nothing outside it was written.
Changed by ChatGPT here: insight-model.js (227 lines), insights.js (182), insight-levels.js (162), session_evidence.cjs, session-panel.js,
dashboard-health.js, insights.css, insight-research.js, insight-flows.js; new insight-extremes.js (98 lines).

## Findings (worst first). None changes what an account buys or sells. No crash, no failed start found.

### S1 · B · the six-row grade has a new formula and new limits; the owner had not decided (docs/196 section 6 item 4; docs/197 line 27)
`apex/static/insight-model.js` 95, 96, 99 (`a.strictGrade=a.grade; a.gradeVersion=2; a.grade=support.grade;`), new `gradeSupport` 117-140.
"Well supported" / "Poorly supported" no longer need the AVWAP setup, nor +35 left after the missing points.
The switch `ANCHOR_BLOCKS_GRADE` still reads `true` (line 10) but no longer holds the shown grade back.
- By hand: AVWAP 0, stocks +10, queue +12, OI +4, S/R +3, sellers +2, all answered, net +31. Largest family = queue 12.
  without = 100 x (31-12)/max(30,31) = 61.3 %, adverse = 100 %: "Well supported". Old rule: +31 is under +35, setup pending: "Mixed".
- Saved row 1718 of 23 Dec (09:43:12, held 25400 CALL, net +25.52, 87.7 covered, setup pending): then "Mixed", now "Well supported".
  Row 1202 (09:34:42, net -23.17): then "Mixed", now "Poorly supported". ChatGPT's own count (docs/201): 833 such readings in two days,
  831 with the setup pending; 0 under the old rule.
- Proof: `node research/audit213/score/grade_examples.cjs` (old and installed scorer side by side).
- A test was rewritten to agree: `tests/doc194_missing_cases_25dec.cjs` case 7 asserted `[a.grade,b.grade]` = `['Mixed','Well supported']`
  ("held back with ANCHOR_BLOCKS_GRADE true"); it now asserts `['Well supported','Well supported']`. The 26 Dec copy on the installed files:
  `node research/audit213/score/old_doc194_missing_cases.cjs` -> `FAIL 7 the AVWAP wait and the six-row grade: held back with ANCHOR_BLOCKS_GRADE true`.
- The owner sees: title of the six rows "25400 Call +26 · Well supported" (green in the new strip) where the standing rule says "No clear side".
  For a Mixed grade the title says "Favours this option", "Opposes this option", "Leans for · uncertain", "Balanced" (new words; `node score/words.cjs`);
  the Details box says "Evidence · Mixed" (25 Dec: "No clear side"); the day file's `grade` holds the new grade.
- Fix: no one-line fix. Tried on a copy (`score/tree`): lines 95, 96, 99 out -> 11 test files fail (grades201, doc194_missing_cases,
  ideas182/184/186_model, dashboard_169, observer187, peer171, early_reply, screen171, acceptance171): session-panel.js 166-176, insights.js and
  session_evidence.cjs expect grade v2. Going back = the 26 Dec 10:32 copies for the grade parts and of 8 tests. Owner's decision: keep it or not.

### S2 · B · the new strong words blink: on the saved days they stood under 3 seconds almost every time
Same lines as S1; shown by insights.js 127-146 (strip) and 150 (title). No holding rule like the total's word has (CALL.word_s).
`node score/grade_flips.cjs` (installed scorer on the saved rows, one row a second): 23 Dec: a strong word came up 127 times, 126 times it
stood under 3 s, 75 times for one reading, longest 3 s. 24 Dec: 176 times, 163 under 3 s, 93 single readings, longest 10 s.
Old rule on the same rows: never. The title's word (`node score/title_flips2.cjs`), between two readings one second apart that both had a
score: 26 Dec scorer 0 changes on both days (always "No clear side"); installed 985 changes in 4,582 such pairs on 23 Dec, 2,755 in 10,766
on 24 Dec: a new word about every 4 seconds. Fix: falls with S1; if the new grade stays it needs the total's holding rule. Not one line.

### S3 · B · the switch LEVEL_HISTORY_REPAIR was turned ON (docs/196 section 6 item 9 waits for the owner; rule: OFF stays OFF)
`apex/static/insight-model.js` 11. Proof: `grade_examples.cjs` prints `"LEVEL_HISTORY_REPAIR":true ... turned ["LEVEL_HISTORY_REPAIR"]`; 26 Dec: `turned []`.
- Same generated prices through both files (`node score/levels_compare.cjs`): futures hold a support, then one print stamped 2 s older.
  26 Dec: S/R reading gone, six rows net 28.00 on 85.00. Installed: S/R +44 kept, net 28.99 on 87.25. "Market evidence" reading of the
  nine-reading total: 0.3294 then, 0.3323 now. Case B (not behind the switch): eight option prices without the two earlier AVWAP sessions
  now give an S/R reading (+43, 0.05 answered) where there was none (insight-levels.js 1443).
- Side effect: the page's own record of the call moves to a new shelf, `apex.liveCall.v4.LEVEL_HISTORY_REPAIR` (insights.js 165); the day
  file writes `sw:["LEVEL_HISTORY_REPAIR"]` beside version 4.
- Fix (exact): old `    LEVEL_HISTORY_REPAIR: true,      // Doc 198: retain completed tests through ordinary late prints`
  new `    LEVEL_HISTORY_REPAIR: false,     // recommended true: an ordinary late print no longer erases the tested levels`
  Tried on a copy: 20 related test files pass (`score/tests/fixS2_*.out`). `research/ui30/check199/levels.cjs` asserts `true` (not in tests/).

### S4 · B · the AVWAP row's chart rule was widened (docs/202); same prices, another reading and "Chart confirmed"
`apex/static/insight-levels.js` 800-807 (`c5_alt`, `holding()`), 748-752 (`exactLines`), 829-840 (a failed rolling bounce no longer cancels).
`node score/avwap_compare.cjs` (the installed test's own scenarios through both readers): bounce on the other line of the same 5m candle:
26 Dec reading 91.67, pending, "Setup invalidated"; installed 98.33, confirmed (+1.0 of the six rows' points). Put 0.004 under its line:
86.67 pending then, 93.33 confirmed now. Needs the Python side too (option_swings.py 319, dashboard_anchors.py 351). Fix: owner's decision.

### S5 · B · the observer's day file is 45 % bigger a row; the 128 MiB limit of a day is 0 to 9 % away (was 34 %)
`apex/session_evidence.cjs` 404-414, 422-424, 437 (`proof`, `otherProof`, `quoteClock`, `gradeVersion` on every row); limit line 224; a full
file is not retried (472 `capped=true`): every later row of that day, trade stages too, is not written.
- `node score/rowsize.cjs` (generated publications, memory disk): 3,346 bytes a row on 26 Dec, 4,844 now, with a 127-byte stand-in for the
  AVWAP setup. A real setup object is 355 to 431 bytes (`node score/setup_size.cjs`).
- On the saved rows of 23 Dec (`node score/daycap.cjs`; 23,462 rows, 84.7 MiB then): 116.0 MiB with the stand-in, 125.4 with the 355-byte
  setup, 128.6 with the 431-byte one: LIMIT REACHED at row 23,357, 15:43:14, 105 rows not written. 24 Dec: 91 to 101 MiB.
- So nothing is lost on the two saved days except in the worst case, after the 15:40 flatten. Any further growth cuts the end of the day.
- Fix (exact, not tried): line 224 `  const budget=128*1024*1024;` -> `  const budget=192*1024*1024;` and tests/ipc171.cjs 138 `128*1024*1024-1` -> `192*1024*1024-1`.

### S6 · C · new words against the page rules (CALL/PUT not CE/PE, no developer words, no long text)
- insights.js 139 `field('Direction · '+a.strike+' '+a.side,` prints "Direction · 25400 CE"; insight-model.js 351 `const pair=s.ce+' CE / '+s.pe+' PE';`
  prints "25350 CE / 25400 PE · aligned" (`node score/words.cjs`). Fix: 139 `a.side` -> `(a.side==='CE'?'CALL':'PUT')`; 351 -> `s.ce+' CALL / '+s.pe+' PUT'`.
- "ungraded" (insight-model.js 400), "of 100 covered", "Needs 75 covered", "Waiting for coverage" (insights.js 132-142): the words K4-5 took out
  of the title are back in the new strip. "Strict range", "Original strict check", "three-to-one test failed", "strict range overlaps the
  −35 to +35 band", "Withheld" (insights.js 134, 836-845). Sentences: "Evidence survives both checks. Margin without queue 53.5%, with missing
  evidence against it 46.6%. Each needs 35%." (insight-model.js 141-152); "Uncovered level points · … Remaining capacity · …" (insight-levels.js 609-611).

### S7 · C · comments no longer true
insight-model.js 4-6 "As they stand they are how the page counted before 25 Dec; the owner decides"; line 10 "recommended false: … no longer blocks".

## Answers, checked
- Call total: `CALL` byte-equal to 26 Dec (version 4, weights, +20, -20, min 3); no diff line in model lines 549-846; words TAKE / NO CLEAR LEAD /
  STAY AWAY, HOLD / SPLIT / AGAINST unchanged. 9 answer held, 6 flat. By hand (`node score/total_hand.cjs`): +0.31, +0.5, -0.25 -> +18.67,
  printed +19, NO CLEAR LEAD, 3 of 6; held with market push +0.25 -> +20.25, HOLD, 4 of 9. Same in both versions.
- Old or missing input: a forecast 6 s old is left out (2 of 6: TOO FEW ANSWERS); six rows under 25 covered give no reading. Same in both.
- Six rows: weights 15/20/30/12/15/8 and the score (net; 75 covered, quote, queue) unchanged; same rows give the same net and covered.
- Saved over a reload: the tab's shelf carries day, mode, champion, expiry, policy (insights.js 261-292): another day's or account's entry is
  skipped. Stage records carry `gradeVersion`, `strictGrade`, `levelRoom`; a forged one is refused (tests/ideas186_model.cjs).
- Day's high and low of S/R (insight-extremes.js): no new feed, file, timer or request; from fields already published (HEAD has them); kept in
  the observer's current.json and the tab. By hand (`node score/extremes_hand.cjs`): 09:15:00.000 not counted, 09:15:00.400 counted; PUT +60
  is -60; a tie keeps the first; pause and a delay over 5 s not counted; old futures price kept as none; 15:00:00 frozen. Yesterday's record,
  another expiry's and a record later than the publication are refused. research/ui30/check199/extremes*.cjs pass.
- First minutes and a gap: panel says "Starts after 09:15", "Waiting for the first tested level", "Data guard paused", "Monitoring paused ·
  records retained"; the strip is emptied in a pause (insights.js 904).
- Observer time (`node score/timing.cjs`, 2,400 publications each, laptop busy with other audits): median 10.05 ms then, 10.32 now; p95 113
  and 113 ms; longest 282 and 203 ms. Its limits: 8 s a write, 4.5 s a packet on the page.
- Mends: tests/mend_score_25dec.cjs and mend_score2_25dec.cjs (16 cases each, not edited by ChatGPT) pass: K2-4, 78, 179, 45/160, 16, 62, K2-7,
  K2-8, 137, K6-13, K2-12, K4-5, K4-3, K4-6, K4-8, 151. mend_25dec.cjs passes (3 lines added). K4-5's words return only in the new strip (S6).
- 38 node test files that load these files, one at a time: all exit 0 (`score/tests/_summary.txt`). Other test edits follow words or add cases.
- New styles 12 px or more (insights.css 209-232). `srDay`, `insSignal`, insight-extremes are in mk.py 132-140.

## Not checked
- The new strip and the day's high and low on a real page in a browser (flicker, width, the 580 px layout). No browser was run.
- A live day's real row size (S5 uses fixtures and the saved rows of 23 and 24 Dec).
- The Python side of S4 (option_swings.py, dashboard_anchors.py) and whether it adds work to the engine's step.
- insight-research.js 394-396 and insight-flows.js 294-296: read, not run. check199/observer.cjs and the Python tests: not run.
- A tab that keeps its own high while a restarted observer shows a shorter day (insights.js 99-100): reasoned, not run.
