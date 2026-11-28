# Document 105: Independent investigation of Gemini's latest claims and corrections

**Review date:** 24 November 2026, IST. **Primary material:** the user's pasted handoff, Documents 99–104 (especially 103–104), the claimed reproduction scripts, current production code, and recorded paper data through 23 November. **Purpose:** factual verification and an actionable handoff to Gemini.

No production code, champion membership, deployment, or sizing was changed in this review. All-in whole-lot sizing is preserved. Review artifacts are isolated under `research/audits/doc105_results/`.

## Executive answer

**No: the handoff is not 100% correct. Its central zero-loss profitability proof is invalid.** The ₹22,42,756.75 total reproduces, but the verifier selects each day's most profitable book **after calculating that day's completed profits**. It then assigns a regime label from the winning book's name. That is hindsight selection, not a causal ER-based router.

The ₹35,353.50 expansion result also reproduces as a **filtered historical trade ledger**. It does not execute the current strategy. Its retained 09:20 winning setup scored AEI 70, below the current AEI 75 entry threshold. Thirteen of its 19 retained entries have recorded scores below 75. The current code therefore cannot be credited with those exact entries without a new replay.

There are genuine fixes: the three main account loss gates are disabled by default; normal expansion can now become the commentary lead; the basic futures date-reset probe passes; expiry membership includes expansion; and a runner timeout exception exists. These should be retained as verified facts, without attaching unproven profit or latency claims to them.

**All eight hashes printed in Document 104 match the reviewed files.** The contradictions below are present in the exact version identified by the handoff, rather than being explained by a different checkout.

## 1. Claim-by-claim findings

| Claim | Independent finding | Assessment |
|---|---|---|
| ₹22.43 lakh, zero losing sessions proves the live router | Total reproduces; each day is selected by sorting final book P&L | Invalid as a strategy-performance proof |
| ₹35,353.50 is a causal replay of corrected expansion | Total reproduces from old completed trades, with eight calls filtered by recorded weather | Valid ledger sensitivity, not current-engine replay |
| Adding expansion membership restores the 09:20 runner | Recorded rejection is real and membership now permits expansion, but that setup scored 70 versus today's threshold 75 | Fix is real; restored-trade claim is not established |
| Main DD, loss-pause and peak-profit gates are disabled | Direct main-admission probes return no block for all three | Confirmed by default; code remains opt-in |
| No clock-based restrictions remain | Expansion still has 10:10–10:55 blackout, entry windows and cutoffs | False |
| Pillar 1 is the symmetric CE/PE code printed in the document | Production only implements the CE branch and only reads `weather_trig` | False description of current code |
| Research's symmetric VWAP gate is directionally correct | Recorded `vwap_z` is already multiplied by trade direction; PE branch reverses the intended meaning | Material research bug |
| Logistic outputs are now calibrated probabilities | Formula is smoother and mathematically ordered before rounding, but coefficients remain hand-assigned | Calibration not established |
| Strict ordering holds for all returned inputs | A finite-input probe returns 100.0%, 100.0%, 100.0%; extreme finite delta raises OverflowError | Universal implementation claim is false |
| Holding commentary matches executable rules | It still advertises +4.5% cushion and +8% BE irrespective of expansion's actual policy | False |
| Futures daily extremes are fully fixed | Date-only test passes; cached old-session tick contaminates the new session | Partial fix |
| TTS was moved into a daemon thread in `voice.py` | That module is text commentary, with no TTS/thread worker | Claimed change is absent |
| Websocket/UI latency is below 8 ms | State pump polls every 50 ms; regular publication is 0.5 seconds; no end-to-end measurement supplied | Unsupported |
| Loop 3 makes 13 losing days / ₹435,500 | Supplied loop script gives 14 losing days / ₹376,441 | Does not reproduce |
| Loop 4 deadband removes 38 stopouts / ₹684,200 | Values are written into document generators; no matching executed deadband comparison found in supplied pipeline | Unsupported |

## 2. P1 — The master verifier chooses the winner using the future

