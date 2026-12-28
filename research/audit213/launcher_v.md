# Audit 213 · launcher_v (check of the four launcher findings)

Started 03:48 IST, handed in 04:10. Proof files: `research/audit213/launcher_v/`. Nothing outside that folder was changed.
Every process I started is stopped (checked 04:05: none left). No replay, no login, no network request, no full suite.

| id | verdict | fix |
|---|---|---|
| L1 | CONFIRMED | right direction, not complete |
| L2 | UNSURE: the filter fault is real, it did not show at start timing in 8 of 8 tries | safe to make |
| L3 | CONFIRMED as a state; older than ChatGPT's work; no code | owner presses Sync now |
| L4 | CONFIRMED (C) | partial |

## L1 CONFIRMED · the handoff's start runs on packages no live session has used
- `.venv` was born on 28 Dec at 02:03:45 (stat). docs/211 line 13 says "This checkout had no `.venv`". docs/197 line 31 told ChatGPT "Do not install packages."
- `ApexOptions.cmd` runs every command with `.venv\Scripts\python.exe`. docs/212 lines 14-15, docs/213 line 123 and README lines 20-21 send the owner there.
- My own list (`pk.py` under each Python, `pkcmp.out`): 45 packages in `.venv`; same version 9; other version 35; only in `.venv` 1 (opentelemetry-api). numpy 2.5.5 / 2.4.3, pandas 3.1.2 / 3.0.1, scipy 1.18.1 / 1.17.1, scikit-learn 1.10.0 / 1.9.1, python-engineio 4.15.3 / 4.14.0, websockets 17.4 / 16.0, uvicorn 0.58.0 / 0.49.0, fastapi 0.168.4 / 0.136.3. `.venv` matches its 44 pins; the system Python matches 9 of them.
- System Python 3.13: no package folder changed since 26 Dec 10:20 (system and user). It meets every line of requirements.txt, orjson and psutil included.
- Saved Forecast Lab model (`brain.out`): the system Python loads it with 0 warnings; `.venv` gives 14 warnings of two kinds (saved by scikit-learn 1.9.1, read by 1.10.0).
- Not shown by me either: a wrong trade or a crash under `.venv`. Not tried: a model saved under `.venv` and read back by the system Python.
- The fix (docs only, start with `py -3.13`) is the smallest that removes the cause and touches no trade. It is not complete:
  - docs/212 line 10 stays wrong after the edit. It says "run the two commands below" and "A failed preflight prevents startup". Typed as three commands, a NO-GO does not stop `live`. Write the third command as `if ($LASTEXITCODE -eq 0) { py -3.13 run_apex.py live }`, or say "do not start after NO-GO".
  - README lines 20-21 and 47 still name the `.venv` route.
  - After `session`, and on GO, the program prints "python run_apex.py preflight / live" (run_apex.py:794, 1189, 1261). `python` on this laptop is 3.15.1 without numpy (I ran it: ModuleNotFoundError). That wording is older than ChatGPT's work (it is in HEAD).

## L3 CONFIRMED as a state · the laptop clock is not synchronised
- My own local query at 04:00:56: "Leap Indicator: 3(not synchronized)", "Stratum: 0", "Last Successful Sync Time: unspecified", "Source: Local CMOS Clock". The time service is running, start type Manual.
- I did not measure the error. It needs a time server and nothing may leave this machine. "2.0 s slow" is docs/212's figure only.
- `laptop_note` (run_apex.py:711-724) only prints. It is called at 1041 (preflight) and 1363 (live). It never stops a start. Read.
- Not ChatGPT's making and not a code fault. docs/190 line 61: on 24 Dec the clock was 1.9 s slow, "No live trade affected". The two display helpers allow 5 s since 25 Dec (apex/breadth_live.py:23, apex/dashboard_anchors.py:26). docs/196 line 182, docs/212 line 9 and docs/213 line 123 already tell the owner to press Sync now.
- Fix: owner action, correct. Nothing for the coordinator to mend. Put it first in the morning note; the start must print "[PASS] Laptop clock".

## L2 UNSURE · the warning's filter does not leave out the system's own worker; at start timing it did not show
- Proven (`direct.out`): a process started exactly as live_bridge.py:306-309 starts the worker (a stand-in that only sleeps), alive before the list is read. The real `run_apex.busy_python` (real PowerShell query) lists it and the real filter of line 482 counts it: 1 line under "Stop them before the open" on the system Python, 2 lines under `.venv`.
- Not reproduced (`race_system.out`, `race_venv.out`, `race_markers.out`): children started in the supervisor's order with its priority flags. The stand-in engine does the engine's real imports and the bridge's, then starts the worker. It builds no Engine, so it is quicker than the real one. 8 runs (5 system, 3 `.venv`): the query returned at 2.7 to 6.7 s; the worker started at 6.9 to 11.9 s; 3.6 to 6.4 s too late every time. Worker lines in the warning: 0 of 8.
- Marker processes show the list is taken 0.2 to 0.6 s before the query returns.
- Real mornings (supervisor.log, engine.log, 10 starts from 14 to 24 Dec): the engine's "starting in live mode" line is in the same second as the supervisor's first line 6 times, one second later 4 times, never earlier. The worker is now started just before that line (engine_main.py:4389, then run()).
- So at a real start the worker appears within about a second of the moment the list is taken, and on those numbers usually after it. Tonight other audits loaded the laptop and it was seconds after. Missing: a real start on a quiet machine. If it shows, no trade changes; the owner is told to stop the comparison worker.
- The fix on a copy (`direct.py`): the old text is in run_apex.py exactly once; with the new line the worker is gone from the warning on both Pythons; the three cases of tests/test_live_path_15nov.py:190-210 still hold; another research job (`doc210.diagnose_handoff`) is still listed. It changes no trade.
- It also hides any other `live_worker`, such as a worker test on another port. At 04:03 the list held one more line that was not mine and left with the fix; I did not see its command line and it was gone at 04:05. `data/shadow24_9488/` was last written at 04:08.

## L4 CONFIRMED (C) · several start instructions, one stale comment
- Read: docs/211:13 `py -3.13 run_apex.py live`; docs/212:14-15, docs/213:123, README:20-21 `.\ApexOptions.cmd session` / `start`; run_apex.py:580 always `py -3.13 run_apex.py session`. Line 580 is not ChatGPT's (same text in research/ui30/build/before_py/run_apex.py:577).
- A fourth wording the auditor did not name: "python run_apex.py ..." at run_apex.py:794, 1189, 1261 (see L1).
- requirements.txt line 4 calls psutil a tool for the shadow worker and offline tests. It is imported at a live start: apex/host_perf.py:31, called at apex/feed_breeze.py:1068 and apex/engine_main.py:4381, and in preflight at run_apex.py:1046. Read.
- Fix: the comment change is harmless (no test names that text). "One start instruction" is reached only if README and docs/212 line 10 are changed too.

## For the coordinator
- My first run of the rig failed on my own import path (stand-in engine could not import apex). Mended; all numbers above are from the reruns.
- Before 09:00 check that no `doc210.live_worker` process and no `data/shadow24_<port>/` folder of an audit's worker test is left. `data/shadow24_9488/` is not mine and was still being written at 04:08.
