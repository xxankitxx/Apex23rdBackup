# Document 115 — Why 27 November gave back profits, what was corrected, and what the evidence does not yet support

**Date:** 28 November 2026, IST. **Account investigated:** recorded paper `conductor`, with its actual source books and trades. **Owner constraints:** all-in whole lots preserved; no new clock bans, daily loss halts, size reductions or champion changes. Work performed individually, without delegated agents.

## 1. Direct answer

The system has three different problems that must not be conflated:

1. **Its entry signal does not establish the premium's target reachability.** A 70–100-point preceding impulse plus a pullback is not evidence that another 60–90 favourable points will follow. A gamma/theta ratio does not predict directional continuation or volatility repricing.
2. **Its active source exit policy permits substantial giveback by design.** `apex_edge` has a +20% premium target, −10% stop and 30-minute timeout, without an intervening profit floor. A +12% gain can therefore become a loss without any executor malfunction.
3. **The interface overstates what is known.** “SUPER-RUNNER” and its target percentages were manually transformed heuristic scores. There is no fitted probability model behind those numbers. The system also recorded peak size without its timestamp, leaving continuation/giveback-age fields empty.

I implemented corrections to the explanation, probability presentation, peak timing and constraints. I tested two exit changes and a new entry model. **I did not find evidence supporting deployment of those experimental trading changes without sacrificing winners.** This report includes their failures. It does not claim an achieved increase in future profit or a guaranteed reduction in losing trades.

## 2. Yesterday's actual result and trade-by-trade diagnosis

27 November finished at **₹120,494.50 from ₹100,000**, or **₹20,494.50 gross paper profit**, with five trades: four positive closes and one loss. It did not give away all profit by the close. The giveback complaint is nevertheless substantiated by the paths.

The highest reconstructed open account value using recorded LTP excursions is approximately **₹135,223.50**, during trade 3. Ending profit was about **₹14,729 below that mark**. This is an LTP-based excursion, not guaranteed liquidation equity or an attainable optimal exit. Summing each trade's best price would be hindsight and is not used as a strategy result.

| # | Entry → exit | Source | Direction | Entry → exit premium | Recorded peak / close return | Actual P&L | Diagnosis |
|---|---|---|---|---|---|---:|---|
| 1 | 09:33:51 → 10:03:51 | apex_edge | 25900 PE | 193.85 → 199.15 | +11.94% / +2.73% | ₹2,411.50 | Direction helped, but IV fell and movement was insufficient for +20%; 30-minute clock closed it. |
| 2 | 10:25:17 → 10:58:46 | spot_orb45 | 25850 PE | 193.35 → 227.45 | +19.21% / +17.64% | ₹17,732.00 | Genuine directional winner; level booking and existing lock retained most of the gain. |
| 3 | 11:38:55 → 12:01:59 | apex_edge | 25750 PE | 182.80 → 165.60 | +12.69% / −9.41% | −₹11,180.00 | Forward direction reversed; no intervening floor existed. A +₹15,080 LTP excursion became an ₹11,180 loss. |
| 4 | 12:05:55 → 12:35:56 | apex_edge | 25650 CE | 178.45 → 178.65 | +9.97% / +0.11% | ₹117.00 | Round trip, then timeout; positive gross close is unlikely to cover costs. |
| 5 | 12:42:00 → 13:12:00 | apex_edge | 25750 PE | 187.95 → 209.90 | +13.54% / +11.68% | ₹11,414.00 | Useful medium winner despite a low “IMPULSE-SCALP” score; no need to reach +20% to be profitable. |

Fresh sampled-bid peaks were approximately11.56%,18.98%,12.36%,9.83%,13.38%, respectively. Recorded LTP peaks are explicitly distinguished from executable-bid observations.

The first three entries were labelled SUPER-RUNNER, with displayed P(+20%) of53.0%,66.4%,57.6%. None reached+20% before its actual exit. The fifth entry's score was29.5 and P(+20%)10.7%, but it produced the second-largest account profit. This is direct evidence against treating the score as a reliable ordering of actual payoff on this day.

### What drove the premium, rather than just the underlying?

The stored exit-time attribution is approximate, not an exact pathwise Greek decomposition:

- **Trade1:** favourable futures movement20.55pts; average-delta contribution about+11.31 premium pts; theta−1.52pts; IV change−0.70 percentage points. The residual was−4.49pts. At entry vega was11.07 premium pts per IV point, so the IV decline was economically material. Do not equate the residual solely with vega: curvature, quote basis and changing Greeks also contribute.
- **Trade2:** favourable futures movement54pts; delta attribution+31.43 premium pts; theta−1.65pts; IV almost unchanged(+0.02). The trade monetised directional movement and retained it.
- **Trade3:** futures finished35.6pts against the put, after earlier favourable movement. Delta attribution−18.53 premium pts; theta−1.20pts; IV+0.02. This was chiefly a directional reversal, not simply theta destroying an otherwise correct forecast.
- **Trade4:** net favourable futures movement3.45pts, delta+1.86 premium pts, theta−1.53pts. Almost no net directional progress remained to pay for the option.
- **Trade5:** favourable futures movement36.25pts, delta+20.83 premium pts, theta−1.48pts, IV−0.03. A directional medium winner, not the explosive runner the old architecture focuses on.

