# 195  |  What happens after we buy, and what a level can actually tell us

**ApexOptions • 25 December 2026 • Extended evidence and engineering handover**

[Open the searchable 334-trade review](195M_SEARCHABLE_TRADE_REVIEW_25DEC.html) · [Day results](195I_DAY_RESULTS_25DEC.csv) · [Account rows](195G_ACCOUNT_FILLS_25DEC.csv) · [Whole-quantity checkpoints](195L_SIZE_CHECKPOINTS_25DEC.csv) · [Calculation notes and reproducibility](195N_CALCULATIONS_25DEC.md)

## Decision in one page

Doc 194 analysed detailed intratrade observations for eight trades. Its wider counts relied mainly on saved endpoint and excursion fields. That left most of the question about the path between purchase and sale unanswered. This review joins archived one-second bid and ask observations to **every closed paper-book record** over 46 dates with trades, 19 October to 24 December 2026. It also tests 40 dates of frozen premium levels. No strategy replay, trading service, live configuration change, deployment or order was involved.

1. **Going red immediately tells us very little.** In the screened account sample, the first modelled exit was negative in 88 of 108 wins (81.5%) and 143 of 174 losses (82.2%). The initial mark includes spread and fees. The median first mark was about −0.44% for winners and −0.40% for losers. An early red number is almost useless in isolation.
2. **Persistently weak bids carry more information, but the payout matters.** Among 80 trades still negative around one minute on quotes displaying the full quantity, 64 closed at a loss. Nevertheless, actual recorded exits on these 80 were approximately ₹47,456 better in aggregate than those one-minute marks. A few large recoveries mattered more than a high frequency of losses. We cannot award a profit to an early-exit rule based on its hit rate.
3. **A missed profitable exit and a bad purchase are different.** Of 174 screened losses, 33 never had a positive modelled top-bid sale, 84 showed a small positive opportunity but a bid peak under +5%, and 57 reached a bid at least 5% over purchase. Even after asking for the full quantity at the best bid, 50 of these losses still had a +5% gross opportunity. A visible quote can vanish before an order executes.
4. **Buying cheaper would usually have reduced a loss, rarely erased it.** Of 172 screened losses with a qualifying displayed ask for the whole position in the first minute or before exit, 155 offered a lower price. Only 24 reached the arithmetic discount needed to offset the loss at unchanged size, fees and sale. Remaining losses need another explanation.
5. **There are two types of profit giveback.** Twenty-nine sessions got above zero on closed results. Twelve of those finished at or below zero. This is account-level giveback after previous trades closed. Within a position, a shrinking bid can instead erase an unrealised gain. These are different events with different clocks.
6. **The LIVE support/resistance score is barely using its nominal budget.** Over 8,140 unpaused held publications on 23–24 December, only 253 contributed at least one point in absolute value out of a possible 15, and none reached three. Only six held breakdowns contained a simultaneous tested futures support and resistance. Neither a 30-second nor five-minute change of balance was recorded. The requested comparison is practically absent.
7. **The strongest measurable upgrade is to separate arrival, defence and trade economics.** A model trained before December identified which levels were likely to be reached, with measurable improvement over a simpler distance benchmark on each of 18 December dates. It failed to improve the forecast that a reached level would hold. At contact, location within the zone supplied most of the predictive information. Extra queue and price variables did not show dependable additional skill. The proposed display must make this distinction explicit.

There is no claim of a profitable replacement strategy. These are descriptive outcomes from changing paper policies and an offline prediction experiment. No historical orders were regenerated. Existing all-in sizing, the owner's time constraints, champion and shadow routing remain intact.

## 1. Exactly what was analysed

| Evidence | Dates and observations | Appropriate use |
|---|---|---|
| Dated paper ledgers | 48 files, of which 46 contain trades. 51,122 closes across 170 named books. | Book histories. Aliases and competing policies make these dependent records. |
| The live account's own trades | 334 closes on 46 dates. The engine's event log, `data/paper/events_<day>.jsonl`, names the account on every date and prints each sale with the capital after it. All 334 agree with it. 318 are also in the daily export, which was not written on 2 and 9 November. | The account's record. Never count a second book just because its trade is identical. |
| Existing archive `research/books25dec/px/*.npz` | 46 contract-by-second tables. 50,993 book rows have a usable quote within the holding interval. 123 had no complete intervening second and six had no qualifying quote. All 334 selected trades have observations. | Quote path and size sensitivity, independently calculated from static arrays. The prices are neither tick-by-tick executions nor full depth. |
| Frozen option level records | 48,993 book rows include `sr_in`. 228 of the 334 account rows do. Historical option study covers 28 October–24 December, 40 dates. | Test barriers known at entry and the subsequent quote response. |
| Explicit option break logs | 65,732 original events across 40 dates, before quality and spacing filters. | Distinguish crossing a line from profitable continuation. |
| LIVE observer | Only two complete JSONL date files, 23 and 24 December, 45,919 records. | Test the newer dashboard's actual score availability separately. No invented older LIVE readings. |

**Two missing exports, settled by the engine's own event log.** On 2 November `events_2026-11-02.jsonl` says `champion c20_9x` at 08:23:11 and prints four sales ending at ₹143,183. c20_9v and RAW made the same four trades for the same money. On 9 November `events_2026-11-09.jsonl` says `champion conductor` at 08:45:05 and, like the account's journal `conductor_2026-11-09.jsonl`, shows twelve sales ending at ₹159,664. Ten other books share eleven of those twelve purchases but end the day between +₹30,543.50 and +₹107,188.25 before charges, so a near match would have given a wrong figure. These 16 rows are recorded account trades, not inferences. The export is written by the close, and on both days the engine was stopped before it.