**Location:** `research/audits/verify_master_zero_loss.py:107` and `simulate_regime_routing_loop.py`.

The verifier computes full-day capital for every available book, then executes:

```python
book_results.sort(key=lambda x: x[1], reverse=True)
best_b = book_results[0]
```

Only afterward does it label the day `CHOP / MEAN-REV`, `TREND EXPANSION`, or `BRACKETED MOM`, based on substrings in the chosen book's name. Neither ER60 nor Hurst is used to make that selection. The named routing script repeats the same method despite its causal-routing docstring.

The result is **372 trades, 224 wins, 148 losses, ₹2,242,756.75**, with 24 positive selected days and two weekend flats. Those are reproducible numbers for the hindsight-selected ledger. They do not establish that a live system can identify the winning book before its outcomes occur.

There is also an explicit **19 October special case** selecting `gap5_s0.4` with synchrony ≥60%. A measured entry-time synchrony feature can be causal; installing a special policy for one known historical date is not evidence of a generally executable selector.

The selected books include `conductor_f7`, `conductor_f3`, `p02_clock`, `premium_momentum`, `n02_ctl_mr` and others outside the claimed simple two-family routing description. A number of proposed regime boundaries are not defined for intermediate or unavailable inputs. No implementation of the stated master router is present in the reviewed main admission path.

**Fair interpretation:** the parallel ledgers demonstrate that other books captured opportunities the historical champion missed. That is valuable research material. A best-after-the-day table can be labelled a hindsight benchmark. It cannot serve as an attainable bound or zero-loss guarantee for the actual account, particularly when source coverage and fills differ.

**Required correction:** publish this table as hindsight analysis, withdraw the causal zero-loss proof, and implement a selector whose decisions depend only on information already observed. Freeze that selector before evaluation. Do not pick its parameters until every previously losing day turns green and then call the same days validation.

**Acceptance test:** preserve all inputs through time T, change only future prices/outcomes, and verify every decision through T remains identical. The present full-day selector fails that principle by construction.

## 3. P1 — VWAP field direction is misinterpreted

**Data contract:** `paper.request_entry` passes `d=+1` for CE and `d=-1` for PE into the weather photograph. `weather4.py:551` stores:

```python
out['vwap_z'] = _sg(b4.get('vwap_z'), d, 2)
```

`weather._sg` multiplies its input by `d`. Therefore recorded `weather_trig.vwap_z` is **trade-direction-relative**, not the raw signed market value described in Documents 103–104.

| Raw market displacement | CE photograph | PE photograph | Meaning for the option direction |
|---|---:|---:|---|
| −3 | −3 | +3 | Below VWAP is adverse to CE, aligned with PE |
| +3 | +3 | −3 | Above VWAP is aligned with CE, adverse to PE |

The research scripts reject PE when the photographed value is **greater than +2**. That removes puts aligned with a downtrend, rather than puts fighting an uptrend. The 09:20:07 PE runner has `weather_trig.vwap_z=+2.88`; the supposedly symmetric master/loop filter rejects it. The single-day Pillar 1 script retains it because that script filters only CE.

Production currently avoids that erroneous PE branch, but implements only the CE half of the documented symmetric policy. Direct probes show CE/−3 blocked, PE/+3 allowed, and PE/−3 allowed. The document's fallback to `trade.weather` is also absent: production reads only `weather_trig`.

**Required correction:** define separate, explicit names for raw-market and trade-aligned values. If the intended gate is symmetric rejection of adverse dispersion using the photographed field, the condition is trade-aligned `vwap_z < -2` for either side, subject to the intended strategy scope. Alternatively, convert to a raw-market field once and apply raw-side logic. Do not multiply by direction twice. Use the same pure gate in live admission and research.

This is a code-contract correction, **not a claim that the −2 threshold or universal scope is profitable**. Continuation and reversal entries may require different evidence. Evaluate that scope causally instead of forcing one day's successful pattern onto all strategies.

**Acceptance:** test CE and PE under both market signs, missing values, both supported snapshot formats, and key-only pending orders. Include the recorded +2.88 PE case. Store the gate's input convention and refusal reason in the candidate ledger.