## 3. The active system changed again

The current account uses **`spot_orb45` and `apex_edge`**, not the four-book configuration reviewed in Document113. `regime_admit` has date-versioned membership for26/27November. Research that continues using the old expansion/c20/t28 pool is not a test of yesterday's system.

Current `spot_orb45` has a **20% hard stop** in the actual configuration; a conductor comment still calls it15%. It also has level booking/profit-lock behaviour. `apex_edge` inherits a pullback entry family but replaces its level-booking exits with the fixed premium bracket and clock. The conductor mirrors source exits; its own inherited parameters do not magically give the source an earlier floor.

`buyer_edge_gate` computes:

\[
R = \frac{0.5\Gamma\,\mathrm{variance\ per\ minute}}{|\Theta_{minute}|}.
\]

This addresses one component of option carrying economics. It is **not** the probability of a favourable directional move, does not establish target magnitude, does not include vega loss or spread execution, and does not mean an unhedged long call/put has positive expected return. In particular, accepting R≥0.5 is not even the same claim as fully covering the theta term in that simplified calculation.

The code has abundant observational features, but most are not inputs to this source's entry/continuation decision. `weather5.py` explicitly describes its continuation measurements as an observer. Recording Greeks, HMM states, cross-index data and flow does not make the executor use them.

## 4. New implemented approach: explain the premium's required movement

I added **`apex/engine/premium_plan.py`**, connected at the actual fill through `paper.open_trade` and `compute_trade_conviction`. It uses the paid entry, current bid and actual delta/gamma/theta/vega. It does not invent a target probability.

For a favourable underlying displacement x, a local approximation is:

\[
\mathrm{future\ bid}\approx \mathrm{current\ bid}+|\Delta|x+\tfrac12\Gamma x^2+\Theta_m H+\mathrm{Vega}\Delta IV.
\]

Set future bid to paid entry×(1+target) and solve the positive root. The calculation includes initial entry-to-bid friction; theta is per trading minute and vega per IV percentage point, matching this repository's conventions. It reports15-minute scenarios at unchanged IV, IV−1point and IV+1point for+10%,+20%,+30% targets.

**This is target feasibility, not a forecast.** It answers “what would have to happen?” before asking “how likely is that path?” It must not be mistaken for a fitted conditional distribution. Large moves require repricing the full surface; local Greeks, fixed spread and a constant-theta clock are approximations. Spot structural levels and forward Greeks also have basis risk.

Entry-time reconstruction for yesterday, using the photographed spread as the research friction approximation:

| Trade | +20% needs, flat IV | +20% needs, IV−1point | Positive swing distance ahead | Implication at entry |
|---|---:|---:|---:|---|
| 1 | 70.1pts | 88.1pts | 51.45pts | Needs a break beyond the swing; “103pt prior impulse” alone does not establish this. |
| 2 | 67.9pts | 85.4pts | None positive | Already breaking the range; require extension evidence, not a negative distance treated as room. |
| 3 | 65.5pts | 83.2pts | 47.35pts | Again requires continuation beyond the swing; failed directional continuation caused the loss. |
| 4 | 64.3pts | 82.0pts | 38.05pts | Target is much farther than the nearby swing; a round trip is not surprising. |
| 5 | 66.0pts | 83.1pts | 35.40pts | Medium profit can be worthwhile even when+20% needs further structural extension. |

The live implementation uses the actual bid supplied at fill rather than the photographed-spread reconstruction used in this table. Missing/invalid Greek inputs produce **unavailable**, not fabricated defaults.

The entry paragraph now explains required movement, IV stress, the available swing distance, straddle state and trade-aligned heavyweight breadth. It says when the target needs a structural break and that actual exits follow strategy rules. This provides a concrete reason a trade might or might not deliver a large premium move, without promising it will.

### Why this is more useful than another generic score

A fixed20% premium target means different underlying movement for different prices, deltas, gammas and IV exposures. Intrinsic value is not a shield against reversal; extrinsic value is not automatically a reason to reject. On yesterday's entries roughly70–78% of premium was extrinsic, but theta over a half-hour was only about1.5pts: attributing every loss to “theta decay” would have been wrong. The planner keeps movement, volatility and friction in the same premium-point units.

## 5. Runner classification and probability audit

The audit evaluates fresh sampled bids(age≤1.5seconds), with exact recorded exit-bid observations added when sufficiently fresh, up to each trade's original exit. It never substitutes entry price for missing bids. Peaks between samples may be missed; this event is **“target observed before the recorded source exit”**, not a target at any later time in the day.

Across52 Conductor trades with both stored scores and usable paths:

| Target | Mean displayed probability | Observed hit frequency | Brier diagnostic |
|---|---:|---:|---:|
| +10% | 69.68% | 42.31% | 0.4314 |
| +20% | 52.54% | 17.31% | 0.3628 |
| +30% | 30.90% | 5.77% | 0.2080 |

