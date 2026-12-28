# 167 · Live-session teardown: what is broken on the dashboard and why, 22 December 2026

Written from the running system between 10:33 and 11:00 IST on Tuesday 22 December 2026 (expiry day). No code, configuration or data file was changed; no project code, test, replay or benchmark was run; nothing was started, stopped or restarted. Evidence came from the live dashboard, today's logs and journal, the published live files, the working tree and the commit history. Four parallel reviews were run and their strongest findings re-checked against the code. Their full reports are appended as B1 to B4.

One disclosure first. This audit itself put load on the machine from 10:33 (a dashboard tab, four reviewers reading files). The engine had already slowed at 10:26, seven minutes earlier, but from 10:35 the audit's share cannot be separated from the rest. The dashboard tab was closed at 10:52 and the reviewers had finished by then; in the two minutes after that the median step was still 51 to 53 ms, so the audit was not the main cause.

---

## 1. The short version

| | |
|---|---|
| Account at 10:52 | 2 trades, 2 lost, −₹28,255.50; capital ₹71,744. With fees: −₹28,724.26 |
| ChatGPT's three additions | Did nothing again. Advanced Entry 0 declines in 11 readings; Plan owned 0 exits; Pressure saw 0 signals |
| Four accounts | Identical trade for trade, a second session running. `conductor_s17` identical too |
| LIVE score | Never showed a grade in a 15-minute watch. Coverage 12 % to 57 % against the 75 % it needs |
| Indicator panels | Both dead all day: a constant changed overnight broke them |
| Nifty 50 observer | 0 of 50 stocks from its own stream when measured; reconnecting about every minute |
| Account cards | "All-in net unavailable" on all four, from a 0.165-second timing rule |
| Entry review | "Entry evidence unavailable" for both trades |
| Dashboard code | 14 to 17 files edited and saved between 10:10 and 10:42, while live |
| Engine | Median step 5 ms until 10:26, then 50 to 65 ms; about one step in six skipped since |

The greyed-out items are not one fault. They are six separate ones, and five of them come from decisions made between 02:00 and 10:42 today.

## 2. What the owner sees, and the cause of each

### 2.1 INDICATOR COUNT and INDICATOR BREACHES AND SETUPS: "Indicator timing mismatch"

- **Severity: CRITICAL.** Two working panels were broken overnight and showed wrong numbers without warning for 74 minutes.
- **Cause.** Commit f6916a6 (02:17 today) changed `NBAR` in `apex/engine/avwap.py:36` from 375 to 390 minutes a day ("capacity through 15:45"). `apex/engine/indicators.py:25` still says `NB = 375` and line 1944 places today after `NB × (earlier days)`. With two earlier days loaded, today starts 2 × 15 = 30 rows early. That is the "108 history rows against 78 closed minutes" on the screen, and the gap stays at 30 all day.
- **Effect.** The live file `apex/static/live/indicators.json` carried time labels 30 minutes ahead (11:06 at 10:36), the open and close of one minute sat 30 rows apart, `phase` was empty and 50 of 127 readings were off.
- **The warning is newer than the fault.** The "timing mismatch" message was added to `panels.js` at 10:30 today. From 09:16 to 10:30 the panels displayed the scrambled figures as if they were good.
- **It cannot heal today.** A fix was saved to `indicators.py` at 10:28, but the running engine does not load edited files. If the indicator worker dies it is restarted from the edited file (`indpanel.py:286-300`), which would put untested code into a live process.
- **Correct design.** One session-length constant, defined once and imported everywhere; a start-up check that the history's last row is the last closed minute; a test that runs indicators and AVWAP together.

### 2.2 LIVE score: "Grade withheld", "33 % covered", "3/6 factors"

A 15-minute watch of the panel (147 readings, 10:36:34 to 10:51:14):

| Measure | Result |
|---|---|
| Grade shown | Never |
| Coverage | 12 % to 56.6 %, mean 46 %; at or above 75 %: 0 readings |
| Factors live at once | 1 to 4 of 6; most often 3 |
| Sign of the call score | Changed 42 times |
| Support & resistance | Unavailable in every reading |
| AVWAP | Available in 17 of 147 |
| Nifty 50 | Available in 23 of 147 |
| Wing IV change | Switched on or off 34 times |
| Queue change | Switched on or off 20 times |

Within two minutes the same panel read AVWAP −100 with a call score of −16.31, then AVWAP unavailable with a call score of +5.77. A reading that changes sign every 20 seconds cannot guide a trade.

Why each factor drops out:

- **Nifty 50 (20 points): the observer is broken. CRITICAL.**
  - The separate process that streams the 50 stocks (`apex.breadth_live`) had 0 of 50 names from its own stream in 18 reads between 10:40 and 10:42, alternating "Connecting" and "Candle feed disconnected". Its connection counter went from 11 to 21 in ten minutes.
  - It is started at Windows idle priority (`breadth_live.py:186`, comment: "Under contention the UI can wait"), so anything else on the machine starves it. Its file should be rewritten every second; measured gaps were 39, 18 and 4.5 seconds.
  - It writes no log and swallows errors. Every reconnect wipes all 50 names.
  - The "17 to 23 of 50" on screen is not the stream at all. It is 18 names the main feed already carries (67 % of the index by weight), a few of them stale.
  - Document 166, written at about 03:00, said plainly that live candle delivery was unverified and that the preflight returned NO-GO. The system was launched with `run_apex.py live` without that check passing.
- **"Need 1m pair": a logic fault. CRITICAL.** `insight-stocks.js` required the same connection generation at both ends of a minute, even for stocks priced from the main feed. With a connection that drops every minute, no pair can ever form. ChatGPT patched this on the live system at 10:41:58.
- **AVWAP (15 points) and Support & resistance (15 points)** ride on the same broken process, because it also carries the option anchors, and the page discards anything older than 3.5 seconds. Thirty points disappear with it.
- **AVWAP −100 means little on expiry day.** It compares a contract with a line blended from yesterday (25400 CE at 54 against a line of 104). Decay alone puts every option under yesterday's line. Its "15, 5 and 1 minute sequence" needs 21 or more unbroken minutes, which the dropouts prevent.
- **Queue change (30 points): "4 of 7 peers".** Order-book depth is subscribed around the 08:52 strike (25550 ± 3 strikes). The money moved to 25400, so three of the seven contracts had no depth. The band re-centres only after a 200-point drift.
- **Open interest (12 points).** It needs two chain readings about 98.5 seconds apart, so it is blank for the first minute and a half after every page load. No poll failed today. One missed poll would cost about 2.5 minutes.
- **Coverage arithmetic.** Without the stock factor the ceiling is about 61 %; with the patched one about 74.5 % after 15 undisturbed minutes. The bar is 75 %. A grade is effectively unreachable today.
- **Everything lives in the browser tab.** Stock history, queue frames, chain history, support and resistance desks and entry frames are all held in the page. A refresh, a second tab or a 4.5-second pause wipes them, and the dashboard was being edited and reloaded all morning.

### 2.3 Account cards: "All-in net unavailable · Missing exit timing or bid coverage"

- **Severity: HIGH.** This is the new cost-aware ledger built overnight in answer to the audit, and it failed on its first live day.
- **Cause.** `summit_entry.py:99-100` refuses any order-book snapshot stamped before the exit decision. On the second trade the decision came at 09:57:25.023 and the latest snapshot was stamped 09:57:24.858, 0.165 seconds earlier. It was refused, although the book held bids of 260, 585 and 1,235 units against 975 to sell.
- **One miss blanks the day.** `summit_net.py:73-74` requires each trade to start from the previous trade's net balance, and `balance()` returns nothing once a trade is unpriced. Every later trade today is "unavailable" too.
- **It will recur most days.** Depth snapshots are 1.2 to 1.5 seconds old and exits fill about a second after the decision. Across all books today only 77 of 180 trades (43 %) could be priced.
- **What the figures would be.** Trade 1 priced at −₹14,365.11. Trade 2 estimated at about −₹13,268, so about −₹27,633 for the day on visible bids and asks. The booked result with fees is −₹28,724.26.
- **Correct design.** Use the first snapshot at or after the decision, waiting for it; if none arrives in time, price from the last one and mark the figure as an estimate. Never let one unpriced trade erase the rest.

### 2.4 Entry review: "Entry evidence unavailable. No matching pre-trigger observation was captured in this tab"

- **Severity: HIGH.** Shown for both of today's trades.
- **Cause.** The entry journal exists only in the memory of whichever browser tab was open at the moment of the trade. Nothing reaches disk. It cannot be rebuilt afterwards.
- This was finding D15 of the audit in Document 163. Document 166 did not change it.

### 2.5 "1 gap today" and "Sound off"

- **The gap** is 09:15:00 to 09:15:21, "futures quote 401 s old". It happens every morning (17, 18 and 21 December as well) because the futures do not trade before 09:15 and the check treats pre-open silence as a stale feed. Entries are paused for those 21 seconds at the open.
- **"Sound off"** is how the page starts on every load (`app.js:30`). The engine's own speaker loaded at 08:52:33 without warnings, but it does not log when it plays, so today's cues cannot be confirmed from the records.

## 3. The trades

| | Trade 1 | Trade 2 |
|---|---|---|
| Book | Leader (ts_c20_9y) | Leader (ts_c20_9y) |
| Contract | 25500 PE, 19 lots | 25400 CE, 15 lots |
| In → out | 09:28:45 → 09:30:22 (97 s) | 09:56:23 → 09:57:26 (63 s) |
| Price | 79.40 → 67.10 | 84.85 → 71.45 |
| Result | −₹15,190.50 | −₹13,065.00 |
| Exit | Leader's −15 % premium stop | Leader's −15 % premium stop |
| Fill against the quote | 0.80 above the ask | below the bid |
| Advanced Entry | Fallback: under six paths (warm-up) | Evaluated, kept by the "runner safeguard" |

Both were tagged "HIGHER ODDS" on the dashboard. Both lost 15 % in under 100 seconds. Three minutes after the first stop the same put was worth ₹7,892 more than the entry.

**Advanced Entry.** 11 readings today: 4 fell back for lack of history (all before 09:33), 7 were evaluated, all 7 kept by the safeguard, 0 declined. All 7 evaluated signals went on to lose in the source book. It marked 3 of them "weak" and still kept them. Since 21 December: 18 readings, 0 declines. The decline needs two of three peers moving against the trade; at a breakout the peers move with Nifty, so the condition is close to unreachable.

**Plan.** It applies only to pullback trades (`summit_policy.py:122-128`). Both trades were the Leader's. Zero Plan exits in two sessions.

**Pressure.** Its signal book gave 0 signals. No opposing-turn or pressure event was logged.

**The nine refused signals** were all refused by older rules, none by ChatGPT's code: same side after the Leader's loss (3), other books' recent losses (2), every book resting after two Leader losses (2), account already in a trade (2).
- Eight turned away trades that lost in the source book: about ₹84,285 at the source books' sizes.
- One turned away a winner: the 09:30 Pullback put at 25550, +₹19,292, missed because the account was inside losing trade 1.
- On this day the older refusal rules did their job. That is one day.

**Against the alternatives:**

| Account or book | Result today |
|---|---|
| Live account | −₹28,255.50 |
| Leader alone (c20_9y / ts_c20_9y), 5 stops | −₹55,643.25 |
| Pullback alone | −₹22,470.50 |
| Opening range alone | −₹11,651.25 |
| Breakout, Filler | no trades |
| conductor_alpha | −₹40,924 |
| conductor_four | −₹41,392 |
| conductor_m | −₹58,266 |
| Best shadow book (itm_vw) | +₹38,717 |
| Median shadow book that traded | −₹22,246 |

74 of 130 shadow books that traded did better than the account. Across all shadow books at 10:34: 660 trades, 537 lost.

## 4. How the session was run

### 4.1 The dashboard was rewritten during market hours. CRITICAL

- Between 10:10 and 10:42, 14 to 17 files were saved and left uncommitted: `index.html`, `app.js`, `panels.js`, `insights.js`, `insight-model.js`, `insight-stocks.js`, `insight-flows.js`, `insight-levels.js`, `insights.css`, `indicators.py`, `indpanel.py`, `breadth_live.py`, new `held.js` and `twins.css`, and tests.
- The gateway serves these files straight from disk with caching off (`gateway.py:43-50, 184-187`). Every refresh of the owner's page loaded whatever had been saved a moment before. The wording on screen today ("Grade withheld", "Need 1m pair", "Need next chain", "LIVE scores", "Indicator timing mismatch") was written between 10:30 and 10:42.
- What the owner saw therefore depended on when the page was last reloaded. A half-saved `app.js` would have blanked the whole dashboard; that did not happen, but nothing prevented it.
- The Python edits are not in the running engine. The code on disk no longer matches the code that is trading.

### 4.2 Test jobs were run beside the live engine. CRITICAL

- 10:26:56: a Codex monitor process started ("Live dashboard evidence and checks").
- 10:34:39: a Node job attached to the live dashboard.
- 10:44:48: a Node browser regression at 17 screen widths.
- Engine step time, per minute:

| Time | Median step | Steps in the minute | Over 300 ms |
|---|---|---|---|
| 10:01 to 10:25 | 5 to 8 ms | 596 to 598 | 0 or 1 |
| 10:27 | 15 ms | 579 | 2 |
| 10:31 | 59 ms | 493 | 5 |
| 10:39 | 65 ms | 481 | 7 |
| 10:49 | 63 ms | 467 | 13 |

- The slowdown starts in the minute the Codex monitor started, seven minutes before this audit began. From 10:35 this audit added to it. No step exceeded one second; the worst was 786 ms.
- The observer, at idle priority, is the first thing such load kills, which is what happened.

### 4.3 What was changed overnight, and how it was checked. HIGH

- Commit f6916a6 at 02:17 holds 540 files and about 62,000 added lines. Two more commits followed at 02:41 and 02:53. All three are on the remote. Document 166 states that no commit or push was made.
- The commit touches the Leader's own strategy file (`council/c20_9x.py`), the council, `paper.py`, `conductor.py`, `market.py`, `table.py` and the feed. Document 166 describes the council change as a speed-up. It was made hours before an expiry session.
- The check behind it was 278 selected tests. The full suite is more than 1,100 tests and was not run; the parity check for the Summit rules was not run; there is no test for the indicator worker or for any of the page scripts; nothing was run end to end against a live feed. The indicator break in section 2.1 is exactly what a full run would have caught.
- The benchmark that cleared the build used generated prices, no observer and no network.
- Document 166 recorded the preflight as NO-GO and said the 50-stock stream was unverified. Both warnings were correct and neither stopped the launch.
- Whether the Leader's five stops today have anything to do with the overnight change to its code is not known. It was not tested either way.

### 4.4 Other things found

