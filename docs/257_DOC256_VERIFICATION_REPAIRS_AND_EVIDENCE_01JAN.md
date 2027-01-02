# 257 · What was stopping Evolution, what changed and what remains unproved

**Review of [Doc 256](256_CLAUDE_AUDIT_OF_DOC_254_01JAN.md) and [Doc 254](254_AUTOMATED_EVOLUTION_AND_FUNDED_COMPARISONS_01JAN.md) · 1–2 January 2027 IST**

## Decision for the owner

Claude's central criticism holds. A dropped observer publication could invalidate a day even when it was outside every trade. A single missing five-second quote could also suppress a decision for an entire group. The second problem would have persisted even with perfect journal bookkeeping. The six sessions inspected contain **zero fully sampled long trades**.

The changes apply to the detached prospective paper comparison, its after-close reviewer and the Evolution dashboard. The champion, its two underlying books, the registered comparison, time restrictions, subscription list, position sizing and live order logic are unchanged. Every funded comparison continues to use its own full available cash, whole lots, eligible depth and charges. There is no shared portfolio made by summing alternatives. An all-in order can be missed for lack of depth. We never replace it with an arbitrary smaller position.

**There is no measured improvement to live profit yet.** No historical replay, engine run on recorded input, broker calls, restart, schedule, deployment, Git commit or push was needed. Stored receipts were counted directly. All new signal, pricing, fault and timing experiments used generated inputs. A better discovery process can still return no candidate. The owner remains the only person who can authorize a live change.

## 1 · Independent evidence from the six saved sessions

[Counting code](../research/audits/doc257_receipts.py) · [Aggregate receipts](evidence257/clock-audit.json). The program reads the booked conductor ledger, saved evidence timestamps and existing daily reviews. It checks each day's net against its saved review. It imports no strategy. A gap here means a gap in observations. It does not establish an exchange tick was lost.

| Date | Losses / trades | Net after recorded fees | Both legs swept | Counter change during hold | Gaps / age rejects | Timely marks / full windows |
|---|---:|---:|---:|---:|---:|---:|
| Dec 24 | 2 / 4 | ₹18,631.08 | 1 | 4 | 138 / 13 | 110 / 144 |
| Dec 28 | 2 / 4 | ₹13,870.18 | 0 | 1 | 4,250 / 137 | 100 / 120 |
| Dec 29 | 0 / 2 | ₹35,958.18 | 1 | 1 | 170 / 19 | 62 / 72 |
| Dec 30 | 2 / 5 | ₹3,220.05 | 0 | 4 | 1,795 / 118 | 134 / 180 |
| Dec 31 | 6 / 8 | −₹40,058.46 | 3 | 1 | 70 / 3 | 193 / 244 |
| Jan 1 | 1 / 3 | ₹20,674.81 | 1 | 0 | 15 / 2 | 80 / 108 |
| **Total** | **13 / 26** | **₹52,295.84** | **6** | **11** | | **679 / 868** |

- **Questions 1–3.** All six fail the prior no-interruption condition on the recorded clocks. The first numbers in Claude's pairs are gaps. Total skipped on 1 January was 17, comprising 15 gaps and two age rejects. See `advance` and the age guard in [session_evidence.cjs](../apex/session_evidence.cjs) around lines 780–815. The earlier speed and display work did not convert rejections into successful observations. One-second storage can also mask shorter disruptions. Four of the six two-leg sweeps had no recorded counter change while held, spread across three dates. Fifteen of 26 trades had no observed counter increment. Neither fact reconstructs a missing mirror account. There is no defensible clean-day forecast for 4 January.
- **Denominator correction.** The 22 holds of at least 183 seconds had **623 / 792** strict marks, zero complete and a best of 34. The 679 / 868 counts cover **all 26** holds. A 105.01-second position adds a 869th due instant with less than a full three-second window. It contributed no extra strict mark. I verified contract, units, validity, halt/pause/guard, positive sweep, net availability and quote and depth timestamps strictly later than the due instant. These checks use saved bids and the original quantities. A new simulated purchase could have a different quantity. The record cannot establish exactly which new trades would qualify.
- Losing trades number 13. Subtract the three largest booked gains from total net and the residual is **−₹12,560.04**. This is a concentration diagnostic. Removing real trades would change subsequent lots. It is unsafe to declare success just because fewer trades lost.
- The 69 of 128 count comes from the earlier opportunity collector in Docs 249 and 251, before the new account experiment. It is not the funding rate of B, C or D. The 471-day minute reconstruction is a different experiment. I did not rerun it or carry its returns into these accounts.
- For Shadow 24 the two dates in §9 match all 48 rounded deltas. On Dec 29, 15 were worse, 1 better and 8 equal. On Jan 1, 4 were worse, 2 better and 18 equal. The dated reviews distinguish 15 and 13 economic histories respectively. Equal rounded daily profit alone would collapse too many. The JSON preserves the per-book differences for inspection.

