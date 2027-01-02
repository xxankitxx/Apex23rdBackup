# 253 · Improving entries, protecting gains and restarting a fair comparison

**1 January 2027 · IST · Working tree on 19acc0ff, including the earlier Doc 251 and 252 changes**

[Doc 252](252_LIVE_PNL_AND_EVOLUTION_01JAN.md) · [Entry specification, Doc 251 §6](251_DOC250_VERIFICATION_AND_REPAIRS_01JAN.md) · [Run results and dates](evidence253/checks.json) · [Entry timing](evidence253/entry-clocks.json) · [Exit timing](evidence253/exit-clocks.json)

## What changes for the next session

The original Pullback and Opening Range pair still has first claim on the entire balance. All eight existing observer books retain their own ledgers. The new work measures two specific changes to how trades would be selected and managed. It uses the existing separate observer process. It places no orders, adds no price subscriptions, and never instructs the pair to buy, sell, wait or size down.

| Question | New evidence | What would count against the idea |
|---|---|---|
| Would an earlier sale have prevented the giveback? | The first full-position bid after a measured deterioration, compared with the same actual paper purchase and sale after fees. | More losses, worse sales, lost runners or too few verified full bids. |
| Would an idle-period reversal justify buying? | A failed break followed by recovery, changing stock participation and the owner's strict option-chart setup, versus an earlier matched idle observation. | Thin offers, adverse results, missing controls, or a result that depends on one exceptional pair. |
| Can another account improve on the pair? | A prospective 20-session comparison with the same five challengers, the same all-in rule and the same acceptance tests. | Insufficient clean dates, changed trading versions, no advantage after removing the best day, more losing days, or failed confirmation. |

The first two studies answer questions about individual decisions. Changes to the cash available for later trades can reverse an apparent advantage. A separate, prospective single-account comparison must settle that question before changing the lead. Neither study is counted as booked profit. No historical replay, account rerouting, capital change, live deployment or automatic promotion was performed.

## 1 · Fixing the stalled comparison

[Schedule](../apex/conductor/rounds.py) · [Version checks and calendar](../apex/conductor/evolution_round.py) · [Daily and closing reports](../apex/conductor/evolution.py) · [Calendar tests](../tests/test_round253.py)

The saved sessions from 29 December through 1 January still report 1/0, 2/0, 3/0 and 4/0 scheduled/eligible. The first session had a journal gap and guard blackout. Its sealed version differed from the following builds. Leaving that baseline untouched inside the same round would continue to exclude the current build. There was no valid evidence to certify a winner.

I selected one explicit interruption after 1 January. The old four seals remain in place. The history labels that comparison interrupted. No excluded result becomes a clean day. There is no automatic restart on a loss, missed date or future code change.

| Comparison | Projected dates using the installed calendar | Decision |
|---|---|---|
| Round 1 | 29 Dec–1 Jan · 4 of 20 dates | Interrupted, zero eligible dates |
| Round 2 | 4 Jan–1 Feb · 20 dates | First fresh comparison |
| Round 3 | 2 Feb–1 Mar · 20 dates | Can confirm only if rules and evidence match |

These are projections under the local calendar. The actual next configured session controls the start. A day still has to be launched, recorded, reconciled and closed before it counts. Today's existing dashboard continues to show the last closed report. The first new close supplies the new progress report.

The five comparisons are PP (Opening Range using Pullback exits), P4 (additional sources), PL (the existing late-buy comparison), PF (the existing profit floor) and FD (the wider pool and counter-move setups). The lead has no new time restriction. Each comparison still requires 15 clean dates and at least eight dates with different behavior. The six screens still include better days, higher total net, a lead without the best day, no more losing days and positive net. Depth, stress and repeat checks still apply. Once coverage is mathematically unreachable the report says so. Editing after-close review sources while a report is running prevents that mixed report from being sealed.

## 2 · How an earlier exit is tested

[Exit observer](../apex/static/exit253.js) · [70 generated cases](../tests/exit253.cjs)

Every observed lead purchase has one identity. The observer uses actual paid price, quantity, lot size, booked buy fee, entry spread, instrument, times and source. A trigger requires an observed gain at a full-quantity bid that exceeded estimated round-trip friction. The favorable futures move must also have given up ground. Puts reverse the direction of the futures move.

The frozen hypothesis reuses the adaptive retention idea from the existing execution experiment. Move and best move are measured in the favorable direction in the same fresh segment. Pressure is the quality-weighted flow reading for that contract. Missing pressure contributes zero extra tightening. Noise is an exponentially smoothed absolute change in the net exit estimate based on prior distinct bid observations.