**One row was not bought by the account of that moment.** On 29 October the account was t28_cheap until 11:40:20 and t28_gap after it. t28_gap had bought at 10:58:29 (+₹5,986.39), so the account took over an open trade.

Three other open book snapshots on 2 November still have no imputed sale. The 9 November file was last saved at 14:43, so other books' later closes that day are missing. The 17–18 October exports were empty. 20 October was an exchange holiday.

**Price and fee basis.** For the older 326 trades, I kept the recorded units, entry and sale, subtracting the current file's dated illustrative charges separately on each leg. For the eight dated 23–24 December I retained the paper account's own net and fills. These fills are the engine's estimate from the order book on screen, not orders: the purchases were booked about ₹4,500 to ₹5,000 below the offer of the next second or two and the sales ₹800 to ₹1,300 below the next bid, so their ₹23,714 is about ₹3,200 to ₹4,200 too kind. The fee proxy is 1.18 × (₹20 × slices + 0.0003563 × leg value) plus 0.00003 × value on buys or 0.0015 × value on sales, with dated lot-aligned slices from `apex/config.py:49–64` and `apex/engine/summit_entry.py:33–36`. Earlier lot counts are held fixed. I did not recalculate capital, subsequent lots, missing fills or the entry sequence. The older estimate is **not** a broker statement or a historically corrected equity curve. Nine previously nonnegative outcomes become negative under this convention. The last traded price is not a price anyone was offered. At the recorded ask and bid of the same moments, with the same units and charges (`truefill.after_costs`), the 334 trades add up to +₹91,531.18 and the 318 exported ones to +₹1,907.20.

| Cohort | Count | Positive / negative | Sum on the stated basis |
|---|---:|---:|---:|
| Exported rows only | 318 | 119 / 199 | +₹43,087.80 |
| 2 and 9 November, no export written | 16 | 9 / 7 | +₹98,262.75 |
| All 46 dates | 334 | 128 / 206 | +₹141,350.55 |
| October | 116 | 39 / 77 | −₹32,918.23 |
| November | 122 | 47 / 75 | +₹264,541.74 |
| December through 24th | 96 | 42 / 54 | −₹90,272.95 |

Only 17 of the 46 days were positive on that convention. For exports alone, 15 of 44 were positive. One day, 17 November (+₹276,566), is 196 % of the sum, and the other 45 days lost ₹135,216. Every day starts again with ₹1 lakh. The same ₹1 lakh carried from day to day would have shrunk to between ₹2,000 and ₹4,000, depending on the price used. **Do not quote the sum without the losing days (29 of 46, or 30 at the prices on offer), that one day and the carried-forward figure.** The same-day arithmetic is rounded in the daily file. There are a few paise of differences if rounded daily numbers are summed. The operating policy changed materially, including the move to a two-book conductor effective 24 December by default. Neither older gains nor losses are a historical test of today's pair: 39 of the 334 trades came from its two books, the first on 26 November.

### Quote reliability

The quote archive's builder, `research/books25dec/px_extract.py`, stores the last value in a second and can carry fields forward. I required a packet-age field of zero, positive sizes, both prices finite, 0 < bid ≤ ask and ask no more than 1.05 times bid. Even packet age zero cannot prove every field was updated simultaneously. Only seconds strictly between the entry and exit seconds were used. A mark is timed at the end of its one-second bucket. Twenty older selected trades lack an explicit sale epoch, so their end time uses buy epoch plus saved holding duration. The file marks that choice.

A stricter subset requires no recorded gap, same-second archived last print within 1% of price paid, at least 80% eligible interior seconds, no gap over 10 seconds and first eligible observation by five seconds. This is a retrospective data check, not a decision rule. **282 passed.** Thirty-six of the 52 flagged cases had a price alignment issue. Others had gap issues, with overlap. The 09:33 winner on 23 December misses this screen at 1.0784%. The separate observer evidence in Doc 194 remains useful for that trade. A mismatch may reflect different clocks or price bases. The first 19 October record showed an especially large discrepancy of 17.78%. Do not silently fit a trading rule to these records.

A basic mark prices all units at the archived top bid and deducts charges. A stricter mark requires enough displayed units there. Neither is an executed sale or proof of queue priority. The clock, spread, available quantity and stale fields are uncertainty sources. The more detailed two-day depth observations in Doc 194 and one-second quote marks here should not be spliced into one performance series.

## 2. Why a trade goes negative and why some stay negative

| Screened account cohort | Oct | Nov | Dec | Total |
|---|---:|---:|---:|---:|
| Usable trades | 100 | 105 | 77 | 282 |
| Winners / losers | 33 / 67 | 41 / 64 | 34 / 43 | 108 / 174 |
| First mark red, both outcomes | 79 | 85 | 67 | 231 |
| Winners whose first mark was red | 24 | 34 | 30 | 88 |
| Losses with no positive top-bid net sampled | 17 | 5 | 11 | 33 |
| Losses after ≥5% gross bid high | 13 | 32 | 12 | 57 |
| Of those, ≥10% | 3 | 17 | 4 | 24 |
| Winners that went at least 5% below paid on bid | 2 | 17 | 14 | 33 |

**Friction at entry.** The crossing cost is approximately Q times (paid − current bid), before fees, depth walk and subsequent price movement. Of 334 records, 260 first marks were negative before applying our path-quality exclusions. For the screened group, the first red mark by itself barely discriminates. In the 194 cases where displayed size covered Q within five seconds, 51/72 winners and 103/122 losses had a negative first sized mark. This more selective comparison differs from the unrestricted one and deserves separate tracking.

**Failure to attract a bid.** In 33 screened losses no sampled bid covered cost. In another 84 the positive opportunity never reached a gross bid high of 5%. Check lost momentum, adverse volatility movement and dependence on one print. A small observed profitable point in a wide spread is very different from a stable two-sided market. Among all 174 screened losses, a positive sized mark was seen in 130. The remaining 44 include genuine weakness and unknown size availability.

