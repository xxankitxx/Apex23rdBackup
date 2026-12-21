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
