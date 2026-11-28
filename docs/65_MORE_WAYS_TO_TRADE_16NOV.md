> 17 November update: see [doc66](66_DOCUMENT_TASK_COMPLETION_17NOV.md) for the failed candidate verdict and completed operational repairs. Historical pending statements below retain their original context.

# 65. More ways to trade, and a check before buying (16 Nov 2026)

Owner, after the 16 Nov session: "You have kept me stuck in these stupid pullback-only trades. Your supposed champion
still took a loss-making trade today without using option greeks or mathematics before entering ... I want a 20-agent
team to individually look into each aspect of this system. I want more and more shadows to become a part of the main
live conductor system ... Each book will work under different weather conditions and will work only when the past data
suggests that they are profitable under a particular scenario ... reduce the number of losses ... apply more books
when the system is idle ... Do not finish before you accomplish the above."

## 1. What happened on 16 Nov

The live account took one trade: a call bought at 10:03:41 for 111.5, stopped out at 10:23:52 for -14.9 %. It then
held nothing for the rest of the session: flat with no trigger for 94 % of the day. All five pool books took that same
trade. In the same engine, on the same day, the stall-exit twin of the same book sold that trade at -3.6 %, and the
opening-range fade made +44 %, the breakout-retest book `spot_dc12_t12` +40 %, `t28_fill` +92 %. Of the 125 books, 92
ended the day above the account.

The owner's complaint is correct in fact. At every trigger the engine records about 470 measurements. The live
account read none of them: it admitted every trigger of one family.

## 2. The sealed test, written down before any result existed (16 Nov, 17:25)

Six recorded sessions had never been run with the current code: 22, 23, 28, 30 Oct and 2, 5 Nov. They were kept away
from the 20 agents and from me. The 13 other sessions (12 replays of the night before and the live record of 16 Nov)
were used to find everything below.

* **What is run:** the real engine, the frozen code of section 4, one run a session. Three accounts trade side by side
  in each run: `conductor` (the new pool), `conductor_m` (the new main family alone, no filler) and `conductor_v1` (the
  account exactly as it traded until 16 Nov).
* **The bar for the whole change:** over the six sessions the new account's sum of day results is higher than the old
  account's, and it is better on at least as many days as it is worse.
* **If the whole change fails and the main family alone passes the same test:** the main-family changes go live; the
  filler stays a shadow.
* **If both fail:** the live pool does not change, and this note says so.
* **No tuning after the look.** Anything changed after a sealed result is seen is marked as not sealed-tested.
* **What six days can and cannot show.** All six are normal days, so nothing about expiry days is tested: rule R-021
  and the filler on expiry days rest on the four expiry days of the discovery set. And six days are a check of
  direction, not proof: a change with no real effect would pass this bar often.

### 2b. The same discipline for the extra fillers and the guards (written 16 Nov, 18:20)

Written while the sealed runs were at about 09:30 of their sessions. None had finished and no result had been read.

The search also produced six more idle-time books and five entry guards (section 5). In-sample none of them can be
told from luck, so none is in the candidate. The six sealed sessions give each one out-of-sample look. Every sealed
run records every book's own trades, so the engine's offline twin can replay the account with each one added.

* **A shadow filler becomes a live filler from 17 Nov** (a tier-2 row behind `lvl_trail_re`, with its own rule and the
  bench) only if all four hold on the six sealed sessions, bench off: the account with it ends higher than the new
  pool alone; it is better on at least twice as many days as it is worse; the account took at least 10 of its trades
  on at least 3 days; and those trades won more often than they lost.
* **A guard becomes a live rule on the main family from 17 Nov** only if all four hold: the account with it ends
  higher; it is better on at least twice as many days as it is worse, and on at least 2 days; it refused at least 6
  trades; and at least three quarters of the refused trades were losers.
* A filler or guard whose scenario does not occur in the six sessions (an expiry-day rule) cannot pass. It stays a
  shadow account and is judged on live days.
* These apply only on top of whatever section 2 lets go live. They do not rescue the candidate.
* Six fillers and five guards are eleven looks. If all eleven were noise, about one would still pass by luck. So a
  pass is a reason to trade it live under the bench and the evening comparison, not proof.

### 2c. Tightened after the red-team agent's answer (written 16 Nov, 19:00, still before any sealed result)

