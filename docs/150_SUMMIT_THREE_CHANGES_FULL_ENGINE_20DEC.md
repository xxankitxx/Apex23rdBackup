# 150 · Do the three Summit changes improve profitability and consistency?

**42 of 42 market recordings complete** · 41 scored · 18 December 2026 reference policy · Indian rupees · IST

[Open the interactive trade comparison](../research/audits/doc150/results/comparison.html) · [Day-by-day CSV](../research/audits/doc150/results/comparison.csv) · [All accounts and charges](../research/audits/doc150/results/daily.csv) · [Every trade](../research/audits/doc150/results/trades.csv)

## Decision for Ankit

**The three features together failed both tests.** Against the same-pass Summit they earned ₹1,00,269.73 less after modeled costs (−5.85%), took five fewer trades and added one losing day. The combined account won on 27 of 41 dates. Summit won on 28. The worst cumulative decline at day close grew from ₹66,580.57 to ₹85,416.37. Of the 12 days with a changed result, five improved and seven deteriorated. All eight policies lost on the same 12 dates even if we could have chosen the best one each morning with hindsight.

**The strongest result for profit was Plan + Pressure.** It earned ₹17,51,187.86, up ₹37,348.52 or 2.18%. It took the same 237 entries, preserved all 32 Summit runners and added one. It still had 85 losing trades and 13 red days. Its median day fell from ₹11,810.57 to ₹8,904.16. Four dates improved and two deteriorated. Removing the biggest improvement leaves ₹13,308.81. The estimated range of plausible average daily changes spans zero.

**The strongest result for fewer losses was Plan alone.** It gained ₹21,477.87, reduced losing trades from 85 to 84, and turned one red day green. Its worst day and maximum close-to-close drawdown were unchanged. Only three days moved. Exclude 18 December and Plan trails Summit by ₹2,561.85. Under an extra 25 basis points per side, the 18 December gain of ₹1,763.92 becomes a loss of ₹713.35 and the improvement in losing-day count disappears.

I would keep the present Summit selection for now. If choosing which change to validate first on newly arriving trades, I would choose Plan. It fixes a real inconsistency in exit ownership and retains entry frequency. The higher total for Plan + Pressure relies on just three pressure exits. Neither result proves better live consistency. The default account is unchanged. The implementation and all combinations are selectable.

### What actually changed on the tape

**Clock rejected too many good trades.** It removed five profitable trades totaling ₹68,805.00 and one ₹13,349.55 loss, then admitted one new ₹10,108.13 loss. Changed capital on later, otherwise identical fills cost a further ₹71,328.06. On its own, Clock lost ₹1,36,891.65 relative to Summit. It removed three of Summit's 32 runners. The six omissions and one extra order explain the entire change in entry count. The two exit features did not add entries.

| Date | Original Apex ratio | Clock ratio | Actual change to entries | Clock-only net effect including later trades |
| --- | --- | --- | --- | ---: |
| 26 Oct | 0.555 | 0.493 | Skipped a winner | −4,789.90 |
| 27 Oct | 0.614 | 0.442 | Skipped a 22.68% winner | −44,216.53 |
| 2 Nov | 1.906 | Missing | Skipped a 20.16% winner | −13,637.29 |
| 5 Nov | 0.416 | 0.511 | Admitted a losing call | −10,108.13 |
| 11 Nov | 1.741 | Missing | Skipped a winner | −3,426.00 |
| 3 Dec | 0.508 | 0.462 | Avoided a losing put | +14,350.21 |
| 8 Dec | 0.637 | 0.339 | Skipped a 21.62% winner | −75,064.01 |

The ratio is ½ × gamma × estimated one-minute variance divided by absolute one-minute theta. Changing the estimator while retaining the same 0.50 threshold changed its meaning. On 2 and 11 November the new input was unavailable. Neither trigger received a usable estimate. A missing estimate cannot tell us whether the trade is attractive. Even the available ratio omits the directional delta gain, the change in implied volatility and trading costs. It cannot be interpreted as the probability that a premium will run.

