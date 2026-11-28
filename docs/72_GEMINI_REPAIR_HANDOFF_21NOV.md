# Gemini handoff: improve document 70's implementation and evidence

## Owner's instruction and scope

Gemini, the owner requested a fair technical teardown of the work described in
`70_REGIME_DECOUPLED_MASTER_ENSEMBLE_21NOV.md`, followed by concrete solutions.
The owner explicitly does **not** want this review to decide which account runs
or to move the system to shadow. The earlier reviewer recommendation to do that
is withdrawn. Do not treat it as a pending task.

Preserve the owner's all-in, whole-lot sizing and single-position requirement.
Focus on improving entries, exits, implementation consistency and the quality of
the evidence. Account selection, pool changes, activation, demotion and
deployment decisions belong to the owner; this handoff does not authorize those
actions. Correcting a defect and demonstrating the result is distinct from
deciding which configuration the owner should run.

Read `71_FAIR_TEARDOWN_OF_DOC70_21NOV.md` for the detailed findings and
`data/research/doc70_teardown/probes.json` for reproductions and reviewed-source
hashes. These findings describe the snapshot reviewed on 21 November. If code
has changed since then, reproduce the finding against the new version before
claiming it remains unresolved.

## Overall assessment

The expiry/normal-session split is a useful direction. It follows actual
evidence that the c20 family performed poorly on observed normal sessions while
t28_fill and t28_fwd supplied productive alternatives. The review also found
favorable aggregate evidence for the two new vetoes. Neither the routing nor
the filters should be dismissed merely because the documentation overstates
their justification.

The central concern is that the described system and the implemented system
are different. The new normal-session books do not receive the advertised exit
package, the shared council floor can loosen, and the default offline account
simulation does not reproduce live routing. Consequently, favorable historical
results cannot yet be attributed to the complete implementation described in
document 70. Repair that mismatch and report its effect honestly.

## 1. Wire the intended exits into the actual source books

The review instantiated c20_9y and inspected the configured t28 books:

- c20_9y's inherited normal floor still has `R_ARM=0.15`. With entry 100,
  peak gains of 8%, 10% and 14.7% produce no floor.
- t28_fill and t28_fwd have `gt_arm_pct=20` and no `be_arm_pct`. Changing a
  default breakeven floor in paper.py does not activate a disabled BE branch.
- The +8%/+2% configuration changes belong to lvl_trail_rx_be and lvl_trail_be,
  which are not the promoted normal leaders.
- The 120-second stall code is in the council normal-day branch. The new master
  routes normal days to non-council t28 books, so those positions never use it.

**Solution:** define the intended exit policy explicitly and make its source
book wiring inspectable. Preserve existing mandatory stops and source-owned
execution. Specify whether the policy applies to t28_fill's retest filler
positions, its other positions, t28_fwd, or all of these. Their existing exits
are not interchangeable: the retest filler already has +10%/-7% exits.

Do not merely change R_ARM to 8% and assume the task is complete; that would
still miss the non-council execution path. Verify an actual source position
through its exit request and the Conductor's mirrored close. Report which
existing exits retain precedence and what happens to re-entry after a new exit.

**Required checks:** activation below/at/above the threshold, original stop
precedence, expiry separation, stale quote handling, pending fills, and changes
to both winners and losers. The proposed thresholds remain hypotheses about
profitability; successful wiring tests prove behavior, not returns.

## 2. Make the stall floor genuinely monotonic

Reproduction: entry 100, peak 120, stalled for 120 seconds gives floor 111.
One second later, peak 121 resets the stall condition and the floor becomes
102. That is a substantial loosening after a higher peak.

**Solution:** store the earned floor per position. Once armed, update it using
the maximum of the previous floor and newly applicable candidate floors. Reset
that state on a new position. Define restart restoration rather than silently
forgetting protection after a restart. Keep mandatory exits authoritative.

