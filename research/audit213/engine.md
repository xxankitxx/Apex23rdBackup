# Audit 213 · engine (live path) · 28 Dec 03:05 to 03:46 · finished

Auditor key "engine". Read-only outside research/audit213/engine/. Proof scripts and outputs: research/audit213/engine/ (t_*.py, proofs.txt, tests_out.txt, *.diff).

## Verdict in four lines
- Nothing in my six files changes what the live account buys or sells. The order path, the pair, the all-in size, LIVE_FIXES_FROM and its gating are untouched.
- Three new things are ON by default in the two live processes from 02:46-02:54 today, none ever run in a live session: a per-pass handoff on the engine's thread, a second Python process ("SHADOW 24" worker), and a raised thread priority in feed and engine.
- All three fail safe in my tests (errors are caught, the comparison switches itself off, the engine goes on). They can be switched off without a code change: APEX_SHADOW24=0 and APEX_THREAD_BOOST=0.
- All six files compile. 22 covering test files run, 169 tests passed, none failed (see "Tests").

## What ChatGPT changed (26 Dec 10:21 to 28 Dec 02:58)
Baselines: research/ui30/build/before_mend_1945/engine_main.py (25 Dec 19:45); research/ui30/build/before_mend_1720/apex/ for the others.
- apex/engine_main.py (02:46), 7 places, +43 lines: `_fault` 889-895 notes fault names for the comparison; `step` 1359 and `option_rows` 2925 each store one clock value; 4130 `vix_prev` published (asked for in docs/196 fault 3); `_run_loop` 4215 and 4253-4260 call `comparison.after_step` after every pass; `main()` 4379-4405 re-applies the process priority, raises the engine thread to Windows level +2, starts the link and the worker. The `usable ... exits_ok` line 3999-4000 is Claude's of 25 Dec 19:57.
- apex/host_perf.py (02:54; not new, it existed on 24 Dec): two new functions, `ensure_live_priority` 20-42 and `live_dispatch` 45-101.
- apex/feed_breeze.py (02:54): 231-243 wrap the websocket read loop in `live_dispatch`; 1067-1068 `ensure_live_priority` at start.
- apex/gateway.py (01:33): one new route `/shadow-24`, 230-251.
- apex/dashboard_anchors.py (26 Dec 13:40): new field `exactLines`. Runs in the observer (breadth_live.py) and the recorder, not in the engine.
- apex/option_swings.py (26 Dec 13:52): `follow` now needs traded volume; new fields `miss1`, `miss5`, `c5_alt`. Observer only.

## Findings

### E1 · A (owner's rule, no wrong trade shown) · apex/engine_main.py 4253-4260 and 4386-4391
Rule: "no extra work in the engine's step", "switches that were OFF stay OFF". From today every normal live start (APEX_SHADOW24 unset)
(a) starts `research.audits.doc210.live_worker` as a second Python process with an 80 MiB shared buffer, and
(b) runs `Link.after_step` on the engine's own thread after every loop pass, ten times a second: it writes the state of about 46 books as JSON and copies the whole 204,800-byte quote table.
Proof (research/audits/doc210/benchmark_handoff, run 03:22 while the machine was about 70 % busy with the audits): 1,200 sends, ms p50 / p95 / p99 / max = 0.96 / 2.52 / 4.83 / 24.2. docs/213's own idle figures: 0.10 median, 3.8 max. Never measured inside a live step.
For scale: on 24 Dec the engine's own pass took 1 to 7 ms at the median (data/logs/engine.log, "tick time last minute: p50"). The handoff adds 0.1 ms (idle) to 1 ms (busy) to each of them.
Fix (default OFF, the owner switches it on with APEX_SHADOW24=1): engine_main.py 4386
old: `os.environ.get("APEX_SHADOW24", "1") != "0"`   new: `os.environ.get("APEX_SHADOW24", "0") == "1"`
(gateway.py 238 and run_apex.py 1054 read the same variable; with the engine default off they need the same default, launcher auditor.) Or the owner says yes and it stays.

