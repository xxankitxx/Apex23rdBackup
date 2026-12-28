# 193. Every trade of every book: why it lost, whether it was bought dear, and the best conductor (25 Dec 2026)

Thirty agents: 27 studied, 3 tried to prove them wrong. All 171 books and accounts are in the table at the end. Period:
30 recorded sessions, 12 Nov to 24 Dec. Checks: the 16 sessions before, and two earlier years rebuilt from minute bars.
Results are after spread and charges. The same trade in several books counts once. Nothing in the engine was changed.

## 1. The answer

1. **Losing trades:** 13,281 of 23,332 different trades lost. 108 of the 126 pattern books that traded lost more than half of theirs.
2. **Trades that go straight to a loss are mostly chance.** Random purchases with the same selling rule do it just as often.
3. **You were right that there is no check on the price paid,** in any book or account, live ones included. But no such check tested
   makes any book profitable. Paying above the signal price is not what loses the money.
4. **No improved book and no new book passed.** Section 6 has the luck check over everything tried.
5. **Best conductor: the pair you already run,** by hindsight. No honest way of choosing beat it. It is fading: +16.2 % a day
   in the first 15 sessions, +1.9 % in the last 15.

## 2. How the trades lost

| How it lost | Different trades | Share of losers |
|-|-|-|
| Straight: never even 1 % up | 6,751 | 51 % |
| Was up 1 to 5 % | 5,172 | 39 % |
| Was up 5 to 10 % | 1,030 | 8 % |
| Was up 10 % or more | 328 | 2 % |

**Straight losers against coin-toss purchases with the same selling rule:** 13.9 against 14.1 % on ordinary days, 16.6 against 16.6 % on
expiry days. Before the purchase, winners and straight losers look the same. In the next minute Nifty goes 5 or 6 points one way or the other. After
a minute a straight loser is easy to recognise, but what it does next cannot be predicted, so selling it early costs more than it saves.
**Your live books rarely have this problem:** Pullback 6 of 76, Opening range 3 of 32.

**Up and then lost:** also about what chance gives. Once 5 % up, 30 % of Pullback's trades still lost, against 32 to 37 % of random ones.
In 997 of 1,268 such losers Nifty had simply turned round. Seven new selling ideas failed. Pullback's selling rules should be left alone: after +5 % it
gained a further 3.1 % on average.

**What reduces losses for certain is trading less often in the busy books,** because each trade costs about 0.52 %. It does not make them profitable.

## 3. "Taken a little expensive without any check"

After the signal, nothing compares the price paid with the price at the signal (`paper.py:1641`). Pullback checks movement against decay, and
Opening range checks only that the quote is fresh. Worst live case: 16 Nov 10:46, 25300 put, on offer at 146.45, bought at 152.40, lost 13.6 %.

| Kind of dear (the dearest tenth) | Ordinary days | Expiry days |
|-|-|-|
| Far above its own 10-minute average | -1.12 % | -0.53 % |
| Dear against Nifty and the opposite option | -0.97 % | -0.27 % |
| Volatility jumped just before | -0.89 % | -0.51 % |
| **Paid above the signal price** | **-0.11 %** | **+2.10 %** |
| Rose fast in the last minute | -0.60 % | +1.81 % |
| *All trades on the same days* | *about -0.55 %* | *about +0.4 %* |

- **Never add a slippage limit.** A 2 % limit would have refused 233 winners and 181 losers averaging +2.1 %.
- **Refusing the bad kinds throws away winners too:** 684 of 1,736 for the first row, including +73.6 % on 22 Dec.
- **Waiting, or a cheaper order, failed in every family that tried it.** The missed trades were the good ones.
- **Live books need none of these.** Pullback had no ordinary-day purchase 7 % or more above its average in 54. Over two years Opening range did *better* when dear.
- **One small saving looks real:** when the asking price is 0.5 % or more over fair value, buying one second later saves about 0.25 %. It worked on all 30 days, on random
  purchases too. It is a cost saving for busy test books, not an edge, and hardly touches the live pair. It cannot be tested over two years.

## 4. The most profitable conductor

Hindsight: each row was picked after seeing the results. Rs 1 lakh left to grow.

| | Trades lost | Days lost | At book prices | Through the real order book |
|-|-|-|-|-|
| Best four: Pullback, Opening range, sq_expand, rev_fbreak | 72 of 153 | 10 | Rs 62.7 lakh | about 24 |
| **The live pair, right opening ranges** | 48 of 102 | 11 | Rs 8.2 lakh | about 7.0 |
| Pullback alone | 36 of 76 | 7 | Rs 6.9 lakh | - |
| c20_9y alone | 89 of 156 | 14 | Rs 0.2 lakh | - |
| A typical single book | - | - | Rs 0.26 lakh | - |

- **The best four is what luck looks like.** With each book's days shuffled, the same search did as well 35 times in 40. The best group of the first
  15 days shrank Rs 1 lakh to about Rs 2,000 in the next 15.
- **The fairest figure for the pair:** Rs 1 lakh fresh each day, whole lots, real order book: 10 of 30 days lost, **Rs 2.49 lakh** made; Rs 0.90 lakh without the best three
  days. Both books were chosen knowing these days. Over two earlier years, at rebuilt prices that read it too low, the pair only about broke even or lost a little.
- **Grown figures stop being believable at about Rs 5 lakh,** because the order is then larger than what is on offer. The code has no limit on order size.

