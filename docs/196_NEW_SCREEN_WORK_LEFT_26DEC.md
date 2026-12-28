# Document 196 — The new screen: what is done and what is left (26 Dec 2026)

Written by Claude as a handover. It describes the working tree as it stood on 26 Dec 2026 at 01:15 IST. Nothing has been changed since.

## 1. In one minute

- On 25 Dec the dashboard's first screen was rebuilt: one live card, one total score, everything else in folds. Six testers then tried to break it and it was mended in two passes.
- All of it is in the working tree. **Nothing is committed** (branch `reach-card-28nov`, HEAD `c988723`, 191 changed files and many new ones).
- It passes every test (section 3).
- It has **not been seen live**, and **nobody but the menders has looked at what was installed after 00:06 on 26 Dec** (section 4.1).
- Next live session: Monday 28 Dec, 09:15. First expiry day with the new page: Tuesday 29 Dec.
- Work left: section 4 (needed before Monday), section 5 (not needed for Monday), section 6 (waits for the owner's decision; do not build).

## 2. What was built and where the records are

**Page files, new** (`apex/static/`): `live-card.js/.css` (the card), `score-trail.js/.css` (the line of the total), `folds.js`, `book-names.js`, `panel-state.js/.css`, `session-panel.js/.css`, `held.js`, `twins.css`, `dashboard-health.js`, `insight-research.js`.
**Page files, changed:** `app.js`, `insights.js`, `insight-model.js`, `insights.css`, `commentary.js`, and the observer `apex/session_evidence.cjs`.

`apex/static/index.html` and `style.css` are **generated**. Change `research/ui30/build/B6_work/mk.py` and `css.py` and run them. Never edit the two outputs by hand.

**Engine side** (display and records only, no order path): one publication line in `apex/engine_main.py`; `apex/engine/decision_commentary.py`; `apex/evidence_recorder.py`; the reasons for signals not taken in `apex/engine/conductor.py`; a faster credentials look with a notice line in `run_apex.py`. In all, 22 Python files carry changes dated 25 Dec; `git status` and `git diff` show them. The rules check in section 3 was run on their final state.

**Records**

| file | what it holds |
|---|---|
| `research/ui30/STATE.md` | the running log; its last section "PAUSED 26 Dec 01:00" is this handover in short |
| `research/ui30/break/MENDED.md` | every mend that was installed: time, fault, what the owner sees now |
| `research/ui30/break/K1.md` … `K6.md` | the six testers' reports. K1 and K3: the figures on the card and the held trade. K2: reloads, data gaps, clock faults. K4: every panel top to bottom (`K4/panels_result.csv`, 250 panels judged). K5: the owner's eye. K6: Monday morning's start |
| `research/ui30/break/faults_all.json` | the faults as collected from the testers' hand-ins. Tester K2 was stopped before handing in; its 23 faults are in `K2.md` |
| `research/ui30/break/mend_results_1.json`, `mend_results_page.json`, `mend_results_2.json` | what each mender did and what it left |
| `research/ui30/break/mend_*.md` and the folders `mend_*/` | each mender's notes, its exact replacement scripts and the files as they were (`before/`) |
| `research/ui30/PANELS.md` | the panel list |
| `research/ui30/check/doc194_checks.csv` | document 194's points with the proof named for each |
| `research/ui30/build/static_before/` | the old page, complete (`before_py/` holds the Python of before) |

A fault id such as K2-23 means tester K2, fault 23. Grades: A is the worst, C the least.

## 3. What is proven, and how to prove it again

| check | result, 26 Dec 00:37 to 00:57 | how to run it |
|---|---|---|
| Page tests | 62 of 62 test files pass | `py -3.13 research/ui30/final/run_all.py node` writes `research/ui30/final/node.txt` |
| Python tests | 161 files, 1,727 checks, 0 failed, 0 timed out | `py -3.13 research/ui30/final/run_all.py py 0 3`, `py 1 3` and `py 2 3` (they may run together, each has its own `APEX_PORT`), then `late`. Results in `final/py_*.txt`, the output of failures in `final/fails/` |
| Trading unchanged | ALL MATCH on 25 Dec 22:04; no Python file changed after it | `py -3.13 research/summit16dec/parity.py`, about 3 minutes |
| The page keeps up | 129 ms per update against 118 ms on the old page; 0.3 s behind at full load | tester K6, `research/ui30/break/K6.md` |

`tests/js/forecast_headline_test.js` and `voice_card_test.js` are helpers that need a path argument. Run bare they stop with an error, on the old tree as well. They are not failures.

The rules check must be run again after any change to `apex/engine_main.py`, `apex/engine/summit.py`, `paper.py` or `conductor.py`.

**Not proven:** anything live (broker login, sound, a real screen), and the states in section 4.1.

**The test page.** `research/ui30/rig/README.md` explains it. In short:

```
cd research/ui30/rig
node server.mjs --port 88NN --work <a work folder> --minutes 30
node shot.mjs --url "http://127.0.0.1:88NN/?scenario=held_win" --size 1366x768 --wait 8 --out <file>
```

Open `http://127.0.0.1:88NN/?scenario=held_win`; the list of scenarios is at `/rig`. It serves the real `apex/static` on the recorded session of 24 Dec. It starts no engine and no gateway and reads no secrets. Two cautions:

- It can show two moments of the day in one view (see fault 15 in section 4.2).
- The independent calculator `research/ui30/check/oracle.mjs` does not know the page's rules of after 25 Dec 19:43. A difference there is not by itself a fault.

The owner's laptop shows the page at about 1536 × 830. Test at 1280×720, 1366×768, 1536×830 and 1920×1080.

## 4. Left, needed before Monday 09:15

### 4.1 An independent look at what was installed after 00:06 on 26 Dec

Only the menders themselves have looked at these. Each has to be seen on the test page with a trade on, without one, just after a sale, before the open and after the close, at the four sizes. Look for: nothing cut, nothing overlapping, nothing under 12 px, nothing that comes and goes over 60 seconds, figures that are right.

- **Card** (`live-card.js/.css`, `score-trail.js/.css`): one arrow on the line of the total with "+N since bought" beside it; the complete book names in the two boxes; "best score now"; a pale ground for tiles of 1 to 3 points; "RESULT NOW"; the pill "NEAR STOP · SELLS AT price"; the rupees at the stop and at the profit lock beside the bar's labels; a dash on tiles without an answer; "Market not open yet" with no total before 09:15; the layout in a window of 700 to 1100 px; "not buying now" in the book boxes.
- **Score** (`insights.js`, `dashboard-health.js`, `session-panel.js`): plain words in the title and status lines; the Panels list named as the headings on the page; the button "Show scores"; tables kept in an opened Details row; CALL and PUT in place of CE and PE.
- **Page** (`app.js`, `commentary.js`, `mk.py`, `css.py`): the header's small line "Fut H … L …" and FEAR under the VIX; the header links (a grade A fault there, K2-17, was mended at 00:06); "Nifty, auction" from 15:30; no red "Frozen quotes" after 15:30 on an expiry day; plain words for a pause on the card; the strip of the books keeps its place when no trade is on; a tab that reloads itself once when the build changes.

### 4.2 Open faults

None is grade A. Line numbers are those of the page of 26 Dec 00:06; the files changed after that, so search for the text.

| # | id | what the owner sees | where | ready replacement |
|---|---|---|---|---|
| 1 | K2-23, B | Reloading the page with no trade on, during a data pause, empties the card for 13 to 30 s ("No option yet", nine empty tiles) | `insights.js` about 193–203 (the totals are kept over a reload, but not which option was shown); `live-card.js` about 345 (only a live total is taken as the first of the day) | `research/ui30/break/K2/fix17.py`, three places, written for the page of 00:06 |
| 2 | K2-20, C | "PAUSED" and an old total for 5 s on live data, about once in 35 minutes without a trade | `insights.js` about 249: a rule meant for a silence of the data also fires when the page looked at another option for over 3 s | `K2/fix17.py` |
| 3 | K2-19, C (document 194 row 3) | No change of the day beside the VIX | `apex/engine_main.py` about 4121 always sends `"vix_prev": None`. The page shows the change by itself once the field comes | one publication line, given in `research/ui30/break/K2.md`. Run the rules check after it |
| 4 | card | Before buying starts the card says "Not buying now", it could say "Buys from 09:25" | one line in `app.js` (`v.buysFrom`, after the `v.buysOpen` line); the card and its test case are ready | `research/ui30/break/mend_card2/for_page.py` |
| 5 | K4-3, K4-5 | The strip of the books still says "… 25450 PE"; 13 aria-labels differ from the headings; the strip says "Conductor books · 1/1 verified" | `app.js`; `index.html` through `mk.py`; the strip's words are pinned by `tests/dashboard_169.cjs` 207–208, `tests/mend_page2_25dec.cjs` 30–43, `tests/doc194_missing_cases_25dec.cjs` 45 | `research/ui30/break/mend_score2/for_page.py` |
| 6 | document 194 row 151 | The pointer on PAID does not yet say which price it is (order book for the whole quantity, best offer, or last traded price) | `live-card.js`, one line, and two lines in `tests/mend_25dec.cjs`. The score's view has carried `cost.basis` since 00:06 | `research/ui30/break/mend_score2/for_card.py` |
| 7 | K4-5 | With every fold open, these boxes still printed CE or PE at 23:12 on 25 Dec | element ids `agreebody`, `swatchbody`, `fcgrid`, `qpo`, `qflow`, `qgreeks`, `swlegs`, `shbody`, `t-ce`, `t-pe`, `explflow`. Not looked at again after later installs | none |
| 8 | K4-4, B | Developer words inside opened folds: "account paid", "rule price", "top quote" | the engine's own words, shared by `app.js`, `insights.js` and many tests. They need one change of vocabulary across all of them | none |
| 9 | K4-7, C | The page lags when many inner folds are open | tried on a copy only: `#folds details.fold details > :not(summary) { content-visibility: auto; contain-intrinsic-size: auto 400px; }`. Part of the cost is in `dashboard-health.js` and `insights.js` | none |
| 10 | K5-15 | The word RAW in the events list; file names in the health table | `dashboard-health.js` | none |
| 11 | card mender | The fold "System and events" says "waiting for score display" with a warning mark while the card waits on purpose (before the open, and until the first full total) | `dashboard-health.js` about 249–300 | none |
| 12 | card mender | The card says "waiting for a candidate" when no option has a score yet; elsewhere "candidate" became "best score now" | `live-card.js` | none |
| 13 | card mender | The page measure reports "whole page: overlap 1" outside the card in every look, before and after the changes | never examined | none |
| 14 | Claude, from the last pictures | With a trade on, the header says "+₹25,269 today" (the day with the open trade in it) and the small card says "TODAY +₹34,149" (finished trades only): two figures under one word since K5-4 | `app.js` (header), `live-card.js` (small card). One needs another word | none |
| 15 | Claude, from the last pictures | Without a trade at 11:06 on the test page, the box of "Break of the first 45 minutes' range" says it cannot trade today while the list below shows its trade of 10:00 to 10:26; the Pullback box says "still collecting enough Nifty prices to start" | probably the test page showing two moments at once. It has to be told apart from a fault of the real page | none |
| 16 | K2-16 | Mended, but proven by its test case only, never seen on a page. The six-row score's "Well supported" state was seen in made-up cases only | `live-card.js` about 193; `insights.js` | — |
| 17 | document 194, agent 07 (added 26 Dec 10:35) | Before the first average-price reading of a CALL, the first of the four lights is labelled "15m call below". It should say "15m put below", because the rule for a call watches the put. It corrects itself with the first reading | `apex/static/panels.js` 879 (`STEP4`, a fixed wording) used at 889 | `research/ui30/doc194/07_work/07b_label.patch`: two lines, words only, no score number. A dry run still applies to the present file |

Pictures of the installed page at the pause: `research/ui30/break/mend_card2/pics/RA_nearstop_1366x768.jpg` (trade on), `RA_flat_1366x768.jpg` (no trade), `RA_sold_*`, `RB_lock_*`, `RP_pre_*`, `RO_first_*`, `RO_early_*`, `RE_closed_*`.

### 4.3 Then

1. Run section 3 again.
2. Take pictures with and without a trade at 1536×830.
3. Run `graphify update .` (the project's rule after code changes).
4. Add every mend to `research/ui30/break/MENDED.md` with its time and what the owner sees now.

## 5. Left, not needed for Monday

- **Document 194.** `py -3.13 research/ui30/check/finish_194.py` says 108 points corrected and 16 without a proof that can be found. Several of the 16 lost their proof only because a test case was renamed during the mending (rows 108, 135, 156, 158 and 162 are among them). Name the right proof in `doc194_checks.csv` or add the missing case, then run it with `--write` and a `tests_run.json`. Row 97 (room in rupees to the next level) needs a figure in `view().levels` of `insights.js`. Row 162 needs Monday's data: compare `data/logs/perf_2026-12-28.jsonl` with `perf_2026-12-24.jsonl`.
- **Document 195** (`docs/195…` and `195A`–`195O` were left untouched). The check of its claims is about two-thirds done, in `research/ui30/doc195/`:
  - complete: parts 01–11, 13–18, 20, 23 and 26;
  - cut off, with notes: 12, 19, 21, 22, 24, 25; part 27 has only a work folder;
  - never run: 28, 29 and the settling part 30.
  - There is no `FIXES.md` and no `claims_final.csv`, so no correction has been merged on the strength of document 195. `claims.csv` is the list of claims; `part2.js` shows how the parts were briefed.

## 6. Waits for the owner — do not build without a yes

New from this work:

17. **The words on the total.** TAKE, HOLD and STAY AWAY read as orders, and the program does not follow them. On 24 Dec the card said TAKE for a CALL seconds before the program bought a PUT that earned ₹20,810, and HOLD stood all 236 seconds of the trade that lost ₹13,464. Proposal: MOSTLY FOR / SPLIT / MOSTLY AGAINST. The words are in `apex/static/insight-model.js` about line 589 and are pinned by nine test files.
18. **A leaner first screen.** With a trade on it holds 144 words and 81 numbers (the old page 222 and 92; the plan was 60 and 40). Five parts could go: the words around the score's line, the FOR − AGAINST line with the ends of the scale, the small card FUTURES LEVELS, the small card TODAY, the text of tiles without an answer.
19. Two more sentences at the foot of the card (K5-5).
20. Two lights off the first screen (K5-16).
21. The order of won and lost on the screen.
22. "Use original view"; document 194 rows 58, 101/103/156, 166, 188/146.

Older, in short form. None is described well enough here to build from; they are listed so that nobody takes them for forgotten work. Claude's recommendation is in brackets where one was given.

1. Price paper fills at the next order book, from a fixed date (yes).
2. Sold books stop counting (yes).
3. The cancelled-orders rule (yes).
4. The AVWAP setup no longer holds back the grade (yes).
5. The engine publishes the held option's five bids, display only (yes).
6. Save four more numbers at each signal (not urgent).
7. `ideas/i15_continuation.py` multiplies by 100 twice; idea i08 never fires.
8. The call's track record restarts with `CALL.version` 4.
9. `LEVEL_HISTORY_REPAIR` on, with its patches (yes).
10. `REPEATED_OI_POLL_REPAIR` on (yes).
11. The `KEEP_SOLD` behaviour.
12. `dashboard_evidence.py` line 46 still refuses prices stamped ahead of the laptop's clock.
13. Show the chance that the target or the stop is reached (yes).
14. The big profit figure = what a full sale would leave (yes).
15. The held option takes a place in the score (no).
16. Protect gains earlier (no).

## 7. Words changed on the screen during this work (not faults)

- TAKE CHEAPER → NO CLEAR LEAD; STAY AWAY while holding → AGAINST; weak → SPLIT.
- PROFIT NOW → RESULT NOW.
- PULLBACK and OPENING RANGE → the complete book names, "Pullback after a strong Nifty move" and "Break of the first 45 minutes' range".
- best candidate → best score now.
- NEAR STOP → NEAR STOP · SELLS AT price.
- CE and PE → CALL and PUT in the score's folds.
- The per cent is now over the price paid.
- NEAR STOP and NEAR TARGET show within 4 % of the entry price, as the voice does.
- In a data pause in which stops may still act, the held price keeps moving.
- A stuck observer is noticed after 45 s at its start.

## 8. The owner's rules

- Python is `py -3.13`. Tests run through pytest's conftest fence with their own `APEX_PORT`, never against the live data folder.
- No commit, push, branch or tag unless the owner says so; then straight to main, with the `secrets/` folder included as always. Never open, print or change anything in `secrets/`. Only the owner renews the broker session.
- No replay and no other long job without the owner's OK. No heavy job between 09:15 and 15:45 on a trading day. Do not start or restart the live engine.
- Do not change what the account buys or sells without the owner's decision. This work is display and records only. The score's formula, weights and limits stay, and every switch that is OFF stays OFF (section 6).
- After any change to `engine_main.py`, `summit.py`, `paper.py` or `conductor.py` the rules check must say ALL MATCH.
- Keep each file's own line endings: `app.js`, `index.html` and `engine_main.py` are CRLF, `run_apex.py` is LF, `tests/test172_held.py` is mixed. Write files in one go through `apex/fsutil.replace`.
- The page: numbers and shapes first, one figure biggest, no long text, no developer words, nothing under 12 px, nothing that flickers. No new feed subscriptions and no extra work in the engine's step.
- No package installs without asking. Run `graphify update .` after code changes.
- Report to the owner in plain language, losing counts first, and say plainly what was not done.

## 9. The way back

Copy `research/ui30/build/static_before/*` over `apex/static/` and delete nothing. The new files must stay, otherwise the start reports DASHBOARD DEGRADED with 8 files missing. Today's Python works with the old page: tester K6 ran it for 8 minutes, with and without a trade, with no error.

## 10. Monday morning, for the owner

- Press "Sync now" on the clock before 09:15, and again after any restart of the laptop (on 24 Dec the clock ran 2.0 s slow from the restart to the close).
- Renew the broker session.
- Close old dashboard tabs and open the page fresh.
- Keep the laptop plugged in.
- The start now says that it is looking through the project's files, and that look takes about 4 minutes.
