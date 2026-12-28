# Do the readings behind the LIVE call pick winners?

Written 23 Dec 2026. Research only; nothing was changed.

## Answer

**No reading has shown that it picks winners.** Only three of the eleven were saved at entry for more than one day: target before stop, premium forecast and books on this side. Three more I could only approximate: ends-in-profit chance, conditions and side-now. The other five cannot be tested yet. None of the six I checked shows anything about picking trades that survives the count of things tried. Among all books, a high reading did no better than a low one.

One lead, on the pair only (Pullback and Opening range): their trades did better when the premium forecast and the other books leaned the same way. All of it comes from the later half of the record, and it is absent in the other books. It is worth recording, not acting on.

Two readings should be **shown but not counted**, because they say almost the same thing about every trade when it is bought: "Target before stop" and "Ends-in-profit chance".

## What was tested

- **Pair:** every live trade of apex_edge and spot_orb45, up to 142 trades. These are the books' own trades, not only those the account took.
- **All books:** every other live book except accounts and control books. Many are near-copies, so trades in the same contract in the same minute count once: up to 14,981 entries.
- **Result:** bought at the recorded ask, sold at the recorded bid. Charges are not taken off.
- **Low, middle, high:** three equal groups by the reading. The range is from resampling whole days, 90 %.
- **Number tried:** 40 main comparisons, 4 on a partial total, and about 25 follow-up cuts. "Corrected" allows for the 40.
- "Live" means written during the session. Nothing was recomputed with today's code and called live. Where only some ingredients of a reading were saved I combined those, and call it a **stand-in**.

## The eleven readings

| Reading | Saved live at entry? | Pair: days, trades | All books: days, entries | Verdict |
|---|---|---|---|---|
| Six-row evidence | 23 Dec only | 1, 6 | 1, 397 | not recorded long enough |
| Ends-in-profit chance | no; at entry it is the book's past win share, rebuilt from earlier days | 35, 119 | 44, 14,319 | no evidence |
| Target before stop | yes, from 30 Nov | 17, 58 | 17, 7,272 | no evidence |
| Premium forecast | yes, from 11 Nov | 28, 91 | 30, 11,962 | no evidence; lead on the pair |
| Market conditions | no; stand-in from 4 of 5 inputs | 30, 106 | 31, 13,052 | not recorded; stand-in: no evidence |
| Which side now | no; stand-in from 2 of 4 inputs | 30, 108 | 31, 13,071 | not recorded; stand-in: no evidence |
| Books on this side | trade times, all days | 41, 142 | 45, 14,937 | no evidence; lead on the pair |
| Side watch | no | 0 | 0 | not recorded |
| Premium held up | no | 0 | 0 | not recorded |
| Trade card desks | no | 0 | 0 | not recorded |
| Forecaster lean | no; its files hold range scores and advice, not the lean | 0 | 0 | not recorded |

## The numbers

Won %, average result per trade.

| Reading | Group | Low | Middle | High | High minus low, won (90 % range) | Corrected chance it is luck, won / average | First half, second half (won) |
|---|---|---|---|---|---|---|---|
| Book's past win share | pair | 61 %, +4.6 | 54 %, +3.5 | 59 %, +3.3 | -2 (-18 to +13) | 1.00 / 1.00 | -5, +8 |
| | all | 39 %, -0.2 | 46 %, -0.2 | 46 %, -0.4 | +7 (+5 to +8) | 0.04 / 1.00 | +4, +8 |
| Target before stop | pair | 54 %, +5.6 | 33 %, -3.1 | 44 %, +1.3 | -9 (-29 to +9) | 1.00 / 1.00 | -30, +3 |
| | all | 44 %, -0.4 | 44 %, -0.3 | 43 %, -0.4 | -1 (-3 to +2) | 1.00 / 1.00 | +1, -3 |
| Premium forecast | pair | 45 %, +2.0 | 57 %, +0.1 | 67 %, +10.8 | +22 (+5 to +36) | 1.00 / 0.70 | +1, +40 |
| | all | 43 %, -0.5 | 44 %, -0.2 | 45 %, -0.3 | +2 (-1 to +5) | 1.00 / 1.00 | +3, +2 |
| Conditions, stand-in | pair | 56 %, +2.4 | 51 %, +3.6 | 62 %, +4.1 | +5 (-12 to +24) | 1.00 / 1.00 | +12, -3 |
| | all | 45 %, -0.3 | 43 %, -0.3 | 42 %, -0.3 | -2 (-5 to 0) | 1.00 / 1.00 | -2, -2 |
| Side now, stand-in | pair | 58 %, +2.8 | 49 %, +3.4 | 60 %, +3.4 | +2 (-14 to +20) | 1.00 / 1.00 | -10, +16 |
| | all | 43 %, -0.4 | 43 %, -0.3 | 45 %, 0.0 | +2 (-1 to +5) | 1.00 / 1.00 | +5, 0 |
| Books on this side, share | pair | 52 %, 0.0 | 55 %, +4.2 | 66 %, +6.1 | +14 (+2 to +27) | 1.00 / 0.87 | -4, +23 |
| | all | 43 %, -0.4 | 44 %, -0.2 | 44 %, -0.2 | +1 (-2 to +3) | 1.00 / 1.00 | +3, -1 |

