# Live-only ledger — what actually happened live (built 23 Dec 2026)

## The short version

Everything here is from what the live engine itself wrote during live sessions. Nothing is from a tape or a replay.
Every figure up to 22 Dec is at rule prices with no charges; 23 Dec (order-book fills after charges, still in
progress) is shown but kept out of every total.

**The live account, 9 Nov to 22 Dec: 30 days, 17 lost, 13 won. 185 trades, 77 won, 108 lost (42 %).**
The trades add up to +97.4 % of premium, but all-in compounding turns 1 lakh into 31,781, because the losing days
are deep (-62 %, -37 %, -34 %, -32 %). The middle day is -4.2 %. Three days (17 Nov +281 %, 8 Dec +77 %, 9 Nov +60 %)
carry the whole record; without them 1 lakh ends at 2,946. Bought at the ask and sold at the bid, the same trades
give up about 0.17 % each before charges (26 days that have the record: +38.3 % becomes +11.1 %).

Where the money went:

- **Stops**: 44 trades ended on a stop, all losers, -599.8 %. Trades over within 5 minutes: 70 trades, -440.4 %.
  Trades that lasted longer than 5 minutes: 115 trades, +537.7 %.
- **Time of day**: 09:15-09:45 earned (20 trades, 13 won, +149.2 %). 09:45-11:00 lost (53 trades, 19 won, -105.2 %).
- **Expiry day against the rest**: the 7 expiry days made +232.6 % on 87 trades (but 4 of the 7 days lost; three big days
  did it). The 23 other days lost -135.2 % on 98 trades, 13 of them losing days, average day -5.8 %.
- **Source books inside the account**: ts_c20_9y (the Leader since 2 Dec) -100.5 % on 53 trades; c20_9y (the Leader before)
  +106.8 % on 45; Opening range +89.9 % on 13; apex_edge +53.2 % on 19; noise_brk -25.8 % on 11.
- **Refusals**: 135 signals turned away since 23 Nov. The books took every one of them in their own records:
  57 won, 78 lost, sum -1.7 %. Taken together the refusal rules neither saved nor cost anything.
- **Shadow accounts**: none of the 38 escapes the losing days. Fewest losing days among those with 20+ days:
  conductor_fo (6 of 26, but only 9 trades and 8 lost), conductor_nd (8 of 21, mean day -0.6 %),
  conductor_g4 and conductor_v1 (11 of 25). Compounded all-in, only conductor_av (12 days) and two 5-day accounts end above 1 lakh.

## The changes the live record itself most supports (six, strongest first)

1. **Rest the Leader (c20 family) from 09:45 to 11:00.** Inside the live account the Leader's trades entered in that
   window: 33 trades, 11 won, -156.3 %, up on 4 days and down on 14. The Leader's own shadow record says the same:
   c20_9y 48 trades, -128.8 %, 7 days up / 15 down; ts_c20_9y 38 trades, -112.0 %, 6 up / 11 down. The other books do
   not lose there (Opening range +162.3 % on 32 of its own trades, apex_edge +54.5 % on 31), so this is a Leader rest, not
   an account rest. Sample: 33-48 trades over 18-22 days, enough to act on. Caution: it is one window of four, picked
   after looking, and it gives up a few large winners (one of +93 %).

2. **Give apex_edge first claim and exempt it from the rest and refusal rules.** Its own live record is the steadiest on
   file: 92 trades over 38 sessions, 55 % won, +337.0 % (+264.2 % at the ask and bid on the 66 trades that have it),
   only 9 losing days against 23 winning, worst day -13 %. It earns in all four time windows and on both expiry days
   (5 up / 2 down) and other days (20 up / 5 down). The account took only 19 of its trades (+53.2 %) and left 12 (+58.6 %);
   the 19 apex_edge signals the rules refused came to +4.1 %, so refusing them protected nothing. Sample is sound.

3. **Take spot_pb45 (the filler) out of the live pool.** Own live record: 142 trades over 42 sessions, -179.7 %
   (-69.3 % at the ask and bid on 87 trades), 24 losing days against 17, losing in three of four time windows and on
   both expiry and other days. The account itself has taken it only twice, so this is the book's record, not the account's.

4. **Keep one refusal, drop the rest of the stack to shadow.** "Same side after the Leader's losing trade" is the only
   refusal with a real live count: 25 signals over 7 days, the Leader took them itself, 11 won and 14 lost, -103.5 % -
   it saved money. Every other rule has under 10 refused signals or one day. Of those in the current account, the ones
   that cost: "Breakout back into a contract under the last sale price" (2 refused, both won, +34.4 %), "Opening range
   against the day's open" (2 refused, both won, +21.1 %), "filler only within 60 min of a losing Leader trade"
   (13 refused, +8.6 %). Each of these is far too small to prove anything alone; the supported statement is the total:
   135 refusals, sum -1.7 %.

5. **On days that are not expiry day, let apex_edge and the Opening range lead, and the Leader come second.** Other-day
   own records: apex_edge 68 trades +249.6 % (20 days up / 5 down); spot_orb45 36 trades +53.3 % (21 up / 9 down);
   ts_c20_9y 55 trades -36.6 % (7 up / 11 down); c20_9y 64 trades +55.3 % (12 / 12). The Leader's profit is an
   expiry-day thing (c20_9y +236.6 % on 110 trades) and even that is 7 days, 3 of them lost, so the expiry-day side of
   this is too small to lean on.

6. **Make conductor_av the first challenger (Leader taken only when the price is near the five-day AVWAP).** 12 days,
   54 trades: 5 losing days against the live account's 7 on the same days, better than live on 8 days and worse on 4,
   mean day +23.8 % against -3.8 %. One day (8 Dec, +265 %) is most of that; without it the mean is about +1.9 %
   against -11.1 %. Twelve days is only just past thin; it is a lead, not a result.

## What the live record does NOT support

- **A stop for the day after one, two or three losses in a row.** The trades it would have skipped made money on
  balance (+75.7 %, +38.8 %, +174.2 %).
- **A pause after a loss.** The trade right after a loss (89 trades, +21.2 %) did no worse than the trade right after a
  win (66 trades, -27.6 %); trades within 5 minutes of a loss made +30.9 % on 22.
- **ts_c20_9y over c20_9y as the Leader.** On the 25 days both have, c20_9y made +206.7 % and ts_c20_9y +136.1 %, but
  the day count is a toss (ts better on 8 days, c20_9y on 7); two days make the gap.
- **A side preference.** Calls +55.3 % on 83 trades, puts +42.1 % on 102.

## What could not be found, and what is uncertain

- 23 Dec is the only day at true fills; there is no true-fill history, so nothing here says what charges and real
  fills do to any of the six points. The at-ask/at-bid column is the nearest substitute and has no charges in it.
- The books' records come from `data/learning/days.jsonl` only (the warm `.pkl` files were not opened). It has no
  23 Dec rows yet. 395 early rows (26 Oct-2 Nov, 9 Nov) are marked backfilled from the day's saved file and may miss
  late trades.
- A refusal is judged by what the source book did with the same signal in its own record. That misses what the
  account would have been unable to take while holding the refused trade.
- The shadow accounts changed rules on different dates and their definitions were not traced one by one; the table
  says how each did, not what each is.
- The account's rules changed on 16 Dec, 18 Dec and 21 Dec. The last two versions have 3 and 2 days: nothing can be
  said about them separately.
- Every split above was chosen after seeing the data. With 30 days, a pattern on 20 trades is a lead; only points 1, 2
  and 3 rest on more than 30 trades and more than 15 days.


## 0. What this is built from, and the basis of every number

- Source 1: `data/paper/conductor_YYYY-MM-DD.jsonl` — the live account's own event log, written by the live engine during the session. Shadow accounts: `conductor_<name>_*.jsonl`, `trial_*`.
- Source 2: `data/learning/days.jsonl` — every book's closed trades, appended by the live engine at the end of each session (one row per book per day). This is where the ~160 books' live records are.
- No tape, replay or fastlab result is used anywhere in this report.
- Live account days used: 31 (2026-11-09 to 2026-12-23). `conductor_2026-11-06.jsonl` is left out: it is a test artefact (books named A and B, round prices, file written on 8 Nov), not a live session.
- **Basis.** Every day before 23 Dec is at RULE prices with no charges (the price the rule saw, not what the order book would have paid). 23 Dec is at order-book fills after charges and is **not comparable**; it is shown but kept out of every total. 23 Dec was still in progress when this ran.
- `ret %` = the trade's premium return. `day %` = the account's own capital at the last exit of the day against the 1 lakh it starts each day with (all-in, compounding inside the day; whole lots, so it is a little less than compounding the ret % figures). `cumulative` = the day results compounded one after another.
- `net %` (books table) = the engine's own record of the same trade bought at the ask and sold at the bid (no charges), kept since 15 Nov. It is the nearest thing to a true-fill figure for the past days.
- Account eras: old conductor to 15 Dec; conductor_summit 16-18 Dec; entry/plan/pressure from 21 Dec; true fills from 23 Dec.
- Every journal file used was last written on its own day (none rewritten later).
- days.jsonl flags: backfilled rows: 395, unclosed rows: 3. 'Backfilled' rows (26 Oct-2 Nov and 9 Nov) were copied by the engine from that day's saved live book file because the session stopped before the close; they are live trades, but trades after the last save may be missing (9 Nov was saved at 14:43).
- Cross-check, account journal against the account's row in days.jsonl (sum of ret % per day): all days agree.

## 1. The live account, day by day

**Losing days: 17 of 30** (winning 13, flat 0). Trades 185: won 77, lost 108 (42 % won). Sum of ret % +97.4. 1 lakh compounded day after day (rule prices, no charges) = 31,781. Average day +5.00 %, median day -4.20 %.

| day | era | trades | won | lost | sum ret % | day % | 1 lakh ends the day at | cumulative | sum at ask/bid % | basis |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-09 | old conductor | 12 | 6 | 6 | +73.19 | +59.66 | 159,664 | 159,664 |  | RULE |
| 2026-11-11 | old conductor | 4 | 2 | 2 | +12.97 | +7.44 | 107,439 | 171,541 |  | RULE |
| 2026-11-12 | old conductor | 3 | 1 | 2 | +4.85 | +3.68 | 103,676 | 177,847 |  | RULE |
| 2026-11-13 | old conductor | 3 | 0 | 3 | -31.91 | -27.10 | 72,898 | 129,647 |  | RULE |
| 2026-11-16 | old conductor | 1 | 0 | 1 | -14.93 | -14.07 | 85,931 | 111,407 | -14.58 | RULE |
| 2026-11-17 | old conductor | 10 | 5 | 5 | +167.72 | +281.30 | 381,297 | 424,791 | +168.50 | RULE |
| 2026-11-18 | old conductor | 6 | 1 | 5 | -26.92 | -22.24 | 77,757 | 330,305 | -26.17 | RULE |
| 2026-11-19 | old conductor | 1 | 1 | 0 | +16.97 | +15.24 | 115,236 | 380,630 | +16.70 | RULE |
| 2026-11-20 | old conductor | 4 | 0 | 4 | -37.65 | -31.55 | 68,452 | 260,550 | -38.95 | RULE |
| 2026-11-23 | old conductor | 30 | 11 | 19 | -68.63 | -62.07 | 37,932 | 98,830 | -74.38 | RULE |
| 2026-11-25 | old conductor | 10 | 4 | 6 | +8.55 | +2.86 | 102,860 | 101,657 | +6.88 | RULE |
| 2026-11-26 | old conductor | 7 | 2 | 5 | -2.00 | -5.47 | 94,530 | 96,097 | -4.25 | RULE |
| 2026-11-27 | old conductor | 5 | 4 | 1 | +22.75 | +20.49 | 120,494 | 115,791 | +21.25 | RULE |
| 2026-11-30 | old conductor | 1 | 1 | 0 | +7.94 | +7.57 | 107,572 | 124,559 | +7.94 | RULE |
| 2026-12-01 | old conductor | 1 | 0 | 1 | -20.22 | -19.46 | 80,539 | 100,319 | -19.06 | RULE |
| 2026-12-02 | old conductor | 3 | 2 | 1 | -2.79 | -2.81 | 97,192 | 97,502 | -2.18 | RULE |
| 2026-12-03 | old conductor | 2 | 0 | 2 | -16.25 | -15.06 | 84,940 | 82,818 | -16.32 | RULE |
| 2026-12-04 | old conductor | 6 | 3 | 3 | +0.27 | -2.94 | 97,062 | 80,384 | +0.59 | RULE |
| 2026-12-07 | old conductor | 4 | 2 | 2 | +5.43 | +3.01 | 103,006 | 82,801 | +2.00 | RULE |
| 2026-12-08 | old conductor | 13 | 6 | 7 | +111.95 | +77.23 | 177,226 | 146,745 | +114.63 | RULE |
| 2026-12-09 | old conductor | 9 | 4 | 5 | -7.75 | -7.72 | 92,281 | 135,418 | -6.97 | RULE |
| 2026-12-10 | old conductor | 3 | 1 | 2 | -13.25 | -11.78 | 88,222 | 119,469 | -13.66 | RULE |
| 2026-12-11 | old conductor | 6 | 4 | 2 | +22.55 | +19.10 | 119,104 | 142,292 | +17.23 | RULE |
| 2026-12-14 | old conductor | 6 | 2 | 4 | -30.80 | -26.80 | 73,200 | 104,158 | -31.90 | RULE |
| 2026-12-15 | old conductor | 15 | 8 | 7 | +5.30 | -18.94 | 81,056 | 84,426 | +0.63 | RULE |
| 2026-12-16 | summit | 1 | 1 | 0 | +1.86 | +1.84 | 101,843 | 85,982 | +2.03 | RULE |
| 2026-12-17 | summit | 5 | 0 | 5 | -45.60 | -37.02 | 62,982 | 54,154 | -46.31 | RULE |
| 2026-12-18 | summit | 5 | 3 | 2 | +5.21 | +4.59 | 104,586 | 56,637 | +3.18 | RULE |
| 2026-12-21 | plan/pressure | 3 | 1 | 2 | -14.71 | -14.45 | 85,554 | 48,455 | -13.51 | RULE |
| 2026-12-22 | plan/pressure | 6 | 2 | 4 | -36.72 | -34.41 | 65,589 | 31,781 | -42.24 | RULE |
| 2026-12-23 | true fills | 2 | 1 | 1 | +8.95 | +8.27 | 108,273 |  |  | TRUE FILL, partial day, not in totals |

Cost of crossing the spread, from the engine's own at-ask/at-bid record: on the 26 days that have it (163 trades) the rule-price sum is +38.3 % and the at-ask/at-bid sum is +11.1 %, a gap of 0.17 % a trade, before charges.

By era (rule prices):

| era | days | losing days | trades | won | lost | sum ret % | average day % | 1 lakh compounded |
|---|---|---|---|---|---|---|---|---|
| old conductor | 25 | 14 | 165 | 70 | 95 | +187.3 | +9.18 | 84,426 |
| summit | 3 | 1 | 11 | 4 | 7 | -38.5 | -10.20 | 67,085 |
| plan/pressure | 2 | 2 | 9 | 3 | 6 | -51.4 | -24.43 | 56,114 |

The three best days (2026-11-17 +281 %, 2026-12-08 +77 %, 2026-11-09 +60 %) carry the cumulative figure: without them 1 lakh ends at 2,946.

## 2. Every parallel (shadow) account — same journals, same basis

`mean day %` is the plain average of day results (not compounded). `on shared days` compares each account with the live account on the days both have. 23 Dec is left out. Fewer than 10 days = THIN.

