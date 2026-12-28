# 24. Different books for different days. Written 25 Dec before any result
Question: does anything known before or during the day separate which BOOK is good (not which day is good)?
Day facts, each cut at its own median of the previous 20 sessions (so nothing from the future):
 E expiry day or not | T sessions to expiry 0 / 1 / 2+ | Y yesterday's range | G size of the opening gap | R15, R45 range of the first 15 / 45 minutes
 | V price of the at-the-money call and put at 09:20 per root of time left | W45 first 45 minutes one-way (net move / range at least 0.5)
 | U as the day unfolds, at each purchase: net move since the open / range so far at least 0.5 (trend) or not (range); and range so far against the usual by that minute.
Step 1 DESCRIBE every distinct book by kind of day (kinds.csv, losing trades and days first).
Step 2 IS THERE ANYTHING: for each fact, difference between the two kinds for each book, minus the average difference of all books (removes good and bad days).
 Does the book order found on odd days come back on even days, on early16, on two years? Compare with 1,000 shuffles of the day labels.
Step 3 TWO CONDUCTORS. Choose on one half, judge on the other. One conductor (best over all days of the half) against one per kind. Control: the same choice with day labels shuffled.
Ideas and reasons (3 settings each: a = best single book per kind; b = best account of two books per kind; c = keep the pair, change only in the kind where another book beat it):
 1 E: on expiry days options move 3 to 5 times as much per point, fast momentum books (Leader) are built for it; slow pullbacks for other days. Extra fixed reading: Leader on expiry, pair otherwise.
 2 T: decay grows as expiry nears, so quick books near expiry and long holds far from it.
 3 Y: after a wide day ranges stay wide, breakouts have room; after a quiet day fades should do better.
 4 G: a large gap leaves trapped buyers, trends run; no gap, price turns.
 5 R15 / R45: a wide start shows real activity; breakouts later need room that is used up already.
 6 V: dear options need larger moves to pay, cheap ones favour long holds.
 7 W45: a one-way start favours trend books, a two-way start favours fades.
 8 U: the same, judged at every purchase instead of once.
Verdict as in BRIEF. Two years: books that can be rebuilt there, from last night's stored trades plus the Leader and two fades rebuilt by me.
Added after the first results (not planned): two-year copies of the first-minutes book dropped; follow-ups on the opening gap, on the failed-break books beside the pair, and on yesterday's range. My reason for idea 3 was wrong in sign.
