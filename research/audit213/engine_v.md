# Audit 213 · verifier engine_v · 28 Dec 03:44 to 04:05

Read-only outside research/audit213/engine_v/. My scripts and their outputs are there (v_*.py, out_*.txt). My port 19567, my data folder engine_v/wdata. Four worker starts of mine, all closed; no process of mine is left. No file outside my folder was written.

## Losing or broken first
- All ten findings hold. None changes what the account buys or sells.
- Two of the auditor's figures are wrong (E1 scale, E8 size). Two proposed mends are incomplete (E3, and the wording in E1).
- One new fault seen: the worker took 15.9 s to its first heartbeat in 1 of my 4 starts. The engine allows 12 s. In a live start that switches the comparison off for the day. The engine goes on.

## Verdicts
| id | verdict | mend ok | what I did myself |
|---|---|---|---|
| E1 | CONFIRMED | yes, with notes | condition with nothing set: starts. Real Link in my folder: second process, 78 MiB, 80 MiB shared buffer. Real `_run_loop`: 3 passes, 3 handoffs |
| E2 | CONFIRMED | yes | real `_run_loop`, stand-in handoff of 30 ms: loop_ms 0.0, 0.0, 0.0; with the block moved 30.3, 30.4, 30.7 |
| E3 | CONFIRMED | no | same looks through the 25 Dec copy and today's file: follow True then False |
| E4 | CONFIRMED | yes | `_write` on a held file, and the whole chain with a real worker |
| E5 | CONFIRMED | yes, with notes | throw-away interpreter: thread level 2 inside, 0 after, both roles |
| E6 | CONFIRMED | yes, partly | the route's own text run on stand-ins |
| E7 | CONFIRMED | yes (no code) | grep of tests/, docs/210 line 105, engine_main.py 4388 |
| E8 | CONFIRMED, wider | yes (none today) | real closed trades of 24, 23, 22, 18 Dec through the sender |
| E9 | CONFIRMED | yes | read 290-318; my four worker starts each left state/<token>/{learning,logs,paper} |
| E10 | CONFIRMED, now gone | yes | saw the process at 03:49; folder absent at 04:00 |

## Detail
**E1.** ON by default: `PAPER_ONLY True`, switch unset, comparison starts (v_e2_loop.py). Second process: `-B -m research.audits.doc210.live_worker`, below-normal class (v_e1_link.py). My timing of 1,200 sends (v_e1_e8_frames.py): p50 0.29, p95 0.91, p99 1.19, max 2.9 ms. Each pass looks at 46 books, copies 204,800 bytes of quotes and writes 3,167 bytes of text (14,244 when the Greeks refresh). It writes a book's state only when it changed, not all 46 every pass.
- Wrong figure: the auditor says the engine's pass took 1 to 7 ms at the median on 24 Dec. data/logs/engine.log, 24 Dec 09:15 to 15:30, 358 minutes: median pass 2 to 63 ms, middle 34 ms; only 65 minutes at 7 ms or less. The handoff is about 1 % of a usual pass.
- What still counts: the minute p95 was 119 ms at the middle, above the 100 ms cadence. In those passes there is no sleep left, so the handoff delays the next pass in full.
- Mend: the three one-line edits are right; each old text occurs once. Notes: run_apex.py 1055 would then print "disabled by APEX_SHADOW24=0" when the switch is only unset, reword it. research/audits/doc210/check_bridge.py 52 and 90 call the page with every APEX_ variable cleared and expect the report; that check then needs APEX_SHADOW24=1. docs/211 says ON. The link at apex/static/index.html 329 stays and leads to the fallback page. No file in tests/ names the switch.

**E2.** Mend is the smallest: eight lines moved, nothing else. Without the comparison (replays, tests) the block is skipped, so nothing changes there. `loop_ms` is read only by `_loop_stat` and the page figure (engine_main.py 4085); no rule reads it. Optional, two lines: wrap the call with `self._ph_add("shadow handoff", ...)` so a SLOW TICK line names it. Parity must be run again after it.

**E3.** research/ui30/doc195/18_work/mirror/apex/option_swings.py (25 Dec 16:21) against today's (26 Dec 13:52), v_e3_follow.py:
- next minute not traded: `follow True` then `follow False` with `miss1 'no traded volume'`.
- both lines qualify: new key `c5_alt`.
- The page needs `g.follow===true` for the pair's point (insight-levels.js 819-825, 911). Only apex/dashboard_anchors.py imports the file (observer and recorder); the engine does not.
- Mend not ready as written: tests/test_avwap202.py line 19 expects `c5_alt`, lines 23-24 expect `follow False` and `miss1 == "no traded volume"`; the revert fails them. Line 310 would go on naming "no traded volume" for a failure the old rule decides on price alone; its first branch must go too. Owner decides first.

**E4.** v_e4_lock.py: held 50 ms, written after 64 ms. Held 300 ms, PermissionError after 79 ms. v_e4_chain.py, real worker: exit code 1, engine log "SHADOW 24 stopped comparing: Comparison service exited", traceback on the console. The report on disk still said "Starting", not "Interrupted": the save in the error path hit the same lock.
- Mend tested: held 300 ms and 1.5 s, written. Held 3.5 s, still PermissionError after 2.9 s. apex/fsutil.py imports only os and time, so it cannot load apex.config before the worker redirects its data folder. Stronger if wanted: `must=False` for the two report files, they are rewritten every 5 s.

**E5.** v_e5_prio.py: no launch mode, untouched. Live and above-normal, switch unset: level 2 inside, 0 after, for "engine" and "websocket". APEX_THREAD_BOOST=0: unchanged. The above-normal process class is not new (run_apex.py at HEAD 114-122); the thread level is. I found no harm either. Mend is one line; research/audits/doc210/check_priority.py 93 then fails (it expects level 2 with the switch unset) and docs/213 line 34 says ON.

**E6.** v_e6_route.py: the same text for "no report" and for APEX_SHADOW24=0, even with a valid report on disk. Mend removes the developer words and keeps "unavailable", which check_bridge.py 30, 34, 80 look for. Left over: the 10 s reload for ever, and "yet" is still wrong when switched off. Better: its own sentence and no reload when the switch is off.

**E8.** Wider than stated. 46 books are watched, not 24. First frame after a restart at the day's end, real trades from data/paper/<day>.json (read only):
- 24 Dec 383 trades, refused, no longer fits from 14:44.
- 23 Dec 368, refused, from 15:07. 22 Dec 832, refused, from 12:38. 18 Dec 432, refused, from 15:06.
- Each: "Live input capture failed (ValueError in send:234)". A restart reloads the day's trades (paper.py 147), so this is what would be sent.

**E9.** `prior` is read at 292, 293, 298, set again at 316, not read after 318. The rename touches three lines and no caller.

**E10.** At 03:49 the writer was research/audit213/worker/drive.py (another auditor's job, port 9488, real data folder passed on purpose, its line 192). Not ChatGPT's code, not mine; I stopped nothing. At 04:00 data/shadow24_9488 no longer exists. It is not ignored by git, so look again before 09:00 and before any commit.

## New
- research/audits/doc210/live_bridge.py 330: 12 s to the first heartbeat, counted from the worker's start. My four starts on the busy machine: 7.0, 15.9, 7.0, 6.5 s. Past 12 s the engine logs "SHADOW 24 stopped comparing: Worker heartbeat missing" and the comparison stays off all day. Mend: allow 60 s until the first heartbeat, 12 s after it.

## Not checked
- A live session with any of this running. Parity (not mine to run). The research checks in research/audits/doc210 (outside the test fence).
- Whether the 15.9 s start repeats; one case in four.
