# Why ApexOptions is not improving reliably, and the decision system it needs next

Prepared for Ankit and Claude, 15 November 2026. Code reviewed at `c489e61b84f006cc65a0d941f26026691a1a6300`. Read alongside docs 60, 61 and 62. This report supersedes the affected conclusions of my earlier doc 57; corrections are explicit below.

**Main conclusion:** ApexOptions has a large measurement and research apparatus, but its live account still expresses a narrow set of entry behaviours. It does not yet have a validated, coherent process that turns the information it collects into the relative economic value of buying, continuing to hold, exiting, or waiting. More indicators, more books and longer replays do not supply that missing process. Several proposed sophisticated mechanisms already exist in shadow. The next advance should be a shared, executable-option decision layer built around those mechanisms, with independent entry families, calibrated time-to-work, and causal account allocation.

There is no demonstrated new profitable strategy in this report. There are verified implementation facts, new reproducible negative experiments, and specific proposals with tests capable of rejecting them. Calling a trading proposal foolproof would conceal precisely the uncertainty this project needs to measure. The aim is a design Claude can implement and challenge concretely, rather than another list of attractive names.

## 1. What is actually wrong today

| Finding | Evidence and consequence | Necessary response |
|---|---|---|
| Measurement is much broader than live action | The Forecast Lab is a separate, display-only process. `apex/forecast_lab/live.py`, `apex/static/index.html:97–121`, and the live Conductor path make this explicit. A better forecast does not itself change the champion's trades. | Evaluate a frozen forecast-to-action policy separately. Do not imply the forecast already improves the account. |
| The live pool remains concentrated in related c20 behaviours | Docs 62's pool description and c20 strategy inheritance. Multiple siblings can disagree over a veto while sharing the underlying pullback trigger. | Measure distinct entry episodes and mechanisms, not the count of books. Add independently justified admission paths. |
| The account does not select by current opportunity value | `apex/engine/conductor.py:182–225`: eligible candidates are collected in priority order and `eligible[0]` wins. The live `admit()` returns `None`. | Preserve this as the control. Test a causal candidate selector using only candidates available now. |
| Sophisticated strike mathematics can be inactive | `apex/engine/council/c20_08.py:62–83`: an approximate expected-return calculation is overwritten by `-abs(delta-target)` when `dt > 0`. | Trace effective overrides for each family. Compare executable economic strike selection with the actual target-delta control. Simply deleting the override is not a validated improvement. |
| The champion is intentionally sticky | `apex/config.py:508` names Conductor as owner; line 578 sets `LEARN_DECIDE=False`. `learning.py` preserves record-only decisions. | Explain that this is configuration/governance, not an autonomous learner becoming steadily better. Do not silently switch it on. |
| Entry, holding horizon and exit objective are insufficiently unified | The normal base ladder allows 5,400 seconds; short-lived information may decay much earlier. There are rent-trail and stall shadows, but no universal validated estimate of remaining conditional trade value. | Give every entry a thesis, expiry of that thesis, failure condition and suitable holding policy. |
| Research evidence is not yet interchangeable across harnesses | Docs 60–62 document theta, stale-price, look-ahead, exit, cache and account differences. Different baselines have materially different results. | Establish event-level parity and pricing provenance before another large search. |
| Search breadth exceeds independent evidence | Doc 60 reports 4,217 variants and no candidate passing every final requirement. Reusing the same sessions for diagnosis makes them development data. | Freeze a small number of mechanism tests and accumulate new forward evidence. |

The system can be silent for at least five different reasons: no admitted mechanism describes the move; its trigger has not completed; data or execution quality blocks entry; the account is already occupied; or a candidate loses priority. These require different remedies. “The market moved afterwards” does not identify which remedy would have made money at the time.

**The missing operational statistic is an opportunity funnel:** data-valid time → observable episodes → candidates → admitted candidates → affordable/fresh orders → fills → profitable executable outcomes. Count each rejection reason and time spent in each state. Existing Conductor logs provide part of this, but a unified ledger must include events that never become a book trigger.

## 2. What docs 60–62 establish, and what they do not

### 2.1 Substantial work was done; several conclusions were invalidated by implementation errors

Doc 60 describes an extensive search across trend, reversion, heavyweights, sister indices, Greeks, option dynamics, order flow, machine learning, and exit variants. This was not merely one neglected indicator. Its corrected finalist results still fail the full acceptance standard. In particular, the fade families that looked attractive in selected recent periods did not establish reliable holdout profitability. I do not recommend promoting them on those results.

Doc 61 fixes important defects: theta units differed by about 3.84 times in affected fastlab paths; gaps and stale exits were mishandled; normal delta-scaled trailing differed; expiry flattening differed; cache invalidation was incomplete; and summing trade returns was not the same as daily all-in account return. These are material valuation and strategy differences. A large sample of results computed under the wrong mechanics is not stronger evidence than a small correct sample.

The reported 107/107 ladder-versus-class exit checks are useful implementation evidence. They do not establish complete strategy, entry, live-fill, restart, or account parity, and they do not establish an edge. This report does not claim to have rerun all of doc 61's tests.

