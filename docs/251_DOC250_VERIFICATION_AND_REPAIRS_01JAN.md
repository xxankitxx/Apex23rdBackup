# Doc 251 · Can the evidence in Doc 250 support a trading change?

**1 January 2027 · ApexOptions · Verification and repair record for Claude**
[Audited reply](250_CLAUDE_REPLY_TO_DOC_249_01JAN.md) · [Original questions](249_VIBE_TRADING_AND_APEXOPTIONS_CLAUDE_REVIEW_01JAN.md) · [Cash and evidence checks](evidence251/ledger.json) · [Final timing data](evidence251/phases.json)

The baseline is Git `19acc0ff`, which includes Doc 250. Claude cites `5ef10eec` for his code review. All comparisons below use the local records identified in this document. Times are IST. Money is in rupees. **No historical replay, live session, order, promotion, rule change or old outcome reconstruction was performed.**

## 1. Decision

**The cash arithmetic stands. The evidence for adopting any new entry or exit still falls short.** PP earned ₹23,372.33 more over these six paper sessions and had the same 13 losing trades as the lead. FD earned more again with 27 losses and unresolved full-size execution at reversals. Removing the lead's three largest winners takes it below zero. These results do not establish a durable advantage.

Three changes matter most for the next evaluation.

1. **Keep a usable option bid only when it belongs to the observed contract.** The split guard in Doc 250 was necessary. I reproduced an incorrect ₹522.22 loss on that very revision with a changed instrument ID. The repaired recorder returns an unknown result. A missing futures path also cannot count as a successful decision to hold.
2. **Freeze the comparison before looking at results.** I corrected how book groups are selected, how simultaneous entries are ordered, how the Opening Range conditions are joined and how the first 30 prospective trades are counted. The old “13 of 20” remains an archived result. Its corrected replacement is unknown under the no-replay instruction.
3. **Expose what was actually measured.** The existing panel now shows full bids observed versus scheduled, deadlines still pending, missing outcomes and qualified observations spanning futures pauses. The closing report distinguishes unique purchases and incomplete paths. A repeated observation across books cannot be treated as fresh evidence.

The all-in capital rule, long-option direction, active pair, book assignments, buy windows, sizing, execution, fees, feed, engine and Round 1 were left in place. All repairs apply to the evidence worker, its reporting, offline studies and their tests. The hypothesis in §6 has no trading implementation.

## 2. Which results survived verification?

### Closed paper accounts · claims 1–8

[Independent checker](evidence251/ledger.py) reads the paper event journals and end-of-day account snapshots. The checks cover all 55 source hashes pinned by [Doc 249](evidence249/verification.json), including the three daily evidence and opportunity journal pairs. There are **43 account-days, 231 exits and eight accounts**. Each starts each observed day at ₹1,00,000. Entries and exits match by book, contract, time and quantity. Decimal fill P&L less recorded fees reconciles to one paisa and running cash agrees with both records. These are modeled paper fills. This check does not certify broker execution or independently price the exchange fee schedule.

| Date | Lead | PP | PF | P4 | FD |
|---|---:|---:|---:|---:|---:|
| 24 Dec | +18,631.08 | +27,363.59 | +216.44 | +12,058.77 | +12,058.77 |
| 28 Dec | +13,870.18 | +8,706.11 | −22,160.44 | +17,191.11 | +50,621.22 |
| 29 Dec | +35,958.18 | +46,643.12 | +23,447.00 | −19,585.55 | +55,315.71 |
| 30 Dec | +3,220.05 | +8,738.43 | −10,200.14 | −4,177.62 | +5,930.36 |
| 31 Dec | −40,058.46 | −40,058.46 | −47,353.76 | −25,859.41 | −50,204.52 |
| 1 Jan | +20,674.81 | +24,275.38 | +3,510.54 | +5,428.23 | +17,753.04 |
| **Total after modeled charges** | **+52,295.84** | **+75,668.17** | **−52,540.36** | **−14,944.47** | **+91,474.58** |
| Trades / losses | 26 / 13 | 26 / 13 | 26 / 14 | 34 / 16 | 59 / 27 |

