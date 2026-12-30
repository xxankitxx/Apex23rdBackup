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

# Overnight test (written 31 Dec, about 00:53, before any overnight result)
Owner: "Test overnight". Paper research on stored prices, no replay, nothing live changes.
- Same days as before: OPEN to 27 Feb 2026 is searched, HIDDEN 2 Mar to 16 Oct 2026 opened once, then the QUOTES sessions on real bid and ask. The hidden days were seen for same-day rules, not for overnight ones.
- Only fixed-maximum-loss structures, same list as the same-day test without condor 100/150 (43 % could not be priced). 2 lots, assumed Rs 50,000 margin a lot.
- Entry 10:00, 13:00 or 15:15, never on expiry day (only the nearest expiry is stored). Held at least one night. One position at a time.
- Exit: next session 09:20, 10:00, 12:00 or 15:15; second session 15:15; or expiry day 15:20. Never past expiry day 15:20. Each with target none, 25 %, 50 % and stop none, 50 %, 100 % of the premium, seen from the next session on at five-minute marks and carried out at the NEXT mark. A gap past the stop is taken in full.
- Direction: with and against the day's move, the last 30 minutes, and the last 5 sessions.
- Days: sessions left to expiry (any, 1, 2, 3 or more) x VIX (any, above, below its last 20 sessions' average).
- MISSING STRIKES: entries need all stored prices. Later prices that are not stored are rebuilt from the same minute's stored options (forward from parity, volatility of the nearest stored strike). No night may be dropped for a missing price. The rebuild is tested on strikes that are stored.
- Costs as before, also at double gap.
- Pass: OPEN money above zero in both halves and among the 20 strongest; HIDDEN money above zero with under 56 % losing trades; QUOTES money above zero.
- Luck: whole expiry weeks redrawn 1,000 times with every rule's true average set to zero. At least 30 trades on OPEN.
- Amended a minute later, still before any result: no VIX is stored for the recorded sessions, so "VIX above/below" becomes the at-the-money implied volatility above/below its own last 20 sessions' average, on all three sets.
