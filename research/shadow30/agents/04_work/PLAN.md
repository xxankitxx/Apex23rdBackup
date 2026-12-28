# Agent 04 plan: spot_dual, spot_dual_rg, spot_dual_lvl and the six lvl_trail books
Written 24 Dec 2026, 23:10, BEFORE any test of a rule. Already seen: the book totals, results by sale reason, results by day (first look).
So what I already know, and must not count as a finding of a test: every book loses on 20-22 of 29 days; expiry-day trades (0 days left) are about +0.8, pullback trades mostly negative.

What the books are (config.py:331-506). Same buys: expiry day = 12-minute break that ran 5 points and came back; other days = 50-78 % pullback of a 60+ point move.
dual > +range gate = rg > +level sale = lvl > +(-10 % stop, gain trail) = lvl_trail > +(re-entry rules, 10 min limit on expiry day) = _re > rule after any sale = _rx > cheaper rule 10 min = _rx_c10; _be = sell at +2 once +8.
Level sale (paper.py:729): Nifty came within 5 points of the next level, did not pass it by 5, and gave back 10 from the best: sell.

METHOD: simulator of the family's own sales on the one-second prices, checked against the recorded trades first. Entries fixed (distinct entries of the family) except in ideas that add buys.
One second late sale at the bid; buy at the ask; 0.30 % charges. Then odd/even, 16 early days, two years (M's loader; levels rebuilt there with DayState), random_entry / random time control.

IDEAS
T (description, no idea of mine): each built-in difference, trade against trade on the same entry, and as whole books (range gate, level sale, -10 % stop with gain trail, re-entry rules, +8/+2 floor).
A. Does a KNOWN level matter? Level sale with: A1 all levels as built, A2 only real prices (yesterday's high/low/close, day high/low, opening range), A3 only round hundreds. Against no level sale.
   Reason it could work: other people's orders wait at known prices, so a stall there is a real refusal. Reason it could not: any 10-point give-back looks the same anywhere.
   Control: the same rule with every level moved by a random 10-90 points (200 draws). If random levels do as well, the level is not the cause; only "sell after giving back 10 points somewhere ahead".
B. Only levels far enough from the buy count: 15, 25, 40 points ahead. Reason: a level 6 points from the buy makes the rule a 10-point stop close to the entry, not profit booking.
C. ADDED TRADE. After a level sale, if Nifty passes that level by 5 points within 10, 20, 30 minutes, buy the same contract again with the same sales rules. Reason: the sale said "it cannot break"; when it breaks, the reason to be out is gone.
   Control: buy back at a random second inside the same window.
D. Expiry day: sell when the broken level is lost by 3, 6, 9 points after the buy. Reason: the buy says "the level held"; the code itself cancels an unbought break at 3 points (RETEST_FAIL_PTS) but then lets a bought one lose up to 12.
E. Expiry day: trail of 16, 20, 30 points instead of 12. Reason: Nifty moves 10-12 points in a minute or two on expiry days, so a 12-point trail is inside its noise.
F. Which entry on which day: F1 pullback on expiry day too, F2 retest on all days, F3 swapped. Reason to test: the split was chosen on ONE day of each kind (config.py:327). Uses the recorded trades of spot_pb45 and spot_dc12_t12.
G. The +8/+2 floor as built (lvl_trail_be), re-run also where the book did not exist (early days, two years).
H. The re-entry rules as built (re, rx, c10), book against book.
That is 8 ideas. Luck: with about 20 settings, one at 5 % is expected by chance.
ADDED 24 Dec 23:55, after seeing the tape and 261 two-year days: A2 (real prices only) is positive on 30 sessions and on two years, negative on the 16 early days. The moved-level control on two years was only run for A1.
So one more CONTROL, not a new setting: A2's own levels moved by 15-85 points, 40 draws, on the two years (two2.py). If moved copies do as well, A2 is not about the levels.
