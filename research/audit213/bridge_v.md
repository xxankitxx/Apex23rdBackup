# bridge_v: checks on the seven "bridge" findings (28 Dec, 03:57 to 04:12)

Real worker and in-process runs on port 9497, private folders under bridge_v/run. Scripts v1_worker.py, v2_paths.py,
v3_cost.py, v7_page.py. My own patched copy with fixes 1, 3, 5, 6 together is bridge_v/copy. Wall-clock times were taken
with other agents running.

| id | verdict | fix |
|---|---|---|
| bridge-1 | CONFIRMED | good, with its two companion edits |
| bridge-2 | CONFIRMED | SLOTS = 256 is wrong: breaks a test, does not help a stall |
| bridge-3 | CONFIRMED | good, partial benefit |
| bridge-4 | CONFIRMED in part | optional move is sound; "2 to 13 times" not reproduced |
| bridge-5 | CONFIRMED | good |
| bridge-6 | CONFIRMED (by code and a stub process) | good |
| bridge-7 | CONFIRMED | good, not run |

1. No beat at 12.5 s gives "Worker heartbeat missing" (v2). Real worker held for 13 s: stopped at 12.2 s, 110 frames sent,
   none read. An undisturbed start took 10.7 s to the first beat; another took 18 s after release. On the patched copy the
   same held start beat at 31.5 s, then sent 105 and read 105, status Stopped. 19 tests pass on the copy, check_bridge passes.
2. Worker held for 14 s while tracking: stopped after 12 s, still stopped after release. The 161st unread frame stops it, and
   it stays stopped after the reader catches up. The worker allowed only 20 % of the time still kept up (1,481 of 1,481),
   so "any heavy job" is too strong. SLOTS = 256 fails test_invalid_slot_never_acknowledged (a byte cannot hold 256), and
   the 12 s heartbeat rule fires before 160 slots (16 s) fill in a full stall. Leave the code alone.
3. 22 Dec, 832 real trades: 596,918 + 204,800 bytes against 524,264, "ValueError in send:234", also with the real worker.
   On the copy with 1 MiB slots and the real worker: 125 sent, 125 read. The report then says "Started with earlier
   positions or trades. Full-day results are incomplete" and 21 of 24 pairs are blocked: the original's ledger with
   "Order 1: missing entry frame" (net.py 69-70), the changed side with "Unfiltered control differed from original".
   So the fix brings back the stream, not usable results, for every pair that had already traded.
4. My cost: 0.06 to 0.11 ms median CPU warm, 0.18 to 0.23 ms cold (p99 0.9 ms), without forecast rows. The work is real
   and `_loop_stat` runs before it, so the tick-time line leaves it out. The size is about 1 to 2 times the document.
   Moving the block changes only what loop_ms counts. It is not needed for safety.
5. The traceback came to the console in my stall run. On the copy it is one line, exit code 1, worker_error.txt kept.
6. A process that does not die in 2 s makes close() raise. The ring is still released. The copy logs one line instead.
   A held worker under .venv: closed in 7.0 s, no Python left behind.
7. APEX_SHADOW24=0 gives the "No current report yet. Checking every 10 seconds" page.

Nothing here changes what an account buys or sells. No Python process of mine is left. Nothing written outside my folder
(check_bridge used a temporary folder it removes itself).

New: after any restart during the day, a pair whose original had already closed a trade stays unusable to the close,
even when the first frame fits. The stale trades have no entry frame. By design, but docs do not say it plainly.