The twentieth agent tested the bars themselves. On data in which nothing has any effect, the bar of section 2 is
passed 42 to 47 % of the time, and 66 % with its fallback. The sealed runs were at about 10:10 of their sessions when
this was written; none had finished and no result had been read.

Section 2 stays as written. It decides what trades from 17 Nov, and a bar is not changed after it is written. What
is added here is what a pass will be called, three further checks, and a brake.

* **"Shown"** only if all of these hold on the six sessions, new account against old: better on at least five of
  the days that differ, and if one is worse its loss is one of the two smallest of the six differences; the
  differences sum to at least +30 points (against live, a replay's difference of two books is off by about 21
  points over six days); still above zero without the best day; worst day no worse than the old account's; at least
  as many trades; share of losing trades not higher. A change with no effect passes this about 4 % of the time.
* **"Direction only, unproven"** if only section 2 is met. It still trades from 17 Nov, and this note and every
  evening's report say unproven.
* **The leader has its own line.** A year of normal days tested on 14 Nov (docs/58) did not favour the stall exit:
  +59 points against +257 for the plain exits. On the 13 discovery sessions it is ahead. So `st15_c20_9y` leads from
  17 Nov only if `conductor_m` (the main family under it) is not behind `conductor_v1` in sum on the six sessions
  and is better on at least as many days as it is worse. If it is behind, the leader stays `c20_9y`, and the rest of
  the candidate is judged with `c20_9y` leading, by the offline twin, on the same bar.
* **The placebo.** On the sealed trades every other shadow book is put in the filler's slot, with no rule. The
  filler counts as a finding only if `lvl_trail_re` behind R-022 lands in the top quarter of those gains. Its rank is
  reported either way.
* **Fillers at the ask and the bid.** In section 2b every line for a filler must also hold when that filler's trades
  are priced at the ask going in and the bid coming out. Last-price fills flatter a book that trades many times a day.
* **The forward brake.** `conductor_v1` keeps trading the old pool beside the live account. After 10 live sessions:
  if the live account is not ahead of it in sum, or is worse on more days than it is better, the pool goes back to
  the old one. The count is printed in every evening's report.
* **What "sealed" means here.** The six sessions are unseen for today's choices: the tiers, the take-over, R-021,
  R-022 and the combination. They are not unseen for two parts. The leader's 15-minute line was picked on 14 Nov on
  a set of sessions that includes them, and the filler was first made champion on 28 Oct on days that include 22 and
  23 Oct.
* **Guard R-027 is withdrawn before the test.** Its item, the regime filter's confidence, depends on the second the
  engine is started; live and replay give the same verdict on only 67 % of trades. Guards R-024, R-028 and R-030 are
  marked "the replay's verdict is not the live verdict": they stay shadow whatever the six sessions say.
  (Wording corrected at 21:40: R-028 and R-030 are filler rules, of `conductor_f1` and `f4`, not guards.)

## 3. What the 20 agents found (13 discovery sessions)

Each agent had one aspect of the system, the 13 sessions, the engine's own offline account as a test bench, and a bar
fixed beforehand. Each was told to find faults in the way the account trades and to test every idea, not argue it.
All 20 answered. Their scripts are in `data/research/16nov/agents/<aspect>/`. I re-ran every proposal that went into
the engine.

### 3.1 The losing entries: no reading at the trigger marks them

