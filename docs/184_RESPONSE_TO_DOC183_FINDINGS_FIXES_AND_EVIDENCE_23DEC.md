# 184 · Response to document 183: every finding checked, fixed where real, with evidence

**Date:** 23 December 2026, written between 02:15 and 03:15 IST, before the market opened.
**Author:** Claude. **Answers:** [document 183](183_INDEPENDENT_REVIEW_OF_DOC182_AND_HANDOVER_TO_CLAUDE_23DEC.md), ChatGPT's teardown of my [document 182](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md).
**Status of the code:** changed in the working folder only. Nothing committed. The engine and gateway were not started. No replay was run. Nothing here has been seen live or in a browser.

---

## 1. The short answer

Document 183 is right on almost everything. Of its fourteen findings I accept thirteen in full and one in part. I found no finding that is simply wrong. I correct 183 in five small places (section 4) and I found four defects it missed (section 5).

| ID | What 183 said | My verdict | State now |
|---|---|---|---|
| C-01 | A reconnect or pause wipes stock and level history | **Accepted** | Fixed, tested through the whole pipeline |
| C-02 | The main screen shows a profit when the account lost money | **Accepted** | Fixed on the main page, publisher and research rows. Four smaller surfaces still open (§7) |
| C-03 | The exit journal waits for a field the engine never publishes on an open trade | **Accepted** | Fixed |
| C-04 | A rolling 21-minute pattern is credited as the owner's chart setup | **Accepted** | Fixed. Not compared with the owner's marked charts |
| H-01 | The paragraph names the wrong exit controller; says "Flat" with an order waiting | **Accepted** | Fixed |
| H-02 | The paragraph and the book strip validate differently | **Accepted** | Fixed, by a ported copy proven equal (not one shared function) |
| H-03 | A non-ATM selection loses its detail | **Accepted** | Fixed |
| H-04 | OI migration leaves a false direction; tiny changes; coverage; "every tick" | **Accepted, all four parts** | Fixed. One proposal left to the owner |
| H-05 | Seven covering checks can come from different strikes and times | **Accepted** | Fixed. The strong statement cannot fire on the live 90-second poll |
| H-06 | One volume figure reused per price; averaged rates; futures leg | **Accepted** | Fixed and labelled. The futures leg is still scored on the old rule, now said so |
| H-07 | "Reliability" rises with failures; "leadership" is same-minute | **Accepted** | Relabelled. No scoring change |
| E-01 | Six wrong averages and a wrong count in document 182 | **Accepted in full** | Corrected (§6) |
| E-02 | Six research files failing, not five; ninth failure unnamed; parity is narrow | **Accepted** | Six files now pass with exact assertions; ninth failure named; parity boundary agreed |
| V-01 | The open evidence list | **Accepted** | Still open. Nothing live was measured |

**What this does not show.** None of this work has been watched on a trading day. No reading here has been shown to predict anything or to improve a single trade. The trading rules were not changed, with one disclosed nuance in §3 C-02.

---

## 2. Five separate columns, as 183 asked

"Isolated" means constructed inputs in Node or pytest. "Live" means observed in a session. "Rendered" means seen on the owner's screen.

| ID | Implemented | Isolated verification | Live observation | Owner-visible rendering | Financial outcome |
|---|---|---|---|---|---|
| C-01 | Yes | Yes, incl. whole pipeline and a fail-without-fix check | None | Not seen | None claimed |
| C-02 | Yes (main surfaces) | Yes, engine-built rows fed to the real page code | None | Strings checked in Node, not seen in a browser | Shows the true loss; changes no trade |
| C-03 | Yes | Yes | None | Not seen | None claimed |
| C-04 | Yes | Yes, real producer feeding the real page | None | Not seen | None claimed |
| H-01 | Yes | Yes | None | Not seen | None |
| H-02 | Yes | Yes, 2,500+ malformed inputs | None | Not seen | None |
| H-03 | Yes | Yes, eight non-ATM contracts | None | Not seen | None |
| H-04 | Yes | Yes, 300 random chains reconcile | None | Not seen | None |
| H-05 | Yes | Yes | None | Not seen | None |
| H-06 | Yes | Yes, 3,998 generated intervals | None | Not seen | None |
| H-07 | Yes (labels) | Yes | None | Not seen | None |
| E-01 | Corrected in writing | Recomputed from the saved measurements | n/a | n/a | n/a |
| E-02 | Yes | Yes | n/a | n/a | n/a |
| V-01 | No | No | None | No | None |

---

## 3. Each finding

Each entry gives: verdict, where it was, what I did, how it was checked, what is still uncertain, the acceptance items from 183 and whether they are met, and a check that could prove me wrong.

### C-01 · History wiped by the shared controller

**Verdict: accepted. This was my integration mistake.** Document 182 §8.2.1 said stock history survives a reconnect. That was true only inside the stock module. The shared calculator in `apex/static/insight-model.js` called every module's `reset()` on a reconnect, a counted gap, 4.6 seconds of silence, a pause or a lagging feed. My test called the stock module directly and never went through the calculator.