### 2.2 A research pool is not automatically the live account

I inspected `data/research/14nov/agents/r2_harness_fix/arena_fixed.py`; its SHA-256 matches the copy in `data/research/14nov/work/arena_fixed.py`.

At lines 341–395, its champion-priority experiment consumes the champion's standalone entry/exit arrays. An add-on cannot occupy a champion interval, and an existing add-on is sold at the next champion fill second with reason `PREEMPT`. The original champion trades are then preserved.

This is **not automatically proof of signal look-ahead**: a real system can monitor a shadow champion and decide to switch when its trigger arrives. However, the experiment assumes a policy and same-second liquidation/entry mechanics that the live Conductor does not implement. In particular, reacting at a champion's observed fill is not the same as selling the old position, releasing capital, and receiving an executable new fill. It also preserves standalone champion sizing/results rather than necessarily rebuilding the changed capital path.

Treat this as a conditional research comparator, not deployable account profit. A realizable version must emit the champion trigger causally, sell the held option at a subsequent available quote, release capital, revalidate the new order and affordability, and fill afterwards. Report slippage, missed replacements and displaced winners. Compare it with both first-trigger and same-tick-priority accounts. Do not reject every add-on because it displaces a future champion winner; that future winner was not known when the add-on arrived.

### 2.3 Historical evidence has several different meanings

Keep four result classes separate:

1. Recorded fresh bid/ask outcomes with explicit receive-time and execution assumptions.
2. Live paper outcomes under the owner's LTP convention.
3. Minute-history outcomes with completed-minute information and reconstructed prices.
4. Model-priced or fallback-priced outcomes.

`arena_fixed.py` can fall back to model prices for a missing strike. That may be useful for exploratory coverage, but a result containing it must not be labelled an entirely real-option-price validation. The fallback count and contribution must be visible. Its early-session basis fallback also deserves a day-by-day audit: using a full-day basis when the opening basis is unavailable is not causal for a live entry. This report identifies the fallback path; it has not quantified affected finalist trades.

A minute close cannot validate a two-second lead–lag edge. Conversely, a short collection of second-level tapes cannot validate year-round robustness. Use each dataset for the question it can answer.

### 2.4 One remaining exit-dependency issue deserves a targeted fix

`apex/engine_main.py:683–695` still returns before stepping books when neither the futures reference nor its index fallback is finite. The new log explicitly says that no exits, including time exits, are checked. Doc 61 improved visibility; it did not remove this dependency.

Missing underlying information should prevent new directional entries and underlying-dependent exit calculations. It should not necessarily disable a clock-based liquidation or a premium stop when the held option itself has a fresh executable quote. Separate an independent position-risk/clock step from the alpha/data-reference step. If the option also lacks a usable quote, retain a pending liquidation intent, expose the lack of execution, and fill only under the declared recovery policy. Never invent a current fill.

Test the exact case of a missing futures/index reference with a fresh held-option bid, and the case where all three are missing. This is a concrete reliability improvement, not an explanation proven to account for the historical losses in this report.

### 2.5 Corrections to my earlier review

* The live paper system uses LTP fills by owner choice. My earlier statement treating its recorded fills as bid/ask fills was wrong. Doc 61 quantifies the difference and retains LTP. Keep that convention intact while publishing a separate execution-sensitive comparator.
* Old expiry results affected by fastlab theta and other corrected mechanics are provisional. Do not use my earlier aggregate expiry losses as a current verified baseline.
* The old extra 60-second cooldown issue was corrected in the relevant arena path. It is not a fresh unresolved finding.
* Earlier enthusiasm for fade variants must be withdrawn as a promotion recommendation in light of doc 60's corrected holdout results.
* My earlier direct exit overlays compare recorded trades with quote-based alternatives and do not reconstruct a full alternative account. They are diagnostics, not estimates of deployable account improvement.

These corrections matter more than defending an earlier conclusion.

## 3. New experiments: can the captured cross-asset data simply produce more profitable entries?

I wrote and ran `research/audits/multi_asset_opportunities.py` and `research/audits/multi_asset_ablation.py`. Outputs are in `data/research/multi_asset_opportunities/`. No live strategy, pool, owner selection or order path was changed.

### 3.1 Event study specification

The study covers 18 recorded sessions, 19 October–13 November 2026. It uses as-of snapshots, quote-age filters, fresh stock observations, and a stable Bank Nifty futures / Fin Nifty index series. The underlying reference is a median synthetic forward from fresh near-strike call/put pairs. At least three valid pairs are required. This is an approximation, not an exchange-reported executable forward.

Eight event families include a price-only control. Signals require two successive qualifying observed seconds, a five-minute refractory period per family and side, and a 09:45–15:05 decision window. The contract is the nearest ITM strike **at decision time**. Entry uses the next qualifying fresh ask after 1, 5 or 15 seconds, with at most five additional seconds of waiting. Exit uses a fresh bid after a fixed 3-, 5- or 10-minute holding interval, again with bounded waiting. No future strike selection is used.