**Failure after evidence of movement.** In 57 losses a bid reached at least +5%, including 24 reaching +10%. Of 18 screened closes carrying `BE_LOCK`, seven lost and all seven had a bid high at least 5% above purchase. For instance, on 17 November at 10:17:29, a 25350 call was recorded at ₹84.80. A size-qualified mark reached about +₹25,414, then the recorded sale was ₹84.50, or approximately −₹860 after fees. Investigate whether a lock is armed on the source premium, a full bid, a net account mark or a return to the source entry. A nominal break-even level may fail after spreads, charges and decision-to-sale movement. These older council results do not demonstrate a defect in the current pair's exit controller.

**The trade can start poorly and still be worth keeping.** For positions still open at the checkpoint, I used the last qualifying mark no more than three seconds before it. Trades sold earlier leave the denominator. A negative one-minute observation is associated with an adverse close. That fact alone cannot value an exit.

| Checkpoint | Negative top-bid estimate, winners / total | Nonnegative, winners / total |
|---|---:|---:|
| 5 s | 61 / 199 | 47 / 82 |
| 15 s | 57 / 182 | 51 / 98 |
| 30 s | 46 / 152 | 59 / 116 |
| 60 s | 31 / 135 | 72 / 117 |
| 120 s | 27 / 98 | 69 / 114 |
| 300 s | 17 / 65 | 56 / 85 |
| 600 s | 11 / 38 | 38 / 58 |

At one minute 25 losses and five wins had already closed. All other 252 screened positions had a qualifying top mark. Only **151** had a recent displayed bid for all units. The one-minute comparison is worse for weak trades even when checking size, but is highly skewed.

| Sized bid at 60 s | Final wins / total | Final result better than the mark | Median subsequent change as % of purchase value | Sum of final result minus mark |
|---|---:|---:|---:|---:|
| Negative | 16 / 80 | 27 / 80 | −3.12% | +₹47,456 |
| Nonnegative | 48 / 71 | 35 / 71 | ≈0% | +₹78,324 |

That last column is a difference of observed marks, not a counterfactual P&L. There is large winner concentration. On 8 December at 10:09:01 the sized estimate was −₹957 and the close about +₹91,603. That one recovery alone exceeds the entire +₹47,456 difference. Removing it would change the sign. On 15 December at 09:47:06 the sized mark was −₹13,461, with an eventual +₹43,690. The 24 December 09:28 put went from −₹4,345 on this basis to +₹20,810 paper net. I would use persistent weakness as a reason to examine the setup, never present it alone as an exit order.

### Did a broken support line discriminate among those 80?

Among the negative sized observations, 20 lacked a recorded lower level. Of those with one, 35 had an observed ask already below the frozen support at least once by the mark and seven of those won. Among 25 with no such observed cross, seven won. The 35 breached cases collectively improved by about ₹83,832 from mark to sale, driven by large recoveries. This deliberately crude cross is **a diagnostic of the old entry levels**. It has no persistence, volatility buffer or reclaim requirement. It demonstrates why the next design must distinguish an excursion from acceptance below a zone.

- **8 December, 10:09:01, CE 25900.** Paid ₹117.60. Entry support ₹114.20, resistance ₹118.75. The first complete quote with ask below support came about 9.9 seconds after entry. Bid first exceeded resistance around 64.9 seconds. The eventual large winner would have looked broken under a single crossing rule.
- **15 December, 09:47:06, PE 25950.** Paid ₹103.60. Support ₹95.25 crossed at about 58.8 seconds, bid over ₹108.65 resistance around 220.8 seconds. The eventual gain followed a severe adverse excursion.
- **21 December, 10:09:48, PE 25650.** Paid ₹123.40. The ask crossed ₹120.65 support around 20.8 seconds. Bid exceeded ₹127.85 resistance around 272.8 seconds. A sized mark reached +₹15,051, but the recorded hard stop ended near −₹9,605. The level break and the eventual reversal both matter. A single “good entry” label would conceal the path.

## 3. What could have been bought cheaper?

For each trade the review gives the lowest observed ask in the first 30, 60 and 120 seconds, restricted to while the original position remained open. Separate columns require enough displayed size for the recorded units. The useful question is how much earlier information could justify waiting, including what is missed.

- In 172 screened losses with a sized ask by 60 seconds, **155 became cheaper**. The median reduction across these 172 was ₹3.30 per unit. The median discount required at fixed recorded sale, size and fees was ₹9.075. Only **24** had enough visible reduction to meet that fixed-price hurdle. Four of the losing trades with a later cheaper ask already had a +5% bid move before that first lower sized ask.
- A cheaper quote also appeared in **74 of 107** screened winners with sized asks. A rule insisting upon a strictly cheaper displayed ask would be exposed to missing 33 winners in that window, even before considering queue priority.
- Restricting further to trades lasting at least a minute with ten or more sized asks in the window, 119 of 133 losses had a cheaper ask. Only 18 reached the required discount. In this more comparable cohort 66 of 90 winners also had a cheaper ask.

