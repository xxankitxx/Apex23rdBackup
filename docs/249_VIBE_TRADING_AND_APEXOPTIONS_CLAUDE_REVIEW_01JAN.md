# Doc 249 · Would Vibe-Trading improve ApexOptions?

**Independent review brief for Claude** · 1 January 2027 · All times IST · ApexOptions `b487d380`

[Formatted PDF](249_VIBE_TRADING_AND_APEXOPTIONS_CLAUDE_REVIEW_01JAN.pdf) · [Evidence and hashes](evidence249/verification.json)

## 1. Decision brief

The clearest opportunity is to test how the current pair sells. A busier account earned more across six sessions, yet it lost ground on both days added since the original review.

> **Recommendation**
>
> Keep the all-in pair and the current evaluation round unchanged. Repair the opportunity recorder first. Then judge each entry or exit change against the same cash account. The observed differences below come from existing ApexOptions books. They do not measure the benefit of installing Vibe-Trading.

### How the new sessions changed the case

Net difference from the current pair in rupees after modeled charges. Each period starts every day with ₹1,00,000. The two periods have different lengths.

| Account | First four sessions | Next two sessions |
|---|---:|---:|
| PP · alternate exits | +19,771.76 | +3,600.57 |
| FD · wider pool | +52,246.57 | −13,067.83 |
| PF · fixed floor | −80,376.63 | −24,459.57 |

The earlier 27.6% PP and 72.9% FD figures describe relative increases in the first four days’ summed paper profit. They are neither returns on starting capital nor forecasts. I would withdraw any claim that a large improvement is likely. The proposed Vibe-Trading changes have no measured P&L yet.

### What needs an independent verdict

**Profit.** PP earned ₹23,372.33 more across 26 matching purchases. Both accounts lost 13 trades. Better exits remain plausible, but PP did not solve the largest losing day.

**Frequency.** FD took 59 trades against 26. It earned ₹39,178.74 more overall while accumulating 14 additional losses. Its three profitable opening reversals have a cash timing question.

**Learning.** The opportunity study could not calculate a single scheduled outcome for 69 priced observations. A missing answer says nothing about whether the trade would have won.

*Review dated 1 January 2027  •  First four sessions on 24, 28, 29 and 30 December 2026. Later sessions on 31 December 2026 and 1 January 2027. All times IST. No broker fills, new backtests or historical replays.*

## 2. Six sessions of paper cash results

The original four-day observation is preserved separately. The two later sessions let us check whether the same pattern continued. Neither period establishes a durable edge.

### Daily net P&L in rupees

| Date | Lead | PP | PF | P4 | FD |
|---|---:|---:|---:|---:|---:|
| 24 Dec | 18,631.08 | 27,363.59 | 216.44 | 12,058.77 | 12,058.77 |
| 28 Dec | 13,870.18 | 8,706.11 | −22,160.44 | 17,191.11 | 50,621.22 |
| 29 Dec | 35,958.18 | 46,643.12 | 23,447.00 | −19,585.55 | 55,315.71 |
| 30 Dec | 3,220.05 | 8,738.43 | −10,200.14 | −4,177.62 | 5,930.36 |
| First four | 71,679.49 | 91,451.25 | −8,697.14 | 5,486.71 | 1,23,926.06 |
| 31 Dec | −40,058.46 | −40,058.46 | −47,353.76 | −25,859.41 | −50,204.52 |
| 01 Jan | 20,674.81 | 24,275.38 | 3,510.54 | 5,428.23 | 17,753.04 |
| Next two | −19,383.65 | −15,783.08 | −43,843.22 | −20,431.18 | −32,451.48 |
| All six | 52,295.84 | 75,668.17 | −52,540.36 | −14,944.47 | 91,474.58 |

### The cost of taking more trades

