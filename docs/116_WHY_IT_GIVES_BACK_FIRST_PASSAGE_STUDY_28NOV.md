# Document 116 — Why the account gives profit back, what the mathematics says, and what I changed

**Date:** 28 November 2026. **Account studied:** the live paper account `conductor`, 27 November, and the book that
took four of its five trades (`apex_edge`). **Rules kept:** all-in every trade, no position sizing, no clock walls,
no daily halts. **How I worked:** alone, from the code and the recorded prices. I read Document 115 (written earlier
today by another tool) only to avoid repeating it, and I re-checked its trade figures against the trade file.

Everything below can be re-run. The scripts and their outputs are in `research/first_passage/`.

---

## 1. The short answer

1. **Yesterday did not lose money. It gave back part of a gain.** The account ended at Rs 1,20,494 (+20.5 %). Its
   high point during the third trade was about Rs 1,35,224 (+35.2 %). The third trade took Rs 11,180 of that back.
2. **The main book's exit is fixed in premium percent, and the market decides how far that is.** `apex_edge` sells at
   +20 %, at −10 %, or after 30 minutes. Yesterday +20 % meant 65 to 71 Nifty points in the trade's favour. After
   11:30 Nifty was covering only 39 to 49 points per 30 minutes. The target was 1.4 to 1.7 times the market's ordinary
   half-hour move. The stop was 32 to 34 points, well inside it.
3. **The "SUPER-RUNNER" odds were wrong by a factor of two to four.** The screen showed 53 %, 66 % and 58 % for
   +20 % on the first three trades. A calculation with no fitted numbers gives 32 %, 25 % and 13 %. None of the three
   reached +20 %. I checked that calculation on 932 trades; it is right on average and it ranks trades correctly
   (section 4).
4. **Giving back profit is not a fault that an exit rule can remove.** Across 455 trades that showed +10 % at some
   point, the average final result was +10.4 % to +10.7 %. Holding on after +10 % neither gains nor loses on average.
   The trades that fall back pay exactly for the trades that go on to +20 %. Every exit I tested (nine of mine, on
   top of the two in Document 115 and the 216 tested on 14 November) lands inside noise of the current one.
5. **I did not find a rule that removes losing trades without also removing winners.** I tested eighteen entry facts
   and nineteen entry or exit policies on a year of per-second history, then on the recorded sessions, then on the real
   fills. One lead (fast pullbacks) passed the first two and failed the third. I have not installed it.
6. **What I did change:** every entry now carries a checked probability of +10 %, +20 % and +30 %, the Nifty points
   each one needs, and the market's current speed. The "Unavailable" odds on the screen are replaced by these. No
   entry, exit or size rule was changed.

---

## 2. Yesterday, trade by trade

From `data/paper/trades_2026-11-27.csv`. The last four columns are from the new reach card (section 4) fed with the
inputs the engine recorded at each entry.

| # | In → out | Book | Option | Paid → sold | Best / final | Rs | +20 % needs | Nifty per 30 min | Chance of +20 % |
|---|---|---|---|---|---|---:|---:|---:|---:|
| 1 | 09:33 → 10:03 | apex_edge | 25900 PE | 193.85 → 199.15 | +11.9 % / +2.7 % | +2,412 | 71 pts | 93 pts | 32 in 100 |
| 2 | 10:25 → 10:58 | spot_orb45 | 25850 PE | 193.35 → 227.45 | +19.2 % / +17.6 % | +17,732 | 68 pts | 59 pts | 25 in 100 (guide only) |
| 3 | 11:38 → 12:01 | apex_edge | 25750 PE | 182.80 → 165.60 | +12.7 % / −9.4 % | −11,180 | 65 pts | 44 pts | 13 in 100 |
| 4 | 12:05 → 12:35 | apex_edge | 25650 CE | 178.45 → 178.65 | +10.0 % / +0.1 % | +117 | 65 pts | 39 pts | 9 in 100 |
| 5 | 12:42 → 13:12 | apex_edge | 25750 PE | 187.95 → 209.90 | +13.5 % / +11.7 % | +11,414 | 66 pts | 49 pts | 17 in 100 |

