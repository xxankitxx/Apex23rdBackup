# 190. The twenty-agent review, 24 Dec 2026

Asked for by the owner: "involve 20 agents to look into all the issues we have been facing", and "I still do not understand the scoring system". Each agent's full report is in research/live24dec/agents/ (01 to 20). Agent 20's only job was to prove the others wrong; where it changed a claim, the corrected claim is used here. This is paper trading.

## The short answer
1. **No book is proven, and nothing tested tonight earns a rule change on the live account.** The pair stays the best lead we have, not a proven system.
2. **The live score does not pick winners.** Trades it was for and trades it was against won about equally often. It should be replaced by plain facts, not repainted.
3. **Today's faults were the laptop's**: battery, clock, internet and a processor running at a quarter of its speed. None of them changed the price of a live trade.

## Today
| Account | Lost / trades | End of day, net |
|---|---|---|
| Live pair | 2 of 4 | Rs 1,18,631 |
| 23 Dec account (same trades) | 2 of 4 | Rs 1,18,631 |
| Pair, premium plan | 2 of 4 | Rs 1,27,364 |
| Pair + Leader + Breakout | 2 of 6 | Rs 1,12,059 |
| Pair, profit floor | 2 of 4 | Rs 1,00,216 |
| c20_9y alone (before charges) | 1 of 1 | Rs 85,668 |

The sums are right to the rupee, but the prices are slightly kind. At the first order book after each fill, the live pair would have ended at about Rs 1,17,086, and the profit floor account would show a small loss.

## 1. The score, and what should replace it
**Why it confuses:** there are two different scores on the same -100 to +100 scale, one inside the other; six ways of saying "cannot tell"; about 29 numbers in one box; and "HOLD" can come from three panels meaning three things.

**Does it work?** On 24 Dec, over 364 separate entries of all books: score for the trade, 78 lost and 60 won. Score against it, 75 lost and 52 won. Over 46 days and 13,743 entries a partial version of the score says the same (41 % won against 40 %). On today's four live trades green won 1 of 2 and red won 1 of 2.

**Owner's decision, 24 Dec evening: keep the score.** The replacement below was proposed and declined; it is kept here only as a record. No score, no advice. Four facts:

| Moment | What the panel says |
|---|---|
| No trade | **WAITING.** No trade open. Pullback is watching. Opening range is done for today. |
| Holding | **+Rs 3,250 now (+4.2 %).** Sells at 125.15 (-10 %) or 166.90 (+20 %), and by 12:16 at the latest. Pullback has lost 46 of its 99 past trades. |
| Just sold | **SOLD at 125.40, -Rs 13,464.** Reason: the 10 % stop. |
| Prices stopped | **NO PRICES for 12 s.** The stop cannot work until they return. |

Everything else moves behind one "Show details" line. The numbers above are examples of the layout.

## 2. The books: losing trades first
| Book | Lost / trades (live weeks) | Average after 0.51 % cost | Two earlier years |
|---|---|---|---|
| Pullback | 46 of 99 | +3.01 % | loses: 589 of 950 lost, -0.70 % |
| Opening range | 16 of 47 | +3.50 %, resting on one +92 % trade | about zero |
| c20_9y | 98 of 175 | +1.07 %; -0.19 % since 23 Nov | not rerun |
| Leader ts_c20_9y | 89 of 156 | +0.26 % | not rerun |
| Breakout | 11 of 26 | -0.96 % | -0.03 %, no edge shown |

