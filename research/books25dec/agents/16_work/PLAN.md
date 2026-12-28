# Agent 16 plan (written before any result)
No new trading rule is tried (rule ideas: 0). Every check compares a recorded entry with the book's own written rule.
A. Pullback family (spot_pb45, spot_dual*, lvl_trail*, edge_gate/bracket, apex_edge, t28_*): rebuild the 45-min window once a second from recorded Nifty with separate code. Per entry: impulse >= 60, depth 50-78 %, never deeper than 80 %, extreme 30 s old, side = last extreme, once per impulse, stored origin / extreme against the rebuilt ones, seconds late.
B. 12-min break books (spot_ft_prem10, edge_breakout, expiry-day half of the dual books, fillers): rebuild the 12-min range; first touch or run 5 / come back to 2 / not lost by 3 / 300 s.
C. straddle_spike, premium_momentum: leg rise over 5 min against its floor.
D. m*_s*, gap*, futures_only: futures z, 15-s move, synchrony from the photograph saved with the trade; can the conditions hold together?
E. Conditions met and not bought: list signals of the rebuild with the book flat and no trade within 60 s; look for the reason.
F. State left over after a refused or lapsed signal (pb_done, armed, fill): find real cases.
G. Copies: for each pair with > 90 % the same trades, find which setting differs and count how often it changed a trade.
A mismatch counts as a fault only after the seconds around it were looked at by hand.
Added after part A: pullback mismatches were traced to the opening price check, a pre-open price and lapsed buys; part B compares the level written in the reason text with the rebuilt 12-min high / low.
Added: the per-minute decay used by straddle_spike and by the live book's gate is the yearly figure / 365 / 375. On expiry day the clock runs in calendar minutes (/ 1440). Check with the option prices themselves (model price now against model price one minute later), then count which entries turn on it.
