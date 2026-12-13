# a05_stepwise findings (13 Dec 2026)

Saved from the agent's hand-back (subagents could not write .md files).

## a05 step-by-step pool search: findings

**These are post-fix figures only.** I reran after both of your fixes to common.py (books outside the live four now let in; spot_in and signal_trig restored). I stopped and threw away the two earlier runs. Everything starts from Rs 1,00,000, all-in, with profits carried, under the live rules (`C.walk_pool`).

- **Full search, no pruning:** all 120 books were tried at every step (add at the end, add at the front, or remove a member).
- **Cache checked:** my cache's key includes the pool's leader, as the fix picks it. All 67 recorded pools were re-walked with plain `C.walk_pool` and every figure agrees.
- **Check figures match yours:** today's four Rs 33,91,32,844; pgb_c20_9y + orb + edge Rs 39,14,35,812; ts + orb + edge Rs 72,51,33,940.

### 1. Starting from today's four (Rs 33,91,32,844; 257 trades, 115 lost)

| step | change | end rupees | trades (lost) | worst fall from a peak |
|---|---|---|---|---|
| 1 | add p02_clock | Rs 1,35,17,21,221 | 916 (442) | -82.5 % |
| 2 | add fade3x | Rs 5,89,43,37,622 | 907 (434) | -66.3 % |
| 3 | remove noise_brk | Rs 15,35,06,36,451 | 913 (431) | -57.0 % |
| 4 | add tp_c20_9y | Rs 32,61,60,33,308 | 907 (429) | -52.8 % |
| 5 | add fade60x at the front | Rs 43,42,33,10,493 | 909 (429) | -52.8 % |
| 6–10 | add edge_gate_trail, t28_fill, spot_pb45_r002, n01_absorb, n01_release | Rs 1,43,54,01,35,704 | 1,003 (484) | -59.2 % |

- **Final pool, 12 books in priority order:** fade60x, ts_c20_9y, spot_orb45, apex_edge, p02_clock, fade3x, tp_c20_9y, edge_gate_trail, t28_fill, spot_pb45_r002, n01_absorb, n01_release.
- After step 10, no change raised the end rupees.
- p02_clock alone brings about 650 extra trades. Each later step added less; the last added only 5 %.

### 2. Other starting points

- **Empty pool:** the best single book is ts_c20_9y (Rs 4,19,40,344 under the live rules). The search then adds apex_edge and spot_orb45 (Rs 72,51,33,940). It ends at **the same 12 books and the same Rs 1,43,54,01,35,704**; only apex_edge and spot_orb45 swap places.
- **c20_9y alone (Rs 2,28,21,423):** the search stopped after 14 steps at a different, worse pool. It has 15 books and ends at Rs 39,89,90,24,536 (660 trades, 323 lost). So where the search starts can leave it stuck short of the best.

### 3. How much the order matters

Each final pool has more than 6 books, so I tried 720 random orders per pool instead of every order.

| final pool | worst order | middle order | order the search found |
|---|---|---|---|
| 12 books | Rs 8,16,55,42,526 | Rs 41,45,91,80,380 | Rs 1,43,54,01,35,704 (best of the 720) |
| 15 books | Rs 6,18,38,39,110 | Rs 12,00,37,38,907 | Rs 39,89,90,24,536 (best of the 720) |

With the same books, the order alone changes the end result by about 17 times. That means the order is tuned to these 36 days.

### 4. Hindsight check: pick on the first 18 days (21 Oct – 16 Nov), judge on the last 18 (17 Nov – 11 Dec)

| pool | first 18 days | last 18 days (from 1,00,000) | trades on the last 18 (lost) |
|---|---|---|---|
| today's four | Rs 25,88,253 | **Rs 1,28,13,991** | 130 (53) |
| pool picked starting from today's four (13 books) | Rs 3,52,40,43,296 | **Rs 35,283** | 898 (489) |
| pool picked starting from empty (11 books) | Rs 1,91,70,62,470 | **Rs 19,878** | 783 (431) |

- Both pools picked this way lost about two-thirds to four-fifths of the money on the days they had not seen.
- Over the same days, today's four grew 1,00,000 to Rs 1.28 crore.
- On the 10 live days, the pool picked on the first 18 days made Rs 59,310, against today's four's Rs 2,83,326.

### What it means

- **Two days carry much of the total.** 27 Oct was +561 % and 17 Nov +167 % for the 12-book pool. Without those two days it makes Rs 8,12,83,11,021, and today's four Rs 65,33,405.
- **The live-day lead is not independent evidence.** On the 10 live days the 12-book pool makes Rs 39,52,664 against today's four's Rs 2,83,326, but those days were part of the search.
- **The gain is mostly hindsight.** A pool picked step by step on half the days lost money on the other half, while today's four made money. I would not change the live pool on this evidence.
- **Usual limits still apply:** 26 of the 36 days are replays of the 28 Nov code, noise_brk before 2 Dec is a stand-in, and there are no charges and no limit on lots.

### Files (all in D:\ApexOptions\research\conductors13dec\a05_stepwise\)

- `result.json` — every step of every search (pool, change, end rupees, trades, lost, won, unaffordable, up and down days, worst day, worst fall), plus:
  - each book alone under the live rules;
  - the order tests: best, worst, middle, top and bottom five;
  - the hindsight check, including each final pool on the 10 live days;
  - the cache checks, the uncached re-walk (67 pools, 0 disagree) and a `summary` block.
- `run.py` (the search) and `verify.py` (the uncached re-walk).
- `progress.log` and `run.out` (step log with timings).
- **findings.md was not written.** The harness blocks subagents from writing .md files. The findings text is this report; please save it as findings.md if you want the file.

### Run time

- Post-fix run: 2 h 35 min (one process, 16,688 pool walks), from about 20:10 to 22:44 IST on 13 Dec.
- Each search took about 30 minutes or less, inside the 40-minute guide, so I did not prune.
- The 720-order tests took about 11 minutes per pool; the uncached re-walk took 2 min 20 s.
- The two thrown-away runs before the fixes used about 15 minutes.

### Not verified

- Only 720 random orders were tried per pool, not every order. The search's order beat all of them, but the true best order is unknown.
- The step-by-step search only finds a local best: the c20_9y start stopped lower than the other two.
- The 18/18 split puts 17 Nov, one of the two big days, in the second half.