| Way of choosing | Result against the pair |
|-|-|
| 15 ways of picking a fixed group from past days | 14 worse by 0.7 to 27 points a day; one simply held the pair |
| Learning which book to follow, day by day | Worse without 17 Nov; no better than a coin toss among the same books |
| Several accounts side by side (74,000 groups) | None grew a lakh as far |
| The Leader on expiry days, the pair otherwise | Looked like +17.4 % a day; all of it was 17 Nov; over two years 2.2 points a day worse |
| A third book behind the pair | 29 of 34 hurt |
| The 43 practice accounts | All 25 that ran from 17 Nov lose without their best day |
| A trained model as the chooser (81 accounts) | -13.7 % a day on average |

**Why choosing fails:** a book's last results say almost nothing about its next. Some of the biggest winners came right after a loss of the same book.

## 5. Changes and new books tested

**New books, all failed:** the opposite side after a failed break (three kinds), only the second break of the opening range, a new expiry-day pullback, a too-deep
pullback that recovers, a turn before the day's extreme, leaving a stuck price on expiry, a slow steady climb, the opposite side after a big gain turns, buying a call and a put
together. Deeper options, spreads and longer holds were worse too: decay is not the main enemy, Nifty going the wrong way is.
**Two traps:** the slow climb passed every recent check (+2.9 % a trade) and lost 1.2 % over two years; the expiry idea went from +8.8 to -3.6 %.

| Lead | After the checker |
|-|-|
| **Pullback: skip when the option is dearer than the last time Nifty was at this level** | Weak, but best. 30 days: 15 skipped, 12 losers. Two years: helps. The 16 days before: wrong, 6 of 7 skipped were winners |
| **Pullback: skip a "falling knife"** (futures pushing hard against it) | Weak. 14 skipped, 11 losers. The limit was set after seeing losers; the gain goes if read a second or two later |
| Leader: skip when 1.4 % over fair value on ordinary days | Weak. The checker's version refused 9 (8 losers), all recent |
| Expiry options far above their average | Weak. Your main books' dear purchases did better lately |
| orbfade added to the pair | Broken. Two agents used a selling rule it does not have |
| Buy while volatility falls | Broken. Costs Pullback 3 points a day |

**No lead has earned the live account or a shadow account.** The first two are counted from saved records, with no change to any trade. After the close:

    py -3.13 research/loss30/count_checks.py

Mark, fixed before the results, at exactly 30 skipped trades from 28 Dec (about 63 and 73 sessions): they average below -1 %, at least 4 points worse than the
rest, and are still worse without the biggest loser among them. A useless rule passes 3 to 6 times in 100. If the effect is only as large as over two years, it will probably fail.

## 6. The luck check

Tonight's agents recorded 7,559 settings: 3,167 changed trades on ten or more days, worth about 200 to 350 separate tries.

- **Does any changed book make money? None passes,** even allowing one false find in ten, with or without the three best days (17 Nov, 1 and 8 Dec). Pure luck gives a best
  result this good 23 to 38 % of the time. Adding last night's 4,245 settings changes nothing.
- **Most "improvements" are just fewer trades.** Clever refusals gained 2.35 points a day; dropping the same number blindly gained 1.75. Of 657 changes that beat their old book, 585 still lose money.
- **Picked on half the days, checked on the other half:** the best 1 % promised +16.4 % a day and gave +1.4. The best 10 % promised +7.0 and gave -1.0.
- **The two Pullback checks:** alone, luck does as well 4 % (dearer) and 1.5 % (falling knife) of the time. After counting everything tried, 99 % and about 90 %. Count them; do not switch them on.
- **The one-second fill saving is not luck,** but it is only 0.15 to 0.26 % per trade touched, and part of it may be quotes recorded a second apart. Only real fills would settle it.
- **Pullback is still the only book above the luck line:** +3.49 % a trade; luck gives a best book this good 2 to 3 % of the time, or 6 to 11 % without the three best days.
- **But Pullback is fading:** +6.6, +2.9, then +1.1 % a trade in the first, middle and last ten sessions. The 16 sessions before also gave +1.1, so the first ten were the unusual part.
  **Expect +1.5 % a trade or less.** Two earlier years gave -0.7 %, on rebuilt prices that may read it about 1.4 too low.

## 7. What to do

1. **Keep the live pair unchanged** on Monday, with the four fixes already on.
2. **Run the two counters after the close:** the one above and `py -3.13 research/shadow30/track.py` (docs/192).
3. **Built on 25 Dec, on your word; it records only and changes no trade.** From the next start of the engine, every trade in every book and account saves the bid and
   ask at its signal (`trigger_bid`, `trigger_ask`), and how far the ask had moved by the purchase (`ask_slip`). Signals that lapsed before a purchase are kept too, with
   both prices (`lapsed_signals`, the last 60 for each book). They are in `data/paper/<day>.json`. Judge after about 20 sessions.
4. **Later, in one tested step:** an off switch for books that add nothing. The table says which.

## 8. Limits

- 23 pattern books and 17 accounts have no tested change of their own; their answer comes from sister books. Worst trades were read by family, not for every single book.
- Only six expiry days in the 30 sessions and three before.
- One price a second. 17 of 146 live trades are over 1.5 points off their exact price; it favours no lead (Pullback +3.5 instead of +3.4 % a trade, pair +9.3 instead of +9.0 % a day).
- Of 26 main figures recomputed, 21 matched, 4 were slightly off and 1 could not be reproduced (how many trades a 1 % limit would refuse); no conclusion changed.
- A model would have found a hidden pattern worth 2 % a trade. One of 1 % or less could still be missed.
- Said during the work and **withdrawn**: that the falling-knife check was the strongest candidate for a shadow account; that the pair grew Rs 1 lakh to 8.2 lakh as a realistic figure.

