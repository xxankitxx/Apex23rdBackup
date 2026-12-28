# 214 · Audit of the work of 26 to 28 December, and what was mended

28 December 2026 · Done between 03:00 and 05:30, before the open · No replays, no live run

This is the check of everything ChatGPT changed from Saturday 26 December 10:21 to Monday 28 December 02:58
(documents 198 to 213). Nine auditors read the changed code, each a different part, and three more read the
documents. Nine others then tried to knock down every finding. The proven faults were mended and every test was
run.

## In one minute

- **What the live account buys and sells is unchanged.** The rules check says ALL MATCH. The live account is the
  pair, Pullback first and Opening range second, ₹1,00,000, all-in, with your four fixes on from today.
- **Two things had been set to start by themselves today. Both are now switched off unless you ask for them.**
  They are the 24-book comparison ("Shadow 24") and a raised thread level for the engine and the feed. Neither has
  ever run in a live session. One line switches each on (see "The two switches").
- **Nothing here makes the system more profitable.** Today's session trades by the rules that ran on
  24 December plus your four fixes. The page also carries Saturday's changes to the score (point 3 below) and the
  small proven mends listed here.
- **60 findings** (some are one matter seen by two auditors). **32 mended, 7 mended in part, 6 are your
  decisions, 15 are not mended** and are listed with the reason.
- **Tests:** all 265 Python test files and all 64 page test files pass, 2,560 single Python checks. One Python
  test was failing before my edits and is now mended (see below). No replay was run and nothing was run live.

## Not working, or not proven

1. **The 24 "improved" books are hindsight.** They were chosen on the first 22 taped days and checked on later days
   that had already been studied. 0 of 24 made money in both periods. 22 of 24 lost on the later days. None has
   traded a day it had not already seen. Document 211 calls them improved; treat the comparison as a record to
   watch, not as proof.
2. **The comparison could end itself for the whole day in two ways.** If its helper process took more than
   12 seconds to load (it took 5 to 150 seconds on this laptop when busy; five of ten starts were over the limit),
   the engine dropped it for the day. That one is mended and tested. Still open: one stall of the helper later in
   the day, or an engine restart in mid-session, ends the comparison for that day and nothing restarts it.
3. **The score on the page was changed on Saturday without your word.** Four changes, none rolled back by me,
   because they may be what you asked ChatGPT for:
   - a new rule for the six-row grade ("version 2"). On saved days the strong words never appeared before; they
     now appear hundreds of times. Example: net +31 with the AVWAP sequence unfinished read "Mixed" before and
     reads "Well supported" now.
   - **the new grade words blink.** On 23 December they changed 127 times and stood under 3 seconds almost every
     time. Nothing holds them steady. This needs new code and is not mended.
   - a switch that waited for your decision (keep tested levels through a late print) was turned on.
   - the AVWAP chart rule was widened (a bounce on the other line of the same 5-minute candle counts, and the
     1-minute step now needs traded volume).
4. **The new start route uses software that has never run a live session.** `.\ApexOptions.cmd start` runs a
   second Python made on 28 December at 02:03, with 35 of 44 packages at other versions. Sums agree to the ninth
   decimal, but it has not traded a day. Every session so far ran on `py -3.13`.
5. **The laptop clock was 2 seconds slow at 03:30** and Windows said it was not synchronised. A slow clock blocks
   fills. Press Sync now before the open.
6. **The battery holds about 46 % of what it was built for,** and mains dropped at least six times on 26 and
   27 December. Keep the charger in all session.

## The two switches

| Switched off unless asked for | To switch on for one session, in the same PowerShell window before the start | What it costs or risks |
| --- | --- | --- |
| The 24-book comparison | `$env:APEX_SHADOW24 = "1"` | A second process: 4 to 9 % of one processor, about 220 MB. A hand-off on the engine's own thread after every pass: 0.3 ms at the middle, 0.9 ms at the 95th of 100, 2.9 ms worst of 1,200 on a quiet laptop, up to 24 ms on a busy one. It cannot reach the live account. It writes only to its own folder. |
| The raised thread level | `$env:APEX_THREAD_BOOST = "1"` | No harm shown in tests (3,000 ticks in order, every ping answered, the level handed back on every exit). Never seen in a live session. |

The engine's pass time on the page and in the log now includes the hand-off, so its cost can be seen on the day it
is switched on. Before today it ran after the stopwatch had stopped.

## Start today

Start as on every day so far.

1. Settings, Time & language, Date & time, **Sync now**.
2. `py -3.13 run_apex.py session`
3. `py -3.13 run_apex.py preflight` and read the last line. Go on only after GO.
4. `py -3.13 run_apex.py live`

`py -3.13 run_apex.py live` does not stop by itself after a NO-GO, so do not start after one. Keep the charger in.
Open the page in a fresh browser tab.

## What was mended

