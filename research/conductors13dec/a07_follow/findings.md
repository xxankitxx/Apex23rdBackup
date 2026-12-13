# a07_follow findings (13 Dec 2026)

Saved from the agent's hand-back (subagents could not write .md files).

a07_follow is done, with one gap: findings.md was not written. The harness blocked the Write call ("subagents should return findings as text"), so its full text is below for you to save as research/conductors13dec/a07_follow/findings.md. result.json was written.

**Files**
- D:\ApexOptions\research\conductors13dec\a07_follow\follow.py — my walker and every run.
- D:\ApexOptions\research\conductors13dec\a07_follow\result.json — all tables (36 days and live 10 days), the hand-check trade lists for 3 Dec, and the day-to-day picks for each live day.
- One run of 53 seconds (about 1 minute of wall time). Nothing else was started.

**Short version:** following the leading books does not pay. Every intraday follow rule ends well below today's four (Rs 31,86,56,521). Top-1 and top-3 so far today lose most of the 1,00,000. Adding "top-3 so far" to the four cuts Rs 31.9 crore to Rs 56.8–89.4 lakh. Of the day-to-day settings, only two do well, and the settings next to them lose, so they look like luck rather than a rule.

**Not verified:**
- The live rules (system_report.account) take almost no trades for books chosen day to day: 0–72 trades in 36 days. I did not check why. The findings use my walker, which has no live rules.
- The four under my walker make Rs 17.0 crore against Rs 31.9 crore under the live rules. Part of every gap is the rules, not the choice of books.
- No look-ahead: this follows from the code (standings count only trades with t_out before the trigger second, and each entry starts after the previous exit). I also checked it by hand on 3 Dec.

---- findings.md (text to save) ----

# a07 - Follow the leading books (13 Dec)

Question: the trade card shows "today's three best other books". Would trading with whichever books were leading at the time have paid?

How it was counted: my own walker. It takes all 120 books' trades of the day in trigger order, holds one position at a time, and takes the first allowed trigger while flat. Each trade is held to that book's own exit. Money is counted by `C.walk`: 1,00,000 start, whole lots, all-in, carried day to day. "Profit so far today" is a book's compounded return from trades that had already **ended** before the trigger second. "Live 10" means a fresh 1,00,000 walked over 30 Nov – 11 Dec only.

## Results (lost before won)

| Conductor | End, 36 days | Trades | Lost | Won | Worst day | End, live 10 (lost/trades) |
|---|---|---|---|---|---|---|
| Today's four, live rules | Rs 31,86,56,521 | 258 | 115 | 143 | -34.7% | Rs 2,83,326 (31/65) |
| Best single book, pgb_c20_9y | Rs 6,24,91,017 | 192 | 97 | 95 | -76.0% | Rs 2,61,996 (25/50) |
| Today's four, this walker (no live rules) | Rs 17,04,05,657 | 314 | 144 | 170 | -74.3% | Rs 1,76,151 (38/81) |
| All 120 books, first trigger | Rs 13,017 | 2,212 | 1,182 | 1,030 | -74.0% | Rs 37,473 (501/925) |
| 1. Top-1 so far today | Rs 14,990 | 989 | 515 | 474 | -67.9% | Rs 5,919 (159/289) |
| 1. Top-3 so far today | Rs 26,732 | 1,523 | 764 | 759 | -63.4% | Rs 17,213 (241/478) |
| 1. Top-5 so far today | Rs 89,551 | 1,712 | 862 | 850 | -69.2% | Rs 47,730 (289/583) |
| 1. Top-10 so far today | Rs 2,70,287 | 2,043 | 1,064 | 979 | -59.6% | Rs 61,104 (348/678) |
| 1. Top-10, only if in profit | Rs 8,80,283 | 2,009 | 1,034 | 975 | -51.1% | Rs 1,06,828 (335/676) |
| 1b. 2 of top-3 hold same side, any book | Rs 89,948 | 954 | 492 | 462 | -69.4% | Rs 13,407 (100/179) |
| 1b. Same, trigger book in top-10 | Rs 54,081 | 328 | 164 | 164 | -35.6% | Rs 53,736 (39/71) |
| 2. Top-1 over previous 1 day | Rs 2,11,914 | 574 | 304 | 270 | -35.5% | Rs 4,67,419 (78/172) |
| 2. Top-1 over previous 10 days | Rs 41,82,172 | 386 | 202 | 184 | -53.1% | Rs 1,95,144 (57/111) |
| 2. Top-5 over previous 10 days | Rs 16,32,446 | 856 | 447 | 409 | -73.9% | Rs 2,06,308 (223/427) |
| 2. Other 9 settings | Rs 24,369 – Rs 3,69,074 | | | | down to -96.8% | Rs 5,776 – Rs 50,590 |
| 3. Four + top-3 so far today | Rs 89,41,905 | 1,307 | 645 | 662 | -65.8% | Rs 92,112 (222/449) |
| 3. Four's live trades + top-3 filling gaps | Rs 56,76,910 | 1,331 | 654 | 677 | -41.6% | Rs 93,438 (229/455) |

