# 131. Open-interest money, moneyness and market regimes (13 Dec 2026)

Owner's request, 12-13 Dec: calculate moneyness and how much money of open interest has been built at each strike,
how that money has tried to keep the index and the future in a direction, have five specialists from different
fields of the market study it on all taped data to find when the market took a regime and followed it, and then
study every trade of the current Conductor to see how this could have helped at entry.

Everything here is paper trading on recorded data. Nothing in the live system was changed by this study.

## 1. The answer in short

1. The money can be measured exactly. For every minute of 37 taped sessions we now have, strike by strike, the open
   interest, its rupee worth, the part already in the money, the average price it was put on at, the writers'
   running gain or loss, the level where option holders are paid least (max pain) and the rupees per index point
   the writers lose or gain.
2. That money does not take the market into a regime. **It follows the index by 1 to 30 minutes.** Five specialists
   working apart, each with its own method, reached this same result, and my own separate check reproduced it.
   Of 758 statistical tests in the statistician's ledger, every one that held on the held-back days says "the money
   moves after the index"; "open interest moves before the index" held in 0 of 72.
3. The well-known beliefs were each tested against a fair comparison and did not hold on these days:
   the big OI strike ("wall") holding the index; the index drifting to max pain; pinning on expiry afternoon;
   trapped writers causing a squeeze; fresh writing at a wall turning the index; dealer gamma damping or driving
   moves; futures positions (long build, short covering) predicting what follows.
4. Three facts about the plumbing, each confirmed on both sets of days:
   - Futures are far too small to be where option writers hedge: all futures volume is under 1 % (median 0.7 %,
     largest day 2 %) of what the standing option book would need to trade to stay hedged.
   - The futures order book never leans against the index as it nears a big strike; it moves with the move.
   - On a push up, at-the-money call positions are closed and put positions are opened behind the move; the mirror on
     a push down. Writers do not stand and add into strength at the money; they step back and rebuild behind it.
5. What this study cannot rule out: an effect worth about 1 % of a 30-minute move. With 37 days, an effect that small
   cannot be seen; it would take about 100 days. And 8 expiry days (5 + 3) are too few to settle anything about
   expiry days.
6. A defect found in passing: the recorded cash index print is wrong from 15:20 on the sessions up to 4 Dec
   (section 9).

7. Held against the Conductor's 257 trades (115 lost): no rule built from this money removed losing trades without
   removing winning trades on both sets of days. Of 69 rules fixed in advance, 2 had the helpful sign twice, which is
   what chance gives about one time in five. Nothing here should be wired into an entry decision (sections 10, 11).

## 2. What was built

| piece | where | what it is |
|---|---|---|
| tape reader | `research/oiregime13dec/extract.py` | futures (price, OI, volume, resting orders), cash index, VIX, buy/sell-signed volume for the future and every near-expiry option, the next expiry, and the broker's whole-chain OI snapshot |
| money panel | `research/oiregime13dec/panel.py` | one row a minute, every day: per strike and side, and the totals |
| checks | `research/oiregime13dec/verify.py` | the panel against the raw tape, day by day |
| data sheet | `research/oiregime13dec/DATA.md` | every column, and what is measured against what is modelled |
| five studies | `research/oiregime13dec/writer, dealer, futures, flow, stat` | each desk's scripts, regime labels for every minute, result tables |
| the briefs | `research/oiregime13dec/COMMON.md`, `PHASE2.md` | the rules the five worked under |

Coverage: 37 sessions, 19 Oct to 11 Dec 2026, 8 of them expiry days. 60 to 73 strikes a day (about 1,700 points each
side of the index), 376 minutes a day: 13,912 minute rows and 1.67 million strike rows.

### The measures, with their formulas

For strike K, side (call or put), minute m. F = the forward of the nearest expiry, T = time left.

- **Moneyness**: points from the forward (K - F), and standardised z = ln(K/F) / (ATM volatility x sqrt(T)), so
  that "one unit" is one expected move to expiry whatever the day.
- **Worth** = OI x price (rupees). **Intrinsic worth** = OI x the amount in the money. **Time value** = the rest.
- **Cost** = the average price the standing OI was put on at (new OI booked at that minute's price, OI that leaves
  goes out at average cost). **Writers' P&L** = OI x (cost - price). **Breakeven** = K + cost for a call book,
  K - cost for a put book.