On 8 December the missing first call cost ₹21,168.26 directly. With all-in sizing the lower account balance changed later quantities and cost another ₹53,895.74. The difference on that date alone exceeds the total benefit from both exit changes. Eight expiry days provided ₹12,16,789.76 of Summit’s ₹17,13,839.34. The full package lost ₹1,09,921.95 relative to Summit on expiry days and gained ₹9,652.23 on the other 33. The clock result also remains negative without the damaged files.

**Plan fixed a specific source conflict.** It took ownership of 46 pullbacks, yet only three exit paths changed. The same 25,800 put on 18 December had two possible managers. In replay, both the old and new Apex ratios failed the threshold (0.325 and 0.364). The Filler opened it at 12:25:05. Summit waited 123 minutes for the underlying stop at 14:28:15 and lost ₹20,801.80 after costs. Plan closed at 12:55:05 and made ₹4,012.96. The higher balance then made the final losing trade ₹775.04 more expensive. That explains the ₹24,039.71 improvement in the day's result.

**That was already a winner in the recorded account.** I checked the [actual paper journal](../data/paper/2026-12-18.json) and the [prior timing comparison](149_FULL_ENGINE_SUMMIT_VS_PAIR_AND_TRIO_19DEC.md). Apex Edge was selected at 12:25:12 and closed at 12:55:12 for ₹5,102.50 gross. The replay improvement fixes a path the historical engine took under different timing. It cannot be counted as additional profit on the recorded trade. The clock only addresses the variance sample. A delayed engine snapshot can still miss intervening packets, change the impulse trigger or move the order price.

On 22 October Plan realized a 20.91% move sooner and improved the day by ₹344.56. On 3 December the old exit locked a profit at 14:07:05. Plan waited until 14:27:33 and reduced the day by ₹2,906.41 when tested alone. The new 30-minute rule can still hold a stalled trade for longer than the 10–15 minutes you highlighted.

**Pressure helped two puts and cut one recovery.** There were 22 opposite signals while holding. Only four had a losing bid. One lacked peer confirmation. The other three were all opening-range puts and all three exited. The 12 pressure exits in the verification file are four copies of those same three events across feature combinations. There is no comparable evidence here for protecting calls or other entry sources.

| Date | Original trade net | Early exit net | Full day change | Outcome |
| --- | ---: | ---: | ---: | --- |
| 30 Oct | −10,405.82 | −3,399.30 | +12,999.59 | Smaller loss and more capital for subsequent winners |
| 13 Nov | +2,589.28 | −3,898.24 | −6,487.52 | Recovery missed, green day became red |
| 23 Nov | −13,780.17 | −5,378.83 | +9,358.58 | Smaller loss, full-day depth pricing unavailable |

Each event had all three peer votes. Bank Nifty, Fin Nifty and the basket rose about 3.2, 1.9 and 2.5 basis points on the false alarm. That was weaker than on 30 October, but the other successful exit on 23 November had only a 2.6 basis point Bank Nifty move. Choosing a cutoff from three cases would be unreliable. The direct exit improvement was ₹8,920.34. The rest of the ₹15,870.65 came from changed quantities on later trades. This experiment used opposing pressure to close a holding. It did not open a reverse trade or identify who was covering a short.

### What the test leaves unsolved

1. **Too many entries never get going.** Of Summit’s 85 losses, 43 showed less than a 3% favorable paper move. Those 43 cost ₹7,91,474.43. The combined version had 44. Leader alone supplied 24 of the original 43 and lost ₹5,04,643.10 on those trades. It also supplied 16 runners and earned ₹8,63,617.18 overall. Removing the whole source would destroy substantial profit. Peak movement is known only after entry and cannot serve as an entry filter.
2. **Losses still cluster.** The worst Summit day was 14 December. The first trade booked ₹3,071.73. Opening Range, Apex and Noise then lost ₹10,733.33, ₹9,363.79 and ₹13,117.32, with two smaller intervening trades. All eight accounts finished at −₹29,831.00. The new exit logic did not change those losing paths. With all-in exposure, repeated losses can compound across sources.
3. **Less giveback can conceal fewer gains.** With the three changes, realized giveback on days that had been positive fell by ₹1,00,283.06. Yet the value of winners fell by ₹2,02,625.48 while the value lost on losing trades fell by only ₹1,02,355.75. Eleven profitable-then-red days remained. Plan alone reduced that count to ten.
4. **Order size matters to the evidence.** Only 28 common days could be priced through five levels. On those dates the ask/bid difference was −₹1,409.54 and the depth difference was −₹1,260.16. The other 13 dates contributed ₹9,78,679.55 of the reference ask/bid result, including 8 December. The small difference on the depth subset does not erase the loss on the broader sample. On 30 October and 13 November the pressure order needed more than the best bid size. Both had enough at deeper levels. On 23 November an earlier order in the day broke the depth calculation.

