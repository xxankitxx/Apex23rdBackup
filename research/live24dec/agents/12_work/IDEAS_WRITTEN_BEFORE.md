# Agent 12: exit ideas fixed before any result (24 Dec 2026, 16:20)
Seen before writing: the list of the 26 live trades with their exit reasons, the exit code, and earlier studies (docs/120, 129, 143, 187, 189, EXITS.md, pub1-6). No idea below had been run.
Already failed or used elsewhere, NOT repeated: stops, floors, never-up, index points against, give-back, early cut (630 settings, docs/129), minute-10/20 time checks (docs/143), targets (EXITS.md).
Baseline = the live ladder: 15 % stop, 40-point forward trail, +2 % lock once +8 % seen, ramp lock from +25 %, and STALL_LOCK (once +8 % seen and no new high for 120 s, floor = 55 % of the best gain), 90 minutes, flat 15:20.
E1 NO STALL: baseline without STALL_LOCK, everything else the same.
E2 FAILED BREAKOUT: baseline, plus sell when a minute closes with the forward back inside the band (call: close under that minute's upper edge; put: over the lower edge). An equally quick exit for the losing side.
E3 = E1 + E2 together.
E4 PAPER EXIT: only the 15 % stop, and sell when a minute closes back through max(upper edge, day average price) for a call, min(lower edge, day average price) for a put; no locks, no trail, no 90-minute limit; flat 15:20.
Data: (a) 372 non-expiry sessions of real one-minute option bars Nov 2024 to 16 Oct 2026, book played in order (one trade at a time); (b) recorded per-second sessions, same, with the real strategy class; (c) the 26 live trades one by one.
Costs: half spread 0.11 % each side, plus charges 0.29 % a round trip (so 0.51 % in all, as research/live23dec/N).
Judged on: number of losing trades, winners turned to losers, mean per trade, day sum; difference from baseline by drawing whole days again, limit widened for 4 tries (98.75 %). Must also hold in both halves. Control: each trade against 20 random entries the same day, same side, same minutes held. An idea is a lead only if the widened range is above zero in (a) and (b) does not disagree.
