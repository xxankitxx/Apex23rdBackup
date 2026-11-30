# 120 — Winners, losers, and what lets a trade run

1 December 2026. You asked me to find what is common to the losers, what is common to the winners, and what gives
a winner "extra wings", on everything that was replayed; to use any mathematics or outside project; to improve the
code; and to check twenty repositories. No replay was run for this. Everything below uses the replay of doc 119 and
the recorded quotes.

## 1. The answer in short

1. **Nothing known at the moment of entry separates winners from losers.** 472 to 488 recorded facts per trade were
   tested one at a time and all together. None passes the luck test (section 3).
2. **What winners share shows only after the entry.** Two minutes in, 81 % of the pullback winners are above their
   entry price and 29 % of the losers are. The losers are fast: a stop comes after 6.8 minutes in the middle case,
   and 21 of the 27 stops never showed more than +5 % first (section 4).
3. **A winner's "wings" are the day, not the trade.** The trades the book sold at +20 % later stood at +77 % in the
   middle case. But that high came 135 minutes after the sale, and on the way 12 of the 23 fell back to +10 % before
   they saw +30 %, against 11 the other way. From the moment of the sale it is a coin toss (section 5).
4. **No exit rule captures it.** I tested 20 exit and re-entry rules, including the three exit ideas found in the
   repositories, on the year before the recording. Not one beats today's +20 / −10 / 30-minute bracket in both
   halves of that year. Several look good on the recorded month or on one half and reverse on the other (section 6).
5. **One change is supported, and it is in the code**: from today the account no longer refuses entries for "VWAP
   dispersion" or "opening-range blow-off". That is the test of doc 119 section 4a. It adds trades; it does not
   reduce losers (section 7).
6. **The twenty repositories**: nothing worth installing. Three exit ideas were worth testing and are in the 20
   above; two checking procedures are worth doing later (section 8).

I have not found a rule that gives fewer losers without taking winners, and I do not think one exists in this
data. Every rule that removed stops removed about as much profit. I would rather tell you that than install
something that looks good on 26 days.

## 2. What was examined

- **111 trades** of the two books the account mirrors, on the 26 counted days of doc 119: 80 pullback (48 won,
  32 lost) and 31 opening-range (23 won, 8 lost). The account took 77 of them.
- **21,549 distinct entries** of all 149 books on the same days, as a wider check.
- For each trade, **every number the engine recorded at the trigger** (the weather photograph, edge and signal
  readings, advisor votes, the reach card): about 513 a trade.
- For each trade, **the option's recorded bid, second by second, from entry to 15:20**, whatever the book did. This
  is what answers "would it have run".
- **The year before the recording**: 373 sessions of 1-second futures with a model option, and the 22 recorded
  non-expiry sessions with real quotes, walked with the engine's own pullback rule (the twin of doc 116).

All of the 26 days are in-sample, and they are the best quarter of seventeen for this pattern. A finding on them
alone is worth little; that is why every exit idea was judged on the earlier year.

## 3. Facts known at entry: nothing beyond luck

With about 480 facts and 80 trades, the best fact will look impressive by luck alone. So for each set I measured
how well the best of all facts separates winners from losers when the outcomes are shuffled. A separation of 0.50
means none; 1.00 means perfect.

| Trades | Best single fact | Its separation | What luck alone reaches 1 time in 20 | Beyond luck |
|---|---|---:|---:|---|
| Pullback, 80 | age of the futures depth quote | 0.684 | 0.743 | no |
| Opening-range, 31 | heavyweight volume, last minute | 0.804 | 0.913 | no |
| Both, 111 | response of the option to Nifty, 60 s | 0.674 | 0.710 | no |
| Every book's pullback entries, 422 | age of the futures depth quote | 0.609 | 0.603 | barely |

The one that edges past luck on the wider set is the age of a quote, a property of the feed and not of the market,
and the wider set mixes books with different exits. I do not treat it as a finding.

**All facts together.** A single fact can hide what a combination shows, so three kinds of model were fitted on 25
days and asked about the 26th, each day in turn. 0.50 is a coin; shuffled outcomes show what luck gives.

| Trades | Shrunk logistic | Random forest | Boosted trees | Shuffled outcomes reach |
|---|---:|---:|---:|---:|
| Pullback, 80 | 0.39 | 0.28 | 0.23 | up to 0.62 |
| Both books, 111 | 0.53 | 0.36 | 0.29 | up to 0.67 |
| Every book's pullback entries, 422 | 0.52 | 0.46 | 0.47 | up to 0.58 |

No model predicts an unseen day better than a coin. The scores under 0.50 on the small sets are models learning
the 25 days' accidents and being wrong about the 26th, which is what overfitting looks like.

