# 198 · Why “Well supported” appeared zero times

**26 December 2026 · ApexOptions · Independent audit of the observer logs for 23–24 December**

## Verdict

The label is reachable in the installed code. **It was unreachable on every one of the 76,258 saved readings, even if the AVWAP veto, disagreement, liquidity and three-to-one tests were all waived together.** The code requires the *lower end* of the evidence interval to reach +35. Its maximum was **+27.6156**. The strongest raw score was +41.3245. Those two numbers belong to the same held put, 15 minutes after purchase.

There are three different problems.

1. **The rule is too restrictive to distinguish trades in this sample.** Only six raw totals reached +35. Four had a numeric grade available. None survived the deduction for uncovered evidence. An independent three-to-one test could admit at most one positive reading even before accounting for disagreement within factors. That one failed two other requirements.
2. **The definition of “missing” is doing much of the damage.** On numeric rows, support and resistance accounted for **75.89%** of the total uncovered weight. Fresh prices with no recently demonstrated barrier, shallow testing and actual feed gaps can all reduce coverage. The grade assumes every uncovered point could be hostile. That assumption is especially severe for an indicator whose favourable and adverse sides have separate limits.
3. **The exact-strike AVWAP requirement blocked every held reading independently.** It also blocked 98.19% of all numeric readings. A strong basket is possible while the selected strike still lacks its ordered confirmation. Switching off this veto alone would have produced **zero** strong grades.

**No replay, strategy evaluation, trade simulation or production change.** I read the two observer journals, checked the formulas against the working tree and called the installed pure grading function on 13 arithmetic fixtures. I did not change switches, price handling, the UI, engines, all-in sizing or the champion. No market tapes were used.

## 1. Which readings were counted?