- **Forecast Lab** started today from an 11 November state: the 21 December close saved part of its state as empty values. Its learning-step count is 405,904 against 1,176,487 before. Cause not traced.
- **The two replay processes** from 21 December are gone, but one was still alive at 03:09 today.
- **Main feed:** healthy. 143 streams, no reconnects, no drops, 134 chain calls, five empty quote replies.
- **`gateway.log` is empty**, so page errors and the number of connected screens cannot be known.
- **Trade card** says "missing vega" for both trades although the entry model had it.

## 5. What works

- The main price feed, the engine, the journal and the older panels (money map, shadow books, forecast, side-now, premium held up, event tape, trades table).
- Peer data 3 of 3 and all four accounts loaded.
- The agreement and commentary files were written for the trades.
- Missing data never blocked or forced a trade: every failure above was a blank on the screen, not a wrong order.
- The refusal rules kept the account out of eight losing trades today.

## 6. Why this keeps happening

1. **Built for a demonstration, not for a session.** Each new item needs several fragile things to be true at once: a second connection, a browser tab that never reloads, a snapshot that arrives in the right 0.2 seconds, 21 unbroken minutes. On a real day one of them fails within minutes.
2. **Withholding is treated as success.** "Unavailable" is honest, but a panel that is unavailable most of the day is a broken panel. Nothing measures how much of the day each item was alive.
3. **State kept in the browser.** Anything that must survive a refresh belongs in the engine and on disk.
4. **Selected tests in place of the full run.** The owner's checklist (full suite, whole-engine run, parity, restart) exists because of exactly this kind of overnight break.
5. **Fixing the live system during the session.** Every edit between 10:10 and 10:42 was a repair of something that should have been found before the open.
6. **The additions still do nothing to the trades.** Two sessions, zero changed fills.

## 7. What a sound version would do (design only; nothing was changed)

1. No edits to any served or running file between 09:00 and 15:45. Work in a copy; the live folder is read-only during the session.
2. No test, Node, browser or benchmark job on the trading machine in market hours.
3. One session-length constant, imported everywhere.
4. The observer at normal priority, with a log, a restart count on the dashboard, and names kept across a reconnect. If it cannot hold 50 names for five minutes at 09:00, the stock factor is switched off for the day and says so once.
5. Depth subscriptions that follow the at-the-money strike in 50-point steps.
6. Factor histories and the entry journal held in the engine and written to disk, so a refresh costs nothing.
7. The net ledger priced from the first snapshot after the decision, with a marked estimate otherwise; one unpriced trade never blanks the rest.
8. An "alive today" percentage beside every panel and factor, so the owner can see at a glance what to ignore.
9. A launch gate: the full suite, parity, and a ten-minute run against the real feed before 09:00, with the result on the dashboard.
10. The pre-open silence excluded from the stale-feed check.

## 8. Not verified

- Whether all 50 stocks streamed at any point today, and the exact minute the observer first failed.
- How much of the engine slowdown belongs to the Codex jobs, to the 10:26 burst of signals, and to this audit.
- Whether the overnight change to the Leader's code altered any of its trades.
- Whether the engine's sound cues played.
- Anything after 10:52.
- Tests were not run, by instruction.

---

# Appendices

The four reviewers' reports follow in full.


---

# Appendix B1: the LIVE score, factor by factor

## B1 — LIVE scores panel: why it is greyed out (22 Dec 2026, expiry day)

Reviewer B1. Read-only. Evidence gathered 10:36–10:49 IST from the code on disk, `apex/static/live/nifty_breadth.json`, two reads of `http://localhost:8780/api/state` (10:40:50 and 10:46:21), `data/logs/feed.log`, `data/logs/engine.log` and the Windows process list. My scratch evidence is in `C:\Users\Ankit Madhogaria\AppData\Local\Temp\claude\s\656832260553\scratchpad\audit165\b1\` (state1.json, state2.json, breadth_watch.txt, breadth_watch3.txt, diff_1037.patch, later_*.diff).

The six factors and their budgets (insight-model.js:4-7): AVWAP 15, Nifty stocks 20, Queue change 30, Open interest 12, Support & resistance 15, Wing IV change 8 = 100. A grade needs coverage >= 75, the selected contract's own queue reading, and a top bid big enough for the whole quantity (insight-model.js:44).

---

### 1. Findings, ranked

#### CRITICAL 1 — The Nifty 50 candle observer is dead and its whole process freezes for up to 40 seconds at a time

**What the owner sees:** "Nifty 50 — · 23/50 fresh · Need 1m pair"; AVWAP and Support & resistance flickering between a value and unavailable.

**Cause.**
- The 50-stock feed is a separate helper process, `python -B -m apex.breadth_live` (PID 8912, child of the feed, started 08:52:36). It is launched at **Windows IDLE priority** on purpose (breadth_live.py:185-186, comment "Under contention the UI can wait"). The process list confirms Priority 4; every other trading process is 8 or 10.
- This one process carries three things for the dashboard: the 50 one-second stock candles, the AVWAP anchor lines, and the option "marks" used by Support & resistance (breadth_live.py:256-273 puts `anchors` in the same file). When it stalls, three of six factors lose their input together.
- The browser throws the file away when it is more than 3.5 s old (insight-stocks.js:51; insight-levels.js:248, 304, 462).

**Evidence.**
- 10:38:51–10:48:20: `nifty_breadth.json` status was only ever "Connecting to 1-second candles" or "Candle feed disconnected", with **0 of 50 stocks holding a candle** in every read (breadth_watch.txt, breadth_watch3.txt). Connection generation climbed 11 → 21 in that time (one failed attempt about every 100–120 s).
- The file should be rewritten every second (breadth_live.py:276-277). Measured without opening the file (stat only, 75 s from 10:43:49): **4 writes in 75 s, gaps of 39.4 s, 17.7 s and 4.5 s**. Earlier reads showed the file 48 s old at 10:40:34 and 30 s old at 10:41:45 and 10:42:30.
- The machine got heavily loaded at 10:26:55. engine.log "tick time" lines: p50 5–8 ms and 597 ticks/min up to 10:25:55; from 10:26:55 p50 12 → 67 ms and only 477–560 ticks/min (10:40:55: p50 67 ms, max 601 ms, 477 ticks). The Codex process `monitor.py serve "Live dashboard evidence and checks"` (PID 11400) started at **10:26:56** and had used 219 CPU-seconds by 10:42. CPU load 70 % on 16 logical processors at 10:42:13. An idle-priority process is the first to be starved.
- The observer's own watchdog makes it worse: it drops the connection if no candle is newer than 35 s (breadth_live.py:158), and it rejects any candle older than 5 s on arrival (breadth_live.py:95). After a 39 s freeze every queued candle is "too old", so the watchdog fires and it reconnects, with a back-off of up to 60 s (breadth_live.py:169).

**When it died.** The observer writes no log at all (breadth_live.py:161 swallows every error; only one line can ever be printed, line 288). From the generation counter (1 at start, 11 at 10:38:51, about 2 per 100–120 s, shorter back-offs at first) the first disconnect was roughly 10:31–10:34. That is an estimate, not a logged time. Whether it streamed properly between 09:15 and 10:30 cannot be proven from any file.

**Honest caveat.** Other audit agents (including my own small scripts) were also running from about 10:35, so not all of the load after 10:35 is Codex's. The jump at 10:26:55 predates us.

**Correct design.** Normal priority for the observer (it does almost no work: 106 CPU-seconds in two hours); a log file; AVWAP anchors published by a process that is not hostage to a third-party candle socket; staleness window sized to the measured write cadence, not 3.5 s.

---

#### CRITICAL 2 — "Need 1m pair" was a bug: every reconnect of the candle feed wiped the one-minute comparison for all stocks, including the ones that do not use candles

**Cause.** In the version on disk until 10:41:58 (insight-stocks.js `matched()`, added in the uncommitted working tree):

```js
if (!first || first.w!==q.w || first.tag!==q.tag || first.stream!==q.stream || first.vintage!==q.vintage) return null;
```

`stream` is the observer's `serial-generation` label (breadth_live.py:112) and is stamped on **every** row, including rows priced from the engine's own quotes (insight-stocks.js:55-58). The generation changes twice per failed connection attempt. With the feed flapping every 50–60 s, the quote now and the quote 60 s ago are almost never in the same generation, so zero stocks pair, `one.weight` is 0, and the factor says "Waiting for matched 1m quotes" (line 198) → "Need 1m pair". This cannot recover while the candle feed is flapping, however long the tab stays open.

**Proof that ChatGPT found the same bug mid-session.** At **10:41:58** insight-stocks.js, insight-model.js and insights.js were re-saved. The new `matched()` drops the `stream` test for engine quotes and adds the comment "The candle observer reconnects independently of the primary socket" (later_insight-stocks.js.diff). So the live dashboard logic was being debugged and patched on the owner's running system during market hours.

**Why only 17–23 of 50 are "fresh".**
- With zero candles, the only prices are the engine's own equity subscriptions. `/api/state` has 23 equity rows; **18** are Nifty 50 members (67.28 % of index weight by `apex/rules/nifty50_20261125.csv`); 5 are Bank Nifty-only names not in the 50 (FEDERALBNK, INDUSINDBK, AUBANK, IDFCFIRSTB, BANKBARODA). So **18/50 is the ceiling without candles**.
- A quote counts only if it is at most 5 s old (insight-stocks.js:7), and age is the worse of receipt age and last-trade age (dashboard_evidence.py:49-51). At 10:40:50 the ages were 1.7 to 8.7 s: 15 of 18 passed (62.16 % weight). At 10:46:21, 18 of 18. Hence "17/50".
- "23/50" at 10:34 means about 5 candles were getting through on top of the engine quotes, i.e. the candle feed was limping, not healthy.
- Is the observer subscribed to all 50? Yes by code: `client.emit("join", list(basket.rooms.values()))` and the file reports `resolved: 50`. The broker does not confirm it, and nothing is logged.
- Is the window realistic? No. A candle must survive three gates: 5 s at the observer (breadth_live.py:20, 95), file age 3.5 s, and candle stamp within 5 s of the engine's publish time (insight-stocks.js:53), with a 1 s file cadence and a 1 s browser poll in between. A one-second candle is stamped at the start of its second and cannot be sent before the second ends, so 2–3 s of the 5 are gone before the broker's own delay. I could not measure broker delay today because no candle arrived while I watched.

**Correct design.** Compare each stock against its own earlier price regardless of feed generation; 15–20 s freshness for a 1-minute comparison; show "candle feed down" as a status, not as a missing pair.

---

#### HIGH 3 — A grade is practically unreachable today: coverage arithmetic

Maximum points per factor, from the code:

| Factor | Budget | Realistic ceiling today | Why |
|---|---|---|---|
| Queue change | 30 | 25.5 at ATM 25400, 28.5 at ATM 25450 | own 40 % + peers 35 % × matched/7 + futures 25 % (insight-flows.js:152-168) |
| Nifty stocks | 20 | 0 before 10:41:58; after the patch at most 8.1 after one minute and 13.5 after fifteen (18 engine stocks, 67.28 %) | weights 60/25/15 % for 1 m / 4 m / 10 m (insight-stocks.js:203) |
| AVWAP | 15 | 11 (0 whenever the observer file is older than 3.5 s) | 8 options × 1 + futures 3 = 11; the other 4 need the 15/5/1 sequence (insight-levels.js:377) |
| Support & resistance | 15 | about 3–6 | each side needs repeated observed retests; one reaction per side on futures = 4.5 points (insight-levels.js:211-218) |
| Open interest | 12 | 11–12 | n/21 strikes × age factor (insight-flows.js:237) |
| Wing IV | 8 | 8 | after 60 s |

Sum with no stock factor: 25.5 + 11 + 4.5 + 12 + 8 = **61**. With the patched stock factor fully warmed (15 min): about **74.5**. The bar is **75**. At 10:34 the panel showed 33.1 % from three factors. So a grade can appear today only if (a) the candle feed returns with most of the 50 names, or (b) the tab stays open and undisturbed 15+ minutes, the observer stops freezing, and futures support/resistance collect several retests. Every refresh restarts the clock (see finding 6).

These ceilings are my arithmetic from the weights in the code; the "realistic" Support & resistance figure is a judgement, not a measurement.

---

#### HIGH 4 — AVWAP "-100, 8/8": mechanically true, close to meaningless on expiry day

- The "previous-session line" is yesterday's whole-day average price and volume blended with today's (dashboard_anchors.py:220-221, `blend(p, v)`). On expiry morning an at-the-money option has lost most of its time value overnight, so price sits far below that line by construction: 25400 CE at 54 against 104.
- The score only asks "above or below the line" (insight-levels.js:278-297). For a call: calls below their lines count against, puts above theirs count against, futures below today's VWAP count against. All covered points point one way, so the reading is -100 regardless of how weak the information is. No adjustment for time decay exists anywhere in the path.
- "25400 CE and 25400 PE need complete 15m, 5m and 1m samples" (insight-levels.js:402): the 15/5/1 sequence needs, per contract, a previous-session line, **21 or more unbroken minutes** of once-a-second samples inside the observer (insight-levels.js:323; option_swings.py:71-99) and whole 15-minute blocks. Any second the observer misses (`slot > last + 1`, option_swings.py:138-141) parks the contract and punches a hole in its history. With the observer freezing for 17–39 s at a time, the sequence cannot complete. The strike also changes when ATM moves (25400 at 10:34, 25450 at 10:40), and a new strike needs its own 21 minutes.
- The sequence demands the opposite leg "held below its prior anchor for a full 15 m" and the bought leg "bounced" above its own (insight-levels.js:339-343). On expiry day both legs are usually below their two-day lines, so the "aligned" condition is rarely met; the pattern was designed for normal days.

**Correct design.** On expiry day anchor to today's 09:15 only, or state plainly that the previous-session line is not comparable; do not report -100 from a location test alone.

---

#### HIGH 5 — Queue change "4/7 peers": depth is subscribed around the morning strike, not the current one

- Depth is subscribed for the band centre ± 3 strikes (feed_breeze.py:499, `abs(k) <= HERO_BAND + 1`). Today's centre is **25550**, fixed at 08:52:37 (feed.log); depth exists for 25400–25700.
- The band moves only when ATM is 4 strikes (200 points) away for 30 s (config.py:81, 113; feed_breeze.py:799). No re-centre is logged today.
- The factor needs ATM, 1 ITM, 2 ITM, 1 OTM on both sides, i.e. ATM − 100 to ATM + 100 (insight-flows.js:154). At ATM 25400 that includes 25350 CE, 25350 PE, 25300 CE, none with depth → **4/7**. At ATM 25450 only 25350 CE is missing → 6/7. `/api/state` at 10:40:50 and 10:46:21 shows 25350 CE and PE with `depth_age_s: None`.
- So whenever the index sits 150 points from the morning strike the factor is capped at 85 % of its 30 points, and it cannot fix itself until the index moves another 50 points.

"3/8 tested" on Support & resistance: an option counts only after the browser tab has itself watched price leave a level by 2.5 widths, return and leave again within 90 s (insight-levels.js:135-152). It is browser memory, starts at zero on each load, and also needs fresh observer marks.

---

#### HIGH 6 — Almost all the history lives in the browser tab; a refresh, a second tab, or a 5-second hiccup wipes it

| Buffer | File | Needs | Wiped by |
|---|---|---|---|
| Stock prices, one per second, 905 slots | insight-stocks.js:13 | 60 s for 1 m, 5 min, 15 min for full weight | refresh, new tab, reconnect, blackout gap, clock going back |
| Option and futures queue frames, 65 s | insight-flows.js:23, 88 | 10 s (queue), 60 s (wing IV) | same, plus any gap over 5 s between state messages (line 65) |
| Chain list, up to 48 | insight-flows.js:23 | two chains, about 98 s apart | same, plus chain age over 135 s, call/put receipts over 5 s apart, stamps over 200 s apart (lines 34-48) |
| Support/resistance "desks": zones, 15-s bars, reactions | insight-levels.js:107 | 75 s of 15-s buckets, then a real retest; reactions expire after 15 min | same, plus 5 s gap (line 112) |
| Entry-evidence frames, 5 s | insight-model.js:117 | must be open before a trade triggers | refresh; a tab opened after the entry shows "Entry evidence unavailable" |
| Entry records | sessionStorage, insight-model.js:129 | – | survives refresh, not shared with a second tab |

The master switch (insight-model.js:166-168) resets all of them when state messages are more than 4.5 s apart. Today's state shows `gaps_today: 1, gap_s_today: 21.6`, so everything was wiped at least once by a feed gap. "Awaiting inputs · 0 % covered · 0/6" for the first seconds after load is this warm-up; "Need 1m pair" on Wing IV at 10:34 is the 60 s warm-up of a freshly loaded page.

**Correct design.** Keep these rolling histories in the engine (or the gateway) and send them with the state, so every tab shows the same thing immediately.

---

#### MEDIUM 7 — Open interest "Need next chain"

- Needs two accepted chain polls seen by this tab (insight-flows.js:205, 225).
- Polls are paced by the day's 500-call allowance: `max(90, time left / polls left)` (feed_breeze.py:287-301). Measured: stamps 295.56 s apart across three polls = **about 98.5 s per poll**.
- After any page load the factor is unavailable for up to about 98 s. That is what "Need next chain" was at 10:34.
- History is wiped when the chain is older than 135 s (line 34). One missed poll makes the chain about 197 s old, so one miss costs roughly 135 s → 295 s = two and a half minutes of "unavailable". The 200-s rule at line 48 is therefore never the one that bites; the 135-s rule fires first.
- No chain poll failed today: the five "poller: Error in get_quotes()" lines in feed.log (09:46, 09:50, 10:11, 10:23, 10:29) are the VIX quote, a different call (feed_breeze.py:632).
- Call and put are fetched one after the other; receipts were 3.94 s and 3.15 s apart in my two samples. The limit is 5 s (line 34). A slow second request wipes the history. Two samples are not a distribution; treat as a risk.
- With an undisturbed tab the factor should be available nearly all the time. In practice its availability is set by how often the page is reloaded.
- Small: the engine publishes 21 strikes centred on its ATM (24900–25900), the browser re-centres on spot at receipt, so one edge strike can drop out (20/21).

#### MEDIUM 8 — Wing IV "Need 1m pair"
Needs a frame exactly 60 s earlier, within 1.01 s (insight-flows.js:93-100, 288), futures within 50 points of then, Greeks under 2 s old at both ends. It is 60 s of tab warm-up. Risk: with the engine at 477 ticks/min a whole second can be missing, and one missing second at t − 60 gives "unavailable" for that paint. Not observed directly.

#### MEDIUM 9 — Editing the live dashboard during the session
- Every static file is served `no-store` (gateway.py:44-50). A refresh loads whatever is on disk at that instant. There is no build, no version stamp, no staging copy.
- Modification times today: held.js 10:10:31, twins.css 10:11:43, panels.js 10:30:25, insight-levels.js 10:34:06, insight-flows.js 10:35:35, index.html 10:36:32, insights.css 10:36:48, **app.js 10:41:43**, insight-model.js / insight-stocks.js / insights.js all 10:41:58.
- `git diff --stat` against the 02:53 commit: 8 files, 259 insertions, 75 deletions. Content: panel renamed "Market evidence" → "LIVE scores" and opened by default; new "Scores" jump link; held-trade strip moved inside the panel; the "Need 1m pair / Need next chain / Need 10s history / Awaiting retest" labels; requirement pills; "Compare eight premiums" table; OI levels table; a loosened AVWAP sequence test; the `matched()` rewrite and then its fix. So the wording the owner is reading was itself written this morning.
- Can a half-saved file break the page? Yes. The five insight scripts are separate files saved at different seconds. The author plainly expected mixed versions (`if(el('insBasket'))`, `?.` guards), so a mismatch between index.html and insights.js degrades rather than crashes. A file caught mid-write, or with a syntax error, kills that script: for an insight file the panel stays on "Waiting for market data"; for **app.js** (218 KB, the trade band and sounds) the whole dashboard is dead until the next good save. I saw no broken state; this is a risk, not an observed failure.
- Each refresh costs 60 s to 15 min of warm-up (finding 6).

#### LOW 10 — Smaller defects
- Two weight tables: engine HDFCBANK 10.38 %, dated file 10.87 %; the engine tags TCS, ITC, BAJFINANCE, HINDUNILVR "estimate".
- breadth_live.py:17-19 hard-codes the weights file, `ASOF = "2026-11-25"` and `VERIFIED = "2026-12-21"`. insight-stocks.js:35 is now only a date-format check, not a second copy of the date.
- The observer rejects any candle with zero volume (breadth_live.py:97), so a second with no trade is "no data" rather than "unchanged".
- Market hours are hard-coded: 09:15 (`OPEN = 33300`, insight-levels.js:9) and 15:30 in the observer (breadth_live.py:96) although F&O runs to 15:45 under the 7 Dec rules.
- Windows file collisions: my reader hit `PermissionError` twice (10:45:52, 10:46:16) while the observer swapped the file. The observer's own write gives up after 0.05 s (`must=False`, breadth_live.py:273) and every open tab asks the gateway to read the file once a second, so some writes are silently skipped.
- gateway.log is empty (last written 16 Nov); the gateway keeps no record of today.

---

### 2. Things that work correctly
- Queue change itself: the selected contract and the peers that have depth produce readings; essential-contract and bid-size checks behave as coded.
- Chain polling: every poll today succeeded, about 98.5 s apart, expiry matches (2026-12-22).
- Main feed: 143 streams subscribed, 0 rejected, `reconnects: 0`, feed LIVE.
- The panel refuses to grade on thin evidence, which is the safe behaviour. The fault is that thin evidence is today's permanent condition.
- The six weights add to 100; engine and browser agree on field names for every key I traced (`age_s`, `depth_age_s`, `depth_bid`, `depth_bqty`, `sbo`, `sso`, `imb_q`, `imb_o`, `ttq`, `iv`, `vega`, `chain_stamp_s`, `pair_skew_s`). I found no wrong-key or wrong-unit mismatch.

### 3. What I could not verify
- Whether the candle feed delivered all 50 names at any time today (no log; dead when I arrived).
- The exact minute it died (estimated 10:31–10:34).
- The root cause of the observer's freezes beyond "idle priority on a loaded machine": consistent with all evidence, not profiled. Defender scanning the once-a-second temp file is an untested alternative.
- Broker-side delay of one-second candles.
- What the tab did before 10:34: no browser access (per the brief), so "the 10:34 screenshot was within a minute of a page load" is an inference from "0 % covered" preceding it.
- How often call/put receipts exceed 5 s apart (two samples only).
- No project code was run; all claims about JS behaviour come from reading it.


---

# Appendix B2: the other dead panels

## B2: dashboard panels that are dead, withheld, greyed or wrong on 22 Dec 2026 (other than the six-factor LIVE score)

Reviewer B2. Read-only. Evidence read between 10:37 and 10:46 IST on 22 Dec. No project code was run; no file in the repository was changed. Two small read-only scripts and one GET of `http://localhost:8780/api/state` were used.

