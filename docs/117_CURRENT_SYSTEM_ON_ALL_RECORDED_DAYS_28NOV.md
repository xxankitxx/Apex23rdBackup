# Document 117 — The current system on every recorded day

**Date:** 28 November 2026. **System:** the live account's rule as it stands today (`conductor.regime_admit`, live
since 27 November): the account mirrors two books, the opening-range book `spot_orb45` and the pullback book
`apex_edge`, one position at a time, all-in whole lots, a fresh Rs 1,00,000 each day, with the rule's own vetoes.
Charges are not included.

## 1. Read this first

- **This is not an engine replay.** It is the account worked out from each day's recorded trades of the two books
  (`apex/conductor/account_sim`, the same code that mirrors the live account). On 27 November it reproduces the
  live account exactly: 5 trades, Rs 1,20,494.50.
- **It covers 24 of your 29 recorded days.** The opening-range book was first recorded on 23 October and the
  pullback book on 28 October. For 17, 18, 19, 21 and 22 October neither book left a trade to read, and on 23, 26
  and 27 October only the opening-range book did. Covering those days needs the engine re-run on the tapes.
- **These days are not a fair test of this system.** The two books and the vetoes were chosen on 26 and 27 November
  by looking at these same days. Section 4 shows how much that matters. Only 27 November was traded after the choice.
- **A recorded trade is what that day's code made.** The opening-range book did not have today's 20 % premium stop
  when most of its trades were recorded. Column B applies that stop from the per-second option prices. Other code
  differences cannot be corrected without a re-run.

## 2. The result

| | A: trades as recorded | B: with today's 20 % stop on opening-range trades |
|---|---:|---:|
| Days | 24 | 24 |
| Trades | 67 | 70 |
| Won / lost | 47 / 20 | 49 / 21 |
| Days up / down / flat | 17 / 6 / 1 | 18 / 5 / 1 |
| Sum of day results | +311.7 % | +381.9 % |
| Mean day / median day | +13.0 % / +17.9 % | +15.9 % / +17.9 % |
| Best day / worst day | +74.4 % / −43.2 % | +74.4 % / −20.4 % |
| Rupees, all days | +3,11,727 | +3,81,914 |
| Mean trade / median trade | +5.2 % / +7.5 % | +6.1 % / +7.5 % |

By book, inside the account (version A): pullback book 43 trades, 28 won, 15 lost, +4.9 % a trade, worst −10.9 %,
Rs +1,97,057. Opening-range book 24 trades, 19 won, 5 lost, +5.8 % a trade, worst −57.9 %, Rs +1,14,670.

Where the 67 trades of version A finished: 15 at +20 % or better, 16 between +10 and +20 %, 16 between 0 and +10 %,
3 between 0 and −8 %, 17 at −8 % or worse.

By period (version A): 23 October to 12 November, 14 days, +75.2 % summed, 9 up and 4 down, worst −43.2 %.
13 to 27 November, 10 days, +236.5 % summed, 8 up and 2 down, worst −11.9 %. Three quarters of the total came from
the last ten days, and half of that from two days (20 and 23 November, +74.4 % and +55.9 %).

## 3. Day by day