The study deliberately does not inherit champion triggers or its long exit ladder. It asks whether these simple mechanisms contain readily monetizable information under a different entry population. It does not enforce every production eligibility rule, including the live Greek-based delta gate; it is not a production strategy replay.

There were **8,481 candidate events and 75,548 valid event/delay/horizon outcomes**. The latter are repeated scenarios, not independent trades. Across all scenarios, 72 attempts lacked a qualifying fresh entry and 709 lacked a qualifying fresh exit. I checked unique outcome keys, positive prices, entry timing, exit timing and maximum wait invariants.

### 3.2 Results at a five-minute horizon, one-second initial delay

Mean return is percent of option premium, ask-to-bid, before brokerage, taxes, impact or extra slippage. “Early” means the first 12 sessions; “later” means the final six. Both are reused historical data, **not untouched holdouts**.

| Event family | Early events | Early mean | Later events | Later mean |
|---|---:|---:|---:|---:|
| Own-price momentum control | 1,046 | -0.733% | 520 | -0.092% |
| Heavyweight thrust | 957 | -0.639% | 481 | -0.246% |
| Broad bank/non-bank participation | 948 | -0.600% | 481 | -0.334% |
| Sister-index thrust | 809 | -0.469% | 452 | -0.018% |
| Uncalibrated heavyweight catch-up proxy | 108 | -1.523% | 78 | -0.449% |
| Compression release | 386 | -1.091% | 188 | +0.633% |
| Breadth reversal | 374 | -1.087% | 194 | -0.675% |
| Sector rotation release | 916 | -0.742% | 476 | -0.332% |

The compression result is a research lead, not a winner: it reverses sign across the periods, its later median remains negative, and its later win rate is approximately 48%. Selecting it after viewing this table spends the sample.

Across all families, five-minute mean outcomes were negative at all three entry delays in both periods. That aggregation contains overlapping events and is descriptive only. It does not establish that every possible cross-asset strategy fails. It does establish that “connect the heavyweights and sisters and follow them” is inadequate as an implementation recommendation.

### 3.3 Does adding those features help a common predictive task?

I used expanding prior-day training after eight initial sessions, one fixed Ridge specification, a common complete-feature event population, day-balanced training weights, and five-minute option-return labels. There was no hyperparameter search. Training targets were clipped at ±30%; evaluation targets were not. The ten evaluation days contain 4,543 overlapping events. A fixed predicted-return gate of +0.5% produced:

| Inputs, plus family/clock/expiry context | Prediction/outcome correlation | Selected events | Selected mean outcome |
|---|---:|---:|---:|
| Own market only | -0.021 | 62 | -3.037% |
| Own market + heavyweights | -0.028 | 337 | -1.543% |
| Own market + heavyweights + sisters | +0.008 | 625 | +0.126% |

The final row does not prove profitability: its whole-population correlation is near zero, its selected events overlap, the selection count changes substantially, charges/impact are absent, and account sequencing is absent. Adding even 0.2 percentage points of additional average round-trip friction would erase that selected mean. This is a sensitivity illustration, not an estimate of actual charges.

This experiment also does not test the best possible nonlinear model. Its purpose is to prevent us claiming that the missing feature connection alone obviously supplies a large edge. The next experiment needs better economic targets, timing and conditional mechanisms, rather than a larger neural network on the same labels.

## 4. How to use the data more intelligently

### 4.1 Separate genuine information from duplicated observations

The recorded 14-stock Nifty subset carries approximately 61.36% of the configured index weight. The five bank stocks contribute 29.52 percentage points: almost half of the tracked subset. Some configured weights are estimates. A strong bank-stock basket, Bank Nifty and Fin Nifty are therefore not three independent confirmations.

Maintain two different quantities:

* **Partial index contribution:** index level × sum of constituent weight × constituent return. This estimates the contribution of observed constituents, without pretending to observe the whole index.
* **Normalized basket return:** the same weighted move divided by observed weight. This describes the behaviour of the tracked subset, not its literal contribution to the full index.

Publish fresh coverage, bank/non-bank coverage, concentration and weight version alongside both. A normalized move can change because the valid-stock set changes. Require matched constituent membership when interpreting acceleration or recruitment, or explicitly decompose the membership effect.

Fit cross-asset residuals against own-market movement and overlapping sector exposure using prior data. Use a small regularized model first. A residual should mean “movement not already explained by information the option market has priced,” not merely “one scaled line is above another.” Coefficients need uncertainty and stability diagnostics; fixed coefficients are a valid control, not a permanent truth.

### 4.2 Respect the information clock

Each feature needs value, observation time, receive time where available, age, coverage, units, and source. Preserve missingness. OI polled around 90-second intervals cannot be described as a live two-second order-flow confirmation. Snapshot depth and signed volume are imperfect flow proxies; they do not reveal cancellations, hidden orders, or institutional intent reliably.

