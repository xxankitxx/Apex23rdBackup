# The two-book account on the two years before it was picked (23 Dec 2026)

Pullback = apex_edge. Opening range = spot_orb45. Rules exactly as they stand today; nothing was tuned.

## The answer

**No. On 471 earlier sessions (14 Nov 2024 to 16 Oct 2026, real option prices) the pair did not make money after costs. It roughly broke even
before costs and lost on more days than it won.**

- 262 losing days, 206 winning, 3 without a trade. 867 of 1,455 trades lost (60 %).
- Average trade after costs: **-0.12 %**. The data cannot tell this from zero (range -0.79 to +0.55 %). With double costs it is -0.63 %.
- The live record averages +3.51 % a trade. That is far above the top of this range.
- No stretch of 31 sessions in the two years came near the live one: live day results add up to +311 %, the best old stretch to +211 %, the middle one to -6 %.

## 1. Does the simulation reproduce the live trades?

31 live sessions, 9 Nov to 23 Dec, the two books' own 108 trades. "Matched" = same side, within 2 minutes.

| | Pullback (76 live) | Opening range (32 live) |
|---|---|---|
| true second-by-second prices: matched | 57 (75 %), 55 on the same strike | 25 (78 %), 24 on the same strike |
| prices rebuilt from minute bars, as for the old years: matched | 53 (70 %) | 25 (78 %) |

| The pair, same 31 sessions | losing days | trades | lost | average after costs | range |
|---|---|---|---|---|---|
| the live record | 10 | 98 | 45 | +3.51 % | +0.6 to +6.4 |
| simulated, true seconds | 14 | 102 | 48 | +2.39 % | +0.5 to +4.4 |
| simulated, rebuilt from minute bars | 17 | 105 | 56 | +0.87 % | -1.0 to +2.6 |

The rules are coded correctly: most matched trades start within seconds of the live ones, on the same strike. Opening range also differs because its
stop was -20 % until 1 Dec and is -10 % here throughout.

**The rebuilt prices score lower, and this is the main weakness.** On all 45 recorded sessions they give 0.94 % a trade less than true seconds
(range 0.01 to 2.00). When both take the same trade the results are close; the gap comes from the trades only one of them takes.
Two readings fit, and I cannot separate them:
- the rebuild misses something real, so the old years are too low; or
- the recorded sessions flatter the exact trades taken, because the rules were written and the books picked on those same days.

If the whole gap is a fault of the rebuild, the old years become about **+0.8 % a trade**, still under a quarter of the live figure.
At double cost that would be about +0.3 %.

## 2. Main table: real option bars, 471 sessions

A minute bar does not say whether its high or its low came first. "Stop first" is pessimistic, "target first" optimistic; the middle row follows the future's own seconds.

| | losing days | winning days | trades | lost | before costs | after costs (range) | double cost |
|---|---|---|---|---|---|---|---|
| **Pair**, middle | 262 | 206 | 1,455 | 867 | +0.39 % | **-0.12 %** (-0.79 to +0.55) | -0.63 % |
| Pair, stop first | 280 | 188 | 1,466 | 913 | -0.33 % | -0.84 % (-1.51 to -0.17) | -1.35 % |
| Pair, target first | 259 | 209 | 1,455 | 858 | +0.58 % | +0.07 % (-0.59 to +0.74) | -0.44 % |
| **Pullback alone**, middle | 233 | 149 | 950 | 589 | -0.19 % | **-0.69 %** (-1.50 to +0.12) | -1.20 % |
| Pullback, stop first | 238 | 144 | 958 | 607 | -0.58 % | -1.09 % (-1.93 to -0.33) | -1.60 % |
| Pullback, target first | 229 | 153 | 950 | 580 | +0.10 % | -0.41 % (-1.22 to +0.47) | -0.91 % |
| **Opening range alone**, middle | 253 | 198 | 570 | 325 | +0.88 % | **+0.37 %** (-0.76 to +1.55) | -0.14 % |
| Opening range, stop first | 267 | 184 | 570 | 351 | -0.26 % | -0.77 % (-1.90 to +0.39) | -1.27 % |
| Opening range, target first | 253 | 198 | 570 | 325 | +0.88 % | +0.37 % (-0.73 to +1.52) | -0.14 % |

Pair, middle row: trade results add up to -175 %, day results (each day from a fresh 1 lakh) to -137 %. The best five days add up to +434 %; without them -571 %.
Longest run of losing days: 9. Worst day: -47 %. Carried forward all-in, 1 lakh is wiped out in every version of the pair, optimistic included.

## 3. Quarter by quarter (pair, middle row, after costs)

| quarter | sessions | losing days | trades | lost | average | Pullback alone | Opening range alone | pair, stop first |
|---|---|---|---|---|---|---|---|---|
| 2024 Q4 (from 14 Nov) | 31 | 18 | 120 | 73 | -0.63 % | -2.21 % | +1.78 % | -2.98 % |
| 2025 Q1 | 61 | 31 | 229 | 142 | -0.49 % | -0.78 % | -0.39 % | -1.11 % |
| 2025 Q2 | 61 | 43 | 196 | 128 | -0.97 % | -1.39 % | -0.52 % | -1.77 % |
| 2025 Q3 | 63 | 36 | 173 | 105 | -0.26 % | -1.34 % | +0.88 % | -0.60 % |
| 2025 Q4 | 60 | 27 | 158 | 90 | +0.92 % | -1.01 % | +3.39 % | +0.39 % |
| 2026 Q1 | 59 | 34 | 198 | 123 | -0.24 % | -0.30 % | -0.49 % | -0.79 % |
| 2026 Q2 | 60 | 33 | 188 | 96 | +0.82 % | +1.72 % | -0.99 % | +0.49 % |
| 2026 Q3 | 65 | 33 | 149 | 85 | +0.16 % | -1.16 % | +0.35 % | -0.65 % |
| 2026 Q4 (to 16 Oct) | 11 | 7 | 44 | 25 | -0.64 % | -0.06 % | -0.83 % | -1.05 % |

