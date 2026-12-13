# a04_triples findings (13 Dec 2026)

Saved from the agent's hand-back (subagents could not write .md files).

## a04: conductors of three and four books (live rules, Rs 1,00,000 start)

The result.json figures come from a rerun made after both of your common.py fixes: the lead=/extra= admission fix and the restored spot_in and signal_trig (trades_full.pkl). Everything from before the fixes was stopped and deleted. **findings.md was not written: the harness blocked me from creating a report .md file, so the full text is below for you to save.** Everything else is in `D:\ApexOptions\research\conductors13dec\a04_triples\result.json`.

**Checks.**
- My fast walker matches `C.walk_pool` exactly on 16 test pools.
- Today's four come to Rs 33,91,32,844 (257 trades, 115 lost).
- ts_c20_9y + apex_edge + spot_orb45 comes to Rs 72,51,33,940 (218 trades, 93 lost).
- pgb_c20_9y + apex_edge + spot_orb45 comes to Rs 39,14,35,812.

**Files**, in `D:\ApexOptions\research\conductors13dec\a04_triples\`:
- `result.json`: the shortlist, the two top-30 tables, the cost counts and the examples.
- `run.py`: the job.
- `fast.py`: a copy of the fixed `common.account_trades` without its deep copy, which made it 10 to 20 times faster.
- `run.log`: the job's progress lines.

**Runtime.** The final run took 472 s, about 8 minutes. Two earlier runs were thrown away after your two fix messages.

**How it was done.**
- The shortlist has 31 books: noise_brk was the only one of the account's four outside the top 30, so nothing had to be cut.
- All 4,495 three-book pools were walked, with priority in order of each book's solo result.
- The 50 best had every other shortlist book added at the front and at the end: 2,788 different four-book pools.

The best book alone is pgb_c20_9y: Rs 6,24,91,017, or Rs 2,61,996 on the 10 live days. Today's account makes Rs 33,91,32,844, or Rs 2,83,326 on the 10 live days.

---
### findings.md text

**Top three-book pools** (twins left out; the full 30 are in result.json)

| books (priority order) | end | trades | lost / won | down / up days | worst day | max drawdown | 10 live days |
|---|---|---|---|---|---|---|---|
| c20_9s, apex_edge, spot_orb45 | Rs 81,15,46,139 | 209 | 88 / 121 | 13 / 23 | -34.6% | -60.6% | Rs 2,87,977 |
| ts_c20_9y, apex_edge, spot_orb45 | Rs 72,51,33,940 | 218 | 93 / 125 | 14 / 22 | -24.8% | -63.7% | Rs 2,25,427 |
| c20_9s, lvl_trail_rx_be, spot_orb45_r003 | Rs 62,11,81,653 | 312 | 149 / 163 | 12 / 24 | -44.6% | -70.1% | Rs 1,02,909 |
| st15_c20_9y, apex_edge, spot_orb45 | Rs 50,50,94,662 | 218 | 93 / 125 | 14 / 22 | -34.6% | -68.4% | Rs 1,90,581 |
| tp_c20_9y, apex_edge, spot_orb45 | Rs 50,21,83,855 | 208 | 91 / 117 | 15 / 21 | -32.6% | -72.8% | Rs 2,14,835 |
| pgb_c20_9y, apex_edge, spot_orb45 | Rs 39,14,35,812 | 208 | 91 / 117 | 14 / 22 | -34.6% | -75.0% | Rs 1,82,313 |

- 716 of the 4,495 beat the best single book, and 28 beat today's account.
- On the 10 live days alone, 88 beat the account. Of the top 30, only c20_9s + apex_edge + spot_orb45 beats it on both measures, and on the live days it is only Rs 4,651 ahead.

**Top four-book pools**

| books | end | trades | lost / won | down / up days | worst day | max drawdown | 10 live days |
|---|---|---|---|---|---|---|---|
| ts_c20_9y, apex_edge, spot_orb45_r003, pm_c20_9y | Rs 1,05,45,62,048 | 240 | 106 / 134 | 12 / 24 | -55.1% | -72.5% | Rs 2,21,612 |
| tp_c20_9y, ts_c20_9y, apex_edge, spot_orb45 | Rs 1,02,80,34,323 | 250 | 112 / 138 | 15 / 21 | -49.5% | -77.6% | Rs 1,91,140 |
| ts_c20_9y, apex_edge, spot_orb45_r003, tp_c20_9y | Rs 1,01,20,63,180 | 247 | 108 / 139 | 12 / 24 | -55.7% | -72.9% | Rs 2,16,019 |
| ts_c20_9y, apex_edge, spot_orb45, pm_c20_9y | Rs 98,64,49,267 | 241 | 107 / 134 | 12 / 24 | -55.1% | -72.5% | Rs 2,21,612 |

- All 30 of the top four-book pools beat both the best single book and the account over the 36 days.
- **None of them beats the account on the 10 live days.** Of all 2,788 four-book pools, 76 do.
- The extra book raises the total only through the replayed days. It also makes the worst day worse: -55% against -25% for the three-book pool.

**Does adding a book cost money? Usually, yes.**
- **2,158 of the 2,788** four-book pools ended below the three-book pool they were built from (77%). On the 10 live days alone the figure is 2,029.
- 2,225 ended below the best three-book pool made from their own books.
- Front and end placements cost about equally often: 1,108 of 1,400 at the front, 1,050 of 1,388 at the end.
- This is partly selection: the 50 starting pools were already the best, so a random fourth book mostly gets in the way.

I counted 30,411 days on which a four-book pool did worse than its three-book pool, and looked at what went differently first on each:

| what went differently first | days |
|---|---|
| the added book's extra trade lost, and nothing was pushed out | 14,628 |
| the added book's trade held the account when a better trade fired | 5,779 |
| the added book's trade held the account but did better; the day was lost later | 8,122 |
| the added book's trade won, but later trades changed | 1,634 |
| the rules let different trades in, with no added-book trade first | 248 |

**Example 1 (replayed day, 21 Oct).** The pool c20_9s, t28_tt8, spot_orb45 had apex_edge added at the end.
- apex_edge bought at 11:07:12 and was still holding at 11:15:10, when c20_9s fired.
- The c20_9s trade (11:15:11 to 12:30:25) would have made +80.9%. apex_edge's trade ended at 11:19:24 with -10.0%.
- The day finished at -7.0% instead of +83.3%.
- Over the 36 days: Rs 15,54,31,423 instead of Rs 33,00,53,588.

**Example 2 (live day, 8 Dec).** The same three-book pool had c20_9e added at the front.
- c20_9e and c20_9s both fired at 10:15:03. c20_9e came first in priority, so it took the account.
- c20_9e's trade (10:15:05 to 10:15:37) made +17.0%. The c20_9s trade (10:15:05 to 10:29:08) would have made +93.0%.
- The day finished at -32.1% instead of -6.9%.
- Over the 36 days: Rs 1,38,30,480 instead of Rs 33,00,53,588.

**Cautions**
- Some books are twins with identical trades in these pools: spot_orb45, spot_orb45_r005 and (nearly) spot_orb45_r003; c20_9y and lw_c20_9y. They fill many rows of both top-30 lists.
- Everything is in-sample: 26 of the 36 days are replays, and two days carry most of every total.
- There are no charges and no cap on lots.
- Priority follows each book's solo result, except where the fourth book was put at the front.

---
**Not verified**
- The "best three-book pool made from the same books" was compared in solo-result priority order, not in the four-book pool's own order.
- "Best single book" means best over the 36 days (pgb_c20_9y). On the live days alone pm_c20_9y did better, at Rs 3,30,958.
- The "missed trades by cause" field in result.json counts every knock-on difference, not just the first. Use the first-difference table above instead.

**Load on the laptop:** while my job ran, two or three other agents' run.py processes were also running.
