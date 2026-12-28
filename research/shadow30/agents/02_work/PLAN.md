# PLAN, agent 02 (written before any result of mine, 24 Dec night)
Base for the live book = "today's rules rebuilt": first second Nifty is outside the 09:15-10:00 range, one trade a side, bought at the ask 1 s later, first level 15+ points ahead / -10 % / lock 18-10 / far side / 15:00, sold at the bid 1 s later, 0.30 % charges. Recorded trades mix three stop rules (none to 26 Nov, 20 % 27 Nov-1 Dec, 10 % from 2 Dec), so ideas are judged against the rebuilt base and the recorded result is shown beside it.
Added trades use the same exits. At most one added trade a side a day. New buys end 14:45. Strike = nearest to 55 points in the money (what the book does). Two-year cost 0.51 %.
| Idea | Reason, before results | Settings |
|-|-|-|
| I1 the right range edge | Range was wrong on four mornings, and a few points either way decide "break" | right = range on the recorded 1-s index; b5 / b10 = Nifty must clear the right edge by 5 / 10 points (also shows how much a few points matter) |
| I2 every-print range | 1-s reading misses one-tick extremes | bar = edge from the broker's minute-bar high and low (two years, and live to 13 Nov only: no bars after that) |
| I3 second buy, same side, after a loss | -10 % is a normal wobble of the option; the break can still be good | recross = back inside, then out again; newbest = Nifty passes the first trade's best; wait5 = 5 min after the sale if still outside |
| I4 other side after a failed break | trapped breakout buyers must sell (Crabel) | in10 = 10 points back inside; mid = middle of the range; now = at the sale |
| I5 buy again after a win booked at a level | 19 of 24 booked winners went 10 points higher later | Nifty 10 / 20 / 30 points past the booked level |
| I6 spot_ft_prem10: only bigger breaks | a 12-min break is common and small; the cost per trade is fixed, so take fewer and larger | also a 30-min / 60-min / whole-day extreme |
| I7 orbfade: sell where the idea says | a fade is a bet on going back INTO the range, but it sells with the Leader's ladder | sell at range middle / far edge / after 60 min; all with -10 % stop |
| I8 spot_ft_prem10: wider bracket | same cost, larger move, fewer trades | target/stop 20/10, 20/20, 40/20 |
Controls: I3-I5 same day and side at 20 random seconds between the previous sale and 14:45, same exits. I6 drop the same number at random. I7 same day and hold, random side/time. I8 same brackets on random_entry's buys. I1/I2 none needed (definition).
Not tested, already settled: exits (09, 11, 13, 19), cheaper buying (02), 15/30/45-min ranges and middle-of-range stop (N/orb_grid), 0.5 % late rule, no-opposite-side after loss (14).