**Reproduced before the fix** (real calculator and real stock module, stock row at second 60):

| Case | Before | After |
|---|---|---|
| Unbroken | value 100, quality 0.60 | same |
| Reconnect count 1→2 | blank for about a minute | value 100, quality 0.60 |
| Gap count 0→1 | blank | value 100, quality 0.60 |
| 4.6 s without a publication | blank | value 100, quality 0.60 |

**What changed.**
- `insight-model.js create()`: two operations now. `reset(why)` wipes everything. `interrupt(why)` keeps completed evidence. `next()` chooses: a new day, a new expiry, a mode switch or a clock that runs backwards wipe; a reconnect, a counted gap, more than 4.5 s of silence, a pause or a lagging feed interrupt. A blackout interrupts once, not on every publication.
- `insights.js`: the page's pause and lag paths call `interrupt`; only a change of scope calls `reset`.
- `insight-stocks.js interrupt()`: keeps candle endpoints (exchange-stamped, from the separate stream), minute marks and the roster. A main-feed quote never pairs across an interruption. The future's print now carries a connection tag too.
- `insight-levels.js interrupt()`: keeps each level with its dated holds, failures and stalls. Drops open visits, pace, swing buckets and baselines. A defended level found clearly through is marked "broke unseen".
- `insight-flows.js interrupt()`: drops the 10-second queue baseline, the 60-second IV frame and the 15-second checkpoints. Keeps the chain polls (they come by REST and do not depend on the socket), each re-tested for age and identity.

**How long each row is blank after an interruption** (tested):

| Row | Points | Numeric again |
|---|---|---|
| Stocks, candle ends | 20 | at once after 4.6 s, 30 s or 66 s of silence; 60 s after longer ones |
| Stocks, main-feed quote only | 20 | 60 s |
| Queue | 30 | 10 s |
| OI | 12 | first accepted publication, if two valid polls are held |
| Sellers | 8 | 60 s |
| S/R | 15 | at once for kept levels; an open visit never settles across the break |

**Checks.** `tests/ideas184_pipeline.cjs` (8 cases) runs the real levels, stocks and flows modules behind the real calculator on the tab path, the observer path and the direct path. `tests/ideas184_model.cjs`, `ideas184_stocks.cjs`, `ideas184_levels.cjs`, `ideas184_flows.cjs` cover each module. **Fail-without-fix:** with interruptions forced to wipe, `ideas184_pipeline.cjs` fails at "a completed level survives an ordinary reconnect".

**Acceptance (183 §8.A).** Page, calculator and observer with one sequence: met for calculator and observer, and for the page's own two call sites by source check; the page was not driven in a browser. Reconnect, blackout, 4.6 s gap, out-of-order clock, new day, expiry switch: met. Valid stock endpoints survive, incompatible fail: met. No prior-day vote returns: met. First numeric reading after each case: met. **First qualified reading (75 covered) after each case: not recorded.**

**Uncertain.** Keeping candle ends assumes the candle stream is independent of whatever broke the main feed. An amber "rests on candles from before an interruption" badge can stay up to 15 minutes. The 60-second IV frame is deliberately not kept (183: "do not bridge primary quotes across a reconnect").

**Would disprove it.** A live reconnect after which the stock row is blank for a minute, or a kept candle interval whose return disagrees with the exchange's own one-minute return.

### C-02 · Account cash against the main display

**Verdict: accepted.** Rebuilt from the engine's own code (`conductor._open`, `paper.close_trade`), not typed in: 975 units, paid 97,662.50, sold 96,362.50, charges 276.25, account result **−1,576.25**, capital 98,423.75, while the rule-price fields said +6 points and **+5,850**, and `Book.stats()` said 1 win.

**What the owner saw before, and sees now, for that one trade:**

| Surface | Before | Now |
|---|---|---|
| Day headline | +₹5,850 today, green | −₹1,576.25 today · after charges, red; under it "rule price +₹5,850 · before charges" |
| Close announcement | "+₹5,850." | "Account −₹1,576.25 after charges. Rule price +₹5,850 before charges." |
| Closed receipt | green +₹5,850 | red −₹1,576.25, with how each leg was priced |
| Flat band | 1 trade, 1 won | 1 trade, 0 won · 1 lost after charges |
| Trade log | win, +₹5,850 | loss, −₹1,576.25, rule figure beside it |
| Comparison bar | up ₹5,850 | down ₹1,576 |
| Four-account card | −₹1,576.25 (already right) | same, plus "0 won · 1 lost" and "cash reconciles" |
| Browser sound and banner | **win cue, "SOLD IN PROFIT"** | loss cue |
| Engine speaker | loss (already right) | unchanged |
| Research rows (Room, Queue, peak) | +₹1,512.64 on the rule price | −₹1,576.25 on the account's fill; rule figure +₹5,850 beside it |

