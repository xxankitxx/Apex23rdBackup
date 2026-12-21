# 149 · Which entries improve Summit after execution costs?

[Side-by-side CSV with one row per day](../research/audits/doc149/results/comparison.csv)

All tapes processed · 42 of 42 market tapes · 18 December 2026 rules · Simulated intraday NIFTY options · IST

[Open the interactive ledger](../research/audits/doc149/results/comparison.html) · [Daily gains, losses and charges](../research/audits/doc149/results/daily.csv) · [All trades](../research/audits/doc149/results/trades.csv) · [Replay manifest](../research/audits/doc149/results/runs.csv)

**41 completed dates qualify before pricing checks.** The table uses the same 41 dates with valid ask and bid prices for all three strategies. Each session starts with ₹100,000. Every trade uses every affordable 65-unit lot, one position at a time. Figures are in rupees. There are no broker fills or contract notes for these counterfactual orders.

## Decision for Ankit

**Summit won the full replay. I withdraw Pair and Trio as recommended replacements.** At the displayed ask and bid after modeled fees, Summit made ₹1,699,423 across 41 dates. Pair made ₹432,085 and Trio ₹404,278. Summit took more trades, had more positive days and had a larger worst loss. Pair had the smallest single-day loss and the fewest losing trades. These totals sum separate ₹100,000 days. They are not the growth of a single ₹100,000 deposit.

**None of the three stayed profitable in every situation.** All three lost on 3, 12 and 16 November and on 4, 9 and 14 December. Even picking the best of these three with hindsight would have left six losing days. On 3 November Summit lost all four trades and ₹42,096.71 net. A 10% stop on each premium cannot cap the sum of several all-in losses.

**The most important result for live use is the gap between the recorded decisions and the backtest.** The December recorded account, which was running different policies during the month, lost an estimated ₹70,878 after costs. Applying the 18 December Summit retrospectively to those 14 days made ₹577,524. Just two expiry dates explain ₹561,949 of that replay total. Remove the best three sessions in December and Summit loses ₹15,856. Both of the largest dates failed the five-level quantity test. The same-day comparison below shows why even a replay of the correct policy on the latest date is not interchangeable with the recorded account.

### What the engine changed about my earlier conclusion

- The earlier estimates for Pair and Trio in December were ₹140,414 and ₹178,698. Running the actual pending-order and account logic on the tapes reduced them to **₹74,295 and ₹103,005**. The earlier exercise was optimistic about both. It also compared against the recorded account, which was changing through December. That was a materially weaker benchmark than the replayed Summit.
- Pair and Trio each beat Summit on only 14 sessions, lost the comparison on 26 and tied once. Pair avoided 63 Summit losses worth ₹1,051,748. In exchange it missed 100 profitable Summit entries worth ₹2,237,732, and the 80 entries unique to Pair lost another ₹120,782 in aggregate. The complete reconciliation includes changes to shared trades.
- Of Summit’s 32 entries that actually closed with at least a 20% gross premium gain, Pair entered 14 and Trio 13. Calling the new combinations equally good at keeping runners would be wrong. Adding Failed Break to Pair made money on some dates, but took away ₹27,807 overall and increased the worst day’s loss.
- Summit’s largest advantage comes from the Leader, which contributed ₹849,201 net, and from eight expiry sessions contributing ₹1,202,374 across all sources. It still earned ₹497,050 on the other 33 dates. Restoring the Leader to Pair without the rest of Summit produced 340 trades, ₹640,488 net and a ₹77,133 worst loss. More signals alone did not explain Summit’s advantage.
- In the stricter five-level comparison, only 22 dates have defensible prices for **all** inferred fills of all three accounts. Only two of eight expiry dates qualify. Summit still leads on those 22 with ₹679,408 against ₹144,514 and ₹93,444. This is a selected subset, not an estimate for the remaining days. The separate 34-date file integrity comparison removes seven dates with damaged compressed input.

### Why Summit gives profits back

1. **On 11 of Summit’s 13 losing days, closed trades had already put the account in profit.** Compare 5 of 15 losing days for Pair and 4 of 14 for Trio. On 14 December Summit went from about +₹3,072 to −₹29,831. On 8 December it fell from +₹522,763 to +₹356,922. The latter numbers assume every lot can trade at the touch. See the daily CSV columns ending in *touch_booked_peak* and *touch_from_peak*. The peak is measured after each sale and excludes open gains.
2. **Half the losses barely moved favorably.** Of 86 Summit losses after costs, 43 never showed a 3% paper premium gain, 25 lasted at least 15 minutes, and 53 exited at least 10% below the paper entry. These groups overlap. Only eight showed a 10% paper run-up before losing. A profit lock activated at 10% cannot fix most of these entries. Only four gross winners became net losers under the ask/bid model.
3. **The source that wins a trigger determines the exit.** A common setup can be a short premium trade for one source and a multi-hour underlying trade for another. The investigation below reproduces this difference on the same contract. The Filler won 9 of its 10 Summit trades. Making all Filler trades use Apex Edge’s bracket helped the last date, yet cost ₹120,956 across the sample. On 8 December alone one Filler winner fell from ₹164,449 to ₹71,174 before subsequent changes in all-in lots.
4. **Early success increases the rupee cost of the next loss.** After an expiry winner, the next all-in entry may require thousands of units. On 8 December the seventh Summit buy needed 4,550 under the ask/bid model. Five displayed levels showed just 3,250. Later paper trades on that date included a loss of ₹91,886 after costs. The daily result is particularly sensitive to fills on these days.

### What I would change first

**First, make entry and exit selection reproducible.** The 18 December trace below pinpoints a decision whose verdict flips with the sampling clock. Use packet time to close fixed seconds, preserve rejection reasons and explicitly record which source controls the exit. Replaying the same packets with different scheduling delays should produce identical decisions at identical sample boundaries. This is a correctness test. Profit must be evaluated separately.

**Next, test the reason for a reversal before acting on it.** I would keep Summit as the benchmark. The independent failed-break and confirmed-reversal accounts both lost money. Requiring pressure in both premiums plus futures improved the standalone result by ₹131,993, yet still lost ₹47,578. Adding confirmed reversals to Trio raised its total by ₹59,051 and reduced positive days from 27 to 21. Removing the best incremental day turned that gain into a ₹43,477 shortfall. These entries do not warrant an unconditional expansion.

**One narrower use of opposing pressure earned a small improvement with a real drawback.** Selling every time the confirmed reversal account bought the other side cost Summit ₹197,737. After seeing that result, I tested an additional condition. The held option’s bid had to be below its original ask **at the confirmation time**, with a fresh valid quote. That makes this a retrospective hypothesis. It never uses the eventual outcome to decide.

