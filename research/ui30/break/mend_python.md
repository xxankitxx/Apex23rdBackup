# Mender of python, 25 Dec 2026 (20:20 to 22:15, finished)
Files that may change: apex/**/*.py and their tests. Port 9474. Display and records only: no rule, fill, order or switch was touched.
Exact replacements: `research/ui30/break/mend_python/mend_py.py <root> words recorder conductor tests`.
The way back: copy each file of `mend_python/before/` over its file and delete tests/test_mend_python_25dec.py.
New checks: `tests/test_mend_python_25dec.py`, 22 cases. On the unchanged code 17 failed, each for its fault; 5 guard what stays.
Every change was tried first on a private copy of apex/ and tests/, then swapped in whole (apex.fsutil.replace).

## State
- 21:57 INSTALLED in D:/ApexOptions: apex/engine/decision_commentary.py, apex/evidence_recorder.py, apex/engine/conductor.py,
  tests/test_faults_25dec.py, tests/test171_ipc.py, tests/test_ops169.py, tests/test_mend_python_25dec.py (new). Same bytes as the tested copy.
- 21:59 to 22:04 parity on the project (engine_main.py of 19:57, conductor.py of 21:57), exit 0. It printed:
  "ranges written for 38 days; tapes ending before 15:15: [] | not from the open: []", "conductor_summit: MATCH | trades identical: True",
  "conductor_alpha: MATCH | trades identical: True", "volatility readings compared: 307 largest difference 0.000493 | one side missing: 0", "ALL MATCH 153 s".
- 22:02 to 22:09 the checks of the touched files, in the project: 276 passed, 0 failed (15 files, below).
- MENDED.md: seven lines under "## Installed by the mender of python".
- Python only: a gateway or an engine takes the mends at its next start. Nothing was looked at on a running page.

## Mends
| fault | grade | file | cause | what is different now |
|---|---|---|---|---|
| K6-3 | A | apex/engine/decision_commentary.py `_pair_holding` | the words "Only the clock can sell … no target or stop can sell" did not ask config.LIVE_FIXES_FROM: from 28 Dec paper.check_exit (`prem`) sells on the option's own stop, target and lock while Nifty's price is old | from 28 Dec: Opening range (has sales at a Nifty level) says "Nifty's price is old. The option's own stop still sells this trade." and "… only a sale at a Nifty level has to wait."; Pullback (every sale on the option's price) says nothing about Nifty. Before 28 Dec, and when the option's own price is old too, the old words stand: there they are true |
| P-1 | B | same lines (found while mending) | the engine marks an index it does not trust with the age 9e9 (engine_main `_spot_age`); the card printed it: "The last Nifty price is 9000000000 seconds old" | "Nifty's price is not trusted. …" and "Until a trusted Nifty price comes, …" |
| K6-1 | B | apex/evidence_recorder.py `runtime`, `run` | one `node --version` over 3 s = "Node.js runtime check failed" = thread ended for the day | 15 s to answer; a failed check is asked again after 30 s (log key evidence-check); a Node that is missing or too old still ends it, said once |
| K6-2 | B | apex/evidence_recorder.py `_check_pipe` | the 8 s limit of one write also counted Node's own start, so a slow start was stopped again and again | the first write of a worker gets 45 s (START_LIMIT_S); every later write keeps 8 s |
| K1-7 | C | apex/engine/conductor.py NOT_TAKEN, `_note_refused` | "release" and "unaffordable" were not on the list, so a signal given up left no line | both are listed, the reason in plain words ("no new price came in time", "the engine was too slow to buy in time", "market data was interrupted", "the kill switch was on", "the money was not enough for one lot"); the log row keeps the book's own words |
| K6-4 | C | tests/test_faults_25dec.py 24 | config.py imports `.book_names`; the test loaded it under a name without the package | module name "apex.cfg_as_shipped" |

Shown before and after: K6-3, P-1, K1-7 through the shipped paper.check_exit / try_fill_entry and the pair desk; K6-1 with a made-up Node check that answers late or fails once;
K6-2 also on a real pipe (a Node child that reads nothing for 12 s, 60,000 bytes a publication): before 0 publications taken in 18 s, "stalled",
stopped after 8.0 s; after 11 taken in 18 s, "running", not stopped.

## Two older checks changed, one line each (say so)
tests/test171_ipc.py `test_watchdog_terminates_only_current_pending_pipe_before_any_blocking_log`: `recorder.sent = 1` added.
tests/test_ops169.py `ObserverTest.test_wedge_stops_only_owned_child`: `r.sent = 1` added.
Both pinned 8 s for a worker that had taken nothing yet, which is the fault K6-2 itself. Their other expectations stand.

## Checks run in the project after the install (276 passed)
test_mend_python_25dec 22, test_faults_25dec 28, test171_ipc 7, test_ops169 11, test_recorder_24dec 3, test_pair_voice_24dec 27, test171_commentary 10,
test_conductor 16, test_pair_24dec 34, test_summit_fixes_17dec 5, test_summit_16dec 34, test_missed 18, test_pair_remarks_25dec 43,
test_ideas185_account_integrity 13, test_dashboard_contracts_169 5.
On the copy only: test_pair_failures_24dec 33 passed (whole engine in a child; the reason for "not affordable" was reworded after it, one string),
test_summit_odds_21dec 22 passed.

## Not mine, or left
- K6-9, K6-5: done by the coordinator at 21:25 (MENDED.md). K3-5: the coordinator's line in engine_main.py; parity above covers it.
- 120: left, as told. `graphify update .` and tests/test_page_scripts.py: not run (the first I was told not to, the second belongs to the page).

## Seen, not changed
- After 60 s without a Nifty price the engine also puts a stop on the future (paper.py 1936). The card never says so, before or after the mend.
- "Holding 1 lots of …" for one lot (decision_commentary.py 250).
- tests/test_pair_failures_24dec.py gives its child the fixed port 32983: two runs of it at the same time would share memory names.
