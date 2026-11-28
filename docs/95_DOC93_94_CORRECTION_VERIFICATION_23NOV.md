# Document 95: Independent verification of Gemini's corrections and Documents 93–94

Review date: 23 November 2026, IST. Scope: current working-tree code, Documents 93 and 94, their research scripts and artifacts, regression tests, and independent reproductions. This is a verification report, not an authorization to change the champion, allocation, or deployment. All-in whole-lot sizing is preserved. No production code was changed during this review.

## Verdict

Gemini made substantive repairs to the faults identified in Document 92. Normal-day expansion admission, main-account history propagation, persisted exit-floor state, normal-only rule scope, and expansion floor consistency are materially better. Those changes deserve credit. **The selected standalone expansion result in Document 94 independently reproduces, including its higher profit and fewer losing trades.**

However, “COMPLETE, VERIFIED” and “maximum profitability production system” overstate what has been established. The selected expansion configuration is tested in a standalone simulator, not the actual multi-book champion account. Document 94's daily table contains incorrect figures. Its combined result carries forward an expiry result without demonstrating the current account gates and exit policy. Commentary still describes exits that the executing expansion strategy does not implement.

The correct question is therefore two separate questions: did the implementation repairs work, and did the complete current account become more profitable? Several repairs demonstrably worked. The complete-account profitability claim remains unverified.

## 1. Verified repairs

| Correction | Independent evidence | Conclusion |
|---|---|---|
| Normal-day expansion routing | `Conductor.admit` accepts `adv_expand` on a normal session; expiry admission rejects it | Fixed for the current pool |
| Main account history reaches admission gates | A main-account call with capital ₹70,000 is refused by the drawdown gate | Fixed |
| Two same-side losses trigger the new pause | Main admission refuses within 900 seconds; a probe after that interval passes when other gates are absent | Fixed |
| Normal-only R-032 scope | Identical adverse context vetoes the normal case but not `dte=0` | Fixed for known expiry metadata |
| Adapter persists earned floor fields | A strategy-written floor survives into the book position and the next strategy call | Fixed |
| Displayed expansion BE floor agrees with execution | Entry ₹100, peak +10% gives a ₹102 floor; bid ₹102 produces a BE exit | Fixed |
| Infinite bid and exit array bounds | Infinite bid does not contaminate peak; out-of-range exit row does not raise | Fixed in `_exit` |
| Headroom percentage and impulse context | 50 points above spot 25,000 now displays 0.20%; `ctx.pb.rng=80` is read | Fixed for these inputs |
| Heavyweight reason text | A signal without heavyweight data says `coil+bnf+break`, rather than claiming heavyweight support | Explanation fixed; heavyweight confirmation remains optional |
| Selected normal exit parameters | Current `NORM` is BE 9%, giveback arm 20%, keep 55% | Code agrees with Document 94 |

Reproduction outputs: `research/audits/doc95_results/verification.json`, `integration.json`, and `probes.json`. These are observations from executable probes, distinct from the assertion-based test suite.

The regression suite passed **107 tests** across production readiness, Conductor, restricted books, Document 65/71/72/74 repairs, chop mathematics, trade conviction, normal duo, and voice. Passing these tests establishes those tested behaviors; it does not establish trading profitability or complete display/execution consistency.

## 2. Independent replay results

| Metric, 18 normal sessions | Explicit baseline settings | Selected settings |
|---|---:|---:|
| Completed trades | 190 | 143 |
| Winners / losers | 79 / 111 | 79 / 64 |
| Gross profit | ₹141,485.50 | ₹358,335.26 |
| Gross less post-hoc 50bp friction | ₹51,437.69 | ₹281,909.74 |
| Worst closing daily P&L | −₹61,301.52 | −₹21,349.25 |
| Green / red / zero-trade days | 9 / 8 / 1 | 12 / 5 / 1 |

**Document 94's aggregate normal-session numbers reproduce to the stated precision.** Gross improvement is ₹216,849.76, with 47 fewer loss-making trades (42.3% fewer). This is substantive in-sample evidence in favor of the selected changes within this simulator. The implementation and the aggregate research result should not be dismissed because the narrative and daily table have errors.

