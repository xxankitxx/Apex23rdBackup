# Agent 05, plan. Written after describing the books (desc.py), before any rule result.
Seen so far: on expiry days all nine books take the same 12-minute retests, except nohigh/cheap (skip some) and cheapK (other strike).
On other days nohigh = t28_gap trade for trade (a 50 % pullback is never at its 5-minute high). Normal-day pullbacks lose before costs.
Base for every rule: t28_gap. Candidates: every distinct setup any family book took (setup = day, side, impulse end for pullbacks; day, side, second for retests).
Prices: bought at the ask one second after the trigger, sold at the bid one second after the exit fires, 0.30 % charges; exits = the t28 exits rebuilt on the tape, checked first against t28_gap's own sales.
1 SLOW MOVE (t28_dur20, core, all): a move made slowly has steady buyers, a spike is one order and fades. Minimum 10 / 20 / 30 minutes.
2 ROOM TO MOVE (t28_req, cheap): if Nifty has not lately moved as far as +10 % needs, decay wins. k 0.75 / 1.0 / 1.25.
3 NOT AT ITS HIGH (t28_nohigh, cheap), expiry retests: buying at the top of the last 5 minutes pays for the move already made. 1 / 2 / 4 %.
4 STRIKE on normal days (d46, core, all): a cheaper option moves more per rupee but costs and decays more. Delta 0.46 / at-the-money (nearest strike) / one strike further in. Same signal second, same exits.
5 LAGGING STRIKE on expiry days (cheapK): as built / always nearest strike / always two strikes in the money. If the lag choice is information it must beat fixed strikes.
6 TWO TOGETHER: slow + room, slow + not-at-high, room + not-at-high (built settings).
7 ASK AGAIN instead of throwing the setup away (added trades): room and not-at-high say "not now", the code treats them as "never". Re-check every second for 2 / 5 / 10 minutes and buy when it clears, if the setup is still alive.
8 OPPOSITE SIDE OF A SPIKE (added trades): if fast moves reverse, buy the other way when a fast (< 20 min) move has given back half. Stop = end of the move, target = start of the move (1 setting) and with exits as t28 (2nd).
Judging: Q.judge on day results, odd/even, first/second, early 16; random drop of the same number of trades on the same days (2,000 draws); two-year minute bars for 1, 2, 4, 6, 7, 8 (not 3 and 5: they need seconds). Same filters on random entries as control where the filter can be computed (1 cannot: no impulse).