| account | days | from | losing days | trades | won | lost | sum ret % | mean day % | median day % | 1 lakh compounded | shared days | losing days there: it / live | its mean day % there | live's mean day % there | edge per day | days better / worse than live | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| conductor_av | 12 | 12-07 | 5 | 54 | 28 | 26 | +203.4 | +23.84 | +5.70 | 335,537 | 12 | 5 / 7 | +23.84 | -3.78 | +27.62 | 8 / 4 |  |
| conductor_cxe | 5 | 12-16 | 3 | 35 | 17 | 18 | +62.1 | +6.95 | -6.40 | 119,965 | 5 | 3 / 3 | +6.95 | -15.89 | +22.83 | 4 / 1 | THIN |
| conductor_four | 5 | 12-16 | 3 | 35 | 15 | 20 | +53.2 | +4.99 | -12.15 | 108,010 | 5 | 3 / 3 | +4.99 | -15.89 | +20.88 | 4 / 1 | THIN |
| conductor_alpha | 5 | 12-16 | 3 | 25 | 11 | 14 | +20.8 | +0.39 | -16.77 | 84,607 | 5 | 3 / 3 | +0.39 | -15.89 | +16.28 | 4 / 1 | THIN |
| conductor_cy | 7 | 12-14 | 5 | 55 | 27 | 28 | +15.3 | -3.54 | -18.45 | 60,035 | 7 | 5 / 5 | -3.54 | -17.88 | +14.35 | 4 / 3 | THIN |
| conductor_c9s | 7 | 12-14 | 5 | 55 | 27 | 28 | -0.7 | -4.64 | -18.45 | 53,116 | 7 | 5 / 5 | -4.64 | -17.88 | +13.24 | 4 / 3 | THIN |
| conductor_candidate | 25 | 11-17 | 16 | 203 | 91 | 112 | +173.7 | +17.33 | -9.67 | 46,279 | 25 | 16 / 15 | +17.33 | +4.82 | +12.51 | 10 / 14 |  |
| conductor_f7 | 25 | 11-17 | 16 | 251 | 109 | 142 | +140.1 | +15.31 | -11.78 | 25,995 | 25 | 16 / 15 | +15.31 | +4.82 | +10.49 | 11 / 8 |  |
| conductor_p1 | 7 | 12-14 | 5 | 158 | 73 | 85 | -23.1 | -9.37 | -13.98 | 34,418 | 7 | 5 / 5 | -9.37 | -17.88 | +8.51 | 4 / 3 | THIN |
| conductor_f1 | 25 | 11-17 | 16 | 305 | 126 | 179 | +147.0 | +12.78 | -8.47 | 24,638 | 25 | 16 / 15 | +12.78 | +4.82 | +7.96 | 12 / 8 |  |
| conductor_f3 | 25 | 11-17 | 16 | 322 | 141 | 181 | +226.2 | +12.29 | -9.87 | 48,345 | 25 | 16 / 15 | +12.29 | +4.82 | +7.47 | 13 / 9 |  |
| conductor_ts | 25 | 11-17 | 13 | 249 | 110 | 139 | +269.9 | +12.13 | -5.30 | 68,974 | 25 | 13 / 15 | +12.13 | +4.82 | +7.31 | 12 / 7 |  |
| conductor_fl | 7 | 12-14 | 6 | 59 | 25 | 34 | -22.3 | -11.01 | -15.07 | 40,265 | 7 | 6 / 5 | -11.01 | -17.88 | +6.88 | 3 / 2 | THIN |
| conductor_rg | 21 | 11-23 | 14 | 131 | 58 | 73 | +104.6 | +0.41 | -7.72 | 62,044 | 21 | 14 / 13 | +0.41 | -5.82 | +6.23 | 5 / 2 |  |
| conductor_nd | 21 | 11-23 | 8 | 235 | 94 | 140 | -36.1 | -0.56 | +0.00 | 37,311 | 21 | 8 / 13 | -0.56 | -5.82 | +5.26 | 13 / 8 |  |
| conductor_v1 | 25 | 11-17 | 11 | 168 | 77 | 91 | +115.7 | +9.06 | +0.00 | 24,142 | 25 | 11 / 15 | +9.06 | +4.82 | +4.24 | 11 / 10 |  |
| conductor_f5 | 25 | 11-17 | 14 | 518 | 234 | 284 | +130.6 | +6.72 | -7.72 | 16,070 | 25 | 14 / 15 | +6.72 | +4.82 | +1.90 | 10 / 10 |  |
| conductor_fd | 26 | 11-16 | 16 | 251 | 107 | 144 | +117.3 | +5.58 | -6.23 | 21,497 | 26 | 16 / 16 | +5.58 | +4.09 | +1.49 | 11 / 11 |  |
| conductor_f8 | 25 | 11-17 | 16 | 246 | 106 | 140 | +92.1 | +5.73 | -7.72 | 17,911 | 25 | 16 / 15 | +5.73 | +4.82 | +0.91 | 10 / 8 |  |
| conductor_alt | 25 | 11-17 | 15 | 234 | 101 | 133 | +116.3 | +5.62 | -7.72 | 23,530 | 25 | 15 / 15 | +5.62 | +4.82 | +0.80 | 11 / 5 |  |
| conductor_g4 | 25 | 11-17 | 11 | 161 | 69 | 92 | +115.0 | +5.48 | +0.00 | 29,869 | 25 | 11 / 15 | +5.48 | +4.82 | +0.66 | 13 / 10 |  |
| conductor_f6 | 25 | 11-17 | 15 | 268 | 120 | 148 | +114.1 | +5.06 | -7.72 | 22,558 | 25 | 15 / 15 | +5.06 | +4.82 | +0.24 | 13 / 7 |  |
| conductor (LIVE) | 30 | 11-09 | 17 | 185 | 77 | 108 | +97.4 | +5.00 | -4.20 | 31,781 | 30 | 17 / 17 | +5.00 | +5.00 | +0.00 | 0 / 0 |  |
| conductor_s17 | 3 | 12-18 | 2 | 14 | 6 | 8 | -46.2 | -14.76 | -14.45 | 58,687 | 3 | 2 / 2 | -14.76 | -14.76 | +0.00 | 0 / 0 | THIN |
| trial_entry | 2 | 12-21 | 2 | 9 | 3 | 6 | -51.4 | -24.43 | -24.43 | 56,114 | 2 | 2 / 2 | -24.43 | -24.43 | +0.00 | 0 / 0 | THIN |
| trial_plan_pressure | 2 | 12-21 | 2 | 9 | 3 | 6 | -51.4 | -24.43 | -24.43 | 56,114 | 2 | 2 / 2 | -24.43 | -24.43 | +0.00 | 0 / 0 | THIN |
| trial_summit | 2 | 12-21 | 2 | 9 | 3 | 6 | -51.4 | -24.43 | -24.43 | 56,114 | 2 | 2 / 2 | -24.43 | -24.43 | +0.00 | 0 / 0 | THIN |
| conductor_xs | 26 | 11-16 | 16 | 235 | 101 | 134 | +79.6 | +3.93 | -9.75 | 16,948 | 26 | 16 / 16 | +3.93 | +4.09 | -0.16 | 10 / 5 |  |
| conductor_f2 | 25 | 11-17 | 15 | 234 | 101 | 133 | +94.6 | +4.65 | -7.72 | 19,723 | 25 | 15 / 15 | +4.65 | +4.82 | -0.17 | 10 / 5 |  |
| conductor_m | 25 | 11-17 | 15 | 234 | 101 | 133 | +94.6 | +4.65 | -7.72 | 19,723 | 25 | 15 / 15 | +4.65 | +4.82 | -0.17 | 10 / 5 |  |
| conductor_sl | 26 | 11-16 | 16 | 159 | 67 | 92 | +89.9 | +3.37 | -8.78 | 40,985 | 26 | 16 / 16 | +3.37 | +4.09 | -0.72 | 11 / 7 |  |
| conductor_g1 | 25 | 11-17 | 15 | 192 | 79 | 113 | +81.4 | +3.91 | -4.11 | 20,688 | 25 | 15 / 15 | +3.91 | +4.82 | -0.91 | 10 / 11 |  |
| conductor_f4 | 25 | 11-17 | 16 | 447 | 208 | 239 | +109.1 | +3.63 | -10.36 | 15,564 | 25 | 16 / 15 | +3.63 | +4.82 | -1.19 | 14 / 9 |  |
| conductor_rt | 26 | 11-16 | 16 | 239 | 111 | 128 | +91.8 | +2.83 | -6.51 | 20,335 | 26 | 16 / 16 | +2.83 | +4.09 | -1.26 | 12 / 7 |  |
| conductor_g2 | 25 | 11-17 | 16 | 181 | 75 | 106 | -91.1 | +2.39 | -4.26 | 7,879 | 25 | 16 / 15 | +2.39 | +4.82 | -2.43 | 11 / 11 |  |
| conductor_wp60 | 26 | 11-16 | 14 | 207 | 93 | 114 | +162.6 | +1.51 | -7.24 | 48,114 | 26 | 14 / 16 | +1.51 | +4.09 | -2.58 | 13 / 6 |  |
| conductor_g3 | 25 | 11-17 | 14 | 187 | 81 | 106 | +61.7 | -0.14 | -15.06 | 22,220 | 25 | 14 / 15 | -0.14 | +4.82 | -4.96 | 12 / 9 |  |
| conductor_fo | 26 | 11-16 | 6 | 9 | 1 | 8 | -71.5 | -2.49 | +0.00 | 50,062 | 26 | 6 / 16 | -2.49 | +4.09 | -6.58 | 14 / 12 |  |
| conductor_d1 | 26 | 11-16 | 18 | 322 | 140 | 182 | -93.0 | -3.22 | -13.55 | 1,545 | 26 | 18 / 16 | -3.22 | +4.09 | -7.32 | 9 / 10 |  |

## 3. Inside the live account: which source book earned and which bled

One row per `book` named on the account's exits (rule prices, 23 Dec left out).

| book | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ts_c20_9y | 53 | 21 | 32 | 40 % | -100.5 | -1.90 | -16.6 | +63.4 | 14 | 3 / 11 |  |
| noise_brk | 11 | 6 | 5 | 55 % | -25.8 | -2.35 | -15.7 | +13.7 | 7 | 4 / 3 | under 20 trades |
| c20_9t | 4 | 2 | 2 | 50 % | -19.6 | -4.89 | -15.1 | +5.9 | 3 | 1 / 2 | under 20 trades |
| adv_expand | 16 | 4 | 12 | 25 % | -12.6 | -0.79 | -15.6 | +63.6 | 2 | 0 / 2 | under 20 trades |
| c20_9s | 5 | 2 | 3 | 40 % | -11.8 | -2.36 | -17.5 | +21.3 | 3 | 1 / 2 | under 20 trades |
| t28_dur20 | 1 | 0 | 1 | 0 % | -10.4 | -10.37 | -10.4 | -10.4 | 1 | 0 / 1 | under 20 trades |
| spot_pb45 | 2 | 1 | 1 | 50 % | -5.9 | -2.96 | -11.5 | +5.5 | 2 | 1 / 1 | under 20 trades |
| t28_fwd | 7 | 3 | 4 | 43 % | +7.6 | +1.09 | -6.0 | +16.0 | 2 | 2 / 0 | under 20 trades |
| c20_9v | 1 | 1 | 0 | 100 % | +10.7 | +10.72 | +10.7 | +10.7 | 1 | 1 / 0 | under 20 trades |
| t28_fill | 8 | 4 | 4 | 50 % | +15.7 | +1.97 | -7.3 | +19.7 | 3 | 2 / 1 | under 20 trades |
| apex_edge | 19 | 11 | 8 | 58 % | +53.2 | +2.80 | -12.1 | +21.3 | 10 | 6 / 4 | under 20 trades |
| spot_orb45 | 13 | 7 | 6 | 54 % | +89.9 | +6.92 | -20.2 | +92.6 | 12 | 7 / 5 | under 20 trades |
| c20_9y | 45 | 15 | 30 | 33 % | +106.8 | +2.37 | -22.0 | +64.8 | 10 | 3 / 7 |  |

The same, by era and book:

| era / book | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| old conductor / adv_expand | 16 | 4 | 12 | 25 % | -12.6 | -0.79 | -15.6 | +63.6 | 2 | 0 / 2 | under 20 trades |
| old conductor / apex_edge | 17 | 10 | 7 | 59 % | +53.3 | +3.14 | -12.1 | +21.3 | 8 | 5 / 3 | under 20 trades |
| old conductor / c20_9s | 5 | 2 | 3 | 40 % | -11.8 | -2.36 | -17.5 | +21.3 | 3 | 1 / 2 | under 20 trades |
| old conductor / c20_9t | 4 | 2 | 2 | 50 % | -19.6 | -4.89 | -15.1 | +5.9 | 3 | 1 / 2 | under 20 trades |
| old conductor / c20_9v | 1 | 1 | 0 | 100 % | +10.7 | +10.72 | +10.7 | +10.7 | 1 | 1 / 0 | under 20 trades |
| old conductor / c20_9y | 45 | 15 | 30 | 33 % | +106.8 | +2.37 | -22.0 | +64.8 | 10 | 3 / 7 |  |
| old conductor / noise_brk | 6 | 3 | 3 | 50 % | -13.9 | -2.32 | -15.7 | +13.7 | 3 | 1 / 2 | under 20 trades |
| old conductor / spot_orb45 | 12 | 7 | 5 | 58 % | +100.5 | +8.38 | -20.2 | +92.6 | 11 | 7 / 4 | under 20 trades |
| old conductor / t28_dur20 | 1 | 0 | 1 | 0 % | -10.4 | -10.37 | -10.4 | -10.4 | 1 | 0 / 1 | under 20 trades |
| old conductor / t28_fill | 8 | 4 | 4 | 50 % | +15.7 | +1.97 | -7.3 | +19.7 | 3 | 2 / 1 | under 20 trades |
| old conductor / t28_fwd | 7 | 3 | 4 | 43 % | +7.6 | +1.09 | -6.0 | +16.0 | 2 | 2 / 0 | under 20 trades |
| old conductor / ts_c20_9y | 43 | 19 | 24 | 44 % | -39.1 | -0.91 | -16.6 | +63.4 | 10 | 3 / 7 |  |
| plan/pressure / noise_brk | 1 | 1 | 0 | 100 % | +11.5 | +11.50 | +11.5 | +11.5 | 1 | 1 / 0 | under 20 trades |
| plan/pressure / spot_orb45 | 1 | 0 | 1 | 0 % | -10.6 | -10.62 | -10.6 | -10.6 | 1 | 0 / 1 | under 20 trades |
| plan/pressure / spot_pb45 | 1 | 1 | 0 | 100 % | +5.5 | +5.54 | +5.5 | +5.5 | 1 | 1 / 0 | under 20 trades |
| plan/pressure / ts_c20_9y | 6 | 1 | 5 | 17 % | -57.9 | -9.64 | -15.9 | +18.5 | 2 | 0 / 2 | under 20 trades |
| summit / apex_edge | 2 | 1 | 1 | 50 % | -0.1 | -0.06 | -5.6 | +5.5 | 2 | 1 / 1 | under 20 trades |
| summit / noise_brk | 4 | 2 | 2 | 50 % | -23.4 | -5.85 | -13.6 | +1.9 | 3 | 2 / 1 | under 20 trades |
| summit / spot_pb45 | 1 | 0 | 1 | 0 % | -11.5 | -11.47 | -11.5 | -11.5 | 1 | 0 / 1 | under 20 trades |
| summit / ts_c20_9y | 4 | 1 | 3 | 25 % | -3.5 | -0.88 | -3.8 | +4.3 | 2 | 0 / 2 | under 20 trades |

## 4. Every book's own live record (days.jsonl)

