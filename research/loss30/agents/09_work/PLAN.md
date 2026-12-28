# Agent 09, written 25 Dec 2026 before any result of these eight ideas (seen so far: last night's report 09, and desc.py: counts and quartiles)
Days: 30 (12 Nov to 24 Dec) odd/even both ways, then early16, then two years where the idea can be rebuilt. Controls: random_entry or random
times with the same rule; dropping the same number of trades at random (2,000 draws). Three settings each, fixed now.
1 PANIC (filter, all eight books). REASON: part of the price is explained by Nifty's move x delta. What is left over is panic or a stale jump and
  usually fades. Refuse when the option rose in the last 60 s by more than the explained part by a) 1 %, b) 2 %, c) 3 % of its price.
  (desc.py had shown that iv_rise's top quarter loses in four books: the idea is partly seen, so odd/even here is not clean.)
2 PRICE CAP (filter, all eight). REASON: the code has no ceiling on the fill: the buy goes through at any price after the signal. Let the order lapse when
  the ask is above the price at the signal by a) 0.3 %, b) 0.6 %, c) 1.0 %.
3 PULL-BACK LIMIT (other way to buy, all eight). REASON: straight losers dip at once. Bid a) 1 %, b) 2 %, c) 4 % below the ask of the live buy second and
  wait 120 s; no fill, no trade. Sold at the live book's second (its stop, being a % of a lower price, would be later: noted).
4 PROOF (exit, all eight). REASON: a straight loser never proves itself. Sell when after a) 60, b) 120, c) 180 s the bid has never been 1 % over the price paid.
5 SQ-TRAP (NEW BOOK). REASON: those who bought the box break are trapped when Nifty crosses the whole box the other way; their sales push on. After a sq_expand
  signal, when Nifty passes the far edge by 1 point within a) 10, b) 20, c) 40 min, buy the OTHER side, sq_expand's exits.
6 NB-TRAP (NEW BOOK). REASON: same, for the noise band: a first break that is back inside at a minute close within a) 10, b) 20, c) 40 min: buy the other side, noise_brk exits.
7 NB-RETEST (NEW BOOK / other entry). REASON: noise_brk buys at a minute close after the move. Wait up to 30 min for Nifty to come back to within a) 5, b) 10, c) 15
  points of the band while still outside at the minute close, then buy the break's side.
8 ADV-LAG (filter, adv_expand). REASON: its thesis is that Bank Nifty leads. If Nifty has already moved as much, the lead is spent. Need Nifty's own five-minute
  move (%) to be at most a) 1.0, b) 0.75, c) 0.5 of Bank Nifty's.