| Aspect | Conditions tried | What came out |
|---|---|---|
| Option greeks and pricing, 107 items | about 3,700 | 2 items reach the 5 % level where chance alone gives 5. None of 73 greek vetoes written from theory clears. The textbook filters (expensive theta, rich implied volatility, target too far) would have cost 115 to 493 of the account's 935 points, because expiry days look worst on paper and made +561 of it. The 16 Nov loser was ordinary on every greek. |
| Trend, regime, chop | about 5,900 | 4 single vetoes clear where noise clears 6.9. On 393 earlier trades of the same entry, 23 of 460 conditions reach the 5 % level against 23 by chance. |
| Levels: day extremes, pivots, opening range, strikes | 914 | 16 of 323 single conditions at the 5 % level; chance gives 16. Two "no room to the level" vetoes are kept as guards (section 5). |
| Order flow, open interest, the futures book | 3,334 | 0 of 44 natural "the flow disagrees" checks pass, and 43 of the 44 lower the account. |
| Breadth, heavyweights, sister indices | 575 | The best is matched by 18 % of the same scans run on noise. R-019 and R-020, the family vote frozen on 9 Nov, fail on the five sessions they had not seen: the trades R-019 refuses there made +42 %. |
| Volatility: VIX, straddle, realised and implied | 2,125 | 16 conditions meet the bar; the same search on shuffled results gives 17.4. |
| Clock, calendar, the sequence of trades in the day | 2,568 | 15 of 294 conditions stated beforehand pass; chance gives 14.7. Every day stop loses: "no entry after two losses" costs 589 points, because the 55 trades after a second loss made +346 %. |
| Exits on the losers | 190 | No protective exit pays. Break-even locks, tighter stops and give-back trails cost the winners 2 to 7 times what they save on the losers. |
| Exits on the winners | about 390 | No condition at the trigger picks the better exit (0 of 240). The exit should follow the kind of day. |

About 19,700 yes/no conditions in all. The red-team agent then ran the whole single-item search (13,273 conditions)
132 times on photographs dealt at random among the same day's triggers, so that no item knew anything. That search
on nothing still found a median of 87 conditions passing every line of the bar, and a best veto worth +281 points.
The real data gave 54 and +259. No leak from after the trigger was found in the photograph.

The owner asked for greeks and mathematics before the entry. Both are now worked out and checkable at the account:
the delta line, the index move the option needs for +10 %, the room to the day's extreme and to the next pivot in
units of that move, and any register rule on any photograph item. What the data does not give is a reading that
separates this family's winners from its losers. Saying otherwise would be fitting noise, and a noise veto costs
about 150 points when it stops working. Four of the five conditions that looked best run as guard accounts
(section 5). The fifth was withdrawn: its item does not read the same live as in a replay.

### 3.2 What did hold up, and went into the candidate

| Finding | Evidence | Found by |
|---|---|---|
| The pool cancelled its own leader's vetoes. The four sibling books carry the leader's entry without its checks, fire on the same second, and the account copied them. | Expiry days: 11 such trades, 8 losers, -109.6 %. Normal days: 7 trades, 5 winners, +41 %. So the siblings stay on normal days only (R-021). | three agents independently |
| The 15-minute stall exit should own the family's trades on normal days. | On these 13 sessions: better on 5 days, worse on 0; the 16 Nov trade ends -3.6 % instead of -14.9 %. Against it: a year of normal days tested on 14 Nov gave the stall exit +59 points and the plain exits +257. So the leader has its own line in the sealed test (section 2c). | two agents; the red-team agent against |
| An added book costs through the main family's trades it shuts out, not through its own. | `lvl_trail_re` blind: its 56 trades make +274 %, and the 11 family trades they block were worth +191 %. Pool order changes nothing: there is not one same-second tie between families in 13 sessions. | four agents |
| So a filler must hand the account back (the take-over). | Across the 21 books of the filler's family the account is better with the take-over in 21 of 21. But it is 8 events: better on 4 days, worse on 3, and two large trades carry the sum. For a momentum filler it is not free: it sells the filler's winners. | three agents, on separate simulators |
| Of 111 books tried as idle-time fillers only one family pays. | The older spot family (`lvl_trail_re`, the t28 books): pullback on normal days, breakout retest on expiry days, and only with the futures on the trade's side of VWAP (R-022). With every other shadow book in the same slot, the median book adds +2.8 and this one +395; the twelve best are all of this family. | three agents |

Two honest points. The filler that survives is the older pullback and retest family, not a new style. And the
account's idle minutes are poor minutes: buying with the day at a random idle minute made +0.28 % a trade, against
+3.48 % at a random minute in which the main family was already in a trade. More books in idle time is a small
prize. The new styles were all tested (3.3). None is good enough in-sample to go into the live account unseen.

### 3.3 Every other way of trading, tried as a filler

Old pool = the account until 16 Nov (+935.5 %). New pool = the candidate (+1,509.7 %).

