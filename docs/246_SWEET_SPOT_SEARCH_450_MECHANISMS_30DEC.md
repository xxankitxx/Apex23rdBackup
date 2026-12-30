# The search for the sweet spot: 9 agents, 450 mechanisms (30 December 2026)

Owner's request: find the best way to run the live panel through the day, fewest losses first. No replay. Nothing changed in the live account.
Scripts and full output: `research/sweet50/` (`bench.py`, one folder per agent, `report.txt`, `final.txt`, `old_judge.txt`).

## How it was judged
- 48 recorded sessions, 21 October to 30 December, every trade priced on the recorded bid and ask, charges in. A rule sees only what was known at that second.
- The agents saw 30 sessions. 18 were hidden: the latest 12 and 6 earlier ones. They tried 7,287 variants and kept 50 each, all 450 different.
- Pass mark, written before any result: better score than the pair on the open days; on the hidden days no more losing days, no higher share of losing trades, more money.
- Rules that trade only the pair also faced 471 older sessions (November 2024 to October 2026). The bench reproduces the known 867 lost of 1,455 there.
- The agents could have seen general facts about the recent market from the project's notes; their commands show no use of the hidden sessions.

## What failed: letting other books in
| Best on the 30 open days | Open days | Hidden days |
|-|-|-|
| Ten books, buy only when options are off their half-hour peak | 28 won, 2 lost, +6.85 lakh | 7 won, 11 lost, **-2.16** |
| Pair + Leader, only in a lively market | 26 won, 4 lost, +11.80 | 3 won, 14 lost, +3.30 (-2.55 without the best 3) |
| Timetable of books by the clock | 25 won, 3 lost, +5.76 | 12 won, 6 lost, +0.24 (pair +1.21) |

- 347 of 450 beat the pair on the open days, 81 of those passed on the hidden days. Of the 50 best on the open days only 12 % beat the pair's score on the hidden days; of all 450, 25 %.
  A higher open score went with a slightly lower hidden score (link -0.19).
- On random entries 34 of 450 "passed" the same mark, so passing once is weak evidence.
- Passed by territory: selling 33, the day's account 14, learning 10, today's leaders 7, clock 6, record 4, market 3, agreement 3, price path 1.
- The owner's rules (75 % won, stay while up 80 %) scored below the pair again.

## What held: the pair alone, protecting a good day
162 pair-only rules had a fair test on the older sessions. 13 had fewer losing days, a lower loss rate and more money in all three sets of days. All 13 change selling, or stop or refuse trades; none adds a book.

| | 30 open days | 18 hidden days | 471 older sessions |
|-|-|-|-|
| **Live pair** | 11 days lost, 48 of 111 trades, +3.60 | 6, 31 of 65, +1.21 | 263, 867 of 1,455 (60 %), -1.69 |
| **A. Climb out, then protect** | 7, 41 of 111, +4.09 | 4, 27 of 66, +2.15 | 238, 809 of 1,465 (55 %), +0.18 |
| **B. Pair leaves once up 10 %** | 9, 27 of 74, +3.91 | 4, 23 of 51, +1.55 | 238, 700 of 1,182 (59 %), +0.80 |

- **A:** same purchases as today; only the sale changes. Day above +5 %: sell the next trade at +8 %. Day below zero: sell at the smallest of +5, +8, +10 or +15 % that brings the day back above +1 %. Otherwise the book's own exit. A 10 % stop always.
- **B:** once the pair's own finished paper trades today add up to +10 % or more, nothing more is bought that day.
- Both were among the agents' three nominations, made before judging. 8 of the 27 nominations passed.

## How sure
- Gain over the pair on the older sessions: A +0.40 % a day (90 % range -0.34 to +1.12), B +0.53 % (-0.42 to +1.49). Zero is inside both, so more money is **not proven**.
- Neither makes the older years a real profit, and the losing days stay near half (238 of 468). On random entries they also cut losing days (A 21, B 18, against 23), but A earned less there. So part of the effect is simple arithmetic: a day that stops while ahead ends ahead more often.
- Worst days are unchanged (-22 % and -49 %): a bad opening run is not cured by either.
- **Rejected although best on the 48 days:** A plus "on expiry day hold until +10 % with no stop" (7 losing days of 47, +8.84). On the older sessions it lost 6.00 lakh with a worst day of -101 %.

## Next
Rule A is the candidate, B the simpler reserve. The live pair stays frozen until 25 January.

**Built the same night (owner: "Build the shadow"):** paper account `conductor_cp`, "Live pair, climb out then protect", from 31 December.
- The engine's own rule, run on the bench (`check_cp.py`), gives the table's figures for A exactly on all three sets of days.
- The target is after both charges and needs the order book to cover the whole position. The stop reads the best bid, as on the bench, so a thin book is not taken for a fall.
- One difference: live, the target when the day is down counts the cash left idle by whole lots, so it can be one size larger than on the bench.
- Judged against the live pair to 25 January: fewer losing days, a lower share of losing trades, and no less money.
Rebuild the bench data with `pack.py open`, `pack.py hidden` and `old.py` (about two minutes).
