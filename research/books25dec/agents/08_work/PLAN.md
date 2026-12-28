# Agent 08 plan
## Part A, written 24 Dec evening before any look at paths. Description only, no rule.
Trades: Pullback (apex_edge) as main set; wider set = distinct entries of edge_bracket_only and apex_edge (same exits +20/-10/30 min).
1. For every apex_edge trade whose bid was +5 % or more over the buy and which lost: list second of the best bid, when Nifty made its own best, how much of
   Nifty's gain was gone when the premium was 3 and 5 points off its best, how fast, bid size against ask size, what ended it.
2. SAME-DIP MOMENT for everybody: first second, after the bid has been +5 % up, at which the bid is 5 points (of the buy price) under its best so far.
   At that second write the same facts for the losers and for the trades that recovered and won. Compare each fact by rank (0.50 = no use).
   Facts: Nifty points given back; share of Nifty's gain given back; Nifty back under the buy level; seconds since premium best; seconds since Nifty best;
   premium best not confirmed by Nifty best (or the other way); speed of the fall; bid/ask size; tries at the best price; minutes in trade; Nifty past the old
   extreme of the impulse or not; premium loss not explained by Nifty (volatility leaving).
## Part B: at most 5 rules, to be written here after Part A and before any money result.

## Part B, written after Part A, before any money result. Five rules, three settings each (15 settings).
Seen in Part A: at the same dip (5 points off the best) losers and winners look alike on nearly every fact; 46 of the 50 winners dipped too. Weak leans only: losers peak earlier
and faster, Nifty made less ground. So the rules look at what happens AROUND and AFTER the dip.
All rules: only after the bid has been +5 % up; sell at the bid 2 seconds after the sign; else the real exit stands. Money at the bid, less 0.30 charges.
R1 LOWER HIGH, LOWER LOW on Nifty: Nifty falls at least X points from its best, bounces at least half of that fall without a new best, then goes under the low of the fall. X = 6, 10, 15.
R2 FLASH: the best came after a rise of 7 % or more within 60 s, and no new best for S seconds. S = 20, 45, 90.
R3 PREMIUM FAILS AT THE SAME NIFTY: the bid (10-s average) is V points (of the buy) under what it was when Nifty last stood at this level on the way up to the best. V = 3, 5, 7.
R4 SELLERS' SIZE: average share of buyers in best-bid + best-ask size over the last 30 s under Q, while the bid is 2 or more points off its best. Q = 0.40, 0.33, 0.25.
R5 FUTURE GIVES UP FIRST: the future's lead over the index (in the trade's direction, 10-s average) is G points smaller than at the moment of the premium's best. G = 3, 5, 8.
Sets: apex_edge (99 trades); the other distinct trades with the same exits (edge_bracket_only). Odd days choose, even days judge, and the reverse (choice = biggest mean gain).
Comparison: the same number of sales in the same trades at a random armed second (2,000 draws). Two years: R1, R2, R3 on the rebuilt seconds (R3 rough there); R4, R5 cannot be
rebuilt. spot_pb45 (other exits) and the t28 family as extra checks, counted as distinct trades. PASS = gain above zero both ways odd/even, better than random sales in 95 %, and above zero on the two years.
Correction after the first two tables printed (rules unchanged): "random armed second" used the real length of the trade, which nobody knows at the time, so it flattered random
sales. New comparison: every armed trade draws its waiting time after +5 % from the rule's own waiting times (never-fired included), 2,000 draws. The old column is dropped.
Extra looks after the rules (descriptions, no new rule): d1.py counts ten signs in losers and winners; compares recorded spot_pb45 with recorded edge_bracket_only on the same entries.
