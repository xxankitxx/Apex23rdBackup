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