I used the first fresh quote one to five seconds later, before the original exit. The alternative needed the full quantity on the bid or across five matching fresh levels. Otherwise it retained the original exit. The rest of the account uses the same ask/bid schedule and recalculates later affordable lots. The following deltas include those later quantity changes.

| Date | Original day | Conditional exit day | Difference | Evidence for the earlier exit |
|---|---:|---:|---:|---|
| 30 Oct | +35,437.97 | +48,427.83 | +12,989.85 | 585 units across levels |
| 3 Nov | −42,096.71 | −37,316.44 | +4,780.27 | 650 units at the bid |
| 13 Nov | +357.79 | −6,145.95 | −6,503.74 | 520 units across levels |
| 23 Nov | +32,981.11 | +42,339.69 | +9,358.58 | At the bid |

All four Summit changes happened in Opening Range trades. Estimated total improved **₹20,624.97**, worst loss narrowed, and red days increased from 13 to 14. One winner got cut. There were no changed Summit trades in December. This is a conditional exit calculation with the entry schedule held fixed. It has not passed a separate full-engine run with new entry availability, different rests or different subsequent signals. Four cases do not establish a repeatable advantage. [Signal observations](../research/audits/doc149/results/opposite_observations.csv) · [Alternate fills and quantities](../research/audits/doc149/results/opposite_conditional.csv) · [Daily effects](../research/audits/doc149/results/opposite_daily.csv)

**Next entry experiment.** Give each opening-range signal its underlying break level, originating option and opposite option. Record whether the broken level is still defended, whether the losing side’s ask has fallen through its old bid, and whether the gaining side can be sold above its former ask. Include the age and executable quantity of both quotes. Record the direction of the heavyweight basket and sister-index futures at the same timestamp. Compare these observations on otherwise identical entries that reached an executable +20% before a −10% loss versus those that never got to +3%. Use the actual bid path after a buy at the ask. Measure excursions after exit separately to avoid labeling a successful early sale as a failed forecast. This is a proposed experiment, with no retrospective profit assigned to it.

**What would count as proof of improvement.** Freeze the comparator, the exact entry and invalidation logic and the cost model before unseen sessions. Run the whole account with its own pending orders, rests, occupancy and exit state. Reconcile the signal and executable price on each trade. Report the paired change in net profit, typical day, losing days, 20% winners retained, full-size liquidity failures and worst loss on expiry and ordinary days separately. Require a result that survives removal of the largest incremental day before claiming a broad advantage. No time bans, account changes, partial positions or live switches were made here.


## Same dates, engine and capital

**Summit** uses Leader, Opening Range, Apex Edge, Noise Breakout and Pullback Filler with the 18 December rules. **Pair** accepts the first available eligible trigger from Apex Edge and Opening Range. **Trio** adds Failed Break. The order here resolves simultaneous triggers. Pair and Trio mirror their chosen source until exit, including pending orders. Both keep general account delta and data checks and omit Summit-specific rules. This compares whole policies. A difference cannot be attributed to deleting one rule.

W/L counts closed trades after repricing. Up/down/flat counts days. Positive and negative amounts already include the charges on those trades. Net includes changes in the number of lots affordable on the next trade.

| Ask → bid + fees | Trades | W/L | Up/down/flat | Idle days | Winners | Losers | Charges | Net | Median day | Worst day |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Summit | 237 | 151/86 | 28/13/0 | 0 | +3,043,902.91 | -1,344,479.54 | 91,570.35 | +1,699,423.40 | +11,810.57 | -42,096.71 |
| Pair | 154 | 82/72 | 26/15/0 | 0 | +1,172,673.16 | -740,588.36 | 45,704.22 | +432,084.79 | +4,607.43 | -22,441.25 |
| Trio | 172 | 88/84 | 27/14/0 | 0 | +1,268,007.01 | -863,728.90 | 50,500.94 | +404,278.08 | +6,027.01 | -33,358.70 |

| Account | Up days ₹ | Down days ₹ | Best day | Remove best day | Remove best 3 | Worst date | Peak-to-trough¹ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Summit | +1,867,352.57 | -167,929.17 | +356,921.65 | +1,342,501.75 | +823,841.00 | 2026-11-03 | -80,996.51 |
| Pair | +594,114.32 | -162,029.53 | +122,348.17 | +309,736.61 | +176,683.01 | 2026-12-14 | -53,841.78 |
| Trio | +611,164.94 | -206,886.87 | +122,348.17 | +281,929.90 | +154,409.57 | 2026-12-14 | -72,646.98 |

¹ Maximum drop in the running sum of end-of-day results. Capital resets daily. Intraday losses can be larger.

## Can the full order be filled at the displayed price?

| Execution assumption | Common days | Summit | Pair | Trio |
| --- | --- | --- | --- | --- |
| Engine last price, gross | 41 | +1,890,941.00 | +520,962.00 | +509,093.00 |
| Last price + fees | 41 | +1,781,256.25 | +476,969.17 | +458,417.01 |
| Buy ask, sell bid + fees | 41 | +1,699,423.40 | +432,084.79 | +404,278.08 |
| Sweep visible five levels + fees | 22 | +679,408.47 | +144,514.03 | +93,443.86 |
| Ask/bid + 25 bp adverse each way + fees | 41 | +1,515,217.23 | +347,724.21 | +315,061.74 |

Thin markets can drop out of the five-level test. This next comparison keeps exactly those dates for both pricing methods.

| Account | Days | Ask/bid, same dates | Five levels | Difference | Depth W/L | Depth up/down/flat | Worst |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Summit | 22 | +687,528.37 | +679,408.47 | -8,119.90 | 66/37 | 15/7/0 | -21,607.41 |
| Pair | 22 | +147,015.34 | +144,514.03 | -2,501.31 | 42/42 | 13/9/0 | -21,817.21 |
| Trio | 22 | +96,522.43 | +93,443.86 | -3,078.57 | 44/48 | 13/9/0 | -29,357.83 |

- **Summit**. 174 of 237 entries and 166 exits exceed top-level size at the touch-model quantity. Days with a depth pricing issue by first cause — 5 × depth top mismatch buy, 2 × insufficient buy levels, 3 × missing buy depth, 1 × insufficient sell levels, 1 × depth top mismatch sell.

- **Pair**. 110 of 154 entries and 98 exits exceed top-level size at the touch-model quantity. Days with a depth pricing issue by first cause — 3 × depth top mismatch sell, 3 × depth top mismatch buy, 2 × missing buy depth, 1 × insufficient buy levels.

