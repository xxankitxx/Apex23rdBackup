# Agent 18 plan, written before any result (25 Dec)
No new ideas: nine named rules, each at the ONE setting the researcher named. Written from the one-sentence descriptions and the engine code.
For each: own number on 30 sessions, sold/bought one second later, without best day and best two trades, odd/even/early, two years, control.
1 c20_9y: normal-day trade dropped when the arming breakout is >660 s old. Twice: (a) my replay of the arm on Nifty seconds, (b) live c20_9s against c20_9x (same rule, live).
2 c20_9y expiry days + fx_c20_9y normal days, buy-backs within 60 s of its own sale dropped. Control: c20_9y sold at random holds drawn from fx's holds.
3 futures_only with saved trend30 x side >= 20. Control: random drop, random_entry with the same field.
4 spot_ft_prem10 buys, +40/-20, one at a time. Two years: 12-minute first break, against the opposite side and random side at the same minute.
5 t28_gap trades: earliest of its own sale and (tt8) 30-s average premium trail from +8 % keeping 70 %, or (mh15) 15 minutes. Control: same rule on random_entry and on other books' buys. Two years: pullback rebuild.
6 ch_break with rent >= 1.5 as printed in its reason text, random drop. rev_fbreak with a 10-minute level: seconds and two years.
7 fade20 two years: 20-minute move >= 0.6 daily sigma, normal days, +20/-10/30 min; also opposite side, random, by year.
8 level sale, real prices against the same moved 15-85 points (100 draws), two years pullback and live lvl_trail entries.
9 t28_req test (+10 % after decay needs more points than the last 15-minute range) on t28_gap, random drop, two years.
Same-second test: live prices with buy and sale each one second later. Two-year costs 0.51 %. In one minute bar the stop counts first.
