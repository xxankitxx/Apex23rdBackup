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

@LUCK@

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