### Next test worth running

Use new dates and log one decision record at the moment each strategy proposes an entry, including proposals rejected while occupied. Preserve the last completed spot interval, missing-data count, contract, spread, depth for the full order, expected move, both premium quotes, selected setup and the exit plan. Diff that record against replay using identical received packets before comparing profits. The 18 December source disagreement is a concrete acceptance case.

For Leader and Apex, test whether a directional push is actually reaching the option bid. At entry, estimate the underlying move needed to earn back the spread, charges and time decay for the whole quantity. Use delta and gamma for the spot term and vega for a range of volatility changes. Compare that requirement with **past** three-minute favorable moves in similar setups, alongside fresh heavyweight and sister-index direction. Score the chance of clearing costs before the adverse move. Treat absent measurements separately. At 60 and 180 seconds, compare the new executable liquidation value and underlying follow-through with that estimate. Test an earlier exit only if continuation deteriorates relative to its original setup. A valid test must also count the runners it cuts and all subsequent trades the freed account can take. This is a proposed follow-up, with no profit credited to it here.

Freeze the comparison before observing the next dates. Report aggregate net, paired daily change, red days, reversals, worst loss, 20% runner retention and depth failures. A change that needs one replay-specific rescue, eliminates large winners or only works on impossible fills is insufficient evidence for a live improvement.

### Reference integrity

The original Doc 149 comparison and this run agreed on Summit for 41 of 42 dates. On 3 November a difference in the adaptive voter changed the recent crowd count from 101/152 to 101/151, enough to change a Summit decision. The earlier study had ₹40,979.25 gross loss. The isolated comparison had ₹26,393.25 gross loss. The forecast feed could include holdings from experiment-only accounts, so I excluded those accounts from calibration and restarted the entire scored batch. The preliminary pilot is excluded.

A separate 3 November pass with the original snapshot and **no experimental accounts** matched all four Summit trades and all 80 adaptive voter trades in this study. Across dates, the adaptive voter differed from Doc 149 on 23 tapes, but only 3 November changed Summit. That is why this comparison uses the current same-pass ₹17,13,839.34 reference. The new run is a paired simulation of the December policy over reused dates. It cannot recreate every live scheduling decision, fill or prior policy.


## What I implemented

Each of the eight accounts independently steps through its own orders, active position, exits, account history, Summit rests and future eligibility in the full engine. The three changes create seven possible nonempty combinations. All were specified before the scored batch. No new time-of-day entry ban, partial position or loss-based position sizing was added.

1. **Clock.** An independent Apex Edge book uses integer-second spot closes from received, trusted quotes. It averages squared 60-second returns over the last 30 minutes across all available starting seconds. It requires five minutes of observations, fresh endpoints and at least 90% valid pairs. Later observations cannot revise a closed second. The threshold stays 0.50. The original account retains the prior estimator. This stabilizes the variance input. Other trigger calculations still depend on the observations the engine receives.

2. **Plan.** For an actual impulse pullback, the account manages its option independently of whether Apex Edge or the Pullback Filler won the entry. Non-expiring pullbacks use the existing −10%/+20% premium bracket and 30-minute limit. Expiring pullbacks use the existing underlying impulse invalidation, extension target and profit lock. Expiry retests and other setups keep their source’s exit. The account retains emergency exits and the Summit late take.

3. **Pressure.** A separate signal book watches a 15-minute range break that reverses within 180 seconds. It requires agreement from futures and crossing of the old option spreads in opposite directions over 15 seconds. When the book fills on the opposite side, the held bid must be below its entry ask and at least two of the heavyweight basket, Bank Nifty futures and Fin Nifty must move against the trade over 60 seconds. Both endpoints require quotes no older than five seconds. The basket requires 70% of its weight. Missing values do not vote. To exit, a new quote must arrive one to five seconds later and show sufficient size at the bid or through five levels. An already pending source exit takes precedence. These prices are a proxy for a possible unwind. They do not reveal traders’ intentions.

