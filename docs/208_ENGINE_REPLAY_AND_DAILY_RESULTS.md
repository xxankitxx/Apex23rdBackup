# 208 · All-in engine comparison across 46 recorded dates

[Interactive trade and day comparison](../data/replay/batch/doc205/Daily-205.html) · [Original design](205_FULL_ENGINE_PROTOCOL_27DEC.md) · [Book-by-book tests](207_SHADOW_BOOK_PROTOCOL_27DEC.md) · [All 46 dates in CSV](../data/replay/batch/doc205/tables/results_by_date.csv)

**The five changes together made the pair worse.** On all 46 dates the pair earned ₹220,917.37, Summit earned ₹1,308,901.52 and the combination lost ₹17,065.43. Removing the defective recording still leaves the combination ₹228,807.30 behind the pair. On these 45 dates it took 34 fewer trades, recorded ten additional losses and gave up five of ten net 20% winners. I would not treat this combination as an improvement.

| All 46 dates, including 19 October | Net ₹ | Trades | Wins | Losses | Red days | ≥20% |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Current pair | 220,917.37 | 171 | 84 | 87 | 19 | 10 |
| Summit | 1,308,901.52 | 255 | 156 | 99 | 16 | 26 |
| A · Premise | 159,618.42 | 172 | 79 | 93 | 21 | 8 |
| B · Premium room | 124,371.30 | 151 | 71 | 80 | 20 | 9 |
| C · Regime | 238,806.93 | 157 | 79 | 78 | 18 | 9 |
| D · Slot | 220,917.37 | 171 | 84 | 87 | 19 | 10 |
| E · Trade state | 27,152.27 | 173 | 53 | 120 | 21 | 7 |
| All five | −17,065.43 | 137 | 39 | 98 | 23 | 5 |

### What explains the difference

- **Trade selection mattered more than exit refinement.** On the 45-date sample, ₹928,731.77 of Summit’s ₹1,015,622.12 advantage came from orders unique to Summit. Orders missing from Summit saved ₹80,534.33 net. Shared entries contributed the remaining ₹6,356.02. This decomposition includes the effect of prior decisions on what could be purchased.
- **The exits saved smaller amounts than they surrendered.** The combination helped 20 of 36 earlier sales at identical entry exposure, saving ₹134,781.43. The other 16 cost ₹251,342.65. Even an exit rule that helps more often than it hurts can destroy net profit.
- **The filters removed too many winners.** Of the pair’s 35 explicitly refused orders, 16 losses were avoided and 19 winners were surrendered. The net cost was ₹84,721.72. The remaining damage came from different subsequent exposure and a replacement loss.
- **The most promising of the five was C alone.** Restricting the opening-range filter to its specified regimes added ₹17,889.56 and removed nine losing trades. It also removed five wins, including one 20% winner. Removing its two biggest incremental gains turns the advantage into a ₹5,488.17 deficit. D had no eligible ranked conflict, so its equality to the pair supplies no evidence for the ranking method.
- **The extra source did not rescue the package.** Adding Leader produced ₹68,816.18 on 160 trades with 110 losses. It recovered some of the combined loss and still trailed the original pair by ₹150,259.98.
- **Check the existing Plan + Pressure account as a separate candidate.** It earned ₹1,270,481.19 on 244 trades with 95 losses and 16 red days, ₹35,782.91 above Summit. Only six dates differed. Removing its two best incremental gains leaves a ₹1,577.43 deficit. This is a reason to examine the few changed sales, with little evidence for a general advantage.

The account-by-account investigation, including what the engine did and which modifications were estimated on existing orders, is in [Doc 209](209_SHADOW_BOOK_FINDINGS.md).

All 46 tapes completed. The main comparison uses 45 dates shared by the two controls, A through E and the combination. The known defective 19 October recording is shown separately in the calendar. No strategy has been promoted or changed in production.

Each date and account starts afresh at ₹100,000. Purchases use all affordable 65-unit lots after buy charges. Values below are rupees after modeled fees unless stated otherwise. Summing daily results does not model a continuously compounded account. No account totals are added to another account.

## What paid and what lost