It is equally important that total entries fall by 47: the result does not demonstrate more trading opportunities. Nor does the equal total of 79 winners establish that every original runner is preserved. On the most recent cached normal date, **20 November**, the selected replay has **four trades, three wins, one loss, and −₹5,749.25 gross**. Document 94 instead reports five trades and +₹21,290.00. Better aggregate results do not mean the latest session became profitable.

The trade-level runner comparison directly disproves “keeping big runners completely intact.” Matching on date, entry second, side and strike finds 41 of the baseline's 79 winning entries in the selected ledger. Of those, 32 have the same exit price, five improve, and four exit at a lower price. The other 38 baseline winning entries are not exact matches; changed position timing can replace them with other entries, so this alone does not mean 38 opportunities are wholly lost.

The clearest tradeoff is **20 November, entry row 8,719, CE 25,500**: the baseline exits at ₹253.15 for **112.90 premium points**, while the selected settings exit at ₹141.20 for **0.95 points**. This is a real sacrificed runner on the same entry, not a hypothetical objection to earlier protection. The overall selected configuration still improves the 18-session result. The fair conclusion is better aggregate loss control with measurable runner tradeoffs, not loss reduction without any runner clipping. See `runner_comparison.json` and the two trade CSVs for verification.

Method: all 18 cached normal sessions, with ₹100,000 reset each morning and whole lots of 65. Run Gemini's `step_session` twice per date: explicit old exit settings BE12/GB22/keep55 without the new pause/DD settings, and selected BE9/GB20/keep55 with 900-second pause and 20% admission halt. Both use the current entry implementation. Thus this is a controlled comparison of these exit/account settings, not a reconstruction of every earlier software version.

The 50bp column subtracts 0.5% of entry notional for each already-sized gross-ledger trade. It is deliberately labelled **post-hoc friction**, not realized net account P&L. Neither this reproduction nor Gemini's sweep deducts that friction before sizing the next trade or deciding the next account gate.

Artifacts: `baseline_days.csv`, `baseline_trades.csv`, `selected_days.csv`, `selected_trades.csv`, and `verification.json` under `research/audits/doc95_results/`. The JSON includes source hashes.

## 3. Remaining findings, with concrete corrections

### P1 — The reported combined profit is not a replay of the current champion account

Evidence: `research/council/run_parallel_grid.py:97` constructs `AdvExpandTuned` and steps that one strategy. It does not instantiate the actual main Conductor, compete against `t28_fwd` and `t28_fill`, or apply all main admission rules. It implements its own two-loss pause and capital halt.

This distinction affects more than position overlap. In production, source books can continue their own position lifecycle while the main account rejects their entry. The standalone simulator instead remains flat after a rejected entry. That can change later signals, cooldowns, and re-entry opportunities. The real account also has exhaustion, climax, and price-level memory gates absent from this research loop.

Document 94 adds the selected expansion result to ₹1,131,279.42 of prior expiry results. Adding results from disjoint dates is arithmetically legitimate, but calling the sum the current system's result requires both components to represent that system. They do not yet do so. The newly connected main loss gates also operate on expiry sessions. The expiry result therefore cannot simply be assumed unchanged. In addition, `c20_9x._reset` retains pre-21-November exit settings for earlier session dates; running an old date does not automatically test today's exit policy.

Document 93 also reuses the approximately ₹1.10 lakh oracle-filtered diagnostic from Document 92 as the lower end of a “realistic account” range. Document 92 explicitly excluded that diagnostic as a legitimate performance estimate. Occupancy correction does not remove its future-episode selection bias.

**Correction:** replay all current books and the actual Conductor on one chronological account ledger per session. Keep source-book state independent of account acceptance, record every candidate/refusal/fill, and use one occupied position and one capital balance. Separate market date from an explicit policy-version selection so old tapes can exercise the intended current policy. Report the current full account and a frozen baseline on identical tapes. Derive the combined result from that ledger, without future-episode filters.

