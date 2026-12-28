# Audit 213, key "worker": the second process of Shadow 24 (28 Dec, 03:10 to 04:10)

Scripts, logs and raw results: research/audit213/worker/ (drive.py is the harness). Port 9488 throughout.
The real worker was started 17 times with the production command line and fed about 5,500 constructed frames
(plus 4,166 in a run I cut short): 170 books, 84 options, 150 forecast edges, 512 quote rows, 212,869 bytes each.
Machine: mains, CPU held at 1.7 GHz, other agents' load between 17 % and 100 % of all 16 logical CPUs.
"CPU" = psutil cpu_times of the worker process. "wall" = wall-clock, unreliable tonight.
No A finding. Nothing the worker does can change what the live account buys or sells.

## Findings
W1 (B) A slow worker start switches Shadow 24 off for the whole day.
- research/audits/doc210/live_bridge.py 330: the engine allows 12 s from launch to the first heartbeat.
  The worker beats only after importing apex.engine_main (live_worker.py 146, 155).
- 13 real starts tonight: first heartbeat after 5.1 to 29.2 s wall (4.6 to 16.2 s CPU). 3 of 13 took over
  12 s (29.2, 23.6, 14.5); 3 more over 10 s. Of 7.4 s of imports, 5.5 s is SciPy via apex.engine.quantview.
- Proof of the result: `drive.py --race --suspend 6` (worker held back 6 s, engine stepping from launch):
  engine log "SHADOW 24 stopped comparing: Worker heartbeat missing" at 12.71 s, fault 6, worker exit 1,
  report on disk "Interrupted". No retry (result_race_slow.json).
- Owner sees: that log line and an Interrupted page from 09:00; no comparison that day. Live account untouched.
- Fix (fix2_live_bridge_after_step.txt): 90 s for the first heartbeat, and send no frame before it.
  On a patched copy: worker held 14 s, first heartbeat at 15.7 s, no fault, 41 frames sent and taken.
  Two companion lines: the test fixture (fix2_test_fixture.txt) and a heartbeat wait in check_bridge.py
  (fix2_check_bridge.txt); without them 3 tests and check_bridge fail on `link.seq == 1`.

W2 (B) One file lock longer than 75 ms kills the worker; the page stays on a stale "Tracking".
- live_worker.py 32-42: its own `_write` tries os.replace 6 times in 75 ms, then raises.
  The owner's rule is apex/fsutil.replace (3 s budget). fsutil.py itself records 1,726 refused swaps of one
  dashboard file on 12 Nov and locks of over a second. The worker swaps two files every 5 s.
- Proof: `drive.py --frames 20 --lock 0.6` (an ordinary reader holds comparison.json 0.66 s across a save):
  worker exit 1 with PermissionError WinError 5, engine log "SHADOW 24 stopped comparing: Comparison
  service exited", status left on disk "Tracking", comparison.json.tmp left behind (result_lock1.json).
- Fix (fix1_live_worker_write.txt): use fsutil.replace, must=False. Same test on the patched copy: worker
  survives, normal close, no .tmp left (result_lock_fixed.json).

W3 (C) Every worker start leaves data/shadow24/state/<session>/ behind: copies of bench.json (114,868 bytes)
and expiry_switch.json (8,042 bytes) and three empty folders. 13 starts left 13 folders. Nothing removes them.
Fix (fix3_live_worker_tidy.txt): remove the folder when serve() ends. Tested on the copy.
W4 (C) live_worker.py line 3: `from datetime import datetime` is never used.
All fixes together on the copy (fixcopy/): ChatGPT's verify says "Ran 76 tests ... OK", check_bridge says
"One sample. 24 pairs. All 24 controls matched." (verify_fixcopy.log). Nothing in the project was changed.

## 1. What the worker writes
Proof: an audit hook inside the real worker (hook/sitecustomize.py, logs audit_hook1.*, audit_busy1.*)
and a listing of data/ and logs/ (37,977 files: names, sizes, times) before and after.
| What | Where | Live or private |
|---|---|---|
| comparison.json, comparison.html (+ .tmp), every 5 s and on a close | data/shadow24_<port>/<day>/<session>/ | private |
| decisions.jsonl, trades.jsonl, worker_error.txt | same folder | private |
| current.txt (pointer) | data/shadow24_<port>/ | private |
| its own settings folder: paper/, logs/, learning/ + two copied files | data/shadow24_<port>/state/<session>/ | private |
| shared memory | one mapping, the engine's ring wnsm_<random>, 83,890,176 bytes | private to the pair |
| instruments.json, day state, paper ledgers, trade CSV, forecast ledger, engine.log, tapes | not opened at all | - |
- Read only, from the live folder: data/learning/bench.json and expiry_switch.json (copied once at start),
  data/learning/day_levels.json (4 reads). config.py's mkdir on the existing data/ticks and secrets: no change.
- Listing at 03:12 against the listing after all runs and my clean-up: 0 lines differ. The live folder
  (data/shadow24, port 8780) did not exist tonight; I never used port 8780.

