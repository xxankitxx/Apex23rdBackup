# Agent 04 plan, 25 Dec 2026. Written BEFORE any rule below was run.
Books: spot_dual, _rg, _lvl, lvl_trail, _re, _rx, _rx_c10, _rx_be, _be. Same buys: expiry day = 12-min break that ran 5 points and came back ("retest"); other days = 50 % pullback of a 60+ point move.
Already SEEN (so not independent): totals; quarter tables of price facts against result on the 30 sessions (expiry buys over 19 % above their 10-min average were worst, -3.6 %); about 28 worst trades second by second.
Not repeated: level sales, floors, trails, buy-back, expiry trail (shadow30/04); room, slow move, 5-min high, strikes (05); hold outside 15-60 s, day range, quiet (03);
 on Pullback: limits, waits for a turn, paid over own average, reclaim, 61.8 %, 80 % sale (books25dec/01, live24dec/10).
Base: lvl_trail's own buys (family buys where it did not run yet), lvl_trail's sales rebuilt second by second (LT), and spot_dual_rg's sales (RG) as a second reading.
IDEAS, 3 settings each
1 HELD (expiry): the code says "came back and held" at the FIRST second Nifty is within 2 points of the level, while still falling. Wait until Nifty has turned up 2 / 4 / 6 points from its lowest since the touch (at most 120 s); drop the trade if the level is lost by 3 points (the code's own number). Reason: a hold needs a turn to be seen.
2 STRETCHED (expiry): refuse if the option costs 15 / 20 / 30 % more than its own last 10-minute average. Reason: these books have no price check; the 10 points of the break are already paid for. (Biased: I saw the quarters.)
3 STEADY STOP: the gain trail reads a 30-second average, the -10 % stop reads one single print. Let the stop read a 10 / 20 / 30 s average (a print at -20 % still sells at once). Reason: 22 Dec 13:46 was sold on a dip and was +38 % five minutes later.
4 STRADDLE DEAR: refuse if call + put of the strike cost 2 / 4 / 6 % more than their own 10-minute average. Reason: this removes direction and leaves only what buyers pay for movement.
5 NEW EXTREME (pullback): buy only if the move ended within 2 / 10 / 25 points of the day's high (call) or low (put). Reason: 17 Dec 12:37 was a 60-point swing inside a range, not a trend.
6 USED LEVEL (expiry): refuse a second buy the same day on the same side within 5 / 10 / 20 points of a level already bought. Reason: each test uses up the orders waiting there.
7 STOP BY THE OPTION'S OWN NOISE: stop = the larger of 10 % and 1.5 / 2 / 2.5 times its usual one-minute swing over the last 10 minutes. Reason: on expiry -10 % of a Rs 25 to 80 option is 4 to 10 Nifty points, one minute's wobble.
8 OVER FAIR: fit the option on Nifty over its last 5 minutes (straight line); refuse if the ask is 1 / 2 / 3 % over the fitted price. Reason: the plain meaning of "a little expensive": dearer than Nifty justifies this second.
CHECKS: odd, even days; 16 early days; two years (reads 3 and 7 unfairly: the rebuilt minute puts its low in one second); refusals against 4,000 random drops of as many trades of the same kind; 1, 3, 7 also on random_entry's buys. 24 settings: one at 5 % by luck is expected.
