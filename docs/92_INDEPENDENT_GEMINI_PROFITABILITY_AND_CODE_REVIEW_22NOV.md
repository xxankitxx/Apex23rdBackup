# 92 — Independent review of Gemini's latest changes: profitability, execution and UI

Date: 22 November 2026 (IST). Review of documents 75–91 and the current working tree, following review 74.

## 1. Verdict

**There are real repairs and a promising improvement in the expansion strategy's standalone historical results. There is not yet reliable evidence that the current Conductor has achieved the reported profit increase or reduced live losses. Several integration defects prevent it from behaving as described.**

The distinction matters: a useful strategy can coexist with an invalid portfolio report. I would preserve the useful work and repair its execution and measurement rather than dismiss the entire project.

This review makes no deployment, champion, pool or sizing changes. All-in whole-lot sizing remains the owner's requirement. The only files added are review documentation, reproducible diagnostic scripts and their results. No orders were placed and no production source was edited.

The most important findings are:

1. `adv_expand` is added to the pool but rejected by normal-day regime admission. The same admission test permits it on expiry, contrary to the intended allocation.
2. The main Conductor does not supply closed-trade history to the new account loss-control gates. Their helper tests pass, but those gates do not operate through this main-account call path.
3. The reported cross-veto profit uses future expansion episodes and their future peaks, not the actual causal R-032 rule.
4. The reported combined account compounds trades without enforcing position occupancy. Some subsequent trades use profit from an earlier trade that has not actually exited yet.
5. Early-cushion research changes only trades already known to have lost. It does not test whether winners would have been stopped earlier.
6. The new HUD presents hand-written probabilities and holding instructions as calibrated, executable guidance. Its instructions differ materially from the actual exit code.
7. Council restart persistence remains incomplete at the adapter boundary, despite the new strategy-level repair test passing.

## 2. What was independently checked

- Read all new documents 75–91; inspected their cited scripts, CSVs, model evaluation code, live routing, rule registration, source exits, adapter, context construction, Voice and frontend rendering.
- Ran the combined targeted regression suite: **107 passed in 9.66 seconds**. This includes production-readiness, Conductor, restricted-book, doc65, chop, doc74 repair, doc71/72 repair, conviction, Voice and normal-duo tests.
- Replayed the **current `adv_expand` class across all 18 non-expiry FastLab sessions**, independently of the report-writing scripts.
- Recomputed daily all-in whole-lot capital from both its old saved trade ledger and the new replay; added a separate 50-basis-point round-trip friction sensitivity.
- Recomputed the latest three financial CSV totals and the future-episode cross-veto filter.
- Executed focused routing, account-history, adapter persistence, missing-heavyweight, UI-policy and corrupted-feed counterexamples.
- Recalculated probability Brier scores from the saved prediction CSV.
- Compared all nine previously hashed November paper JSON files against the original review hashes: **all nine match**. The historical paper records have not been rewritten in those files.

Evidence and reproduction:

- `research/audits/doc92_review.py` → `research/audits/doc92_results/findings.json`, `current_expansion_trades.csv`, `current_expansion_days.csv`.
- `research/audits/doc92_integration.py` → `research/audits/doc92_results/integration.json`.
- `research/audits/doc92_metrics.py` → `research/audits/doc92_results/metrics.json`.
- Console logs: `research/audits/doc92_run.log`, `research/audits/doc92_metrics.log`.
- Run from repository root with Python 3.13: `py -3.13 -m research.audits.doc92_review`, then the integration and metrics modules.

The checked market records still end on **20 November**, before the weekend changes. They cannot provide post-change observed trading results. This is a code and historical-research review, not verification of broker execution. UI conclusions below concern its actual data/rendering paths; this review did not perform a browser visual-layout test.

## 3. What has genuinely improved

### Earlier mechanical defects

The filler branch now invokes the protective exit helper when its own target/stop has not fired. This addresses a consequential omission: most of the saved 20 November t28 filler trades used that branch.

The premium peak now has an unrounded internal value plus a tolerance. Repeated observations of the same price no longer continually reset the stall timer merely because the displayed peak was rounded down. Exit reasons are formatted from the current gain instead of preserving an obsolete arming-time gain.