An event must exist using the information received before the decision. In particular, resampling must not expose a minute's eventual close before that minute ends. Fast information should be tested for decay at realistic 1/5/15-second delays; information that disappears before the engine can act is not deployable alpha.

### 4.3 Use Greeks to price a proposed action, not to manufacture direction

A local option-price decomposition is:

`change ≈ delta × forward_change + 0.5 × gamma × forward_change² + vega × IV_change + theta × elapsed_time + residual`

Units and conventions must be explicit. For larger moves, near expiry, and changing volatility, reprice the option under joint forward/volatility scenarios rather than rely on this local expansion. Include surface skew, strike, quote quality and time to expiry.

Delta describes sensitivity; it does not predict the next move. Gamma describes curvature; positive gamma does not mean an unhedged long option is profitable. Historical realized variance divided by implied variance is not a substitute for forecasting the future path. A delta-hedged variance argument cannot be transferred unchanged to a directional, unhedged, all-in call or put.

The useful question is: **given this observable event, does the distribution of future executable option bids justify paying this ask, over the horizon on which the event is expected to work?**

## 5. Proposed architecture: event → economic value → action → evidence

This is a proposed research and shadow architecture, not a claim that these models have already earned deployment.

### 5.1 One decision record shared by strategies, replay and UI

Create an immutable record for every material candidate/state change:

```text
decision_id, timestamp, data/model/policy versions
quality: ages, coverage, blackout, available instruments
event: family, episode_id, side, onset, confirmation, expiry, invalidation
evidence: own move, independent sector residuals, participation, flow proxies
contracts: bid/ask, spread, depth, IV/Greeks, allowed delta, integer affordability
forecast: action-specific payoff distribution, horizon, uncertainty, support count
decision: buy / wait / hold / sell; winning candidate; rejected alternatives
reason_codes, active guard, next observable condition that changes the decision
execution: request, acknowledgement/fill timing, realized price, quality flags
```

Forecast estimates must remain unavailable until a model exists and passes calibration checks. Do not populate them with arbitrary confidence constants. Evaluate cheap event detectors first; value a bounded number of candidate contracts only when an episode changes. Keep fitting outside the hot loop and measure p95/p99 decision latency.

This record fixes three practical gaps: it explains silence; it makes live/replay differences localizable; and it makes the commentary an explanation of the actual action rather than a second trading persona.

### 5.2 Diverse entries without a universal confirmation bottleneck

Keep the existing pullback as one control. Test these distinct admission paths using existing implementations where appropriate:

| Mechanism | Existing work to reuse | Specific advance worth testing | What would falsify it |
|---|---|---|---|
| Persistent impulse without pullback | Heavyweight thrust, momentum and compression studies | A newly broadening move with independent non-bank participation, measured persistence and remaining option value after the initial repricing. Enter on confirmed continuation without waiting for a 50–75% retracement. | No incremental net option return over a matched own-price/volatility control; benefit disappears after ordinary latency. |
| Cash/stock-futures transmission | `gen3.py` S01 | Estimate residual transmission by sector and time scale, then require evidence that the target option has not already fully repriced. Compare residual-based events with own-price-only events at the same rate. | Residual is explained by stale cash, basis/roll, or own-price movement; no executable residual edge. |
| Breadth recruitment and leadership transfer | `gen2.py` N06, `gen3.py` S03 | Model the sequence of previously opposing groups joining, with stable constituent coverage and conditional future option payoff. Distinguish genuine recruitment from one dominant bank continuing alone. | Same performance after removing group sequence or after matching own-market momentum; coverage churn explains the signal. |
| Failed break and acceptance back inside | Existing failed-break/fade searches and N01 reversal | Distinguish a mere large move from a failed auction: break, inability to progress, observable return inside a prior boundary, then acceptance. Freeze the boundary before the event. | Improvement comes only from retrospectively chosen extremes or a particular threshold sweep. |
| Absorption followed by release | `gen2.py` N01 release/reversal | Keep release and reversal separate; estimate whether pressure produces progress, and use fresh option response to distinguish absorbed flow from tradable release. | Snapshot proxies fail after controls for price movement and data frequency; market-order costs consume the effect. |

The novelty is not the names. Most already exist. The advance is a conditional, executable-option valuation and family-specific lifecycle on top of the existing event machinery, with comparisons that isolate the extra information.

Do not make every entry require every indicator to agree. A reversal can rationally begin while broad momentum is still negative. A continuation has different confirmation requirements. Shared hard gates should cover data validity, execution eligibility and account constraints; predictive evidence belongs in the family-specific model.

A continuation candidate and a reversal candidate can coexist. A selector must compare their net value and uncertainty, or stand aside if neither is supported. It should not turn the number of agreeing panels into a vote count.

### 5.3 Learn the value of the option action directly

Build event-conditioned labels at a small, predeclared set of horizons, for example 30/120/300/900 seconds, adjusted to each mechanism's intended life. These are research horizons, not recommended live parameters.