**Acceptance:** verify admission decisions and source lifecycles against the live engine on a short deterministic tape, assert zero overlapping account positions, reconcile each day's capital, and publish every session's results. This is a validation requirement, not a proposal to change the deployed pool.

### P1 — The day-by-day report does not reconcile

Document 94's 18 normal rows sum to **141 trades, 79 wins, 62 losses, ₹358,362.77 gross, and ₹291,970.00 stated net**. The subtotal says **143 trades, 79 wins, 64 losses, ₹358,335.26 gross, and ₹281,909.74 net**. These are not rounding differences.

Independent replay already demonstrates specific incorrect rows:

| Date | Document 94 gross | Reproduced selected configuration gross |
|---|---:|---:|
| 28 Oct | ₹34,120.25 | ₹11,407.50 |
| 30 Oct | ₹14,638.01 | ₹9,477.02 |
| 2 Nov | −₹20,192.24 | +₹37,202.76 |
| 4 Nov | ₹17,670.23 | ₹30,341.97 |
| 5 Nov | ₹63,892.25 | ₹48,711.00 |
| 20 Nov | ₹21,290.00 | −₹5,749.25 |

Document 93 also describes the expiry ledger as 48 wins/19 losses and five green sessions. Document 94's own expiry rows instead show 35 wins/32 losses and four green/one red. The latter is consistent with the ledger counts previously audited. Its ₹1,131,279.42 is still historical ledger arithmetic, not a newly verified full-system replay.

Other contradictions: “zero skipped days” conflicts with 18 November's zero trades; the listed four loss clusters contain 38 losses, not the stated 49. The label “worst single day drawdown” is calculated as worst daily ending P&L, not intraday peak-to-trough or mark-to-market drawdown.

**Correction:** generate Markdown tables directly from the immutable ledger and summaries. Assert sum of rows equals subtotal, W+L+scratch equals completed trades, net equals the declared cost calculation, and calendar days equal green+red+flat. Report zero-entry days openly. Use separate names for worst closing loss, realized drawdown, and intraday marked drawdown. Regenerate Document 93's inconsistent sections as well as Document 94.

### P1 — The expiry report generator runs the wrong strategy

`research/council/generate_production_day_by_day.py:40` labels a section as the expiry breakout pool but calls the same `step_session` that constructs `AdvExpandTuned`. This cannot regenerate the c20 expiry-pool result. The saved `day_by_day_exp.csv` also does not match the profitable expiry table in Document 94.

This is a **research-report bug**, not evidence that production now routes expiry trades to expansion. The production routing probe correctly rejects expiry expansion.

**Correction:** use the same actual-account replay required above and attach source book, policy version, and configuration hash to every trade. Assert that every expiry-account fill belongs to the configured expiry pool. Remove ambiguous report labels that suggest a different strategy was exercised.

Two purported supporting scripts are incomplete: `test_conductor_all_books.py` only imports modules and prints “analysis script ready”; `optimize_expiry.py` loads the five expiry tapes and prints their count. Neither performs the comparison in its docstring. Their existence is not evidence of completed validation.

### P1 — The UI still promises exit behavior the strategy does not execute

`apex/engine/trade_conviction.py:222` unconditionally describes an early cushion at +4.5% with a +0.5% floor and BE at +8%. The actual expansion engine arms BE at +9%, has no such early cushion, and arms giveback at +20%. The expansion probe also describes an inherited −10% premium hard stop although the council strategy's own stop is −15%; the adapter explicitly documents that inherited t28 parameters are not the council exit policy. The SUPER tier promises a 240-second stall cushion and a “70% giveback tolerance”; these do not come from expansion's executable policy. Its configured maximum hold remains 5,400 seconds, with forward/premium exits potentially firing sooner.

The new book-based stop lookup is a useful improvement, but `t28_fill` can have a non-filler position. Looking up the book's `fill_stop` alone mislabels that position as a −7% filler bracket rather than its applicable normal-position policy. `paper.py:1539` computes conviction before the `fill` flag is attached at line 1548, so merely checking the flag at the existing call site is insufficient.