## 2. Load (real worker)
| Run | CPU ms a frame | Note |
|---|---:|---|
| 400 frames at 10 a second, machine 17 % busy (plain2) | 7.1 | 7 % of one logical CPU, peak backlog 1 frame |
| 600 frames at 10 a second, machine 95-100 % busy (plain1) | 12.2 | peak backlog 39 frames = 3.9 s behind |
| 3,000 frames as fast as it takes them (flood2) | 9.0 | 77 frames a wall second |
| burst of 150 frames (plain1, plain2) | 6.8, 5.5 | 138 and 175 frames a wall second |
| 300 frames, every pool member proposing on every frame (busy1, artificial worst case) | 43.1 | 5.8 MB of decisions.jsonl in 30 s |
- Start-up costs 4.6 to 16.2 s of CPU once. Building the session on the first frame: 0.2 to 0.3 s CPU.
- Resident memory: 78 MB after imports, 206 to 216 MB after the first frame, flat at 251.5 MB from
  frame 750 to frame 3,000. Plus the 80 MB ring. Machine has 15.7 GB, 7.0 GB free at 03:52.
- It keeps up with 10 frames a second whenever it gets a CPU (capacity about 14 times the live rate on
  quiet frames, 2.3 times on the artificial worst case).
- When it does not (stall1: worker held 18 s while frames kept coming): the engine stopped comparing at
  11.2 s with 112 frames queued, "Worker heartbeat missing", fault 6. The 12 s heartbeat limit comes before
  the 16 s ring. The worker then worked through the queue, wrote "Interrupted" and left (exit 1); ring released.
  The engine is never blocked; the comparison stays off until the engine is restarted, as docs/211 says.
- For the bridge auditor (wall-clock, not my subject): on my frames the sender took 0.38 to 0.64 ms median
  and 2.5 to 2.9 ms at most per step. docs/213 gives 0.49 ms median under load. 46 of 170 books are tracked.

## 3. Priority, idle, clock, engine death
- Priority class BELOW_NORMAL (16384) with `py -3.13` and with .venv (the real interpreter under the shim too).
  Thread limits 1/1/1 are in its environment. One Python thread; 7 OS threads at start, 4 later. All 16 CPUs
  allowed, normal disk priority. The live priority boost in host_perf is not applied to it.
- Idle 15 to 20 s: 0.09, 0.19 and 0.42 s CPU (0.5 to 2.1 % of one CPU), 0 disk writes. No busy wait.
  With no frames the report file is not rewritten, so the page goes stale.
- Frames stamped 08:50 and 15:45 are worked like any other; the report says "Outside market hours.
  Market coverage is unverified." Close after 15:40 with nothing open: "Closed".
- Engine killed: the worker left by itself after 1.7 s (py -3.13) and 1.0 s (.venv, shim gone too), wrote
  "Interrupted: Live engine stopped without a final marker". No orphan, no ring held (14 rings checked).

## 4. Can results reach the live account
- Separate process, no live file written (section 1), no live shared memory opened. The engine reads nothing
  from data/shadow24 (grep: only gateway.py serves the page).
- feedback_check.py, five books: a private fill made 0 forecast-link calls, changed no fire counter, did not
  touch the weather object or the baseline book. The same fill with the baseline's own context made 1 link
  call (both forecast books), changed fires (both spot books) and touched weather 388 times, so the test can see a leak.
- 52 of ChatGPT's fill, exit and ledger tests under the audit hook: one temp file in Temp, nothing in data/ or logs/.

## 5. Rules and money (rules_fees_check.py)
- T, R, D: 17 cases worked by hand from docs/210 section 2 all match; 14 / 6 / 4 books.
- Unknown input: 4 cases give "unknown"; veto() answers False for both evidence classes (6 cases).
- Fees once: 975 units 100 to 110 gives fees 297.09, net 9,452.91, by hand and in the ledger. An account trade
  keeps its own net -1,251.49 and fees 276.49.

## ChatGPT's own checks (APEX_PORT 9488; both set 18781 inside and use a temp folder)
- verify --parallel-accounts: "Ran 76 tests in 12.656s / OK / Offline startup only. 171 originals, 24 private,
  0 steps. Parallel accounts requested = True." exit 0, about 40 s wall. Plain verify: the same with
  "11.084s", "166 originals" and "Parallel accounts requested = False." exit 0.

## Not checked
- CPU a frame with open positions and real signals; whether the 24 controls match the originals on real fills.
- Ring full (fault 1) with the real worker; only the heartbeat path was reproduced.
- Start-up at a real 09:00 launch, and with a cold file cache after a boot; a full idle minute (15-20 s run).
- A backward clock step (live_session.py 142-143 stops the worker) and a laptop sleep longer than 12 s.
- Process number reuse after the engine dies (live_worker.py 17-29 reopens by number every second).
- A lock on the .tmp file itself (write_bytes is unguarded before and after the W2 fix).
- The page text and the gateway route; live_evidence's 250 ms sampling beyond ChatGPT's tests.

## Clean-up
data/shadow24_9488 (made by my runs only: 17 sessions, 7.8 MB at most) removed; data/ and logs/ match the
03:12 listing. No process of mine left. My folder keeps the harness, logs, results and the patched copy.
