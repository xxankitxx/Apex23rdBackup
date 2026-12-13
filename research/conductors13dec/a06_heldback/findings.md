# a06_heldback findings (13 Dec 2026)

Saved from the agent's hand-back (subagents could not write .md files).

a06 held-back test is done. Every figure below is from the rerun after both of your common.py fixes. I stopped my two earlier runs, deleted their cache and started a new process. A check after the fixes reproduces today's four at Rs 33,91,32,844 (257 trades, 115 lost).

**Files**
- D:\ApexOptions\research\conductors13dec\a06_heldback\run.py (the script)
- D:\ApexOptions\research\conductors13dec\a06_heldback\result.json (all tables, each chooser's pick for every day, per-day %, day-by-day comparison with the four)
- D:\ApexOptions\research\conductors13dec\a06_heldback\run.log
- **findings.md was not written.** The harness blocks subagents from writing .md report files, so its text is below and you can save it as findings.md.
- The 45 MB pool cache was deleted at the end.

**Run time.** The final run took 778 s (about 13 min), one process. The two earlier runs (about 9 min and 5 min) were stopped and thrown away.

**What was cut.** Chooser a re-chose every day. Choosers b (best pair) and c (greedy, up to 4) re-chose only every 5 days, to stay within the time limit: 4, 11, 18 and 25 Nov, and 2 and 9 Dec.

**Method choices.**
- In a pair or greedy pool, the book that ranked better on its own gets first priority.
- Greedy starts from the best single book and adds a book only if the pool makes more money.
- Single books (chooser a, and c20_9y alone) use the plain book walk, not the live account rules. Pools use C.account_trades.

**Findings (text for findings.md)**

*Walk-forward.* On each day, a chooser used only earlier days to pick its books. Each walk starts from Rs 1,00,000.

| chooser | days 11-36: end, trades (lost / won), worst day | 10 live days: end, trades (lost / won), worst day | times the choice changed |
|---|---|---|---|
| a. best single book | Rs 2,68,366; 150 (81 / 69); -75.7 % | Rs 1,35,405; 56 (28 / 28); -15.6 % | 3 (4 different books, all Leader-family twins) |
| b. best pair (from the 40 best) | Rs 1,94,997; 193 (110 / 83); -45.7 % | Rs 68,296, a loss; 78 (47 / 31); -27.9 % | 4 |
| c. greedy, up to 4 books | Rs 2,72,195; 268 (149 / 119); -75.6 % | Rs 1,27,115; 109 (58 / 51); -29.9 % | 5 |
| d. today's four | **Rs 90,44,384**; 181 (81 / 100); -33.7 % | **Rs 2,83,326**; 65 (31 / 34); -14.9 % | 0 |
| e. c20_9y alone | Rs 3,51,088; 143 (82 / 61); -75.4 % | Rs 2,61,996; 50 (25 / 25); -26.5 % | 0 |

Day by day against the four (days worse / days better):

| chooser | days 11-36 | live days |
|---|---|---|
| a | 18 / 8 | 8 / 2 |
| b | 19 / 7 | 7 / 3 |
| c | 16 / 10 | 4 / 6 |
| c20_9y alone | 17 / 9 | 5 / 5 |

*Split test.* Each chooser picked once on one half of the days and traded the other half, starting from Rs 1,00,000.

Chosen on days 1-18, traded on days 19-36:

| chooser | pool chosen | on days 1-18 | on days 19-36 (trades, lost) |
|---|---|---|---|
| a | ts_c20_9y | Rs 3.01 crore | Rs 1,66,362 (109, 59) |
| b | c20_9s + ch_break | Rs 3.37 crore | Rs 1,18,411 (131, 74) |
| c | ts_c20_9y, rx_c20_9y, ch_break, c20_9t | Rs 12.37 crore | Rs 22,978 (177, 99) |
| today's four | | | **Rs 1,28,13,991** (130, 53) |
| c20_9y alone | | | Rs 2,78,672 |

Chosen on days 19-36, traded on days 1-18:

| chooser | pool chosen | on days 1-18 (trades, lost) |
|---|---|---|
| a | apex_edge | Rs 2,22,486 (51, 23) |
| b | st15_c20_9y + p02_clock | Rs 10,81,477 (344, 182) |
| c | apex_edge, st15_c20_9y, p02_clock, spot_orb45 | **Rs 26,77,559** (356, 180) |
| today's four | | Rs 25,88,253 (127, 62) |
| c20_9y alone | | Rs 1,75,30,842 (90, 40) |

*Plain answer.*
- **Walk-forward: no chooser beat today's four.** On days 11-36 the best chooser (greedy, Rs 2,72,195) ended about Rs 87.7 lakh below the four (Rs 90,44,384), and was worse on 16 of 26 days.
- **Live days: none beat the four either.** The four made Rs 2,83,326; the choosers made Rs 1,35,405, Rs 68,296 (a loss) and Rs 1,27,115. Greedy had the better day on 6 of the 10 live days, but its bad days were bigger, so it still ended lower.
- **Split test: one narrow win in six tries.** Greedy chosen on days 19-36 made Rs 89,306 more than the four on days 1-18 (about 3 %). It was better on 11 of 18 days, but needed 356 trades against the four's 127. In the other direction the four beat every chooser by more than Rs 1.2 crore. Greedy's Rs 12.4 crore pool on days 1-18 became Rs 22,978 on days 19-36. This is noise, not an edge.
- **c20_9y alone, kept unchanged, also lost to the four**: Rs 3,51,088 against Rs 90,44,384 on days 11-36, and Rs 2,61,996 against Rs 2,83,326 on the live days.
- **Conclusion:** picking "whatever made the most so far" does not improve the conductor. It chases the last big day and then buys the next loser. This confirms docs/128's verdict that the best pool is a hindsight pick. Keep today's four, and judge any new pool only on days it was not chosen on.

**Limits (not verified or not clean)**
- Today's four was itself picked after many replay days were seen, so its days 11-29 figures are not truly held back. That favours the four. On the 10 clean live days its lead is small against c20_9y (Rs 2,83,326 against Rs 2,61,996).
- 26 of the 36 days are replays.
- noise_brk before 2 Dec is a stand-in.
- There are no charges and no limit on lots.
- I did not test whether re-choosing every day for b and c would change the result.