| What | Where |
| --- | --- |
| The comparison is off unless asked for; one rule in the engine, the page and the start check | apex/engine_main.py, apex/gateway.py, run_apex.py |
| The hand-off is inside the engine's own pass time | apex/engine_main.py |
| The thread level is off unless asked for | apex/host_perf.py |
| A value typed with a space after it (`set X=1 &&` in cmd) is read correctly | the same three files |
| The comparison no longer ends itself while its helper is still loading | research/audits/doc210/live_bridge.py |
| A report file held for a second by a virus scan no longer ends the comparison | research/audits/doc210/live_worker.py |
| A stopped helper prints one plain line, not twelve lines of code, into the engine's window | live_worker.py |
| A slow stop of the helper no longer raises an error at the close | live_bridge.py |
| The helper removes its private settings folder at the end | live_worker.py |
| The comparison page: plain words when it is switched off, no endless reload, no text under 12 px, no "Doc 210" | apex/gateway.py, research/audits/doc210/display.py |
| The start's heavy-jobs warning no longer names the system's own helper | run_apex.py |
| The start prints `py -3.13 run_apex.py ...`, not `python run_apex.py ...` (plain `python` here has no numpy) | run_apex.py |
| The observer's day file may grow to 192 MiB. Rows grew by 45 % on Saturday and 128 MiB left 0 to 9 % of room | apex/session_evidence.cjs, apex/static/session-panel.js, two tests |
| The first light under a CALL says "15m put below" while waiting (it said "call" for both sides) | apex/static/panels.js |
| The "No rules sell" tag fits its column | apex/static/app.js |
| "signal price" on the session panel, the same name the rest of the page uses | apex/static/session-panel.js |
| The page builders produce the installed page again (three hand edits put into them), and one missed label says "Live books" | research/ui30/build/B6_work/mk.py, css.py, apex/static/index.html |
| Comments that were no longer true | apex/static/insight-model.js, requirements.txt |
| Four test patterns that had become too wide | tests/peer171.cjs, tests/dashboard_169.cjs |
| One reused name tidied | apex/dashboard_anchors.py |
| Two stray files of an unfinished run removed | research/loss30/agents/09_work/check26.py, check26.txt |
| New tests for these mends | tests/test_mends_28dec.py, tests/mends_28dec.cjs, research/audits/doc210/test_live_session.py |
| One test had been failing since Saturday and nobody had run it: it still expected "rule price" and "top quote" where the page says "signal price" and "best price". Brought up to the page's words | tests/test_ideas184_accounts.py |

## Not mended, and why

**Your decisions (6 findings, 3 matters).** The new grade rule; the switch that was turned on; the wider AVWAP
rule. Say keep or roll back for each.

**Needs your yes, about an hour after the close.** A holding rule for the grade words so they stop blinking.

**Left for after the close.**
- One stall or a mid-session engine restart ends the comparison for the day (3 findings). It is off by default,
  so today's session does not meet this.
- The comparison's code lives in a research folder and the engine imports it from there; its own tests sit beside
  it, outside the usual test run (3 findings).
- Developer words and long sentences in the new strip at the top of Market evidence ("Strict range", "Withheld",
  "three-to-one test failed"). They go with your decision on the new grade rule.
- The engine's own sentence still says "rule price" where the page now says "signal price".
- Two ways to start remain in print. The README keeps `.\ApexOptions.cmd` because that is right for a fresh copy
  on another machine.
- The second Python stays as it is. Removing it or re-pinning its packages is yours to decide.
- Small untidiness with no effect: the start-up priority check uses one library where another already does the
  job; one live check is written three times; two tests still accept either kind of line ending.

**No mend needed.** One relaxed test (rows are read by name, not by position). One Windows check ChatGPT did not
run was run by an auditor and passes.

**Yours to do.** Sync the clock.

## How it was checked

- Rules check (`research/summit16dec/parity.py`) after the last change to the engine: ALL MATCH.
- Every Python test file, one at a time: 264 of 265 passed at the first run. The one that failed,
  tests/test_ideas184_accounts.py, had been failing since Saturday's change of words on the page; mended, it
  passes 26 of 26. Every page test: 64 of 64.
- The comparison's own tests on the mended files: 43 of 43 (five test files). ChatGPT's Windows priority check
  passes with the thread level asked for: engine and feed threads go up and come back, the others stay.
  ChatGPT's end-to-end check with the real helper process also passes: 24 of 24 pairs matched their controls
  on one sample and the helper stopped cleanly. One sample is not a session.
- The page builders were run and their output compared with the installed page: identical.
- No replay was run. The mended code has not been seen in a live session.

The auditors' notes and proof scripts are in `research/audit213/`.

## The push

This state went to the ApexOptionsLatest repository at 04:53 on 28 December, as one commit on top of what it
held. Nothing there was overwritten. Its README keeps its own wording, with today's changes added. Day-by-day
paper records, captured evidence, raw ticks, the agents' work folders, the code graph and the second Python stay
on the laptop, as in the snapshot of 26 December.

**The secrets folder.** That repository was set up on 26 December to keep it out: its README said the profile
"stays local and is ignored by Git" and its ignore list named the folder. So the first push left it out and the
owner was asked. The owner's answer, 28 December 07:50: "Add it". It went in the same morning as one further
commit: the two profile files as they stood on the laptop, last written on 23 and 24 December. The README and the
ignore list there now say that the default profile is tracked.