**Facts that mark a trade with wings.** Calling "wings" an option that was up +40 % or more within an hour of entry:
13 of the 79 pullback trades, on 10 of the 26 days, 8 of the 13 entered before 10:00. The book itself won 12 of
those 13. No entry fact marks them beyond luck either (best 0.807 against a luck level of 0.807).

This agrees with doc 116 (fifteen entry facts on the year, none consistent) and with the 16 November search (about
19,500 conditions, none beyond chance). It is now the third independent look with the same answer.

Plain counts that also show nothing: calls won 23 of 35 and puts 24 of 44; the trade after a winner won 16 of 27
and the trade after a loser 16 of 26.

## 4. What winners and losers do share: the first minutes

Pullback book, the option's bid after entry, the book's own exit ignored:

| After | Winners above entry | Losers above entry | Winners' middle gain | Losers' middle gain |
|---|---:|---:|---:|---:|
| 30 s | 57 % | 38 % | +1.4 % | −0.9 % |
| 60 s | 64 % | 33 % | +1.0 % | −1.2 % |
| 120 s | 81 % | 29 % | +3.5 % | −2.5 % |
| 180 s | 87 % | 37 % | +3.2 % | −1.5 % |
| 300 s | 68 % | 52 % | +3.3 % | +0.9 % |

**Losers.** 27 of the 32 pullback losers are full −10 % stops. The stop comes fast: 6.8 minutes in the middle case,
11 inside five minutes, 19 inside ten. Before the stop, 6 never got above +1 %, 15 peaked between +1 and +5 %, and
only 4 had shown +10 %. So the common loser is a trade that never worked, not a winner that was given back.

**Winners.** They are held 30 minutes in the middle case. They are not clean: 55 % of them dipped below −3 % while
held, 34 % below −5 %, 17 % below −7 %. That is why a tighter stop cuts winners.

**Opening-range book.** Different shape. Its winners dip deep first (61 % below −5 %, 43 % below −7 %), so its wide
−20 % stop is doing real work. Its 8 losers are all full stops, slow ones (36 minutes), and none had shown +10 %.
The book wins or loses by the day: 19 days with only winners, 4 with only losers.

**Can the two-minute fact be used?** I tested it directly: sell any trade that is below entry at two minutes, under
−2 % at three, or under −3 % at five.

| Rule | Year, first half | Year, second half | Recorded sessions | Full stops |
|---|---|---|---|---|
| Today's book | +0.74 % a trade | +0.76 % | +3.04 % | 220 / 177 / 28 |
| Out if below entry at 2 min | +0.57 % | +0.61 % | +2.13 % | 136 / 90 / 12 |
| Out if under −2 % at 3 min | +0.76 % | +0.53 % | +2.85 % | 171 / 133 / 16 |
| Out if under −3 % at 5 min | +0.60 % | +0.98 % | +2.14 % | 186 / 145 / 24 |

The two-minute rule halves the full stops, as the table above promises. It also turns 41–55 % winners into 31–39 %,
because one winner in five is below entry at two minutes, and the average result does not improve. This is the
same trade-off as every loss-cutting rule before it: fewer large losses, more small ones, fewer winners, same money.

## 5. Where the wings come from

What the same option did after the pullback book's exit, to 15:20:

| The book's exit | Trades | Later high, middle | Later reached +30 % | +60 % | +100 % | Later fell below entry |
|---|---:|---:|---:|---:|---:|---:|
| Sold at the +20 % target | 23 | +77 % | 87 % | 57 % | 39 % | 61 % |
| Sold on the clock | 29 | +16 % | 34 % | 17 % | 3 % | 86 % |
| Stopped out | 27 | +12 % | 37 % | 11 % | 7 % | 100 % |

So the target trades really did sit on options that went much further. This is the "wings", and it is real. Three
things about it:

- **It comes late.** The later high was 135 minutes after the sale in the middle case; for 13 of the 23 it was more
  than two hours later, for 6 within half an hour. It is the day continuing to trend, not the trade.
- **The road there is not smooth.** After the sale, 11 reached +30 % before falling back to +10 %; 12 fell to +10 %
  first. Reaching +40 % before falling to +10 %: 6 against 17.
- **It sits on a few days.** The largest later highs are 23 October and 17, 19, 20 and 23 November: the trend days.
  A stopped trade on such a day also later showed +30 % in 37 % of cases.

In other words: on a day that trends for hours, almost any option bought in that direction ends far higher, and
the trades that reached +20 % were mostly on such days. Nothing recorded at entry marks those days in advance
(section 3), and at the moment of the +20 % sale the next ten points are a coin toss.

Walking "let it run" rules over the 80 replayed pullback entries, with the recorded bids (in-sample):