### Question 7 · Regime coverage, including the mismatch with Claude

I counted the first saved quote clock in each second and required a corresponding futures value and consistent nonfuture ages. The older continuity rule clears its series on a bad clock. The last two columns are **availability checks only** on the same clocks, with no execution of the revised detector. They ignore exchange feed qualifiers and make no assumption that a matching strike, flow or anchor existed.

| Date | Clock seconds | Old unknown | Old two-way | Rising / falling seconds | Old 10–14.5s reference | Time span for new minute calculation | 10–25s reference available |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dec 29 | 23,320 | 100% | 0% | 0 / 0 | 4.57% | 54.76% | 56.58% |
| Dec 30 | 22,426 | 98.29% | 1.71% | 0 / 0 | 26.97% | 76.96% | 79.27% |
| Dec 31 | 23,363 | 90.45% | 9.53% | 1 / 5 | 22.43% | 56.68% | 63.33% |
| Jan 1 | 23,385 | 99.93% | 0.07% | 0 / 0 | 3.18% | 40.79% | 47.13% |

No quiet seconds in that proxy. Dec 24 lacks the necessary clock and Dec 28 lacks the paired values. I cannot reproduce “at least 92% on every day” or “never up” literally. Choice of stored row, lag filters and sparse data matter. I agree that the old label was usually uninformative. Unknown still remains a valid result. The live publication counters will provide better evidence than one stored record per second.

## 2 · Disposition of all 22 findings

References below point to the updated working tree. The [verification manifest](evidence257/verification.json) identifies files and test commands. The two prospective policies were written before their corresponding simulations. Their constants are engineering choices, not fitted trading edges.