- **Trio**. 121 of 172 entries and 115 exits exceed top-level size at the touch-model quantity. Days with a depth pricing issue by first cause — 4 × depth top mismatch sell, 3 × depth top mismatch buy, 5 × missing buy depth, 1 × insufficient buy levels.

## Every completed day

Each cell gives **trades · wins/losses · net ₹** at the recorded ask and bid with fees. The last two columns compare to the same day’s Summit. A dash means incomplete pricing.

| Day | Summit | Pair | Trio | Pair Δ | Trio Δ |
| --- | --- | --- | --- | --- | --- |
| 2026-10-21 | 5 · 2/3 · -13,932.46 | 6 · 3/3 · +1,255.05 | 8 · 4/4 · +5,246.04 | +15,187.51 | +19,178.49 |
| 2026-10-22 | 6 · 3/3 · -947.45 | 5 · 2/3 · +7,660.87 | 5 · 2/3 · +7,660.87 | +8,608.32 | +8,608.32 |
| 2026-10-23 | 9 · 7/2 · +32,647.48 | 8 · 6/2 · +62,545.33 | 8 · 5/3 · +40,594.56 | +29,897.85 | +7,947.09 |
| 2026-10-26 | 9 · 8/1 · +163,092.25 | 5 · 2/3 · -7,026.05 | 5 · 2/3 · -7,026.05 | -170,118.30 | -170,118.30 |
| 2026-10-27 | 14 · 11/3 · +144,406.07 | 3 · 3/0 · +57,012.05 | 3 · 3/0 · +57,012.05 | -87,394.01 | -87,394.01 |
| 2026-10-28 | 7 · 5/2 · +37,511.55 | 7 · 4/3 · -522.40 | 7 · 4/3 · -522.40 | -38,033.95 | -38,033.95 |
| 2026-10-29 | 4 · 2/2 · +16,649.78 | 4 · 2/2 · +16,649.78 | 4 · 2/2 · +16,649.78 | 0 | 0 |
| 2026-10-30 | 4 · 3/1 · +35,437.97 | 6 · 2/4 · +4,607.43 | 6 · 2/4 · +4,607.43 | -30,830.54 | -30,830.54 |
| 2026-11-02 | 5 · 2/3 · -17,415.85 | 4 · 2/2 · +15,542.65 | 5 · 3/2 · +33,484.93 | +32,958.50 | +50,900.78 |
| 2026-11-03 | 4 · 0/4 · -42,096.71 | 2 · 0/2 · -19,206.40 | 2 · 0/2 · -19,206.40 | +22,890.31 | +22,890.31 |
| 2026-11-04 | 5 · 2/3 · -21,483.95 | 1 · 1/0 · +18,127.65 | 1 · 1/0 · +18,127.65 | +39,611.60 | +39,611.60 |
| 2026-11-05 | 3 · 1/2 · +4,909.63 | 3 · 2/1 · +8,568.07 | 3 · 1/2 · -20,430.41 | +3,658.44 | -25,340.04 |
| 2026-11-06 | 4 · 3/1 · +8,344.67 | 4 · 3/1 · +17,365.07 | 5 · 4/1 · +25,942.16 | +9,020.40 | +17,597.49 |
| 2026-11-09 | 13 · 9/4 · +173,897.30 | 2 · 1/1 · -3,777.28 | 2 · 1/1 · -3,777.28 | -177,674.58 | -177,674.58 |
| 2026-11-11 | 3 · 3/0 · +14,599.39 | 4 · 2/2 · +2,927.28 | 4 · 2/2 · +2,927.28 | -11,672.11 | -11,672.11 |
| 2026-11-12 | 6 · 4/2 · -5,393.45 | 1 · 0/1 · -9,425.11 | 1 · 0/1 · -9,425.11 | -4,031.66 | -4,031.66 |
| 2026-11-13 | 5 · 3/2 · +357.79 | 3 · 1/2 · -3,468.15 | 3 · 1/2 · -3,468.15 | -3,825.93 | -3,825.93 |
| 2026-11-16 | 2 · 1/1 · -2,033.94 | 2 · 1/1 · -6,169.60 | 3 · 1/2 · -17,770.79 | -4,135.66 | -15,736.85 |
| 2026-11-17 | 8 · 7/1 · +313,633.11 | 3 · 1/2 · -5,350.24 | 3 · 1/2 · -5,350.24 | -318,983.34 | -318,983.34 |
| 2026-11-18 | 8 · 4/4 · +386.08 | 6 · 4/2 · +29,186.35 | 6 · 4/2 · +29,186.35 | +28,800.27 | +28,800.27 |
| 2026-11-19 | 4 · 3/1 · +23,324.76 | 3 · 2/1 · +16,599.49 | 4 · 2/2 · +1,268.03 | -6,725.28 | -22,056.74 |
| 2026-11-20 | 3 · 2/1 · +26,503.68 | 4 · 3/1 · +49,987.39 | 5 · 3/2 · +23,613.50 | +23,483.71 | -2,890.18 |
| 2026-11-23 | 11 · 6/5 · +32,981.11 | 4 · 2/2 · +10,555.64 | 4 · 2/2 · +10,555.64 | -22,425.46 | -22,425.46 |
| 2026-11-25 | 6 · 6/0 · +98,907.65 | 7 · 5/2 · +70,508.28 | 7 · 5/2 · +70,508.28 | -28,399.37 | -28,399.37 |
| 2026-11-26 | 5 · 5/0 · +67,605.04 | 5 · 3/2 · +22,865.31 | 5 · 3/2 · +22,865.31 | -44,739.73 | -44,739.73 |
| 2026-11-27 | 5 · 4/1 · +29,544.08 | 6 · 4/2 · +9,802.00 | 6 · 4/2 · +9,802.00 | -19,742.09 | -19,742.09 |
| 2026-11-30 | 2 · 1/1 · +463.76 | 1 · 0/1 · -9,030.34 | 2 · 1/1 · +8,198.27 | -9,494.11 | +7,734.51 |
| 2026-12-01 | 12 · 8/4 · +205,027.64 | 1 · 1/0 · +6,027.01 | 1 · 1/0 · +6,027.01 | -199,000.63 | -199,000.63 |
| 2026-12-02 | 3 · 2/1 · +1,524.26 | 1 · 1/0 · +4,382.30 | 1 · 1/0 · +4,382.30 | +2,858.04 | +2,858.04 |
| 2026-12-03 | 5 · 3/2 · +11,810.57 | 4 · 3/1 · +11,131.68 | 5 · 4/1 · +39,084.55 | -678.89 | +27,273.98 |
| 2026-12-04 | 4 · 3/1 · -4,261.85 | 6 · 3/3 · -10,756.38 | 7 · 3/4 · -21,025.46 | -6,494.53 | -16,763.61 |
| 2026-12-07 | 3 · 1/2 · -973.34 | 2 · 1/1 · -7,218.20 | 3 · 2/1 · +10,236.94 | -6,244.86 | +11,210.28 |
| 2026-12-08 | 12 · 8/4 · +356,921.65 | 5 · 3/2 · +122,348.17 | 5 · 3/2 · +122,348.17 | -234,573.47 | -234,573.47 |
| 2026-12-09 | 5 · 3/2 · -1,770.60 | 3 · 1/2 · -17,232.11 | 3 · 1/2 · -17,232.11 | -15,461.52 | -15,461.52 |
| 2026-12-10 | 3 · 2/1 · +5,544.20 | 2 · 0/2 · -18,660.26 | 3 · 0/3 · -29,292.88 | -24,204.46 | -34,837.08 |
| 2026-12-11 | 4 · 3/1 · +31,430.31 | 4 · 3/1 · +14,085.92 | 4 · 3/1 · +14,085.92 | -17,344.38 | -17,344.38 |
| 2026-12-14 | 6 · 2/4 · -29,831.00 | 3 · 0/3 · -22,441.25 | 5 · 0/5 · -33,358.70 | +7,389.75 | -3,527.71 |
| 2026-12-15 | 8 · 4/4 · +17,603.66 | 4 · 2/2 · +12,151.68 | 4 · 2/2 · +12,151.68 | -5,451.98 | -5,451.98 |
| 2026-12-16 | 3 · 2/1 · +12,287.15 | 3 · 0/3 · -21,745.75 | 3 · 0/3 · -19,000.89 | -34,032.90 | -31,288.03 |
| 2026-12-17 | 4 · 1/3 · -5,512.79 | 5 · 2/3 · +2,201.23 | 7 · 3/4 · +1,441.28 | +7,714.02 | +6,954.07 |
| 2026-12-18 | 5 · 2/3 · -22,275.80 | 2 · 1/1 · +20.63 | 4 · 2/2 · +13,156.95 | +22,296.43 | +35,432.75 |