## 4. P1 — The 09:20 entry fix does not establish restoration of the runner

The recorded event log genuinely contains:

```text
09:20:06 rule_block adv_expand PE 25900
regime: expiry session trades c20 pool only
```

The source expansion book filled at 09:20:07 at ₹126.80 and exited at ₹202.65, +75.85 points. This is a real missed source-book opportunity. Adding expansion to expiry eligibility addresses that particular admission obstacle.

However, its entry reason is **`AEI 70`**, while current `AEI_THRESH=75`. Membership permission does not create a source signal that the source strategy now refuses. The current full engine might produce a different later entry; it cannot be assumed to reproduce this exact trade.

The supplied `simulate_adv_expand_pillar1.py` does not instantiate `adv_expand.Strategy`, check today's threshold, or execute the new timeout logic. It retains **13 entries below AEI75 out of 19 admitted entries** and uses all their old exits. Thus neither the current entry configuration nor the new runner-retention policy is being measured by its ₹35,353.50 result.

**Required correction:** freeze and identify the source-strategy version, run it again on the tape, and feed its actual candidate events to the account. Compare membership-only, threshold-only and exit-only changes separately before evaluating their combination. This will distinguish fixing morning availability from tightening away the very morning entry used to advertise that fix.

## 5. What the single-day Pillar 1 result does establish

The script uses recorded entry-time weather instead of the old timestamp deletion list. That is an improvement in the **definition of the filter**. It reproduces 19 retained trades, seven wins, 12 losses, and ₹35,353.50 gross, after rejecting eight recorded CE losers whose original P&L sums to −₹96,200.

This is a conditional accounting result for the old source ledger. It is not the current multi-book champion: it contains no candidate competition, account policy execution, newly generated signals, changed exits or explicit position-occupancy check. It also does not deduct transaction fees. The reported “loss prevented” uses original source quantities, while the retained account is resized after deletions; these are different accounting paths and should not be added together as if they were one ledger.

Do not discard this useful observation, but label it **recorded-ledger CE-filter sensitivity**. Its positive result justifies a proper causal experiment; it is not proof that the complete account turned profitable.

## 6. P1/P2 — The five-loop improvement story does not match the supplied loop script

I executed `run_loops_1_to_3.py` without changing its calculations:

| Stage | Document 103/104 | Supplied script output |
|---|---|---|
| Loop 1 | ₹307,014.50; 15 losing days | ₹307,014.50; 15 losing days |
| Loop 2 | ₹398,375.25; 14 losing days | ₹398,375.25; 14 losing days |
| Loop 3 | ₹435,500.00; 13 losing days | **₹376,441.00; 14 losing days** |

The script's third loop makes the aggregate **₹21,934.25 worse than Loop 2**. It replaces only the 23-November account with filtered expansion, rather than causally enabling expansion across the full account. It also uses the incorrect PE sign rule above. Even this flawed script therefore does not reproduce the claimed improving sequence.

The ₹684,200 / 38-stopout “noise deadband” result appears as literal report text in `build_doc103.py` and `build_doc104.py`. I found no matching executed comparison implementing the claimed `max(0.5*ATR, 1.5*spread)` exit in the supplied pipeline or current expansion/c20 exit code. `council_zero_loss_loop.py` defines a ledger calculator and prints a load count; it does not execute the advertised five stages.

**Required correction:** generate each stage from a saved configuration and complete ledger, with an ablation identifier and source/data hashes. Derive both tables and prose metrics from those outputs. If a stage is proposed rather than implemented, mark it proposed. Do not write its profit and number of removed losses as established results.

## 7. Account controls: genuine fix, with precise scope

The main `regime_admit` now defaults `enforce_circuit_breakers=False`. Direct calls through `Conductor.admit` confirm the DD, consecutive-loss and peak-profit examples from Document 98 no longer block entries. **Credit this correction.** It is disabled by default, not removed from the source.

