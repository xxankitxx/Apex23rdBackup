# Agent 02 plan, written before any rule result (25 Dec). Books: spot_ft_prem10 (FT), orb_right rebuilt with lib.py (ORB), orbfade, spot_orb45 copies, mem_brk (no trade).
Seen before writing: the description of all trades (d2.py) incl. how cost varies with 15 entry facts. So J1, J2 and J6 are hints taken from the 46 days; for them only the two years are fresh evidence.
Base: FT = its own buys, its +10/-10 bracket. ORB = right range, today's exits. Act one second later, buy at ask, sell at bid.
J1 (FT) late chase: refuse when Nifty already ran >= 20 / 30 / 40 points in the 5 minutes before. Reason: whoever wanted to push has pushed. (hint from data)
J2 (ORB) no drive: refuse when Nifty came less than 10 / 15 / 20 points in the 5 minutes before the break. Reason: a break by drifting has no buyers behind it. (hint)
J3 (FT, ORB) dear against Nifty: refuse when the option rose >= 1.5 / 3 / 5 % more in 2 minutes than its own delta (fitted on the 15 minutes before) times Nifty's move explains. Reason: this is the real meaning of "a little expensive": paying for excitement, not for movement.
J4 (FT, ORB) false-break cut: while the trade has never been 1 % up at the bid, sell when Nifty is 5 / 10 / 15 points back inside the broken level. Reason: straight losers return inside within seconds; no need to wait for -10 %.
J5 (FT, ORB; recorded days only) let the spike settle: if the option rose more than 5 / 8 / 12 % in the last minute, wait up to 3 minutes until its one-minute rise is under 3 % with Nifty still outside, else skip.
J6 (ORB) stop room: a -10 % stop on a 110-rupee option is only 15 to 18 Nifty points, ordinary noise; go deeper in the money (at most 3 strikes) until the option costs 150 / 180 / 210. No trade is refused. (hint)
J7 (FT) whipsaw pause: after two losses running on opposite sides, buy again only when the break is also a 30-minute / 60-minute / whole-day extreme. Reason: 4 Dec, 21 of 31 lost inside one box.
J8 (ORB, new book) second break: ignore the first poke; after Nifty has come back 5 / 10 / 20 points inside, buy when it breaks its first poke's best price. Days that never come back are missed. Reason: the first poke collects stops, the second needs real buyers.
Controls: same count dropped at random (J1 J2 J3 J7); same rule on random_entry or random seconds same day and side (J1 J3 J4 J6 J8).
Judge: odd to even and back, early16, two years, without best day.