- **Settlement pain** at level X = what all option holders are paid if the index settles at X. **Max pain** = the X
  where that is least. **Pain slope** = call OI already in the money minus put OI already in the money = rupees the
  writers as a body lose for each point the index settles higher.
- **Delta and gamma exposure** = OI x delta and OI x gamma summed: the rupees per point now, and how fast that changes.
- **Walls** = the largest call OI at or above the forward and the largest put OI at or below it.
- **Signed volume**: a trade is a "buy" if it printed at or above the ask just before, a "sell" at or below the bid.

### How far the data can be trusted

- OI on the tape and the broker's whole-chain snapshot agree exactly on every strike that is in both.
- **The exchange publishes OI about once a minute.** No OI fact is finer than a minute.
- Prices are recorded for 25 to 44 strikes round the money; the outer strikes are priced by a model (60 to 94 % of
  the rupee worth sits on recorded prices). Pain, intrinsic worth and OI counts need no model.
- OI change is net: openings and closings inside a minute cancel. Who the writer is, and whether the position is
  hedged or part of a spread, is not in any feed.
- The cost book starts when a strike is first seen on our tapes, usually the first session after the previous expiry.
- 23 Oct, 13 Nov and 3 Dec have long feed gaps; flows across a gap are masked.

## 3. How the study was kept honest

- **Two sets of days.** Every rule was built on the 23 sessions to 20 Nov (discovery) and then run once on the 14
  sessions from 23 Nov (held-back), with no tuning afterwards. A figure is written "discovery | held-back".
- **The day is the unit**, not the minute. Minutes inside a day move together, so every headline has a per-day
  count or an interval from resampling whole days.
- **A fair comparison for every claim.** "A wall held the index" had to beat "a round number held the index".
  "OI predicts" had to beat "the price's own recent move predicts", and the same OI variable taken from another day.
- **Regimes were defined before the trades were opened.** None of the five saw a trade until its labels were frozen.
- Each desk reported how many versions it tried and what failed.

## 4. The money map (descriptive, all 37 days)

Book at 12:30, crore rupees, median over days, by calendar days to expiry:

| days to expiry | days | call worth | put worth | call in the money | put in the money | call time value | put time value | one expected move (points) |
|---|---|---|---|---|---|---|---|---|
| 6 | 6 | 1,201 | 1,069 | 360 | 305 | 899 | 809 | 495 |
| 5 | 8 | 1,349 | 956 | 620 | 319 | 823 | 669 | 439 |
| 4 | 8 | 1,440 | 1,201 | 558 | 370 | 851 | 842 | 364 |
| 3 | 2 | 2,905 | 931 | 2,050 | 106 | 855 | 824 | 360 |
| 1 | 5 | 1,324 | 837 | 727 | 245 | 719 | 592 | 241 |
| 0 (expiry) | 8 | 1,218 | 704 | 802 | 295 | 332 | 335 | 128 |

- The contest on a normal day is over 600 to 900 crore of time value a side. On expiry day it falls from about
  448 / 401 crore at 09:30 to 92 / 66 crore at 15:15.
- **Where the rupees sit and where the contracts sit are different pictures.** 87 to 89 % of the time value is within
  one expected move of the index. But by count, the far strikes dominate: on expiry day half of all open contracts
  are more than two expected moves away and carry only 3 to 7 % of the time value. The famous far strikes are large
  in count and small in money.
- On the first day of a week the book is being built: OI grows 36 to 39 % in the session.
- The losing side of the book is typically 150 to 190 crore under water, against 650 to 870 crore of premium
  collected a side. One more index point costs the losing writers about 2.3 crore.
- Size of the hedging the book would need if it were all hedged: 1,656 lots per index point four sessions out, rising
  to 11,420 lots per point on expiry day.

## 5. What each desk found

### 5.1 The option-writing desk (the writers' book)

Regimes it defined, from the 30-minute change of near-the-money OI and from each side's loss against premium
collected: SQUEEZE (call writers trapped and buying back), SLIDE (put writers trapped and buying back), FIGHT
(writers under water yet adding), BOXED (both sides written), PUT CONTROL, CALL CONTROL, ABANDONED, QUIET. 299 onsets
over the 37 days, lasting 30 to 60 minutes each.