Conductor/Voice now propagate additional floor, duration, stall and pending-exit fields. Normal-session leader selection was corrected. The generic saved-trade simulator's global-policy leakage was removed. The pre-21-November c20 stall branch is date-gated, and one previously inconsistent FastLab ramp point is aligned. These are meaningful improvements, although a passing point comparison does not establish complete simulator parity.

The new expansion class does use causal rolling forward ranges, BankNifty returns and heavyweight returns. It offers a materially different entry mechanism from waiting exclusively for pullbacks. Its upper-bound pruning is a reasonable optimization: if the non-heavyweight components plus the maximum possible heavyweight score cannot reach the threshold, the expensive calculation is unnecessary.

None of those benefits depends on accepting the documents' stronger claims of certainty.

### Independent standalone results

Both columns below use 18 normal sessions, ₹100,000 reset each day, whole lots of 65, chronological compounding within each standalone book. Prices are FastLab ask entries/bid exits; **fees are not deducted**.

| Metric | Older saved expansion ledger | Current class, independently replayed |
|---|---:|---:|
| Trades | 204 | 190 |
| Winners / losers | 75 / 129 | 79 / 111 |
| Losing-trade rate | 63.24% | 58.42% |
| Sum of premium points | +14.50 | +341.10 |
| Sum of daily gross rupee profits | −₹76,982.68 | **+₹141,485.50** |
| With an additional 50 bp of entry notional charged per completed trade | −₹144,847.24 | **+₹67,773.51** |
| Positive / negative / flat sessions | 6 / 12 / 0 | 9 / 8 / 1 |
| Worst daily result | −₹45,886.73 | **−₹61,301.52** |
| Gross total after removing the best day | −₹139,821.43 | +₹79,793.99 |

This is favorable evidence for the latest **standalone expansion implementation** on the already examined tapes. Its losing-trade frequency fell and aggregate historical profit improved. However, its worst day became substantially worse. It does not justify saying both profit and downside improved in every important sense.

The friction column is a sensitivity calculation, not a broker-fee estimate. It resizes whole lots after every stressed trade. It does not model market depth, partial fills or additional time delays.

There are further limits: FastLab assigns age 0.5 seconds to finite quotes after preprocessing that permits quotes up to 30 seconds old; fills then treat any age below the sentinel as available. It also has a 0.50 entry delta check rather than the Conductor's 0.52 constraint. The replay does not include Conductor contention, R-032, account-level admission or all live data-quality handling. The older ledger is an archived result, not a fresh replay of an immutable old source snapshot. Thus this comparison is informative, but it is not a clean controlled release comparison.

**The latest report's current portfolio numbers also do not reproduce from this current expansion class:** its 190 expansion trades differ from the 167 implied by 270 total minus 67 expiry minus 36 filtered baseline trades. Pin source hashes and regenerate the report before attributing this difference to a particular change.

## 4. Why the headline profit is not verified

### 4.1 Future information is used to choose which baseline trades disappear — P1

`research/council/simulate_upgraded_loss_reduction.py:50–64` loads `unified_atm_expansion_episodes.csv`. It removes opposite-side baseline entries between `t_start_s - 180` and **`t_peak_s`**. An entry can therefore be deleted because of an expansion that has not started yet, or because of a peak that is not known until later.

Independent reconstruction finds:

- 109 baseline trades, −18.20 points.
- 73 removed trades, **including 24 winners**.
- 36 survivors, +300.25 points.

This exactly explains the celebrated filtered result. It is an ex-post opportunity study, not a replay of a deployable entry rule. The live R-032 is simply `breadth_dir < .35 AND fmv300 < -15`. It does not consult those episodes or calculate opposite AEI. Its realized effect cannot be inferred from the +300.25 figure.

**Solution:** keep future episodes only as outcome labels. At each candidate timestamp run the actual causal rule against the available snapshot, record accepted/rejected and its reason, and follow both populations forward. Recompute account outcomes after all changed admissions. Include rejected winners; the existing filter demonstrably removes them.

### 4.2 The combined financial simulation spends occupied capital — P1

In the same script, normal-day trades are combined and sorted by entry time. The combined records omit exit time, and lines 116–122 immediately add each entire trade's profit to capital. There is no busy-until state, pending order, contention or takeover processing.

