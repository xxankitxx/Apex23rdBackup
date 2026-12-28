# Agent 01 plan, written before any result (24 Dec 2026, evening)
Already seen: the brief's figures (typical 3 % cheaper ask within 2 min; about 2.5 % for random buys), report 10 of 24 Dec (waiting 5/10/15 Nifty points for a turn failed on 28 Nov).

BASE: buy at the ask in the second of the book's own fill, sell at the bid, less 0.30 %. Bracket books (apex_edge, edge_bracket_only): +20 / -10 % / 30 min measured from the NEW buy price and
time, on last price as the book does, out by 15:00. spot_pb45 and t28_*: keep the book's own sale time, only the buy changes (their exits do not hang on the entry price alone).
QUESTIONS
Q1 trigger price against fill price, seconds of delay (journal), fill price against the ask.
Q2 is the dip real? For 30/60/120/300 s: cheapest ask, dearest ask, and the AVERAGE change. Against (a) random seconds, same day, same side, strike the same distance away, 5 a trade, and
   (b) random seconds where the premium had also just fallen as much (2-min fall between half and double the trade's). A cheap low point proves nothing by itself; only a falling AVERAGE does.
FIVE RULES (3 x 3 settings at most)
R1 limit X % under the ask at the trigger, X 1/2/3, wait 30/60/120 s, else SKIP.
R2 the same, else buy at the ask then.
R3 wait until the bid is U % above its lowest since the trigger, U 0.5/1/2; buy at the ask; after 60/120/300 s buy anyway.
R4 wait until Nifty is P points better than its worst since the trigger, P 1/2/3; after 60/120/300 s buy anyway.
R5 rest a limit at the trigger's bid (save the gap only) for 5/15/30 s, else buy at the ask.
Control, not a rule: buy at the ask after 15/30/60/120 s whatever happens.
Limit fill: only when the ask comes down to the limit in a LATER second; fill at the limit. Skipped trade = 0 %, and what it would have made is listed.
JUDGING: average change per original trade (skips count 0). Setting chosen on odd days, judged on even days, and the reverse; then all settings on the two earlier years (minute bars rebuilt
to seconds, 950 trades, 0.51 % cost); then on random seconds. Ranges from resampling whole days. Pass = better in both halves, better in both two-year halves, better than random gets, range above zero.

CHANGED AFTER SEEING RESULTS (both stated in the report)
1 R3 and R4 first bought in the same second as the turn. That looked good even at random seconds (price paid -0.24 %), because the option quote on the tape trails the index by up to a second. Now they buy one second later.
2 Added deg.py after the two-year table disagreed with the live tape: same live signals on true seconds and on seconds rebuilt from minute bars.
