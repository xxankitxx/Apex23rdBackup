# 14 plan (written before any result)
Money measure: real_net (bought at the ask, sold at the bid, less 0.30 % charges). "Before costs" = middle price to middle price (gross_mid) and the record's own ret.
Books: all non-account books with 60+ trades; distinct trades for pooled counts. Test-book trades held through the two 24 Dec faults left out.
Questions (no thresholds chosen)
Q1 trades a day, mid-to-mid result, spread, charges, result after costs.  Q2 result by number of the trade in the day (1,2,3,4-5,6-10,11-20,21+).
Q3 same side bought within 5/15/30 min after a losing trade's sale, against all the book's other trades, day-resampled range.
Q4 same contract bought again within 15 min dearer than its own last sale, against cheaper.
Q5 opposite side within 5/15 min of the last sale (flip), and call-put-call inside 30 min, split by Nifty's 30-min range before the buy.
Q6 audit: 60 s cool-down (paper.py, council), last-swing rule of the spot books, orb once a side, day stop -20 %, rev_fbreak 6 a day / 300 s, noise_brk etc., random schedule.
   Every violation is traced to the code. Restarts are looked at separately.
Comparison: the book's own day of trades (sides, gaps, holding times) is slid as a block to a random start the same day (wraps round), 20 times; same side,
 same distance of strike from Nifty. Q2-Q5 are then recomputed on these. Also the real random_entry book (250 trades).
Rule ideas, five at most, run in sequence (a refused trade is gone, so what follows changes):
R1 after a loss, no same-side buy for N min (5, 15, 30, 60).   R2 at most K trades a day (1, 2, 3, 5, 10, 20).
R3 no buy of a contract dearer than its own last sale within 15 / 30 min.   R4 after a loss, no opposite-side buy for N min (5, 15, 30).
R5 stop for the day after L losses in a row (2, 3, 5).
Judged on average per trade AND on total; odd days choose, even days judge, and the reverse; each compared with refusing the same number of the book's trades at random,
since a losing book always "gains" by trading less. Two-year bench: R1, R2, R5 on a 12-minute Nifty breakout (the spot_dc12 rule on minute bars) and on coin tosses.
Added after the first look at recorded days, before the two-year run: R4 (after a loss, no opposite side for 15 or 30 min) was the only rule better on both halves for several
Breakout books. Two-year test: 12-minute Nifty breakout on minute closes, swing rule, exits A = 12-point trail on closes, B = +10/-10 % of premium; all of R1, R2, R4, R5; coin-toss trades beside it.