**Correction:** construct an explicit effective exit-policy object from the actual position subtype, rules, strategy parameters, and earned-floor state. Give that same object to execution and commentary. Render entry price, peak bid, armed floors, trigger prices, applicable time rule, and current reason to hold/exit. If a condition is inactive, say it is inactive. Determine the filler subtype before building its plan.

**Acceptance:** snapshot the commentary for expansion before +9%, after +9%, after +20%, a true filler, a non-filler trade in the filler book, and an expiry runner. Assert each quoted threshold and armed status agrees with the execution engine. Current gains falling below an armed level must not make the UI forget the historical peak.

### P2 — Commentary eligibility still uses the obsolete routing list

`apex/engine/voice.py:119` uses `ONLY_POOL['regime']`, which contains only the t28 duo. Production admission now uses `REGIME_NORMAL_BOOKS`, which includes expansion. A minimal engine with expansion as the only candidate returns no normal-day voice lead; switching that probe to expiry selects expansion, the reverse of its actual eligibility.

In the full pool this can make the waiting commentary keep describing a t28 setup while another valid entry family is available. It does not prove that expansion entries themselves are blocked: the main admission repair passed.

**Correction:** share a pure session-eligibility function between admission and presentation. Explain the actual winning candidate and the next eligible alternatives, together with account-level blocking reasons. Keep the display reader free of strategy-state mutations.

### P2 — “Calibrated probabilities” remain hand-written scores

The conviction probability formulas are still hand-written mappings of a heuristic score. Fixing units and input paths does not calibrate them. The diagnostic context yields a SUPER score and a 68% estimate for a +20% move, but there is no newly demonstrated held-out reliability test for that number. `flow_imb` now reads `fut_tot_imb`, but the computed value is unused; the probe with imbalance 0.7 still produces balanced depth commentary.

**Correction:** label the current output as a setup score until probability calibration is measured. If probabilities are retained, specify the event, horizon, adverse excursion/exit treatment, and cost assumptions. Fit only on prior dates, evaluate on later untouched dates, compare with base rates, and publish calibration counts/errors. Distinguish unavailable depth data from balanced depth. Do not automatically reinterpret futures imbalance as option-book depth; those are different measurements.

### P2 — Net results and risk labels need execution-aware accounting

The sweep's 50bp deduction is applied after the gross path (`master_profit_maximizer.py:118`). Costs do not reduce the next quantity or affect pause/DD gates. Consequently its reported net is a useful fixed-ledger cost sensitivity, not the outcome of a cost-aware all-in account. Document 93's ₹67,773.51 and Document 94's ₹51,437.69 baseline net also use different friction/resizing treatments; they are not interchangeable baselines.

The 20% gate refuses new trades after a completed loss crosses the capital threshold. It does not guarantee that the current trade closes exactly at −20%, nor is it a trailing peak-to-trough drawdown stop. Gaps, bid movement, and whole-lot exposure can overshoot; the selected replay itself has a day below −₹20,000. Likewise a trigger floor does not guarantee the next executable bid equals that floor. Document 94's language about “guaranteeing” an 11–12% gain is too strong.

**Correction:** debit explicitly defined costs at the correct cash events, then size subsequent whole lots and evaluate gates from that balance. Show gross and net ledgers separately. Record threshold-crossing time, next fill, slippage and any overshoot. This preserves the owner's sizing rule.

### P2 — Selection on the same tapes is not proof of future improvement

The 64 configurations were compared on the same 18 normal sessions used to advertise the winner. This establishes an in-sample ranking, not a mathematically optimal 15-minute pause or a guaranteed future advantage. The named “Baseline (Unchanged)” in `run_parallel_grid.py` passes `{}` and inherits mutable current defaults, so rerunning that label after changing `NORM` silently changes the baseline. Our comparison explicitly pins the relevant old parameters.