### Gross versus depth by day

Each cell gives **gross paper ₹ / five-level net ₹**. A missing depth figure never becomes a zero.

| Day | Summit | Pair | Trio |
| --- | --- | --- | --- |
| 2026-10-21 | -11,693.50 / — | +3,315.00 / +1,151.02 | +7,956.00 / +5,112.80 |
| 2026-10-22 | -1,472.25 / -1,190.99 | +5,356.00 / — | +5,356.00 / — |
| 2026-10-23 | +39,100.75 / — | +70,057.00 / — | +48,954.75 / — |
| 2026-10-26 | +184,840.50 / +161,030.99 | -939.25 / -7,133.18 | -939.25 / -7,133.18 |
| 2026-10-27 | +149,123.00 / — | +58,227.00 / +56,836.82 | +58,227.00 / +56,836.82 |
| 2026-10-28 | +45,334.25 / — | +6,542.25 / — | +6,542.25 / — |
| 2026-10-29 | +23,136.75 / +16,549.07 | +23,136.75 / +16,549.07 | +23,136.75 / +16,549.07 |
| 2026-10-30 | +39,526.50 / +35,321.02 | +8,524.75 / +4,454.73 | +8,524.75 / +4,454.73 |
| 2026-11-02 | -19,129.50 / -17,545.78 | +15,960.75 / +15,419.15 | +32,815.25 / +33,260.86 |
| 2026-11-03 | -40,979.25 / — | -18,343.00 / -19,313.55 | -18,343.00 / -19,313.55 |
| 2026-11-04 | -20,146.75 / -21,607.41 | +17,631.25 / +18,111.39 | +17,631.25 / +18,111.39 |
| 2026-11-05 | +5,486.00 / +4,740.55 | +9,740.25 / +8,356.76 | -19,223.75 / -20,687.15 |
| 2026-11-06 | +9,412.00 / +8,243.94 | +21,170.50 / — | +33,926.75 / — |
| 2026-11-09 | +185,523.00 / — | -5,102.50 / -3,877.96 | -5,102.50 / -3,877.96 |
| 2026-11-11 | +15,710.50 / +14,443.62 | +3,513.25 / +2,881.81 | +3,513.25 / +2,881.81 |
| 2026-11-12 | -2,141.75 / — | -8,989.50 / -9,470.54 | -8,989.50 / -9,470.54 |
| 2026-11-13 | +630.50 / +276.58 | -3,841.50 / -3,523.37 | -3,841.50 / -3,523.37 |
| 2026-11-16 | -1,784.25 / -2,108.66 | -8,274.50 / -6,221.53 | -19,357.00 / -17,874.66 |
| 2026-11-17 | +342,442.75 / +311,150.62 | -4,062.50 / -5,506.31 | -4,062.50 / -5,506.31 |
| 2026-11-18 | +5,300.75 / +321.09 | +32,353.75 / +29,072.60 | +32,353.75 / +29,072.60 |
| 2026-11-19 | +24,670.75 / +23,269.57 | +19,318.00 / +16,537.83 | +4,624.75 / — |
| 2026-11-20 | +26,997.75 / +26,409.49 | +52,052.00 / +49,883.47 | +28,362.75 / +23,396.06 |
| 2026-11-23 | +34,144.50 / — | +11,150.75 / — | +11,150.75 / — |
| 2026-11-25 | +105,345.50 / +98,664.11 | +75,702.25 / +70,261.53 | +75,702.25 / +70,261.53 |
| 2026-11-26 | +68,350.75 / +67,530.39 | +24,410.75 / — | +24,410.75 / — |
| 2026-11-27 | +34,381.75 / +29,339.47 | +16,805.75 / +9,678.59 | +16,805.75 / +9,678.59 |
| 2026-11-30 | +750.75 / +376.12 | -9,522.50 / -9,085.49 | +8,385.00 / — |
| 2026-12-01 | +214,506.50 / — | +6,792.50 / +5,942.59 | +6,792.50 / +5,942.59 |
| 2026-12-02 | +1,309.75 / +1,371.66 | +4,602.00 / +4,372.54 | +4,602.00 / +4,372.54 |
| 2026-12-03 | +16,136.25 / — | +16,328.00 / — | +45,002.75 / — |
| 2026-12-04 | +260.00 / -4,414.54 | -5,024.50 / -10,947.87 | -13,003.25 / -21,391.84 |
| 2026-12-07 | +2,008.50 / -1,109.73 | -5,713.50 / -7,296.15 | +12,811.50 / +10,136.25 |
| 2026-12-08 | +384,156.50 / — | +116,707.50 / — | +116,707.50 / — |
| 2026-12-09 | -2,255.50 / -1,890.79 | -16,035.50 / -17,300.33 | -16,035.50 / -17,300.33 |
| 2026-12-10 | +6,396.00 / +5,511.70 | -17,374.50 / -18,689.53 | -27,953.25 / -29,357.83 |
| 2026-12-11 | +39,081.25 / — | +19,916.00 / — | +19,916.00 / — |
| 2026-12-14 | -27,293.50 / -30,006.48 | -21,557.25 / -22,584.28 | -32,032.00 / — |
| 2026-12-15 | +23,507.25 / +16,418.10 | +19,139.25 / +11,881.92 | +19,139.25 / +11,881.92 |
| 2026-12-16 | +14,017.25 / +12,140.99 | -20,133.75 / -21,817.21 | -17,130.75 / -19,065.85 |
| 2026-12-17 | -3,175.25 / -5,603.68 | +6,006.00 / +2,025.92 | +7,179.25 / +1,227.00 |
| 2026-12-18 | -20,575.75 / -22,308.29 | +1,417.00 / -11.80 | +14,576.25 / — |