| Day | Books recorded | Trades | Won | Lost | Day % (A) | Day % (B) | Account end (A) Rs | What the live account did that day |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 2026-10-23 | ORB | 1 | 1 | 0 | +14.6 | +14.6 | 114,638 | no account yet |
| 2026-10-26 | ORB | 1 | 1 | 0 | +18.0 | +18.0 | 118,044 | no account yet |
| 2026-10-27 (expiry) | ORB | 2 | 2 | 0 | +26.3 | +26.3 | 126,318 | no account yet |
| 2026-10-28 | ORB + pullback | 7 | 4 | 3 | -0.1 | -0.1 | 99,857 | no account yet |
| 2026-10-29 | ORB + pullback | 3 | 2 | 1 | +9.2 | +9.2 | 109,204 | no account yet |
| 2026-10-30 | ORB + pullback | 4 | 1 | 3 | -31.5 | +7.8 | 68,465 | no account yet |
| 2026-11-02 | ORB + pullback | 3 | 2 | 1 | -43.2 | -10.3 | 56,808 | no account yet |
| 2026-11-03 (expiry) | ORB + pullback | 2 | 1 | 1 | -0.1 | -0.1 | 99,854 | no account yet |
| 2026-11-04 | ORB + pullback | 1 | 1 | 0 | +18.6 | +18.6 | 118,564 | no account yet |
| 2026-11-05 | ORB + pullback | 2 | 2 | 0 | +22.5 | +22.5 | 122,545 | no account yet |
| 2026-11-06 | ORB + pullback | 4 | 3 | 1 | +22.2 | +22.2 | 122,184 | no account yet |
| 2026-11-09 | ORB + pullback | 0 | 0 | 0 | +0.0 | +0.0 | 100,000 | +59.7 % in 12 trades (c20_9t, c20_9y) |
| 2026-11-11 | ORB + pullback | 3 | 3 | 0 | +17.8 | +17.8 | 117,804 | +7.4 % in 4 trades (c20_9s, c20_9y) |
| 2026-11-12 | ORB + pullback | 1 | 1 | 0 | +0.9 | +0.9 | 100,916 | +3.7 % in 3 trades (c20_9v, c20_9y) |
| 2026-11-13 | ORB + pullback | 2 | 1 | 1 | -1.3 | -3.8 | 98,720 | -27.1 % in 3 trades (c20_9y) |
| 2026-11-16 | ORB + pullback | 1 | 0 | 1 | -11.9 | -20.4 | 88,138 | -14.1 % in 1 trades (c20_9y) |
| 2026-11-17 (expiry) | ORB + pullback | 3 | 2 | 1 | +31.3 | +31.3 | 131,272 | +281.3 % in 10 trades (c20_9t, c20_9y) |
| 2026-11-18 | ORB + pullback | 5 | 3 | 2 | +7.4 | +7.4 | 107,374 | -22.2 % in 6 trades (c20_9y) |
| 2026-11-19 | ORB + pullback | 3 | 2 | 1 | +19.0 | +19.0 | 118,954 | +15.2 % in 1 trades (c20_9y) |
| 2026-11-20 | ORB + pullback | 3 | 3 | 0 | +74.4 | +74.4 | 174,373 | -31.5 % in 4 trades (c20_9s, c20_9y) |
| 2026-11-23 (expiry) | ORB + pullback | 3 | 3 | 0 | +55.9 | +55.9 | 155,916 | -62.1 % in 30 trades (adv_expand, c20_9s, c20_9t, c20_9y, t28_fill, t28_fwd) |
| 2026-11-25 | ORB + pullback | 3 | 2 | 1 | +21.8 | +30.9 | 121,814 | +2.9 % in 10 trades (adv_expand, t28_fill, t28_fwd) |
| 2026-11-26 | ORB + pullback | 5 | 3 | 2 | +19.5 | +19.5 | 119,471 | -5.5 % in 7 trades (apex_edge, t28_dur20, t28_fill) |
| 2026-11-27 | ORB + pullback | 5 | 4 | 1 | +20.5 | +20.5 | 120,494 | +20.5 % in 5 trades (apex_edge, spot_orb45) |

The last column is what the live account actually did, with whatever books it was running that day; it began on
9 November. Its figures are from the day's paper file.

The 20 % stop changed eight opening-range trades. It cut four large losers (−30.7, −57.9, −37.1, −50.6 % became
about −20 %), made three small losers larger (−18.2, −12.0, −23.7 % became −20 to −22 %), and turned one winner
into a loser (2 November 10:26, +6.8 % became −20.2 %, because the option was 20 % down before it recovered).

## 4. Why these figures flatter the system

**The books were picked on these days.** 64 books were recorded on at least 20 of the 22 days since 28 October.
Ranked by their own summed day results over those days, the pullback book is 4th (+263 %). The opening-range book
is 39th (+34 %). The median book made +95 %, and 42 of the 64 were positive: it was a kind stretch for most books.
A book chosen for being near the top of a list will show a good past on that list whatever its future.

**The vetoes were fitted to these days.** The rule refused seven trades:

| Day | Book | Entry | What the trade did | Veto |
|---|---|---|---:|---|
| 9 Nov | pullback | 09:44 | −10.6 % | falling knife: z −1.77 under −1.50 |
| 12 Nov | opening range | 10:00 | −37.1 % | overextension: 5.26 over 3.50 |
| 13 Nov | pullback | 09:30 | −9.6 % | falling knife: z −1.89 |
| 23 Nov | pullback | 09:37 | −9.9 % | falling knife: z −1.55 |
| 25 Nov | pullback | 09:38 | −0.1 % | falling knife: z −3.25 |
| 25 Nov | pullback | 12:16 | +19.9 % | adverse VWAP: −2.07 under −2.0 |
| 27 Nov | pullback | 13:49 | +11.1 % | adverse VWAP: −2.24 under −2.0 |

A line at −1.50 that removes losers at −1.55, −1.77 and −1.89 was drawn after seeing them. The vetoes also cost two
winners. Net, they removed −36.3 % of trade results from this record, and none of that is evidence they will do so
again. On older days the pullback book's trades do not carry the trigger photograph, so the VWAP vetoes could not
be applied there at all.

**What an honest expectation looks like.** Document 116 ran the pullback book's entry and bracket on the year
before the recording: +0.73 % a trade before charges, about half the days up. In this record the same book made
+4.9 % a trade. The 14 November four-year test found the same about the older pullback books: this window was their
best quarter of 17. I would plan on the year's figure, not on this table.

## 4a. Corrections after the 29 November review

A review of this report and its script found three things the text above does not say. The headline numbers
themselves match the stored output.

1. **Most of version B's lead over version A is not the stop.** B is 70.2 points ahead. Three trades that A never
   had account for it: an opening-range call on 30 October (+39.1 %), a pullback on 2 November (+20.1 %) and a
   pullback on 25 November (+6.2 %). They exist in B only because the earlier stop left the account free, and they
   assume the books would have made the same later entries after an earlier exit. That is untested. The stop itself
   is applied fairly (sold at the real bid one second after the mid first shows −20 %; fills −20.2 to −22.0 %), but
   two of the "four large losers cut" (12 November −37.1 %, 13 November −50.6 %) were never in the account in
   either version.
2. **On 12 of the 24 days no veto of any kind could be applied**, not only the VWAP ones. Trades before 9 November
   carry none of the fields the vetoes read, so the falling-knife veto (five of the seven refusals) could not fire
   on 23 October to 6 November either.
3. **The engine replay does not reproduce live fills.** On 27 November the replay bought the opening-range put at
   190.40 where live paid 193.35; that armed the lock 20 minutes earlier and the day ended near Rs 1,06,685 against
   Rs 1,20,494 live (docs/118 section 6). The overnight replay of every tape will therefore not line up with this
   report trade for trade, and neither is what live would have made.

## 5. Every trade (version A)