| Rule | Day sum | Best trade | Against today's book, per day |
|---|---:|---:|---|
| Today's book (re-created from the bid path) | +291.2 | +22.4 % | |
| From +20 %, trail 10 % of the premium | +306.5 | +87.5 % | +0.59 (t 0.2); up on 4 days, down on 11 |
| From +20 %, trail 5 % | +287.9 | +46.7 % | −0.12 (t −0.1); up on 6, down on 9 |
| Fixed target +30 % | +317.2 | +33.1 % | +1.00 (t 0.5); up on 9, down on 6 |
| Stepped floor (+7 / +15 / +25) | +252.4 | +84.3 % | −1.49 (t −0.4); up on 3, down on 12 |

Even on the month that had the trend days, a trail gives one or two large trades and gives back a little on most
others. The totals are within noise of each other.

## 6. Twenty exit and re-entry rules on the earlier year

Each rule was written down before its result was seen. "Per day" is the paired difference against today's book in
day %, with its t-value; under 2 is noise.

| Rule | Year, first half (186 sessions) | Year, second half (187) | Recorded (22) |
|---|---|---|---|
| **Today's book: +20 / −10 / 30 min** | **+335 day sum, +0.74 % a trade** | **+281, +0.76 %** | **+250, +3.04 %** |
| Trail 3 % from +20 % | +0.41 (t 1.1) | −0.41 (t −2.3) | +0.05 (t 0.0) |
| Trail 5 % from +20 % | +0.45 (t 1.0) | −0.27 (t −0.9) | −0.80 (t −0.9) |
| Trail 8 % from +20 % | +0.30 (t 0.4) | −0.20 (t −0.5) | +6.07 (t 0.7) |
| Trail 10 % from +20 % | +0.36 (t 0.3) | −0.37 (t −0.8) | +6.03 (t 0.7) |
| Trail 12 % from +20 % | +0.61 (t 0.4) | −1.13 (t −2.2) | +3.41 (t 0.5) |
| Trail 5 %, at most 30 min more | +0.47 (t 1.0) | −0.24 (t −0.8) | −0.80 (t −0.9) |
| Stepped floor +7 / +15 / +25 (freqtrade's ladder) | −2.07 (t −2.0) | −1.04 (t −1.6) | −3.61 (t −1.1) |
| Fixed target +30 % | +0.20 (t 0.2) | +0.43 (t 0.5) | −0.31 (t −0.1) |
| Stop to entry at +20 %, sell at +40 % | +2.75 (t 1.9) | −0.68 (t −0.8) | −1.75 (t −0.4) |
| Stop to entry at +20 %, sell at +60 % | +3.23 (t 1.6) | −1.95 (t −2.1) | −0.88 (t −0.2) |
| The same to +40 %, at most an hour more | +1.61 (t 1.1) | −0.92 (t −1.2) | −1.41 (t −0.4) |
| Stop to entry once +10 % is seen | +0.35 (t 0.4) | −0.58 (t −1.3) | +1.28 (t 0.5) |
| Tighten the stop after 10 dead minutes (freqtrade's idea) | +0.33 (t 0.7) | −0.03 (t −0.1) | −2.27 (t −1.1) |
| Out if below entry at 2 min | −0.35 (t −0.4) | +0.03 (t 0.0) | −3.20 (t −0.9) |
| Out if under −2 % at 3 min | +0.29 (t 0.4) | −0.34 (t −0.6) | −0.38 (t −0.2) |
| Out if under −3 % at 5 min | −0.33 (t −0.6) | +0.53 (t 1.3) | −3.27 (t −0.9) |
| Buy again at once after a +20 % target | +0.14 (t 0.1) | −0.65 (t −0.9) | −1.94 (t −0.5) |
| The same, up to three in a chain | +0.56 (t 0.3) | −1.34 (t −2.1) | +0.10 (t 0.0) |
| Control: buy again after a clock exit | +0.12 (t 0.1) | +0.10 (t 0.1) | +5.09 (t 1.8) |
| Control: buy again after a stop | +1.98 (t 1.6) | −1.14 (t −1.1) | −2.73 (t −0.8) |

Read the first two columns together. The rule that looks best in the first half (stop to entry at +20 %, sell at
+60 %: +3.23 a day) is the worst in the second half (−1.95, and that one is beyond noise). No rule is positive in
both halves by more than noise. The eight "let it run" rules are positive in the first half and negative in the
second, all of them.

The re-entry result answers the wings question from the other side. Buying the same direction again right after a
+20 % target lost money on its own in all three sets: −0.95 %, −1.31 % and −1.90 % a re-entry, about one win in
three. If the trade still had wings at that moment, this would have been profitable.

What this means for the code: I did not change the pullback book's exit. Twenty tested rules do not justify it, and
the "let it run" family would have cost money in the more recent half of the year.

## 7. What I changed

**The account no longer refuses entries for "VWAP dispersion" or "opening-range blow-off", from 1 December.**

- Evidence: doc 119 section 4a. With both off, the same replay made +535.7 against +460.0 on the 26 days; the 17
  days on which neither had fired are identical trade for trade. Eleven trades were added, 8 won, 3 lost.
- Why I acted on thin evidence here and nowhere else: these two rules were filters, and they had never been shown
  to help. The test shows they had not earned their place. Removing an unproven filter is the direction you have
  asked for (more entries, not vetoes).
- What it will not do: reduce losers. In the test, losing trades went from 26 to 29. The worst added trade was a
  full −20.3 % stop on 12 November. Expect more trades and more of both kinds.
- The falling-knife refusal stays. It refused 8 winners and 8 losers, about neutral, and was not tested by replay.
- Earlier days keep the rule they were traded with, so an old day replays as it was.
- To put both back: `REGIME_VETO_OFF = ()` in `apex/config.py`, one line.

Also fixed while checking the code for the morning:
- A test that used "2026-12-01" as its example of a past day, and therefore failed today.
- `apex/static/app.js` had lost its Windows line endings on disk (content unchanged); restored.

**Checked:** the full test suite, 947 passed and none failed, with these changes in. Two new tests cover the
change: on and after 1 December both entries are admitted and the falling-knife one is still refused; on
30 November both are still refused; the config line and the replay switch each do what they say.

**Not checked:** no session has traded with this change. The first is today.

## 8. The twenty repositories

None is worth installing. Most are for other markets or other jobs.

| Repository | What it is | Use here |
|---|---|---|
| TradingAgents, ai-hedge-fund, Vibe-Trading | Language-model "analyst" agents on daily stock data | None. Daily horizon, no tick or option logic. |
| RD-Agent, qlib | Daily cross-sectional factor research | None. An automated factor search on 26 days would overfit. |
| janestreet/agent_skills | One tutoring prompt | None. No trading content. |
| gs-quant | Client for Goldman's own platform | None. Needs institutional access. |
| ArcticDB | Tick database | Not now. Works on Windows, but production use needs a paid licence, and 6 GB of tapes does not need it. |
| imc-prosperity-3 | A competition write-up | One habit worth keeping: choose a flat region of good settings, never the single best point. |
| OpenBB, yfinance | Data aggregators | None. No NSE option history; Nifty 1-minute goes back about a week. |
| ccxt, hummingbot, jesse | Crypto exchange tools | None. |
| Kronos | A pretrained candlestick forecasting model (4 to 25 million parameters, MIT licence) | An experiment only, 2 to 3 days. Its reported gains are in ranking stocks against each other, not in the direction of one index. Not done. |
| vectorbt | Fast backtester | None. The fast lab already does this. |
| nautilus_trader, Lean | Full trading engines | None. Adopting either is a rewrite, with no Breeze adapter. |
| freqtrade | Crypto bot (GPL licence: ideas only, no code copied) | **Three exit ideas, all tested in section 6**: the stepped floor (worse in all three sets), the trail that arms at an offset (noise), the stop that tightens with time (noise). Two checking procedures, below. |
| alpaca-mcp-server | Bridge to a US broker | None. |

Worth doing later, from freqtrade:
- **Look-ahead check**: recompute each recorded entry's facts with the data cut off at that second and compare. Any
  difference is a future leak. About a day of work.
- **Warm-up check**: recompute an indicator with different amounts of history and see whether its value moves.
  About a day. Both bear on why replay and live differ.

Licences and a few details of this table come from the projects' own pages as read tonight; some licences were not
re-verified and are marked so in the working notes.

## 9. What is and is not established

Established on this data:
- No recorded entry fact separates winners from losers beyond luck, alone or together.
- Losers are fast full stops that never worked; winners are slow and dip on the way.
- A +20 % trade's option usually goes much higher later that day, hours later, on trend days; from the sale it is
  even odds whether +30 % or +10 % comes first.
- No tested exit or re-entry rule beats today's bracket in both halves of the earlier year.

Not established:
- That the two removed refusals were costing money in general. Eleven trades, in-sample.
- Anything about opening-range exits on earlier history: the twin walks the pullback book only.
- The earlier year uses a model option (no change in implied volatility) and fills one second later; the recorded
  sessions use real quotes. Neither is a live fill.

## 10. Files

- `research/winners/build.py` — the trade set with entry facts and bid paths (reads the doc 119 replay).
- `research/winners/an1.py`, `an2.py`, `an3.py`, `an4.py` — sections 3 to 5.
- `research/winners/twin.py` — section 6.
- Outputs, not committed: `research/winners/out/`.
- Code: `apex/config.py` (`REGIME_VETO_OFF`, `REGIME_VETO_OFF_FROM`), `apex/engine/conductor.py` (`veto_off`),
  `tests/test_conductor.py` (two tests), `tests/test_reach.py` (date fix).