| Account | Net ₹ | vs pair | vs Summit | Trades | Won | Lost | Loss % | Green / red / idle | ≥20% | Fees ₹ |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Current pair | 219,076.16 | 0.00 | −1,015,622.12 | 167 | 82 | 85 | 50.898 | 25 / 19 / 1 | 10 | 47,134.59 |
| Summit | 1,234,698.28 | 1,015,622.12 | 0.00 | 244 | 149 | 95 | 38.934 | 28 / 16 / 1 | 24 | 85,760.47 |
| A · Premise | 145,949.68 | −73,126.48 | −1,088,748.60 | 168 | 77 | 91 | 54.167 | 23 / 21 / 1 | 8 | 46,551.07 |
| B · Premium room | 122,530.09 | −96,546.07 | −1,112,168.19 | 147 | 69 | 78 | 53.061 | 24 / 20 / 1 | 9 | 40,821.41 |
| C · Regime | 236,965.72 | 17,889.56 | −997,732.56 | 153 | 77 | 76 | 49.673 | 25 / 18 / 2 | 9 | 43,265.53 |
| D · Slot | 219,076.16 | 0.00 | −1,015,622.12 | 167 | 82 | 85 | 50.898 | 25 / 19 / 1 | 10 | 47,134.59 |
| E · Trade state | 34,486.56 | −184,589.60 | −1,200,211.72 | 169 | 52 | 117 | 69.231 | 24 / 20 / 1 | 7 | 46,243.44 |
| All five | −9,731.14 | −228,807.30 | −1,244,429.42 | 133 | 38 | 95 | 71.429 | 19 / 22 / 4 | 5 | 35,939.14 |

A runner here means the realized net gain was at least 20% of the option premium paid. A market high that could not be sold is not counted. Idle means no closed trade. A flat day with trades goes in neither the green nor red count.

## Do the results depend on a few sessions?

All changes below are differences from the pair on the same dates. The two halves are chronological, not a blind holdout. The best two are removed separately for each strategy using its incremental gains. The interval resamples whole paired dates 2,500 times and does not adjust for testing multiple policies.

| Policy | Better / worse | First half | Later half | Without two best gains | Paired 95% interval | Extra costs Δ |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Summit | 24 / 19 | 720,206.04 | 295,416.08 | 510,884.34 | 266,108.72 to 1,917,447.71 | 946,646.76 |
| A · Premise | 6 / 6 | −21,471.97 | −51,654.51 | −110,088.75 | −213,802.04 to 44,774.21 | −71,910.59 |
| B · Premium room | 6 / 12 | −89,471.02 | −7,075.05 | −121,434.49 | −197,441.48 to −4,011.37 | −85,382.27 |
| C · Regime | 9 / 6 | 6,909.54 | 10,980.02 | −5,488.17 | −64,549.42 to 96,554.50 | 24,677.29 |
| D · Slot | 0 / 0 | 0.00 | 0.00 | 0.00 | 0.00 to 0.00 | 0.00 |
| E · Trade state | 15 / 18 | −92,291.21 | −92,298.39 | −221,531.41 | −396,052.76 to −1,534.18 | −182,798.71 |
| All five | 17 / 24 | −156,303.30 | −72,504.00 | −276,058.84 | −473,601.10 to −13,773.33 | −208,953.31 |

These are net amounts after costs for each sample. The stricter sample requires start at or before 09:15, end at or after 15:30, no damaged file, no reversed packet clock, no gap longer than 60 seconds and no known defect. Shorter outages remain possible. Extra cost adds 25 basis points on each leg at the recorded quantity. It does not resize subsequent orders.

| Account | Stricter (32) | Without 17 Nov and 8 Dec | Extra cost net | Median day | Worst day | Peak to trough | Touch legs / total |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Current pair | 56,931.29 | 222,115.33 | 136,708.74 | 2,467.14 | −34,121.79 | −134,979.71 | 175 / 334 |
| Summit | 657,208.69 | 821,045.30 | 1,083,355.50 | 8,501.32 | −38,990.87 | −114,459.86 | 206 / 488 |
| A · Premise | 27,093.69 | 159,822.03 | 64,798.15 | 1,714.38 | −34,121.79 | −158,102.76 | 169 / 336 |
| B · Premium room | −33,947.14 | 140,076.09 | 51,326.47 | 2,467.14 | −34,121.79 | −120,315.81 | 158 / 294 |
| C · Regime | 82,260.16 | 240,004.89 | 161,386.03 | 1,714.38 | −34,121.79 | −109,251.31 | 159 / 306 |
| D · Slot | 56,931.29 | 222,115.33 | 136,708.74 | 2,467.14 | −34,121.79 | −134,979.71 | 175 / 334 |
| E · Trade state | −35,837.11 | 56,846.53 | −46,089.97 | 1,714.38 | −35,769.59 | −157,787.52 | 140 / 338 |
| All five | −89,435.22 | 8,157.88 | −72,244.57 | 0.00 | −35,769.59 | −128,896.18 | 112 / 266 |