The one result under the usual line is the book's past win share across all books. Books that won more often before won more often again, but made no more money: their average was slightly lower. It ranks books, not trades.

**Six-row evidence, 23 Dec.** Leaning for: 47 entries, 36 % won, average -1.1 %. Mixed: 335, 42 %, -0.3 %. Leaning against: 15, 40 %, -0.8 %. For the account's four trades the balance after the fill was +23 (lost), -12 (won), +21 (lost), +13 (won). One day proves nothing either way.

## Books on the opposite side

| Books already holding the opposite side | Pair | All books |
|---|---|---|
| fewest | 58 trades (0 or 1 book), 60 % won, +5.4 % | 44 % won, -0.1 % |
| middle | 38 trades (2 or 3), 61 %, +3.9 % | 43 %, -0.4 % |
| most | 46 trades (4 or more), 52 %, +0.5 % | 44 %, -0.3 % |

On the pair it leans the expected way, but the range includes zero (won -26 to +9 points) and all books show nothing. How the books are counted also changes the pair's answer: by share, agreement looks good (+14); by plain count, it looks bad (-13). An effect that turns over with the counting method is weak.

## A partial version of the total

I averaged the five that could be built (forecast, target before stop, the two stand-ins, books' share), with the screen's scaling. This is not the screen's call: two parts are stand-ins and six readings are missing.

| | Low third | Middle | High third |
|---|---|---|---|
| Pair, 98 trades, 29 days | 48 % won, +0.8 % | 47 %, +0.4 % | 76 %, +10.8 % |

- **For it:** high minus low is +27 points of wins, single-test chance of luck about 0.6 %. It stays at +25 without the best three trades.
- **Against it:** after the 44 main comparisons that chance is about 28 %. The first half shows the opposite (-9), the second half all of it (+35). Across all books (12,504 entries) high minus low is +0.1 points.
- **"STAY AWAY" is untested:** the partial total reached -20 on 4 pair trades. Across all books, entries at -20 or below won 44 % against 45 % for those at +20 or above.

## Two readings that lean one way on every trade

- **Target before stop** was below zero on 98 % of the pair's entries and above zero on none (average -0.59 on a scale of -1 to +1). The target is +20 % and the stop -10 %, so the stop is normally the likelier of the two even for a fair trade. The screen reads that as "against". It pulls every total down and tells trades apart no better than chance.
- **Ends-in-profit chance** shows the book's own past win share for the first minute. Every trade of a book gets the same number. After that it mostly follows the profit so far, which is on the screen already.

The forecast also leans down (below zero on 77 % of entries) and the books' share leans up (above zero on 95 %). Conditions and side-now overlap: their stand-ins move together (correlation 0.5), so one market move is partly counted twice.

## Recommended weights

In `apex/static/insight-model.js`, `CALL.weights`. This is a recommendation; I did not edit the file.

| Reading | Weight | Why |
|---|---|---|
| evidence | 1 | one day recorded; default |
| **winchance** | **0, still shown** | same number for every trade of a book at entry |
| **reach** | **0, still shown** | against on 98 % of entries, whatever the trade |
| forecast | 1 | lead on the pair, not proven |
| conditions | 1 | no evidence; default |
| sidenow | 1 | no evidence; default |
| books | 1 | lead on the pair, not proven |
| sidewatch, premium, desks, lab | 1 each | never recorded; default |

- The two zeros rest on how those readings are built, not on proof that they lose money.
- Do not raise the forecast or the books above 1. That would be fitting to about 90 trades.
- **The code needs one more edit for "still shown":** `callTotal` skips a reading with weight 0 completely, so its chip would vanish. It should add the row with its value and leave it out of the sum and the count.
- Make the change before the first trade of 24 Dec, or the call's own record will mix two versions. Store a version number with each call.

## What must be saved from tomorrow

**Tonight's build does not save enough.** What it saves, checked in the code:

| Already saved | Where |
|---|---|
| The call's badge, total and count at fill, exit decision and close, for the main account only | observer, `data/evidence/DAY.jsonl`, in `stages`, field `call` |
| Six-row evidence every second, with its rows and the books for and against | same file |
| Premium forecast: samples, and a row per entry for 35 books (not the pair's two, which I matched to the nearest sample) | `data/paper/forecasts_DAY.jsonl` |
| Target and stop chances, conditions and side-now ingredients, books held each side | each trade in `data/paper/DAY.json` (`conviction`, `weather_trig`) |
| Trade times, so books agreeing can be counted | `data/learning/days.jsonl`, `data/paper/DAY.json` |

**Two gaps:**

1. The call is saved as a total only. **The value of each of the eleven readings is dropped.**
2. The observer never loads the page's side files, so for it four readings are always missing: side watch, premium held up, trade card desks and forecaster lean. Its total can differ from the one on the screen. The screen's own record is in the browser only.

**To save at each entry:**

| Field | Source | File |
|---|---|---|
| Each reading's value from -1 to +1, or empty; the weights; a version number | `callTotal(...).rows` inside `callMark` | `data/evidence/DAY.jsonl`, in `stages` |
| Side watch: calls, puts, time made | `apex/static/live/side_watch.json` | same |
| Premium held up: active flags and their sides | `apex/static/live/premium_hold.json` | same |
| Trade card: "fewer losers" and "more losers" counts | `apex/static/live/trade_card.json` | same |
| Forecaster lean: direction, clear or slight, points | `apex/static/live/forecast_lab.json`, the "way" row | same |
| Books for and against, by name | `apex/static/live/agree.json` | same |
| Win chance shown and which kind it was | `pos.win_chance` (`p_show`, `source`) | same |

**The more useful addition is one line a minute for both sides, trade or no trade:** side-now score, the five conditions for a call and for a put, side watch, premium flags, forecaster lean, forecast up and down. Any book's trade can then be matched to the minute before its entry. Suggested file: `data/paper/readings_DAY.jsonl`, written by the engine. It does not exist today.

Without it, 20 sessions cannot answer the question. The pair makes about 3 trades a day, so about 63. Split in three, high and low must differ by roughly 25 points of wins to stand out from luck, and nearer 40 to be found reliably. With the minute lines, every book's entries count, several hundred a day, though copies and same-day trades make them worth far less than their number.

**Fix the test now, before the data:** high third against low third, win rate and average result, pair and all books, days resampled, both halves the same sign, corrected for eleven readings. A reading that fails on all books and on the pair stays at 1 or goes to 0. None goes above 1 on the pair alone.

## Limits

- The pair's record is 28 to 41 days and up to 142 trades; a real effect of 10 to 15 points could be hidden in it.
- Side-now lacks the usual-range band and the 20-minute move. Conditions lacks the heavyweights' 5-minute points, and uses the traded average price where the screen uses the plain average.
- The forecast is the last saved sample up to 60 seconds before the fill, not the figure on the screen at that second.
- Tested at entry only. A reading could still be useful later in a trade.

## Files

In `research/live23dec/L/`: `extract.py`, `slim.py`, `fc.py` (read the live files), `analyse.py` (main tables, `results.md`), `extra.py` and `extra2.py` (partial total and checks), `ev23.py` (six-row evidence on 23 Dec). The 660 MB working file `trades.jsonl` was deleted; `extract.py` makes it again in about 3 minutes.