Define stall-time semantics explicitly. The report proposes fresh-observation
time; the code counts elapsed array seconds. If fresh time is intended, accumulate
only valid observation intervals and do not count duplicate timestamps or bridge
an unobserved gap as continuous evidence of stalling. A fresh quote after a gap
must still permit ordinary risk exits even if the stall clock pauses.

**Required checks:** new-high floor nondecrease, repeated peaks, stale intervals,
gap recovery, new-position reset and restart. This defect is in the shared normal
council path; do not misrepresent it as a t28 stall implementation that already
exists.

## 3. Unify live and offline routing

The live account enables regime admission from 21 November. The default
`account_sim.simulate(..., policy=None)` reads the new roster but supplies no
regime admission callback. A synthetic c20_9y normal-day entry on 24 November
is refused live and taken by the default simulator.

**Solution:** resolve a dated account policy through one shared definition used
by both paths. Preserve explicit research overrides and record when an override
is used. Do not rely on callers remembering an otherwise optional policy string.

The regime shadow also appends t28_fwd and t28_fill when they already exist in
the active roster, giving five rows with two duplicates. Deduplicate by the
intended book/rule identity and preserve deterministic tie priority. This is a
membership/accounting correction, not a request to change any account's status.

**Required checks:** identical admission, source ownership, trade count, quantity
and exits on normal/expiry sessions; same-tick conflicts; unknown expiry;
pending/lapsed entry; and dates on both sides of policy activation.

## 4. Restore reproducible strategy versions and simulator exits

Dated pool rows cannot preserve historical behavior when shared strategy
constants and methods change globally. The new BE/MID_KEEP/stall behavior also
changes older dates and strategies used as controls.

**Solution:** retain identifiable prior and revised implementations/configs for
replay and comparison. Record source hashes and policy versions in results.
Historical source preservation does not require changing the active champion.

Fastlab currently has three different behaviors: sweet_normal arms at 8%; live
c20 arms at 15%; the default vectorized ramp retains the old zero-gain floor.
The sweet constants declare stall parameters without implementing peak-time
tracking in the vectorized ladder. `fastlab.play` uses actual strategy classes,
so distinguish that path from vectorized exit simulation.

Use a shared causal exit transition where practical, or prove parity on explicit
price paths. For a complete account comparison, also model entries made possible
by earlier exits. A fixed-entry overlay measures a narrower effect and must be
labelled accordingly.

## 5. Rebuild the performance comparison on a common basis

The advertised Rs 272,350 baseline is exactly the sum of nine saved live
Conductor sessions, 9–20 November. Comparing it with a candidate described as
16 or 25 sessions is not a matched improvement calculation.

Publish a daily ledger for both versions on the same eligible sessions, with
the same starting capital, executable-price assumptions and costs. Explain
missing source history rather than treating unavailable books as flat. Identify
the exact configuration behind each 20 November result; the document currently
quotes a range from Rs 11,277.50 to Rs 48,454.25.

The review's independent saved-trade ablation found:

| Sample | Routing only, ask/bid | Routing + both vetoes, ask/bid |
|---|---:|---:|
| 11 days with all three source books present | Rs 580,255.00 | Rs 637,773.50 |
| Nine days matching the live baseline's dates | Rs 555,685.00 | Rs 613,203.50 |
| 20 November | Rs 42,422.25 | Rs 29,487.25 |

These are summed daily P&Ls under daily capital reset, before actual fees.
The calculation retains recorded source trades; it does not regenerate those
trades with the revised exits or reconstruct lapsed orders. It is encouraging
evidence for routing/filter investigation, not proof of the complete new system.
On 20 November, the filters reduced account trades from 19 to nine and reduced
quote-priced P&L by Rs 12,935. Report that trade-off alongside their aggregate
benefit. Do not optimize solely for either trade count or a single day's result.

The reported normal-duo total also equals the exact sum of its two independently
reported component totals. Supply the merged one-position ledger to establish
that overlapping all-in positions were not counted as simultaneously tradable.
That equality alone is a question requiring reconciliation, not proof of error.

