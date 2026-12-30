"""The one table of book and account names. Every label on the screen, in a remark or in a report comes from here.

code | kind | short (16 characters at most) | name (45 at most) | what it does, one sentence
kind: book, compare (a comparison book), account.
Display only: nothing that decides a trade may read this file.
A new book needs a row here, then `py -3.13 -m apex.book_names` rewrites apex/static/book-names.js, the same table for the
page. tests/test_book_names.py fails when a book has no row or when the page's file is out of date."""
import json
import os
import re

TABLE = r"""
apex_edge|book|Pullback|Pullback after a strong Nifty move|Buys when Nifty falls back about half of a strong move of the last 45 minutes; on expiry days it buys a break of the 12-minute range. Sells at +20 %, -10 % or after 30 minutes.
edge_gate_only|book|Pullback levels|Pullback with index stop and level selling|Pullback's own entries, sold by Nifty's levels and a trailing stop instead of the +20 / -10 % plan.
edge_bracket_only|book|Pullback ungated|Pullback without the time-decay check|Pullback's selling plan, but it does not ask whether Nifty moves enough to pay for time decay.
edge_breakout|book|Breakout 20/10|12-minute range break with Pullback's exits|Buys the retest of a 12-minute range break, sells at +20 %, -10 % or after 30 minutes.
edge_gate_trail|book|Pullback trail|Pullback with a 10 % stop and profit trail|Pullback's entries with a 10 % stop; once 20 % up it keeps most of the best gain.
spot_pb45|book|Filler pullback|45-minute pullback, every day, index stop|Buys a fall back of half to three quarters of a 45-minute move, expiry days too. The stop is a Nifty level.
spot_pb45_r002|book|Filler trending|45-minute pullback, only in a trending hour|The 45-minute pullback; on normal days only when the last hour has trended its way.
spot_orb45|book|Opening range|Break of the first 45 minutes' range|Buys the first break of the 09:15 to 10:00 high or low. Sells at -10 %, at a level, or when Nifty crosses the range.
spot_orb45_r002|book|Opening trending|First-45-minute break in a trending hour|Opening range; on normal days only when the last hour has trended its way.
spot_orb45_r003|book|Opening + stocks|First-45-minute break, big stocks agree|Opening range, only when 60 % or more of the big stocks move its way.
spot_orb45_r005|book|Opening to 14:30|First-45-minute break, no buys from 14:30|Opening range with no purchase at or after 14:30.
spot_ft_prem10|book|Breakout 10/10|12-minute range break, +10 % / -10 % exit|Buys the first touch of a 12-minute range break and sells at +10 % or -10 %.
orbfade|book|Opening fade|Bets against the first 15-minute break|Normal days: buys the opposite side of the first break of the 09:15 to 09:30 range.
mem_brk|book|Memory break|Option climbs back over yesterday's fall|First five minutes only: buys an option that closes back over the top of yesterday's big fall on heavy volume.
mem_day|book|Memory all day|Option explodes back over a recent fall|All day: buys the at-the-money option when a contract closes 20 % over the top of a fall from today or the last three sessions, on heavy volume. Once 3 % up, sells 2 points under its best.
spot_dc12_t12|book|12-min retest|12-minute range break, bought on the retest|Buys after Nifty breaks its 12-minute range, runs on and comes back to the level.
spot_dc12_t12_first|book|12-min touch|12-minute range break, bought at first touch|Buys the first second Nifty breaks its 12-minute range.
spot_dc12_t12_1130|book|12-min to 11:30|12-minute retest, expiry buys end at 11:30|The 12-minute retest with no expiry-day purchase from 11:30.
spot_dc12_t12_nolock|book|12-min no lock|12-minute retest without the profit lock|The 12-minute retest without the lock that guards a gain of 18 % or more.
spot_dc12_t12_r002|book|12-min trending|12-minute retest, only in a trending hour|The 12-minute retest; on normal days only when the last hour has trended its way.
spot_dc12_t12_first_r003|book|12-min + stocks|12-minute first touch, big stocks agree|The first-touch break, only when 60 % or more of the big stocks move its way.
spot_dual|book|Two-way|Pullback, or range break on expiry day|Normal days: the 45-minute pullback. Expiry days: the 12-minute range break on its retest.
spot_dual_rg|book|Two-way ranging|Pullback or expiry break, skips ranging days|As Two-way, but no pullback is bought while the day has given back most of its move.
spot_dual_lvl|book|Two-way levels|Pullback or expiry break, sells at levels|As Two-way with the ranging check, and it books the gain when Nifty turns back from a level.
lvl_trail|book|Level trail|Level selling, 10 % stop and profit trail|Two-way levels with a 10 % stop; once 20 % up it keeps most of the best gain.
lvl_trail_be|book|Level trail +2|Level trail, keeps +2 % once up 8 %|Level trail that sells at +2 % if a trade that was 8 % up comes back.
lvl_trail_re|book|Level re-entry|Level trail, stricter about buying again|Level trail that buys the same side again only cheaper or on a stronger signal; expiry trades last 10 minutes at most.
lvl_trail_rx|book|Level strict|Level trail, strict re-entry after any sale|Level re-entry with the stronger-signal rule after every kind of sale.
lvl_trail_rx_c10|book|Level strict 10m|Strict re-entry, cheaper for 10 minutes only|Level strict, but the buy-it-cheaper rule lasts 10 minutes, not 30.
lvl_trail_rx_be|book|Level strict +2|Strict re-entry, keeps +2 % once up 8 %|Level strict that sells at +2 % if a trade that was 8 % up comes back.
t28_gap|book|Gap guard|Level re-entry, not across a data gap|Level re-entry that ignores a pullback measured across a break of two minutes or more in the data.
t28_d46|book|Cheaper strike|Level re-entry, aims for a cheaper strike|Level re-entry that aims one step further from the money on normal days.
t28_dur20|book|Slow big move|Level re-entry, only after a 20-minute move|Level re-entry, only when the big move took 20 minutes or longer.
t28_core|book|Core three rules|Cheaper strike, gap guard and slow big move|Level re-entry with three rules together: cheaper strike, gap guard, move of 20 minutes or longer.
t28_ts|book|4-minute test|Level re-entry, out at 4 min if never up 2 %|Level re-entry that sells after 4 minutes if the option has never been 2 % up.
t28_fill|book|Retest filler|Level re-entry plus quick retest trades|Level re-entry, and in idle time quick range-retest trades sold at +10 % or -7 %.
t28_core_fill|book|Core + retests|Core three rules plus quick retest trades|Core three rules, and in idle time quick range-retest trades sold at +10 % or -7 %.
t28_all|book|Core all rules|Core rules, retest trades and 4-minute test|Core three rules, quick retest trades, and out after 4 minutes if never 2 % up.
t28_d46_fill|book|Cheap + retests|Cheaper strike plus quick retest trades|Cheaper strike, and in idle time quick range-retest trades sold at +10 % or -7 %.
t28_gap_ts|book|Gap + 4-min test|Gap guard, out at 4 min if never up 2 %|Gap guard that sells after 4 minutes if the option has never been 2 % up.
t28_ivfall|book|Volatility guard|Gap guard, skips if volatility is falling|Gap guard that refuses an option whose volatility fell 2 % or more in 15 minutes.
t28_bidpile|book|Crowd guard|Gap guard, skips when buyers crowd in late|Gap guard that refuses an option whose waiting buy orders jumped in the last 30 seconds.
t28_st20|book|Wide trail|Gap guard with a wider 20-point Nifty trail|Gap guard with a 20-point trailing stop on Nifty instead of 12.
t28_nohigh|book|Not at its high|Gap guard, skips an option near its high|Gap guard that refuses an option still close to its 5-minute high.
t28_req|book|Target in reach|Gap guard, only if +10 % is within reach|Gap guard that buys only if +10 % needs no more than Nifty's last 15-minute range.
t28_cheap|book|Two price checks|Gap guard, not at its high, +10 % in reach|Gap guard with both checks: not near its 5-minute high, and +10 % within reach.
t28_cheapK|book|Lagging strike|Gap guard, expiry buys the lagging strike|Gap guard that on expiry days picks the strike whose price has lagged Nifty most.
t28_fwd|book|Option-implied|Gap guard, reads Nifty from option prices|Gap guard whose signals use the Nifty level implied by option prices, not the index itself.
t28_mh15|book|15-minute limit|Gap guard, out after 15 minutes|Gap guard that sells every trade after 15 minutes.
t28_tt8|book|Tight trail|Gap guard, tight trail once up 8 %|Gap guard that keeps 70 % of the best gain once 8 % up.
ts_c20_9y|book|Leader|Leader: joins a strong 20-minute move|Normal days: buys a pullback inside a strong 20-minute move. Expiry days: buys a fast 10-minute range break. Sells at +60 % on expiry days, or a trade stalled 15 minutes on others.
c20_9y|book|Leader plain|Leader with plain exits|The Leader's purchases without the +60 % target and the 15-minute stall sale.
c20_8x|book|Leader oldest|Leader, oldest version|The first version of the Leader, before its later fixes and refusals.
c20_9x|book|Leader parent|Leader without its two entry refusals|The Leader that does not refuse dear volatility or a wall of open interest ahead.
c20_9t|book|Leader choppy|Leader, trails tightly in a choppy market|Leader parent that guards 60 % of the best gain once 8 % up in a choppy market.
c20_9v|book|Leader rounds|Leader, sells normal days at round numbers|Leader parent that on normal days books a gain when Nifty turns back from a 50-point level.
c20_9e|book|Leader 6-point|Leader, 6-point trail on expiry days|Leader parent that on expiry days sells 6 points under the option's best price.
c20_9h|book|Leader half|Leader, keeps half the gain on expiry days|Leader parent that on expiry days guards half the best gain once 15 % up.
c20_9s|book|Leader fresh|Leader, refuses a move over 11 minutes old|Leader parent that on normal days refuses a pullback whose move began over 11 minutes ago.
c20_9x_r002|book|Leader trending|Leader parent, only in a trending hour|Leader parent; on normal days only when the last hour has trended its way.
c20_9x_r004|book|Leader mornings|Leader parent, mornings only|Leader parent; on normal days no purchase from 12:00.
RAW|compare|Leader raw copy|Leader parent, copy with no added rules|A copy of Leader parent kept free of any rule added later.
fx_c20_9y|book|Leader fc sale|Leader, sells when the forecast fades|Leader plain that sells early when the computer forecast for the option fades after a 5 % gain.
fr_c20_9y|book|Leader fc hold|Leader, holds while the forecast agrees|Leader plain that holds on in profit while the computer forecast still agrees.
rx_c20_9y|book|Leader buy-back|Leader, buys back if the run looks strong|Leader plain that may buy the same option back within 15 minutes of its own sale.
tp_c20_9y|book|Leader +60 %|Leader, +60 % target on expiry days|Leader plain that sells at +60 % on expiry days.
pgb_c20_9y|book|Leader keep 60 %|Leader, normal days keeps 60 % of a gain|Leader plain that on normal days guards 60 % of the best gain once 15 % up.
pm_c20_9y|book|Leader to 13:30|Leader, no expiry-day buys from 13:30|Leader plain with no expiry-day purchase from 13:30.
st15_c20_9y|book|Leader stall|Leader, sells trades stalled 15 minutes|Leader plain that on normal days sells a trade that has gone nowhere in 15 minutes.
lw_c20_9y|book|Leader waits 10s|Leader, waits 10 seconds for an expiry fill|Leader plain that on expiry days waits up to 10 seconds for a price instead of 3.
thr_sis|book|Bank/Fin surge|Bank Nifty and Fin Nifty surge, eve of expiry|The day before expiry: buys when both sister indices jump together in a minute.
thr_hw|book|Big-stock surge|Big stocks surge together, eve of expiry|The day before expiry: buys when the big Nifty stocks jump together in a minute.
sq_expand|book|Quiet box break|Quiet 15-minute box breaks with the day|Buys when a narrow 15-minute range breaks in the direction the day has already taken.
rev_fbreak|book|Failed break|Failed break of the day's high or low|Normal days: buys the turn when Nifty breaks the day's high or low and falls back inside.
ch_break|book|10-minute break|New 10-minute extreme that outpays decay|Buys a new 10-minute high or low when Nifty moves enough to pay for the option's time decay.
adv_expand|book|Market burst|Quiet market bursts, big stocks agree|Buys as a quiet 15 minutes ends, with Bank Nifty and the big stocks moving the same way.
itm_vw|book|Expiry agreement|Expiry day: call, put and future agree|Expiry days: buys when an in-the-money call, put and the future all sit on one side of their day averages.
noise_brk|book|Breakout|Nifty leaves its usual range for that time|Normal days: buys with Nifty when it has moved more than is usual by that time of day.
ec_noise_brk|book|Breakout early|Usual-range break, sold early if down 7 %|The Breakout book, sold if 7 % down in the first 3 minutes.
summit_turn|book|Confirmed turn|Failed 15-minute break, prices confirm|Buys the turn after a failed 15-minute range break once both options and the future confirm it.
m1.5_s0.4|book|Push 1.5x 40 %|Futures push 1.5x, 40 % of big stocks join|Buys when Nifty futures move 1.5 times their usual size and 40 % of the big stocks by weight join in.
m1.5_s0.5|book|Push 1.5x 50 %|Futures push 1.5x, 50 % of big stocks join|Buys when Nifty futures move 1.5 times their usual size and 50 % of the big stocks by weight join in.
m1.5_s0.6|book|Push 1.5x 60 %|Futures push 1.5x, 60 % of big stocks join|Buys when Nifty futures move 1.5 times their usual size and 60 % of the big stocks by weight join in.
m2.0_s0.4|book|Push 2x 40 %|Futures push 2x, 40 % of big stocks join|Buys when Nifty futures move twice their usual size and 40 % of the big stocks by weight join in.
m2.0_s0.5|book|Push 2x 50 %|Futures push 2x, 50 % of big stocks join|Buys when Nifty futures move twice their usual size and 50 % of the big stocks by weight join in.
m2.0_s0.6|book|Push 2x 60 %|Futures push 2x, 60 % of big stocks join|Buys when Nifty futures move twice their usual size and 60 % of the big stocks by weight join in.
m2.5_s0.4|book|Push 2.5x 40 %|Futures push 2.5x, 40 % of big stocks join|Buys when Nifty futures move 2.5 times their usual size and 40 % of the big stocks by weight join in.
m2.5_s0.5|book|Push 2.5x 50 %|Futures push 2.5x, 50 % of big stocks join|Buys when Nifty futures move 2.5 times their usual size and 50 % of the big stocks by weight join in.
m2.5_s0.6|book|Push 2.5x 60 %|Futures push 2.5x, 60 % of big stocks join|Buys when Nifty futures move 2.5 times their usual size and 60 % of the big stocks by weight join in.
gap3_s0.4|book|Stocks lead 3|Big stocks run 3 points ahead of futures|Buys when the big stocks point to a Nifty move 3 points larger than futures have made.
gap5_s0.4|book|Stocks lead 5|Big stocks run 5 points ahead of futures|Buys when the big stocks point to a Nifty move 5 points larger than futures have made.
m2.0_s0.5_bookexit|book|Push, sellers|Futures push 2x, out when sellers return|Push 2x 50 %, sold when sell orders on the held option build up again while futures stall.
m2.0_s0.5_ivinterp|book|Push, smooth vol|Futures push 2x, smoother volatility check|Push 2x 50 % with a steadier reading of the option's volatility.
m2.0_s0.5_novol|book|Push, any volume|Futures push 2x, stock volume not needed|Push 2x 50 % without asking the big stocks to trade more than usual.
m2.0_s0.5_trend|book|Push with trend|Futures push 2x, with the 30-minute trend|Push 2x 50 %, only in the direction futures have moved for 30 minutes.
m2.0_s0.5_d20|book|Push, wide stop|Futures push 2x, wider 20-point stop|Push 2x 50 % with a 20-point stop instead of 12.
m2.0_s0.5_tvfast|book|Push, quick out|Futures push 2x, out fast if stocks turn|Push 2x 50 % that sells sooner when the big stocks turn the other way.
m1.5_s0.4_r002|book|Push trending|Futures push 1.5x, only in a trending hour|Push 1.5x 40 %; on normal days only when the last hour has trended its way.
m1.5_s0.4_r003|book|Push + stocks|Futures push 1.5x, 60 % breadth needed|Push 1.5x 40 %, only when 60 % or more of the big stocks move its way.
gap3_s0.4_r002|book|Lead trending|Big stocks lead by 3, in a trending hour|Stocks lead 3; on normal days only when the last hour has trended its way.
gap3_s0.4_r003|book|Lead + stocks|Big stocks lead by 3, 60 % breadth needed|Stocks lead 3, only when 60 % or more of the big stocks move its way.
straddle_spike|book|Price jump|Sudden option price jump, buys that side|Buys the call or put that is driving a sudden rise in the two together.
futures_only|compare|Compare futures|Comparison: futures push, stocks ignored|Push 2x 50 % without looking at the big stocks. A yardstick, never used for the account.
random_entry|compare|Compare random|Comparison: buys at random times|Buys at random times on the side of the last minute's move. A yardstick for luck.
premium_momentum|compare|Compare rising|Comparison: option already rising 5 minutes|Buys an option just because it rose for five minutes. A yardstick.
fade_switch|book|Follow or fade|Follows or fades a quick 10-point move|After a quick 10-point futures move: goes with it in a wide market, against it in a narrow one.
fade_switch_r002|book|Follow trending|Follow or fade, only in a trending hour|Follow or fade; on normal days only when the last hour has trended its way.
fade20|book|Fade 20 minutes|Bets against a stretched 20-minute move|Normal days: buys the opposite side of an unusually large 20-minute move.
fade60|book|Fade 60 minutes|Bets against a stretched 60-minute move|Normal days: buys the opposite side of an unusually large 60-minute move.
fade60x|book|Expiry fade 60|Expiry day: bets against a 60-minute move|Expiry days: buys the opposite side of an unusually large 60-minute move.
fade3x|book|Expiry fades|Expiry day: three ways to bet against a move|Expiry days: the 20-minute, 60-minute and opening-break bets against the move.
n01_absorb|book|Orders absorbed|Turn after heavy orders fail to move price|Buys the turn when heavy buying or selling barely moves the futures.
n01_release|book|Absorber gives|Break after the absorbing side gives way|Buys the break when the side that was soaking up heavy orders gives way.
n01_ctl_price|compare|Compare turn|Comparison: 60-second price turn|Buys a small turn after an 8-point move, using price only. Yardstick for Orders absorbed.
n01_ctl_flow|compare|Compare orders|Comparison: order imbalance alone|Buys on lopsided orders alone. Yardstick for Orders absorbed.
n01_ctl_price_ind|compare|Compare turn 2|Comparison: price turn, separate copy|The same price turn, run apart from the order readings.
n02_relax|book|Push fades|Bets that a sudden push will fade|Buys against a sudden futures push once new orders have stopped and price starts back.
n02_ctl_mr|compare|Compare 30s turn|Comparison: against a 30-second move|Buys against a plain 30-second move. Yardstick for Push fades.
n06_lead|book|Stocks join in|Lagging stocks start to join the leaders|Buys when a group of big stocks that was against the leaders begins to follow them.
n06_ctl_breadth|compare|Compare breadth|Comparison: most big stocks move one way|Buys when 70 % of the big stocks move one way while Nifty is still. Yardstick.
s01_transmit|book|Stock futs first|Stock futures move before Nifty answers|Buys when the big stocks' futures have moved more than their shares and Nifty explain.
s01_ctl_cash|compare|Compare shares|Comparison: big shares move alone|Buys on a large move of the big shares alone. Yardstick for Stock futures first.
s01_ctl_sfut|compare|Compare stk fut|Comparison: stock futures move alone|Buys on a large move of stock futures alone. Yardstick for Stock futures first.
s03_recruit|book|Stocks recruit|Big stocks pile onto one side, Nifty quiet|Buys when the big stocks swing to one side in 30 seconds while Nifty has hardly moved.
p02_clock|book|Forecast|Computer forecast favours the option|Buys when the 5-minute computer forecast is among its stronger readings.
p02_top1|book|Forecast top 1 %|Computer forecast, strongest 1 % only|Buys only on the strongest one in a hundred forecast readings.
p02_ctl_mom|compare|Compare 30s move|Comparison: joins a 30-second move|Buys with a 30-second futures move. Yardstick for the forecast books.
p05_adaptive|book|Forecast learns|Computer forecast, corrected during the day|The Forecast book with its reading corrected by how the day's earlier forecasts turned out.
conductor|account|Live account|Live account: Pullback, then Opening range|From 24 Dec it follows Pullback first and Opening range second, refuses nothing and sells when they sell.
conductor_sl|account|Side rest|Account: rests a side after its losses|The older account that stops buying calls or puts while that side has mostly lost.
conductor_wp60|account|15-min pause|Account: pauses after a loss on each side|The older account that waits 15 minutes after losing on both sides in a row.
conductor_d1|account|Adds surges|Account: adds the eve-of-expiry surges|The older account plus Bank/Fin surge and Big-stock surge.
conductor_fd|account|Adds fades|Account: adds three bets against the move|Every pool book plus Fade 20 minutes, Fade 60 minutes and Opening fade. A test mix; it was never the live account.
conductor_fo|account|Fades only|Account: only the two normal-day fades|Trades Fade 20 minutes and Fade 60 minutes and nothing else.
conductor_xs|account|Expiry switch|Account: may switch to fades on expiry|The older account that on expiry days uses its own books or Expiry fades, whichever did better lately. From 2 to 24 December its purchases were the same as Main books.
conductor_rt|account|Choppy first|Account: Leader choppy gets first place|The older account in which Leader choppy wins when several books signal together. From 2 to 24 December its purchases were the same as Main books.
conductor_v1|account|Five Leaders|Account: five Leader books, no checks|The account as it traded until 16 November.
conductor_candidate|account|17 Nov plan|Account: the book list planned for 17 Nov|The list of books proposed on 16 November, kept to see how it would have done.
conductor_m|account|Main books|Account: main books only, no fillers|Leader, Pullback, Breakout and Opening range, first signal wins, with no idle-time books.
conductor_g1|account|Room to level|Account: needs room to the next level|The older account; on normal days no purchase when a Nifty level is too close ahead.
conductor_g2|account|Room to extreme|Account: needs room to the day's high or low|The older account; no purchase when the day's high or low is too close ahead.
conductor_g3|account|VIX guard|Account: buys no put after VIX has fallen|The older account; no put when India VIX fell in the last five minutes.
conductor_g4|account|Quiet guard|Account: skips an option that is too quiet|The older account; no purchase when the option's price has hardly moved for five minutes.
conductor_f1|account|Adds retests|Account: adds quiet retests near expiry|The older account plus the 12-minute retest in the last two sessions of a contract.
conductor_f2|account|Adds open fade|Account: adds the opening fade when idle|The older account plus Opening fade after 30 minutes without a trade. From 2 to 24 December its purchases were the same as Main books.
conductor_f3|account|Adds filler|Account: adds the quick retest filler|The older account plus Retest filler on the right side of the day's average price.
conductor_f4|account|Adds 30-s turns|Account: adds 30-second turns, ranging days|The older account plus the 30-second turn while the day is ranging.
conductor_f5|account|Adds forecasts|Account: adds the strongest forecasts|The older account plus Forecast top 1 %.
conductor_f6|account|Adds push fades|Account: adds push fades from 13:30|The older account plus Push fades from 13:30.
conductor_f7|account|Adds box breaks|Account: adds quiet box breaks|The older account plus Quiet box break.
conductor_f8|account|Adds failed brk|Account: adds failed breaks of the day|The older account plus Failed break.
conductor_ts|account|Leader first|Account: led by the +60 % target Leader|The older account led by the Leader with the +60 % expiry target. From 2 to 24 December its purchases were the same as Main books.
conductor_alt|account|Other Leader|Account: led by the other Leader version|The older account led by whichever of Leader stall and Leader plain is not in use. From 2 to 24 December its purchases were the same as Main books.
conductor_nd|account|Normal days|Account: two retest books, normal days only|Trades Option-implied and Retest filler on normal days, nothing on expiry days.
conductor_rg|account|Was day-type|Account: four books, was split by day type|Until 26 November it used different books on expiry and normal days; since 3 December it trades the four main books.
conductor_av|account|5-day average|Account: Leader only near the 5-day average|The four-book account that takes the Leader only close beside the five-day average price.
conductor_p1|account|Four + forecast|Account: four books plus top forecasts|The four-book account plus Forecast top 1 %.
conductor_cy|account|Plain Leader|Account: four books with the plain Leader|The four-book account with Leader plain in the Leader's place.
conductor_fl|account|Switches side|Account: switches when the Leader disagrees|The four-book account that drops a losing trade when the Leader signals the other side.
conductor_c9s|account|Fresh Leader|Account: four books with the fresh Leader|The four-book account with Leader fresh in the Leader's place.
conductor_cxe|account|Leader by day|Account: Leader version chosen by day type|The four-book account with the Leader on expiry days and Leader fresh on other days.
conductor_four|account|Four books|Account: the four books, as until 15 Dec|Leader, Opening range, Pullback and Breakout, exactly as the live account traded until 15 December.
conductor_alpha|account|Four + six rules|Account: four books, filler and six rules|The four books and the filler under six extra refusals.
conductor_s17|account|As on 17 Dec|Account: live rules as on 17 December|The live account exactly as it traded on 17 December.
conductor_y23|account|As on 23 Dec|Account: live rules as on 23 December|The live account exactly as it traded on 23 December, before it became the pair.
conductor_pf|account|Pair + floor|Live pair with a +3 % profit floor|The live pair; once a trade is 10 % up it is sold if it falls back to +3 %, measured on the rule price, not the price paid.
conductor_p4|account|Pair + two|Live pair plus the Leader and the Breakout|The live pair, then Leader and Breakout; a book rests for the day after two losing trades.
conductor_pp|account|Pair, 20 % plan|Live pair, Opening range on Pullback's exits|The live pair with Opening range trades sold at +20 %, -10 % or after 30 minutes.
conductor_pl|account|Pair, not late|Live pair, no late Opening range buys|The live pair; no Opening range trade once Nifty is 0.5 % from its open that way.
conductor_ee|account|Expiry & eve|Expiry and eve: one trade, +10 %, no stop|Expiry day and the session before: the pair's first trade, sold at +10 % after charges or at 15:25. It ignores the book's own exit and has no stop.
conductor_e50|account|Eve, 50 % stop|Expiry and eve: one trade, +10 %, 50 % stop|Expiry day and the session before: the pair's first trade, sold at +10 % after charges, at half the price paid, or at 15:25.
conductor_cp|account|Climb, protect|Live pair, climb out then protect|The live pair's trades with a 10 % stop. After a good start (+5 %) it sells at +8 %; when the day is down it sells once the day is back above zero.
trial_summit|account|Summit|Summit: four books, filler, many refusals|The account that was live from 16 December, without the later additions.
trial_plan_pressure|account|Summit exits|Summit with planned exits and a turn check|Summit plus its own selling plans and a sale when Confirmed turn signals against the trade.
trial_entry|account|Summit entry|Summit with an extra check before buying|Summit plus a check of recent price paths and index support before each purchase.
"""


