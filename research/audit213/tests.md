# Audit 213 · key "tests" · tests and tidiness

Mon 28 Dec 2026, 03:05 to 04:05 IST. Read-only outside research/audit213/tests/. Nothing mended, nothing deleted.
Every proof named below is a file in research/audit213/tests/. No finding changes what an account buys or sells.
No test case fails today on either interpreter. Two changed tests protect less than they did.

## Findings, worst first

**T1 (B) A grade test was rewritten to agree with a new grade rule, and the grade word on the page changed.** tests/doc194_missing_cases_25dec.cjs:24-28 (case 7); cause apex/static/insight-model.js:95-99.
- Input: six readings at +50, AVWAP sequence still waiting, switch ANCHOR_BLOCKS_GRADE true (as shipped).
- Until 26 Dec 00:20 the test asked for the grade "Mixed". Now it asks for "Well supported" with the switch on or off; "Mixed" is asked only of a new field strictGrade. The owner reads "Well supported" where the page said "Mixed".
- insight-model.js:99 `a.grade=support.grade;` puts a new rule (gradeSupport, lines 117-140: 3-to-1 votes, two 35 % margins, a 30-point floor) in place of the shown grade.
- Doc 197 said: the score's formula, weights and limits stay; change an expectation only where the old behaviour is the fault, and say which. docs/201 describes the new grade but does not name this test. No document says the owner agreed.
- Proof: old_vs_new.txt, "FAIL 7 the AVWAP wait and the six-row grade" (the 26 Dec 00:20 test against today's code). diffs2/doc194_missing_cases_25dec.cjs.diff.
- The owner's decision, not a one-line mend. On my copy, deleting line 99 makes the old case 7 pass again, but insights.js:134-142, 488, 660 and the saved-record check insight-model.js:943-949 also rest on version 2, and tests/grades201.cjs then fails. Keep it and write it down, or undo it whole.

**T2 (B) Two tests can no longer tell a confirmed book list from an unconfirmed one.** tests/peer171.cjs:118, 128; tests/dashboard_169.cjs:175, 192.
- Old words differed: "4/4 verified" against "4/4 matched to roster". New words: "4 of 4 other books read" and the same plus " · list not confirmed". The pattern for the first now matches both.
- Proof (03:54): on my copy apex/static/app.js:2550 always prints " · list not confirmed". peer171.cjs and dashboard_169.cjs still pass (old_out/peer171_mut.txt, dashboard_169_mut.txt).
- Fix, tried: add `<\/small>` straight after `other books read` in peer171.cjs:118 and 128 and dashboard_169.cjs:192, and `</small>` inside the quoted label in dashboard_169.cjs:175. Passes on today's code, fails on the changed copy (old_out/*_strict_real.txt, *_strict_mut.txt).

**T3 (C) The live code added on 28 Dec has no test in tests/.**
- `grep -rl "shadow24|shadow-24|live_dispatch|ensure_live_priority|APEX_SHADOW24|_read_loop_websocket" tests/` finds nothing.
- Not covered: apex/engine_main.py:891-895, 1359, 2925, 4254-4261, 4380-4403; apex/feed_breeze.py:231-243, 1067-1068; apex/gateway.py:230-250; apex/host_perf.py:20-116; run_apex.py:1044-1071.
- Its tests are 17 files in research/audits/doc203, doc205, doc210 and 3 in research/ui30/check199 (the day's high and low; all three pass today). `pytest tests/` and the node run never collect them.
- The 8 gateway page cases of tests/test_wp5.py are skipped, today and on 26 Dec: httpx is not installed in either interpreter. So no test opens the new /shadow-24 page.
- engine_main.py was last edited 02:46, feed_breeze.py and host_perf.py 02:54. Doc 213 (02:58) names no tests/ file.

**T4 (C) Shipped code imports ChatGPT's work folder.** apex/engine_main.py:4388 `from research.audits.doc210.live_bridge import Link`; run_apex.py:1058.
- ON in live mode unless APEX_SHADOW24=0. After every engine step it calls `comparison.after_step` (engine_main.py:4255-4257).
- research/audits/doc210 is untracked (`?? research/audits/doc210/`). If that folder is tidied away the engine logs "SHADOW 24 unavailable, primary engine continues" and `run_apex.py check` shows a failed check (run_apex.py:1069). Do not tidy it as a work folder.

**T5 (C) Tests cannot be run on the interpreter the written start uses.** README.md:20-21 and docs/213:123 start through ApexOptions.cmd, which runs .venv (ApexOptions.cmd:4).
- .venv was made on 28 Dec 02:03 and has no pytest: `.venv\Scripts\python.exe -m pytest --version` says "No module named pytest".
- A test run on `py -3.13` uses other packages: numpy 2.4.3 / 2.5.5, scipy 1.17.1 / 1.18.1, pandas 3.0.1 / 3.1.2, scikit-learn 1.9.1 / 1.10.0, python-engineio 4.14.0 / 4.15.3, python-socketio 5.17.0 / 5.20.0, websockets 16.0 / 17.4, fastapi 0.136.3 / 0.168.4.
- I ran 22 files on the .venv packages with pytest borrowed and nothing installed (run_venv.py). No case failed; see below.

**T6 (C) tests/observer187.cjs:124-147** "rows, journal and snapshot are the same as before": fields left out grew from 5 to 9, the check that added fields stand after the old ones was removed, and the new snapshot key "extremes" is deleted before comparing. Said in general words in docs/199:77.
- Still strict: the old fields, their order and their bytes are compared (lines 133-136).
- Proof (03:59): the removed check, put back on my copy with the nine-field list, fails on today's code (old_out/observer187_strict_real.txt). So an added field now sits between old fields of a saved row. Harmless if every reader goes by field name; I did not look for one that goes by position.

**T7 (C) Packages.** requirements.txt and requirements-win313.txt gained orjson and psutil (28 Dec 02:06) and a 388 MB .venv with 45 packages was made (02:03). Doc 197: "Do not install packages." Both were already in the global py -3.13. requirements-win313.txt went from LF to CRLF line ends.

**T8 (C) Left-overs.** tests/live187_panel.cjs:391 and tests/observer_24dec.cjs:27 tolerate CRLF, but panels.js and the insight files are LF. MENDED.md stops at the Doc 197 pass (26 Dec 11:03): grade version 2, the AVWAP change, the day's high and low and the 28 Dec work are not in it. Three documents carry the number 203. data/shadow24_9488/ (see the list).

## Node tests (03:06-03:09), node.txt
63 of 63 real files pass bare; the two helpers pass with their paths: 65 of 65. grades201.cjs is new.
No case deleted, none skipped. Named cases 316 -> 325: one renamed (T1), nine added (case_names.py).
Other changed expectations are the word changes Doc 196 rows 5, 8, 10, 14 asked for: Conductor books -> Live books, rule price -> signal price, top quote -> best price, account paid -> paper purchase, CE/PE -> CALL/PUT, TODAY -> BOOKED TODAY, "with this trade" -> "today", RAW dropped, "Raw entry level" -> "Unfiltered entry level", "Size: visible bids" -> "Quote".
The 7 voice fixtures are byte for byte the 25 Dec files (only their time changed).

## Python on `py -3.13`, APEX_PORT 9486, one file at a time (py_global.txt, py2.txt, tally.py)
48 files in two runs: the 3 changed ones, the 22 that read run_apex.py, every one that reads apex/feed_breeze.py (7 more), 11 of the 14 left that read apex/gateway.py, and 5 page files. 45 pass clean. 3 pass every case and then get the fence error (test_live_path_15nov, test_pair_engine_24dec, test_wp3).
No case failed in any file. The only errors are the fence's "touched the LIVE data tree", each naming only data\shadow24_9488\ (another auditor's runs on port 9488).
The three changed files: tests/test172_probes.py 10 passed, tests/test_avwap202.py 5 passed, tests/test_forecast_repairs.py 23 passed.
tests/test_pair_failures_24dec.py timed out at 237 s while other auditors' runs loaded the machine; alone it passed, 33 cases in 87 s.

## Python on the .venv packages (venv.txt)
22 files: 13 pass clean, 8 pass every case and then get the same fence error, 1 gives no verdict (tests/test_summit_live_21dec.py: its child process imports pytest).
Among them the feed and start files: test172_feed, test_feed_24dec, test171_startup, test_wp1, test_c6_feed, test_slow_clock_25dec, test_install, test_ops_10nov, test172_probes, test_forecast_repairs.

## Tidiness list
- Clean: no .bak/.orig/.tmp/.log/.patch under apex/; no new file in the project root; .gitignore unchanged; no new console.log, debugger, TODO, FIXME or AI name in the 31 changed shipped files or the 26 changed tests; every added function is used; tests/conftest.py untouched since 9 Nov.
- data/shadow24_9488/: written again and again since 03:19 by another auditor's runs (last seen 03:50, 9 files, 337 KB). Untracked and not ignored: the next commit would take it. The live folder data/shadow24/ will be taken the same way.
- data/replay/batch/doc203 1.7 GB and doc205 3.6 GB (26-27 Dec replays, ignored by git, 51 GB free on D:).
- research/ui30/check197 42 MB and check199 0.8 MB (26 Dec, pictures, logs and check scripts).
- research/audits/: 49 MB, 511 files, 220 tracked. Since Saturday: doc203 (25 files, replay drivers), doc205 (31, replay reports and viewers), doc210 (37, the live shadow bridge, worker, page and 10 test files), doc213 (49, timing files). doc210 is live code (T4).
- The root already held 40-odd logs, pictures and build_doc*.py from October and November; none is from this weekend.

## Not checked
- 52 Python files not reached by 03:59: 49 that read apex/engine_main.py and 3 that read apex/gateway.py (test172_continuity, test172_lock, test174_gateway_shutdown). List in not_run.txt. engine_main.py changed at 02:46 and these have not been run on it by me. On 26 Dec they took 956 s in all, the longest 66 s.
- tests/test_newbooks_engine_17dec.py (259 s on 26 Dec, over the 4 minute limit).
- The 17 test files under research/audits: not run. They sit outside the fence and build engines in the process; I could not show in the time that they leave data/ alone.
- tests/test_pair_engine_24dec.py and test_summit_live_21dec.py on .venv (need pytest inside .venv).
- What the after-step call of T4 costs the engine's step: not measured by me.
- The rules check parity.py: not run by me (it writes outside my folder). Its result file was rewritten today 03:07 by someone else.
- Whether the owner agreed to grade version 2 in his own chat with ChatGPT.
- New tests were read, not each tried against a broken copy (only T2 was).