days.jsonl holds 167 names over 46 sessions (2026-10-17 to 2026-12-22); 23 Dec is not in it yet (written at the close). Rule prices, no charges. `day` for a book = its trades that day compounded (all-in). `sum net %` is the at-ask/at-bid record where the engine kept it (from 15 Nov) with the count of trades it covers. Books came on line at different dates, so `days` differs; compare like with like using the second table.

### 4a. All sessions on file — ranked by sum of ret % (127 books with at least one trade)

| book | sessions on file | sessions traded | losing days | winning days | trades | won | lost | won % | sum ret % | average % | worst trade | mean day % | worst day % | sum net % (trades) | quote-defect trades |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| edge_bracket_only | 38 | 37 | 17 | 20 | 240 | 103 | 137 | 43 % | +351.6 | +1.46 | -13.4 | +6.86 | -55.2 | +230.6 (187) |  |
| t28_fill | 37 | 36 | 15 | 21 | 545 | 234 | 308 | 43 % | +347.4 | +0.64 | -12.6 | +8.32 | -59.1 | +132.6 (395) |  |
| apex_edge | 38 | 32 | 9 | 23 | 92 | 51 | 41 | 55 % | +337.0 | +3.66 | -12.1 | +8.25 | -13.2 | +264.2 (66) |  |
| spot_ft_prem10 | 41 | 40 | 23 | 17 | 1228 | 616 | 611 | 50 % | +321.8 | +0.26 | -17.1 | +3.70 | -76.3 | +40.0 (826) |  |
| c20_9y | 32 | 31 | 15 | 16 | 174 | 78 | 96 | 45 % | +291.8 | +1.68 | -22.0 | +13.33 | -67.5 | +171.4 (149) |  |
| c20_9s | 33 | 32 | 15 | 17 | 179 | 80 | 99 | 45 % | +271.6 | +1.52 | -21.3 | +13.02 | -77.0 | +145.7 (151) |  |
| p05_adaptive | 29 | 29 | 13 | 16 | 1489 | 784 | 693 | 53 % | +251.5 | +0.17 | -10.3 | +8.21 | -31.7 | -29.2 (1445) |  |
| c20_9v | 35 | 34 | 15 | 19 | 210 | 96 | 114 | 46 % | +250.9 | +1.19 | -21.3 | +11.96 | -77.0 | +115.1 (164) |  |
| fade_switch_r002 | 30 | 30 | 16 | 14 | 976 | 489 | 486 | 50 % | +240.6 | +0.25 | -25.8 | +9.04 | -80.5 | +124.9 (804) |  |
| n02_ctl_mr | 29 | 29 | 16 | 13 | 1930 | 929 | 999 | 48 % | +222.2 | +0.12 | -24.5 | +5.11 | -41.3 | -82.1 (1686) |  |
| t28_tt8 | 37 | 36 | 17 | 19 | 216 | 102 | 114 | 47 % | +220.3 | +1.02 | -12.6 | +4.75 | -18.9 | +159.6 (173) |  |
| spot_dc12_t12_r002 | 30 | 14 | 4 | 10 | 137 | 53 | 83 | 39 % | +217.1 | +1.58 | -19.6 | +6.15 | -36.2 | +214.4 (130) |  |
| t28_d46_fill | 37 | 36 | 18 | 18 | 553 | 231 | 321 | 42 % | +217.0 | +0.39 | -12.6 | +3.08 | -49.9 | +31.4 (392) |  |
| c20_9x | 36 | 35 | 17 | 18 | 211 | 95 | 116 | 45 % | +212.7 | +1.01 | -21.3 | +10.67 | -77.0 | +106.6 (162) |  |
| pm_c20_9y | 26 | 25 | 12 | 13 | 127 | 57 | 70 | 45 % | +210.5 | +1.66 | -17.3 | +10.95 | -61.9 | +199.4 (127) |  |
| c20_9x_r002 | 30 | 7 | 3 | 4 | 114 | 51 | 63 | 45 % | +210.2 | +1.84 | -21.3 | +11.80 | -77.0 | +145.7 (102) |  |
| c20_9x_r004 | 30 | 26 | 11 | 15 | 144 | 65 | 79 | 45 % | +208.2 | +1.45 | -21.3 | +11.83 | -77.0 | +143.8 (130) |  |
| pgb_c20_9y | 26 | 25 | 12 | 13 | 149 | 68 | 81 | 46 % | +198.8 | +1.33 | -22.0 | +13.05 | -67.5 | +177.9 (149) |  |
| lw_c20_9y | 26 | 25 | 12 | 13 | 149 | 68 | 81 | 46 % | +191.8 | +1.29 | -22.0 | +12.83 | -67.5 | +171.4 (149) |  |
| lvl_trail_rx_be | 38 | 37 | 22 | 15 | 219 | 98 | 121 | 45 % | +191.0 | +0.87 | -12.6 | +3.58 | -17.5 | +111.0 (170) |  |
| lvl_trail_be | 38 | 37 | 22 | 15 | 238 | 103 | 135 | 43 % | +189.4 | +0.80 | -12.0 | +3.89 | -32.5 | +124.1 (187) |  |
| t28_mh15 | 37 | 36 | 20 | 16 | 221 | 96 | 125 | 43 % | +188.9 | +0.85 | -12.6 | +3.34 | -16.6 | +85.5 (176) |  |
| t28_nohigh | 37 | 36 | 22 | 14 | 207 | 87 | 120 | 42 % | +188.7 | +0.91 | -14.2 | +4.42 | -26.2 | +153.5 (164) |  |
| spot_orb45 | 41 | 37 | 12 | 25 | 44 | 29 | 15 | 66 % | +180.5 | +4.10 | -57.9 | +4.04 | -59.6 | +172.0 (26) |  |
| tp_c20_9y | 26 | 25 | 13 | 12 | 151 | 69 | 82 | 46 % | +179.2 | +1.19 | -22.0 | +12.60 | -67.5 | +155.4 (151) |  |
| sq_expand | 25 | 23 | 13 | 10 | 58 | 27 | 31 | 47 % | +171.1 | +2.95 | -17.3 | +7.68 | -39.1 | +154.0 (58) |  |
| adv_expand | 21 | 21 | 14 | 7 | 308 | 145 | 163 | 47 % | +167.9 | +0.55 | -19.0 | -2.79 | -58.2 | +102.5 (308) |  |
| rx_c20_9y | 28 | 27 | 13 | 14 | 156 | 69 | 87 | 44 % | +160.2 | +1.03 | -22.0 | +10.98 | -67.5 | +168.5 (150) |  |
| t28_ivfall | 37 | 33 | 19 | 14 | 163 | 72 | 91 | 44 % | +158.1 | +0.97 | -11.9 | +3.76 | -25.5 | +98.6 (129) |  |
| lvl_trail_rx_c10 | 38 | 37 | 22 | 15 | 220 | 95 | 125 | 43 % | +151.6 | +0.69 | -11.9 | +2.69 | -26.2 | +87.7 (171) |  |
| t28_cheapK | 37 | 36 | 22 | 14 | 209 | 87 | 122 | 42 % | +149.7 | +0.72 | -13.0 | +2.64 | -26.2 | +113.4 (166) |  |
| t28_ts | 37 | 36 | 21 | 15 | 220 | 92 | 128 | 42 % | +149.3 | +0.68 | -12.6 | +2.76 | -27.6 | +52.0 (175) |  |
| st15_c20_9y | 26 | 25 | 15 | 10 | 154 | 69 | 85 | 45 % | +145.0 | +0.94 | -22.0 | +11.33 | -67.5 | +124.4 (154) |  |
| t28_req | 37 | 34 | 21 | 13 | 200 | 84 | 116 | 42 % | +139.5 | +0.70 | -12.6 | +2.37 | -36.0 | +70.4 (163) |  |
| t28_gap_ts | 37 | 36 | 21 | 15 | 219 | 91 | 128 | 42 % | +137.1 | +0.63 | -12.6 | +2.36 | -27.6 | +52.0 (175) |  |
| t28_cheap | 37 | 34 | 21 | 13 | 189 | 79 | 110 | 42 % | +136.6 | +0.72 | -14.2 | +2.87 | -36.0 | +81.2 (152) |  |
| ts_c20_9y | 25 | 24 | 15 | 9 | 155 | 70 | 85 | 45 % | +136.1 | +0.88 | -22.0 | +11.68 | -67.5 | +111.2 (155) |  |
| fr_c20_9y | 29 | 28 | 14 | 14 | 158 | 65 | 93 | 41 % | +133.6 | +0.85 | -22.0 | +9.93 | -70.8 | +141.2 (149) |  |
| p02_clock | 29 | 29 | 13 | 16 | 1145 | 573 | 571 | 50 % | +133.1 | +0.12 | -12.8 | +2.96 | -52.6 | -133.6 (1129) |  |
| edge_gate_trail | 38 | 32 | 18 | 14 | 95 | 46 | 49 | 48 % | +132.3 | +1.39 | -12.1 | +3.77 | -17.0 | +88.0 (69) |  |
| fx_c20_9y | 29 | 28 | 13 | 15 | 260 | 173 | 87 | 67 % | +131.6 | +0.51 | -22.0 | +3.72 | -69.3 | +67.9 (250) |  |
| RAW | 46 | 43 | 24 | 19 | 323 | 135 | 187 | 42 % | +129.2 | +0.40 | -27.3 | +8.34 | -77.0 | +106.6 (162) | 1 |
| t28_core_fill | 37 | 36 | 19 | 17 | 551 | 223 | 327 | 40 % | +125.7 | +0.23 | -12.6 | +0.69 | -52.7 | -22.3 (390) |  |
| c20_8x | 36 | 35 | 19 | 16 | 229 | 92 | 137 | 40 % | +117.6 | +0.51 | -21.3 | +8.23 | -79.6 | -4.6 (170) |  |
| s01_ctl_cash | 29 | 27 | 11 | 16 | 231 | 133 | 97 | 58 % | +115.1 | +0.50 | -20.2 | +3.36 | -15.2 | +104.8 (218) |  |
| lvl_trail_rx | 38 | 37 | 23 | 14 | 219 | 93 | 126 | 42 % | +114.6 | +0.52 | -12.6 | +1.59 | -26.2 | +57.3 (170) |  |
| lvl_trail | 38 | 37 | 23 | 14 | 238 | 98 | 140 | 41 % | +113.0 | +0.47 | -12.0 | +1.93 | -35.1 | +70.4 (187) |  |
| m2.0_s0.5_trend | 43 | 23 | 11 | 12 | 32 | 18 | 14 | 56 % | +106.7 | +3.33 | -17.0 | +2.77 | -17.0 | +62.0 (17) |  |
| t28_all | 37 | 36 | 21 | 15 | 559 | 216 | 341 | 39 % | +100.3 | +0.18 | -12.6 | -0.70 | -47.1 | -81.9 (396) |  |
| spot_orb45_r003 | 30 | 23 | 7 | 16 | 26 | 16 | 10 | 62 % | +100.1 | +3.85 | -50.6 | +3.28 | -59.6 | +195.2 (22) |  |
| lvl_trail_re | 38 | 37 | 24 | 13 | 223 | 94 | 129 | 42 % | +98.2 | +0.44 | -12.6 | +1.13 | -26.2 | +39.0 (174) |  |
| t28_gap | 37 | 36 | 23 | 13 | 217 | 91 | 126 | 42 % | +93.8 | +0.43 | -12.6 | +1.08 | -26.2 | +39.0 (174) |  |
| spot_pb45_r002 | 30 | 7 | 2 | 5 | 25 | 20 | 5 | 80 % | +92.5 | +3.70 | -62.5 | +1.87 | -54.4 | +58.7 (23) |  |
| c20_9t | 35 | 34 | 16 | 18 | 220 | 122 | 97 | 55 % | +91.4 | +0.42 | -21.3 | +3.49 | -64.2 | -9.8 (171) |  |
| spot_dual_rg | 41 | 40 | 24 | 16 | 247 | 105 | 141 | 43 % | +88.5 | +0.36 | -30.6 | +1.03 | -48.9 | +77.8 (178) |  |
| spot_dc12_t12 | 43 | 42 | 28 | 14 | 887 | 308 | 577 | 35 % | +79.5 | +0.09 | -19.6 | +0.95 | -36.2 | -0.4 (519) |  |
| m2.5_s0.6 | 46 | 22 | 12 | 10 | 39 | 19 | 20 | 49 % | +78.4 | +2.01 | -17.0 | +1.86 | -17.0 | +37.4 (16) |  |
| t28_st20 | 37 | 36 | 23 | 13 | 213 | 92 | 121 | 43 % | +77.5 | +0.36 | -12.5 | +0.52 | -39.4 | +25.2 (170) |  |
| spot_dual_lvl | 41 | 40 | 28 | 12 | 256 | 112 | 144 | 44 % | +77.1 | +0.30 | -30.6 | +2.04 | -47.5 | +74.4 (182) |  |
| spot_orb45_r005 | 30 | 27 | 10 | 17 | 30 | 17 | 13 | 57 % | +76.8 | +2.56 | -50.6 | +2.51 | -59.6 | +172.0 (26) |  |
| orbfade | 26 | 20 | 9 | 11 | 20 | 11 | 9 | 55 % | +67.8 | +3.39 | -10.8 | +2.61 | -10.9 | +64.6 (20) |  |
| spot_orb45_r002 | 30 | 6 | 3 | 3 | 6 | 3 | 3 | 50 % | +65.7 | +10.95 | -23.7 | +2.19 | -23.7 | +69.7 (6) |  |
| c20_9h | 33 | 32 | 15 | 17 | 201 | 96 | 105 | 48 % | +60.1 | +0.30 | -21.3 | +2.47 | -84.5 | -53.9 (171) |  |
| s01_ctl_sfut | 29 | 29 | 15 | 14 | 244 | 133 | 109 | 55 % | +56.0 | +0.23 | -14.6 | +1.52 | -35.7 | +34.1 (227) |  |
| t28_d46 | 37 | 36 | 22 | 14 | 221 | 87 | 134 | 39 % | +52.0 | +0.24 | -13.3 | +0.02 | -34.9 | +13.3 (175) |  |
| t28_bidpile | 37 | 36 | 23 | 13 | 210 | 87 | 123 | 41 % | +49.8 | +0.24 | -12.6 | +0.34 | -35.8 | -8.7 (167) |  |
| m2.0_s0.6 | 46 | 22 | 12 | 10 | 42 | 19 | 23 | 45 % | +49.8 | +1.19 | -17.0 | +1.35 | -36.0 | +37.4 (16) |  |
| t28_dur20 | 37 | 36 | 20 | 16 | 189 | 75 | 114 | 40 % | +47.8 | +0.25 | -12.6 | -0.45 | -27.5 | +6.9 (155) |  |
| fade_switch | 43 | 43 | 23 | 20 | 2021 | 1007 | 1012 | 50 % | +47.1 | +0.02 | -25.8 | +2.73 | -89.7 | +17.4 (1102) |  |
| fade60x | 26 | 3 | 1 | 2 | 3 | 2 | 1 | 67 % | +41.7 | +13.88 | -12.6 | +1.60 | -12.6 | +39.7 (3) |  |
| m1.5_s0.6 | 46 | 22 | 12 | 10 | 44 | 19 | 25 | 43 % | +38.4 | +0.87 | -17.0 | +1.20 | -43.1 | +37.4 (16) |  |
| rev_fbreak | 25 | 17 | 9 | 8 | 26 | 10 | 16 | 38 % | +26.3 | +1.01 | -14.0 | +1.02 | -25.5 | +18.2 (26) |  |
| p02_top1 | 29 | 25 | 17 | 8 | 493 | 237 | 256 | 48 % | +25.7 | +0.05 | -15.1 | +0.03 | -54.8 | -75.6 (493) |  |
| m2.0_s0.5_tvfast | 43 | 26 | 18 | 8 | 44 | 16 | 28 | 36 % | +25.6 | +0.58 | -15.9 | +0.50 | -9.8 | +4.0 (22) |  |
| gap3_s0.4_r002 | 30 | 3 | 1 | 2 | 5 | 2 | 3 | 40 % | +23.9 | +4.78 | -7.1 | +0.74 | -6.1 | +27.2 (3) |  |
| edge_gate_only | 38 | 32 | 19 | 13 | 92 | 47 | 45 | 51 % | +22.7 | +0.25 | -30.6 | +1.04 | -44.0 | +41.2 (67) |  |
| m1.5_s0.4_r002 | 30 | 8 | 4 | 4 | 15 | 7 | 8 | 47 % | +21.3 | +1.42 | -24.3 | +0.22 | -17.0 | +17.9 (13) |  |
| t28_core | 37 | 36 | 23 | 13 | 190 | 71 | 119 | 37 % | +19.1 | +0.10 | -13.3 | -1.24 | -29.9 | -13.9 (156) |  |
| summit_turn | 2 | 2 | 1 | 1 | 12 | 6 | 6 | 50 % | +16.9 | +1.41 | -14.2 | +6.57 | -20.4 | +6.2 (12) |  |
| m2.0_s0.5_d20 | 43 | 26 | 13 | 13 | 40 | 19 | 21 | 48 % | +16.7 | +0.42 | -48.9 | -0.42 | -38.8 | -13.0 (20) |  |
| spot_dual | 42 | 41 | 25 | 16 | 262 | 110 | 151 | 42 % | +16.7 | +0.06 | -30.6 | -0.23 | -56.5 | +57.1 (182) |  |
| gap3_s0.4_r003 | 30 | 8 | 5 | 3 | 10 | 3 | 7 | 30 % | +16.4 | +1.64 | -7.1 | +0.49 | -6.1 | +19.6 (7) |  |
| gap5_s0.4 | 46 | 11 | 7 | 4 | 19 | 7 | 10 | 37 % | +12.1 | +0.64 | -9.0 | +0.23 | -7.8 | +8.1 (6) | 2 |
| itm_vw | 12 | 3 | 2 | 1 | 21 | 12 | 9 | 57 % | +9.5 | +0.45 | -18.0 | +1.65 | -39.5 | +8.3 (21) |  |
| n01_release | 29 | 16 | 9 | 7 | 22 | 9 | 13 | 41 % | +9.2 | +0.42 | -8.0 | +0.30 | -8.0 | -7.3 (20) |  |
| noise_brk | 15 | 9 | 3 | 6 | 20 | 12 | 8 | 60 % | +8.3 | +0.41 | -15.7 | +1.03 | -31.7 | +5.4 (20) |  |
| m2.5_s0.5 | 46 | 27 | 16 | 11 | 54 | 23 | 31 | 43 % | +7.9 | +0.15 | -24.3 | +0.18 | -39.8 | +26.5 (22) |  |
| gap3_s0.4 | 46 | 13 | 8 | 5 | 27 | 8 | 17 | 30 % | +6.5 | +0.24 | -7.3 | +0.16 | -22.8 | +19.6 (7) | 2 |
| straddle_spike | 44 | 24 | 15 | 9 | 144 | 57 | 87 | 40 % | +3.6 | +0.03 | -33.3 | -2.92 | -49.4 | +58.8 (89) |  |
| spot_dc12_t12_first_r002 | 4 | 2 | 2 | 0 | 16 | 7 | 9 | 44 % | +2.1 | +0.13 | -11.7 | -0.72 | -2.8 |  |  |
| m2.5_s0.4 | 46 | 31 | 17 | 14 | 76 | 30 | 43 | 39 % | +1.8 | +0.02 | -24.3 | -0.28 | -31.8 | -14.1 (32) | 3 |
| fade3x | 26 | 6 | 3 | 3 | 11 | 4 | 7 | 36 % | -3.2 | -0.29 | -16.8 | -0.33 | -37.3 | -10.8 (11) |  |
| n02_relax | 29 | 29 | 15 | 14 | 484 | 267 | 216 | 55 % | -5.2 | -0.01 | -19.3 | -0.20 | -37.1 | -84.7 (395) |  |
| n06_lead | 29 | 23 | 13 | 10 | 82 | 32 | 50 | 39 % | -7.9 | -0.10 | -16.0 | -0.29 | -16.0 | -28.5 (76) |  |
| spot_dc12_t12_nolock | 43 | 42 | 28 | 14 | 886 | 303 | 581 | 34 % | -8.9 | -0.01 | -19.6 | -1.49 | -51.2 | -77.6 (518) |  |
| thr_hw | 26 | 6 | 5 | 1 | 92 | 51 | 41 | 55 % | -11.6 | -0.13 | -19.0 | -2.39 | -43.9 | -27.6 (92) |  |
| p02_ctl_mom | 29 | 29 | 15 | 14 | 824 | 393 | 430 | 48 % | -12.3 | -0.01 | -9.7 | -0.72 | -52.0 | -42.6 (732) |  |
| m2.0_s0.4 | 46 | 32 | 18 | 14 | 85 | 33 | 49 | 39 % | -12.6 | -0.15 | -24.3 | -0.53 | -40.3 | -17.5 (33) | 3 |
| m2.0_s0.5 | 46 | 27 | 16 | 11 | 63 | 24 | 38 | 38 % | -15.3 | -0.24 | -24.3 | -0.12 | -53.5 | +26.5 (22) | 1 |
| m2.0_s0.5_ivinterp | 44 | 27 | 16 | 11 | 63 | 24 | 38 | 38 % | -15.3 | -0.24 | -24.3 | -0.13 | -53.5 | +26.5 (22) | 1 |
| m1.5_s0.4 | 46 | 32 | 18 | 14 | 85 | 32 | 50 | 38 % | -16.9 | -0.20 | -24.3 | -0.58 | -42.8 | -17.5 (33) | 3 |
| m1.5_s0.4_r003 | 30 | 21 | 14 | 7 | 36 | 13 | 23 | 36 % | -17.9 | -0.50 | -24.3 | -1.08 | -17.0 | -16.1 (32) |  |
| m2.0_s0.5_bookexit | 46 | 27 | 17 | 10 | 64 | 26 | 36 | 41 % | -18.0 | -0.28 | -9.7 | -0.32 | -20.4 | +15.2 (22) | 1 |
| c20_9e | 33 | 32 | 16 | 16 | 228 | 118 | 109 | 52 % | -18.1 | -0.08 | -21.3 | +1.88 | -81.6 | -179.3 (195) |  |
| fade20 | 26 | 3 | 2 | 1 | 3 | 1 | 2 | 33 % | -18.8 | -6.26 | -10.2 | -0.72 | -10.2 | -17.3 (3) |  |
| m1.5_s0.5 | 46 | 27 | 16 | 11 | 64 | 24 | 39 | 38 % | -29.6 | -0.46 | -24.3 | -0.26 | -60.1 | +26.5 (22) | 1 |
| edge_breakout | 38 | 36 | 24 | 12 | 182 | 73 | 109 | 40 % | -31.3 | -0.17 | -14.5 | -1.50 | -29.7 | +37.0 (125) |  |
| n01_ctl_flow | 29 | 29 | 16 | 13 | 539 | 256 | 283 | 47 % | -35.5 | -0.07 | -23.6 | -2.82 | -27.7 | -47.4 (476) |  |
| s01_transmit | 29 | 29 | 16 | 13 | 402 | 188 | 212 | 47 % | -35.9 | -0.09 | -22.8 | -1.11 | -50.3 | -111.4 (371) |  |
| n01_absorb | 29 | 24 | 16 | 8 | 44 | 14 | 30 | 32 % | -40.6 | -0.92 | -17.4 | -1.50 | -17.4 | -52.9 (41) |  |
| ec_noise_brk | 7 | 5 | 3 | 2 | 12 | 4 | 8 | 33 % | -41.3 | -3.44 | -15.7 | -5.97 | -26.6 | -43.9 (12) |  |
| m2.0_s0.5_novol | 44 | 37 | 21 | 16 | 127 | 49 | 77 | 39 % | -54.1 | -0.43 | -24.3 | -1.15 | -52.8 | -6.5 (53) |  |
| s03_recruit | 29 | 29 | 17 | 12 | 2784 | 1133 | 1629 | 41 % | -59.2 | -0.02 | -20.2 | -3.42 | -42.3 | -568.6 (2512) |  |
| fade60 | 26 | 6 | 6 | 0 | 7 | 0 | 7 | 0 % | -62.9 | -8.99 | -13.7 | -2.40 | -13.7 | -62.8 (7) |  |
| futures_only | 44 | 44 | 23 | 21 | 485 | 191 | 278 | 39 % | -63.0 | -0.13 | -24.3 | -0.37 | -72.3 | +108.5 (207) | 15 |
| spot_dc12_t12_1130 | 43 | 42 | 28 | 14 | 803 | 269 | 532 | 33 % | -69.1 | -0.09 | -12.0 | -1.88 | -36.6 | -205.5 (452) |  |
| ch_break | 24 | 19 | 10 | 9 | 76 | 34 | 42 | 45 % | -97.0 | -1.28 | -18.4 | -3.89 | -48.9 | -100.9 (76) |  |
| t28_fwd | 37 | 36 | 22 | 14 | 259 | 107 | 152 | 41 % | -118.0 | -0.46 | -12.3 | -2.72 | -53.9 | -158.2 (209) |  |
| spot_dc12_t12_first | 42 | 41 | 27 | 14 | 1669 | 600 | 1066 | 36 % | -178.7 | -0.11 | -22.1 | -7.75 | -63.5 | +82.9 (1034) |  |
| spot_pb45 | 42 | 41 | 24 | 17 | 142 | 75 | 67 | 53 % | -179.7 | -1.27 | -62.5 | -3.41 | -89.0 | -69.3 (87) |  |
| random_entry | 44 | 44 | 26 | 18 | 246 | 91 | 154 | 37 % | -193.8 | -0.79 | -35.3 | -4.07 | -48.2 | -41.8 (141) | 1 |
| premium_momentum | 44 | 44 | 34 | 10 | 768 | 309 | 458 | 40 % | -197.9 | -0.26 | -47.6 | -2.41 | -90.2 | -163.1 (403) |  |
| thr_sis | 26 | 6 | 5 | 1 | 95 | 46 | 49 | 48 % | -205.4 | -2.16 | -17.0 | -8.79 | -60.3 | -211.0 (95) |  |
| spot_dc12_t12_first_r003 | 30 | 29 | 22 | 7 | 1117 | 393 | 723 | 35 % | -216.7 | -0.19 | -22.2 | -11.68 | -54.1 | +13.4 (1000) |  |
| n01_ctl_price_ind | 29 | 29 | 21 | 8 | 1727 | 780 | 947 | 45 % | -502.8 | -0.29 | -43.2 | -16.44 | -80.7 | -769.7 (1517) |  |
| n01_ctl_price | 29 | 29 | 22 | 7 | 1724 | 777 | 947 | 45 % | -518.7 | -0.30 | -43.2 | -16.79 | -80.7 | -786.6 (1514) |  |
| n06_ctl_breadth | 29 | 29 | 21 | 8 | 2100 | 1014 | 1085 | 48 % | -593.7 | -0.28 | -43.0 | -13.94 | -94.2 | -819.8 (1866) |  |