| test | discovery | held-back | verdict |
|---|---|---|---|
| book centre against the index, index first by 5 min (correlation, days positive) | +0.24, 17 of 18 | +0.30, 11 of 11 | holds: the book follows |
| same, book first by 5 min | +0.02, 9 of 18 | -0.02, 3 of 11 | no lead |
| side under water predicts next 30 min (points) | +3.3, 12 of 23 days | -3.5, 6 of 14 | fails ("always up" gives +3.9 / -0.5) |
| pull toward max pain, normal days, 30 min (points) | -1.9 | +4.4 | fails (price-only comparison gives -4.5 / +4.4) |
| day ended nearer max pain than at 12:30, normal days | 6 of 18 | 5 of 11 | fails |
| same, expiry days | 1 of 5 | 0 of 3 | fails |
| wall rejected the index / round number without a wall rejected it | 30 % / 33 % | 30 % / 41 % | walls did not hold better |
| trapped-writer regimes, next 30 min in the expected direction (points) | +11.7, 10 of 15 days | -7.9, 2 of 10 | reversed |

Even where OI at a wall rose as the index arrived ("defence"), the wall broke more often than it held (55 % broke,
37 % held, all days pooled). A median 9.7 crore of fresh premium went on at a defended wall; no amount worked.
Its own stress measure correlates 0.90 | 0.92 with the day's price path: it is the price, restated in rupees.

Same sign on both sets of days but not established: a wall is rejected less often after its OI falls (19 % | 19 %)
than after it rises (40 % | 32 %); after the call wall is moved, the index continued that way about 20 points in 30
minutes (10 of 12 days | 5 of 7); in the hour after "calls being written, puts not" the index ROSE about 16 points,
so the usual name for that state ("call writers in control") is wrong.

### 5.2 The dealer-hedging desk (gamma, charm, pinning)

- Who is long and who is short is not observable, so four assumptions were each given a testable prediction
  (where hedgers are long gamma, moves should be smaller than implied and should reverse minute to minute). None is
  supported: two looked alive on discovery days and failed on held-back; the minute-to-minute reversal never
  appeared under any of them; out of sample every one made the forecast of movement worse than clock time, days to
  expiry and volatility level alone.
- The index sits on the peak of total gamma almost always (median 99 % of the peak height), because open interest
  is built round the index. So "distance from the gamma peak" is not a regime.
- **Pinning: not found.** In the last two hours of 8 expiry days and 7 days-before, the pull toward the biggest
  gamma strike was +0.002 | +0.002, no larger than the pull toward a made-up level 25 points away. Minutes labelled
  PIN were not calmer than normal. Eight expiry days cannot rule out a weak pin; they rule out a strong one.
- Charm (the hedging that arrives as time passes): its relation to futures flow flips sign between the two sets.
- One lean: minutes where the gamma is call-heavy had the least movement relative to implied on both sets of days
  (0.56 | 0.44 on normal days), but not as a significant difference, and nothing about trend against chop.

### 5.3 The futures and arbitrage desk