Peak to trough uses the chronological sum of daily reset profits at the closes. It cannot measure an intraday drawdown. A touch prices the whole quantity at the best quote because the depth data did not establish a full sweep. It can overstate executable profit.

## Day by day

Each account cell shows net ₹, then wins / losses / total trades. A blank is unavailable, never zero. The tape column identifies a known defect, a failed quality check or a pass on the stricter checks. Every reported day includes the entire readable recording, including time after 15:30.

| Date | Tape | Current pair | Summit | All five | vs pair | vs Summit |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2026-10-19 | Defect | 1,841.21 · 2/2/4 | 74,203.24 · 7/4/11 | −7,334.29 · 1/3/4 | −9,175.50 | −81,537.53 |
| 2026-10-21 | Pass | 1,242.06 · 3/3/6 | −13,961.68 · 2/3/5 | −22,616.70 · 0/4/4 | −23,858.76 | −8,655.02 |
| 2026-10-22 | Pass | 7,647.86 · 2/3/5 | 307.10 · 2/3/5 | 21,422.02 · 2/2/4 | 13,774.16 | 21,114.92 |
| 2026-10-23 | Check | 62,327.94 · 6/2/8 | 32,498.17 · 7/2/9 | 27,933.29 · 3/4/7 | −34,394.65 | −4,564.88 |
| 2026-10-26 | Check | −7,029.31 · 2/3/5 | 162,728.49 · 8/1/9 | −8,523.49 · 0/4/4 | −1,494.18 | −171,251.98 |
| 2026-10-27 | Check | 57,012.06 · 3/0/3 | 133,268.23 · 11/3/14 | 9,802.00 · 1/1/2 | −47,210.06 | −123,466.23 |
| 2026-10-28 | Check | −288.97 · 4/3/7 | 33,829.64 · 5/2/7 | −18,044.83 · 1/4/5 | −17,755.86 | −51,874.47 |
| 2026-10-29 | Check | 16,607.52 · 2/2/4 | 16,607.52 · 2/2/4 | 17,387.08 · 2/1/3 | 779.56 | 779.56 |
| 2026-10-30 | Pass | 4,542.51 · 2/4/6 | 35,376.26 · 3/1/4 | 12,353.60 · 1/3/4 | 7,811.09 | −23,022.66 |
| 2026-11-02 | Check | 15,532.92 · 2/2/4 | 17,323.16 · 5/1/6 | 26,269.98 · 2/2/4 | 10,737.06 | 8,946.82 |
| 2026-11-03 | Pass | −18,888.62 · 0/2/2 | −26,709.47 · 1/3/4 | −14,052.17 · 0/2/2 | 4,836.45 | 12,657.30 |
| 2026-11-04 | Pass | 17,991.41 · 1/0/1 | −22,433.70 · 2/3/5 | 17,991.41 · 1/0/1 | 0.00 | 40,425.11 |
| 2026-11-05 | Pass | 7,020.42 · 2/1/3 | 5,967.30 · 1/1/2 | −4,360.15 · 1/1/2 | −11,380.57 | −10,327.45 |
| 2026-11-06 | Check | 16,163.03 · 3/1/4 | 13,727.35 · 4/1/5 | 14,392.40 · 2/1/3 | −1,770.63 | 665.05 |
| 2026-11-09 | Check | −5,681.39 · 1/1/2 | 176,391.20 · 9/4/13 | −1,698.09 · 1/1/2 | 3,983.30 | −178,089.29 |
| 2026-11-11 | Check | 2,648.10 · 2/2/4 | 8,501.32 · 3/1/4 | 2,008.00 · 1/1/2 | −640.10 | −6,493.32 |
| 2026-11-12 | Pass | −9,470.54 · 0/1/1 | −5,458.35 · 4/2/6 | −2,119.60 · 0/1/1 | 7,350.94 | 3,338.75 |
| 2026-11-13 | Check | −3,487.66 · 1/2/3 | 305.80 · 3/2/5 | 7,304.92 · 1/1/2 | 10,792.58 | 6,999.12 |
| 2026-11-16 | Pass | −6,195.55 · 1/1/2 | −2,059.89 · 1/1/2 | 0.00 · 0/0/0 | 6,195.55 | 2,059.89 |
| 2026-11-17 | Pass | −5,506.31 · 1/2/3 | 317,158.88 · 7/1/8 | −5,974.87 · 0/2/2 | −468.56 | −323,133.75 |
| 2026-11-18 | Pass | 29,147.34 · 4/2/6 | 15,578.94 · 4/3/7 | 6,313.07 · 1/4/5 | −22,834.27 | −9,265.87 |
| 2026-11-19 | Pass | 16,596.23 · 2/1/3 | 42,664.80 · 3/0/3 | 16,596.23 · 2/1/3 | 0.00 | −26,068.57 |
| 2026-11-20 | Pass | 49,941.97 · 3/1/4 | 26,467.99 · 2/1/3 | −10,814.38 · 0/3/3 | −60,756.35 | −37,282.37 |
| 2026-11-23 | Pass | 10,552.40 · 2/2/4 | 43,047.41 · 6/5/11 | −18,302.46 · 0/4/4 | −28,854.86 | −61,349.87 |
| 2026-11-25 | Pass | 32,366.57 · 2/0/2 | 85,426.40 · 6/0/6 | 12,987.72 · 1/0/1 | −19,378.85 | −72,438.68 |
| 2026-11-26 | Pass | 26,985.20 · 3/2/5 | 50,940.06 · 5/1/6 | 3,129.77 · 1/3/4 | −23,855.43 | −47,810.29 |
| 2026-11-27 | Pass | 10,837.73 · 4/2/6 | 30,552.13 · 4/1/5 | −4,700.60 · 1/4/5 | −15,538.33 | −35,252.73 |
| 2026-11-30 | Pass | 0.00 · 0/0/0 | 0.00 · 0/0/0 | 0.00 · 0/0/0 | 0.00 | 0.00 |
| 2026-12-01 | Pass | −6,079.46 · 1/2/3 | 88,816.66 · 5/4/9 | −12,198.98 · 0/3/3 | −6,119.52 | −101,015.64 |
| 2026-12-02 | Pass | 4,382.29 · 1/0/1 | −60.51 · 2/1/3 | 0.00 · 0/0/0 | −4,382.29 | 60.51 |
| 2026-12-03 | Check | 11,076.52 · 3/1/4 | 11,771.64 · 3/2/5 | 8,847.62 · 2/1/3 | −2,228.90 | −2,924.02 |
| 2026-12-04 | Pass | −16,248.58 · 3/4/7 | −26,984.76 · 2/3/5 | −20,270.37 · 2/5/7 | −4,021.79 | 6,714.39 |
| 2026-12-07 | Pass | −6,689.48 · 1/1/2 | 1,075.95 · 1/2/3 | −10,456.98 · 0/2/2 | −3,767.50 | −11,532.93 |
| 2026-12-08 | Pass | 2,467.14 · 2/3/5 | 96,494.10 · 7/5/12 | −11,914.15 · 1/4/5 | −14,381.29 | −108,408.25 |
| 2026-12-09 | Check | −18,797.49 · 0/2/2 | −22,095.72 · 0/3/3 | 0.00 · 0/0/0 | 18,797.49 | 22,095.72 |
| 2026-12-10 | Pass | −18,928.14 · 0/2/2 | 280.65 · 1/1/2 | −9,864.42 · 0/1/1 | 9,063.72 | −10,145.07 |
| 2026-12-11 | Pass | 17,664.93 · 3/1/4 | −1,727.15 · 2/2/4 | −11,324.78 · 1/3/4 | −28,989.71 | −9,597.63 |
| 2026-12-14 | Pass | −22,467.22 · 0/3/3 | −29,322.35 · 2/4/6 | −21,312.44 · 0/3/3 | 1,154.78 | 8,009.91 |
| 2026-12-15 | Pass | −4,458.58 · 1/2/3 | 18,297.13 · 4/4/8 | 5,687.12 · 1/2/3 | 10,145.70 | −12,610.01 |
| 2026-12-16 | Pass | −21,778.19 · 0/3/3 | 12,248.16 · 2/1/3 | −5,637.69 · 0/2/2 | 16,140.50 | −17,885.85 |
| 2026-12-17 | Pass | 3,046.72 · 2/3/5 | −4,722.69 · 1/3/4 | 13,908.95 · 2/3/5 | 10,862.23 | 18,631.64 |
| 2026-12-18 | Pass | 1,714.38 · 1/1/2 | −22,431.59 · 2/3/5 | 1,714.38 · 1/1/2 | 0.00 | 24,145.97 |
| 2026-12-21 | Pass | −10,685.10 · 0/1/1 | −15,917.31 · 1/2/3 | −2,604.90 · 0/1/1 | 8,080.20 | 13,312.41 |
| 2026-12-22 | Pass | −34,121.79 · 2/6/8 | −38,990.87 · 2/4/6 | −35,769.59 · 1/7/8 | −1,647.80 | 3,221.28 |
| 2026-12-23 | Pass | −5,698.31 · 2/3/5 | −2,710.91 · 1/1/2 | 22,755.74 · 2/2/4 | 28,454.05 | 25,466.65 |
| 2026-12-24 | Check | 16,061.60 · 2/2/4 | −7,367.21 · 1/2/3 | −5,974.80 · 0/1/1 | −22,036.40 | 1,392.41 |

