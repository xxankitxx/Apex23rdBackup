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
| Retire, safe now (all practice accounts) | {a} |
| Retire, only together with other code changes | {b} |
| Keep | {keep} |
| Too few trades to judge | {few} |
| Fix, or fixed on 24 Dec and still to be judged | {fix} |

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
