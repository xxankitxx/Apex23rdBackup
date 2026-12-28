# Can the pair's trades be bought a tad cheaper? (23 Dec 2026)

## The answer

**No rule here is worth running, not even as a shadow account. Keep buying at once.**

- Costs are small beside the average trade. A round trip costs about 0.5 % of the premium in prices and charges, against an average rule gain of +4.0 % a trade.
- 39 patient ways to buy were fixed in advance. On losing days, 22 had fewer than buying at once, but mostly by trading less. On money, only 3 of 39 ended higher in the main view.
- The best one (a limit 1 % under the ask, 60 seconds, otherwise skip) looks good in hindsight. With 39 tries and no real effect, luck alone gives a best result this good or better about 81 % of the time.
- Waiting misses runners. In the first minute the big winners dip almost as often as the losers, so a dip does not tell them apart.

These are the live trades of apex_edge and spot_orb45, 9 Nov to 23 Dec 2026: 31 sessions, 30 with a trade, 108 trades, 98 after one position at a time.

## Were the prices right?

Yes. For all 108 trades the recorded last price, bid and ask match the journal exactly at the buy and at the sale. My order-book fills also match what the live accounts booked on 23 Dec (for example bought 147.925, sold 159.145).

## 1. What a trade really costs

Whole all-in quantity walked through the visible order book, plus the charges in the account's own code. Each day starts with 1 lakh; "1 lakh becomes" strings the days together.

| 98 trades, the books' own sale times | losing days | won | sum of trade % | 1 lakh becomes |
|---|---|---|---|---|
| rule prices, no charges | 10 of 30 | 54 | +394.7 | Rs 14,51,383 |
| real prices and charges | 10 of 30 | 53 | +327.5 | Rs 8,72,862 |

| cost, % of premium | average trade | total |
|---|---|---|
| paid above the rule price | 0.07 | 7.0 |
| sold below the rule price | 0.15 | 14.2 |
| charges, both sides | 0.29 | 28.7 |
| together | 0.51 | 49.9 |

- The other 17 points between +394.7 and +327.5 are cash left idle by whole lots, not a cost.
- The gap between bid and ask averages 0.22 %. That is all a perfectly patient buyer could save without the price itself falling.
- The visible book covered the whole order on 95 of 98 buys and 97 of 98 sales. The rest use the best price.
- **The true costs are probably a little higher.** In the recorded feed the last price updates several times a second, but bid and ask only about every 1.6 seconds. In a fast move the ask on the screen is old. One refresh later the ask was on average 0.12 % higher for apex_edge and 0.38 % higher for spot_orb45. Priced one refresh later on both sides, 1 lakh becomes Rs 6,72,667 instead of Rs 8,72,862, with the same 10 losing days. The live accounts' order-book fills have this weakness too.

Every trade is in trades.csv.

## 2. Buying patiently

How it was done:
- A limit counts from the ask at the trigger. It fills when the ask comes down to it, or when a trade prints below it. The whole quantity is assumed filled, which is kind to the patient rules.
- An unfilled order keeps the account busy until it expires. It is cancelled if the book itself has already sold.
- apex_edge: +20 % / -10 % / 30 minutes / 15:00 recounted from the price the account really paid, watched on the last price, sold 1 second after the level is seen.
- spot_orb45: sold when the book sold. Its -10 % stop and profit lock were not recounted.
- "Buy at once" uses the same recounted exits here, so it reads 12 losing days and Rs 5,61,303, not the figures in section 1.