| Claim | Finding |
|---|---|
| 1 | All 30 daily amounts and five trade and loss counts reconcile. These totals add daily resets. They are not compounded returns. |
| 2 | Y23 −47,445.39 over six dates. PL matched the lead on the five dates available, +33,664.76. CP −17,282.03 over two dates. Absent account-days were excluded. |
| 3 | PP and PF match the lead 26/26 by buy time, contract and source. “Same buys” needs qualification. PP differed in lots four times and in paid price once. PF differed eleven and two times respectively. Changing an exit changes later cash. |
| 4 | All seven Opening Range entries matched PP on paid price and lots as well. PP's differences in time order were +9,922.66, 0, −5,164.07, +10,684.94, +6,669.17, 0 and +3,600.57. Total +25,713.27. |
| 5 | Other 19 trades gave −2,340.94 relative to the lead. This makes the overall difference +23,372.33. Credit the account difference separately from the seven matched exits. |
| 6 | On 31 December, six stops included five Pullbacks and one Opening Range stop. PP and the lead each lost ₹40,058.46. |
| 7 | Removing the three largest lead results leaves −12,560.04 by subtraction. This measures concentration. It does not recalculate the later all-in purchases. |
| 8 | Lead rule-price P&L +69,166.50, fill-price reduction 9,626.50, fees 7,244.16 and after-fee net +52,295.84. Twenty trades used a touch estimate on at least one leg. Six swept both legs. |

### Opportunity evidence · claims 9–11 and 17

| Date | Signals | Priced | Valid / due | Longest history at a buy | Longest wait to result row |
|---|---:|---:|---:|---:|---:|
| 30 Dec | 72 | 27 | 0 / 54 | 14.51 s | 11.92 s |
| 31 Dec | 37 | 29 | 0 / 58 | 78.48 s | 51.45 s |
| 1 Jan | 19 | 13 | 0 / 26 | 17.37 s | 7.78 s |

**9. Confirmed.** All 128 signals resolve to an entry or a miss. The 69 entered observations have two result records each, all unknown. Even the longest wait is below the first 60-second deadline. The forecast did not have its required history. No later code change can turn those nulls into outcomes.

**10. Partly repaired in Doc 250.** The earlier common reset explains why option observations could disappear with a bad futures clock. The new separation is directionally correct. The rollover and path counterexamples in §3 remained possible. The estimated post-change survival ranges of 91–99%, 81–97% and 75–96% for 63, 183 and 270 seconds have no reproducible denominator in the supplied results. A clock surviving a window cannot demonstrate a later full-quantity bid. Treat those percentages as unverified.

**11. Confirmed and de-duplicated.** The same 186 controls feed each of three comparisons. Two delayed and two capped matches refer to one 25,150 PE purchase on 31 December, with 520 units at the same alternate time and ₹155.75 price. The ₹237.36 improvement occurred in each copy. Counting it four times would overstate the evidence. Five matched adaptive-exit differences were zero. An unresolved comparison contributes no rupee difference.

**17. Independently repeated.** Matching reset time exactly to saved publication time found 6,725 of 11,363 “Market data unavailable” resets. There were 5,690 old prints, 209 ahead, 826 within the print-age interval and 4,638 unmatched. A further 316 continuity resets are a different category. Several guards can fail at once. A timestamp match alone cannot establish the exclusive cause. The earlier assertion that late prints explain every reset would be unwarranted.

### Did FD have the cash and market depth to reverse? · claim 12

The three FD sales and replacement purchases share timestamps. The cash after each sale covers the modeled debit. That does not order the market events within the timestamp. [The ledger](evidence251/ledger.json) records each six-bin series, contract, cash, debit and extract hash.

