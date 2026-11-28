# 118 — Reach card, version 2: the stop chance, the opening-range book, the live month

28 November 2026, evening. Follows doc 116. The card still only describes a trade at entry. It blocks nothing and
changes no entry, exit or size.

## What the owner asked

After doc 116 five things were still not right: the stop chance was overstated; the opening-range book's numbers were
unchecked; the live month ran above the card; the card did not cut losers; the card had not been seen on screen with
a position. "Please improve what is still not right and make it right."

## Result in one table

Chances in 100, predicted against happened. "Year, unseen half" is the half-year of history that was not used to set
anything.

| Item | Before (version 1) | Now (version 2) | Standing |
|---|---|---|---|
| Pullback book, stop first — year, unseen half | 56 predicted, 45 happened | 46 predicted, 45 happened | Fixed |
| Pullback book, +20 % — year, unseen half | 22 predicted, 20 happened | 21 predicted, 20 happened | Kept |
| Pullback book, +10 % / +30 % — year, unseen half | 44 / 12 predicted, 46 / 10 happened | 46 / 10 predicted, 46 / 10 happened | Kept |
| Opening-range book, +20 % shown before its stop — two half-years | 28, 29 predicted; 46, 39 happened | 46, 44 predicted; 46, 39 happened | Fixed, now checked |
| Pullback book, 56 live trades — +20 % | 22 predicted, 32 happened | 22 predicted, 32 happened | Not fixed (see 3) |
| Pullback book, 56 live trades — stop first | 59 predicted, 29 happened | 48 predicted, 29 happened | Half fixed (see 3) |
| Fewer losers from the card | no | no | Not achieved (see 4) |
| Seen on screen with a position | no | yes, in the preview | Done, not yet on a live trade |

## 1. Why the stop chance was overstated, and the correction

Version 1 assumed Nifty keeps moving after the entry as fast as in the 30 minutes before it, with no lean either way.
On 466 pullback entries in the first half-year (H1) neither holds:

- **Nifty slows down.** In the 10 to 30 minutes after an entry it moved at 0.82 of its earlier speed. The earlier 30
  minutes contain the impulse that created the trade, so they overstate the ordinary speed.
- **There is a small early bounce the trade's way.** About 0.24 of one minute's ordinary move (2 to 3 points), all in
  the first two minutes, nothing after.

Both were measured on Nifty's movement, not tuned to make the hit rates fit. A slower market means fewer stops and
fewer targets; the bounce gives the targets back. That is why version 1's target number was already right while its
stop number was not.

A third change: time decay is now a steady drag on the trade (theta divided by delta, in Nifty points a minute)
instead of a lump added to the target distance. For a 30-minute hold the two are close. For a hold of hours they are
not (section 2).

Check, pullback book, +20 / -10 / 30 minutes:

| Data | Trades | +20 % predicted → happened | Stop predicted → happened | Clock predicted → happened |
|---|---|---|---|---|
| H1 (where the two numbers were measured) | 466 | 24 → 24 | 51 → 48 | 25 → 28 |
| H2 (not used) | 410 | 21 → 20 | 46 → 45 | 33 → 35 |
| Recorded month, twin entries | 74 | 19 → 26 | 45 → 38 | 36 → 37 |
| Recorded month, the book's real trades | 56 | 22 → 32 | 48 → 29 | 30 → 39 |

On H2 the stop chance also ranks trades: in fifths by predicted stop chance, 27 → 32, 38 → 38, 48 → 46, 58 → 50,
61 → 60. The +20 % chance in fifths: 4 → 10, 11 → 15, 19 → 11, 31 → 28, 38 → 38.

## 2. The opening-range book

Version 1 gave this book the pullback book's arithmetic and marked it "guide". Two things were wrong for it. Its
clock is not 30 minutes but the 15:00 flatten, and charging half of those hours of time decay up front put every
target out of reach (28 predicted, 46 happened). Its stop is not only the premium: the trade is also out when Nifty
comes back through the far edge of the opening range.

Version 2 uses the book's own stop (whichever of the two is nearer), its own clock, and time decay as a drag. Nothing
is fitted for this book. The number is the chance the premium **shows** +X % before that stop.

Test: the engine's entry rule (first break of the 09:15 to 10:00 range, one per direction) on the year of history
with a model option, and on the recorded days with real quotes.

