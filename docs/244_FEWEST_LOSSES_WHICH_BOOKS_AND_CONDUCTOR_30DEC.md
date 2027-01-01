# 244. Fewest losses: which book, group or conductor (30 Dec 2026)

Owner's question: why two live books and not four, is this the best pair, and what loses least. Fewest losses first, money second.

**How it was counted.** The 30 recorded sessions from 17 Nov to 30 Dec, because every main book ran on them. Results as saved by the engine,
less 0.52 % a trade for spread and charges. Opening range uses the corrected opening ranges (docs/191) up to 24 Dec. Money = Rs 1 lakh fresh each day,
all-in, one position at a time, before whole-lot rounding. 118 books, 18,411 groups of two to four, 44 accounts. No replay was run.
**Corrected the same evening:** the first version placed the corrected Opening range trades 15 minutes late. The figures below are right; no conclusion changed.
Script and full output: `research/fewest30dec/count.py`, `out.txt`.

## 1. Why two books and not four
The old four were Leader, Pullback, Opening range and Breakout, with a filler and refusal rules added later. They were replaced from 24 Dec.

| Same sessions, 2 to 30 Dec (20) | Trades lost | Days lost | Worst day | Money |
|-|-|-|-|-|
| **Pair: Pullback, Opening range** | 34 of 69 (49 %) | 6 | -22.7 % | **+Rs 1.10 lakh** |
| Old four, without their refusal rules | 93 of 170 (55 %) | 12 | -68.6 % | -Rs 1.12 lakh |
| Pair + Leader | 88 of 152 (58 %) | 12 | -68.6 % | -Rs 1.32 lakh |
| Pair + Breakout | 40 of 89 (45 %) | 8 | -29.5 % | +Rs 1.14 lakh |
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
| Opening with stocks + Opening fade | 20 of 49 (41 %) | 14 | -15.2 % | +Rs 1.17 lakh | +0.05 |
| Opening range | 13 of 32 (41 %) | 12 | -12.0 % | +Rs 0.70 lakh | +0.02 |
| Pullback + Opening with stocks | 46 of 104 (44 %) | 7 | -13.8 % | +Rs 3.84 lakh | +2.05 |
| **Live pair** | 48 of 107 (45 %) | 7 | -22.7 % | +Rs 3.66 lakh | +1.87 |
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

> **Corrected 1 Jan 2027 ([Doc 250](250_CLAUDE_REPLY_TO_DOC_249_01JAN.md), section 5):** parts of this selection had seen the second half. Done strictly, the fewest-loss groups were in profit afterwards 13 times in 20, not 20.

| Picked for | Loss rate, first to second half | Average trade | In profit afterwards |
|-|-|-|-|
| **Fewest losses** (best 20) | 40 to 45 % | +3.20 to +2.03 % | **20 of 20** |
| Most money (best 20) | 48 to 55 % | +1.25 to -0.28 % | **0 of 20** |

The 20 low-loss groups mostly share the same few books, so this is closer to one good result than to twenty.

## 5. What the pair is, honestly
- Range by days for its loss rate: 39 to 50 %. It lost 40 % in the first half and 50 % in the second; its money fell from Rs 2.70 to 0.96 lakh.
- Without its best three days the second half is about flat (+Rs 0.17 lakh).
- Over two earlier years, rebuilt from minute prices, it lost 867 of 1,455 trades (60 %) and about broke even or lost a little.
- 446 of the 18,411 groups beat it on both counts in the second half, but only 1 did so in both halves: Pullback + Opening range with stocks. With that many tries, some must.

## 6. Answer
1. **For the balance of losses and money: keep the pair.** Nothing tested is clearly better.
2. **For the fewest losses above everything: Opening range with big stocks agreeing, alone.** 10 losses in 30 sessions instead of 48, about one trade a day,
   and about a quarter of the pair's money. It rests on 28 trades, so its true loss rate could be anywhere from about 21 to 54 %.
3. Swapping it in for Opening range inside the pair saves 2 losses in 107 trades. That is too few to call real. It is recorded daily already.
4. Do not bring back the Leader or the old four, and do not use Filler trending.

Nothing was changed in the live account. A change before 25 January ends the frozen round.

## 7. The best earner and the safest earner, by day type and condition
48 taped sessions, 21 Oct to 30 Dec: engine replays up to 27 Nov (26), the live record after that (22). 112 books ran on all of them. Neither book
existed in October, so those days were known when they were made. Script: `research/fewest30dec/conditions.py`, output `conditions.txt`.

| | Leader +60 % (tp_c20_9y) | Opening range, big stocks agree (spot_orb45_r003) |
|-|-|-|
| All | 137 of 261 lost (52 %), **+Rs 13.50 lakh**, worst day -79 % | **19 of 48 lost (40 %)**, +Rs 1.49 lakh, worst day -22 % |
| Without best 3 days | +2.99 | +0.69 |
| First, second half | +12.48, +1.03 | +0.83, +0.66 |
| Expiry | 84 of 160 (52 %), +8.54 | 3 of 8 (38 %), +0.12 |
| Not expiry | 53 of 101 (52 %), +4.96 | 16 of 40 (40 %), +1.38 |
| Eve of expiry | 9 of 22 (41 %), +2.70 | **8 of 10 (80 %), -0.51** |
| Friday | 14 of 25 (56 %), +1.52 | 5 of 12 (42 %), +0.50 |
| Other days | 32 of 59 (54 %), +1.55 | **4 of 20 (20 %), +1.39** |

Two Fridays (6 and 20 Nov) were also eves and are in both rows. The Leader's expiry money is 27 Oct (+Rs 5.71 lakh) and 17 Nov (+2.54); the other eight expiries
together made +0.29, with days of -79, -68, -44 and -22 %.

Conditions at purchase, each split at the middle value:
- **Leader, normal days:** Nifty moving fast over the last 15 minutes, 22 of 50 lost at +8.8 % a trade; slow, 30 of 50 at +0.1 %. VIX above about 15.8, 23 of 51 at +7.4 %; below, 30 of 50 at +1.3 %.
- **Leader, expiry days:** fast +5.0 % a trade, slow 0.0 %. Regime DIRECTIONAL +5.5 %, UNCERTAIN -0.2 %.
- **Opening with stocks:** 83 % or more of the big stocks (by weight) moving its way, 6 of 22 lost at +7.1 %; 60 to 83 %, 12 of 21 at -1.4 %. Fast 7 of 22, slow 11 of 21.
  Day's range wide for the hour 6 of 21, narrow 11 of 20.

These are cuts made after seeing the results, on small counts. The eve and the 83 % readings are leads to count from here on, not rules.