### Excluded from all rankings

| Day | Reason | Summit trades · closed gross | Pair trades · closed gross | Trio trades · closed gross |
| --- | --- | --- | --- | --- |
| 2026-10-19 | defective | 9 · +190,157.50 | 4 · +12,171.25 | 4 · +12,171.25 |

## Does the advantage repeat?

The file check removes dates with decompression errors, logged drops, inconsistent packet counts or mismatches in captured levels. A readable recording can still contain feed outages.

| File check | Dates | N | Up/down/flat | Ask/bid net | Median | Worst | Ex-best day |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Summit | 34 | 182 | 23/11/0 | +1,208,753.88 | +6,944.43 | -42,096.71 | +851,832.24 |
| Pair | 34 | 129 | 22/12/0 | +359,784.07 | +4,494.86 | -22,441.25 | +237,435.90 |
| Trio | 34 | 145 | 23/11/0 | +286,082.21 | +5,636.53 | -33,358.70 | +163,734.03 |

The two combinations came from looking at the December data. Earlier dates have also been used in strategy development. None of these weeks is independent live validation.

| Segment | Strategy | Days | Trades | Up/down/flat | Net | Median | Worst |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Oct–Nov | Summit | 27 | 160 | 20/7/0 | +1,121,899.34 | +16,649.78 | -42,096.71 |
| Dec | Summit | 14 | 77 | 8/6/0 | +577,524.06 | +3,534.23 | -29,831.00 |
| Oct–Nov | Pair | 27 | 109 | 18/9/0 | +357,790.12 | +8,568.07 | -19,206.40 |
| Dec | Pair | 14 | 45 | 8/6/0 | +74,294.67 | +1,110.93 | -22,441.25 |
| Oct–Nov | Trio | 27 | 117 | 18/9/0 | +301,273.31 | +7,660.87 | -20,430.41 |
| Dec | Trio | 14 | 55 | 9/5/0 | +103,004.77 | +5,204.66 | -33,358.70 |

The last column resamples daily paired differences in circular blocks of three consecutive sessions, 5,000 draws, seed 149. It shows sensitivity to which sessions recur. It cannot correct for strategy selection or a change in market conditions.

| Challenger vs baseline | Days | Better/worse/tied | Total Δ | Median Δ | Without best Δ | Mean Δ · central 95% |
| --- | --- | --- | --- | --- | --- | --- |
| Pair vs Summit | 41 | 14/26/1 | -1,267,338.61 | -6,244.86 | -1,306,950.21 | -52,914.38 to -9,701.52 |
| Trio vs Summit | 41 | 14/26/1 | -1,295,145.32 | -11,672.11 | -1,346,046.10 | -53,346.01 to -10,673.82 |
| Trio vs Pair | 41 | 8/9/24 | -27,806.71 | 0 | -55,759.58 | -3,981.51 to +2,488.32 |
| Pair + Leader vs Pair | 41 | 20/20/1 | +208,403.13 | 0 | -12,263.78 | -11,072.80 to +21,827.25 |
| Trio + reversal vs Trio | 41 | 17/24/0 | -133,129.88 | -9,524.34 | -235,657.87 | -11,677.52 to +5,503.77 |
| Trio + confirmed reversal vs Trio | 41 | 13/24/4 | +59,051.39 | -6,144.93 | -43,476.61 | -6,135.41 to +9,641.31 |
| Trio + confirmed reversal vs Trio + reversal | 41 | 25/10/6 | +192,181.26 | +2,654.98 | +148,367.73 | +403.73 to +8,920.14 |
| Confirmed alone vs Reversal alone | 41 | 23/16/2 | +131,993.16 | +3,422.51 | +89,831.54 | -1,450.02 to +7,940.99 |

### Which wins did the change sacrifice?

An entry matches only when source, contract and exact entry instant match. The change equals avoided losses minus missed wins plus the new trades and the change on shared trades. The last component includes account balance, lot count and differing exits. Runners are entries with a realized gross premium gain of at least 20% on the baseline.

| Change | Shared | Missed wins ₹ | Avoided losses ₹ | New entries ₹ | Shared Δ | Runner entries kept | Total Δ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Summit → Pair | 74 | -2,237,732.10 | +1,051,747.76 | -120,781.99 | +39,427.72 | 14/32 | -1,267,338.61 |
| Summit → Trio | 70 | -2,255,740.90 | +1,078,812.63 | -153,573.49 | +35,356.43 | 13/32 | -1,295,145.32 |
| Pair → Trio | 147 | -29,422.98 | +46,371.33 | -40,519.72 | -4,235.34 | 23/24 | -27,806.71 |
| Trio → Trio + confirmed reversal | 158 | -47,139.44 | +82,729.69 | +33,213.44 | -9,752.30 | 24/26 | +59,051.39 |
| Trio → Trio + reversal | 149 | -99,651.04 | +130,620.08 | -118,586.23 | -45,512.69 | 23/26 | -133,129.88 |

### Where the results come from

Each row uses trades that actually obtained the account. Peak uses the source’s observed paper premium during the hold. It is a diagnostic with hindsight. An exit rule cannot assume a fill at this high.