## The eight account results

The main comparison uses the same sessions and prices buys at the ask and sales at the bid plus charges. W/L counts trades. Up/down/flat counts days. A reversal day closed negative after at least one profitable account balance earlier in the day. Drawdown is the largest drop in the cumulative sum of daily results measured at session close.

| Features | Dates | Trades | W/L | Up/down/flat | Net | Median | Worst | Drawdown | Reversal days |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Summit | 41 | 237 | 152/85 | 28/13/0 | +1,713,839.34 | +11,810.57 | -29,831.00 | -66,580.57 | 11 |
| Clock | 41 | 232 | 147/85 | 27/14/0 | +1,576,947.69 | +11,173.39 | -31,053.14 | -85,416.37 | 11 |
| Plan | 41 | 237 | 153/84 | 29/12/0 | +1,735,317.21 | +8,904.16 | -29,831.00 | -66,580.57 | 10 |
| Pressure | 41 | 237 | 151/86 | 27/14/0 | +1,729,709.99 | +11,810.57 | -29,831.00 | -66,580.57 | 12 |
| Clock + Plan | 41 | 232 | 148/84 | 28/13/0 | +1,597,698.96 | +11,173.39 | -31,053.14 | -85,416.37 | 10 |
| Clock + Pressure | 41 | 232 | 146/86 | 26/15/0 | +1,592,818.35 | +11,173.39 | -31,053.14 | -85,416.37 | 12 |
| Plan + Pressure | 41 | 237 | 152/85 | 28/13/0 | +1,751,187.86 | +8,904.16 | -29,831.00 | -66,580.57 | 11 |
| Clock + Plan + Pressure | 41 | 232 | 147/85 | 27/14/0 | +1,613,569.61 | +11,173.39 | -31,053.14 | -85,416.37 | 11 |

## Day by day

All three changes versus current Summit. Each W/L is measured after modeled costs. The CSV includes total money earned by winning trades, total money lost, maximum booked gains, giveback, charges, quantities in the linked ledger and the first different trade on each date.

