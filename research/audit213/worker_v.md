# Audit 213, verifier "worker_v" (28 Dec, 04:11 to 04:17, port 9498)

All four findings CONFIRMED. None touches what an account buys or sells.
W2 and W1 need a note each before the fix goes in. Own harness: worker_v/v.py (real worker, own data folder), results worker_v/r_*.json.
The patched copy was removed afterwards. Rebuild: copy research/audits (and worker/fixcopy/data) into worker_v/copy, run patch.py.

## W1 CONFIRMED, fix ok
- Worker held 14 s, engine stepping from launch: stopped at 12.13 s, "Worker heartbeat missing", 120 frames sent, worker exit 1, page Interrupted.
- Held 8 s (first beat 9.29 s): no fault.
- How likely: on the quiet machine at 04:12 a start needed only 1.1 to 1.9 s CPU, first beat after 1.3 to 2.0 s.
  The auditor's 4.6 to 16.2 s came from a loaded machine. So a cold or loaded 09:00 start is the risk, not every start.
  The engine checks only after its first completed step, so its own slow start also gives the worker time.
- Fix, held 14 s: first beat 15.4 s, no fault, 60 frames sent and taken.
- Skipping frames before the beat is needed: 160 slots at 10 a second fill in 16 s, so a longer limit alone would end in "buffer full".
- Side effect (mid.py): on a start in market hours, a request or trade made while the worker loads now marks the first frame
  "restored" (original: False, fixed: True). The page then says full-day results are incomplete. Honest. A 09:00 start is not affected.
- Without the companion edits: 3 of 76 tests and check_bridge fail. With them: 76 OK, check_bridge OK.
- diagnose_handoff.py also calls after_step, but waits for the heartbeat first, so it is not broken by this (read, not run).

## W2 CONFIRMED, fix ok with one change
- comparison.json held open 0.6 s across a save: worker exit 1, WinError 5, report left at "Tracking", .tmp left.
- current.txt held open 1 s at the start: worker exit 1 before its first heartbeat.
- Fix: survives 0.6 s and 4 s on comparison.json, and 1 s on current.txt.
- Gap in the fix: must=False also covers current.txt. Held 6 s, the pointer write is refused silently and the worker then stops with
  the wrong reason, "Superseded by a new engine session". Use must=True for the pointer (it is written once, never "at the next save"):
  def _write(path, data, must=False) ... must=must, and _write(self.current, self.owner, must=True) in Archive.__init__.
- The last save at close is also not rewritten if refused for the full 3 s. The page would then stay at "Tracking". Rare, accept.

## W3 CONFIRMED, fix ok
- Every start left state/<session>/learning/bench.json (114,868 bytes) and expiry_switch.json (8,042 bytes).
  data/shadow24 is not in .gitignore, so they would go into commits.
- With the fix no state files are left. The folder name is a fresh uuid, so only the worker's own folder goes.
  A worker that is terminated or killed still leaves its folder.

## W4 CONFIRMED, fix ok
- "datetime" appears once in live_worker.py, the import on line 3. The tests and the worker run without it.

## Clean-up
Every run was pointed at worker_v/ for its data (removed since). No data/shadow24* folder exists. No python process was left. I did not compare a full listing of data/ and logs/.