| Account | Signal | N | W/L | Net | Peak <3% | Peak ≥10%, net loss | Booked ≥20% | Median seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Summit | apex_edge | 42 | 28/14 | +222,375.54 | 8 | 0 | 9 | 920.4 |
| Summit | noise_brk | 24 | 15/9 | -2,220.61 | 6 | 0 | 0 | 495.5 |
| Summit | spot_orb45 | 33 | 23/10 | +289,274.48 | 6 | 2 | 5 | 658.5 |
| Summit | spot_pb45 | 10 | 9/1 | +340,792.75 | 0 | 1 | 2 | 1220.75 |
| Summit | ts_c20_9y | 128 | 76/52 | +849,201.24 | 25 | 5 | 16 | 536.0 |
| Pair | apex_edge | 109 | 56/53 | +213,288.24 | 22 | 9 | 19 | 893.4 |
| Pair | spot_orb45 | 45 | 26/19 | +218,796.55 | 11 | 2 | 5 | 632.4 |
| Trio | apex_edge | 106 | 54/52 | +210,043.09 | 21 | 9 | 19 | 887.0 |
| Trio | rev_fbreak | 25 | 9/16 | -40,519.72 | 9 | 3 | 3 | 1453.0 |
| Trio | spot_orb45 | 41 | 25/16 | +234,754.71 | 10 | 1 | 4 | 626.7 |

### What prevented an entry?

| Account | Event | Events | Matched source fills | Positive | Negative | ≥20% |
| --- | --- | --- | --- | --- | --- | --- |
| Summit | occupied | 85 | 85 | 42 | 43 | 11 |
| Summit | pending | 1 | 1 | 1 | 0 | 0 |
| Summit | lost_priority | 1 | 1 | 0 | 1 | 0 |
| Summit | rule_block | 316 | 316 | 153 | 163 | 16 |
| Pair | occupied | 2 | 2 | 1 | 1 | 0 |
| Trio | occupied | 22 | 22 | 8 | 14 | 3 |

Matches require exactly one same-source and same-contract trigger within 1.5 seconds of the event. The source’s gross percentage tests whether the account passed up a winning idea. Signals overlap and the account is all-in. Summing them would double count capital.

## A test of traders being forced out

A fast reversal through a breached level can coincide with one side exiting. [Osler’s stop-loss research](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf) studies cascades in foreign exchange. It motivates a hypothesis. These NIFTY tapes do not identify trapped positions, stop orders or emotions.

1. Every five seconds, look back 15 minutes at the parity forward, requiring at least 810 fresh one-second rows. Calculate a scale of 1.4826 times the median absolute 15-second change, with a three-point minimum. Arm on a breach of the prior high or low by at least half that scale. Consume each side and rounded five-point level only once per day.
2. Within 180 seconds require a return through that boundary by half a scale. Buy a put for a failed high or a call for a failed low with the existing strike selector targeting |delta| ≥0.52. The confirmed variant also requires the chosen bid above its ask 15 seconds earlier, opposite-side ask below its earlier bid at that strike, aligned futures movement, fresh parity and valid option quotes aged at most two seconds at both observations.
3. Use bid targets of +20% and −10%, a 30-minute time exit and normal flattening. The engine trades on subsequent eligible prints. Slippage and gaps can exceed the stop. Test each extra source behind Trio and also alone. These are different trading paths since the strategies need not be free at the same time.

| Policy | Days | N | Up/down/flat | Ask/bid net | Median | Worst | Without best day |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Summit | 41 | 237 | 28/13/0 | +1,699,423.40 | +11,810.57 | -42,096.71 | +1,342,501.75 |
| Pair | 41 | 154 | 26/15/0 | +432,084.79 | +4,607.43 | -22,441.25 | +309,736.61 |
| Trio | 41 | 172 | 27/14/0 | +404,278.08 | +6,027.01 | -33,358.70 | +281,929.90 |
| Pair + Leader | 41 | 340 | 23/18/0 | +640,487.92 | +5,403.61 | -77,132.55 | +425,171.25 |
| Trio + reversal | 41 | 336 | 17/24/0 | +271,148.20 | -2,521.71 | -71,510.21 | +158,064.56 |
| Trio + confirmed reversal | 41 | 260 | 21/20/0 | +463,329.46 | +1,810.47 | -50,715.89 | +350,245.83 |
| Reversal alone | 41 | 225 | 13/28/0 | -179,571.34 | -8,885.49 | -70,239.92 | -248,312.65 |
| Confirmed alone | 41 | 129 | 11/28/2 | -47,578.18 | -6,625.84 | -48,663.71 | -139,730.68 |

## Expiry exposure

Expiry status uses the first current NIFTY option expiry in the tape registry. No price move or trading outcome is used for this classification.

| Type | Account | Days | N | Up/down/flat | Net | Median day | Without best day |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Expiry | Summit | 8 | 82 | 7/1/0 | +1,202,373.82 | +159,151.68 | +845,452.17 |
| Expiry | Pair | 8 | 24 | 5/3/0 | +179,760.64 | +8,291.33 | +57,412.47 |
| Expiry | Trio | 8 | 24 | 5/3/0 | +179,760.64 | +8,291.33 | +57,412.47 |
| Other | Summit | 33 | 155 | 21/12/0 | +497,049.58 | +4,909.63 | +333,957.33 |
| Other | Pair | 33 | 130 | 21/12/0 | +252,324.14 | +4,382.30 | +181,815.86 |
| Other | Trio | 33 | 148 | 22/11/0 | +224,517.43 | +5,246.04 | +154,009.15 |

## Can the same entries do better with a different exit?

Separate calculation on 41 of the 41 commonly priced sessions. The entry schedule stays fixed. Every trade is repriced at ask/bid with fees and subsequent all-in quantities recalculated. Freed time earns nothing. This isolates the exit effect and cannot test any new entries or changes in later entry eligibility.

**Filler bracket** applies Apex Edge’s −10%, +20% or 30 minutes only to Summit’s spot_pb45 trades. Use the first observed bid crossing the line relative to the entry ask or the first valid quote after 30 minutes. **Opposite reversal** signals when the independently running confirmed reversal book actually buys the other direction while this position is open. Each alternative sells at the first valid new bid 1–5 seconds after its signal, strictly before the original exit. If unavailable, keep the original exit. This assumes full quantity at the bid. The event ledger shows displayed size.

| Account | Exit test | Earlier | Higher/lower bid | Size covered | Net Δ | Δ ex-best day | Red before | Red after |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Summit | bracket | 9 | 5/4 | 2 | -120,955.95 | -144,152.29 | 13 | 13 |
| Summit | opposite | 21 | 9/11 | 5 | -197,736.90 | -221,789.50 | 13 | 15 |
| Pair | opposite | 15 | 8/7 | 4 | +8,395.41 | -4,800.20 | 15 | 13 |
| Trio | opposite | 15 | 7/8 | 4 | -8,253.00 | -21,788.21 | 14 | 14 |

