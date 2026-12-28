# Agent 06 plan: the contract chosen. Written 24 Dec 2026 evening, before any result (I have read 01, 02, 05; 02 already found one strike either way does nothing for the Opening range).
Prices: this week's strikes = data/research/fastlab/<day>.npz (bid, ask every second, 25-35 strikes, 46 days); next week's = data/research/ds_v2 (13-19 strikes near the money). No tape read.
Same signal, same buy second and same sale second as the book had, one second later on both (quotes lag). Bought at the ask, sold at the bid, 0.30 % charges.
Strike steps: +1, +2 = 50, 100 points deeper in the money; -1, -2 = nearer / out of the money. Distinct trades (same contract and times count once) within a family.
Description, no rule:
 D1 coverage. D2 rule check: is the bought delta inside the book's own band; how often the fall-back outside the band is used; was it the nearest-the-money strike inside the band at the signal; premium 20-600; age.
 D3 spread, quote age at buy; size shown at the ask against the all-in quantity (Rs 1 lakh). D4 implied volatility of the bought strike against the mean of its two neighbours, as % of premium.
Rules (5, nothing to tune except where shown):
 C1 always one strike deeper (+1). C2 always one nearer (-1). (+2 and -2 shown beside, not extra ideas.)
 C3 next week's contract of the same strike instead of this week's: on expiry day / day before / other days.
 C4 buy the cheapest by volatility among the picked strike and its neighbours -1, +1 [switch only when the gain is at least 0, 0.5, 1.0 % of premium].
 C5 buy the one with the smallest gap in % among -1, 0, +1.
Judged by: average change per trade against the bought contract, trades lost before / after, winners turned to losers and the reverse, days resampled (95 %, and 99 % for five ideas), odd / even days, expiry / other days, live pair first, random_entry as control.
Same sale time is unfair to a different contract when the sale was a premium stop or target, so for the Pullback also its own +20 / -10 / 30 min exit run on each contract. Two-year bench for C1, C2 with the Pullback's own signals; C3 not possible there (one expiry a day).
PASS: above zero on odd and even days, 99 % range without zero, better than on random_entry, two years not against.
## Added after the first table (seen: on expiry days the strike one nearer earned more at the same sale times, live pair +2.2 and +4.6; nothing on other days). Not a new strike idea but a narrower C2:
 C2x: only on expiry day, take the strike one nearer the money when its delta is still 0.52 or more (the owner's floor); else the usual one. Judged with each contract's OWN exits (stop and target from its own price), live and on two years, against the same change on random entries. Same-time results flatter a bigger-swing contract because the -10 % stop is not applied to it.