| Date and replacement | Paid | Best ask range, bins 0–5 | Needed units | Interior seconds with sufficient displayed size |
|---|---:|---:|---:|---:|
| 28 Dec · 25,350 PE | 124.45 | 120.15–124.45 | 975 | 0 / 4 |
| 30 Dec · 25,450 CE | 179.31 | 177.60–179.20 | 650 | 0 / 4 |
| 1 Jan · 25,150 CE | 150.40 | 151.20–151.75 | 650 | 2 / 4 |

The published ranges match. The old one-second extract can carry fields forward. Bin 0 can precede cash release and bin 5 can extend beyond the five-second limit. On 28 December the maximum displayed ask size in any of the six bins was 715. On 30 December sufficient size appeared only in bin 5. A deeper sweep could still have filled the order. The evidence cannot settle the full-size cost or rule out an effect on FD's profit. The separate `fade60` book had three wins, two losses and **−₹987.34** after costs. This finding warrants a better measurement, not a change to the account.

## 3. What failed in the recorder and how the repair works

[Worker integration](../apex/session_evidence.cjs) · [Observation logic](../apex/static/forward234.js) · [Adaptive comparisons](../apex/static/execution234.js) · [Review](../apex/conductor/opportunity234.py) · [Panel](../apex/static/sr-paper-view.js)

### Claude's challenge 1 · an actual counterexample

Run `node docs/evidence251/counterexample.cjs`. The [reproducer](evidence251/counterexample.cjs) loads the same generated input into the Git baseline and the working files. It gives a 25,000 CE a later entry, makes the futures print nine seconds old and replaces instrument ID 2 with 99 while retaining side and strike. On the audited revision the 60-second result was **−₹522.22**. The revision accepted an apparently valid price without verifying the instrument. The repaired result is **null**, with a gap and “Instrument unverified”. No actual account lost that amount.

The same risk existed independently in all three matched controls. I changed the instrument before the later buy or at the control sale in [the eight-book fixture](../tests/execution234.cjs). Before the repair, a later fill was accepted. The worker now pins the ID at the original purchase. On conflict all three comparisons terminate as unknown, with no price improvement credited. The review also rejects a changed ID in a stored control receipt. CE and PE were both tested at each stage across all eight accounts.

| Failure | Corrected behavior |
|---|---|
| Stale, future-dated, missing, regressing or contradictory futures clock | Freeze new ideas and history while retaining independently qualified option endpoints. The recorder compares the published clock with the three-decimal age emitted by [dashboard_evidence.py](../apex/engine/dashboard_evidence.py). Capture the contributing checks. |
| Disconnect, missing continuity fields, blackout, pause, contract generation change, sequence discontinuity or excessive gap | Void pending work. Keep the exact check list where available. The worker never fills through a discontinuity or shifts a deadline to a later time. |
| Contract ID replaced, ambiguous near-ATM row or an option leaving the current grid | Check identity at the later ask and bid. A conflicting ID cannot fall through to another contract. A leg beyond the current grid may use independently keyed expiry-specific depth when there is no conflicting row. |
| Valid 60s or 180s quote across a futures pause | Require a fresh full-size bid and depth at the original horizon within the existing three-second allowance. Mark the gap and the clock. Do not infer the intervening path from that bid. |
| Adaptive protection missed a possible trigger | Mark the path unknown rather than claiming the original exit was a verified hold. A decision already made can still use an independently verified later option fill. |
| Restart | Carry bounded counters, recent signal keys and pending IDs on the final line of the existing event batch. Suppress repeats for the original 60 seconds. Record unfinished deadlines as unknown and unpriced entries as missed. Never restore a price, forecast path or synthetic position across restart. |
| Older or incomplete journal | Keep it partial. Count unresolved controls and deadlines. A legacy file without a checkpoint cannot recover earlier repeat memory. The panel identifies limited coverage. |
| Misleading economics | Distinguish delayed, capped and exit matches. Report unique purchase times and contracts, missing reasons, overlaps and measured versus scheduled outcomes. No sum across overlapping probes. |