[Earlier exit events](../research/audits/doc149/results/earlier_exits.csv) · [Day-level exit effects](../research/audits/doc149/results/earlier_days.csv) · The higher/lower counts compare bids directly. The net change includes changes to later quantities. Subtracting the largest daily improvement tests dependence on one favorable event.

## What changed from the earlier audit?

| Account | Doc 148 basis | Dec days | Prior N | Replay N | Prior net | Replay net |
| --- | --- | --- | --- | --- | --- | --- |
| Summit | recorded paper | 14 | 79 | 77 | -70,877.51 | +577,524.06 |
| Pair | source fill reconstruction | 14 | 40 | 45 | +140,413.61 | +74,294.67 |
| Trio | source fill reconstruction | 14 | 50 | 55 | +178,697.92 | +103,004.77 |

| Date | Recorded trades | Replayed trades | Matched | Recorded paper net | Summit replay net | Difference |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-01 | 1 | 12 | 0 | -18,333.50 | +205,027.64 | +223,361.15 |
| 2026-12-02 | 3 | 3 | 2 | -3,049.69 | +1,524.26 | +4,573.95 |
| 2026-12-03 | 2 | 5 | 1 | -15,604.83 | +11,810.57 | +27,415.39 |
| 2026-12-04 | 6 | 4 | 4 | -4,497.43 | -4,261.85 | +235.58 |
| 2026-12-07 | 4 | 3 | 2 | -1,311.97 | -973.34 | +338.64 |
| 2026-12-08 | 13 | 12 | 9 | +71,146.81 | +356,921.65 | +285,774.84 |
| 2026-12-09 | 9 | 5 | 4 | -9,393.99 | -1,770.60 | +7,623.39 |
| 2026-12-10 | 3 | 3 | 2 | -12,830.10 | +5,544.20 | +18,374.30 |
| 2026-12-11 | 6 | 4 | 4 | +12,895.85 | +31,430.31 | +18,534.45 |
| 2026-12-14 | 6 | 6 | 5 | -29,278.19 | -29,831.00 | -552.81 |
| 2026-12-15 | 15 | 8 | 6 | -24,836.41 | +17,603.66 | +42,440.08 |
| 2026-12-16 | 1 | 3 | 0 | +1,717.03 | +12,287.15 | +10,570.12 |
| 2026-12-17 | 5 | 4 | 3 | -38,723.96 | -5,512.79 | +33,211.17 |
| 2026-12-18 | 5 | 5 | 4 | +1,222.88 | -22,275.80 | -23,498.68 |

Doc 148 used recorded, changing Conductor rules and a reconstruction from successful source fills. Here a pending order can reserve the account, a fill can fail and current rules apply retrospectively. Only 18 December is directly comparable to the current recorded Summit configuration. [Daily reconciliation](../research/audits/doc149/results/doc148_vs_engine.csv) and [order matches](../research/audits/doc149/results/live_matches.csv) use a two-second entry tolerance for the same book and contract.

18 December matched **4 of 5** recorded entries to 5 replayed entries. Recorded gross +4,585.75, replay gross -20,575.75.

| Source | Live in | Replay in | Live out | Replay out | Live gross | Replay gross |
| --- | --- | --- | --- | --- | --- | --- |
| noise_brk | 09:21:00 | 09:21:00 | 09:27:22 | 09:27:22 | +1,521.00 | +1,521.00 |
| ts_c20_9y | 10:13:43 | 10:13:44 | 10:26:47 | 10:26:47 | +4,153.50 | +4,621.50 |
| ts_c20_9y | 12:03:17 | 12:03:18 | 12:18:27 | 12:18:28 | -3,867.50 | -2,697.50 |
| apex_edge | 12:25:12 | — | 12:55:12 | — | +5,102.50 | — |
| ts_c20_9y | 14:39:16 | 14:39:15 | 14:54:17 | 14:54:16 | -2,323.75 | -1,820.00 |
| spot_pb45 | — | 12:25:05 | — | 14:28:15 | — | -22,200.75 |

### How the same put made money in recorded paper trading and lost ₹22,201 gross in replay

At 12:25:10 on 18 December, both Apex Edge and the Pullback Filler requested the 22 December 25,800 put in the recorded account. Apex Edge won the tie. Summit bought 650 at ₹142.70, sold at ₹150.55 after 30 minutes and recorded **+₹5,102.50**. In this same recorded session, the Filler source entered at ₹142.70 too. Its own exit came at ₹112.35 after two hours, a 21.27% loss. This difference in behavior exists in the recorded data itself.

At 12:25:05.7 in replay Apex Edge **rejected** the setup. The Filler accepted it, so Summit bought 715 at ₹143.40 and followed its underlying stop to ₹112.35 at 14:28:15. The result was **−₹22,200.75 gross**. The different decision changed trade 4 by ₹27,303.25. The whole-day gross difference was ₹25,161.50. Different prices and quantities on other trades offset part of the damage. A second full replay with [extra logging](../research/audits/doc149/probe.py) reproduced the original replay’s order and depth file byte for byte.

The cause can be narrowed down to the entry calculation and the source-dependent exit.

