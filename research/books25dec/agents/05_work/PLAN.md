# Plan (written before any result), agent 05
Measure, not a trading rule search. Questions:
Q1 entry wait (trigger_t to t_in) by family, day, hour, step speed. Exit wait the same (exit_trigger_t to t_out; clock exits have none).
Q2 price cost of the wait. Two yardsticks: (a) record: entry - trigger_ltp, exit - exit_trigger_px; (b) tape: ask at the fill second against ask at the trigger second; bid likewise. (b) is the honest one: the trigger print can be older than the move.
Q3 split of the wait: next-print rule (unavoidable), one-look-a-second books, wrong laptop clock against the exchange stamp, slow engine step (max_step_gap_s, perf p95).
Q4 lapses: count from req_lapsed_n on the next filled trade and the account journals (release events). What they would have made: buy at the ask 1 s after the trigger, sell by the same family's median hold / the twin book's own exit.
Rule ideas (at most 3 of 5 allowed):
 R1 waiting orders of once-a-second books are looked at on every engine step.
 R2 the exchange-stamp test corrected for the measured laptop clock error.
 R3 exits: fill at the trigger look when the print that caused the trigger is itself fresh (benchmark only: breaks the owner's next-print rule).
Judge: mean change in % per trade on odd days and on even days, distinct trades, share of trades helped and hurt. No thresholds to fit.