"Best" is the highest traded price while held, as the trade file records it. Trade 2's book has different exits
(a 20 % stop, level booking, no 30-minute clock), so its number is the same arithmetic but not a checked one.

What the screen said at entry for trades 1 to 3: SUPER-RUNNER, P(+20 %) 53.0 %, 66.4 %, 57.6 %.

Three plain facts from this table:

- Trades 3, 4 and 5 were bought when +20 % was 1.4 to 1.7 times Nifty's ordinary half-hour move. All three peaked
  between +10 % and +13.5 %. That is what a market of that speed pays.
- Trade 3 lost the full −10 % after being +12.7 % up. Nifty went 35.6 points the wrong way. The book has no floor
  between its target and its stop, by design.
- Trade 3 cost more rupees than trade 1 and trade 4 made together because the account was Rs 1,20,144 by then and
  every trade is all-in. That is the arithmetic of the all-in rule, not a defect in the code.

---

## 3. Why the book enters when the premium "will not run"

The entry rule and the exit rule are measured in different units.

- **Entry** (`paper.evaluate_pullback`): a 45-minute Nifty range of at least 60 points, then a pullback of 50 to
  78 % of it. Fixed points.
- **Exit** (`config._EDGE_EXIT`): +20 % / −10 % of the premium, 30 minutes. Fixed percent.
- **The link between them** is the option's delta and gamma, and it moves with the premium and the days to expiry.
  Yesterday (four days to expiry, premium near 185, delta near 0.54) one Nifty point was worth 0.29 % of premium.
  So +20 % was about 66 points and −10 % about 33.

Nothing in the entry asks whether 66 points in 30 minutes is likely at the market's present speed. The one gate that
looks at speed (`buyer_edge_gate`) compares gamma income with theta rent. It answers "is the option too dear to
hold", not "can the target be reached". Yesterday it passed all four entries with ratios of 0.8 to 3.7.

So the book does not enter because it expects +20 %. It enters because a pullback pattern appeared, and then applies
the same bracket whatever the market's speed. On a slow afternoon the bracket becomes: a target 1.5 moves away, a
stop 0.7 moves away, and a clock.

---

## 4. The probability, done properly

### 4.1 The calculation

A premium target is a distance in Nifty points. Nifty's recent speed says how far it travels in 30 minutes. The
chance that a path with no directional push reaches the target distance before the stop distance, inside the clock,
is a standard problem in probability (first passage between two barriers in finite time). Its answer is a series
that I verified against simulated paths to within one percentage point.

Inputs, all already in the engine at entry:

- the price paid and the bid (the spread is paid first);
- delta, gamma and theta of the option bought;
- `v_min30`, the mean squared one-minute change of Nifty over the last 30 minutes (the same number the buyer-edge
  gate uses).

There is no fitted coefficient anywhere. It cannot be tuned to look good.

### 4.2 The check

I built a research twin of the book: the engine's own pullback rule and range gate, walked second by second, with
the +20 / −10 / 30-minute bracket. It walked 394 non-expiry sessions; 312 of them (291 of the year, 21 recorded) had
at least one trade in the data sets below.

| Data | Trades | +10 % predicted / happened | +20 % predicted / happened | +30 % predicted / happened |
|---|---:|---:|---:|---:|
| Year, first half (Nov 2024 – Oct 2025), model option | 466 | 44.7 / 48.8 | 25.1 / 23.8 | 14.5 / 12.2 |
| Year, second half (Nov 2025 – 16 Oct 2026), model option | 410 | 44.3 / 45.8 | 22.2 / 20.2 | 12.3 / 9.7 |
| Recorded sessions (17 Oct – 27 Nov 2026), real option quotes | 74 | 44.9 / 59.3 | 22.0 / 25.7 | 11.2 / 14.5 |
| **The 56 trades the book really took** (real fills) | 56 | 43.4 / 58.9 | 22.4 / **32.1** | — |