A separate same-side failed-price-level gate remains outside that condition: it can reject a nearby re-entry for 45 minutes. That is a distinct entry filter, not the disabled two-loss pause. Explain its effect when diagnosing silence rather than saying nothing can block after a loss.

Clock-based restrictions are still present in expansion:

- Start at 09:20.
- Normal-day blackout 10:10–10:55.
- Normal entry cutoff 15:00, expiry entry cutoff 14:15.
- Council forced flattening 15:20 normal / 15:00 expiry remains.

The broad “unrestricted 09:15–15:30” claim is therefore false. The passing production-readiness test itself checks that the blackout silences entries. Reconcile the actual owner-authorized schedule explicitly; this review does not change it or introduce a new halt.

## 8. P2 — Logistic formulas improve smoothness, not empirical calibration

The new formula genuinely uses continuous transforms and now includes flow imbalance. In exact real arithmetic, equal positive sigmoid slopes with increasing thresholds imply ordered target outputs. These are useful structural properties.

But the weights, thresholds, expected-peak curve and tier cutoffs are still manually chosen. There is no fitted coefficient artifact, training cutoff, event horizon, out-of-sample reliability evidence, or empirical probability calibration in this code. A sigmoid applied to a hand-written score remains a heuristic probability mapping. `tanh(impulse)` is not evidence that a Hawkes model was fitted, and `4*delta*(1-delta)` is not the actual option gamma supplied by the system.

### New directional bug in flow scoring

Depth skew is signed for the option side, but raw `flow_imb` is added without multiplying by that side. For an otherwise identical **PE** setup, my probe gives:

| Raw futures imbalance | Score | Displayed P(+20%) |
|---|---:|---:|
| −0.8, selling pressure | 49.1 | 23.7% |
| +0.8, buying pressure | 77.6 | 80.1% |

The put is rewarded for opposing buying pressure. Normalize directional inputs once before combining them. A mirrored CE/up-market and PE/down-market setup should produce equivalent conviction unless an intentional, measured asymmetry is defined.

### Universal mathematical claims do not survive implementation

- A finite strong-input case returns **100.0%, 100.0%, 100.0%** after rounding. Strict `>` does not hold for the displayed outputs; non-increasing ordering is the practical invariant.
- A large but finite malformed delta raises **`OverflowError: math range error`** because the direct `math.exp` expressions are numerically unstable for extreme scores. `_safe_float` rejects NaN/infinity but not out-of-domain finite delta.
- Nearby headroom remains clamped to at least 0.1%, inflating very close levels. Missing inputs still produce defaults rather than an explicit confidence-quality reduction.

**Required correction:** sign raw flow for direction; validate feature domains; use a stable sigmoid; distinguish missing, stale and neutral inputs; and label outputs as heuristic scores until calibrated. Define target events precisely—reaching an executable bid before an adverse barrier within a specified horizon—and measure their conditional frequencies on later dates. Test calibration and profitable action selection separately: an accurate probability can still imply negative expectancy after costs.

## 9. P1/P2 — Holding commentary and waiting commentary still diverge from execution

The holding plan continues to advertise a +4.5% cushion and +8% BE arm. Actual expansion uses **+9% normal BE / +15% expiry BE**, has no such early cushion, and has different normal/expiry giveback parameters. The inherited book-parameter stop lookup remains inconsistent with council-specific exits. This is not fixed by changing the score formula.

Normal expansion can now be selected by `Voice._lead`; the direct probe confirms this genuine repair. However, `Voice._trigger` still assumes c20-style fields and defaults: a 1,200-second window and 40-point velocity threshold. Expansion uses coil windows and a composite AEI score, not that trigger. Including the strategy in the selector is only part of making its explanation truthful.

**Required correction:** each strategy should expose a read-only explanation snapshot containing its actual entry requirements, measured values, margins, data quality, eligibility, and exit policy. The UI should render that snapshot instead of guessing parameters from a different strategy. Holding text should use the actual position subtype and armed floors, not a universal prose template.

