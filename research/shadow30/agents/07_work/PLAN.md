# Agent 07, Leader family. Written 24 Dec, after the description (d1, d2) and BEFORE any result of the rules below.
Seen already: the family is one set of entries; c20_9y on 30 days: 98 of 156 trades are on 6 expiry days; 35 expiry stops at -15 % took -561 points; 5 trades sold by the
premium trail made +357; normal days 58 trades, 28 of 32 forward-trail sales lost. c20_9t's and c20_9s's normal-day averages were seen in d1, so idea A was NOT chosen blind.
Base = c20_9y's real trades (cost column). Early days: c20_9y from 5 Nov, before that the c20_9x-type trades of RAW. Exits re-run with a copy of c20_9y's exits of
today (Nifty in place of the forward), and then BOTH old and new are the copy; the copy is first checked against the real sales.
A  Day-type split: c20_9y on expiry days, normal days from another live book. Reason: a tight premium trail (c20_9t) cuts expiry runners, whose premium swings 15 % in seconds,
   but normal-day moves are small and drift back, so there it should keep profit; c20_9s refuses old impulses. Settings: normal days from c20_9t / from c20_9s / c20_9t without what c20_9s refused.
B  ADDED TRADES: expiry entries after 14:40 (the book stops then). Reason: options are cheapest and most sensitive in the last hour; the stop time is a time wall the owner does not want.
   Last entry 14:55 / 15:05 / 15:15, all sold by 15:20. Signals from the book's own trigger rebuilt on Nifty (10-minute break, 20 points in 150 s).
C  Longer clock on expiry days: at 15 minutes, if the bid is above the entry, keep going under the same floors and trail. Reason: the profit is a few runners and the clock sold 8 trades at +31 % average.
   Up to 30 / 45 / 90 minutes. Later real buys that fall inside a longer hold are lost.
D  Only breaks near the day's own high/low (expiry). Reason: a 10-minute break inside the day's range has no trapped traders behind it. Within 10 / 25 / 40 points of the day extreme.
E  ADDED TRADES on normal days: buy the break itself, not only the pullback after it. Reason: strong moves never give back half. Trigger 40 points in 20 min past the 20-min range / 60 points / 40 points and a new day extreme.
F  Wider premium stop on expiry days, the 25-point Nifty trail left as the real stop. Reason: 15 % of a Rs 50 option is about 10 Nifty points, inside normal noise. 20 / 25 / 35 %.
G  Refuse an expiry buy when Nifty's range of the last 60 minutes is under X times the option's price. Reason: the premium must be paid by movement; a quiet hour says it will not. X 0.5 / 0.75 / 1.0.
Choice odd -> judged even and reverse; 16 early sessions; two years of minute bars (trigger rebuilt, 101 expiry days, about 370 other days).
Controls: D, G against dropping the same number at random (2,000 draws) ; C, F the same exits on random entries (same days, same contracts); B, E random side at the same times and random times.
ADDED LATER, after r1/r2/two2 were seen (so chosen with hindsight on the live days; the two-year result of c20_9s's rule was the reason):
H  c20_9y plus c20_9s's refusal (normal days: no pullback buy when the move that set it up first broke out long ago). Reason: an old move has already drawn in its buyers. Age limit 8 / 11 (c20_9s's own) / 13 min.
Slip to report: between 23:12 and 23:18 two of my Python programs ran at once (one had moved to the background).
