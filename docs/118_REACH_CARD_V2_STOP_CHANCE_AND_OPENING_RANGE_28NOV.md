# 118 — Reach card: what a ten-reviewer audit found, and version 3

28-29 November 2026. This replaces the first text of this document, which described version 2 of the card and
overstated how well it had been checked. The card still only describes a trade at entry. It blocks nothing and
changes no entry, exit or size.

## 1. What happened

Version 2 was written on 28 November to fix an overstated stop chance. Ten independent review agents then went
through the code, the research and this document. They found one real calculation bug, several places where the
check was weaker than I had written, two wrong figures, misleading screen wording, a tool that could block the
engine's save, and tests that let most bugs through. I reproduced the serious ones myself. Version 3 fixes what can
be fixed; section 5 lists what cannot.

## 2. Where the card stands now

Chances in 100, predicted against happened. History is two years of futures (18 Nov 2024 to 16 Oct 2026) with a
model option; "year 1" and "year 2" are its two halves. Ranges in brackets are the 95 % range of the gap (happened
minus predicted), resampling whole days.

**Pullback book (+20 % / −10 % / 30 minutes)**

| Data | Trades | +20 % first | Stop first | Clock |
|---|---|---|---|---|
| Year 1 | 462 | 26 → 24 (−6 to +1) | 50 → 48 (−6 to +3) | 24 → 28 |
| Year 2 | 402 | 22 → 19 (−6 to +1) | 46 → 46 (−4 to +5) | 32 → 35 |
| Recorded month, twin entries, real quotes | 74 | 22 → 26 (−7 to +17) | 48 → 38 (−21 to 0) | 30 → 37 |
| The book's real trades, ordinary days | 45 | 19 → 27 (12 trades) | 46 → 27 (12 trades) | — |

Touching +10 % at some point: 51 → 49 (year 1), 48 → 46 (year 2), 48 → 59 (recorded month).

**Opening-range book (premium shows +X % before its stop, if held to 15:00), ordinary days**

| Data | Breaks | +10 % | +20 % | +30 % | Stop before +20 % |
|---|---|---|---|---|---|
| Year 1 | 229 | 66 → 63 | 48 → 46 (−8 to +5) | 36 → 34 | 45 → 45 |
| Year 2 | 246 | 64 → 60 | 44 → 36 (−14 to −2) | 32 → 28 | 42 → 43 |
| Recorded month, twin entries | 25 | 64 → 68 | 44 → 52 (−10 to +26) | 32 → 44 | 46 → 48 |
| The book's real trades, followed to the end | 21 | — | 43 → 57 (12 trades) | — | — |
| The same 21 trades while the book held them | 21 | — | 24 (5 trades) | — | — |

How to read this honestly:

- **The pullback book's averages fit the history, in-sample.** Its two constants (section 3) are measured on the
  same two years. There is no untouched year: I called year 2 "unseen" before, and that was wrong, because its miss
  under version 1 is what prompted version 2 and I compared model forms on both years.
- **The opening-range book over-predicts year 2** by about 8 in 100, and the range excludes zero. It fits year 1.
- **The recorded month and the real trades ran better than the card on both books.** With 45 and 21 trades the
  margin of luck is about ±7 and ±11, so this is suggestive, not proven. The four-year test of 14 November found
  the recorded window to be the best quarter of seventeen.
- **The average hides opposite errors by time of day.** Year 2, pullback book: 10:45 to 12:45, +20 % 18 → 10 and
  stop 41 → 53; after 12:45, +20 % 20 → 23 and stop 44 → 37. The afternoon stop is overstated in all three data
  sets. Not corrected (section 5).
- **Only two classes are real.** Pullback cards of 28 or more reached +20 % 32 times in 100 in both years. Cards
  under 28 reached it 12 to 15 times whether the card said 10 or 23. For the opening-range book, cards under 40
  showed +20 % 14 to 17 times, the rest 43 to 50. The screen now shows "higher odds" or "lower odds" and nothing
  finer.
- **The classes do not separate money.** Year 2, pullback: lower odds +1.04 % a trade with 49 losers in 100
  (cards under 18) and −1.81 % with 63 losers (cards 18 to 28); higher odds +1.08 % with 60 losers. The card does
  not cut losers. Doc 116's conclusion stands.

