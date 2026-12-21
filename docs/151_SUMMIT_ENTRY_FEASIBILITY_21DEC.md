# 151 · Can Summit avoid stalled options while keeping its runners?

**21 December 2026 · Version 1 frozen before the session · Performance untested**

## Live selection after the owner's instruction

The normal `run_apex.py live` launcher now selects **Advanced Entry + Exits + Pressure** for the main paper account. All four accounts follow the same live feed with independent all-in balances. Only the main account generates champion entry and exit notifications. The dashboard shows the four gross realized results. The comparison accounts cannot become champion through nightly learning. Only the original Summit position contributes the account holding to the shared forecast calibration, matching the frozen benchmark design.

| Policy | Live journal name | Frozen replay name |
| --- | --- | --- |
| Advanced Entry + Exits + Pressure | conductor | trial_entry_plan_pressure |
| Original Summit | trial_summit | conductor |
| Advanced Entry | trial_entry | trial_entry |
| Exits + Pressure | trial_plan_pressure | trial_plan_pressure |

The [live report](../research/audits/doc151/live.py) reads the live journal separately after close. It reprices at observed asks and bids plus charges and reports unavailable evidence. An unrecorded session cannot be recovered by replay. This change applies on live launches until overridden. The earlier frozen code remains separate. Both modes use the same entry and exit rules. The live mode adds market-depth snapshots at actual paper entry and exit, observes the original Summit account and makes the combined account primary. No broker order placement is enabled.

[Model](../apex/engine/summit_entry.py) · [Account integration](../apex/engine/summit_policy.py) · [Tests](../tests/test_summit_entry_21dec.py) · [Post-close instructions](../research/audits/doc151/README.md) · [Baseline evidence](150_SUMMIT_THREE_CHANGES_FULL_ENGINE_20DEC.md)

## The objective

The earlier scored Summit book had 237 entries. Of the 85 trades that lost money after modeled fees and spread, 43 had a favorable paper premium move below 3%. Those 43 lost ₹7,91,474.43 in aggregate. Separately, 32 trades closed with at least a 20% paper premium gain. These are historical outcome labels. The new decision code never loads them. Avoiding every original loss would not automatically recover the corresponding rupees because later opportunities and all-in quantities change.

The model can decline a trigger that Summit would otherwise admit. It cannot create a new source trade, choose a smaller order, change the exit, or impose a new time ban. A second eligible signal on the same step may still win. Entry alone and Entry with Exits + Pressure are both implemented. The variance-clock experiment from Doc 150 is excluded.

## How the decision works

1. **Preserve the existing rules.** Summit first checks its original eligibility, account history, guards and admission rules. Observation of a trigger while the account is unavailable is logged separately. Only an otherwise eligible trigger can be declined by the new check.
2. **Price the whole prospective order.** Take the maximum number of 65-unit lots affordable at the current ask using the account’s current paper capital. Estimate buy and liquidation prices through up to five visible levels, both no older than five seconds, ordered and aligned to the quoted prices. Include per-side fees on this indicative quantity. If the book cannot support it, defer to Summit. The model never trims units for liquidity. The engine still sizes the actual order at its normal fill, and the after-cost accounting independently recomputes whole lots. Those quantities can differ.
3. **Measure what the option must earn.** Use signed delta, gamma, theta per trading minute and vega per implied-volatility point from the current option. The required favorable underlying move is the positive solution of the delta-gamma approximation. Record break-even, a 3% net target and the effect of three historical volatility scenarios. A favorable future movement is positive for a call and a downward future movement is positive for a put.
4. **Check real participation.** Compare the current bid to the same contract’s earlier ask at 15 and 60 seconds. Also check the opposite option at the same strike and expiry. Require fresh one-minute changes from at least two of Bank Nifty futures, Fin Nifty spot and the weighted stock basket. The basket needs at least 70% fresh paired weight. The three inputs are correlated and do not represent independent confirmations.
5. **Test recent paths.** Use up to 90 minutes of this session’s prior snapshots. Divide the history into non-overlapping three-minute movement windows at 15-second resolution, leaving the most recent minute outside the outcomes. Require the same option to have usable prices and IV at every sampled endpoint. Prefer windows preceded by the same sign of one-minute futures movement relative to the proposed side. If fewer than six match, use both directions. If fewer than six complete windows exist, preserve the original decision. The conditioning minute can overlap an earlier window. A restart rebuilds this history. These are market paths, not labeled examples of the same strategy.
6. **Protect participation.** Preserve the signal if two peers support it, if its bid clears its earlier ask on either horizon, or if the opposing ask drops below its old bid while the future moves favorably. Incomplete inputs and model errors also preserve the original decision. An error is recorded and fails the study audit.

### The actual refusal rule

A refusal requires **all three** conditions at the trigger.

- At most one third of the prior paths reach the 3% net target before a 3% adverse move, and at most half recover estimated round-trip costs before that adverse move.
- At least two available peer returns are against the proposed direction, and none of the runner safeguards above applies.
- Either the future reversed over 15 seconds while the proposed option fell and its opposite rose through their spreads, or the future moved at least the estimated flat-IV break-even distance over 15 or 60 seconds without lifting the bid above its earlier ask.