| ID | Finding and correction | Verification target |
|---|---|---|
| D1 | Confirmed. The observer records an interval and keeps the funded identity. It refuses pending fills across a gap and omits affected mark times. A break alone cannot erase unrelated purchases. Opening, close, publication density, official reconciliation and ledger integrity remain mandatory. | [learning254.js](../apex/static/learning254.js) 138–174 and 227–294, [reader](../apex/conductor/evolution_learning.py) 174–279 and [account audit](../apex/conductor/challenge254.py) 261–304, 507–631. |
| D2 | Confirmed. Each booked difference is split into full-depth, estimated and excluded amounts. They must add up in paise. Eight distinct dates with changed full-depth contributions, positive depth performance excluding the best day and a separate adjusted test are required against both references. Mixed days can contribute. | [challenge254.py](../apex/conductor/challenge254.py) 520–720. See the mixed-day and missing-trade tests. |
| D3 | Confirmed. Price endpoints and grid coverage separately. A witnessed threshold hit counts, an incomplete non-hit remains unknown. Preserve lower and upper possible hit frequencies. Stress missing endpoints in both directions. | [model](../apex/conductor/evolution_model257.py) 31–88, [simulation](evidence257/learning-checks.json). |
| D4 | Confirmed. A ₹1 difference used to veto an entire block. No displaced runner allowed. Each must retain at least 95% and aggregate matched runner rupees at least 99%. Count losses and loss amount separately. No change to any live stop. | [account policy](evidence257/account-policy.md), challenge254.py 454–468, 690–720. |
| D5 | Confirmed. Missing, torn or unreadable final journals consume a scheduled slot and still trigger the calendar decision. If the whole closing review never ran, the next review recovers the preceding block and refuses backdated registration. | [reviewer](../apex/conductor/evolution_learning.py) 521–544, 575 onward, challenge254.py 789 onward. |
| D6 | Confirmed. Preserve the verified lifetime after-charge peak and favourable futures excursion through a gap. Require fresh recovery evidence. No interpolation or sale during the hole. | [accounts254.js](../apex/static/accounts254.js) 43–123, challenge254.py 165–259, example 7. |
| D7 | Confirmed. If the best net has cleared friction, the premium alone can trigger protection after three seconds off the high. A fresh full bid remains compulsory. A sale needs a later quote. | Same functions, examples 3, 3b and missing futures. |
| D8 | Confirmed in substance. One observation per second, at least eight points spanning 45 seconds, lookback 64.5 seconds, longest interval 15 seconds. Compare net direction with the square root of summed squared changes. A single jump cannot establish persistence. | learning254.js 61–79, 144–174. Generated trend, jump, range, quiet and missing-clock cases. |
| D9 | Confirmed. Seven local mechanisms have separate conditions. Consider nearest spot ATM, both ITMs and one OTM on each side. Use a 10–25 second same-token reference. The spread, freshness, trading-hour and pair-flat safeguards remain. Multiple strikes cannot multiply one directional decision. | learning254.js 20–125, 177–223, 345–421. |
| D10 | Confirmed. Ten source books now use five predeclared alternatives in source-specific order. Silent or sparse experiments rotate on a sufficiently observed block. A pass registers another block. A second pass creates owner review. An invalid comparison cannot pass. | [reviewer](../apex/conductor/evolution_learning.py) 27–46, 136–171, 331–429 and 638 onward. See limitations below. |
| D11 | Confirmed for the old whole-review identity. Preserve the original full-file audit seal. Use a separate decision fingerprint including the engine identity, settings, observer method, measurement logic and qualification rules. Dashboard wording and idea text no longer reset estimates. | evolution_learning.py 488–519, [evolution.py](../apex/conductor/evolution.py) 22–38, 820–847. JavaScript decision modules remain conservatively byte-versioned after newline normalization. |
| D12 | Confirmed. Missing mirror fills affect only the linked source contribution. A sale observed between consecutive publications must match exact official identifiers, times and its bounding observations. An unexplained omission still fails reconciliation. | challenge254.py 285–303, 507–631. Full actual balances still fund subsequent trades. |
| D13 | Confirmed. Cooldown starts only on eligibility. A refused or conflicting opportunity may be sampled for analysis without consuming buy eligibility. | learning254.js 391–421, checked again in the Python reader. |
| D14 | Confirmed. Count external signals seen, accepted and refused by cause. Reconcile the totals. Distinguish missing token, price, flow, spread, conflict, rank and cooldown. | learning254.js 344–421, evolution_learning.py 257–275, [dashboard](../apex/static/evolution.js) 207–240. |
| D15 | Confirmed. Cap 24 short probes and separately cap 48 extended ones. Report overflow. A full queue cannot invalidate other receipts. Missing outcomes remain missing. | learning254.js 250–309. Capacity and horizon fixtures. |
| D16 | Confirmed. Use day means, small-sample t critical values and a separate parent from other observations, then a neutral prior if necessary. Match side and expiry day before falling back to broader groups. | evolution_model257.py 26–119, learning254.js 115–126. |
| D17 | Confirmed. Keep the 60s and 180s observations. Check independent later bids at 300s, 600s and 1,800s, plus the matched actual official sale. A verified later runner protects its group from an avoid rule. | learning254.js 227–294, evolution_learning.py 79–134, 244–255, 285–328, 616–633. |
| D18 | Confirmed. A malformed event is counted locally. An unexpected frame exception raises an observer warning and forces an interruption on recovery. A torn write, inconsistent sequence or invalid terminal record still fails closed. | [session_evidence.cjs](../apex/session_evidence.cjs) 365–424, [fault injection](../tests/observer257.cjs). |
| D19 | Opportunity cost was obscured. Report displaced buys, winners, foregone profit, avoided loss and runner money before showing the account comparison. These amounts already contribute to booked P&L. | challenge254.py 470–565, evolution.js 259–312. |
| D20 | Confirmed. Sample absolute change per elapsed second at least one second apart, with elapsed-time decay. A long interval resets short-term noise without resetting the lifetime peak. | accounts254.js 83–123, challenge254.py 195–259. |
| D21 | Confirmed. Separate observed outcomes from forecasts. Suppress small-sample percentages on both sides of the API until 12 observations. Test screenshots say they are invented. | evolution_learning.py 285–328 and 435–461, evolution.js 327–395. |
| D22 | Confirmed. Show 10 new source trials separately from 24 older comparisons. Report whether today counted, interruptions, exclusions, initial eligibility and what must happen next. | evolution.js 207–240 and 356–440. |

