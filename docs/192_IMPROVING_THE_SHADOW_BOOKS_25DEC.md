# 192. How could the shadow books have been improved? The last 30 sessions (25 Dec 2026)

Twenty agents: sixteen studied the books, four tried to prove them wrong. All 171 records were covered: every shadow
book, the practice accounts and the two live books. Period: 30 recorded sessions, 12 Nov to 24 Dec, 43,860 trades
(about 23,000 different). Checks: the 16 sessions before, and two years of option prices rebuilt from minute bars.
Results are after costs unless stated: bought at the seller's price, sold at the buyer's price, charges off.
Nothing in the engine was changed.

## 1. The answer

1. **No change was found that is shown to make any book profitable.** Nearly 1,300 different settings were tried. The best looks
   no better than the best of that many useless settings would (luck does as well 39 to 53 times in 100).
2. **Most books lose for one plain reason: costs.** The 31 books with 200 or more trades make +0.02 % a trade before costs
   and -0.48 % after. The typical book lost on 26 of the 30 days.
3. **171 books are only a handful of ideas.** They make about 51 different sets of purchases, and their days move like
   about six independent books.
4. **Pullback (apex_edge) is the one exception worth protecting.** It is above the luck line (3 in 100), but not proven.
5. **Opening range (spot_orb45) shows no edge** once its opening prices are right.

## 2. Your two live books

| | Lost trades | Average trade | Against random purchases, same day and side |
|-|-|-|-|
| Pullback, 30 sessions | 36 of 76 | +3.4 % | +3.5 % better (range 2.2 to 4.9), on 20 of 24 days |
| Pullback, 16 sessions before | 10 of 23 | +1.3 % | +1.6 % better (range -1.7 to 5.9) |
| Opening range as recorded, 30 sessions | 14 of 32 | +1.9 % | +1.4 % (range -4.9 to 8.2) |
| Opening range with the right range and today's exits | 16 of 32 | -0.2 % | - |

- **Pullback.** For: its timing beat chance clearly in these weeks. Against: it was chosen knowing these days, and its average
  fell from +6.7 to +2.3 to +1.2 % over the three ten-day parts. Over two years its skill does not show. The rebuilt two-year
  figure is -0.7 % a trade, but that method reads this book about 1.4 % too low, so the truth is probably between -0.7 and +0.7 %.
- **Opening range.** Its best trade, +92.8 % on 8 Dec, happened because the range was wrong. With the right range it buys at
  10:00:22 and is stopped at about -10 %. The fix on from Monday is right, but it removes the source of that win.
- **The pair with right ranges:** 48 of 102 trades and 11 of 30 days lost, average day +9.0 %. The 16 sessions before: 17 of 41
  trades and 6 days lost, +5.3 %. Pullback earns nearly all of it. Both books were picked on these days: not a forecast.
- **c20_9y alone** (the yardstick): 89 of 156 trades and 14 of 28 days lost, average day +8.6 %, but -9.1 % without 17 Nov and 1 Dec.
- **No change to either book passed.** No third book helps the pair: of 95 tried, 77 hurt.

## 3. What was tried and does not work

- **Trading less.** Filters gained 6.0 points a day; dropping the same share of trades blindly gained 5.9.
- **Picking winners by their record.** The best five books of the first 15 days made +4.1 % a trade, then 0.0. The other way
  round, +4.6 became -2.7 %.
- **Several books agreeing.** Six or more other families on the same side: -0.63 % a trade. Alone: -0.28 %.
- **Pullback's exits on other books.** Excellent here (+8 % a day on spot_pb45), but losing in the earlier days and over two years.
- **Buying again** after a loss, after a win, or on the other side. All failed over two years on the live books.
- **Entering faster to catch the big moves.** Nine of the 30 biggest began between 09:16 and 09:23, while most books warm up. The added entry
  caught 7 of 30, with 28 false alarms in 41 purchases, and lost over two years.
- **Wider or tighter trails, targets, time limits, price levels, other strikes.** Tried by family; none passed.
- **Knowing the day in advance.** Nothing known by 09:45 or 10:30 separated good days from bad ones reliably.
- **Expiry days hang on single seconds.** One book replayed eight times, with one second in ten hidden, averaged from +2.9 to
  +49.5 % a day. Small expiry-day differences between sister books mean nothing.

## 4. The leads, after a checker tried to break them

| Lead | What the checker found | Decision |
|-|-|-|
| Futures push, only with the 30-minute trend | Holds on recorded days, but 8 Dec is all the profit | **Count it** |
| Channel break, only with "gamma rent" 1.5 or more | Best live filter after that; two-year sign disagrees | **Count it** |
| c20_9y without moves older than 11 minutes | Two-year support came from a poor copy | Already runs in c20_9s |
| Sell c20_9y when the forecast turns | Not a forecast at all: a plain +5 % target | Drop |
| spot_ft_prem10 with +40 / -20 % | Helps random purchases more | Drop |
| Real price levels in lvl_trail | Moved levels did as well over two years | Drop |
| rev_fbreak with older levels | The added trades lost 6.1 % each | Drop |
| t28_tt8, t28_mh15, t28_req, fade20 | Too weak to act on | Leave running or drop |