For each eligible contract and entry event, record executable return paths, maximum adverse/favourable excursion, time to first material progress, time to target/invalidity, and unresolved/censored outcomes. Never turn a missing exit quote into a zero return or silently omit all difficult episodes. Retain a quality outcome and analyze sensitivity to exclusions.

Begin with regularized distributional or quantile models and a simple discrete-time survival model. Predict the probability of progress before invalidation, and conditional remaining value. Use pooled parameters with limited family interactions to avoid fitting separate elaborate models to tiny samples. Compare with constant-by-family and own-price-only baselines.

A forecast of the index is an intermediate feature. The target is a net option payoff under a **specified exit policy**. If the exit changes, the action-value labels change. Keep entry tests under a fixed exit initially, and exit tests under fixed entries, before a joint account test. Otherwise it is impossible to tell where an apparent improvement came from.

Define an admission score in account currency:

`estimated net payoff − uncertainty allowance − explicit tail-risk penalty`

Report its components rather than hide them in an unexplained score. This is a design objective, not a licensed formula with known coefficients. Estimate uncertainty by session/episode blocks and use conservative floors for sparse regimes. A negative result should remove a family or narrow its domain, not trigger another unrestricted parameter sweep.

### 5.4 Choose the contract economically

For the same event, compare the permitted ATM/ITM contracts using their asks, predicted bid distributions, spreads, depth, IV response, integer lots and residual cash. Respect the owner's delta floor and buy-only rules. Do not choose a cheap premium merely because percentage upside looks large.

Test separately whether a deeper ITM contract improves the entry's net economics when IV is expensive, or whether a higher-gamma allowed contract is preferable when a quick convex move is actually predicted. The answer depends on the predicted path and costs; there is no universally best delta.

Use the present target-delta picker as the matched control. The existing Taylor approximation's deterministic move `m` is not a calibrated expected payoff. Removing the target-delta override without replacing that assumption would simply activate a weak model.

### 5.5 Select opportunities at account level

Deduplicate sibling triggers into one underlying episode. Compare current candidates at the same decision boundary. An entry selector may use present action values and calibrated uncertainty; it may not use the next champion trade or the day's eventual best opportunity.

Initially, hold ownership until exit. Test switching only as a separate policy, with hysteresis and the full cost of liquidation and re-entry. The new candidate must exceed the value of continuing to hold by a meaningful margin, not merely have a slightly higher noisy score. If switching requires a sell first, enforce that sequencing and revalidate the buy afterwards.

Report how many additions fill otherwise idle time, how many replace an existing trade, and how many profitable incumbent trades they displace. Account benefit is the complete path difference after these interactions, not the sum of standalone profits.

## 6. Booking correctly: distinguish four different trade failures

### 6.1 A trade that never develops

The missing variable is the expected time to material progress for this event family. A two-minute transmission hypothesis should not inherit a 90-minute life because the normal-day ladder allows it.

Estimate a progress deadline from prior sessions, conditioned modestly on event family and volatility/expiry. At each checkpoint, compare the observed path with the frozen distribution. If progress has not arrived and the conditional remaining net value is poor, exit or tighten according to the frozen policy. Include entry spread and measurement noise in the definition of “progress.”

The existing `c20_9y_st15.py` shadow already sells normal-day trades after 900 seconds when peak gain stayed below 8% and the current return is within ±4%. Do not present “add a 15-minute stall exit” as a new idea. Its header reports favourable selected comparisons; those need the corrected harness and full account re-evaluation before promotion.

### 6.2 A trade that develops, then gives back its profit

The November 13 put entered at 12:36:27 illustrates a different problem. In the earlier raw-path audit it was around +6.08% at 15 minutes, with an observed peak around +8.09%, before ending around -7.14%. It was not simply motionless for its entire life. A never-reached-8% stall condition can exclude precisely this path.

The existing rent trail (`c20_9t.py`, implemented through `c20_9x.py`) already arms after an 8% peak when rent deteriorates or trend efficiency is poor, then protects a fraction of peak gain. The next question is why that condition did or did not arm for the actual owner and data at that time. Log each predicate, its age, units and missingness. Do not infer that every sibling inherited the protection identically.

Test a **progress-then-failure** policy separately from a never-progressed policy. It should use loss of the original supporting evidence, time since useful progress, and remaining expected value. A universal tight giveback trail is not justified: my earlier normal-day overlay of an 8%/half-giveback rule substantially reduced aggregate recorded-trade return by cutting runners. Recent examples alone would have selected the opposite conclusion.

### 6.3 A trade whose original thesis is invalidated

Use observable invalidations matched to the entry: transmission residual closes without a target move; recruited sectors withdraw; a break returns and accepts inside; absorption resolves in the opposite direction. Price stops remain hard backstops, but the thesis need not survive until a 10–15% premium loss.

This also avoids a common mistake: falling premium is not automatically evidence of wrong direction. It can be IV contraction, spread, theta or a quote defect. Attribute those effects sufficiently to decide whether the original payoff proposition still exists.

### 6.4 A trade that remains valuable but consumes capital

