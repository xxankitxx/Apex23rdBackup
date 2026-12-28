# Agent 05, plan. Written after describing the trades and reading 50 of them second by second, before any rule result.
What the reading showed: the retest entry says "came back and held" but buys the first second Nifty is within 2 points of the level, still coming down. The pullback buys the first second 50 % is given back. Straight losers are mostly these, and Nifty kept going. After an expiry entry nothing watches the level again.
Prices: bought at the ask one second after the decision, sold at the bid one second after the exit, 0.30 % charges. Rules are applied to the REAL trades of all nine books; moved purchases use the rebuilt exits for both old and new. A freed book is not given later trades (stated as a limit).
1 FAIR PRICE CHECK (missing in the code; cheapK computes it but only to choose a strike): refuse when the ask is dearer than the option's price 60 s ago plus what Nifty's move justifies. By 0.5 / 1 / 2 %.
2 TURN FIRST (pullbacks): buy only after Nifty has turned 3 / 6 / 10 points back our way from the pullback's low, while 50-78 % is still true at the low and the start of the move is not lost (max 10 min). A falling price has not finished falling.
3 HOLD FIRST (retests and fillers): the level must not be lost by 3 points for 5 / 15 / 30 s, and Nifty must be at or beyond it, before buying. That is what the log text claims.
4 DECAY CHECK (the live Pullback's gate, same signal): movement income / decay at least 0.35 / 0.5 / 0.7. The live book refuses these trades, t28 takes them.
5 SELL WHEN THE LEVEL IS LOST (retests, fillers) by 4 / 6 / 8 points: the reason for buying is gone.
6 BUY AGAIN (added) after a -10 % stop, same side, when Nifty is back at the first purchase's level within 10 / 20 / 30 min: many straight losers rose far soon after the sale.
7 NEVER-UP CUT: sell at -4 / -6 / -8 % if the trade was never 1 % up.
8 HELP FOR THE LIVE PAIR (added): apex_edge > orb_right > t28_gap / t28_req / t28_cheapK as one account.
Judging: day results, odd / even / early / two earlier years (1, 2, 4, 6, 7; normal days); drop the same number at random within the same kind of trade; same rule on random_entry (1, 4, 7).