In the current expansion plus oracle-filtered baseline diagnostic, **20 candidates overlap an already accepted position**. For example, on 21 October a baseline entry at second 1808 is inserted while an expansion trade remains open until second 1873. Other baseline entries occur during an expansion holding that lasts until second 3703.

A simple first-entry occupancy filter changes the normal-day total to ₹110,158.75 in that diagnostic. **That is not a corrected system-profit estimate**: it still contains the future-information filter and old baseline exits. Its purpose is to demonstrate that chronology materially changes the answer.

**Solution:** use the existing actual account ownership/admission machinery in a chronological replay. Store entry and exit event times, reserve all-in capital while held, settle proceeds only at exit, and implement the same priorities and pending-entry behavior. A sum of independently profitable books is not the return of one all-in account.

### 4.3 Early-cushion profit is manufactured by outcome-conditioned editing — P1

`generate_monthly_profitability_report.py:74` explicitly applies the new cushion only when `pnl < 0 and pk_pct >= 4.5`. It replaces the losing result with an exact +0.5% return. Winners are left untouched, quantities are not recalculated from adjusted capital, and entry/exit chronology and later loss-control decisions are not rerun.

This makes the claim that no winners were sacrificed true by construction. A later winner may have crossed the proposed scratch floor before eventually recovering; knowing its ultimate peak does not answer that question. A gap can also skip the exact floor price. The lookup omits book identity, so coincident trades from different books may overwrite each other's peak evidence.

`simulate_dynamic_holding.py` similarly maps terminal peak values into hypothetical retained returns. It is a scenario calculation, not a causal holding-policy replay.

**Solution:** apply the exit policy to every path, including winners, on the exact executable-price and smoothing basis. Stop at the first actual threshold crossing, fill using subsequent eligible quotes, regenerate later opportunities, lot counts and account vetoes. Report both saved losses and clipped winners.

### 4.4 Report totals are internally inconsistent

The CSV totals themselves add up as follows; their simulation deficiencies remain:

| Saved report generation | Gross profit sum | Wins / losses | Green sessions | Worst session |
|---|---:|---:|---:|---:|
| Fresh daily baseline | ₹1,225,366.98 | 127 / 180 | 11 | −₹45,886.73 |
| Previous upgrade | ₹1,485,568.48 | 125 / 155 | 14 | −₹38,587.25 |
| Latest 200-agent CSV | ₹1,522,065.97 | 121 / 149 | 16 | **−₹37,631.75** |

Doc91 instead advertises a latest worst day of −₹28,688 and baseline −₹52,702.50. Those are not the worst daily results in the linked CSVs. Daily closing loss should also not be called maximum intraday drawdown without an equity path.

The latest CSV's ₹1,131,279.42 expiry contribution is unchanged across all three versions: about **74.3% of the final total**. This does not invalidate an expiry edge, but it does mean the large portfolio headline obscures the normal-session question.

The claimed reduction from 180 to 149 losing trades accompanies a reduction from 127 to 121 winners. “37 trades removed” is not “37 losses eliminated.” Nor does 125 remaining winners prove preservation of the same 125 trades; trade identities and altered paths must be matched.

Docs77–80 use saved source trades to discuss changed source exits. A saved-trade admission simulator cannot measure an exit change whose trades were never regenerated. They also alternate between daily and trade profit-factor definitions. Doc80 mislabels several expiry dates despite correct metadata being available elsewhere. Doc85 multiplies some point totals by 650 while describing 65 quantity.