def _rows():
    out = {}
    for line in TABLE.strip().splitlines():
        code, kind, short_, name_, what_ = line.split("|")
        if code in out:
            raise ValueError("book named twice: " + code)
        out[code] = {"kind": kind, "short": short_, "name": name_, "what": what_}
    return out


BOOKS = _rows()
MISSING = "book not recorded"
JS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "book-names.js")


def _get(code, form):
    """An unknown code is shown as itself and a missing one says so: never blank, never a guess."""
    r = BOOKS.get(code) if isinstance(code, str) else None
    return r[form] if r else (str(code) if code else MISSING)


def name(code):
    """The complete name, for headings and tables."""
    return _get(code, "name")


def short(code):
    """The short name, for running sentences (complete names contain commas)."""
    return _get(code, "short")


def what(code):
    """What the book does, in one sentence. Empty for a code without a row."""
    r = BOOKS.get(code) if isinstance(code, str) else None
    return r["what"] if r else ""


def text(sentence):
    """The sentence with every book code in it replaced by the complete name."""
    def swap(m):
        w = m.group(0)
        core = w.rstrip(".")                    # a full stop may end the sentence or sit inside a code (m2.0_s0.5)
        return name(core) + w[len(core):] if core in BOOKS else w
    return re.sub(r"[A-Za-z][\w.]*", swap, "" if sentence is None else str(sentence), flags=re.ASCII)


