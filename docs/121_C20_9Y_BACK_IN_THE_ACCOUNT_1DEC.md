# 121 — c20_9y is back in the account

1 December 2026, after the close. You said the system gave one trade today, a loser, on an expiry day, while your
earlier code with c20_9y made a good profit; that the screws were too tight; and that you want the most
profit-making system. You were right, and the account's rule is changed from tomorrow.

## 1. What happened today

- The account took **one trade**: the opening-range book's put at 10:01, stopped at −20.2 %. Day **−19.5 %**.
- The pullback book (`apex_edge`) fired no entry all day.
- **c20_9y, running in shadow in the same engine, made +132.8 % in 16 trades** (5 of them above +10 %, the best +72.0 %).
- The account could not take any of those 16. Since 26–27 November its rule admits only the opening-range and
  pullback books, on every day. c20_9y had been the account's expiry-day book until 25 November and was retired on
  the 26th ("C2", then "C3").

## 2. What I got wrong

Doc 119 reported "today's system on every tape" and compared it with the live account and with doc 117. It did
not compare it with c20_9y, which was running as a book in every one of those replays. That comparison was sitting
in the data:

| 26 replayed days | Day % sum | Expiry days (5) | Other days (21) | Up | Down | Worst day |
|---|---:|---:|---:|---:|---:|---:|
| The account's two books | +535.7 | +148.4 | +387.3 | 20 | 6 | −19.8 |
| c20_9y alone | +1,275.0 | +793.1 | +481.9 | 15 | 11 | −74.0 |

I should have shown you this on 29 November. The work of the last three days tuned a two-book account that was
making well under half of what the book it had replaced was making on the same days.

## 3. Which pool makes the most

No replay was needed. The account only copies its pool books, so its day follows from the books' recorded trades;
`apex/conductor/account_sim.py` does that walk, and the tests hold it equal to the engine. I ran eight pools on
two sets of book trades: the doc 119 replay (26 days), and the live record (17 days from 5 November on which all
three books existed, real live fills, today included).

| Pool | Replay, 26 days | Live, 17 days |
|---|---:|---:|
| Today's two books, every day | +535.7 | +288.4 |
| c20_9y alone, every day | +1,275.0 | +508.5 |
| **All three, every day** | **+1,933.7** | **+690.8** |
| Expiry day c20_9y alone, other days the two | +1,180.4 | +669.7 |
| Expiry day all three, other days the two | +1,644.5 | +726.2 |
| Expiry day c20_9y alone, other days all three | +1,469.6 | +634.2 |
| All three, c20_9y with its old chop sieve | +1,261.9 | +532.6 |
| All three, c20_9y under the level-rejection gate | +1,948.1 | +638.2 |

All three together is the highest on the replay and within 35 points of the highest on the live record, and the
highest of all when the two are added. It is also the one that gives the most trades (184 against 87 on the
replay). That is what I installed.

Two refusals were costing c20_9y and are not applied to it: the chop sieve (−672 points on the replay, −158 live)
and the level-rejection gate (neutral on the replay, −52 live; today alone it would have turned the book's day into
+16.5 % for the account).

## 4. What is changed, from 2 December

- **The account mirrors c20_9y, the opening-range book and the pullback book, on every session.** One position at a
  time, all-in, as before. Whichever fires first while the account is flat is taken.
- **c20_9y trades as the book trades**: no chop sieve, no level-rejection gate, no falling-knife refusal.
- The two other books keep what they had: the opening-range book's 20 % stop, the pullback book's falling-knife
  refusal, the level-rejection gate.
- The rest of the c20 family is not in the account, only c20_9y.
- 1 December and earlier days keep the rule they were traded with.

Where: `REGIME_V4_FROM` and `REGIME_V4_BOOKS` in `apex/engine/conductor.py`, and one new dated row in
`apex/rules/pool.json`. To go back to the two books: end-date that row and set `REGIME_V4_FROM` to a far date.