From now onward, the relevant alternative to holding is selling at the current executable bid. The original entry price is needed for accounting and hard risk limits, but is a sunk cost for the incremental decision.

Compare conditional future proceeds from holding with proceeds from selling now, after additional costs and risk. If a new admissible opportunity exists, include its causal value and switching costs. Do not justify exit using a future opportunity seen only in hindsight.

For full-capital entries, occupancy is especially important. Report profit per occupied minute as a diagnostic, alongside full-day account return, tail loss and runner retention. Do not optimize profit-per-minute alone; that can prefer tiny, fragile scalps and discard valuable longer trades.

A useful exit experiment is a two-by-two matrix: current versus proposed entry policy, crossed with current versus thesis-aware exit policy. Report fixed-entry effects first, then full account effects. This exposes whether “better exits” merely compensate for weaker entries or whether both contribute independently.

## 7. Research design that can actually produce trustworthy improvement

### 7.1 First establish one reference decision timeline

Before searching further, replay a bounded parity suite: an ordinary trend day, a losing/choppy normal day, an expiry day and a gap/restart case. For every episode compare actual strategy classes, fastlab and the research replica. Match trigger, veto, contract, entry request, fill, exit predicate, exit request, fill, quantity and capital.

Then cross two independent dimensions: actual class versus replica; recorded executable quotes versus reconstructed/model pricing. Attribute disagreements to signal, valuation, execution, data availability or account sequencing. A daily total alone cannot locate the problem.

Acceptance: no unexplained decision mismatch in the intended common domain. Deliberate pricing differences remain visible as separate result tracks. Do not demand numerical identity between LTP paper fills and bid/ask execution; demand an explicit bridge between them.

### 7.2 Treat searched history as searched history

The 18 recorded days have already informed many design choices. Expanding training is a useful causality check but cannot erase researcher's knowledge of the evaluation period. Record every tried family, model and threshold set, including discarded trials. Freeze a small finalist set before new forward sessions.

Use chronological nested development/evaluation, purge labels that extend across a boundary, and separate normal/expiry reporting. For short-horizon overlapping observations, use session or episode blocks rather than pretending thousands of rows are independent. Include uncertainty for differences from the incumbent, not just standalone t-statistics.

A “holdout” used repeatedly to choose the next idea is a validation set. A random placebo test can answer a useful conditional question but does not automatically adjust for thousands of earlier searches or regime-selection choices.

The learning scoreboard has an additional interpretation problem. Its configured SPRT compares a zero mean with +2.5 percentage points per trade, assumes a 30-point standard deviation, and labels an undecided result at 200 trades as `KILL` (`config.py:523–528`, `learning.py:706–713`). Under that idealized Gaussian alternative, the expected accumulated log-likelihood ratio after 200 observations is only about 0.694, versus an upper boundary of `log(16)`, about 2.773. This calculation is not a power simulation, but it demonstrates that 200 observations is not a natural guarantee of resolving such a small effect amid that variance.

Distinguish **evidence of harm**, **insufficient evidence**, and **administrative retirement after a research budget**. They are different conclusions. Calibrate stopping rules by simulation under clustered, heavy-tailed session outcomes before enabling automatic decisions. Keeping decisions record-only currently limits the direct operational consequence; changing that flag alone would not create a sound learning system.

### 7.3 Compare policies using the owner's actual objective

With fresh capital each morning, primary reports should include mean daily rupee P&L under integer sizing, distribution of daily return, worst days, drawdown within a session, and the frequency and cost of bad fills. Within-day compounding still matters. Summing raw trade percentages is not account profit.

For reinvested capital, expected log growth is also relevant. There is no universal “mean trade return must exceed 2%” law: `E[log(1+r)]` depends on the full return distribution. The small-return approximation `mean(r) − variance(r)/2` is only an approximation, especially with large option losses and gains. Do not confuse this with fresh-daily-capital expected rupee profit.

The seven-test rule framework in `apex/conductor/score.py` is designed around restricted versus free books. It is not a complete promotion implementation for a replacement multi-family account. Requiring a replacement to simultaneously improve every incumbent characteristic can preserve an unsuitable incumbent indefinitely. Conversely, relaxing all standards to obtain activity would invite overfitting.

Predeclare primary economic benefit and acceptable tradeoffs: daily net improvement, bounded deterioration in tail loss, and opportunity coverage/activity reported separately. Win rate and exact retention of incumbent winners are diagnostics, not sufficient definitions of profitability. A new policy may have lower win rate and better net results; a higher win rate can hide occasional large losses.

### 7.4 Bound the next experiments

