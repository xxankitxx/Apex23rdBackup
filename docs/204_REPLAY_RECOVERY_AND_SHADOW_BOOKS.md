# 204 · What survived the shutdown and what the replay evidence supports

**26 December 2026 · India Standard Time · Local research only**  
[Plan](203_PARALLEL_REPLAY_PLAN_26DEC.md) · [Additional controls](203_EXPLORATORY_CONTROLS_26DEC.md) · [Follow-up design](203_FOLLOWUP_CONTRASTS_26DEC.md) · [AVWAP investigation](202_AVWAP_CONFIRMATION_AUDIT_26DEC.md) · [Public version](https://github.com/xxankitxx/ApexOptionsLatest/commit/5ffc5bab219f0bd31e33530f5349dc8b6f61d62b)

**The shutdown interrupted the scheduled eight hours.** Every date with recorded market packets was scanned. That count is different from the number of full runs with the new engine. The distinction changes the conclusion. On 8 December a profit of over ₹100,000 in the historical order stream became a loss in the new run because the opening range changed the trade. A calculation that keeps the original entry, even if the price is reconstructed correctly, misses that change.

**No production settings were changed.** The results do not establish a reliable improvement in profit *and* losing days. The most useful distinction is between limiting a repeatedly losing additional source and limiting the two base sources. The former helped the four-book simulation. Applying the same loss limit to the base pair lowered profit in both order histories. There is also no evidence here for forcing frequent exits or using all the additional books indiscriminately.

## 1. What happened to the laptop

| Time IST on 26 Dec | Observation |
|---|---|
| 14:00:56 | Eight-hour campaign started after publication. Target end 22:00:56. |
| 14:08–14:09 | First attempts were set aside when missing prior levels were detected. The corrected batch used prior fall levels, bench history and expiry switches. |
| 14:40:25–26 | One brief AC interruption. |
| 14:43:04 | Kernel-Power event 105 switched to battery. No return to AC was logged before shutdown. |
| 14:43:06–16:00:57 | The Windows usage report shows 24,660 mWh at the start, 23,085 mWh consumed over 4,671 seconds and 1,575 mWh remaining. About 17.8 W on average for the whole machine. |
| 16:00:50 | Kernel-Power event 524, “Critical Battery Trigger Met”. |
| 16:00:57 | User32 event 1074, winlogon initiated power-off. Last campaign state at 16:00:51. |
| 22:20:32 | Next boot, after the scheduled deadline. Two more AC interruptions at 22:21:47–50 and 22:25:00–01. |
| 22:25 onward | Four isolated below-normal priority dates started fresh. The monitor tracked memory and progress separately. At 22:26:15 the power guard paused all four. They resumed at 22:27:01 after stable AC. |

Windows reported 25,005 mWh full charge after restart versus 54,000 mWh design capacity, about **46.3%**. That is the battery controller's estimate. It explains limited reserve but cannot identify a faulty charger, connector, outlet, battery or mains supply. The data establish the loss of AC and the critical battery event. They do not apportion power draw among applications.

The initial launcher requested continuous system availability while it worked and did not respond to AC loss. That was a missed safeguard. The high-load batch could continue draining the battery. The request did not disable Windows critical-battery protection. Windows power settings were left unchanged.

**Recovery protection.** The task-specific guard polls every two seconds and verifies each process's path, launch time and identity. It pauses on missing power, an unknown reading or charge below 10%. It waits for 45 seconds of AC before resuming and checks for drain while connected. If power remains missing and charge is at or below 6% after two minutes, it ends only its own held workers. Future runs of this campaign's driver use a local power check before starting and in the offline worker, and the continuous wake request was removed. A pause preserves the process in memory. It does not make that process restartable from an arbitrary tick after an OS shutdown.

[Sanitized Windows extract](../data/replay/batch/doc203/power_summary.json) · [Guard log](../data/replay/batch/doc203/power_guard.log) · [Local worker gate](../research/audits/doc203/replay_power.py) · [Five fixture checks](../research/audits/doc203/test_replay_power.py)

## 2. What was recovered

| Evidence | Coverage | What it can establish |
|---|---:|---|
| Tape inventory | 49 dates | 17, 18 and 20 October contained no market packets. |
| Independent packet scan | 46 dates, 69 parts, 199,162,454 readable packets | Timestamps, quotes, available depth and tape quality. 36 dates had finished before power-off. The remaining ten were completed after restart. |
| Interrupted 16-way engine batch | 1,349,000 steps and 18,329,450 packets at last progress samples | 323 saved closed account trades reconciled. **Zero completed dates from this batch.** The saved partial records are excluded from the reported profit comparisons. |
| Earlier Doc 150 engine orders | 42 dates, all 42 tape manifests matched | 41 pair dates after excluding the known 19 October defect. Useful for testing order selection under older entry logic. |
| Recorded paper orders | 46 files | 40 eligible pair dates, 17 dates with all four sources. Missing books, unknown required trigger states, invalid or open orders are not treated as flat days. |
| Stricter tape subset | 32 dates | Begins by 09:15 and reaches 15:30, no known defect, damaged component, backward timestamp or gap above 60 seconds. The aggregate comparisons have fewer dates where a required book is unavailable. |

**Readability is not completeness.** One compressed part ended prematurely on each of 26, 27, 29 October, 2 and 9 November, and 3, 9 and 24 December. Time reversed once on 11 November and once on 9 December. Some tapes contain long gaps. The 24 December feed contains 2,182,173 readable packets in part one and 1,790,699 in part two, with a 1,024.89-second maximum gap. Counting both parts cannot recover those missing minutes. Uninterrupted samples are always reported separately.

[Input manifest checks](../data/replay/batch/doc203/tables/hash_checks.csv) · [Part hashes](../data/replay/batch/doc203/tables/tape_parts.csv) · [Tape quality](../data/replay/batch/doc203/tables/tape_quality.csv) · [Interrupted batch](../data/replay/batch/doc203/tables/interrupted_current_inputs.csv) · [Order coverage](../data/replay/batch/doc203/tables/order_coverage.csv)

## 3. Current engine controls

The recovery used four deliberately chosen stress cases, each in an isolated directory. All nine account policies and 171 book records were present on each date. The study uses the release in a frozen research directory with the date overrides listed in Doc 203. No trading session was started. The comparison is a backdated experiment. It is not an untouched historical deployment.

**A second power interruption tested the guard in real conditions.** On 27 December Windows recorded a one-second drop at 00:25:13. At 00:27:29 AC was lost again. All four workers were paused in that same second. At 00:39 the battery had fallen from 95% to 82% while they remained paused. The current Windows idle sleep timeout on battery read zero. Pausing these jobs alone does not make the rest of the laptop stop drawing power.

### Saved progress at the 00:27:29 AC interruption

These are **partial, booked amounts** in ₹ after modeled fees. The timestamps are last saved market pulses. There were no open positions in the nine account snapshots. Later signals may still occur. The numbers below are excluded from every full-session result.

| Date | Last observed IST | Pair | PF | P4 | Summit |
|---|---|---:|---:|---:|---:|
| 17 Nov | 14:49:40 | −5,506 | +7,275 | +212,309 | +317,159 |
| 8 Dec | 14:42:14 | +2,467 | −2,164 | +1,627 | +96,494 |
| 23 Dec | 15:09:38 | −5,698 | −6,019 | −20,299 | −2,711 |
| 24 Dec, damaged tape | 15:19:32 | +16,062 | −848 | +17,510 | −7,367 |

The per-account trade counts matched the saved progress counters. All 202 closed account entries reconciled to their cash balances across 940,000 reported engine steps and 15,341,701 packets. These are not 202 independent trades. Many accounts bought the same instrument at the same time. Of the 202, only 111 used sweeps at both ends. No last-trade fallback was observed. The other 91 used the best quote on one or both sides. On 17 November the Leader trade at 13:04:22 earned ₹82,163 in P4 but required a quoted-ask fallback because depth failed the timing checks. The amount is not a promise of a full fill.

**8 December is a direct check on [Doc 192](192_IMPROVING_THE_SHADOW_BOOKS_25DEC.md).** The archived pair bought 1,040 units of the 25,900 CE at 10:09:01 for ₹116.25 and sold at 10:26:02 for roughly ₹226.61, +₹114,222.74. Its trigger state was COMPRESSION. The corrected engine triggered at 10:00:22 in UNCERTAIN. It filled 975 units at 10:00:23 at ₹117.75 and sold at 10:04:12 at ₹106.15. Charges were ₹297.67 and the result was **−₹11,607.67**. The trade was already closed before the old entry time. Do not patch the old daily total by simply substituting one return. Capital, trade availability, timing and subsequent orders all change.

### Which losses came from giving back profit?

The one-second observer saved five bid levels, futures and spot during holds. It excludes stale, mismatched, pre-entry, blackout or inadequate quantity samples. The separate top-of-book quantity was not stored by this observer, so these are indicative full-size marks from displayed depth. They are neither guaranteed sales nor an exhaustive record of intrasecond peaks. 198 of 202 trades had qualifying samples covering at least 80% of held seconds. All ten pair losses in this snapshot met that standard.

- **Three of the ten** never showed a positive sampled net return. For example, the 8 December 13:20:03 trade lasted 18 seconds and lost ₹15,278.49. A five-minute rule cannot rescue it.
- **Seven showed some net profit.** Five reached at least 5% and three reached at least 10%. A trigger that was wrong immediately and an exit that surrendered an earlier gain are different problems.
- **Three substantial reversals** all improved under PF on the same entry. The 17 November 09:35 put reached about +14.05% then booked −₹9,651.93, while PF booked +₹1,143.30. On 8 December at 13:37 the pair lost ₹11,664.84 versus PF +₹1,015.16. On 23 December the 10:22 trade peaked near +13.82% and closed at −₹9,017.43 versus PF +₹2,866.64.
- **Why the same rule can hurt.** On 24 December both policies bought at 09:28:35. PF exited at 09:35:16 for ₹1,602.62. The pair exited at 09:45:45 for ₹18,745.89. That one sale sacrificed ₹17,143.27 and changed subsequent affordable quantities. On 23 December the first PF trade gave up another ₹15,560.31 versus the pair. A floor should be judged across the whole account path.

[Progress records](../data/replay/batch/doc203/tables/ac_pause_inputs.csv) · [All nine accounts at pause](../data/replay/batch/doc203/tables/ac_pause_daily.csv) · [202 transactions](../data/replay/batch/doc203/tables/ac_pause_fills.csv) · [Held-price diagnostics](../data/replay/batch/doc203/tables/interim_held.csv)

**Final status · 27 December at 00:48 IST.** No full new engine date completed. The laptop remained on battery after the 00:27:29 interruption. With the original eight-hour deadline past and charge down to 73% despite pausing, I sent an orderly campaign stop. Each worker reached its next 500-step check and exited with the designated stop code 55. None added another closed account trade on shutdown. The manager grouped those four incomplete dates under “failed” and returned 1. No engine traceback had been recorded at the snapshot. The table reports the last pre-stop pulses, not any extra shutdown steps. The 15,341,701 packets at the pause covered 88.6% of the 17,312,829 readable packets on the four dates. This is a measure of work processed, not proof of full-day profitability.

All 46 dates still require an end-to-end pass for a current-code full-session comparison. The private working folders preserve the results and the queue records the distinction between an interruption and a requested stop. Neither a clock position nor a paper balance is a valid restart checkpoint for strategy state. New full-day attempts must begin at the first packet. No automatic restart or scheduled replay remains.

[Final queue](../data/replay/batch/doc203/status.json) · [Worker start and exit log](../data/replay/batch/doc203/events.txt)

## 4. Historical order experiments

**Separate populations.** The archive and recorded paper histories overlap in dates and market events. Their source policies changed over time. They cannot be added together or considered two independent validation samples. Neither reproduces new signals. An unavailable or refused historical signal cannot be restored just by changing the account rule.

A day begins with ₹100,000. One funded position at a time. The pair gives Pullback priority over Opening Range on a tie, then the four-source variants consider Leader and Breakout. For each order the study rebuilds available quotes at the source clocks and charges estimated application costs. Whole 65-unit lots use available cash. Later trades use the actual resulting balance. Across days the values below are sums of reset accounts, with no overnight compounding. The figures are model outputs, never broker statements.

| Archived orders, 41 matched dates | Net ₹ | Trades | Losing trades | Red dates | Change vs pair ₹ |
|---|---:|---:|---:|---:|---:|
| Pair | 426,047 | 155 | 73 | 17 | — |
| Pullback alone | 217,864 | 111 | 54 | 14 | −208,183 |
| Opening Range only in a trend, plus Pullback | 296,064 | 128 | 60 | 15 | −129,983 |
| Avoid stretched Opening Range | 356,346 | 143 | 69 | 15 | −69,701 |
| Refuse divergent premium | 392,321 | 150 | 71 | 17 | −33,726 |
| Approximate 10% arm and 3% floor | 295,131 | 155 | 64 | 18 | −130,917 |
| Four sources without loss limit | 387,486 | 389 | 182 | 21 | −38,562 |
| Four with each source resting after its second loss | 593,953 | 289 | 128 | 18 | +167,905 |
| Rest only within the losing source and regime | 387,352 | 358 | 166 | 20 | −38,696 |
| Extra sources only with aligned trend | 520,943 | 215 | 98 | 20 | +94,896 |

**Why the apparent four-book win is fragile.** The extra sources displaced 43 pair trades, including 24 winners with three returns of at least 20%. The lost trades together cost ₹167,765. New trades added ₹330,610 and changed proceeds on shared orders added ₹5,060. The account improved on 16 days and worsened on 25. Its largest daily advantage was ₹218,336 on 17 November. Excluding that one date leaves **−₹50,431**. Its first half gained ₹298,042 relative to the pair and its second half lost ₹130,137. An additional 25 basis points of friction each way reduced the full advantage to ₹3,299. The 29 uninterrupted matched dates showed only +₹19,879 and two extra losing days.

**The same comparison on recorded orders.** On 17 common dates the pair made ₹152,340 from 57 trades with 30 losses and five red days. Four with the loss limit made **−₹24,732** from 97 trades with 55 losses and ten red days. This comparison lost ₹177,072 relative to the pair. The loss was ₹142,814 on the 14 uninterrupted common dates. Never compare the four-book 17-day result to the pair's 40-day ₹340,573.

**How to separate the mechanisms.** Each cell below is a difference from its own stated baseline on common dates.

| Single question | Archive | Recorded |
|---|---:|---:|
| Does resting each source improve unrestricted four? | +₹206,467, 54 fewer losses | +₹152,046, 25 fewer losses |
| Does resting improve the pair by itself? | −₹88,021, one more red date | −₹72,959, two more red dates |
| Add Leader alone, limiting only Leader after two losses, versus pair | +₹373,614 on 41 dates | −₹111,271 on 27 dates |
| Add aligned Leader alone versus pair | +₹181,038 on 41 dates | +₹63,367 on 27 dates |
| Same aligned Leader test without 17 Nov and 8 Dec | −₹12,031 on 39 dates | −₹94,661 on 25 dates |

The first contrast is worth preserving in any future comparison of larger pools. It does not justify setting a universal loss threshold. An already occupied account cannot take a later better opportunity. In the recorded sample the aligned Leader variant displaced one ≥20% winner, added 18 losses and had one extra losing day.

[Day-by-day results](../data/replay/batch/doc203/tables/matched_days.csv) · [Orders and prices in IST](../data/replay/batch/doc203/tables/key_orders.csv) · [Primary contrasts](../data/replay/batch/doc203/tables/alternative_comparison.csv) · [Membership and loss-limit tests](../data/replay/batch/doc203/tables/shadow_comparison.csv)

## 5. Where the sources differ

These are mean **net returns on the premium paid for each independently priced source trade**. They do not describe a funded portfolio. Counts in parentheses are trades. Each signal uses its own trigger state, never a label computed from the close. Small groups can be dominated by a single order.

| Archived source | Directional | Compression | Range | All states |
|---|---:|---:|---:|---:|
| Pullback, apex_edge | −0.15% (50) | +5.22% (21) | +2.14% (11) | +2.23% (111) |
| Opening Range, spot_orb45 | +5.07% (15) | +14.97% (9) | −1.91% (6) | +4.35% (46) |
| Leader, ts_c20_9y | +1.80% (78) | +1.26% (45) | +2.30% (40) | +1.66% (249) |
| Breakout, noise_brk | −1.50% (25) | −1.43% (7) | −2.82% (14) | −1.44% (79) |
| Other spot pullback, spot_pb45 | −1.66% (69) | −1.29% (26) | −3.25% (20) | −1.51% (155) |

- **Pullback.** Compression was positive in both streams (+7.86% on 15 recorded trades), although the first half of the archive was negative. Directional was +3.21% in the recorded history and slightly negative in the archive. A blanket “trade only in trend” rule lacks support here.
- **Opening Range.** Its impressive compression average includes the old 8 December breakout. Changing that one entry invalidates the original order path. Keep the corrected range as the baseline. A test excluding RANGE and EXHAUSTION gained ₹20,349 in the archive, reduced losses by eight and red days by three. On 33 recorded dates it gained ₹88,996 with three fewer losses and two fewer red days. But it removed five archived winners, including one ≥20% return, and two recorded winners, one on 24 December. It lost ₹3,742 relative to the pair in recorded December. The day-resampled intervals crossed zero in both histories. RANGE alone changed only six archive dates and two recorded dates and contributed nothing in December.
- **Leader.** RANGE looked repeatable across the archive halves (+2.30%, +2.29%) but averaged −3.33% on 24 recorded trades. Adding only those RANGE orders gained ₹87,464 in the archive and lost ₹108,878 in the recorded set. A WARMING-only addition looked positive in both, but WARMING means incomplete input history, including after a feed gap. See [regime.py](../apex/engine/regime.py). It is unsafe to interpret that flag as seller pressure. Record whether it was a cold start or a feed reset and check quote continuity first. Recorded WARMING added three losing trades.
- **Breakout.** Its median was +1.72% with a mean of −1.44% across 79 archive orders. A few large losses outweighed many small wins. Adding it alone cost ₹155,826 in the archive. Its recorded +₹3,806 became −₹53,954 without its best incremental day. Requiring a trend in the same direction still cost ₹86,142 and ₹39,387 respectively.
- **Other spot pullback.** Fourteen archive returns reached 20%, but its mean was negative and adding it alone reduced the account by ₹362,360. An “aligned” rule produced exactly the pair result. That is a control with no funded difference, not evidence of a superior filter.

[All book and regime groups](../data/replay/batch/doc203/tables/book_regimes.csv) · [Source overlap](../data/replay/batch/doc203/tables/overlap.csv) · [Trade-level changes](../data/replay/batch/doc203/tables/shadow_effects.csv)

## 6. Why a lower loss count can be expensive

- **Profit floor.** The one-second test armed at a full-order net gain of 10% and required a fresh full bid after falling to 3%. It shortened 38 archive trades and reduced losses by nine, but four ≥20% winners fell below that mark. It cost ₹130,917 and added one red date. In recorded orders it cut six such winners and cost ₹82,574. This is a rough control for PF. The native engine uses its own step and arming definitions.
- **Half-peak reversal.** With an adverse one-minute move in futures, the exit reduced archive losses by ten, cost ₹79,023 and added a losing date. It also lost ₹32,343 against the recorded pair. A reduced number of individual losses does not show a better account.
- **Five-minute stall.** The test required at least 240 seconds of full bid coverage in the first five minutes, no observed after-fee profit, a current loss and adverse futures. A fresh full bid had to arrive within five seconds. The two archive interventions added ₹8,956 together without eliminating a single loss. The recorded gain was ₹58,775, but excluding the strongest differential date flips it to −₹16,333. On uninterrupted recorded dates it lost ₹15,636. A fixed five-minute time exit is unsupported.
- **Historical selector.** Prior-only, day-weighted estimates of the additional sources, with and without regime conditioning, were tested separately. The regime version lost ₹81,457 compared with the pair on archived dates and ₹109,888 in the recorded version. Training clipped extreme *inputs* only. Realized outcomes were left intact. A larger feature set cannot solve missing opportunity records.

[Exploratory tests](../data/replay/batch/doc203/tables/exploratory_comparison.csv) · [Date contributions](../data/replay/batch/doc203/tables/exploratory_impact.csv) · [Excluded tests](../data/replay/batch/doc203/tables/exploratory_skipped.csv) · [Matched random removals](../data/replay/batch/doc203/tables/matched_thinning.csv)

## 7. What deserves a better experiment

1. **Resolve the changed entry first.** Compare the corrected Opening Range level against the index high and low available at the trigger. Preserve trigger, order and fill timestamps separately. Record how far price is beyond the boundary, whether the underlying holds the boundary and whether the option bid moves with it. Test RANGE alone and RANGE plus EXHAUSTION prospectively against the corrected pair. A lost runner and a later replacement trade must both count.
2. **Measure the cost of occupying the only slot.** For each extra Leader or Breakout trade, list the first pair signal it displaced, the result of the extra trade, and the difference on later shared positions due to changed cash. Keep the pair, unrestricted four, limited four and a version limiting only Leader separately. On the same set of inputs, one can then isolate whether the loss is caused by the source, the loss memory, the fill or the timing of the next trade.
3. **Split reversals from immediate failures.** For an already profitable trade, record the premium available on the bid for the entire position, the last favorable movement in the future, and whether the original breakout level has failed. Compare an exit requiring both deterioration of the bid and loss of the level with native PF and the native pair. The simpler reversal test already failed on archive totals. This stricter condition has not been validated. For immediate losers, audit price paid relative to the previous bid, spread, order-book age, and price after the trigger. An exit rule activated only by profit cannot help them.
4. **Keep uncertain data visible.** Distinguish startup, feed reset and regime uncertainty in the trigger record. A high average during warm-up is not a usable state classification. Save the separate top quantity, all five levels, both timestamps and the blackout flag alongside every proposed entry and early exit. Use this for a conservative full-quantity sensitivity before attributing a gain to a rule. A sweep is still displayed liquidity, not an execution guarantee.
5. **Use unseen days to decide.** Freeze hypotheses before collecting new sessions and keep prior-only training. Compare with matched random removals, a fixed pair and the native shadow. Require improvement in aggregate and median daily differences, loss frequency, losing days, adverse-day size and runner capture. Show results on clean inputs, excluding the two most influential dates, under added friction and on later dates. A lone positive sum is insufficient. No one of the tests above meets all these conditions.

## 8. Verification map and limits

| Question | Evidence |
|---|---|
| Were recorded orders and tapes matched? | [frames.py](../research/audits/doc203/frames.py), [integrity.py](../research/audits/doc203/integrity.py). 88 paper files checked against stored hashes. 120,921 order records including correlated copies. No material disagreement with the stored ask or bid when present on the funded baseline pair. The wider recorded population had 43 ask and 48 bid differences greater than ₹0.011. |
| How did we charge costs? | [pricing.py](../research/audits/doc203/pricing.py) models brokerage per order slice, exchange and statutory charges from the application, using 3,510-unit slices until 1 November and 1,755 afterwards for these dates. The order study rounds net at the end. The engine reconciliation uses the booked rounded buy fee. [check.py](../research/audits/doc203/check.py) exercised 121 fee, quantity and depth cases plus ordering and missing-quote checks. No live broker invoice was used. |
| Is the price executable? | Quotes must be non-crossed and no more than five seconds old. The calculator uses up to five aligned levels when sufficient, limits the first level by quote size and otherwise identifies touch estimates. It cannot establish queue position, latency to exchange, or actual market impact. Of 155 baseline archived trades only 48 swept both sides. An unpriced required purchase or sale invalidates the policy path, except an unaffordable order is skipped. |
| Could the method see the future? | The account considers closed source orders at their original trigger clocks and blocks overlap until an exit. This is a restricted candidate set. The historical stream omits unfilled or unrecorded signals and may reflect prior engine faults. The account cannot invent a different source decision after a refusal. Regime rules exclude days missing the requisite trigger state. The supplementary exits need a later qualifying book within five seconds and no later than the native exit. |
| Are differences internally consistent? | [ledger.py](../research/audits/doc203/ledger.py), [conditional.py](../research/audits/doc203/conditional.py), [shadow.py](../research/audits/doc203/shadow.py). Reconciled 530 reference paths. Recomputed 136 primary, 240 exploratory and 368 follow-up comparison rows from daily records including alternate costs, baselines and subsets. These are 744 checks, not independent discoveries. |
| How much uncertainty? | [report.py](../research/audits/doc203/report.py) resamples matched dates 2,500 times. CI025 and CI975 are descriptive 2.5th and 97.5th percentiles of paired sums. The halves split each comparison's available dates. No untouched holdout or multiple-testing adjustment. The 250 matched random removals operate before account occupancy. Only two or three dates could distinguish several Opening Range filters from random removals. |
| What does the new run measure? | [Frozen input preparation](../research/audits/doc203/drive.py), [worker instrumentation](../research/audits/doc203/worker.py), [cash reconciliation](../research/audits/doc203/current.py), [held marks](../research/audits/doc203/held.py). The launch scripts have since gained battery checks. The actual copies used in each dated working folder and their hashes are preserved. The 100 ms engine and native fills are distinct from the one-second observer. The observer is insufficient to reconstruct all LIVE panel confirmation inputs. |

The working data are private to this laptop. The GitHub publication preceded this experiment. No account, strategy, live deployment, power plan or scheduler was changed as a result of this research.