### Each change separately

Net ₹ followed by closed trades. All five use the original pair. The last column alone also allows Leader under the specified conditions.

| Date | A · Premise | B · Room | C · Regime | D · Slot | E · State | All five + Leader |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2026-10-19 | 13,668.74 · 4 | 1,841.21 · 4 | 1,841.21 · 4 | 1,841.21 · 4 | −7,334.29 · 4 | 14,224.56 · 6 |
| 2026-10-21 | −12,052.49 · 7 | 4,563.68 · 5 | −8,252.92 · 5 | 1,242.06 · 6 | −20,495.99 · 7 | −22,616.70 · 4 |
| 2026-10-22 | 7,647.86 · 5 | 7,647.86 · 5 | 16,734.78 · 4 | 7,647.86 · 5 | 18,907.48 · 5 | 21,422.02 · 4 |
| 2026-10-23 | 62,327.94 · 8 | 49,251.40 · 7 | 62,327.94 · 8 | 62,327.94 · 8 | 26,105.66 · 8 | 27,933.29 · 7 |
| 2026-10-26 | 10,291.23 · 5 | −7,029.31 · 5 | −17,957.82 · 4 | −7,029.31 · 5 | 6,356.31 · 5 | −8,523.49 · 4 |
| 2026-10-27 | 20,772.20 · 3 | 57,012.06 · 3 | 42,516.29 · 2 | 57,012.06 · 3 | 20,772.20 · 3 | 22,817.33 · 7 |
| 2026-10-28 | −288.97 · 7 | −5,011.09 · 5 | −288.97 · 7 | −288.97 · 7 | −20,205.29 · 7 | −18,044.83 · 5 |
| 2026-10-29 | 16,607.52 · 4 | 17,387.08 · 3 | 16,607.52 · 4 | 16,607.52 · 4 | 16,607.52 · 4 | 17,387.08 · 3 |
| 2026-10-30 | 4,542.51 · 6 | −14,334.08 · 5 | 17,127.66 · 5 | 4,542.51 · 6 | 28,098.70 · 6 | 12,353.60 · 4 |
| 2026-11-02 | 15,532.92 · 4 | 15,532.92 · 4 | 15,532.92 · 4 | 15,532.92 · 4 | 26,269.98 · 4 | 18,982.94 · 5 |
| 2026-11-03 | −18,888.62 · 2 | −18,888.62 · 2 | −18,888.62 · 2 | −18,888.62 · 2 | −14,052.17 · 2 | −17,348.53 · 4 |
| 2026-11-04 | 17,991.41 · 1 | 17,991.41 · 1 | 17,991.41 · 1 | 17,991.41 · 1 | 17,991.41 · 1 | 17,991.41 · 1 |
| 2026-11-05 | 7,020.42 · 3 | 7,020.42 · 3 | −10,043.21 · 2 | 7,020.42 · 3 | 14,842.33 · 3 | −4,360.15 · 2 |
| 2026-11-06 | 16,163.03 · 4 | 14,392.40 · 3 | 16,163.03 · 4 | 16,163.03 · 4 | 16,163.03 · 4 | 14,392.40 · 3 |
| 2026-11-09 | −5,681.39 · 2 | −5,681.39 · 2 | −5,681.39 · 2 | −5,681.39 · 2 | −1,698.09 · 2 | −17,680.28 · 4 |
| 2026-11-11 | 2,648.10 · 4 | −6,377.82 · 3 | 11,861.08 · 3 | 2,648.10 · 4 | 1,820.94 · 4 | 2,008.00 · 2 |
| 2026-11-12 | −9,470.54 · 1 | −9,470.54 · 1 | 631.11 · 1 | −9,470.54 · 1 | −9,470.54 · 1 | −2,119.60 · 1 |
| 2026-11-13 | −3,487.66 · 3 | −3,487.66 · 3 | 7,304.92 · 2 | −3,487.66 · 3 | 1,783.45 · 3 | 7,304.92 · 2 |
| 2026-11-16 | −6,195.55 · 2 | −7,019.91 · 1 | 917.60 · 1 | −6,195.55 · 2 | 693.37 · 2 | 0.00 · 0 |
| 2026-11-17 | 3,435.31 · 3 | −20,013.14 · 2 | −5,506.31 · 3 | −5,506.31 · 3 | −10,445.82 · 3 | 92,724.13 · 7 |
| 2026-11-18 | 29,147.34 · 6 | 21,544.75 · 5 | 29,147.34 · 6 | 29,147.34 · 6 | 13,022.72 · 6 | 6,313.07 · 5 |
| 2026-11-19 | 16,596.23 · 3 | 16,596.23 · 3 | 16,596.23 · 3 | 16,596.23 · 3 | 16,596.23 · 3 | 16,596.23 · 3 |
| 2026-11-20 | 51,742.25 · 4 | 26,775.35 · 3 | 49,941.97 · 4 | 49,941.97 · 4 | 5,918.38 · 4 | −10,814.38 · 3 |
| 2026-11-23 | −21,559.19 · 4 | 10,552.40 · 4 | 10,552.40 · 4 | 10,552.40 · 4 | −18,302.46 · 4 | −26,772.79 · 6 |
| 2026-11-25 | 32,366.57 · 2 | 12,987.72 · 1 | 32,366.57 · 2 | 32,366.57 · 2 | 32,366.57 · 2 | 12,987.72 · 1 |
| 2026-11-26 | 26,985.20 · 5 | 7,486.81 · 4 | 26,985.20 · 5 | 26,985.20 · 5 | 22,628.16 · 5 | 3,129.77 · 4 |
| 2026-11-27 | 10,837.73 · 6 | 11,014.81 · 5 | 10,837.73 · 6 | 10,837.73 · 6 | −7,871.67 · 6 | −4,700.60 · 5 |
| 2026-11-30 | 0.00 · 0 | 0.00 · 0 | 0.00 · 0 | 0.00 · 0 | 0.00 · 0 | 0.00 · 0 |
| 2026-12-01 | 13,562.27 · 3 | −6,079.46 · 3 | −6,079.46 · 3 | −6,079.46 · 3 | −12,198.98 · 3 | −19,640.95 · 4 |
| 2026-12-02 | 4,382.29 · 1 | 4,382.29 · 1 | 0.00 · 0 | 4,382.29 · 1 | 4,382.29 · 1 | 0.00 · 0 |
| 2026-12-03 | 11,076.52 · 4 | 8,847.62 · 3 | 11,076.52 · 4 | 11,076.52 · 4 | 11,076.52 · 4 | 8,847.62 · 3 |
| 2026-12-04 | −16,248.58 · 7 | −16,248.58 · 7 | −16,248.58 · 7 | −16,248.58 · 7 | −20,270.37 · 7 | −20,270.37 · 7 |
| 2026-12-07 | −6,689.48 · 2 | −6,689.48 · 2 | −6,689.48 · 2 | −6,689.48 · 2 | −10,456.98 · 2 | −10,456.98 · 2 |
| 2026-12-08 | −17,307.66 · 5 | 2,467.14 · 5 | 2,467.14 · 5 | 2,467.14 · 5 | −11,914.15 · 5 | 33,543.98 · 10 |
| 2026-12-09 | −18,797.49 · 2 | −9,831.90 · 1 | −10,451.99 · 1 | −18,797.49 · 2 | −18,797.49 · 2 | 0.00 · 0 |
| 2026-12-10 | −18,928.14 · 2 | −18,928.14 · 2 | −9,864.42 · 1 | −18,928.14 · 2 | −18,928.14 · 2 | −9,864.42 · 1 |
| 2026-12-11 | 17,664.93 · 4 | 17,664.93 · 4 | 17,664.93 · 4 | 17,664.93 · 4 | −11,324.78 · 4 | −11,324.78 · 4 |
| 2026-12-14 | −21,312.44 · 3 | −22,467.22 · 3 | −22,467.22 · 3 | −22,467.22 · 3 | −21,312.44 · 3 | −21,312.44 · 3 |
| 2026-12-15 | −4,458.58 · 3 | −4,458.58 · 3 | −4,458.58 · 3 | −4,458.58 · 3 | 5,687.12 · 3 | −16,697.44 · 5 |
| 2026-12-16 | −21,778.19 · 3 | −21,778.19 · 3 | −13,459.01 · 2 | −21,778.19 · 3 | −13,067.07 · 3 | −5,637.69 · 2 |
| 2026-12-17 | −1,228.55 · 5 | 3,046.72 · 5 | 3,046.72 · 5 | 3,046.72 · 5 | 13,908.95 · 5 | 13,908.95 · 5 |
| 2026-12-18 | 1,714.38 · 2 | 1,714.38 · 2 | 1,714.38 · 2 | 1,714.38 · 2 | 1,714.38 · 2 | 1,714.38 · 2 |
| 2026-12-21 | −2,604.90 · 1 | −10,685.10 · 1 | −10,685.10 · 1 | −10,685.10 · 1 | −2,604.90 · 1 | −2,604.90 · 1 |
| 2026-12-22 | −34,121.79 · 8 | −34,121.79 · 8 | −34,121.79 · 8 | −34,121.79 · 8 | −35,769.59 · 8 | −49,532.28 · 10 |
| 2026-12-23 | −5,698.31 · 5 | 3,778.79 · 4 | −5,698.31 · 5 | −5,698.31 · 5 | 5,890.85 · 6 | 22,755.74 · 4 |
| 2026-12-24 | −8,307.96 · 4 | 31,472.92 · 2 | 5,695.51 · 3 | 16,061.60 · 4 | −15,931.07 · 4 | −5,974.80 · 1 |