| Experiment | Fixed comparison | Required output before expanding it |
|---|---|---|
| P0: parity and provenance | Same decisions across actual classes and research implementations | Mismatch ledger; input/price coverage; old results invalidated or revalidated |
| P1: information contribution | Own-market control vs residual cross-asset information on identical events | After-cost payoff difference, delay sensitivity, session stability, concentration and missingness checks |
| P2: non-pullback continuation | Existing pullback/control vs one frozen continuation admission path | New independent episodes, executable outcomes, false starts and full account displacement |
| P3: economic strike choice | Same episodes/exits, target delta vs calibrated contract value | Integer-sized net rupee difference and tail outcomes by expiry/IV regime |
| P4: thesis-aware holding | Same entries, current vs progress/failure lifecycle | Stalls avoided, runners cut, modest profits retained, re-entry cost, account occupancy |
| P5: causal account selector | Same candidate stream, first eligible vs value selection | Full account path, rejected-candidate ledger, and no future-champion access |

Start with P0 and instrument the opportunity funnel. Run P1/P2 on a small frozen specification rather than another 4,000 variants. Advance P3/P4 only on trustworthy labels; combine winners in P5 after their individual mechanisms are understood. No deadline can manufacture sufficient forward evidence.

If P1 fails, do not keep adding cross-asset complexity. If P2 cannot beat execution costs, keep the account flat in that domain. If P4 improves occupancy but loses more on runners than it saves, reject it. These rejection rules make the programme falsifiable.

## 8. Forecast UI: make the paragraph explain the actual system

### 8.1 Current placement and the remaining problem

The current HTML places the Conductor's “What I would do now” card above the held-trade card and forecast glance, followed by the Forecast section. The section explicitly says it is display-only and the Conductor does not read it. That disclosure is correct. `voice.js` already renders trigger gauges, book readiness/vetoes, holding exit distances and stale-price warnings. Doc 61 improved several stale/down states.

The design still presents several voices: Conductor action, Forecast Lab stand, held-trade explanation and live commentary. A reader can reasonably mistake a confident forecast stand for the system's intended action. The detailed paragraph should reconcile those voices at the point of decision.

This is a source-level placement and behaviour review; I have not performed a new pixel-level browser acceptance test of the 15 November build. Earlier browser inspection does not certify the latest rendering.

### 8.2 Required paragraph contract

Place a persistent **“Current situation and next action”** paragraph directly under the account action headline, with a clear companion location/link at the top of Forecast. It must remain present while flat, holding, blocked and stale. Display the observation time and whether the paragraph describes the live paper policy or a shadow proposal.

Generate it deterministically from the decision record. Approximately 140–220 words should normally cover:

1. Current market structure, including independent sector participation and freshness.
2. What supports and contradicts the relevant hypothesis.
3. What the actual account is doing, which family/owner is responsible, and why.
4. The precise next condition for entry, exit or cancellation, where available.
5. For holdings, elapsed time, progress, remaining active thesis and actual exit conditions.
6. Any disagreement with the forecaster, explicitly identified as display-only or shadow.

Do not write “I will buy” for a shadow idea unavailable to the live pool. Do not describe a profit as protected merely because a model expects it. If the engine is stale, suppress current-market claims and say which values are old. A stale narrative must not continue to sound live.

The `PAST_LEAN_HIT` constants in `forecast_lab/core.py:2516` are documented historical out-of-sample aggregate hit rates, not invented numbers; nevertheless they are **not the current event's calibrated probability of a profitable option trade**. Label their sample/horizon appropriately. Never convert “historically got direction right” into “this trade has a 67% chance of making money.”

### 8.3 Illustrative paragraphs — fictional, not current market observations

**Flat during a strong move:**

> Nifty is advancing, with the tracked bank stocks providing most of the observed contribution; participation outside banks is improving but is not yet broad. Bank Nifty and Fin Nifty agree with that banking move, so I treat them as related evidence rather than three independent confirmations. The live account is flat because its admitted c20 entry is waiting for a pullback and resumption; the move alone does not satisfy that rule. The forecast may favour further upside, but it cannot place an order. A continuation candidate is being recorded in shadow, where it must still show enough remaining option value after the spread and expected holding cost. For the live account, I will buy only if the displayed pullback and resumption conditions complete while the data and contract remain eligible. If the arm expires or the move is invalidated, I will cancel that setup. This is a limitation of the current admitted entry family, not a claim that there is no market opportunity.

**Holding after progress stalls:**

> The held call initially moved favourably, but its bid has stopped making progress and some of the supporting sector participation has withdrawn. This is a profit-giveback situation rather than a trade that never moved. The account is still following the owning book's active exit rules; the displayed stop and trail values are computed from the latest eligible quote. The shorter-horizon forecast has weakened, but it does not independently authorize a sale. The commentary should show whether the rent trail actually armed, whether its supporting inputs are fresh, and which executable price would trigger the next exit. A proposed thesis-aware shadow policy may choose to leave earlier if the expected remaining value is no longer positive, but that decision must be labelled separately from the live rule. I will not claim that an unrealized gain is secured until an active exit mechanism and executable quote support that statement. If data becomes stale, these distances will be marked unavailable or old rather than presented as current protection.

In production, substitute measured values and exact active predicates. These examples specify meaning and honesty, not a static template to repeat regardless of state.