[The earlier check](../research/ui30/check197/REPORT.md) counted two different kinds of record. [The observer](../apex/session_evidence.cjs#L360) asks for the call while flat and the held side while invested. It can also log the flat put in `other`. It writes [both reading arrays and the six contributions](../apex/session_evidence.cjs#L375) before any browser display. The logs identify build 171.1 and evidence schema 185.

| Saved evidence | 23 Dec | 24 Dec | Both |
|---|---:|---:|---:|
| Primary journal records | 23,462 | 22,457 | 45,919 |
| Extra flat put readings | 19,897 | 10,442 | 30,339 |
| Total readings | 43,359 | 32,899 | **76,258** |
| Paused, zero coverage | 65 | 7,375 | 7,440 |
| Below 75 covered, including pauses | 4,353 | 15,153 | 19,506 |
| At least 75 covered but failed essential checks | 25,806 | 40 | 25,846 |
| Insufficient evidence, preceding two failure rows combined | 30,159 | 15,193 | **45,352** |
| Numeric, all Mixed | 13,200 | 17,706 | **30,906** |
| Numeric with AVWAP pending cleared | 157 | 403 | **560** |
| Well supported / Poorly supported | 0 / 0 | 0 / 0 | **0 / 0** |

The records include **eight trades** and flat monitoring over 45,640 distinct day-seconds. Within 30,339 pairs, 30,099 shared coverage to 1e−9 and 16,509 had opposite nets to that precision. The 838 readings with pending cleared came from **419 flat pairs**, each counted on both sides. Either direction can clear pending. One cannot infer 838 buy setups, a probability of profit or a failure rate across 76,258 independent opportunities.

I found **zero** availability mismatches, zero grade mismatches, zero differences in individual logged points or coverage, and a maximum absolute discrepancy of 1.07 × 10⁻¹⁴ between the signed sum and the logged net. This verifies aggregation of the supplied inputs. It cannot certify the underlying quotes or that an exchange candle was sampled completely. The current page was revised after these dates. The absence in the observer is real, independent of CSS. These files cannot establish the exact contents of each browser viewport.

## 2. The three tests that determine the outcome

See [weights and overlap](../apex/static/insight-model.js#L36), [assess and verdict](../apex/static/insight-model.js#L59), [essential inputs](../apex/static/insight-model.js#L718), [the owner switches](../apex/static/insight-model.js#L7) and [the documented design](177_APEXOPTIONS_HANDOVER_22DEC.md#L490).

For each factor, weight **B**, quality **q** and signed value **v** give points **x = Bqv/100**. Total coverage **C = ΣBq** and missing weight **M = 100 − C**. Let **P** be all supporting points and **N** all opposing points. Internal disagreement adds equal overlap to both. Consequently **S = P − N = Σx** and the bounds **[S − M, S + M]** can be recovered exactly from ordinary rows even without overlap.

- A number requires C ≥ 75, verified essential inputs and a nonempty queue reading. The held contract, mark, current quote, quantity and flow checks matter. Queue quality zero by itself leaves at most 70 points.
- A positive grade requires the selected AVWAP sequence to clear while `ANCHOR_BLOCKS_GRADE` is true. An opposite confirmation, significant conflict or failure of the three-to-one rule forces Mixed. The mathematical test for positive support is **P > 3(N + M)**, equivalently **S > 2N + 3M**.
- The additional bound is **S ≥ 35 + M**. The negative grade reflects the signs and requires S + M ≤ −35. The separate conflict rule cannot remove a case that has already cleared the strict ratio. It remains useful for describing why a reading is mixed.

| Covered C | Missing M | Minimum S from the bound | Strict requirement on S even with N = 0 |
|---:|---:|---:|---:|
| 75 | 25 | ≥60 | >75, impossible at 75 covered |
| 80 | 20 | ≥55 | >60 |
| 85 | 15 | ≥50 | >45 |
| 90 | 10 | ≥45 | >30 |
| 95 | 5 | ≥40 | >15 |
| 100 | 0 | ≥35 | >0 |

The two inequalities apply simultaneously. Missing weight is used in two separate tests. Describing this as subtracting it four times from S would be incorrect. At the observed median coverage of 86.025, a net of **48.975** is needed for the bound alone. The 99th percentile net was **24.987**, the 99th percentile lower bound **10.749**. The maximum positive bound was **27.616** and the strongest negative bound across the entire archive was only **−25.623** (minimum S + M). This also explains why **Poorly supported** never appeared.

### What can be proved when overlap is missing

The per-publication detail omits the overlap split. Starting with P₀ = Σ max(x,0), N₀ = Σ max(−x,0), the most favourable possible margin is **P₀ − 3(N₀ + M)**. Real overlap O reduces it by **2O**. Just **one** of the 76,258 readings has a positive optimistic margin (+0.1977). Internal overlap of 0.0989 point would erase even that pass. No pending-cleared reading could pass, and the negative side had no optimistic pass. The logs can establish at most one positive ratio pass. The actual count could be zero. I checked the 23 retained trade-stage records separately using their full splits and verified the verdicts and bounds exactly within 1e−8.

## 3. Every raw reading at or above +35

All times are IST. Line numbers are one-based in `data/evidence/2026-12-DD.jsonl`. Each row below had pending = true. The last column is the best possible three-to-one margin before internal overlap.

| Date · line | Time | Contract | State | Numeric | Net | Coverage | Lower bound | Best ratio margin |
|---|---|---|---|---|---:|---:|---:|---:|
| 23 · 1915 | 09:46:27.420 | 25400CE | Held | No | 35.28 | 81.09 | 16.37 | -22.72 |
| 23 · 11669 | 12:28:08.197 | 25450CE | Flat | No | 36.67 | 87.07 | 23.74 | -2.12 |
| 24 · 3633 | 10:15:22.687 | 25450PE | Held | Yes | 41.32 | 86.29 | 27.62 | 0.20 |
| 24 · 3634 | 10:15:23.201 | 25450PE | Held | Yes | 40.33 | 86.29 | 26.62 | -0.80 |
| 24 · 3635 | 10:15:24.391 | 25450PE | Held | Yes | 38.95 | 86.32 | 25.28 | -2.07 |
| 24 · 6033 | 10:55:25.133 | 25350PE | Flat | Yes | 36.12 | 84.81 | 20.92 | -9.47 |

Three of the four eligible raw scores came from **the same put over 1.704 seconds**. The strongest reading with pending cleared was a flat 25,400 PE on 23 December at 12:06:52.320, line 10,383, `other`. It had net +25.03, coverage 87.44 and lower bound +12.47. Even with no deduction, that group could never reach +35.

### The strongest case, reconstructed from line 3,633 on 24 December

The account held 780 units of 25,450 PE from 10:00:13.576. At 10:15:22.687 the observer recorded a top bid covering 520 units, with visible depth covering all 780 over two prices. The current-size evidence passed. This was **909.11 seconds after entry**, so using it to justify buying at 10:00 would introduce hindsight.

| Factor | Budget | Covered | Directional points | What the observer knew |
|---|---:|---:|---:|---|
| AVWAP | 15 | 15.000 | +12.000 | 8/8 and futures. One basket pair confirmed. The selected pair was still waiting for the 5-minute bounce. |
| Stocks | 20 | 18.793 | +5.855 | 50 mapped, 49 fresh, 44 scored. |
| Queue | 30 | 30.000 | +22.765 | Selected leg and seven other premiums. Strongest contributor. |
| OI | 12 | 12.000 | +0.358 | 21 strikes, 41 changes at half weight, zero fully corroborated. |
| Support and resistance | 15 | 2.498 | +0.347 | 8/8 premiums tested and futures fresh. No demonstrated futures support or resistance. 12 candidates. |
| Sellers | 8 | 8.000 | 0.000 | 10/10 IV legs. Both relative wing readings zero. Seven stressed templates did not vote. |
| **Total** | **100** | **86.291** | **+41.325** | **Missing 13.709. Lower bound +27.616, short by 7.384.** |

The selected opposite premium completed the 10:00–10:15 candle under its prior-session line with 900/900 observations. A new five-minute bounce had to **start after or at 10:15**, then the following minute had to extend. At 10:15:22 that particular sequence could not yet have finished. The earliest qualifying follow-through for that candle would close at 10:21. The aggregate AVWAP points and the selected pair's timing describe different facts.

## 4. What the six budgets actually contributed

Population = **30,906 numeric readings**, including paired flat observations. “Zero vote” counts only present factors with zero points. Absolute point statistics include zeros and treat unavailable contributions as zero. Coverage is separate.

| Factor | Budget | Absent | Full quality | Zero vote | Median absolute points | 95th percentile | Max absolute points | Mean missing points |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AVWAP | 15 | 0 | 18,028 | 73 | 8.50 | 11.00 | 12.00 | 1.23 |
| Nifty stocks | 20 | 0 | 819 | 0 | 1.97 | 5.71 | 10.88 | 1.31 |
| Queue | 30 | 0 | 28,462 | 2,085 | 1.78 | 10.51 | 22.77 | 0.13 |
| OI | 12 | 531 | 24,035 | 2,093 | 0.23 | 1.31 | 3.77 | 0.33 |
| Support and resistance | 15 | 0 | 0 | 0 | 0.21 | 0.68 | 3.47 | 11.08 |
| Seller IV | 8 | 588 | 27,462 | 29,805 | 0.00 | 0.00 | 3.47 | 0.51 |

**29,787 of 30,906** numeric readings had all six factors present. The median missing amount was 13.98 points. Of the numeric observations, 4,414 had S − M > 0, 3,081 had S + M < 0 and 23,411 spanned zero. **All three groups received the same label.** This compression is the strongest reason to separate evidence direction from setup confirmation.

### Support and resistance is the largest constraint

The [structure calculation](../apex/static/insight-levels.js#L411) gives futures 60% of the factor, or nine points, and [eight premiums](../apex/static/insight-levels.js#L526) 5% each. Half of each chart's budget goes to each side. Only a level with a demonstrated hold is eligible. Its [evidence depth](../apex/static/insight-levels.js#L325) is **D = 1 − 0.5^(H + F + T/2)**, using time-decayed holds H, failures F and stalls T. Strength separately discounts distance, delay, failures and age. The net divides by covered quality when forming a value and the grade multiplies quality back in. I found no accidental second multiplication in that conversion.

Two structural consequences follow.

- With no demonstrated futures side, even perfect tests on all premiums cover at most **6 of 15** points. The uncovered nine are treated as potentially adverse. In **30,338 of 30,906** numeric readings at least nine structure points were uncovered. This threshold alone cannot establish whether a futures test was absent on each of those rows.
- Even at maximum strength, only half of each chart can contribute to one direction. A 15-point coverage budget therefore has an **absolute directional ceiling of 7.5 points** under this formula. A missing favourable side cannot turn into an adverse side under a fixed allocation. Deducting all uncovered points as possible opposition is a conservative convention, wider than the feasible range of that split. On the strongest row, losing both futures sides costs nine points despite the adverse futures half being limited to 4.5. Correcting just that 4.5-point overstatement would still leave the lower bound near +32.12.

I checked detailed held facts as well. Of **8,140** active held rows, 6,751 had a futures price in the structure record. Of those, **6,354 (94.1%)** had neither demonstrated side, 391 had one, and just **six** had both. The remaining 1,389 lacked a futures price in that record. The median continuous watch age where logged was three seconds on the 23rd and five on the 24th. The age of a surviving test can exceed these watch ages.

There is a real continuity risk. [An older timestamp can replace the entire level history](../apex/static/insight-levels.js#L128), whereas an ordinary gap resets rolling inputs and can keep tests. [Futures freshness](../apex/static/insight-levels.js#L379) also depends on trade age and exchange time. The optional `LEVEL_HISTORY_REPAIR` is off in the inspected tree. The archive lacks a per-reset cause and the raw timestamps needed to separate ordinary late prints, no qualifying retest, quiet trading and connection gaps. It cannot quantify the benefit of that repair. The missing-weight problem is measurable even without assigning every reset a cause.

### AVWAP, stocks, flow, OI and sellers

- [The candle producer](../apex/option_swings.py#L226) checks an unbroken sampled run under the previous-session line, chart alignment, a bounce from today's or the prior line, extension and subsequent holds. [The consumer](../apex/static/insight-levels.js#L748) requires the opposing 15-minute candle to precede the 5-minute bounce and its next minute. Rolling confirmation is only an early indication. Both premiums staying under their respective lines can be classified as decay. A selected sequence must also [align with futures and the basket](../apex/static/insight-levels.js#L1071). This is considerably stricter than merely being on the favourable side of an AVWAP.
- There were **6,074** held observations with all eight fresh premiums and the futures AVWAP present. The exact selected sequence still never cleared. Among 8,137 held rows with a recorded selected state, 7,931 had sequence zero and 206 had an unresolved sequence. Three lacked that state. The forward wait text referred to a five-minute bounce in **3,624** cases. On 302 held readings a basket pair had a setup while the selected pair remained pending. The recorded `sel_15/5/1` fields describe the rolling checks. They cannot simply be ANDed to reconstruct chart confirmation.
- [Stocks](../apex/static/insight-stocks.js#L487) use matched weights over separate intervals. All 8,140 active held observations mapped 50 names, 605 scored all 50, and the day medians were 45 and 46. That is a coverage issue. All 50 names are mapped.
- [Queue](../apex/static/insight-flows.js#L418) owns 30 points but a matched quote means the queue can be measured. It says nothing about whether it is strongly one-sided. It was the largest contributor in the strongest reading. The [OI calculation](../apex/static/insight-flows.js#L640) nets offsets and discounts uncorroborated changes. Its median absolute vote was only 0.23 point.
- [Seller pressure](../apex/static/insight-flows.js#L1023) subtracts common volatility and spread uncertainty, then requires agreement under two smile assumptions. **29,805 of 30,318** available seller readings on numeric rows contributed exactly zero. Among active held rows with both diagnostic measures logged, 7,533 showed both measures rounded to zero. This is mostly a quiet proxy, even when fed. Neither the strategy stress count nor an inferred seller exit supplies additional points. The number cannot identify who held a short position.

## 5. What happened during the eight real trades?

This table excludes 21 paused held records per day with missing quantity, matching [Doc 194B](194B_SCORE_EVIDENCE_25DEC.csv). Those 42 records remain in the overall count. “First number” is the delay to the first saved numeric reading after the recorded fill. The two maxima can occur at different moments. Every held row was pending.

| Date · entry IST | Option | Active rows | All six present | Numeric | First number, s | Highest S, all active | Best lower bound, numeric |
|---|---|---:|---:|---:|---:|---:|---:|
| 23 · 09:24:01 | 25450CE | 449 | 448 | 77 | 3.288 | 27.57 | 3.49 |
| 23 · 09:33:48 | 25400CE | 768 | 765 | 284 | 24.199 | 35.28 | 18.05 |
| 23 · 10:22:22 | 25450PE | 2137 | 2070 | 608 | 1.135 | 33.82 | 14.41 |
| 23 · 14:16:55 | 25500CE | 146 | 137 | 0 | Never | 34.08 | — |
| 24 · 09:28:57 | 25500PE | 1000 | 799 | 906 | 0.769 | 30.79 | 16.15 |
| 24 · 10:00:13 | 25450PE | 1591 | 1424 | 1500 | 0.777 | 41.32 | 27.62 |
| 24 · 11:06:54 | 25400PE | 234 | 228 | 229 | 2.505 | 16.45 | 5.36 |
| 24 · 11:45:59 | 25350CE | 1815 | 1749 | 1766 | 1.351 | 20.00 | 4.49 |

- **Entry-time blind spot.** All eight saved fill snapshots were taken at zero logged lag, all had missing bid quantity, essential false, pending true and grade Insufficient evidence. Six already had at least 75 covered points. [Stage capture](../apex/static/insight-model.js#L953) freezes the first matching shot. [Flow](../apex/static/insight-flows.js#L370) rejects a quote or depth timestamp preceding the fill. This safeguard is appropriate, but it makes a simultaneous post-fill confirmation difficult. The journal does not isolate the failed bid predicate for every fill. Keep a pre-trigger snapshot, the fill record and the first verified post-fill reading distinct. Never backfill the entry with a better subsequent score.
- **23 December.** Of 3,500 active held observations, 969 were numeric. The top-size flag was false in 2,444. The older test required the top bid alone to absorb the full quantity. The 14:16:55 call had 137 rows with all factors present but only two rows reached 75 coverage, and no row cleared all availability checks.
- **24 December.** Of 4,640 active held observations, 4,401 were numeric. The [date-specific size test](../apex/static/insight-flows.js#L362) changed on [24 December](../apex/static/insight-flows.js#L1170). It now accepts a verified current top bid with quantity and matching depth, even if the complete sale cannot be priced. Of those 4,401 numbers, 1,082 had full top depth, 1,935 a displayed full sweep, **1,383 unknown depth and one explicitly short**. The [badge wording](../apex/static/insight-flows.js#L291) can therefore report a sweep test met while complete depth is unknown. The [top-only comment](../apex/static/insight-model.js#L749) is stale. This is a distinct communication problem. The missing grade has separate causes.
- **Pauses.** On the 24th, 7,354 of 17,796 flat primary records were paused, 7,143 without guard text. A further 3,243 unpaused flat primary rows gave “Building queue history”. The [pause logic](../apex/static/insight-research.js#L964) distinguishes lag, feed, conductor and other causes. The [journal](../apex/session_evidence.cjs#L412) saves a flag and conditional guard. There is insufficient evidence to assign every pause to a specific outage or clock problem. Even excluding all 7,440 paused records on both dates, the best bound stays +27.62. The days differ in more than the size rule, so the availability change cannot be attributed entirely to that rule.

## 6. Does the problem extend beyond the visible pair?

Yes, within what was saved. The [flat research comparison](../apex/static/insight-research.js#L486) independently requires full top size, a numeric grade, confirmation, Well supported and positive adverse-IV room. It is separate from the engine's entry decisions. Even switching the AVWAP veto off in the six-row grade would leave an explicit confirmation requirement in this comparison.

I checked all **242,712** saved flat option comparison rows in `prices`, including strikes beyond the ATM pair. These overlap the headline sample and are counted separately. 242,315 had both net and coverage. The highest S − M was **+26.416** on 23 December for 25,350 CE at 12:28:08.197 and **+22.595** on the 24th for 25,450 PE at 10:57:21.016. These inputs are rounded to three decimals, far from the boundary. The other 397 lack comparable fields. Zero rows said “Eligible for comparison”. The first recorded failures included 123,171 without a tested futures barrier and 114,339 with missing, stale or changed depth. Only 301 reported “Confirmation or support incomplete”. An earlier failure hides later failures. These numbers count comparison checks. They cannot measure lost trades.

The newer [combined dashboard total](../apex/static/insight-model.js#L442) reads a continuous S/C when coverage reaches 25. It does not require the six-factor grade to be Well supported. [The detailed panel](../apex/static/insights.js#L733) prints the grade via [gradeWord](../apex/static/insight-model.js#L656), currently translating Mixed to “No clear side”. That phrase collapses positive, negative, insufficiently robust and unconfirmed conditions into one message. A positive total can coexist with that text. The observer grade is a dashboard and research result. None of this establishes that a trade was blocked by the trading engine or that changing the label improves returns.

## 7. Which proposed fixes could explain the count?

These are inequalities on the same saved numbers. No new quotes, signals, fills, candle histories or outcomes were generated. Holding net points fixed while forgiving a missing-weight deduction is an intentionally generous diagnostic. It does not predict what newly observed evidence would say.

| Test | Result |
|---|---|
| Drop only the AVWAP veto | Zero strong grades. No reading reaches either ±35 bound. |
| Drop only the 75 or essential check | Zero. Even the best bound among all 76,258 falls short. |
| Lower +35 alone, even to zero | Zero positive grades. No pending-cleared row can pass even the optimistic three-to-one rule. |
| Drop only the ratio or the contention test | Zero. The bound still fails. |
| Leave every check except the missing-weight deduction for structure | Three numeric readings clear the positive bound, all on the same put and still pending. Zero grades. |
| Forgive the missing weight of any one other factor | Zero numeric readings reach the positive bound. |
| Forgive all missing weight at fixed net | Four numeric readings reach +35. All four are pending. Zero positive grades with confirmation retained. |

The current rule is implementable, but the combination is **empirically uninformative as a live ranking on these sessions**. Two sessions are too little to estimate how often it should fire in other regimes. In particular, choosing +27 or another number from this maximum would be fitting a badge to an anecdote.

## 8. What I would correct, in order

1. **Give the trader separate answers to separate questions.** Keep the strict grade as a distinct confirmation. Display signed evidence, how much was covered, what the exact contract still needs, and what quantity can be sold. A minimum useful distinction is whether the current evidence interval is wholly positive, wholly negative or crosses zero. Among 5,370 numeric held readings that yields **1,221 positive, 410 negative and 3,739 crossing or touching zero**, all currently Mixed. This describes the balance of evidence. It is neither a win probability nor a buy rule.
2. **Correct the uncertainty calculation before discussing a threshold.** Record missing quotes, untested levels, valid neutral observations and internal conflict separately. For a fixed indicator allocation, bound the additional possible opposition from each unfilled adverse component and additional possible support from each unfilled favourable component. For structure, split each chart's own half-budgets before summing. For evidence that could genuinely go either way, retain the wider range. Where missing inputs can change already measured contributions, bound that dependence too. Keep the current conservative interval beside the proposed one until verified. Never award automatic support for absence of resistance.
3. **Preserve the owner's exact candle requirement.** Show basket agreement beside the selected strike's 15-minute, 5-minute and 1-minute state. Flag reverse setups explicitly. Only the exact sequence can be called confirmed. Keep zero, missing, failed, early and waiting distinct. A stalled chart should say which data or event would advance it.
4. **Repair observability first.** Retain both sides of the six internal splits, coverage, robust margin, both bounds, counter, sequence direction, every failed predicate, exact pause reason and the timestamp/reset cause for levels. Preserve pre-trigger, fill and first-valid observations. Record verified top, full sweep, short and unknown depth separately. Avoid serializing full books in the engine. Test publication cost before deploying any extra telemetry.
5. **Validate against the right question.** Verify continuity with late, duplicate and missing quote fixtures. Then measure independent setup episodes and first-available readings over additional untouched sessions. Compare grade availability, grade changes, false confirmations, missed favourable episodes, executable adverse movement and after-cost outcomes at predeclared horizons. Keep entry and held evaluations separate. Test any proposed thresholds on later days with no retuning. No threshold or profitability claim is justified by the two sessions alone.

A truthful example for the strongest observed moment would read as follows.

> **25,450 PE · Evidence favours the put (+41.32, 86.29 covered).** The queue and AVWAP basket lead. The opposing 15-minute candle cleared the previous-session line. This put still needs a five-minute bounce and one-minute follow-through. Futures levels are untested. The conservative score is +27.62 against +35 required. The top bid covers 520 of 780 units. Two displayed prices cover all 780 at an estimated ₹162.83 average.

## 9. Verification pack

From the project root, these are standalone checks. The first reads only the two observer JSONL files and prints a report to standard output. The second imports the installed pure scorer and checks constructed thresholds with no market inputs. The source appendices are plain text, runnable directly by their respective interpreters.

```powershell
py -3.13 -X utf8 -B docs/198_evidence/audit.py.txt
node docs/198_evidence/boundaries.cjs.txt
```

- [Arithmetic and counts source](198_evidence/audit.py.txt) and [machine-readable results](198_evidence/counts.json). Python 3.13, NumPy 2.4.3 and pandas 3.0.1. Distribution arrays mean minimum, 5th, 50th, 90th, 95th, 99th percentile and maximum. Factor arrays follow the order in section 4. Source hashes appear under `days`. Detailed votes cover each held observation and sampled primary flat observations. Aggregate calculations use every saved reading.
- [Installed scorer fixtures](198_evidence/boundaries.cjs.txt) and [13 passing results](198_evidence/boundaries.json). Columns are case, coverage, net, lower bound, upper bound, robust, contested, grade and displayed word. At full coverage +35 passes and +34.999 fails. At 80 coverage a unanimous value of 75 gives 60 points and fails the strict three-to-one tie. A value of 75.001 passes. These tests establish code reachability only.
- [File hashes](198_evidence/SHA256.txt) identify the inspected working-tree files and evidence appendices. This is not a claim that the current JS is byte-identical to the archived observer. No credential, option tape, account file or live session is included in the evidence pack.

This extends [Doc 194](194_LIVE_UI_SCORES_AND_TRADE_FORENSICS_25DEC.md), [Doc 195](195_FULL_PERIOD_TRADES_AND_DYNAMIC_LEVELS_25DEC.md) and [Doc 196 item 16](196_NEW_SCREEN_WORK_LEFT_26DEC.md#L100). The earlier explanation about pending remains true for held trades. It does not explain why the label was also absent whenever pending cleared. The independent bound and ratio tests do.