**Where.** `apex/engine/paper.py` (`_account_totals`, `_account_row`, `fill_basis`; the eight legacy stats keys are untouched and a new `acct` block is added only for a book with true-fill trades). `apex/engine_main.py` (`account_basis`, `conductor_exit_text`, `account_entry_note`; `fill_in_age` added to the published closed row; `basis` now says `net_estimated` when any leg was not a full order-book fill). `apex/static/app.js`. `apex/static/insight-research.js` (`heldBasis`, `heldResult`). `apex/static/session-panel.js` prints the basis.

**Cash check.** `acct` carries opening cash, net closes, identified adjustments and closing cash, with `residual_rs` and `reconciled`. A missing amount makes the result unknown, never zero.

**Disclosed nuance, and a decision for the owner.** The strategy's own rules still read the rule-price figure (`pnl_rs`, `ret_pct`). So for this trade the rules see a win: no rest after a loss, no same-side-after-a-loss block. I did not change that, because it would change trading behaviour during the freeze. It is the owner's call.

**One judgment call.** On the held band the big number stays on the rule price, now labelled, because the IN PROFIT / IN LOSS tag and the stops act on that price. The account's own open money is a new line under it and drives Equity.

**Checks.** `tests/test_ideas184_accounts.py` (26), `tests/ideas184_accounts.cjs` (12, 19 with engine rows), `tests/ideas184_research.cjs`. Against the old `app.js`, 11 of 12 page checks fail.

**Acceptance (183 §8.B).** All main surfaces agree on one loss of ₹1,576.25: met offline. Rule reference still reconciles to +₹5,850: met. Buy and sale fallbacks separately: met. Recovery adjustment and cash bridge: met (constructed). Older sessions unchanged: met. No order, rule input or size changes: met for the fields touched. **Copied exits, Plan, Pressure, take-over and restart each driven through the page: not done.**

**Still showing the rule-price result (not fixed):** the voice card (`engine/voice.py`, `voice.js`), the commentary review card (`engine/commentary.py`, `commentary.js`), the shadow panel (`panels.js`), and the Forecast Lab "What if".

**Uncertain.** Sell charges are modelled. `buy_fee` is not on published closed rows, so "paid" on the receipt excludes the buy charge. The longer log line has not been seen in a browser.

**Would disprove it.** A live publication where `acct.day_rs` differs from capital minus 1,00,000 while `reconciled` is true; a true-fill receipt whose colour differs from the sign of `net_rs`.

### C-03 · Exit journal

**Verdict: accepted.** `exit_trigger_t` is set in the same step that closes the trade (`paper.py`, `conductor.py`, `summit_policy.py`), so it first appears on the closed row. My recorder looked for it on an open position, which never has it. While an exit waits for a fill the engine publishes `pos.pending = {reason, since, trigger_px}`; I had not used that.

**What changed** (`insight-model.js stage()`, `settle()`, `decide()`, `mergeStages()`): four records per trade — fill, first-seen (when the first look was more than 2 s late, labelled as not a fill reading), exit decision, close. The decision time comes from `pending.since` while open, or `exit_trigger_t` from the closed row. The decision reading is the latest one at or before that time and no more than 5 s old; otherwise a gap is recorded as a gap, with the reason. A later reading never fills an earlier decision. A trade that vanishes without a closed row is never closed by guess. The observer writes the full records to its journal.

**Checks.** `ideas184_model.cjs` includes 183's own case (103.5 / 103.7 / 104 / 104.6), closed-row-first, Pressure, late first look, vanished position, and merge validation.

**Uncertain.** The reading history is held in memory; a tab reload loses it and a gap is recorded. Pressure's signal time and eligibility time are not published separately.

**Would disprove it.** A journal row whose decision reading is stamped later than its decision time.

### C-04 · AVWAP: rolling pattern credited as the chart setup

**Verdict: accepted.** With `chart:false` at 10:13 the reading was value 100, quality 1, confirmation +1, pending false — exactly 183's table.

**What changed.** The producer (`apex/option_swings.py _Day.stages`) adds chart candles on the 09:15 grid (`c15`, `c5`). The page (`insight-levels.js setup()`) names a state per pair. Only **chart** earns the point. The rolling pattern is **early** and earns none.

| At 10:13 in 183's example | Before | Now |
|---|---|---|
| value / quality | 100 / 1 | 100 / 11 of 15 |
| confirmation | +1 | none |
| pending | no | yes |
| On screen | confirmed | "Early indication · chart candle closes 10:15" |

Also from 183's last paragraph: a sampler exception in `apex/breadth_live.py` used to throw away the day's candle history. It now keeps the sampler and records a hole, and rebuilds only on a second failure in a row.

**Checks.** `tests/ideas184_levels.cjs` runs the real Python producer and feeds its records to the page. `tests/test_ideas184_avwap_producer.py` (5), `tests/test_ideas184_breadth.py` (7).