This is a scale test with hindsight. A lower ask after the market turns against you may represent an invalid setup. A lower price also changes affordable all-in quantity, fees and possibly subsequent trades. The [NSE derivatives order-matching rules](https://www.nseindia.com/static/products-services/equity-derivatives-trading-system) explain price-time priority and partial fills. A touched price is insufficient to award a fill.

**At decision time**, compare the all-in ask ladder with the whole-position bid ladder, the nearest credible obstacle, and the break-even sale including both fees. If the displayed ladder cannot price the size, give a lower bound on cost and identify the unquoted remainder. Do not invent an achievable discount. The cheapest defensible price needs both fill probability and a forecast of value **conditional on filling**. A low bid can preferentially fill precisely when the setup is failing.

## 4. Account giveback and other books

Of 46 reconstructed dates, 29 had positive cumulative closed P&L at some point. Twenty of those ended below that high. Twelve finished at or below zero, including six of the 18 December dates. The daily file also measures drawdown from opening zero, even on a day that was never positive. Those days are excluded from the 20 and 12 counts.

| Date | Closed high ₹ | Close ₹ | Decline ₹ |
|---|---:|---:|---:|
| 8 Dec | 227,620.37 | 69,393.73 | 158,226.64 |
| 15 Dec | 88,020.42 | −23,950.49 | 111,970.91 |
| 22 Oct | 6,315.46 | −53,606.98 | 59,922.44 |
| 27 Oct | 18,024.55 | −24,239.55 | 42,264.10 |
| 21 Dec | 11,150.80 | −15,257.04 | 26,407.84 |

A trade-level profit lock cannot protect money already booked and then lost on later independent entries. Give those events separate explanations on the screen. Preserve all-in sizing. This report proposes neither a daily time wall nor a halt after a win.

| Book | Trades | Lost | Were 5 % up and still lost | Losers that never showed a sale above cost | Days traded |
|---|---:|---:|---:|---:|---:|
| Pullback | 99 | 46 | 19 of 69 | 5 | 34 |
| Opening range | 47 | 16 | 7 of 36 | 4 | 39 |
| Live account, under all its changing rules | 193 | 115 | 49 of 125 | 18 | 32 |
| Breakout | 26 | 11 | 3 of 18 | 1 | 11 |
| Leader | 156 | 88 | 36 of 103 | 13 | 25 |
| Compare random (random moment, side of the last minute) | 256 | 167 | 26 of 109 | 41 | 46 |

All 46 sessions, every trade, lost ones first. These are **not matched experiments**. The books have different horizons, eligibility, dates and exits, and they overlap: 131 of the Live account's 193 purchases are also in the rows of the four named books. The 51,122 ledger records are 27,619 different trades when the same purchase and sale counts once, whatever the number of units or the price basis. 27,501 of them have saved quotes. 15,289 lost, 4,755 of these never showed a sale above cost and 1,704 (11 %) had been 5 % up on the bid. An earlier version of this table counted only trades that passed a quality screen. That screen used the engine's own pause mark. 83 of the 170 books never carried one: the code never gives it to the 33 council books, and an account does not copy it from the book it follows. So it was not the same test for every book. No pooled book balance represents investable capital.

## 5. Why the current support and resistance implementation disappoints

Two independent systems answer different questions. **Do not present the 40-day option-level study as a validation of the two-day LIVE formula.**

### 5.1 Older engine premium levels

`apex/engine/strike_levels.py:56–152` builds day extrema, opening-range prices, confirmed one-minute pivots and prior-session references for an individual premium. The view lists prices at least 0.1% away. Its break detector uses 1% and saves evidence. These are not the same as the browser's dynamic zones.

1. **The opening range can break while still forming.** The code checks breaks before updating the rolling high and low. `_levels` includes OR high/low without checking completion or their age. The engine's own description suggests mature levels. I counted **8,840 of 10,154 OR-labelled events before 09:30**. The 24 December file already labels a ₹76.10 OR high crossed by an ₹81 print at 09:15:01. Treat forming-range extension separately from a completed-range break. This is a classification fix, not a restriction on trading in the opening minutes. The event logger is distinct from the separate opening-range trading book.
2. **Identical economic events can receive several names.** The completed set uses label plus rounded price. I found 1,105 additional logged records sharing time, contract, direction and price with an earlier record. Retain all labels but assign one event ID and one vote per price cluster.
3. **The view, eligible break set and age clock differ.** The view can include fresh pivots and moving extremes. The break rules age highs, lows and swings differently from prior-session and opening levels. Pivots store bar end but require later bars to confirm. Preserve both economic time and first-known time. A previous high below the current mark may now act as support. Label original role and current role separately.
4. **One crossing cannot describe exhaustion or a trap.** A one-off done tag and threshold do not distinguish resistance breaking, acceptance beyond it, a retest, failure and a subsequent role reversal. Record the whole sequence with separate episodes and a re-arm condition.

### 5.2 LIVE multi-chart structure

The current working tree contains changes made since Doc 194. In the inspected `apex/static/insight-model.js:7–14` the switch `LEVEL_HISTORY_REPAIR` is false. `insight-levels.js:128–159,431–445,516–524` contains optional late-print handling and continuity repair. It would be inaccurate to assume it already protected the 23–24 records. I did not flip the switch.

The core formula in `insight-levels.js:158–219,302–365,420–445,526–550` is approximately

```
w_futures = clip(σ15 / 2, 1.5, 6) or 3
w_option  = clip(0.004 × premium, 0.15, 3)
H, F, T   = sums of exp(−age / 900) over held, failed, timed-out tests
D         = 1 − 0.5^(H + F + 0.5T)
reaction  = average[0.35 min(travel / 6, 1) + 0.20 / (1 + delay / 45)]
strength  = round(100 × [0.2 + 0.25 min(holds / 3, 1) + reaction]
                 × exp(−last_hold_age / 900) × H / (H + F + 0.5T)
                 / [1 + distance / (6w)])
contribution per side = direction × 0.15 × (chart weight / 2) × D × strength
```

Travel is measured in zone widths. The futures chart receives 60% and each of eight premium charts 5%. A reaction requires a prior departure, a visit within one width and a return at least 2.5 widths by 90 seconds. Passing two widths through the far side is a failure. Reactions and failures are capped and aged. The formula rewards a defended level and dampens sparse tests. That intent is reasonable. Its constants and the label “strength” have no demonstrated probability interpretation.

**The principal failures**

- **The effect of one test is small by construction.** A fresh single defence with no failures yields D = 0.5. Even at strength 50, a single futures side contributes only 1.125 points. A single option side contributes 0.09375. A score flickering around 0.2 is mathematically plausible. Multiplying it for aesthetics would not create information.
- **The same event can lose influence through several clocks.** Evidence depth decays, last-hold strength decays, failure mass changes and proximity changes. A change in points can therefore occur without a change in behaviour at the level. Display movement in distance separately from new defence or depletion evidence.
- **A strong but distant barrier and a weak nearby candidate compete in different places.** `nearest` requires at least one held reaction. The ruler can show a nearer untested candidate. The displayed balance can refer to a different obstacle than the one immediately facing the buyer. Preserve both identities.
- **A single late trade can lose a chart's accumulated tests when the optional repair is off.** A timestamp earlier than the last chart time takes the new-chart branch. A gap or hold clears rolling history. A changed nearest support/resistance pair resets the difference history. On the other hand a gap-through can add a failure even when the path was unseen. A missing observation should be censored, with a distinct record for the reappearance beyond a prior zone.
- **The requested change signal is effectively starved.** The pair-difference series exists only while both sides are tested and the pair is stable. Changes at 30/180/300/900 seconds are display diagnostics. They do not directly enter the weighted strength calculation. A trader wanting to see which side is gaining strength cannot infer that from an unlabelled net level score.
- **The held option can drop out of scoring.** The eight premiums are centred around the current ATM. A held contract outside that basket gets a comparison line marked unscored. This is material precisely when the market runs. Reserve a stable held-contract slot by reallocating within the same option budget. Do not award a ninth independent vote.
- **History, price noise and role are conflated.** A futures width driven by one σ input and premium width driven by price alone miss spread, tick size, volatility change, maturity, local liquidity and approach speed. The break detector, fast chart and older premium levels have different thresholds. Merging nearby levels picks an existing centre. That can make the level depend on insertion order. Use versioned clusters, keep the input members and freeze the tested centre throughout an encounter.

### 5.3 What the LIVE data actually showed

`apex/session_evidence.cjs:374–386` stores core detail per observation but the rich breakdown only when holding or approximately every fifth second when flat. A missing breakdown is not proof that futures were stale. The following counts use the correct separate denominators.

| Unpaused held observations | 23 Dec | 24 Dec |
|---|---:|---:|
| Held publications and breakdowns | 3,500 | 4,640 |
| Positive structure quality | 3,500 | 4,637 |
| Absolute contribution ≥1 point | 37 | 216 |
| Absolute contribution ≥3 points | 0 | 0 |
| Median absolute points when present | 0.194 | 0.2253 |
| Rich records carrying a futures price | 2,679 | 4,072 |
| Reported futures watch under 30s | 2,645 | 3,923 |
| Tested futures support | 71 | 258 |
| Tested futures resistance | 4 | 70 |
| Both tested, numeric balance | 0 | 6 |
| 30-second / 5-minute balance change | 0 / 0 | 0 / 0 |

Of 6,751 held breakdowns carrying a futures price, **6,568 showed a watch under 30 seconds**. The nearest directional obstacle was labelled a candidate on 6,484. This is direct evidence of inadequate usable history, not proof every interruption had the same cause. The optional repair, feed clocks, stale trade/quote distinction, identity changes and genuine interruptions must be measured independently. Record a reason-coded reset event with old and new publication, trade and quote clocks and accumulated watch duration. Preserve resolved history across a soft interruption where valid. Leave the interrupted test undecided.

Including flat records added only five more simultaneous balances. As an independent check the five-second series exposed 11 paired records across 9,245 distinct sampled series timestamps. A limited comparison of existing futures records required an approach from 2.5 widths within 120 seconds, proximity within a fixed 1.5- or 3-point band, and subsequent data continuity. The tighter band yielded eight encounters, five censored, two holds and one break. The wider band yielded twenty, ten censored, eight holds and two breaks. All had recorded strengths at least 40. These overlapping sensitivity samples cannot establish strength calibration. Flat sampling itself can censor the comparison. See 195C and 195D.

## 6. What the longer level history can actually predict

### 6.1 Frozen premium barriers

This experiment uses **stored premium levels at entry**, not a reconstruction of what the new LIVE score might have displayed. No strategy was replayed. It asks whether a named option level near an actual historical entry was reached and then defended.

- Of the 48,993 rows with original levels, keep one per contract per non-overlapping 180-second start window, resolving simultaneous duplicates by book name. This leaves 7,828 spaced starts. A usable minute of earlier quotes and a ≤3% discrepancy between the pre-entry midpoint and the recorded level snapshot leave 7,727.
- Freeze the nearest recorded support and resistance separately. Use one width equal to the maximum of ₹0.10, the prior spread and the median absolute midpoint change over approximately five seconds within the previous minute. Require the prior midpoint at least 1.5 widths away on the originating side. Exclude 3,616 too-close side instances. Missing sides do not count as zeros.
- For support set s = +1 and for resistance s = −1. Let x = s(mid − level) / width. Contact is the first eligible quote with x ≤ 1 within 90 seconds. A direct gap through qualifies as a contact. A hold requires the whole spread to reach the original side beyond two widths. A break requires the whole spread beyond two widths on the opposite side. First observed passage in the following 90 seconds wins. Treat >5-second data gaps as censoring. A late observation can miss activity between samples. Use the same test after the original trade exits to measure the *level*, never credit an exited trade with a later price.
- There are **11,731** barrier observations. 6,507 stayed untouched, 2,825 held, 2,285 broke, 31 remained unresolved after contact and 83 were censored. Of the resolved encounters 97 were already through at the first contact sample. They must not be predicted after their outcome is visible.

| Level | Held | Broke | Held among resolved |
|---|---:|---:|---:|
| Support | 1,421 | 1,121 | 55.9% |
| Resistance | 1,404 | 1,164 | 54.7% |

These rates alone do not establish an edge. The starting point is already closer to one boundary. The archive includes contracts bought by at least one book. Both sides of a quote and multiple trades in the same session can be related. A separately matched ordinary-price control is still needed before claiming a named level outperforms an equally distant unremarkable price.

### 6.2 The test that rejected a more complicated model

I fit fixed ridge-logistic models on **22 dates through 30 November** and evaluated on **18 later dates, 1–24 December**. No December results were used to normalise the prior features or fit coefficients. This is a retrospective chronological split. The dates have been studied before, and the design was made after inspecting the repository. It is not a pristine future trial. The metric is mean squared probability error, or Brier score. Smaller is better.

| December endpoint | Test cases | Training frequency | Geometry + basic context | Expanded model | Assessment |
|---|---:|---:|---:|---:|---|
| Contact by 90 s | 5,718 | 0.247111 | 0.172414 | **0.168509** | Expanded version improved on all 18 dates. |
| Hold, conditional on a resolved contact, forecast from entry | 2,534 | 0.246271 | **0.246094** | 0.248600 | Expanded model was worse. It improved on only 7 dates. |
| Hold, still unresolved at contact, forecast then | 2,494 | 0.244754 | 0.234148 | **0.232540** | Only 9 dates improved. The uncertainty includes no improvement. |

The entry benchmark includes direction of the level, starting distance, expiry-day flag and option side. The expanded model adds premium motion, range, path roughness, spread, queue, scale, source and interactions. At contact the benchmark is based on signed location, spread and contract context. For the contact forecast the prior frequency is for this specific at-contact sample.

**Arrival shows real separation within this archive.** In the lowest predicted arrival quartile, the expanded model forecast 8.8% and observed 6.5%. In the highest, 81.3% versus 78.8%. Most of the performance came from distance. The extra features improved the equal-day Brier score by 0.00383, with a descriptive 95% day-resampling interval of +0.00291 to +0.00477. This supports a proximity and time-to-contact display, subject to prospective validation.

**Defence is a different problem.** When predicting defence from entry, the lowest model quartile forecast 45.0% but observed 55.2%. The highest forecast 60.7% and observed 58.8%. Expanded minus baseline skill, expressed as error reduction, was −0.00248 with a day interval of −0.00477 to −0.00014. More features made this estimate less credible. A calm high-quality UI must be willing to say “level likely to be tested, defence unknown”.

**At contact**, a simple distance-and-spread first-passage reference also achieved 0.23367. Adding queue imbalance alone to the fitted location model gave 0.23417 compared with 0.23415 without it. The larger contact model improved mean day score by 0.00169 with interval −0.00043 to +0.00396. Among 899 central contacts with |x| < 0.5, 471 held (52.4%). The expanded model scored 0.24835 against 0.24823 for basic geometry. The apparent aggregate skill is largely explained by where the quote lies relative to the threshold. **An elaborate book-pressure number would overstate what we have learned.**

### 6.3 Crossing the barrier and profiting beyond it

After excluding early forming-range records, unavailable contracts and closely repeated events within the same contract, the separate break log study retained 15,509 events. A recent quote at the event and around one minute later existed on 15,436. For 10,382 (67.3%) the midpoint still lay beyond the broken line. For only 7,572 (49.1%) was it farther in the break direction than the original **break print**. At three minutes those figures were 9,043 and 7,388 of 15,413. The signed median change from the event print was −0.07% at one minute and −0.26% at three.

These are direction-adjusted midpoints, before friction. A DOWN move in a put premium is not automatically a profitable call trade. These comparisons are conditional on observed, archived contracts and available endpoints. They demonstrate why “resistance broke” and “there is still enough upside at this ask” need different answers.

## 7. The intelligent level system I would build

The question for a buyer is **“Will price reach this level while my thesis is alive, what does the market do on contact, and can I still make money at today's premium?”** Put these in one scene. Do not ask an opaque confidence number to answer all three.

### A. A time-dependent map, with a real identity for every zone

Keep distinct charts for Nifty futures, the selected option, its opposite premium, the existing eight comparison contracts, and the held instrument through an ATM roll. The index is a separate reference. Do not add prices in different units. For each candidate retain instrument and expiry, economic time, first-known time, original and current role, source family, centre and width, last valid quote, visits and the quality of the evidence.

Use the existing session and previous two session AVWAPs, confirmed swings, day and prior range, opening range status, meaningful volume concentrations and stable liquidity. Label an OI strike a possible hedge or supply concentration. It is not a price wall by definition. A single observation echoed through several panels supplies one economic piece of evidence.

For a candidate instrument i, a proposed scale is

```
w_i(t) = max(2 ticks, current valid spread,
             robust recent 5-second absolute mid move,
             comparable historical movement floor)
z_i(t) = s_i × (mid_i(t) − L_i) / w_i(t)
```

Only the first three scale terms were used in the historical option study, with ₹0.10 as the first term. The comparable floor needs instrument, moneyness, time-to-expiry and time-of-day context. It is a proposal. Change the live estimate with new information but freeze the centre and scale of a visit when grading it. Otherwise a moving wall can manufacture a success. Store an earlier AVWAP version and its updated position separately.

Cluster by overlap in normalised price space and use a stable weighted median centre. Limit the influence of each origin family. Distinct tags for one price add explanation, not unlimited confidence. Promote a fresh pivot only at the timestamp when its confirming bars have completed. A zone remains a **candidate** until there is evidence for defence. Candidates can have an arrival forecast.

### B. Model the order of events, including failure and recovery

Use a small state machine for each frozen zone. An approach may end untouched, rejected, penetrated, accepted beyond, reclaimed or unresolved. A break can lead to a failed retest from the new side. Carry the transition time and the exact quote evidence forward. A feed gap is its own state. Do not translate silence into a failed support.

For each time interval k, a future production model can estimate competing conditional probabilities of hold, break and continued uncertainty while a test remains active.

```
(h_H,k, h_B,k, h_wait,k) = softmax(η_H,k, η_B,k, 0)
S_0 = 1
P(hold first by K)  = Σ S_(k−1) h_H,k
P(break first by K) = Σ S_(k−1) h_B,k
S_k = S_(k−1) h_wait,k
```

Thus the two outcomes and the remaining unresolved mass sum to one. Build a separate arrival model when outside the zone. The fitted logistic experiments in §6 are baselines, not these proposed live hazards. First establish a geometrical reference. For symmetric barriers at ±2 widths and spread ratio u, a zero-drift continuous-midpoint reference, keeping the spread constant and ignoring the deadline, gives

```
p_geometry = clip(0.5 + z / (4 + u), 0, 1)
```

This follows from the linear hitting probability on the interval [−2−u/2, 2+u/2]. It is a diagnostic baseline. Real options have jumps, discrete ticks, drift, changing spread and deadlines. A quote already near the favourable edge should not be mistaken for exceptionally strong buyers. Show **excess defence** relative to a matched location, spread and horizon baseline, with uncertainty and sample support. If incremental skill is absent, the display should say so.

The proposed features have economic jobs:

| Family | What to measure as of the event | Where it belongs |
|---|---|---|
| Approach | Signed distance, speed toward the level, acceleration, path efficiency, realised range, recent jump and quote age | Probability and time of contact |
| Defence | Repeat tests separated by meaningful departures, weakening excursion, rejection speed, accepted time beyond and recovery velocity | Hold / break / reclaim after contact |
| Liquidity | Spread, depth walk for the full order, aggressor-confirmed flow, replenishment after actual prints, depletion without execution | Defence residual and price feasibility. A disappearance alone is not a trade. |
| Index context | Weighted stock breadth net of index move, leadership concentration, sister-index agreement and divergence, calendar/session quality | Explain unusually strong or weak follow-through. Do not count index direction twice. |
| Derivative context | Matched expiry/strike OI changes, opposing premium response, relative IV change, basis, delta, gamma, theta and vega | Price translation and contradictions. Do not infer writer identity. |
| Condition | Expiry distance, changing volatility, distance to next independent obstacle, data gaps and observation count | Uncertainty, horizon and model eligibility, never a blanket time-of-day trading wall. |

Time decay and price barriers are research hypotheses worth testing. [Chung and Bellotti on intraday support and resistance](https://arxiv.org/abs/2101.07410) examine prior reactions and decay. [Cont, Kukanov and Stoikov on order-book events](https://arxiv.org/abs/1011.6402) motivate measuring price impact relative to flow and liquidity. Neither validates a Nifty setting or warrants overriding the negative December defence test.

### C. Convert the futures map to the economics of the exact option

For each plausible path to a barrier, estimate a range of option marks, then the full-quantity bid and proceeds. A local diagnostic is

```
Δpremium ≈ Δ_F × ΔF + ½Γ_F × (ΔF)² + Vega × ΔIV + Θ × elapsed time
cash_if_sold = Q × estimated_bid_VWAP − sale_fees − entry_debit
```

Greeks must use the same underlying, IV units and clock as the model. Do not count a futures move and spot move twice. For large moves, near-expiry cases and meaningful smile shifts, reprice scenarios instead of extrapolating an entry delta. Stress sticky-strike and moving-smile assumptions. Use observed bid response, not merely a calculated theoretical mid. A call can approach futures resistance while its own premium is encumbered by IV compression and an expensive ask.

Show at least three mutually exclusive outcomes for the buyer. The underlying stalls, rejects or breaks and holds. Show the consequences for the **same all-in trade** after spread, quantity and fees. If adequate depth is unavailable, show a bounded amount or “unpriced remainder”. A runner label should name a feasible level path capable of producing +10%, +20% or +30% and identify what invalidates it. Do not treat room to a price as the probability of earning it.

A future cheaper-entry model should estimate

```
value(limit) = P(fill) × E[net proceeds − total debit | fill]
             + P(no fill) × value of remaining opportunities
```

A marketable purchase, passive bid and waiting for a confirmed reclaim imply different distributions of future results. Include queue ahead, missed runners and adverse fills. Recompute affordable lots under the all-in constraint for each price. Until these observations are available the honest answer is a measured hurdle and an unverified price, not “bid here”.

### D. A score that earns its place

Preserve the 15-point budget. Use the evidence as a **single** contribution, with the other five ideas displayed alongside it. For a new score to add information, compare two models forecasting the same event at the same time. Let Y be the full-position net upside hurdle reached before a defined downside or expiry horizon, with the opposite result and timeout separately represented. Fit a baseline using the other five ideas, quote geometry and execution state. Add **only new information** from frozen levels, retests and the multi-chart path. Use out-of-sample forecasts.

```
B(model)   = P(upside first) − P(downside first)
increment  = B(with structure) − B(without structure)
points_SR  = 15 × evidence_quality × clip(increment / 2, −1, +1)
```

The division by two keeps the ±15 bound because each balance lies in [−1,+1]. This is a proposed reporting scale, not a claim that 15 is optimal. Fit the score to the held option's direction. A strong put-premium resistance may support a call thesis, but is not a second independent vote for the same underlying move. Use one joint forecast across related levels. Never sum independent barrier probabilities across eight highly correlated premiums.

Until the incremental model beats a fair baseline on independent sessions and for the intended target, show **“additional directional edge unverified”**. Display arrival, observed price behaviour, room and trigger state anyway. Missing evidence is unknown, a computed neutral value is zero, and opposing evidence is a conflict. Suppressing the entire panel would repeat the original failure.

### E. Show change that a trader can interpret

For a zone carried through time, report the change in distance, the change in forecast given the old evidence but new location, the increment due to new evidence, and any change in eligibility. Keep the same comparison horizon. An example decomposition for a fixed model f, geometry g and evidence e is

```
change due to proximity = f(g_now, e_old) − f(g_old, e_old)
change due to evidence  = f(g_now, e_now) − f(g_now, e_old)
```

The sum is the observed forecast change under this ordering. State when an old observation is no longer admissible. Never silently compare a replacement level to the old one. Compute each side's history independently so the loss of one resistance cannot erase the last 30 seconds of support. A two-sided difference is available only where both sides exist at both times. Display the surviving side and a reason if the difference is unavailable. Version inference by contract, expiry, zone ID and model.

**What I would want to read on the 8 December call** using only the earlier frozen data and the one-minute observation, without the eventual outcome:

> 25900 CE bought at ₹117.60. The entry support was ₹114.20. An observed ask went below it about ten seconds in. The frozen resistance is ₹118.75. No qualifying bid has cleared that upper price by this checkpoint. The displayed quantity supports a sale estimate of roughly −₹957 after modelled costs. A support cross is on record. Sustained acceptance below it has not been established by this diagnostic. The next evidence to watch is a reclaim with bid support or continued trading below the zone. The existing book still owns the exit.

The later break at about 65 seconds and final +₹91,603 belong in the review only. That distinction is the difference between an explanation and hindsight.

## 8. Claude's corrective work, in order

1. **Make the record continuous and attributable.** Instrument why charts reset. Prove that a slightly late exchange print cannot erase prior completed tests, a genuine interruption cannot settle an open visit, and a different expiry cannot inherit a previous zone. Record original event time, receipt, publication, age and coverage. Review the existing optional repair, including what happens when it is off. Do not change its default by inference from this document.
2. **Fix semantics before fitting more models.** Separate a developing range extension from a completed opening break, cluster repeated labels and store original identity, current role and first-known time. Tie each estimated point to a chart and an event. The 0.1% view, 1% detector and volatility-based zones need different names and a clear explanation.
3. **Preserve the held instrument and the panel.** Show the held premium, futures, opposite premium, next candidate and next tested barrier side by side. Preserve nearest levels and individual changes during one-sided availability. Include first and last test, observation coverage, decay and location effects. A visible “no qualified estimate yet” is preferable to a vanished panel.
4. **Validate arrival separately from defence.** Before any decision use, reproduce §6 on original files. Require comparable non-level controls, a no-overlap date split, calibration curves, within-distance performance, support/resistance separation, expiry segments, missed cases, counterexamples and genuinely new days. Reject the failed entry-time defence model. Treat the contact extension as research. The location benchmark is mandatory.
5. **Give the buyer a price answer.** Record the spread and depth hurdle, best estimate of full-size sale, credible upside after charges, nearest opposing evidence, path required for a runner and observable reasons to change the thesis. Compare failure to attract bids separately from a positive move that later reversed. Record what was knowable before trigger, at fill, after contact and at the exit decision.
6. **Protect latency and autonomy.** Maintain bounded per-zone state and event summaries in the observer. Fit offline. Do not run regressions, rescan ledgers, fetch quotes synchronously or write blocking audit files on the tick path. Verify queue backlog, dropped ticks, publication and step latency before integration. No performance claim is made by this analysis.
7. **Return a claim-by-claim response.** Explain actual code, evidence, uncertainty, required correction and how the owner can verify each item. No order, position-sizing, time-wall, champion or shadow change is authorised by this handover. No replay is needed to inspect these saved findings.

### Short handover prompt

> Read Document 195 with 195M and 195N. Reconcile every denominator, charge convention, forecast clock and quoted case against the original data and code. Challenge the two missing export inferences and the different time bases. Inspect why the futures watch so rarely exceeds 30 seconds and whether the existing repair handles real gaps and late prints correctly. Distinguish approach, defence and attainable option return. Explain every disagreement and provide exact code references and proposed tests before any trading changes. No historical replays or live deployment.

### File map

| File | Contents |
|---|---|
| [195A](195A_RECORDED_LEVELS_25DEC.csv) | Frozen levels, labels, source and commentary match for every raw paper close |
| [195B](195B_QUOTE_PATH_AUDIT_25DEC.csv) | Every close, price diagnostics, first and later marks, cheaper asks and observed crossings |
| [195C](195C_LOGGED_FUTURES_APPROACHES_25DEC.csv) · [195D](195D_LIVE_STRUCTURE_COVERAGE_25DEC.csv) | Two-day recorded LIVE structure diagnostic and publication denominators |
| [195E](195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv) · [195F](195F_RECORDED_BREAKS_25DEC.csv) | Frozen option zones and separate recorded break outcomes |
| [195G](195G_ACCOUNT_FILLS_25DEC.csv) · [195H](195H_BOOK_PATH_SUMMARY_25DEC.csv) · [195I](195I_DAY_RESULTS_25DEC.csv) | Account path rows, all 170 book summaries and each of the 46 dates |
| [195J](195J_DECEMBER_VALIDATION_25DEC.csv) · [195K](195K_AT_CONTACT_25DEC.csv) | Chronological evaluation predictions and underlying at-contact data |
| [195L](195L_SIZE_CHECKPOINTS_25DEC.csv) · [195M](195M_SEARCHABLE_TRADE_REVIEW_25DEC.html) | Whole-quantity checkpoints and searchable offline report |
| [195N](195N_CALCULATIONS_25DEC.md) · [195O](195O_FILE_FINGERPRINTS_25DEC.csv) | Calculation extracts and source fingerprints for independent review |