## 3 · What will make a paper entry different

**Questions 11–14.** I originally used a fixed eight-day pseudo-sample and no pooling with a thin parent. That produced false precision. There was no measured economic justification for eight. The replacement gives equal weight to dates, excludes the same decision from the wider prior, uses another regime or a broader group when available, and falls back to 0% return and a 50% positive rate. Prior strength ranges from two to twelve dates as a function of dispersion. It is a heuristic. The 99% two-sided t multipliers at 5, 15 and 30 days are 4.6041, 2.9768 and 2.7564. These are screening bands on day means. They cannot establish that an individual trade will win.

- Try setup, regime, CE/PE and expiry-day status together first. Back off to setup and regime, then setup. Sparse unknown labels do not form a special trade rule. At least 5 dates and 12 priced observations are needed to publish a fitted cell. An action needs 15 priced dates, 30 priced cases, both time halves agreeing, at least 80% endpoints and 80% of funded marks.
- [Learning policy](evidence257/learning-policy.md) and [generated stress file](evidence257/learning-checks.json). A missing endpoint is stressed at minus and plus one premium unit. The screen clips values for that stress only. A long option can earn more than 100%. The positive stress is **not an upper bound on market profit**. We report uncapped measured money. A missing observation never becomes a trade, zero return or confirmed failure to run.
- For 300 generated groups at each of −5, 0 and +5 percentage points, all 300 positive and 300 negative groups were actionable when one intermediate mark was missing from every path. All 300 zero-mean groups stayed under observation. With 28 of 36 marks every group was withheld. With one endpoint missing from 40 cases, 123 negative groups and 57 positive groups remained actionable. With four missing endpoints no group acted. Missing bad outcomes was tested separately. Under the simple independent Normal fixture, the conservative band contained the chosen mean in 999, 999 and 998 out of 1,000 draws at 5, 15 and 30 dates. This says nothing definitive about market-day dependence.
- **A real constraint remains.** 623 / 792 is 78.66%, below the 80% rule if treated as a single group. This audit cannot say which individual groups would pass or whether endpoint completeness will improve. I did not tune the rule after seeing the simulation. Missing outcomes can continue to block a decision and are disclosed. We cannot honestly assign observed profits to unseen prices.
- A separate [ridge regression](../apex/conductor/evolution_model257.py) at lines 120–165 uses spread, expiry days, delta, change in implied volatility, order flow, directional futures move, stock support and space to the opposing level. It deduplicates contract/decision time, weights dates equally, encodes missing inputs, and fits after at least 200 distinct priced cases on 40 earlier dates. It is scored only against the *same later cases* as an available frozen group forecast. The two absolute errors are shown together. It cannot place a trade. It currently predicts the 180s outcome. Longer marks and the actual matched sale provide separate diagnostics.
- The old 180-second horizon, 180-second repetition cooldown, 5-second funding deadline, 3-second freshness test, 2% spread ceiling, 0.25-point margin floor and the new interval lengths are policy choices. The 0.25-point floor is an additional screen on net observations. It is not an estimate of actual brokerage. Charges are recomputed separately on both legs. Retaining the 180s reference preserves a comparable early checkpoint while longer observations address winners that start later.
- The ten labels are correlated. The seven local families now inspect eight spot-relative slots. A missing slot is counted in `coverage.bySlot`. No model-ATM substitution is made. The observer still receives only the quotes already published. [insight-flows.js](../apex/static/insight-flows.js) 172–200 rejects conflicting identities and quotes outside its supported model-ATM band. [insight-model.js](../apex/static/insight-model.js) 1416–1446 limits detailed candidate scoring to the published prefix. When spot and model ATM differ, eight requested slots do **not** guarantee eight fresh qualified readings.
- AVWAP requires a new confirmed state, with the underlying strict confirmation intact. A structure reversal requires a dated touch of an identified tested level. Weighted equity acceleration can precede premium expansion and records whether the basket led. For Nifty vs Bank Nifty disagreement neither automatically wins. Both option sides are inspected and the side must have basket support, traded volume and option confirmation. This remains a hypothesis. A vacuum uses several ask levels and evidence that depleted supply persisted. The premium detector records a Greek-based decomposition of the observed move. Derived IV and price cannot be counted as independent votes. Trend requires confirming market direction.
- Failed high and failed low are opposite directions of one mechanism. [entry253.js](../apex/static/entry253.js) 221–249 allows a consistent quiet print to pause the check. No breach or recovery can be established from the stale print, and the 30-second deadline is unchanged. Seller covering stays an existing external research label. The OI file clock establishes receipt time only. The rule cannot identify the closer or prove a distressed seller. I did not remove that comparison or claim it measures seller motives.
- A single publication can fund at most one idle direction. Same-side candidates use frozen lower estimates, spread and distance. Opposite signals are recorded as conflicts. A refused proposal may still be studied. Only an eligible signal starts the actual cooldown. The official pair still has the existing trading hours. No fresh time wall has been added.