An appropriate paragraph should state: current evidence and direction; which entry family is eligible; which condition is still missing; whether the account is available; what exact condition would trigger entry; and, when holding, which exit is armed and why remaining in the trade is justified. It should not promise an exit the executor will not issue.

## 10. Runner retention is implemented, but broader than described

The new clock exception checks **historical peak gain** against `gb`. It is not restricted to expiry, and it does not check that the option remains close to its high, has fresh directional progress, or has regained momentum.

Direct probes confirm:

- Normal trade held 5,401 seconds, previously +30%, now +18%: no TIME exit.
- Expiry trade held 1,201 seconds, previously +30%, now +16%: no TIME exit.

Other premium/forward exits and forced session flattening still apply, so this is not an unbounded-position claim. It is nevertheless a meaningful change to **both** normal and expiry holding policy. A trade that once ran can remain stagnant above its floor; that directly intersects the user's concern about non-movers occupying capital.

**Required correction:** either document the intended broad policy or scope it as intended. Evaluate a continuation condition using current progress, elapsed time since a new executable high, normalized forward movement, spread and decay—not historical peak alone. Compare it on all runners and losers. Do not presume a longer hold increases profit, and do not alter only known losing outcomes in the evaluation.

## 11. UI reset and audio claims

### Futures reset: partially fixed

The original date-change probe now passes: a fresh second-day snapshot displays its own high/low. However, `updateDayRange()` immediately mixes those values with `last[fid]`, whose cache is not reset by session. If the state socket delivers the new day's state before a new tick arrives, yesterday's cached tick contaminates today's range again.

Actual-function Node probe: previous day high/low 26,000/25,400; new day authoritative high/low 25,550/25,500; cached previous tick 26,000. Output is **26,000/25,500**, not 25,550/25,500. Contract identity is not part of the reset either.

**Correction:** tag quote cache entries with session and instrument identity; only merge quotes belonging to the current session/contract. Reset the relevant cache on transition. Test state-before-tick, tick-before-state, same-day reconnect, and contract roll.

### Audio/thread claim: no matching implementation

`apex/engine/voice.py` generates textual commentary and contains no TTS daemon-thread change. `apex/audio.py` already describes its sound playback as non-blocking and uses pygame. The current state socket still polls every 50 ms, regular state publication is 0.5 seconds, and entry/exit audio precedes immediate publication. The handoff's “below 8 milliseconds” claim has no supplied end-to-end measurement.

**Correction:** identify the actual sound path and measure event-to-paint and event-to-sound latency with event IDs. Separate pending order, confirmed fill and visible fill. Retain useful performance changes, but remove invented implementation descriptions and latency guarantees.

## 12. A technically sound route to improvement

The research contains a useful idea: different entry families exploit different conditions, and the current champion can miss opportunities captured by other recorded books. The implementation and evaluation need to make that idea causal and reviewable.

### A. Define the feature contract before adding more mathematics

For every decision input specify its source, sign convention, unit, lookback, availability time and missing-data behavior. Two current examples show why this is essential:

- `weather_trig.vwap_z` is trade-aligned, not raw market direction.
- Existing **ER60 is a 3,600-second window sampled at 60-second marks**, not the 60-second efficiency ratio written in Document 103. It is nonnegative; the `ER60 < -0.35` proposal in Document 100 cannot fire for that feature. It also needs sufficient history, so missing early-session ER cannot silently mean chop.

Use separately named short- and long-horizon efficiency inputs if both are needed. Show their valid sample coverage rather than substituting a confident default.

### B. Build a causal candidate selector, not a daily winning-book selector

At each real candidate event, consider only currently available source signals. Use the measured market state to compare continuation, pullback, reversal and range entries; keep a neutral/uncertain state with explicit behavior. A proposed ER/VWAP rule leaves intermediate regions unspecified and must not fall back to whichever book later wins.

Rank candidates by expected executable net return and adverse excursion, conditional on the intended exit policy, rather than by target-hit probability alone. Include sister-index and heavyweight alignment, their freshness/coverage, persistence of flow, option response to underlying movement, spread and decay burden where those features add measurable incremental value. Avoid counting correlated versions of the same evidence as independent confirmations.