| Data | Breaks | +10 % | +20 % | +30 % | Stop before +20 % |
|---|---|---|---|---|---|
| H1 | 286 | 63 → 63 | 46 → 46 | 34 → 35 | 50 → 47 |
| H2 | 310 | 62 → 61 | 44 → 39 | 32 → 29 | 49 → 45 |
| Recorded month, twin entries | 32 | 62 → 72 | 44 → 56 | 32 → 41 | 50 → 44 |
| The book's 28 real trades, path followed to the stop or 15:00 | 28 | 64 → 71 | 45 → 57 | 33 → 39 | 50 → 43 |

What the card cannot say for this book: what the trade will bank. The book books at the first level ahead and locks
gains. Of its 28 real trades the premium showed +20 % in 25 of 100 while the book still held them, against 57 of 100
if followed to the end. The card says this in words on every opening-range entry.

For this book only one class stands apart: entries with a +20 % chance under 40 ("slow market") reached it 18 times
in 100 on H2, the rest 44 times in 100.

## 3. The live month ran above the card — not corrected, and why

On the real trades Nifty behaved differently from the year: after the pullback entries it moved at 0.66 of its
earlier speed (year 0.82) and leaned +13 points the trade's way in 30 minutes (year +5). The stop distance itself is
right: Nifty reached it in 27 of 100 trades and the book stopped out in 29 of 100.

So the gap is the market of that month, not the arithmetic. Setting the card to the month's own behaviour would be
fitting 56 trades from about 20 days, and the four-year test of 14 November already found the recorded window to
be the best quarter of seventeen. The card is therefore left on the year's numbers and says on every entry that the live month did
better.

What was added instead: `py -3.13 -m apex.reach_score` reads the closed trades and prints, per book, what the cards
said against what happened, with the margin of luck. It counts only trades that carry a version-2 card, so it starts
empty and fills from the next session. About 50 trades are needed before it can say which of the two the market is
following.

## 4. Fewer losers — not achieved

The corrected card predicts how often the target and the stop are hit. It does not separate money. On the unseen
half-year, by the card's class:

| Class | Trades | Mean result | Losers in 100 |
|---|---|---|---|
| Slow market (+20 % under 18 in 100) | 199 | +0.70 % | 51 |
| Normal market | 70 | −0.78 % | 60 |
| Fast market (28 or more) | 141 | +1.46 % | 58 |

A slow market gives fewer targets but also fewer stops and more small clock exits. Refusing slow entries would not
cut losers, and doc 116 already tested and rejected that. Nothing in this work changes doc 116's conclusion.

## 5. Seen on screen

The preview server (`py -3.13 -m apex.preview_server`) now builds its sample position with the real card. Read off
the page: heading "CHANCE BY MARKET SPEED (CHECKED ON A YEAR)", chips 50 % / 21 % / 8 %, badge "NORMAL MARKET: +20 %
IS 21 IN 100", and the full sentence with the stop and clock chances. No script errors from this change (two missing
files, twins.css and held.js, fail to load in the preview; they were missing before).

Not yet seen: a real position in the live engine. The first live entry on the next session is that check.

## What changed in the code

- `apex/engine/reach.py` — version 2 (theta as drag; pullback speed 0.82 and bounce 0.24; opening-range stop and
  clock; statuses `first_passage_v2`, `first_passage_v2_shown`, `first_passage_v2_unverified`; `outcome()` for the
  live score). One card takes about 1.5 ms and is worked out once per entry.
- `apex/reach_score.py` — the running live score (read-only).
- `apex/static/app.js` — the heading for the three statuses.
- `apex/engine/trade_conviction.py` — a comment only.
- `apex/preview_server.py` — the sample position carries the real card.
- `tests/test_reach.py` — 16 tests, all pass.
- `research/first_passage/an7.py` to `an12.py`, `orb_twin.py` — the measurements above.

## Limits

- The year tests use a model option with a fixed implied volatility; only the recorded month has real quotes.
- A pullback entry on an expiry day, or any entry that is not a pullback on the bracket book, is marked "guide":
  the two constants were measured on non-expiry pullback entries.
- Tests: the 16 card tests and the conviction, conductor and pool tests pass (33 in the last run). The full suite was
  not run: the overnight replay was writing under `data/` and the test fence reports that as an error.
- The overnight replay's later tapes will carry version-2 cards and its first four version-1 cards. The cards do not
  affect any trade, so the replay's results are not touched.