## Why the profit changed

Compare by source, contract and entry timestamp. A missing order is attributed to a veto only when its trigger matches a recorded rejection. Earlier sales are compared directly only at identical quantity, entry cost and buy fee. Previous results change the cash available for later lots, so the remaining differences have their own row.

| Combined vs pair | Orders | Helped | Hurt | Gains | Damage | Net change | Lost ≥20% | New ≥20% |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| changed exposure | 56 | 35 | 21 | 147,753.54 | −173,158.30 | −25,404.76 | 1 | 0 |
| earlier exit | 36 | 20 | 16 | 134,781.43 | −251,342.65 | −116,561.22 | 2 | 0 |
| explicit refusal | 35 | 16 | 19 | 121,100.76 | −205,822.48 | −84,721.72 | 2 | 0 |
| new entry | 1 | 0 | 1 | 0.00 | −2,119.60 | −2,119.60 | 0 | 0 |
| same net | 40 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0 | 0 |

| Account | Removed losers | Missed winners | New winners / losers | Earlier, same size | Help / hurt | Win to loss | Saved ₹ | Cost ₹ |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A · Premise | 0 | 0 | 0 / 1 | 13 | 7 / 6 | 5 | 52,065.57 | −108,419.38 |
| B · Premium room | 7 | 13 | 0 / 0 | 0 | 0 / 0 | 0 | 0.00 | 0.00 |
| C · Regime | 9 | 6 | 1 / 0 | 0 | 0 / 0 | 0 | 0.00 | 0.00 |
| D · Slot | 0 | 0 | 0 / 0 | 0 | 0 / 0 | 0 | 0.00 | 0.00 |
| E · Trade state | 0 | 0 | 0 / 2 | 41 | 21 / 20 | 17 | 140,960.80 | −269,741.25 |
| All five | 16 | 19 | 0 / 1 | 36 | 20 / 16 | 15 | 134,781.43 | −251,342.65 |