Reports: `research/loss30/agents/01.md` to `30.md`. This table: `research/loss30/make_doc.py`.

## 9. Every book and account

Last 30 sessions, after costs. "Straight" = never 1 % up. "Gave back" = was 5 % or more up and still lost. "Dear" = two or more of five dearness measures in the top fifth.

| Book | Lost | Straight | Gave back | Dear ones lost | Average trade % | Main reason | Decision |
|-|-|-|-|-|-|-|-|
| edge_bracket_only | 114 of 197 | 18 | 49 | 56 of 89 | +0.98 | breakouts that turned back at once | KEEP |
| edge_breakout | 86 of 149 | 11 | 34 | 29 of 45 | -0.11 | breakout turned back | STOP |
| spot_pb45 | 49 of 99 | 5 | 29 | 6 of 14 | -1.95 | index stop is far away, so the option can fall 15 to 50 % | KEEP |
| edge_gate_trail | 44 of 79 | 6 | 16 | 15 of 24 | +0.36 | same buys as edge_gate_only | STOP |
| edge_gate_only | 40 of 77 | 6 | 14 | 15 of 24 | -0.42 | same buys as apex_edge | KEEP |
| apex_edge | 36 of 76 | 6 | 16 | 12 of 24 | +3.41 | 5 of 6: Nifty kept falling through the 50 % level; 1 expiry breakout bought at the top second | KEEP |
| spot_pb45_r002 | 5 of 23 | 0 | 3 | 2 of 6 | +2.33 | none | STOP |
| spot_ft_prem10 | 449 of 890 | 141 | 129 | 301 of 615 | -0.35 | Nifty back inside its 12-minute range within a minute (137 of 141), but 300 of 441 winners also came back; the worst five were expiry afternoons where -10 % is 5 to 14 ... | STOP |
| spot_orb45 | 14 of 32 | 3 | 7 | 9 of 20 | +1.86 | 7, 10 and 22 Dec: 10 Dec was the wrong range, the others poked 2 to 3 points and turned | KEEP |
| spot_orb45_r005 | 14 of 32 | 3 | 7 | 9 of 20 | +1.86 | exact copy | STOP |
| spot_orb45_r003 | 11 of 28 | 2 | 5 | 7 of 17 | +3.05 | copy less four refusals | KEEP |
| orbfade | 10 of 22 | 2 | 3 | 0 of 1 | +2.34 | 16 and 24 Dec: the break it bet against kept going | KEEP |
| spot_orb45_r002 | 3 of 6 | 1 | 2 | 3 of 5 | +10.95 | copy of spot_orb45 on expiry days | STOP |
| mem_brk | no trade | - | - | - | - | - | KEEP (no record) |
| spot_dc12_t12_first | 768 of 1166 | 277 | 101 | 272 of 431 | -0.43 | buys the first second of a break; nothing known about the side | STOP, but then no book records first-touch entries (its _r003 also stops) |
| spot_dc12_t12_first_r003 | 742 of 1128 | 276 | 95 | 270 of 426 | -0.47 | near copy of first | STOP |
| spot_dc12_t12 | 405 of 593 | 138 | 49 | 87 of 133 | -0.34 | entry does not know the side; 5 points against before 5 for; random_entry fails straight just as often | KEEP as comparison only |
| spot_dc12_t12_nolock | 409 of 592 | 138 | 53 | 91 of 132 | -0.47 | all buys are the parent's | STOP |
| spot_dc12_t12_1130 | 369 of 526 | 134 | 31 | 60 of 87 | -0.71 | all buys are the parent's | STOP |
| spot_dc12_t12_r002 | 81 of 132 | 16 | 29 | 50 of 79 | +1.16 | 118 of 132 trades are the parent's expiry trades | STOP |
| lvl_trail | 122 of 197 | 20 | 46 | 56 of 87 | -0.14 | expiry: bought at the first touch of the level while Nifty was still falling and the level broke within a minute; other days: the pullback simply went on | KEEP |
| lvl_trail_be | 122 of 197 | 20 | 46 | 56 of 87 | +0.03 | expiry: bought at the first touch of the level while Nifty was still falling and the level broke within a minute; other days: the pullback simply went on | STOP |
| spot_dual | 118 of 194 | 19 | 55 | 53 of 85 | -0.57 | expiry: bought at the first touch of the level while Nifty was still falling and the level broke within a minute; other days: the pullback simply went on | STOP |
| spot_dual_lvl | 113 of 192 | 19 | 46 | 54 of 88 | -0.25 | expiry: bought at the first touch of the level while Nifty was still falling and the level broke within a minute; other days: the pullback simply went on | KEEP |
| spot_dual_rg | 113 of 188 | 19 | 50 | 53 of 85 | -0.33 | expiry: bought at the first touch of the level while Nifty was still falling and the level broke within a minute; other days: the pullback simply went on | KEEP |
| lvl_trail_re | 113 of 184 | 21 | 42 | 50 of 80 | -0.27 | expiry: bought at the first touch of the level while Nifty was still falling and the level broke within a minute; other days: the pullback simply went on | One of the two is enough: stop this one when conductor_candidate stops, keep its settings line; t28_gap stays |
| lvl_trail_rx_c10 | 109 of 181 | 21 | 40 | 48 of 80 | +0.02 | expiry: bought at the first touch of the level while Nifty was still falling and the level broke within a minute; other days: the pullback simply went on | STOP |
| lvl_trail_rx | 110 of 180 | 20 | 41 | 48 of 78 | -0.16 | expiry: bought at the first touch of the level while Nifty was still falling and the level broke within a minute; other days: the pullback simply went on | STOP |
| lvl_trail_rx_be | 110 of 180 | 20 | 41 | 48 of 78 | +0.02 | expiry: bought at the first touch of the level while Nifty was still falling and the level broke within a minute; other days: the pullback simply went on | STOP |
| t28_all | 274 of 433 | 79 | 81 | 102 of 166 | -0.52 | Nifty kept going against it at once; nothing in the record at the buy separates these from winners | STOP |
| t28_d46 | 116 of 185 | 22 | 45 | 51 of 83 | -0.38 | Nifty kept going against it at once; nothing in the record at the buy separates these from winners | STOP |
| t28_gap | 113 of 184 | 21 | 42 | 50 of 80 | -0.27 | Nifty kept going against it at once; nothing in the record at the buy separates these from winners | KEEP, it is the same book as lvl_trail_re (184 of 184) |
| t28_cheapK | 107 of 176 | 18 | 43 | 50 of 81 | +0.12 | Nifty kept going against it at once; nothing in the record at the buy separates these from winners | STOP (agent 05, newer and direct evidence); last night said KEEP |
| t28_nohigh | 104 of 174 | 20 | 40 | 45 of 72 | +0.33 | Nifty kept going against it at once; nothing in the record at the buy separates these from winners | STOP (agent 05, newer and direct evidence); last night said KEEP |
| t28_req | 103 of 171 | 21 | 39 | 50 of 80 | +0.03 | Nifty kept going against it at once; nothing in the record at the buy separates these from winners | KEEP |
| t28_core | 105 of 163 | 20 | 40 | 51 of 81 | -0.63 | Nifty kept going against it at once; nothing in the record at the buy separates these from winners | STOP |
| t28_dur20 | 103 of 162 | 19 | 38 | 50 of 79 | -0.57 | Nifty kept going against it at once; nothing in the record at the buy separates these from winners | KEEP (an account reads it) |
| t28_cheap | 95 of 160 | 20 | 36 | 45 of 70 | +0.11 | Nifty kept going against it at once; nothing in the record at the buy separates these from winners | STOP |
| t28_fill | 262 of 431 | 68 | 88 | 78 of 129 | +0.03 | fillers: Nifty fell back through the level; +10/-7 needs 44 wins in 100, gets 42; expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | KEEP |
| t28_core_fill | 259 of 426 | 66 | 84 | 103 of 168 | -0.43 | fillers: Nifty fell back through the level; +10/-7 needs 44 wins in 100, gets 42; expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | STOP |
| t28_d46_fill | 256 of 426 | 62 | 87 | 101 of 163 | -0.27 | fillers: Nifty fell back through the level; +10/-7 needs 44 wins in 100, gets 42; expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | STOP |
| t28_fwd | 141 of 228 | 33 | 50 | 61 of 84 | -1.05 | expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | STOP |
| t28_mh15 | 114 of 186 | 23 | 40 | 50 of 80 | +0.05 | expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | KEEP |
| t28_ts | 116 of 185 | 29 | 41 | 51 of 80 | -0.18 | expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | KEEP |
| t28_gap_ts | 116 of 185 | 29 | 41 | 51 of 80 | -0.18 | expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | STOP |
| t28_tt8 | 101 of 183 | 21 | 31 | 48 of 80 | +0.37 | expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | KEEP |
| t28_st20 | 108 of 180 | 19 | 42 | 50 of 78 | -0.30 | expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | STOP |
| t28_bidpile | 111 of 177 | 22 | 41 | 48 of 75 | -0.56 | expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | STOP |
| t28_ivfall | 82 of 136 | 16 | 28 | 38 of 62 | +0.24 | expiry retests: 10 % stop hit within a minute; pullbacks: bounce did not come | KEEP |
| c20_9e | 104 of 202 | 22 | 43 | 68 of 134 | -1.36 | expiry days: Nifty turned within seconds of breaking its 10-minute range | STOP |
| c20_9t | 86 of 178 | 22 | 28 | 54 of 109 | -0.34 | expiry days: Nifty turned within seconds of breaking its 10-minute range | STOP |
| c20_9h | 93 of 178 | 20 | 39 | 56 of 112 | -0.83 | expiry days: Nifty turned within seconds of breaking its 10-minute range | STOP |
| c20_8x | 111 of 177 | 20 | 55 | 64 of 110 | -0.55 | expiry days: Nifty turned within seconds of breaking its 10-minute range | STOP |
| c20_9v | 97 of 171 | 19 | 45 | 59 of 103 | +0.21 | expiry days: Nifty turned within seconds of breaking its 10-minute range | STOP |
| c20_9x | 96 of 169 | 19 | 45 | 59 of 103 | +0.15 | expiry days: Nifty turned within seconds of breaking its 10-minute range | KEEP |
| RAW | 96 of 169 | 19 | 45 | 59 of 103 | +0.15 | expiry days: Nifty turned within seconds of breaking its 10-minute range | STOP |
| c20_9s | 89 of 157 | 18 | 41 | 59 of 104 | +0.48 | expiry days: Nifty turned within seconds of breaking its 10-minute range | KEEP |
| c20_9y | 89 of 156 | 18 | 40 | 57 of 99 | +0.63 | expiry days: Nifty turned within seconds of breaking its 10-minute range | KEEP |
| c20_9x_r004 | 74 of 133 | 16 | 34 | 57 of 101 | +0.73 | expiry days: Nifty turned within seconds of breaking its 10-minute range | STOP |
| c20_9x_r002 | 57 of 102 | 14 | 26 | 56 of 100 | +1.31 | expiry days: Nifty turned within seconds of breaking its 10-minute range | STOP |
| fx_c20_9y | 88 of 258 | 35 | 8 | 67 of 188 | -0.12 | same buys plus 13 straight losers bought back within 60 s of its own sale | KEEP (judge from 28 Dec) |
| rx_c20_9y | 90 of 157 | 18 | 40 | 58 of 100 | +0.59 | same buys as c20_9y | STOP |
| fr_c20_9y | 94 of 156 | 18 | 45 | 61 of 99 | +0.46 | same buys as c20_9y | STOP |
| ts_c20_9y | 90 of 156 | 19 | 38 | 58 of 101 | +0.41 | same buys as c20_9y | KEEP only because accounts read it |
| st15_c20_9y | 90 of 155 | 19 | 38 | 57 of 99 | +0.50 | same buys as c20_9y | STOP |
| tp_c20_9y | 85 of 152 | 17 | 37 | 58 of 101 | +0.71 | same buys as c20_9y | STOP |
| pgb_c20_9y | 84 of 150 | 17 | 37 | 57 of 99 | +0.89 | same buys as c20_9y | STOP |
| lw_c20_9y | 84 of 150 | 17 | 37 | 57 of 99 | +0.85 | same buys as c20_9y | STOP |
| pm_c20_9y | 71 of 128 | 14 | 32 | 44 of 77 | +1.14 | same buys as c20_9y without expiry buys from 13:30 | STOP |
| thr_sis | 51 of 95 | 13 | 15 | 26 of 42 | -2.54 | an 8-point minute says nothing about the next one | STOP |
| thr_hw | 42 of 92 | 6 | 13 | 18 of 41 | -0.56 | same | STOP |
| adv_expand | 180 of 326 | 34 | 74 | 90 of 159 | +0.07 | Nifty turned within a minute of the buy (straight losers: -10 points on average after 60 s) | KEEP |
| ch_break | 46 of 93 | 7 | 14 | 24 of 46 | -0.88 | new 10-minute high or low bought at its last point; Nifty turned back (-20 points after 60 s) | KEEP |
| sq_expand | 34 of 60 | 5 | 22 | 9 of 19 | +2.05 | box break failed at once | KEEP |
| rev_fbreak | 16 of 27 | 6 | 4 | 1 of 1 | +1.27 | the reversal did not come; slow deaths (-3 points after 60 s) | KEEP |
| noise_brk | 11 of 26 | 5 | 3 | 6 of 10 | -0.89 | minute-close buy after a 55-point run; Nifty turned within 60 s | KEEP |
| itm_vw | 9 of 21 | 1 | 4 | 5 of 12 | -0.54 | expiry day, minute-close buy after the option had already jumped (10 to 41 % in a minute in the dear losers) | KEEP |
| summit_turn | 12 of 19 | 2 | 5 | 4 of 8 | -1.43 | the failed break ran on | KEEP |
| ec_noise_brk | 11 of 18 | 5 | 3 | 5 of 6 | -3.82 | same buys as noise_brk | STOP later or leave: 18 trades prove nothing; last night TOO FEW |
| m2.0_s0.5_novol | 36 of 57 | 17 | 6 | 23 of 40 | -0.27 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| m1.5_s0.4 | 23 of 34 | 11 | 7 | 15 of 24 | -0.50 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| m2.0_s0.4 | 23 of 34 | 11 | 7 | 15 of 24 | -0.50 | futures turned back within seconds of the buy; the contract was fairly priced for the move | STOP |
| m2.5_s0.4 | 22 of 33 | 10 | 7 | 14 of 23 | -0.40 | futures turned back within seconds of the buy; the contract was fairly priced for the move | STOP |
| m1.5_s0.4_r003 | 22 of 33 | 11 | 6 | 15 of 24 | -0.46 | futures turned back within seconds of the buy; the contract was fairly priced for the move | STOP |
| m1.5_s0.5 | 14 of 23 | 4 | 6 | 11 of 18 | +1.31 | futures turned back within seconds of the buy; the contract was fairly priced for the move | STOP |
| m2.0_s0.5 | 14 of 23 | 4 | 6 | 11 of 18 | +1.31 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| m2.5_s0.5 | 14 of 23 | 4 | 6 | 11 of 18 | +1.31 | futures turned back within seconds of the buy; the contract was fairly priced for the move | STOP |
| m2.0_s0.5_bookexit | 13 of 23 | 10 | 3 | 11 of 18 | +0.48 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| m2.0_s0.5_ivinterp | 14 of 23 | 4 | 6 | 11 of 18 | +1.31 | futures turned back within seconds of the buy; the contract was fairly priced for the move | STOP |
| m2.0_s0.5_tvfast | 15 of 23 | 8 | 3 | 12 of 18 | +0.42 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| m2.0_s0.5_d20 | 12 of 21 | 3 | 6 | 10 of 17 | -0.42 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| m2.0_s0.5_trend | 10 of 18 | 3 | 3 | 8 of 14 | +3.73 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| m1.5_s0.6 | 11 of 16 | 3 | 4 | 8 of 12 | +2.22 | futures turned back within seconds of the buy; the contract was fairly priced for the move | STOP |
| m2.0_s0.6 | 11 of 16 | 3 | 4 | 8 of 12 | +2.22 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| m2.5_s0.6 | 11 of 16 | 3 | 4 | 8 of 12 | +2.22 | futures turned back within seconds of the buy; the contract was fairly priced for the move | STOP |
| m1.5_s0.4_r002 | 7 of 13 | 3 | 2 | 6 of 12 | +1.37 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| gap3_s0.4 | 5 of 7 | 2 | 2 | 3 of 5 | +2.38 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| gap3_s0.4_r003 | 5 of 7 | 2 | 2 | 3 of 5 | +2.38 | futures turned back within seconds of the buy; the contract was fairly priced for the move | STOP |
| gap5_s0.4 | 5 of 6 | 1 | 2 | 2 of 3 | +1.12 | futures turned back within seconds of the buy; the contract was fairly priced for the move | STOP |
| gap3_s0.4_r002 | 1 of 3 | 0 | 1 | 1 of 3 | +9.55 | futures turned back within seconds of the buy; the contract was fairly priced for the move | KEEP |
| fade_switch | 654 of 1271 | 337 | 31 | 142 of 281 | -0.33 | 12-point stop, 3-minute hold: random buys with this exit are straight losers just as often (25 %) | STOP |
| fade_switch_r002 | 472 of 929 | 228 | 28 | 84 of 175 | -0.17 | same trades as fade_switch | STOP |
| premium_momentum | 270 of 428 | 77 | 67 | 168 of 283 | -0.87 | buys after a 5-minute rise in the option; 29.1 % fell straight against 25.4 % for random buys | STOP |
| futures_only | 145 of 236 | 49 | 31 | 54 of 89 | +0.07 | no knowledge of side: 21.2 % fell straight against 24.7 % for random buys (within luck) | STOP (after its trend lead is counted) |
| random_entry | 107 of 164 | 35 | 17 | 15 of 29 | -0.68 | chance | CHANGE |
| straddle_spike | 53 of 89 | 13 | 20 | 48 of 83 | +0.27 | 12-point stop is one minute of noise on expiry day; bought at the top of the jump | CHANGE |
| fade3x | 7 of 11 | 1 | 4 | 1 of 2 | -0.76 | caught a falling market at 09:33 | KEEP |
| fade60 | 7 of 7 | 2 | 0 | 1 of 1 | -9.42 | move kept running | KEEP |
| fade20 | 2 of 3 | 1 | 0 | 0 of 0 | -6.55 | move kept running | KEEP |
| fade60x | 1 of 3 | 0 | 0 | 0 of 0 | +13.93 | - | KEEP |
| n06_ctl_breadth | 1152 of 2180 | 565 | 70 | 222 of 406 | -0.75 | The big stocks had moved, Nifty did not follow | KEEP (comparison only) |
| n02_ctl_mr | 1062 of 1957 | 675 | 33 | 144 of 272 | -0.37 | A 30-second move went on instead of turning | STOP (with n02_relax) |
| n01_ctl_price_ind | 990 of 1770 | 499 | 59 | 129 of 251 | -0.75 | Copy of n01_ctl_price | STOP (copy) |
| n01_ctl_price | 989 of 1762 | 501 | 58 | 130 of 252 | -0.77 | A 60-second move went on instead of turning | KEEP (comparison only) |
| n01_ctl_flow | 315 of 575 | 174 | 21 | 120 of 227 | -0.53 | The burst of orders was the end of the move | KEEP (comparison only) |
| n02_relax | 249 of 479 | 187 | 3 | 28 of 60 | -0.47 | The push came back; stop only a few points away | STOP |
| n06_lead | 53 of 81 | 29 | 0 | 8 of 15 | -0.71 | The leading group stopped leading | KEEP (record only, too few trades) |
| n01_absorb | 36 of 49 | 19 | 4 | 8 of 11 | -1.85 | The "absorbed" selling or buying simply went on; half gone in 23 s | KEEP (record only, too few trades) |
| n01_release | 15 of 23 | 7 | 2 | 7 of 9 | -0.36 | Price fell back through the level in 19 s | KEEP (record only, too few trades) |
| s03_recruit | 1994 of 2870 | 1540 | 15 | 304 of 474 | -0.53 | Sold when the breadth reading flips, half of them within 23 s | STOP |
| p05_adaptive | 916 of 1589 | 614 | 1 | 157 of 286 | -0.34 | Forecast changed its mind within seconds (table fault, fixed 24 Dec) or -5 % stop hit | KEEP (judge from 28 Dec) |
| p02_clock | 650 of 1226 | 344 | 0 | 162 of 300 | -0.44 | -5 % stop inside the option's own wobble; forecast has no direction | KEEP while p05_adaptive runs (its untouched twin); agent 13 says STOP |
| p02_ctl_mom | 445 of 833 | 195 | 0 | 207 of 405 | -0.54 | -5 % stop after a 14-point futures burst that turned at once | KEEP (comparison) |
| p02_top1 | 272 of 520 | 126 | 2 | 88 of 177 | -0.42 | -5 % stop in 20 s; the surest forecasts are no better | KEEP (test of the forecast) |
| s01_transmit | 237 of 411 | 161 | 6 | 93 of 158 | -0.65 | Gap reversed or 10-point stop; signal equals random | STOP |
| s01_ctl_sfut | 114 of 240 | 63 | 8 | 71 of 145 | -0.40 | 10-point stop straight after the burst | STOP |
| s01_ctl_cash | 111 of 236 | 65 | 8 | 63 of 141 | -0.12 | 10-point stop straight after the burst | KEEP |
| conductor_f5 | 299 of 531 | 108 | 63 | 134 of 238 | -0.20 | losses copied from its books (forecast/transmission: 148 losers, -862 %; Leader: 72 losers, -753 %) | RETIRE (docs/192) |
| conductor_f4 | 267 of 460 | 108 | 69 | 101 of 176 | -0.21 | losses copied from its books (Leader: 71 losers, -751 %; order-flow/breadth: 122 losers, -507 %) | RETIRE (docs/192) |
| conductor_f3 | 200 of 339 | 50 | 77 | 96 of 162 | +0.14 | losses copied from its books (Leader: 70 losers, -731 %; t28: 45 losers, -308 %) | RETIRE (docs/192) |
| conductor_d1 | 198 of 335 | 44 | 75 | 100 of 170 | -0.70 | losses copied from its books (Leader: 123 losers, -1385 %; expansion/noise breakouts: 30 losers, -298 %) | RETIRE (docs/192) |
| conductor_f1 | 194 of 318 | 50 | 69 | 89 of 149 | +0.03 | losses copied from its books (Leader: 71 losers, -745 %; expansion/noise breakouts: 30 losers, -298 %) | RETIRE (docs/192) |
| conductor_f6 | 163 of 281 | 49 | 61 | 76 of 129 | -0.04 | losses copied from its books (Leader: 72 losers, -753 %; expansion/noise breakouts: 29 losers, -294 %) | RETIRE (docs/192) |
| conductor_fd | 158 of 265 | 36 | 63 | 76 of 127 | +0.09 | losses copied from its books (Leader: 72 losers, -753 %; expansion/noise breakouts: 30 losers, -298 %) | RETIRE (docs/192) |
| conductor_ts | 153 of 262 | 36 | 64 | 80 of 139 | +0.59 | losses copied from its books (Leader: 79 losers, -838 %; expansion/noise breakouts: 30 losers, -298 %) | RETIRE (docs/192) |
| conductor_rt | 142 of 252 | 36 | 53 | 72 of 129 | -0.07 | losses copied from its books (Leader: 66 losers, -741 %; expansion/noise breakouts: 30 losers, -298 %) | RETIRE (docs/192) |
| conductor_xs | 148 of 248 | 35 | 61 | 75 of 126 | -0.11 | losses copied from its books (Leader: 73 losers, -769 %; expansion/noise breakouts: 30 losers, -298 %) | RETIRE (docs/192) |
| conductor_m | 147 of 247 | 35 | 61 | 75 of 126 | -0.05 | losses copied from its books (Leader: 72 losers, -753 %; expansion/noise breakouts: 30 losers, -298 %) | KEEP (docs/192) |
| conductor_f2 | 147 of 247 | 35 | 61 | 75 of 126 | -0.05 | losses copied from its books (Leader: 72 losers, -753 %; expansion/noise breakouts: 30 losers, -298 %) | RETIRE (docs/192) |
| conductor_alt | 147 of 247 | 35 | 61 | 75 of 125 | +0.04 | losses copied from its books (Leader: 72 losers, -748 %; expansion/noise breakouts: 30 losers, -298 %) | RETIRE (docs/192) |
| conductor_wp60 | 127 of 220 | 28 | 52 | 66 of 110 | +0.27 | losses copied from its books (Leader: 65 losers, -692 %; expansion/noise breakouts: 20 losers, -197 %) | RETIRE (docs/192) |
| conductor_candidate | 119 of 204 | 25 | 51 | 68 of 119 | +0.43 | losses copied from its books (Leader: 95 losers, -1009 %; t28: 17 losers, -126 %) | RETIRE (docs/192) |
| conductor_g1 | 123 of 199 | 31 | 51 | 66 of 110 | +0.07 | losses copied from its books (Leader: 66 losers, -717 %; expansion/noise breakouts: 23 losers, -207 %) | RETIRE (docs/192) |
| conductor_g3 | 115 of 196 | 27 | 51 | 64 of 110 | -0.18 | losses copied from its books (Leader: 55 losers, -576 %; expansion/noise breakouts: 25 losers, -280 %) | RETIRE (docs/192) |
| conductor_g2 | 116 of 189 | 28 | 44 | 51 of 89 | -0.83 | losses copied from its books (Leader: 62 losers, -666 %; expansion/noise breakouts: 19 losers, -181 %) | RETIRE (docs/192) |
| conductor | 109 of 177 | 24 | 47 | 51 of 83 | -0.22 | losses copied from its books (Leader: 62 losers, -597 %; expansion/noise breakouts: 19 losers, -196 %) | KEEP (docs/192) |
| conductor_sl | 104 of 171 | 24 | 40 | 48 of 74 | +0.05 | losses copied from its books (Leader: 48 losers, -499 %; Pullback: 20 losers, -181 %) | RETIRE (docs/192) |
| conductor_v1 | 93 of 169 | 19 | 40 | 59 of 105 | +0.28 | losses copied from its books (Leader: 93 losers, -1123 %) | RETIRE (docs/192) |
| conductor_g4 | 101 of 168 | 26 | 45 | 69 of 116 | +0.35 | losses copied from its books (Leader: 48 losers, -589 %; expansion/noise breakouts: 24 losers, -238 %) | RETIRE (docs/192) |
| conductor_fo | 8 of 9 | 2 | 0 | 1 of 1 | -8.39 | losses copied from its books (fades/comparison: 8 losers, -77 %) | RETIRE (docs/192) |
| conductor_f7 | 155 of 264 | 37 | 64 | 79 of 138 | +0.08 | losses copied from its books (Leader: 70 losers, -746 %; expansion/noise breakouts: 41 losers, -396 %) | RETIRE (docs/192) |
| conductor_nd | 167 of 262 | 47 | 54 | 27 of 46 | -0.82 | losses copied from its books (t28: 80 losers, -500 %; 12-minute breakout: 67 losers, -389 %) | RETIRE (docs/192) |
| conductor_f8 | 154 of 260 | 40 | 61 | 75 of 126 | +0.00 | losses copied from its books (Leader: 72 losers, -753 %; expansion/noise breakouts: 37 losers, -359 %) | RETIRE (docs/192) |
| conductor_p1 | 103 of 188 | 44 | 14 | 48 of 84 | -0.52 | losses copied from its books (forecast/transmission: 64 losers, -379 %; Leader: 18 losers, -192 %) | RETIRE (docs/192) |
| conductor_rg | 82 of 143 | 23 | 29 | 36 of 60 | +0.25 | losses copied from its books (Leader: 38 losers, -384 %; expansion/noise breakouts: 15 losers, -165 %) | RETIRE (docs/192) |
| conductor_fl | 41 of 71 | 9 | 14 | 25 of 40 | -0.81 | losses copied from its books (Leader: 20 losers, -226 %; expansion/noise breakouts: 9 losers, -103 %) | RETIRE (docs/192) |
| conductor_cy | 35 of 67 | 7 | 14 | 21 of 37 | -0.29 | losses copied from its books (Leader: 17 losers, -222 %; expansion/noise breakouts: 8 losers, -101 %) | RETIRE (docs/192) |
| conductor_c9s | 35 of 67 | 7 | 14 | 21 of 36 | -0.57 | losses copied from its books (Leader: 17 losers, -226 %; expansion/noise breakouts: 8 losers, -101 %) | RETIRE (docs/192) |
| conductor_av | 32 of 66 | 12 | 9 | 16 of 30 | +2.50 | losses copied from its books (Pullback: 15 losers, -155 %; expansion/noise breakouts: 10 losers, -126 %) | KEEP (docs/192) |
| conductor_cxe | 24 of 47 | 6 | 10 | 12 of 21 | +1.02 | losses copied from its books (Leader: 9 losers, -110 %; expansion/noise breakouts: 7 losers, -83 %) | RETIRE (docs/192) |
| conductor_four | 26 of 47 | 6 | 9 | 12 of 21 | +0.83 | losses copied from its books (Leader: 11 losers, -108 %; expansion/noise breakouts: 7 losers, -83 %) | KEEP (docs/192) |
| conductor_alpha | 20 of 37 | 7 | 7 | 11 of 18 | +0.50 | losses copied from its books (expansion/noise breakouts: 7 losers, -83 %; Leader: 5 losers, -74 %) | RETIRE (docs/192) |
| conductor_s17 | 12 of 22 | 4 | 4 | 7 of 12 | -1.06 | losses copied from its books (Leader: 7 losers, -80 %; Opening range: 2 losers, -22 %) | STOP, but its settings line must stay |
| trial_summit | 10 of 17 | 4 | 4 | 6 of 11 | -1.56 | losses copied from its books (Leader: 5 losers, -74 %; Opening range: 2 losers, -22 %) | STOP only together with the start-up check |
| trial_plan_pressure | 10 of 17 | 4 | 4 | 6 of 11 | -1.56 | losses copied from its books (Leader: 5 losers, -74 %; Opening range: 2 losers, -22 %) | STOP only together with the start-up check |
| trial_entry | 10 of 17 | 4 | 4 | 6 of 11 | -1.56 | losses copied from its books (Leader: 5 losers, -74 %; Opening range: 2 losers, -22 %) | STOP only together with the start-up check |
| conductor_p4 | 2 of 6 | 0 | 1 | 0 of 0 | +2.48 | losses copied from its books (Leader: 1 losers, -16 %; Pullback: 1 losers, -2 %) | KEEP, treat pf, p4, pp alike: one live day each |
| conductor_pf | 2 of 4 | 1 | 1 | 0 of 1 | +0.33 | losses copied from its books (Pullback: 2 losers, -12 %) | KEEP, treat pf, p4, pp alike: one live day each |
| conductor_pp | 2 of 4 | 1 | 1 | 0 of 1 | +7.19 | losses copied from its books (Pullback: 2 losers, -12 %) | KEEP, treat pf, p4, pp alike: one live day each |
| conductor_y23 | 2 of 4 | 1 | 1 | 0 of 1 | +5.10 | losses copied from its books (Pullback: 2 losers, -12 %) | KEEP (docs/192) |
| conductor_pl | no trade | - | - | - | - | - | KEEP (no record) |
