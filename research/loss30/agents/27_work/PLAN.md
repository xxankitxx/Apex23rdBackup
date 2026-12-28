# 27 Other ways to trade the same signals. Written 25 Dec 04:55, before any result.
Books: apex_edge, orb_right, c20_9y (main); five largest other families by trade count, one book each:
s03_recruit (list 13), n06_ctl_breadth (12), fade_switch (11), spot_dc12_t12 (03), t28_fill (05/06); spot_dual added because two-year signals exist.
Control book: random_entry; and for every book the same trades at random times (same day, side, length, distance from the money), 10 draws.
Buy at ask, sell at bid, EVERY leg, same second as the book. Charges = the engine's own formula (summit_entry.fees), every leg.
Money needed for one lot (estimate from general knowledge of NSE rules, not checked with a broker):
 bought option = premium. Any position with a sold leg = greatest possible loss + 2 % of contract value (exposure margin) and 4 % on expiry day.
 Kind version = greatest possible loss only. Rs 1 lakh each day, whole lots, all-in, as the owner wants.
Diagnosis first: split each loss into direction (half the change of call minus put), decay/volatility (half the change of call plus put), gap, charges.
Ideas (3 settings each)
A Deeper option (100/200/300 points further in): less decay and lower cost in % of price.
B Spread on the bought option (sell 100/200/300 further out): the sold leg pays part of the decay.
C Balanced spread (buy 100/150/200 in, sell the same distance out): decay of the two legs nearly cancels.
D Sell the other side as a limited-risk spread (sell at the money, buy 100/200/300 further out): collects decay. By put-call parity this is nearly the same thing as buying a deeper spread, so C and D should agree: a check on the prices.
E Fewer, longer, same option: keep 60 min / 120 min / to 15:00, ignore the book's sale, no new purchase meanwhile: costs paid once.
F E with the balanced 100 spread. G E with the 200-wide sold spread. H E with the 200-deeper option.
Judged on day result (all-in, whole lots, Rs 1 lakh) and Rs per lot. Controls: random book, random times, and the OLD trade with less money (same size of daily swings): a spread that only shrinks a loss is not an improvement.
Guards: quotes of deep options may trail Nifty, so everything is repeated 2 s and 5 s later. Missing legs are counted. Worst trade and worst day for all that sell.
HOLDS needs: change positive odd, even, early16, two years; own result above zero; survives without best day; beats controls.