### Largest differences on individual orders

A missing amount means the account did not take the trade. A later lot change and an exit change can appear on the same order.

| Date | Time | Source | Contract | Regime | Difference type | Pair | All five | Δ ₹ |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2026-10-27 | 09:28:03 | apex_edge | 22600 CE | RANGE | earlier exit | 19,289.92 | −7,218.08 | −26,508.00 |
| 2026-11-20 | 11:05:12 | apex_edge | 25450 CE | COMPRESSION | changed exposure | 23,473.98 | −1,882.70 | −25,356.68 |
| 2026-12-24 | 09:28:35 | apex_edge | 25500 PE | COMPRESSION | earlier exit | 18,745.89 | −5,974.80 | −24,720.69 |
| 2026-11-23 | 09:27:25 | apex_edge | 25850 PE | DIRECTIONAL | earlier exit | 17,413.07 | −6,847.00 | −24,260.07 |
| 2026-12-08 | 09:32:05 | apex_edge | 25850 CE | UNCERTAIN | earlier exit | 20,417.17 | −2,162.63 | −22,579.80 |
| 2026-12-01 | 09:27:11 | apex_edge | 25900 CE | UNCERTAIN | earlier exit | 18,445.22 | −4,089.17 | −22,534.39 |
| 2026-12-22 | 09:29:59 | apex_edge | 25550 PE | COMPRESSION | earlier exit | 17,436.54 | −4,831.86 | −22,268.40 |
| 2026-11-20 | 10:20:53 | apex_edge | 25400 CE | UNCERTAIN | explicit refusal | 22,125.47 | — | −22,125.47 |
| 2026-11-20 | 09:26:17 | apex_edge | 25350 CE | RANGE | earlier exit | 18,070.82 | −3,714.26 | −21,785.08 |
| 2026-10-23 | 09:26:00 | apex_edge | 22850 PE | COMPRESSION | earlier exit | 16,959.39 | −4,682.97 | −21,642.36 |
| 2026-10-30 | 09:48:06 | apex_edge | 22900 CE | UNCERTAIN | explicit refusal | 19,731.23 | — | −19,731.23 |
| 2026-11-26 | 13:19:13 | apex_edge | 25950 PE | DIRECTIONAL | explicit refusal | 19,498.39 | — | −19,498.39 |
| 2026-11-25 | 12:16:15 | apex_edge | 26000 PE | DIRECTIONAL | explicit refusal | 19,378.85 | — | −19,378.85 |
| 2026-11-23 | 09:59:41 | apex_edge | 25750 PE | COMPRESSION | changed exposure | 16,946.02 | −1,504.74 | −18,450.76 |
| 2026-12-11 | 12:20:22 | spot_orb45 | 25750 CE | BREAKOUT | changed exposure | 14,716.33 | −3,650.32 | −18,366.65 |