- **Luck test on all books:** 154 ranked. Pullback is the best. The chance that luck alone gives a best book this good is between 6 % and 26 % depending on the method. Proof needs under 5 %.
- **Picking books by past results fails:** the ten best on even days made +4.47 % a trade there and -2.61 % on odd days.
- **Pullback:** five new entry and exit ideas, none passed.
- **Opening range:** four exit ideas, none passed. Late buying (0.5 % or more from Nifty's open) lost 53 of 79 over two years, but on the live pair the 9 refused trades were 5 winners and 4 losers. A lead with 7 to 14 % chance of luck, so shadow only.
- **Breakout:** four exit ideas, none passed. One real fault: it can take Nifty's own price as the day's opening instead of the forward price it uses all day. Three false trades on 9 Dec are certain; three on 23 Dec are likely. It is not in the live pair.
- **Leader:** its buys cannot be told from random buys. A 10 % stop does not fix it. It and c20_9y share 148 of 156 buys, so they are one book counted twice.
- **Instagram strategy:** tested once, exactly as written: lost 284 of 459 days, -4.85 % a trade, worse than random. The video is itself a warning about lucky backtests. No shadow book.
- **Bank Nifty against the trade:** refusing such trades would have refused both of today's winners and kept both losers. When the 11:06 put was bought, Bank Nifty was falling with it, 61 points in 15 minutes; it turned up only after the entry. On 112 live trades, "against" lost 9 of 19 and averaged +3.13 %, no worse than the rest. Over two earlier years "against" was worse (142 of 229 lost, -1.42 %), but chance is not ruled out. No rule. Selling when Bank Nifty turns against an open trade was not tested.
- **Why nothing traded after 12:16:** Nifty never made the move either book needs. The outage and the feed drop cost the live account an estimated Rs 0.

## 3. The laptop
| Fault | Cause | Effect today | Remedy |
|---|---|---|---|
| Shutdown 12:33 | On battery from 11:16 after my advice to unplug | 36 test-book trades left without exits for 17 minutes; live account was flat | Loud warning on the page (installed) |
| Clock 1.9 s slow from 12:50 | Windows time service is off; the restart took the time from the laptop's own chip | Blinking scores; stock and average-price readings mostly blocked. No live trade affected | Owner: Sync now. Start-up check installed |
| Feed drop 14:48 to 14:50 | The laptop's internet, not the broker | No trade held | Network cable, or a phone hotspot as backup |
| Slow engine | The hardware cuts the processor to about 0.45 GHz under load. Trigger not settled (heat, charger or battery) | No live price changed; one 1.5 s stall | Dell diagnostics (F12), charger check, fan cleaning, new battery (47 % of its capacity left). On a non-trading day, charger connected |

**A clock about 4 s slow would stop roughly 4 in 5 buys.** It has been 6.2 s slow before, on 30 Nov.

## 4. Installed this evening
- Shadow account "Pair, no late Opening range" (conductor_pl), from the next session.
- Page: scores no longer vanish when the clock is a little slow.
- Start-up check of the clock and the charger; a red banner on the page when the laptop is on battery or its clock is slow.
- Trade card no longer drops out for a second when it is newer than the page.
- "Pre-open" no longer shows after 09:15.
- Prices recovered for both gaps: 12:33 to 12:50 (141 contracts) and 14:48 to 14:50 (120 of 121).
- No live trading rule was changed. Nothing is committed.

## 5. Not fixed, needs the owner's decision because it can change trades
1. A clock-timed sale during a feed drop books the last old price instead of waiting for a fresh one. This includes the live Pullback's 30-minute limit.
2. After a restart, Pullback is blind for up to 36 minutes, and a shutdown of over 30 minutes switches Opening range off for the day. Prices could be refilled from the broker.
3. Breakout's opening price fault (shadow and test books only).
4. Booking fills at the next order book (more honest, slightly lower results).
5. Yesterday's high and low still accept prices after 15:30.

## 6. Not fixed, display only
- Stock, futures and average-price readings still reject prices stamped ahead of a slow laptop clock. Keeping the clock right avoids it.
- **Fixed later the same evening, on the owner's word:** the premium forecast now counts while a trade is held; the help text gives the real counts (9 held, 6 flat, two readings shown but not counted); the size check no longer says the top bid is too small when the score uses all visible bids. The score is now version 3, so its own record starts again.
- Some long texts are still cut with "...". Eleven smaller items from docs/186 are open; none can change a live trade.
- The saved Bank Nifty adviser verdict on a trade can carry the wrong side. It is a record only and changes no trade.

## 7. What could not be checked
The new page fixes have not been seen in a live session. The order book for both gaps cannot be recovered. Twenty far-away contracts were not recorded between the 12:50 restart and 15:31. Charges were checked against published rates in the code, not a real contract note.