| Day | In → out | Book | Option | Paid → sold | Result % | Lots | Rs | Account after | Exit |
|---|---|---|---|---|---:|---:|---:|---:|---|
| 2026-10-23 | 10:00:05 → 10:07:48 | ORB | 22700 PE | 179.05 → 207.20 | +15.7 | 8 | +14,638 | 114,638 | BOOK at PDL 22555.1 |
| 2026-10-26 | 10:06:31 → 10:08:35 | ORB | 22650 CE | 178.05 → 212.75 | +19.5 | 8 | +18,044 | 118,044 | BOOK at 22700 22700.0 |
| 2026-10-27 | 10:00:35 → 10:01:25 | ORB | 22700 CE | 122.20 → 145.00 | +18.7 | 12 | +17,784 | 117,784 | BOOK at PDH 22794.9 |
| 2026-10-27 | 14:15:02 → 14:15:50 | ORB | 22700 PE | 67.60 → 72.65 | +7.5 | 26 | +8,534 | 126,318 | LOCK |
| 2026-10-28 | 09:43:28 → 09:47:25 | pullback | 22650 PE | 233.35 → 209.50 | -10.2 | 6 | -9,302 | 90,698 | STOP |
| 2026-10-28 | 10:06:35 → 10:21:51 | ORB | 22600 PE | 242.20 → 267.10 | +10.3 | 5 | +8,092 | 98,791 | BOOK at 22500 22500.0 |
| 2026-10-28 | 10:47:08 → 10:55:53 | pullback | 22600 PE | 235.05 → 213.10 | -9.3 | 6 | -8,560 | 90,230 | STOP |
| 2026-10-28 | 12:10:29 → 12:45:03 | ORB | 22600 CE | 219.80 → 251.05 | +14.2 | 6 | +12,188 | 102,418 | BOOK at 22700 22700.0 |
| 2026-10-28 | 13:18:32 → 13:25:14 | pullback | 22700 CE | 198.55 → 179.25 | -9.7 | 7 | -8,782 | 93,636 | STOP |
| 2026-10-28 | 13:30:01 → 14:00:01 | pullback | 22800 PE | 211.85 → 219.65 | +3.7 | 6 | +3,042 | 96,678 | TIME |
| 2026-10-28 | 14:27:27 → 14:57:27 | pullback | 22800 PE | 218.25 → 226.40 | +3.7 | 6 | +3,178 | 99,857 | TIME |
| 2026-10-29 | 10:02:56 → 10:17:29 | ORB | 22750 CE | 169.50 → 195.75 | +15.5 | 9 | +15,356 | 115,356 | BOOK at 22800 22800.0 |
| 2026-10-29 | 10:58:29 → 11:28:29 | pullback | 22800 CE | 178.75 → 180.90 | +1.2 | 9 | +1,258 | 116,614 | TIME |
| 2026-10-29 | 12:59:02 → 13:29:02 | pullback | 22900 PE | 173.20 → 161.80 | -6.6 | 10 | -7,410 | 109,204 | TIME |
| 2026-10-30 | 09:48:06 → 09:51:56 | pullback | 22900 CE | 167.50 → 202.25 | +20.7 | 9 | +20,329 | 120,329 | TARGET |
| 2026-10-30 | 09:57:12 → 10:07:54 | pullback | 22900 CE | 170.40 → 153.30 | -10.0 | 10 | -11,115 | 109,214 | STOP |
| 2026-10-30 | 10:16:34 → 11:13:21 | ORB | 22950 PE | 164.20 → 113.75 | -30.7 | 10 | -32,792 | 76,421 | STOP |
| 2026-10-30 | 14:16:13 → 14:23:43 | pullback | 23050 PE | 129.65 → 116.05 | -10.5 | 9 | -7,956 | 68,465 | STOP |
| 2026-11-02 | 09:25:07 → 09:40:05 | pullback | 23150 CE | 164.40 → 195.65 | +19.0 | 9 | +18,281 | 118,281 | TARGET |
| 2026-11-02 | 10:26:15 → 12:20:55 | ORB | 23250 CE | 133.75 → 142.90 | +6.8 | 13 | +7,732 | 126,013 | LOCK |
| 2026-11-02 | 13:13:13 → 15:00:00 | ORB | 23250 PE | 131.45 → 55.40 | -57.9 | 14 | -69,206 | 56,808 | TIME |
| 2026-11-03 | 09:28:11 → 09:40:13 | pullback | 23500 CE | 137.65 → 123.10 | -10.6 | 11 | -10,403 | 89,597 | STOP |
| 2026-11-03 | 10:00:31 → 10:36:22 | ORB | 23550 CE | 112.25 → 125.40 | +11.7 | 12 | +10,257 | 99,854 | LOCK |
| 2026-11-04 | 10:51:01 → 10:59:03 | pullback | 23900 PE | 201.05 → 241.85 | +20.3 | 7 | +18,564 | 118,564 | TARGET |
| 2026-11-05 | 10:06:48 → 10:36:48 | pullback | 24300 CE | 184.30 → 188.90 | +2.5 | 8 | +2,392 | 102,392 | TIME |
| 2026-11-05 | 12:36:39 → 13:32:24 | ORB | 24400 CE | 159.45 → 193.90 | +21.6 | 9 | +20,153 | 122,545 | BOOK at 24500 24500.0 |
| 2026-11-06 | 10:28:45 → 10:30:03 | ORB | 24600 CE | 195.25 → 218.10 | +11.7 | 7 | +10,397 | 110,397 | BOOK at 24700 24700.0 |
| 2026-11-06 | 10:36:17 → 10:45:05 | pullback | 24600 CE | 187.80 → 169.35 | -9.8 | 9 | -10,793 | 99,604 | STOP |
| 2026-11-06 | 11:12:06 → 11:42:06 | pullback | 24700 PE | 206.80 → 212.20 | +2.6 | 7 | +2,457 | 102,060 | TIME |
| 2026-11-06 | 14:09:00 → 14:30:58 | pullback | 24750 CE | 184.65 → 223.35 | +21.0 | 8 | +20,124 | 122,184 | TARGET |
| 2026-11-11 | 09:25:33 → 09:55:33 | pullback | 25300 CE | 270.15 → 275.00 | +1.8 | 5 | +1,576 | 101,576 | TIME |
| 2026-11-11 | 10:00:10 → 10:30:10 | pullback | 25350 CE | 248.10 → 256.00 | +3.2 | 6 | +3,081 | 104,657 | TIME |
| 2026-11-11 | 13:11:07 → 13:47:35 | ORB | 25350 PE | 276.55 → 317.00 | +14.6 | 5 | +13,146 | 117,804 | BOOK at 25200 25200.0 |
| 2026-11-12 | 10:10:21 → 10:40:21 | pullback | 25300 CE | 235.35 → 237.70 | +1.0 | 6 | +916 | 100,916 | TIME |
| 2026-11-13 | 10:19:25 → 10:45:28 | pullback | 25150 CE | 182.70 → 220.30 | +20.6 | 8 | +19,552 | 119,552 | TARGET |
| 2026-11-13 | 14:04:02 → 15:00:00 | ORB | 25150 PE | 176.50 → 144.45 | -18.2 | 10 | -20,832 | 98,720 | TIME |
| 2026-11-16 | 10:46:48 → 15:00:00 | ORB | 25300 PE | 152.00 → 133.75 | -12.0 | 10 | -11,862 | 88,138 | TIME |
| 2026-11-17 | 09:35:05 → 09:39:49 | pullback | 25400 PE | 113.25 → 102.20 | -9.8 | 13 | -9,337 | 90,663 | STOP |
| 2026-11-17 | 09:42:42 → 09:45:16 | pullback | 25250 CE | 108.45 → 132.25 | +21.9 | 12 | +18,564 | 109,227 | TARGET |
| 2026-11-17 | 09:50:42 → 10:17:12 | pullback | 25300 CE | 97.45 → 117.40 | +20.5 | 17 | +22,045 | 131,272 | TARGET |
| 2026-11-18 | 09:25:44 → 09:27:12 | pullback | 25300 CE | 205.15 → 182.80 | -10.9 | 7 | -10,169 | 89,831 | STOP |
| 2026-11-18 | 09:58:04 → 10:28:04 | pullback | 25350 PE | 202.45 → 220.05 | +8.7 | 6 | +6,864 | 96,695 | TIME |
| 2026-11-18 | 12:30:11 → 13:10:57 | ORB | 25250 PE | 196.00 → 209.80 | +7.0 | 7 | +6,279 | 102,974 | LOCK |
| 2026-11-18 | 13:16:55 → 13:46:55 | pullback | 25250 PE | 203.70 → 218.80 | +7.4 | 7 | +6,870 | 109,844 | TIME |
| 2026-11-18 | 14:37:34 → 15:00:00 | pullback | 25200 CE | 192.55 → 187.80 | -2.5 | 8 | -2,470 | 107,374 | TIME |
| 2026-11-19 | 09:36:40 → 09:40:22 | pullback | 25200 PE | 167.55 → 150.75 | -10.0 | 9 | -9,828 | 90,172 | STOP |
| 2026-11-19 | 10:00:02 → 10:01:37 | ORB | 25250 CE | 156.90 → 177.20 | +12.9 | 8 | +10,556 | 100,728 | BOOK at 25300 25300.0 |
| 2026-11-19 | 10:26:50 → 10:50:58 | pullback | 25200 CE | 175.15 → 210.20 | +20.0 | 8 | +18,226 | 118,954 | TARGET |
| 2026-11-20 | 09:26:19 → 09:35:16 | pullback | 25350 CE | 157.15 → 188.30 | +19.8 | 9 | +18,223 | 118,223 | TARGET |
| 2026-11-20 | 10:20:54 → 10:25:07 | pullback | 25400 CE | 159.55 → 191.10 | +19.8 | 11 | +22,558 | 140,781 | TARGET |
| 2026-11-20 | 10:37:47 → 11:55:57 | ORB | 25500 CE | 135.25 → 167.55 | +23.9 | 16 | +33,592 | 174,373 | BOOK at PDH 25595.2 |
| 2026-11-23 | 09:27:26 → 09:32:11 | pullback | 25850 PE | 206.85 → 247.95 | +19.9 | 7 | +18,700 | 118,700 | TARGET |
| 2026-11-23 | 09:59:42 → 10:07:32 | pullback | 25750 PE | 163.80 → 195.05 | +19.1 | 11 | +22,344 | 141,044 | TARGET |
| 2026-11-23 | 10:51:49 → 11:05:41 | ORB | 25650 PE | 134.40 → 148.70 | +10.6 | 16 | +14,872 | 155,916 | LOCK |
| 2026-11-25 | 09:25:43 → 09:33:05 | pullback | 25700 CE | 244.25 → 293.65 | +20.2 | 6 | +19,266 | 119,266 | TARGET |
| 2026-11-25 | 10:18:50 → 11:02:21 | ORB | 25750 CE | 264.75 → 355.55 | +34.3 | 6 | +35,412 | 154,678 | BOOK at 25900 25900.0 |
| 2026-11-25 | 13:06:53 → 15:00:00 | ORB | 25750 PE | 267.05 → 203.85 | -23.7 | 8 | -32,864 | 121,814 | TIME |
| 2026-11-26 | 09:30:32 → 09:42:19 | pullback | 25850 PE | 225.55 → 272.50 | +20.8 | 6 | +18,310 | 118,310 | TARGET |
| 2026-11-26 | 09:51:13 → 09:54:56 | pullback | 25850 PE | 235.40 → 211.95 | -10.0 | 7 | -10,670 | 107,641 | STOP |
| 2026-11-26 | 10:18:20 → 10:29:20 | ORB | 25850 CE | 217.95 → 234.35 | +7.5 | 7 | +7,462 | 115,103 | BOOK at 25900 25900.0 |
| 2026-11-26 | 11:54:14 → 12:24:14 | pullback | 26000 PE | 232.00 → 217.80 | -6.1 | 7 | -6,461 | 108,642 | TIME |
| 2026-11-26 | 13:19:19 → 13:49:19 | pullback | 25950 PE | 217.60 → 241.40 | +10.9 | 7 | +10,829 | 119,471 | TIME |
| 2026-11-27 | 09:33:51 → 10:03:51 | pullback | 25900 PE | 193.85 → 199.15 | +2.7 | 7 | +2,412 | 102,412 | TIME |
| 2026-11-27 | 10:25:17 → 10:58:46 | ORB | 25850 PE | 193.35 → 227.45 | +17.6 | 8 | +17,732 | 120,144 | BOOK at PDL 25734.0 |
| 2026-11-27 | 11:38:55 → 12:01:59 | pullback | 25750 PE | 182.80 → 165.60 | -9.4 | 10 | -11,180 | 108,964 | STOP |
| 2026-11-27 | 12:05:55 → 12:35:56 | pullback | 25650 CE | 178.45 → 178.65 | +0.1 | 9 | +117 | 109,080 | TIME |
| 2026-11-27 | 12:42:00 → 13:12:00 | pullback | 25750 PE | 187.95 → 209.90 | +11.7 | 8 | +11,414 | 120,494 | TIME |

## 6. What would make this a real test

- **The five uncovered days and the code differences** need the engine re-run on the tapes with today's code. The
  last such run (15-16 November, 124 books) took a night for 12 tapes, and a replay does not reproduce a live day to
  the trade. I have not started one; it needs your go-ahead.
- **A fair test needs days the choice has not seen.** Each session from 27 November on is one. Twenty of them would
  say more than any re-run of these.

## 7. Files

`research/first_passage/all_days.py` builds both versions and saves `out/all_days.json` (every trade, every refusal).
`all_days_report.py` prints the figures and tables above.
