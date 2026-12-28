# Agent 01, Pullback family. Written before any rule result was seen (only the plain per-book description, d1.py, was seen).
Method: fam.py runs the live entry code (paper.evaluate_spot_breakout, choose_contract, buyer_edge_gate) once a second on (a) 46 taped days,
true prices, bought at the ask one second after the signal, sold at the bid one second after the exit fires, 0.30 % charges; (b) 471 earlier
sessions rebuilt from minute bars (study M's loader), 0.51 % cost. Old and new are BOTH simulated, so they differ only in the rule. First check: does the simulated old book match the record?
Question Q1 (not a rule): same purchases, five different exits: how much of apex_edge's lead is the exit, the gate, luck?

| # | Idea | Reason | Settings | Books |
|-|-|-|-|-|
| A | Pullback's +20 / -10 / 30 min exits on spot_pb45 | its stop is an index level; decay and falling volatility are never stopped, and the lock caps winners near +12, so it wins small and loses big | full; full with 60 min; only the 30-min clock (own stops kept) | spot_pb45 |
| B | The same exits on other books with like entries | if the exit is what earns, it should help any momentum entry; if it only fits these days it will not | one setting | spot_dc12_t12, spot_dc12_t12_first, spot_dual, lvl_trail, edge_gate_only, edge_gate_trail |
| C | Stop and target sized by the option's own expected 15-minute move (index movement x delta / premium), target = 2 x stop | -10 % is 30-40 Nifty points early in the week and about 12 on expiry day: the same number is a wide stop one day and noise the next | stop = 1, 1.5, 2 expected moves | apex_edge (LIVE), edge_bracket_only |
| D | Looser or tighter decay gate | the gate is what separates apex_edge from edge_bracket_only; a looser one adds trades | 0.25, 0.35, 0.7 | apex_edge (LIVE) |
| E | ADDED trade: after a +20 % sale, buy the same side again when Nifty passes the old extreme | a +20 % target leaves a trend that is still going; a new extreme is the sign that it is | within 15, 30, 60 min | apex_edge (LIVE), edge_bracket_only |
| F | ADDED trade: after a quick -10 % stop, buy the other side at once | a break or pullback that fails fast traps its buyers, who must sell | stopped within 5, 10, 30 min | edge_breakout, edge_bracket_only |
| G | spot_pb45 sells when the pullback passes 80 / 90 % of the impulse, not 100 % | the code itself calls the impulse "spent" past 80 % and will not buy there, yet it holds to 100 % | 0.80, 0.90 | spot_pb45 |
| H | No booking at index levels | "BOOK" sells at about +7 while stops cost 11 to 18: the winner is cut, the loser is not | one setting | edge_gate_only, edge_gate_trail |
Control for A, B, C, F, E: random times and sides, six a day, eight seeds, the same rule. For D: dropping / adding the same number of trades at random.
