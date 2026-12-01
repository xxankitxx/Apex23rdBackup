# 122 — Losers, trades that fell 5 % after entry, and winners, compared

1 December 2026, evening. You asked me to check every loss-making entry and every entry that fell more than 5 % after it
was taken, compare them with the winners on all days, and answer three questions: why it fell when the book's
conditions were favourable; what could have got the option cheaper; what could have avoided the trade when the
market was already against it. You want the result built into the system.

No replay was run. The trades are the three account books' own trades; the prices are the recorded quotes.

## 1. The answer in short

1. **Why it fell:** Nifty turned against the trade. Between 90 and 97 % of the option's fall is Nifty's own move.
   It was not the spread, not time decay, not the option being overpriced. Not one loser had Nifty move its way and
   the option lose anyway.
2. **Buying cheaper does not work, and I tested it properly.** A lower bid is filled mostly by the trades that go on
   to lose, and misses the trades that run. Every version cost money: on c20_9y between 776 and 1,064 points of
   1,439; on the pullback book it was not consistent across the earlier year and clearly worse on the recorded
   sessions.
3. **Nothing on record at the trigger marks the trades the market was "already against".** About 470 facts per
   trade, the advisors' own votes, and the plain readings (VWAP side, the day's move, the last five minutes, Bank
   Nifty, order flow): none separates losers from winners in both halves of the days. Trades taken with those
   readings against them did no worse; for c20_9y they did a little better.
4. **I have not changed the system.** Nothing I tested would make it more profitable or cut losers without
   cutting more profit. I would rather tell you that than install a rule that looks right and costs money.

The reason is the same in all three answers: at the moment of entry a winner and a loser look alike, and winners
dip too. Section 5 shows how alike.

## 2. What was compared

| Book | Trades | Days | Winners | Losers | Fell more than 5 % after entry | of those, still won | of those, lost |
|---|---:|---:|---:|---:|---:|---:|---:|
| c20_9y (breakout) | 158 | 27 | 78 | 80 | 100 | 35 | 65 |
| Pullback | 80 | 26 | 48 | 32 | 46 | 16 | 30 |
| Opening-range | 33 | 27 | 24 | 9 | 24 | 15 | 9 |

271 trades on 28 days: the 26 replayed days of doc 119, and the live record of 30 November and 1 December. Each
trade has the 470 or so facts recorded at its trigger, the advisors' votes, and the option's bid and ask every
second from five minutes before the entry to the close.

Read the last three columns first. **A fall of 5 % after entry is not a mark of a loser.** 35 of 78 c20_9y winners
fell more than 5 % first, and 15 of 24 opening-range winners did. A winner's worst dip is −4.3 % in the middle
case for c20_9y, −3.8 % for the pullback book and −6.3 % for the opening-range book, and it comes one to two
minutes after the entry.

How the money is made:

| Book | Average winner | Average loser | Winners' total | Losers' total |
|---|---:|---:|---:|---:|
| c20_9y | +21.5 % | −9.2 % | +1,678 | −740 |
| Pullback | +13.1 % | −9.2 % | +628 | −294 |
| Opening-range | +15.8 % | −20.2 % | +378 | −181 |

c20_9y wins only half the time. It makes money because a winner is more than twice the size of a loser. Any rule
that removes losers has to leave those winners alone, and that is where every rule below fails.

## 3. Question 1: why did it fall

What Nifty did after the entry, in the trade's direction (points, middle value):

| Book | Group | After 60 s | After 5 min | At the option's worst point | At exit |
|---|---|---:|---:|---:|---:|
| c20_9y | Winners | +2.1 | +13.4 | −7.6 | +30.5 |
| | Losers | −3.0 | −10.9 | −20.3 | −18.8 |
| | Fell 5 %, then won | −6.0 | +6.1 | −15.7 | +24.0 |
| | Fell 5 %, then lost | −4.0 | −15.7 | −22.7 | −20.7 |
| Pullback | Winners | +3.5 | +17.8 | −12.2 | +39.1 |
| | Losers | −4.1 | −12.6 | −33.2 | −33.6 |
| Opening-range | Winners | −1.7 | −2.7 | −17.1 | +35.7 |
| | Losers | −4.0 | −4.6 | −53.9 | −54.4 |