The cutoffs are initial hypotheses, fixed before the comparison. There is no statistical guarantee that these conditions isolate the 43 losses. A runner can begin with weak or contradictory readings. A restrictive conjunction can also reject too few entries to matter. Report coverage and missed winners even if the final result is disappointing.

### Mathematics and limitations

For entry ask-side average A and bid-side average B, estimated friction C is A − B plus both estimated fees per unit. With favorable underlying movement x, signed IV change v in percentage points and elapsed trading minutes m, the approximate net premium change is

    |delta| × x + ½ × gamma × x² + vega × v + theta_min × m − C

For a shortfall h, the positive solution is

    x = 2h / (|delta| + sqrt(delta² + 2 × gamma × h))

Use h = C − 3 × theta_min for break-even with unchanged IV. Add 0.03 × A and subtract vega × v for the three-minute target. During path evaluation the local directional slope is bounded between zero and one. These are local sensitivities, not a full future repricing surface. Futures movement is a proxy for change in the option forward. The option's IV and the future may move together. Time decay, depth, IV and Greeks can change substantially, especially near expiry.

The model counts whether the projected premium reaches the upper target or clears costs before the adverse level at the sampled instants. It can miss moves between those observations. The fractions are **scenario frequencies**. They are not calibrated win probabilities. The 3% net target used for screening is deliberately more demanding than the historical paper peak label. The independent review must apply the original label when scoring.

See the [Options Industry Council on option sensitivities](https://www.optionseducation.org/advancedconcepts/volatility-the-greeks) and [Zerodha’s published charges](https://zerodha.com/charges/). Fees follow the prior study’s estimates. A tape cannot establish the broker’s actual bill, queue position or market impact.

## Example of a decision, using synthetic data

For a ₹1,00,000 account at an ask of ₹100.10 the indicative order is 975 units. In the test, only 130 units are displayed at the best ask. The model charges the next level for the remaining 845 units and also walks the sale side. The future reverses four points against the option, the other premium gains through its spread, both indices oppose the entry and none of the twelve prior paths recovers costs. The candidate is declined. In a second case a sustained bid already clears the earlier ask, so the runner safeguard preserves the candidate. Neither example is a historical trading result.

## Evidence and scoring plan

The comparison is scheduled for **Monday, 21 December at 16:00 IST** on this device. Its first fresh session is 21 December, provided the tape closes and is readable. The frozen code uses the 18 December pre-session inputs for the new date. Report that single date separately from the reused archive.

| Account | Entry admission | Exit management | Purpose |
| --- | --- | --- | --- |
| Summit | Original | Original | Reference |
| Exits + Pressure | Original | Doc 150 Plan + Pressure | Previous best net |
| Entry | New check after Summit | Original | Entry effect alone |
| Entry + Exits + Pressure | New check after Summit | Doc 150 Plan + Pressure | Increment over previous best |

All four step independently through the full engine and keep the same all-in convention. The two primary comparisons are Entry versus Summit and Entry + Exits + Pressure versus Exits + Pressure. The [scoring code](../research/audits/doc151/report151.py) uses the original 237 entries for historical identity checks. Match by date, exact contract and entry time. A direct refusal must match the original source and trigger time as well. A delayed entry counts as a missed original and a new opportunity. The outcome of a new trade must be included. A position retained but closed below 20% does not count as a retained runner.

For each account report the original non-movers absent, actual direct rejections, new stalled losses, original runners still closing at or above 20%, missed runners, incremental trades, after-cost winning and losing amounts, charges, net profit, losing days, giveback and drawdown. Track the cash effect on later orders. Compare matched days under bid/ask, five levels and another 25 basis points of slippage per side. Reconcile the two reference ledgers to Doc 150 and investigate differences before attributing gains.

**Success requires evidence on both sides.** Report fewer non-movers after replacements and retention of all 32 original runners as separate tests. A higher rupee total with a lost runner misses the preservation objective. Examine whether both primary comparisons improve after costs, whether losing days or drawdown worsen and whether any uplift disappears without its strongest day. If the model declines nothing, report that plainly. One newly recorded day cannot validate consistency.

### Audit trail

- Entry candidates receive a dated record of inputs, sample counts, action, reason and original eligibility. Only the entry_declined event is an actual model refusal. A separate bid and depth review at 60 and 180 seconds uses the original indicative quantity and cannot feed back into the decision or trigger an exit. An unavailable review is left unpriced. A review after the session may be absent.
- The [live launcher](../run_apex.py) sets APEX_SUMMIT_LIVE=entry_plan_pressure before importing [config.py](../apex/config.py). APEX_SUMMIT_LIVE=0 allows a standalone original Summit launch. Explicit APEX_SUMMIT_FEATURES and APEX_SUMMIT_COMPARISON settings take precedence. The historical study uses APEX_SUMMIT_COMPARISON=entry inside isolated workers. Choose a policy before the first launch of a session and keep it stable for same-day restarts.
- The snapshot was frozen before the session. SHA-256 is ce0d1145151d4cc36b1bb8e98b1c774b978d03bae18be5f149c2f9f4aaf3e304. The [preflight](../research/audits/doc151/preflight.py) matched all 42 prior input sets and verified the 237 / 43 / 32 labels. All 81 focused tests passed, including a synthetic engine comparison. No recorded-day replay was run during implementation.