| Day | Summit N | W/L | Summit net | All three N | W/L | All three net | All three Δ | Plan net | Plan + Pressure net |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-10-21 | 5 | 2/3 | -13,932.46 | 5 | 2/3 | -13,932.46 | 0 | -13,932.46 | -13,932.46 |
| 2026-10-22 | 6 | 3/3 | -947.45 | 6 | 3/3 | -602.89 | +344.56 | -602.89 | -602.89 |
| 2026-10-23 | 9 | 7/2 | +32,647.48 | 9 | 7/2 | +32,647.48 | 0 | +32,647.48 | +32,647.48 |
| 2026-10-26 | 9 | 8/1 | +163,092.25 | 8 | 7/1 | +158,302.35 | -4,789.90 | +163,092.25 | +163,092.25 |
| 2026-10-27 | 14 | 11/3 | +144,406.07 | 13 | 10/3 | +100,189.53 | -44,216.53 | +144,406.07 | +144,406.07 |
| 2026-10-28 | 7 | 5/2 | +37,511.55 | 7 | 5/2 | +37,511.55 | 0 | +37,511.55 | +37,511.55 |
| 2026-10-29 | 4 | 2/2 | +16,649.78 | 4 | 2/2 | +16,649.78 | 0 | +16,649.78 | +16,649.78 |
| 2026-10-30 | 4 | 3/1 | +35,437.97 | 4 | 3/1 | +48,437.56 | +12,999.59 | +35,437.97 | +48,437.56 |
| 2026-11-02 | 5 | 2/3 | -17,415.85 | 4 | 1/3 | -31,053.14 | -13,637.29 | -17,415.85 | -17,415.85 |
| 2026-11-03 | 4 | 1/3 | -27,680.77 | 4 | 1/3 | -27,680.77 | 0 | -27,680.77 | -27,680.77 |
| 2026-11-04 | 5 | 2/3 | -21,483.95 | 5 | 2/3 | -21,483.95 | 0 | -21,483.95 | -21,483.95 |
| 2026-11-05 | 3 | 1/2 | +4,909.63 | 4 | 1/3 | -5,198.51 | -10,108.13 | +4,909.63 | +4,909.63 |
| 2026-11-06 | 4 | 3/1 | +8,344.67 | 4 | 3/1 | +8,344.67 | 0 | +8,344.67 | +8,344.67 |
| 2026-11-09 | 13 | 9/4 | +173,897.30 | 13 | 9/4 | +173,897.30 | 0 | +173,897.30 | +173,897.30 |
| 2026-11-11 | 3 | 3/0 | +14,599.39 | 2 | 2/0 | +11,173.39 | -3,426.00 | +14,599.39 | +14,599.39 |
| 2026-11-12 | 6 | 4/2 | -5,393.45 | 6 | 4/2 | -5,393.45 | 0 | -5,393.45 | -5,393.45 |
| 2026-11-13 | 5 | 3/2 | +357.79 | 5 | 2/3 | -6,129.73 | -6,487.52 | +357.79 | -6,129.73 |
| 2026-11-16 | 2 | 1/1 | -2,033.94 | 2 | 1/1 | -2,033.94 | 0 | -2,033.94 | -2,033.94 |
| 2026-11-17 | 8 | 7/1 | +313,633.11 | 8 | 7/1 | +313,633.11 | 0 | +313,633.11 | +313,633.11 |
| 2026-11-18 | 8 | 4/4 | +386.08 | 8 | 4/4 | +386.08 | 0 | +386.08 | +386.08 |
| 2026-11-19 | 4 | 3/1 | +23,324.76 | 4 | 3/1 | +23,324.76 | 0 | +23,324.76 | +23,324.76 |
| 2026-11-20 | 3 | 2/1 | +26,503.68 | 3 | 2/1 | +26,503.68 | 0 | +26,503.68 | +26,503.68 |
| 2026-11-23 | 11 | 6/5 | +32,981.11 | 11 | 6/5 | +42,339.69 | +9,358.58 | +32,981.11 | +42,339.69 |
| 2026-11-25 | 6 | 6/0 | +98,907.65 | 6 | 6/0 | +98,907.65 | 0 | +98,907.65 | +98,907.65 |
| 2026-11-26 | 5 | 5/0 | +67,605.04 | 5 | 5/0 | +67,605.04 | 0 | +67,605.04 | +67,605.04 |
| 2026-11-27 | 5 | 4/1 | +29,544.08 | 5 | 4/1 | +29,544.08 | 0 | +29,544.08 | +29,544.08 |
| 2026-11-30 | 2 | 1/1 | +463.76 | 2 | 1/1 | +463.76 | 0 | +463.76 | +463.76 |
| 2026-12-01 | 12 | 8/4 | +205,027.64 | 12 | 8/4 | +205,027.64 | 0 | +205,027.64 | +205,027.64 |
| 2026-12-02 | 3 | 2/1 | +1,524.26 | 3 | 2/1 | +1,524.26 | 0 | +1,524.26 | +1,524.26 |
| 2026-12-03 | 5 | 3/2 | +11,810.57 | 4 | 3/1 | +22,527.77 | +10,717.20 | +8,904.16 | +8,904.16 |
| 2026-12-04 | 4 | 3/1 | -4,261.85 | 4 | 3/1 | -4,261.85 | 0 | -4,261.85 | -4,261.85 |
| 2026-12-07 | 3 | 1/2 | -973.34 | 3 | 1/2 | -973.34 | 0 | -973.34 | -973.34 |
| 2026-12-08 | 12 | 8/4 | +356,921.65 | 11 | 7/4 | +281,857.64 | -75,064.01 | +356,921.65 | +356,921.65 |
| 2026-12-09 | 5 | 3/2 | -1,770.60 | 5 | 3/2 | -1,770.60 | 0 | -1,770.60 | -1,770.60 |
| 2026-12-10 | 3 | 2/1 | +5,544.20 | 3 | 2/1 | +5,544.20 | 0 | +5,544.20 | +5,544.20 |
| 2026-12-11 | 4 | 3/1 | +31,430.31 | 4 | 3/1 | +31,430.31 | 0 | +31,430.31 | +31,430.31 |
| 2026-12-14 | 6 | 2/4 | -29,831.00 | 6 | 2/4 | -29,831.00 | 0 | -29,831.00 | -29,831.00 |
| 2026-12-15 | 8 | 4/4 | +17,603.66 | 8 | 4/4 | +17,603.66 | 0 | +17,603.66 | +17,603.66 |
| 2026-12-16 | 3 | 2/1 | +12,287.15 | 3 | 2/1 | +12,287.15 | 0 | +12,287.15 | +12,287.15 |
| 2026-12-17 | 4 | 1/3 | -5,512.79 | 4 | 1/3 | -5,512.79 | 0 | -5,512.79 | -5,512.79 |
| 2026-12-18 | 5 | 2/3 | -22,275.80 | 5 | 3/2 | +1,763.92 | +24,039.71 | +1,763.92 | +1,763.92 |

