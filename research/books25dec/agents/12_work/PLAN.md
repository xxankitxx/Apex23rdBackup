# Agent 12, stops. Written before any result (only the reason counts and config were seen).
Questions
Q1 Overshoot of premium stops (limits known from the config / the reason text). Parts, in % of the buy price, tape seconds plus the engine's own trigger and fill records:
   gap = limit to the first tape price at or under it; notice = that price to the price the engine triggered on; wait = trigger price to booked price (next-print rule); paper = booked price to the bid.
   Split by family, expiry day (dte 0) or not, delay size. Avoidable = notice + wait only.
Q2 Books with no option limit: from config, then trades under -12 % net, distinct, and their cost beyond -12.
Q3 Odd prints. (i) last price under the limit while the bid stayed above it by 0.5 % or more; (ii) bid under the limit with the spread over 2 % AND over twice its usual width in the trade; (iii) under the limit for one second only.
   "Recovered at once" = back above the limit within 3 seconds.
Rules (4 ideas)
R1 Option limit at the sister books' level: -10 % (t28 / lvl_trail / apex_edge / ORB / edge_breakout). For books with no premium-stop sister (futures points) also -10 %, with -15 % (council books) beside it. -20 % reported as record only.
   Entries fixed; first second after the buy with last price <= limit, sold at the next second's last price (as the book books it) and also at the bid. Count losers helped, winners killed, odd and even days, two-year bench, random_entry.
R2 Sell at once (trigger second) instead of waiting for the next print.
R3 Watch the bid instead of the last price for -10 % stops.
R4 Confirm: the price must be under the limit 2 seconds running.
Distinct trades = same day, contract, t_in within the same second, t_out. No other thresholds will be searched.
After the recorded tables (R1): two-year check of R1 for spot_pb45 only (the one book whose record moved a lot): same entries rule, exits = impulse start / its own target / lock 18-10 / 15:00, with and without the -10 % limit. Reported whatever it shows.
R2 is answered by the "wait" column of Q1. R3 and R4 are replayed on books whose whole exit is a bracket (Pullback +20/-10/30 min; edge_breakout the same; spot_ft_prem10 +10/-10).