### What the entry and slot experiments actually observed

The combined model checked 171 entries, with 137 measurable headroom estimates and 38 actual refusals. Its history-based price scenarios are conditional estimates, not probabilities. D found 0 simultaneous ranked pair signals. Of 167 pair positions, 5 had a priced competing pair signal while occupied or pending. In 4 of these, the first priced rival would have earned more. That information was unknown at entry. Rival trades can overlap and their profits are never added to the account.

## Evidence and boundaries

Processed 199,162,454 packets in 69 files with 12,037,101 engine ticks, including the final stop ticks. The native pair matched its separate copy on every date. All 3,299 closed records across the 17 tracked ledgers were checked for fees, prices, timing, whole lots and running balances. Many ledgers copy the same order. They do not represent independent opportunities.

Source and account testing are different. The 171 original books feed the engine unchanged, with nine original accounts used as controls. The new accounts run outside the native voting and forecast inputs. A and E can sell earlier than the source under their evidence rules. B tests remaining net premium upside, C targets Opening Range in RANGE and EXHAUSTION, D ranks simultaneous alternatives. No new time blocks or risk sizing were applied.

Only captured packets are knowable. Best-quote fills, missed ticks, queue position, market impact and broker invoices cannot be proved by these files. Dated application costs use ₹20 per order slice plus the configured turnover terms, taxes and rounding. The order size limit used by the model is 3,510 units for the October dates and 1,755 from 2 November. No cash transfer between dates is modeled.

