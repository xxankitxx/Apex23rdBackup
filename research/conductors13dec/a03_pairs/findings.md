# a03_pairs findings (13 Dec 2026)

Saved from the agent's hand-back (subagents could not write .md files).

## a03: every two-book conductor (7,140 pairs), 1,00,000 start, under the live rules

**I reran this after both of your 13 Dec fixes to common.py**, and every figure here comes from after them. I stopped the two earlier runs, restarted in a new process and cleared all caches. The new process matched your check figures: today's four books Rs 33,91,32,844 (257 trades, 115 lost) and ts+orb+edge Rs 72,51,33,940. On 63 pairs I also walked with `C.walk_pool` itself, and all matched to the rupee. That sample covered random pairs, pairs of Leader-family twins, c20_9y+orb and edge+noise.

**I didn't write `findings.md`.** The harness refused the file and said subagents must return findings as text, so they are below. `result.json` is written and holds everything.

**Files**
- `D:\ApexOptions\research\conductors13dec\a03_pairs\result.json`: all 7,140 pairs sorted by end rupees. Every pair has trades, lost, won, up and down days, worst day, max drawdown, unaffordable trades and the 10-live-days walk from 1,00,000. The best 50 also have the reversed-order result, and the top 100 have entry overlap. It also holds reference figures for the account and the single books.
- `D:\ApexOptions\research\conductors13dec\a03_pairs\run.py` (the job), `analyse.py` (prints the tables) and `run.log`.

**Run time and method:** 527 s in one process. All 120 books and all 7,140 pairs, with nothing pruned. To speed it up I made the deep copies cheaper (two-level copies of flat dicts) and skipped days on which neither book traded. On a day when only one book of the pair traded, I simulated that book in the role it has in the pair. None of this changes results; the sample above proves it.

The first book in each pair is the one with the better solo result on its own plain walk.

## Findings
- **No two-book pair beats today's four-book account.** The best pair ends at Rs 19,18,93,566, against the account's Rs 33,91,32,844. None of the top 30 beat it, and none of all 7,140 do.
- **All of the top 30 beat the best single book.** That book is pgb_c20_9y at Rs 6,24,91,017 on its plain walk; 71 pairs in all beat it. Under the live rules the best single book is ts_c20_9y at Rs 4,19,40,344.
- The middle pair ends at Rs 2,77,157, and 2,553 of the 7,140 pairs end below 1,00,000.

**Top pairs (losers before winners):**

| # | Pair | End | Trades | Lost / won | Down / up days | Worst day | Max fall | 10 live days |
|---|---|---|---|---|---|---|---|---|
| 1 | c20_9s + apex_edge | Rs 19,18,93,566 | 185 | 84 / 101 | 12 / 23 | -38.2% | -63.2% | Rs 2,33,442 |
| 2 | ts_c20_9y + apex_edge | Rs 18,00,14,381 | 192 | 87 / 105 | 14 / 21 | -29.0% | -58.4% | Rs 1,52,838 |
| 3 | c20_9s + spot_orb45 | Rs 15,84,11,667 | 171 | 76 / 95 | 12 / 24 | -34.6% | -68.2% | Rs 1,78,020 |
| 4 | c20_9s + spot_orb45_r005 | identical to #3 (twin book) | | | | | | |
| 5 | ts_c20_9y + p05_adaptive | Rs 15,43,40,050 | 991 | 474 / 517 | 17 / 19 | -28.0% | -76.8% | Rs 3,70,241 |
| 6 | st15_c20_9y + apex_edge | Rs 15,19,08,117 | 192 | 87 / 105 | 14 / 21 | -38.2% | -58.5% | Rs 1,61,643 |
| 8 | ts_c20_9y + fade3x | Rs 14,87,70,242 | 155 | 74 / 81 | 17 / 18 | -28.5% | -60.8% | Rs 1,47,336 |
| 9 | ts_c20_9y + spot_orb45 | Rs 14,04,32,150 | 180 | 81 / 99 | 13 / 23 | -44.6% | -76.2% | Rs 1,53,209 |

The account for comparison: 257 trades with 115 lost, 14 down and 22 up days, worst day -34.7% and max fall -66.5%. On the 10 live days alone it ends at Rs 2,83,326 from 65 trades, 31 of them lost.

**The 10 live days, top 30:**
- 4 of the top 30 lose money: ranks 12, 14, 24 and 28 end between Rs 60,720 and Rs 91,394. The other 26 make money.
- Only 4 beat the account's Rs 2,83,326, and each contains a Forecast-family book: ranks 5, 11, 15 and 16, with p05_adaptive or p02_clock. Those pairs take about 1,000 trades each.

**Does order matter? (best 50 tried both ways)**
- 39 of the 50 come out identical either way. These are pairs from different families, which rarely fire at the same moment.
- 11 differ by more than 1%, and all 11 are two Leader-family books. Putting st15_c20_9y or ts_c20_9y second costs up to about 70%.
- One pair is better reversed: ts_c20_9y ahead of pgb_c20_9y gives Rs 8,62,81,128 instead of Rs 7,83,63,549.

**Which books appear most in the top 100 pairs:**
- ts_c20_9y 21, st15_c20_9y 17, c20_9s 12, apex_edge 12, rx_c20_9y 11.
- t28_tt8, tp_c20_9y and pgb_c20_9y 10 each.
- spot_orb45, its twins spot_orb45_r005 and spot_orb45_r003, and fade3x 9 each.
- Every one of the top 100 contains a Leader-family book.

**Is the top just two Leader twins? No.**
- The best Leader+Leader pair, st15_c20_9y + pm_c20_9y, ranks only 34th at Rs 8,61,35,414. Their entries overlap 99%, so the second book adds almost nothing.
- Leader+Leader makes up 18 of the top 100.
- The top 33 all pair a Leader book with a book from another family, and those pairs share 0 to 0.5% of their entries.

**Best pair from different families:** c20_9s (Leader) + apex_edge (Pullback), the overall #1 at Rs 19,18,93,566. It is still only about 57% of the four-book account's total.

**What it means:** two books are not enough. The Opening-range and Breakout trades in today's account add more than any single second book does. The useful second book is one that trades when the Leader does not.

## Limits
- 26 of the 36 days are in-sample replays, and two days carry most of every total.
- There are no charges and no limit on lots.
- noise_brk before 2 Dec is a stand-in.
- This is a hindsight ranking, like docs/128's.
- On the 10 live days alone the order changes completely: the best live pair, c20_9x_r002 + p02_clock at Rs 9,43,684, ranks 1,319th overall.
- Not verified: my day-skipping shortcut was checked on 63 pairs, not all 7,140. "Twin" means entry overlap on the same day and minute; I did not compare exits.
