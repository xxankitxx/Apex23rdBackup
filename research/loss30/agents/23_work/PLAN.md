# Agent 23, several accounts side by side. Written before any group result was seen
(seen before: docs/192, reports 14 and 15, and the pair with right ranges: 11 of 30 days lost, +9.0 % a day; early16 6 of 16, +5.2 %).
Money: each account Rs 1 lakh, all-in, its own books, no blocking between accounts. Group result of a day = average of its accounts (= per lakh).
Losing day of the group = the average is zero or below on a day when any member traded. One account of the same total money = the same pool in one account.
Books: one per set of near-identical trades (over 70 % the same trades: the first name in shadow30/ASSIGN.md order stays, never the richer one), 15+ trading days in the last 30. orb_right for Opening range. No comparison books (random_entry, _ctl_, futures_only, straddle_spike, premium_momentum), no accounts.
| # | Idea | Reason | Settings |
|-|-|-|-|
| A | Split the pair | one account misses a signal while the other book holds; two accounts miss nothing but half the money sits idle more | two accounts; second account only takes what the first missed (overflow); same split with the ranges as recorded |
| B | Pair + one more account | a third account cannot block the pair (docs/192: a third BOOK blocks) | partner chosen on the half by most money; fewest group losing days; lowest correlation with positive money |
| C | Best free groups of 2, 3, 4 books, each an account | the owner's question | chosen by money; losing days; steadiness (average over spread) |
| D | One account per family, nothing chosen | no hindsight, pure spreading | 7 families; pair + Leader; pair + Leader + 12-minute breakout |
| E | Groups of the recorded practice accounts | the owner's "group of conductors" | chosen by money; losing days; steadiness |
| F | Share the money equally again each morning, against each account growing alone | after a big win one account carries the group | pair split; pair + Leader; whichever C picks |
| G | Same purchases, different sales, in two accounts | sale luck averages out | apex_edge with edge_gate_only; edge_gate_trail; edge_breakout |
Controls: random groups of the same size from the same books, judged on the unseen half; an IDLE account and a random_entry account as partner; each member's days shuffled (does timing help, or only averaging?); the whole search repeated on data with no edge.
Choice on odd days, judged on even, and the reverse, then early16, then two years where the book exists there.
Dependence: without 17 Nov, 1 Dec, 8 Dec, each and all three.
HOLDS as the brief says. For a group: more money per lakh AND no more losing days than the pair as one account.
Fixed before results: "money" for choosing = a lakh growing with the accounts made equal again each morning (fresh-lakh money is also shown; there a group can never beat its best member, it is an average). apex_edge always stays in the list because it is live. Near copy = 70 % or more of the smaller book's purchases are in the other within 5 seconds, same contract. Two-year stand-ins: apex_edge, spot_pb45, edge_*, spot_dc12_t12, spot_dual (01_work/hist.jsonl), opening range (02_work "right"), orbfade ("far"), Leader copy (07_work, poor).
Changed before any group result was seen: the copy rule above threw out big books because Pullback's few buys are inside them (it kept 27). Now: near copy = 70 % or more of the LARGER book's purchases are shared; apex_edge and c20_9y (the yardstick) stay by name. The full list of 91 is run once as a side check. Practice accounts are nearly all copies by this rule, so idea E uses all 25 that have 20+ days since 17 Nov.
