# Remaining implementation work: closed 17 November evening

This supersedes the implementation backlog in docs66 and 67. It does not promote the rejected pool or claim a profitable new strategy. The live account still uses its prior five-book pool. Changes below apply to execution correctness, shadow observation and research operations.

## Takeover sequencing and same-contract churn

The new policy starts on **18 November 2026**, preserving historical replay semantics through 17 November. A held filler position is retained while eligible main-family orders await their fills. Failed or lapsed replacement orders do not force a sale. On confirmation, an eligible filled replacement takes precedence over an unfilled trigger. Pool priority resolves multiple confirmed fills. The held contract needs a fresh sale quote and the replacement must be affordable after the sale. Existing exit requests remain authoritative.

A replacement on the same contract does not sell and repurchase it: the existing owner and its exit rules remain. This deliberately avoids claiming that ownership can be transferred while preserving a different strategy's entry-relative exit geometry. Other eligible contracts can still be considered.

Pending alternatives survive the original owner's natural exit, so an already accepted opportunity can fill while the account is flat. They cannot authorize a stale fill from an earlier step. Matching behavior was added to the offline simulator. Trade-list-only replay still cannot reproduce an order that lapsed without leaving a recorded trade; that pre-existing evidence limit remains explicit.

Randomized comparison: **2,500 days, zero disagreements** across 1,000 grid days, 500 delayed-exit days, 500 irregular-clock days and 500 whipsaw-account days. The check compares actual trades, capital and takeover/handover counts. During development it exposed tie handling and pending-exit differences; these were fixed before the reported run. Four smaller versions are now regression tests. Logs: `takeover_new_fuzz.log`, `takeover_modes.log`.

## Feature quality admission

`apex/rules/feature_quality.json` records the red-team audit's **158 hard-flagged fields**, including their reasons. New rules using those fields fail pool validation and runtime admission. Categorical checks such as `regime=CHOP` resolve to the underlying field. Composite rules are checked too.

Historical frozen rules are grandfathered by the hash of their full recorded definition, not by a mutable date. Backdating a new rule or changing an old threshold cannot evade the restriction. This preserves the existing shadow experiments without treating their results as trustworthy promotion evidence. Coded historical rules remain their separately tested implementations. The audit is a fixed snapshot, not a claim that every unflagged feature has predictive skill.

## Breakout port

`ch_break` is registered as a **shadow book only**, with no pool entry. It uses explicit forward freshness instead of confusing carried-forward prices with valid observations. A detected gap invalidates the variance/rent entry condition for its full 960-second recovery window. Missing freshness data fails closed. Removing an unused expiry-date calculation prevents a missing expiry string from suppressing a held-position exit.

The real strategy class was run on the 16 and 17 November recorded sessions through fastlab: two and one trades, respectively. Timed strategy calls: 0.1825/0.2135 ms median, 1.033/1.255 ms p99, 3.868/6.213 ms maximum, over approximately 22,500 steps per day. These are strategy timings, not whole-engine latency guarantees. Fastlab's quote reconstruction and fills are not live-feed parity proof. The purpose of registration is to collect actual shadow evidence, not to promote the old discovery return. Logs: `breakout_qualification.log`, `breakout_timing.log`.

## Missing nightly entry points

**Hazard:** `research/predict/nightly_hazard.py` appends missing completed candidate sessions using the existing label/feature builder, verifies input hashes and schemas, fits only sessions through the requested cutoff, and publishes a dated immutable shadow artifact. Later reruns reuse the same valid source/artifact. Historical archives and the live registry are not overwritten. A missing tape, schema mismatch or corrupt archive fails visibly. The 17 November artifact is `data/predict/nightly/hazard_2026-11-17_5b8264b5b18f.json`. This is a fitted activity-only shadow artifact, not a forward validation or automatic live-model promotion.

**Standard:** `research/conductor/standard_nightly.py` runs the existing frozen-rule promotion standard and writes a dated report. It also reports every recorded book against the Conductor, with expiry/normal strata, distinct-entry counts and best-trade/day removal checks. Those extra comparisons are descriptive: without declared forward windows they cannot pass the time-consistency test or promote anything. Recorded paper prices remain their stated basis; costs are not invented. Output: `data/conductor/standard/2026-11-17.json`.

Both modules ran through the actual nightly runner. It completed **22:48:31 IST**, outcome `ok`, with no pending failures. The cached hazard step took 5.5 seconds and the standard step 11.8 seconds; the initial hazard data rebuild and fit took longer. Existing label-parity discrepancies are not erased by successful command execution.

## Duplicate-book finding: closed as unsafe to merge

The reported eight grid duplicates were identified by identical trades on thirteen sessions. Their configurations differ in `m_star` or restricted-rule membership. That establishes sample equivalence, not identical algorithms. Sharing their mutable strategy/account state or deleting them would erase distinct future behavior and historical experiment identities. They remain separate; no performance saving is claimed. This is an explicit rejection of the proposed consolidation, rather than a coding task silently deferred. Exact-parameter/state-machine equivalence would be required for a future consolidation.

## Verification and limits

Final verification completed **18 November, approximately 06:00 IST**:

* Affected-code regression: **78 passed in 12.46 seconds**, `completion_final_checks.log`. Includes takeover, source-hash, no-future-evidence, feature-quality, forward-freshness, historical simulator and shadow-only registration cases.
* New focused cases: **14 passed**, `final_targeted_suite.log`.
* Full suite: **834 passed, 8 skipped, 4 expected failures, one failure**, `final_completion_suite.log`. The failure was the existing move-clock observer exceeding its 40 ms timing budget. It had also occurred before these changes. No threshold was weakened. All **5 observer tests passed** separately (`observer_check.log`); the observer plus preceding test module passed **17 tests** together (`observer_order_check.log`). This supports an intermittent timing failure, not an unqualified clean full-suite claim.
* Randomized engine/twin checks: **2,500 synthetic days, zero differences** in the four stated modes; 12,751 account trades across those runs. These establish implementation agreement, not market profitability.
* Configuration validation returns no errors. The effective 18 November live pool remains `c20_9y`, `c20_9s`, `c20_9v`, `c20_9x`, `c20_9t`. `PAPER_ONLY=True`. Diff whitespace validation passes.

The hazard artifact was independently reloaded: hash matched, the forecaster accepted it, and sampled cumulative probabilities were finite and coherent. Both new nightly modules ran successfully through the real runner. None of these results promotes the hazard candidate into the existing live forecast registry.

This closes the listed coding tasks and the duplicate-consolidation decision. It does not close the broader research questions in doc63, provide future-session evidence, resolve all historical label discrepancies, or guarantee profitable entries. Real-money execution remains disabled.
