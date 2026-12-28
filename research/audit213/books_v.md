# Audit 213 - verifier of "books" (key "books_v") - 28 Dec 2026, 03:47-04:06 IST

My scripts and raw output: research/audit213/books_v/ (f1_switch.py, f12.py, f3_counts.py, gen/, tmp/). Port 9521.
I wrote nothing outside that folder. Every process I started has ended (checked 04:01). No finding was refuted.

## Verdicts

books-F1 CONFIRMED. Shadow 24 is ON by default in the live engine.
- f1_switch.py, both Pythons (py -3.13 and .venv): nothing set, live mode, the gate of engine_main.py:4386 reads True.
- New, born ON: git HEAD has 0 lines with "shadow24" in engine_main.py, run_apex.py, gateway.py.
- f12.py cost (170 real books, 16 pool accounts, 512-row table): each step copies 204,800 bytes of quotes plus about
  3 KB of book news (203 KB). On the caller's thread, 2,999 sends: middle 0.22 ms, 99th 1.02, worst 2.51 ms.
  With nobody reading: middle 0.69, worst 1.64 ms. Same size as the auditor's 0.54 / 1.41 / 3.88.
- Companion while tracking flat books: 6.9 ms of processor a frame = 6.8 % of one processor, 206 MB.
- engine_main.py against the 26 Dec 13:36 replay copy: only 889-895, 1359, 2925, 4215, 4253-4260, 4379-4381,
  4384-4405 differ. The handoff reads only; no account can buy or sell differently by rule.
- Not knowable from files: whether the owner ordered it in ChatGPT's own session. Docs 210-213 cite no instruction.
- Fix OK. Each old text occurs once (lines 4386, 1054, 238). Unset then means off, "1" means on. No file in tests/
  names the switch or the preflight words. The gateway line is optional: the page already says "unavailable" when
  no comparison started (run_apex.py:445). If it is changed, check_bridge.py needs APEX_SHADOW24="1" or it stops
  with "No complete live comparison page". Then stale: README.md:27, docs/211 lines 7 and 57, docs/212 line 11,
  research/ui30/STATE.md:163. No edit at all also works: APEX_SHADOW24=0 (child_env copies it; not a live override).

books-F2 CONFIRMED. Dropped for the day when the companion is slow to start. No retry.
- f12.py: the real Link and the real companion; my "engine" calls after_step ten times a second from 4 s.
  First heartbeat: 6.2 s (machine 22 % busy, kept), 11.4 s (46 %, kept), 35.2 s (96 % busy from other jobs, no load
  of mine): DROPPED at 12.5 s, "SHADOW 24 stopped comparing: Worker heartbeat missing".
  18.7 s with 12 busy processes of mine: dropped at 12.4 s. Same companion started 9 s late: dropped at 12.2 s.
- No retry: after the heartbeat arrived, 30 more after_step calls sent 0 frames; paused stayed True.
- The companion then ends with code 1 and prints a Python traceback into the console it shares with the engine.
- Quiet machine passes, busy machine fails. Trading is not touched.
- Fix: off through F1 is OK. The other route is not: with the longer first allowance the buffer still fills. I sent
  with nobody reading: 160 frames taken, the 161st stops with "Comparison buffer full" (16 s). "SLOTS must grow"
  cannot cover 90 s: live_bridge.py:27 allows 256 at most (25.6 s, 128 MB). Only "send nothing before the first
  heartbeat" would do; frames before it are then not compared.

books-F3 CONFIRMED (wording). f3_counts.py on ChatGPT's tables:
- 171 books x 6 rules = 1,026 tries; verdicts 96 / 50 / 24 / 1. The 24 kept equal rules.py PROFILES.
- Net money of the 24: above zero in the first days 16, in the later days 2, overall 15, in both 0. 22 lost later.
- docs/207 line 20: chosen on the first 22 dates, re-checked on the other 21-23. Line 3 calls the later dates
  "a chronological check, not untouched data".
- c20_9x: replay copy "2026-10-17", production "2026-11-21" (lines 122, 211); git diff HEAD is empty.
- "improved" is in docs/211 lines 1, 7, 27, 33 only. It is the protocol's label: better than its own original
  in both halves. It does not mean money was made.
- Fix NOT OK as written. The word change is right. The added sentence is wrong in one clause ("chosen on the same
  taped days they were tested on"). Use: "These 24 rules were chosen on the first 22 taped days and re-checked on
  the later days, which had been studied before. 22 of the 24 lost money on those later days. None has traded an
  unseen day."

books-F4 CONFIRMED. I ran mk.py and css.py into gen/ and compared.
- index.html differs at 144-145 (paragraph) and 329 (the link). style.css differs only at 287-288.
- mk.py and css.py hold 0 "shadow24". No script uses the class shadow24-link.
- Fix OK: with F1 off, delete the link and the two style lines. README.md:27 and docs/212 line 11 name the link.

books-F5 CONFIRMED. Each of my five companion runs left state/<session>/learning/bench.json (114,868 bytes) and
  expiry_switch.json (8,042 bytes) and empty logs/ and paper/, also after a clean exit (code 0).
- live_worker.py removes nothing (copyfile at 145 only). git check-ignore: data/shadow24* is not ignored.
- The proposed line, tried through a private excludes file: it ignores the state files under data/shadow24/ and
  data/shadow24_<port>/ and keeps the reports. Fix OK. The folders still pile up (123 KB a session) unless F1 is off.
- data/shadow24_9488/ is already gone (04:01). Nothing to delete there now.

books-F6 CONFIRMED. display.py:171 `.kicker{font-size:11px`, used at line 113. The page my companion run wrote
  carries it. `small` is set to 12 px, so this is the only text under 12 px there. Fix OK; no test names the size.

books-F7 CONFIRMED. check26.txt is 0 bytes (10:34:24.53), check26.py 10:34:24.28. rules.csv is of 25 Dec 05:14 and has
  0 rows "9 UNPLANNED CUT", the label the script would add. No file names check26. The whole folder is untracked.
- Fix OK. Delete check26.py too: if run, it rewrites rules.csv.

## Not done
- No live session. Whether 09:00 trips F2 depends on the load at the launch; not measurable now.
- The owner's words to ChatGPT about the comparison: not in any file I read.
- check_bridge.py, check_page.py, verify.py: not run.
