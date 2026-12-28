# Agent 03, plan. Written 24 Dec before any rule result was looked at.
Seen so far: only the per-book cards (bench30 card), sale reasons, holding time, docs/191 and reports 11, 13 of books25dec.
Describe first: before/after costs, number of the trade in the day, quiet spell before it, r002 against parent on the same days, normal movement of Nifty and option in 1 to 3 minutes, faults.
Tool: a one-second rebuild of the book (same entry, swing rule, exits, strike by delta), checked against the real trades. Every rule is compared with the REBUILT old book, so blocked and added trades are counted. Main book for each idea: spot_dc12_t12 (retest) and spot_dc12_t12_first (first touch).
Ideas (settings):
1 WIDER TRAIL. 12 points is about what Nifty wanders in two or three minutes, so the trail sells on noise and pays costs again. Trail 20 / 30 points / 0.6 x the 12-minute range at entry (not under 12).
2 QUIET SPELL. A break after a long time with no break means orders have built up outside the range; the fifth break in an hour does not. Only breaks after 20 / 40 / 60 minutes without any new 12-minute high or low on that side.
3 LONGER RANGE. A 12-minute high in the middle of the day's range is nothing; others only see bigger levels. Look-back 30 / 60 minutes / the day so far.
4 TREND HOUR on the busy first-touch book (R-002: last hour's efficiency 0.35 and same direction; 0.25 and 0.45 beside it). r002 exempts expiry days, kept so.
5 HOLD BEFORE BUYING. A one-second poke is noise; the price must stay outside the level for 15 / 30 / 60 seconds.
6 ADDED TRADES: RUNAWAY BREAKS. The retest book never gets the breaks that do not come back, the cleanest ones. If the break runs 10 / 15 / 20 points without a retest, buy anyway. Added to retest entries.
7 ADDED TRADES: FAILED BREAK. When a break ran 5 points and then falls back 3 / 6 / 10 points inside the level, those who bought it are trapped: buy the other side. Added to retest entries.
Controls: same exits from random seconds and sides on the same days; same number of trades dropped at random. No opposite side after a loss was already tried by an earlier agent (books25dec) and is not repeated.
Two years: minute-bar version of the book (break judged on minute closes, bought at the next minute's open, trail on minute closes), calibrated by running the same minute version on the taped days.
Added 24 Dec 23:50, after the first results:
7 as written can never fire (a break that ran 5 points and comes back is always bought as a retest before it fails). Kept in rules.csv as "7a". Rewritten as 7b before any result: after a RETEST trade is sold, if Nifty is 3 / 6 / 10 points on the wrong side of its level within 5 minutes, buy the other side.
8 FADE THE RUNAWAY. This one was suggested by a result, not by a reason thought of first: runaway breaks (idea 6) lost before costs. So when a break runs 10 / 15 / 20 points with no retest, buy the OPPOSITE side, same exits. The two years are its only unseen test.