For29 trades labelled SUPER-RUNNER, mean P(+20%) was**74.05%**, while**17.24%** reached it; mean P(+30%) was**48.02%**, while**none** reached it in the observed holding interval. For the22 recent25–27November Conductor trades, mean P(+20%) was58.10%, observed9.09%.

Because the old predictor never specified a precise target horizon/barrier and code versions changed, these are diagnostic discrepancies, not a clean prospective calibration study. They still show why the UI's confident percentages cannot be trusted as verified odds.

### What changed in production

- Numerical P10/P20/P30 and expected-peak outputs are now **None**, marked `probability_status='uncalibrated'`.
- The prior transforms remain explicitly named `heuristic_target_scores` for research, not displayed as odds.
- A high score is labelled **HIGH-SCORE**, not SUPER-RUNNER; score-derived hold-for20–30% instructions are replaced by conditional reachability and real policy instructions.
- The UI shows probabilities as unavailable and displays the underlying points required for the+20% flat-IV scenario. It does not show coloured probability bars from legacy scores.

This is a correctness repair, not a claim that hiding a number improves trading profit. Replacing a false probability with another insufficiently validated number would repeat the same mistake.

### A real attempt to learn probabilities, including its failure

I tested a regularised logistic model using seven entry-time inputs: required20% movement/range15, IV pressure/premium, breadth60, premium response, aligned VWAP, hourly efficiency and source family. Training uses66 source trades through23November; the temporal evaluation uses18 trades on25–27November. Training-only medians/scales handle missing data, and missingness indicators are included.

After including exact exit-quote touches, the training sample has15 target hits and the later sample3. The later Brier score is**0.1514**, versus**0.1436** for the training-period constant hit rate and**0.1425** for source-specific historical rates. **The proposed model does not beat either simple baseline. It is not installed.**

An earlier sampled-only label version understated some target touches at fractional exit timestamps. Its output is preserved as `audit_sampled_only.json`; the final model was rerun after correcting that censoring. This correction reversed the apparent model advantage, illustrating why quote/time validation matters.

Data limits are substantial: only27 of66 training trades have the required-move/range feature,31 have several flow/volatility features, and12 have hourly efficiency. Repeated median-imputed values do not prove those features lack predictive value; they show that the historical training coverage is inadequate. These later dates were already inspected, so the split is a chronological experiment, **not untouched confirmation**.

## 6. Exit experiments: winners must be included

I tested two predetermined alternatives on every available trade of the two active source books:

1. **BE10/2:** after observed bid peak≥10%, request exit when bid return≤2%.
2. **BE10/2 plus thesis failure:** same rule, additionally requiring fresh futures to have lost all favourable movement relative to the first fresh post-entry futures observation.

After the decision, fill requires a later valid bid whose inferred source-quote timestamp is newer than the decision. There is no carried-price fill fallback. Original entries and any unchanged original exits remain fixed. Costs are a declared **0.5% of entry notional proxy**, debited at each close before resizing subsequent all-in whole lots. This is not a broker charge estimate or full-engine replay; earlier source exits could generate different future candidates, which this study does not fabricate.

| Fixed-entry ledger | Original exits, cost-debited | BE10/2 | BE10/2 + thesis |
|---|---:|---:|---:|
| apex_edge through26Nov | ₹210,426.00 | ₹109,636.99 | ₹129,854.64 |
| spot_orb45 through26Nov | ₹59,393.61 | ₹41,233.09 | ₹22,123.09 |
| apex_edge27Nov | ₹11,452.30 | ₹21,997.77 | ₹23,964.02 |
| spot_orb45 27Nov | ₹15,075.63 | ₹1,562.13 | −₹712.87 |
| Actual selected Conductor entries27Nov | ₹17,946.04 | ₹12,696.45 | ₹12,285.86 |

Separate source accounts cannot be summed into one account: they overlap and have different quantities. The last row preserves only the actual Conductor entry sequence.

The thesis-conditioned rule rescues yesterday's third account trade at approximately+1.09% instead of−9.41%, **but cuts the opening-range winner at−0.31% instead of+17.64%**. Across earlier source trades it clips six apex_edge winners and three ORB winners. Therefore I did **not** change live exit rules based on these results.

This is a specific reason to reject a universal early-BE fix, not a reason to tolerate every giveback. The viable research direction is **entry-family-specific continuation value**, using fresh state and actual execution, with runner damage measured alongside rescued losses.

## 7. Bugs and constraint violations actually corrected

### Peak age was missing

`paper.check_exit` updated `peak_pts` but not `peak_t`. Consequently every displayed exit photograph from yesterday had null time-to-peak, peak-age and giveback-share fields. I added `_record_premium_peak` so a new high updates both amount and time; equal highs and later declines do not reset the clock. A test verifies the downstream `weather5.hold_photo` now receives the correct peak age and giveback fraction.

This does not itself alter an exit. It fixes essential evidence for diagnosing and eventually acting on stalled trades. LTP peaks remain labelled as such; they are not silently relabelled bid peaks.