| Policy | Trades | Losses | Loss % | Sweep ×2 |
|---|---:|---:|---:|---:|
| Lead · Pullback + Opening Range | 26 | 13 | 50.0% | 6 |
| PP · alternate opening exits | 26 | 13 | 50.0% | 7 |
| PF · fixed profit floor | 26 | 14 | 53.8% | 7 |
| P4 · two more source books | 34 | 16 | 47.1% | 9 |
| FD · broad pool with reversals | 59 | 27 | 45.8% | 22 |

*Sweep ×2 counts trades with modeled order-book coverage on both legs. A touch assumes execution at the displayed best price without confirming enough quantity. Both methods are paper estimates.*

P4 reduced the share of trades lost yet lost ₹14,944.47 overall. FD had the lowest loss rate of these five but the highest number of losses. Evaluate net profit, loss size, runners retained and consistency together.

**Other controls.** Earlier policy Y23 lost ₹47,445.39 over six days. PL, a late-entry filter, matched the lead on five available days. CP, a day-dependent exit plan, began 31 December. It lost ₹17,282.03 in two days, ₹2,101.62 less than the lead.

*The evidence file covers 231 exits across 43 account-days in eight paper accounts. These are overlapping decisions. Never add the accounts together as a portfolio.*

## 3. What changed on the same entries?

PP and the fixed floor matched all 26 lead purchases by exact time, contract and source. PP changes Opening Range exits. That lets us inspect seven trades directly.

| Entry IST | Lead sale | PP sale | Lead net ₹ | PP net ₹ | PP gain ₹ |
|---|---:|---:|---:|---:|---:|
| 24 Dec 10:00:13 | 10:26:48 | 10:19:52 | 13,338.30 | 23,260.96 | +9,922.66 |
| 28 Dec 10:05:26 | 10:09:23 | 10:09:23 | −11,473.16 | −11,473.16 | 0.00 |
| 28 Dec 10:19:47 | 11:09:41 | 10:44:17 | 22,998.89 | 17,834.82 | −5,164.07 |
| 29 Dec 11:21:24 | 11:34:27 | 11:31:33 | 14,911.63 | 25,596.57 | +10,684.94 |
| 30 Dec 11:09:11 | 11:41:39 | 11:39:12 | 5,482.29 | 12,151.46 | +6,669.17 |
| 31 Dec 10:07:58 | 10:09:43 | 10:09:43 | −8,347.04 | −8,347.04 | 0.00 |
| 01 Jan 10:08:21 | 10:11:40 | 10:38:21 | 7,491.12 | 11,091.69 | +3,600.57 |
| All seven |  |  | 44,402.03 | 70,115.30 | +25,713.27 |

All seven purchases also matched in lots. PP improved four outcomes, clipped one winner and tied twice. Its other 19 trades earned ₹5,552.87 versus ₹7,893.81. The ₹2,340.94 difference reduces the total PP advantage to ₹23,372.33. Earlier sales affect later buying power.

### The day this change could not save

On 31 December both the lead and PP lost ₹40,058.46. Six trades hit their stops. Five belonged to Pullback. The one Opening Range trade sold at the same time for the same ₹8,347.04 loss. A better Opening Range exit alone cannot address that cluster.

### Why the fixed floor deserves a different test

PF arms when the best premium reaches 10% above rule entry. It tests the bid for the entire position against a 3% line. A sale at that trigger can return less after costs. On 28 December the 09:45 lead winner of ₹16,032.28 became a ₹293.56 loss. On 30 December the 14:18 trade improved from ₹124.70 to ₹1,984.59.

> **Challenge for Claude**
>
> Check purchase prices, available depth, fees and lot counts before assigning the difference to exit logic. Identify the first changed action on every day. Include the profits forfeited by early exits and any later trades displaced by holding longer.