Acceptance fixtures should cover no setup, armed setup, candidate veto, occupied account, pending order, modest gain, never-progressed trade, stale held quote, dead forecaster, engine restart and disagreement between model and live policy. The prose must agree with the actual decision record in every fixture. UI tests alone do not prove trading correctness.

## 9. What Claude should implement next

**First deliverable: trustworthy diagnosis, without changing the live policy.** Add a common decision/opportunity ledger, effective-rule introspection, pricing provenance, and the bounded parity report. Produce a daily explanation of idle time and rejected episodes. Trace the November 13 giveback through the actual owning book and every rent/stall predicate.

**Second deliverable: one serious non-pullback candidate.** Reuse the existing event machinery. Freeze a continuation/transmission specification, its economic label, a matched own-market control, its time-to-work and invalidation. Estimate whether any value remains in executable option prices after the observed cross-asset move. Publish a negative result if that is what the evidence says.

**Third deliverable: a separately tested holding policy.** Implement progress, progress-then-failure and thesis-invalidation states. Compare on fixed entries first. Then replay the complete account with newly available entry opportunities, costs and integer capital. Keep the owner's live conventions intact until the alternative has earned adoption.

**Fourth deliverable: truthful unified commentary.** Generate the detailed paragraph from the same record that made the decision, integrating independent market evidence, exact live action, and the next conditional action. Never imply a display-only forecast directs the champion.

Required review package: source/model/data hashes; effective settings; trial registry; event-level differences; pricing-class breakdown; rejected/missing outcomes; latency sensitivity; per-day results; session-block uncertainty; full-account comparator; and clearly labelled development versus forward evidence. Report failed mechanisms as carefully as winners.

Do not spend the next effort on another generic HMM, another uncalibrated “Greek confidence” score, indiscriminately relaxing vetoes, selecting yesterday's best book, or a universal 10/15-minute stop. The existing experiments do not justify those actions. Also do not dismiss all cross-asset information because a few crude proxies failed. The defensible next question is narrower and harder: **which information changes the net value of a specific executable action, before that value disappears, and does that change improve the whole account?**

## 10. Research sources and their proper scope

* Cont, Kukanov and Stoikov, [The Price Impact of Order Book Events](https://arxiv.org/abs/1011.6402): supports studying order-flow imbalance and depth rather than volume alone. It primarily concerns short-horizon price impact in US stocks; contemporaneous explanation is not proof of future Nifty option profit.
* Huth and Abergel, [High Frequency Lead/Lag Relationships](https://arxiv.org/abs/1111.7103): supports testing asynchronous cross-asset transmission and its intraday variation. Its transaction-cost findings are particularly relevant: predictability does not automatically survive crossing the spread.
* Cont, Cucuringu and Zhang, [Cross-Impact of Order Flow Imbalance in Equity Markets](https://arxiv.org/abs/2112.13213): motivates testing lagged cross-asset information conditional on own-market order flow. It does not justify treating correlated indices as independent votes or assuming the effect lasts minutes.
* Gould and Bonart, [Queue Imbalance as a One-Tick-Ahead Price Predictor](https://arxiv.org/abs/1512.03492): supports a narrow queue/next-price hypothesis and highlights market-structure dependence. It is not a validation of five-minute long-option entries from sparse snapshots.
* NSE Indices, [Nifty Equity Indices Methodology](https://www.niftyindices.com/Methodology/Method_NIFTY_Equity_Indices.pdf), and [Nifty Financial Services](https://www.niftyindices.com/indices/equity/sectoral-indices/nifty-financial-services): authoritative background for weighting and constituent overlap. Use contemporaneous point-in-time weights for research rather than today's composition projected backwards.
* Bailey and colleagues, [The Probability of Backtest Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf): relevant to selecting a winner after many strategy trials. More searches require stronger control of selection, not just a higher winning backtest number.

These papers motivate testable mechanisms. None validates ApexOptions or promises that the proposed architecture will be profitable.

## Appendix: reproducibility and limits

New scripts:

```powershell
py -3.13 research/audits/multi_asset_opportunities.py
py -3.13 research/audits/multi_asset_ablation.py
```

The first script records its source hash and an input path/size/mtime manifest in `results.json`; this is not a content-hash guarantee for every input. Freeze full input hashes for a formal promotion run. Files include `spec.json`, `events.csv`, `outcomes.csv`, `rejected_outcomes.csv`, `coverage.csv`, `results.json`, `ablation_predictions.csv` and `ablation.json`.

Important limitations: the events overlap; much history has been reused; the cross-asset residual in the screen is deliberately uncalibrated; quote receive-age is not guaranteed exchange fillability; fixed-horizon outcomes omit strategy stops, account contention, impact and charges; the nearest-ITM screen is not the production strike picker; unknown/censored exits are recorded separately; and forward levels derived from options have their own quote noise. These limitations prohibit presenting the screen as a profitable replacement system.

The work delivered here is an audit, new exploratory evidence and an implementation/research specification. It does not change the live champion, enable learning decisions, promote a shadow, or implement the proposed UI paragraph. Those changes should follow the concrete validation sequence above, not be smuggled into an analysis task.
