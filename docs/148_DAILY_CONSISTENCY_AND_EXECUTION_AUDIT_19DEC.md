# 148 · Can ApexOptions make money more consistently?

**Independent review, 19 December 2026 IST · Last observed session Friday 18 December · Paper trading**

[Explore the 14 December sessions and open any day to inspect the trades](../research/audits/doc148_results/december.html)

## The answer for Ankit

There is no reliable way to guarantee profit every day. The first practical target is **a positive typical day after costs, with an affordable worst day and an edge that survives removal of the largest winner**. The recorded account fails that test. I would first change how candidate entries compete for the single account. I would keep the existing ability to run a large winner and measure exit quality separately.

The best lead from this audit is a simpler decision rule. Compare the first available signal from **Apex Edge and Opening Range**, then test the incremental value of **Failed Break** as a reversal trade. The first two already cover pullbacks, expiry retests and range breakouts. This is a benchmark for comparison, not a request to switch the account. The December reconstruction took fewer entries. It missed specific big winners. No new clock restriction, sizing rule, deployment or change to an account was made.

| 1–18 December, same 14 dates | Trades | Up / down / no trade after modeled costs | Estimated total | Median day | Worst day | Without best day |
|---|---:|---:|---:|---:|---:|---:|
| Recorded Conductor decisions | 79 | 4 / 10 / 0 | −₹70,878 | −₹6,946 | −₹38,724 | −₹142,024 |
| Apex Edge alone | 28 | 8 / 2 / 4 | +₹38,559 | +₹635 | −₹12,978 | +₹21,735 |
| Apex Edge + Opening Range | 40 | 10 / 3 / 1 | +₹140,414 | +₹4,219 | −₹21,291 | +₹21,441 |
| Those two + Failed Break | 50 | 10 / 4 / 0 | +₹178,698 | +₹12,268 | −₹28,474 | +₹59,726 |
| First two + current Leader instead | 113 | 5 / 9 / 0 | +₹17,153 | −₹7,604 | −₹46,914 | −₹96,568 |

**What this establishes.** The recorded account’s aggregate profits obscure a persistently weak ordinary day. The two simpler alternatives are promising on the same recorded signals. The two-book version had the smaller worst loss and one quiet day. The reversal version took ten extra trades, gained ₹38,284 in the model and had one more losing day. Neither guarantees better future results. Even one loss around ₹28,474 is substantial under the all-in rule.

**What this comparison measures.** The first row follows the actual changing paper policy. The others reconstruct earlier recorded source signals in trigger order. All rows use a fresh ₹100,000 each day, all affordable lots of 65, intraday reinvestment, recorded ask on entry, recorded bid on exit and the illustrative costs in §3. The actual ledger before these adjustments was **−₹36,760.75**. There is just **one** recorded session under the precise 18 December account settings. There is no 14-day live comparison against that exact version.

## 1 · Evidence and the policy actually running

I processed the full `docs/` tree available before this note. [The inventory](../research/audits/doc148_results/documents.csv) contains 213 files including 23 PDFs with 391 pages, plus Markdown, HTML and text. I used full-text extraction and a targeted review of the designs, experiments, corrections, code and current data. I did not independently replay every historical study or verify every line in the archive.

| Evidence in the repository | What remains important |
|---|---|
| 00–31, council, teams and design reviews | One long option at a time, quote timing, paper versus market, distinct source strategies and an account that copies them. Archived comments often describe a previous champion. |
| 32–69 and research notes | A favorable market forecast does not by itself select an executable option. Separate missing triggers, rejected signals, occupancy, late fills and poor exits. Many attractive feature screens failed later tests. |
| 70–115 | Repeated changes of book selection, day pools, vetoes and forecasts. The audits of end-of-day leader selection, look-ahead and reused trades matter here. No oracle daily winners or summed standalone ledgers enter the comparison. |
| 116–123 | The two-book predecessor, first-passage modeling and its limits, replay differences, return of the Leader after 1 December. A useful defense of the Leader is that it can exploit an expiry trend the other sources miss. |
| 124–134 and 131 on open interest | Continuous compounding answers a different question from typical daily profit. Books sharing entries are correlated. Previous probability checks, OI lead/lag and pool rotation do not establish a reusable entry advantage. |
| 135–147 and subsequent code | Large searches over variants produced Alpha and Summit. The volatility rule, Breakout rest and level check changed again. Compare to the actual dated account and charge for execution. |