### 4b. Only the 30 sessions the live account traded (2026-11-09 to 2026-12-22) — ranked by fewest losing days, books on file for at least 20 of them

| book | sessions on file | sessions traded | losing days | winning days | trades | won | lost | won % | sum ret % | average % | worst trade | mean day % | worst day % | sum net % (trades) | quote-defect trades |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gap3_s0.4_r002 | 30 | 3 | 1 | 2 | 5 | 2 | 3 | 40 % | +23.9 | +4.78 | -7.1 | +0.74 | -6.1 | +27.2 (3) |  |
| fade60x | 26 | 3 | 1 | 2 | 3 | 2 | 1 | 67 % | +41.7 | +13.88 | -12.6 | +1.60 | -12.6 | +39.7 (3) |  |
| spot_pb45_r002 | 30 | 7 | 2 | 5 | 25 | 20 | 5 | 80 % | +92.5 | +3.70 | -62.5 | +1.87 | -54.4 | +58.7 (23) |  |
| fade20 | 26 | 3 | 2 | 1 | 3 | 1 | 2 | 33 % | -18.8 | -6.26 | -10.2 | -0.72 | -10.2 | -17.3 (3) |  |
| c20_9x_r002 | 30 | 7 | 3 | 4 | 114 | 51 | 63 | 45 % | +210.2 | +1.84 | -21.3 | +11.80 | -77.0 | +145.7 (102) |  |
| spot_orb45_r002 | 30 | 6 | 3 | 3 | 6 | 3 | 3 | 50 % | +65.7 | +10.95 | -23.7 | +2.19 | -23.7 | +69.7 (6) |  |
| fade3x | 26 | 6 | 3 | 3 | 11 | 4 | 7 | 36 % | -3.2 | -0.29 | -16.8 | -0.33 | -37.3 | -10.8 (11) |  |
| spot_dc12_t12_r002 | 30 | 14 | 4 | 10 | 137 | 53 | 83 | 39 % | +217.1 | +1.58 | -19.6 | +6.15 | -36.2 | +214.4 (130) |  |
| m1.5_s0.4_r002 | 30 | 8 | 4 | 4 | 15 | 7 | 8 | 47 % | +21.3 | +1.42 | -24.3 | +0.22 | -17.0 | +17.9 (13) |  |
| apex_edge | 30 | 24 | 5 | 19 | 72 | 40 | 32 | 56 % | +288.9 | +4.01 | -12.1 | +8.99 | -12.9 | +264.2 (66) |  |
| gap3_s0.4 | 30 | 8 | 5 | 3 | 10 | 3 | 7 | 30 % | +16.4 | +1.64 | -7.1 | +0.49 | -6.1 | +19.6 (7) |  |
| gap3_s0.4_r003 | 30 | 8 | 5 | 3 | 10 | 3 | 7 | 30 % | +16.4 | +1.64 | -7.1 | +0.49 | -6.1 | +19.6 (7) |  |
| gap5_s0.4 | 30 | 6 | 5 | 1 | 7 | 1 | 6 | 14 % | +1.8 | +0.25 | -7.1 | +0.00 | -4.8 | +8.1 (6) |  |
| thr_hw | 26 | 6 | 5 | 1 | 92 | 51 | 41 | 55 % | -11.6 | -0.13 | -19.0 | -2.39 | -43.9 | -27.6 (92) |  |
| thr_sis | 26 | 6 | 5 | 1 | 95 | 46 | 49 | 48 % | -205.4 | -2.16 | -17.0 | -8.79 | -60.3 | -211.0 (95) |  |
| fade60 | 26 | 6 | 6 | 0 | 7 | 0 | 7 | 0 % | -62.9 | -8.99 | -13.7 | -2.40 | -13.7 | -62.8 (7) |  |
| spot_orb45_r003 | 30 | 23 | 7 | 16 | 26 | 16 | 10 | 62 % | +100.1 | +3.85 | -50.6 | +3.28 | -59.6 | +195.2 (22) |  |
| m1.5_s0.6 | 30 | 12 | 7 | 5 | 18 | 8 | 10 | 44 % | +46.0 | +2.55 | -17.0 | +1.64 | -17.0 | +37.4 (16) |  |
| m2.0_s0.6 | 30 | 12 | 7 | 5 | 18 | 8 | 10 | 44 % | +46.0 | +2.55 | -17.0 | +1.64 | -17.0 | +37.4 (16) |  |
| m2.5_s0.6 | 30 | 12 | 7 | 5 | 18 | 8 | 10 | 44 % | +46.0 | +2.55 | -17.0 | +1.64 | -17.0 | +37.4 (16) |  |
| m2.0_s0.5_d20 | 30 | 17 | 8 | 9 | 23 | 11 | 12 | 48 % | +26.7 | +1.16 | -48.9 | -0.22 | -38.8 | -13.0 (20) |  |
| m2.0_s0.5_trend | 30 | 15 | 9 | 6 | 19 | 9 | 10 | 47 % | +60.5 | +3.18 | -17.0 | +2.36 | -17.0 | +62.0 (17) |  |
| n01_release | 29 | 16 | 9 | 7 | 22 | 9 | 13 | 41 % | +9.2 | +0.42 | -8.0 | +0.30 | -8.0 | -7.3 (20) |  |
| spot_orb45 | 30 | 27 | 10 | 17 | 30 | 17 | 13 | 57 % | +76.8 | +2.56 | -50.6 | +2.51 | -59.6 | +172.0 (26) |  |
| spot_orb45_r005 | 30 | 27 | 10 | 17 | 30 | 17 | 13 | 57 % | +76.8 | +2.56 | -50.6 | +2.51 | -59.6 | +172.0 (26) |  |
| straddle_spike | 30 | 15 | 10 | 5 | 102 | 42 | 60 | 41 % | +7.0 | +0.07 | -29.2 | -3.51 | -49.4 | +58.8 (89) |  |
| orbfade | 26 | 20 | 9 | 11 | 20 | 11 | 9 | 55 % | +67.8 | +3.39 | -10.8 | +2.61 | -10.9 | +64.6 (20) |  |
| rev_fbreak | 25 | 17 | 9 | 8 | 26 | 10 | 16 | 38 % | +26.3 | +1.01 | -14.0 | +1.02 | -25.5 | +18.2 (26) |  |
| c20_9x_r004 | 30 | 26 | 11 | 15 | 144 | 65 | 79 | 45 % | +208.2 | +1.45 | -21.3 | +11.83 | -77.0 | +143.8 (130) |  |
| m1.5_s0.5 | 30 | 17 | 11 | 6 | 26 | 11 | 15 | 42 % | +22.5 | +0.87 | -24.3 | +0.39 | -17.0 | +26.5 (22) |  |
| m2.0_s0.5 | 30 | 17 | 11 | 6 | 26 | 11 | 15 | 42 % | +22.5 | +0.87 | -24.3 | +0.39 | -17.0 | +26.5 (22) |  |
| m2.5_s0.5 | 30 | 17 | 11 | 6 | 26 | 11 | 15 | 42 % | +22.5 | +0.87 | -24.3 | +0.39 | -17.0 | +26.5 (22) |  |
| m2.0_s0.5_ivinterp | 30 | 17 | 11 | 6 | 26 | 11 | 15 | 42 % | +22.5 | +0.87 | -24.3 | +0.39 | -17.0 | +26.5 (22) |  |
| m2.0_s0.5_bookexit | 30 | 17 | 11 | 6 | 26 | 11 | 15 | 42 % | +9.2 | +0.35 | -9.7 | +0.30 | -9.7 | +15.2 (22) |  |
| s01_ctl_cash | 29 | 27 | 11 | 16 | 231 | 133 | 97 | 58 % | +115.1 | +0.50 | -20.2 | +3.36 | -15.2 | +104.8 (218) |  |
| edge_bracket_only | 30 | 29 | 12 | 17 | 201 | 87 | 114 | 43 % | +356.9 | +1.78 | -13.4 | +8.47 | -20.9 | +230.6 (187) |  |
| t28_fill | 30 | 29 | 12 | 17 | 423 | 179 | 242 | 42 % | +280.4 | +0.66 | -12.6 | +9.19 | -59.1 | +132.6 (395) |  |
| m2.0_s0.5_tvfast | 30 | 17 | 12 | 5 | 26 | 8 | 18 | 31 % | +15.9 | +0.61 | -15.9 | +0.34 | -8.5 | +4.0 (22) |  |
| ch_break | 24 | 19 | 10 | 9 | 76 | 34 | 42 | 45 % | -97.0 | -1.28 | -18.4 | -3.89 | -48.9 | -100.9 (76) |  |
| c20_9s | 30 | 29 | 13 | 16 | 171 | 76 | 95 | 44 % | +218.9 | +1.28 | -21.3 | +12.10 | -77.0 | +145.7 (151) |  |
| c20_9v | 30 | 29 | 13 | 16 | 185 | 82 | 103 | 44 % | +183.3 | +0.99 | -21.3 | +11.11 | -77.0 | +115.1 (164) |  |
| RAW | 30 | 29 | 13 | 16 | 183 | 81 | 102 | 44 % | +171.8 | +0.94 | -21.3 | +10.82 | -77.0 | +106.6 (162) |  |
| c20_9x | 30 | 29 | 13 | 16 | 183 | 81 | 102 | 44 % | +171.8 | +0.94 | -21.3 | +10.82 | -77.0 | +106.6 (162) |  |
| c20_9t | 30 | 29 | 13 | 16 | 194 | 106 | 87 | 55 % | +104.9 | +0.54 | -21.3 | +4.67 | -64.2 | -9.8 (171) |  |
| edge_gate_trail | 30 | 24 | 13 | 11 | 75 | 35 | 40 | 47 % | +96.2 | +1.28 | -12.1 | +3.80 | -17.0 | +88.0 (69) |  |
| c20_9h | 30 | 29 | 13 | 16 | 192 | 92 | 100 | 48 % | +10.2 | +0.05 | -21.3 | +0.57 | -84.5 | -53.9 (171) |  |
| m2.5_s0.4 | 30 | 20 | 13 | 7 | 36 | 13 | 23 | 36 % | -15.9 | -0.44 | -24.3 | -1.01 | -17.0 | -14.1 (32) |  |
| p05_adaptive | 29 | 29 | 13 | 16 | 1489 | 784 | 693 | 53 % | +251.5 | +0.17 | -10.3 | +8.21 | -31.7 | -29.2 (1445) |  |
| p02_clock | 29 | 29 | 13 | 16 | 1145 | 573 | 571 | 50 % | +133.1 | +0.12 | -12.8 | +2.96 | -52.6 | -133.6 (1129) |  |
| fx_c20_9y | 29 | 28 | 13 | 15 | 260 | 173 | 87 | 67 % | +131.6 | +0.51 | -22.0 | +3.72 | -69.3 | +67.9 (250) |  |
| n06_lead | 29 | 23 | 13 | 10 | 82 | 32 | 50 | 39 % | -7.9 | -0.10 | -16.0 | -0.29 | -16.0 | -28.5 (76) |  |
| pm_c20_9y | 26 | 25 | 12 | 13 | 127 | 57 | 70 | 45 % | +210.5 | +1.66 | -17.3 | +10.95 | -61.9 | +199.4 (127) |  |
| pgb_c20_9y | 26 | 25 | 12 | 13 | 149 | 68 | 81 | 46 % | +198.8 | +1.33 | -22.0 | +13.05 | -67.5 | +177.9 (149) |  |
| lw_c20_9y | 26 | 25 | 12 | 13 | 149 | 68 | 81 | 46 % | +191.8 | +1.29 | -22.0 | +12.83 | -67.5 | +171.4 (149) |  |
| rx_c20_9y | 28 | 27 | 13 | 14 | 156 | 69 | 87 | 44 % | +160.2 | +1.03 | -22.0 | +10.98 | -67.5 | +168.5 (150) |  |
| c20_9y | 30 | 29 | 14 | 15 | 170 | 75 | 95 | 44 % | +211.2 | +1.24 | -22.0 | +11.15 | -67.5 | +171.4 (149) |  |
| t28_tt8 | 30 | 29 | 14 | 15 | 185 | 84 | 101 | 45 % | +170.6 | +0.92 | -12.6 | +4.35 | -18.9 | +159.6 (173) |  |
| futures_only | 30 | 30 | 14 | 16 | 244 | 104 | 139 | 43 % | +41.6 | +0.17 | -24.3 | +0.47 | -31.3 | +108.5 (207) |  |
| edge_gate_only | 30 | 24 | 14 | 10 | 73 | 36 | 37 | 49 % | +39.0 | +0.53 | -30.6 | +2.07 | -44.0 | +41.2 (67) |  |
| m1.5_s0.4_r003 | 30 | 21 | 14 | 7 | 36 | 13 | 23 | 36 % | -17.9 | -0.50 | -24.3 | -1.08 | -17.0 | -16.1 (32) |  |
| m1.5_s0.4 | 30 | 21 | 14 | 7 | 37 | 13 | 24 | 35 % | -18.9 | -0.51 | -24.3 | -1.11 | -17.0 | -17.5 (33) |  |
| m2.0_s0.4 | 30 | 21 | 14 | 7 | 37 | 13 | 24 | 35 % | -18.9 | -0.51 | -24.3 | -1.11 | -17.0 | -17.5 (33) |  |
| c20_9e | 30 | 29 | 14 | 15 | 219 | 114 | 104 | 52 % | -68.0 | -0.31 | -21.3 | -0.08 | -81.6 | -179.3 (195) |  |
| fr_c20_9y | 29 | 28 | 14 | 14 | 158 | 65 | 93 | 41 % | +133.6 | +0.85 | -22.0 | +9.93 | -70.8 | +141.2 (149) |  |
| tp_c20_9y | 26 | 25 | 13 | 12 | 151 | 69 | 82 | 46 % | +179.2 | +1.19 | -22.0 | +12.60 | -67.5 | +155.4 (151) |  |
| t28_d46_fill | 30 | 29 | 15 | 14 | 421 | 172 | 249 | 41 % | +160.0 | +0.38 | -12.6 | +3.26 | -49.9 | +31.4 (392) |  |
| c20_8x | 30 | 29 | 15 | 14 | 198 | 79 | 119 | 40 % | +147.0 | +0.74 | -21.3 | +9.58 | -79.6 | -4.6 (170) |  |
| t28_ivfall | 30 | 26 | 15 | 11 | 135 | 56 | 79 | 41 % | +90.7 | +0.67 | -11.9 | +2.42 | -25.5 | +98.6 (129) |  |
| m2.0_s0.5_novol | 30 | 25 | 15 | 10 | 60 | 22 | 37 | 37 % | -17.4 | -0.29 | -24.3 | -1.01 | -30.8 | -6.5 (53) |  |
| s01_ctl_sfut | 29 | 29 | 15 | 14 | 244 | 133 | 109 | 55 % | +56.0 | +0.23 | -14.6 | +1.52 | -35.7 | +34.1 (227) |  |
| n02_relax | 29 | 29 | 15 | 14 | 484 | 267 | 216 | 55 % | -5.2 | -0.01 | -19.3 | -0.20 | -37.1 | -84.7 (395) |  |
| p02_ctl_mom | 29 | 29 | 15 | 14 | 824 | 393 | 430 | 48 % | -12.3 | -0.01 | -9.7 | -0.72 | -52.0 | -42.6 (732) |  |
| sq_expand | 25 | 23 | 13 | 10 | 58 | 27 | 31 | 47 % | +171.1 | +2.95 | -17.3 | +7.68 | -39.1 | +154.0 (58) |  |
| fade_switch_r002 | 30 | 30 | 16 | 14 | 976 | 489 | 486 | 50 % | +240.6 | +0.25 | -25.8 | +9.04 | -80.5 | +124.9 (804) |  |
| fade_switch | 30 | 30 | 16 | 14 | 1319 | 653 | 665 | 50 % | +136.9 | +0.10 | -25.8 | +4.24 | -80.5 | +17.4 (1102) |  |
| t28_core_fill | 30 | 29 | 16 | 13 | 417 | 166 | 251 | 40 % | +88.8 | +0.21 | -12.6 | +0.03 | -52.7 | -22.3 (390) |  |
| random_entry | 30 | 30 | 16 | 14 | 166 | 66 | 100 | 40 % | -15.7 | -0.09 | -35.3 | -0.42 | -48.2 | -41.8 (141) |  |
| n02_ctl_mr | 29 | 29 | 16 | 13 | 1930 | 929 | 999 | 48 % | +222.2 | +0.12 | -24.5 | +5.11 | -41.3 | -82.1 (1686) |  |
| n01_ctl_flow | 29 | 29 | 16 | 13 | 539 | 256 | 283 | 47 % | -35.5 | -0.07 | -23.6 | -2.82 | -27.7 | -47.4 (476) |  |
| s01_transmit | 29 | 29 | 16 | 13 | 402 | 188 | 212 | 47 % | -35.9 | -0.09 | -22.8 | -1.11 | -50.3 | -111.4 (371) |  |
| n01_absorb | 29 | 24 | 16 | 8 | 44 | 14 | 30 | 32 % | -40.6 | -0.92 | -17.4 | -1.50 | -17.4 | -52.9 (41) |  |
| lvl_trail_be | 30 | 29 | 17 | 12 | 200 | 83 | 117 | 42 % | +150.1 | +0.75 | -12.0 | +3.84 | -32.5 | +124.1 (187) |  |
| lvl_trail_rx_be | 30 | 29 | 17 | 12 | 183 | 78 | 105 | 43 % | +131.3 | +0.72 | -12.6 | +2.75 | -17.5 | +111.0 (170) |  |
| t28_mh15 | 30 | 29 | 17 | 12 | 190 | 79 | 111 | 42 % | +129.7 | +0.68 | -12.6 | +2.35 | -16.6 | +85.5 (176) |  |
| lvl_trail_rx_c10 | 30 | 29 | 17 | 12 | 184 | 77 | 107 | 42 % | +114.8 | +0.62 | -11.9 | +2.53 | -26.2 | +87.7 (171) |  |
| t28_dur20 | 30 | 29 | 17 | 12 | 165 | 65 | 100 | 39 % | +32.2 | +0.19 | -12.6 | -0.90 | -27.5 | +6.9 (155) |  |
| spot_pb45 | 30 | 29 | 17 | 12 | 96 | 53 | 43 | 55 % | -27.2 | -0.28 | -62.5 | -1.70 | -54.4 | -69.3 (87) |  |
| st15_c20_9y | 26 | 25 | 15 | 10 | 154 | 69 | 85 | 45 % | +145.0 | +0.94 | -22.0 | +11.33 | -67.5 | +124.4 (154) |  |
| p02_top1 | 29 | 25 | 17 | 8 | 493 | 237 | 256 | 48 % | +25.7 | +0.05 | -15.1 | +0.03 | -54.8 | -75.6 (493) |  |
| s03_recruit | 29 | 29 | 17 | 12 | 2784 | 1133 | 1629 | 41 % | -59.2 | -0.02 | -20.2 | -3.42 | -42.3 | -568.6 (2512) |  |
| t28_nohigh | 30 | 29 | 18 | 11 | 176 | 72 | 104 | 41 % | +155.9 | +0.89 | -14.2 | +4.57 | -26.2 | +153.5 (164) |  |
| ts_c20_9y | 25 | 24 | 15 | 9 | 155 | 70 | 85 | 45 % | +136.1 | +0.88 | -22.0 | +11.68 | -67.5 | +111.2 (155) |  |
| t28_cheapK | 30 | 29 | 18 | 11 | 178 | 71 | 107 | 40 % | +100.2 | +0.56 | -13.0 | +1.90 | -26.2 | +113.4 (166) |  |
| spot_dual_rg | 30 | 29 | 18 | 11 | 189 | 78 | 110 | 41 % | +99.1 | +0.52 | -30.6 | +2.59 | -47.5 | +77.8 (178) |  |
| t28_ts | 30 | 29 | 18 | 11 | 189 | 76 | 113 | 40 % | +97.2 | +0.51 | -12.6 | +1.91 | -27.6 | +52.0 (175) |  |
| lvl_trail | 30 | 29 | 18 | 11 | 200 | 80 | 120 | 40 % | +96.7 | +0.48 | -12.0 | +2.27 | -35.1 | +70.4 (187) |  |
| t28_cheap | 30 | 27 | 18 | 9 | 162 | 66 | 96 | 41 % | +93.0 | +0.57 | -14.2 | +2.24 | -36.0 | +81.2 (152) |  |
| t28_gap_ts | 30 | 29 | 18 | 11 | 188 | 75 | 113 | 40 % | +84.9 | +0.45 | -12.6 | +1.42 | -27.6 | +52.0 (175) |  |
| t28_req | 30 | 27 | 18 | 9 | 173 | 70 | 103 | 40 % | +84.0 | +0.49 | -12.6 | +1.30 | -36.0 | +70.4 (163) |  |
| lvl_trail_rx | 30 | 29 | 18 | 11 | 183 | 75 | 108 | 41 % | +77.8 | +0.43 | -12.6 | +1.13 | -26.2 | +57.3 (170) |  |
| spot_dual | 30 | 29 | 18 | 11 | 194 | 79 | 114 | 41 % | +71.2 | +0.37 | -30.6 | +1.74 | -47.5 | +57.1 (182) |  |
| edge_breakout | 30 | 28 | 18 | 10 | 137 | 58 | 79 | 42 % | +46.4 | +0.34 | -14.5 | +1.02 | -28.2 | +37.0 (125) |  |
| t28_all | 30 | 29 | 18 | 11 | 423 | 157 | 265 | 37 % | +28.9 | +0.07 | -12.6 | -2.63 | -47.1 | -81.9 (396) |  |
| t28_d46 | 30 | 29 | 18 | 11 | 188 | 71 | 117 | 38 % | +28.5 | +0.15 | -13.3 | -0.79 | -34.9 | +13.3 (175) |  |
| t28_core | 30 | 29 | 18 | 11 | 165 | 60 | 105 | 36 % | +2.8 | +0.02 | -13.3 | -2.11 | -29.9 | -13.9 (156) |  |
| t28_fwd | 30 | 29 | 18 | 11 | 224 | 91 | 133 | 41 % | -98.5 | -0.44 | -12.3 | -2.82 | -53.9 | -158.2 (209) |  |
| spot_ft_prem10 | 30 | 29 | 19 | 10 | 876 | 432 | 444 | 49 % | +91.6 | +0.10 | -17.1 | -2.85 | -72.6 | +40.0 (826) |  |
| spot_dual_lvl | 30 | 29 | 19 | 10 | 195 | 83 | 112 | 43 % | +76.8 | +0.39 | -30.6 | +1.35 | -47.5 | +74.4 (182) |  |
| lvl_trail_re | 30 | 29 | 19 | 10 | 187 | 76 | 111 | 41 % | +61.4 | +0.33 | -12.6 | +0.55 | -26.2 | +39.0 (174) |  |
| t28_st20 | 30 | 29 | 19 | 10 | 182 | 76 | 106 | 42 % | +53.5 | +0.29 | -12.5 | +0.00 | -39.4 | +25.2 (170) |  |
| t28_gap | 30 | 29 | 19 | 10 | 186 | 75 | 111 | 40 % | +49.2 | +0.26 | -12.6 | +0.13 | -26.2 | +39.0 (174) |  |
| t28_bidpile | 30 | 29 | 19 | 10 | 179 | 71 | 108 | 40 % | +5.2 | +0.03 | -12.6 | -0.80 | -35.8 | -8.7 (167) |  |
| adv_expand | 21 | 21 | 14 | 7 | 308 | 145 | 163 | 47 % | +167.9 | +0.55 | -19.0 | -2.79 | -58.2 | +102.5 (308) |  |
| spot_dc12_t12 | 30 | 29 | 20 | 9 | 586 | 196 | 388 | 33 % | +60.9 | +0.10 | -19.6 | +0.61 | -36.2 | -0.4 (519) |  |
| spot_dc12_t12_nolock | 30 | 29 | 20 | 9 | 585 | 191 | 392 | 33 % | -18.2 | -0.03 | -19.6 | -2.72 | -51.2 | -77.6 (518) |  |
| spot_dc12_t12_1130 | 30 | 29 | 21 | 8 | 518 | 162 | 354 | 31 % | -159.9 | -0.31 | -12.0 | -5.87 | -36.6 | -205.5 (452) |  |
| n01_ctl_price_ind | 29 | 29 | 21 | 8 | 1727 | 780 | 947 | 45 % | -502.8 | -0.29 | -43.2 | -16.44 | -80.7 | -769.7 (1517) |  |
| n06_ctl_breadth | 29 | 29 | 21 | 8 | 2100 | 1014 | 1085 | 48 % | -593.7 | -0.28 | -43.0 | -13.94 | -94.2 | -819.8 (1866) |  |
| spot_dc12_t12_first | 30 | 29 | 22 | 7 | 1155 | 411 | 742 | 36 % | -188.8 | -0.16 | -22.1 | -10.84 | -50.8 | +82.9 (1034) |  |
| spot_dc12_t12_first_r003 | 30 | 29 | 22 | 7 | 1117 | 393 | 723 | 35 % | -216.7 | -0.19 | -22.2 | -11.68 | -54.1 | +13.4 (1000) |  |
| n01_ctl_price | 29 | 29 | 22 | 7 | 1724 | 777 | 947 | 45 % | -518.7 | -0.30 | -43.2 | -16.79 | -80.7 | -786.6 (1514) |  |
| premium_momentum | 30 | 30 | 23 | 7 | 450 | 184 | 265 | 41 % | +12.6 | +0.03 | -47.6 | -3.29 | -79.4 | -163.1 (403) |  |