- **The losers:** by the exit, Nifty had moved 10 points or more against the trade in 61 of 80 for c20_9y, 29 of 32
  for the pullback book, and 9 of 9 for the opening-range book. The rest were within 10 points either way. None had
  Nifty with them.
- **How much of the fall is Nifty:** 92 % for c20_9y, 97 % for the pullback book, 90 % for the opening-range book.
  A c20_9y loser fell 14.7 premium points in the middle case: 13.2 from Nifty, 1.3 from everything else.
- **The spread** paid at entry is 0.21 to 0.24 % of the premium. It is not where the losses come from.
- **The trades that fell 5 % and then won** had Nifty against them by 6 points after a minute, more than the losers
  (−4.0). After a minute, the eventual winner looked worse than the eventual loser.

So the conditions were favourable, the book entered, and Nifty reversed. That is the whole of it. The book's
conditions describe what has just happened; they do not hold the next five minutes.

**Had the option already run up when it was bought?** No difference:

| Book | Group | Option, last 60 s | Option, last 5 min | Nifty, last 60 s | Nifty, last 5 min |
|---|---|---:|---:|---:|---:|
| c20_9y | Winners | +6.3 % | +10.7 % | +8.5 | +16.1 |
| | Losers | +4.4 % | +9.2 % | +8.1 | +14.0 |
| Pullback | Winners | −4.5 % | −7.7 % | −16.4 | −28.4 |
| | Losers | −4.5 % | −7.1 % | −15.5 | −26.5 |
| Opening-range | Winners | +4.8 % | +9.6 % | +12.8 | +28.6 |
| | Losers | +4.4 % | +10.5 % | +8.2 | +28.9 |

The losers were not bought after a bigger run-up. If anything the c20_9y winners had run slightly more.

## 4. Question 2: buying cheaper

Two ways were tested: a bid placed under the entry price, which trades only if the option comes down to it; and
waiting, then buying only if the option has held up.

**First look**, with each trade's own recorded exit:

| Book, rule | Winners kept | Losers kept | Result | As it is |
|---|---:|---:|---:|---:|
| c20_9y, bid 1 % lower for 2 min | 56 of 78 | 73 of 80 | +650.9 | +938.3 |
| c20_9y, bid 2 % lower for 2 min | 50 of 78 | 62 of 80 | +691.3 | +938.3 |
| c20_9y, bid 3 % lower for 10 min | 44 of 78 | 69 of 80 | +562.6 | +938.3 |
| Pullback, bid 1 % lower for 2 min | 28 of 47 | 30 of 32 | +126.7 | +314.4 |
| Pullback, bid 2 % lower for 2 min | 18 of 47 | 24 of 32 | +62.3 | +314.4 |
| Opening-range, bid 2 % lower for 2 min | 15 of 24 | 8 of 9 | +112.2 | +196.7 |

This is the whole problem in one table. **A lower bid keeps nearly all the losers and drops a third to a half of
the winners.** A loser comes down to your bid because it is on its way down. A winner often never comes back.
In the first two minutes a c20_9y loser's price went 5.7 % under the entry in the middle case, a winner's 3.9 %.

**Proper test**, because keeping the old exit is unfair to a cheaper entry. Each version walked again with the
book's own exit rules:

c20_9y, with its exit ladder, 27 days:

| Rule | Trades | Day sum | Change | First half of days | Second half |
|---|---:|---:|---:|---:|---:|
| The book's own entries | 157 | +1,439.1 | | | |
| Bid 1 % lower, 2 min | 124 | +653.8 | −785.3 | −798.5 | +13.2 |
| Bid 2 % lower, 2 min | 111 | +594.1 | −845.0 | −751.7 | −93.3 |
| Bid 2 % lower, 10 min | 129 | +662.3 | −776.8 | −757.2 | −19.6 |
| Bid 5 % lower, 10 min | 100 | +375.1 | −1,064.0 | −848.9 | −215.1 |
| Buy 60 s later if not below entry | 72 | +333.4 | −1,105.7 | −777.6 | −328.1 |
| Buy 120 s later if not more than 2 % down | 91 | +381.2 | −1,057.9 | −744.7 | −313.2 |

Pullback book, with its +20 / −10 / 30-minute bracket, on the year before the recording and the recorded sessions
(difference per day against the book as it is; a t-value under 2 is noise):

| Rule | Year, first half | Year, second half | Recorded sessions |
|---|---:|---:|---:|
| Bid 1 % lower, 2 min | −0.63 (t −0.6) | +1.35 (t 1.4) | −6.96 (t −2.1) |
| Bid 2 % lower, 2 min | −1.18 (t −0.9) | +0.61 (t 0.5) | −8.73 (t −1.8) |
| Bid 2 % lower, 10 min | −0.23 (t −0.2) | +0.88 (t 0.9) | −2.76 (t −0.6) |
| Bid 3 % lower, 10 min | +0.52 (t 0.4) | +0.15 (t 0.1) | −5.88 (t −1.1) |
| Buy 60 s later if not below entry | −1.37 (t −1.0) | −0.29 (t −0.3) | −6.53 (t −1.5) |
| Buy 120 s later if not below entry | −3.12 (t −2.2) | −0.42 (t −0.5) | −3.62 (t −0.8) |

- For c20_9y every version loses more than half the profit. Its big winners leave at once; a bid waiting below
  never gets them.
- For the pullback book no version is better in all three sets, and all are worse on the recorded sessions, the
  only set with real option quotes.
- **Waiting for confirmation** does sort the trades (at two minutes it keeps 38 of 47 pullback winners and 8 of 32
  losers) but by then the winners cost 3 to 4 % more, and the result is lower, significantly so in the first half
  of the year.

The fill itself is already near the trigger price: c20_9y pays 0.05 premium points over it in the middle case, the
pullback book gets 0.25 better. There is nothing to gain there.

## 5. Question 3: avoiding the trade when the market was already against it

**The plain readings.** "Against" means the reading was negative for the trade's side at the trigger.

| c20_9y, 158 trades | Against: won / lost | mean | With: won / lost | mean |
|---|---:|---:|---:|---:|
| Side of VWAP | 26 / 23 | +8.0 % | 52 / 57 | +5.0 % |
| The day's move so far | 33 / 27 | +9.0 % | 43 / 53 | +3.5 % |
| Nifty, last 5 minutes | 27 / 28 | +7.6 % | 49 / 52 | +4.6 % |
| Nifty, last 60 seconds | 23 / 20 | +9.8 % | 53 / 60 | +4.1 % |
| Bank Nifty, last 60 seconds | 29 / 26 | +7.0 % | 49 / 54 | +5.4 % |

The c20_9y trades taken against these readings did slightly better than those taken with them. For the pullback
book the differences go both ways and swap between the two halves of the days (against VWAP: −1.5 % in the first
half, +6.7 % in the second). None is a rule.

**The advisors.** Thirteen advisors vote at every trigger; a "no" does not stop the trade. What followed:

| c20_9y | Said no on | Won / lost after a no | Mean after a no | Mean after a yes |
|---|---:|---:|---:|---:|
| "book" (sellers refilling) | 74 | 40 / 34 | +9.3 % | +3.0 % |
| "coherence" | 107 | 56 / 51 | +7.2 % | +3.3 % |
| "gex_room" | 49 | 27 / 22 | +8.1 % | +5.0 % |
| "regime" | 108 | 54 / 54 | +5.6 % | +6.8 % |
| "premium" | 28 | 11 / 17 | +1.1 % | +7.0 % |
| "bank" | 28 | 14 / 14 | +10.0 % | +5.1 % |