- Futures OI also updates once a minute, and the exchange nets it down every night (the first OI of a session was
  below the previous session's last on 34 of 34 pairs), so OI "built" during a day is overstated.
- Price change and futures OI change are unrelated (per-day correlation -0.02).
- Long build, short covering, short build and long liquidation were defined and dated for every day. Whether a move
  came with rising or falling futures OI made no difference to what followed (difference at 30 minutes -15.8 | +2.4
  points, both inside the noise).
- **No defence in the futures book**: at approaches to a wall the resting futures orders moved with the move on every
  day measured (book against the move on 0 of 8 | 0 of 8 days), and no differently than at round numbers.
- The basis returns to its own half-hour level reliably (27 of 29 normal days) but gives no direction beyond what a
  stretched price already says.
- "Writers being hurt means the move continues": +9.1 points on discovery, -6.2 on held-back. Fails.
- Leads only: the future rich to the option forward against its half hour was followed by a lower forward 30 minutes
  later on 12 of 18 | 8 of 11 normal days (3 to 5 points); a futures regime that had already lasted 10 minutes
  continued over 30 minutes (found after the held-back days were opened, so exploratory).
- On this feed the option-implied forward moves 5 to 15 seconds before the cash index print (22 of 23 | 14 of 14
  days). The future cannot be ranked because its quote on the feed is stale.

### 5.4 The order-flow desk (who is acting at each strike)

- Only 10.9 % | 11.3 % of option volume is a net change of open interest. Most volume is positions changing hands.
- The buy/sell signing mostly echoes the last index move (calls are "bought" 58 % of the time when the index rose,
  38 % when it fell, on every day). So only "OI up or OI down" is trustworthy, not "who was the aggressor".
- The one description that holds on both sets of days (normal days, crore per 15 minutes): on a push up, near-the-money
  call positions are net closed (-21.5 | -12.4) and put positions net opened (+37.4, 18 of 18 days | +20.3, 7 of 11);
  on a push down calls are opened (+25.2, 18 of 18 | +27.3, 10 of 11) and puts closed. "Call writers adding into
  strength at the money" is 0.2 to 0.3 % of minutes.
- Flow as a lead: the largest correlation of any flow measure with the index 1 to 10 minutes later is 0.06, against
  0.05 from another day's flow. Flow after price: +0.20 | +0.20.
- Option flow adds nothing to futures flow and the index's own move for predicting the next 5 to 60 minutes on
  held-back days. Walls against round numbers: no difference in breaches (-0.004 | +0.013). Resting sell orders in
  the wall's option do not grow on approach. One-way flow that the price "absorbed" did not predict a reversal.

### 5.5 The statistician (does OI money add anything to price alone?)

- Price alone: one-minute changes are uncorrelated; the number of trends a day (3.81) is what shuffled minutes give
  (3.94). The index has two volatility states and no drift states.
- A causal direction label was built; it catches 85 % | 93 % of the day's real trends, about 10 minutes and 70 points
  late, and following it earns nothing measurable.
- The 30 OI-money variables hold about 9 independent dimensions. The index's last 11 one-minute changes explain 80
  to 90 % of the minute change in writers' P&L, premium worth and the premium put/call ratio.
- Adding the OI state to a price-only model improved the forecast of the next 15- or 30-minute move by +0.5 to +0.8 %
  of its variance, inside what another day's OI gives by chance. Of 300 single-variable tests, 11 passed at the 5 %
  level where 15 would by chance; none survived the correction for many tests.
- For the first 15 to 30 minutes of a new trend, the put/call OI ratio is still moving the way of the leg that just
  ended. The money is looking backward at the turn.
- Ledger: 758 hypotheses, 38 carried to the held-back days, 31 confirmed, all of them "the money moves after the index".

## 6. Where the five agree, and my own check

| question | writer | dealer | futures | flow | statistician |
|---|---|---|---|---|---|
| does the money lead the index? | no, follows 5-10 min | no convention supported | no | no, follows 1-5 min | no, follows 5-30 min |
| do walls hold better than round numbers? | no | cannot be separated | no | no | not carried |
| max pain / pinning | no | no | | | reversed on held-back |
| do the regimes forecast direction? | no | no | no | no | no |

My own check, written separately from theirs on the panel totals (normal days, 5-minute changes): the OI-weighted
centre of the book against the index, index first, +0.24 (17 of 18 days) | +0.31 (11 of 11); book first, +0.03 |
-0.05. Futures volume against the hedge the book would need: median 0.70 %, largest day 1.95 %. Both match.

## 7. So when did the market take a regime?

The honest answer has two parts.

**As a description, yes, exactly.** Every minute of every day now carries five sets of labels (files `labels.parquet`
in each desk's folder), with the onset time, duration and the rupees involved for each episode: 299 writers'
episodes, 190 hedging states, 84 flow episodes, the futures positioning episodes, and the statistician's 231
price segments. The clearest days where the money and the index went together:

| day | from | what the money was doing | what the index did |
|---|---|---|---|
| 21 Oct | 11:30 | put writers trapped, buying back 92 crore | a further 147 points down in 84 minutes |
| 30 Oct | 11:25 | call writers buying back 175 crore | +82 in 80 minutes |
| 5 Nov | 13:12 | call writers trapped (loss 0.88 of premium collected), covering | +97 in 98 minutes |
| 6 Nov | 12:33 | call writers buying back 204 crore, 506 crore under water | +156 in 113 minutes |
| 20 Nov | 12:04 | call writers buying back 323 crore | +84 in 59 minutes |
| 25 Nov | 10:50 | call writers buying back 75 crore | +89 in 64 minutes |
| 3 Nov (expiry) | all day | call writers under water all session, up to 1.7 times their premium | closed about 300 points above its open |

And the clearest days where the same picture led nowhere: 29 Oct 10:33 (calls bought back 225 crore, index flat for
111 minutes), 30 Nov 13:23, 10 Dec 14:03.

**As a signal, no.** An episode is long because the index kept going, and that is known only afterwards. Measured
from the onset, on the held-back days, none of the regimes told the direction or the size of what followed better
than the price's own recent move.

## 8. What did not hold: the full list

- The side of writers under water predicting the next move; a writers' pressure index as a forecast.
- Drift toward max pain on normal days and on expiry days; pinning at the big strike; pin minutes being calm.
- Walls holding better than round numbers; fresh writing at a wall turning the index; any rupee amount that works.
- Trapped writers causing a continuing squeeze (reversed on held-back days: 2 of 10 days positive).
- Two-sided writing boxing the index (it is a time-of-day effect).
- Dealers long gamma damping moves, under four different assumptions about who holds what; the gamma flip level;
  charm flow; vanna.
- Futures long build / short covering / short build / long liquidation predicting what follows; the day's futures
  positioning predicting the next session; the opening lean of the futures book.
- Hurt writers hedging in futures and driving continuation.
- Option flow predicting the index beyond futures flow and price; absorption; short covering through a wall.
- Next week's put/call money predicting the next session (2 of 7 weeks).

Effects that were real on the first 23 days and reversed on the last 14 are the most instructive: the first 23 days
were a 3,000-point rise, and several "effects" were simply that rise.

## 9. A known defect, met again in the recorded data

The cash index print on the tapes jumps by 65 to 355 points within a second from 15:20:00 on the sessions up to 4 Dec
(for example 11 Nov: 25,130 at 15:19, 25,615 at 15:21, while the future stayed at 25,214). 8 Dec and 11 Dec are
clean. This is the vendor's index feed, already known to the engine: it has a guard for it (config `SPOT_BASIS_MAX`,
decision D-132, "the vendor index feed freezes about 15:15 and prints garbage from 15:20"). It is not a new fault in
the live system. For research it means: never use the recorded cash index after 15:18 on those days. This study
cuts it there.

## 10. The Conductor's trades against the regimes

The trades: today's four-book rules applied to every taped day, as in report 129: **257 trades on 36 sessions, 115
lost**, sum of returns +1,218 % (fast-replay fills to 27 Nov, live paper fills from 30 Nov). Discovery part (to
20 Nov): 156 trades, 71 lost, +898. Held-back part: 101 trades, 44 lost, +320.

Each desk first froze its regimes, then was given the trades. Each wrote its entry rules down before reading any
outcome, tested its own phase-1 leads exactly as stated, was allowed up to ten more rules found on the discovery
trades, and applied each once to the held-back trades. For every rule: how many trades it would refuse, how many of
those lost and how many won, and what a random refusal of the same number of trades in the same books would do.
I then recomputed every table from each desk's per-trade file (`research/oiregime13dec/recheck.py`): all five files
match the trade list exactly and the recomputed numbers match the reports.

### 10.1 The result

**No rule built from open-interest money removed losing trades without removing winning trades on both sets of
days.** 69 rules were fixed before the held-back trades were looked at (writers 15, dealer 11, futures 15, order
flow 13, statistician 15).

| | count |
|---|---|
| rules fixed before the held-back look | 69 |
| rules whose refused trades lost money in BOTH sets (at least 5 refused in each) | 2 |
| how many such rules random refusals of the same sizes produce on average | 0.8 |
| share of random runs that produce 2 or more | 19 % |

Two "helpful" rules out of 69 is what chance gives about one time in five. It is not evidence.

The statistician's model says the same thing a different way: for "this trade ends in profit", scoring each day from
earlier days only, one flat number scored 0.2467 on the held-back trades; the book's own record 0.2534; the book's
record plus the nine OI components 0.2479 (lower is better). OI money did not beat the flat number. The finding of
report 130, that no entry-time fact picks the winners on these days, stands with OI money added.

### 10.2 The two rules that had the same sign twice

| rule (refuse the buy when...) | set | refused | LOSERS | winners | sum of refused | account after: trades / lost / sum |
|---|---|---|---|---|---|---|
| the future is rich to the option forward against its own half hour and the buy is a call (or cheap and a put), normal days | discovery | 13 | 10 | 3 | -25.3 | 143 / 61 / +923.5 |
| | held-back | 12 | 7 | 5 | -15.9 | 89 / 37 / +336.1 |
| a put is bought while the index sits below max pain (the statistician's OI state 2) | discovery | 15 | 9 | 6 | -40.2 | 141 / 62 / +938.4 |
| | held-back | 15 | 7 | 8 | -19.1 | 86 / 37 / +339.2 |
| either of the two | discovery | 28 | 19 | 9 | -65.5 | 128 / 52 / +963.7 |
| | held-back | 24 | 13 | 11 | -36.7 | 77 / 31 / +356.9 |

Read with care: on the held-back days the two together would have refused 13 losers and 11 winners, for a gain of
37 points on 320. On the 15 of these trades that were live paper fills (30 Nov on): 8 lost, 7 won, sum -5.9, which
is nothing. Random refusals did as well as the first rule 7 % and 17 % of the time, and as well as the second 3 % and
16 %. Refusing a trade also frees the one-position account for the next signal, which cannot be replayed from this
table. Neither is fit to be made a rule, and both would cut the number of trades.

### 10.3 What each desk found in the trades

| desk | its phase-1 lead, turned into an entry rule | discovery: refused, losers / winners, sum | held-back: refused, losers / winners, sum |
|---|---|---|---|
| writers | buy into a wall that had just been defended | 21, 11 / 10, +142 | 14, 8 / 6, -53 |
| writers | put bought while "calls written, puts not" | 19, 7 / 12, +67 | 13, 6 / 7, +37 |
| writers | the Leader's 25-point wall rule, on all four books | 7, 4 / 3, +15 | 3, 1 / 2, -3 |
| dealer | buy while gamma is call-heavy (least movement) | 34, 19 / 15, -1 | 25, 8 / 17, +98 |
| dealer | buy against the gamma flip side | 75, 35 / 40, +361 | 49, 21 / 28, +147 |
| futures | against a futures regime already 10 minutes old | 3, 2 / 1, +19 | 3, 2 / 1, +27 |
| futures | bought into a stretched basis | 20, 11 / 9, +104 | 16, 8 / 8, +43 |
| order flow | the money behind the move not yet rebuilt | 23, 10 / 13, +196 | 20, 9 / 11, +28 |
| order flow | the bought option's premium was held down, 5 min | 103, 47 / 56, +663 | 51, 22 / 29, +275 |
| statistician | against the causal direction label | 30, 11 / 19, +275 | 22, 11 / 11, -17 |
| statistician | entry in the quiet volatility state | 132, 58 / 74, +845 | 77, 36 / 41, +174 |

A positive sum in a "refused" column means the rule would have thrown away profit. Most do, in both sets.

Things the trades showed that go against common belief, same sign in both sets of days:
- **A wall just ahead is not a reason to stay out.** Trades entered with the opposing big-OI strike within 25 points
  made money (13 trades, 6 lost, +113 | 10 trades, 3 lost, +93). With a big gamma strike within 25 points ahead: 5
  trades, 1 lost, +133 | 5 trades, 2 lost, +155. The Leader's own 25-point rule, counted on 12 Dec, refused 13 trades
  of which 7 would have lost; that count is too small to argue with either way, but nothing here supports widening it.
- **"Premium held down" is not a warning.** Options whose premium had lagged the index in the five minutes before
  entry did better (mean +6.4 against +4.4 | +5.4 against +0.9) at the same loss rate.
- **Buying into trapped writers is not the good trade.** The best group was buying against writers who were in
  profit (78 trades, 33 lost, +673 | 69 trades, 33 lost, +213).
- **Trades toward max pain averaged more than trades away from it** (+7.9 against +4.8 a trade | +8.2 against +0.9),
  though with more losers on discovery, and every Breakout trade is "away" by its nature. Seen after the held-back
  days were opened; not tested against chance.

### 10.4 The winners and losers, side by side

Each desk took the ten biggest losers and the ten biggest winners of the held-back period and wrote what its picture
showed at entry and in the 30 minutes before.

- 8 of the 10 biggest losers and 8 of the 10 biggest winners were on the three expiry days (23 Nov, 1 Dec, 8 Dec).
  On 8 Dec alone, with the same big strike and the same gamma, 5 of the ten biggest losers and 4 of the ten biggest
  winners were taken.
- The best trade of the period (+92.6 %, 8 Dec 10:09) was bought 3 points from the wall with call writers under
  water, and would have been refused by five of the writers' rules and four of the flow rules.
- The one difference that all five desks saw is about price, not money: **losers were mostly entered after the move
  (the index a median 13 points their way over the prior 30 minutes), winners before it (a median 18 points against
  them).** This is the same thing reports 120 and 129 found; OI money does not sharpen it.
- 13 to 16 of the 101 held-back trades were entered before 09:36-09:50, when no OI or flow state exists yet because
  it needs 15 to 30 minutes of session. They had 0 to 2 losers and made about +229 of the period's +320. The money
  picture is blind exactly where this account made most of its profit in those weeks.

### 10.5 More trades: would a regime onset have been a new entry?

Each desk measured what the forward did in the 30 minutes after each of its regime onsets, in the regime's
direction, against the price's own recent move at the same minutes.

| onset | discovery | held-back |
|---|---|---|
| writers: call writers trapped (buy a call) | +4.8 points, 6 of 11 days | +6.7, 2 of 5 |
| writers: put writers trapped (buy a put) | +30.7, 4 of 4 | -24.6, 0 of 6 |
| dealer: gamma side changes, in its direction | -17.7, 9 of 23 | -0.7, 9 of 14 |
| futures: fresh longs | +10.7 | +4.1 |
| futures: short-covering rally | +18.9, 12 of 15 | +27.4 on 8 onsets, interval -5.8 to +63.2 |
| order flow: all trend onsets | +0.1, 82 of 166 up | +1.2, 50 of 104 up |
| statistician: direction label | -0.4 | +5.9 |
| statistician: "the index just fell" state, buy a put | +8.1 | +12.3 (one-sided, near 6 in 100 by chance) |

No onset is a sound new entry. The label turns after the index has moved, so the entry is late by construction.

## 11. What this means for the system

1. Nothing from this study should be wired into an entry decision. It would not have raised profit and would have
   cut the number of trades.
2. Open-interest money is a faithful record of what the index has just done. It is worth showing as a picture
   (rupees at each strike, which side of writers is under water and by how much, rupees per point at stake), and it
   is not a predictor on these 37 days.
3. The existing 25-point wall rule on the Leader stands on a small count (13 refusals, 7 losers). This study gives no
   reason to widen it and no proof it should go.
4. The two same-sign rules of 10.2 can be counted on live days going forward at no cost; they are not rules now.
5. What limits the verdict: 37 days, one mostly rising market, only 8 expiry days, OI once a minute, no knowledge of
   who holds what, and prices recorded for 25 to 44 strikes. An effect of about 1 % of a 30-minute move would not
   have been seen.

## 12. How to rerun

```
py -3.13 research/oiregime13dec/extract.py      # tapes -> aux files, about 6 minutes for 37 days
py -3.13 research/oiregime13dec/panel.py        # the money panel, about 2.5 minutes (set APEX_PORT)
py -3.13 research/oiregime13dec/verify.py       # the checks
py -3.13 research/oiregime13dec/recheck.py      # every desk's rule table from its per-trade file
```
Each desk's folder holds its own scripts in run order, its `labels.parquet` (every minute of every day, causal) and
its `trades_joined.parquet`. The writers', dealer's and futures desks' long write-ups were returned as text and are
summarised in sections 5 and 10; their result tables are the `out_*.txt`, `run_*.txt` and `.csv` files in their folders.

## 13. The dashboard panel (13 Dec, built on the owner's word)

"OI money map" on the dashboard, beside the wall map: for 21 strikes round the forward, open interest, its change
today, rupee worth, what the writers were paid on average (counted through the expiry week), their breakeven and
their running gain or loss; above it, each side's writers in total, max pain, and the rupees at stake per 100 points.
Code: `apex/engine/moneymap.py`, fed once a minute from the engine (0.09 ms on the engine's thread, about 2 ms on a
worker thread), tests in `tests/test_moneymap_13dec.py`. Checked against this study's panel on 11 Dec: max pain
identical on all 375 minutes, open interest within 0.4 %.

It is a picture. No book, account or card reads it, and a test fails if any other engine file starts to import it.
The panel carries the verdict of this report in its own footnote.

## 14. A feed fault found on the way (13 Dec)

The broker's whole-chain open interest stopped arriving at 14:53 on 10 Dec and 14:34 on 11 Dec (and after 15:13 on
16, 17, 18, 23 and 26 Nov). The broker's own log gives the reason: "Limit exceed: API call per day" on the chain call
only, after 518 to 594 good calls, while the day's total was about 1,250 of 5,000. The feed used 80 chain calls an
hour from the minute it was started, so an early start ran out before the close. For this study it means the far
strikes (those not on the tick feed) carry a frozen open interest for that last stretch of those days; strikes on
the tick feed were not affected. Fixed in `apex/feed_breeze.py`: a slow poll before 09:00, the allowance (500 calls)
spread evenly to 15:45, and the broker's reason written to the feed log.

## 15. The trade card (13 Dec, owner: "ask those 5 agents to beautifully design the live trade panel ... Give proper commentary as to what are the chances of the trade to run and win")

A panel on the dashboard, shown only while a trade is held, below the commentary rows. Display only: no book, entry, exit or the account reads it.

**What it answers, and from what.** The chance comes from the two numbers that have been checked, not from open interest:
- At entry: the book's own counted record, losers first, split into lost / small win / ran. "Ran" = closed at +10 % or more on the price paid. Of the account's 257 trades: 115 lost, 71 small wins, 71 ran. Leader 63 / 37 / 29 of 129; Pullback 18 / 11 / 19 of 48; Opening range 9 / 7 / 13 of 29; Breakout 25 / 16 / 10 of 51.
- Once the trade is a minute old: the in-trade chance of ending in profit (report 130, `apex/engine/winchance.py`), said as "about N in 10", with the line that shows what such readings did on days the table had not seen, and the reminder that selling on a low number lost money when tested.

**What the five desks add.** Each specialist designed one block from the money map as the live engine has it (section 13), for the 257 trades' entry minutes (`research/oiregime13dec/mm_entry.py`, each desk's `card.py`). 19 readings in all: the base record (book, place in the expiry week, time of day, price paid), the move before the buy (forward over 30 and 5 minutes, open contracts over 15), the sellers of the option (in profit or under water at the strike and on each side, their break-even, adding or closing), where option money settles (index against the settle level, what 100 points costs the writers, the big strike ahead, levels moved in 30 minutes), and where new money went (new contracts at the trade's strikes, the last half hour on both sides, how crowded the option is, rupees in the money). Every reading shows a plain sentence about now, and beside it what past trades entered in the same state did, on the days to 20 Nov and on the days after, which the cut points never saw.

**What the records say.** I recounted every desk's figures from its own code (`research/oiregime13dec/card_recheck.py`): all 19 readings match, and every reading's states add back to 156 trades (71 lost) and 101 trades (44 lost). A state is marked "more losers" or "fewer losers" only with at least 8 trades in each set and a losers' share at least 10 in 100 away from the account's on both sets. Of 62 states, 1 passes "more" (somewhat more new contracts on the other side at the trade's strikes: 25 lost of 43, then 16 lost of 24) and none passes "fewer". Shuffling winners and losers at random passes 1.5 states on average, and at least one in 77 % of shuffles. So the card says of that one state what it says of the rest: not evidence. No desk's record picks winners at entry; the card prints that sentence on every trade.

**What it is good for.** Seeing in one place what the option money looks like around the trade (who is under water, where the settle level and the big strikes are, whether the buy chases a move), with the honest record beside each picture so that none of them is mistaken for advice. The colours are neutral for the same reason: amber marks only the state at entry.

**Where it lives.** `apex/engine/tradecard/` (the five desks' code copied unchanged, `records.json` with my recount, `build()`); `engine_main._tradecard_feed` (every 5 seconds while a trade is held, on its own thread in live; the engine's thread only copies a few numbers); `apex/static/live/trade_card.json`; `panels.js renderCard`; tests in `tests/test_tradecard_13dec.py`. Building one card takes about 2 ms.

**Not verified.** It has not run on a live session yet (first: 14 Dec). After an engine restart mid-session the desks that look 30 minutes back show "no reading yet" until 30 minutes have passed, and a trade already held at the restart takes its "state at entry" from the first minute after the restart (the card says so). What the desks asked for and the feed does not have: who opened a position (buyer or writer), traded quantity at the strike, the futures price beside the forward, and the highest gain a past trade touched (so "ran" is counted on the closing return only).