| way to buy | losing days | trades | sum % | 1 lakh becomes | first 15 days | last 16 days | winners missed (their %) | losers avoided (their %) |
|---|---|---|---|---|---|---|---|---|
| **buy at once** | 12 | 98 | +283 | **5,61,303** | 3,71,646 | 1,51,032 | 0 | 0 |
| 1 % lower, 30 s, or skip | 9 | 71 | +252 | 4,57,246 | 2,43,902 | 1,87,471 | 16 (+211) | 15 (-176) |
| 1 % lower, 60 s, or skip | 9 | 78 | +329 | 10,17,866 | 4,27,184 | 2,38,273 | 11 (+141) | 12 (-115) |
| 1 % lower, 180 s, or skip | 10 | 88 | +322 | 9,07,529 | 3,93,980 | 2,30,349 | 7 (+97) | 6 (-61) |
| 2 % lower, 30 s, or skip | 10 | 51 | +163 | 2,16,086 | 1,34,601 | 1,60,539 | 28 (+359) | 22 (-227) |
| 2 % lower, 60 s, or skip | 10 | 63 | +215 | 3,26,251 | 2,01,309 | 1,62,065 | 22 (+267) | 17 (-175) |
| 2 % lower, 180 s, or skip | 11 | 80 | +273 | 4,79,702 | 2,36,450 | 2,02,876 | 12 (+160) | 10 (-92) |
| 3 % lower, 60 s, or skip | 8 | 47 | +127 | 1,91,301 | 1,64,642 | 1,16,192 | 30 (+438) | 25 (-247) |
| 5 % lower, 30 s, or skip | 4 | 11 | +8 | 97,929 | 1,13,067 | 86,612 | 48 (+707) | 39 (-399) |
| 5 % lower, 180 s, or skip | 9 | 53 | +253 | 4,88,353 | 1,79,335 | 2,72,314 | 30 (+382) | 21 (-198) |
| 1 % lower, 60 s, then buy anyway | 11 | 97 | +305 | 6,76,032 | 4,32,033 | 1,56,477 | 1 (+18) | 0 |
| 2 % lower, 60 s, then buy anyway | 12 | 98 | +178 | 1,63,106 | 1,95,285 | 83,522 | 2 (+36) | 0 |
| wait 5 s, then buy | 11 | 98 | +274 | 5,10,077 | 3,64,616 | 1,39,894 | 0 | 0 |
| wait 15 s, then buy | 14 | 98 | +173 | 1,93,015 | 2,44,279 | 79,014 | 0 | 0 |
| wait 30 s, then buy | 15 | 98 | +120 | 1,17,799 | 2,69,504 | 43,710 | 0 | 0 |
| rest at the bid, 60 s, or skip | 12 | 87 | +218 | 3,26,173 | 2,58,104 | 1,26,373 | 8 (+125) | 3 (-12) |
| rest at the mid, 60 s, or skip | 11 | 89 | +228 | 3,53,162 | 2,87,196 | 1,22,969 | 6 (+104) | 3 (-12) |

All 39 are in tables.md and variants.csv. The missed and avoided counts are on the 98 buy-at-once trades.

**In all 18 skip rules the winners missed were worth more than the losers avoided.** Two of them still end ahead (1 % lower for 60 s and for 180 s), because the trades that did fill were bought 0.8 to 0.9 % cheaper. The third rule that ends ahead is "1 % lower, 60 s, then buy anyway".

**Dips do not separate winners from losers.** Share of trades whose ask fell at least 2 % under the trigger ask within 60 seconds: big winners (+15 % and more) 59 %, all winners 50 %, losers 59 %.

**Resting at the bid or the middle does not pay.** It saves 0.1 to 0.2 % on what fills and misses 4 to 12 winners.

## 3. Does the best one hold?

"1 % lower, 60 s, or skip" (9 losing days, Rs 10.2 lakh):

For it:
- Ahead of buying at once in both halves, and in all six ways I priced it.
- Beats 98 % of accounts that skip the same number of trades at random.

Against it:
- It is the best of 39. When no rule has any real effect, luck gives a best result this good or better about 81 % of the time.
- The same limit at 30 seconds loses to buying at once. 2 % lower at 60 seconds loses badly in the main view (it is ahead only with the recorded exits). A real effect should not switch off next door.
- Without its two best days its lead falls from 1.81 times to 1.21 times. 23 Dec alone gives 1.30 times.
- It passed up a +28.6 %, a +20.4 %, a +19.1 % and a +17.7 % trade.

Choosing the rule only from other days (buying at once ends at Rs 5,61,303):

| how it was chosen | result | buying at once, same days |
|---|---|---|
| each day left out in turn, by money | Rs 7,96,406, 9 losing days | Rs 5,61,303, 12 |
| the same, exits at the books' recorded times | Rs 4,00,567, 11 losing days | Rs 8,72,862, 10 |
| the same, orders priced one refresh later | Rs 2,19,169, 11 losing days | Rs 4,65,115, 11 |
| each day left out in turn, by fewest losing days | Rs 97,929, 4 losing days, 11 trades | Rs 5,61,303, 12 |
| best of the first half, run on the second | Rs 88,626, 8 losing days | Rs 1,51,032, 7 |
| best of the second half, run on the first | Rs 1,79,335, 6 losing days | Rs 3,71,646, 5 |

Over all six views, choosing by money with a day left out beats buying at once in 2 of 6, and half against half in 2 of 12.

## Recommendation

**None.** Buy at once. If someone reopens this after more sessions, test only "1 % lower, 60 s, or skip" and nothing else, on days after 23 Dec.

## Limits

- 30 trading days, 98 trades, and one trade (spot_orb45, 8 Dec, +89 % after costs) is a large part of any total.
- 39 ways to buy, each run under 2 exit treatments and 3 pricing views (234 account runs). The views are checks, not extra tries.
- Real queue position, partial fills and the effect of our own order are unknown.
- Files: extract.py (tapes to paths/), sim.py (tables.md, trades.csv, variants.csv), extra.py (extra.txt), missed.py.