**Sources**  [PairConductor, 1955–1979](../apex/engine/conductor.py#L1955-L1979) · [Exit logic, 2122–2187](../apex/engine/conductor.py#L2122-L2187) · [Frozen round rules, 17–58](../apex/conductor/rounds.py#L17-L58)

## 4. The recorder lost every horizon result

Three daily opportunity journals contain 128 signals. Only 69 reached a priced observation. None produced a valid one-minute or three-minute net outcome.

| Recorded event | 30 Dec | 31 Dec | 01 Jan | Total |
|---|---:|---:|---:|---:|
| Worker starts | 10 | 2 | 1 | 13 |
| Resets | 5,462 | 3,012 | 3,205 | 11,679 |
| Signals / misses | 72 / 45 | 37 / 8 | 19 / 6 | 128 / 59 |
| Priced observations | 27 | 29 | 13 | 69 |
| Valid net outcomes / due | 0 / 54 | 0 / 58 | 0 / 26 | 0 / 138 |
| Controls shared by three studies | 49 | 80 | 57 | 186 |
| Longest history before entry | 14.51 s | 78.48 s | 17.37 s | — |
| Longest wait before abandonment | 11.92 s | 51.45 s | 7.78 s | — |

### The history requirement and the reset collide

The forecast needs four non-overlapping 60-second changes ending before the most recent 30 seconds. That requires at least 270 seconds. The longest observed interval from start or reset to any priced event was 78.48 seconds. Every model record showed zero usable blocks. Even the longest wait for a result ended before the first 60-second deadline.

A shared guard clears the detector, historical observations, repeat suppression and unresolved outcomes. Across the three files, 11,363 resets were labeled market data unavailable and 316 continuity breaks. Those labels combine several causes.

An exact timestamp join to the daily quote clocks matched 6,725 of the 11,363 data-unavailable resets. Of these, 5,690 had a futures print over three seconds old, 209 had a print ahead of publication and 826 had a print in range. The other 4,638 lacked a matching record. These checks cannot assign one cause to every reset.

> **What the numbers establish**
>
> The research component lost the ability to judge these opportunities. The live pair has a separate decision path. The files do not show 128 missed profitable trades or prove that this observer failure caused the lead to stay flat.

**Sources**  [Forecast, 31–69](../apex/static/forward234.js#L31-L69) · [Reset conditions, 83–127](../apex/static/forward234.js#L83-L127) · [Quote clocks, 23–69](../apex/engine/dashboard_evidence.py#L23-L69) · [Opportunity detection, 55–177](../apex/static/discovery234.js#L55-L177)

## 5. Keep valid evidence through a disruption

The proposed change separates permission to enter from the ability to evaluate an earlier paper observation. Live trading protections stay in force.

### A second problem with apparently successful tests

| Same 186 controls | Matched | Missed | Unknown | Total |
|---|---:|---:|---:|---:|
| Later purchase | 2 | 8 | 176 | 186 |
| Capped purchase | 2 | 8 | 176 | 186 |
| Protective sale | 5 | 0 | 181 | 186 |

The two matched later buys and two matched capped buys describe the same 31 December 25,150 put event in two books. Each recorded +₹237.36 versus control. Counting four wins would exaggerate the evidence. All five matched exit comparisons had zero difference.

A separate count retained the first signal per contract, then required 60 seconds from the prior retained sighting across resets. That left 38, 25 and 8 clusters by day. This sensitivity check does not establish how many of those 71 were eligible trades.

### Acceptance tests for a future repair

| Situation | Required behaviour | Fail the design if… |
|---|---|---|
| Stale futures input | Block new signals that require it. Record every failed check and both clocks. | The stale print becomes valid or the guard is weakened. |
| Due bid after a gap | Allow only an independent endpoint with verified identity, time, quantity and fresh depth. Flag the gap. | A stop, peak or first hit is inferred through missing observations. |
| Missing depth at deadline | Retain the original due time and allowed window. Record unknown when full coverage fails. | A later price is backdated or a missing outcome becomes zero. |
| Restart or contract roll | Keep an auditable decision ID, restart boundary and final disposition for each pending item. | An old bid or feature history crosses an unverified contract or session. |
| Repeated sightings | Link equivalent market events while preserving distinct purchase identities and account paths. | The same fill is counted as independent evidence. |

*Reconcile day totals over every process lifetime. Report the number eligible for measurement, the measured fraction, and missingness by market condition. Never require artificial 100% coverage.*

**Sources**  [Reset conditions, 83–127](../apex/static/forward234.js#L83-L127) · [Pricing and suppression, 140–196](../apex/static/forward234.js#L140-L196) · [Execution studies, 84–234](../apex/static/execution234.js#L84-L234)

## 6. What to borrow from Vibe-Trading

The upstream project connects conversational research, factor discovery, backtests and paper portfolios. The useful transfer is a way to test decisions and retain evidence.

| Verified upstream idea | What Apex already has | Adaptation for ApexOptions |
|---|---|---|
| Frozen inputs and research records | Frozen rounds and separate funded paper accounts. | Freeze candidate definitions, source hashes, dates and every trial attempted before judging results. |
| First divergence and control checks | Daily journals and an account comparison system. | Locate the first different action. If the control cannot be reproduced, label the comparison unresolved. |
| Incremental factor comparison | Weighted breadth, AVWAP, option flow, OI, S/R and seller-pressure evidence. | Add one feature at a time to an unchanged rule. Keep market, quantities, costs and opportunity set comparable. |
| Correlation regimes | Stock and sister-index readings. | Distinguish leadership concentrated in two stocks from agreement across several sectors. |
| Past-only splits and multiple-test checks | Round-level comparisons and a large exploratory search. | Freeze selection on earlier sessions. Exclude overlapping labels and document failed variants. |
| Review of trades and observed depth | Live option quotes, quantity-aware fills and fees. | Link each hypothetical order to a particular decision and book snapshot. Preserve unknowns. |

### Limits that matter for Nifty options

The upstream India equity engine models delivery on daily bars. The reviewed options portfolio engine uses theoretical prices and rejects additional option slippage. The depth bridge sets the instrument kind to equity. A daily symbol-level comparison could merge the two 25,400 put purchases on 30 December at 11:09 and 11:48.

Preserve ApexOptions’ option-chain identity, intraday clocks, full-quantity bid and ask checks, charges and execution sequence. The upstream research agent can help formulate and challenge hypotheses. Its presence alone provides no evidence of higher profit.

*Upstream revision ad56dc37b79c02b51910e308180e3fb792eacceb. The links below point to that revision. No external strategy was installed or executed.*

**Sources**  [Frozen inputs](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/frozen.py#L23-L44) · [First divergence](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/personal/divergence.py#L271-L284) · [Incremental factors](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/factors/incremental.py#L100-L137) · [Correlation regimes](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/regime.py#L29-L110) · [Past-only splits](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/quantlib/crossvalidation.py#L417-L489) · [Multiple testing](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/quantlib/multipletesting.py#L339-L488) · [India equities](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/engines/india_equity.py#L1-L27) · [Option execution limits](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/engines/options_portfolio.py#L250-L262) · [Depth comparison](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/portfolio/review_depth.py#L67-L99) · [Daily comparison](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/personal/comparison.py#L389-L423)

## 7. Seven questions before buying an option

Each proposed answer needs a measurable outcome. The existing pair follows the first eligible source while flat. Displaying these readings would not change entry logic on its own.

| Decision question | Information known at that instant | Test on later observations |
|---|---|---|
| 1  Is direction supported? | Futures movement, swing and session AVWAPs, range position and the relevant side’s confirmation. | Separate correct index direction from profitable full-size option sales. |
| 2  Who is participating? | Weight with and against the trade, missing weight, sector concentration and changing correlations. | Test the added information after accounting for current breadth, speed and volatility. |
| 3  Are sellers under stress? | Matched-strike OI changes, residual IV, opposite-premium weakness and replenishment at the bid. | Compare the same setup with and without the latest available OI. Measure entry delay. |
| 4  Can the premium run? | Current all-in ask, implied volatility, delta, gamma, theta, vega and the movement needed to break even. | Compare expected and realized full-size net moves over 60 and 180 seconds. |
| 5  Is this an expensive fill? | Ask depth, spread, top-level persistence and cost to buy every affordable lot. | Compare immediate, delayed and capped orders, including winners missed. |
| 6  Will it stagnate? | Whether earlier favorable futures moves translated to an executable bid increase for this strike. | Predefine a cost-aware non-mover threshold and horizon. Include any rejected runner. |
| 7  Should we still hold? | Current net bid, prior full-bid peak, deterioration in flow, S/R and constituent support. | Compare selling on the next valid bid with the original exit, including later displaced trades. |

### Avoid counting one market move several times

For each factor, compare the original decision with the same decision plus just that feature. Split results by source book and market condition. A factor that merely repeats the direction score should receive no additional vote without independent evidence.

> **Probability must answer a precise question**
>
> A 20% premium touch before the stop, a positive full-size net bid at 180 seconds, and a profitable booked trade are different events. Label the target, horizon, sample size and missing fraction separately. Fit probabilities on earlier sessions and compare forecasts with subsequent frequencies.

**Sources**  [PairConductor, 1955–1979](../apex/engine/conductor.py#L1955-L1979) · [Opportunity detection, 55–177](../apex/static/discovery234.js#L55-L177) · [Forecast, 31–69](../apex/static/forward234.js#L31-L69) · [Incremental factors](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/factors/incremental.py#L100-L137)

## 8. Test whether a move can pay for itself

These are proposed tests. The equations do not predict a guaranteed return. Each calculation needs aligned timestamps, consistent units and an explicit missing-data state.

### 1   How concentrated is the apparent support?

`aᵢ = wᵢ × max(d × rᵢ, 0)     •     pᵢ = aᵢ / Σa     •     Effective count = 1 / Σpᵢ²`

Use a completed return interval with index weights known at that time. Set d to +1 for a call and −1 for a put. Calculate over the same verified constituents. If total support is zero, the effective count is undefined. Report missing weight separately.

Five equal contributors give five. If two stocks each supply 40% of favorable contribution and four supply 5% each, the effective count is about three. This measures concentration. To check independence, compare sector direction and changes in signed stock correlations over two disjoint trailing windows. Strong negative correlation is not bullish agreement.

### 2   Is the option converting movement into premium?

`Expected premium change ≈ Δ × ΔS + ½ × Γ × (ΔS)² + Vega × ΔIV + Θ × Δt`

Use only Greeks known at the start of a completed interval. Match the underlying to the pricing model. Express IV in the same units as vega and time in the same units as theta. For an advance forecast, use scenarios known at entry. Future realized IV belongs only in retrospective attribution.

Compare predicted premium change to both the midpoint and executable bid. If only the full bid weakens, inspect depth and spread. If midpoint and bid repeatedly lag a favorable move beyond earlier noise, test for weak premium response. Do not treat either pattern as proof of seller intent.

### 3   Did the account acquire a sellable profit?

`Net at time t = Q × full bid VWAP(t) − sale fees(t) − actual purchase debit`

Q is the entire held quantity. VWAP here means the average across bid levels required to sell that quantity. Purchase debit includes the purchase fee. Insufficient depth leaves this measurement unknown. The best observed net is a diagnostic, never a hypothetical fill at the peak.

> **Worked illustration only**
>
> Suppose 520 units cost ₹100 each, plus ₹48 to buy and an assumed ₹150 to sell. A full bid of ₹100.25 gives ₹130 before charges and a ₹68 net loss. Break-even is about ₹100.381 before tick rounding. A rising last price alone is insufficient.

**Sources**  [Forecast, 31–69](../apex/static/forward234.js#L31-L69) · [Execution studies, 84–234](../apex/static/execution234.js#L84-L234) · [Correlation regimes](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/regime.py#L29-L110) · [Changing correlations](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/factors/zoo/academic/corr_rewire.py#L6-L34)

## 9. When should the pair take an extra trade?

FD is a wider set of policies. Its result cannot tell us what adding a single reversal to the pair would have earned. Start with decisions where the account was actually available.

### Three opening reversals worth challenging

| Day | Bought at IST | Sold at | Next purchase | Net ₹ | Basis |
|---|---|---|---|---:|---:|
| 28 Dec | 09:40 · 25,200 CE | 09:45:32 | 25,350 PE | 28,997.18 | S / S |
| 30 Dec | 09:35 · 25,600 PE | 10:03:15 | 25,450 CE | 11,771.36 | S / S |
| 01 Jan | 09:31 · 25,250 PE | 09:33:10 | 25,150 CE | 6,594.20 | T / S |
| Total |  |  |  | 47,362.74 |  |

*CE denotes a call, PE a put. S denotes a sweep and T a touch. Each orbfade sale shares the precise recorded timestamp of the replacement Pullback purchase, including fractional seconds.*

The code checks replacement readiness and sale depth. A same-timestamp handover leaves a material question under all-in sizing. Would the next ask still have been available after selling and releasing cash? Insist on a fresh full ask after release in a separate stress comparison. Recalculate whole lots, charges and the downstream cash balance.

### What a failed-break experiment should compare

For a call, identify a previously established support area, an unsuccessful break below it, recovery inside the range, broadening stock participation and an improving full-size call bid. Mirror the sequence for a put. Add OI evidence as a separate test. Treat forced covering as a hypothesis because the feed does not reveal trader identity.

Count the setup only when the pair is free and its existing safety conditions allow entry. Record conflicting source signals and the cost of missing the next trade. Include the unsuccessful examples. The 30 December 12:43 fade60 call lost ₹8,636.21 in the FD journal despite the apparent opportunity during a quiet period.

> **Failure condition**
>
> Reject the claim of incremental profit if it relies on counting the same cash twice, assuming an unconfirmed replacement price, ignoring losses during quiet periods or selecting the three winners after seeing their outcomes.

**Required comparison.** Count extra net profit per eligible idle session, losses added, lead signals displaced and net change after the best day is removed. Preserve existing AVWAP confirmation rules. No time-of-day exclusion is proposed.

**Sources**  [Takeover checks, 801–862](../apex/engine/conductor.py#L801-L862) · [Opportunity detection, 55–177](../apex/static/discovery234.js#L55-L177) · [Execution studies, 84–234](../apex/static/execution234.js#L84-L234)

## 10. Cheaper entries and better-timed exits

Buyers have to pay an ask and eventually sell to a bid. The rule price may describe a correct forecast without representing the account’s actual opportunity.

| Lead reconciliation in rupees | Original four days | All six days |
|---|---:|---:|
| Rule-price result | 85,624.50 | 69,166.50 |
| Purchase price difference | −5,889.00 | −6,233.50 |
| Sale price difference | −3,562.00 | −3,393.00 |
| Modeled fees | −4,494.01 | −7,244.16 |
| Account net | 71,679.49 | 52,295.84 |

These are net differences including favorable executions. The first four sessions contained 13 touch-involved trades out of 15. Across six sessions it was 20 out of 26. The fee and execution gap cannot be booked as recoverable profit.

### Experiment 1   Buy now or wait for a better ask

Use the first eligible full ask as one control and a predeclared later or capped ask as a second policy. Keep one all-in position. Recalculate the largest affordable whole-lot quantity and reprice the eventual sale. If the cap never fills despite adequate observation, count the missed trade, including the lost upside. Unknown depth is a different state.

On 28 December the 09:45 winner and 10:14 loser had adverse purchase differences of ₹2,808 and ₹2,548. A price cutoff could have removed both. Compare both outcomes and track subsequent trades that either action made unavailable.

### Experiment 2   Exit when the original premise weakens

Test just one addition to the existing protection study. At the first verified failure of premium response, compare a sale at the next full bid with the original exit. Separate weakening underlying participation from a widening spread. Measure losses avoided, early sales of runners, winners turned into losses and downstream opportunity cost.

> **Why runner retention is essential**
>
> Subtracting the lead’s three largest winners leaves −₹12,560.04 across the six days. This is a concentration diagnostic with other results held fixed. It does not reconstruct an account that skipped those trades.

**Sources**  [Execution studies, 84–234](../apex/static/execution234.js#L84-L234) · [Exit logic, 2122–2187](../apex/engine/conductor.py#L2122-L2187) · [Depth comparison](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/portfolio/review_depth.py#L67-L99) · [NSE derivatives order matching](https://www.nseindia.com/static/products-services/equity-derivatives-trading-system)

## 11. How a promising result can fail

Separate exploration from a decision to change the live account. The earlier search helped generate ideas, but part of its selection process had already seen the evaluation period.

### Recheck the evidence behind Doc 244

**Selection leakage.** In count.py, full-period data affect trade-count eligibility, the profit order used to discard near-duplicates, the components of larger combinations and some tie priorities. The code also requires a second-half result before ranking the first half. Its reported 20 profitable groups out of 20 versus zero out of 20 is not a clean test on untouched sessions.

**Opening-range identity.** An original same-side trade elsewhere in the day can qualify a corrected variant. Conditions can come from a same-side entry less than five minutes before or after the corrected time. That does not prove the stock condition was known when buying. The 83% cut is exploratory and uses available weighted heavyweights.

**Different price basis.** Doc 244 uses an estimated 0.52 percentage points for ordinary trades and no whole-lot rounding. Compare those estimates separately from the funded paper cash paths here. Docs 245 and 246 also record strong results for some random controls. A high winning-day percentage can conceal severe losses.

### A stronger test for every new idea

| Step | Required evidence |
|---|---|
| Before selection | Fix the objective, dates, alternative, event grouping, costs, fill deadlines and runner definition. Log all attempted variants, including failures. |
| During development | Choose eligibility, deduplication and tie order only on earlier sessions. Remove overlapping labels at the boundary. Compare similar-frequency controls. |
| Before promotion | Use untouched future sessions. Report paired net, losing days, largest loss, number of losses, 20% runners kept, missing coverage and sensitivity to touch estimates. |
| After evaluation | Keep the negative results. If rules change, assign a new version and future evaluation period. Do not pick the best variation retroactively. |

*Vibe-Trading provides distinct tools for past-only training and for summarizing slices of one completed run. Its Sharpe-based overfitting statistic cannot validate a fewest-loss objective by itself.*

**Sources**  [count.py, 18–94](../research/fewest30dec/count.py#L18-L94) · [conditions.py, 17–27](../research/fewest30dec/conditions.py#L17-L27) · [Breadth, 325–342](../apex/engine/weather.py#L325-L342) · [R-003, 59–67](../apex/engine/rules.py#L59-L67) · [Past-only splits](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/quantlib/crossvalidation.py#L417-L489) · [Window summaries](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/validation.py#L249-L265) · [Multiple testing](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/quantlib/multipletesting.py#L339-L488) · [Bailey et al., backtest overfitting](https://doi.org/10.2139/ssrn.2326253)

## 12. What to build first, if approved

Repair the evidence before testing more signals. Keep the all-in option-buying account, one position at a time, without new time restrictions, changes to sizing or automatic switching.

| Order | Workstream | Evidence needed to move forward |
|---|---|---|
| 01 | Repair outcome tracking | Every signal has a traceable end state. Checks prove that an unrelated predictor outage cannot invalidate a separately verifiable endpoint. |
| 02 | Opening Range exits | Compare PP against the same entries. Break down first divergence, runner losses, depth certainty, capital changes and worst-day results. |
| 03 | Entry quality and stagnation | Estimate the chance of reaching a sellable profit at fixed horizons. Evaluate cheaper purchases against missed runners. |
| 04 | Additional reversal entries | Evaluate a single setup while flat, with opposing signals, cash release and later opportunities included. |
| 05 | Leadership and breadth | Require incremental information over the existing factors, conditional on volatility and prior movement. |
| 06 | Exit deterioration | Test an observed decline in premium response against source exits, PP and existing protection measurements. |
| 07 | Research discipline | Version every decision and check selection leakage throughout all six steps. Keep trading authority with the owner. |

### Keep research out of the live price path

The engine continues to process trades. A separate consumer can read completed publications, and after-close analysis can use closed journals. Keep external models, network requests and expensive correlation work outside the quote callback. Compare processing time, sequence gaps, recorder drops and price age with the same load before claiming latency safety.

### What the dashboard should explain

LIVE should distinguish current full-size proceeds, dated historical bids and unavailable measurements. Explain what changed since entry and whether it supports holding. Evolution should show unique opportunities, missing outcomes, probabilities versus observed frequencies, matched policy differences, clipped runners and displaced trades.

*Round 1 began 29 December. Its 20 scheduled dates, minimum 15 clean common sessions and minimum eight differing days remain in force. Only four of the six dates fall in that window. CP is outside its registered five challengers. No promotion is proposed here.*

**Sources**  [Frozen round rules, 17–58](../apex/conductor/rounds.py#L17-L58) · [Round assessment, 415–538](../apex/conductor/evolution_round.py#L415-L538) · [CP exit and goal, 2188–2253](../apex/engine/conductor.py#L2188-L2253)

## 13. Claude’s audit brief

Verify the claims against raw files and the pinned source. Report evidence even when it contradicts this document. Keep the audit read-only and run no historical replays.

### Reconstruct the comparison independently

**01  Cash.** Read `data/paper/<account>_<date>.jsonl` for the dates on page 2. Pair entry and exit events in sequence. Confirm book, instrument and exact timestamps. Sum net_rs in decimal rupees and reconcile each exit’s capital against ₹1,00,000 plus the running daily net. Cross-check `data/paper/<date>.json`. Count touch and sweep coverage separately.

**02  Decisions.** Match PP and PF to the pair by purchase time, key and source. Check lots and cash separately. Recompute all seven PP differences and the downstream effect. Verify the three orbfade sale timestamps against the next purchase. Challenge whether the replacement could have been paid for and filled.

**03  Evidence.** Read all lines of `data/evidence/opportunity-<date>.jsonl`, including starts before the final worker. Join signals and outcomes by ID and horizon. Join each comparison by book, contract and t_in. Check all three arms share the same controls. Match data-unavailable resets to quoteClock at identical publication times only.

**04  Research.** Audit the selection order in Doc 244, inspect later Docs 245–246 and distinguish records created before and after the proposal. Check which Vibe-Trading functions support the suggested methods and identify omissions already covered by ApexOptions.

### Return one verdict per material claim

Use **verified**, **partly supported**, **contradicted** or **unverifiable**. Give the precise file and line, source record or calculation, what the error changes, and the smallest correction. State which experiments deserve priority, which would duplicate existing work and what result would disprove each proposed benefit.

*Account IDs for reproduction are conductor, conductor_pp, conductor_pf, conductor_p4, conductor_fd, conductor_y23, conductor_pl and conductor_cp. Financial fields in the JSON appendix preserve source precision. Each input is identified by relative path and SHA-256.*

> **Scope and accompanying evidence**
>
> ApexOptions working tree reviewed at b487d380. The companion JSON contains the source hashes, per-day accounts, matched purchases, selected reversal events and observer counts. Compare it against the original inputs. Do not edit code, change settings, run replays, connect to a broker or promote a book.

**Sources**  [Doc 249 evidence](evidence249/verification.json) · [30 December review](VIBE_TRADING_AND_APEXOPTIONS_30DEC_2026.md) · [Doc 244](244_FEWEST_LOSSES_WHICH_BOOKS_AND_CONDUCTOR_30DEC.md) · [Doc 245](245_CAN_IT_WIN_ALMOST_EVERY_DAY_30DEC.md) · [Doc 246](246_SWEET_SPOT_SEARCH_450_MECHANISMS_30DEC.md) · [Vibe-Trading ad56dc37](https://github.com/HKUDS/Vibe-Trading/tree/ad56dc37b79c02b51910e308180e3fb792eacceb)