### The code still had restrictions contrary to your request

- The active `apex_edge` source carried a20% daily loss stop, even though global account loss stops were disabled. Since the conductor mirrors source signals, a source halt can silence the account indirectly. I set this active source's daily stop to0; other explicit research-book policies remain supported.
- The27November routing layer blocked ORB entries after13:00. I removed that clock veto.
- It also imposed a15-minute pause after a profit TARGET before allowing apex_edge. I removed that arbitrary post-target pause.

No all-in sizing code, pool membership, per-trade protective stop, session flattening or data-integrity check was changed. The ORB's defining opening-range observation period is not removed; this is not a blanket promise that every strategy produces signals at every moment. These constraint corrections are **not counted as measured profit improvements**; their changed candidate sequences need a full replay.

## 8. The more appropriate advanced architecture

The next system should make three separate, auditable decisions rather than hide them inside one “runner score.”

### A. Entry: what premium outcome is feasible, and what evidence supports the path?

The implemented Greek budget supplies the feasibility layer. Add a learned conditional distribution of future underlying displacement and IV movement, using correctly signed, time-aligned features. Distinguish:

- **Breakout extension:** fresh range exit, broad heavyweight/sister-index agreement, persistent directional flow and an option actually responding to the underlying.
- **Pullback continuation:** evidence that the adverse retracement has ended, not just that it reached50%. A turning flow/response signal matters more than the prior impulse magnitude alone.
- **Reversal/range trade:** exhaustion and recovery evidence, with an economically reachable nearer target. A small premium target must still cover spread, fees and adverse excursion.

The joint distribution should reprice the option across paths; risk-neutral pricing probabilities are not real-world directional probabilities. Higher-order Greeks can improve local approximation, but adding vanna/vomma/charm without a validated forecast of their drivers does not create an edge.

Do not make `strad_state=DECAYING`, low breadth, or a nearby level into a universal wall. Yesterday's final winner and several historical runners contradict that simplistic rule. Evidence must be conditioned on source family, state freshness and target size. Otherwise filtering losers also filters the very medium winners that kept the day profitable.

### B. Holding: is further upside still worth the giveback and occupancy?

Model the probability of reaching the next executable upside barrier **before** a downside barrier within a remaining horizon. Relevant state includes current bid gain, time since a new bid high, forward progress/reversal, IV contribution, spread, option response and source thesis. Exit when estimated continuation value deteriorates relative to immediate liquidation, subject to the actual per-trade protective rules.

This is a competing-outcomes/optimal-stopping problem, not simply “exit after90seconds” or “lock every+4% gain.” Fit it on all trajectories with proper censoring; source-level earlier exits must regenerate subsequent source state. Do not decide the exit after observing the final maximum or replace a losing exit by an assumed−3% price.

### C. Account: use better opportunities, without prohibited throttles

Continue one position at a time with all-in whole lots. Compare available candidate net payoff and occupancy, using entry-time evidence and explicit arbitration. Preserve the distinction between a source not firing, a pending order, an occupied account and a rejected candidate. No daily P&L halt, time ban or size reduction is needed for this architecture.

Every prediction should carry event definition, horizon, training cutoff, sample coverage, model version and reliability range. Every candidate should have an explanation of what is missing and what observable change would make it eligible. “No entry” must be explainable, not an unexplained silence.

## 9. Point-by-point response to your request

| Your issue | What I did | Result / remaining limit |
|---|---|---|
| Why profits are given back | Reconstructed all five account trades, peaks, actual policies and attribution | Main loser reversed direction; bracket had no intervening floor. Other round trips timed out. |
| Why enter when premium cannot run | Compared premium targets with delta/gamma/theta/vega and nearby structure | Implemented conditional target-movement explanation; no unvalidated hard veto installed. |
| Bring a new approach | Added premium-unit reachability; tested entry-feature model and thesis-conditioned exit | Model and exit changes failed sufficient validation; failures reported. |
| Preserve all-in sizing | Left lot-sizing logic intact; research costs debit before next sizing | No position-size policy added. |
| No time bans or trading halts | Removed active ORB13:00 veto, post-target pause and apex_edge daily-loss stop | No profit benefit asserted from these removals. |
| Preserve profitable trades | Measured clipped winners explicitly | Universal BE proposals rejected because they harm winners. Zero sacrifice cannot honestly be guaranteed. |
| Classify genuine runners | Classified both active source books from fresh bid paths, with appendix | Historical coverage and missing features disclosed; peaks are not assumed attainable exits. |
| Explain at entry why/how far it can run | Integrated detailed Greek scenario paragraph and required movement into entry HUD | Scenario is conditional, not a promise or calibrated probability. |
| Fix inaccurate runner probabilities | Audited52 stored forecasts, changed production output/UI, tested a fitted alternative | False percentages removed; reliable calibrated probabilities are **not yet achieved**. |
| Non-forged detailed results | Saved inputs' hashes, per-trade outputs, model coefficients, failed experiments and tests | No hindsight best-book selection, invented fill or claimed full-engine replay. |