### E2 · B · apex/engine_main.py 4248-4260: the engine's own time account cannot see the handoff
`self.loop_ms` is taken at 4248 and `_loop_stat` runs at 4252; the handoff runs after both (4257). So SLOW TICK lines, data/logs/perf_<day>.jsonl and the loop figure on the page leave the new work out. A 24 ms stall (seen in E1) shifts the next pass and shows nowhere the owner looks; only /shadow-24 counts it.
Proof (t_loop_account.py: the real `_run_loop`, three passes, a stand-in comparison that takes 30 ms): loop_ms handed to `_loop_stat` = 0.1, 0.0, 0.1 ms as the file stands; 30.6, 30.7, 30.8 ms with the block moved (my copy research/audit213/engine/engine_main_fixed_copy.py: this move plus E1's default, compiles, 4,409 CRLF lines).
Fix: move the eight lines 4253-4260 (the two comment lines and `if comparison is not None and not comparison.paused:` down to its `log(...)`) up to just before line 4248 `self.loop_ms = (time.perf_counter() - t0) * 1000`. The handoff's time then lands in loop_ms. No change to trading.

### E3 · B · apex/option_swings.py 278 and 312-319: a rule of a screen reading changed
Same closed candles through the file of 23 Dec and today's (t_follow.py): next minute with no traded volume: `c5.follow` True before, False now. A second line can now also qualify (`c5_alt`). The page reads both (insight-levels.js 799-872) and the score counts it: line 911 `record(row.sequence,1)` gives each pair one point of the AVWAP 15 for the whole 15m / 5m / 1m sequence, and `follow` is its 1m step (773-776; the page's own note at 1084 says so). So the rule for a point of the score changed. The owner's rule: the score's formula and limits stay until he decides. docs/202 item 1 describes the change as made, not as asked. The engine does not read these fields.
Fix: the owner's decision. To go back: line 278 `follow=bool(nxt[8] and nxt[idx][2] > 0 and nxt[3] > final[3])` to `follow=bool(nxt[idx][2] > 0 and nxt[3] > final[3])`, and drop 312-319 (`c5_alt`); the page then needs its old reading too (page auditor).

### E4 · B · research/audits/doc210/live_worker.py 32-42: one locked file ends the comparison for the day
`_write` tries os.replace 6 times, 15 ms apart, then raises; the exception leaves `serve()`, status "Interrupted", the engine logs "Comparison service exited". The gateway reads comparison.html every 5 s while the page is open, and a virus scanner opens new files (12 Nov swap failures).
Proof (t_lock.py): file held 50 ms: written after 57 ms. File held 300 ms: PermissionError after 91 ms.
apex/fsutil.py's own header: on 12 Nov such locks refused the engine's day file hundreds of times and the Lab's page file 1,726 times, some for over a second. The worker swaps two report files every 5 s, about 9,000 swaps a session, with 75 ms of patience.
Fix: in `_write` replace the eight lines from `for attempt in range(6):` to `time.sleep(.015)` with two: `from apex import fsutil` and `fsutil.replace(str(tmp), str(path))` (waits up to 3 s). Comparison only; the engine is not touched.

### E5 · B · raised thread priority, ON by default, first live use today
apex/host_perf.py 45-101, apex/feed_breeze.py 231-241, apex/engine_main.py 4393-4396: the feed's websocket thread and the engine's main thread go to Windows base priority 12. t_dispatch.py shows it does what it says: level 2 inside, 0 after, an error in the body passes through, a log that raises is swallowed, APEX_THREAD_BOOST=0 leaves it alone. I could not show harm. It is a change in both live processes nobody has seen in a session, on the day the four fixes go live.
Fix if the owner wants yesterday's behaviour: host_perf.py 65 `if os.environ.get("APEX_THREAD_BOOST") == "0":` to `if os.environ.get("APEX_THREAD_BOOST") != "1":`.

### E6 · C · untidy
- apex/engine_main.py 4388 imports research code (`research.audits.doc210.live_bridge`) into the live engine; docs/210 line 105 still says "No production module imports it".
- The new live code has no test in tests/: nothing there names `live_dispatch`, `ensure_live_priority`, `_shadow24`, `/shadow-24`. Its checks sit in research/audits/doc210/ outside the fence of tests/conftest.py.
- apex/gateway.py 247-250: with APEX_SHADOW24=0 the page still says "No current report yet. Checking every 10 seconds. If this persists, check the engine log for SHADOW 24" and reloads for ever (t_route.py). Developer words; wrong when switched off.
- apex/dashboard_anchors.py 316: the loop reuses the name `prior`, which above holds the futures line of the previous session (290). Not read again afterwards, so no wrong figure today; rename to `prior_exact`.
- Every worker start leaves data/shadow24/state/<token>/{learning,logs,paper}; nothing removes them.
- A worker error prints a Python traceback into the launcher's console (the worker inherits the engine's output).
- An engine restart late in the day: the first frame must carry every earlier trade of the tracked books in one 512 KiB slot. t_restart_frame.py: 300 earlier trades accepted, 350 refused ("ValueError in send:234"); docs/210's table gives 352 trades a day for the 24 books. docs/211 promises such a restart is "flagged"; late in the day the comparison stops instead.

## Not mine, seen in passing
- data/shadow24_9488/ appeared in the LIVE data tree at 03:19 and was still being written at 03:33 (four sessions). Not my process (my port is 9481, my worker runs wrote only inside my folder). Delete it before 09:00. It makes tests/conftest.py report "the test session touched the LIVE data tree" on every pytest session run at the same time: that is the "1 error" on 8 of my 22 test files.
- apex/static/index.html 329 carries a `shadow24-lin...` link; research/ui30/build/B6_work/mk.py has no "shadow24" in it. The next generation of the page drops the link (page auditor).
- .venv has python-engineio 4.15.3, the Python 3.13 used until now has 4.14.0. The difference is only in the HTTP session code (diff read); `_receive_packet` and `_read_loop_websocket` are there in both (launcher auditor).

