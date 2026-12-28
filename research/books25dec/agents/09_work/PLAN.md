# Agent 09 plan (Opening range exits). 24 Dec 2026, evening
Read first: 02, 08, live24dec/11, EXITS.md. Known failed here: E1 back inside range, E2 no level target, E3 60 minutes, E4 floor +10/+3.
## Part A, description only, written before any path was looked at
1. Every live trade of spot_orb45 (47) and copies _r002/_r003/_r005: buy, best bid and when, what ended it, share of the best kept, first level and its distance, what the price did after the sale to 15:00.
2. Which rung of the ladder sold, how much of the move each rung keeps, checks that the code did what it says (fault search).
3. Two years: from the first touch of +5, +10, +18 %, how often +5 / +10 more comes before the buy price / before -10; same for control buys.
Part B: at most 5 rules, to be written here after Part A and before any money result.
## Part B, written after Part A and before any money result. Five rules, three settings each (15 settings).
Seen in A: after +5, +10, +18 the next equal step up or down is close to a coin toss on two years (60, 52, 44 %), so plain floors cannot gain. The rules below use Nifty's own levels, range and clock.
Base = today's ladder for every trade, old ones too: far edge of the range, first level 15+ points ahead, -10 %, after +18 % sell 10 % under the best, 15:00.
N1 LEVEL BECOMES THE FLOOR: at the first level do not sell; sell when Nifty falls X points back under that level, or reaches the next level 15+ points on. X = 5, 10, 15.
N2 BREAK LINE AFTER PROGRESS: once Nifty has covered a share Q of the way from the buy to the level, sell when it is back at the broken edge. Q = 1/3, 1/2, 2/3.
N3 TRAIL IN THE DAY'S OWN SIZE: once Nifty has gained X of the opening range's width, sell when it gives back X of the width from its best. X = 0.15, 0.25, 0.35.
N4 STALLED WINNER: premium has been +5 % and no new best for T minutes: sell if still above the buy. T = 10, 20, 30.
N5 NEARER LEVELS IGNORED: the level to sell at must be at least G points away (today 15). G = 25, 40, 60.
Money: live = bought at the ask, sold at the bid one second after the sign, 0.30 charges, 47 trades (39 days); two years = 537 trades, next second's price, 0.51. Control = 3,438 same-side buys every 20 minutes.
PASS: gain above zero when chosen on odd days and judged on even AND the reverse on both sets, 99 % range (five tries, days resampled) leaves out zero on two years, bigger than on the control buys, live not opposite. With and without 8 Dec 10:09.
Description only, not rules: neighbours of the +18 / 10 % lock and of the -10 % stop, to see whether today's steps are a peak or arbitrary.
## Added after seeing the neighbour table (so it is a SIXTH idea, found by looking, 34 settings seen): arm the existing lock at +12 instead of +18.
Looked at again with ranges, odd/even, size of losses, and beside the old floor +10/+3 (E4 of live24dec/11), which was NOT re-tuned.
