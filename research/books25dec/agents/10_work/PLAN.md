Agent 10, written 24 Dec 2026 BEFORE any result of the rules below (known: brief's averages, agents 03 and 13, the exit code).
Outcome: bought at the ask, sold at the bid one second after the exit second, less 0.30 %. Trades: every distinct entry of the c20 family (same contract within 10 s = one);
c20_9y's own entries shown apart. Expiry and other days always apart. Left out: held through 24 Dec 12:33:28-12:50:33 or 14:48:06-14:50:31.
QUESTIONS (no choice)
Q1 c20_9y and ts_c20_9y trades that were +5 % on the bid and lost: exit reason, best, sale, seconds from best to sale, what Nifty did, delay signal to sale.
Q2 live matched siblings (same contract, bought within 3 s): paired result by pair of books, split at 21 Nov when the locks were changed in code.
Q3 every sibling's exits run on every distinct entry (copy): lost, mean, odd/even sessions, distinct days, without the best 3; the same on random entries; the same on two years of minutes.
   Copies: core (stop 15 %, Nifty give-back 25/40, clock 15/90 min), 8x, y, ts, e (arm +5 points, 6 off the best), h (half of best from +15 %), t (60 % of best from +8 % when choppy), st15, pgb, v, old (y before 21 Nov).
   fx, fr, rx use a model: live matched pairs only.
RULES (5), each added on top of y's exits, sale only:
R1 stale best, expiry days: no new best bid for S s and best >= +8 %: floor 55 % of best (the normal-day lock, missing on expiry days). S 30/60/120.
R2 option refuses to follow: best bid >= +5 %, Nifty (5-s smooth) at a new best for the trade by d points over its level when the option peaked, while the bid is x % or more under its best: sell. d 1/3, x 2/5.
R3 the reason is gone: best bid >= +5 % and Nifty b points or more behind its level at the buy: sell. b 0/5/10.
R4 order book: best bid >= +5 %, bid still above entry, 10-s mean of bid size/(bid+ask size) at the top of the book <= q: sell. q 0.20/0.35.
R5 sell into a spike: bid up X % or more in 10 s and at least +5 % over entry: sell. X 8/12.
Setting chosen on odd sessions, judged on even, and the reverse; paired change against y per trade; losers turned, winners lost; same rule on random entries; two years for R1 to R3 (minutes; R4, R5 cannot be expressed).
Pass = better on both halves, on both record and two years, and better than on random entries.
Two-year bench, fixed before running: minutes turned into 60 pseudo-seconds (rising minute: open, low, high, close; falling: open, high, low, close; order swapped as a check). Same sale code as on the tape, cost 0.51 %.
Expiry signal as agent 03. Other days: Nifty close beyond the last 20 minutes and 40 points in 20 minutes arms; 50 to 75 % given back, then 5 points resumed, within 15 minutes; strike nearest to Nifty; 09:36 to 15:00. One position at a time under y's exits. Random: 4 minutes a signal, same day and side rule.