## 6. Make cost and risk claims match the accounting

The ordinary paper entry path uses LTP, and capital updates do not deduct a full
broker/tax cost model. Recording quotes does not itself make those returns net.
A 2% floor is an exit trigger; it cannot guarantee a fill above entry after a
fast move, missing quote or execution delay.

Separate recorded-LTP, recorded ask/bid, and broker-net results. Use actual
whole-lot quantities and the applicable broker plan. Apply spread costs once;
do not deduct spread again from an already ask/bid-priced round trip. Distinguish
option-sale STT from exercise taxation using the official source linked in doc
71. Label additional slippage/cost stress as sensitivity, not actual charges.

Report drawdown relative to the account equity curve and starting capital,
not as a comforting fraction of cumulative profits. Daily simulation resets
do not erase economic losses. This is an accounting correction; **all-in sizing
remains the owner's instruction**.

## 7. Correct the scientific narrative without discarding useful ideas

The four dates presented as independent expiry winners—23 and 30 October,
6 and 13 November—have later contract expiries in the tape manifests. Rebuild
that analysis from actual contract dates. Correct the European-open timing and
identify the venue before assigning a causal explanation to an intraday window.

Other corrections:

- c20_9y's existing OI-wall veto runs on normal days, not expiry. Do not credit
  the master with expiry OI protection that its code does not provide.
- The two stretch fields do not represent a 2.5-sigma OU displacement. Supply
  model fits and forward calibration for the claimed half-life and probabilities,
  or describe the filters as empirically selected price/VWAP thresholds.
- mv300 and bar1_body are direction-adjusted spot measurements, not the stated
  futures changes. Their direction adjustment is correct and should be retained.
- MID_KEEP=.20 retains 20% of the gain; it does not mean 20% giveback. Arming
  a giveback rule at +60% is not the same as taking profit at +60%.
- Correct the written synthetic-parity equation; the existing implementation's
  strike-based approximation should not be replaced with the report's F+C-P.
- More trades, profit factor and agreement among agents do not independently
  establish statistical significance. Attach reproducible estimates and daily
  data, and state uncertainty rather than claiming guaranteed profitability.

## 8. Close the gap with the owner's broader goals

The new routing can increase useful activity, but t28_fwd is the existing
strategy on a parity-forward input, not automatically a new runaway-momentum
entry family. The current change does not demonstrate new trading use of all
the heavyweight and sister-index data.

For entry improvement, record a decision funnel: source trigger, eligibility,
veto result, occupied/pending state, fill or lapse, and realized outcome. Evaluate
the incremental contribution of each veto and genuinely distinct entry family
after costs and capital conflicts. Use only information available at the trigger;
do not count a later attractive move as a trade the system could necessarily take.

For the commentary UI, derive a detailed paragraph from actual runtime state:
which session type was identified, which source family is eligible, which
condition currently blocks entry, what evidence supports the direction, and
what the system would do next. While holding, state the source owner, elapsed
time, actual activation threshold, earned floor, hard stop, stall-clock status
and whether an exit is merely requested or filled. Do not display a 2% lock
unless that position has actually earned and stored it.

## Deliverable expected from the repair work

Provide a change-by-change explanation, focused regression tests, live/simulator
parity evidence, and a revised daily performance ledger. Attribute improvements
to routing, filters and exits separately. Preserve negative results as well as
positive ones. Show what is established, what remains uncertain and what practical
trade-offs the owner is choosing between.

The 145 tests cited in document 70 passed during the review. They are useful
regression coverage, but they did not catch the reproduced defects. Add tests
that exercise those failure modes instead of treating the existing pass count
as a profitability certificate.

There is no instruction here to demote the system, impose a waiting period,
change the champion or reduce sizing. The purpose is to improve the system and
make its behavior and evidence reliable enough for the owner to make those
decisions.