Every figure below names the file it came from. Where I could not verify something it is listed in section 3.

---

### 1. Findings, ranked

#### CRITICAL 1. The two indicator panels are computing on scrambled data, all day, and cannot heal until the engine is restarted

**What the owner sees.** "Indicator timing mismatch. 78 closed minutes · 108 history rows. Counts, phase scores and setups withheld until the indicator worker publishes aligned data." on both INDICATOR COUNT and INDICATOR BREACHES AND SETUPS.

**What the two numbers are.**
- "Closed minutes" = `nb`, the number of one-minute bars finished since 09:15 today. 78 at 10:33, 81 at 10:36. This number is right.
- "History rows" = the length of the day's bullish/bearish/sideways history lists (`hist.bull` etc.), which should be exactly one row per closed minute.

**The exact cause. It is not the 09:00 to 09:15 pre-open and not the 09:16 worker start.** It is a 15-minute change made in another file.

- Commit `f6916a6` (22 Dec 02:17, "Update four Summit paper accounts, market evidence dashboard and execution accounting") changed `apex/engine/avwap.py` line 36 from `NBAR = 375  # 09:15 to 15:30` to `NBAR = 390  # capacity through 15:45`. `avwap.load_prior` pads every earlier session's bars to `NBAR`, so each earlier day now arrives as 390 rows.
- `apex/engine/indicators.py` still assumed 375 rows per earlier day. In the committed version, `Book.table` says `d0 = NB * len(pri)` with `NB = 375` (line 25) and `WARM_DAYS = 2` (line 26). So it believes today starts at row 750. The real start is row 780.
- 2 earlier days × 15 extra rows = **30**. That is the whole difference: 108 − 78 = 30, and 111 − 81 = 30 three minutes later. It is a constant, so it never shrinks during the day.

**It is worse than a labelling slip.** In the same committed line, only the high/low/close/volume columns take the 390-row arrays; every other column (open, traded value, bid/ask quantity, option sums) is filled with 375 blank rows per earlier day. So for today's bars the close of a minute sits 30 rows away from the open of the same minute. Any reading that combines them is computed on mismatched minutes.

**Evidence in the live file** `apex/static/live/indicators.json`, read 10:36:53:
- `nb` 81, `t` "10:36", `hist.bull/bear/side` each 111 long.
- Newest "breach" stamped **11:06**, newest setup **11:01**, a reading "since" **11:06**, at a real time of 10:36. Every time label is 30 minutes in the future.
- `phase` is `null`: the phase-of-the-move block and its five scores are not produced at all.
- `count`: 0 bullish, 52 bearish, 25 sideways, **50 of 127 readings "off" (not ready)**.
- The file itself is fresh (30 s old) and says `ok: true`. The worker is alive; it is publishing wrong numbers, not failing.
- `data/logs/engine.log` has no indicator error today.

**Can it heal today?** No, not while this engine process runs. The engine started at 08:52:31 with the committed code. A fix exists only as uncommitted edits saved at **10:28:19** (`indicators.py`, `indpanel.py`), which a running Python process does not pick up. The edits measure each earlier day's real length and add checks that raise an error on any mismatch.

**Who added the "timing mismatch" check and when.** It is not in the committed `panels.js`. It is an uncommitted edit to `apex/static/panels.js` (lines 94 to 107), file saved **10:30:25 today**, i.e. written during market hours. Before that edit the page would have shown the wrong counts and the 30-minutes-ahead times as if they were good. So from 09:16 until whenever the owner's browser reloaded the new `panels.js`, the panels displayed wrong data without warning. The withhold message is correct behaviour; the data underneath is the defect.

**Why "worked before 19 Dec".** The `NBAR` change sits in the single large 22 Dec 02:17 commit (the previous commit touching these files is 14 Dec). `avwap.py` was last saved 22 Dec 00:57. I cannot tell from git which day between 14 and 22 Dec the working copy first carried 390.

**A risk to flag.** `indpanel.py` on disk now contains a new hard check in `build_view` ("Indicator timestamps disagree with completed minutes"). The engine's in-memory `Book.table` is the old one. If the indicator worker process is ever respawned today it will load the new `indpanel.py`, receive the old table, and raise. The panel would then change to "Indicator calculation unavailable". Mixed old and new code in one running system.

**Correct design.** One shared constant for "rows per session" used by both modules, or (as the uncommitted fix does) take each earlier day's length from the data. A start-up self-check that today's row count equals closed minutes, logged loudly in `engine.log`, so this is caught at 09:16 by the engine rather than at 10:30 by someone looking at the page. No tests existed for this; `tests/test_indicators_6dec.py` gained 40 lines today.

---

#### CRITICAL 2. Fourteen code files were edited during market hours while the system was live; the dashboard the owner sees depends on when the page was last reloaded

**Evidence.** Files under `apex/` with a save time after the 08:52:31 start (from file times, 10:46):

| Time | File |
|---|---|
| 10:10:31 | `apex/static/held.js` (new, untracked) |
| 10:11:43 | `apex/static/twins.css` (new, untracked) |
| 10:28:19 | `apex/engine/indicators.py`, `apex/engine/indpanel.py` |
| 10:30:25 | `apex/static/panels.js` |
| 10:34:06 | `apex/static/insight-levels.js` |
| 10:35:35 | `apex/static/insight-flows.js` |
| 10:36:32 | `apex/static/index.html` |
| 10:36:48 | `apex/static/insights.css` |
| 10:41:43 | `apex/static/app.js` |
| 10:41:58 | `apex/breadth_live.py`, `insight-stocks.js`, `insight-model.js`, `insights.js` |

`git diff --stat` at 10:45: 14 files, 387 insertions, 99 deletions, uncommitted. Several files changed again between my first look (10:37) and my last (10:46): `app.js` went from 217,773 to 218,373 bytes.