The pair is above zero in 3 of 9 quarters, Pullback alone in 1 of 9, Opening range alone in 4 of 9.

## 4. Expiry days, calls and puts (middle row, after costs)

| | losing days | trades | lost | average (range) | stop first |
|---|---|---|---|---|---|
| pair, expiry days | 58 of 100 | 305 | 197 | -0.24 % (-1.83 to +1.49) | -2.50 % |
| pair, other days | 204 of 371 | 1,150 | 670 | -0.09 % (-0.81 to +0.64) | -0.39 % |
| pair, calls | | 698 | 403 | +0.31 % (-0.72 to +1.34) | -0.52 % |
| pair, puts | | 757 | 464 | -0.51 % (-1.36 to +0.39) | -1.13 % |
| Pullback, expiry / other days | | 197 / 753 | 128 / 461 | -0.18 % / -0.83 % | -2.04 % / -0.83 % |
| Pullback, calls / puts | | 445 / 505 | 267 / 322 | -0.12 % / -1.19 % | -0.69 % / -1.45 % |
| Opening range, expiry / other days | | 115 / 455 | 74 / 251 | -0.57 % / +0.61 % | -3.37 % / -0.11 % |
| Opening range, calls / puts | | 286 / 284 | 160 / 165 | +0.55 % / +0.19 % | -0.58 % / -0.95 % |

Expiry days depend heavily on which came first inside a minute, so their figure is the least certain. No group is clearly above zero.

## 5. Separate and weaker: 494 sessions with MODELLED option prices (15 Nov 2022 to 13 Nov 2024)

No real option bars exist here. Prices come from a formula using the real India VIX, and the index's path inside each minute is assumed.
On 94 later sessions with real bars the model gave the pair +0.97 % against +1.41 % on the real bars.

| | losing days | trades | lost | after costs (range) | double cost |
|---|---|---|---|---|---|
| pair | 280 of 494 | 1,336 | 831 | -0.32 % (-0.99 to +0.41) | -0.83 % |
| pair, stop first | 300 | 1,345 | 876 | -1.28 % (-1.98 to -0.58) | -1.79 % |
| Pullback alone | 198 | 792 | 519 | -1.06 % (-1.94 to -0.17) | -1.57 % |
| Opening range alone | 261 | 587 | 344 | +0.47 % (-0.72 to +1.71) | -0.04 % |

Different days, same picture: Pullback loses, Opening range is about zero, the pair does not pay its costs.

## 6. How it was done

- **Entries** are decided by the live code itself (evaluate_spot_breakout, which calls evaluate_pullback and evaluate_orb; choose_contract; buyer_edge_gate; the 45-minute window
  and day-state classes) with today's config.VARIANTS, fed once a second. No engine and no replay was run. Exits are my own code for the same rules.
- **Index seconds** for the old years: the broker's one-second future, tied to the index's real open, high, low and close of every minute.
- **Option prices**: real one-minute bars of the nearest expiry, joined second by second by the index's move, touching each bar's real high and low. Stops and targets fill at their level (live: -10.2 % and +20.2 % for Pullback).
- **Costs** (task K): 0.07 % on the buy, 0.15 % on the sale, plus the account's own charges; about 0.51 % a trade. Today's lot size throughout.
- **Account**: 1 lakh each day, all-in, one position, Pullback first, a signal while busy is skipped.
- Ranges: whole days drawn at random 4,000 times.
- 3 sessions left out: 23 Sep, 1 Oct and 21 Oct 2025 (missing or broken second data).
- 19 Oct to 6 Nov 2026 is kept out of every table: the rules were being written on those days.

**One thing was changed after seeing a result, and you should know it.** My first rebuild of the index gave the pair +0.23 % (range -0.49 to +0.96;
stop first -0.57 %, double cost -0.28 %, 253 losing days). Because rebuilt prices scored below true seconds, I looked for the cause and found it in the index, not the option prices (why_gap.txt).
I then chose a closer rebuild by its error against the true index only, not by profit (idx_error.txt: its error in the movement reading that the Pullback gate uses fell from 13 % to 4 %),
and ran the old years once more. The tables above are that second run; tables.txt has the first. Both say the same: about zero. Section 5 was run once.

## 7. Limits

- The rebuilt trades are not the exact trades the live engine would have taken: about a quarter to a third differ.
- Bid-ask gaps of 2024 and 2025 are unknown; today's are used. The double-cost column covers a wider gap.
- Feed faults and missed entries are not modelled.
- The four-year test of 14 Nov found the same for the old champion pattern: the recorded weeks were unusually kind.

## 8. Leads, all untested

- Opening range on days that are not expiry days: +0.61 % a trade, but the range includes zero and stop-first is -0.11 %. Found by looking at the tables. Not a finding.

Files: sim.py, sim2.py (second index rebuild), model.py, why_gap.py, idx_error.py, tables.py; tables2.txt (main), tables.txt (first run and section 5), why_gap.txt, idx_error.txt,
trades_hist2.csv (every trade behind section 2), trades_hist.csv, out/, out2/.
