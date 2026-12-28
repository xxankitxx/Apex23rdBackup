# 07 plan, written before any result of these ideas (25 Dec)
Already done elsewhere, not repeated: jump size refusal, limit orders, waiting for a dip, wider stop, clock, late buys, day's extreme, quiet hour,
old move, floors, targets, stall, forecast sale, other side after a stop, buy again, rest after a loss, Greeks at entry.
All results after costs; c20_9y's own trades (30 sessions + early16; RAW stands in on early days before c20_9y); copy of its exits from last night's lib.py.
A. OVERPAID AGAINST NIFTY (both day types). Reason: a jump in the option is fair if Nifty moved; it is dear only when the price is above what the
   option's own volatility 3 minutes earlier gives at Nifty now. Refuse the dearest 10 / 20 / 33 % (line taken from the choosing days).
B. NIFTY DOES NOT CONFIRM (expiry). Reason: the trigger is computed from option prices (parity forward), so option buyers alone can set it off.
   Refuse when index itself moved under 15 / under 20 points in 150 s / has not passed its own 10-minute range.
C. NEW ENTRY: expiry-day pullback (30 % / 50 % given back, then 5 points resumed; 50 % then a new extreme). Reason: normal days buy the pullback, expiry days pay for the jump.
D. DEEPER STRIKE at the same second (expiry): 50 / 100 deeper, 50 cheaper. Reason: the deeper option rises less in % before the buy, and 15 % is more Nifty points.
E. NIFTY ALREADY TURNING at the buy (both): Nifty moved against the side over the last 5 / 10 / 20 s. Reason: smoothed price lags, buy may come after the turn.
F. FAILED BREAK SALE (expiry): sell when Nifty is 5 / 10 / 15 points back inside the range it broke. Reason: 14 straight losers and 18 small-up run to -15 %; the reason for the buy is gone earlier.
Controls: random buys same days, same side mix, same exits (C, D, F); the same number of refusals drawn at random (A, B, E). Two years: A, C, D, F (B, E need seconds; B's first two settings can be read from the minute index but the trigger there is already the index, so no).
