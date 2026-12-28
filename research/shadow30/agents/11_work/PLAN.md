# Agent 11 plan. Written before any rule result (only the plain description d1.py/d2.py was seen).
All fills: ask at the second after the signal, bid the second after the exit, 0.30 % charges. Futures prices are not in the shared data,
so rebuilt futures exits use Nifty itself; each rebuild is first checked against the recorded trades.

1. SPIKE CLOCK (straddle_spike). Reason: greeks.py:174 spreads a day's decay over 375 minutes; on the last day decay runs on the wall
   clock (1440), so the expected fall is 3.84 times too big and a flat straddle looks like a spike.
   a "filter": recorded trades whose spike clears its line on the right clock (excess0_0dte >= thr). Judged also against dropping the same number at random.
   b "rebuild": run the engine's own StraddleWatch class on the recorded prices with the right clock, all its rules, every spike traded.
   (c = same rebuild with the wrong clock: calibration, not a rule.)
2. SPIKE ROOM (straddle_spike). Reason: 12 Nifty points is under a minute's noise on expiry day; a real gamma move needs room.
   Stop and trail 20 / 30 points on the same entries.
3. SAME GATE for the yardsticks (futures_only, premium_momentum): refuse what their partner's market-state check refuses. Reason: fairness, not profit.
4. OTHER SIDE (fade_switch, premium_momentum, futures_only, random_entry, straddle_spike): same second, same holding time, other option at the nearest strike.
   Reason: if a book knows the side, the other side must be clearly worse; it separates "wrong side" from "cost".
   Extra settings for fade_switch only: always fade / always follow.
5. FADE_SWITCH WIDER: cost is about 0.5 % a trade whatever the distance, so 12 points for 3 minutes pays it 40 times a day.
   Target/stop 24 points 10 minutes; 36 points 20 minutes; entries only when flat.
6. FADE_SWITCH BIGGER JUMPS: 15-second move at least 15 / 20 points instead of 10 (fewer, larger dislocations).
7. FADE AFTER THE TURN (new book idea for fade20/fade60/fade60x/fade3x). Reason: the fades buy while the move is still running and are stopped;
   wait until Nifty has given back 20 % / 35 % of the 60-minute stretch (within 30 minutes). Setting 0 = fade at once.
   Exit +20 % / -10 % / 30 minutes. All days, normal and expiry shown apart. Testable on the two-year bars.
Not rules: a matched-random yardstick for every book of mine (same day, same side mix, same exit, random time); random_exit_table.csv.
Control for all: random_entry's moments or random times on the same days.
8. AGAINST THE LAST MINUTE (added after idea 4 showed random_entry, which buys WITH the last minute's move, did better reversed; written before its test).
   Reason if real: small one-minute moves partly bounce back. Fresh moments, not random_entry's own: the 40 random times a session, option bought against the
   last 60 seconds' Nifty move of 3+ points, compared with buying with it. Exits: 12-point stop/trail, and +20/-10/30 minutes. Then the two-year bars.