1. [engine_main.py](../apex/engine_main.py#L638) adds an observation when at least one second has passed since the last update. [edge.py](../apex/engine/edge.py#L105) measures the mean square of one-minute spot moves. Each next sample starts 60 seconds from the previous accepted sample. This schedule depends on the observation clock and can drift.
2. [paper.py](../apex/engine/paper.py#L649) accepts a score of at least 0.50, calculated as 0.5 × gamma × variance per minute ÷ |theta per minute|. At 12:25 the logged gamma and theta were 0.00130 and −0.0389 in both paths. The variance was 30.775 live and 19.422 in replay. That alone took the score from 0.5142 to 0.3245. This score is a local estimate of movement relative to time decay. It is not a probability of profit.
3. [paper.py](../apex/engine/paper.py#L470) records that an impulse has already fired before [the engine checks the buyer gate](../apex/engine_main.py#L2388). A refusal consumes that opportunity. The Filler can buy the same option without the check. [Conductor](../apex/engine/conductor.py#L778) then inherits the winning source’s exit. Being lower in the priority list does not give the Filler a shorter holding limit.
4. The earlier 11:35 Apex Edge source trade also failed the replay threshold. It closed up 19.94% in the recorded source. Recorded Summit independently refused that trade because of a move against it in the previous 15 minutes. Crediting that gain to the recorded account would be wrong.

**Sensitivity test.** I reconstructed the received NIFTY 50 spot series from the raw tape. At each trigger I held the Greeks fixed and measured 60-second returns using each of the 60 possible starting seconds within the preceding 30 minutes. All observations precede the decision. The range below uses the replay trigger time. The last column averages all available squared 60-second returns at one-second spacing.

| Setup | Recorded score | Replay score | Range across alignments | Passed / 60 | Pooled score |
|---|---:|---:|---:|---:|---:|
| 09:50 put | 1.432 | 1.411 | 0.944–1.487 | 60 | 1.305 |
| 11:35 call | 0.506 | 0.468 | 0.396–0.611 | 28 | 0.498 |
| 12:25 put | 0.514 | 0.325 | 0.257–0.581 | 5 | 0.364 |

The 60 alternatives use overlapping observations. These counts measure sensitivity, not independent odds. The spot reconstruction does not reproduce every live feed guard. The decision times also differ. The test establishes that the alignment can change the decision. It cannot assign the entire live/replay difference to one scheduling cause. [All alignments](../research/audits/doc149/results/variance_offsets.csv) · [Summary](../research/audits/doc149/results/variance.csv)

**Engineering change to test.** Timestamp spot samples by fixed exchange-calendar seconds using only packets received by each boundary, and record missing observations explicitly. Compute one-minute variation across all complete, fresh offsets with the same missing-data mask in both execution modes. Journal the exact input times, gate score, rejected alternative and selected exit policy. Make a regression test inject scheduling jitter while preserving packet receive times. Decisions for the same completed sample boundary should be identical. The pooled variant rejects both disputed Apex Edge setups, including one winner. Fixing reproducibility alone cannot establish a more profitable policy.

**Why exit ownership matters.** In the separate earlier-exit test the first new bid after the 30-minute decision plus one second was ₹149.10 at 12:55:06.919. The feed displayed 1,170 units against 650 needed after charging for the earlier trades. That produces **+₹3,169.58** instead of **−₹20,801.80** on the replayed fourth trade under the ask/bid cost model. The exit test above includes every qualifying Filler trade, including the large winners this rule could cut.


## Audit trail and limits

- An independent pass read 42 tapes. Of these, 42 matched engine packet counts. There were 0 discrepancies between captured nonempty depth arrays and their raw packet. Both the price quote and depth packet must be at most five seconds old to price the five-level scenario. The table flags missing Summit readings, damaged or incomplete input and replay warnings. The normal engine skips an unavailable Summit reading. It resumes at the next part after an early end. Missing time is never reconstructed.

| Date | Parts | Read errors | Reported drops | Warning lines | Missing rule observations | Failed evaluations |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-10-21 | 1 | 0 | 0 | 0 | {'quiet_start': 2} | 0 |
| 2026-10-26 | 1 | 1 | 0 | 1 | {} | 0 |
| 2026-10-27 | 3 | 1 | 0 | 1 | {} | 0 |
| 2026-10-29 | 5 | 1 | 0 | 1 | {} | 0 |
| 2026-11-02 | 1 | 1 | 0 | 1 | {} | 0 |
| 2026-11-09 | 1 | 1 | 0 | 1 | {} | 0 |
| 2026-12-03 | 2 | 1 | 0 | 1 | {} | 0 |
| 2026-12-09 | 2 | 1 | 0 | 1 | {} | 0 |

- A computer restart interrupted 6 sessions. The report uses complete reruns only. The captured order and depth records from the interrupted portions total 542. For 6 of 6 sessions their entire sequence was byte-identical with the same input hashes and worker as the rerun. [Restart comparison](../research/audits/doc149/results/restart_check.csv)

- The 42 completed replays used 11,012,301 calls to Engine.tick including finalization, 182,148,163 applied packets and 64 input files. Packet parts pass through the registry and engine at 100 ms intervals. Sessions run separately and all accounts on the same day share one market stream. Replay cannot recreate the exact scheduling or latency of the live process.

- No market packets on 2026-10-17, 2026-10-18, 2026-10-20. The 19 October tape is quarantined under the project’s D-095 defect for frozen call quotes and mid-session changes. Unresolved main accounts are excluded as a group. A completed tape can still contain outages or start late.

- The private code snapshot enables the Breakout rest, applies the level check to all members and disables the volatility floor. The isolated c20_9x copy also uses its later floor switch. The 115 crowd books stay fixed. The replay seeds historical days, clock data, levels and ranges from earlier dates and the dated noise profile for the session. The historical ranges supplement uses the project’s reconstruction. Older sessions cannot establish prospective performance.

- The main net model buys at the recorded ask and sells at the bid at the engine fill instants. It assumes the full quantity is available there. The depth model walks five displayed prices and checks size and age. A missing or stale quote, inadequate size or an unaffordable lot leaves the rest of that scenario unpriced. Charges affect quantity and cash. They do not rewrite the engine’s signal, stop, rest or exit decisions. The stress case adds 0.25% on each side to the touch price.

- Illustrative intraday tariffs from [Zerodha](https://zerodha.com/charges/) and [NSE levies](https://www.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies). ₹20 per executed order per 3,510-unit slice on each side, exchange 0.03553% and SEBI 0.0001% of premium turnover, GST 18% of these charges including brokerage, buy stamp duty 0.003% and sell STT 0.15%. No exercise, broker-specific extras or invoice rounding. The model cannot observe market impact, the queue, order rejection, replenishment or partial fills.

- Checks reported 0 sizing or depth-capture issues, 7 log lines matching the warning scan, 0 failed rule evaluations and 100 first pricing interruptions across all accounts and modes. See runs.csv for missing Summit readings, unpriced.csv for pricing interruptions and checks.csv for audit issues where present. The optional mem_brk book lacks its nightly levels in isolation. It belongs to neither Summit’s fixed crowd nor any of the tested entry pools.

- From the repository root, run `py -3.13 research/audits/doc149/report.py` to rescore the retained runs. `py -3.13 research/audits/doc149/batch.py --go` resumes unfinished days using the frozen snapshot. Input and engine hashes, start settings, pulses and raw paper output live under `data/replay/batch/doc149`. No account, live strategy or sizing setting was switched.

[Paired differences](../research/audits/doc149/results/paired.csv) · [Runner ledger](../research/audits/doc149/results/runners.csv) · [Trade overlap](../research/audits/doc149/results/overlap.csv) · [Fill depth](../research/audits/doc149/results/depth.csv) · [Decision log](../research/audits/doc149/results/decisions.csv) · [Source contributions](../research/audits/doc149/results/sources.csv)