def js():
    """The same table and the same four readers for the page."""
    body = ",\n".join("  %s: %s" % (json.dumps(c), json.dumps(r, ensure_ascii=False)) for c, r in BOOKS.items())
    return ("""// Made from apex/book_names.py by `py -3.13 -m apex.book_names`. Do not edit by hand.
(() => {
  'use strict';
  const T = {
%s
  };
  for (const c of Object.keys(T)) Object.freeze(T[c]);
  Object.freeze(T);
  const row = c => (typeof c === 'string' && Object.hasOwn(T, c) ? T[c] : null);
  const get = (c, k) => { const r = row(c); return r ? r[k] : (c ? String(c) : '%s'); };
  const text = s => String(s ?? '').replace(/[A-Za-z][\\w.]*/g, w => {
    const core = w.replace(/\\.+$/, '');
    return row(core) ? T[core].name + w.slice(core.length) : w;
  });
  (typeof window === 'undefined' ? globalThis : window).ApexBooks = Object.freeze({
    table: T, name: c => get(c, 'name'), short: c => get(c, 'short'), what: c => (row(c) ? T[c].what : ''), text,
  });
})();
""" % (body, MISSING))


if __name__ == "__main__":
    with open(JS_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write(js())
    print("%d names written to %s" % (len(BOOKS), JS_FILE))
