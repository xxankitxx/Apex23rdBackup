# 244. Fewest losses: which book, group or conductor (30 Dec 2026)

Owner's question: why two live books and not four, is this the best pair, and what loses least. Fewest losses first, money second.

**How it was counted.** The 30 recorded sessions from 17 Nov to 30 Dec, because every main book ran on them. Results as saved by the engine,
less 0.52 % a trade for spread and charges. Opening range uses the corrected opening ranges (docs/191) up to 24 Dec. Money = Rs 1 lakh fresh each day,
all-in, one position at a time, before whole-lot rounding. 118 books, 18,411 groups of two to four, 44 accounts. No replay was run.
Script and full output: `research/fewest30dec/count.py`, `out.txt`.

## 1. Why two books and not four
The old four were Leader, Pullback, Opening range and Breakout, with a filler and refusal rules added later. They were replaced from 24 Dec.

| Same sessions, 2 to 30 Dec (20) | Trades lost | Days lost | Worst day | Money |
|-|-|-|-|-|
| **Pair: Pullback, Opening range** | 35 of 70 (50 %) | 7 | -22.7 % | **+Rs 0.95 lakh** |
| Old four, without their refusal rules | 90 of 168 (54 %) | 12 | -72.3 % | -Rs 0.73 lakh |
| Pair + Leader | 85 of 149 (57 %) | 12 | -72.3 % | -Rs 1.00 lakh |
| Pair + Breakout | 42 of 91 (46 %) | 8 | -34.7 % | +Rs 0.99 lakh |
| Leader alone | 63 of 106 (59 %) | 15 | -68.2 % | -Rs 2.00 lakh |
| Breakout alone | 13 of 30 (43 %) | 6 | -32.9 % | -Rs 0.38 lakh |

The live account as it really traded: 9 Nov to 23 Dec, **114 of 189 lost (60 %), 18 of 31 days lost**. The pair from 24 Dec: 6 of 15 lost, no losing day in 4.
The old rules on those same 4 days, on paper: 10 of 18 lost, 3 days lost.

## 2. Fewest losses, 30 sessions

| | Trades lost | Days lost | Worst day | Money | Without best 3 days |
|-|-|-|-|-|-|
| Filler trending (spot_pb45_r002) | 7 of 26 (27 %) | 3 | **-56.7 %** | **-Rs 0.39 lakh** | -1.48 |
| Filler trending + Opening with stocks | 17 of 54 (31 %) | 11 | **-60.7 %** | +Rs 0.54 lakh | -0.69 |
| **Opening range, big stocks agree (spot_orb45_r003)** | **10 of 28 (36 %)** | 9 | -11.7 % | +Rs 0.98 lakh | +0.30 |
| Opening with stocks + Opening fade | 19 of 50 (38 %) | 13 | -15.2 % | +Rs 1.40 lakh | +0.28 |
| Opening range | 13 of 32 (41 %) | 12 | -12.0 % | +Rs 0.70 lakh | +0.02 |
| Pullback + Opening with stocks | 47 of 103 (46 %) | 9 | -13.8 % | +Rs 3.32 lakh | +1.73 |
| **Live pair** | 50 of 107 (47 %) | 9 | -22.7 % | +Rs 3.04 lakh | +1.45 |
| Pullback | 38 of 79 (48 %) | 8 | -13.8 % | +Rs 2.53 lakh | +1.15 |

Few losses alone is not safety. Filler trending wins 73 % and still loses money, because it has no price stop: single losses of -63, -53 and -42 %.
Only 13 of the 104 books with 20 or more trades won more than half of them.

## 3. Most money

| | Trades lost | Days lost | Worst day | Money | Without best 3 days |
|-|-|-|-|-|-|
| Best group: Pullback, s01_ctl_cash, sq_expand, Leader | 205 of 407 (50 %) | 17 | -62.7 % | +Rs 12.13 lakh | **-0.80** |
| Best single book: c20_9x_r004 (a Leader version) | 79 of 146 (54 %) | 10 | -79.3 % | +Rs 3.72 lakh | -1.49 |

All of it comes from three days. Of the accounts that ran all 30 sessions, every one loses without its best three days.

## 4. Does the choice hold on days it has not seen?
Groups picked on the first 15 sessions, then judged on the last 15:

| Picked for | Loss rate, first to second half | Average trade | In profit afterwards |
|-|-|-|-|
| **Fewest losses** (best 20) | 40 to 42 % | +1.64 to +1.52 % | **20 of 20** |
| Most money (best 20) | 48 to 55 % | +1.19 to -0.26 % | **0 of 20** |

The 20 low-loss groups mostly share the same Opening range trades, so this is closer to one good result than to twenty.

## 5. What the pair is, honestly
- Range by days for its loss rate: 41 to 53 %. It lost 42 % in the first half and 51 % in the second; its money fell from Rs 2.23 to 0.81 lakh.
- Without its best three days the second half is about flat (+Rs 0.02 lakh).
- Over two earlier years, rebuilt from minute prices, it lost 867 of 1,455 trades (60 %) and about broke even or lost a little.
- 697 of the 18,411 groups beat it on both counts in the second half, but only 3 did so in both halves, two of them by using Opening range with stocks. With that many tries, some must.

## 6. Answer
1. **For the balance of losses and money: keep the pair.** Nothing tested is clearly better.
2. **For the fewest losses above everything: Opening range with big stocks agreeing, alone.** 10 losses in 30 sessions instead of 50, about one trade a day,
   and about a third of the pair's money. It rests on 28 trades, so its true loss rate could be anywhere from about 21 to 54 %.
3. Swapping it in for Opening range inside the pair saves 3 losses in 107 trades. That is too few to call real. It is recorded daily already.
4. Do not bring back the Leader or the old four, and do not use Filler trending.

Nothing was changed in the live account. A change before 25 January ends the frozen round.
