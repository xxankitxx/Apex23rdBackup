# Agent 10, plan written before any result below (seen beforehand: books.csv, the trade list, the "trend" book's +3.7 %)
Prices: fastlab 1-second bid/ask (same tape as the px files) for added trades; buy at the ask one second after the trigger, sell at
the bid one second after the exit, 0.30 % charges. Futures = 1-second mid. Futures exit rule of the book: 12-point stop, 12-point trail
once 12 points up, "synchrony flipped" exit (needs the volume test, not on this tape: rebuilt trades leave it out; the error is measured on real trades).
Base books: S4 = m2.0_s0.4, S5 = m2.0_s0.5, NV = novol, and FO = futures_only as the larger set of the same futures impulses.
Control: random_entry (its own trades) or the same change on FO outside the rule.
1 TREND. Reason: a 15-second push that goes with the last half hour is a continuation; against it, it is a bounce. Keep trades with 30-min
  futures move >= 0 / 20 (the book's) / 40 points our way, on S4, S5, NV, FO. Control: random_entry.
2 LOWER COHERENCE (added trades). Reason: if heavyweights only confirm late, 0.4/0.5 arrives late or never. Add futures impulses with S >= 0.3 / 0.2 / 0
  (regime rule still on) to S4.
3 DROP THE REGIME GATE (added trades). Reason: the regime reading lags; the impulse itself may be the break out of a range. Add impulses blocked only by
  regime with S_novol >= 0.4 / 0.5 / 0.6 to S4.
4 NO VOLUME TEST + TREND (added trades). Reason: 15-s volume mean is skewed, so the test throws away real pushes; the trend rule replaces it as the filter.
  novol with trend >= 0 / 20 / 40 against S5.
5 EXIT SHAPE. Reason: trail starts at +12 with 12 give = sells at about zero, so a +12..+24 point move earns nothing.
  a) stop 12, trail 20 once 20 up; b) stop 12, trail 6 once 12 up; c) stop 12, half the best move kept once 12 up.
6 NO FOLLOW-THROUGH. Reason: an impulse either carries on at once or is over; the losers' decay is paid for nothing. Sell at 60 / 120 / 180 s if futures are not above entry.
7 BUY AGAIN (added trades). Reason: trail sells a running move on a 12-point dip (8 Dec +24 % then +74 %). After a TRAIL sale, if futures pass the
  old best within 5 / 10 / 20 minutes, buy the same contract again, same exits, once.
8 WAIT FOR IT TO HOLD. Reason: premium is already up 5-15 % in the last minute. Buy 15 / 30 / 60 s later only if futures are still at or beyond the trigger price.
Two years: seconds and heavyweights do not exist there. Only idea 1 has a rough minute stand-in (1-minute Nifty move >= 15 points, with / against the 30-min move);
5-8 act within the first minutes, where that bench is known to flatter (01.md), so they are not run there.