## 3. What changed in version 3

| # | Fault | Fix |
|---|---|---|
| 1 | The chance formula was summed badly: 60 terms of a slowly converging series, then multiplied by a large factor. Quiet market, far stop, long clock: stop chance 40 where the truth is 84. | New summation: the no-clock answer in closed form minus a fast-converging remainder, and one-barrier formulas for short clocks or dominant drag. 62 cases against simulation: worst gap 2 points. |
| 2 | Live speed is measured on the spot index; the history is futures, whose 1-minute variance is 1.25 times the index's (18 recorded days; middle half of days 1.14 to 1.40). | The card multiplies the spot variance by 1.25. The check feeds it spot-scale speed, as live does. |
| 3 | Time decay in the history test was 3.84 times what the test's model option loses. The opening-range "nothing fitted, and it fits" was partly two errors cancelling. | The test now gives the card the decay the option in front of it really has. Measured on recorded quotes, real premiums lose 0.8 to 1.0 of the engine's figure inside the session on ordinary days (kept at 1.0) and 0.22 on expiry days (the card uses the calendar share, 0.26). |
| 4 | A 14:44 entry was described as having 30 minutes. | The clock stops at the book's 15:00 flatten: 16 minutes, +20 % 5 in 100 instead of 14. |
| 5 | The spread was charged as a cost. The engine enters and exits on the last traded price, and a stale bid could wreck the card. | No spread term. A junk bid changes nothing. |
| 6 | "Checked" was stamped on trades the history never covered. | A card is "matched to history" only on an ordinary day, for a strike of delta 0.62 or less, on the exact exits tested (target, stop and clock all checked). Expiry day, deep strikes and other exits are a "rough guide". |
| 7 | The two pullback constants were measured on year 1 only (0.82 and 0.24) and are not stable: year 2 alone gives 0.89 and 0.15. | Pooled over both years: 0.85 and 0.19. Stated as in-sample. Opening-range book: 0.87 (0.90 and 0.83 apart), no bounce. |
| 8 | A stale pullback flag could make another entry look like a pullback. | The entry type must be a pullback as well. |
| 9 | A farther target could show a higher chance than a nearer one (rounding of the old sum). | Enforced: never. |

Screen and wording:

| # | Fault | Fix |
|---|---|---|
| 10 | Chips "P(≥10 %) / P(≥20 %) / P(≥30 %)" read as outcomes. For the pullback book +30 % can never happen. | Pullback: "touches +10 %", "+20 % target first", "−10 % stop first". Opening-range: "shows +10 %", "shows +20 %", "stop before +20 %". |
| 11 | Nothing said that most trades touching +10 % come back. | The sentence now says it: for example "touches +10 % 44 in 100; of those, about 32 in 100 go on to +20 % and the rest come back". |
| 12 | The opening-range headline said "+20 % is 50 in 100" with no condition. | "Premium shows +20 % before the stop N in 100, if held to the flatten", and that the book usually leaves earlier and banks less. |
| 13 | "Fast / normal / slow market" was set from the +20 % chance, not from the market. | "Higher odds" / "lower odds". |
| 14 | Slow was shown in the risk colour although it had the fewest losers. | One colour for every class. |
| 15 | A score out of 100, a "15-minute scenario" and a trailing-stop description sat beside the card. | With a card present the score is hidden, and the clock and exit lines state the book's real clock and exits. |
| 16 | "By speed alone", "checked on a year", and a fixed sentence about "the 56 live trades to 27 Nov". | Removed. The heading reads "base rate at entry (two years of history)". |
| 17 | The full sentence was repeated as the live message. | Shown once. |

Tools and tests:

| # | Fault | Fix |
|---|---|---|
| 18 | The live-score tool held each 25 MB day file open for about five seconds; on Windows that blocks the engine's save. | The file is read and closed before parsing, and today's file is skipped unless asked for. |
| 19 | It counted twin books and would print the same trades several times. | Only the two live source books are counted. |
| 20 | Its opening-range stop line compared unlike things. | Removed. One line remains, labelled as reading low by design. |
| 21 | Small counts were printed as if they meant something. | Under 50 trades the line says the gap is mostly luck. Unreadable files are listed. |
| 22 | 35 of 44 deliberate one-line bugs passed the tests. | Tests rewritten: every number of one pullback card and one opening-range card is pinned, both option sides are used, each status rule has its own case, the formula is checked against 11 independent reference values. 30 tests. |
| 23 | The replay driver skipped a crashed tape as done. | It reads the tape's manifest; anything not finished is reported, and a summary is logged. The 19 October tape (bad quotes until 10:57) is flagged as not evidence. |

## 4. Corrections to what I wrote before

- **"Nifty moved at 0.66 of its earlier speed in the live month"** was measured a different way from the year's
  figure. Like for like the live month is 0.80. The explanation I built on it ("Nifty slowed more that month") does
  not hold. What is true: the real trades leaned about 13 points the trade's way in 30 minutes against about 5 in
  the history, with a margin of about ±7.
- **"Nifty reached the stop distance in 27 of 100 trades"** came from a script I had not kept. It is now
  `research/first_passage/an15.py`: 36 in 100 within 30 minutes, 27 in 100 while the trade was held.
- **"The bounce is all in the first two minutes, nothing after"** cannot be told from this data.
- **"16 tests"**: there were 15.
- **"About 1.5 ms a card"** was one measurement on a loaded machine. A reviewer measured 2.5 to 3.6 ms. It is worked
  out once per entry either way.

## 5. What is still not right

1. **No clean out-of-sample year.** Everything about the history fit is in-sample or was looked at while choosing.
   The only forward test is the live count, which starts empty (`py -3.13 -m apex.reach_score`).
2. **The time-of-day errors** (section 2) are not corrected. Doing so needs fitted terms for each part of the day.
3. **One speed ratio for all markets is too simple.** After a fast half-hour Nifty slows more than after a quiet
   one (ratio about 0.70 in the fastest third, 0.92 in the slowest), so high cards read a little high and low
   cards a little low.
4. **The model option.** The two years use a fixed implied volatility. A fall in volatility after the open, a
   change through the day, wider spreads: none of it is in the history. Expiry days are not covered at all.
5. **The futures-to-spot ratio (1.25) and the decay share come from 18 to 27 recorded days.**
6. **The engine's strike near expiry** (delta 0.60 to 0.85) is outside the history; those cards are guides.
7. **The card does not answer "why can this trade run".** It says how often movement of this size reaches the
   target. It will be wrong on event days, gaps and strongly trending days.
8. **Older parts of the panel** still come from the earlier heuristic when no card exists, and two stale texts in
   `conductor.py` (a "15 %" stop that is 20, a removed 13:00 cut-off) were left alone.
9. **Not seen on a live position yet.** Seen in the preview only.

## 6. The 27 November replay does not match live

The replay took the same five entries but ends near Rs 1,06,685 against Rs 1,20,494 live. The cause is one fill.
Live bought the opening-range put at 193.35; the replay bought it two seconds later at 190.40. From the lower entry
+18 % was reached at 10:35, the lock armed, and a dip at 10:40 took the trade out at +4.6 %. Live had not reached
+18 % from its higher entry, so no lock was armed, the dip passed, and the trade was booked at 10:58 for +17.6 %.

So a 1.5 % difference in one entry price moved the day by 14 points. The replay does not reproduce live fills to
the tick, and this book's lock is sensitive to that. The overnight replay is therefore a picture of the rule on
each tape, not a statement of what live would have made.

## 7. Files

- `apex/engine/reach.py` — version 3.
- `apex/reach_score.py` — the live count.
- `apex/engine/trade_conviction.py`, `apex/static/app.js`, `apex/preview_server.py` — labels, classes, the fields
  the card replaces.
- `tests/test_reach.py` — 30 tests.
- `research/first_passage/an13.py` (speed ratio, real decay), `an14.py` (every number in section 2; output in
  `out/an14.txt`), `an15.py` (the live-month figures), `night_replay.py`.

Tests: the 30 card tests and the conviction, conductor and pool tests pass. The full suite was not run because the
overnight replay was writing under `data/`, which the test fence reports as an error.