## 4 · Protection checked at the first obtainable price

**Questions 5, 6 and 12.** After an interruption the old logic could replace a good market high with a falling starting point and never re-arm. Exact equality to the futures high also made protection depend on one point. In the research accounts, the lifetime maximum now survives. A premium-only branch can act on a full-size bid after at least three seconds without a new best. A stale underlying cannot prove a retracement. A new adequate premium quote may still be sufficient. The existing source exit still works.

The retained share is 0.35 plus 0.35 times retracement plus 0.15 times adverse pressure. The rupee floor subtracts 0.25 times recent noise. These coefficients were chosen by judgment. I found no validated optimum. Noise uses elapsed time and a verified interval preceding the decision, so the adverse move cannot increase its own allowance. The 1 Hz and 5 Hz staircase tests agree on the trigger and noise. The next obtainable price can still differ.

[Generated example receipts](evidence257/protection.json) · [JavaScript](../tests/protect257.cjs) · [independent verifier](../tests/test_protect257.py). Each example uses the full funded quantity, 975 units at ₹100.25, in isolation. Where a path ends the harness supplies a new bid explicitly. Values repeated in the sale column are later observations. These examples cannot be added together as account cash.

| Doc 256 example | Trigger bid | Subsequent sale bid | Net ₹ | What the example establishes |
|---|---:|---:|---:|---|
| 1 · runner | Source exit | 130 | +28,671.60 | Ordinary retracement did not cut the runner |
| 2 · reversal | 104 | 97 | −3,441.61 | Claude's “saves the trade” is too strong |
| 3 · flat futures | 105 | 101 | +450.91 | Premium-only protection can sell |
| 3b · one-point retracement | 105 | 105 | +4,343.42 | Same trigger bid, new quoted sale |
| 4 · heavyweights | 107 | 107 | +6,289.67 | A changed floor need not change the sale |
| 5 · volatility | 112 | 112 | +11,155.31 | The option can hold up through a futures reversal |
| 6 · thin book | Source exit | 113.025641 | +12,153.39 | Uses the whole available ladder required for the size |
| 7 · stale interval | 104 | 97 | −3,441.61 | Earlier peak survives. Execution can still lose |
| 8 · gap down | 96 | 95 | −5,387.86 | A floor cannot guarantee an execution price |

## 5 · How the funded decision is earned

A is the official paper account. A0 mirrors its entries and exits on the observer clock. B changes protection, C studies entries and extra opportunities, D combines both. Compare every change with **both A and A0**. Comparing only with A would misattribute observer fill differences to strategy. The comparison reports losses in trades and rupees, losing days, worst day, maximum booked decline, runner money, missed and displaced entries, total differences, turnover stress and results excluding the best date. Estimated or interrupted effects stay in the actual cash path, including the effect on later lots. They cannot masquerade as full-depth support. This is attribution, not a hypothetical recomputation of capital if a trade had never happened.

**Questions 8–10.** One rupee previously failed because the test asked whether each matched runner was smaller at all. The new individual and aggregate tolerances are explicit in the account policy. It remains possible for a runner just above 20% to finish just below that threshold. The money and count are both reported. A new loss on a prior non-loss, a missing runner, greater loss count, greater total losses or worse downside can still veto a candidate. A pass does not require *strictly fewer* losing trades. Equal counts are allowed under those other restrictions.

