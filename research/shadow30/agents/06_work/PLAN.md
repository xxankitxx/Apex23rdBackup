# Agent 06 plan. Written 24 Dec after the description (d1.py) and before any rule result.
Seen so far: normal-day pullbacks lose (about -1 % each), expiry retests make a little on 6 days, fillers make +0.2 to +0.3 % before costs and lose about 0.3 % after. t28_ts = t28_gap_ts.
Common entries = every t28_gap trade (pullback on normal days, 12-minute retest on expiry days). Exits rebuilt second by second from the tape; checked first against the live sales of the same books.
1 WHICH EXIT (settings are the exits that already exist): base, ts (4 min, +2 %), mh15, tt8, st20, cushion (4.5/0.5, 8/2, stall). Reason: the pullback's bounce is quick or not at all, so an early trail or a clock should beat waiting for +20 %. Same entries, so only the exit differs.
2 SWING RULE ON FILLERS (fix already installed 24 Dec, no live day): a filler must pass the best Nifty of the last same-side trade. Reason: repeats in one swing buy the same exhausted move.
3 FILLER WITH THE TREND: take a retest only in the direction of (a) Nifty's 45-min change, (b) the change since the day's open, (c) both. Reason: a 12-minute break against the larger move is usually the pullback itself. Control: drop the same number at random; same rule on random_entry.
4 FILLER BRACKET: +15/-7, +20/-10, or -7 with the 8 %/70 % trail and no target. Reason: +10/-7 needs 44 % right after costs; breaks that work run.
5 FILLER WAITS FOR THE TURN: after the retest buy only when Nifty is again +3, +5 or +8 points beyond the level within 120 s, dropped at -3. Reason: the present rule buys while price is falling back.
6 TWO EXITS TOGETHER on pullbacks: tt8+mh15, tt8+ts, all three. Reason: they act on different losers (never moved; moved and gave back).
7 ADDED TRADE: when a pullback trade is stopped, buy the other side at the money (a) any stop, (b) only when Nifty is past the start of the move, exit +20/-10/30 min. Reason: a pullback that goes too deep is a reversal. Control: the same purchase at random times on the same days.
8 t28_fwd: take its pullback only when the index itself has given back at least 45 % / 50 % / 50 to 78 %. Reason: the option-implied price carries noise and jumps, so it reaches the zone before Nifty does.
Choose on odd, judge on even, and reverse; then 16 early sessions; two-year minute bench for 1, 3, 4, 6 (minute closes; not for anything acting within two minutes).