```text
retrace = min(1, (best move − current move) / best move)
retained share = 0.35 + 0.35 × retrace + 0.15 × max(0, −pressure / 100)
floor = max(0, segment peak net × retained share − 0.25 × prior noise)
```

The first verified net value at or below the floor triggers a question. A sale must then be priced from a **later** full-quantity bid within three seconds and strictly before the original sale decision. The original sale remains authoritative. Repeated prices, expired levels, changed instrument IDs, an already pending exit and later favorable prices cannot improve the result. A valid bid after a purely futures-related pause can price an already issued trigger. A feed or publication break invalidates an open comparison.

The closing checks reconcile each comparison to the account ledger. They count better and worse exits, losing trades avoided, new losses and original runners cut. A runner uses the evolution ledger's net gain of at least 20% of purchased premium. Touch assumptions and the full-depth-only subset are identified separately. Missing observations remain unknown. The sum of differences holds original quantities fixed. It cannot be used as the P&L of a new strategy.

**Why the clock handling matters.** A read of recorded clock and availability fields from 28 December through 1 January found just 1 of 22 purchases with uninterrupted fresh futures timestamps. On 1 January, 1,379 of 2,955 held observations passed the futures clock checks. Among the others, 1,332 had an old print while the receipt was current, 242 had regressed trade times, and 2 had both clocks old. Of the regressions, 241 were one second. These records cannot distinguish provider reorder from quiet trading or transport delay.

A stale futures reading clears the decision peak, move baseline and noise. The observer retains the old peak only for reporting. A later fresh segment can produce a separately labelled result. It never enters the uninterrupted totals. If no later trigger can be evaluated, the interrupted trade remains unknown.

## 3 · Where more entries could come from

[Entry observer](../apex/static/entry253.js) · [Entry checks](../tests/entry253.cjs) · [Clock audit](evidence253/entry_clocks.py)

An idle minute records the Pullback and Opening Range states, distance and available explanation from the published pair view. The observer also counts why its own entry checks failed. Missing book status stays unknown. Published waiting states cannot reveal every private branch of a source book.

1. Freeze five completed futures minutes from fresh observed trade prices. The current minute cannot contribute its eventual high or low to that reference. No empty minute is filled. A publication gap breaks continuity. On 1 January the saved clocks showed 14 distinct fresh stamps per observed minute at the median and zero six-minute windows with a print every 4.5 seconds throughout. Market trade frequency cannot be used as the observer heartbeat. These extremes are sampled and can miss a wick between publications.
2. For a call require a break at least five points below the frozen low, then a subsequent print at least five points back above it within 30 seconds. Reverse both conditions for a put. Reject a conflicting break, a broken sequence or a repeat of the same direction and level within 60 seconds.
3. Confirm at least 60% supporting weight and a rise of at least 10 percentage points since the break. Use the same 14 weighted components and five-minute comparison prices. That is the frozen basket in Doc 251, separate from the dashboard's broader stock coverage. The input is consistent with a reversal. It cannot identify individual sellers or their motives.
4. Require the exact spot-nearest weekly ATM contract, ties lower, and strict completed AVWAP confirmation including the opposing 15-minute candle, 5-minute bounce and 1-minute follow-through. The original pair has priority. Freeze the first later all-in ask within five seconds, including fees. Save the actual ask levels so the checker can verify why another lot was unaffordable. A thin book cannot force a smaller position.
5. Use the first full bid in the 60–63 second window after purchase. Count no fill, no observation, win, loss and flat separately. Keep the same contract identity and flag an intervening claim by the pair.
6. Match against an earlier eligible control from 4–15 minutes before the signal, same side and expiry, comparable spread within 0.20 percentage points. Each observation used its own spot ATM. Deterministic ranking uses only the signal ID and control time. A control cannot be reused or replaced because its return was missing.

**Calibration precedes enrollment.** A validated closing ledger and the same earlier purchase with independently verified 60- and 180-second bids in the existing opportunity recorder are required. Measurements from separate purchases cannot satisfy that gate. A futures-only pause does not erase a verified option bid. The worker reads the last closed receipt once, before the next session. There is no backdating. A pending review, incompatible method or mismatched cash cannot open the trial.

The first 30 eligible signals are frozen in order, including unfilled and unknown observations. Missing or overlapping pairs, an interrupted cohort or a changed trading version cannot produce a passing verdict. Require both positive average return and positive average difference from controls, then require both again after removing the largest favorable pair difference. Even passage only qualifies the idea for a separate all-in account comparison with the same exits, pair priority and displaced purchases. Doc 251 requires higher net cash, no poorer worst day, no additional losing trade and verified execution for adoption.

