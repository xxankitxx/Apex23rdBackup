# Agent 14, live pair. Written BEFORE any rule result was seen (25 Dec).
Base: apex_edge as recorded + orb_right (rebuilt). Description also on spot_orb45 as recorded. Fixed cuts, no search.
Choose on odd sessions, judge on even, and the reverse; then early16; then two years (01_work/hist.jsonl for Pullback, 02_work/h_*.pkl for Opening range).
Controls: drop the same number at random (2,000 draws); same rule on random_entry; winners lost next to losers saved.
1 RUN-UP DEAR, refuse. Reason: the option already rose before we buy, so the move is partly paid for. Settings: prem60 in the worst fifth (tools' line); vs_avg10 in the worst fifth; pos10 >= 0.9.
2 FILL DEAR, refuse. Reason: what is paid above the signal's price or in the gap is lost at once. Settings: slip_pct, spread_pct, iv_rise in the worst fifth.
3 DEAR FOR THE LEVEL, refuse. Reason: the honest meaning of "expensive": the same option was cheaper when Nifty stood at this same level (within 3 points) in the last 45 minutes, at least 1 minute ago. Settings: dearer by 1, 2, 4 %.
4 OPENING RANGE, BOOKING LEVEL TOO NEAR, refuse. Reason: it risks 10 % to win what the next level allows. Expected gain = delta x points to level / price. Settings: under 5, 8, 10 %.
5 PULLBACK, TARGET OUT OF REACH, refuse. Reason: +20 % needs a Nifty move; if it is far beyond the old extreme, the trade needs a new trend and not a return. needed points / points back to the old extreme. Settings: over 1.5, 2, 3.
6 NEVER-UP CUT, sell early. Reason: half the losers never rise. If the bid has never reached the price paid and is 4 % or more under it at 60 / 120 / 180 seconds, sell.
7 STOP AND TARGET FROM THE PRICE REALLY PAID, not from the last print. Reason: the print can be 1 % off the offer, so -10 % is not -10 %. One setting.
Not tried because already tested: cheaper limits, waiting for a turn, wider/tighter stops, floors, rebuys, late rule, rest after a loss, other strikes, agreement of books.
8 THE OLD ACCOUNT'S "FALLING KNIFE" CHECK, back on (Pullback only). Reason: it was live until 23 Dec and the pair of 24 Dec has no check at all; it refuses a purchase while the futures push the other way. Settings: push z under -1.0, -1.5 (as it was), -2.0. No two-year version (z is not in the minute bars).