The qualification still requires 20 scheduled dates, at least 15 matched dates, at least eight distinct changed dates, a positive result without the best date, turnover stress, and multiplicity-adjusted paired tests on the full and depth components. Only one discovery winner can qualify on a fresh 20-session confirmation. The fixed decision is held through confirmation. No best-of-three replacement when it fails.

### How likely is a pass?

[Exact generated calculation](../tests/challenge_power257.py) · [Results](evidence257/challenge-power.json). The rows assume balanced references, three independent candidates, fresh blocks, neutral other risk gates and ±₹2,000 daily differences with one unchanged date. A 70% positive sign probability means a generated expectation of +₹800 per differing date. These are conditional two-block probabilities for this experiment. They are **not** expected live win rates. Candidate and day dependence, variable trade size and other gate failures can change them materially.

| Matched dates | Changed depth dates | Fair independent signs | 70% positive | 90% positive | Fair signs with 0.65 persistence parameter |
|---:|---:|---:|---:|---:|---:|
| 20 | 19 | 0.0274% | 17.79% | 96.48% | 5.45% |
| 20 | 14 | 0.00373% | 5.17% | 83.58% | 2.57% |
| 16 | 11 | 0.00121% | 1.72% | 65.32% | 2.13% |
| 20 | 7 | 0 | 0 | 0 | 0 |
| 14 | 10 | 0 | 0 | 0 | 0 |

In the mixed 20-date case, 1,851 of 524,288 equally likely sign paths pass one independent candidate. For independent candidates and blocks, the second-stage probability is `[1 − (1 − p)^3] × p`. A cluster of similar days increases the false confirmation rate. Even a positive underlying effect can fail often. This directly supports Claude's concern about power. It would be misleading to interpret the adjusted statistic as the probability the strategy works.

## 6 · Calendar, book progression and source identity

**Questions 4, 15 and 16.** A missing close now has an explicit reason, zero observed account rows and one consumed date. It never inserts ₹0 as a return. If the scheduled review runs despite a missing journal, a qualified result can be registered on time. If the whole review is absent, the next dated record can show a retrospective result for the preceding block. It cannot retrospectively select what was tested when today's session started. A compact, digest-checked plan projection is written at a completed review for the primary observer. A pending, corrupted, wrong-method, future or expired plan has no authority. A failed journal write is terminal for that journal because reconstructing a lost cash event from memory would fabricate a path.

The ten per-source tests have five named alternatives. P means protect a fading gain, F requires flow and breadth, S requires structure and breadth, A requires anchor confirmation and flow, and Q requires buying aggression and a bid at least 99% of the ask. These are forward paper experiments, separate from the funded A/A0/B/C/D comparison.

| Source | Order | Source | Order |
|---|---|---|---|
| apex_edge | P A F S Q | spot_orb45 | P Q S F A |
| srPaper | P F A Q S | srPaperWeighted | P S F A Q |
| srLevel | P A S Q F | srAgree | P Q F S A |
| srTrap | P F S Q A | labExpansion | P S Q F A |
| labContinuation | P F Q A S | labProtection | P Q A F S |

At an eligible boundary require eight changed source dates, at least 90% valid source days, gains excluding the best date, no extra losses, no runner-count decline and no worse maximum booked drawdown. The next test and phase are stored by book. A first pass registers confirmation. A second qualifying block moves it to owner review. An unobservable block cannot promote a rule. The test count is saved and an inconclusive or ineffective comparison is labelled. These are exploratory comparisons and do not inherit the statistical claims of the funded account screen.

There is **no automatic invention or deployment of strategy code**. The fixed menu can explore alternatives and the model can change forecasts within a predefined family. The older 24 accounts get duplicate-aware diagnostics, equal-day profile comparisons and loss attribution for omitted and replacement trades. They retain their own fixed controls. Changing all 24, merging live accounts, replacing the existing OI trigger, adding a bandit or fitting an optimal stopping rule without the proposed 150 full paths would be new experiments outside the verified repairs. The gap between automatic evaluation and a genuinely new profitable strategy remains.

## 7 · Timing, tick integrity and failure isolation