The offline adapter suppresses dashboard observers, intermediate restart saves and repeated calculations. It keeps the full native source roster and 100 ms feed clock. Historical matching below only checks the overlapping part of earlier attempts. Repeating an order cannot establish live execution.

| Earlier closes | Checked | Different | Missing | Pending |
| :--- | ---: | ---: | ---: | ---: |
| interrupted_current | 323 | 0 | 0 | 0 |
| ac_pause | 202 | 0 | 0 | 0 |
| interim205 | 463 | 0 | 0 | 0 |
| native203_unique | 500 | 0 | 0 | 0 |
| all_unique | 712 | 0 | 0 | 0 |

The October and November zero-packet parts were checked explicitly. The first 16 sessions used the initial power-aware worker. All subsequent launches removed the battery gate at the user’s request. The entry, exit, account and speed adapter hashes stayed identical. Only the worker cancellation check differed between completed batches. Partial sessions saved during the outages were never added to the totals.

### Excluded account results

| Date | Account | Reason |
| :--- | ---: | ---: |
| 2026-10-28 | conductor_pp | unpriced fill |
| 2026-11-27 | conductor_pp | unpriced fill |

### Supporting records

[Tape integrity](../data/replay/batch/doc205/tables/results_coverage.csv) · [Earlier-run matches](../data/replay/batch/doc205/tables/results_prefix_fills.csv) · [Positive and negative totals](../data/replay/batch/doc205/tables/results_gains_losses.csv) · [Every close](../data/replay/batch/doc205/tables/results_fills.csv) · [All comparisons](../data/replay/batch/doc205/tables/results_comparison.csv) · [Trade differences](../data/replay/batch/doc205/tables/results_order_changes.csv) · [Refused entries](../data/replay/batch/doc205/tables/results_refusals.csv) · [Exit observations](../data/replay/batch/doc205/tables/results_states.csv) · [Displaced trades](../data/replay/batch/doc205/tables/results_alternatives.csv) · [171 original books](../data/replay/batch/doc205/tables/results_native_summary.csv)
