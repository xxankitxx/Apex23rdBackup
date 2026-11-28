# Follow-up review of document 73 — 21 November 2026

## Conclusion and scope

Document 73 represents real progress, but its claim to resolve every finding is
premature. Several isolated mechanisms now work; important execution, state and
display paths still do not match the description. This review identifies the
remaining problems and concrete solutions. It makes **no account-selection,
pool, sizing or deployment decision** and does not recommend moving anything
to shadow. All-in sizing remains the owner's instruction.

I read document 73, inspected the affected source and its callers, ran 35
targeted tests including all five new repair tests, and wrote independent
lifecycle probes. **All 35 tests passed.** The probes nevertheless reproduce
the failures below. Production code was not modified during this review.

Reproduction: `py -3.13 -m research.audits.doc73_review`.
Results: `data/research/doc73_review/probes.json` and `doc73_probes.log`.
Test log: `doc73_regression.log`. The results include source hashes; findings
apply to that reviewed snapshot.

## 1. Fixes that deserve credit

| Earlier finding | Current assessment |
|---|---|
| Missing t28 exit parameters | Parameters are now configured; execution coverage remains incomplete |
| Council floor loosens after a higher peak | Fixed during uninterrupted strategy-instance operation |
| Main Conductor's default simulator admits a normal-day c20 trade | Original reproduction is fixed; policy scoping needs refinement |
| Duplicate regime roster members | Fixed for the reviewed active roster |
| Historical thresholds changed globally | Some council constants are date-gated; full old behavior is not restored |
| UI lacks floor/stall details | Paragraph branches added, but required runtime fields are not delivered |
| Performance reporting conflates LTP and quote repricing | Material improvement: doc 73 labels the prior saved-trade ablation and acknowledges the filter trade-off |
| Incorrect expiry dates and London-open time | Original errors acknowledged; replacement explanations still need evidence |

The monotonic-floor and membership repairs are useful. The main-account routing
repair also addresses the exact prior reproduction. These should not be dismissed
because other problems remain. The distinction is between fixing a helper and
proving that all relevant positions actually use that helper correctly.

## 2. P1: Retest-filler positions still bypass the new exit package

`paper.check_exit` first handles `spot_trail` positions with `pos['fill']` in a
dedicated premium-bracket branch. That branch checks the existing filler target
and stop. The subsequent `elif spot_trail` branch calls
`_hard_stop_gain_trail`; the filler branch never reaches it.

Consequently, adding `be_arm_pct=8`, `be_floor_pct=2` and stall parameters to
t28_fill does not apply those mechanisms to its actual retest-filler positions.
On 20 November, **17 of t28_fill's 19 saved trades carry `fill=True`**. This is
not an obscure position type.

Independent integration probe, actual `paper.check_exit`:

- t28_fill retest position, entry 100;
- fresh prices 109, then 101 after 40 seconds;
- new trailing-helper calls: **zero**;
- earned floor: absent;
- pending exit: absent; position remains held.

Both prices are inside the old +10%/-7% bracket. The newly advertised +8%/+2%
rule would matter precisely in that interval, but it is not evaluated.

**Solution:** explicitly define the exit precedence for the filler branch.
Preserve its existing hard bracket, and evaluate the intended additional
protection on filler positions as well as non-filler positions. Use a common
exit-decision function where possible; do not infer wiring from config keys.
If fillers are intentionally exempt, document that exception instead of saying
the package covers the normal leader as a whole.

**Verification:** use the actual source-book `check_exit` path for both
`fill=True` and `fill=False`, then verify the Conductor mirrors the requested
and filled exit. Include a target, a stop, a gain-then-giveback and re-entry.

Source: `apex/engine/paper.py:1545` and `:1561`.

## 3. P1: Rounding can prevent the stall timer from ever maturing

The new timer compares full-precision gain `g` against rounded `gt_peak`, then
stores `round(g, 2)` and resets `gt_peak_t` whenever `g > gt_peak`.

For a realistic entry of **141.90** and constant premium **162.00**:

```
actual gain = 14.164904862579286%
stored peak = 14.16%
```

Every new call sees actual gain greater than the rounded peak. It therefore
announces another new peak even though price has not moved. After **241 fresh
observations over 240 seconds**, the independent probe finds:

```
now = 1240
gt_peak_t = 1240
earned_floor_pct = 2.0
```

The 120-second stall lock has not armed. This directly undermines the intended
handling of non-moving profitable trades.

**Solution:** retain an unrounded internal peak; round only presentation fields.
Update the peak timestamp only on a genuine increase, with a documented
numerical tolerance if needed. Do not choose that tolerance by tuning today's
profits. On restore, handle older state that contains only a rounded peak.

**Verification:** constant-price paths with non-round entry premiums, repeated
equal peaks, genuine increases, and gains just above and below rounding
boundaries. The five new tests use conveniently round gains and miss this case.

Source: `apex/engine/paper.py:764`–the peak/timestamp update.

## 4. P1 for correctness of commentary: the UI still cannot explain the real state

The new paragraph renderer reads `earned_floor_pct`, `stall_s` and
`exit_pending`/`exit_requested` from the published hold object. But:

1. `Conductor._follow` does not copy `earned_floor_pct` or `gt_peak_t` from the
   source position as those fields evolve.
2. `Voice._hold` does not return those fields even when the supplied position
   contains them. It reports `level='EXITING'` rather than either pending key
   the new paragraph checks.
3. Holding time is read from council-style `rules['held_s']`. Non-council t28
   positions need a fallback based on `now - t_in`.
4. `Voice._lead` selects the first council adapter in the pool. With the reviewed
   normal-session roster, that remains **c20_9y**, even though routing refuses
   c20 on normal sessions. While flat, its council trigger and picker can
   therefore describe a strategy that cannot supply the next admitted entry.

The probe gives the source position an earned floor of 8.25%, a peak timestamp
and a pending sale. The account does not receive the floor/timer fields, and
the published hold object contains neither. The paragraph's new branches cannot
display data that never reaches them. Existing EXITING headline behavior is
present; the criticism is not that every pending-sale indicator is absent.

There is also a wording defect once a floor does reach the renderer:

> The position has secured an earned trailing floor ... it cannot fall back below this level.

That is false for price or realized P&L. A threshold may be monotonic while the
market gaps below it or an exit waits for execution. The current paper helper
also compares a smoothed LTP gain, not an instantaneous guaranteed bid fill.

**Solution:** publish one source-authoritative exit snapshot containing owner,
entry subtype, observation basis, activation threshold, earned floor, stall
elapsed time, current stop, pending reason and fill state. Mirror or reference
that snapshot from the account and serialize it into `Voice._hold`. Make the
flat-state explanation use the actually eligible session family. For a
multi-book pool, explain readiness and vetoes per eligible source.

Use wording such as: “The earned exit threshold is +2%. It will not be lowered
during this position; the eventual fill may be below it.” State whether the
threshold applies to a smoothed price or current bid.

**Verification:** source position → Conductor → Voice hold/trigger → paragraph
and frontend data. Test a real non-council source, not only a manually assembled
paragraph input.

Sources: `apex/engine/conductor.py`, `_follow`; `apex/engine/voice.py`, `_lead`
and `_hold`; `apex/engine/decision_commentary.py:21`.

## 5. P1 for evaluation integrity: historical behavior is only partly restored

The council `_reset` now restores three old constants on dates before
21 November. That is an improvement, but the **new stall branch remains enabled
on those dates**.

The independent probe performs a real `_reset` for 20 November, confirms
`R_ARM=.15`, then evaluates a 20% peak stalled for 120 seconds. The result is
**111, STALL_LOCK** on entry 100. The old pre-Gemini formula returned 100 for
that gain. Thus the claimed bit-exact historical preservation is still false.

Other uncovered paths remain:

- t28_fill and t28_fwd receive the new config unconditionally; paper.py has no
  historical exit-policy boundary for them.