**Decision path.** [Config](../apex/config.py#L415) and the learning state select `conductor`. [Engine dispatch](../apex/engine_main.py#L2277) invokes the [account](../apex/engine/conductor.py#L439). A source book produces a pending trade, the account checks membership and priority, [regime admission](../apex/engine/conductor.py#L960) and [Summit admission](../apex/engine/conductor.py#L1575). Eligible ownership normally takes the source’s next-print fill and exit, using the account’s own capital. The [late take](../apex/engine/conductor.py#L1547) can exit independently. The decision is usually *which trigger can occupy the account first*. There is no general comparison of expected executable payoff against the next available setup.

- The account became Summit on 16 December. The Leader volatility floor of 15 was disabled effective 17 December. On 18 December the Breakout book began resting for 60 minutes after its own loss. A current index level is now supplied for the level check on non-Leader candidates. The previous version and the new one took exactly the same five trades on the 18th. Neither change earned that day’s profit.
- [Summit rules](../apex/engine/summit.py#L417) still include a 30-minute all-book rest after two consecutive family losses, a Leader put exclusion from 14:00, and a Breakout condition from 09:45. The account can sell a trade entered from 14:00 after five minutes once its bid is 3% over entry. Those are existing constraints. Some conflict with the earlier preference against clock walls. I have left them in place and proposed no new ones. The separate daily circuit breakers are opt-in and the Summit admission call does not enable them.
- The Leader also faces a [same-side memory](../apex/engine/conductor.py#L1080) that can outlive the 60-minute Summit rule until a subsequent Leader trade resets it. The Filler is only available in a losing Leader’s same-side window. A large nominal pool does not imply many independent entry opportunities.
- The displayed win chance and reach card are advisory. They do not price or route candidates. A better display alone cannot change results.

## 2 · Where the account loses

[Daily record](../research/audits/doc148_results/daily.csv) · [All 176 trades](../research/audits/doc148_results/trades.csv) · [Original file hashes](../research/audits/doc148_results/sources.csv)

I checked every dated Conductor file from its 9 November start through 18 December. Each trade’s quantity times its price change reconciles to P&L and running capital. No position overlapped or remained open at the end of these snapshots. Rebuilding whole lots at the recorded prices reproduced every daily balance. A day absent from the files is not a flat day.

| Sessions | Gross paper total | Gross up / down | Modeled total | Modeled up / down |
|---|---:|---:|---:|---:|
| 9–30 November, 14 | +₹235,738.75 | 8 / 6 | +₹186,062 | 7 / 7 |
| 1–18 December, 14 | −₹36,760.75 | 5 / 9 | −₹70,878 | 4 / 10 |
| All 28 | +₹198,978 | 13 / 15 | +₹115,184 | 11 / 17 |
| 6 expiry sessions | +₹317,713.50 | 3 / 3 | +₹274,417 | 3 / 3 |
| 22 other sessions | −₹118,735.50 | 10 / 12 | −₹159,233 | 8 / 14 |
| 16–18 December, successive Summit versions | −₹30,589 | 2 / 1 | −₹35,784 | 2 / 1 |

The last three rows are overlapping subsets. The all-period median was **−₹2,873 gross** and **−₹3,774 modeled**. Remove 17 November alone and totals fall to **−₹82,319.25 gross** and **−₹150,802 modeled**. The six expiry days split evenly. There is no case for restricting trading to them.

### Profits disappear in two different ways

1. **Losing from the start.** On four of December’s nine gross red days, cumulative booked profit never exceeded zero. Combined loss ₹83,317. A daily profit lock would have had nothing to protect.
2. **Losing after booking a gain.** The other five red days finished a combined ₹59,208.50 down. On 15 December the first three trades ended at 09:56:41 with ₹89,261.25 booked. The next twelve lost ₹108,205.50, leaving −₹18,944.25. On 8 December after seven trades at 12:03:21 the account was ₹231,331.75 up. The last six gave back ₹154,105.25, leaving +₹77,226.50. These were closed balances, not unattainable intratrade highs. Tightening an earlier winner’s stop cannot protect profit from a subsequent losing trade.
3. **All-in arithmetic amplifies reversals.** A 15% decline needs a 17.65% gain on what remains to recover. After a large winner the next full-size trade can lose more rupees than the same percentage trade at the start. The account resets on paper each morning. This analysis does not assume a bank account can always replenish losses.

### Which sources contributed inside the actual December account?

| Source | Trades | Gross wins | Gross contribution | Modeled contribution |
|---|---:|---:|---:|---:|
| Leader, ts_c20_9y | 47 | 20 | −₹97,191 | −₹123,079 |
| Breakout, noise_brk | 10 | 5 | −₹35,334 | −₹37,836 |
| Filler, spot_pb45 | 1 | 0 | −₹7,625 | −₹7,815 |
| Apex Edge | 11 | 6 | +₹30,605 | +₹27,702 |
| Opening Range | 10 | 5 | +₹72,784 | +₹70,150 |

The last two supplied ₹103,389 gross in 21 trades. The other 58 cost ₹140,149.75. These figures depend on previous trades changing the next lot count. The Leader alone had a positive modeled December total but only three positive days. Its accepted subset in this account performed much worse. A standalone result cannot be credited to the account.

### What happens on a losing option?

Of 43 December gross losers, 39 finished with futures against the trade and 33 with lower recorded IV. The two overlap. On fresh sampled bids versus the entry ask, 23 never showed +3%, only four showed +10%, and none showed +20%. Of 36 gross winners, 25 showed +10%. That is a description of the path **after** buying, never an entry signal. 39 trades lasted at least ten minutes, of which 24 ended below +3% and 19 lost. Twelve Leader STALL exits cost ₹17,680 gross. Eleven council SL exits cost ₹300,365 gross before gains elsewhere. Exit reason totals reflect how trades ended, not how much an alternative would save.

On **17 December** the first two puts lost ₹12,239.50 and ₹11,830.00. Futures moved 42.55 and 35.85 points against them. The initial delta approximation explains −23.83 and −19.04 premium points of the −26.90 and −26.00 moves. IV also fell. Even a 60-second basket moving in favor at both triggers did not prevent the reversal. The second loss then triggered the family rest. It rejected a +19.75% Apex Edge trade and later a −10.20% one. These were source outcomes, not additive recoverable money.

## 3 · Execution can turn green days red

[Paper fills](../apex/engine/paper.py#L1417) accept an updated quote with an LTP after a trigger. The exit path also uses fresh observations. A quote update and the last traded price give no assurance an entire buy could fill at that price. In December 21 of 79 buys were below the recorded bid, 20 sells above the recorded ask. That can happen with asynchronously refreshed quotes. It is a reason to separate accounting prices and execution estimates.

- A touch-only revaluation at the recorded fill times gave **−₹50,553.75** in December. I then applied an illustrative [retail NSE options charge schedule](https://zerodha.com/charges/) and [NSE’s levy table](https://www.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies). Use the actual broker contract note to replace it. The scenario uses ₹20 per executed order per 3,510-unit slice, 0.03553% exchange and 0.0001% SEBI on both premiums, 18% GST on these service charges including brokerage, 0.003% buy stamp and 0.15% sell STT. It assumes intraday sale, no exercise, no additional charges or rounding to invoice units. Each next order uses the whole lots affordable after buy fees. The resulting **−₹70,877.51** includes lot-count changes.
- The separate project stress convention uses recorded LTP with 0.5% each side *instead* of touch and statutory estimates. This gave −₹108,670 in December. It is not a broker quote.
- On 18 December the five recorded fills delivered +₹4,585.75 gross, +₹2,629.25 at touch, **+₹1,222.88** with illustrative costs, and −₹339.64 in that stress case. On 7 December +₹3,006.25 became −₹1,312 with modeled fees.
- [Recorded entry liquidity](../apex/engine/weather4.py#L485) is already available. On 56 of 79 December entries the cash value showing at the best ask **at trigger** was below the eventual recorded order notional. The five levels combined covered that notional in all 79. These snapshots do not establish fill-time depth. In the two-book reconstruction the corresponding count was 32/40 and with Failed Break 41/50. The next execution test must walk the price levels at order arrival, record partial fills, delay and unfilled quantities, and use the same treatment on exit. A single bid or ask is a useful starting estimate only.

## 4 · How I tested the alternatives

### A. Pool and priority

[All book results](../research/audits/doc148_results/december_books.csv) · [Every route](../research/audits/doc148_results/route_summary.csv) · [Individual routing decisions](../research/audits/doc148_results/route_decisions.csv) · [Independently checked trades](../research/audits/doc148_results/checked_routes.csv)

All 149 books and accounts with 14 dated December snapshots and no open position were included, including related variants. Only 49 had positive modeled totals, 14 were positive on more than half the days, and six survived deletion of their own best day. No individual record exceeded nine green days. One high-frequency example, `p05_adaptive`, had 820 trades. Its ₹197,441 gross became −₹179,783 modeled. More trades alone would be expensive.

| Six with positive modeled totals after removing their own best day | Green / red / flat | Modeled total | Excluding best | Interpretation |
|---|---:|---:|---:|---|
| pm_c20_9y | 8 / 6 / 0 | ₹142,323 | ₹30,945 | Expiry afternoon cut conflicts with the no-wall preference |
| apex_edge | 8 / 2 / 4 | ₹38,559 | ₹21,735 | Bracketed source with fewer large losses and several inactive days |
| c20_9h | 8 / 6 / 0 | ₹62,133 | ₹17,029 | Different expiry floor, worst modeled day around −₹38k |
| rev_fbreak | 5 / 4 / 5 | ₹23,632 | ₹4,106 | Different setup, only 14 trades |
| c20_9s | 8 / 6 / 0 | ₹125,997 | ₹1,408 | Very dependent on one session |
| c20_9x_r004 | 9 / 4 / 1 | ₹125,787 | ₹1,199 | Normal-day morning restriction conflicts with the no-wall preference |

I used the source triggers that subsequently filled, sorted by trigger timestamp, in the order Apex Edge, Opening Range, then the named additional source on an exact tie. Reserve capital at trigger, ignore overlapping signals through the source exit, buy with the whole available balance in lots, sell using that source’s recorded exit, release capital. No Summit vetoes or takeover. The original sources keep their own dated entry and exit rules. No new time ban is applied. [Failed Break](../apex/engine/council/rev_fbreak.py#L11) already has its own normal-day 10:00–14:30 eligibility. That limits only its evidence. It should not be generalized into any account-wide restriction.

**This is a reconstruction from completed trades.** It cannot see unfilled attempts that might tie up the account, regenerate source states, or infer actual depth at execution. It uses historical source versions including the different ORB stop on 1 December. It does not apply a current rule retroactively and claim the outcome was earned. The independent decimal check confirms the arithmetic and sequence of the two principal alternatives. It cannot validate the missing market fills. The same data helped select the ideas, so all results below are exploratory.

- **Earlier period check.** From 9–30 November, the two sources together were up on 10 of 14 sessions with +₹208,009 modeled, worst −₹33,384. There was a nine-day winning run from 17–30 November, preceded by losses on four of the first five dates. Failed Break has records only from 17 November. Over those nine days adding it reduced modeled profit from ₹259,845 to ₹216,393. This contradicts its December advantage.
- **Concentration.** In December the two-book route had +₹118,972 on 8 December alone. Excluding that date it made ₹21,441. The three-book alternative made ₹59,726 excluding it. On the 11 non-expiry sessions the respective totals were +₹29,578 and +₹67,862. During 16–18 December the totals were +₹12,101 and +₹5,869. Those three days say little about probability of success.
- **Execution stress.** Add 10, 25 and 50 basis points per side to the bid/ask-plus-fees scenario. The two-book totals were ₹129,568, ₹115,369 and ₹94,539. Excluding its best day leaves ₹12,464, **₹582** and **−₹14,612**. For three books the corresponding totals were ₹167,499, ₹149,111 and ₹123,031, or ₹50,396, ₹34,324 and ₹13,880 without the best day. See [all daily cost scenarios](../research/audits/doc148_results/routes.csv).
- **Missing winners.** Of the original seven gross +20% closes in December, both routes kept four. The missed three were the Leader’s 11:52 on 8 December and 09:25 and 09:47 on 15 December. The two-book route had seven such winners of its own and the three-book route eleven. Counting winners without checking identity would conceal the trade-off.
- **Three-day comparison of the accounts that actually ran side by side.** During 16–18 December the recorded account had two up days and −₹30,589 gross. The older four had one up day and −₹7,130.50. Alpha had one and −₹30,121. On the 18th the four made ₹25,649 and Alpha ₹14,855.75. The new Summit and s17 made ₹4,585.75 each. A high percentage of green days can coexist with worse losses.

### Daily comparison in rupees

The first two columns after the date are from the changing recorded account. The remaining columns use the same fee model. Rounded to rupees. A dash means no trade.

| Dec | Booked high gross | Close gross | Conductor modeled | Two sources | With Failed Break |
|---|---:|---:|---:|---:|---:|
| 01 | 0 | −19,461 | −18,334 | −18,334 | −18,334 |
| 02 | 7,176 | −2,808 | −3,050 | +4,382 | +4,382 |
| 03 | 0 | −15,061 | −15,605 | — | +17,972 |
| 04 | 21,684 | −2,938 | −4,497 | +7,473 | −5,768 |
| 07 | 18,694 | +3,006 | −1,312 | +4,055 | +23,581 |
| 08 | 231,332 | +77,227 | +71,147 | +118,972 | +118,972 |
| 09 | 11,983 | −7,719 | −9,394 | +2,474 | +20,445 |
| 10 | 0 | −11,778 | −12,830 | −17,841 | −28,474 |
| 11 | 19,104 | +19,104 | +12,896 | +14,340 | +14,340 |
| 14 | 3,575 | −26,800 | −29,278 | +2,594 | +15,516 |
| 15 | 89,261 | −18,944 | −24,836 | +10,197 | +10,197 |
| 16 | 1,843 | +1,843 | +1,717 | −21,291 | −18,546 |
| 17 | 0 | −37,018 | −38,724 | +9,061 | +8,008 |
| 18 | 6,910 | +4,586 | +1,223 | +24,331 | +16,406 |

### B. Did the account stay quiet for good reasons?

[Recorded decision matches](../research/audits/doc148_results/opportunities.csv) · [Summit facts and vote counts](../research/audits/doc148_results/summit.csv)

I matched December rule refusals, occupancy and lost priority to the same source, contract and trigger within 1.5 seconds. All 59 events matched uniquely. Of 45 rule refusals, 19 source trades subsequently won and 26 did not. Of 13 busy-account misses, nine won including three +20% trades. One additional priority loser was a losing source trade. Some occurred simultaneously. These are gross outcomes of the source’s own exit. They cannot be added, and this log omits opportunities no source spotted.

- The same-side Leader memory rejected 15 entries, including eight winners but no +20% winners. The Domino veto rejected eight, including two winners. It is worth retaining separate evidence by rule. One cannot infer that admitting every rejected trade helps.
- On 18 December the displacement check rejected −10.06% at 09:50 and +19.94% at 11:35. The open-direction test rejected a +12.60% Opening Range trade at 10:47. The latter rule also refused +8.49% on the 17th. Its historical ablation in the selected grid was worse. Two recent misses do not settle it.
- The crowd count is not a count of independent setups. At 14:39 on the 18th the 82 votes reduce to 56 unique contract and trigger-second combinations. One combination contributed 11. Cluster by contract, direction, episode and source family, and compare to the existing count on new sessions. Do not interpret 82 correlated votes as 82 independent observations.

### C. What changed when I tested entries and exits?

[Scenario ledger](../research/audits/doc148_results/scenarios.csv) · [Earlier-day predictions](../research/audits/doc148_results/predictions.csv) · [Model day results](../research/audits/doc148_results/forward.csv)

I used the matching expiry, strike and side on the one-second research tapes, required positive uncrossed quotes no older than 1.5 seconds and for an alternative fill required a later observation with a quote timestamp strictly after the decision, within five seconds and before the original exit decision. The latter is approximated from the recorded delay. Use the original trade if a replacement cannot be paired. Delay and exit tests preserve the original sequence and occupancy, recomputing lots and fees. They isolate matched changes and cannot establish what new signals an earlier exit would allow. Gaps over five seconds occurred on six December held paths. No synthetic stop prices were assigned.

| Diagnostic | Change in December modeled P&L | December green days | Change over all 28 days |
|---|---:|---:|---:|
| Wait for favorable futures and weighted basket, or one minute | −₹28,783 | 5 | −₹47,871 |
| Wait one minute regardless | −₹21,013 | 5 | −₹139,655 |
| After +10% on bid, exit on surrender of half the best gain | −₹18,828 | 5 | −₹211,104 |
| Same, only with adverse futures and basket relative to entry | +₹49,881 | 4 | −₹62,444 |
| After 3 min, down 5%, peak below 3%, both adverse | +₹27,184 | 4 | +₹6,631 |
| From 10 min, near flat within 3%, peak below 8% | +₹28,000 | 4 | +₹26,996 |

The blanket half-gain rule converted 20 modeled losers to winners across 28 days while losing most of the money by cutting larger winners. The ten-minute check turned eight winners to losers and eight losers to winners. Green days fell from eleven to nine. The three-minute failure test would have helped 17 December by ₹9,530 but hurt 18 December by ₹10,715. None supports a blanket change.

**A new entry test.** I fit a regularized linear estimate to earlier days only, using the five source books, normal versus expiry, trigger delta relative to premium, and percentage spread. The label is a standalone all-in return at touch less estimated costs. Each day’s training set used 146–327 previous source trades. I also tried adding 60-second weighted stocks, Bank Nifty, Fin Nifty, breadth and Domino strength. Trigger features come from the pre-fill weather record. Fill-time versions are included only as diagnostics. See [code](../research/audits/doc148_forward.py) for exact scaling, clipping, missing-value and penalty choices.

The simpler trigger score was negative on 18 of 79 December decisions. Twelve lost after estimated costs and six won. None of the seven original +20% closes was in this group. Skipping those rows in the fixed sequence improved the modeled result by ₹48,268, still **−₹22,610** and only five green days. ₹32,787 of the improvement came from 17 December alone. Adding market confirmation improved the baseline by ₹27,455 and missed one big winner. Neither result justifies a live gate.

I also reran competition for the available slot across the four main sources on the common 3–18 December interval. The plain first-available comparison lost ₹153,310 in 102 trades. The simple and expanded trigger screens lost ₹107,390 in 83 and ₹102,812 in 81. The screens reduced damage without solving the problem. This is a separate portfolio test without Summit controls.

**A new exit test.** At five minutes I estimated the value of keeping the source exit versus the next fresh bid using only earlier source trades. A small model used book, expiry and current gain. The expanded one added drawdown from peak, quote spread, underlying travel and basket movement. Of 53 eligible December checkpoints, the expanded test exited ten. It improved the total by ₹11,542 but reduced green days from four to three. Removing the 18th’s ₹12,353 improvement reverses even that small aggregate advantage. Selling every eligible position at five minutes lost another ₹25,344. I would not enable any of these exits.

## 5 · A +20% touch, a profitable exit and a +20% close are three different outcomes

[Reach](../apex/engine/reach.py#L160) already includes delta, gamma, a theta adjustment, recent variance and a two-barrier probability. The issue is aligning the calculation with the source’s actions. The model uses a default 10% stop and 30-minute horizon when the book does not supply overrides. All 54 available December Leader and Breakout reach records use the 10% stop. The [council policy](../apex/engine/council/c20_08.py#L27) uses 15% and maximum holds of 15 minutes on expiry or 90 otherwise, with earlier trails and locks. [Leader stall](../apex/engine/council/c20_9y_st15.py#L24) is also conditional. The [Opening Range configuration](../apex/config.py#L322) now uses 10% while the historical matched card requires 20%. The guide flag is appropriate, yet numerical odds can still be misread.

The [nightly label code](../research/conductor/win_chance.py#L30) scores +20% using the maximum until the source actually exits. The stop-first label uses the entire hypothetical card duration. These are different experiments. It also fills initial missing bids backward from a later observation and carries later gaps forward. That is a labeling risk, not proof every row was affected. Mark unresolved intervals as censored and keep the two target definitions explicit.

| December entry cards | Count | Average raw +20% figure | +20% first in simple card race | +20% bid while actually held | Gross close ≥20% |
|---|---:|---:|---:|---:|---:|
| Non-expiry | 47 | 21.4% | 9 | 2 | 1 |
| Expiry | 29 | 34.0% | 9 | 9 | 6 |
| Combined | 76 | 26.2% | 18 | 11 | 7 |

Three unavailable cards were excluded. Of the rest 71 were explicitly guide-only. For the race I measured bid relative to paid premium until the **stored** horizon, using the stored premium stop. This approximates the barrier concept and does not reconstruct an ORB spot stop, trailing floor or execution. A first barrier occurred after the original exit in 28 cases. Of 52 cards with no sampled gap over five seconds, mean raw estimate was 25.3%, 12 reached +20% first, eight touched it while held, four closed there. The raw reach number looks closer to the hypothetical race on average. It is dangerous to use that as a probability of banking +20%.

The [win-chance model](../apex/engine/winchance.py#L38) has four families and no independent Filler estimate. Its [saved proof](../data/learning/win_chance.json) through 18 December shows Brier error 0.1856 against 0.2464 for the flat baseline on 3,410 live-source readings. Readings from the same position are dependent. That evidence supports a conditional indicator of finishing positive under source rules. It does not measure incremental money from holding. Across the stored 316 scored entry cards the corrected +10% score was slightly worse than raw (0.2464 vs 0.2433). For +20% the improvement was small (0.1689 vs 0.1700). Those are rolling source results, different from the account table above.

### Why some trades can run

Use the actual option cost and local sensitivity as an initial hurdle. For ask A and target return r, the directional-only distance is roughly rA / |delta|. For a scenario over h minutes, compare the target and execution costs with

    premium change ≈ delta × forward change + ½ gamma × forward change²
                   + vega × IV change + theta per minute × h

Match vega units, use the correct expiry forward, include the opening spread and exit costs, and reprice fully for large moves or near expiry. Delta changes. The residual is not all theta. [The Options Industry Council](https://www.optionseducation.org/advancedconcepts/understanding-options-greeks) explains why these are sensitivities rather than a forecast of the next move. The [buyer-edge check](../apex/engine/paper.py#L648) asks whether recent realized variance might pay part of theta via gamma. It does not predict direction or cover reversal and IV compression.

On 50 non-expiry December entries the median linear +20% hurdle was 65.1 futures points, versus only 19.0 points of median best favorable travel sampled while held. On the 29 expiry entries those medians were 26.1 and 12.2 points. These are medians of different distributions, not the probability a future trade succeeds. The reach card’s own gamma-adjusted median needs where available were 61.2 and 24.9. Direction and travel relative to premium matter more here than adding another Greek.

| All seven gross ≥20% December closes | Source | Gross return | Favorable futures change at exit | Recorded change in IV, points |
|---|---|---:|---:|---:|
| 4 Dec 10:03 | Opening Range | +21.8% | 59.8 | +0.7 |
| 8 Dec 09:32 | Apex Edge | +21.3% | 26.0 | ≈0 |
| 8 Dec 10:09 | Opening Range | +92.6% | 122.6 | +8.8 |
| 8 Dec 10:39 | Apex Edge | +20.6% | 20.4 | +0.9 |
| 8 Dec 11:52 | Leader | +63.4% | 55.8 | +3.6 |
| 15 Dec 09:25 | Leader | +63.1% | 67.8 | +4.1 |
| 15 Dec 09:47 | Leader | +31.2% | 52.8 | +1.6 |

The two largest categories were sustained directional travel, often accompanied by higher reported IV, and short expiry moves with a low premium hurdle. IV readings near expiry are noisy and inferred from the same price. This table explains outcomes without claiming these moves were knowable beforehand.

### What the card should have said on 18 December

> At 10:13 the Leader is buying the 25,600 call on a pullback signal. The paper fill is ₹164.85 and the current ask is ₹165.15. The card’s estimated move for a 20% premium gain is about 55 points. That estimate assumes the option responds as modeled. Over the last minute the heavyweights and Bank Nifty moved against this call. The current card’s 30.2% is a hypothetical barrier estimate. The Leader can leave earlier on a stall, a premium floor or a futures reversal. I would monitor whether the futures advance is translating into a higher executable bid and whether the basket turns with it. There is no verified 30% chance of banking 20% on this trade.

The position closed at 10:26:47 for +4.31% gross. Sampled bid versus the ask peaked near +9.17% during the hold. The +20% race succeeded later. Keeping it in hindsight is a different decision. At 09:21 the card projected 337.7 points of one-sigma travel over 30 minutes. [Variance estimation](../apex/engine/edge.py#L105) accepts as few as five one-minute changes. Show the actual bar count and session coverage, compare a robust shorter estimate against a prior-session baseline and flag instability. Do not infer that a large warm-up estimate means a strong directional edge.

## 6 · Why the 34-green-day result has not become daily consistency

[Saved selection tests](../research/rest17dec/pick.py) · [Rebuilt daily selection ledger](../research/audits/doc148_results/selected.csv) · [All 150 alternatives](../research/audits/doc148_results/grid.csv)

I reproduced the saved selected ledger’s fresh-capital day returns within 0.006 percentage point. It has 215 trades, 62 non-winning trades, 34 green and six red days. The arithmetic checks out. Its economic interpretation is limited.

1. The first 26 sessions use replay-derived source records and the remaining 14 use paper-source records. A policy chosen on those same 40 dates was not trading the account for those 40 days. The retrospective pick on 1 December made +₹268,083. The actual account lost ₹19,461. The pick could use the Leader before its return to the live pool.
2. 70 of 150 rows have 34 green days. There are 118 distinct rounded daily return paths. The selected row 90 is tied on green days, 27 rows have fewer losses and 31 have higher summed daily returns. It is a reasonable downside compromise. The median went from +22.94% to +18.05% versus the previous row 0 policy while the worst improved from −37.02% to −22.12%. Only six dates changed, three better and three worse. There was **no increase in green days**.
3. The saved grid’s row 93 without the universal family rest has the same green days, loss count and worst day as row 90 and a slightly larger sum of day percentages. This is a useful specific candidate to test against the owner’s no-wall preference. It is not independent evidence for removing the rule.
4. The [walk-forward exercise](../research/walkforward17dec/wf.py) selects rule switches on earlier days, but the thresholds and candidate list already reflect later observations. Research used the recorded trade’s fill-time spot for level admission in the fixed variant. The running account supplies the trigger step’s spot. A few points can change a five-point check. Compare decisions at their original timestamp, including refused and pending signals, before claiming full parity. The simulator’s [late take](../research/best15dec/rebuild3.py#L43) should also be checked against delayed executable depth.
5. Multiple comparisons make the winning combination optimistic. [Bailey and coauthors](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf) explain how repeated selection can overfit a backtest. This applies equally to my alternatives. A good result after selecting among the very books observed here is a research lead.

## 7 · Changes I would prioritize, in order

**1. Make the evidence executable.** Keep a time-stamped record for every candidate including strategy version, option key, trigger bid/ask and age, individual depth levels, actual decision reason, competing owner, price and depth at arrival and close. Distinguish no setup, source blocked, rejected, priority lost, busy, stale and unfilled. Link retries from the same market episode. Recompute whole lots and fees sequentially. A blocked trade’s standalone result is diagnostic only.

**2. Test the two-source baseline and the reversal addition first.** The two-book pair is an earlier design revisited. The new evidence is its performance under costs and competition with the other sources. The reversal trade has a distinct rationale. After the market breaches a long-standing extreme then promptly falls back inside, an attempted breakout may have failed. The December reconstruction gained on 3 and 9 December but worsened 4 and 10 December. It creates participation without asking the same continuation signal to fire more often. Do not assume forcing a trade on every flat day adds value.

**3. Give the Leader a way to justify the slot.** The reason to keep testing it is its three big December wins the simpler routes missed. Compare the estimated net value of taking the Leader now with the value of staying available for the next setup, conditioned on analogous prior sessions. Replay both actions from the same state through the rest of the day with one account. A future winner is a training label only. At decision time use the saved premium hurdle, spread, observed depth, move persistence and whether fresh independent stocks confirm the move. Keep expiry and other sessions separate. No mandatory vote count. All three of the basket, Bank and Fin directions were positive on 11 of the 79 December account entries, but only four of those won gross. The ₹ benefit of these inputs must exceed a simpler price-and-cost baseline.

**4. Replace a single odds badge with three measured questions.** Estimate the chance of a target before a specified stop and clock, the chance the actual source captures it before exiting, and the incremental net value of holding versus selling now. A trade can be likely to finish slightly positive yet have negative expected additional value. Show an explicit insufficient-evidence state. Keep missing paths unresolved. Compare probabilities on later sessions by source and expiry, one reading at a fixed checkpoint per trade, with uncertainty by day. Do not add clock bans, universal early profit locks or automatic after-loss stops based on this audit.

**5. Decide from new evidence.** Record the exact 18 December policy and both comparison rules before inspecting another day. Preserve the stated 15–20-session observation period as an initial review, not proof. Compare the same dates, whole lots, no overlapping positions, matched execution assumptions and unchanged source versions. Log failed attempts. Include expiry and ordinary days and keep flat days separate. Recheck under further slippage. Track median net return, positive sessions, average of the worst fifth, worst session, total without the best day, turnover and which ≥20% winners were lost. Use paired day differences and whole-week resampling once enough independent weeks exist. If the improvement relies on one session, vanishes after costs, increases severe loss or sacrifices runners beyond what the owner accepts, the result is unresolved. A revised rule starts a new evaluation period.

No champion, live policy, sizing, source membership, time constraint or running service was changed. The cost model and new research designs are my assumptions. The decision to trade or change the account remains yours.

## 8 · Reproduction

From the project root, with the original snapshots preserved, run these in order. They write research files only. The model and ledger research use Python 3.13, NumPy and pandas. The inventory uses PyMuPDF. The inputs for the December selection exercise and the learning tables can change when the system runs. Compare their hashes before interpreting a later run.

```powershell
py -3.13 research/audits/doc148_extract.py
py -3.13 research/audits/doc148_study.py
py -3.13 research/audits/doc148_forward.py
py -3.13 research/audits/doc148_routes.py
py -3.13 research/audits/doc148_verify.py
py -3.13 research/audits/doc148_view.py
```

[Input hashes](../research/audits/doc148_results/sources.csv) · [Tape hashes](../research/audits/doc148_results/tapes.csv) · [Model training rows](../research/audits/doc148_results/training.csv) · [Raw compact orders](../research/audits/doc148_results/orders.csv)

Targeted engine checks used an isolated test data tree and APEX_PORT 8993. **94 passed** across test_summit_16dec, test_summit_engine_16dec, test_summit_fixes_17dec, test_live_pick_17dec, test_winchance_12dec and test_reach. No full-engine replay or broker trial was run. The separate checker re-read the original daily JSON, matched the candidate totals using decimal arithmetic within ₹0.01 and checked all listed source and tape hashes. Unit tests and matching arithmetic cannot establish future profitability.