**No new shadow book is needed.** Both leads can be counted from records the engine already saves. After the close:

    py -3.13 research/shadow30/track.py

The test is fixed now, before the results: the next **150** futures trades and the next **100** channel trades from 28 Dec. To pass: +1.0 % a trade
or more after costs, still above zero without the best two trades and without the best day, and at least 1.0 % better than the book's
other trades. Zero or below fails. A useless rule could still pass (roughly 8 and 20 times in 100), so a pass earns a new shadow book, not the live account.

## 5. Which books to keep

| Decision | Count |
|-|-|
| Retire, safe now (all practice accounts) | 32 |
| Retire, only together with other code changes | 65 |
| Keep | 51 |
| Too few trades to judge | 20 |
| Fix, or fixed on 24 Dec and still to be judged | 3 |

- **No retirement would change a live trade.** But 61 of the 100 first marked "retire" are in a fixed list that some practice accounts read, and
  deleting the wrong settings line stops the engine starting (Pullback is built from spot_dual's).
- **There is no off switch.** One would have to be added and tested. Switching off the 32 would save only 2 to 3 % of each step (an estimate).
- **Advice: retire nothing before Monday.** It brings no profit and adds risk. Do it later, in one tested step, if you want a shorter list.
- lvl_trail_re and t28_gap made the same 184 trades; one more of the two could go.
- fade_switch, spot_dc12_t12_first and their copies are all marked retire, so nothing would record those ideas any more. They lose.

## 6. Faults found on the way (none touches the live account)

- **straddle_spike** counts expiry-day decay 3.84 times too fast (`straddle_watch.py:132`; line 274 must change with it). Correcting it turns its expiry
  trades from +1.54 to -0.85 % each.
- **The comparison books are not fair yardsticks.** random_entry holds 4 minutes, Pullback 13. Better: a nightly comparison of each
  real purchase with 20 random ones on the same day, side and exits.
- **conductor_g1 and g2** refuse a trade because of a level already broken (`rules.py:196` and `:199`).

## 7. How long until we know?

| True edge | Pullback, sessions needed |
|-|-|
| +3.4 % a trade, as in these weeks | about 20 |
| +1.0 % a trade | about 190 |

Opening range trades about once a day, so a true +1 % would take thousands of sessions to show.
**The most useful thing now is a clean, unchanged record of Pullback.** Each rule change starts the count again.

## 8. Limits, and corrections to what was said during the night

- Two-year prices are rebuilt from minute bars and copy some books poorly (half of the Leader's real purchases). They can weaken an idea, not prove one.
- Many books are new or changed during the period; the early check is thin for them. The fixes of 24 Dec have no live day yet.
- Added-trade and exit ideas in most reports were luck-tested by day only, not by trade.
- Said during the night and **wrong**: "Pullback's run comes up 1 time in 440". A fair count is nearer 1 in 10 over the two years.
- Two reports called books "copies" that are not (spot_dc12_t12_first, s01_ctl_sfut). They still lose.
- Several agents briefly ran two programs at once, and some passed the time guide. Agent 12 left about 100 MB of working files in
  `research/shadow30/agents/12_work/data`; they can be rebuilt and should be cleared before any commit.

Reports: `research/shadow30/agents/01.md` to `20.md`. This table: `research/shadow30/make_doc.py`.

## 9. Every book

After costs, last 30 sessions. "Without best two" leaves out the two best trades. "-" means no trades or too few.

| Book | Lost trades | Losing days | Average trade % | Without best two % | Main cause of its losses | Decision |
|-|-|-|-|-|-|-|
| spot_pb45 | 49 of 99 | 20 of 29 | -1.95 | -2.97 | Stop is an index level: 42 stops averaged -19.2 % against 46 locks at +12.2 %; an ordinary bad stretch for this book | Keep |
| apex_edge | 36 of 76 | 7 of 24 | +3.41 | +2.93 | Made money: its +20 % sales were followed by falls in these weeks; 3 days gave half of it | Keep |
| edge_gate_only | 40 of 77 | 15 of 24 | -0.42 | -1.12 | Same buys as apex_edge, sold by index levels: 17 impulse stops at -18.1 %, 17 trails at -4.0 % | Keep |
| edge_bracket_only | 114 of 197 | 16 of 29 | +0.98 | +0.73 | Costs and unpicked expiry-day buys; about nothing before costs over two years | Keep |
| edge_breakout | 86 of 149 | 17 of 28 | -0.11 | -0.39 | -10 % stops on ordinary days (75 of 149); its expiry trades are copies of edge_bracket_only | Retire: only with other changes |
| edge_gate_trail | 44 of 79 | 15 of 24 | +0.36 | -0.28 | 99 of 102 buys are edge_gate_only's; the stop and trail change little | Retire: only with other changes |
| spot_pb45_r002 | 5 of 23 | 2 of 6 | +2.33 | -0.77 | All 25 trades ever are spot_pb45's own expiry-day trades, same second in and out | Retire: only with other changes |
| spot_ft_prem10 | 449 of 890 | 19 of 29 | -0.35 | -0.42 | costs: about zero before them, 31 trades a day, both sides of a 12-minute range | Retire: only with other changes |
| spot_orb45 | 14 of 32 | 11 of 28 | +1.86 | -2.22 | entry side wrong from the start (stops); one +92.8 % trade, itself caused by the late range window, carries the record | Keep |
| spot_orb45_r002 | 3 of 6 | 3 of 6 | +10.95 | -11.35 | copy of spot_orb45 on expiry days (its rule is off there) | Retire: only with other changes |
| spot_orb45_r003 | 11 of 28 | 8 of 24 | +3.05 | -1.57 | same trades as spot_orb45 less four refusals (3 losers, 1 winner) | Too few trades |
| spot_orb45_r005 | 14 of 32 | 11 of 28 | +1.86 | -2.22 | exact copy of spot_orb45 | Retire: only with other changes |
| orbfade | 10 of 22 | 10 of 22 | +2.34 | -1.12 | too few trades; most losers are quick trailing stops | Too few trades |
| mem_brk | - of 0 | - of - | - | - | no trade: its setup has not come in 6 live days | Too few trades |
| spot_dc12_t12 | 405 of 593 | 20 of 29 | -0.34 | -0.49 | entry has no direction skill and pays about 0.53 % each time | Keep |
| spot_dc12_t12_first | 768 of 1166 | 22 of 29 | -0.43 | -0.51 | same as parent with twice the trades | Retire: only with other changes |
| spot_dc12_t12_1130 | 369 of 526 | 21 of 29 | -0.71 | -0.86 | exact copy of the parent less expiry trades after 11:30 | Retire: only with other changes |
| spot_dc12_t12_nolock | 409 of 592 | 21 of 29 | -0.47 | -0.63 | copy of the parent without the +18 % lock | Retire: only with other changes |
| spot_dc12_t12_r002 | 81 of 132 | 5 of 14 | +1.16 | +0.49 | on expiry days it is the parent; on normal days it hardly trades | Retire: only with other changes |
| spot_dc12_t12_first_r003 | 742 of 1128 | 24 of 29 | -0.47 | -0.55 | near copy of spot_dc12_t12_first; its breadth test refuses almost nothing | Retire: only with other changes |
| spot_dual | 118 of 194 | 20 of 29 | -0.57 | -1.07 | Entries carry no edge: other-day pullbacks -3.25 % a trade, expiry-day breakouts +1.15 %; no limit on the option, 37 sales at the impulse start average -16.6 % | Retire: only with other changes |
| spot_dual_rg | 113 of 188 | 20 of 29 | -0.33 | -0.84 | Same as spot_dual; the range gate refused only 6 of 194 trades | Keep |
| spot_dual_lvl | 113 of 192 | 21 of 29 | -0.25 | -0.73 | Same buys; the level sale changes 46 trades, 23 better and 23 worse | Keep |
| lvl_trail | 122 of 197 | 21 of 29 | -0.14 | -0.60 | Same buys; the -10 % stop shortens the big losses but turned 8 winners into losers and no loser into a winner | Keep |
| lvl_trail_re | 113 of 184 | 22 of 29 | -0.27 | -0.69 | Same buys less the ones its re-buy rules refuse | Keep |
| lvl_trail_rx | 110 of 180 | 22 of 29 | -0.16 | -0.60 | Copy of lvl_trail_re | Retire: only with other changes |
| lvl_trail_rx_c10 | 109 of 181 | 21 of 29 | +0.02 | -0.43 | Copy of lvl_trail_rx | Retire: only with other changes |
| lvl_trail_rx_be | 110 of 180 | 22 of 29 | +0.02 | -0.41 | Copy of lvl_trail_rx with the +8/+2 floor | Retire: only with other changes |
| lvl_trail_be | 122 of 197 | 21 of 29 | +0.03 | -0.43 | Copy of lvl_trail with the +8/+2 floor | Retire: only with other changes |
| t28_gap | 113 of 184 | 22 of 29 | -0.27 | -0.69 | entry wrong from the start on normal days (loses before costs); expiry days about level before costs, then the cost | Keep |
| t28_d46 | 116 of 185 | 20 of 29 | -0.38 | -0.80 | same entries as t28_gap; the cheaper strike makes winners and losers both larger | Retire: only with other changes |
| t28_dur20 | 103 of 162 | 19 of 29 | -0.57 | -1.05 | refused the better trades in these 30 sessions | Keep |
| t28_core | 105 of 163 | 18 of 29 | -0.63 | -1.12 | slow-move filter plus cheaper strike: both faults together | Retire: only with other changes |
| t28_all | 274 of 433 | 20 of 29 | -0.52 | -0.70 | many small filler trades that earn nothing before costs | Retire: only with other changes |
| t28_nohigh | 104 of 174 | 22 of 29 | +0.33 | -0.24 | identical to t28_gap on normal days; its lead comes from a few different expiry trades, not from better choice | Keep |
| t28_req | 103 of 171 | 18 of 27 | +0.03 | -0.43 | same normal-day pullback losses, fewer of them | Keep |
| t28_cheap | 95 of 160 | 19 of 27 | +0.11 | -0.50 | no entries of its own: t28_req on normal days, nearly t28_nohigh on expiry days | Retire: only with other changes |
| t28_cheapK | 107 of 176 | 21 of 29 | +0.12 | -0.43 | same as t28_gap on normal days; the other strike on expiry days changes little | Keep |
| t28_ts | 116 of 185 | 21 of 29 | -0.18 | -0.61 | normal-day pullbacks lose from the start; +20 % arm gives back mid-size gains | Keep |
| t28_fill | 262 of 431 | 16 of 29 | +0.03 | -0.14 | costs: 257 filler trades make +0.27 before and -0.30 after costs; result rests on 25 Nov and 13 Nov (dead feed) | Keep |
| t28_core_fill | 259 of 426 | 18 of 29 | -0.43 | -0.61 | costs on 272 fillers plus poor pullbacks; same fillers as t28_d46_fill | Retire: only with other changes |
| t28_d46_fill | 256 of 426 | 20 of 29 | -0.27 | -0.45 | costs on 251 fillers | Retire: only with other changes |
| t28_gap_ts | 116 of 185 | 21 of 29 | -0.18 | -0.61 | same as t28_ts | Retire: only with other changes |
| t28_ivfall | 82 of 136 | 17 of 26 | +0.24 | -0.33 | fewer pullbacks and retests than t28_gap; the rest lose the same way | Keep |
| t28_bidpile | 111 of 177 | 23 of 29 | -0.56 | -0.94 | same as t28_gap; check almost never acts | Retire: only with other changes |
| t28_st20 | 108 of 180 | 23 of 29 | -0.30 | -0.87 | wider 20-point trail lets expiry-day losers run | Retire: only with other changes |
| t28_fwd | 141 of 228 | 18 of 29 | -1.05 | -1.38 | too many expiry retests on a jumpier price; loses before costs | Retire: only with other changes |
| t28_mh15 | 114 of 186 | 21 of 29 | +0.05 | -0.37 | normal-day pullbacks lose from the start | Keep |
| t28_tt8 | 101 of 183 | 18 of 29 | +0.37 | -0.05 | normal-day pullbacks lose from the start | Keep |
| c20_9y | 89 of 156 | 14 of 28 | +0.63 | -0.44 | 35 of 98 expiry-day trades hit the 15 % stop (-561 points); profit is 5-13 big runners on 2 of 6 expiry days | Keep |
| c20_9s | 89 of 157 | 14 of 28 | +0.48 | -0.58 | same as c20_9y; its own rule (refuse old moves on normal days) is the one thing that helped | Keep (its old-move rule is being counted) |
| c20_9x | 96 of 169 | 14 of 28 | +0.15 | -0.84 | same entries as c20_9y without its two refusals: 15 extra trades that lost | Keep |
| RAW | 96 of 169 | 14 of 28 | +0.15 | -0.84 | copy of c20_9x | Retire: only with other changes |
| c20_9x_r002 | 57 of 102 | 3 of 6 | +1.31 | -0.32 | copy of c20_9x on expiry days, no trade on other days | Retire: only with other changes |
| c20_9x_r004 | 74 of 133 | 12 of 26 | +0.73 | -0.52 | c20_9x with no normal-day buy after 12:00, a time wall | Retire: only with other changes |
| c20_9v | 97 of 171 | 14 of 28 | +0.21 | -0.77 | same as c20_9x on expiry days; round-number sale adds little on normal days | Retire: only with other changes |
| c20_9e | 104 of 202 | 15 of 28 | -1.36 | -1.96 | sells 6 points off the best on expiry days: cuts the runners, then buys again and pays again | Retire: only with other changes |
| c20_9h | 93 of 178 | 14 of 28 | -0.83 | -1.76 | keeps half the gain from +15 % on expiry days: cuts runners at a normal pause | Retire: only with other changes |
| c20_9t | 86 of 178 | 14 of 28 | -0.34 | -1.26 | keeps 60 % of the gain in a choppy trade: cuts runners on expiry days | Retire: only with other changes |
| c20_8x | 111 of 177 | 17 of 28 | -0.55 | -1.51 | older version of the same rules; its 29 extra trades lost | Retire: only with other changes |
| fx_c20_9y | 88 of 258 | 16 of 28 | -0.12 | -0.67 | sells at +5 to +8 %; on expiry days that cuts the few big winners and it then bought back at once (code fault, repaired 24 Dec evening) | Keep (pause fixed 24 Dec; its new idea broke) |
| fr_c20_9y | 94 of 156 | 15 of 28 | +0.46 | -0.61 | holds back sales at a locked profit until the profit is gone | Retire: only with other changes |
| rx_c20_9y | 90 of 157 | 14 of 28 | +0.59 | -0.47 | same as c20_9y | Retire: only with other changes |
| tp_c20_9y | 85 of 152 | 14 of 26 | +0.71 | -0.22 | same as c20_9y; +60 % target cuts the largest expiry winners | Retire: only with other changes |
| pgb_c20_9y | 84 of 150 | 13 of 26 | +0.89 | -0.22 | same as c20_9y | Retire: only with other changes |
| pm_c20_9y | 71 of 128 | 13 of 26 | +1.14 | -0.15 | c20_9y without expiry buys from 13:30; no trades of its own | Retire: only with other changes |
| thr_sis | 51 of 95 | 5 of 6 | -2.54 | -4.02 | signal has no information: 16 trades a day, half of them stopped or trailed out at a loss | Retire: only with other changes |
| thr_hw | 42 of 92 | 5 of 6 | -0.56 | -1.40 | signal has no information; costs decide | Retire: only with other changes |
| st15_c20_9y | 90 of 155 | 17 of 26 | +0.50 | -0.57 | 15-minute stall sale removes slow winners | Retire: only with other changes |
| lw_c20_9y | 84 of 150 | 13 of 26 | +0.85 | -0.26 | same as c20_9y | Retire: only with other changes |
| ts_c20_9y | 90 of 156 | 17 of 25 | +0.41 | -0.50 | as c20_9y, plus the two exit changes that did not pay | Keep |
| sq_expand | 34 of 60 | 15 of 25 | +2.05 | +0.13 | No proven edge: normal days lose (-0.36 % x 41); profit is 19 expiry trades and one +80.9 % trade | Keep |
| rev_fbreak | 16 of 27 | 9 of 18 | +1.27 | -0.35 | 10 of 16 losers were never up 3 %: the reversal simply did not come; one loser (17 Dec) from a false day high | Keep |
| ch_break | 46 of 93 | 12 of 21 | -0.88 | -1.69 | Entry side wrong from the start: 42 of 46 losers were never up 10 %; about 0.46 % a trade is cost | Keep |
| adv_expand | 180 of 326 | 16 of 23 | +0.07 | -0.80 | 14 all-in trades a day with 18.6 % swings: compounding turns +0.07 % a trade into -1.23 %; normal days lose before costs (-0.53 %) | Keep |
| itm_vw | 9 of 21 | 2 of 3 | -0.54 | -5.43 | Three days only; one +92 % day pays for two days near -40 % | Too few trades |
| ec_noise_brk | 11 of 18 | 4 of 7 | -3.82 | -6.57 | The early cut sold two later winners and trimmed two losers | Too few trades |
| noise_brk | 11 of 26 | 4 of 11 | -0.89 | -2.85 | Buys after the move and is turned out by the index trail; opening price wrong on many days (docs/191) | Keep |
| summit_turn | 12 of 19 | 3 of 4 | -1.43 | -4.21 | Four days; a signal source more than a book | Too few trades |
| m1.5_s0.4 | 23 of 34 | 13 of 20 | -0.50 | -2.58 | wrong from the start: 15 of 23 losers never got 3 % up; without the best two trades -2.58 % a trade | Keep |
| m1.5_s0.5 | 14 of 23 | 9 of 16 | +1.31 | -1.69 | normal-day trades lose 0.89 % each; all profit is 8 Dec (+34 of +30 points) | Retire: only with other changes |
| m1.5_s0.6 | 11 of 16 | 7 of 10 | +2.22 | -1.80 | 16 trades, 11 lost; profit is two trades on 8 Dec (+61 of +36 points) | Retire: only with other changes |
| m2.0_s0.4 | 23 of 34 | 13 of 20 | -0.50 | -2.58 | wrong from the start: 15 of 23 losers never got 3 % up; without the best two trades -2.58 % a trade | Retire: only with other changes |
| m2.0_s0.5 | 14 of 23 | 9 of 16 | +1.31 | -1.69 | normal-day trades lose 0.89 % each; all profit is 8 Dec (+34 of +30 points) | Keep |
| m2.0_s0.6 | 11 of 16 | 7 of 10 | +2.22 | -1.80 | 16 trades, 11 lost; profit is two trades on 8 Dec (+61 of +36 points) | Keep |
| m2.5_s0.4 | 22 of 33 | 12 of 19 | -0.40 | -2.55 | wrong from the start: 15 of 23 losers never got 3 % up; without the best two trades -2.58 % a trade | Retire: only with other changes |
| m2.5_s0.5 | 14 of 23 | 9 of 16 | +1.31 | -1.69 | normal-day trades lose 0.89 % each; all profit is 8 Dec (+34 of +30 points) | Retire: only with other changes |
| m2.5_s0.6 | 11 of 16 | 7 of 10 | +2.22 | -1.80 | 16 trades, 11 lost; profit is two trades on 8 Dec (+61 of +36 points) | Retire: only with other changes |
| gap3_s0.4 | 5 of 7 | 4 of 6 | +2.38 | -3.68 | 5 of 7 lost; all 7 trades are also in m1.5_s0.4 | Too few trades |
| gap5_s0.4 | 5 of 6 | 4 of 5 | +1.12 | -4.03 | 5 of 6 lost; the gap3 episodes, up to 2 s later | Retire: only with other changes |
| m2.0_s0.5_bookexit | 13 of 23 | 9 of 16 | +0.48 | -1.03 | sells after about 25 seconds: cut +41.7 % to +0.5 % on 8 Dec | Too few trades |
| m2.0_s0.5_ivinterp | 14 of 23 | 9 of 16 | +1.31 | -1.69 | normal-day trades lose 0.89 % each; all profit is 8 Dec (+34 of +30 points) | Retire: only with other changes |
| m2.0_s0.5_novol | 36 of 57 | 14 of 25 | -0.27 | -1.57 | 36 of 57 lost, 24 never 3 % up; before costs +0.13 % | Keep (trend rule counted in futures_only) |
| m2.0_s0.5_trend | 10 of 18 | 8 of 14 | +3.73 | +0.10 | 10 of 18 lost; 8 Dec made 65.7 of its 67.2 points | Keep |
| m2.0_s0.5_d20 | 12 of 21 | 8 of 16 | -0.42 | -5.22 | wide stop: 8 Dec 14:28 lost 49.5 % and 13:13 lost 32.7 % | Too few trades |
| m2.0_s0.5_tvfast | 15 of 23 | 11 of 16 | +0.42 | -2.63 | 18 of 23 sold by its quick exit after about 1 minute | Too few trades |
| m1.5_s0.4_r002 | 7 of 13 | 4 of 7 | +1.37 | -4.35 | trades almost only on expiry days; 34 points from 8 Dec | Too few trades |
| gap3_s0.4_r002 | 1 of 3 | 0 of 2 | +9.55 | -6.42 | three trades | Too few trades |
| m1.5_s0.4_r003 | 22 of 33 | 13 of 20 | -0.46 | -2.61 | wrong from the start: 15 of 23 losers never got 3 % up; without the best two trades -2.58 % a trade | Retire: only with other changes |
| gap3_s0.4_r003 | 5 of 7 | 4 of 6 | +2.38 | -3.68 | same as gap3_s0.4 | Retire: only with other changes |
| straddle_spike | 53 of 89 | 9 of 14 | +0.27 | -1.23 | expiry-day decay counted 3.84 times too fast; buys after the jump; big stops | Fix (no profit expected) |
| futures_only | 145 of 236 | 17 of 30 | +0.07 | -0.35 | costs; no knowledge of side; skips its partner's market check | Fix later (not while the trend lead is counted) |
| random_entry | 107 of 164 | 19 of 30 | -0.68 | -1.57 | costs plus chance; side is not random (buys with the last minute) | Keep until a fair yardstick is built |
| premium_momentum | 270 of 428 | 26 of 30 | -0.87 | -1.19 | loses before costs; buys after the premium has jumped; skips its partner's market check | Retire: only with other changes |
| fade_switch | 654 of 1271 | 22 of 30 | -0.33 | -0.38 | costs and too many trades; does not know the side | Retire: only with other changes |
| fade_switch_r002 | 472 of 929 | 19 of 30 | -0.17 | -0.24 | near copy of fade_switch | Retire: only with other changes |
| fade20 | 2 of 3 | 2 of 3 | -6.55 | -10.60 | buys against a move that keeps running | Too few trades |
| fade60 | 7 of 7 | 6 of 6 | -9.42 | -10.26 | buys against a move that keeps running | Too few trades |
| fade60x | 1 of 3 | 1 of 3 | +13.93 | -13.15 | one winner makes the record | Too few trades |
| fade3x | 7 of 11 | 3 of 6 | -0.76 | -9.57 | three winners in eleven | Too few trades |
| n01_absorb | 36 of 49 | 20 of 25 | -1.85 | -2.80 | entry side wrong from the start: 19 of 36 losers never rose 1 % | Too few trades |
| n01_release | 15 of 23 | 9 of 16 | -0.36 | -1.34 | chance; about zero before costs | Too few trades |
| n01_ctl_price | 989 of 1762 | 27 of 30 | -0.77 | -0.81 | costs on 59 trades a day; signal worth nothing | Keep |
| n01_ctl_flow | 315 of 575 | 20 of 30 | -0.53 | -0.65 | costs; signal gone after one minute | Keep |
| n02_relax | 249 of 479 | 22 of 30 | -0.47 | -0.52 | costs; does not beat the plain fade | Retire: only with other changes |
| n02_ctl_mr | 1062 of 1957 | 27 of 30 | -0.37 | -0.39 | costs on 65 trades a day | Retire: only with other changes |
| n06_lead | 53 of 81 | 15 of 23 | -0.71 | -1.05 | small real push in the first minute then nothing; held past it | Too few trades |
| n06_ctl_breadth | 1152 of 2180 | 27 of 30 | -0.75 | -0.77 | costs on 73 trades a day; the option has already moved | Keep |
| n01_ctl_price_ind | 990 of 1770 | 27 of 30 | -0.75 | -0.79 | copy of n01_ctl_price | Retire: only with other changes |
| s01_transmit | 237 of 411 | 22 of 30 | -0.65 | -0.71 | lost 57.7 % of 411; sold on "gap reversed" 216 times at -1.27 %; its idea adds nothing (-0.13 % before costs) | Retire: only with other changes |
| s01_ctl_cash | 111 of 236 | 18 of 28 | -0.12 | -0.31 | costs 0.53 % against 0.41 % made before them | Keep |
| s01_ctl_sfut | 114 of 240 | 15 of 29 | -0.40 | -0.51 | costs; near copy of s01_ctl_cash (54 % of buys within 3 s) | Retire: only with other changes |
| s03_recruit | 1994 of 2870 | 29 of 30 | -0.53 | -0.55 | too many trades: 2,870, nothing before costs, about 50 points of cost a day | Retire: only with other changes |
| p02_clock | 650 of 1226 | 26 of 30 | -0.44 | -0.46 | forecast lead has no skill, and its buying line cannot cover charges even if right | Keep (checker: twin of p05_adaptive) |
| p02_top1 | 272 of 520 | 22 of 27 | -0.42 | -0.53 | no skill at the top of the forecast either | Keep |
| p02_ctl_mom | 445 of 833 | 22 of 30 | -0.54 | -0.57 | costs; nothing before them | Keep |
| p05_adaptive | 916 of 1589 | 23 of 30 | -0.34 | -0.36 | sold on jumps in its own correction table (695 sales, books25dec 17); costs | Fixed 24 Dec, judge from 28 Dec |
| conductor | 109 of 177 | 17 of 30 | -0.22 | -1.13 | It was several different pools in 30 sessions; the c20/t28 and Leader pools made nothing after costs (177 trades, 109 lost, -0.22 % each) | Keep |
| conductor_sl | 104 of 171 | 18 of 28 | +0.05 | -0.89 | Same pool as conductor_m; the side lock refuses winners and losers alike | Retire: safe now |
| conductor_wp60 | 127 of 220 | 18 of 28 | +0.27 | -0.49 | Same pool as conductor_m; the 15-minute pause changed 11 days | Retire: safe now |
| conductor_d1 | 198 of 335 | 21 of 28 | -0.70 | -1.21 | Added thrust books lose before costs | Retire: safe now |
| conductor_fd | 158 of 265 | 18 of 28 | +0.09 | -0.54 | Added fades rarely get the account | Retire: safe now |
| conductor_fo | 8 of 9 | 6 of 6 | -8.39 | -9.97 | Two fade books that already keep their own records | Retire: safe now |
| conductor_xs | 148 of 248 | 18 of 28 | -0.11 | -0.79 | Exact copy: the switch has stayed in pool mode | Retire: safe now |
| conductor_rt | 142 of 252 | 18 of 28 | -0.07 | -0.74 | Its book c20_9t left the pool in November | Retire: safe now |
| conductor_v1 | 93 of 169 | 14 of 25 | +0.28 | -0.71 | Old five-Leader pool; one day carries it | Retire: safe now |
| conductor_candidate | 119 of 204 | 19 of 26 | +0.43 | -0.39 | Frozen 16 Nov plan; one day (+503 %) carries it | Retire: safe now |
| conductor_m | 147 of 247 | 17 of 27 | -0.05 | -0.73 | The pool with no refusals: 0.34 % a trade before costs, -0.05 % after | Keep |
| conductor_g1 | 123 of 199 | 16 of 25 | +0.07 | -0.78 | Room-to-level rule separates nothing | Retire: safe now |
| conductor_g2 | 116 of 189 | 17 of 25 | -0.83 | -1.58 | Rule also refuses entries that have just broken the day's extreme (negative room) | Retire: safe now |
| conductor_g3 | 115 of 196 | 15 of 26 | -0.18 | -1.04 | No put after VIX fell: separates nothing | Retire: safe now |
| conductor_g4 | 101 of 168 | 13 of 22 | +0.35 | -0.65 | Quiet-premium rule leans the right way, not beyond luck | Retire: safe now |
| conductor_f1 | 194 of 318 | 18 of 27 | +0.03 | -0.50 | Added 12-minute breakouts, no better than random entries | Retire: safe now |
| conductor_f2 | 147 of 247 | 17 of 27 | -0.05 | -0.73 | Exact copy: the filler never traded | Retire: safe now |
| conductor_f3 | 200 of 339 | 19 of 27 | +0.14 | -0.35 | Added t28_fill, no better than random entries | Retire: safe now |
| conductor_f4 | 267 of 460 | 18 of 27 | -0.21 | -0.57 | Too many trades: the filler makes 0.17 % before costs | Retire: safe now |
| conductor_f5 | 299 of 531 | 17 of 27 | -0.20 | -0.51 | Too many trades: the filler makes 0.16 % before costs | Retire: safe now |
| conductor_f6 | 163 of 281 | 17 of 27 | -0.04 | -0.64 | Filler makes 0.11 % before costs | Retire: safe now |
| conductor_ts | 153 of 262 | 16 of 26 | +0.59 | -0.04 | ts_c20_9y became the live Leader on 2 Dec, so the swap swaps nothing | Retire: safe now |
| conductor_alt | 147 of 247 | 17 of 27 | +0.04 | -0.64 | No other Leader to swap in since 2 Dec | Retire: safe now |
| conductor_f7 | 155 of 264 | 18 of 27 | +0.08 | -0.56 | Leader ts_c20_9y (79 trades, 49 lost, -207 %); one day (17 Nov, +545 %) carries it | Retire: safe now |
| conductor_f8 | 154 of 260 | 18 of 27 | +0.00 | -0.64 | same Leader losses (80 trades, 50 lost, -208 %) | Retire: safe now |
| conductor_nd | 167 of 262 | 10 of 17 | -0.82 | -1.00 | two t28 books traded all day: loses before costs | Retire: safe now |
| conductor_rg | 82 of 143 | 15 of 23 | +0.25 | -0.93 | Leader (-60 %) and Breakout (-42 %); Pullback and Opening range made +195 % | Retire: safe now |
| conductor_av | 32 of 66 | 6 of 14 | +2.50 | +0.19 | Breakout (-40 %); its few Leader trades won | Keep |
| conductor_cy | 35 of 67 | 6 of 9 | -0.29 | -2.02 | Breakout (-44 %), Leader about zero | Retire: safe now |
| conductor_p1 | 103 of 188 | 7 of 9 | -0.52 | -1.24 | forecast book p02_top1: 124 trades, 66 lost, -98 %, nothing before costs | Retire: safe now |
| conductor_fl | 41 of 71 | 7 of 9 | -0.81 | -2.77 | Breakout (-78 %); loses before costs | Retire: safe now |
| conductor_c9s | 35 of 67 | 6 of 9 | -0.57 | -2.30 | Breakout (-44 %) and Leader c20_9s (-24 %) | Retire: safe now |
| conductor_cxe | 24 of 47 | 4 of 7 | +1.02 | -1.29 | nothing but chance: best day carries it | Retire: safe now |
| conductor_four | 26 of 47 | 4 of 7 | +0.83 | -1.48 | Breakout (-26 %); best day carries it | Keep |
| conductor_alpha | 20 of 37 | 4 of 7 | +0.50 | -2.49 | Breakout (-24 %); best day carries it | Retire: safe now |
| conductor_s17 | 12 of 22 | 2 of 5 | -1.06 | -3.20 | Leader: 9 trades, 7 lost, -59 % | Retire: safe now |
| conductor_pf | 2 of 4 | 0 of 1 | +0.33 | -6.07 | sells winners early | Keep (checker: one live day only) |
| conductor_p4 | 2 of 6 | 0 of 1 | +2.48 | -2.55 | Leader and Breakout hold the slot while the pair signals | Keep (checker: one live day only) |
| conductor_pp | 2 of 4 | 0 of 1 | +7.19 | -6.07 | cuts the long Opening range winners at +20 % | Too few trades |
| conductor_pl | - of 0 | - of - | - | - | no trade yet | Keep |
| trial_summit | 10 of 17 | 2 of 4 | -1.56 | -4.49 | Leader: 6 trades, 5 lost, -56 % | Retire: only with other changes |
| trial_plan_pressure | 10 of 17 | 2 of 4 | -1.56 | -4.49 | Leader: 6 trades, 5 lost, -56 % | Retire: only with other changes |
| trial_entry | 10 of 17 | 2 of 4 | -1.56 | -4.49 | Leader: 6 trades, 5 lost, -56 % | Retire: only with other changes |
| conductor_y23 | 2 of 4 | 0 of 1 | +5.10 | -6.07 | one day, the same 4 trades as the live pair | Keep |