### 4c. c20_9y and ts_c20_9y alone beside the live account, same days

| day | account trades | sum ret % | day % | c20_9y trades | sum ret % | day % | ts_c20_9y trades | sum ret % | day % | noise_brk trades | sum ret % | day % | spot_orb45 trades | sum ret % | day % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-09 | 12 | +73.19 | +59.66 | 12 | +51.30 | +30.88 | - |  |  | - |  |  | 0 | +0.00 | +0.00 |
| 2026-11-11 | 4 | +12.97 | +7.44 | 3 | -4.41 | -5.13 | - |  |  | - |  |  | 1 | +14.63 | +14.63 |
| 2026-11-12 | 3 | +4.85 | +3.68 | 3 | +4.49 | +3.97 | - |  |  | - |  |  | 1 | -37.06 | -37.06 |
| 2026-11-13 | 3 | -31.91 | -27.10 | 3 | -31.91 | -28.71 | - |  |  | - |  |  | 2 | -68.76 | -59.57 |
| 2026-11-16 | 1 | -14.93 | -14.07 | 1 | -14.93 | -14.93 | - |  |  | - |  |  | 1 | -12.01 | -12.01 |
| 2026-11-17 | 10 | +167.72 | +281.30 | 9 | +182.79 | +358.27 | 9 | +182.69 | +357.99 | - |  |  | 1 | +18.34 | +18.34 |
| 2026-11-18 | 6 | -26.92 | -22.24 | 6 | -26.92 | -24.69 | 6 | -21.36 | -20.25 | - |  |  | 1 | +7.04 | +7.04 |
| 2026-11-19 | 1 | +16.97 | +15.24 | 1 | +16.97 | +16.97 | 1 | +16.97 | +16.97 | - |  |  | 1 | +12.94 | +12.94 |
| 2026-11-20 | 4 | -37.65 | -31.55 | 3 | -23.52 | -21.79 | 3 | -23.52 | -21.79 | - |  |  | 1 | +23.88 | +23.88 |
| 2026-11-23 | 30 | -68.63 | -62.07 | 21 | -85.88 | -67.45 | 21 | -85.88 | -67.45 | - |  |  | 1 | +10.64 | +10.64 |
| 2026-11-25 | 10 | +8.55 | +2.86 | 5 | +11.76 | +10.24 | 6 | +26.64 | +26.54 | - |  |  | 2 | +10.63 | +2.51 |
| 2026-11-26 | 7 | -2.00 | -5.47 | 3 | +19.24 | +20.41 | 3 | +19.24 | +20.41 | - |  |  | 1 | +7.53 | +7.53 |
| 2026-11-27 | 5 | +22.75 | +20.49 | 1 | +15.45 | +15.45 | 1 | +15.45 | +15.45 | - |  |  | 1 | +17.64 | +17.64 |
| 2026-11-30 | 1 | +7.94 | +7.57 | 0 | +0.00 | +0.00 | 0 | +0.00 | +0.00 | - |  |  | 1 | +7.94 | +7.94 |
| 2026-12-01 | 1 | -20.22 | -19.46 | 16 | +130.80 | +131.26 | 17 | +140.10 | +151.06 | - |  |  | 1 | -20.22 | -20.22 |
| 2026-12-02 | 3 | -2.79 | -2.81 | 2 | +16.35 | +16.83 | 3 | -3.87 | -4.46 | 2 | +20.81 | +21.90 | 1 | +4.91 | +4.91 |
| 2026-12-03 | 2 | -16.25 | -15.06 | 1 | -6.42 | -6.42 | 2 | -16.25 | -15.81 | 0 | +0.00 | +0.00 | 0 | +0.00 | +0.00 |
| 2026-12-04 | 6 | +0.27 | -2.94 | 4 | -11.46 | -13.39 | 4 | -9.22 | -9.83 | 1 | +2.53 | +2.53 | 2 | +9.48 | +6.78 |
| 2026-12-07 | 4 | +5.43 | +3.01 | 2 | -29.16 | -27.04 | 2 | -3.34 | -3.36 | 0 | +0.00 | +0.00 | 1 | -10.84 | -10.84 |
| 2026-12-08 | 13 | +111.95 | +77.23 | 17 | +66.79 | +18.88 | 18 | +23.58 | -14.07 | 0 | +0.00 | +0.00 | 1 | +92.64 | +92.64 |
| 2026-12-09 | 9 | -7.75 | -7.72 | 3 | -22.74 | -21.07 | 5 | -13.39 | -13.31 | 3 | +2.69 | +1.72 | 1 | +2.96 | +2.95 |
| 2026-12-10 | 3 | -13.25 | -11.78 | 2 | +18.01 | +18.78 | 2 | +18.01 | +18.78 | 0 | +0.00 | +0.00 | 1 | -10.14 | -10.14 |
| 2026-12-11 | 6 | +22.55 | +19.10 | 3 | +55.71 | +46.81 | 3 | -13.72 | -13.27 | 3 | +4.04 | +1.90 | 1 | +15.85 | +15.85 |
| 2026-12-14 | 6 | -30.80 | -26.80 | 4 | -1.09 | -2.11 | 4 | -7.29 | -7.86 | 1 | -15.72 | -15.72 | 1 | -9.70 | -9.70 |
| 2026-12-15 | 15 | +5.30 | -18.94 | 19 | -34.97 | -44.79 | 19 | -17.94 | -38.35 | 0 | +0.00 | +0.00 | 0 | +0.00 | +0.00 |
| 2026-12-16 | 1 | +1.86 | +1.84 | 2 | +10.91 | +9.79 | 2 | +10.91 | +9.79 | 3 | -17.72 | -17.12 | 1 | -9.93 | -9.93 |
| 2026-12-17 | 5 | -45.60 | -37.02 | 3 | +2.88 | +2.50 | 3 | +0.44 | +0.25 | 3 | -35.78 | -31.74 | 1 | +8.49 | +8.49 |
| 2026-12-18 | 5 | +5.21 | +4.59 | 3 | +5.92 | +5.36 | 3 | -1.82 | -1.99 | 1 | +1.53 | +1.53 | 1 | +12.60 | +12.60 |
| 2026-12-21 | 3 | -14.71 | -14.45 | 2 | -30.47 | -28.15 | 2 | -30.47 | -28.15 | 3 | +45.90 | +50.45 | 1 | -10.62 | -10.62 |
| 2026-12-22 | 6 | -36.72 | -34.41 | 16 | -74.26 | -66.09 | 16 | -69.87 | -65.20 | 0 | +0.00 | +0.00 | 1 | -12.03 | -12.03 |