## 4 · Where to see progress

- **During the session**, open **When the pair is quiet** under the observer books. The three new cells explain what the pair waited for, the failed-break funnel and the protection triggers. Calibration, partial records, unknown outcomes and dated displays are labelled. Today’s signals and the cohort enrolled through the last close are different counts.
- **After close**, look in the evolution dashboard under **Measurement checks**. The daily report includes the idle minutes sampled, rejection counts, enrolled signals, complete pairs, matched exits, lost runners and gap-separated results. Review challenger comparisons at round close.
- **For an independent audit**, inspect `data/evidence/decisions-YYYY-MM-DD.jsonl`, `data/conductor/evolution/days/YYYY-MM-DD.json` and the dated review's `evidence.decisions253` section. The observer uses a bounded journal checkpoint. A torn journal is withheld. A restart invalidates unfinished evidence and the day cannot silently become a clean comparison.

[Worker bridge](../apex/session_evidence.cjs) · [Decision journal](../apex/static/studies253.js) · [Dashboard](../apex/static/sr-paper-view.js) · [Independent closing checks](../apex/conductor/evolution_studies.py) · [Tests](../tests/test_studies253.py)

## 5 · What the tests establish

The integrated 17-module suite passed 260 checks. An additional two-session handoff test passed with generated records. It confirmed that a qualifying receipt starts enrollment prospectively, with zero retrospective credit. Generated CE and PE fixtures exercised actual AVWAP processing and complete lot purchases. The 70 exit cases covered full and thin bids, gaps, runner harm, bad dates, changes of identity, multiple order slices and altered receipts. These suites overlap in coverage. They are not separate observations of market profit.

The cross-language tests send JavaScript events to a separate Python checker, recompute costs and all-in depth, test deterministic control selection, and reject altered quantities, prices, times, evidence, fees and outcomes. A generated sale example changed a ₹6,360.99 loss to a ₹3,155.70 gain. **This is an arithmetic fixture, not a claim about a historical trade.** It demonstrates that the trigger price cannot be credited as an actual fill.

[Observer integration test](../tests/session253.cjs) verified normal close, a skipped publication, restart and a damaged decision file. All eight existing books closed in these cases. [Chromium](../tests/forward_view234.cjs) checked 90 page states across 1440, 1051, 1050, 390 and 320 pixels, including the prior controls and the new row. The rollover test originally expected yesterday's values on the next day. It now checks that old readings disappear. Four older calendar test modules were updated to identify their original schedule explicitly or use the equivalent full new dates. Separate live-calendar tests exercise the new boundary without a calendar override.

### Timing and limits

The existing worker received 800 generated publications in each timing pass, alternating disabled/enabled/enabled/disabled at each width. Each configuration had 100 observations. Timing excludes the first ten, delivery counts include them. The final pass reported zero gaps or skips, including all 400 enabled publications. The earlier pass also reported zero. These counts measure generated observer delivery. No live engine or exchange ticks were used.

| Final run | Additional study calculation median | Study p95 | Study maximum | Whole observer maximum with studies |
|---|---:|---:|---:|---:|
| 8 options, two enabled blocks | 0.099–0.112 ms | 0.345–0.459 ms | 2.255 ms | 58.980 ms |
| 150 options, two enabled blocks | 0.132–0.157 ms | 0.369–0.410 ms | 0.723 ms | 26.297 ms |

The final disabled blocks reached 160.903 ms at eight options and 23.987 ms at 150. The earlier enabled 150-option pass reached 125.890 ms overall and 3.330 ms in the study calculation. The whole-observer timing includes generated input, the simulated pipe, reporting and temporary disk work. The study timer excludes writing its journal. Machine load varied. This establishes neither a speed-up nor zero resource contention. No code was added to the trading engine or feed path. Only a live session can verify actual delivery and latency.

The exact regression command and timing arrays are in [checks.json](evidence253/checks.json). Focused commands from the repository root follow.

```powershell
node tests/entry253.cjs
node tests/exit253.cjs
node tests/session253.cjs
node tests/session253.cjs --timing
node tests/forward_view234.cjs
py -3.13 -B -m pytest -p no:cacheprovider -q tests/test_round253.py tests/test_studies253.py
```

Browser tests require local Chromium and Playwright. The optional read-only timing counts use `node tests/exit253.cjs --clocks` and `py -3.13 -B docs/evidence253/entry_clocks.py`. They only count existing clock and availability fields. No replay is necessary.