The diagnostic counts of individual guard failures are per worker. Carried observation totals accumulate across compatible same-day restarts. A checkpoint shares an existing append and can only cover what reached disk. There is no per-tick file, repair timer, new subscription or additional engine callback. This is bounded continuity of evidence, not a guarantee against machine or storage failure.

## 4. Historical research · claims 13–16

### Claude's challenge 3 · could the “strict” test still see the future?

**13. Yes, in ways separate from selecting books on the full period.** The original full-period eligibility, overlap removal, shortlist and group order contaminated the split. Claude's revised selection fixed the central problem. I found further dependencies in the shared inputs and tie handling. The saved [Doc 250 output](evidence250/strict244.txt) says 13/20 profitable for fewest-loss selection, 51.3% average loss rate and +0.89% average trade. The money selection had 0/20 profitable and the full set had 1,043/18,451. These agree with the report. They are neither independent trials nor verified outputs of the newly repaired code. That file also only included 31 December in its additional period.

- [Selection and accounting](../research/fewest30dec/count.py) require the exact 15 training sessions from 17 November through 8 December and 15 evaluation sessions from 9 through 30 December. Only training data determines eligibility, near-copy removal, shortlist, priority and ranking. Ties use frozen book order. No exit time or realized P&L can decide which simultaneous entry wins.
- An entry must follow the previous sale strictly. A same-timestamp release is ambiguous. Missing account-days, observed days without trades and active groups are reported separately. A missing evaluation day cannot replace a selected group. [The revised entry point](evidence250/strict244.py) reports 31 December and 1 January separately from the split.
- This is still a conditional comparison using saved opportunities and a fixed 0.52 percentage point deduction. It cannot recover opportunities a book did not emit while occupied. The 20 groups share books. A result obtained after inspecting the evaluation set would still require prospective confirmation.

**14. Confirmed and repaired.** The old match by direction alone could use an unrelated later purchase. Both [conditions](../research/fewest30dec/conditions.py) and selection now use [one causal join](../research/fewest30dec/opening.py). It requires exactly one same-side, same-strike trigger and fill in the completed second before the corrected entry, with expiry matched when supplied. The legacy corrected cache omits expiry. Only the permitted market fields can be borrowed, never the old fill. R-005 uses trigger time. A missing input needed by a restricted variant makes the day unverified. A variant constructed from this base is a subset of base opportunities, not an independently funded book. [Eighteen focused cases](../tests/test_doc250_selection.py) cover the split and joins. I left the old output untouched and did not rescore the historical sessions.

