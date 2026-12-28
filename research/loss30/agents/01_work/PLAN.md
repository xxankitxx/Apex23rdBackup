# Agent 01, Pullback family. Written 25 Dec before any split of trades by these facts was seen.
Already tested by others, NOT repeated: waiting for a turn of 5/10/15 points and absolute pullback speed (docs/116), 61.8 % entry, dearer than own 10-min
average, move begun in first 5 min, sell at 80 % given back, buy again after a stop (live24dec/10), other strikes, stops, targets, clocks, gates (books25dec, shadow30/01).
Facts are measured at the SIGNAL second. Impulse = the engine's 45-min window: origin, extreme, size R. f = share given back.
| # | Idea | Reason | Settings |
|-|-|-|-|
| A | PRICE CHECK at the same Nifty level: refuse if the option costs more now than when Nifty crossed this same level on the way out | same Nifty, later time: it should be cheaper; if dearer, volatility was bid up and is paid for | dearer than -3 %, 0 %, +3 % |
| B | Refuse when the impulse's extreme is not the day's extreme (move inside old ground), or is the 2nd / 3rd such leg the same way | a move inside the old range is noise; a third leg is late in the trend | not day extreme; leg 2+ refused; leg 3+ refused |
| C | Wait until the pullback has made no new low for a time (still under 80 %, at most 10 min) | code buys the first touch of 50 % while Nifty still falls | 30, 60, 120 s |
| D | Refuse when the pullback is faster than the impulse itself (points per minute, ratio) | sellers stronger than the buyers who made the move | ratio over 1, 2, 3 |
| E | ADDED trade: pullback passed 80 % ("spent"), origin held, Nifty comes back to give-back 50 / 40 / 25 % : buy the impulse side, once per impulse | the shake-out failed; the code never looks again | 0.50, 0.40, 0.25 |
| F | Refuse when the -10 % stop lies nearer than the impulse's start (stop distance in Nifty points / points left to origin) | stop fires while the pattern is still alive | ratio under 0.6, 0.8, 1.0 |
| G | Refuse old pullbacks (minutes from extreme to signal) | a slow give-back is the move dying | over 10, 15, 20 min |
| H | Refuse choppy impulses (R / sum of its 1-minute moves) | a 60-point zigzag is not an impulse | under 0.3, 0.4, 0.5 |
Refusals: real trades (odd/even, early16) of apex_edge, edge_bracket_only, spot_pb45; then two years (shadow30/01 simulated entries). Control: same number dropped at random; the other books.
C and E: simulated by the same code on taped and two-year days, engine's contract rule and gate; control: random waits / random times same day and side.
A dropped trade is not replaced (one trade per impulse; blocked signals are few).
AMENDED after the plain description, before any rule result: 22 of apex_edge's 76 trades are not pullbacks at all but expiry-day breakouts, and only those are bought after a
jump in the option. H (choppy impulse) is withdrawn untested, and replaced by:
| I | PRICE CHECK on the expiry-day breakout half: refuse when the option already rose fast in the last 60 s | the move is paid for; a one-minute jump is mostly volatility | rise over 5, 10, 15 % |
C and E act on non-expiry days only for the edge books (their expiry trades are breakouts).