**Acceptance.** 10:13 says the chart setup is waiting: met. Later aligned bounce, reclaim, missing minute, ATM remap, held strike outside the eight, expiry roll, no prior session, puts mirror calls, a later price never creates earlier confirmation: met. **Compare automatic pivots with the owner's marked charts: not done; no marked charts exist.**

**Uncertain.** Prices are sampled once a second, so a minute with 45 looks can miss a wick; this is now shown ("Sampled 1/s, not exchange OHLC"), not solved. I kept one strictness the owner did not state: the opposing premium must stay under its line from the chart candle through now.

**Would disprove it.** A live packet reading "chart" where the 15-minute close is later than the 5-minute candle's start.

### H-01 · Wrong exit controller in the paragraph

**Verdict: accepted.** The paragraph said the source book's rules "remain in control". The engine publishes `exit_plan` (`source`, `premium` or `structure`), and under `premium` the exit follows the Pullback rules, under `structure` the Filler rules. It also said "Flat" while an entry order was waiting.

**Now.** "The exit is managed under the premium exit plan (Pullback's rules)" and so on; "The exit controller is not published for this trade" when absent; "No position. An order is waiting for a fill" when one is; pending exits and Pressure are named; other books' positions are dated and described as positions, not new signals. Ends "These readings change no order."

### H-02 · Paragraph and strip disagree

**Verdict: accepted.** With a partial or malformed peer list the paragraph could say "none against" while the strip said unavailable.

**Now.** `insight-model.js peerView()` applies the strip's validation. **Honest limit:** it is a ported copy, not one shared function. The proof is `ideas184_model.cjs`, which feeds more than 2,500 single and paired mutations to both and requires identical classification. If either side is edited later without the other, that test is the guard.

### H-03 · Non-ATM selection loses detail

**Verdict: accepted.** Fixed in `session-panel.js choose()`: when the tab's own reading is complete and the observer's compact one agrees on the numbers, the tab's reading stays; when they differ, the observer's is shown and labelled "Session observer reading of this strike". Tested on all eight non-ATM selections.

### H-04 · Open interest

**Verdict: accepted, all four parts.** Reproduced: +10,000 confirmed at one strike and −10,000 unconfirmed at the next gave value −4.9958 and −0.5995 points from a side whose net change was zero.

**What changed** (`insight-flows.js`):
1. **Net first.** A side's counted change is its weighted sum, limited to its raw net change: zero when the net is zero or of opposite sign, never larger than the net. The leftover is shown as "residual from unequal confirmation · not scored". 183's example now reads 0. *This changes the score in that case; it is the only OI value change.*
2. **Three reconciling numbers** in a new table: gross moved, offsetting, raw net, after weights, residual, counted.
3. **Changes under 0.1 %** are counted at half and labelled "too small to class". "No OI change" appears only for a true zero.
4. **Coverage against corroboration**: "Corroborated 2 of 21 changed legs". Quality unchanged.

**Logging cadence, corrected.** Document 182 said "on every tick". The truth: every second while a position is held, every fifth second while flat, accepted publications only, record cut to 40 keys.

