# Audit 213 · key "tests_v" · check of the "tests" findings

Mon 28 Dec 2026, 04:03 to 04:13 IST. Read-only outside research/audit213/tests_v/. Nothing mended.
My own runs only. Proof files are in research/audit213/tests_v/. Port used: 9493. Nothing of mine is left running.
All eight findings stand. Three need a correction. None changes what an account buys or sells.

## T1 · CONFIRMED · the grade word changed and case 7 was rewritten to agree
- Same input (six readings at +50, AVWAP waiting, switch true as shipped). The 26 Dec 00:20 model says "Mixed". Today's model says "Well supported". Score 50, net 50, cover 100 in both (out_t1.txt, t1.cjs).
- The 26 Dec 00:20 test on today's code: "FAIL 7 the AVWAP wait and the six-row grade".
- Line 99 removed on a copy: the old case 7 passes, the new case 7 fails and tests/grades201.cjs exits 1 (out_grades201_rev.txt). So a one-line mend is not enough.
- What stayed: the old rule is byte for byte the same (verdict() equal to the 26 Dec copy) and lives in strictGrade. The total (TAKE / NO CLEAR LEAD / STAY AWAY) does not read the grade: no use of it in callTotal or its readers.
- What the owner reads now: "Evidence · Well supported", under it "100 of 100 covered · Setup pending", and in a fold "Original strict check · Mixed" (insights.js:134-142, 827, 842).
- docs/198 to 201 name neither this test nor a yes from the owner. docs/200 still said the strict badge rule was left in place; docs/201 replaced the shown grade.
- Fix judged: right. It is the owner's decision, no code tonight. No session ran since Saturday, so today's rows will be the first saved with grade version 2. If he wants the old word, it is cleaner to say so before 09:15.

## T2 · CONFIRMED, one correction · four patterns cannot tell a confirmed list from an unconfirmed one
- Copy of the page with app.js:2550 always printing " · list not confirmed": peer171.cjs "128 checks, 0 failures" exit 0, dashboard_169.cjs "16 dashboard checks passed" exit 0 (out_mut_*_asis.txt).
- With the proposed four edits: both pass on today's page; on the changed copy peer171 gives "128 checks, 2 failures" exit 1 and dashboard_169 exits 1 (out_*_fixed.txt). The edited tests are in t2_tests_fixed/.
- Correction: three of the four became wider. dashboard_169.cjs:175 asked only for '4/4' on 26 Dec, which was just as wide. There the edit is a tightening, not a return.
- Fix judged: good. Smallest, tests only, each old text is found exactly once, lines 118, 128, 175, 192 are right.

## T4 · CONFIRMED · shipped code imports the work folder research/audits/doc210
- Two imports: apex/engine_main.py:4388 and run_apex.py:1058. The folder is untracked and not ignored.
- My t4.py: from the project folder the import is found; in a tree without doc210 the result is the engine's own line "SHADOW 24 unavailable, primary engine continues: ModuleNotFoundError" (out_t4.txt).
- ON by default in live paper mode unless APEX_SHADOW24=0. After every step: engine_main.py:4255-4260.
- Small correction: doc210 has its own __init__.py; research/ and research/audits/ have none, as the auditor said.
- Fix judged: right for today (no code change, treat the folder as shipped). Moving it under apex/ means two imports plus about ten modules with relative imports and the commands in docs/213; not a job for before 09:15. Whether a new switch may be ON by default is the owner's call.

## T5 · CONFIRMED · the tests cannot run on the launcher's interpreter
- ".venv\Scripts\python.exe -m pytest --version": "No module named pytest". ApexOptions.cmd:4 uses that interpreter. README.md:20-21 starts through it.
- Versions global / .venv as the auditor listed, read again by me (out_versions.txt): numpy 2.4.3 / 2.5.5, pandas 3.0.1 / 3.1.2, python-engineio 4.14.0 / 4.15.3, python-socketio 5.17.0 / 5.20.0, websockets 16.0 / 17.4, fastapi 0.136.3 / 0.168.4, uvicorn 0.49.0 / 0.58.0.
- I looked at one risk: the names the feed hooks in the socket library exist in both versions (_read_loop_websocket, _receive_packet, packet.MESSAGE = 4). No difference found.
- Correction: the lines in docs/213 are 107-108, not 123. docs/211:13 says the live command until now was "py -3.13 run_apex.py live".
- Fix judged: right, and the owner's call (an install and a long run). Until then the two starts run on different packages, and only the global one has ever run a live session.

## T7 · CONFIRMED · packages were installed against docs/197:31
- requirements.txt and requirements-win313.txt each gained orjson and psutil (both files 28 Dec 02:06:22). .venv/pyvenv.cfg is 28 Dec 02:03:45, 45 packages. docs/212:20 says the setup command created it.
- Both packages were already in the global interpreter (orjson 25 Oct, psutil 29 Nov) and shipped code uses them (apex/host_perf.py, run_apex.py, doc210/live_bridge.py).
- requirements-win313.txt went from LF to CRLF on all 46 lines. Git's autocrlf is true, so a commit shows no churn.
- Fix judged: right, owner's call, no code.

## T3 · CONFIRMED, one correction · the 28 Dec live code has no test in tests/
- The grep for the six names in tests/ finds nothing. 17 test files sit in research/audits (1 + 6 + 10). No conftest there, no root pytest setting: the fence does not guard them.
- My run of tests/test_wp5.py: "1 passed, 8 skipped". The reason printed is a missing "httpx2"; httpx is missing too, in both interpreters.
- Correction: research/ui30/check199 holds 6 .cjs files, not 3. Lines 1359 and 2925 of the engine are plain assignments and do run in any engine test; the bridge, the page and the priority calls do not.
- Fix judged: not as written. Right direction, but those tests build engines outside the fence and nobody has shown they leave data/ alone. Each needs one fenced trial on a copy first. Not before 09:15.

## T6 · CONFIRMED, harmless as far as seen · observer187.cjs was relaxed
- The removed order check, put back on a copy with the nine-field list: "{ passed: 10, failed: 1 }". The saved row has quoteClock and gradeVersion between "trade" and "reading" (out_observer187_strict.txt). The copy as it is: 11 of 11.
- The old fields, their order among themselves and their bytes are still compared.
- I found no reader that goes by position in session_evidence.cjs, session-panel.js, insight-model.js, insights.js, insight-research.js (a light look).
- Fix judged: right, none needed.

## T8 · CONFIRMED, harmless · left-overs
- Both CRLF tolerances are new since 26 Dec 00:20 and not needed: panels.js and the insight files have no CRLF.
- MENDED.md was last written 26 Dec 11:03. Three documents carry the number 203.
- data/shadow24_9488/ comes and goes: absent 04:06:15, there 04:09:02, absent 04:09:10 and 04:11:44. Not ignored by git. Not from my port.
- Fix judged: right. Look for data/shadow24_<port> at the moment of any commit, not once beforehand.

## Not checked
- The 17 tests under research/audits: not run (outside the fence, five hours before the session).
- Whether the owner agreed to grade version 2 or to the installs in his own chat with ChatGPT.
- What the after-step call costs the engine's step.