**Excluded 2026-10-19** · defective · Summit 9 trades (6/3), raw simulation +141,236.35 · All three 9 trades (6/3), raw simulation +141,236.35. Figures shown only to reconcile the files.

## Which change affected the result?

Each row measures the change in net profit from adding one feature. Alone compares it to Summit. Last adds it to the other two. The average assigns interactions by averaging its contribution across all six possible orders of adding the three features. Those averages sum to the combined difference before rounding. Up and down count dates by the sign of that average.

| Feature | Alone | Last | Average contribution | Up / down |
| --- | --- | --- | --- | --- |
| Clock | -136,891.65 | -137,618.25 | -137,254.95 | 1 / 6 |
| Plan | +21,477.87 | +20,751.27 | +21,114.57 | 2 / 1 |
| Pressure | +15,870.65 | +15,870.65 | +15,870.65 | 2 / 1 |

The following table measures whether the strategy preserved large winners. A runner closed at least 20% above its engine entry price. Kept counts the original runners that still closed up at least 20% for the same contract and entry instant. Money and loss classification use ask/bid after charges. The three loss characteristics overlap. Premium movements use the paper prices. Giveback sums declines from the highest realized net profit to the closing result on days that had been positive.

| Policy | Net winners ₹ | Net losers ₹ | Runners | Kept | Losses with peak <3% | Losses ≥15 min | Losses down ≥10% | Giveback ₹ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Summit | +3,047,698.64 | -1,333,859.30 | 32 | 32/32 | 43 | 25 | 52 | +727,434.72 |
| Clock | +2,836,734.94 | -1,259,787.25 | 29 | 29/32 | 43 | 25 | 51 | +653,894.27 |
| Plan | +3,049,963.21 | -1,314,646.00 | 33 | 32/32 | 43 | 24 | 51 | +706,469.58 |
| Pressure | +3,054,498.90 | -1,324,788.90 | 32 | 32/32 | 44 | 25 | 50 | +724,563.66 |
| Clock + Plan | +2,838,272.91 | -1,240,573.95 | 30 | 29/32 | 43 | 24 | 50 | +630,022.72 |
| Clock + Pressure | +2,843,535.19 | -1,250,716.85 | 29 | 29/32 | 44 | 25 | 49 | +651,023.21 |
| Plan + Pressure | +3,056,763.47 | -1,305,575.60 | 33 | 32/32 | 44 | 24 | 49 | +703,598.52 |
| Clock + Plan + Pressure | +2,845,073.16 | -1,231,503.55 | 30 | 29/32 | 44 | 24 | 48 | +627,151.66 |

[Entry-by-entry matches](../research/audits/doc150/results/entry_pairs.csv) · [Net impact by date and type](../research/audits/doc150/results/impact.csv) · [Feature contributions by date](../research/audits/doc150/results/contributions.csv) · [Runner and loss counts](../research/audits/doc150/results/outcomes.csv)

## Did the differences persist across sessions?

Differences are compared within each date against Summit. The last column is a descriptive central 95% interval for the mean daily change using 5,000 paired circular resamples of three consecutive sessions. The observations are reused development dates. The interval cannot establish independent future performance or correct for choosing among many variants.

