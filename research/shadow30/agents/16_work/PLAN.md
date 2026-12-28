# Agent 16 plan. Written 24 Dec, about 23:02, after the description by day and family (d1.py), before any rule result.
Units. Family = books sharing one idea (common.py fam()). Family entry = first book of a family to buy a side; copies within 60 s are the same entry.
Accounts and comparison books (random_entry, futures_only) are left out of families. One family holds one trade at a time; entries while it holds are skipped.
Base for every rule = the family's entries with the exit of the book that fired first, walked one at a time. Cost = ask in, bid out one second later, 0.30 %.
Control = random times, random side, at-the-money contract, same days (40 a day), same exits.
E1 HOLD: sell only on the clock, 10 / 30 / 60 min. Reason: most books sell in 1 to 5 min and pay about 0.5 % each time; a longer hold spreads that cost.
E2 BRACKET: stop -10 % with target +20 % / +40 % / none, out 15:15. Reason: option gains are lopsided, a few big ones pay.
E3 TRAIL: sell when the bid is 8 / 15 / 25 % under its best, out 15:15. Reason: keeps big moves without a target.
E4 OTHERS TURN: hold until 2 / 3 / 4 other families bought the opposite side in the last 5 min; stop -20 %, out 15:15. Reason: independent readings turning is new information, price alone is not.
A1 AGREE FILTER: keep an entry only if 1 / 2 / 3 OTHER families bought the same side in the previous 5 min (past only). Reason: independent confirmation. Checks: same number dropped at random, and agreement recounted with every other family's entries shifted in time by a random amount on the same day.
A2 AGREE BOOK (added trades): buy when families buying one side in the last 5 min, minus families buying the other side, reaches 3 / 4 / 5; exit bracket -10/+20/30 min; one trade at a time. Same shifted-times control.
D1 DAY KIND: trade only when (a) the first 30 minutes' range is above the median of the ten sessions before, (b) after 10:30 only on the side Nifty moved from its open, (c) expiry day. Reason: buyers need movement.
M1 BIG-MOVE ENTRY (added): defined below AFTER describing the big moves and BEFORE testing it.
--- added about 23:03, after describing the 30 biggest moves (c1.py), before testing:
Seen: 10 of the 30 biggest moves start between 09:16 and 09:23, when most families are still warming up; later ones usually had many families on both sides at once.
M1 SPEED ENTRY (one trigger, all day from 09:17): Nifty has moved at least 0.20 / 0.25 / 0.30 % within the last 5 minutes (or since the open if younger) AND is at a new high/low of the day. Buy that side, nearest strike at or in the money, once per side per 60 minutes. Exit fixed beforehand: stop 10 % under entry, afterwards 15 % under the best bid, out 15:15. Reason: large orders are split and take 30 to 60 minutes to fill.
Counted: moves caught (bought with at least half of the move left), all trades, false alarms (Nifty goes 40 points against before 80 points for). Control: same number of buys at random times and sides. Expectation: weak (docs/187 H4: 24 opening-range rules failed two years).
Two-year check (471 sessions of minute bars, research/live23dec/N method, cost 0.51 %): M1 as defined on minute closes, buying at the next minute's open; exits E1 to E3 on three simple entries that stand in for the families: 12-minute breakout, first 30-minute range break, random time and side. E4, A1, A2 cannot be expressed there. D1 (a), (b), (c) are checked on those same stand-in entries.
--- correction, about 23:26: corr.py shows Pullback, dual, level-trail and t28 books (and spot_dc12_t12_r002) are the same buys (up to 100 % shared). They are ONE family, "swing". Families merged and E1 to E4 rerun; the first run (families not merged) is kept in v1/ and its conclusions are compared in the report.
--- added 23:52: A1 gets a FOURTH setting (over the limit of three, declared): only the slower families count (those with under 1,000 entries in 30 sessions), because the busy ones agree with everything all day. Setting name "slow1".