**Correction:** save a complete immutable configuration and source/data hashes for every run. Use chronological rolling evaluation: select parameters using earlier sessions, freeze them for the next untouched block, and concatenate only those forward decisions. Compare a small set of neighboring settings and show stability by session. Attribute improvement separately to BE, giveback, pause, and the admission halt, then show their combined effect. Do not spend another large grid sweep before correcting account replay and reporting.

## 4. What remains unresolved about missed opportunities and long holds

The new changes primarily adjust exit thresholds and account blocking. They do not implement an additional entry family or demonstrate that all captured advanced data now contribute to profitable admission decisions.

The expansion entry still has a fixed 10:10–10:55 veto, optional rather than mandatory heavyweight support, a cooldown consumed at signal generation before a successful fill, and a forward-age implementation tied to value changes. These were not resolved merely by lowering BE and giveback thresholds. Its 90-minute maximum hold also remains; the UI's much shorter stall descriptions do not create an executable non-mover exit.

These are not reasons to remove the strategy or blindly relax its filters. To identify which change would actually help:

1. Log every candidate with the exact account refusal, source availability, data age, and effective thresholds at that instant. Separate no setup, rejected setup, occupied account, stale input, and pending fill.
2. Compare actual accepted entries with rejected candidates using a predeclared entry/exit simulation and capital occupancy. Do not pick candidates because their later price peak looked attractive.
3. For slow trades, measure forward progress, premium peak, adverse excursion, age, spread, and remaining executable exit conditions. Evaluate a causal non-mover exit on winners as well as losers. Do not edit only losing outcomes into scratch wins.
4. For runner retention, match trades by session, entry second, side, and strike. Equal aggregate winner counts do not prove that the same runners survived or that their profits were preserved.

Fastlab also synthesizes option quote age as 0.5 seconds for finite source bids (`apex/fastlab.py:647`). That cannot validate live five-second freshness behavior. Restore actual quote timestamp/age semantics for parity testing. The current fastlab calculates Greeks; this review does not claim its deltas are universally fixed at 0.50.

Remaining small hardening gaps: `_pick` still accepts an infinite ask in a direct probe, although downstream fill validation may prevent an actual trade; reject all nonfinite bid/ask/delta/age values at the picker boundary. `REGIME_EXPIRY_BOOKS` is declared but not enforced as a positive whitelist: expiry admission rejects normal books rather than requiring membership in the expiry set. The current pool passes, but future unknown books can slip through that eligibility check. Share and test the explicit sets without changing their owner-approved membership.

## 5. Ordered handoff to Gemini

1. Preserve and credit the verified repairs above.
2. Regenerate Documents 93–94 from reconciled artifacts; withdraw unsupported combined-current-account and calibrated-probability claims.
3. Complete the real account replay, including expiry policy selection, history gates, costs, source state, and candidate arbitration. The current placeholder scripts do not satisfy this requirement.
4. Make commentary read the executable position policy and shared eligibility function. Fix the specific expansion and filler contradictions.
5. Run the focused parity and reporting assertions, then evaluate chronological performance and neighboring parameters. Publish losses, flat sessions, overshoots, and runner tradeoffs alongside gains.

No champion replacement, pool migration, or deployment decision is made in this report. The review artifacts are isolated under `research/audits/doc95_results`. `PAPER_ONLY=True` remains configured; the word “production” in the new documents should not be interpreted as evidence of broker-live execution or realized profit.

## Reproduction

Use Python 3.13 with the project's installed dependencies, from `D:\ApexOptions`:

```powershell
& 'C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe' -m research.audits.doc95_verify
& 'C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe' -m research.audits.doc95_probes
& 'C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe' -m pytest tests/test_production_readiness.py tests/test_conductor.py tests/test_restricted_books.py tests/test_doc65_16nov.py tests/test_chop_mathematics.py tests/test_doc74_repairs.py tests/test_doc71_72_repairs.py tests/test_trade_conviction.py tests/test_normal_duo.py tests/test_voice.py -q
```

The first script reuses the earlier adapter diagnostic with its output redirected into this review's directory. It does not overwrite Document 92's artifacts. The replay compares the current entry implementation with two explicitly specified exit/gate configurations; it is not presented as the missing full-account replay.
