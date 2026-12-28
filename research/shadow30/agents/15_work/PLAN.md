# Agent 15 plan, written before any result (24 Dec night)
Rebuild of an account = its source books' real trades, taken in time order when the account is flat at the TRIGGER second, one position at a time,
same second -> listed order; sold when the source book sold unless the account has its own exit. Money = `cost` (ask in, bid out, 0.30 %). Days are all-in.
Quality check of the rebuild: against conductor / _pf / _p4 / _pp journals of 24 Dec, and conductor on 24 Dec only (other days it traded other rules).
Base for A-F, H: the pair (apex_edge, then spot_orb45) rebuilt on 30 + 16 sessions.
A pf    sell at +3 % after +10 % (conductor_pf as built). Reason: nothing guards a gain between +5 and +18 %. Known to fail on the live account (EXITS.md); here only the rebuild. 1 setting.
B p4    pair, Leader, Breakout, a book rests after its 2nd losing account trade. Settings: as built; no rest; rest after the 1st loser. Reason: more trades on days the pair is quiet.
C pp    Opening range on +20/-10/30 min. Reason: its gains between +5 and +18 % are unguarded and a break that has not run in 30 min is spent. 1 setting. Two-year check too.
D pl    no Opening range trade 0.5 % or more from the open that way. 1 setting. Two-year result exists (live24dec 11.md).
E third any one book added as third (waits its turn, holds its slot). EVERY book with trades on 15+ of the 30 days is tried because the task asks "which": one setting per book, all in rules.csv.
        Chosen on odd days, judged on even, and the reverse; luck check = the best of all books against day-shuffled sign flips. Early sessions last. Control: random_entry as third book.
F yield the third book gives way: when a pair signal comes while a third book's trade is open, that trade is sold at the bid and the pair's trade taken.
        Reason: on 24 Dec p4 missed the winning Opening range put because the Breakout held the slot. Settings: p4 as built + gives way; pair + c20_9y gives way; pair + random_entry gives way (control).
G rest  the older accounts (f7 f8 nd rg av cy p1 fl c9s cxe four alpha): a source book rests for the day after its 2nd losing trade in that account. Reason: p4's rule; their losses are
        strings of Leader losers on one day. 1 setting. Against dropping the same number of trades at random. (Approximation: a trade that would have fitted in the freed slot is not added.)
H both  pp and pl together. Reason: one acts on late entries, the other on give-backs. 1 setting.
Not repeated: Greeks, OI, AVWAP bands, stops, floors on the Leader, picking books by past record (docs/187, 190, 191, 129).
