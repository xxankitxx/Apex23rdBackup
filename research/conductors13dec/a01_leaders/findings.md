# a01_leaders findings (13 Dec 2026)

Saved from the agent's hand-back (subagents could not write .md files).

## a01_leaders: which books led (36 taped days, every figure from Rs 1,00,000, all-in, whole lots, carried day to day)

**Files**
- D:\ApexOptions\research\conductors13dec\a01_leaders\result.json has the full per-book table: 36 days, 26 replayed, 10 live, first 18 and last 18 days, with end rupees, trades, lost, won, up and down days, worst day and max drawdown. It also has the per-day leader table (leader, 2nd, 3rd, ties, and the four account books' rank, return and trades that day), the lead and top-3 counts, the family counts, the rank correlations, the top-10 lists and the exit-twin check.
- D:\ApexOptions\research\conductors13dec\a01_leaders\run.py is the script.
- **findings.md was not written.** The harness blocks subagents from writing report .md files, so the full text is below. Please save it as a01_leaders/findings.md.
- The job took 4.2 s. It did not run a replay or the engine.
- I verified that ts_c20_9y (Rs 5,14,04,627, 205 trades, 101 lost), c20_9y and apex_edge match the brief's checked figures.

---
# findings.md

Every figure starts from Rs 1,00,000, all-in, with whole lots, carried trade to trade and day to day. There are no charges and no lot limit, so late trades buy lots no market could fill. 26 days are replays of the 28 Nov code, which is in-sample for most books. The 10 live days (30 Nov – 11 Dec) are the cleanest evidence. noise_brk before 2 Dec is a stand-in.

## 1. Overall table (120 books)
40 of 120 books end below Rs 1,00,000 over 36 days. On the 10 live days alone, 66 do.

| # | Book | 36 days | Trades (lost) | Worst day | Max drawdown | 26 replayed | 10 live |
|---|---|---|---|---|---|---|---|
| 1 | pgb_c20_9y | Rs 6,24,91,017 | 192 (97) | -76% | -84% | Rs 2,39,06,952 | Rs 2,61,996 |
| 2 | rx_c20_9y | Rs 5,74,52,461 | 193 (98) | -76% | -85% | Rs 2,19,78,919 | Rs 2,61,996 |
| 3 | st15_c20_9y | Rs 5,26,46,374 | 203 (100) | -76% | -84% | Rs 3,05,90,954 | Rs 1,75,572 |
| 4 | ts_c20_9y (account) | Rs 5,14,04,627 | 205 (101) | -76% | -84% | Rs 3,80,67,511 | Rs 1,35,406 |
| 5 | c20_9y | Rs 4,96,14,930 | 192 (98) | -76% | -85% | Rs 1,89,79,504 | Rs 2,61,996 |
| 17 | apex_edge (account) | Rs 17,84,768 | 93 (38) | -20% | -29% | Rs 14,02,012 | Rs 1,26,062 |
| 28 | spot_orb45 (account) | Rs 7,94,889 | 41 (12) | -36% | -59% | Rs 4,52,164 | Rs 1,76,996 |
| 82 | noise_brk (account) | Rs 92,642 | 66 (34) | -39% | -59% | Rs 65,628 | Rs 1,43,888 |

## 2. Day by day: no book leads often
Each day, every book started from Rs 1,00,000. The leader is the book with the best return that day.
- 34 different books led on at least one of the 36 days. The most days any book led is 2.5 (fade_switch_r002; a shared lead counts as half). c20_8x, p02_ctl_mom, sq_expand and thr_sis led 2 days each.
- Most top-3 finishes: c20_9s 7 days, c20_9v 6, c20_9x and pgb_c20_9y 5 each, ts_c20_9y 4.
- The account's books on a typical day (median rank of 120):
  - ts_c20_9y ranks 42nd. It was in the bottom half on 14 days and in the top 10 on 8.
  - apex_edge ranks 33.5.
  - spot_orb45 ranks 32nd.
  - noise_brk ranks 51.5.
- When the account's books led:
  - ts_c20_9y shared the lead with tp_c20_9y on 27 Oct (+603%) and on 1 Dec (+149%).
  - apex_edge shared the lead with edge_bracket_only on 20 Nov.
  - noise_brk led alone on 2 Dec.
- On the 10 live days, 10 different books led.

## 3. Families (Leader family = "c20_9" in the name)
| Family | Books | Days led | Top-3 places (of 108) |
|---|---|---|---|
| other shadow books | 61 | 16 + 1 shared | 42 |
| Leader family | 18 | 6 | 25 |
| t28 family | 20 | 4 | 18 |
| Fade family | 7 | 3 | 7 |
| Forecast family | 4 | 3 | 8 |
| Pullback family | 5 | 2 + 1 shared | 5 |
| Breakout book | 1 | 1 | 3 |
| Opening-range family | 4 | 0 | 0 |

The Leader family leads about as often as its share of the books: 6 of 36 days, with 18 of 120 books. c20_8x counts as "other" under this rule.

**The top of the overall table is one strategy with different exits.**
- All of the top 13 books are Leader family.
- How many of each book's trades enter exactly like c20_9y (same day, minute, side and strike):
  - pgb, lw, fr and pm: 100%
  - rx and tp: 99%
  - st15: 94%
  - ts: 93%
  - c20_9s, 9v and 9x: 86–88%
- lw_c20_9y is identical to c20_9y.
- The first book that is not a c20_9y twin is t28_ts at #15 (Rs 18,37,655). Only 3% of its entries match c20_9y's.
- The Leader family's totals come from two days, 27 Oct and 17 Nov (docs/128), not from leading often.

## 4. Do the same books lead later?
**First 18 days against the last 18** (the split falls between 16 and 17 Nov):
- The rank correlation is 0.35, a weak but real link.
- 9 of the first half's top 20 are also in the second half's top 20.
- The first half's top 10 are all Leader family.
- The second half's top 10 is led by apex_edge (Rs 7,70,452), fade_switch_r002 (Rs 6,11,885) and spot_orb45 (Rs 4,16,147). Only pgb, pm and c20_9y come from the Leader family.

**26 replayed days against the 10 live days:**
- The rank correlation is 0.07, which is no link. The replay ranking tells you nothing about the live ranking.
- The live top 4:
  - fade_switch_r002, Rs 3,89,211 (272 trades, 129 lost). It ranks #115 of 120 over all 36 days.
  - pm_c20_9y, Rs 3,30,958
  - p05_adaptive, Rs 3,06,986
  - c20_9s, Rs 3,01,740
- The account's ts_c20_9y made only Rs 1,35,406 live, rank 34 of 120. The plain c20_9y exit made Rs 2,61,996 live, and so did its exit twins (pgb, rx, lw).

## Plain conclusion
There is no daily leader to follow. The leader changes almost every day, and 34 books took a turn. The top of the overall table is one entry pattern (c20_9y) with different exits, carried by two big days. The ranking from the replayed days does not carry over to the live days.

---
**Not checked**
- A shared lead counts as half a day to each book.
- "Same entry" means the same day, minute, side and strike as c20_9y, not a match to the second.
- Day returns use the all-in, whole-lot walk from 1,00,000. A book with no trades that day counts as 0%.
- I did not test the second-half and live leaders on any further days.