| Book and scenario | Against the old pool | On top of the new pool | Why it is not in the candidate |
|---|---|---|---|
| Quiet breakout retest in the contract's last two sessions (`spot_dc12_t12`) | +116.5 | +88.9, better 5, worse 2 | 39 trades, 18 winners; +40.7 at the ask and the bid |
| Opening-range fade when the account has been idle 30 minutes (`orbfade`) | +61.6 | +50.8 | two trades; two years of history say this fade pays only for breaks after 10:45, which the book does not trade |
| The filler's sister with a normal-day retest (`t28_fill`) | +374 | +100.0, better 4, worse 5 | a coin on days |
| 30-second fade while range mode is on (`n02_ctl_mr`) | +476.5 | +259.0, better 7, worse 3 | +212 of it is one day; 472 earlier sessions do not confirm it; 22 trades a day; +172 at the ask and the bid |
| Forecast edge in its top 1 % (`p02_top1`) | +131.3 | +217.9, better 5, worse 2 | 73 of its 96 trades sit on three expiry days |
| Relaxation fade after 13:30 (`n02_relax`) | +103.0 | +146.7, better 8, worse 3 | the book as a whole loses; a clock cut rescues it |
| Thrust books when the account has been idle 60 minutes | +212.6 | -14.5 | 5 trades; failed their first forward day |
| Spot pullback 10:15 to 13:30 (`spot_pb45`) | +310.2 | -15.7 | its own trades are not different from zero |
| Fades without a condition (`fade20`, `fade60`, `fade_switch`) | -2 to -780 | not run | lose with or without a condition |
| Second-generation books, 33 of them, 28 scenarios each | 11 of 587 cells look good where chance gives 29 | not run | |

New entries written by the agents tonight, on the 12 sessions the fast simulator holds:

| New entry | Its own trades | Beside the old pool | Verdict |
|---|---|---|---|
| A tight 15-minute box broken in the day's direction (`sq_expand`) | 26 trades, 12 winners, +216.5 %, +51.3 without its best day | +51.8, better 4, worse 6; as a filler with take-over -21.4 | no better than a random minute bought with the day (p 0.10); a shadow book |
| Failed break of the day's high or low, normal days (`rev_fbreak`) | 6 trades on 4 days, 4 winners, +41.0 %; +1.98 % a trade on 444 events in 365 older sessions | +93.5, better 3, worse 0 | six trades; a shadow book |
| A new 10-minute high or low only while the option is cheap against the movement delivered (`ch_break`: gamma rent of 1 or more) | 48 trades, 21 winners, +232.1 %, +161.3 without its best day; the same trigger without the gate +0.6 % a trade against +5.7 % with it | -28.5: its winners are moves the main family is already riding | the one entry gated by option mathematics that holds on its own. Ported, but NOT switched on: its independent check failed (its data-gap guard does not work on the engine's price feed, and it is slow at 0.4 ms a second). To repair, then shadow. |
| Three other reversal entries, four other volatility entries, four other trend entries | lose, or lose without their best day | negative | dropped |

Also tried on the candidate's own filler and dropped: a clock window (two agents found 10:15 or 11:00 to 13:30
against the old pool; on the new pool those windows are 52 and 35 points below no window, because the take-over
already solves the afternoon), and "no entry after a one-way five-minute run" (+23 at one cut-off, negative at its
neighbours).

### 3.4 "Each book only where its past record is good": tested as the owner wrote it

Three agents and I built it literally: score every book in every scenario on earlier days only, admit it where the
record is good.

| Version | Result |
|---|---|
| 25 books, expiry or not by time of day, at least 5 earlier trades on 3 days with a positive record | +941.5 % against +935.5 %: better on 3 days, worse on 4; 269 added trades, 137 more losers |
| 33 books, 28 scenarios, strict record rule, nine test sessions | -209.3 % against the account's +72.7 %; 573 added trades |
| Same, loose rule | -102.1 % |
| Whole-book record, no scenario | -17.8 %; it switched the random-entry control book on on 7 of 9 days |
| The main family held to the same test | -748.8 % |
| One filler a day chosen by its record on the same kind of day, with take-over | +216.0, better on 7 days, worse on 0; but a random eligible filler gives +167.8 |

The reason is measurable. Across 440 scenario cells the first seven sessions' result correlates +0.10 with the last
six. A book's whole record ranks its next day at +0.03, and at -0.35, -0.73 and -0.62 on the last three sessions.
With 13 sessions a past record cannot tell a scenario from luck when there are hundreds to choose from. The useful
half of the idea is the refusal: through the selector the ten control books cost 17 points instead of 1,147.

