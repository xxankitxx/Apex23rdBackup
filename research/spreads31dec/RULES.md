# Spreads and capped-loss selling: rules written before any result (30 Dec 2026, 23:35)

- Paper research on stored prices. No replay, no engine change.
- Three sets of days: OPEN 14 Nov 2024 to 27 Feb 2026 (search here only); HIDDEN 2 Mar to 16 Oct 2026 (opened once); QUOTES = the 48 recorded
  sessions 21 Oct to 30 Dec 2026, priced on real bid and ask.
- Every structure has a fixed maximum loss: iron fly (sell the at-the-money call and put, buy both wings), iron condor (sell further out, buy wings),
  one-sided credit spread, debit spread. No naked selling. In and out the same day, out by 15:20. One entry a day (the pair's signals: each signal while flat).
- Minute closes. A stop or target seen on one minute's close is carried out at the NEXT minute's close.
- Costs: half the measured bid-ask gap on every leg both ways, plus the engine's own charges (Rs 20 an order + tax and duties). Also shown at double gap.
- Size: 2 lots (130 units) for the Rs 1 lakh account. ASSUMPTION: about Rs 50,000 margin a lot for a hedged position; the broker decides the real figure.
- PASS MARK: on OPEN, money after costs above zero in both halves and in the search's top 20 by (money per day / its spread); then on HIDDEN money above
  zero and a lower share of losing days than the live pair (56 % over the older sessions); then on QUOTES money above zero.
- Luck: the best of the whole search on OPEN is compared with the best that the same search finds when every rule's true average is set to zero
  (days redrawn 1,000 times).