| Change | Better/worse/tied | Net Δ | Median Δ | Δ without best date | Mean Δ range |
| --- | --- | --- | --- | --- | --- |
| Clock | 1/6/34 | -136,891.65 | 0 | -151,241.86 | -7,806.27 to +37.29 |
| Plan | 2/1/38 | +21,477.87 | 0 | -2,561.85 | -204.26 to +1,775.81 |
| Pressure | 2/1/38 | +15,870.65 | 0 | +2,871.07 | -316.46 to +1,249.47 |
| Clock + Plan | 3/6/32 | -116,140.38 | 0 | -140,180.10 | -7,472.74 to +917.87 |
| Clock + Pressure | 3/7/31 | -121,021.00 | 0 | -135,371.21 | -7,422.64 to +569.97 |
| Plan + Pressure | 4/2/35 | +37,348.52 | 0 | +13,308.81 | -238.03 to +2,422.91 |
| Clock + Plan + Pressure | 5/7/29 | -100,269.73 | 0 | -124,309.44 | -7,194.73 to +1,406.10 |

| Session group | Dates | Summit | All three | Δ | Red before/after |
| --- | --- | --- | --- | --- | --- |
| Comparable | 41 | +1,713,839.34 | +1,613,569.61 | -100,269.73 | 13/14 |
| Intact files | 34 | +1,223,169.82 | +1,174,826.62 | -48,343.20 | 11/12 |
| Expiry | 8 | +1,216,789.76 | +1,106,867.81 | -109,921.95 | 1/1 |
| Other dates | 33 | +497,049.58 | +506,701.81 | +9,652.23 | 12/13 |
| October–November | 27 | +1,136,315.29 | +1,076,352.64 | -59,962.65 | 7/9 |
| December | 14 | +577,524.06 | +537,216.97 | -40,307.09 | 6/5 |

### Execution and cost sensitivity

| Assumption | Common dates | Summit | All three | Δ | Red before/after |
| --- | --- | --- | --- | --- | --- |
| gross | 41 | +1,905,527.00 | +1,794,214.50 | -111,312.50 | 11/12 |
| fees | 41 | +1,795,815.00 | +1,690,821.22 | -104,993.78 | 13/13 |
| touch | 41 | +1,713,839.34 | +1,613,569.61 | -100,269.73 | 13/14 |
| depth | 28 | +726,513.73 | +725,253.57 | -1,260.16 | 9/10 |
| stress | 41 | +1,529,598.56 | +1,443,117.47 | -86,481.09 | 17/18 |

For the two exit alternatives, these totals use dates available to all eight accounts. The second figure in each cell is the number of losing days.

| Sample or pricing | Dates | Summit | Plan | Plan + Pressure |
| --- | --- | --- | --- | --- |
| Intact files | 34 | +1,223,169.82 · 11 | +1,247,554.10 · 10 | +1,263,424.75 · 11 |
| Expiry | 8 | +1,216,789.76 · 1 | +1,216,789.76 · 1 | +1,226,148.34 · 1 |
| Other dates | 33 | +497,049.58 · 12 | +518,527.45 · 11 | +525,039.52 · 12 |
| October–November | 27 | +1,136,315.29 · 7 | +1,136,659.85 · 7 | +1,152,530.50 · 8 |
| December | 14 | +577,524.06 · 6 | +598,657.36 · 5 | +598,657.36 · 5 |
| depth | 28 | +726,513.73 · 9 | +750,514.52 · 8 | +757,010.31 · 9 |
| stress | 41 | +1,529,598.56 · 17 | +1,551,697.75 · 17 | +1,565,597.85 · 17 |

**Gross** uses the engine’s own fills. **Fees** adds modeled charges at those prices. **Touch** assumes all units at the ask on entry and bid on exit. **Depth** instead walks up to five visible levels with independently matched depth timestamps, matching top price, freshness within five seconds and enough size. A pricing failure leaves that scenario unknown for the rest of the day. The depth comparison is a subset and can exclude especially active dates. **Stress** adds another 0.25% adverse fill on each side to touch.

