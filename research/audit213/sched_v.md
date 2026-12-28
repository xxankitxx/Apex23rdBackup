# sched_v: check of the "sched" findings (28 Dec 2026, 03:57 to 04:04)

My own scripts, port 9499, both Pythons, in research/audit213/sched_v/. Nothing outside the folder was written.
No broker connection, no replay. My processes have ended.

- sched-1 CONFIRMED, small. v1.cmd: `set X=0 && ...` stores '0 '. Thread level stays 2, the engine's Shadow 24
  condition stays True, the preflight NOTE and gateway conditions stay False. `set "X=0"` works, and so does X=0 with
  nothing after the 0. Fix is right; I would call it C, it needs one particular way of typing.
- sched-2 CONFIRMED as a fact, no failure shown. 44 common packages, 35 differ. My inputs: ewm and rolling std
  identical; rolling corr differs by 2e-10, polyfit degree 1 by 1e-10 (relative). The two engine lines named only feed
  the dashboard's indicator readings. "A trade difference is possible" is not shown. Fix is advice only.
- sched-3 CONFIRMED. fence/: writing shadow24_9499 under the data folder makes a passing test end in the conftest
  error; git does not ignore the path. data/shadow24_9488 is already gone. The .gitignore line leaves data/shadow24/
  tracked. It cures the commit half only; the fence half needs private APEX_DATA.
- sched-4 CONFIRMED only with psutil missing, which is not so today. v4.py: .venv goes NORMAL -> NORMAL, thread 0;
  with the proposed block NORMAL -> ABOVE_NORMAL, thread 2. Preflight also warns, so the two log lines are not the
  only sign. Optional.
- sched-5 CONFIRMED as untidy. v5b.py: with FEED_SYNC_DISPATCH False the engine stays at level 0 with no line.
  But docs/213 line 35 states that link as intended (both loops or neither). Do not take the engine_main half.
  The feed half works in live, replay and check (v5.py), but wraps the loop in the other modes for no gain.
- sched-6 CONFIRMED. check_priority.py line 49 replaces the whole read method. v5.py ran the real method through
  the wrap in both Pythons: 1,000 messages in order, one thread, level 2, 10 of 10 PINGs answered, clean end on a drop.
  No feed defect.

Extra: data/forecast_lab/brain.joblib was saved by scikit-learn 1.9.1. Loading it in .venv (1.10.0) gives
InconsistentVersionWarning. It loads, and v2c.py compares its forecasts on 200 made-up inputs : identical (difference 0). No fault, only a warning.