Trades the advisors voted against did as well as or better than the others, except "premium" (28 trades). With
three or four advisors against, c20_9y averaged +8.6 %; with two or fewer against, +3.5 %. For the pullback
and opening-range books the votes make no clear difference either way. Obeying the advisors would not have
removed the losers, and on c20_9y it would have removed the better trades.

**All 470 facts.** For each book I took the twelve facts that best separate winners from losers and asked two
things: is it better than the best fact luck alone would produce, and does it hold in both halves of the days.

| Book | Luck alone reaches | Best fact | Its separation | Beyond luck and in both halves |
|---|---:|---|---:|---|
| c20_9y | 0.674 | Finnifty's move, last 5 min | 0.663 | none of the twelve |
| Pullback | 0.742 | age of the futures depth quote | 0.684 | none of the twelve |
| Opening-range | 0.894 | spread of the option | 0.792 | none of the twelve |

Two patterns that look tempting and that I am not acting on:
- c20_9y between 10:00 and 11:00 won 12 and lost 22 (−1.9 % a trade). That is one hour out of six, picked after
  looking, and blocking it is a time-of-day wall, which you have ruled out.
- Opening-range puts averaged −1.8 % against +12.5 % for calls, on 15 puts. Too few, and October–November was a
  rising market.

## 6. Why all three answers are the same

- At the trigger, winners and losers have the same run-up, the same readings and the same advisor votes.
- One minute later the trades that will dip and then win look worse than the trades that will lose.
- Winners dip 4 to 6 % on the way; 35 of 78 c20_9y winners fell more than 5 %.
- The losers are caused by Nifty reversing after the entry, which nothing recorded at the entry foretells.

A rule can only act on what is known when it acts. Before the entry there is nothing that tells the two apart.
After it, the price is the only thing that does, and by then acting costs either the dip (a tighter stop cuts the
winners that dip) or the run (waiting pays more for the winners). This is the fourth study to reach this, after
docs 116, 120 and the 16 November search, and the first to include c20_9y and the entry-price question.

## 7. What can actually reduce losing trades

These are the levers that exist. Each has its price, measured in earlier documents:

| Lever | What it does to losers | What it costs | Where measured |
|---|---|---|---|
| Sell at +10 % instead of +20 % (pullback) | About 15 % fewer losing trades, 53–67 % winners | Same average; no +20 % trades | doc 116 |
| Out if below entry at 2 minutes (pullback) | Full stops halved | Winners fall from 41–55 % to 31–39 %; same average | doc 120 |
| Opening-range stop at −10 % (installed) | 9 losers halved | 7 winners become stops; about 75 points less on 28 days | doc 121 |
| Take fewer trades (one book less) | Fewer of everything | The account made +536 with two books, +1,934 with three | doc 121 |

None gives fewer losers and more profit. They change the shape of the result, not its size. If you want a
smoother account and accept the same or somewhat less money, the first two do that, and I can install either on
your word.

## 8. What was changed

Nothing in the trading system. The only code added is the analysis: `research/losers/build.py`, `an.py`, `an2.py`,
and seven more policies in `research/winners/twin.py` (the cheaper-entry and confirmation rules for the pullback
book).

## 9. Limits of this study

- 271 trades, 28 days, the same days as every study since 29 November, and the best stretch of four years for
  these patterns. A rule would have to be very strong to show here; the absence of one is what the data says, not
  proof that none exists.
- The c20_9y cheaper-entry test uses the research twin of its exit ladder, not the engine. The twin's own baseline
  (+1,439) is higher than the book's recorded sum, so read the differences, not the levels.
- The pullback year test uses a model option without changes in implied volatility.
- The opening-range book has 33 trades. Nothing about it can be concluded beyond section 3.
