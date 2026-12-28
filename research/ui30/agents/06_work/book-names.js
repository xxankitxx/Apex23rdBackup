// Made from the Python table of book names. Do not edit by hand.
(() => {
  const T = Object.freeze({
 "apex_edge": {
  "kind": "book",
  "short": "Pullback",
  "name": "Pullback after a strong Nifty move",
  "what": "Buys when Nifty falls back about half of a strong move of the last 45 minutes; on expiry days it buys a break of the 12-minute range. Sells at +20 %, -10 % or after 30 minutes."
 },
 "edge_gate_only": {
  "kind": "book",
  "short": "Pullback levels",
  "name": "Pullback with index stop and level selling",
  "what": "Pullback's own entries, sold by Nifty's levels and a trailing stop instead of the +20 / -10 % plan."
 },
 "edge_bracket_only": {
  "kind": "book",
  "short": "Pullback ungated",
  "name": "Pullback without the time-decay check",
  "what": "Pullback's selling plan, but it does not ask whether Nifty moves enough to pay for time decay."
 },
 "edge_breakout": {
  "kind": "book",
  "short": "Breakout 20/10",
  "name": "12-minute range break with Pullback's exits",
  "what": "Buys the retest of a 12-minute range break, sells at +20 %, -10 % or after 30 minutes."
 },
 "edge_gate_trail": {
  "kind": "book",
  "short": "Pullback trail",
  "name": "Pullback with a 10 % stop and profit trail",
  "what": "Pullback's entries with a 10 % stop; once 20 % up it keeps most of the best gain."
 },
 "spot_pb45": {
  "kind": "book",
  "short": "Filler pullback",
  "name": "45-minute pullback, every day, index stop",
  "what": "Buys a fall back of half to three quarters of a 45-minute move, expiry days too. The stop is a Nifty level."
 },
 "spot_pb45_r002": {
  "kind": "book",
  "short": "Filler trending",
  "name": "45-minute pullback, only in a trending hour",
  "what": "The 45-minute pullback; on normal days only when the last hour has trended its way."
 },
 "spot_orb45": {
  "kind": "book",
  "short": "Opening range",
  "name": "Break of the first 45 minutes' range",
  "what": "Buys the first break of the 09:15 to 10:00 high or low. Sells at -10 %, at a level, or when Nifty crosses the range."
 },
 "spot_orb45_r002": {
  "kind": "book",
  "short": "Opening trending",
  "name": "First-45-minute break in a trending hour",
  "what": "Opening range; on normal days only when the last hour has trended its way."
 },
 "spot_orb45_r003": {
  "kind": "book",
  "short": "Opening + stocks",
  "name": "First-45-minute break, big stocks agree",
  "what": "Opening range, only when 60 % or more of the big stocks move its way."
 },
 "spot_orb45_r005": {
  "kind": "book",
  "short": "Opening to 14:30",
  "name": "First-45-minute break, no buys from 14:30",
  "what": "Opening range with no purchase at or after 14:30."
 },
 "spot_ft_prem10": {
  "kind": "book",
  "short": "Breakout 10/10",
  "name": "12-minute range break, +10 % / -10 % exit",
  "what": "Buys the first touch of a 12-minute range break and sells at +10 % or -10 %."
 },
 "orbfade": {
  "kind": "book",
  "short": "Opening fade",
  "name": "Bets against the first 15-minute break",
  "what": "Normal days: buys the opposite side of the first break of the 09:15 to 09:30 range."
 },
 "mem_brk": {
  "kind": "book",
  "short": "Memory break",
  "name": "Option climbs back over yesterday's fall",
  "what": "First five minutes only: buys an option that closes back over the top of yesterday's big fall on heavy volume."
 },
 "spot_dc12_t12": {
  "kind": "book",
  "short": "12-min retest",
  "name": "12-minute range break, bought on the retest",
  "what": "Buys after Nifty breaks its 12-minute range, runs on and comes back to the level."
 },
 "spot_dc12_t12_first": {
  "kind": "book",
  "short": "12-min touch",
  "name": "12-minute range break, bought at first touch",
  "what": "Buys the first second Nifty breaks its 12-minute range."
 },
 "spot_dc12_t12_1130": {
  "kind": "book",
  "short": "12-min to 11:30",
  "name": "12-minute retest, expiry buys end at 11:30",
  "what": "The 12-minute retest with no expiry-day purchase from 11:30."
 },
 "spot_dc12_t12_nolock": {
  "kind": "book",
  "short": "12-min no lock",
  "name": "12-minute retest without the profit lock",
  "what": "The 12-minute retest without the lock that guards a gain of 18 % or more."
 },
 "spot_dc12_t12_r002": {
  "kind": "book",
  "short": "12-min trending",
  "name": "12-minute retest, only in a trending hour",
  "what": "The 12-minute retest; on normal days only when the last hour has trended its way."
 },
 "spot_dc12_t12_first_r003": {
  "kind": "book",
  "short": "12-min + stocks",
  "name": "12-minute first touch, big stocks agree",
  "what": "The first-touch break, only when 60 % or more of the big stocks move its way."
 },
 "spot_dual": {
  "kind": "book",
  "short": "Two-way",
  "name": "Pullback, or range break on expiry day",
  "what": "Normal days: the 45-minute pullback. Expiry days: the 12-minute range break on its retest."
 },
 "spot_dual_rg": {
  "kind": "book",
  "short": "Two-way ranging",
  "name": "Pullback or expiry break, skips ranging days",
  "what": "As Two-way, but no pullback is bought while the day has given back most of its move."
 },
 "spot_dual_lvl": {
  "kind": "book",
  "short": "Two-way levels",
  "name": "Pullback or expiry break, sells at levels",
  "what": "As Two-way with the ranging check, and it books the gain when Nifty turns back from a level."
 },
 "lvl_trail": {
  "kind": "book",
  "short": "Level trail",
  "name": "Level selling, 10 % stop and profit trail",
  "what": "Two-way levels with a 10 % stop; once 20 % up it keeps most of the best gain."
 },
 "lvl_trail_be": {
  "kind": "book",
  "short": "Level trail +2",
  "name": "Level trail, keeps +2 % once up 8 %",
  "what": "Level trail that sells at +2 % if a trade that was 8 % up comes back."
 },
 "lvl_trail_re": {
  "kind": "book",
  "short": "Level re-entry",
  "name": "Level trail, stricter about buying again",
  "what": "Level trail that buys the same side again only cheaper or on a stronger signal; expiry trades last 10 minutes at most."
 },
 "lvl_trail_rx": {
  "kind": "book",
  "short": "Level strict",
  "name": "Level trail, strict re-entry after any sale",
  "what": "Level re-entry with the stronger-signal rule after every kind of sale."
 },
 "lvl_trail_rx_c10": {
  "kind": "book",
  "short": "Level strict 10m",
  "name": "Strict re-entry, cheaper for 10 minutes only",
  "what": "Level strict, but the buy-it-cheaper rule lasts 10 minutes, not 30."
 },
 "lvl_trail_rx_be": {
  "kind": "book",
  "short": "Level strict +2",
  "name": "Strict re-entry, keeps +2 % once up 8 %",
  "what": "Level strict that sells at +2 % if a trade that was 8 % up comes back."
 },
 "t28_gap": {
  "kind": "book",
  "short": "Gap guard",
  "name": "Level re-entry, not across a data gap",
  "what": "Level re-entry that ignores a pullback measured across a break of two minutes or more in the data."
 },
 "t28_d46": {
  "kind": "book",
  "short": "Cheaper strike",
  "name": "Level re-entry, aims for a cheaper strike",
  "what": "Level re-entry that aims one step further from the money on normal days."
 },
 "t28_dur20": {
  "kind": "book",
  "short": "Slow big move",
  "name": "Level re-entry, only after a 20-minute move",
  "what": "Level re-entry, only when the big move took 20 minutes or longer."
 },
 "t28_core": {
  "kind": "book",
  "short": "Core three rules",
  "name": "Cheaper strike, gap guard and slow big move",
  "what": "Level re-entry with three rules together: cheaper strike, gap guard, move of 20 minutes or longer."
 },
 "t28_ts": {
  "kind": "book",
  "short": "4-minute test",
  "name": "Level re-entry, out at 4 min if never up 2 %",
  "what": "Level re-entry that sells after 4 minutes if the option has never been 2 % up."
 },
 "t28_fill": {
  "kind": "book",
  "short": "Retest filler",
  "name": "Level re-entry plus quick retest trades",
  "what": "Level re-entry, and in idle time quick range-retest trades sold at +10 % or -7 %."
 },
 "t28_core_fill": {
  "kind": "book",
  "short": "Core + retests",
  "name": "Core three rules plus quick retest trades",
  "what": "Core three rules, and in idle time quick range-retest trades sold at +10 % or -7 %."
 },
 "t28_all": {
  "kind": "book",
  "short": "Core all rules",
  "name": "Core rules, retest trades and 4-minute test",
  "what": "Core three rules, quick retest trades, and out after 4 minutes if never 2 % up."
 },
 "t28_d46_fill": {
  "kind": "book",
  "short": "Cheap + retests",
  "name": "Cheaper strike plus quick retest trades",
  "what": "Cheaper strike, and in idle time quick range-retest trades sold at +10 % or -7 %."
 },
 "t28_gap_ts": {
  "kind": "book",
  "short": "Gap + 4-min test",
  "name": "Gap guard, out at 4 min if never up 2 %",
  "what": "Gap guard that sells after 4 minutes if the option has never been 2 % up."
 },
 "t28_ivfall": {
  "kind": "book",
  "short": "Volatility guard",
  "name": "Gap guard, skips if volatility is falling",
  "what": "Gap guard that refuses an option whose volatility fell 2 % or more in 15 minutes."
 },
 "t28_bidpile": {
  "kind": "book",
  "short": "Crowd guard",
  "name": "Gap guard, skips when buyers crowd in late",
  "what": "Gap guard that refuses an option whose waiting buy orders jumped in the last 30 seconds."
 },
 "t28_st20": {
  "kind": "book",
  "short": "Wide trail",
  "name": "Gap guard with a wider 20-point Nifty trail",
  "what": "Gap guard with a 20-point trailing stop on Nifty instead of 12."
 },
 "t28_nohigh": {
  "kind": "book",
  "short": "Not at its high",
  "name": "Gap guard, skips an option near its high",
  "what": "Gap guard that refuses an option still close to its 5-minute high."
 },
 "t28_req": {
  "kind": "book",
  "short": "Target in reach",
  "name": "Gap guard, only if +10 % is within reach",
  "what": "Gap guard that buys only if +10 % needs no more than Nifty's last 15-minute range."
 },
 "t28_cheap": {
  "kind": "book",
  "short": "Two price checks",
  "name": "Gap guard, not at its high, +10 % in reach",
  "what": "Gap guard with both checks: not near its 5-minute high, and +10 % within reach."
 },
 "t28_cheapK": {
  "kind": "book",
  "short": "Lagging strike",
  "name": "Gap guard, expiry buys the lagging strike",
  "what": "Gap guard that on expiry days picks the strike whose price has lagged Nifty most."
 },
 "t28_fwd": {
  "kind": "book",
  "short": "Option-implied",
  "name": "Gap guard, reads Nifty from option prices",
  "what": "Gap guard whose signals use the Nifty level implied by option prices, not the index itself."
 },
 "t28_mh15": {
  "kind": "book",
  "short": "15-minute limit",
  "name": "Gap guard, out after 15 minutes",
  "what": "Gap guard that sells every trade after 15 minutes."
 },
 "t28_tt8": {
  "kind": "book",
  "short": "Tight trail",
  "name": "Gap guard, tight trail once up 8 %",
  "what": "Gap guard that keeps 70 % of the best gain once 8 % up."
 },
 "ts_c20_9y": {
  "kind": "book",
  "short": "Leader",
  "name": "Leader: joins a strong 20-minute move",
  "what": "Normal days: buys a pullback inside a strong 20-minute move. Expiry days: buys a fast 10-minute range break. Sells at +60 % on expiry days, or a trade stalled 15 minutes on others."
 },
 "c20_9y": {
  "kind": "book",
  "short": "Leader plain",
  "name": "Leader with plain exits",
  "what": "The Leader's purchases without the +60 % target and the 15-minute stall sale."
 },
 "c20_8x": {
  "kind": "book",
  "short": "Leader oldest",
  "name": "Leader, oldest version",
  "what": "The first version of the Leader, before its later fixes and refusals."
 },
 "c20_9x": {
  "kind": "book",
  "short": "Leader parent",
  "name": "Leader without its two entry refusals",
  "what": "The Leader that does not refuse dear volatility or a wall of open interest ahead."
 },
 "c20_9t": {
  "kind": "book",
  "short": "Leader choppy",
  "name": "Leader, trails tightly in a choppy market",
  "what": "Leader parent that guards 60 % of the best gain once 8 % up in a choppy market."
 },
 "c20_9v": {
  "kind": "book",
  "short": "Leader rounds",
  "name": "Leader, sells normal days at round numbers",
  "what": "Leader parent that on normal days books a gain when Nifty turns back from a 50-point level."
 },
 "c20_9e": {
  "kind": "book",
  "short": "Leader 6-point",
  "name": "Leader, 6-point trail on expiry days",
  "what": "Leader parent that on expiry days sells 6 points under the option's best price."
 },
 "c20_9h": {
  "kind": "book",
  "short": "Leader half",
  "name": "Leader, keeps half the gain on expiry days",
  "what": "Leader parent that on expiry days guards half the best gain once 15 % up."
 },
 "c20_9s": {
  "kind": "book",
  "short": "Leader fresh",
  "name": "Leader, refuses a move over 11 minutes old",
  "what": "Leader parent that on normal days refuses a pullback whose move began over 11 minutes ago."
 },
 "c20_9x_r002": {
  "kind": "book",
  "short": "Leader trending",
  "name": "Leader parent, only in a trending hour",
  "what": "Leader parent; on normal days only when the last hour has trended its way."
 },
 "c20_9x_r004": {
  "kind": "book",
  "short": "Leader mornings",
  "name": "Leader parent, mornings only",
  "what": "Leader parent; on normal days no purchase from 12:00."
 },
 "RAW": {
  "kind": "compare",
  "short": "Leader raw copy",
  "name": "Leader parent, copy with no added rules",
  "what": "A copy of Leader parent kept free of any rule added later."
 },
 "fx_c20_9y": {
  "kind": "book",
  "short": "Leader fc sale",
  "name": "Leader, sells when the forecast fades",
  "what": "Leader plain that sells early when the computer forecast for the option fades after a 5 % gain."
 },
 "fr_c20_9y": {
  "kind": "book",
  "short": "Leader fc hold",
  "name": "Leader, holds while the forecast agrees",
  "what": "Leader plain that holds on in profit while the computer forecast still agrees."
 },
 "rx_c20_9y": {
  "kind": "book",
  "short": "Leader buy-back",
  "name": "Leader, buys back if the run looks strong",
  "what": "Leader plain that may buy the same option back within 15 minutes of its own sale."
 },
 "tp_c20_9y": {
  "kind": "book",
  "short": "Leader +60 %",
  "name": "Leader, +60 % target on expiry days",
  "what": "Leader plain that sells at +60 % on expiry days."
 },
 "pgb_c20_9y": {
  "kind": "book",
  "short": "Leader keep 60 %",
  "name": "Leader, normal days keeps 60 % of a gain",
  "what": "Leader plain that on normal days guards 60 % of the best gain once 15 % up."
 },
 "pm_c20_9y": {
  "kind": "book",
  "short": "Leader to 13:30",
  "name": "Leader, no expiry-day buys from 13:30",
  "what": "Leader plain with no expiry-day purchase from 13:30."
 },
 "st15_c20_9y": {
  "kind": "book",
  "short": "Leader stall",
  "name": "Leader, sells trades stalled 15 minutes",
  "what": "Leader plain that on normal days sells a trade that has gone nowhere in 15 minutes."
 },
 "lw_c20_9y": {
  "kind": "book",
  "short": "Leader waits 10s",
  "name": "Leader, waits 10 seconds for an expiry fill",
  "what": "Leader plain that on expiry days waits up to 10 seconds for a price instead of 3."
 },
 "thr_sis": {
  "kind": "book",
  "short": "Bank/Fin surge",
  "name": "Bank Nifty and Fin Nifty surge, eve of expiry",
  "what": "The day before expiry: buys when both sister indices jump together in a minute."
 },
 "thr_hw": {
  "kind": "book",
  "short": "Big-stock surge",
  "name": "Big stocks surge together, eve of expiry",
  "what": "The day before expiry: buys when the big Nifty stocks jump together in a minute."
 },
 "sq_expand": {
  "kind": "book",
  "short": "Quiet box break",
  "name": "Quiet 15-minute box breaks with the day",
  "what": "Buys when a narrow 15-minute range breaks in the direction the day has already taken."
 },
 "rev_fbreak": {
  "kind": "book",
  "short": "Failed break",
  "name": "Failed break of the day's high or low",
  "what": "Normal days: buys the turn when Nifty breaks the day's high or low and falls back inside."
 },
 "ch_break": {
  "kind": "book",
  "short": "10-minute break",
  "name": "New 10-minute extreme that outpays decay",
  "what": "Buys a new 10-minute high or low when Nifty moves enough to pay for the option's time decay."
 },
 "adv_expand": {
  "kind": "book",
  "short": "Market burst",
  "name": "Quiet market bursts, big stocks agree",
  "what": "Buys as a quiet 15 minutes ends, with Bank Nifty and the big stocks moving the same way."
 },
 "itm_vw": {
  "kind": "book",
  "short": "Expiry agreement",
  "name": "Expiry day: call, put and future agree",
  "what": "Expiry days: buys when an in-the-money call, put and the future all sit on one side of their day averages."
 },
 "noise_brk": {
  "kind": "book",
  "short": "Breakout",
  "name": "Nifty leaves its usual range for that time",
  "what": "Normal days: buys with Nifty when it has moved more than is usual by that time of day."
 },
 "ec_noise_brk": {
  "kind": "book",
  "short": "Breakout early",
  "name": "Usual-range break, sold early if down 7 %",
  "what": "The Breakout book, sold if 7 % down in the first 3 minutes."
 },
 "summit_turn": {
  "kind": "book",
  "short": "Confirmed turn",
  "name": "Failed 15-minute break, prices confirm",
  "what": "Buys the turn after a failed 15-minute range break once both options and the future confirm it."
 },
 "m1.5_s0.4": {
  "kind": "book",
  "short": "Push 1.5x 40 %",
  "name": "Futures push 1.5x, 40 % of big stocks join",
  "what": "Buys when Nifty futures move 1.5 times their usual size and 40 % of the big stocks by weight join in."
 },
 "m1.5_s0.5": {
  "kind": "book",
  "short": "Push 1.5x 50 %",
  "name": "Futures push 1.5x, 50 % of big stocks join",
  "what": "Buys when Nifty futures move 1.5 times their usual size and 50 % of the big stocks by weight join in."
 },
 "m1.5_s0.6": {
  "kind": "book",
  "short": "Push 1.5x 60 %",
  "name": "Futures push 1.5x, 60 % of big stocks join",
  "what": "Buys when Nifty futures move 1.5 times their usual size and 60 % of the big stocks by weight join in."
 },
 "m2.0_s0.4": {
  "kind": "book",
  "short": "Push 2x 40 %",
  "name": "Futures push 2x, 40 % of big stocks join",
  "what": "Buys when Nifty futures move twice their usual size and 40 % of the big stocks by weight join in."
 },
 "m2.0_s0.5": {
  "kind": "book",
  "short": "Push 2x 50 %",
  "name": "Futures push 2x, 50 % of big stocks join",
  "what": "Buys when Nifty futures move twice their usual size and 50 % of the big stocks by weight join in."
 },
 "m2.0_s0.6": {
  "kind": "book",
  "short": "Push 2x 60 %",
  "name": "Futures push 2x, 60 % of big stocks join",
  "what": "Buys when Nifty futures move twice their usual size and 60 % of the big stocks by weight join in."
 },
 "m2.5_s0.4": {
  "kind": "book",
  "short": "Push 2.5x 40 %",
  "name": "Futures push 2.5x, 40 % of big stocks join",
  "what": "Buys when Nifty futures move 2.5 times their usual size and 40 % of the big stocks by weight join in."
 },
 "m2.5_s0.5": {
  "kind": "book",
  "short": "Push 2.5x 50 %",
  "name": "Futures push 2.5x, 50 % of big stocks join",
  "what": "Buys when Nifty futures move 2.5 times their usual size and 50 % of the big stocks by weight join in."
 },
 "m2.5_s0.6": {
  "kind": "book",
  "short": "Push 2.5x 60 %",
  "name": "Futures push 2.5x, 60 % of big stocks join",
  "what": "Buys when Nifty futures move 2.5 times their usual size and 60 % of the big stocks by weight join in."
 },
 "gap3_s0.4": {
  "kind": "book",
  "short": "Stocks lead 3",
  "name": "Big stocks run 3 points ahead of futures",
  "what": "Buys when the big stocks point to a Nifty move 3 points larger than futures have made."
 },
 "gap5_s0.4": {
  "kind": "book",
  "short": "Stocks lead 5",
  "name": "Big stocks run 5 points ahead of futures",
  "what": "Buys when the big stocks point to a Nifty move 5 points larger than futures have made."
 },
 "m2.0_s0.5_bookexit": {
  "kind": "book",
  "short": "Push, sellers",
  "name": "Futures push 2x, out when sellers return",
  "what": "Push 2x 50 %, sold when sell orders on the held option build up again while futures stall."
 },
 "m2.0_s0.5_ivinterp": {
  "kind": "book",
  "short": "Push, smooth vol",
  "name": "Futures push 2x, smoother volatility check",
  "what": "Push 2x 50 % with a steadier reading of the option's volatility."
 },
 "m2.0_s0.5_novol": {
  "kind": "book",
  "short": "Push, any volume",
  "name": "Futures push 2x, stock volume not needed",
  "what": "Push 2x 50 % without asking the big stocks to trade more than usual."
 },
 "m2.0_s0.5_trend": {
  "kind": "book",
  "short": "Push with trend",
  "name": "Futures push 2x, with the 30-minute trend",
  "what": "Push 2x 50 %, only in the direction futures have moved for 30 minutes."
 },
 "m2.0_s0.5_d20": {
  "kind": "book",
  "short": "Push, wide stop",
  "name": "Futures push 2x, wider 20-point stop",
  "what": "Push 2x 50 % with a 20-point stop instead of 12."
 },
 "m2.0_s0.5_tvfast": {
  "kind": "book",
  "short": "Push, quick out",
  "name": "Futures push 2x, out fast if stocks turn",
  "what": "Push 2x 50 % that sells sooner when the big stocks turn the other way."
 },
 "m1.5_s0.4_r002": {
  "kind": "book",
  "short": "Push trending",
  "name": "Futures push 1.5x, only in a trending hour",
  "what": "Push 1.5x 40 %; on normal days only when the last hour has trended its way."
 },
 "m1.5_s0.4_r003": {
  "kind": "book",
  "short": "Push + stocks",
  "name": "Futures push 1.5x, 60 % breadth needed",
  "what": "Push 1.5x 40 %, only when 60 % or more of the big stocks move its way."
 },
 "gap3_s0.4_r002": {
  "kind": "book",
  "short": "Lead trending",
  "name": "Big stocks lead by 3, in a trending hour",
  "what": "Stocks lead 3; on normal days only when the last hour has trended its way."
 },
 "gap3_s0.4_r003": {
  "kind": "book",
  "short": "Lead + stocks",
  "name": "Big stocks lead by 3, 60 % breadth needed",
  "what": "Stocks lead 3, only when 60 % or more of the big stocks move its way."
 },
 "straddle_spike": {
  "kind": "book",
  "short": "Price jump",
  "name": "Sudden option price jump, buys that side",
  "what": "Buys the call or put that is driving a sudden rise in the two together."
 },
 "futures_only": {
  "kind": "compare",
  "short": "Compare futures",
  "name": "Comparison: futures push, stocks ignored",
  "what": "Push 2x 50 % without looking at the big stocks. A yardstick, never used for the account."
 },
 "random_entry": {
  "kind": "compare",
  "short": "Compare random",
  "name": "Comparison: buys at random times",
  "what": "Buys at random times on the side of the last minute's move. A yardstick for luck."
 },
 "premium_momentum": {
  "kind": "compare",
  "short": "Compare rising",
  "name": "Comparison: option already rising 5 minutes",
  "what": "Buys an option just because it rose for five minutes. A yardstick."
 },
 "fade_switch": {
  "kind": "book",
  "short": "Follow or fade",
  "name": "Follows or fades a quick 10-point move",
  "what": "After a quick 10-point futures move: goes with it in a wide market, against it in a narrow one."
 },
 "fade_switch_r002": {
  "kind": "book",
  "short": "Follow trending",
  "name": "Follow or fade, only in a trending hour",
  "what": "Follow or fade; on normal days only when the last hour has trended its way."
 },
 "fade20": {
  "kind": "book",
  "short": "Fade 20 minutes",
  "name": "Bets against a stretched 20-minute move",
  "what": "Normal days: buys the opposite side of an unusually large 20-minute move."
 },
 "fade60": {
  "kind": "book",
  "short": "Fade 60 minutes",
  "name": "Bets against a stretched 60-minute move",
  "what": "Normal days: buys the opposite side of an unusually large 60-minute move."
 },
 "fade60x": {
  "kind": "book",
  "short": "Expiry fade 60",
  "name": "Expiry day: bets against a 60-minute move",
  "what": "Expiry days: buys the opposite side of an unusually large 60-minute move."
 },
 "fade3x": {
  "kind": "book",
  "short": "Expiry fades",
  "name": "Expiry day: three ways to bet against a move",
  "what": "Expiry days: the 20-minute, 60-minute and opening-break bets against the move."
 },
 "n01_absorb": {
  "kind": "book",
  "short": "Orders absorbed",
  "name": "Turn after heavy orders fail to move price",
  "what": "Buys the turn when heavy buying or selling barely moves the futures."
 },
 "n01_release": {
  "kind": "book",
  "short": "Absorber gives",
  "name": "Break after the absorbing side gives way",
  "what": "Buys the break when the side that was soaking up heavy orders gives way."
 },
 "n01_ctl_price": {
  "kind": "compare",
  "short": "Compare turn",
  "name": "Comparison: 60-second price turn",
  "what": "Buys a small turn after an 8-point move, using price only. Yardstick for Orders absorbed."
 },
 "n01_ctl_flow": {
  "kind": "compare",
  "short": "Compare orders",
  "name": "Comparison: order imbalance alone",
  "what": "Buys on lopsided orders alone. Yardstick for Orders absorbed."
 },
 "n01_ctl_price_ind": {
  "kind": "compare",
  "short": "Compare turn 2",
  "name": "Comparison: price turn, separate copy",
  "what": "The same price turn, run apart from the order readings."
 },
 "n02_relax": {
  "kind": "book",
  "short": "Push fades",
  "name": "Bets that a sudden push will fade",
  "what": "Buys against a sudden futures push once new orders have stopped and price starts back."
 },
 "n02_ctl_mr": {
  "kind": "compare",
  "short": "Compare 30s turn",
  "name": "Comparison: against a 30-second move",
  "what": "Buys against a plain 30-second move. Yardstick for Push fades."
 },
 "n06_lead": {
  "kind": "book",
  "short": "Stocks join in",
  "name": "Lagging stocks start to join the leaders",
  "what": "Buys when a group of big stocks that was against the leaders begins to follow them."
 },
 "n06_ctl_breadth": {
  "kind": "compare",
  "short": "Compare breadth",
  "name": "Comparison: most big stocks move one way",
  "what": "Buys when 70 % of the big stocks move one way while Nifty is still. Yardstick."
 },
 "s01_transmit": {
  "kind": "book",
  "short": "Stock futs first",
  "name": "Stock futures move before Nifty answers",
  "what": "Buys when the big stocks' futures have moved more than their shares and Nifty explain."
 },
 "s01_ctl_cash": {
  "kind": "compare",
  "short": "Compare shares",
  "name": "Comparison: big shares move alone",
  "what": "Buys on a large move of the big shares alone. Yardstick for Stock futures first."
 },
 "s01_ctl_sfut": {
  "kind": "compare",
  "short": "Compare stk fut",
  "name": "Comparison: stock futures move alone",
  "what": "Buys on a large move of stock futures alone. Yardstick for Stock futures first."
 },
 "s03_recruit": {
  "kind": "book",
  "short": "Stocks recruit",
  "name": "Big stocks pile onto one side, Nifty quiet",
  "what": "Buys when the big stocks swing to one side in 30 seconds while Nifty has hardly moved."
 },
 "p02_clock": {
  "kind": "book",
  "short": "Forecast",
  "name": "Computer forecast favours the option",
  "what": "Buys when the 5-minute computer forecast is among its stronger readings."
 },
 "p02_top1": {
  "kind": "book",
  "short": "Forecast top 1 %",
  "name": "Computer forecast, strongest 1 % only",
  "what": "Buys only on the strongest one in a hundred forecast readings."
 },
 "p02_ctl_mom": {
  "kind": "compare",
  "short": "Compare 30s move",
  "name": "Comparison: joins a 30-second move",
  "what": "Buys with a 30-second futures move. Yardstick for the forecast books."
 },
 "p05_adaptive": {
  "kind": "book",
  "short": "Forecast learns",
  "name": "Computer forecast, corrected during the day",
  "what": "The Forecast book with its reading corrected by how the day's earlier forecasts turned out."
 },
 "conductor": {
  "kind": "account",
  "short": "Live account",
  "name": "Live account: Pullback, then Opening range",
  "what": "From 24 Dec it follows Pullback first and Opening range second, refuses nothing and sells when they sell."
 },
 "conductor_sl": {
  "kind": "account",
  "short": "Side rest",
  "name": "Account: rests a side after its losses",
  "what": "The older account that stops buying calls or puts while that side has mostly lost."
 },
 "conductor_wp60": {
  "kind": "account",
  "short": "15-min pause",
  "name": "Account: pauses after a loss on each side",
  "what": "The older account that waits 15 minutes after losing on both sides in a row."
 },
 "conductor_d1": {
  "kind": "account",
  "short": "Adds surges",
  "name": "Account: adds the eve-of-expiry surges",
  "what": "The older account plus Bank/Fin surge and Big-stock surge."
 },
 "conductor_fd": {
  "kind": "account",
  "short": "Adds fades",
  "name": "Account: adds three bets against the move",
  "what": "The older account plus Fade 20 minutes, Fade 60 minutes and Opening fade."
 },
 "conductor_fo": {
  "kind": "account",
  "short": "Fades only",
  "name": "Account: only the two normal-day fades",
  "what": "Trades Fade 20 minutes and Fade 60 minutes and nothing else."
 },
 "conductor_xs": {
  "kind": "account",
  "short": "Expiry switch",
  "name": "Account: may switch to fades on expiry",
  "what": "The older account that on expiry days uses its own books or Expiry fades, whichever did better lately. From 2 to 24 December its purchases were the same as Main books."
 },
 "conductor_rt": {
  "kind": "account",
  "short": "Choppy first",
  "name": "Account: Leader choppy gets first place",
  "what": "The older account in which Leader choppy wins when several books signal together. From 2 to 24 December its purchases were the same as Main books."
 },
 "conductor_v1": {
  "kind": "account",
  "short": "Five Leaders",
  "name": "Account: five Leader books, no checks",
  "what": "The account as it traded until 16 November."
 },
 "conductor_candidate": {
  "kind": "account",
  "short": "17 Nov plan",
  "name": "Account: the book list planned for 17 Nov",
  "what": "The list of books proposed on 16 November, kept to see how it would have done."
 },
 "conductor_m": {
  "kind": "account",
  "short": "Main books",
  "name": "Account: main books only, no fillers",
  "what": "Leader, Pullback, Breakout and Opening range, first signal wins, with no idle-time books."
 },
 "conductor_g1": {
  "kind": "account",
  "short": "Room to level",
  "name": "Account: needs room to the next level",
  "what": "The older account; on normal days no purchase when a Nifty level is too close ahead."
 },
 "conductor_g2": {
  "kind": "account",
  "short": "Room to extreme",
  "name": "Account: needs room to the day's high or low",
  "what": "The older account; no purchase when the day's high or low is too close ahead."
 },
 "conductor_g3": {
  "kind": "account",
  "short": "VIX guard",
  "name": "Account: buys no put after VIX has fallen",
  "what": "The older account; no put when India VIX fell in the last five minutes."
 },
 "conductor_g4": {
  "kind": "account",
  "short": "Quiet guard",
  "name": "Account: skips an option that is too quiet",
  "what": "The older account; no purchase when the option's price has hardly moved for five minutes."
 },
 "conductor_f1": {
  "kind": "account",
  "short": "Adds retests",
  "name": "Account: adds quiet retests near expiry",
  "what": "The older account plus the 12-minute retest in the last two sessions of a contract."
 },
 "conductor_f2": {
  "kind": "account",
  "short": "Adds open fade",
  "name": "Account: adds the opening fade when idle",
  "what": "The older account plus Opening fade after 30 minutes without a trade. From 2 to 24 December its purchases were the same as Main books."
 },
 "conductor_f3": {
  "kind": "account",
  "short": "Adds filler",
  "name": "Account: adds the quick retest filler",
  "what": "The older account plus Retest filler on the right side of the day's average price."
 },
 "conductor_f4": {
  "kind": "account",
  "short": "Adds 30-s turns",
  "name": "Account: adds 30-second turns, ranging days",
  "what": "The older account plus the 30-second turn while the day is ranging."
 },
 "conductor_f5": {
  "kind": "account",
  "short": "Adds forecasts",
  "name": "Account: adds the strongest forecasts",
  "what": "The older account plus Forecast top 1 %."
 },
 "conductor_f6": {
  "kind": "account",
  "short": "Adds push fades",
  "name": "Account: adds push fades from 13:30",
  "what": "The older account plus Push fades from 13:30."
 },
 "conductor_f7": {
  "kind": "account",
  "short": "Adds box breaks",
  "name": "Account: adds quiet box breaks",
  "what": "The older account plus Quiet box break."
 },
 "conductor_f8": {
  "kind": "account",
  "short": "Adds failed brk",
  "name": "Account: adds failed breaks of the day",
  "what": "The older account plus Failed break."
 },
 "conductor_ts": {
  "kind": "account",
  "short": "Leader first",
  "name": "Account: led by the +60 % target Leader",
  "what": "The older account led by the Leader with the +60 % expiry target. From 2 to 24 December its purchases were the same as Main books."
 },
 "conductor_alt": {
  "kind": "account",
  "short": "Other Leader",
  "name": "Account: led by the other Leader version",
  "what": "The older account led by whichever of Leader stall and Leader plain is not in use. From 2 to 24 December its purchases were the same as Main books."
 },
 "conductor_nd": {
  "kind": "account",
  "short": "Normal days",
  "name": "Account: two retest books, normal days only",
  "what": "Trades Option-implied and Retest filler on normal days, nothing on expiry days."
 },
 "conductor_rg": {
  "kind": "account",
  "short": "Was day-type",
  "name": "Account: four books, was split by day type",
  "what": "Until 26 November it used different books on expiry and normal days; since 3 December it trades the four main books."
 },
 "conductor_av": {
  "kind": "account",
  "short": "5-day average",
  "name": "Account: Leader only near the 5-day average",
  "what": "The four-book account that takes the Leader only close beside the five-day average price."
 },
 "conductor_p1": {
  "kind": "account",
  "short": "Four + forecast",
  "name": "Account: four books plus top forecasts",
  "what": "The four-book account plus Forecast top 1 %."
 },
 "conductor_cy": {
  "kind": "account",
  "short": "Plain Leader",
  "name": "Account: four books with the plain Leader",
  "what": "The four-book account with Leader plain in the Leader's place."
 },
 "conductor_fl": {
  "kind": "account",
  "short": "Switches side",
  "name": "Account: switches when the Leader disagrees",
  "what": "The four-book account that drops a losing trade when the Leader signals the other side."
 },
 "conductor_c9s": {
  "kind": "account",
  "short": "Fresh Leader",
  "name": "Account: four books with the fresh Leader",
  "what": "The four-book account with Leader fresh in the Leader's place."
 },
 "conductor_cxe": {
  "kind": "account",
  "short": "Leader by day",
  "name": "Account: Leader version chosen by day type",
  "what": "The four-book account with the Leader on expiry days and Leader fresh on other days."
 },
 "conductor_four": {
  "kind": "account",
  "short": "Four books",
  "name": "Account: the four books, as until 15 Dec",
  "what": "Leader, Opening range, Pullback and Breakout, exactly as the live account traded until 15 December."
 },
 "conductor_alpha": {
  "kind": "account",
  "short": "Four + six rules",
  "name": "Account: four books, filler and six rules",
  "what": "The four books and the filler under six extra refusals."
 },
 "conductor_s17": {
  "kind": "account",
  "short": "As on 17 Dec",
  "name": "Account: live rules as on 17 December",
  "what": "The live account exactly as it traded on 17 December."
 },
 "conductor_y23": {
  "kind": "account",
  "short": "As on 23 Dec",
  "name": "Account: live rules as on 23 December",
  "what": "The live account exactly as it traded on 23 December, before it became the pair."
 },
 "conductor_pf": {
  "kind": "account",
  "short": "Pair + floor",
  "name": "Live pair with a +3 % profit floor",
  "what": "The live pair; once a trade is 10 % up it is sold if it falls back to +3 %."
 },
 "conductor_p4": {
  "kind": "account",
  "short": "Pair + two",
  "name": "Live pair plus the Leader and the Breakout",
  "what": "The live pair, then Leader and Breakout; a book rests for the day after two losing trades."
 },
 "conductor_pp": {
  "kind": "account",
  "short": "Pair, 20 % plan",
  "name": "Live pair, Opening range on Pullback's exits",
  "what": "The live pair with Opening range trades sold at +20 %, -10 % or after 30 minutes."
 },
 "conductor_pl": {
  "kind": "account",
  "short": "Pair, not late",
  "name": "Live pair, no late Opening range buys",
  "what": "The live pair; no Opening range trade once Nifty is 0.5 % from its open that way."
 },
 "trial_summit": {
  "kind": "account",
  "short": "Summit",
  "name": "Summit: four books, filler, many refusals",
  "what": "The account that was live from 16 December, without the later additions."
 },
 "trial_plan_pressure": {
  "kind": "account",
  "short": "Summit exits",
  "name": "Summit with planned exits and a turn check",
  "what": "Summit plus its own selling plans and a sale when Confirmed turn signals against the trade."
 },
 "trial_entry": {
  "kind": "account",
  "short": "Summit entry",
  "name": "Summit with an extra check before buying",
  "what": "Summit plus a check of recent price paths and index support before each purchase."
 }
});
  const get = (c, k) => typeof c === 'string' && Object.hasOwn(T, c) ? T[c][k] : (c ? String(c) : 'book not recorded');
  window.ApexBooks = Object.freeze({ table: T, name: c => get(c, 'name'), short: c => get(c, 'short'),
    what: c => typeof c === 'string' && Object.hasOwn(T, c) ? T[c].what : '',
    text: s => String(s ?? '').replace(/[A-Za-z][\w.]*/g, w => Object.hasOwn(T, w) ? T[w].name : w) });
})();
