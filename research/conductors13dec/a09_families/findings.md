# a09_families findings (13 Dec 2026)

Saved from the agent's hand-back (subagents could not write .md files).

## a09 families: which books are really different strategies

The 120 books are about **39 different strategies**. Seven of them make money alone on both the replayed days and the live days. Only four besides the Leader add trades the Leader does not take: apex_edge, spot_orb45, p02_top1 and n01_release. fade3x adds a few as well, but on too few trades to count.

**Files:** `result.json` is written in `D:\ApexOptions\research\conductors13dec\a09_families\`. **`findings.md` was not written**: the file tool blocked me from writing a report file, so its full text is at the end of this message for you to save.

Other files in the same folder: `families.py` (first stage, about 30–60 s, writes `stage1.json`), `shortlist.py` (second stage, about 10 s), and `git_dates.csv`. The total run time was under 2 minutes, one process at a time. I ran no replay or engine, made no git writes, and wrote nothing outside the folder. The check figure matches the brief: ts_c20_9y alone ends at Rs 5,14,04,627.

### What I found
- **Twins.** Same-side entries within 60 s on more than 70 % of the larger book's trades put the 120 books into 53 clusters.
- **Copies.** Many books are a filtered copy of another: 80 % or more of their entries sit inside the other book's, and the pair shares at least 15 % of trades. Merging those leaves 39 families, 30 of them single books.
- **Big families:**
  - **The Leader's family** (19 books): every c20_9* book, plus fx_c20_9y and c20_9x_r002.
  - **t28_ts family** (36 books): includes apex_edge, whose entries are 94 % the same as t28_ts's.
  - **m*_s* and gap family** (21 books).
- **Daily movement.** On all 36 days the Leader barely moves with the others. On the 10 live days, spot_orb45, p02_top1 and m1.5_s0.6 move almost as one (correlation 0.90 to 0.96), so they are close to a single bet there.
- **Trades while the Leader is flat** (counted from 1,00,000):
  - apex_edge: 74 trades, Rs 7,21,875, but a loss on the live days.
  - p02_top1: 374 trades, Rs 3,37,156.
  - spot_orb45: 33 trades, Rs 3,03,463.
  - fade3x: 8 trades, Rs 2,37,579.
  - n01_release: 22 trades, Rs 1,22,259.
  - The Leader's own family adds almost nothing (pgb_c20_9y: 1 trade).
- **Shortlist** (7 books): pgb_c20_9y, apex_edge, spot_orb45, p02_top1, fade3x, m1.5_s0.6, n01_release.
  - c20_9x_r002 passed the money test but is left out, because 92 % of its entries are the Leader's.
  - Four were added to config.py after 15 to 17 of the days they score on, so their replayed figures are in-sample: pgb_c20_9y, fade3x, p02_top1 and n01_release. The same applies to ts_c20_9y (16 Nov).
  - The cleanest picks are spot_orb45, m1.5_s0.6 (both on or before 23 Oct) and apex_edge (28 Oct).

### Not verified
- Creation dates are commit dates from `git log -S` on apex/config.py (or the first commit of the book's council file). A rule-filtered "_r00N" copy is dated by its rule's id, and the m*_s* grid sits in config.py's first commit.
- Section 3 blocks a book's trades only while the Leader holds a trade. The account's other live rules are not applied.
- Each correlation rests on at most 36 points (10 for the live days), and two days (27 Oct, 17 Nov) dominate them.
- Book trade counts include trades the money could not buy one lot of.

---
### findings.md text

# Which books are really different (a09, 13 Dec night)

All money is 1,00,000 at the start, all-in, carried from day to day (common.py). The data is 36 days: 26 replayed days and 10 live days (30 Nov to 11 Dec). There are no charges and no limit on lots.

## 1. Twins: 120 books are about 39 strategies
Two books count as twins when they enter on the same side within 60 seconds of each other on more than 70 % of the larger book's trades. With that rule the 120 books fall into **53 clusters**. Some books are a filtered copy of another: at least 80 % of their entries sit inside the bigger book's entries. Counting those copies as the same strategy leaves **39 families**. 30 of them are single books.

| Family (best book) | Books | What it is |
|---|---|---|
| pgb_c20_9y (the Leader's) | 19 | all c20_9* books, ts/pgb/rx/st15/tp/lw/fr/pm/fx_c20_9y, c20_9x_r002/r004. They are one entry with different exits |
| t28_ts | 36 | all t28_*, lvl_trail_*, edge_* (apex_edge included), spot_dual*, spot_dc12_t12, _nolock, _r002, _1130 |
| m1.5_s0.6 | 21 | every m*_s* book, gap3/gap5, m1.5_s0.4_r002, gap3_s0.4_r002 |
| spot_orb45 | 4 | _r002, _r003, _r005 (r002 takes 10 of orb45's 41 trades and nothing else) |
| fade3x | 2 | fade60x |
| fade_switch, spot_pb45, spot_dc12_t12_first, n01_ctl_price | 2 each | each is a book and its rule-filtered or near-identical copy |

apex_edge's entries are 94 % the same as t28_ts's entries. apex_edge is the strict version of the t28 entry, not a separate idea.

## 2. Do the families move together?
This uses each book's own daily return, starting from 1,00,000 every day. The pairs below are the 7 shortlisted books (section 4).
- Across all 36 days, the Leader barely moves with the others (correlation -0.24 to +0.35). apex_edge moves with nothing (correlation 0.06 or lower).
- On the 10 live days, spot_orb45, p02_top1 and m1.5_s0.6 move almost as one (correlation 0.90 to 0.96). They trade on the same few strong mornings, so on live evidence they are one bet. n01_release runs against them (-0.55 to -0.69).
- In the full table, 38 pairs of cluster-best books have a correlation of 0.6 or more. The highest are inside the Leader's family (fx_c20_9y 0.89, c20_9x_r002 0.91).

## 3. What each book trades while the Leader is flat
ts_c20_9y holds no trade at that book's entry time. Only those trades are walked from 1,00,000:

| Book | Trades while the Leader is flat / all trades | All 36 days | Live days only |
|---|---|---|---|
| apex_edge | 74 / 93 | Rs 7,21,875 | Rs 94,631 (10 trades, a loss) |
| p02_top1 | 374 / 490 | Rs 3,37,156 | Rs 1,79,073 (214) |
| spot_orb45 | 33 / 41 | Rs 3,03,463 | Rs 1,76,996 (10) |
| fade3x | 8 / 12 | Rs 2,37,579 | Rs 1,24,849 (3) |
| n01_release | 22 / 28 | Rs 1,22,259 | Rs 1,21,632 (8) |
| fx_c20_9y | 24 / 330 | Rs 1,21,278 | — |
| m1.5_s0.6 | 18 / 33 | Rs 92,639 (a loss) | Rs 1,05,278 (4) |
| c20_9x_r002 | 9 / 116 | Rs 39,332 (a loss) | — |

Books in the Leader's own family add almost nothing: pgb_c20_9y takes 1 trade while the Leader is flat. p05_adaptive makes Rs 8,12,907 on 1,080 trades while the Leader is flat, but alone it loses on the replayed days, so it fails the section 4 test. The whole table, all 119 books, is in result.json under books → complement.

## 4. Shortlist: 7 distinct books that make money alone on both sets of days (at least 10 trades)
Losses are listed before wins in the trades column.

| Book | Trades (lost / won) | Replayed days | Live days | First in config.py | Days scored on or before that |
|---|---|---|---|---|---|
| pgb_c20_9y (Leader's family) | 97 / 95 | Rs 2,39,06,952 | Rs 2,61,996 | 13 Nov | 17 of 36 |
| apex_edge | 38 / 55 | Rs 14,02,012 | Rs 1,26,062 | 28 Oct | 6 |
| spot_orb45 | 12 / 29 | Rs 4,52,163 | Rs 1,76,996 | on or before 23 Oct | 3 |
| p02_top1 | 241 / 249 | Rs 2,27,059 | Rs 1,90,659 | 11 Nov | 15 |
| fade3x | 6 / 6 | Rs 1,49,621 | Rs 1,24,849 | 15 Nov | 17 |
| m1.5_s0.6 | 17 / 16 | Rs 1,32,796 | Rs 1,37,287 | on or before 23 Oct | 3 |
| n01_release | 16 / 12 | Rs 1,05,678 | Rs 1,18,697 | 11 Nov | 15 |

c20_9x_r002 also passed the money test, but I left it out: 92 % of its entries are the Leader's.

**Built after the days they score on (in-sample by construction):** pgb_c20_9y, fade3x, p02_top1 and n01_release. Each one's replayed figures include 15 to 17 days that had already been seen when the book was written. For these four, only the live column is clean. The Leader's family is in the same position: ts_c20_9y was first written on 16 Nov. spot_orb45, m1.5_s0.6 and apex_edge are the cleanest picks.

## Limits
- The dates are commit dates, and a book can be written a day or two before its commit. The m*_s* grid and spot_orb45 sit in config.py's first commit (23 Oct), so "on or before".
- Each correlation rests on 36 points at most (10 for the live days), and two days (27 Oct, 17 Nov) dominate them.
- In section 3 a book's trades are blocked only by the Leader's open trade. The account's other live rules are not applied.