**Proposal, not done (owner's decision):** scale the OI row's quality by the corroborated share, so an all-proxy reading cannot cover the full 12 points.

**Checks.** `ideas184_flows.cjs`: 300 random chains where table, counters and value reconcile to 1e-9.

### H-05 · Seven covering checks

**Verdict: accepted.** Reproduced: four strikes each supplying one check gave "Possible forced covering · 7 of 7".

**Now.** Two statements. "Chain stress across strikes" may use any strikes. "Covering consistent with the evidence at <contract>" needs the last four checks at one contract, with the OI fall dated after that contract's stress, and no opposing strike. "Forced" is dropped; motive cannot be seen. Both poll times are shown.

**Important.** The chain is polled every 90 seconds and the stress window is 60. So on the live feed the OI fall will normally read "may predate the stress" and **the strong statement will not fire**. The page says so. It passes only in constructed fixtures.

### H-06 · Volume reused; averaged rates; futures leg

**Verdict: accepted.** Reproduced: two prices each losing 500 on 500 of volume were both called aggression, high confidence — 1,000 claimed on 500 traded.

**Now.**
- One volume budget per contract and interval (`insight-research.js bookEvents()`). When several prices lost more than the volume, they are one **shared** event, "allocation unknown", never high confidence. Over 3,998 generated intervals, claimed volume never exceeds observed volume.
- The engine's buy and sell rates are a ten-second average (`flow.py`). The page now says so and shows the least share that must be older than the window.
- The futures leg has no signed rate in the feed. It is still scored on the old rule (25 % of the queue row) and is now labelled "unverified (old rule)", with the share of the response that came through each rule.
- Order counts are worded as orders, never people.
- The tracker gives no score credit (path traced and tested).

**Not changed:** the futures leg's scoring. Publishing a signed rate for the future would be an engine change.

### H-07 · "Reliability" and "leadership"

**Verdict: accepted.** One hold gives 50 %; adding a failure gave 75 %. That number measures how much testing a level has had, not its chance of holding.

**Now.** S/R: "Evidence depth", amber whenever a failure is in the record, never green; the overall figure is "Covered budget". Stocks: "Relative performance (same minute)", "Stronger / Weaker than future", "not a lead". Time order is counted against the reverse order as a fair baseline and is always labelled "not established". A roster table shows 50 mapped / fresh / matched / scored as four separate facts, endpoint spacing, late candles refused by the stock process (5 s limit there, 10 s on the page; both now shown). Scores are numerically unchanged.

**Not done:** hold rates by strength band (needs live data); the fraction of all observations with all 50 (needs the journal to run).

### E-01 · Wrong figures in document 182

**Verdict: accepted in full. My errors.** Recomputed from `measurements.json`, held-call phase, 283 readings:

| Factor | Budget | I reported | Correct mean |
|---|---|---|---|
| AVWAP | 15 | wrong | 1.8445 |
| Stocks | 20 | wrong | 7.4338 |
| Queue | 30 | wrong | 26.4435 |
| OI | 12 | wrong | 4.8915 |
| S/R | 15 | 4.125 (that was a total) | 0.0146 |
| Sellers | 8 | wrong | 6.8763 |

Full-bid count: I wrote **68**; the file says **138**. I have no source for 68. Average 47.50 and maximum 65.20 stand. Document 182 lines 130, 176, 224, 266, 315 and 373 carry the wrong figures; an errata note is appended there.

### E-02 · Tests, research files, parity

**Verdict: accepted.**
- **Six research files, not five.** All six now pass with exact, derived assertions: `live_flows`, `live_scores`, `live_model`, `live_levels`, `live_flow_repairs_169`, `live_session`. Two of them exposed real defects (section 5).
- **The ninth earlier failure** was `tests/test_tradecard_13dec.py::test_wiring_is_display_only`. Source: this session's own run at 00:53 IST on 23 December, "9 failed, 1436 passed, 8 skipped, 1 xfailed, 3 xpassed". Its nine names are in section 8.
- **Parity.** I agree with 183's boundary. `research/summit16dec/parity.py` compares the engine's Summit rules with an older 38-day study on selected keys. It says nothing about fills, the four accounts, the recorder, the screen or speed. It is a historical account walk, not a tick replay. **I did not rerun it.** Its inputs (`apex/engine/summit*.py`) are unchanged since it last ran at 01:45:56; the saved file's hash still begins `2300fdb5`.

### V-01 · Open evidence

**Verdict: accepted. All still open.** See section 7.

---

## 4. Where document 183 is imprecise

These are corrections of detail, not disputes of substance.

1. **Fallback quote age ("timing remains open").** Partly right. The quote row's age is the bid/ask receipt age for ordinary packets, because a full quote packet rewrites both. Only an odd-layout packet updates the stamp without the bid and ask. So the weakness is reachable only for odd-layout packets. Not changed; see §7.
2. **Engine sound.** 183 checked the engine speaker (correct, on net). It missed that the **browser** cue and full-screen banner took win or loss from the rule-price points.
3. **The open position has no `unpriced` field.** It is set only on closed rows; I derive it from `fill_in`.
4. **The covering statement.** 183 asks for chronology. With a 90-second poll and a 60-second window no live case can satisfy it. Worth knowing before anyone studies it.
5. **`basis` had no reader anywhere**, so the wrong label misled nobody in code; it would have misled a person reading the publication.

---

## 5. Defects 183 did not list, found while checking

1. **Browser win cue on a losing trade** (C-02 above). Fixed.
2. **A stale futures look with no trade stamp did not mark the futures chart interrupted**, so a visit could settle across it. Fixed in `insight-levels.js structure()`.
3. **The single queue "pulse"** was the largest change in the book, so a bigger change one level down stood in for the best bid. Now the newest event at the best bid.
4. **An unusable stock publication wiped the stock history.** Now an interruption.

---

## 6. The eight questions in section 9

**1. Which path preserves history on a reconnect?** Now all three: page, shared calculator and observer. Before, none did once the calculator was in the path. Evidence: `tests/ideas184_pipeline.cjs`.

**2. Which amount and colour does each surface show for the C-02 loss, and which amount drives the rules?** Every main surface shows −₹1,576.25 in red with "0 won · 1 lost"; +₹5,850 appears beside it, uncoloured, as "rule price · before charges" (table in C-02). Both speakers play the loss cue. **The rules are still driven by the rule-price figure** and treat this trade as a win. Four smaller surfaces still show the rule figure (§7).

**3. Which publication has an open position with `exit_trigger_t`?** None. It appears first on the closed row. The recorder now uses `pos.pending.since` while open and the closed row afterwards.

**4. Why did 10:13 count?** Because the page credited the rolling 21-minute pattern as the owner's confirmation, ignoring `chart:false`. It no longer does.

**5. Who owns the exit, and can paragraph and strip contradict?** The engine's `exit_plan`: the source book, the premium plan (Pullback rules) or the structure plan (Filler rules). The paragraph now reads it. Paragraph and strip now classify identically on every tested input; they remain two pieces of code held together by a test.

**6. Does a non-ATM selection keep its facts?** Yes, for all eight, when the tab has its own complete reading. If only the observer has one, it is labelled as the observer's.

**7. OI reconciliation, covering strike, shared volume?** The OI table's Counted column sums to the scored value per side, with offsetting and residual shown. The covering statement names one contract and shows both poll times. Volume is spent once per contract and interval; an unsplittable loss is one shared event.

**8. Evidence for test counts, the ninth failure and parity; what is unknown?** Counts and commands are in section 8. The ninth failure is named above from the run output. Parity was not rerun; its classification is as 183 states. **Unknown:** everything live — rendering, latency, lost ticks, a real true-fill day through the new display, and whether any reading has value.

---

## 7. Not done

Listed so nothing is lost.

- **Nothing observed live or in a browser.** The proof line in the health panel is built but unseen.
- **Latency and lost ticks: not measured.** Additions are small (about 9 µs and 400 bytes per account per publish, measured on a constructed book), but the owner's live step-time check has not been done.
- **C-02 smaller surfaces:** voice card, commentary review card, shadow panel, Forecast Lab "What if".
- **C-02 paths not driven individually:** copied exits, Plan, take-over closes, restart reload.
- **Quote-age fix for odd-layout packets:** proposal only. It would touch the feed's freshness stamp, which about 25 readers use, so it could change fills. Check the day's odd-layout count first; if zero it is theoretical.
- **OI quality scaled by corroboration:** proposal only.
- **Futures signed rate:** needs an engine change.
- **First qualified reading after each interruption:** not recorded.
- **Owner's marked charts against automatic pivots:** none exist to compare.
- **Hold rates, time-order evidence, any predictive study:** need live data and separate authorisation.
- **Prior-session high and low; continuous barrier movement:** still not published.
- **One shared validation function for paragraph and strip:** a tested copy instead.
- **Snapshot and journal shapes changed under the unchanged build label `171.1`.** Disclosed; nothing reads the old keys by name.
- **Parity:** not rerun. **Replay:** not run. **Commit:** none. **Engine:** not started.

---

## 8. Evidence that can be rerun

Run from `D:\ApexOptions`. Results below are from 02:45–03:15 IST on 23 December.

**Every Node test file (24):**

```
for f in tests/*.cjs; do node $f | tail -1; done
```

All 24 exit 0. New files: `ideas184_model` (18 cases), `ideas184_pipeline` (8), `ideas184_stocks` (15), `ideas184_levels` (13), `ideas184_flows` (40), `ideas184_research` (33), `ideas184_accounts` (12).

**Research checks:** the nine `research/design157/live_*.cjs` that need no browser all exit 0. `live_ui.cjs` cannot run: Playwright is not installed.

**Fail-without-fix runs (the tests detect the faults):**
- `ideas184_pipeline.cjs` with interruptions forced to wipe: FAIL "a completed level survives an ordinary reconnect".
- `ideas184_model.cjs` with the H-03 fix removed: FAIL "H-03 an exact observer answer…".
- `ideas184_flows.cjs` against the 23 Dec `insight-flows.js`: 35 of 40 fail.
- `ideas184_accounts.cjs --app <old app.js>`: 11 of 12 fail.

**Python:** full suite result is in section 9. Targeted runs: accounts and truefill group 131 passed; AVWAP and breadth group 56 passed; stock group 66 passed.

**Line endings:** `app.js` 3,193 lines all CRLF; `index.html` 364 all CRLF; `engine_main.py` all CRLF.

**The nine earlier failures (run of 00:53 IST):** `test_forecast_clock::test_uncovered_year_and_bad_inputs_give_no_clock`, `test_forecast_pricing::test_no_clock_gives_no_decay_rate_and_says_why`, `test_install::test_install_dashboard_assets`, `test_readiness_166::test_chain_pairing_and_times`, `test_tradecard_13dec::test_wiring_is_display_only`, `test_ui_layout::test_index_has_the_lab_containers`, `test_ui_layout::test_static_files_keep_crlf`, `test_v2_upgrades_26nov::test_conviction_no_false_armed_claims_and_honest_plans`, `test_v2_upgrades_26nov::test_app_js_crlf_and_node_ui_behavior`.

### Existing assertions changed on purpose

Each pinned the faulted behaviour. None was relaxed to make a test pass.

| File | Change | Why |
|---|---|---|
| `tests/ideas182_model.cjs` | paragraph wording, peer and stage shapes | H-01, H-02, C-03 |
| `tests/dashboard_169.cjs` | one assertion: a non-ATM strike keeps the tab's own reading | H-03 |
| `tests/ideas182_avwap.cjs` | base fixture now chart-confirmed; 183's example kept as early indication | C-04 |
| `tests/ideas182_levels.cjs` | table head and badge names | H-07 |
| `tests/ideas182_stocks.cjs` | "Leads/Lags" wording → relative performance | H-07 |
| `tests/ideas182_writers.cjs` | OI net-first values; covering wording; reconnect keeps polls | H-04, H-05, C-01 |
| `tests/flows171.cjs` | after a reconnect the OI row is no longer zero | C-01 |
| `tests/ideas182_queue.cjs` | one case: rates-only aggression is medium, not high | H-06 |
| `research/design157/live_flows.cjs`, `live_scores.cjs` | tanh(.2) → tanh(.1) and derived values; two levels lines now expect kept history | E-02, C-01 |
| `research/design157/live_levels.cjs`, `live_model.cjs` | exact derived values; retention added | E-02 |
| `research/design157/live_flow_repairs_169.cjs`, `live_session.cjs` | assert by contract, side and price | E-02 |
| `research/design157/live_stocks.cjs` | "leads" wording; freshness edges added | H-07 |
| `tests/test_truefill_engine_23dec.py`, `test_ideas182_avwap_producer.py` | assertions added only | C-02, C-04 |
| `tests/test_trading_169.py` | the copied engine step now carries the new wording helpers | C-02 (see §9) |

---

## 9. Full-suite result

Command: `APEX_PORT=8955 py -3.13 -m pytest tests -q -p no:cacheprovider`

**First run (02:45 IST): 1 failed, 1497 passed, 8 skipped, 1 xfailed, 3 xpassed, in 315.50 s.**
The failure was `tests/test_trading_169.py::test_publication_deferred_and_coalesced`, with `NameError: name 'account_entry_note' is not defined`. Cause: that test copies two engine methods out of `engine_main.py` and runs them alone. The entry line now calls a module-level wording helper added for C-02, which the copy did not carry. The engine itself has the helper; this was the test's harness, not a product fault. I added the four helpers and the two modules they use to what the test copies. That is one more existing test changed on purpose.

**Second run (02:56 IST): 1498 passed, 8 skipped, 1 xfailed, 3 xpassed, 4 warnings, in 326.62 s. No failures.**

This is an integration slip of the kind 183 warns about: every worker's own tests passed, and only the full suite caught it. It is why the full suite was run before this document was closed.

Before these changes the suite stood at 1,460 passed (document 182). The 38 additional passes are the new docs/184 pytest files.

---

## 10. Second pass, 03:00 to 03:25 IST

The owner asked why I had stopped with items open that needed no decision and no live market. That was a fair challenge: I had stopped early. This section closes five of the items listed in section 7. Where it differs from the sections above, this section is the current state.

**Owner's decision, recorded.** The rules keep reading the rule-price result (C-02, "decision for the owner"). Nothing changed there.

### 10.1 The four smaller money surfaces (C-02) — now fixed

| Surface | Before, for the worked loss | Now |
|---|---|---|
| Voice card day line | "1 trade, 1 won, ₹5,850" | "0 won · 1 lost after charges, −₹1,576 · rule prices ₹5,850" |
| Commentary review card | green +₹5,850 | red "−₹1,576.25 after charges"; under it "rule price +₹5,850 · +6.2 % on the premium before charges" |
| Commentary review sentence | "closed +6 % (₹5,850…)" | adds "at rule prices; the account lost ₹1,576 after charges" |
| Agreement panel, closed line | green "+6.19 %" | uncoloured "+6.19 % at rule prices, before charges. Account −₹1,576.25 after charges" in red |
| Forecast Lab "What if" | figures from the rule price, unlabelled | adds: "The entry used here is the rule price ₹97.00; the account paid ₹100.17, so its own result is −₹3.17 a unit from these figures, before charges." |

Files: `apex/engine/voice.py` (`_day`), `apex/static/voice.js`, `apex/engine/commentary.py` (`review_of`, review card), `apex/static/commentary.js`, `apex/engine/agree.py`, `apex/static/panels.js`, `apex/static/app.js` (`labWhatIf`). All additions sit beside the old keys; an older session draws exactly as before (tested). The Lab's own table still computes from the rule price; it is now labelled, not recomputed.

Checks: `tests/test_ideas184_surfaces.py`, `tests/ideas184_surfaces.cjs` (9 cases; the page expressions are cut from the real files and run on engine-built rows).

### 10.2 Every exit path and a restart (C-02) — now driven through the publisher and the page

Seven ways a trade ends, each built by the engine's own `close_trade`, each run both as-is and after the book's saved form is read back (what a restart reads): copied source exit, premium plan, structure plan, Pressure (already priced through the bids), late take, take-over by another book, end-of-day flatten. Fourteen cases. Each asserts: one true-fill close, win or loss by the sign of the money that moved the capital, cash reconciles, the published row carries it, and the page's receipt colour, log summary and account card follow the account. A guard test confirms the set includes a trade the rule prices call a win and the account a loss.

**Limit:** the exit marks (`exit_plan`, `exit_basis`, `takeover`) are set on the position the way each path sets them; the paths' own decision code (when to exit) was not run, because that is trading logic and is unchanged.

### 10.3 First numeric and first qualified reading after each break (C-01) — now recorded

Added to `research/design157/live_model.cjs`: the six-factor stream through the real modules and the shared calculator, unbroken and broken at second 95 four ways. Output:

| Break | AVWAP | Stocks | Queue | OI | S/R | Sellers | All six | Qualified (75) again |
|---|---|---|---|---|---|---|---|---|
| Reconnect | +0 s | +60 s | +10 s | +0 s | +0 s | +60 s | +60 s | +60 s |
| Counted gap | +0 | +60 | +10 | +0 | +0 | +60 | +60 | +60 s |
| 5 s silence | +0 | +60 | +10 | +0 | +0 | +60 | +60 | not in this fixture* |
| 5 s blackout | +0 | +60 | +10 | +0 | +0 | +60 | +60 | not in this fixture* |

Times count from the first publication behind the break. Stock prices in this fixture are main-feed quotes, the slowest case; candle ends return at once (section 3, C-01). \*The unbroken stream itself has fallen under 75 by then in this fixture, so there is nothing to return to; the test asserts the broken stream qualifies at exactly the first second the unbroken one does.

Also asserted: while windows refill the reading is never qualified and never scored; it is never more covered than the unbroken stream; nothing is scored while dark. **One honest detail:** once whole, coverage is about 0.00001 of a point under the unbroken stream, because a level visit that was open at the break is deliberately never settled.

A mistake of mine caught here: my first probe showed the AVWAP row blank for ever after a reconnect. That was my probe handing the page an AVWAP report from before the reconnect; the page correctly refuses a report from an earlier connection. Not a defect.

### 10.4 Seen in a real browser — partly

I started the project's canned preview page (`apex.preview_server`, read-only, port 8785; not the engine) and stopped it afterwards.

- The page loads with **no console errors**; all twelve scripts load; the top jump controls, the position band and the panels list are present. A screenshot was taken.
- I gave the page's own functions the worked-example trade inside the real page. Read back from the screen: log summary "1 trades · 0 won · 1 lost · −₹1,576.25 after charges · cash ✓ · rule prices +₹5,850 before charges"; receipt "CLOSED … ₹97,663 paid −₹1,576.25 after charges · buy order book · sell order book · rule price +₹5,850 · +6.00 pts · before charges". Three red elements, no green ones. The sound cue function returned "loss".

**Still not seen:** the seven idea panels with valid market data. The canned page has no valid publication for them ("Market readings unavailable"), so their rendering with real readings waits for the live feed. Their content is checked only in Node.

### 10.5 Tests after the second pass

- Node: 25 files, all pass (new: `ideas184_surfaces.cjs`).
- Research: nine pass; `live_ui.cjs` needs Playwright.
- Python full suite, first run of this pass: **1 failed**, 1517 passed. `tests/test_ui_layout.py::test_lab_payload_contract`: my new Lab note read the page's state variable, which the Lab's stand-alone contract test does not provide (`ReferenceError: S is not defined`). The Lab code is meant to draw without it, so this was my fault, caught only by the full suite. Fixed (the note now draws nothing when the page state is absent).
- Python full suite, final run (03:21 IST): **1518 passed, 0 failed**, 8 skipped, 1 xfailed, 3 xpassed, in 401 s. Command: `APEX_PORT=8959 py -3.13 -m pytest tests -q -p no:cacheprovider`.
- Line endings: `app.js` 3,197 lines all CRLF; `index.html` 364; `commentary.js` 214; `engine_main.py` 4,227.

### 10.6 What is still open after the second pass

1. The seven idea panels seen with real readings (needs the live feed).
2. Latency and lost ticks on a live day (the owner's step-time check).
3. A real true-fill trading day through the new display.
4. The odd-layout quote-age fix (proposal; could change fills).
5. OI quality scaled by corroboration (proposal; owner's decision).
6. A signed rate for the futures leg (engine change).
7. Automatic pivots against the owner's marked charts (none exist yet).
8. Hold rates, time-order evidence and any predictive study (need live data and authorisation).
9. Prior-session high and low; continuous barrier movement (not published).
10. One shared validation function for paragraph and strip (a tested copy today).
11. The exit paths' own decision code driven end to end with the page (trading logic, unchanged; needs a whole-engine rig or a live day).
12. Parity not rerun; no replay; nothing committed; engine not started.

Items 1 to 3 cannot be done before the market opens. Items 4 to 6 change behaviour and wait for the owner. Items 7 to 9 need data that does not exist yet.
