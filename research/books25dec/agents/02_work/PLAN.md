# Agent 02 plan, written 24 Dec 2026 before any result of my own (I had read K/ENTRY_COST.md, M/TWO_YEARS.md, agent 11 of 24 Dec, and the list of the 47 trades).
Questions (diagnosis, no rule):
 Q1 split the "0.37 % over the middle": real gap between bid and ask, or a last price that ran ahead of a bid/ask not yet refreshed? Compare entry with the ask 1-5 s later.
 Q2 split the premium rise before the buy: before the trigger second / trigger to fill.
 Q3 is a 4 % cheaper ask in the next 2 minutes special? Compare with best bid reached in the same 2 minutes, and with random seconds of the same contracts and days, and random seconds after an equal jump.
 Q4 spread at the breakout second against the 5 minutes before.
 Q5 how far past the edge is Nifty at the buy, how often and how soon does it come back to the edge, winners against losers.
Rules (5; settings in brackets are chosen on odd days, judged on even, and the reverse; then two-year bench):
 R1 LIMIT: order at the trigger's ask less x % [0,1,2,4], good for 120 s, else no trade.
 R2 RETEST: buy at the ask when Nifty first comes back to within 2 points of the broken edge [within 5, 15, 30 minutes], else no trade.
 R3 COOL: only when the premium rose at least X % in the 60 s before the trigger [5,7.5,10]: wait until the last price has given back a third of that rise, 180 s at most, then buy anyway. Other signals bought at once. No missed trades.
 R4 OTHER STRIKE: same second, one strike [50 deeper in the money, 50 nearer / out of the money].
 R5 BUY BEFORE THE BREAK: buy when Nifty, after 10:00, first comes within [3,5,10] points of an edge from inside. Same exits. Also takes approaches that never break. One per side.
Exits for all: today's rules (premium -10 % from the price actually paid, +18 % lock with 10 % trail, first level >= 15 points ahead, other edge, 15:00). Level and other edge are frozen at the original trigger. A waiting order dies when that level or the other edge is reached, or 15:00.
Prices: live days bought at the ask, sold at the bid one second after the exit reading, 0.30 % charges. Two years: rebuilt seconds, 0.51 % a trade, limit filled only when the price goes 0.1 % through it; also the pessimistic mode.
Score: average result per SIGNAL (missed = 0) and per trade; winners missed, losers avoided; without the +92 % trade; days resampled 95 % (99 % for five ideas).
Control: the same R1, R3, R4 on same-side buys every 20 minutes while Nifty is outside the range (agent 11's control).
PASS only if: change per signal above zero with the 99 % range leaving out zero on two years, both halves above zero, bigger than on the control, and live not against it.
AMENDED after the diagnosis (q.py), before any rule result: at the buy Nifty is only 0.1 point past the edge (typical), so "comes back within 2 points of the edge" is met at once on 46 of 47 trades and tests nothing.
 R2 becomes: buy when Nifty comes back [5, 10, 15] points INSIDE the edge within 15 minutes, else no trade.
Market orders on live days pay the ask one second after the fill second, because the diagnosis shows the ask on the screen lags the last price by about a second.