Every day starts with ₹100,000. Each account buys the maximum affordable whole 65-unit lots, one position at a time. The net ledger recalculates affordability after buy charges and compounds subsequent lot counts within the day. Decisions and stop levels use the engine’s original fills. Only the cost ledger changes quantities after fees. The total is the sum of daily results with replenished capital. The tape cannot prove actual order execution, market impact, a broker-specific bill or queue priority.

The modeled intraday schedule follows [Zerodha](https://zerodha.com/charges/) and [NSE levies](https://www.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies). ₹20 brokerage per 3,510-unit slice per side, 0.03553% exchange fee, 0.0001% SEBI, 18% GST on those services, 0.003% buy stamp duty and 0.15% sell STT on premium. No exercise or invoice rounding.

### How often did the changes actually fire?

| Policy | Clock entries | Premium plan | Structure plan | Opposite alerts | Losing bid | Peer confirmation while losing | Pressure exits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Summit | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Clock | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| Plan | 0 | 39 | 7 | 0 | 0 | 0 | 0 |
| Pressure | 0 | 0 | 0 | 22 | 4 | 3 | 3 |
| Clock + Plan | 37 | 36 | 7 | 0 | 0 | 0 | 0 |
| Clock + Pressure | 37 | 0 | 0 | 22 | 4 | 3 | 3 |
| Plan + Pressure | 0 | 39 | 7 | 22 | 4 | 3 | 3 |
| Clock + Plan + Pressure | 37 | 36 | 7 | 22 | 4 | 3 | 3 |

The pressure filter is stricter than Doc 149’s retrospective exit experiment. Its signal book uses the original failed-break design with a breach and return of half the scale, where scale is the greater of three points and 1.4826 times the median absolute 15-second forward move. It consumes a level once per side and rounded five-point bucket. A new exposure can appear only when the signal book is free. All-in size is checked at the execution decision. Net impact of freeing the account includes later changed entries.

## Coverage and audit trail

Full 100 ms engine replay across 64 files, 11,012,301 engine calls including finalization and 182,148,163 applied packets. 42 independent packet counts agree. 41 of 42 reference account ledgers matched the previous full replay on source, contract, trigger, entry, exit, both quotes, quantity, gross P&L and reason. The input snapshot includes the previously reconstructed prior ranges and the current c20_9x floor date override only in the replay copy. Missing optional mem_brk nightly inputs are outside the five sources and the 115-book crowd.

No market packets on 2026-10-17, 2026-10-18, 2026-10-20. The known frozen call quotes on 19 October disqualify that whole tape. Damaged files are read up to the last readable packet and the next part is processed if available. The intact comparison removes decompression failures, logged drops, count mismatches and unmatched depth levels. No missing time is synthesized.

| Day | Status | Parts | Damaged | Reported drops | Skipped Summit readings across accounts | Failed checks | Level mismatches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-10-19 | defective | 5 | 0 | 0 | {} | 0 | 0 |
| 2026-10-21 | scored | 1 | 0 | 0 | {'quiet_start': 16} | 0 | 0 |
| 2026-10-26 | scored | 1 | 1 | 0 | {} | 0 | 0 |
| 2026-10-27 | scored | 3 | 1 | 0 | {} | 0 | 0 |
| 2026-10-29 | scored | 5 | 1 | 0 | {} | 0 | 0 |
| 2026-11-02 | scored | 1 | 1 | 0 | {} | 0 | 0 |
| 2026-11-09 | scored | 1 | 1 | 0 | {} | 0 | 0 |
| 2026-12-03 | scored | 2 | 1 | 0 | {} | 0 | 0 |
| 2026-12-09 | scored | 2 | 1 | 0 | {} | 0 | 0 |

Recorded 0 sizing or depth capture issues and 108 first pricing interruptions across all dates, accounts and pricing scenarios. The logs and CSVs retain the quarantined date. No live account was switched.

[Engine runs](../research/audits/doc150/results/runs.csv) · [Reference checks](../research/audits/doc150/results/baseline_check.csv) · [Gate observations](../research/audits/doc150/results/gate_readings.csv) · [Exit decisions](../research/audits/doc150/results/management.csv) · [Missing prices](../research/audits/doc150/results/unpriced.csv) · [Reproduction](../research/audits/doc150/README.md)