The production call sites are [session_evidence.cjs](../apex/session_evidence.cjs) 365–424 and 537–548 in the existing downstream observer and [evolution.py](../apex/conductor/evolution.py) 755–847 in the nightly reviewer. [scorecard.py](../apex/conductor/scorecard.py) 1018–1058 covers provisional and late recovery. No new thread, socket, tick callback, market subscription or browser polling loop is required. The newly computed estimates are fitted only after the close. The browser uses the saved report. There is real extra work in the observer and it shares a laptop with the engine.

### Generated worker timings

[Test harness](../tests/timing254.cjs) · [1 Hz](evidence257/timing-1hz.json) · [2 Hz](evidence257/timing-2hz.json) · [5 Hz](evidence257/timing-5hz.json). Control, enabled, enabled, control in that order, with the same generated inputs, private disk, real observer code and one position per burst. Rates are logical timestamps. Packets are delivered in a synchronous loop without waiting for the corresponding real elapsed time. Worker measurements include delivery, serialization and disk activity. The research step excludes the outer writes. The controls remove the new learning lab after worker initialization. They are not measurements of a previous production build.

All values below are milliseconds. Each range covers the two run-level 95th percentiles after ten initial publications. The peaks are the maximum across those two warm runs. The 1 Hz outlier has been retained.

| Options | Rate | Control p95 | Enabled p95 | Highest enabled peak | Research step p95 | Highest research peak |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 1 | 11.98–14.16 | 11.46–14.07 | 23.94 | 0.86–1.14 | 3.18 |
| 150 | 1 | 11.41–16.77 | 15.62–51.75 | 114.24 | 0.95–3.28 | 6.22 |
| 8 | 2 | 9.89–11.59 | 8.49–11.04 | 29.87 | 0.54–0.62 | 3.65 |
| 150 | 2 | 10.02–14.21 | 9.30–12.58 | 73.37 | 0.52–0.77 | 6.12 |
| 8 | 5 | 9.04–9.83 | 7.88–8.34 | 34.20 | 0.37–0.42 | 7.74 |
| 150 | 5 | 9.27–9.44 | 8.64–8.69 | 32.05 | 0.39–0.40 | 3.58 |

- **14,848 of 14,848** generated publications accepted in 24 runs. Zero unexpected sequence gaps, skips or worker failures. The eight existing observer books, earlier opportunity and entry/exit study snapshots matched the disabled control in each group. Account receipts and the 36 scheduled marks were asserted. This does not test every book trading at once.
- **5,568 additional publications** in 16 runs using the worker's own phase clock. [1 Hz](evidence257/profile-1hz.json) and [2 Hz](evidence257/profile-2hz.json). A 150-option enabled run at 2 Hz took 91.65 ms on the slowest warm frame. At the same index, the new research step used 2.03 ms. Worker sequence 870 spent about 53 ms on the snapshot, including 45 ms encoding, and 26 ms on calculations, including 19.50 ms on scores. An 8-option control frame took 118.99 ms with the learning lab disabled. Its sequence 602 spent about 55 ms on the snapshot and 41 ms computing. The first 114.24 ms event was not individually instrumented. Assigning that event to a specific cause would be speculation. No engine-latency reduction is inferred from the faster enabled runs.
- [Concurrent account stress](evidence257/account-timing.json) exercises 20 and 24 simultaneous generated positions in separate sets of three 1,201-publication rounds on one option. With 24 positions the account-only p95 range was 0.5383–0.6156 ms and the largest peak was 4.1983 ms. These are 24 alternative account positions. They are distinct from the older Shadow 24 comparisons.
- [Feed callback](../tests/test172_feed.py) tests 512 groups of three generated packets with deferred drain. [Continuity](../tests/test172_continuity.py) checks the two gateway pumps across interrupted publication. The overload scenarios intentionally fill a tiny queue, check that losses are reported and verify that table sequence advances. They do **not** prove no drops under arbitrary live load.
- [One-frame fault](../tests/observer257.cjs) injects a single exception out of eight publications. All eight reach the independent observer and seven research frames remain. One interruption is counted. A terminal write failure still withholds evidence. Browser and Python checks cover incomplete source books, malformed rows, quantity, duplicate marks, quote clocks, receipt integrity and stale plans.

No historical tapes entered the engine. No actual live-engine latency comparison, CPU scheduling guarantee, broker tick count or future exchange result was established. The existing snapshot work remains a source of observer latency. I did not throttle the feed, discard ticks, skip calculations, change thread priority or alter the price path to improve these figures.