Tomorrow, 2 December, is a normal day. The next expiry is Tuesday 8 December.

## 5. Day by day

Replay (today's code on the tapes). "New" is the account under the rule now installed.

| Day | Two books | c20_9y alone | New |
|---|---:|---:|---:|
| 21 Oct | −13.6 | +51.1 | −16.1 |
| 22 Oct | −2.1 | +7.8 | +2.2 |
| 23 Oct | +70.1 | +52.3 | +100.4 |
| 26 Oct | +21.1 | +217.2 | +287.3 |
| 27 Oct, expiry | +58.2 | +532.0 | +921.8 |
| 28 Oct | +31.5 | +53.9 | +63.6 |
| 29 Oct | +23.1 | +24.8 | +38.8 |
| 30 Oct | +8.0 | −2.2 | −3.0 |
| 2 Nov | −6.2 | +41.6 | +13.1 |
| 3 Nov, expiry | +0.9 | −2.4 | −2.4 |
| 4 Nov | +17.6 | −26.7 | −3.8 |
| 5 Nov | +7.5 | −5.9 | +2.3 |
| 6 Nov | +31.1 | +94.2 | +36.6 |
| 9 Nov, expiry | +5.4 | +57.1 | +57.1 |
| 11 Nov | +24.9 | −4.8 | −0.9 |
| 12 Nov | −18.0 | −4.3 | −15.4 |
| 13 Nov | −5.1 | −23.5 | −19.0 |
| 16 Nov | −19.8 | −14.7 | −30.6 |
| 17 Nov, expiry | +26.5 | +280.4 | +349.2 |
| 18 Nov | +32.4 | −23.2 | +9.7 |
| 19 Nov | +19.3 | +15.2 | +38.4 |
| 20 Nov | +75.6 | −13.3 | +63.1 |
| 23 Nov, expiry | +57.4 | −74.0 | −68.5 |
| 25 Nov | +48.7 | +10.0 | +47.4 |
| 26 Nov | +24.4 | +19.3 | +30.8 |
| 27 Nov | +16.8 | +13.1 | +31.7 |
| **Sum** | **+535.7** | **+1,275.0** | **+1,933.7** |

Live record (each book's real trades that day):

| Day | Two books | c20_9y alone | New |
|---|---:|---:|---:|
| 5 Nov | +22.5 | −5.5 | +22.5 |
| 6 Nov | +22.2 | +93.8 | +26.5 |
| 9 Nov, expiry | 0.0 | +30.5 | +30.5 |
| 11 Nov | +17.8 | −5.2 | +13.1 |
| 12 Nov | −32.9 | +3.4 | −32.9 |
| 13 Nov | −1.3 | −27.1 | −18.6 |
| 16 Nov | −11.9 | −14.1 | −23.6 |
| 17 Nov, expiry | +31.3 | +352.0 | +437.2 |
| 18 Nov | +7.4 | −22.2 | −9.6 |
| 19 Nov | +19.0 | +15.2 | +38.0 |
| 20 Nov | +74.4 | −20.7 | +47.6 |
| 23 Nov, expiry | +55.9 | −66.3 | −59.3 |
| 25 Nov | +43.3 | +9.7 | +32.6 |
| 26 Nov | +19.5 | +18.4 | +26.8 |
| 27 Nov | +33.1 | +13.8 | +55.1 |
| 30 Nov | +7.6 | 0.0 | +7.6 |
| 1 Dec, expiry | −19.5 | +132.8 | +97.1 |
| **Sum** | **+288.4** | **+508.5** | **+690.8** |

Today under the new rule would have been +97.1 %, not +132.8 %: at 10:02 the account would have been in the
opening-range trade (−20.2 %) instead of c20_9y's trade of that minute (−9.3 %), and carried less capital into the rest.

## 6. What you are getting, stated plainly

More money on these days, and a rougher ride.

- **The gain sits on a few days.** On the replay, three days (27 October, 17 November, 26 October) are +1,558 of
  the +1,934. Without its three best days the new rule makes +375.5 against the two books' +331.8: still ahead, by
  little. On the live record, without the three best days it is +101.3 against +114.8: slightly behind.
- **The bad days are much worse.** Worst day −68.5 % on the replay (23 November, 25 trades) against −19.8 %. Down
  days 9 against 6. On the 21 ordinary days the two books were up on 15; the new rule was up on 14.
- **Expiry days decide it.** Five expiry days on the replay: +1,257 of the total, and one of the five is −68.5.
  With one expiry a week this is a system whose month depends on four days.
- **It is in-sample**, like everything in docs 119 and 120. The four-year test of 14 November found the c20
  pattern about break-even over 984 sessions and this recorded window its best quarter of seventeen. I cannot tell
  you the next month looks like October and November.
- **Replay fills are not live fills.** The live column is the better guide, and it says +691 against +288.

If the aim is the most profit on the evidence there is, this is the pool. If a −60 % day is not acceptable, the
choice is different, and you should tell me.

## 7. Checked and not checked

- Checked: the conductor tests (three new ones for this rule) and the full test suite pass with the change in.
  The account object built for 2 December carries the three books, c20_9y first; for 1 December it carries two.
- Checked: the offline account under the installed rule, run through the engine's own admission function, gives
  exactly the "all three" numbers above.
- Not checked: no live session has run under this rule. Tomorrow is the first.
- Not changed: the voice line on the screen still names the pullback or opening-range book as the "lead". That is
  display only.

## 8. Files

- `research/winners/pools.py` — the eight pools on both sets; output `research/winners/out/pools.txt`.
- `apex/engine/conductor.py` — `REGIME_V4_FROM`, `REGIME_V4_BOOKS`, the two exemptions for c20_9y.
- `apex/rules/pool.json` — the c20_9y row from 2026-12-02.
- `tests/test_conductor.py` — `test_v4_puts_c20_9y_back_in_the_account_from_2_dec`,
  `test_v4_account_takes_c20_9y_trades_offline`.

## 9. The opening-range stop at 10 % (your instruction, 1 December evening)

Changed: `spot_orb45` stops at −10 % of premium, was −20 %. It applies from the next session.

How it would have performed, worked out offline: each recorded opening-range trade is walked over the recorded
option quotes, out at the first second the mid is 10 % under entry, sold at the bid a second later; the account is
then recomputed (`research/winners/orb_stop.py`). No replay.

| | Account, 28 days | Account, 17 live days | Opening-range book alone, 28 days |
|---|---:|---:|---:|
| Stop −20 % | +2,038.4 | +690.8 | +194.4 (22 up, 5 down) |
| Stop −10 % | +1,964.8 | +612.4 | +96.9 (15 up, 12 down) |

On the 28 days the 10 % stop changes 16 opening-range trades: 9 losers are cut from about −20 % to about −10 %
(−181.5 becomes −92.3), and 7 trades that dipped past −10 % and then won become stops (+112.3 becomes −75.6).

One day is more than the whole difference. On 17 November the opening-range trade dipped past −10 % and then made
+17.1 %; stopped, the account's expiry day is +239.7 instead of +349.2. Leaving that day out, the 10 % stop is
ahead by 36 points on the 28 days and by 58 on the live record.

Limits: a trade stopped earlier leaves the book flat earlier, and it might then take a break the other way that it
missed while holding; only a replay shows that. 1 December has no quote arrays yet, so its trade is taken as stopped
at −10.2 %. The reach card is checked for a 20 % stop only, so it now shows this book's card as a guide.

## 10. The leader is ts_c20_9y (your instruction, 1 December evening)

Step 1 of the improvement plan (`research/winners/addbook.py`, no replay) asked two things of the recorded trades.

**Does any other book earn a fourth place in the pool? No.** Each of 118 other books was added as the fourth
book. About 100 lower the account: while the extra book holds the account, c20_9y fires and is missed. Only 3 add
in both halves of the replay days; when each book's trades are dealt to days they did not happen on, 16 pass that
test by luck (4 to 53 in 20 shuffles). The two largest gains are not real: `p05_adaptive` is +406 on the replay but
−108 without the three best days, on about 20 trades a day averaging +0.03 % before charges, with a forecast fitted
on these sessions; `p02_top1` is +431 on the replay and −15 on the live record.

**Is one of c20_9y's exit twins a better leader? One, slightly.** `ts_c20_9y` is c20_9y's entries with two exit
changes: on expiry days it sells at +60 %, on other days a trade that never reached +8 % and sits within 4 % of its
entry after 15 minutes is sold. Of 18 c20-family books in c20_9y's place it is the only one ahead in both halves of
the replay and both halves of the live record.

| | c20_9y leads | ts_c20_9y leads | Change | Days better / worse |
|---|---:|---:|---:|---:|
| Replay, 26 days | +1,933.7 | +2,076.3 | +142.6 | 11 / 3 |
| Replay without its 3 best days | | | +49.9 | |
| Live, the 10 days the twin existed | +673.2 | +713.0 | +39.8 | 3 / 0 |

1 December: +116 instead of +97. Worst day unchanged (−68.5, 23 November). In-sample, about 7 %, and the live
difference rests on three days.

**What is changed.** `conductor.REGIME_V4_LEAD = "ts_c20_9y"`; the 2 December pool row names it; it trades as itself
(no chop sieve, no level-rejection gate), as c20_9y was to. c20_9y keeps running in shadow, so every evening shows
the two side by side. To go back: `REGIME_V4_LEAD = "c20_9y"` and the pool row's book. Tests: 949 pass.
Not checked: no live session has run under it.

## 11. Same side after the leader's losing trade (your instruction, 1 December night)

You asked for loops until something both raises profit and avoids losing trades. Five loops, about 50 rules on the
leader's 157 recorded entries (`research/losers/loop1.py`, `loop2.py`; fastlab, no replay), each fixed before its
result: premium stops 6–20 %, early exits, Nifty-points exits, deeper strikes, trail, clock, take-profits, trade
caps. None makes more money in both halves of the days. One cuts losing trades and holds on data it was never
tuned on, and you said "Apply it live".

**The rule.** After the leader's losing trade, the account does not take the leader's next entry on the same side.
The side is free again once the account has taken a leader trade on the other side. The other side and the two other
books trade on; it is not a pause.

**The earlier year** (14 Nov 2025 to 16 Oct 2026, the trade lists of the 14 November study, filtered in sequence):

| | Without | With | Losing trades |
|---|---:|---:|---:|
| Normal days, 135 (modelled option price) | +249 | +321 | 243 → 199 |
| Expiry days, 48 (real option seconds) | −741 | −31 | 443 → 297 |

Both halves of the year improve in both rows.

**The recorded window, the three-book account through the engine's own rule:**

| | Without | With | Trades | Losing trades | Worst day |
|---|---:|---:|---:|---:|---:|
| Replay, 26 days | +2,076.3 | +2,039.2 | 192 → 163 | 83 → 65 | −68.5 → −22.7 |
| Live, 10 days | +713.0 | +718.5 | 84 → 70 | 36 → 27 | −59.3 → −5.9 |

Day by day it is mixed: 23 November −68 → +23; 9 November +84 → −23; 1 December (live) +116 → +54. In a good
period it costs some profit and trades; in a bad one it saves much more.

**Limits.** The earlier-year test filters recorded trade lists, it is not the engine; normal days there use a
modelled option. Three versions were looked at (after 1, 2, 3 losers); "after 1" is the one that holds. No live
session has run under it.

**What is changed.** `config.REGIME_SAME_SIDE_FROM = "2026-12-02"`; the check is in `conductor.regime_admit`.
Off: set it to `"9999-12-31"`; in a replay, `APEX_VETO_OFF=sameside`. Each refusal is logged as a rule block with
the words "same side after the leader's losing trade".
