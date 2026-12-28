# Audit 213 / bridge: the engine side of Shadow 24

28 Dec 2026, 03:10 to 04:00. Read-only outside research/audit213/bridge/. Port 9487, private data folders.
Scripts e1..e15 and raw output run/*.txt are in research/audit213/bridge/. A patched copy is in bridge/copy/.
Wall-clock figures were taken with ten other agents on the laptop; CPU figures are thread or process CPU.

## Verdict

No way was found for Shadow 24 to stop, hang or badly slow the live engine, or to change a trade.
The comparison itself is fragile: tonight it would have switched itself off at the start in 5 of 10 starts.

## Findings

F1 (B) The comparison switches itself off 12 s after launch: "Worker heartbeat missing".
- research/audits/doc210/live_bridge.py 330: no heartbeat 12 s after the worker is started = stop for the day.
- live_worker.py 146-155: the worker beats only after importing the engine library (871 modules).
- Tonight, ten starts: worker CPU before the first beat 5.1 to 15.1 s; wall 5.3, 5.5, 8.2, 9.0, 9.0, 18.8, 19.1,
  78.2, 150.6 s and one stopped at 12.5 s before any beat. Five of ten over 12 s.
- e3_start_race.py real, with the 24 Dec engine timing (first step 4 s after start, then 10 a second):
  "SHADOW 24 stopped comparing: Worker heartbeat missing" at 12.5 s; 80 frames sent, 0 read.
  Same script in a quieter minute (03:54): first beat at 8.2 s, 597 frames sent and read. It is a race.
- On a quiet morning the same import is probably a few seconds (24 Dec supervisor and engine lines share a second),
  so it may pass; the margin is the fault. Mains (5-7x slower) or any other job at 09:00 loses it.
- Fix (tested, e5 and copy/): hold the first frame until the worker's first beat, 300 s to get ready, 12 s rule after.
  e5: worker ready at 18.8 s, 146 steps held, 1,839 frames sent and read, never stopped. ChatGPT's 19 transport and
  session tests pass on the copy with one helper line added; check_bridge passes with a 3-line wait added.

F2 (B) One stall ends the day's comparison and nothing restarts it.
- live_bridge.py 219-221 (160 unread frames = 16 s) and 330 (12 s without a beat). Worker runs below normal (305).
- e3 nobeat: worker read 7.3 frames a second against 10 offered; "Comparison buffer full" 38 s later.
- e7 case 1: after a stop 1,000 more calls stay off. No small fix; the owner should know a heavy job ends it.

F3 (B, restart only) First frame after an engine restart can be too big for a 512 KiB slot.
- live_bridge.py 158, 178, 233-234: the first frame carries every closed trade of the 46 tracked books.
- e8/e13 with real trades: 22 Dec 832 trades -> "Live input capture failed (ValueError in send:234)".
  24 Dec 383 trades + real 25.7 KB start = 531,004 of 524,264 bytes.
- Fix: STRIDE = 1024 * 1024 (line 22). e13 in-process: 832 trades sent and read back. Not run with the worker.

F4 (B) Handoff work on the engine thread is 2 to 13 times the figure in docs/213, and the engine log cannot show it.
- 6,000 after_step calls, live registry (137 instruments, 84 options), 204,800-byte table (e2):
  busy minute 03:22: warm mean 0.66 ms CPU (plain 0.50, Greeks 0.85, Greeks+forecast 1.11), cold caches 1.30 ms;
  quiet minute 03:52: warm mean 0.25 ms, cold caches 0.61 ms. Doc: 0.10 ms median, measured 1 ms apart.
  Live steps are 100 ms apart, so the cold figure is the nearer one. Books holding positions add up to 45 % (e14).
- engine_main.py 4252 then 4255: _loop_stat runs before the handoff, so "tick time" leaves it out.
- 24 Dec tick p50 was 2 ms. The 100 ms cadence is not at risk; the sleep absorbs it.

F5 (C) A stopped worker prints a 12-line Python traceback into the engine's console (e10).
F6 (C) close(): 7 s wait, terminate, 2 s wait. Under load the worker was still dying: TimeoutExpired with the whole
       command line in the engine log after 9.04 s (e3 nobeat). The last report then says "Tracking" for ever.
F7 (C) /shadow-24 with APEX_SHADOW24=0 says "No current report yet. Checking every 10 seconds", not "switched off" (e6).

## Measurements

- Link.__init__: 13.4, 13.7, 14.3, 14.4, 18.2, 30.2, 34.3 ms wall; at most one 15.6 ms CPU tick. Does not wait.
- Mapping 83,886,592 bytes. Frame: first 25,735 bytes JSON (real engine), then 1,208 to 7,587, plus 204,800 table.
- after_step p99 CPU 0.6 to 3.1 ms; worst single call, wall: 37 ms in the busy minute, 3.6 ms in the quiet one.
- Stopped link: 1.2 us a call; the engine loop skips the call.
- Worker: 8 ms CPU a frame (flat books, a floor) = 8 % of one core; 205 MiB; builds its 24 pairs in 0.4 to 0.7 s.
- close(): 0.39 to 0.74 s healthy; 7.01 s with a frozen worker; 9.04 s worst.
- Engine killed: worker gone in 1.3 to 1.4 s, mapping freed in 0.9 to 1.0 s, both Pythons.
- Real engine first step in my rig: 5,968 ms (builds 171 books); 24 Dec log: about 4 s.

## Checked and sound

0. Start that fails (no python.exe, access denied, no memory): engine logs "SHADOW 24 unavailable" and goes on;
   the mapping is given back. A worker that dies at once: "Comparison service exited" at the first check (e15).
1. Start: same Python as the engine (sys.executable). Global: python + conhost. .venv: redirector + real python
   + conhost. All BELOW_NORMAL. Env = engine's plus three thread caps. psutil and .venv are not needed.
2. A real Engine.step() context passes the capture: e11, real class, sim mode, 171 books, 25 of 25 frames accepted.
3. End to end, real engine steps + real worker: e12, 150 sent = 150 read, 24 pairs, comparable, no issue.
4. after_step: no lock, wait, join or file write; one non-blocking poll a second; one log line when it stops.
5. Nothing grows: 30,000 calls, objects 61,034 -> 61,081, RSS 95.6 -> 95.6 MiB.
6. "paused" never comes back on. Every ending says why (e7): worker gone, beat missing, failed step, ring full,
   capture error with file line, book fault with its name. Registry change resends registry and Greeks.
7. December engine log, 18 live sessions: 0 failed steps, 0 decision faults. Those two endings would not have fired.
8. Kill and close leave nothing: no python, no mapping (e1, e9). Killing the .venv redirector kills the real process.
9. Names: ring name random per launch, passed on the command line; folder shadow24 for 8780, shadow24_<port> else.
   My runs wrote only under my folder; live data/paper, learning, logs, instruments.json still dated 24 Dec.
10. tests/ never mentions Shadow 24. test_transport run blind writes no file.
11. Marks with Shadow 24 off: one getattr on an exception, two attribute stores a step.
12. Gateway route, 21 cases (e6): always 200, never raises, nothing served from outside
    shadow24_<port>/<today>/<32 hex>/comparison.html. shadow24.js: 4 s timeout, catch, page ids all present.
13. ChatGPT's checks tonight: test_transport 5/5; check_bridge pass; benchmark_handoff --transport 2,400
    validated (p50 0.235, p99 1.51, max 2.86 ms); static 1,200 sends (p50 0.28, p99 0.95, max 2.37 ms).

## Not checked

- 09:00 conditions (engine, feed, gateway, Lab, browser starting together) on a quiet laptop.
- A held position's fields changed in place (conductor.py 1043 "unresolved") are not resent; effect not traced.
- F3, F5, F6, F7 fixes not run with the real worker or gateway.
- check_page, check_priority, verify (71 tests), diagnose_handoff: not run.
- Worker cost on real market data; after_step with many books holding at once.
- The worker's "tracking" line in the real launcher window (seen only with redirected output).

## Leftovers

None. No python of mine running, apex_table_v1_p9487 and apex_state_v1_p9487 not held, nothing under data/.