This is a proposal for investigation, not a decision to change the owner's active pool. Test the incremental benefit of each input and entry family instead of assuming that more formulas mean better entries.

### C. Measure why the system is quiet

For every eligible candidate log one deterministic reason: no setup, source already occupied, pending fill, time restriction, stale data, cooldown, price-level memory, priority loss or account occupied. Reconcile the morning example at both boundaries: source generation **and** account acceptance. A membership fix cannot help when an increased source threshold prevents the trigger.

Count missed opportunities using a predeclared executable entry/exit policy and occupancy rules. Do not label an opportunity good merely because its eventual maximum price was high.

### D. Evaluate exits as a continuation decision

Measure expected further net progress versus giveback/decay and capital occupancy, using state available while holding. Compare time-since-progress and normalized movement rules against the current clock exception. Publish runner clipping as well as rescued losses. Keep whole-lot entry sizing unchanged.

### E. Use one engine path and chronological validation

Replay all authorized source books and the actual account chronologically, preserving independent source state after account rejections, next-print fills, pending orders, takeovers, competing candidates, and actual exits. Debit specified costs before subsequent all-in lot sizing. Use policy versions independent of tape date.

Freeze research choices using earlier sessions and evaluate on later untouched blocks. These 26 files have already been examined repeatedly, so they are a development set, not fresh confirmation. Report trade counts, green/red/flat sessions, gross/net P&L, worst closing loss, intraday drawdown, runner retention and sensitivity to nearby settings. “Zero loss days” can be an aspiration; it cannot be certified by hindsight book selection or guaranteed from this finite sample.

## 13. Ordered repair handoff to Gemini

1. Withdraw the causal zero-loss claim; label the best-book table as hindsight analysis.
2. Fix the VWAP sign/schema contract and align research with production before any new performance comparison.
3. Reconcile the actual AEI75 source configuration with the advertised AEI70 morning runner.
4. Replace saved-trade filtering as the primary proof with a frozen current-policy chronological account replay.
5. Regenerate loop tables from artifacts; remove unsupported deadband profits and correct Loop 3.
6. Correct directional flow scoring, probability labels, numerical handling and strategy-specific commentary.
7. Complete session/contract-aware quote-cache reset and measure the real audio/UI path.
8. Evaluate causal multi-family selection and progress-based exits as described above; report tradeoffs without changing sizing, deployment or champion on the user's behalf.

## Verification artifacts and limits

The independent script executes the supplied calculations with only the master cache output path redirected to `doc105_results`, preserving Gemini's original reports and prior audit evidence. It does not run the old `doc98_verify` into its original output directory, which would overwrite historical observations.

- `verification.json`: all eight handoff hash checks; reproduced numbers; gate, direction, conviction, runner and commentary probes.
- `verify_master_zero_loss.txt` and `zero_loss_master_cache.json`: reproduced hindsight calculation.
- `simulate_adv_expand_pillar1.txt`: reproduced old-ledger sensitivity.
- `run_loops_1_to_3.txt`: actual loop output.
- `ui_reset.json`: current reset success and stale-tick failure cases.
- `research/audits/doc105_regression.log`: full repository test output.

Full repository regression: **899 passed, 8 skipped, 2 xfailed, 2 xpassed, 4 warnings in 678.68 seconds**. The two unexpected passes should be reconciled with their expected-failure markers. Warnings include tests returning values instead of assertions and a divide-by-zero warning in `fastlab.py`. Passing this suite does not validate causal routing, probability calibration or the reported profits: the independent probes above demonstrate gaps those tests do not cover.

Reproduction from `D:\ApexOptions`:

```powershell
& 'C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe' -m research.audits.doc105_verify
node research/audits/doc105_ui_probe.cjs
& 'C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe' -m pytest tests/ -q
```

This review does not claim a corrected full-account profit or a browser latency measurement. The available paper-session files inspected end on **23 November**; the report does not establish 24-November live profitability. Paper-mode results are not broker-realized results.
