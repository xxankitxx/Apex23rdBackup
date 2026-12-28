# Audit 213 · launcher (starting the system on Windows, 28 Dec)

Handed in 03:50 IST. Proof files are in `research/audit213/launcher/`. Nothing outside that folder was changed by this audit.
No grade A fault found in the start. Four findings, none changes a trade.

## Findings (worst first)

### L1 (B) The handoff sends the owner to a start that runs on a package set no live session has used
- `py -3.13 run_apex.py live` (every session so far; docs/211 line 13; the supervisor's own line at run_apex.py:580) runs on the system Python 3.13: 130 packages, none changed since Saturday (folder dates checked).
- `.\ApexOptions.cmd start` (docs/212 lines 13-16, docs/213 line 123, README "Each trading day") runs on `.venv`, made by ChatGPT on 28 Dec 02:03 with `ApexOptions.cmd setup`: a `pip install` of 44 packages from the internet, 13,224 files, 388 MB. The owner's rule "no package installs without asking" was broken. Two requirement lines were added (orjson, psutil); both were already in the system Python. Nothing was installed into the system Python 3.13, Python 3.15 or the user folder; the pip cache holds 73 new files.
- 35 of the 45 `.venv` packages are at another version than the system Python (`pkgdiff.out`): numpy 2.5.5 / 2.4.3, pandas 3.1.2 / 3.0.1, scipy 1.18.1 / 1.17.1, scikit-learn 1.10.0 / 1.9.1, python-engineio 4.15.3 / 4.14.0, python-socketio 5.20.0 / 5.17.0, websockets 17.4 / 16.0, uvicorn 0.58.0 / 0.49.0, fastapi 0.168.4 / 0.136.3, starlette 1.11.2 / 1.3.1, requests 2.34.2 / 2.32.5. One package is only in `.venv` (opentelemetry-api).
- Shown: under `.venv` the Forecast Lab's saved model (fitted nightly by scikit-learn 1.9.1) loads with two `InconsistentVersionWarning` lines. Its numbers are the same: 4,200 values compared, largest difference 0.0 (`brain_probe.py`).
- Not shown: any wrong trade or crash under `.venv`. Every offline check I could run passes on both (list below).
- Smallest fix, no code: start today as on every day before, `py -3.13 run_apex.py session`, then `py -3.13 run_apex.py preflight`, then `py -3.13 run_apex.py live`. Whether `.venv` stays is the owner's decision.

### L2 (B) The start can warn the owner to stop the system's own comparison worker
- run_apex.py:207-208 and 482: the heavy-jobs warning lists every other Python process whose command line holds "research". The Shadow 24 worker is started by the engine as `-m research.audits.doc210.live_worker` (research/audits/doc210/live_bridge.py:306-309).
- `busy_probe.py`: with the worker in the list the real filter counts 1 heavy job (2 under `.venv`) and would print "Stop them before the open" with the worker's line.
- Whether it shows is a race: the process list is read a few seconds after the engine is started (5.8 s tonight), and on 22, 23, 24 Dec the engine's "starting" line and the supervisor's first line share the same second.
- Fix, run_apex.py:207-208. Old: `if pid not in own_pids and pid != os.getpid() and "run_apex" not in cmd]`. New: `if pid not in own_pids and pid != os.getpid() and "run_apex" not in cmd and "doc210.live_worker" not in cmd]`.

### L3 (B) The laptop clock is still not synchronised
- 03:30: `w32tm /query /status` says "Leap Indicator: 3(not synchronized)", "Last Successful Sync Time: unspecified", "Source: Local CMOS Clock". docs/212 measured it 2.0 s slow. The start only warns (run_apex.py:711-724).
- On 24 Dec a clock 1.9 s slow had four prices in five thrown away on two display helpers (mended 25 Dec). The start's own warning says a larger error can stop trades from filling.
- Fix, no code: before 09:00, Windows Settings, Time & language, Date & time, Sync now. The start must then print "[PASS] Laptop clock".

### L4 (C) Three different start instructions
- docs/211 line 13 says `py -3.13 run_apex.py live`; docs/212, 213 and README say `.\ApexOptions.cmd session` and `start`; run_apex.py:579-581 always says `py -3.13 run_apex.py session`, also when started through ApexOptions.cmd (lines 792-794 and 1186-1189 do look at APEX_WINDOWS_LAUNCHER).
- requirements.txt line 4 calls psutil a tool for "shadow worker process checks and offline decision parity tests"; it is now also imported by the live feed and engine at start (apex/host_perf.py:31, inside a try) and by preflight (run_apex.py:1046).
- Fix: one start instruction in the docs (see L1).

## Checked and fine (each has a proof file)
- Credentials look on the real tree: **119.8 s**, 23,508 files, 1.48 GB of text, no file reported. `.venv`: 4 small files read, `Lib/site-packages` skipped. 60 % of the text is research/ui30/break (390 MB) and graphify-out (476 MB). Measured while other audits loaded the laptop (`scan_timing_venv.json`).
- `.\ApexOptions.cmd check` (.venv): "Installation OK", exit 0, 3 min 30 s. `py -3.13 run_apex.py check`: "Installation OK", exit 0, 3 min 3 s. `pip check` in `.venv`: no broken requirements.
- All 17 third-party modules imported anywhere in apex/, run_apex.py and research/audits/doc210 are found by both Pythons (`imports_*.out`).
- The checks `live` makes before it starts anything pass on both Pythons: live policy, config self-check with the pair account, dashboard files (`live_gates_*.out`).
- Claude's 25 Dec change is intact: SCAN_NOTICE (run_apex.py:815), KEYWORDS (821), KEY_ODD (823), credential_hits (826-846), the notice before both looks (1121, 1138). Since the 25 Dec copy ChatGPT added only: line 443-445 (APEX_SHADOW24_AFTER), one dashboard file name (961), two preflight blocks (1044-1071, warnings only when online).
- Tests, system Python, APEX_PORT 9483: test_scan_speed_25dec 4 passed; test_wp6 16 passed 1 xfailed; test_install 17 passed (`tests_system.out`); test_companions_13dec 21 passed; test_ops_10nov 10 passed; test_slow_clock_25dec 11 passed (`tests_system2.out`). None of these files was changed by ChatGPT. The first run of two of them ended with the fence error "the test session touched the LIVE data tree": another audit's worker test was writing data/shadow24_9488 at that moment; the rerun was clean.
- A child started through `.venv\Scripts\python.exe` is two processes (a redirector, then the real interpreter). Ctrl+C: both live on, as the engine and feed need. `terminate()`: both die, so a hung engine or the gateway is really stopped. A stdin pipe (indicator worker, stock-candle feed) reaches the real interpreter and it sees the end of the pipe (`ctrlc_*.json`, `pipe_probe.out`).
- Priority: through `.venv` the real feed and engine start at NORMAL; `host_perf.ensure_live_priority` raises them to ABOVE_NORMAL. Thread +2 is set and put back; gateway and worker untouched. Passes on both Pythons, 10,000 test messages in order on each (`check_priority_both.out`).
- The paper-only request guard blocks an order-like POST under both versions of `requests` (`guard_probe.out`).
- The dashboard's web stack (FastAPI, uvicorn with wsproto) serves a page and 200 websocket messages in order on port 9483 under both Pythons, with a stand-in app (`ws_probe.out`).
- Importing the engine, feed and gateway takes 5.6 to 10.2 s under `.venv` and 9.5 to 14.4 s under the system Python (`import_time.out`).
- The engine's warm-restart file of 24 Dec reads the same under both Pythons, and each reads what the other re-wrote (`warm_probe.out`). Only 9 text files are opened without a named encoding, all plain JSON, so PYTHONUTF8=1 (set only by ApexOptions.cmd) changes nothing (`enc_probe.out`).
- Closing: close 15:45, the launcher ends by itself at 15:50:00 when the engine is alive and its heartbeat is at most 10 s old; apex/companions.py unchanged since 13 Dec.
- ApexOptions.cmd is unchanged since 22 Dec: `start` reads only the exit code of `preflight`, then runs `live`. No argument or a wrong word prints the usage.
- Port 8780 is free now; no program of ChatGPT holds it. The shadow worker opens no port and not the main shared memory. By its code it looks at the engine's process handle every second and ends when the engine is gone (read, not run by me). The feed's exit code 3 ("login refused") comes back unchanged through `.venv` (`exitcode_probe.out`).
- The graph tool honours .gitignore, and `/.venv/` is in it.

## Not checked
- Online preflight, broker login, `session`, a live start, sim, replay, acceptance, learn (forbidden or they write under data/).
- Whether an online preflight passes with a fresh session. A NO-GO stops `ApexOptions.cmd start`; it does not stop `py -3.13 run_apex.py live`.
- pandas 3.1.2 against 3.0.1 on the indicator panels (no pytest in `.venv`).
- "Terminate batch job (Y/N)?" after Ctrl+C when started through ApexOptions.cmd (needs a real console).

## For the coordinator
- Run `py -3.13 -B research/audit213/launcher/time_scan.py` once more after all mending: it must print `leak files: []`. A credential-shaped string in any new file makes preflight NO-GO.
- `data/shadow24_9488/` (62 files, 7.8 MB) was made from 03:19 inside the live data folder by another audit's worker test (port 9488). It is not ChatGPT's and not mine. `data/shadow24_<port>/` is not in .gitignore; `.venv` is.
- Outside my area: Shadow 24 is ON by default at a live start (apex/engine_main.py:4386, hand-off on the engine thread after every step at 4257). `APEX_SHADOW24=0` before the start turns it off.