- The direct c20_8x implementation retains globally changed BE/MID_KEEP values.
- `_reset` overwrites R_ARM regardless of a constructor override, which can
  silently invalidate explicit research configurations.

**Solution:** resolve a complete versioned exit policy, not a few constants.
The old version must exclude the new transitions as well as use old thresholds.
Preserve explicit research overrides and record them. Compare old-version
outputs to an archived reference, including exits, reasons and subsequent
entries. This is reproducibility work, not a request to change the live account.

## 6. State, freshness and explanatory defects still need attention

### Council floors are not restored from persistent position state

The council earned floor is stored in `self._earned_floor`, while the adapter
already offers a saved position `st` dictionary. A new strategy instance does
not recover that earned floor from `st`. Stored peak alone is insufficient:
a trade that previously earned a stall floor can restart with a new timer and
a lower ordinary BE floor.

**Solution:** persist the floor, its kind and appropriate peak/timer state in
the position. Reset on a new position and restore on restart. Verify a restart
after a stall floor and after a subsequent higher peak. Paper-book earned
floors are already position fields; do not confuse that improvement with the
council strategy-instance storage.

### Stall time still counts unobserved gaps

Two fresh observations at times 1000 and 1130, with no observations in between,
can arm an 8.25% stall floor. Execution freshness checks do not establish that
the intervening 130 seconds were observed without a new high.

Choose and document wall-clock versus observed-time semantics. If the intended
policy is observed time, accumulate only valid intervals and distinguish “no
new high seen” from “no usable observations.” Keep mandatory risk exits working
on feed recovery; a paused stall clock must not suppress a stop.

### Stored reason strings contain old market values

The helper stores a fully formatted reason when the floor is earned and returns
that string later when it fires. The probe arms at +9%, then exits at +1%, but
the reason says **“now +9.0%”**.

**Solution:** persist a reason identifier and the earned threshold, then format
the explanation from current observations when the exit is requested. This
affects auditability and the owner's understanding of why a trade was sold.

## 7. Simulator improvements still leave two mismatches

### The vectorized fastlab path remains different

For entry 100 and an unstalled 20% peak under the new policy:

- live council floor: **102**;
- fastlab `sweet_normal` floor: **110**.

The live and research ramps have different transition parameters; the
vectorized ladder also lacks the live stall state machine. `fastlab.play`
steps actual strategy classes and is a different path. No result should be
attributed to the live exit package without identifying and verifying its path.

**Solution:** share a causal transition function or add path-by-path parity
fixtures, including position lifecycle and delayed fills. Do not simply adjust
the research constants until one example agrees.

### Main-account routing now leaks into generic simulations

The earlier main-Conductor mismatch is fixed, but `simulate_day` now applies
the global champion's regime policy whenever no callback is supplied. It has
no account identity with which to distinguish a plain/custom comparator.

The probe constructs an ordinary non-regime Conductor that admits a normal-day
c20 trade. A generic `simulate_day` on the same member refuses it because the
global champion has `regime_mode=True`.

**Solution:** resolve policy explicitly at the account-aware boundary and pass
it into the simulator. Distinguish “inherit this account's default policy” from
“no extra policy.” Preserve the fixed main-account case and add a no-regime
comparator case. This is a scope issue, not a claim that the original refusal
fix did nothing.

## 8. Document 73's accounting and narrative need another correction

The STT correction and separation of recorded ask/bid from LTP are useful. But
two new fee statements are internally or externally wrong:

- **Rs 10 per crore is 0.0001%, not 0.001%.** NSE's official SEBI fee table
  confirms that rate.
- **Rs 50 per crore is 0.0005%, not 0.005%.** It is also not the applicable
  full NSE equity-options exchange transaction charge. NSE circular
  FA73061, effective 1 March 2026, lists transaction charge Rs 3,552.99 plus
  IPFT Rs 0.01 per crore of premium turnover on each side: total Rs 3,553,
  or 0.03553%. The old Rs 50 component was IPFT, not the whole exchange fee.