## What it says
1. **Following today's leaders does not pay.** Every intraday version ends far below the four and below the best single book. Top-1 and top-3 lose most of the 1,00,000. A book leading by 10 a.m. is no likelier to win its next trade: about half the trades lose whatever the rank. Top-10 does less badly only because it comes closer to taking almost everything.
2. **"Two of the top three already holding the same side" confirms nothing:** 492 of 954 trades lost.
3. **Yesterday's or last week's leaders:** of 12 settings, only 2 do clearly well (top-1 and top-5 over the last 10 days). The 3- and 5-day settings next to them lose, so this looks like a lucky setting, not a rule. "Top-1 over the previous 1 day" made Rs 4,67,419 on the live 10 days, beating the four (Rs 2,83,326). Its 36-day total is only Rs 2,11,914 and its 3-day neighbour lost, so the same warning applies.
4. **Adding "top-3 so far" to the four hurts.** Rs 31.9 crore falls to Rs 56.8–89.4 lakh. The live 10 days go from a gain (Rs 2,83,326) to a small loss (Rs 92,112). The extra books add over 1,000 trades and block the four's good ones.

Verdict: do not trade with the card's "three best other books". It is harmless as a display; as a trading rule it lost on every reading.

## Hand check, 3 Dec (live day), "top-3 so far today"
79 trades, 39 lost, day -11.2%. The first four, with what was known at each trigger:
- 09:26:30 n01_ctl_price PE: #2 so far (+2.9%, 1 trade ended). Lost 4.2%.
- 09:29:07 p05_adaptive CE, after the last trade ended at 09:29:05: #2 (+2.6%, 1 ended). Won 5.3%.
- 09:31:23 p02_clock CE: #1 (+11.5%, 2 ended). Lost 4.4%.
- 09:37:00 p02_clock CE: still #1 (+6.6%, 3 ended). Lost 4.7%.

"2 of top-3 holding, top-10 book", same day, all 5 trades (day -13.3%):
- 09:30 adv_expand CE (p02_clock and p05_adaptive were holding CE): lost 7.3%.
- 10:25 p02_ctl_mom CE: lost 2.3%.
- 10:41 n01_ctl_price CE: lost 4.0%.
- 12:44 fade_switch CE: won 0.6%.
- 13:40 p02_clock CE: lost 0.8%.

Every standing counts only trades whose exit came before the trigger second, and each entry starts after the previous exit. No look-ahead.

## Limits
- 26 of the 36 days are in-sample replays. noise_brk before 2 Dec is a stand-in. 27 Oct and 17 Nov carry most of the totals. No charges and no lot limit.
- My walker has no live rules. The four under it make Rs 17.0 crore against Rs 31.9 crore under the live rules, so part of every gap is the rules.
- The live-rules runs in section 2 (in result.json) take almost no trades (0–72 in 36 days) for books chosen day to day; the live rules seem to refuse books they were not set up for. Not checked why.
- Day-to-day ranking on the first days uses the few days available; day 1 takes no trades.