## Checked and sound
- py_compile: the six files and live_bridge.py, live_worker.py, live_session.py.
- Line endings kept: engine_main.py 4,409 CRLF, the other five LF, none mixed.
- vix_prev: the same value as the line research/ui30/break/K2.md gave; test_vix_previous_close_published... passes for 13.073, 0, -1, NaN and row 0; only app.js 574-580 reads it.
- The hook cannot stop the step: `send` catches everything and pauses the comparison; `_run_loop` catches the rest and drops the link; in a replay or a test `_shadow24` does not exist, so the path is the old one plus two attribute stores a step. research/summit16dec/parity.json of 03:07 (the books auditor's run, on engine_main.py of 02:46) says all_match true.
- A data gap (risk-only step) sends `eng.m.snap`; before 09:15 and after 15:45 `step` still builds a context each pass (`end_day` does not clear `self.day`).
- The sender's last line works on the real row type (t_cast.py: 512 rows x 400 bytes).
- The worker keeps its files apart: APEX_DATA is set to data/shadow24/state/<token> before `apex.config` is imported; it builds no Engine, opens no shared table of the engine. Three starts of mine wrote nothing outside my folder.
- Worker pace, flat market, 150 option rows, 24 pairs (t_worker_load.py): 5.4 to 7.6 ms a frame (median), 6 to 9 % of one core.
- Worker start to first heartbeat: 9.7, 7.0, 6.6 s on the busy machine; the engine gives up at 12 s (live_bridge.py 330). Close, not seen failing.
- /shadow-24 (t_route.py): serves today's report with the refresh script; refuses a report older than this launch, a bad value, a path that is not today's.
- No new feed subscription in feed_breeze.py; no new file write in the six files; the engine's stop gets 180 s, the link's close takes at most 9.
- Libraries present in both Pythons: psutil 7.2.2, orjson 3.13.0 (with Fragment), engineio read-loop hook.

## Tests (one file at a time, APEX_PORT 9481, full output in research/audit213/engine/tests_out.txt)
- 13 files clean: test174_host 17, test_ops_10nov 10, test172_feed 3, test_feed_24dec 9, test174_gateway_shutdown 5, test_laptop_24dec 6, test_slow_clock_25dec 11, test171_anchors 5, test_169_anchor_integrity 5, test_avwap202 5, test_breadth_observer 11, test_ideas186_swings 4, test172_held 2.
- 8 files: every test passed, then the fence's end-of-run error "touched the LIVE data tree: data\shadow24_9488\..." (another process, see above): test_c6_feed 4, test_ideas182_avwap_producer 14, test_ideas184_avwap_producer 5, test_option_swings 9, test_ideas184_breadth 7, test172_probes 10 (with the four vix_prev cases), test_wp1 13 + 1 xpassed, test175_engine 7.
- 1 file cut by my 4-minute cap: test_pair_engine_24dec, 7 passed, no summary line. No process of mine was left behind (checked).
- tests/test172_probes.py is the only test in this area ChatGPT touched: one test added, nothing weakened (diff against research/ui30/build/before_mend_1720/tests/).

## Not checked (and what it would need)
- A live session with the handoff, the worker and the raised priority running: needs market hours. Nothing in docs/210-213 or here has seen one.
- Whether the worker posts its first heartbeat inside 12 s at a real 09:00 start, with feed, engine, gateway, observer, Lab and browser starting together. Measured here 6.6 to 9.7 s. If it is late the log says "SHADOW 24 stopped comparing: Worker heartbeat missing" and the comparison is off for the day; the engine goes on. Smallest change if wanted: live_bridge.py 330, allow 60 s until the first heartbeat.
- The worker's load in a real session with signals and trades (measured only on a flat, made-up market).
- research/audits/doc210 own tests and checks (verify, check_bridge, check_priority, test_transport): they run outside the fence of tests/conftest.py, so I did not start them. Whether the 24 comparisons are right is not in my area.
- research/summit16dec/parity.py: not run by me (the books auditor's). Its parity.json of 03:07 says all_match true; it has to be run again after any mend in engine_main.py.
- test_pair_engine_24dec.py to its end (needs more than 4 minutes on the busy machine).
- How often the changed `follow` rule and `exactLines` move the score's total on recorded days (page auditor); the words on /shadow-24 itself (research/audits/doc210/display.py).
- The VIX close in today's packets: taken from K2.md's reading of recorded packets (13.07), not re-read by me.
- Tomorrow's expiry day and the 15:30 / 15:45 edges for the worker's private books: ChatGPT's changes in my six files do not touch those times; the worker's handling is in research/audits/doc210/live_session.py, not read line by line.