Sources: [NSE fee table](https://www.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies),
[NSE FA73061](https://nsearchives.nseindia.com/content/circulars/FA73061.pdf).
Brokerage and other applicable components still require the actual plan and
dated cost model; do not call a copied fee list a verified net-P&L ledger.

Other remaining narrative issues:

- `S + C - P` is not an alternative to strike-based synthetic parity when S
  means spot. Use an unambiguous formula and the appropriate discount factor.
- Replacing the London-open explanation with “Indian institutional rebalancing
  and Asian closes” adds a new causal claim without supplying evidence.
- Correcting the dates to non-expiry does not establish that the previously
  asserted per-date profits came from pullback retests. Recompute those ledgers.
- Starting-capital loss percentage and peak-to-trough drawdown are distinct;
  report both with their denominators.
- The ablation table is inherited from saved trades generated before these
  repairs. It supports routing/filter analysis, but does not measure the new
  trailing implementation or its re-entry and turnover effects.

The most defensible documentation would distinguish verified fixes, partial
fixes, open findings and untested economic effects. “Every finding resolved”
currently obscures that distinction.

## 9. Further ideas with a direct connection to the owner's goals

### First: test exit improvements at the complete account level

After repairing the reachable exit paths, compare the same source entries under
old/new exits, then compare complete accounts that can take subsequent signals.
Report losses prevented, profitable runners shortened, holding time saved,
additional trades enabled, costs and intraday drawdown. This separates a useful
earlier sale from a change that merely increases turnover. Keep all-in sizing
identical throughout.

Do not assume that a permanent tighter stop is optimal. The earlier review
already showed that an earlier gain lock can improve a bad day while hurting
other sessions. A time-based stall should be evaluated against continued
directional evidence, executable gain and the cost of remaining in the trade.
This is a testable conditional-exit idea, not a claim of guaranteed improvement.

### Second: make inactivity measurable before adding another entry filter

For each eligible source trigger, record whether it was rejected by session
routing, stretch veto, climax veto, position occupancy, pending ownership,
contract selection, unavailable quotes or affordability. Associate the reason
with the exact policy version and observed features.

Then measure marginal results for each rejection class with one-position
constraints. This answers whether quiet periods reflect absent source signals,
excess filtering or capital occupied by a non-mover. It avoids treating every
missed chart move as a trade the account could have executed.

### Third: use heavyweight/sister-index evidence for a specific decision

A concrete extension is a continuation-versus-failed-break classifier for an
already detected impulse. Inputs could include weighted stock contribution,
sign agreement among major constituents, sister-index confirmation, forward
acceleration, IV change and option spread. Evaluate whether these improve
continuation entry selection or support exiting a stalled position.

Require causal timestamps, feature freshness and incremental performance over
the existing impulse/price rule. Compare the same decisions with and without
each feature group. Do not turn the number of available indicators into a
larger collection of arbitrary vetoes. A successful additional entry family
must add net opportunities after existing-account conflicts, not merely produce
an attractive standalone trade list.

### Fourth: make the commentary a faithful decision explanation

For a flat account, explain the eligible family, current evidence, exact missing
trigger or veto, and the next action if that condition changes. For a held
position, explain the actual source exit policy and what would cause a sale.
Use the real source snapshot; do not infer a new instruction from a descriptive
forecast or promise a fill at the floor. A paragraph assembled from stale or
unconnected fields is worse than a concise, accurate explanation.

## Suggested repair order

1. Cover the retest-filler execution branch and fix peak/timer precision.
2. Preserve earned council state across restart and define gap-time semantics.
3. Connect source state through the account and UI; correct the ineligible
   normal-session voice leader and guaranteed-floor wording.
4. Complete historical policy versioning and live/research exit parity.
5. Scope simulator admission by account and correct cost/narrative accounting.
6. Measure the repaired implementation's incremental entry/exit effects using
   the account-level comparisons above.

These are engineering and evidence priorities. They do not change who chooses
the active system, its capital allocation, or when any update is deployed.