## 10. Research sources and what they justify

- [CME: Options premium and the Greeks](https://www.cmegroup.com/education/courses/option-greeks/options-the-greeks-options-premium-and-the-greeks): motivates decomposing premium changes across price, time and volatility. It does not certify our trading strategy.
- [OIC: Vega](https://www.optionseducation.org/advancedconcepts/vega): supports treating IV changes as a distinct premium driver and recognising interactions among Greeks.
- [Cont, Kukanov & Stoikov: The Price Impact of Order Book Events](https://arxiv.org/abs/1011.6402): motivates order-flow imbalance with depth rather than volume alone. Its stock-market findings are not automatically a profitable Nifty-option rule.
- [Scikit-learn: Probability calibration](https://scikit-learn.org/stable/modules/calibration.html): supports reliability curves and proper scoring, with the caveat that Brier measures more than calibration alone.
- [Dimitriadis, Gneiting & Jordan: Evaluating probabilistic classifiers](https://arxiv.org/abs/2008.03033): motivates comparing probabilities with realised frequencies and accounting for uncertainty.
- [Bailey et al.: Backtest overfitting](https://papers.ssrn.com/sol3/Delivery.cfm?abstractid=2308659): supports rejecting repeated parameter searches on the same dates as proof of future performance.

## 11. Evidence and verification

Research artifacts are under `research/audits/doc115_results/`:

- `audit.json`: actual account/source trades, entry snapshots, paths, fixed-entry exit sensitivities, price-data coverage and paper-file hashes.
- `audit_sampled_only.json`: preserved initial label version, before exact exit-bid endpoints were added.
- `models.json`: entry-only features, training preprocessing, coefficients, temporal evaluation, per-row predictions and entry scenarios.
- Scripts: `doc115_investigate.py`, `doc115_models.py`; logs: `doc115_investigate.log`, `doc115_models.log`, `doc115_regression.log`.

The research uses84 source trades from the two currently active source families. It does not fabricate earlier missing source events. Existing archived quotes are sampled observations, not every exchange tick; quote age is checked and inferred update time must follow an experimental exit decision. Historical source versions and missing features limit generalisation. Cost results use a declared proxy, not actual brokerage statements. The full-engine impact of constraint removals, including new entries while previously blocked, has not been claimed.

**Verification:** 914 passed, 8 skipped, 2 xfailed, 2 xpassed, 4 warnings in294.02seconds on the full suite. The final commentary integration was then covered by the targeted suite recorded in `doc115_final_targeted.log`. JavaScript syntax was checked with `node --check apex/static/app.js`. New tests cover Greek-unit algebra, IV/spread stress, missing-input abstention, truthful probability output and continuation peak timing. Existing policy tests were updated to assert the owner's no-ban/no-halt requirements.

No running trading process was restarted or deployed by this work. New explanations apply to new entries after loading the corrected code; historical saved forecasts are retained as evidence. The interface was checked at code/syntax level, not through a complete live trading browser session.

## 12. Runner appendix

The following tables are generated from the final audit artifact. “Runner” means a fresh observed bid reached20% before the recorded exit. “Medium” means10–20%; “small” below10%. This is path classification, separate from whether the final trade made money. Missing intra-second prices can understate maxima; exact fresh recorded exit bids are included.


### Observed +20% runner paths

| Date | Source | Entry | Peak bid % | Final return % | Breadth60 | IV change5 | Exit reason |
|---|---|---|---:|---:|---:|---:|---|
| 2026-10-28 | apex_edge | 12:17:08 | 20.50 | 20.85 | — | — | TARGET (premium +20.8 %) |
| 2026-10-30 | apex_edge | 09:48:06 | 20.48 | 20.75 | — | — | TARGET (premium +20.7 %) |
| 2026-10-30 | spot_orb45 | 11:13:21 | 38.35 | 39.07 | — | — | BOOK at 23100 23100.0 (locked +18 % at 11:48:32) |
| 2026-11-02 | apex_edge | 13:20:32 | 20.01 | 20.07 | — | — | TARGET (premium +20.1 %) |
| 2026-11-03 | spot_orb45 | 10:00:31 | 23.83 | 11.71 | — | — | LOCK (125.10 fell 10.0 % from best 139.05; armed +18 % at 10:35:18) |
| 2026-11-05 | spot_orb45 | 12:36:39 | 21.57 | 21.61 | — | — | BOOK at 24500 24500.0 (locked +18 % at 13:20:14) |
| 2026-11-06 | apex_edge | 14:09:00 | 20.90 | 20.96 | — | — | TARGET (premium +21.0 %) |
| 2026-11-13 | apex_edge | 10:19:25 | 20.33 | 20.58 | 0.1983 | -0.01 | TARGET (premium +20.6 %) |
| 2026-11-17 | apex_edge | 09:42:42 | 21.72 | 21.95 | 0.2645 | -0.65 | TARGET (premium +21.9 %) |
| 2026-11-17 | apex_edge | 09:50:42 | 20.47 | 20.47 | 0.461 | -0.2 | TARGET (premium +20.5 %) |
| 2026-11-18 | spot_orb45 | 12:30:11 | 20.13 | 7.04 | 1.0 | 0.12 | LOCK (209.80 fell 10.9 % from best 235.35; armed +18 % at 13:08:22) |
| 2026-11-19 | apex_edge | 10:26:50 | 20.15 | 20.01 | 0.1439 | -0.01 | TARGET (premium +20.0 %) |
| 2026-11-20 | apex_edge | 11:05:13 | 20.20 | 20.03 | 0.2081 | 0.07 | TARGET (premium +20.0 %) |
| 2026-11-20 | spot_orb45 | 10:37:47 | 23.59 | 23.88 | 0.9179 | -0.11 | BOOK at PDH 25595.2 (locked +18 % at 11:54:58) |
| 2026-11-23 | spot_orb45 | 10:51:49 | 24.78 | 10.64 | None | None | LOCK (148.70 fell 10.8 % from best 166.75; armed +18 % at 11:04:27) |
| 2026-11-25 | apex_edge | 09:25:43 | 20.41 | 20.23 | 0.2904 | 0.01 | TARGET (premium +20.2 %) |
| 2026-11-25 | spot_orb45 | 10:18:50 | 33.77 | 34.30 | 0.904 | -0.08 | BOOK at 25900 25900.0 (locked +18 % at 10:55:11) |
| 2026-11-26 | apex_edge | 09:30:32 | 20.48 | 20.82 | 0.3088 | 0.2 | TARGET (premium +20.8 %) |

Among these paths, strong breadth is present in several ORB winners, while some pullback runners start with weak short-horizon breadth. IV decline also occurs in profitable runners. These counterexamples rule out blanket breadth/IV walls; missing historical observations prevent a defensible universal causal story. A runner peak followed by a small close identifies retention loss, not a guaranteed opportunity to sell at the high.

### All 84 source trades: no losing or inconvenient rows omitted

| Date | Source | Entry | Class by bid peak | Peak % | Close % | Original reason |
|---|---|---|---|---:|---:|---|
| 2026-10-23 | spot_orb45 | 10:00:05 | medium10–20 | 15.33 | 15.72 | BOOK at PDL 22555.1 |
| 2026-10-26 | spot_orb45 | 10:06:31 | medium10–20 | 16.85 | 19.49 | BOOK at 22700 22700.0 (locked +18 % at 10:08:35) |
| 2026-10-27 | spot_orb45 | 10:00:35 | medium10–20 | 17.55 | 18.66 | BOOK at PDH 22794.9 (locked +18 % at 10:01:25) |
| 2026-10-27 | spot_orb45 | 14:15:02 | medium10–20 | 19.82 | 7.47 | LOCK (72.65 fell 10.3 % from best 81.00; armed +18 % at 14:15:27) |
| 2026-10-28 | apex_edge | 09:43:28 | small<10 | 0.11 | -10.22 | STOP (premium -10.2 %) |
| 2026-10-28 | apex_edge | 10:47:08 | small<10 | 0.81 | -9.34 | STOP (premium -10.1 %) |
| 2026-10-28 | apex_edge | 12:17:08 | runner20+ | 20.50 | 20.85 | TARGET (premium +20.8 %) |
| 2026-10-28 | apex_edge | 13:18:32 | small<10 | 3.48 | -9.72 | STOP (premium -10.2 %) |
| 2026-10-28 | apex_edge | 13:30:01 | small<10 | 3.59 | 3.68 | TIME (max hold 30 min) |
| 2026-10-28 | apex_edge | 14:27:27 | medium10–20 | 17.37 | 3.73 | TIME (max hold 30 min) |
| 2026-10-28 | spot_orb45 | 10:06:35 | medium10–20 | 10.32 | 10.28 | BOOK at 22500 22500.0 |
| 2026-10-28 | spot_orb45 | 12:10:29 | medium10–20 | 12.40 | 14.22 | BOOK at 22700 22700.0 |
| 2026-10-29 | apex_edge | 10:58:29 | small<10 | 6.35 | 1.20 | TIME (max hold 30 min) |
| 2026-10-29 | apex_edge | 12:59:02 | small<10 | 2.54 | -6.58 | TIME (max hold 30 min) |
| 2026-10-29 | spot_orb45 | 10:02:56 | medium10–20 | 14.51 | 15.49 | BOOK at 22800 22800.0 |
| 2026-10-30 | apex_edge | 09:48:06 | runner20+ | 20.48 | 20.75 | TARGET (premium +20.7 %) |
| 2026-10-30 | apex_edge | 09:57:12 | small<10 | 7.63 | -10.04 | STOP (premium -10.0 %) |
| 2026-10-30 | apex_edge | 10:42:57 | small<10 | 9.47 | -10.78 | STOP (premium -10.8 %) |
| 2026-10-30 | apex_edge | 14:16:13 | small<10 | 4.59 | -10.49 | STOP (premium -10.5 %) |
| 2026-10-30 | spot_orb45 | 10:16:34 | small<10 | 3.71 | -30.72 | STOP (back through the opening range 23018.3) |
| 2026-10-30 | spot_orb45 | 11:13:21 | runner20+ | 38.35 | 39.07 | BOOK at 23100 23100.0 (locked +18 % at 11:48:32) |
| 2026-11-02 | apex_edge | 09:25:07 | medium10–20 | 19.89 | 19.01 | TARGET (premium +20.3 %) |
| 2026-11-02 | apex_edge | 13:20:32 | runner20+ | 20.01 | 20.07 | TARGET (premium +20.1 %) |
| 2026-11-02 | spot_orb45 | 10:26:15 | medium10–20 | 17.76 | 6.84 | LOCK (142.10 fell 10.0 % from best 157.90; armed +18 % at 12:16:35) |
| 2026-11-02 | spot_orb45 | 13:13:13 | small<10 | -0.00 | -57.85 | TIME (15:00 book flatten) |
| 2026-11-03 | apex_edge | 09:28:11 | small<10 | 6.28 | -10.57 | STOP (premium -10.6 %) |
| 2026-11-03 | spot_orb45 | 10:00:31 | runner20+ | 23.83 | 11.71 | LOCK (125.10 fell 10.0 % from best 139.05; armed +18 % at 10:35:18) |
| 2026-11-04 | apex_edge | 10:51:01 | medium10–20 | 19.97 | 20.29 | TARGET (premium +20.3 %) |
| 2026-11-05 | apex_edge | 10:06:48 | medium10–20 | 12.15 | 2.50 | TIME (max hold 30 min) |
| 2026-11-05 | spot_orb45 | 12:36:39 | runner20+ | 21.57 | 21.61 | BOOK at 24500 24500.0 (locked +18 % at 13:20:14) |
| 2026-11-06 | apex_edge | 10:36:17 | small<10 | 4.05 | -9.82 | STOP (premium -10.4 %) |
| 2026-11-06 | apex_edge | 11:12:06 | medium10–20 | 14.10 | 2.61 | TIME (max hold 30 min) |
| 2026-11-06 | apex_edge | 14:09:00 | runner20+ | 20.90 | 20.96 | TARGET (premium +21.0 %) |
| 2026-11-06 | spot_orb45 | 10:28:45 | medium10–20 | 11.09 | 11.70 | BOOK at 24700 24700.0 |
| 2026-11-09 | apex_edge | 09:44:44 | small<10 | 0.54 | -10.65 | STOP (premium -10.6 %) |
| 2026-11-11 | apex_edge | 09:25:33 | medium10–20 | 17.06 | 1.80 | TIME (max hold 30 min) |
| 2026-11-11 | apex_edge | 10:00:10 | small<10 | 5.70 | 3.18 | TIME (max hold 30 min) |
| 2026-11-11 | spot_orb45 | 13:11:07 | medium10–20 | 14.34 | 14.63 | BOOK at 25200 25200.0 |
| 2026-11-12 | apex_edge | 10:10:21 | small<10 | 4.53 | 1.00 | TIME (max hold 30 min) |
| 2026-11-12 | spot_orb45 | 10:00:01 | small<10 | 1.69 | -37.06 | TIME (15:00 book flatten) |
| 2026-11-13 | apex_edge | 09:30:42 | small<10 | 5.45 | -9.61 | STOP (premium -10.1 %) |
| 2026-11-13 | apex_edge | 10:19:25 | runner20+ | 20.33 | 20.58 | TARGET (premium +20.6 %) |
| 2026-11-13 | spot_orb45 | 10:35:02 | small<10 | 7.87 | -50.60 | STOP (back through the opening range 25077.6) |
| 2026-11-13 | spot_orb45 | 14:04:02 | small<10 | 3.97 | -18.16 | TIME (15:00 book flatten) |
| 2026-11-16 | apex_edge | 11:05:13 | medium10–20 | 17.53 | 1.41 | TIME (max hold 30 min) |
| 2026-11-16 | spot_orb45 | 10:46:48 | medium10–20 | 11.22 | -12.01 | TIME (15:00 book flatten) |
| 2026-11-17 | apex_edge | 09:35:05 | medium10–20 | 14.48 | -9.76 | STOP (premium -10.2 %) |
| 2026-11-17 | apex_edge | 09:42:42 | runner20+ | 21.72 | 21.95 | TARGET (premium +21.9 %) |
| 2026-11-17 | apex_edge | 09:50:42 | runner20+ | 20.47 | 20.47 | TARGET (premium +20.5 %) |
| 2026-11-17 | spot_orb45 | 10:08:15 | medium10–20 | 18.39 | 18.34 | BOOK at 25400 25400.0 (locked +18 % at 10:18:10) |
| 2026-11-18 | apex_edge | 09:25:44 | small<10 | -0.19 | -10.89 | STOP (premium -10.9 %) |
| 2026-11-18 | apex_edge | 09:58:04 | medium10–20 | 17.73 | 8.69 | TIME (max hold 30 min) |
| 2026-11-18 | apex_edge | 13:16:55 | medium10–20 | 12.42 | 7.41 | TIME (max hold 30 min) |
| 2026-11-18 | apex_edge | 14:37:34 | small<10 | 2.96 | -2.47 | TIME (15:00 book flatten) |
| 2026-11-18 | spot_orb45 | 12:30:11 | runner20+ | 20.13 | 7.04 | LOCK (209.80 fell 10.9 % from best 235.35; armed +18 % at 13:08:22) |
| 2026-11-19 | apex_edge | 09:36:40 | small<10 | 1.22 | -10.03 | STOP (premium -10.0 %) |
| 2026-11-19 | apex_edge | 10:26:50 | runner20+ | 20.15 | 20.01 | TARGET (premium +20.0 %) |
| 2026-11-19 | spot_orb45 | 10:00:02 | medium10–20 | 12.21 | 12.94 | BOOK at 25300 25300.0 |
| 2026-11-20 | apex_edge | 09:26:19 | medium10–20 | 19.79 | 19.82 | TARGET (premium +21.0 %) |
| 2026-11-20 | apex_edge | 10:20:54 | medium10–20 | 19.87 | 19.77 | TARGET (premium +20.2 %) |
| 2026-11-20 | apex_edge | 11:05:13 | runner20+ | 20.20 | 20.03 | TARGET (premium +20.0 %) |
| 2026-11-20 | spot_orb45 | 10:37:47 | runner20+ | 23.59 | 23.88 | BOOK at PDH 25595.2 (locked +18 % at 11:54:58) |
| 2026-11-23 | apex_edge | 09:27:26 | medium10–20 | 19.53 | 19.87 | TARGET (premium +20.2 %) |
| 2026-11-23 | apex_edge | 09:37:06 | small<10 | 1.79 | -9.91 | STOP (premium -10.2 %) |
| 2026-11-23 | apex_edge | 09:59:42 | medium10–20 | 19.75 | 19.08 | TARGET (premium +20.2 %) |
| 2026-11-23 | spot_orb45 | 10:51:49 | runner20+ | 24.78 | 10.64 | LOCK (148.70 fell 10.8 % from best 166.75; armed +18 % at 11:04:27) |
| 2026-11-25 | apex_edge | 09:25:43 | runner20+ | 20.41 | 20.23 | TARGET (premium +20.2 %) |
| 2026-11-25 | apex_edge | 09:38:27 | medium10–20 | 11.00 | -0.15 | TIME (max hold 30 min) |
| 2026-11-25 | apex_edge | 12:16:18 | medium10–20 | 19.97 | 19.91 | TARGET (premium +20.1 %) |
| 2026-11-25 | apex_edge | 13:30:03 | medium10–20 | 11.25 | -7.66 | TIME (max hold 30 min) |
| 2026-11-25 | apex_edge | 14:23:05 | small<10 | 9.68 | 6.20 | TIME (max hold 30 min) |
| 2026-11-25 | spot_orb45 | 10:18:50 | runner20+ | 33.77 | 34.30 | BOOK at 25900 25900.0 (locked +18 % at 10:55:11) |
| 2026-11-25 | spot_orb45 | 13:06:53 | small<10 | 9.79 | -23.67 | TIME (15:00 book flatten) |
| 2026-11-26 | apex_edge | 09:30:32 | runner20+ | 20.48 | 20.82 | TARGET (premium +20.8 %) |
| 2026-11-26 | apex_edge | 09:51:13 | small<10 | 1.57 | -9.96 | STOP (premium -10.1 %) |
| 2026-11-26 | apex_edge | 11:54:14 | small<10 | 0.32 | -6.12 | TIME (max hold 30 min) |
| 2026-11-26 | apex_edge | 13:19:19 | medium10–20 | 18.68 | 10.94 | TIME (max hold 30 min) |
| 2026-11-26 | spot_orb45 | 10:18:20 | small<10 | 7.25 | 7.52 | BOOK at 25900 25900.0 |
| 2026-11-27 | apex_edge | 09:33:51 | medium10–20 | 11.56 | 2.73 | TIME (max hold 30 min) |
| 2026-11-27 | apex_edge | 11:38:55 | medium10–20 | 12.36 | -9.41 | STOP (premium -10.1 %) |
| 2026-11-27 | apex_edge | 12:05:55 | small<10 | 9.83 | 0.11 | TIME (max hold 30 min) |
| 2026-11-27 | apex_edge | 12:42:00 | medium10–20 | 13.38 | 11.68 | TIME (max hold 30 min) |
| 2026-11-27 | apex_edge | 13:49:51 | medium10–20 | 18.15 | 11.05 | TIME (max hold 30 min) |
| 2026-11-27 | spot_orb45 | 10:25:17 | medium10–20 | 18.98 | 17.64 | BOOK at PDL 25734.0 (locked +18 % at 10:55:35) |

Original recorded entry/exit quantities and rupees, together with every simulated alternative, are available in `audit.json`. These source trades are not all Conductor trades and must not be pooled by adding their P&L.