|  | days on file | losing days | trades | sum ret % | mean day % | 1 lakh compounded (rule prices) |
|---|---|---|---|---|---|---|
| account | 30 | 17 | 185 | +97.4 | +5.00 | 31,781 |
| c20_9y | 30 | 14 | 170 | +211.2 | +11.15 | 50,314 |
| spot_orb45 | 30 | 10 | 30 | +76.8 | +2.51 | 90,535 |
| ts_c20_9y | 25 | 15 | 155 | +136.1 | +11.68 | 39,574 |
| noise_brk | 15 | 3 | 20 | +8.3 | +1.03 | 94,344 |

(A book's `day %` compounds its ret % figures; the account's uses its own capital in whole lots. noise_brk and spot_orb45 are shown because the account draws on them too.)

### 4d. The account's choosing: each pool book's own trades, split by whether the live account took them

A book trade counts as taken when the account entered the same contract from that book within 90 s. Only days on which the account took at least one trade from that book are counted (so the book was in the pool that day). Rule prices.

| book | days | its trades the account took | won | sum ret % | average % | its trades the account did NOT take | won | sum ret % | average % |
|---|---|---|---|---|---|---|---|---|---|
| adv_expand | 2 | 16 | 4 | -12.6 | -0.79 | 32 | 9 | -54.4 | -1.70 |
| apex_edge | 10 | 19 | 11 | +53.2 | +2.80 | 12 | 6 | +58.6 | +4.88 |
| c20_9s | 3 | 5 | 2 | -11.8 | -2.36 | 24 | 8 | -73.9 | -3.08 |
| c20_9t | 3 | 4 | 2 | -19.6 | -4.89 | 45 | 26 | +139.8 | +3.11 |
| c20_9v | 1 | 1 | 1 | +10.7 | +10.72 | 2 | 0 | -5.9 | -2.93 |
| c20_9y | 10 | 45 | 15 | +106.8 | +2.37 | 17 | 6 | -38.8 | -2.28 |
| noise_brk | 7 | 11 | 6 | -25.8 | -2.35 | 6 | 3 | +10.8 | +1.79 |
| spot_orb45 | 12 | 13 | 7 | +89.9 | +6.92 | 0 | 0 | +0.0 |  |
| spot_pb45 | 2 | 2 | 1 | -5.9 | -2.96 | 6 | 4 | +19.1 | +3.19 |
| t28_dur20 | 1 | 1 | 0 | -10.4 | -10.37 | 3 | 0 | -6.1 | -2.05 |
| t28_fill | 3 | 8 | 4 | +15.7 | +1.97 | 42 | 20 | +98.2 | +2.34 |
| t28_fwd | 2 | 7 | 3 | +7.6 | +1.09 | 19 | 8 | -8.3 | -0.44 |
| ts_c20_9y | 14 | 53 | 21 | -100.5 | -1.90 | 33 | 16 | -44.7 | -1.35 |

### 4e. Expiry day against other days

Live account trades by days to the contract's expiry:

| contract | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0. expiry day | 87 | 38 | 49 | 44 % | +232.6 | +2.67 | -22.0 | +92.6 | 7 | 4 / 3 | under 10 days |
| 1. one day before | 15 | 6 | 9 | 40 % | -47.1 | -3.14 | -15.7 | +19.6 | 5 | 2 / 3 | under 20 trades |
| 2. 2-4 days before | 30 | 15 | 15 | 50 % | -1.8 | -0.06 | -14.6 | +21.8 | 7 | 5 / 2 | under 10 days |
| 3. 5 or more days before | 53 | 18 | 35 | 34 % | -86.3 | -1.63 | -13.6 | +21.3 | 11 | 4 / 7 |  |