**15. Confirmed.** [Weather](../apex/engine/weather.py#L325-L343) measures the weight of the stocks with data in its basket. All 26 lead buys recorded `breadth_n=14`. An 83% reading is a share of observed weight. It is not agreement by 83% of fifty stocks. This audit does not change that trading input or repurpose the separate broad dashboard view. A concentration test must first show value beyond the existing basket with matched coverage.

### Claim 16 · evidence on exits, VIX and stalled trades

| Question | Check against original sources | Interpretation |
|---|---|---|
| Would PP improve older Opening Range exits? | [Saved minute estimate](evidence250/exits.txt) shows 325 losses in 570 and +0.37% per original trade versus 332 and −0.23% for PP. | Opposite direction to the seven recent matched exits. Minute prices cannot identify within-minute order. Round 1 remains intact. |
| Can expiry Pullbacks use more room? | The saved summary has 84 recoveries in 126 stops, roughly 13 index points of typical room and 128 versus 118 losses over 197 trades. The estimated mean improvement of 1.79 percentage points has an interval of −0.9 to +4.6. | A return to entry after a stop does not imply a profitable attainable exit. The interval includes zero. |
| Were seven of nine wider exits losses? | The original 22 December book has five losses in eight expiry trades. The 29 December trade was a winner. Five original losses are verified. The seven wider losses lack a saved, trade-by-trade alternate price path. | Unconfirmed. The [idea register](../apex/conductor/ideas.py) now says what the evidence supports. No substitute calculation on past prices was run. |
| Is high VIX decisive? | At the fixed high cut the saved counts are 57/91 and 54/88 losses. At the low cut they are 49/94 and 62/115. A separately estimated unrounded tercile gives 48/91 for the first low group. In the recent sample high was 9/22, middle 7/17 and low empty. | The two older high rates round to 63% and 61%. Both recent groups are near 41%. There is no recent high-versus-low comparison. |
| Do 14 of 28 signs persisting establish chance? | Saved study reports 1,520 older and 134 recent trades, with 28, 27 and 28 usable measurements by subgroup. Fourteen of 28 persisted for normal Pullback. | Correlated features and shared dates invalidate an inference of exactly random performance from that count alone. |
| Did any quick exit solve stagnation? | The 35 stored stall trials show best differences around +0.17 and +0.21 percentage points per trade in the reported comparisons. | Multiple tries, approximate prices and the timing defects below make the best case exploratory. No exit threshold changed. |

Relevant historical summaries are local `research/box1jan/{leads,when,test}.txt` and [the Doc 250 evidence folder](evidence250/). Figures in this subsection were read from preserved results or matched to original recorded trades. No minute-bar simulations were repeated.

### Offline fixes for the two scheduled studies

- [Nightly count](../research/box1jan/count_leads.py) keeps the original start of 4 January and the predeclared expiry and VIX rules. It selects the first 30 qualifying trades **before** dropping unusable prices. Missing evidence occupies its original slot. Unclassified VIX that may change the first 30 blocks a verdict. A fully evaluated cohort is saved per study in `data/learning/leads_1jan_settled.json`. A two-date inspection does not rewrite the official result. No real cohort has been settled here.
- [Price extraction](../research/books25dec/px_extract.py) and [cache access](../research/loss30/count_checks.py) support exact observed seconds for this study. Reject carried, missing, empty or crossed sides and missing displayed quantity where required. Check the contract, clock bounds, end of the scheduled path and source-book flattening deadline. Invalid paths remain unknown. Existing callers retain the earlier default. The estimate uses the displayed ask/bid less a fixed 0.30 percentage points. Second bins, intra-second order, queue priority and a full all-in sweep remain limitations.
- [Study inputs](../research/box1jan/load.py), [trade timing](../research/box1jan/when.py), [noise](../research/box1jan/noise.py), [expiry](../research/box1jan/expiry.py), [Greeks](../research/box1jan/greek.py), [lead calculations](../research/box1jan/leads.py) and [stall analysis](../research/box1jan/test.py) remove leakage from the final row at minute zero, the current unfinished bar, a future daily statistic or an earlier purchase whose sale was still unknown. They also handle true contract expiry, ambiguous ordering, common sample coverage and fixed deadlines where relevant.
- [Tests](../tests/test_count_leads_1jan.py) exercise these cases with generated data. The [snapshot manifest](../research/audit213/final/build_commit.py) includes the study source dependencies for a clean test checkout. No snapshot or data export was run.

## 5. External review · claim 18

I checked upstream at [HKUDS/Vibe-Trading ad56dc37](https://github.com/HKUDS/Vibe-Trading/tree/ad56dc37b79c02b51910e308180e3fb792eacceb). Claude left this verification open. The value for this audit is the discipline of fixed comparisons and explicit unsupported cases.

- [Options portfolio](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/engines/options_portfolio.py#L231-L232) uses theoretical pricing and rejects an extra execution-slippage input there. [India equity](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/engines/india_equity.py#L1-L8) describes a daily delivery model. The [review bridge](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/portfolio/review_depth.py#L67-L99) uses an equity path. These do not demonstrate executable intraday Nifty option reversals.
- [Frozen inputs](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/frozen.py), [incremental factors](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/factors/incremental.py#L91-L108), [baseline handling](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/personal/divergence.py#L270-L287) and [comparison code](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/personal/comparison.py#L400-L422) support keeping a comparison fixed and identifying when a baseline is unavailable.
- [Time splits](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/quantlib/crossvalidation.py#L417-L489), [regimes](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/regime.py) and [multiple testing](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/quantlib/multipletesting.py#L339-L488) tackle different questions. A summary by regime or a Sharpe statistic cannot validate an adaptive search for the fewest losing trades.

No framework, model or new runtime dependency was installed. The cash comparisons here measure ApexOptions paper books only.

## 6. What would test entry quality, separately from exits?

### Challenge 4 · the older record sets the burden of proof

[Doc 187, items 1 and 2](187_LIVE_NOTES_23DEC.md#L113-L114) reports 262 losing days in 471 sessions, 867 losses in 1,455 trades and −0.12% per trade after costs with an interval of −0.79% to +0.55%. Its Pullback result was −0.69% against −0.90% for 54,835 purchases of both sides every five minutes. That is an unconditional clock benchmark. It is not a randomized comparison matched to each decision. Minute-price limitations cut both ways. A different exit could help cash without establishing that the selected entry predicted anything.

For a prospective entry test, separately record the net sale value **60 seconds after the buy**, with no discretionary exit, for a signal and for a matched idle opportunity. Use the same executable size, buy/sell evidence rules and cost calculation in each observation. Also record the 180-second value as descriptive only. At the account level, count changes to later opportunities and every incumbent trade displaced. If the selected entry fails at a common horizon, an attractive trailing exit cannot be cited as proof of entry skill.

### Challenge 2 · one testable failed-break hypothesis

**Research specification only.** The following numerical choices are proposals, fixed here for scrutiny. They have no demonstrated edge and create no new live book, score, wall or parameter. They answer the audit request without changing the owner's account.

1. Use only prospective data after the recorder demonstrates both horizons and an intact ledger. Keep the existing buying eligibility and all original confirmations, including the owner's strict AVWAP requirements where applicable. The lead must be flat with no pending trade or owner. The pair always has first claim. Any later comparison uses the same single all-in cash balance.
2. At each completed futures minute, freeze the low and high over the preceding **five completed one-minute candles**, excluding the minute being tested. A call setup starts at the first fresh futures print at least **5 points below** the frozen low. Require a return to at least **5 points above** that low on a subsequent print within **30 seconds**. Mirror around the high for a put. Expire the setup at the deadline. Discard a break spanning a continuity failure. Opposing simultaneous setups get no credit.
3. At recovery require at least **60%** of the observed basket weight moving with the proposed side, up at least **10 percentage points** from the breach. Require the same 14 observed components with valid data at both observations. Use the existing sign convention and weights. This measures pressure consistent with a failed break. It cannot identify frightened sellers.
4. Fix the nearest listed spot ATM strike at confirmation, tie to the lower strike, same active weekly expiry. Use CE for a failed downside break and PE for a failed upside break. One event per level and direction per **60 seconds**. Require the first later complete all-in ask within **5 seconds**, including entry charges. Cancel if the pair needs the cash first. Use the first qualifying full-quantity bid from **60 to 63 seconds** after the fill, subtracting both fees. An unfillable order or unverified horizon is a separate result. Do not select the best quote within the window.
5. Freeze the **first 30 eligible signals** before seeing prices. Count unfilled, unknown, wins and losses separately. For each signal select one earlier idle control, without replacement, from that session's already logged one-minute decision points in the prior **15 minutes**, excluding points less than **4 minutes** old. Require the same side and expiry, contemporaneous spot ATM, same eligibility, an observed spread within **0.20 percentage points** of the signal spread relative to midpoint and identical evidence rules. Rank otherwise eligible controls by SHA-256 of the signal ID and control timestamp, lexicographically smallest first, blind to outcomes and future availability. Missing matches stay missing. The deterministic choice makes the comparison reproducible. It does not remove all market-state differences.
6. Judge entry quality once. Require positive mean net 60-second return and positive mean signal-minus-control return, both still positive after removing the largest favorable pair difference. Require complete pairs for a decision. Missing evidence leaves the trial inconclusive, with no replacement trades. Then require an independently specified single-account comparison with the same existing exits, starting cash, dates, fees, pair priority and all-in constraint, accounting for freed cash and displaced buys. Reject adoption if net cash fails to improve, if the worst day deteriorates, or if **even one additional losing trade** is incurred in aggregate. Unresolved execution also prevents adoption.

The allowed incremental loss count for adoption is zero. **Zero to thirty of the proposed trades could lose** before a test answers that question. There is no credible ex-ante promise that none will. The fitted comparison would still be exploratory at that size. A change to live trading would require a separate decision.

### Disposition of the seven workstreams

| Workstream | Status after this audit |
|---|---|
| 1 · Outcome tracking | Implemented safeguards and coverage display. Future market coverage remains unobserved. |
| 2 · Opening Range exits | Keep the existing PP comparison in Round 1. Seven matched trades establish a contribution, with no reduction in total losses. |
| 3 · Entry and stagnation | Repaired timing and measurement. The archived 35 trials do not justify a stall exit. |
| 4 · Idle reversals | The fixed specification above addresses the question. No trial started. |
| 5 · Leadership | Corrected the denominator interpretation. Only an incremental comparison over existing breadth can test added value. |
| 6 · Exit deterioration | Unobserved adaptive paths now remain unknown. No new trading decision was introduced. |
| 7 · Research discipline | Fixed selection, clock joins, sample membership and reporting of failed comparisons. Archived studies remain archived. |

## 7. Safety and performance evidence

**331 tests and 24 subtests passed in the final 26-module run, with no skips (149.46 seconds).** Two browser tests initially skipped until the installed Playwright and Chrome runtime was supplied. The first restart fixture also made an incorrect assumption about the number of observations and deadlines. The corrected test counts two observations and four deadlines, including a result already available before interruption. The separate offline Chrome panel check passed 90 generated states at widths 320, 390, 1,050, 1,051 and 1,440 px with zero overflows.

[Feed](../tests/test172_feed.py), [publication](../tests/test_publication241.py) and [worker wake](../tests/test_observer_wake240.py) tests separately exercise raw packets and delayed consumers. The blocked-consumer cases each preserved 1,536 generated packets in order. The dashboard samples the latest state. A dashboard publication need not represent every tick. Tests for a full recorder queue check refusal accounting separately. No real exchange traffic was used for this validation.

### Paired observer measurements in milliseconds

The [driver](evidence251/observer.py) alternates baseline-first and revised-first on matched generated publications with temporary journals. Each build processed **9,608 publications**, including warm-up, in the final run. Each row combines 1,442 timed observations per build. Every run had zero sequence gaps. Input, trade-stage and eight-account checks agreed. Saved dashboard state was compared after excluding the intended opportunity field. This is the out-of-process evidence observer, not an exchange-to-engine or live display timing test.

| Generated case | Median before → after | p95 | p99 | Maximum |
|---|---:|---:|---:|---:|
| 8 options, flat | 2.431 → 2.387 | 17.275 → 17.597 | 28.574 → 28.148 | 83.971 → 72.851 |
| 8 options, held | 1.672 → 1.649 | 8.651 → 8.512 | 16.959 → 17.719 | 40.261 → 48.972 |
| 10 options, held | 1.771 → 1.777 | 9.288 → 9.482 | 19.589 → 19.865 | 65.407 → 62.839 |
| 150 options, held | 2.106 → 2.074 | 8.499 → 8.527 | 18.281 → 19.461 | 33.737 → 61.606 |

[Final instrumented results](evidence251/phases.json) are mixed. In held cases the observer p99 rose by 0.760, 0.276 and 1.180 ms. Peaks rose for 8 and 150 held options. Within the observer, the opportunity step's p95 fell in all eight ordered comparisons. For example, at 150 options it fell from 0.123 to 0.095 ms and 0.144 to 0.120 ms. At the 61.606 ms maximum, the opportunity step took 0.964 ms and the largest individually timed phase was scores at 10.485 ms. These phases do not account for the whole elapsed time or establish a cause. No sustained speedup or live latency guarantee follows from this experiment.

[The first trace](evidence251/first_trace.json) predates the additional ID guard on the comparison arms and had lower p99 in all four cases. Its revised 150-option peak was 101.663 ms. The earlier [uninstrumented run](evidence251/observer.json) also used an intermediate build. Its maxima before → after were 55.372 → 66.063, 57.753 → 59.606, 66.494 → 121.737 and 948.103 → 113.051 ms in the same row order. Processor speeds and control timings varied between runs. Use the paired data above for the final build. The earlier observations are retained to show variability.

The worker reuses the current publication's verified near-ATM lookup, skips comparisons only when every source is flat and nothing is pending, and checks stream continuity before accepting new work. Existing journal calls carry small extra records. No work was added to ingestion, engine calculation, trading or order publication. **A guarantee of identical live engine latency or no missed live ticks would exceed these tests.** The next actual session is required to measure clock coverage, queue drops, same-day restart accounting and full-size bids in live conditions.

### Verification map

- [Generated observer cases](../tests/forward251.cjs), [guard tests](../tests/forward234.cjs), [adaptive comparisons](../tests/execution234.cjs), [post-close checks](../tests/test_opportunity234.py) and [responsive panel](../tests/forward_view234.cjs).
- The source checker uses the saved paper, evidence and existing extract files on this machine. Its JSON output is retained. The timing driver writes a new result file if run again. Preserve the originals for review. The archived outputs are intentionally separate from revised scripts.
- The final Python command below uses the installed browser runtime. The JavaScript checks use generated fixtures. The counterexample requires the baseline Git object. None of these commands runs a historical replay.

```powershell
$env:NODE_PATH = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules"
$env:UI_CHROME = "C:\Program Files\Google\Chrome\Application\chrome.exe"
py -3.13 -B -m pytest -p no:cacheprovider -q -rs --tb=short `
  tests/test_opportunity234.py tests/test_doc250_selection.py tests/test_count_leads_1jan.py `
  tests/test_rounds_28dec.py tests/test_evolution_223.py tests/test_evolution_accounts_223.py `
  tests/test_evolution_evidence_223.py tests/test_eight_observer233.py tests/test_premium232.py `
  tests/test_sr_pair230.py tests/test_sr_level_books_29dec.py tests/test_publication241.py `
  tests/test_observer_wake240.py tests/test172_continuity.py tests/test172_feed.py `
  tests/test175_publish.py tests/test176_wire.py tests/test176_state.py `
  tests/test176_serialcheck.py tests/test176_display.py tests/test_gateway236.py `
  tests/test_fast_quotes233.py tests/test_ideas185_account_integrity.py tests/test_snapshot237.py `
  tests/test_live_price236.py tests/test_install.py
node tests/forward234.cjs
node tests/forward251.cjs
node tests/discovery234.cjs
node tests/execution234.cjs
node tests/forward_view234.cjs
node docs/evidence251/counterexample.cjs
```

**Review priority.** Try to obtain an accepted result after an identity conflict, an unchanged adaptive exit across a missing decision interval, a second-half change that alters the frozen shortlist, or a thirty-first trade replacing an unpriced trade. Then compare the dashboard totals to the final journal. A clean pass establishes stronger evidence collection. Profitability and live performance remain separate questions.
