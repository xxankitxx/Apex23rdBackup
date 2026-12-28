# Agent 25 plan. Written 25 Dec after describing the moves (moves.py, all days) and the grid of readings on ODD days only (desc.py), before any rule result
Seen: 344 moves of +25 % in 30 min on the nearest contract in 30 sessions. At a random second 12 % of ordinary-day options and 56 % of expiry options go on to +25 % within 30 min,
so a big move is common; no single reading of the odd days separates its SIDE. Every "start" in the list is a low picked with hindsight.
What preceded them: (1) options cheap for the movement, near expiry; (2) many starts are the turn of the previous big move the other way; (3) uncaught ones: expiry after 13:00, slow afternoon grinds,
turns 30 to 60 points under the day's extreme, none of which is a fresh break.
Already rejected, so not repeated: opening-minute speed entry, range breaks (12, 30, 60 min, day), fades of a running move, opposite side after a failed break, fast spike giving back half, squeeze break, straddle spike,
buying back after a win/loss, agreement, indicators, VWAP, OI, order book, heavyweights, sister index, expiry break after 14:40.
EXIT, one for all, fixed: ordinary days -12 / +25 % / 30 min; expiry -20 / +50 % / 30 min; all out 15:15. Contract nearest to the money (26 points out to 160 in), 20 rupees or more.
| Rule | Reason | Settings |
|-|-|-|
| R1 TURN: day high 10 to 60 min old, Nifty 0.12 to 0.35 % under it, buy the call when it has recovered part of the dip but NOT broken out (mirror for puts), once per extreme | stops lie past the extreme; buying before the break is cheaper than on it | recovered 33 / 50 / 67 % |
| R2 PIN: expiry day, Nifty within 20 points of one 50-strike for 20 min, then leaves it; buy that side | option sellers at that strike must hedge fastest when it is left; most uncaught expiry moves are after 13:00 | 25 / 30 / 35 points from the strike |
| R3 PING-PONG: one side's option has gained 25 % (expiry 50) in 30 min and then falls off its best; buy the OTHER side | big moves come in chains of alternate sides | fall of 8 / 12 / 16 % (double on expiry) |
| R4 STAIR: 60-minute move of 0.15 % or more, no counter-move bigger than X, no 5 minutes with over half of it; buy that side, once an hour a side | a patient large order; breakout books need speed and miss it | X 0.04 / 0.06 / 0.08 % |
| R5 CHEAP + TREND: last hour's range against the hourly range the at-the-money call and put are priced for (2.09 x time value / root of trading hours left) rises through X; side of the last 30 min | movement above what is paid for; side is a guess | 1.2 / 1.5 / 1.8 |
| R6 BOTH: same signal as R5, buy the call AND the put, half the money each, sold together at +15 / -8 % of the pair (expiry +30 / -15) or 30 min | the odd days say size can be foreseen and side cannot | 1.2 / 1.5 / 1.8 |
Counts: every trade; false alarm = the option (R6: the pair) never reached +25 % (R6 +15) in 30 min; moves caught = bought in the first 40 % of a listed move.
Controls: A) same day and side, random time; B) same minute and side, another day of the same kind (expiry or not); C) the opposite side at the same second.
Choose best setting on odd days, judge on even, and reverse; early16; two years on minute closes (bought at the next minute's open, stop assumed first, cost 0.51 %). Expectation: weak. The odd days were used to describe, so only even days, early16 and the two years are clean.
--- changed 05:08, after seeing only the NUMBER of signals on the first 12 days, no result: R4 (one signal in 12 days) X = 0.08 / 0.12 / 0.16 %; R5 and R6 (6 and 2 signals at 1.5 and 1.8) X = 0.9 / 1.2 / 1.5. R2 is rare (3 in three expiry days) and is left as written.
--- changed after the first full result: control A (same day and side, any time) is unfair because a rule fires after the day has already moved its way, so random times earlier in that day profit from hindsight. It is replaced by "same day and side, a random time AFTER the signal". Rules unchanged.