| live account | days | losing days | mean day % | median day % | 1 lakh compounded over those days alone | each day % |
|---|---|---|---|---|---|---|
| expiry days | 7 | 4 | +40.47 | -18.94 | 175,234 | 11-09 +60, 11-17 +281, 11-23 -62, 12-01 -19, 12-08 +77, 12-15 -19, 12-22 -34 |
| other days | 23 | 13 | -5.79 | -2.94 | 18,136 | 11-11 +7, 11-12 +4, 11-13 -27, 11-16 -14, 11-18 -22, 11-19 +15, 11-20 -32, 11-25 +3, 11-26 -5, 11-27 +20, 11-30 +8, 12-02 -3, 12-03 -15, 12-04 -3, 12-07 +3, 12-09 -8, 12-10 -12, 12-11 +19, 12-14 -27, 12-16 +2, 12-17 -37, 12-18 +5, 12-21 -14 |

The same split for single books' own records (every session on file):

| book / day | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| c20_9y / expiry day | 110 | 50 | 60 | 45 % | +236.6 | +2.15 | -22.0 | +93.0 | 7 | 4 / 3 | under 10 days |
| c20_9y / other days | 64 | 28 | 36 | 44 % | +55.3 | +0.86 | -15.6 | +71.3 | 24 | 12 / 12 |  |
| ts_c20_9y / expiry day | 100 | 46 | 54 | 46 % | +172.7 | +1.73 | -22.0 | +72.1 | 6 | 3 / 3 | under 10 days |
| ts_c20_9y / other days | 55 | 24 | 31 | 44 % | -36.6 | -0.67 | -15.6 | +25.5 | 18 | 7 / 11 |  |
| c20_9s / expiry day | 114 | 51 | 63 | 45 % | +210.2 | +1.84 | -21.3 | +93.0 | 7 | 4 / 3 | under 10 days |
| c20_9s / other days | 65 | 29 | 36 | 45 % | +61.4 | +0.94 | -18.2 | +71.3 | 25 | 13 / 12 |  |
| apex_edge / expiry day | 24 | 11 | 13 | 46 % | +87.5 | +3.64 | -12.1 | +21.9 | 7 | 5 / 2 | under 10 days |
| apex_edge / other days | 68 | 40 | 28 | 59 % | +249.6 | +3.67 | -11.9 | +21.4 | 25 | 20 / 5 |  |
| spot_orb45 / expiry day | 8 | 6 | 2 | 75 % | +127.2 | +15.90 | -20.2 | +92.6 | 7 | 5 / 2 | under 20 trades |
| spot_orb45 / other days | 36 | 23 | 13 | 64 % | +53.3 | +1.48 | -57.9 | +39.1 | 30 | 21 / 9 |  |
| noise_brk / other days | 20 | 12 | 8 | 60 % | +8.3 | +0.41 | -15.7 | +32.8 | 9 | 6 / 3 | under 10 days |
| spot_pb45 / expiry day | 33 | 23 | 10 | 70 % | -67.2 | -2.04 | -62.5 | +47.8 | 9 | 6 / 3 | under 10 days |
| spot_pb45 / other days | 109 | 52 | 57 | 48 % | -112.5 | -1.03 | -30.6 | +71.9 | 32 | 13 / 19 |  |
| t28_fill / expiry day | 122 | 48 | 74 | 39 % | +104.6 | +0.86 | -12.6 | +43.5 | 8 | 4 / 4 | under 10 days |
| t28_fill / other days | 423 | 186 | 234 | 44 % | +242.8 | +0.57 | -11.1 | +26.5 | 28 | 19 / 9 |  |
| edge_bracket_only / expiry day | 136 | 53 | 83 | 39 % | +188.6 | +1.39 | -13.4 | +28.4 | 8 | 6 / 2 | under 10 days |
| edge_bracket_only / other days | 104 | 50 | 54 | 48 % | +162.9 | +1.57 | -11.9 | +22.1 | 29 | 15 / 14 |  |
| adv_expand / expiry day | 113 | 51 | 62 | 45 % | +311.8 | +2.76 | -19.0 | +161.2 | 5 | 3 / 2 | under 10 days |
| adv_expand / other days | 195 | 94 | 101 | 48 % | -143.9 | -0.74 | -17.7 | +73.1 | 16 | 4 / 12 |  |

## 5. Refusals — did each rule save or cost money live?

Each `rule_block` in the live account's journal is one signal turned away (repeats of the same book, contract and rule within 2 minutes are counted once). Where the source book took that signal in its OWN shadow book (same contract, entry within 90 s of the refusal), the book's own result says what the refusal avoided or gave up. A refusal 'saved' when the refused trades lost on balance. Rule prices. This cannot show what the account would have missed while holding the refused trade.

| rule (numbers replaced by N) | signals refused | days | book took it itself | of those won | lost | sum ret % of refused trades | average % | live verdict | seen |
|---|---|---|---|---|---|---|---|---|---|
| regime: same side after the leader's losing trade | 25 | 7 | 25 | 11 | 14 | -103.5 | -4.14 | saved | 12-02 to 12-22 |
| regime: quant veto (daily max drawdown circuit breaker: capital N <= N%) | 6 | 1 | 6 | 1 | 5 | -43.4 | -7.24 | saved (under 10 matched) | 11-23 to 11-23 |
| regime: quant veto (momentum climax exhaustion) | 5 | 3 | 5 | 1 | 4 | -29.6 | -5.93 | saved (under 10 matched) | 11-23 to 11-26 |
| summit: Leader lost twice running, every book rests N min | 2 | 1 | 2 | 0 | 2 | -23.4 | -11.71 | saved (under 10 matched) | 12-22 to 12-22 |
| summit: other books' side trades of the last hour already won (N of N) | 2 | 1 | 2 | 0 | 2 | -19.6 | -9.79 | saved (under 10 matched) | 12-16 to 12-16 |
| regime: normal session trades tN duo only | 2 | 1 | 2 | 0 | 2 | -12.0 | -6.01 | saved (under 10 matched) | 11-25 to 11-25 |
| summit: N other books' side trades lost in the last N min | 4 | 1 | 4 | 1 | 3 | -10.9 | -2.72 | saved (under 10 matched) | 12-22 to 12-22 |
| RN: counter-expansion trap veto (breadth_dir=N < N and fmvN=N < N) | 6 | 1 | 6 | 1 | 5 | -7.1 | -1.19 | saved (under 10 matched) | 11-25 to 11-25 |
| regime: expiry session excludes tN pullback duo | 4 | 1 | 4 | 1 | 3 | -6.3 | -1.57 | saved (under 10 matched) | 11-23 to 11-23 |
| regime: quant veto (falling knife: domino z N < N) | 9 | 5 | 9 | 3 | 6 | -4.1 | -0.46 | saved (under 10 matched) | 12-04 to 12-22 |
| summit: Leader call in the top tenth of the day's range (N) | 1 | 1 | 1 | 0 | 1 | -3.1 | -3.05 | saved (under 10 matched) | 12-17 to 12-17 |
| account rule: |delta| N is under N (at or in the money only) | 11 | 1 | 11 | 3 | 8 | -1.2 | -0.11 | saved | 11-25 to 11-25 |
| summit: noise_brk lost twice running, every book rests N min | 3 | 1 | 3 | 1 | 2 | +0.6 | +0.20 | cost (under 10 matched) | 12-17 to 12-17 |
| regime: quant veto (chop noise sieve: ERN N < N for breakout adv_expand) | 1 | 1 | 1 | 1 | 0 | +2.0 | +2.03 | cost (under 10 matched) | 11-25 to 11-25 |
| summit: the Leader takes no put from N:N | 1 | 1 | 1 | 1 | 0 | +5.9 | +5.87 | cost (under 10 matched) | 12-22 to 12-22 |
| regime: normal session trades apex_edge/tN_durN/tN_fill only | 1 | 1 | 1 | 1 | 0 | +7.5 | +7.53 | cost (under 10 matched) | 11-26 to 11-26 |
| summit: the filler trades only within N min after a losing Leader trade on that side | 13 | 5 | 13 | 7 | 6 | +8.6 | +0.66 | cost | 12-16 to 12-22 |
| summit: Pullback side after a N-point move against it in N min | 2 | 1 | 2 | 1 | 1 | +9.9 | +4.94 | cost (under 10 matched) | 12-18 to 12-18 |
| summit: the Leader's option volatility N is under N | 2 | 1 | 2 | 1 | 1 | +10.9 | +5.46 | cost (under 10 matched) | 12-16 to 12-16 |
| regime: quant veto (extreme adverse vwap dispersion: vwap_z N < N for side) | 5 | 2 | 5 | 3 | 2 | +13.3 | +2.65 | cost (under 10 matched) | 11-25 to 11-27 |
| regime: quant veto (trend runaway sieve: ERN N > N for pullback tN_fill) | 3 | 2 | 3 | 2 | 1 | +18.4 | +6.12 | cost (under 10 matched) | 11-25 to 11-26 |
| summit: Opening range side against the day's open (N points) | 2 | 2 | 2 | 2 | 0 | +21.1 | +10.54 | cost (under 10 matched) | 12-17 to 12-18 |
| summit: Breakout back into a contract at N, under the N the account last sold it at | 2 | 1 | 2 | 2 | 0 | +34.4 | +17.20 | cost (under 10 matched) | 12-21 to 12-21 |
| regime: expiry session trades cN pool only | 14 | 1 | 14 | 6 | 8 | +54.7 | +3.91 | cost | 11-23 to 11-23 |
| regime: quant veto (extreme regime stretch exhaustion) | 9 | 3 | 9 | 7 | 2 | +75.4 | +8.37 | cost (under 10 matched) | 11-23 to 11-26 |

By the book whose signal was refused:

| book | signals refused | matched | won | lost | sum ret % of refused trades | average % |
|---|---|---|---|---|---|---|
| ts_c20_9y | 29 | 29 | 13 | 16 | -89.8 | -3.10 |
| t28_fwd | 9 | 9 | 2 | 7 | -21.4 | -2.38 |
| c20_9y | 10 | 10 | 3 | 7 | -19.9 | -1.99 |
| apex_edge | 19 | 19 | 7 | 12 | +4.1 | +0.21 |
| noise_brk | 5 | 5 | 2 | 3 | +5.8 | +1.17 |
| spot_pb45 | 13 | 13 | 7 | 6 | +8.6 | +0.66 |
| spot_orb45 | 4 | 4 | 3 | 1 | +16.6 | +4.15 |
| adv_expand | 23 | 23 | 9 | 14 | +46.8 | +2.04 |
| t28_fill | 23 | 23 | 11 | 12 | +47.5 | +2.07 |

All refusals together: 135 signals refused, 135 matched to the book's own trade: 57 won, 78 lost, sum -1.7 %, average -0.01 % per refused trade. Refusals only exist from 23 Nov.

Every refusal with its matched trade is in `refusals.csv`.

### 5b. Signals the account passed up because it was already in a trade (`occupied`)

(`lost_priority` events are not counted: there the signal went to a higher-ranked book of the same account, so it was not passed up.)

| kind | signals | book took it itself | won | lost | sum ret % | average % |
|---|---|---|---|---|---|---|
| occupied | 99 | 99 | 42 | 57 | -28.4 | -0.29 |

## 6. Exits, holding time, time of day, order of trades (live account, rule prices, 23 Dec left out)

### 6a. By kind of exit

| exit kind | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stop | 44 | 0 | 44 | 0 % | -599.8 | -13.63 | -22.0 | -6.9 | 18 | 0 / 18 |  |
| trail | 63 | 17 | 46 | 27 % | -68.2 | -1.08 | -15.6 | +64.8 | 17 | 6 / 11 |  |
| stall / giveback | 14 | 4 | 10 | 29 % | +1.7 | +0.12 | -4.2 | +21.1 | 10 | 2 / 8 | under 20 trades |
| level (order book / day level) | 5 | 5 | 0 | 100 % | +31.1 | +6.21 | +1.9 | +15.8 | 5 | 5 / 0 | under 20 trades |
| target | 7 | 7 | 0 | 100 % | +218.9 | +31.27 | +10.0 | +63.4 | 5 | 5 / 0 | under 20 trades |
| clock | 14 | 12 | 2 | 86 % | +219.3 | +15.66 | -6.1 | +63.6 | 7 | 6 / 1 | under 20 trades |
| profit lock / break-even | 38 | 32 | 6 | 84 % | +294.5 | +7.75 | -2.1 | +92.6 | 17 | 16 / 1 |  |

| exact exit reason | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| COUNCIL SL | 27 | 0 | 27 | 0 % | -420.5 | -15.57 | -22.0 | -13.6 | 10 | 0 / 10 |  |
| COUNCIL FWD_TRAIL | 54 | 12 | 42 | 22 % | -192.3 | -3.56 | -15.6 | +31.2 | 16 | 5 / 11 |  |
| STOP | 17 | 0 | 17 | 0 % | -179.3 | -10.55 | -20.2 | -6.9 | 12 | 0 / 12 | under 20 trades |
| COUNCIL STALL | 12 | 3 | 9 | 25 % | -19.1 | -1.59 | -4.2 | +2.8 | 8 | 1 / 7 | under 20 trades |
| TRAIL | 5 | 1 | 4 | 20 % | -13.8 | -2.77 | -6.0 | +1.8 | 1 | 0 / 1 | under 20 trades |
| EARLY_CUSHION | 1 | 0 | 1 | 0 % | -0.3 | -0.29 | -0.3 | -0.3 | 1 | 0 / 1 | under 20 trades |
| COUNCIL BE | 2 | 1 | 1 | 50 % | -0.0 | -0.01 | -0.2 | +0.1 | 1 | 0 / 1 | under 20 trades |
| COUNCIL RENT_TRAIL | 2 | 2 | 0 | 100 % | +10.4 | +5.18 | +4.5 | +5.9 | 2 | 2 / 0 | under 20 trades |
| COUNCIL GIVEBACK | 1 | 1 | 0 | 100 % | +21.1 | +21.07 | +21.1 | +21.1 | 1 | 1 / 0 | under 20 trades |
| COUNCIL BE_LOCK | 18 | 13 | 5 | 72 % | +26.1 | +1.45 | -2.1 | +5.9 | 7 | 6 / 1 | under 20 trades |
| COUNCIL RAMP_LOCK | 2 | 2 | 0 | 100 % | +28.5 | +14.23 | +11.5 | +17.0 | 2 | 2 / 0 | under 20 trades |
| TIME | 9 | 7 | 2 | 78 % | +33.1 | +3.67 | -6.1 | +11.7 | 5 | 4 / 1 | under 20 trades |
| LOCK | 4 | 4 | 0 | 100 % | +35.2 | +8.80 | +5.5 | +16.0 | 3 | 3 / 0 | under 20 trades |
| COUNCIL STALL_LOCK | 8 | 8 | 0 | 100 % | +52.9 | +6.61 | +3.3 | +13.7 | 6 | 6 / 0 | under 20 trades |
| TARGET | 5 | 5 | 0 | 100 % | +92.4 | +18.49 | +10.0 | +21.3 | 4 | 4 / 0 | under 20 trades |
| COUNCIL TP | 2 | 2 | 0 | 100 % | +126.5 | +63.23 | +63.1 | +63.4 | 2 | 2 / 0 | under 20 trades |
| COUNCIL PREM_TRAIL | 2 | 2 | 0 | 100 % | +127.6 | +63.80 | +62.7 | +64.8 | 2 | 2 / 0 | under 20 trades |
| BOOK at <level> | 9 | 9 | 0 | 100 % | +182.8 | +20.32 | +1.9 | +92.6 | 8 | 8 / 0 | under 20 trades |
| COUNCIL TIME | 5 | 5 | 0 | 100 % | +186.2 | +37.24 | +18.4 | +63.6 | 2 | 2 / 0 | under 20 trades |

### 6b. Holding time