These reports omit actual transaction charges from the P&L loops. Doc75 still lists option-sale STT as 0.10%; NSE currently lists **0.15% effective 1 April 2026**. Its parenthesis “0.10% (100 bps)” also has a unit error: 0.10% is 10 bp. Verify the complete fee schedule and actual brokerage plan, and label gross versus net correctly. [NSE levy schedule](https://www.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies).

## 5. Live integration defects and concrete repairs

### 5.1 Expansion routing is reversed relative to the intended purpose — P1

`apex/engine/conductor.py:779` defines the normal regime list as only `t28_fwd` and `t28_fill`. `regime_admit` rejects all other books on normal days, including the newly registered `adv_expand`. On expiry it rejects those two names and allows the expansion book through this regime test.

Reproduction: normal expansion → `regime: normal session trades t28 duo only`; same book on expiry → no regime refusal. Other guards may still prevent an expiry entry; this finding concerns the regime routing itself.

**Repair:** express expiry and normal membership explicitly, deriving admission and UI eligibility from one policy definition. Include the intended expansion membership in that definition as part of the owner's chosen design. Test actual `Conductor._check`/entry ownership, not just whether the pool JSON contains a name. Do not silently broaden expiry membership as a side effect of adding a normal book.

### 5.2 Main-account loss gates receive no history — P1

`Conductor.admit` at lines 641/644 calls `regime_admit(self.day, m, pe)` without `closed` or `now_s`. All three new account gates are inside `if closed:`. The adaptive account path at line 1222 does supply history, explaining how helper/simulator tests can look correct while the principal path is incomplete.

Reproduction: with main-account closed capital ₹70,000, admission of an otherwise eligible t28 trade returns no refusal. Calling the helper with that same history returns the expected circuit-breaker reason.

**Repair:** pass the actual account's closed trades and current decision timestamp through every applicable main-account admission path, including takeover checks. Test whipsaw and level memory end to end as well. These are admissions brakes, not guaranteed 20% loss caps: an open trade can cross that loss level before closing.

### 5.3 R-032 applies on expiry too — P1

The register says normal days, but `family`/prose does not impose execution scope. The tier-1 guard is applied to all matching members; the generic rule evaluates its two factors without an expiry condition. The integration probe produces an R-032 veto on a supplied expiry context.

**Repair:** encode normal-session scope in executable policy, using actual session and contract expiry metadata. Verify both CE and PE side normalization. The existing weather photo does direction-adjust `fmv300`; there is no need to invent a sign bug here.

### 5.4 Restart-floor state is written to a temporary dictionary — P1

The c20 strategy now reads/writes `earned_floor_val`, `earned_floor_kind` and `pb_i` at the top of its `pos`. But `Adapter.step` creates a fresh `spos` dictionary each tick. Only its nested `st` is shared with the persistent book position. The new top-level fields are neither supplied from the saved book nor copied back.

The adapter probe confirms the persistent book has no saved floor and the second strategy call has no previous top-level floor. The strategy's in-memory floor can survive ordinary ticks; the defect concerns persistence and restart. The supplied restart test constructs an already-populated strategy dictionary, bypassing this failing bridge.

**Repair:** put strategy-owned state in `pos['st']` consistently, or explicitly serialize/restore every required field at the adapter boundary. Test actual adapter → book save → reload → new adapter with a previously earned floor and peak timestamp.

### 5.5 Expansion display and exits disagree — P2

`adv_expand._floor` displays entry × 1.03 once breakeven is armed. `_exit` uses entry × 1.02. At entry 100, peak 115 and bid 102.50, the UI floor is 103 while no premium-floor sale is requested.

**Repair:** one pure exit-threshold calculation should supply both execution and telemetry. Its semantic fields should include armed state, price basis, exact floor and triggering condition. The generic adapter also expects uppercase parameter names for several fields; expansion's lowercase dictionary leaves some arm/stop telemetry absent.

### 5.6 “Zero-crash” hardening is incomplete — P2

The new checks correctly reject None ATM values and zero/negative/NaN bids. They do not reject positive infinity: an infinite bid sets `peak_bid=inf` and produces a GIVEBACK sell. `_exit` checks column bounds but not row bounds; the out-of-range probe raises `IndexError`. `_pick` similarly assumes compatible ask/age/delta shapes.

The normal adapter bounds the session index, so the out-of-range probe is not proof that ordinary live ticks crash. It does disprove the broader fault-tolerance claim and matters for malformed/replay inputs. The null-feed test also returns before executing the held-position exit branch when the forward remains NaN.

**Repair:** finite positive quote checks, consistent shape/index validation, and a separate premium-risk path that can operate when the forward is unavailable. Test the specific branches with valid forward plus corrupted option data.

### 5.7 The advertised heavyweight gate is a soft score — P2/design mismatch

Alignment is `mean(d_log_v > 0)`, an unweighted fraction of valid stocks, not 60% of index weight. More importantly, there is no mandatory 60% condition. Coil 30 + BankNifty 18 + breakout 20 already reaches 68 with no heavyweight data at all. The probe returns a CE signal with `coil+bnf+hw` in its reason despite absent heavyweights. `SKEW_MIN` is unused; there is no absorption/depth term in this implementation.

**Repair:** decide explicitly whether heavyweight support is a required condition or an optional score contribution. Implement and describe that choice consistently. Track weighted breadth and fresh-data coverage separately. Report the actual contributing components instead of asserting all stages are present.

### 5.8 More sources of avoidable silence and prolonged holds

- `_signal` consumes the ten-minute same-side rearm before strike selection and before downstream order acceptance. An unfillable trigger can suppress a later valid opportunity. Separate signal debounce from accepted-entry cooldown; record why retry is allowed or blocked.
- Forward “age” counts unchanged values, not receive timestamps. A fresh but unchanged market is treated as stale. Carry explicit timestamp/freshness metadata rather than inferring it from price movement.
- A fixed 10:10–10:55 normal-session veto was reintroduced after doc79 explicitly rejected time-window filtering. That is a design reversal, not an invariant-preserving mathematical upgrade. Its effect needs paired blocked-winner and blocked-loser accounting.
- Normal expansion has a 5,400-second maximum hold and no dedicated no-progress/stall exit. The t28 stall lock requires a sufficient peak (normally at least 8%). A never-moving trade need not reach that threshold. Thus the original “why does it hold a non-mover?” problem is not generally solved.
- Gap time still qualifies as elapsed stall time in the paper helper. “No fresh observations for 130 seconds” and “130 seconds of observed stagnation” require different treatment.

## 6. Probability research and UI: useful structure, unreliable meaning

### The claimed out-of-fold runner separation is in-sample

`run_50_agents_holding_investigation.py:140–150` fits random forest and gradient boosting on all `X,y`, predicts on that same `X`, then forms the reported conviction quintiles. Doc82 calls that table out-of-fold. It is not. The 78.1% hit rate and zero-runner lower groups cannot establish advance predictive reliability.

The earlier logistic study does leave a day out, which is better than fitting and scoring identical rows. However, it trains on future days relative to early test days and fills missing values using full-dataset medians. It is not chronological deployment simulation. Eight +30% examples cannot establish a dependable high-confidence runner service.

Independent recalculation of its saved predictions:

| Target | Model Brier score | Constant full-sample frequency diagnostic |
|---|---:|---:|
| ≥10% | 0.275659 | 0.247659 |
| ≥20% | 0.134310 | 0.107555 |
| ≥30% | 0.071898 | 0.048949 |

Lower is better. All three fail even this simple retrospective reference. The reference uses the complete sample frequency and is not itself a deployable test; the proper next comparison is a training-fold-only prior. Nevertheless, these results plainly do not justify declaring the probabilities calibrated. AUC measures ordering, not whether an advertised 78% is trustworthy. Official guidance distinguishes calibration from discrimination and recommends time-aware validation for temporal data. [Calibration](https://scikit-learn.org/stable/modules/calibration.html); [cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html).

### The production probability formulas are a different model altogether

`trade_conviction.py` uses manually chosen score increments and tier-specific arithmetic such as `p_20 = .68 + (score - 65) * .004`. It loads no fitted model or calibration artifact from either study. Therefore neither study validates those percentages.

It also reads `pb_trade`, `orb_trade` and `pressure` from the entry context, while the inspected normal engine context exposes `pb`, `edge`, `weather`, etc.; the pressure view is constructed separately for UI state. In the probe, a supplied real-context `pb.rng=80` is described as a **25-point impulse**, and available edge imbalance is replaced by balanced default depth. The headroom calculation multiplies the true percentage by ten in the day-level path: 50 points above 25,000 is **0.2%**, but commentary calls it **2.0%**. The fallback uses another scaling convention.

Missing values should become “unavailable,” not confident measurements. Depth imbalance alone also cannot establish that observed traders are institutional buyers.

### The UI gives instructions that execution does not follow

The new HUD's placement is sensible in principle: prominent holding directive, target information and an expandable explanation adjacent to the open position. The current content, however, is not a trustworthy account of the system's behavior:

- It says hard stop −15% universally. Actual t28 fillers have a −7% bracket and their non-filler premium hard stop is −10%.
- It promises 60/240-second conviction-specific stall behavior. The t28 configuration remains 120 seconds; the exit helper does not read conviction to choose a policy.
- It can say “do not scalp at +10%” while a filler retains a fixed +10% target.
- It calls an 80% *retention* fraction an 80% *giveback* tolerance, reversing the meaning.
- It announces a cushion from raw current return crossing 4.5%, although actual arming uses smoothed gain and book-specific policy. Expansion has no such early-cushion rule.
- It says “eliminating all downside risk” and “free roll,” reintroducing precisely the false execution guarantee corrected earlier.
- `STALL_LOCK` means a floor has tightened; “HARVEST NOW” is not necessarily an actual exit request. Pending-sale state must take precedence over an entry-time HOLD directive.
- The generic runner floor retaining 70% cannot loosen a previously active 80% retention floor. With current t28 `gt_arm_pct=20` and `gt_keep=.8`, the generic 70% runner branch does not create the advertised wider leash.

**Repair:** create one structured `effective_exit_policy` and `decision_state` generated by the owning book. Render its true stop, target, floor, price basis, fresh-observation stall duration and pending order. Keep any estimated target model separate, labeled with model version, horizon, missing-data status and calibration support. Commentary should explain the decision that will actually occur, not issue a competing strategy.

Example truthful paragraph: “The account is following the t28 filler entry. Its fixed target is +10% and its initial filler stop is −7%. The smoothed gain has armed a +0.5% exit threshold; this is an exit trigger, not a guaranteed fill. No sale is pending. The system will continue holding until its owning exit rule triggers. The heavyweight input is unavailable, so no heavyweight confirmation is claimed.” Generate the numbers and conditions from runtime fields, not this example text.

## 7. A stronger route to more profitable entries and better exits

These proposals preserve whole-lot all-in allocation and leave deployment decisions with the owner. They are testable improvements, not promises of profit.

### A. Repair the candidate-to-account funnel first

Persist, for every candidate: source, timestamp, expiry, side, chosen strike, component scores, freshness/coverage, delta, spread, each admission result, account occupancy and final action. Distinguish “no signal,” “signal but no strike,” “rule veto,” “capital already occupied,” “order waiting” and “filled.”

This directly answers why the system is quiet and prevents another week optimizing a strategy the main account cannot admit. Produce opportunity attribution by causal rejection reason, not by selecting future price troughs and assuming they were tradable.

### B. Model entry quality separately for pullbacks and expansion

The research is right that negative instantaneous flow can accompany a good pullback. Requiring the same positive-flow threshold for every setup can remove exactly the entries sought.

For pullbacks, test deceleration of adverse flow followed by recovery, level acceptance and contraction of adverse excursion. For expansion, test a fresh break with persistent forward velocity, weighted constituent contribution and sister-index confirmation. Use sequential conditions, not an assertion that every successful expansion follows one invariant physical law.

For sister indices, estimate confirmation relative to a rolling causal relationship with Nifty; otherwise the bank-heavy stock basket and BankNifty can count much of the same evidence twice. Record stock coverage and timestamps. Compare each added feature against the simpler model on held-out chronological days, measuring incremental net payoff and accepted opportunity count.

### C. Predict first-passage outcomes on executable prices

Instead of “will this trade's ultimate saved peak exceed 20%?”, estimate probabilities of reaching a bid-based profit target **before** a defined loss/thesis boundary and before a fixed horizon. Build targets at 2, 5, 10 and 20 minutes from every eligible candidate, including rejected candidates, with no post-entry information in entry features.

This separates three questions currently conflated: whether to enter, whether there is runner potential, and whether to continue holding now. Existing-book peak labels are censored by that book's exit: exiting a filler at +10% does not prove the underlying contract had no later runner capacity.

Use the actual option path and Greeks as explanatory inputs for expected delta/gamma movement, IV repricing and theta drag. Greeks by themselves are sensitivities, not probabilities of favorable direction. A useful entry needs expected realizable movement exceeding spread, fees and adverse-selection cost.

### D. Treat holding as a repeated decision with a measurable opportunity cost

At each fresh observation, compare the expected incremental proceeds from holding over the next horizon against selling now. Condition on signed forward progress, change in heavyweight support, volatility-adjusted adverse excursion, proximity to the thesis-invalidating level, IV change and elapsed **observed** time.

For non-movers, evaluate a progress requirement scaled by the movement expected when the trade was opened. Do not use an unconditional “exit every trade at 10 minutes”: slow winners exist. Conversely, do not let a weak trade wait indefinitely merely because it never gained enough to arm a profitable-stall lock.

Evaluate the full path for all winners and losers. Record saved loss, surrendered winner profit, released occupancy time, re-entry cost and resulting account P&L. Reject an exit alteration if its aggregate account effect is worse, even when it makes 20 November look better.

### E. Replace time-window explanations with measured state evidence

The current 45-minute clock veto may improve some in-sample totals, but it guarantees silence even during a genuine expansion in that interval. Test a state-based alternative: repeated failed directional breaks plus low forward efficiency, weakening cross-asset confirmation and unfavorable spread-to-move ratio. Re-enable entries on fresh evidence of range acceptance/breakout, with hysteresis to prevent rapid flips.

Compare clock-only, state-only and unchanged policies on identical tapes. Count good entries excluded and bad entries admitted. A theory about “institutional lunch” is not a substitute for that comparison.

## 8. Validation that can settle the profitability question

1. **Pin the experiment:** source/config/pool/register hashes, data hashes, expiry metadata, feature schema, costs and policy-effective-date behavior. Historical dates should not accidentally select an old exit package when testing today's candidate.
2. **Prove integration:** main-account routing, guards, history gates, source exits, restart persistence and UI state use one consistent policy. Include an accepted normal expansion candidate in the account-level test.
3. **Replay baseline and candidate on the same chronological engine:** use one account, fresh quote ages, true timestamps, pending fills, actual whole-lot affordability and depth/cost assumptions. Regenerate source trades when exits change.
4. **Use chronological outer folds:** choose thresholds and calibrate only on earlier training sessions; test on later untouched sessions. Purge overlapping outcome horizons at boundaries. Fit imputers within training folds. Existing repeatedly tuned tapes remain development evidence, even if relabeled “test.”
5. **Report paired account results:** gross and cost-net P&L, trade counts, losing trades, average/tail loss, daily equity drawdown, worst day, normal/expiry split, opportunity coverage and time spent holding non-movers. Show best-day exclusion and friction sensitivity.
6. **Validate predictions separately:** train-only base-rate benchmark, Brier/log loss, reliability by probability bin and number of independent days/events. Require horizon and price basis beside every probability. Group related trades/books from the same market event rather than pretending each is an independent experiment.
7. **Generate docs from artifacts:** do not manually copy results across revisions. Every financial row should trace to trade IDs and immutable source hashes. Labels should distinguish observed paper sessions, standalone replay, full-account replay and hypothetical calculation.

The “50-agent” artifact generator deserves an evidence correction too: `run_50_agents.py` assigns pre-written findings and projected improvements by agent ID. Its output is a collection of authored reports, not evidence that 50 independent code examinations or measured profit projections occurred. No inference about private external sessions is needed; the checked local artifacts do not establish those claims. Agent count is not a validation statistic.

## 9. Repair order and handoff to Gemini

**First:** fix normal/expiry membership, main-account history propagation, R-032 scope and adapter persistence. These are behavior defects with direct reproductions. Add integration tests at the failing boundaries rather than more tests that call helpers in isolation.

**Second:** unify execution thresholds and UI descriptions. Correct headroom units and context keys; identify heuristic scores honestly; stop claiming conviction-dependent exits that are not implemented. Include pending exits and unavailable data in the commentary.

**Third:** replace outcome-edited and future-filtered financial reports with one chronological account replay. Correct costs, quote age, delta requirements and version attribution. Regenerate docs instead of layering a newer headline over an older ledger.

**Then:** evaluate causal expansion/pullback features and progress-sensitive holding using the protocol above. The independently positive expansion result is worth developing; its worse worst day and integration failures must be addressed in the same work.

**Summary to Gemini:** Your filler-exit, precision and telemetry repairs are useful, and the current expansion class has materially better aggregate standalone historical performance than its older saved ledger. However, the live normal-session Conductor refuses that book, its new account-history gates are unwired in the main path, the claimed R-032 benefit uses future peaks, and portfolio compounding ignores overlapping holdings. The holding-confidence UI is a hand-written score with mismatched input keys and rules, not the validated model described in the docs. Repair these concrete boundaries and regenerate a causal, costed, single-account comparison. Preserve the owner's all-in sizing and leave deployment choices with the owner. The evidence supports further development; it does not support the current claims of verified live profit or comprehensive loss reduction.