The +10 % and +30 % rows come from separate runs with those targets (490 / 424 / 81 and 460 / 403 / 69 trades).

Does it rank trades, not just match the average?

| Predicted chance of +20 % | Year trades | Predicted | Happened |
|---|---:|---:|---:|
| under 10 % | 94 | 7.3 % | 8.5 % |
| 10 – 15 % | 72 | 12.7 % | 9.7 % |
| 15 – 20 % | 94 | 17.5 % | 16.0 % |
| 20 – 25 % | 115 | 22.5 % | 13.9 % |
| 25 – 30 % | 304 | 28.4 % | 27.6 % |
| 30 – 40 % | 197 | 32.0 % | 32.5 % |

On the 56 real trades: the half with the lower number reached +20 % 25 times in 100, the half with the higher
number 39 times in 100.

Error score (Brier, lower is better) on the 56 real trades: this calculation 0.224; a flat 22 % for every trade
0.228; the old displayed odds (mean 52.5 %, Document 115's audit) 0.260.

### 4.3 What the check says, including where it is off

- For the year before the recording, a walk with **no** directional push describes how often the target is reached.
  That is the important finding of this whole study: over that year the entry added almost no push.
- In the recorded month the real trades reached +20 % more often than the base rate (32 against 22) and were
  stopped far less often (29 against a predicted 59). The entries did have a push in that month. My memory of the
  four-year test of 14 November says the same thing from another direction: this window was the kindest of 17
  quarters for the pullback pattern.
- The stop is hit less often than the calculation says in every data set (45–48 % against 56–60 % on the year). I
  have not explained that gap. I show the stop number on the card but I make no claim that it is calibrated.
- The 20–25 % bin is off (22.5 predicted, 13.9 happened, 115 trades). I did not adjust anything to repair it.

### 4.4 What "runner" means now

A trade can run +20 % when the distance it needs is small against the market's speed. That is the whole
classification, and it is stated at entry in points:

- **Fast market** (chance of +20 % is 28 or more in 100): yesterday's 09:33 entry. Nifty was covering 93 points
  per 30 minutes against 71 needed.
- **Normal market** (18 to 28).
- **Slow market** (under 18): yesterday's three entries after 11:30.

On the year, trades in the top band reached +20 % four times as often as trades in the bottom band (32.5 % against
8.5 %). On the real fills the split was 39 % against 25 %.

**This is a description, not a filter.** Slow-market trades were still profitable on the real fills (+4.2 % a trade
in the lower half, +5.1 % in the upper half). Refusing them would have removed profit. I tested exactly that as a
rule (section 6, rows F15 and F20) and it did not help.

---

## 5. Why the giveback cannot be removed by an exit rule

Take every twin trade whose bid showed +10 % or more at some point, and look at where it finished under the current
bracket.

| Data | Trades that showed +10 % | Mean final result | Finished +10 % or better | Finished 0 to +10 % | Finished negative | Of those, at the stop |
|---|---:|---:|---:|---:|---:|---:|
| Year, first half | 227 | +10.37 % | 139 | 30 | 58 | 41 |
| Year, second half | 186 | +10.53 % | 108 | 45 | 33 | 25 |
| Recorded sessions | 42 | +10.73 % | 26 | 9 | 7 | 6 |

About one trade in five that shows +10 % ends negative. That is yesterday's trade 3. But the average of all of them
is +10.4 % to +10.7 %: selling everything at +10 % would have made the same money as holding.

This is what a price with almost no push must do. Whatever rule is used to stop, the average comes out the same;
only the shape changes. A nearer target gives more winners, fewer losers, and no +20 % trades. A farther target
gives the opposite. A floor after +10 % removes trade 3 and also removes the trades that dipped and then went to
+20 %; Document 115 measured that on real fills (it cut the opening-range winner from +17.6 % to −0.3 %).

So "keep the winners and stop giving back" is not available from the exit side. I am stating this plainly because
many earlier documents in this folder promised it.

---

## 6. Everything I tested, with the failures

All policies below were written down before their results were seen, except the three marked †, which I wrote after
looking at the first half of the year and then judged on the second half and the recorded sessions. "Day sum" is the
account's own arithmetic: all-in, fresh Rs 1,00,000 each day, days added.

| Policy | What it does | Year 1st half: trades / mean / winners / day sum | Year 2nd half | Recorded sessions |
|---|---|---|---|---|
| **B0** | **Today's book: +20 / −10 / 30 min** | **466 / +0.76 % / 40.8 % / +339** | **410 / +0.71 % / 44.6 % / +261** | **74 / +3.03 % / 55.4 % / +250** |
| V075 | Target = 0.75 × the market's 30-min move (6 to 20 %) | 477 / +0.71 / 44.2 / +316 | 418 / +0.47 / 46.2 / +178 | 78 / +2.79 / 59.0 / +263 |
| V100 | Target = 1.0 × that move | 469 / +0.58 / 40.9 / +266 | 415 / +0.49 / 44.6 / +175 | 74 / +2.76 / 55.4 / +224 |
| V125 | Target = 1.25 × that move | 467 / +0.66 / 40.7 / +297 | 411 / +0.63 / 44.5 / +227 | 74 / +3.29 / 55.4 / +265 |
| U125 | Same, allowed up to +40 % in fast markets | 459 / +0.71 / 37.9 / +425 | 403 / +0.53 / 41.9 / +210 | 70 / +3.39 / 52.9 / +259 |
| S100 | Target and stop both scaled to the market's move | 476 / +0.33 / 37.8 / +158 | 420 / +0.52 / 41.2 / +180 | 78 / +2.41 / 50.0 / +218 |
| T15 | 15-minute clock | 489 / +0.72 / 46.8 / +336 | 429 / +0.51 / 45.7 / +205 | 81 / +2.45 / 54.3 / +197 |
| T45 | 45-minute clock | 450 / +1.14 / 42.4 / +507 | 389 / +0.52 / 41.4 / +217 | 70 / +3.22 / 48.6 / +260 |
| P10 | Target +10 % for every trade | 490 / +0.80 / 53.5 / +362 | 424 / +0.51 / 52.8 / +232 | 81 / +3.13 / 66.7 / +279 |
| F15 | Refuse entries whose chance of +20 % is under 15 | 403 / +0.94 / 41.2 / +398 | 310 / +0.80 / 42.9 / +219 | 58 / +3.48 / 53.4 / +229 |
| F20 | Refuse under 20 | 361 / +0.82 / 40.7 / +314 | 257 / +0.64 / 40.9 / +135 | 44 / +3.57 / 52.3 / +172 |
| C5 / C10 / C15 | Wait for the pullback to turn by 5 / 10 / 15 points before buying | +0.76 / +0.19 / +0.37 | +0.50 / +0.17 / −0.01 | +2.12 / +1.72 / +2.40 |
| FAST † | Take only fast pullbacks (11+ points a minute) | 102 / +1.75 / 43.1 / +175 | 90 / +2.92 / 51.1 / +260 | 15 / +6.87 / 66.7 / +110 |
| SLOW10 † | Fast pullbacks keep +20 %; slow ones sell at +10 % | 486 / +0.97 / 51.4 / +410 | 421 / +0.86 / 51.5 / +368 | 80 / +3.49 / 65.0 / +302 |
| A45 † | Also take 45-point impulses when the pullback is fast | 492 / +0.58 / 40.2 / +260 | 438 / +0.58 / 44.5 / +246 | 76 / +2.68 / 53.9 / +229 |

Paired by day against today's book (mean difference in day %, with its t-value; a t-value under 2 is noise):

| Policy | Year 1st half | Year 2nd half | Recorded sessions |
|---|---:|---:|---:|
| P10 | +0.14 (t 0.1) | −0.22 (t −0.2) | +1.94 (t 0.3) |
| SLOW10 | +0.45 (t 0.4) | +0.81 (t 0.8) | +3.08 (t 0.7) |
| A second version of SLOW10 with +12 % instead of +10 % | −1.21 (t −1.3) | +0.46 (t 0.5) | +2.09 (t 0.5) |
| FAST | −1.04 (t −0.6) | −0.01 (t 0.0) | −6.53 (t −1.2) |
| V075 | −0.15 (t −0.2) | −0.63 (t −1.0) | +1.07 (t 0.3) |
| T15 | −0.02 (t 0.0) | −0.42 (t −0.4) | −2.19 (t −0.5) |
| F15 | +0.37 (t 0.7) | −0.32 (t −0.5) | −1.02 (t −0.5) |

Not one policy is distinguishable from today's book on money. The only reliable difference is shape: P10 raises
winners from 41–55 % to 53–67 % and cuts losing trades by about 15 %, for the same average. The target of +12 %
instead of +10 % swinging the first-half total from +410 to +148 shows how much of these totals is chance.

### The fast-pullback lead, and why I did not install it

In the first half of the year the fifth of trades with the fastest pullback (11 or more Nifty points a minute from
the impulse's extreme to the entry) made +2.81 % a trade; the other four fifths made +0.24 %. I fixed the line at 11
and looked at the data I had not used: second half +2.86 % against +0.16 %; recorded sessions +7.14 % against
+2.08 %. Three for three on the twin.

Then I classified the 48 pullback trades the book really took (real fills):

| | Trades | Mean result | Winners / losers | Reached +20 % |
|---|---:|---:|---:|---:|
| Fast pullbacks | 8 | +2.48 % | 5 / 3 | 1 |
| Slow pullbacks | 40 | +5.00 % | 26 / 14 | 13 |

The real fills do not show it. Eight trades is far too few to refute it either, but a rule I would install on the
twin's evidence would have cut the 40 trades that made the month. Applying SLOW10 to the real fills (entries fixed)
turns +219.8 % summed into +167.1 %, and 17 losers into 15. That is a worse account for two fewer losers.

So the lead is recorded, not acted on. Every new entry now stores its pullback speed, so the evidence builds without
another replay.

### Entry facts that do not sort winners from losers

Each of these was cut into fifths on the first half of the year and read on all three data sets. None is consistent:
impulse size in points; impulse size against the move the option prices in; realised against implied speed; Nifty's
speed; the option's priced-in speed; the buyer-edge ratio; pullback depth; delta; position of the day's move at
entry; five-minute momentum; recent speed against the half-hour's; the half-hour's efficiency; which trade of the day
it was; the result of the previous trade; the time since the impulse's extreme. The tables are in `research/first_passage/an2.py` and `an3.py` outputs.
This agrees with the 16 November search (about 19,500 conditions on the older books, none beyond chance).

One fact was consistent and I cannot use it: entries after about 13:00 did better in all three data sets (+2.66 %,
+2.39 %, +5.35 % a trade against roughly zero to +1.8 % earlier). Acting on it would mean restricting the morning,
which is a clock wall. I report it and leave it.

---

## 7. How big the edge is

- Year before the recording, twin with a model option, before charges: +0.76 % and +0.71 % a trade in the two
  halves, 41–45 % winners, about half the days up. Over all 876 trades the mean is +0.73 % and the t-value 1.7. Brokerage, STT and
  exchange charges are not in these numbers. After them the year is close to nothing.
- Recorded sessions, twin with real quotes: +3.03 % a trade, 74 trades.
- The book's real fills, 28 Oct – 27 Nov: +4.65 % a trade over 56 trades (t 2.8), 18 targets, 16 stops.

Mean favourable Nifty move after entry, no exits:

| Data | 1 min | 5 min | 10 min | 15 min | 30 min | t at 30 min |
|---|---:|---:|---:|---:|---:|---:|
| Year, first half | +1.3 | +2.3 | +4.0 | +3.7 | +4.6 | 2.0 |
| Year, second half | +1.1 | +1.0 | +1.3 | +0.7 | +5.5 | 2.3 |
| Recorded sessions | −0.4 | +3.8 | +9.6 | +8.9 | +10.5 | 1.3 |

A push of about 5 Nifty points in half an hour, against an ordinary half-hour move of 50 to 60. That is the whole
edge of the pattern over the year, and the recorded month gave about twice it. A day of this account swings about
18 %, so a month cannot tell a +1 % a day system from a zero one. This is why the account can look excellent for
three weeks and then hand it back: both are inside what a small edge with all-in sizing produces.

---

## 8. What I changed in the code

| File | Change |
|---|---|
| `apex/engine/reach.py` (new) | The first-passage calculation and the reach card: points needed for +10 / +20 / +30 % and for the stop, Nifty's speed, the three chances, the chance the stop comes first, a market-speed class, and the pullback speed. Returns "unavailable" with no numbers when any input is missing. Not a gate. |
| `apex/engine/trade_conviction.py` | The entry card now carries `reach`; `p_10 / p_20 / p_30` hold the reach numbers when they exist (they were `None` since this morning) and stay `None` when they do not; the badge reads "SLOW MARKET: +20 % IS 13 IN 100" in place of a score label; the guidance line is the reach sentence. |
| `apex/static/app.js` | The three odds chips show the numbers, headed "chance by market speed (checked base rate)", or "guide, not checked for this book" for books with other exits. |
| `tests/test_reach.py` (new) | Nine tests: the series against a simulated walk, limits, symmetry, the delta-gamma inversion, the card's numbers, refusal to guess without inputs, the unverified mark, the speed class, and the entry card carrying the numbers. |

What a new entry will say (yesterday's trade 3, from its recorded inputs):

> +20 % needs Nifty to travel 65 points with the trade before 33 against it, inside 30 minutes. Nifty has been
> covering about 44 points per 30 minutes, so the target is 1.5 times its ordinary move. By speed alone: +10 % 42
> in 100, +20 % 13 in 100, +30 % 4 in 100; the −10 % stop comes first 45 in 100. This is the base rate for this
> bracket: over the year before the recording it matched what happened (22-25 predicted, 20-24 happened); in the 56
> live trades to 27 Nov the book did better than it (22 predicted, 32 happened). The pullback came back at 6 points
> a minute (slow; fast is 11 or more). Recorded for a forward check only: the year test favoured fast pullbacks,
> the live fills so far do not.

**Not changed:** any entry rule, exit rule, pool row, lot size, gate or clock. The three removals Document 115 made
this morning (the 13:00 opening-range cut-off, the 15-minute pause after a target, the book's daily stop) are as it
left them; I did not test their effect and claim nothing for them.

**Tests:** the full suite ran with the new module in place: 924 passed, 8 skipped, 3 expected failures, 1 unexpected
pass, in 18 minutes (`research/first_passage/full_suite_28nov.log`). I reworded the card's sentence and badge after
that run started; the 21 tests that touch the entry card were run again on the final code and pass.

**Not verified:** the screen itself with a live position. The page script parses and the numbers are tested, but no
trade was open to look at. The engine was not restarted.

---

## 9. Your points, one by one

| What you asked | What I found or did | Achieved? |
|---|---|---|
| Why does it keep giving back profit? | The bracket has no floor between +20 % and −10 %, and a price with almost no push must give back in some trades what it delivers in others (section 5). All-in sizing makes a normal loser after two winners cost more rupees than the first winner made. | Explained with measurements. |
| Why does it enter when the premium will not run? | Entry is in fixed Nifty points, exit in fixed premium percent, and nothing compares the two with the market's speed (section 3). | Explained. The comparison is now made and shown on every entry. |
| Bring something new | First-passage probability: a calculation with nothing fitted, checked on 932 trades. A full research twin of the book on a year of per-second history. | Done. |
| Respect all-in, no sizing, no clock walls | Nothing of the kind added. The one consistent clock effect I found (afternoon entries) is reported and not used. | Done. |
| Reduce losing trades without hurting winning ones | Nineteen policies and eighteen entry facts tested on three data sets. None does it. The one that cuts losers (+10 % target) pays for it with the +20 % trades, for the same money on the year and less money on the real fills. | **Not achieved.** I found no honest way, and section 5 gives the reason. |
| Classify the trades that ran and say why | A trade reaches +20 % four times as often when the distance is short against the market's speed (32.5 % against 8.5 % on the year; 39 % against 25 % on real fills). That is the measurable reason. | Done as a description; it is not strong enough to be a rule. |
| Explain at entry why this trade can run that amount | The reach card states the points needed, the market's speed, and the three chances. | Done in code, tested; not yet seen on a live position. |
| Super-runners do not run 20–30 %; the probability is wrong | Confirmed: displayed 53–66 %, real 13–32 % yesterday. Replaced by the checked base rate. | Done. |
| A report that is not fudged | Every table here is printed by a script in `research/first_passage/`. Failures are in the tables. The numbers that are off (stop chance, the 20–25 % bin, the live month above the base rate) are stated. | Done. |

---

## 10. What this study cannot tell you

- The year of history uses a model option (constant implied volatility, a fixed spread). It has no volatility
  crush, no thin quotes. The recorded sessions and the real fills are the check on it, and they are few.
- The twin is not the engine. On 27 November it took eight pullback entries where the book took five, two of them
  at the same minute. It is the same family of entries, not the same trades.
- Expiry days are left out of the twin (the book trades a different entry there). Eight of the 56 real trades were
  on expiry days and are in the real-fill rows only.
- The recorded sessions have been looked at by every study in this folder, mine included. Only the year's second
  half and the real-fill check were used once.
- Charges are not included anywhere.

---

## 11. Sources used

- First passage between two barriers in finite time: [Hieber and Scherer, a note on first-passage times of continuously time-changed Brownian motion](https://portal.fis.tum.de/en/publications/a-note-on-first-passage-times-of-continuously-time-changed-browni/) (the two-barrier result for Brownian motion with drift is known in closed form); I derived the series from the heat equation and checked it by simulation.
- Barriers scaled to volatility, with a time limit (the "triple-barrier" idea; tested here as V075 to S100 and not found better): [overview of the method from López de Prado, *Advances in Financial Machine Learning*, ch. 3](https://www.quantt.co.uk/resources/triple-barrier-method).
- Why the last half-hour's speed is a fair forecast of the next: [Corsi (2009), a simple approximate long-memory model of realized volatility](https://statmath.wu.ac.at/~hauser/LVs/FinEtricsQF/References/Corsi2009JFinEtrics_LMmodelRealizedVola.pdf).
- Option returns as the underlying's return times the option's gearing, and at-the-money buyers paying a premium for volatility: [Coval and Shumway (2001), Expected option returns](https://econpapers.repec.org/RePEc:bla:jfinan:v:56:y:2001:i:3:p:983-1009).

---

## 12. Files

- `research/first_passage/fplab.py` — the twin and the mathematics.
- `run_all.py` — every policy on every session; `out/trades_*.pkl` — every trade of every policy.
- `an1.py` to `an6.py` — the tables in this document; `yday.py` — section 2; `t_fp.py` — the series against simulation.
- `apex/engine/reach.py`, `tests/test_reach.py` — the production card and its tests.