What is built is that half, in the form the data can carry (section 4): few fillers, each admitted on research with
one stated rule, and **the bench**, which reads each filler's own trades inside the scenario of its rule and takes it
out while that record is negative.

### 3.5 Faults found in how results are read, and in the data

| Fault | What it means |
|---|---|
| Shadow books are filled at the last traded price. | For busy books this changes the answer: `n02_ctl_mr` +175 % becomes +44 % at the ask and the bid, and -201 % with charges of 0.25 % a trade as well. The live family barely moves (+677 to +663). A day's ranking of shadows flatters the busy ones. The evening table now has an ask-and-bid column for every shadow. |
| A random-entry control book made +48 % as an account. | More than most of the second-generation books it is a control for. "106 of 125 books ended above zero" is not evidence of anything. |
| A replay's trade list is not the live trade list. | On 11 to 13 Nov a book's day differs by 5.6 points between live and replay (median 1.1), and the sign of the day on 16 % of book-days. The difference of two books is off by 8.5 points a day. |
| 158 of the 474 photograph items should not carry a rule. | Day labels (13 data points), items that are not the same live as in a replay (the regime label, the regime filter's confidence, range mode, the one-minute volatility ratio), counts over other books, and items that describe the machine. The list is `data/research/16nov/agents/a20_redteam/throw_out_list.csv`. Guard R-027 used one and was withdrawn. |
| 8 of the 21 first-build grid books are exact copies of another book. | They cost step time and inflate counts. Not removed yet. |
| Five t28 shadows buy below 0.52 delta on normal days. | Against the owner's rule. The account now refuses any option under 0.52 delta whatever book brings it. |
| The expiry-switch shadow account was seeded with research numbers the engine does not reproduce. | Its file said the pool lost 169 % over the last six expiry days; the engine's own replays say +474 %. Fixed on 16 Nov: its mode for 17 Nov now reads "pool". |
| The previous-day levels file had no row for 9 Nov. | On 11 Nov every reader was given 6 Nov's high, low and close as yesterday's. Restored from the engine's own replay of 9 Nov. The row for 16 Nov, which 17 Nov reads, was present. |
| The bar I gave the agents is passed by chance about one time in eight. | 12 % of random book-in-a-scenario picks pass it, with or without information in the scenario. This is why nothing went live on that bar alone. |

## 4. The candidate, frozen for the sealed test

| Part | What it is | Evidence on the 13 discovery sessions |
|---|---|---|
| The leader | `st15_c20_9y`: the live family's entry, with the 15-minute stall exit on normal days | leading the pool: better on 5 days, worse on 0; 16 Nov's trade -3.6 % instead of -14.9 %. Subject to its own line in section 2c. |
| Rule R-021 | the four sibling books trade on normal days only | on expiry days they re-took the trades the leader's own veto had refused: 11 trades, 8 losers, -109.6 % |
| The filler | `lvl_trail_re`, the champion of 28 Oct, as tier 2: it trades only while the main family is silent | see the next row |
| Rule R-022 | the filler enters only with the futures on the trade's side of VWAP | its own trades: 63 on that side, mean +5.0 %, 57 % winners, on all 13 days; 37 on the other side, mean +0.7 % |
| Take-over | a main-family trigger sells the filler's trade and takes the account | 8 take-overs; without them the account is +1,354.5 instead of +1,509.7 |
| The account's delta rule | no option under 0.52 delta, whatever book brings it | the owner's standing rule; some older books aim at 0.46 |
| The bench | a filler trades a kind of day (expiry, normal) only while its own trades inside its rule's scenario, on its last 4 expiry or 8 normal sessions, are positive, also without the best one. Under 5 such trades there is no verdict and it stays in. | does not change the candidate on the 13 sessions: `lvl_trail_re` is in on both kinds of day throughout |

Together, by the engine's own offline twin: **+1,509.7 % against +935.5 %**, better on 12 of 13 days and worse on 1
(27 Oct, +475 against +532); +1,035 against +404 without the best day; worst day -21.3 against -36.3; 126 trades
against 103; 75 winners and 50 losers against 54 and 49. The main family alone: +1,114.4 %. With the filler's
trades priced at the ask and the bid: +1,486.0 %.

By kind of day: on the 9 normal days +550.5 against +374.8, better on all 9. On the 4 expiry days +959.3 against
+560.7, better on 3. So 69 % of the gain sits on expiry days, which the sealed test cannot see, and 73 % on two
days (19 Oct +259, 9 Nov +160).

The same result comes out with `t28_dur20` or `t28_gap` in the filler's place, so it does not rest on the choice of
variant. Two agents rebuilt the filler and the take-over on their own simulators and got the same accounts.
Every number in this section is in-sample.

## 5. What runs beside the live account from 17 Nov

Shadow accounts trade the same market with the same rupees on paper. Each evening's report shows each one against
the live account, at the last price and at the ask and the bid.

| Account | What it is | In-sample, against the new pool |
|---|---|---|
| `conductor_v1` | the account exactly as it traded until 16 Nov. It is also the yardstick of the forward brake (section 2c). | -574.2 |
| `conductor_m` | the new main family alone, no filler | -395.3 |
| `conductor_alt` | the new pool under the other leader: the plain exits if the stall exit is live, the stall exit if the plain exits are | about -56 with the plain exits leading |
| `conductor_ts` | the new pool led by `ts_c20_9y`, which also takes profit at +60 % on expiry days | about +115, from three expiry days. Two agents wanted it as the live leader. It is not: the take-profit was fitted on the four recorded expiry days, has no forward day, and gives up the largest winners by construction. 17 Nov is an expiry day, so this account gives its first forward reading. |
| `conductor_f1` to `f6` | the new pool plus one more filler each: quiet retest near expiry (R-028), opening-range fade when idle (R-029), `t28_fill` on the VWAP side (R-022), fade in range mode (R-030), forecast top 1 %, relaxation fade after 13:30 (R-031) | +88.9, +50.8, +100.0, +259.0, +217.9, +146.7 (with the bench on: +78.2, +1.9, +100.0, +257.2, +204.9, +40.6) |
| `conductor_f7`, `f8` | the new pool plus one of the two new entry books as a filler: `sq_expand`, `rev_fbreak` | no engine record yet: they first trade on 17 Nov (`rev_fbreak` on 18 Nov, it stays flat on expiry days) |
| `conductor_g1` to `g4` | the new pool with one more entry check on the main family: room to the nearest level on normal days (R-023), room to the day's extreme (R-024), no put after VIX fell (R-025), the premium has been quiet (R-026) | +3.6, +195.7, +272.8, +77.8. A fifth, R-027, was withdrawn (section 2c). |
| the seven older shadow accounts | from 17 Nov their own extra books are fillers like the live one: they trade while the account is flat and hand over to the main family. `conductor_rt` keeps its meaning (the rent-trail book first on a tie) on normal days. | |

The eight filler accounts and the four guard accounts each go live by one dated row in `apex/rules/pool.json`. The
leader accounts need the leader's row replaced. The older policy accounts are code. In all: one live account, 23
shadow accounts, and two new shadow entry books.

## 6. The sealed test: result

Still running at the time of writing (16 Nov, 21:40). This section is written when all six sessions have finished.

## 7. How the live account decides, from 17 Nov

The account looks at itself first, then at the trigger.

| The account is | A pool book fires | What happens |
|---|---|---|
| holding a main-family trade | any | logged as missed (occupied). The trigger's own checks are not run. |
| holding a filler's trade | a main-family book, and the trigger passes checks 1 to 3 below | the filler's trade is sold at the option's bid, if the quote is fresh, and the main-family trigger takes the account in the same step (take-over) |
| holding a filler's trade | anything else | logged as missed (occupied) |
| waiting for a filler's entry to fill | a main-family book, and the trigger passes checks 1 to 3 | nothing was bought, so the filler's claim is dropped and the main-family trigger takes the account (hand-over) |
| waiting for a main-family entry to fill | any | logged as missed (pending) |
| flat | one or more | each trigger is checked; the first that passes takes the account, main family before fillers |

The checks on a trigger, each a yes or a no, in this order:

1. Is the option at 0.52 delta or more? If not, refused.
2. Is the book a filler? Then: is it on the bench for today's kind of day? If so, refused.
3. Does the trigger's photograph pass the book's own rule, and every live guard for its tier? If not, refused, and
   the log says which check and with what value. A rule that cannot be evaluated refuses its own book and says so.

The engine's first log lines of the day print the pool with tiers, the live guards, and each filler's bench verdict
for both kinds of day. Every refusal of a trigger that was checked is in `data/paper/conductor_<day>.jsonl` with its
reason. A trigger that arrived while the account was occupied is logged as missed, not as refused, so the evening's
"occupied" count includes some triggers a check would have refused anyway.

## 8. What each evening's report shows, and how a shadow goes live

* "Where the account's day went": minutes holding, waiting, flat; triggers taken, filled, refused (by kind: a rule,
  the bench, the delta line), missed while occupied; filler trades taken over; filler entries handed over before
  they filled; and take-overs after which the main family's entry did not open.
* "The bench": for each filler, live or shadow, and each kind of day, whether it may trade tomorrow and on what
  record.
* "The brake": the live account against the old pool, day by day, and the count toward ten sessions.
* The live account beside the shadow accounts and shadow books: day result, trades, winners, and the same total at
  the ask and the bid.

To make a shadow filler live: add one row to `entries` in `apex/rules/pool.json` with the book, its rule,
`"standing": "low"`, `"tier": 2` and a `from` date. To make a guard live: add one row to `guards` with the rule id,
`"tier": 1` and a `from` date. To take either out: add a row for the same pair with a `to` date. Rows are never
edited. `py -3.13 run_apex.py live` refuses to start on a pool file that names an unknown book, a rule that a
machine cannot check, a withdrawn rule, or a figure that is not a number. `replay` and `sim` do not run that check.

## 9. Limits, said plainly

* Thirteen sessions found everything, and they are the pullback pattern's best quarter of the last seventeen. The
  six sealed sessions are a check of direction, and they are replays: against live, a replay's difference of two
  books is off by about 8.5 points a day. From 17 Nov there is no untouched tape left. The next evidence is live
  days, and the brake of section 2c reads them.
* No sealed session is an expiry day, and 17 Nov is one. On expiry days the change rests on four in-sample days:
  better on three, worse on one (27 Oct, +475 against +532, where the filler's early small losses were multiplied by
  the main family's day).
* The filler is the older pullback and retest family, not a new style. The new styles run as shadow books and
  shadow accounts.
* The take-over is eight events in thirteen sessions. It sells at the bid and the next buy pays a second spread.
  The sale happens at the trigger, before the main family's entry has filled, and so does a hand-over. If that
  entry then fails to open, the account is flat and cannot rejoin the filler's trade. In the replays every one of 102 taken triggers filled, but a
  replay has no late engine look and no data gap between trigger and fill. Live, 11 of 11 chosen entries filled on
  the four normal days; on 9 Nov, 36 of 48 lapsed under the old fill rule, each with the engine's look 3.0 to 7.4
  seconds late, which the late-look rule of 15 Nov now covers. The evening report counts this case. The offline twin
  does not model it.
* When the filler and the main family want the same contract, the take-over still sells it and buys it back a
  second later. Not fixed.
* With no futures and no index price (a feed restart), the account leaves a trade copied from a book that is not
  stepped in that state, such as the live filler, at the option's bid as soon as that option has a fresh quote. With
  no quote on the option it waits.
* No entry check on greeks, levels, flow, breadth, volatility, clock or trend can be told from luck on this data.
  Four run as guard accounts. A guard that goes live by section 2b is still a bet: in-sample each of the five was
  within what a search on nothing finds.
* Paper fills are at the last traded price. For a book that trades 20 times a day this overstates the result. The
  evening table's last column gives every shadow at the ask and the bid; read that one for such a book.
* `conductor_rt` equals the live account on every expiry day, because R-021 keeps its book out there.
* The offline twin prices a take-over only when it is given the option's price at that second, and applies the bench
  only when asked. Its own command line does neither and says so in its report.
* Still open from the agents: eight duplicate grid books cost step time and are not removed; R-019 and R-020 failed
  on their forward days and remain registered as shadow rules only; 158 photograph items are on the red-team agent's
  throw-out list and nothing in the engine yet refuses a rule on one of them.

## 10. Files

| File | What changed |
|---|---|
| `apex/engine/conductor.py` | tiers, take-over, hand-over, live guards, the delta line, account-day items, the bench, the shadow accounts, one log append a step |
| `apex/engine/rules.py` | rules made of several yes/no checks; worked-out photograph items; a register that cannot be read never stops a step |
| `apex/conductor/account_sim.py` | the offline twin follows the engine: tiers, take-over, hand-over, guards, the delta line, account items, the bench |
| `apex/engine/learning.py`, `apex/conductor/funnel.py` | the evening's bench record, the brake, the ask-and-bid column, the new funnel rows |
| `apex/engine_main.py` | the day's first log lines; the no-price log line |
| `apex/engine/council/c20_9y_ts.py`, `sq_expand.py`, `rev_fbreak.py` | the combined-exit book and two new entry styles (shadow books) |
| `apex/rules/pool.json`, `register.json`, `bench_seed.json` | the pool from 17 Nov; rules R-021 to R-031; the bench's starting record |
| `apex/config.py` | the books and accounts registered on 16 Nov |
| `tests/test_doc65_16nov.py`, `tests/test_twin_fuzz_16nov.py`, `tests/fuzz_twin.py` | the tests of all of the above; the randomized engine-against-twin comparison |

## 11. Two independent reviews of the code, the same evening

Before any of this trades, five reviewers read the day's changes, each from one angle, and every serious finding
went to a separate verifier whose job was to refute it. Then three more reviewers did the same to my fixes. One of
them played 4,000 made-up days through the engine and the offline twin and compared the two accounts trade for
trade: 21,152 account trades, 1,437 take-overs, 1,027 hand-overs. In every difference it found the engine was the
side doing what was intended. After the twin's last two fixes the two agree on all 2,000 days I re-ran, and that
comparison is now a test. Nothing in either review was rated critical: no wrong trade, no crash, no stall in the
live account's own path. What they found and what was done:

| Found | Could it touch the live account on 17 Nov | Done |
|---|---|---|
| Each log row of each account was its own file open: about 100 opens on the second a family trigger fires | yes: a later look for the fill | one append a step for each account |
| A main-family trigger that fired while a filler's entry was waiting to fill, or on its fill step, was dropped for good | yes, with low probability | the hand-over (section 7) |
| With no futures and no index price a filler's trade had no stop, no clock and no forced flat | yes, in a feed restart | the account leaves such a trade at the option's quote (section 9) |
| The take-over sells before the main family's entry has filled | yes, with low probability and bounded harm | not changed tonight on a verifier's advice; counted every evening; fix after 17 Nov |
| An unreadable rule register raised out of the step: every account lost the trigger, the rule-free leader too | only if the file is edited during the session | the last good copy stays in force; the account's log says so; the read is tried again |
| The take-over checked its trigger before the sale and again after it; a rule on the account's own day could say yes, then no | no (shadow account `conductor_wp60`) | the trigger is checked once, before the sale, in the engine and in the twin |
| The older shadow accounts' extra books read as main family: they took the account from the filler, and the engine and the twin ordered a tie differently | no | they are fillers now, outside the bench; the twin takes ties in the engine's list order |
| `conductor_rt` had become a copy of the live account | no | it matches its book's row whatever its rule |
| The take-over sold at a print up to five seconds old | yes, flattering | it sells at the bid |
| The twin took the account over in two states where the engine does not | no | the twin follows the engine in both |
| A pool row with a figure that is not a number passed the start-up check and then stopped the day from starting | only after a hand edit | the start-up check names it; the sort tolerates it |
| A rule check that raises aborted the step, after a take-over's sale leaving the account flat with no owner | not with the shipped register | such a rule refuses its own book and the step goes on |
| My no-price fix also sold trades of books that keep their own stop in that state | no (shadow accounts) | only trades of books that are not stepped there |
| My fix put the older shadow accounts' books under the bench, and then took the shadow fillers out of it | no | both corrected; a test holds each |
| The twin took a book's re-fire on its own exit second, and took the account over on the second a filler's exit was requested | no (research only) | fixed in the twin; the randomized comparison holds it |
| A hand-over after which the main family's entry does not open leaves the account flat | yes, with low probability | counted every evening, like the same case after a take-over |
| A third new entry book (`ch_break`) passed the trade-for-trade comparison but failed its engine check | no | not switched on |
| 17 mismatches between this note and its sources, one of them wrong | | corrected in this version |