## 8 · What the screen now tells the owner

[Generated overview](evidence257/generated-release.png) · [observations from a two-case generated journal](evidence257/generated-payload.png) · [generated decision from the 40-date fixture](evidence257/generated-decision.png).

All three are marked examples. The first is a designed coverage scenario. The second passes a generated journal from JavaScript through the Python verifier. The third uses the public output from the generated two-block account test. Its repeated engineered difference demonstrates a review path only. It is unsuitable for estimating a strategy's profit, probability or number of live buys.

1. Read **counted / missed**, the remaining possibility of passing on coverage and the reason today was excluded. “Can still qualify” describes mathematical feasibility. A counted day alone says nothing about trading performance.
2. Expand **Observation quality** for external refusals, missing quotes by strike slot, invalid inputs, limits and regime mix. Several checks can describe the same proposal. They are not a count of missed winning trades.
3. **Entry & exit** distinguishes measured values, missing marks and errors on later dates. No positive frequency from two generated cases. Check **Book changes** for ten source trials and a separate set of 24 older reviews.
4. **Decision** keeps account totals sealed until the scheduled close. Check displacement and retained runner money, then losses and net against both references. The earlier registered round retains its own seal. A new review cannot substitute for a live deployment instruction.

Offline Chromium tested 12 widths from 320 to 1,920 pixels across six views. The checks cover keyboard selection, overflow, stale and malformed results, the six older views and one existing refresh timer. A separate deliberately oversized 40-row fixture tests overflow. It is unrelated to the book count.

## 9 · Final verification and response to Doc 256 §21

**404 Python tests passed on the final tree**, comprising 156 in the recovery and review group and 248 in the remaining modules. The groups have no module in common. The earlier 403-test pass preceded the last backfill case. The final pass includes it. It covers the second path through the launcher's late review, where a valid old result could otherwise register a confirmation after the next open. Tests can be rerun using the two commands named `catchup` and `finishSuite` in [verification.json](evidence257/verification.json). It also records the generated observer, pricing, browser and clock checks.

During integration an earlier review test refused to seal while a reviewer module was still being edited. That is the intended integrity guard. The boundary suite passed when edits ended. The revised receipt tests now check both rejection by the raw reader and exclusion by the nightly reviewer. No test was changed to accept a malformed cash event. The test interpreter was the installed Python 3.13. No live environment or dependency was changed.

| Claims | Finding |
|---|---|
| C1, C2 | All seven paths exist. Startup is automatic given the normal launcher, observer settings, valid calendar and completed review. A valid day does not ensure a passing experiment. |
| C3, C4 | The after-cost repricing is real. The frozen policy can reach the next primary observer. The original completeness gate was impractical. Correct plumbing alone cannot prove a future qualified cell. |
| C5, C6 | Protection now survives the tested interruption and equality cases. Ten overlapping labels are not ten independent edges. No single risk rule eliminates losses. |
| C7, C8 | Ten source-specific experiments now have a progression and coverage reporting. The older 24 retain their separate comparison. Revised regime availability during a live session remains unmeasured. |
| C9, C10 | All-in is preserved. A0 isolates a different fill clock. Misses and interruptions can be isolated without rewriting cash, provided their identity and evidence are available. |
| C11, C12 | Qualification is strict and sensitivity is quantified. No automatic promotion, rollout, rollback or change of champion exists. A passing result sends an owner review only. |
| C13, C14 | The prior 345 count is supported by its saved record. This review separately exercises a larger named suite. No replays were performed. |
| C15, C16 | No trading-engine edit in this pass. Generated timings do not establish zero live impact. No profit increase has been demonstrated. |
| C17, C18 | Later-price checks, fixed plan identity, delayed feature evaluation and retrospective registration tests address specific lookahead risks. The mechanism evolves over a finite menu. It cannot create a new economic theory on its own. |

### What would invalidate the conclusions

A reproduced cross-session price, smaller affordable cash order, missing source without a matching receipt, double-counted economic identity, early release, or rule change during confirmation would be a defect. A future session that stays unknown or a trial that cannot qualify despite correct inputs is evidence about coverage and statistical power. Neither can be repaired honestly by relabelling the missing data. Review [the generated ledger](evidence257/generated-ledgers.json), both policies, the exact commands and file hashes before making any adoption decision.
