# Agent 02 plan, written before seeing any result split by winner or loser (25 Dec 2026)
A. Cause of the price mismatch
 A1 For 334 account trades and 2,000 others (seed 195, one row per distinct purchase = day+contract+t_in, account purchases excluded):
    recorded last print, bid, ask against the archive's last, bid, ask at whole-second shifts -3..+3. Same price = within 0.005.
    Best shift = the shift with the largest share of same prices (tie: smaller median gap). By month, for each of the three prices.
 A2 Every flagged trade gets one cause, tested in this order:
    old price  : the engine's last trade was from an earlier day (trade_age_in > 3600 s)
    basis      : paid is an order-book price (true fill), and the recorded last print is within 1 % of the archive's last at shift -1 or 0
    clock      : the recorded last print is within 0.5 % of an archived last at shift -1, or -2..+1 same price
    wrong price: none of these within +-3 s
 A3 Raw tape, packet by packet, for a handful of flagged purchases (one contract, one minute) to see the order of packets.
B. First mark. Compare: bid at the fill as recorded (entry_bid); archive bid at the end of the fill second (i); the document's first mark (i+1, only seconds with a packet).
   Delay in seconds, difference in % of paid, counts of red.
C. age = 0. Share of held seconds thrown away, are they quieter (bid move, spread), what changes if a carried quote up to 5 s old is allowed.
D. Screen. Settings: ONE screen (the document's), plus ONE repaired screen fixed now, before outcomes:
   ledger gap no; share, longest gap, first second as in the document; price test = recorded last print against the archive's last at shift -1 or 0 (the nearer), limit 1 %; and the engine's last trade not older than 3600 s.
   Winner/loser counts removed, rupees removed, test by whole-day resampling (5,000 draws, seed 195).
   Points 1 to 5 of page one on: all 334, the document's 282, the repaired subset.