|  | trades | median minutes held | average minutes | shortest | longest |
|---|---|---|---|---|---|
| winners | 77 | 10.9 | 14.3 | 0.3 | 69.8 |
| losers | 108 | 5.1 | 9.3 | 0.5 | 52.4 |

| held for | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. under 2 min | 30 | 7 | 23 | 23 % | -226.8 | -7.56 | -22.0 | +21.8 | 8 | 1 / 7 | under 10 days |
| 2. 2-5 min | 40 | 11 | 29 | 28 % | -213.6 | -5.34 | -15.9 | +20.6 | 15 | 2 / 13 |  |
| 3. 5-10 min | 39 | 19 | 20 | 49 % | +98.8 | +2.53 | -16.6 | +64.8 | 17 | 10 / 7 |  |
| 4. 10-20 min | 45 | 23 | 22 | 51 % | +328.5 | +7.30 | -20.2 | +92.6 | 21 | 10 / 11 |  |
| 5. 20-40 min | 25 | 14 | 11 | 56 % | +98.2 | +3.93 | -14.9 | +63.6 | 16 | 8 / 8 |  |
| 6. over 40 min | 6 | 3 | 3 | 50 % | +12.2 | +2.03 | -14.6 | +17.0 | 6 | 3 / 3 | under 20 trades |

### 6c. Time of day (by entry time)

| entered | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. 09:15-09:45 | 20 | 13 | 7 | 65 % | +149.2 | +7.46 | -15.5 | +63.1 | 15 | 11 / 4 |  |
| 2. 09:45-11:00 | 53 | 19 | 34 | 36 % | -105.2 | -1.98 | -20.2 | +92.6 | 24 | 6 / 18 |  |
| 3. 11:00-13:00 | 63 | 24 | 39 | 38 % | +32.1 | +0.51 | -16.6 | +64.8 | 23 | 12 / 11 |  |
| 4. 13:00-15:00 | 49 | 21 | 28 | 43 % | +21.2 | +0.43 | -22.0 | +62.7 | 19 | 7 / 12 |  |

The same buckets for those source books' OWN shadow records on every session on file (bigger sample, but the books overlap heavily, so these are not independent trades): adv_expand, apex_edge, c20_9s, c20_9t, c20_9v, c20_9y, noise_brk, spot_orb45, spot_pb45, t28_dur20, t28_fill, t28_fwd, ts_c20_9y

| entered | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. 09:15-09:45 | 287 | 149 | 138 | 52 % | +902.7 | +3.15 | -27.5 | +71.9 | 39 | 20 / 19 |  |
| 2. 09:45-11:00 | 681 | 288 | 393 | 42 % | -710.2 | -1.04 | -50.6 | +120.5 | 42 | 15 / 27 |  |
| 3. 11:00-13:00 | 813 | 389 | 423 | 48 % | +1528.3 | +1.88 | -52.3 | +161.2 | 41 | 24 / 17 |  |
| 4. 13:00-15:00 | 750 | 347 | 401 | 46 % | +113.1 | +0.15 | -62.5 | +72.1 | 41 | 18 / 23 |  |
| 5. after 15:00 | 6 | 1 | 4 | 17 % | -0.9 | -0.16 | -0.7 | +0.5 | 4 | 1 / 2 | under 20 trades |

One book at a time (own shadow record, every session on file), so nothing is counted twice:

| book / entered | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| c20_9y / 1. 09:15-09:45 | 15 | 10 | 5 | 67 % | +151.5 | +10.10 | -16.6 | +48.8 | 9 | 7 / 2 | under 20 trades |
| c20_9y / 2. 09:45-11:00 | 48 | 17 | 31 | 35 % | -128.8 | -2.68 | -16.0 | +93.0 | 22 | 7 / 15 |  |
| c20_9y / 3. 11:00-13:00 | 57 | 28 | 29 | 49 % | +212.0 | +3.72 | -17.3 | +72.0 | 23 | 14 / 9 |  |
| c20_9y / 4. 13:00-15:00 | 54 | 23 | 31 | 43 % | +57.2 | +1.06 | -22.0 | +71.3 | 23 | 8 / 15 |  |
| ts_c20_9y / 1. 09:15-09:45 | 13 | 9 | 4 | 69 % | +192.7 | +14.82 | -16.6 | +67.1 | 8 | 7 / 1 | under 20 trades |
| ts_c20_9y / 2. 09:45-11:00 | 38 | 15 | 23 | 39 % | -112.0 | -2.95 | -15.9 | +59.1 | 17 | 6 / 11 |  |
| ts_c20_9y / 3. 11:00-13:00 | 52 | 24 | 28 | 46 % | +55.0 | +1.06 | -17.3 | +63.4 | 19 | 10 / 9 |  |
| ts_c20_9y / 4. 13:00-15:00 | 52 | 22 | 30 | 42 % | +0.3 | +0.01 | -22.0 | +72.1 | 20 | 7 / 13 |  |
| apex_edge / 1. 09:15-09:45 | 30 | 14 | 16 | 47 % | +96.7 | +3.22 | -10.9 | +21.9 | 23 | 13 / 10 |  |
| apex_edge / 2. 09:45-11:00 | 31 | 15 | 16 | 48 % | +54.5 | +1.76 | -11.9 | +20.7 | 24 | 13 / 11 |  |
| apex_edge / 3. 11:00-13:00 | 13 | 9 | 4 | 69 % | +74.3 | +5.72 | -9.4 | +20.8 | 10 | 7 / 3 | under 20 trades |
| apex_edge / 4. 13:00-15:00 | 18 | 13 | 5 | 72 % | +111.4 | +6.19 | -12.1 | +21.4 | 12 | 8 / 4 | under 20 trades |
| spot_orb45 / 2. 09:45-11:00 | 32 | 21 | 11 | 66 % | +162.3 | +5.07 | -50.6 | +92.6 | 31 | 21 / 10 |  |
| spot_orb45 / 3. 11:00-13:00 | 7 | 6 | 1 | 86 % | +95.8 | +13.68 | -9.9 | +39.1 | 7 | 6 / 1 | under 20 trades |
| spot_orb45 / 4. 13:00-15:00 | 5 | 2 | 3 | 40 % | -77.6 | -15.52 | -57.9 | +14.6 | 5 | 2 / 3 | under 20 trades |
| noise_brk / 1. 09:15-09:45 | 7 | 5 | 2 | 71 % | +8.9 | +1.27 | -13.6 | +11.5 | 5 | 4 / 1 | under 20 trades |
| noise_brk / 2. 09:45-11:00 | 6 | 2 | 4 | 33 % | -3.2 | -0.53 | -11.0 | +32.8 | 5 | 2 / 3 | under 20 trades |
| noise_brk / 3. 11:00-13:00 | 5 | 3 | 2 | 60 % | -16.1 | -3.21 | -15.7 | +10.7 | 5 | 3 / 2 | under 20 trades |
| noise_brk / 4. 13:00-15:00 | 2 | 2 | 0 | 100 % | +18.6 | +9.30 | +4.9 | +13.7 | 1 | 1 / 0 | under 20 trades |
| spot_pb45 / 1. 09:15-09:45 | 23 | 14 | 9 | 61 % | +85.5 | +3.72 | -27.5 | +71.9 | 20 | 11 / 9 |  |
| spot_pb45 / 2. 09:45-11:00 | 39 | 21 | 18 | 54 % | -72.4 | -1.86 | -48.3 | +22.8 | 31 | 17 / 14 |  |
| spot_pb45 / 3. 11:00-13:00 | 39 | 17 | 22 | 44 % | -126.9 | -3.25 | -52.3 | +47.8 | 26 | 11 / 15 |  |
| spot_pb45 / 4. 13:00-15:00 | 41 | 23 | 18 | 56 % | -65.9 | -1.61 | -62.5 | +25.3 | 28 | 15 / 13 |  |
| t28_fill / 1. 09:15-09:45 | 53 | 23 | 30 | 43 % | +24.9 | +0.47 | -10.9 | +20.7 | 31 | 17 / 14 |  |
| t28_fill / 2. 09:45-11:00 | 143 | 61 | 82 | 43 % | +23.9 | +0.17 | -11.2 | +18.2 | 35 | 19 / 16 |  |
| t28_fill / 3. 11:00-13:00 | 176 | 78 | 97 | 44 % | +302.5 | +1.72 | -11.5 | +43.5 | 35 | 25 / 10 |  |
| t28_fill / 4. 13:00-15:00 | 167 | 71 | 95 | 43 % | -3.0 | -0.02 | -12.6 | +33.6 | 34 | 19 / 15 |  |
| t28_fill / 5. after 15:00 | 6 | 1 | 4 | 17 % | -0.9 | -0.16 | -0.7 | +0.5 | 4 | 1 / 2 | under 20 trades |
| edge_bracket_only / 1. 09:15-09:45 | 31 | 15 | 16 | 48 % | +119.4 | +3.85 | -10.9 | +22.7 | 23 | 13 / 10 |  |
| edge_bracket_only / 2. 09:45-11:00 | 62 | 25 | 37 | 40 % | +30.5 | +0.49 | -12.2 | +24.0 | 33 | 14 / 19 |  |
| edge_bracket_only / 3. 11:00-13:00 | 74 | 36 | 38 | 49 % | +259.5 | +3.51 | -12.5 | +27.4 | 23 | 14 / 9 |  |
| edge_bracket_only / 4. 13:00-15:00 | 73 | 27 | 46 | 37 % | -57.8 | -0.79 | -13.4 | +28.4 | 26 | 13 / 13 |  |

Live account, expiry days and other days apart:

| day / entered | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| expiry day / 1. 09:15-09:45 | 8 | 4 | 4 | 50 % | +94.0 | +11.75 | -15.5 | +63.1 | 5 | 3 / 2 | under 20 trades |
| expiry day / 2. 09:45-11:00 | 24 | 8 | 16 | 33 % | -18.2 | -0.76 | -20.2 | +92.6 | 7 | 1 / 6 | under 10 days |
| expiry day / 3. 11:00-13:00 | 31 | 12 | 19 | 39 % | +86.4 | +2.79 | -16.6 | +64.8 | 6 | 3 / 3 | under 10 days |
| expiry day / 4. 13:00-15:00 | 24 | 14 | 10 | 58 % | +70.4 | +2.93 | -22.0 | +62.7 | 5 | 2 / 3 | under 10 days |
| other day / 1. 09:15-09:45 | 12 | 9 | 3 | 75 % | +55.2 | +4.60 | -13.6 | +20.8 | 10 | 8 / 2 | under 20 trades |
| other day / 2. 09:45-11:00 | 29 | 11 | 18 | 38 % | -87.0 | -3.00 | -15.6 | +21.8 | 17 | 5 / 12 |  |
| other day / 3. 11:00-13:00 | 32 | 12 | 20 | 38 % | -54.2 | -1.69 | -15.7 | +15.8 | 17 | 9 / 8 |  |
| other day / 4. 13:00-15:00 | 25 | 7 | 18 | 28 % | -49.2 | -1.97 | -12.7 | +21.3 | 14 | 5 / 9 |  |

### 6d. First trade of the day against later trades

| trade | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. first trade of the day | 30 | 17 | 13 | 57 % | +103.8 | +3.46 | -20.2 | +63.1 | 30 | 17 / 13 |  |
| 2. second | 25 | 8 | 17 | 32 % | -72.9 | -2.92 | -15.8 | +41.6 | 25 | 8 / 17 |  |
| 3. third | 24 | 6 | 18 | 25 % | +10.6 | +0.44 | -15.9 | +92.6 | 24 | 6 / 18 |  |
| 4. fourth to sixth | 48 | 19 | 29 | 40 % | -89.5 | -1.86 | -15.7 | +20.6 | 19 | 7 / 12 |  |
| 5. seventh onward | 58 | 27 | 31 | 47 % | +145.5 | +2.51 | -22.0 | +64.8 | 8 | 5 / 3 | under 10 days |

### 6e. The trade right after a loss against the trade right after a win (same day)

| trade | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0. first of the day (nothing before it) | 30 | 17 | 13 | 57 % | +103.8 | +3.46 | -20.2 | +63.1 | 30 | 17 / 13 |  |
| after a loss | 89 | 35 | 54 | 39 % | +21.2 | +0.24 | -22.0 | +92.6 | 24 | 10 / 14 |  |
| after a win | 66 | 25 | 41 | 38 % | -27.6 | -0.42 | -17.5 | +64.8 | 20 | 5 / 15 |  |

| trade | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0. first of the day (nothing before it) | 30 | 17 | 13 | 57 % | +103.8 | +3.46 | -20.2 | +63.1 | 30 | 17 / 13 |  |
| after a loss, other side | 58 | 21 | 37 | 36 % | +44.1 | +0.76 | -15.9 | +92.6 | 21 | 9 / 12 |  |
| after a loss, same side | 31 | 14 | 17 | 45 % | -22.9 | -0.74 | -22.0 | +31.2 | 18 | 9 / 9 |  |
| after a win, other side | 30 | 11 | 19 | 37 % | -35.1 | -1.17 | -15.6 | +34.0 | 15 | 5 / 10 |  |
| after a win, same side | 36 | 14 | 22 | 39 % | +7.5 | +0.21 | -17.5 | +64.8 | 15 | 5 / 10 |  |

After a loss, by how soon the next trade came:

| next trade came | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. within 5 min of the loss | 22 | 10 | 12 | 45 % | +30.9 | +1.41 | -22.0 | +63.6 | 8 | 3 / 5 | under 10 days |
| 2. 5-15 min | 29 | 12 | 17 | 41 % | +25.1 | +0.87 | -15.9 | +92.6 | 18 | 8 / 10 |  |
| 3. 15-60 min | 27 | 9 | 18 | 33 % | -9.8 | -0.36 | -15.8 | +63.4 | 16 | 6 / 10 |  |
| 4. over an hour | 11 | 4 | 7 | 36 % | -25.1 | -2.28 | -15.9 | +18.5 | 8 | 4 / 4 | under 20 trades |

### 6f. Second loss in a row and beyond (what a 'stop for the day' would have skipped)

| rule (hindsight count, not a test) | trades it would have skipped | of those won | lost | their sum ret % | days touched |
|---|---|---|---|---|---|
| stop for the day after 1 loss(es) in a row | 136 | 55 | 81 | +75.7 | 24 |
| stop for the day after 2 loss(es) in a row | 84 | 35 | 49 | +38.8 | 16 |
| stop for the day after 3 loss(es) in a row | 55 | 25 | 30 | +174.2 | 11 |

### 6g. Expiry day against other days; side

|  | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| expiry-day contract | 87 | 38 | 49 | 44 % | +232.6 | +2.67 | -22.0 | +92.6 | 7 | 4 / 3 | under 10 days |
| not expiry day | 98 | 39 | 59 | 40 % | -135.2 | -1.38 | -15.7 | +21.8 | 23 | 11 / 12 |  |

| side | trades | won | lost | won % | sum ret % | average % | worst | best | days | days up / down | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CE | 83 | 34 | 49 | 41 % | +55.3 | +0.67 | -17.5 | +92.6 | 27 | 11 / 16 |  |
| PE | 102 | 43 | 59 | 42 % | +42.1 | +0.41 | -22.0 | +63.6 | 27 | 14 / 13 |  |

### 6h. Size of wins and losses

|  | count | average % | median % | sum % |
|---|---|---|---|---|
| winning trades | 77 | +14.67 | +7.27 | +1129.5 |
| losing trades | 108 | -9.56 | -9.93 | -1032.1 |

The five largest wins sum to +347.6 % of the +97.4 % total; losses of -10 % or worse: 53 trades, sum -743.1 %.

Files beside this report: `ledger.py` (makes everything here), `live_account_trades.csv` (every live account trade), `refusals.csv`, `findings.md` (the hand-written part at the top).