**Consequences.**
- Browser files are served fresh on every reload. Two reloads ten minutes apart give two different dashboards. Wording on existing panels is being changed live (Side watch badges changed from "STAY AWAY / CLEAR" to "OPPOSED / ALIGNED"; its footnote replaced; the trade table's conviction chip replaced).
- Python edits do not load until restart, so the code on disk no longer matches the code that is trading. The engine hash 7bc499a368cc describes what started, not what is on disk.
- `index.html` loads `held.js` and `twins.css` with `onerror="this.remove()"`, i.e. the page is written to tolerate these files being absent. They are not in git.

**Correct design.** No edits to served files during 09:15 to 15:30. Develop in a copy, deploy after the close.

---

#### HIGH 3. "All-in net unavailable · Missing exit timing or bid coverage" and "Depth net unavailable · 1/2 priced": a design flaw that will show "unavailable" on most days

**What the owner sees.** All four account cards show the same two lines.

**Where the strings come from.**
- Page: `apex/static/app.js`, `renderSummitLive`, lines about 1961 to 1968. "Depth net unavailable · N/M priced" when `depth_net` is null; "All-in net unavailable" when `funded_net` is null; "Missing …" is `funded_missing`.
- Engine: `apex/engine_main.py` `_conductor_view` lines 2517 to 2534 builds those fields. `depth_net` is given only if **every** closed trade is priced (`priced==len(marks)`). `funded_net` comes from `summit_net.balance`, which returns nothing once the latest trade carries a "missing" note.
- The note itself: `apex/engine/summit_net.py` line 79, `missing="exit timing or bid coverage"`. Depth pricing at exit: `apex/engine/paper.py` lines 1832 to 1846, calling `visible_bid` → `visible_fill` in `apex/engine/summit_entry.py` lines 87 to 103.
- All of this is new in commit `f6916a6` (22 Dec 02:17). The 21 Dec and 18 Dec journals have no depth or funded fields on any account trade, so **today is the first session it has run**.

**What was missing on today's two trades** (`data/paper/2026-12-22.json`, book `conductor`; the other three accounts hold identical records):

| | Trade 1: 25500 PE, 09:28:45 → 09:30:22 | Trade 2: 25400 CE, 09:56:23 → 09:57:26 |
|---|---|---|
| Exit rule fired (`exit_trigger_t`) | 09:30:20.039 | 09:57:25.023 |
| Paper exit filled (`t_out`) | 09:30:22.067 (2.03 s later) | 09:57:26.028 (1.00 s later) |
| Order-book packet used (`live_sell.depth_ns`) | 09:30:20.793, **0.75 s after** the trigger | 09:57:24.858, **0.165 s before** the trigger |
| Result | Priced: `depth_sell` 67.213, `depth_net_estimate` −14,365.11, `funded.net` −14,365.11, balance 85,634.89 | `depth_sell` null, `depth_net_estimate` null, `funded.missing` "exit timing or bid coverage" |

Nothing was actually missing from the market data on trade 2. The recorded order book at the exit (`live_sell.levels`) was 71.90 × 260, 71.85 × 585, 71.80 × 1,235, 71.75 × 1,170, 71.70 × 715: more than enough for the 975 units, and the packet was 1.17 s old. The estimate was thrown away by one rule: `visible_fill` line 99 rejects any order-book packet stamped earlier than the exit trigger (`stamp < round(earliest * 1e9)`).

**Why this is a design flaw, not bad luck.**
- The order-book packet for one option was 0.78, 1.27, 1.17 and 1.51 s old at today's four fills (`live_buy` / `live_sell` `depth_age`). The paper exit fills about 1 s after its trigger (21 Dec: 1.01, 1.00, 0.84 s; 18 Dec: 1.02, 1.00, 0.92, 1.24 s; field `exit_fill_delay_s`). A packet that refreshes roughly every 1.2 to 1.5 s must land inside a window of about 1 s. It will miss often.
- Counted across every book that carries these fields today: **180 closed trades, 77 priced (43 %)** as of 10:40.
- One miss poisons the day. `depth_net` needs every trade priced. `funded_net` needs an unbroken chain: after a miss `balance()` returns nothing, and `summit_net.buy` then marks every later entry "missing earlier balance". With 3 to 5 trades a day at about 43 % each, a fully priced day will be rare.
- The card shows only the newest trade's reason, and hides that trade 1 was priced at −14,365.11 (against a paper figure of −15,190.50 for the same trade).

**For information only (my arithmetic, not a system figure):** sweeping 975 units through the recorded book gives about 71.86, roughly −13,050 before charges on trade 2, against the paper figure of −13,065.

**Correct design.** Accept the newest order-book packet within a stated age (say 2 s) and show that age; or wait for the first packet after the fill and price on that. Show a partial total ("1 of 2 priced: −14,365") rather than nothing. Do not let one unpriced trade blank the day's carried balance; carry the paper result for that leg and mark it.

**Separate observation.** All four "accounts" hold the same two trades, same lots, same prices, same −28,255.50. Today the four cards carry no comparative information.

---

#### HIGH 4. Entry review and the entry journal live only inside one browser tab; nothing is written to disk

**What it is.** `apex/static/insight-model.js` (`create()`, lines 118 to 218). The page scores each candidate contract twice a second while flat, keeps the last 5 seconds of frames in memory, and when a trade appears it "pins" the frame that was at most 1.25 s before the trigger.

**Persistence.** `window.sessionStorage` only (lines 134 and 155), under a key made of mode, champion, date, policy, features and fault flag. That storage belongs to one tab. It survives a reload of that tab; it is gone when the tab or browser closes; it is not shared with a second tab, another browser or another machine. Nothing reaches the engine, the journal or `data/`.

**What it shows for today's two entries.** It depends entirely on the tab:
- If the tab was open, connected and receiving state at 09:28:43 and 09:56:21, each trade shows the reading pinned before the trigger.
- Otherwise each trade shows: "Entry evidence unavailable. No matching pre-trigger observation was captured in this tab." (`insights.js` line 177). It can never be backfilled (comment at `insight-model.js` line 114).
- Even when captured, the brief says the LIVE score showed "Awaiting inputs · 0 % covered" at first load and "Grade withheld" at 10:34. With the score withheld, the entry record carries "observed points · Grade withheld", not a grade.

I cannot read the owner's browser storage, so I cannot say which of these the owner's tab holds.

**"Where the points came from"** (`insLedger`): a table of the current frame's six factors, for/against/missing/net. Blank whenever the LIVE panel is paused. **"How the score works"** (`insMethod`): static text in `index.html`.

**Correct design.** The engine should record the entry reading in the trade record at the trigger, as it already does for `signal_trig`, `edge_trig` and `weather_trig`. A review that exists only if a browser tab happened to be open is not a record.

---

#### MEDIUM 5. "Sound off" is the page's default, and the engine's speaker cannot be confirmed from the log

- `apex/static/app.js` line 30: `let sound = false`. `index.html` line 19 ships the button as "Sound off". It turns on at load only if the browser's `localStorage` has `apex.sound` = "1" (line 2160). So a first visit, a new browser profile, cleared site data, or opening the page under a different address (`localhost` and `127.0.0.1` keep separate storage) all start silent. Even when restored to "on", the browser needs one click or key press before it will play (line 2140 comment).
- The engine-side speaker (`apex/audio.py`, Windows PlaySound on a worker thread) loaded at start: `engine.log` 08:52:33, "ENGINE audio: entry 3.9s (recorded alarm), win 1.5s, loss 1.2s, learn 1.0s, premium 1.5s (recorded alarm)". `engine_main.py` calls `audio.play("entry")` and `audio.play("win"/"loss")` on account entries and exits.
- `audio.py` logs only failures (`_warn`, "audio: …"). There is no "audio:" warning line today, and no line per cue either. So the log shows no failure but cannot prove the four cues (09:28:45, 09:30:22, 09:56:23, 09:57:26) were heard.

Against the owner's rule that trade cues must always play: the engine speaker covers it only on the machine running the engine and only if its default output device is audible; the page does not cover it by default.

**Correct design.** One log line per cue played. Page default "on", with the existing "click once to enable" prompt shown prominently when the browser is blocking.

---

#### MEDIUM 6. "1 gap today" is a start-of-session artefact that appears every day

- `data/paper/events_2026-12-22.jsonl`: 09:15:00 "data gap: feed stale: futures quote 401 s old — entries paused until 20 s of fresh data"; 09:15:21 "data back after 22 s … entries resume". State endpoint at 10:44: `gaps_today` 1, `gap_s_today` 21.6.
- The same line is at 09:15:00 on 17 Dec (343 s), 18 Dec (320 s) and 21 Dec (378 s). The future does not quote between the end of the pre-open and 09:15, so the last quote is minutes old at the bell.
- Effect: entries are paused for the first 20 to 22 seconds of every session, and the header counts a "gap" that is not a feed fault. The owner cannot tell this one from a real outage (18 Dec had four real ones; 21 Dec had three plus a 09:00 "implausible futures jump").
- Also today in `data/logs/feed.log`: five "poller: Error in get_quotes(): Expecting value" lines (09:46:07, 09:50:09, 10:11:24, 10:23:30, 10:29:34). These are not counted as gaps.

**Correct design.** Do not start the staleness clock until the first quote after 09:15:00, or label it "opening pause" and leave it out of the gap count.

---

#### MEDIUM 7. `nifty_breadth.json` is a fresh file with nothing in it

- `apex/static/live/nifty_breadth.json`, 10:44: written 14 s earlier, `status` "Connecting to 1-second candles" (and "Candle feed disconnected" at 10:42), `stream` suffix 18 then 19, and **all 50 stocks have null readings** at that instant.
- `apex/breadth_live.py` `listen` (lines 130 to 175) reconnects whenever no candle has arrived for 35 s, and each reconnect resets the basket. The counter reaching 19 by 10:44 means repeated resets since 08:52.
- This feeds the "Nifty 50" factor of the LIVE score (another reviewer's subject) and explains "Nifty 23/50 fresh · Need 1m pair". Noted here because the file's time stamp looks healthy while its content is not.
- `breadth_live.py` was itself edited at 10:41:58 today.

---

#### LOW 8. "Flat · Conductor agreement, trade card and trade commentary appear when a position opens."

This is a fixed line printed whenever the account is flat (`insights.js` line 276). It is not a fault. For today's trades:
- `apex/static/live/agree.json` (last written 09:57:26) holds trade 2 with nine readings from 09:56:24 to 09:57:24 (27 books with, 5 against, 89 silent at entry; 67/5/49 at the end) and the closing result. So the agreement panel was fed during trade 2. It hides itself when the trade closes (`panels.js` line 332, owner's 11 Dec rule).
- `apex/static/live/trade_card.json` is `{"ok":true,"held":false}`, written 09:57:26, the correct "no trade held" state. It is overwritten, so what it showed during the trades cannot be recovered.
- `data/paper/commentary_2026-12-22.jsonl` (last written 09:57) has lines up to the 09:57:26 review card ("Out: −₹13,065 … Running total −₹28,256 on 2 swings").
- Trade 1 lasted 97 s and trade 2 lasted 63 s, so each of these panels was on screen for about a minute.

#### LOW 9. "Peer data 3/3" and "Paper accounts 4/4 loaded"

- "Paper accounts · N/4 loaded" (`app.js` line 1982): how many of the four books (`conductor`, `trial_summit`, `trial_plan_pressure`, `trial_entry`) the engine reports as active. Below 4, the missing card reads "Unavailable" with a dash for money.
- "Peer data N/3" (`engine_main.py` lines 2536 to 2550): how many of Bank Nifty, Fin Nifty and the heavyweight basket (basket needs 70 % coverage) currently have a reading. Below 2 the badge turns amber and adds "entry check needs 2"; the page's tooltip says incomplete data "leaves Summit rules in effect", and `summit_entry.py` line 341 does stop at fewer than 2 votes. Other amber states: "building history m/19 min", "Pressure source occupied", "Feed paused", "Entry history unavailable".
- Today at 10:44 (`/api/state`): peers Bank Nifty, Fin Nifty, heavyweights; history 5,323 s against 1,140 s required; not paused. Both badges are healthy.

#### LOW 10. Leftover files

`apex/static/live/shadow_books_8790.json`, `premium_hold_8790.json`, `indicators_8790.json`, all dated 7 Dec 19:33 to 19:34. They are from a run on port 8790. The page reads a `_PORT` file only when opened on that port (`panels.js` line 16), so the live page on 8780 never reads them. Harmless clutter.

---

#### Panel-by-panel: data source and whether it updated today (file times at 10:37 to 10:44)

| Panel (`index.html`) | Source | Updated today | Marked stale by the page? |
|---|---|---|---|
| Header, position band, paper accounts, LIVE scores frame | `/ws/state` (same data as `/api/state`) | Yes, live (10:44:05, 1.4 s behind) | Yes, pauses after 4.5 s without a new state |
| Who agrees with the trade | `live/agree.json` | 09:57:26 (event-driven) | Hidden when flat |
| Trade card | `live/trade_card.json` | 09:57:26, "held: false" | Hidden when flat |
| Trade commentary | state + `commentary_2026-12-22.jsonl` | 09:57 | Hidden when flat |
| Premium held up | `live/premium_hold.json` | Yes (10:37:00), 0 events | n/a |
| Side watch | `live/side_watch.json` | Yes (10:37:00) | Yes, "NOT CURRENT" |
| Forecast at a glance, Forecast | `live/forecast_lab.json` | Yes (10:37:08), `warm: false` | not checked |
| **Indicator count** | `live/indicators.json` | Yes (10:35:18), **content wrong** | Withheld by today's `panels.js` edit only |
| **Indicator breaches and setups** | same | same | same |
| OI money map | `live/money_map.json` | Yes (10:37:00) | Shows chain age over 5 min |
| Shadow books today | `live/shadow_books.json` | Yes (10:37:07) | "no fresh file" only if the file says not ok |
| Nifty 50 factor | `live/nifty_breadth.json` | File yes (10:36:47), **content empty** | Shown as "Need 1m pair" |
| Trigger, futures trace, ideas, straddle, hero contracts, walls, quant evidence, heavyweights, trades, comparison books, event tape | `/ws/state` | Yes, live | With the state |

---

#### Grade against "panels must be glanceable: dials and badges, not paragraphs"

| New panel | Grade | Why |
|---|---|---|
| Paper accounts (four cards) | C | Badge-like, but the key lines are small-print sentences ("All-in net unavailable · Missing exit timing or bid coverage"); the meaning sits in hover tooltips of 25 to 30 words. Four identical cards. |
| LIVE scores readout | D | Three figures, then up to three paragraphs of generated prose (`describe()` in `insight-model.js` builds sentences such as "The selected contract still needs fresh order flow and enough verified bid size for the full quantity."). Six factor cards each open into tables with captions. |
| Indicator panels in the withheld state | D | A 25-word sentence where a single red "WITHHELD · timing fault" badge would do. |
| Indicator panels when working | C | Three count tiles are glanceable; beneath them a 90-word "What the count has been worth" paragraph and a 60-word score note. |
| Entry review | F | Paragraph per trade plus a nested table; and it may be empty. |
| Where the points came from | C | A plain table, acceptable, but hidden in a collapsed section. |
| How the score works | F | Pure text. |
| Side watch (as re-worded today) | C | Two badges, good; the new footnote is a 45-word caveat. |
| Held strip (`held.js`) | B | Six cells "before → now" with colour. The most glanceable of the new items. |
| "Flat · Conductor agreement, trade card and trade commentary appear when a position opens." | D | A sentence explaining an absence. |

Overall: the new work adds sentences, captions, tooltips and collapsible sections. It does not meet the owner's rule.

---

### 2. Things that work correctly

- Engine and feed are up: state at 10:44:05 says feed LIVE, calls and puts 96 % live, lag 1.4 s, 0 packet errors, 0 recorder drops.
- Paper accounts 4/4 active, no account fault; peer data 3/3; entry history 5,323 s against 1,140 s needed.
- Shadow books, money map, premium held up, side watch and forecast files all refreshed within 10 seconds.
- Agreement file and commentary were written during trade 2 and closed out properly at 09:57:26.
- Trade 1's depth and all-in estimate worked end to end (−14,365.11, balance 85,634.89).
- The "timing mismatch" guard, though added in a hurry, does the right thing: it hides wrong numbers.
- The audio module loaded both recorded alarms at start with no warning logged since.
- The `_8790` leftovers are not read by the live page.

### 3. What I could not verify

- Whether the engine speaker was actually heard for the four cues: plays are not logged.
- What the owner's browser tab holds in its entry journal, and whether the owner's browser has sound stored as on or off.
- What the trade card showed while trades were held: the file is overwritten.
- For trade 1's agreement panel: `agree.json` now holds only trade 2.
- The exact day between 14 and 22 Dec on which the running code first used 390 rows per earlier session.
- Whether the uncommitted indicator fix is correct, and whether the indicator book rebuilds today's minutes after a mid-day restart: I did not run it.
- Which process runs `breadth_live.py`, and why its candle stream keeps dropping.
- The meaning of `warm: false` in `forecast_lab.json`.
- The exact refresh interval of the option order-book packets: inferred from four recorded ages only.


---

# Appendix B3: today's trades, refusals and the three additions

## B3: what the live account did on 22 Dec 2026 (expiry day), and whether the three additions did anything

Reviewer B3. Read-only. Nothing in the repository was changed, no project code was run.

Sources, all read once:
- `data/paper/2026-12-22.json` (journal, 13.9 MB, state as saved about 10:39)
- `data/paper/conductor_2026-12-22.jsonl` (the live account's own log, 173 rows) and the same file for 21 Dec
- `data/paper/trial_summit / trial_entry / trial_plan_pressure / conductor_s17 / conductor_four / conductor_m _2026-12-22.jsonl`
- `data/paper/events_2026-12-22.jsonl`, `decisions_2026-12-22.jsonl`
- `data/logs/engine.log` (124 lines dated 22 Dec), `feed.log`, `supervisor.log`
- `apex/static/live/shadow_books.json` (10:44:40)
- Code read for definitions only: `apex/engine/summit_entry.py`, `summit_policy.py`, `council/summit_turn.py`, `summit_net.py`, `summit.py` lines 27-104 and 425-486, `conductor.py` lines 1140-1166, `paper.py` 1815-1850, `premium_plan.py`.

Book names on the dashboard: Leader = `ts_c20_9y`, Opening range = `spot_orb45`, Pullback = `apex_edge`, Breakout = `noise_brk`, filler = `spot_pb45` (`apex/engine/summit.py:28`).

---

### The short answer

1. The account lost Rs 28,255.50 on two Leader trades, each stopped out in about a minute and a half or less (97 s and 63 s).
2. **None of ChatGPT's three additions changed anything today.** Advanced Entry read 11 signals and declined none. Plan could not own either exit, because both trades came from the Leader and Plan only applies to Pullback/filler pullback trades. Pressure never saw a signal, because its trigger book `summit_turn` produced zero signals all morning.
3. The four accounts are identical trade for trade, and so is the older shadow `conductor_s17`. Today's result is the 17 Dec rule set's result.
4. Every one of the 9 refusals came from an older rule (1 Dec and 15-17 Dec), not from the new code. 8 of the 9 turned away a trade that lost in its own book. The one winner turned away (+Rs 19,292 in the Pullback book) was missed because the account was sitting in the first losing Leader trade.
5. The account beat the Leader alone by Rs 27,388 (Leader alone: five trades, five stops, -Rs 55,643). The older rules are what saved that money.
6. The "All-in net unavailable" label is a real defect: one exit whose order-book snapshot was 0.17 s older than the exit decision blanks the card for that trade and for every later trade of the day.

---

### 1. Findings, ranked

#### CRITICAL 1: Advanced Entry cannot realistically veto. 18 readings in two sessions, 0 declines

**What the owner sees:** the lead account is called "Advanced Entry + Exits + Pressure", yet it trades exactly like "Original Summit".

**Cause** (`apex/engine/summit_entry.py:355-384`). A decline needs all of these at once:
- at least 6 completed three-minute paths (`MIN_PATHS = 6`, line 18), else "fallback";
- `weak` paths (line 373);
- `against >= 2`: at least two of BankNifty future, FinNifty and the heavyweight basket moved against the trade in the last minute (line 377);
- `reversal` or `absorbed` (lines 368-372);
- and NOT `protected` (line 379). `protected` is true when two or more peers back the trade, or the option's own bid beat its old ask over 15 s or 60 s, or the opposite option retreated while the future pushed (lines 355-356).

The signals this account takes are breakout and pullback triggers. They fire because Nifty just moved that way, and the peers move with Nifty. So "two peers against" almost never happens at the trigger, and "protected" is almost always true.

**Evidence, today (11 readings, `conductor_2026-12-22.jsonl`, event `entry_model`):**

| Time | Book | Contract | Status | Action | Paths | Reached / cleared | Protected | Reversal | Absorbed | Weak | Peers against / backing | Source book's own result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 09:28:43 | Leader | 25500 PE | eligible (TAKEN) | fallback | 4 | n/a | yes | n/a | n/a | n/a | 0 / 3 | -15.5 % |
| 09:30:00 | Pullback | 25550 PE | not evaluated (account occupied) | fallback | 4 | n/a | **no** | n/a | n/a | n/a | 3 / 0 | **+20.4 %** |
| 09:32:03 | Pullback | 25550 PE | blocked upstream | fallback | 5 | n/a | yes | n/a | n/a | n/a | 0 / 3 | -10.3 % |
| 09:32:12 | Leader | 25500 PE | blocked upstream | fallback | 5 | n/a | yes | n/a | n/a | n/a | 0 / 2 | -14.8 % |
| 09:43:27 | Leader | 25500 PE | blocked upstream | keep | 8 | 5 / 6 | yes | no | no | no | 0 / 3 | -16.6 % |
| 09:44:00 | Pullback | 25500 PE | blocked upstream | keep | 7 | 4 / 4 | yes | no | no | no | 0 / 3 | -10.2 % |
| 09:56:21 | Leader | 25400 CE | eligible (TAKEN) | keep | 7 | 3 / 6 | yes | no | no | no | 0 / 3 | -15.8 % |
| 09:56:34 | Pullback | 25400 CE | not evaluated (occupied) | keep | 7 | 1 / 3 | yes | no | yes | yes | 0 / 3 | -10.4 % |
| 10:04:16 | Opening range | 25500 PE | blocked upstream | keep | 15 | 6 / 11 | yes | no | no | no | 0 / 3 | -12.0 % |
| 10:04:39 | Pullback | 25500 PE | blocked upstream | keep | 8 | 1 / 2 | yes | no | yes | yes | 0 / 3 | -11.4 % |
| 10:26:31 | Leader | 25400 CE | blocked upstream | keep | 14 | 4 / 6 | yes | no | no | yes | 0 / 3 | -15.1 % |

Counts today:
- Readings: 11. Eligible triggers (passed the older rules): 2. Blocked upstream by older rules: 7. Account occupied: 2.
- Fallback (warm-up, fewer than 6 paths): 4, all before 09:33. Evaluated: 7.
- "Protected" flag true: 10 of 11; all 7 evaluated readings were protected.
- `protected_override` (the safeguard actually overruled a decline): 0. In all 7 evaluated readings peers-against was 0, so there was no decline to overrule.
- Declined: **0**.

The model's own quality flags had no value today: all 7 evaluated signals lost in their source book; it marked 3 "weak" and 4 "not weak". The single reading where the model was not protected and peers were 3 against (09:30:00) was the day's only winner, and it was in warm-up anyway.

**Cumulative since 21 Dec** (`conductor_2026-12-21.jsonl` has 7 readings): 18 readings, 5 fallback, 13 keep (12 by the "runner safeguard", 1 "insufficient joint evidence"), **0 declines**. Of the 5 eligible triggers in two days: 2 fallback, 3 keep. No `entry_declined` event exists in either day's log.

**Warm-up gap.** The model needs 6 completed three-minute paths, so on any day it is blind until roughly 09:35-09:43. Today the first trade (09:28:43, -Rs 15,190) was taken on "fallback".

**Code changed between the two sessions.** `summit_entry.py` was last written 22 Dec 01:32 and committed 02:17 (commit f6916a6). 21 Dec readings have no `reversal / absorbed / weak / protected_override` fields when protected; today's do. The version label stayed "entry-v1.1". The two days' readings are therefore not the same record format, under one version name.

**Who and when:** ChatGPT/Codex, docs 148-162, live from 21 Dec; edited again in the night of 21-22 Dec.

**Correct design (not built):** the veto condition must be reachable at the kind of trigger the account takes. Measure peers relative to Nifty's own move, not their raw sign. Test the rule on the saved tapes and show how many of the 257-odd past trades it would have declined before calling the account "Advanced Entry". Bump the version label whenever the record changes. Say on the card "0 declines in N readings" so the owner can see it is idle.

---

#### CRITICAL 2: Plan and Pressure were switched on but had nothing to act on

**Plan.** `summit_policy.py:122-128`: a trade gets a Plan exit only if its source is the Pullback or filler book, its type is "SPOT-PULLBACK" and it carries pullback data. Anything else gets `"source"`, meaning the source book's own exit. Both trades today were Leader trades. The log says so: `management ... plan: "source"` at 09:28:45 and 09:56:23, and both trades in the journal carry `exit_plan: "source"`. Both exits were the Leader's own "COUNCIL SL" (15 % stop). On 21 Dec all three trades were also `plan: "source"`. **Plan has owned zero exits in two sessions.**

**Pressure.** `summit_policy.py:298-299`: Pressure only wakes when the `summit_turn` book opens a position on the opposite side in that very second. Journal: `summit_turn` has 0 signals, 0 trades, capital untouched at 1,00,000. The account log has no `opposing_turn` and no `pressure_*` event today. (21 Dec had one `opposing_turn`, at 10:12:41, with `losing: false, agreed: false`, so it did nothing.) `summit_turn` needs a failed 15-minute range break plus both option quotes crossing their 15-second-old spread (`summit_turn.py:16-26`), which is rare. And the two trades lived 97 s and 63 s, so there was almost no time for it.

**Was summit_turn able to signal?** It is loaded (engine.log 08:52:37 lists "Summit features entry, plan, pressure", and the journal has the book). No error is logged. It simply never fired. I could not check, without opening tick tapes, how close it came.

**Correct design:** state on each account card how many times each feature acted today and to date. An account named after three features that acted zero times is the Original Summit under another name.

---

#### HIGH 3: the four accounts are identical again, and so is conductor_s17

Journal comparison of `conductor` against `trial_summit`, `trial_plan_pressure`, `trial_entry`: same two trades, same times, same contracts, same lots (19 and 15), same fills (79.40 → 67.10 and 84.85 → 71.45), same result -15,190.50 and -13,065.00, same capital 71,744.50. The only differences are bookkeeping fields (`entry_model`, `exit_plan`, `plan_day`, `source_instance`, the per-book quote snapshots). Their logs show the same 7 `rule_block`, 2 `occupied`, 2 `entry`, 2 `exit`.

`conductor_s17` (the account as it traded on 17 Dec, before any of this code): identical too, -28,255.50.

Two sessions, 5 trades, no difference between the four. Nothing can be learned about the additions from this comparison until one of them acts.

---

#### HIGH 4: "All-in net unavailable · Missing exit timing or bid coverage" and "Depth net unavailable · 1/2 priced"

**Cause** (`apex/engine/summit_net.py:75-79`, `summit_entry.py:97-100`, `paper.py:1836-1846`). The all-in figure accepts an exit order-book snapshot only if it was stamped at or after the exit decision.

- Trade 1: exit decided 09:30:20.039, order book stamped 09:30:20.793, fill 2.03 s later. Accepted. All-in net **-14,365.11** (buy 78.642, sell 67.213, fees 67.35 + 183.01).
- Trade 2: exit decided 09:57:25.023, order book stamped 09:57:24.858, which is **0.165 s before** the decision; the fill came only 1.0 s later and no newer book had arrived (book age at exit 1.17 s). Rejected: `funded: {..., "missing": "exit timing or bid coverage"}`, `depth_sell: null`.

Then `summit_net.balance()` (lines 10-17) returns "unknown" whenever the last trade has no balance. So **every later trade today will also be unpriced**: one miss blanks the all-in card for the rest of the day. The order book for these contracts refreshes roughly once a second, and the exit waits about one second, so this will happen on a large share of exits.

**My estimate for the missing leg** (using the rejected snapshot, 0.17 s early, levels saved in the journal: 260 @ 71.90, 585 @ 71.85, 130 @ 71.80): average sale 71.857; buy 85.24; fees 61.04 + about 158.14; net about **-13,268**. All-in day about **-27,633**, balance about 72,367. This is my arithmetic, not a system figure.

**Who:** ChatGPT's execution accounting (commit f6916a6, 22 Dec 02:17).

**Correct design:** if the book snapshot is a fraction of a second early, wait for the next one (as the Pressure exit already does) or price from it and mark the figure "approximate". Never let one missing leg wipe the rest of the day; carry the last known balance with a flag.

---

#### HIGH 5: the stated account result uses the last traded price and no fees

Capital 71,744.50 = 1,00,000 - 15,190.50 - 13,065.00. No fee is deducted.

| | Trade 1 (25500 PE, 1,235 units) | Trade 2 (25400 CE, 975 units) |
|---|---|---|
| Fill in | 79.40 | 84.85 |
| Bid / ask at that instant | 78.45 / 78.60 | 85.00 / 85.20 |
| Gap | paid 0.80 **above the ask** (Rs 988 against the account) | bought 0.35 **below the ask, under the bid** (Rs 341 in the account's favour, not achievable) |
| Fill out | 67.10 | 71.45 |
| Bid / ask at that instant | 67.25 / 67.45 | 71.90 / 72.10 |
| Gap | 0.15 under the bid (Rs 185 against) | 0.45 under the bid (Rs 439 against) |
| Result as booked | -15,190.50 | -13,065.00 |
| Fee estimate in journal | 250.51 | 218.25 |
| Booked result plus fees | -15,441.01 | -13,283.25 |
| Order-book basis incl. fees | -14,365.11 (system) | about -13,268 (my estimate, see finding 4) |

Day: booked **-28,255.50**; booked plus fees **-28,724.26**; order-book basis with fees about **-27,633**. Today the last-price fills happened to be slightly worse than the book, so the honest figure is a little better, not worse. The point stands that fills land outside the bid/ask in both directions: the Pullback book's 09:56:35 entry was 81.60 against a bid of 82.60, a full point under the bid.

---

#### MEDIUM 6: the first stop was a whipsaw, and the account then sat out the one winner

Trade 1 was stopped at 09:30:22 (bid 67.25) 97 s after entry. The account's own 180-second review of that same entry (event `entry_review`, 09:31:43) shows the position worth 85.68 a unit, net **+7,892**, 81 s after the stop. While the account was in that trade, the Pullback book's 09:30:00 signal (25550 PE) was refused as "account already in a trade"; that book made **+Rs 19,292 (+20.4 %)** by 09:31:49.

This is the Leader's 15 % expiry-day stop, an older rule, not new code. It is recorded here because it is the day's largest single cost.

#### MEDIUM 7: trade card says "Target reachability is unavailable: missing vega"

Both trades carry `premium_plan: {probability_status: "unavailable", missing: ["vega"]}` (`apex/engine/premium_plan.py:44-53`). Vega was available to the entry model at the same instant (2.57 and 2.31 in the `entry_model` reading). `premium_plan.py` reads `vega` from a place that does not hold it; the entry model gets it from `ctx["entry_greeks"]` (`summit_entry.py:312`). One more greyed-out item on the card. I did not trace which change introduced the mismatch (the file's last commit is 28 Nov).

#### LOW 8: account log files show 0 bytes in the folder listing

`trial_*`, `conductor_s17`, `conductor_four`, `conductor_m` logs listed as 0 bytes at 10:36 but hold 15-44 KB when read. The files are kept open and Windows shows the old size until they are closed. Not a fault, but anyone checking by file size will think the trial accounts logged nothing.

#### LOW 9: feed poller errors

`feed.log`: "poller: Error in get_quotes(): Expecting value" at 09:46:07, 09:50:09, 10:11:24, 10:23:30, 10:29:34. Five in 45 minutes. None coincides with an account trade. Belongs to the feed reviewer.

---

### 2. Timeline: every signal that reached the account

Rs figures in the last column are the **source book's own trade at its own size** (each book runs its own 1 lakh). They are not what the account would have made, and overlapping signals cannot be added together.

| # | Trigger | Book | Side / strike | Account did | Reason (exact text) | Rule and age | Source book's own trade after |
|---|---|---|---|---|---|---|---|
| 1 | 09:28:43 | Leader | PUT 25500 | **TAKEN** 19 lots @ 79.40 at 09:28:45 | | | SL 67.10 at 09:30:22, -15,190.50 (-15.5 %) |
| 2 | 09:30:00 | Pullback | PUT 25550 | refused | account already in a trade (via ts_c20_9y) | occupancy, `conductor.py:387`, old | 104.05 → 125.25, TARGET, **+19,292 (+20.4 %)** |
| 3 | 09:32:03 | Pullback | PUT 25550 | refused | summit: 30 other books' PE trades lost in the last 15 min | `crowd_lost`, `summit.py:478-484`, 15 Dec | 125.70 → 112.75, STOP, -11,784.50 (-10.3 %) |
| 4 | 09:32:12 | Leader | PUT 25500 | refused | regime: same side after the leader's losing trade (PE) | same-side, `conductor.py:1160-1164`, 1 Dec | 90.60 → 77.20, SL, -12,194.00 (-14.8 %) |
| 5 | 09:43:27 | Leader | PUT 25500 | refused | same side after the leader's losing trade (PE) | as above | 94.55 → 78.90, SL, -11,189.75 (-16.6 %) |
| 6 | 09:44:00 | Pullback | PUT 25500 | refused | summit: 55 other books' PE trades lost in the last 15 min | `crowd_lost` | 92.35 → 82.95, STOP, -10,387.00 (-10.2 %) |
| 7 | 09:56:21 | Leader | CALL 25400 | **TAKEN** 15 lots @ 84.85 at 09:56:23 | | | SL 71.45 at 09:57:26, -13,065.00 (-15.8 %) |
| 8 | 09:56:34 | Pullback | CALL 25400 | refused | account already in a trade | occupancy | 81.60 → 73.10, STOP, -9,945.00 (-10.4 %) |
| 9 | 10:04:16 | Opening range | PUT 25500 | refused | summit: Leader lost twice running, every book rests 30 min | `rest_all`, `summit.py:439-443` (30 min at `:100`), 15 Dec | 99.35 → 87.40, STOP, -11,651.25 (-12.0 %) |
| 10 | 10:04:39 | Pullback | PUT 25500 | refused | Leader lost twice running, every book rests 30 min | `rest_all` | 93.05 → 82.45, STOP, -9,646.00 (-11.4 %) |
| 11 | 10:26:31 | Leader | CALL 25400 | refused | same side after the leader's losing trade (CE) | same-side | 84.85 → 72.05, SL, -7,488.00 (-15.1 %) |

Breakout (`noise_brk`) and the filler (`spot_pb45`) gave no signal.

**Refusals by rule (all 9 have a counterfactual; no "no counterfactual" case today):**

| Rule | Refusals | Losers turned away | Winners turned away |
|---|---|---|---|
| Same side after the Leader's loss (1 Dec) | 3 | 3 (-14.8 %, -16.6 %, -15.1 %; Rs 30,871.75 at the Leader's size) | 0 |
| Crowd lost (15 Dec) | 2 | 2 (-10.3 %, -10.2 %; Rs 22,171.50) | 0 |
| Every book rests 30 min (15 Dec) | 2 | 2 (-12.0 %, -11.4 %; Rs 21,297.25) | 0 |
| Account already in a trade | 2 | 1 (-10.4 %; Rs 9,945) | 1 (+20.4 %; Rs 19,292) |
| **Total** | **9** | **8** (Rs 84,285.50 at source sizes) | **1** (Rs 19,292) |

**Were the refusals new code?** No. All four reasons are rules that existed before 19 Dec. Advanced Entry refused nothing.

**"The market fell, and puts were refused."** The fall of about 155 points was mostly at the open (previous close 25,555; spot 25,454 by 09:28; opening-range low 25,419.8). After 09:28 the 25500 put did not trend; it see-sawed:

79.40 (09:28:45) → 67.10 (09:30:22) → 90.60 (09:32:14) → 77.20 (09:35:07) → 94.55 (09:43:28) → 78.90 (09:52:05) → 99.35 (10:04:16) → 87.40 (10:05:47) → 78.30 (10:28:42) → 97.05 (10:33:08) → 86.5 (10:36)

Every breakout signal bought near the top of a swing. The puts refused at 09:32, 09:43, 09:44 and 10:04 all lost in their own books, and at 10:36 the 25500 put (about 86.5) was below every one of those four refused entry prices (90.60, 94.55, 92.35, 99.35 / 93.05). The refusals of puts were right today. The books that made money were mean-reversion ones (`n02_ctl_mr` +20,982 on 16 trades).

---

### 3. The two trades in full

| | Trade 1 | Trade 2 |
|---|---|---|
| Contract | NIFTY 22 Dec 25500 PE | NIFTY 22 Dec 25400 CE |
| Source book | Leader (`ts_c20_9y`), "COUNCIL EXP brk v=-20" | Leader, "COUNCIL EXP brk v=+20" |
| Trigger / fill | 09:28:43 / 09:28:45 (wait 1.94 s) | 09:56:21 / 09:56:23 (wait 2.01 s) |
| Lots / units | 19 / 1,235 | 15 / 975 |
| Entry price, bid / ask | 79.40, 78.45 / 78.60 | 84.85, 85.00 / 85.20 |
| Futures, spot at entry | 25,511.25, 25,453.7 | 25,507.0, 25,447.3 |
| Best gain | +1.65 pts (peak bid 80.25, 5 s in) | +0.15 pts (2 s in) |
| Worst | -12.15 pts | -12.95 pts |
| Stop level | 67.49 (15 %) | 72.12 (15 %) |
| Exit decided / filled | 09:30:20 @ 67.25 / 09:30:22 @ 67.10 | 09:57:25 @ 71.90 / 09:57:26 @ 71.45 |
| Exit bid / ask | 67.25 / 67.45 | 71.90 / 72.10 |
| Held | 97 s | 63 s |
| Exit reason | COUNCIL SL | COUNCIL SL |
| Result | -12.30 pts, **-15,190.50**, -15.49 % | -13.40 pts, **-13,065.00**, -15.79 % |
| Futures move against | 17.6 pts | 13.5 pts |
| Advanced Entry | **fallback** (4 paths, needs 6); protected yes; peers 0 against / 3 backing; no reached/cleared/reversal/absorbed/weak computed | **keep**, "runner safeguard"; 7 paths (direction-matched), reached 3, cleared 6; protected yes; reversal no, absorbed no, weak no; peers 0 / 3 |
| Review at 60 s / 180 s | -7,162 / **+7,892** | -12,163 / -9,685 |
| Plan | "source" (Leader's own exit) | "source" |
| Pressure | no opposing turn | no opposing turn |
| Old advisor panel at entry | 5 of 13 said no (coherence, force, order book, gamma room, regime "uncertain") | 3 of 13 said no (premium compressing, gamma room, regime "uncertain") |
| Card odds at entry | +20 % before stop: 35 in 100; stop first: 65 in 100 | 35 in 100; 65 in 100 |

The `entry_review` rows the dashboard showed at 10:27:31 and 10:29:31 belong to the **refused** Leader CALL of 10:26:31: -4,235 at 60 s and -11,216 at 180 s. They are a marking of a trade not taken, not a trade.

---

### 4. Comparison (journal as saved about 10:39)

| Account or book | Trades | Won | Result |
|---|---|---|---|
| **Live account `conductor`** | 2 | 0 | **-28,255.50** |
| trial_summit, trial_plan_pressure, trial_entry | 2 | 0 | -28,255.50 each |
| conductor_s17 | 2 | 0 | -28,255.50 |
| conductor_alpha | 4 | 0 | -40,924.00 |
| conductor_four | 4 | 0 | -41,392.00 |
| conductor_m | 6 | 0 | -58,266.00 |
| c20_9y alone | 5 | 0 | -55,643.25 |
| ts_c20_9y alone (Leader) | 5 | 0 | -55,643.25 |
| apex_edge alone (Pullback) | 5 | 1 | -22,470.50 |
| spot_orb45 alone (Opening range) | 1 | 0 | -11,651.25 |
| noise_brk alone (Breakout) | 0 | | 0 |
| spot_pb45 alone (filler) | 0 | | 0 |
| summit_turn | 0 | | 0 |
| Best shadow: itm_vw | 1 closed (+ 1 open) | 1 | +38,717.25 |
| Next: n01_absorb / n02_ctl_mr | 1 / 16 | 1 / 6 | +23,156.25 / +20,982.00 |
| Median of the 130 shadow books that traded | | | -22,246.25 |

Of 130 shadow books that traded, 74 did better than the account, 2 the same, 54 worse; 9 books were up and 126 down. Whole journal: 135 books traded, 680 trades, 550 lost (the dashboard's 134 / 660 / 537 was a few minutes earlier; `shadow_books.json` at 10:44:40 says 134 books, 725 trades, 590 lost, 9 up, 125 down).

The account did better than the Leader alone by Rs 27,387.75, better than conductor_alpha / four / m, and worse than the Pullback book alone, the Opening range book alone and the median book.

---

### 5. Engine log, 22 Dec

- 08:52:32 start, code 7bc499a368cc. 08:52:37 "LIVE PAPER champion=conductor conductor=entry_plan_pressure parallel=['trial_summit', 'trial_plan_pressure', 'trial_entry']"; rules listed; "Summit features entry, plan, pressure".
- 124 lines for the day; 111 are the once-a-minute timing line. **No error, exception, traceback, "fallback" or "unavailable" line, and no line from summit_policy, summit_entry or summit_turn.** No "observer" line dated today.
- Step time: slowest single step 626 ms (09:28:55 minute, the minute of the first entry); zero steps over 1 s all morning; save lag 0.
- Events file: 09:15:00 "feed stale: futures quote 401 s old, entries paused", cleared 09:15:21 (the pre-open gap, normal). 09:15:01 "no trade for 120 s on hero contracts".
- The entry model's faults are swallowed quietly: `summit_policy.py:172-173` turns any exception into a reading with `action: "error"`, written only to the account log, never to engine.log. None occurred today (no "error" action in the 11 readings), but a failure would not show in the engine log.

---

### 6. Things that worked correctly

- The engine ran clean and fast; both entries and exits were logged with trigger, fill delay, bid/ask and order-book levels.
- The older rules did their job: 8 losers turned away, and the account lost half of what the Leader alone lost.
- The Advanced Entry record itself is complete and honest: every reading saved with its inputs, including refused and displaced signals, with 60 s and 180 s follow-ups. It is a good measuring instrument. It is not a decision-maker.
- The four trial accounts run independently with their own cash and logs (they are not copies of one another; they simply made the same decisions).
- The all-in accounting, when it has both legs, is careful (walks real order-book levels, includes fees).

### 7. What I could not verify

- Whether `summit_turn` came close to a signal today (would need the tick tape).
- Bid/ask marks for refused signals beyond what the source books and the 60 s / 180 s reviews saved; no tick tape was opened.
- The all-in figure for trade 2 is my own arithmetic from a snapshot the system rejected.
- The journal was read once at about 10:39; later trades are not included. Figures for books with open positions exclude the open trade.
- Which change left `premium_plan` without vega.
- The dashboard's exact wording of each refusal was taken from the owner's description; the log text is quoted above.


---

# Appendix B4: operations, load and change control

## B4: Operations, process health and change control, live session of 22 December 2026

Reviewer B4. Read-only. Evidence gathered 10:36 to 10:50 IST. Nothing in the repository was changed, no project code was run, no process was started or stopped. Every figure names its source. Line numbers are from the working tree as it stood at about 10:45 (the tree was still being edited while I read it).

### Summary in five lines

1. The dashboard is being rewritten while the owner is looking at it. 17 files under `apex/` and `tests/` were saved between 10:10 and 10:42 today, during market hours; the gateway serves every one of them straight from disk with caching off, so each browser refresh loads a different page.
2. Codex is running Node jobs beside the live engine right now (a "paired" score comparison holding a connection to the live dashboard from 10:34:39, and a 17-width browser regression from 10:44:48). From 10:26 the engine's step time rose about tenfold and it is skipping 12 to 21 % of its ten-per-second steps.
3. The Nifty 50 candle observer is broken at this moment: 0 of 50 names, status flipping between "Connecting" and "Candle feed disconnected", its file up to 44 seconds old. It runs at Idle priority, so the machine load starves it. It writes no log. "23/50 fresh" is a data fault, not a threshold fault.
4. The two indicator panels are greyed out because of an overnight change (AVWAP history lengthened from 375 to 390 minutes) that nobody ran end to end. Codex wrote a fix on disk at 10:28, but the running engine and worker do not see it. The grey message itself was added to the page at 10:30.
5. The Forecast Lab started this morning from an 11 November learning state, because the state saved at the 21 Dec close contained empty values. It has lost about five weeks of learning.

---

### 1. Findings, ranked

#### CRITICAL-1. Live dashboard code edited throughout market hours, served instantly

**What the owner sees.** Labels, panels and wording that change from one refresh to the next; panels that were showing numbers at 10:25 and say "withheld" at 10:31.

**Evidence** (`find apex run_apex.py tests -newermt`, taken 10:36 and 10:46; engine start 08:52:32 with code `7bc499a368cc`, `data/logs/engine.log` line 16174):

Changed AFTER the engine started (all uncommitted, `git status`):

| Saved | File | What the change does (from `git diff`) |
|---|---|---|
| 10:10:31 | `apex/static/held.js` (new, untracked) | Held-trade strip, loaded by `index.html:341` |
| 10:11:43 | `apex/static/twins.css` (new, untracked) | Styling, loaded by `index.html:11` |
| 10:12, 10:36:48 | `apex/static/insights.css` | Styling for the new "requirements" pills, the eight-premium table, a "Scores" jump link |
| 10:28:19 | `apex/engine/indicators.py` | Fix for the indicator misalignment (see HIGH-1): prior days no longer padded, column lengths checked, `Book` takes a capacity |
| 10:28:19 | `apex/engine/indpanel.py` | Same fix; `build_view` now raises "Indicator timestamps disagree with completed minutes" |
| 10:28 | `tests/test_indicators_6dec.py` | Two new tests for that fix |
| 10:30:25 | `apex/static/panels.js` | Adds the "Indicator timing mismatch ... withheld" message; renames Side Watch badges STAY AWAY/CLEAR to OPPOSED/ALIGNED; rewrites Side Watch footnote; money-map hint fix |
| 10:31, 10:41:58 | `apex/static/insight-stocks.js` | Nifty 50 factor: lets a primary-feed quote stand in at both ends of the one-minute pair; passes the observer status to the page |
| 10:34:06 | `apex/static/insight-levels.js` | Support/resistance factor: relaxes when a pair counts as "tested" |
| 10:35:35 | `apex/static/insight-flows.js` | Open-interest factor: adds an OI levels table |
| 10:35, 10:41:58 | `apex/static/insight-model.js` | Passes bid size and flow readiness to the page |
| 10:36:32, 10:41:58 | `apex/static/insights.js` | The words the owner quoted: "Grade withheld", "Awaiting inputs", "Need 1m pair", "Need next chain", "N/6 factors", the "Compare eight premiums" table, the requirement pills |
| 10:36:32 | `apex/static/index.html` | Renames "Market evidence" to "LIVE scores", opens it by default, moves the held card, renames "Ten books, same ticks" to "Comparison books" |
| 10:41:43 | `apex/static/app.js` | The trades table badge (reach-card wording). This is the core script that also runs the trade band, sound and banner |
| 10:41:58 | `apex/breadth_live.py` | The observer now records why a connection failed instead of swallowing it |
| 10:42:21 | `tests/test_breadth_observer.py` | Test for that |

Changed overnight BEFORE the start (31 files, 21 Dec 19:53 to 22 Dec 02:47), all committed by Codex in three commits at 02:17, 02:41 and 02:53 (`git log`: f6916a6, a449907, c988723, author "unknown"): `engine_main.py`, `engine/paper.py`, `engine/conductor.py`, `config.py`, `feed_breeze.py`, `feed_core.py`, `table.py`, `gateway.py`, `breadth_live.py`, `dashboard_anchors.py`, `option_swings.py`, `interlock.py`, `run_apex.py`, `engine/avwap.py`, `engine/flow.py`, `engine/market.py`, `engine/levels.py`, `engine/alignment.py`, `engine/sidewatch.py`, `engine/sidewatch_samples.py`, `engine/trade_conviction.py`, `engine/dashboard_evidence.py`, `engine/summit_entry.py`, `engine/summit_policy.py`, `engine/summit_net.py`, `engine/summit_readiness.py`, `engine/council/__init__.py`, `engine/council/c20_9x.py`, `static/app.js`, `static/style.css`, `rules/nifty50_20261125.csv`. The last code file was saved at 02:47, six hours before the open. Today is the first session any of it has run live. The working tree at 08:52 equalled commit c988723, which is why the hash differs from last night's `ae4a331e58c8`.

**Why static edits reach the owner at once.** `apex/gateway.py:43-50` stamps `Cache-Control: no-store, max-age=0` on every response; `gateway.py:184-187` reads `index.html` from disk on every request; `gateway.py:319` mounts `apex/static` directly. There is no build step, no version stamp, no snapshot of the page taken at engine start. Whatever is on disk at the moment of a refresh is the dashboard. Several files that depend on each other were saved minutes apart (for example `insight-stocks.js` 10:31 and `insights.js` 10:36), so a refresh in between loads halves that were never meant to run together.

**Why Python edits are a different danger.** The running engine (pid 13268), feed (6984), observer (8912) and indicator worker (2852) loaded their code at start and do not see the edits. But:
- `apex/engine/indpanel.py:286-300` restarts the indicator worker from disk if it dies. A restarted worker would load the 10:28 code while the engine still runs the old code; the new `build_view` check would then reject every job from the old engine.
- `apex/feed_breeze.py:727-742` restarts the observer from disk if it exits. A restarted observer would run the 10:41 `breadth_live.py`, and the feed hands it the broker login.
- Any restart of the whole system today (a crash, a power blip, the owner closing the window) starts the engine on code that has never run, on an expiry day, with the account open.

**Who and when.** Codex/ChatGPT, 10:10 to 10:42 today, uncommitted. The Codex desktop app has been open since 21 Dec 23:10 (process list).

**Correct design.** Freeze the tree from the pre-open check to the close. The gateway should serve a copy of `apex/static` taken at start (or refuse to serve a file whose hash differs from the start manifest, and say so in a banner). The engine already prints a code hash; the dashboard should show it and show "files on disk differ from the running code" when they do. Development belongs in a second checkout on a second port.

#### CRITICAL-2. Codex is running Node jobs against the live session; the engine slowed tenfold from 10:26

**What the owner sees.** Nothing directly; the engine quietly does fewer steps a minute, and every low-priority helper falls behind (see CRITICAL-3).

**Processes found** (`Get-CimInstance Win32_Process`, 10:37 and 10:47):

| Started | PID | Command |
|---|---|---|
| 10:26:56 | 19856 / 11400 | `.codex\tools\activity\monitor.py serve "Live dashboard evidence and checks"` |
| 10:34:37 | 5612 / 4192 / **15356 node** | `monitor.py wrap ... paired --name "Compare the two score calculations" --detail "Same live publications, one read-only dashboard connection" -- node ...\Live-22Dec\paired.cjs ...\old 210 ...\sample2.json` (node at 189 MB) |
| 10:44:47 | 16696 / 21320 / **16568 node** | `monitor.py wrap ... ui --name "Isolated browser regression checks" --detail "Flat and held panels, 17 viewport widths. Local fixtures o..." -- node --require ...\idle.cjs research/design157/live_ui.cjs ...` |

So yes: beside the live engine, ChatGPT is running one Node job attached to the live dashboard and one browser regression. No pytest, replay or benchmark process was present at either look. `ChatGPT.exe` itself is the largest CPU user on the machine (pid 14452: 2,235 CPU-seconds, Above Normal priority; pid 17348: 1,836 s). I did not open the `.codex` folder.

**Engine speed** (`data/logs/perf_2026-12-22.jsonl`, one row a minute, and the "tick time" lines of `engine.log`):

| Window | Median step | 95th | Steps per minute | Steps over 300 ms |
|---|---|---|---|---|
| 09:36 to 10:08 (quiet) | 4 to 7 ms | 14 to 25 ms | 597 to 598 | 0 |
| 09:26 to 09:34 (opening trades) | 24 to 40 ms | 89 to 145 ms | 557 to 590 | 6 |
| 10:09 to 10:12 | 9 to 17 ms | 49 to 64 ms | 595 | 1 |
| 10:26 to 10:38 | 15 to 60 ms | 101 to 217 ms | 493 to 579 | 42 |
| 10:39 to 10:46 | 41 to 67 ms | 179 to 248 ms | 475 to 534 | 52 |

- Whole session to 10:47: about 100 steps over 300 ms, more than 90 of them after 10:26. None over one second. Worst step 781 ms in the 10:46 minute; before that 626 ms at 09:28 (the first entry; the `step:books` phase peaked at 567 ms).
- Between 10:26 and 10:47 the engine completed 10,508 steps where about 11,960 were due: roughly 12 % of its decision steps did not happen; the worst minute did 475 of about 598 (21 %).
- The slow phases after 10:26 are the ordinary ones (`step:books`, `step:one-hz`, `save books (shadow)` 137 to 216 ms, `publish` up to 110 ms), all stretched together. `thread_cpu_ms` in the 10:38 tail record is 281 ms on a 377 ms step: the engine was computing, not waiting on disk. That pattern is a starved processor, not a slow feature.
- The Forecast Lab shows the same thing independently (`data/forecast_lab/log_2026-12-22.txt`): loop p50 15 to 18 ms and 0 skipped seconds up to 10:22; p50 78 ms, 3 skipped at 10:32; **p50 148 ms, p95 901 ms, 42 skipped seconds at 10:42**.
- One GET of `/api/state` (100 KB) took 2.7 seconds at 10:46.
- Processor load read 85 % at 10:39 and 73 % at 10:47. Free memory 4.5 GB of 16 GB. The laptop is on mains (`BatteryStatus.PowerOnline = True`), which the owner's 10 Dec measurement found makes the engine 5 to 7 times slower by itself.

**Comparison with 21 Dec** (same perf file format; docs/163 section 18 quotes an over-300 rate of 0.22 % for that day): 21 Dec to 10:38 had 66 steps over 300 ms on 64,550 steps, largest 797 ms; today to 10:38 had 50 on 62,058. So until 10:26 today was the better day; the difference is that today's slow steps arrive as one continuous block that began at 10:26 and has not ended.

**Honest attribution.** The start of the slowdown (10:25 to 10:27) coincides with three things at once: Codex's monitor starting at 10:26:56, the sixth raw entry at 10:26:33, and Codex saving engine files at 10:28. The earlier bump at 10:09 to 10:12 coincides with Codex saving three static files at 10:10 to 10:12. This audit also began about 10:34 and its four reviewers add some load (two reviewer scripts were visible at 10:47). I cannot split the load between these from outside; what is certain is that the engine was at 5 ms until 10:25 and has been at 50 to 65 ms since, and that Node jobs started by Codex are running.

**Also on the machine:** trinetra (4 processes, from 08:52:50), vajra (08:53:05) and mythos (08:53:19), as every day.

**Correct design.** The 10 Nov rule already exists in `run_apex.py:117-123` (feed and engine at Above Normal priority). It is not enough when the competing program (`ChatGPT.exe` pid 14452) is itself Above Normal. A session lock file that development tools must respect, and an on-screen warning when steps per minute fall below 570, would have caught this in the first minute.

#### CRITICAL-3. Nifty 50 observer: 0 of 50 names, cycling connect/disconnect, starved, and silent

**What the owner sees.** "Nifty 23/50 fresh" (17/50 at first load), "Need 1m pair" on the Nifty 50 factor and on Wing IV, "25400 CE and 25400 PE need complete 15m, 5m and 1m samples".

**Measured** (18 reads of `apex/static/live/nifty_breadth.json`, 10:40:25 to 10:42:31):

| Time | File age | Status in file | Connection number | Names updated within 3.5 s / 10 s / 60 s / never |
|---|---|---|---|---|
| 10:40:25 | 39.0 s | Connecting to 1-second candles | 15 | 0 / 0 / 0 / 50 |
| 10:40:30 | 44.0 s | same | 15 | 0 / 0 / 0 / 50 |
| 10:40:35 | 1.9 s | same | 15 | 0 / 0 / 0 / 50 |
| 10:41:39 to :47 | 23 to 31 s | Candle feed disconnected | 16 | 0 / 0 / 0 / 50 |
| 10:41:51 | 3.1 s | Connecting | 17 | 0 / 0 / 0 / 50 |
| 10:41:59 | 2.5 s | Candle feed disconnected | 18 | 0 / 0 / 0 / 50 |
| 10:42:03 to :27 | 6.5 to 26.7 s | Candle feed disconnected | 18 | 0 / 0 / 0 / 50 |

In every one of 18 reads all 50 names were empty. The file, which should be rewritten every second, was between 1 and 44 seconds old. The connection counter stood at 15 to 18, which means about nine connection attempts since 08:52 (each attempt adds two).

**So "23/50 fresh" is a data problem, not a threshold problem.** The page falls back to the main feed for names the main feed happens to carry (`apex/static/insight-stocks.js:52-54`). The main feed subscribes 23 cash stocks (`data/instruments.json`), of which 18 are in the Nifty 50 list. That fallback explains a count of 17 or 18. A count of 23 means the observer delivered only about five names at that moment. At 10:40 it was delivering none.

**Causes, in order of certainty:**

1. *Starvation (certain).* `apex/breadth_live.py:186` starts the observer at `IDLE_PRIORITY_CLASS` with the comment "Under contention the UI can wait". Confirmed live: pid 8912, priority Idle, 106 CPU-seconds in 1 h 50 min. On a machine at 73 to 85 % load an Idle process gets almost no time: its once-a-second file write stalled for up to 44 s, and a websocket that cannot answer its keep-alive is dropped by the broker.
2. *The same starved process also carries the option anchors.* `breadth_live.py:256-271` has this process sample the option table once a second for the "anchors" block in the same file (previous-session anchors, marks, swings). When it stalls, the 15m/5m/1m samples the scores panel asks for have holes. That is why a problem in a "Nifty stocks" helper also greys out Support and resistance and the AVWAP pair text. The browser additionally declares the whole file dead if it is more than 3.5 s behind the engine (`insight-stocks.js:46`).
3. *Any reconnect wipes all 50 names.* `breadth_live.py:75-80, 140, 163`: `reset()` clears every stored price on connect and again on disconnect, and a quiet 35 seconds forces a reconnect (line 158). One hiccup takes the count from 50 to 0, then the one-minute pair needs a further minute of unbroken data at both ends.
4. *Tight timing chain even when healthy.* It subscribes to 1-second candles (`"1SEC"`, lines 87, 143) on a second broker connection (`breezeapi.icicidirect.com`, path `ohlcvstream`, line 21, 145). A candle is rejected if it is more than 5 s old on arrival or has zero volume in that second (lines 20, 95-97); the browser then wants it no more than 5 s behind the engine's publish time (`insight-stocks.js:7, 53`). Candle close, network, the once-a-second file write, the once-a-second browser poll and the half-second engine publish already add up to 3 to 4.5 s. There is very little margin, and a stock that prints no trade in a given second sends nothing.
5. *Whether the broker itself is refusing the second connection* (connect at 10:41:51, gone by 10:41:59) I cannot tell, because of the next point.

**No log exists.** `feed.log` today has 14 lines and none mentions the observer: no start, no "connected", no count of names subscribed, no error. `breadth_live.py:160-161` (as running) swallows every connection error with `pass`; the child prints one line only if it crashes outright. The only evidence that it resolved all 50 names is `"resolved": 50` inside the JSON. Codex's 10:41 edit adds failure categories, which is the right idea, but the running observer does not have it.

**Preflight does not test this stream.** `run_apex.py:799-998` checks packages, the calendar, credentials, a REST quote, tokens, and the main `livestream.icicidirect.com` handshake. It never connects to `breezeapi.icicidirect.com/ohlcvstream` and never waits for a candle. The offline `check` only imports the module and counts 50 rows in the weights file (`run_apex.py:838-852`). `APEX_NIFTY50` is evidently not set to off (the child process exists; `breadth_live.py:176`).

**Introduced by.** Codex, in the 19 to 22 Dec work; `breadth_live.py` last saved 01:37 on 22 Dec and committed at 02:17. First live session today.

**Correct design.** Normal priority for anything a decision panel reads; anchors sampled inside the engine, not in a side process; keep the last price per name across a reconnect and age it out per name; log connect, subscribe count and disconnect reason to `feed.log`; one-minute bars from the main feed are enough for a one-minute pair; preflight must open the stream and see one candle.

#### HIGH-1. Indicator panels greyed out: overnight change never run end to end; fix on disk is not running

**What the owner sees.** "Indicator timing mismatch. 78 closed minutes · 108 history rows."

**Cause.** Commit f6916a6 (02:17 today) changed `apex/engine/avwap.py` from `NBAR = 375` to `NBAR = 390` ("capacity through 15:45"). The indicator table still assumes 375 minutes a day (`indicators.py:25`, `NB = 375`) and computed where "today" starts as 375 times the number of prior days. With two prior days each now 390 long, today is placed 30 rows too early: 108 minus 78 is exactly 2 times 15. Codex's own 10:28 diff states it: "AVWAP reserves space through 15:45. Padding is not elapsed time."

**Two consequences the owner should know.**
- From 09:16 (worker start) until the page was changed at 10:30, the two panels were not greyed: they showed counts, phases and setups computed on a table whose "today" began 30 minutes inside yesterday's padding. Those 74 minutes of readings were wrong and looked normal.
- The "withheld" message is new page code (`panels.js` diff, saved 10:30:25). The fix to the calculation (`indicators.py`, `indpanel.py`, saved 10:28:19) is not loaded by the engine (started 08:52) or the worker (pid 2852, started 09:16:00). So the panels stay grey for the rest of today unless the system is restarted, which would start untested code (CRITICAL-1).

**Worker health.** Alive, Below Normal priority, 238 CPU-seconds, 77 MB; `apex/static/live/indicators.json` is rewritten once a minute (10:35, then 10:43:14 when I looked). It is healthy and publishing misaligned data. It has no log at all: `indpanel.py:291-292` sends its output and errors to `DEVNULL`, and `indpanel.py:276-285` silently drops a job when it is behind.

**Tests.** `tests/test_indicators_6dec.py` existed before and did not catch it, because it built its own 375-long history; the two tests that would have were written at 10:28 today, after the fault was live.

#### HIGH-2. Forecast Lab running on an 11 November learning state

**Evidence.** `data/forecast_lab/log_2026-12-22.txt`, 08:52:32: "state.json: unreadable: calibration rows do not match", the same for `state.prev.json`, then "state_warm.json: migrated v1 (kappa/z80 reset)"; `state_warm.json` is dated 11 Nov. Updates counter 405,904 today against 1,176,487 at the 21 Dec start (`log_2026-12-21.txt`).

**Cause.** The state saved at the 21 Dec close (`state.v3.2026-12-21.json`, 15:45) has `obias: [null × 7]`, with `kappa` at its floor 0.2 in six of seven horizons, `z80` 0.6 and `oscale` 3.0 in all seven. `apex/forecast_lab/core.py:379-381, 482-484` rejects a calibration row that is not finite. So the Lab's calibration went non-finite during 21 Dec and the save wrote it out; both the main and the backup copy carried it.

**Who.** Not established. The Lab's own code has no commit since 9 Dec. 21 Dec was the first day of the new live account and inputs; whether a new input fed it an empty value I did not trace. The fault is that a state that cannot be loaded was allowed to overwrite both good copies, and that the fallback to a five-week-old state is one line in a side log and nothing on screen.

#### HIGH-3. No evidence the overnight code was tested as a whole, and none that today's was

- `.pytest_cache/v/cache/nodeids` was last written 21 Dec 05:04; the newest compiled test file under `tests/__pycache__` is 21 Dec 05:00. Codex runs Python with `-B` and may disable the cache, so this is absence of evidence, not proof; but there is no trace of a full suite after the 31 overnight files changed.
- The owner's build checklist (full suite, whole-engine test, gateway list, restart, parity) cannot have included a live-data run: the two faults above (observer, indicator alignment) appear within minutes of a real session.
- Three commits were made at 02:17 to 02:53 without, as far as the repository shows, the owner asking. The branch is `reach-card-28nov`, level with its remote, so they were pushed.

Tests by file changed (names and dates only, nothing run):

| Changed module | Test file | Test last saved |
|---|---|---|
| `breadth_live.py`, `dashboard_anchors.py` | `test_breadth_observer.py`, `test_option_swings.py` | 22 Dec 10:42 (during session), 00:57 |
| `engine/indicators.py`, `indpanel.py` | `test_indicators_6dec.py` | 22 Dec 10:28 (during session) |
| `engine/alignment.py` | `test_live_alignment.py` | 21 Dec 19:53 |
| `engine/sidewatch_samples.py` | `test_sidewatch_samples.py` | 21 Dec 20:10 |
| `engine/dashboard_evidence.py` | `test_dashboard_evidence.py` | 21 Dec 20:21 |
| `summit_entry/policy/net/readiness` | `test_summit_entry_21dec.py`, `test_summit_policy_20dec.py`, `test_summit_live_21dec.py`, `test_readiness_166.py`, `test_review_165.py` | 22 Dec 00:49 to 02:01 |
| `trade_conviction.py` | `test_trade_conviction.py` | 22 Dec 01:01 |
| `run_apex.py`, `interlock.py` | `test_install.py`, `test_wp6.py` | 22 Dec 02:51, 01:32 |
| `engine/indworker.py` | none names it | |
| `gateway.py` | named in several older tests; none dated after its 21:05 change | |
| `apex/static/*.js` (the eleven files changed today) | no Python test; Codex's Node scripts live outside the repo under `.codex\visualizations\...\Live-22Dec` plus `research/design157/live_ui.cjs` | |

Unit tests exist for nearly every new module. What does not exist is a test that starts feed, engine, worker, observer and gateway together on a recorded morning and checks that each panel fills.

#### MEDIUM-1. Replay left over from 21 Dec: gone now, but it was still in memory at 03:09 and the folder still says it is suspended

- `data/replay/batch/doc151/events.txt` ends 21 Dec 14:47:13 ("started 2026-11-03 pid 16932"). `pause` (15:49:14) records pid 16932 "stopped ... suspended in memory", parent 18388, 315 MiB.
- `history_health.json` was last written **22 Dec 03:09** and still names pid 16932 (156 MiB, priority 64 = idle). So the suspended replay worker and a watcher were alive until at least 03:09 this morning.
- Neither pid exists now (`Get-Process -Id 18388,16932` returns nothing), and no Python process on the machine predates 08:52:31. The machine has not rebooted since 19 Dec 04:12, so they were ended, not lost to a restart. No line anywhere records when or by whom; `events.txt` has no "stopped" entry and the `pause` file still describes a worker that no longer exists.
- Verdict: gone before the open, very probably at about 03:09. I cannot prove the exact minute.

#### MEDIUM-2. Feed: healthy, with five failed REST quotes and no record of anything else

`data/logs/feed.log` today is 14 lines:
- 08:52:32 start; session in 3.1 s; "121 instruments resolved (spot 25562.5, band centre 25550)"; "subscribed 143 streams (0 rejected batches)"; "websocket LIVE" at 08:52:37.
- Five lines "poller: Error in get_quotes(): Expecting value: line 1 column 1" at 09:46:07, 09:50:09, 10:11:24, 10:23:30, 10:29:34: the broker returned an empty body to a REST quote. No rate-limit message.
- No reconnect, no "gap", no "dropped" line. The live state agrees: `reconnects 0`, `rec_dropped 0`, `rec_backlog 0`, `packet_errors 0`, `lag_s 1.3` (`/api/state` at 10:46:35).
- No band re-centre line, although the at-the-money strike moved from 25550 to 25450 at 09:24:17 (`data/paper/events_2026-12-22.jsonl`) and trading has been at 25400 and 25500. Whether the depth band followed is not logged; I could not verify it.
- Chain by REST: 134 chain calls and 246 REST calls in all by 10:43 (`data/rest_ledger.json`); `chain_latest.json` written 10:43:36, the two legs 2.95 s apart. Against a 500-call day cap (`config.py:851`) that pace is fine.
- Engine-side data events: one "feed stale: futures quote 401 s old" pause at 09:15:00, back after 22 s, the same shape as 21 Dec (378 s) and so a daily artefact of the open; "no trade for 120 s on hero contracts 25550 CE/PE" at 09:15:01.
- As docs/163 said: "0 dropped" is the local recorder queue; the broker feed has no sequence numbers.

#### MEDIUM-3. Gateway and supervisor leave no trace

- `data/logs/gateway.log` is 0 bytes, last touched 16 Nov. So no error or uvicorn traceback was logged today; equally there is no access log, so 404s for static or live files, slow pushes and the number of connected browsers cannot be counted from any file. The gateway only knows its client count in memory (`gateway.py:56-57`, at most 16 per socket) and does not publish it.
- `data/logs/supervisor.log` today: two lines at 08:52:32 (Forecast Lab started, auto-stop note). No restart, no crash, no hung-engine line. The supervisor does not log the start of the feed, engine, gateway or their pids.
- `engine.log` today holds the start block, one WEATHER line and 114 per-minute timing lines. Trades, gaps and data warnings go to `data/paper/events_*.jsonl` only.
- Start lines show: live paper, lead account `entry_plan_pressure`, parallel `trial_summit`, `trial_plan_pressure`, `trial_entry`; Summit rules with `rest_brk` added and `iv_line` off; features "entry, plan, pressure". That is the default `run_apex.py:90-97` applies when no `APEX_SUMMIT_*` variable is set. The command line was `py -3.13 run_apex.py live`, so the full `preflight` in `ApexOptions.cmd:39` was not part of this launch; only the configuration self-check ran (`run_apex.py:1086`).

#### LOW-1. Disk and journals: normal

| File | Size at about 10:44 | 21 Dec full day |
|---|---|---|
| `data/paper/2026-12-22.json` | 15.1 MB | 19.8 MB |
| `data/ticks/2026-12-22.jsonl.gz` | 47.4 MB | 240.5 MB |
| `data/paper/forecasts_...jsonl` | 2.36 MB | |
| `data/paper/warm_...pkl` | 2.27 MB | |
| `data/paper/episodes_...jsonl` | 0.54 MB | |
| `data/logs/perf_...jsonl` | 0.21 MB | 0.87 MB |
| `engine.log` (all days) | 5.0 MB | |

Nothing is growing abnormally. The day book is already three quarters of yesterday's full size because 134 shadow books have made 660 trades; it is rewritten whole on each save, which is why "save books (shadow)" costs 137 to 216 ms under load. Save queue: 246 requested, 246 committed, 0 errors. Drive D: 67 GB free of 231 GB. 37 `conductor_*` journals plus three `trial_*` journals are being written.

#### LOW-2. The dashboard asks the internet for its fonts
`index.html:9` loads two font families from `fonts.googleapis.com`. A slow connection delays first paint of a trading screen. Old, not Codex's.

---

### 2. Things that work correctly

- The engine has run without a crash or restart since 08:52:32; no step over one second all session; books saved 246 of 246 with no error.
- Main feed: one login, 143 streams, no reconnect, no dropped packets, no packet errors.
- The code that started at 08:52 was exactly the committed tree; nothing was saved between 02:53 and 08:52.
- The paper-only interlock is still installed in the preflight path (`run_apex.py`, `interlock.install`).
- Gateway never caches, so there is no stale-page confusion of the opposite kind; live JSON is read whole before sending (`gateway.py:294-316`).
- The indicator worker and Forecast Lab are isolated processes; their trouble has not touched the trade path.
- The 21 Dec replay processes are not running.
- Codex's fixes written today are sensible in content (the indicator alignment fix is the right diagnosis; recording why the candle connection failed is the right addition). The objection is to when and where they were written, not to what they say.
- Until 10:25 today was a faster session than 21 Dec at the same hour.

### 3. What I could not verify

- Why the observer's connections end within seconds: starvation, the broker refusing a second stream, or both. The running code discards the reason.
- How many names the observer delivered earlier in the morning. There is no history; only the present file.
- The exact minute the replay processes ended, and who ended them.
- What `paired.cjs`, `idle.cjs` and `live_ui.cjs` do beyond their command-line descriptions. I did not open `.codex`, and did not read `research/design157/live_ui.cjs`.
- How the slowdown divides between Codex's jobs, `ChatGPT.exe`, the trading burst at 10:26, mains power, and this audit's own reviewers.
- Whether pytest was run overnight with its cache off.
- Whether the depth band re-centred after the strike moved.
- Number of browser clients, 404s and slow pushes: not logged anywhere.
- The environment of the running processes; inferred from the engine's start lines only.
- Why the Forecast Lab's calibration went empty on 21 Dec.
- Whether the owner asked for the three overnight commits.
