# 123. The probabilities the system states, checked against what happened (1 December 2026, night)

Owner: "Have you verified how the probability calculations were correct/incorrect? What probability trades always
have won? Mention such things when giving a trade."

## 1. Answer

- **No reading has always won.** Across every stated number, book and band with 8 or more trades, the best is 91 %
  (11 trades) and it is on the replay only.
- **The conviction score is wrong as a guide.** For the leader it runs backwards on the replay and is flat on the
  live trades. The "HIGHER ODDS" badge does not mean higher odds.
- **The reach card (today's version) orders the leader's trades roughly right** and is a little too low. The older
  cards that ran live in November were far too high.
- **The forecast brain's number is the only one with a lean on live trades**, and the lean is weak.
- **Each trade's card now prints the checked record** of that book's live trades with the same reading, in place of
  the frozen "On 19 Oct" line.

Method: `research/losers/prob.py`, no replay. Every closed trade of c20_9y, ts_c20_9y, apex_edge, spot_orb45 and
the account; the 26 replayed days (today's code) and the live record apart. A trade "won" if it closed above its
entry; "reached +20 %" uses the best bid seen while it was held (known for the c20 books only).

## 2. The conviction score (0 to 100)

Leader, replay, 149 trades:

| Score | Trades | Won | Average |
|---|---:|---:|---:|
| under 50 | 23 | 78 % | +8.7 % |
| 50 to 60 | 22 | 50 % | +12.7 % |
| 60 to 70 | 27 | 41 % | +1.7 % |
| 70 to 80 | 40 | 52 % | +6.5 % |
| 80 and over | 37 | 41 % | +2.8 % |

Live, 48 leader trades with a score: 50 % / 40 % / 50 % / 62 % / 75 % won in the same bands, averages between
−3.5 % and +4.5 % with no order. The live account: scores under 50 won 67 % (9 trades), every band above won 20 to
44 %. The tier words say the same: on the replay "HIGHER-ODDS" won 50.6 % and "LOWER-ODDS" 51.6 %.

## 3. The reach card (chance of +10 / +20 / +30 % before the stop)

Leader, replay, today's card (version 3):

| Stated | Trades | Really reached it |
|---|---:|---:|
| +10 %: about 47 % | 79 | 62 % |
| +10 %: about 51 % | 45 | 64 % |
| +20 %: about 10 % | 42 | 14 % |
| +20 %: about 25 % | 29 | 34 % |
| +20 %: about 33 % | 78 | 38 % |
| +30 %: about 8 % | 83 | 13 % |
| +30 %: about 24 % | 66 | 35 % |

Higher stated chances were followed by more reaches, and the card understates by 5 to 15 points. It says how far a
trade may run; it does not say whether it wins (the share of winners is 47 to 59 % in every band).

Live, the cards that ran in November (versions 1 and 2): stated 81 % for +10 % and 50 % reached it; stated 71 % for
+20 % and 42 % reached it; stated 53 % for +30 % and 20 % reached it. Those cards were much too high.

Opening-range book, replay: stated 50 % or more for +20 %: 11 trades, 91 % won. Live: 6 trades, 67 % won. Too few
to rely on.

## 4. The forecast brain (chance that the target comes before the stop)

This number is written at the fill by a brain trained on earlier days only, so the live trades are a fair test.

| Leader's trades | 45 % or more | Under 45 % |
|---|---|---|
| Live c20_9y, 67 | 29 trades, 48 % won, +7.8 % | 38 trades, 29 % won, −2.6 % |
| Live ts_c20_9y, 60 | 29 trades, 52 % won, +8.6 % | 31 trades, 39 % won, −1.2 % |
| Replay c20_9y, 111 | 52 trades, 54 % won, +6.7 % | 59 trades, 36 % won, +2.1 % |

Why it is only a lean: the split at 45 % was chosen after looking (t about 2 on the live trades, about 1 on the
replay); the rank order of the number against the result is zero; in the second half of the days it does not
separate at all (0.48 to 0.52 where 0.50 is a coin); the two live rows are the same entries. It is shown with each
trade, and it decides nothing.

## 5. The advisors

The count of advisors saying no does not order the trades: the leader's trades with four or more "no" won 64 %
(+11.6 %), with three 41 %.

## 6. What a trade's card now says

`apex/engine/track.py`. Each night `research/conductor/prob_record.py` counts, from the live paper files, each
book's trades by reading (forecast 45 % or more / under; reach card under 30 / 30 to 50 / 50 or more; score).
At an entry the card's third line is one sentence, for example:

> Checked record, live trades of ts_c20_9y to 2026-12-01: 67 trades, 48 % won, average +4.0 %. Forecast says target
> first 53 %: with 45 % or more, 29 trades, 52 % won, average +8.6 % (the other side: 31 trades, 39 % won, average
> −1.2 %). No reading has always won.

A band with fewer than 5 trades says "too few trades to say". A book with fewer than 5 live trades prints nothing
and the old line stays. The old line is kept on the tape as `ref_line`. The sentence is a lookup at the entry;
no decision reads it.

## 7. Not done, and why

- The score and its badge are not changed tonight: they are drawn in several places, and a wrong badge is better
  fixed with you than patched at night. They should be removed or rebuilt from the record.
- No trade is refused on the forecast number. The evidence is a lean on 60 live trades.
