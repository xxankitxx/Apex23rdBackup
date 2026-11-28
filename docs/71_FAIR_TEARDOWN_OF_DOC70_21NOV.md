# Independent teardown of document 70 — 21 November 2026

## Scope and technical conclusion

**The expiry/normal-session routing has useful supporting evidence. The exit
implementation, simulator parity and performance accounting need specific
corrections described below.**

**Owner clarification:** this is a problem-and-solution review, not a deployment
decision. The earlier recommendation to move the system to shadow is withdrawn.
Do not use this document as authorization to demote, disable or replace the
active account, alter its pool, or change all-in sizing. The owner decides what
to run. Evidence limitations below describe what has been established; they do
not impose a deployment gate or waiting period.

Gemini has pursued a sensible direction: the normal-session champion was weak,
while existing t28 books supplied useful alternative entries. Separating those
from the expiry strategy is a reasonable next experiment. It preserves the
owner's all-in sizing and one-position constraint. This is worth developing.

The problems are substantive, however. The advertised exit package is not wired
into the promoted normal-session books; a purported ratcheting floor can move
down; the default account simulator does not apply the new live routing; shared
strategy edits change historical behavior; and the headline performance table
does not establish a comparable, costed, reproducible result. The supporting
report's strongest claimed expiry robustness check contradicts the recorded
contract expiries on every date it names.

I reviewed document 70, its linked `twenty_agents_report.md`, the changed source,
the previous document 69 and its artifacts, saved paper trades, and tape
manifests. I reran the exact combined test selection from document 70: **145
passed**. I also ran independent code probes and a saved-trade routing/veto
ablation. Passing the advertised tests does not resolve the defects below.

This review changes no production configuration or strategy. Reproduction code
is `research/audits/doc70_teardown.py`; results and reviewed-source hashes are
in `data/research/doc70_teardown/probes.json`. The audit is explicitly not a new
full market-tape replay of the changed source strategies.

## 1. What deserves credit

- **The choice of normal-session candidates has evidence.** Document 69 found
  t28_fill and t28_fwd materially stronger than the c20 family on the observed
  normal sessions, including quote repricing. The new proposal follows that
  evidence instead of adding another unmotivated indicator.
- **Calendar expiry is observable at entry time.** This split need not use
  future information. `regime_admit` checks expiry syntax and refuses expired
  contracts. This is a legitimate regime partition, although it is not an HMM
  or a learned trend/range classifier.
- **Ownership and capital constraints largely remain coherent.** The proposed
  three active rows are tier 1; an eligible source supplies its own entries and
  exits. Existing eligibility and execution machinery is reused. Configuration
  validation passes. All-in sizing is preserved, as explicitly requested.
- **The added filters use actual recorded features.** The momentum fields are
  already adjusted for trade direction; applying positive thresholds to both
  CE and PE is not inherently a sign bug. Their causal availability is a better
  starting point than a future-derived label.
- **There is some favorable comparative evidence for the filters.** My
  independent saved-trade ablation improves in aggregate when they are added.
  It would be unfair to describe them as demonstrated failures merely because
  the document overstates their scientific justification.

The same standards apply to my earlier work: document 69's new normal-duo
account was a selected shadow hypothesis, not a proven replacement. Its strong
retrospective result did not establish future profitability. Nor does the
failure of my earlier 5% exit experiment prove that Gemini's different 8%/stall
proposal must fail. That proposal needs its own correctly implemented test.

## 2. Blocking implementation findings

### P1 — The promoted books do not implement the advertised exit package

Document 70 promises +8% activation, a +2% floor and a 120-second/55% stall lock.
The actual runtime parameters are:

| Book / path | Actual setting | Consequence |
|---|---|---|
| c20_9y inherited normal floor | `R_ARM=0.15` | Still no floor at +8%, +10% or +14.7% |
| t28_fill | `gt_arm_pct=20`, no `be_arm_pct` | The new paper.py breakeven default does not activate |
| t28_fwd | `gt_arm_pct=20`, no `be_arm_pct` | Same missing +8%/+2% protection |
| t28_fill retest filler | Existing target +10%, stop -7% | Existing filler exits, not the advertised new package |
| Council stall lock | Implemented in c20_9x's normal-day floor | Does not run inside the non-council t28 books |

The two variants actually changed to `be_arm_pct=8` and `be_floor_pct=2` in
config are **lvl_trail_rx_be and lvl_trail_be**. Neither is the new normal-session
leader. t28_fill and t28_fwd inherit from a different configuration chain.

The changed fallback in `_hard_stop_gain_trail` is reached only after a positive
`be_arm_pct` arms it. A default floor of 2 does not create that activation.

There is also a routing contradiction: the master refuses normal-day c20 trades,
which is precisely the branch where the new council stall lock was inserted.
The pool's expiry-leader note nevertheless advertises that stall lock.

**Reproduction:** entry 100, peak gains 8%, 10% and 14.7% all return `(None, None)`
from the actual c20_9y floor. The source remains `R_ARM=0.15`.

**Required repair:** use explicit, versioned exit variants and make the intended
source books reference them. Test the actual promoted source-to-account path,
not just a stand-alone formula or the presence of constants in another module.
Do not claim today's dead zone was fixed until those tests pass.

Sources: `apex/config.py:389`, `apex/config.py:399`,
`apex/engine/council/c20_9x.py:49`, `apex/engine/council/c20_9x.py:177`,
`apex/engine/paper.py:764`.

### P1 — Live routing and the default account simulator disagree

The live Conductor invokes `regime_admit` when `regime_mode` is enabled on or
after 21 November. `account_sim.simulate(..., policy=None)`, the default path
for the main account, supplies **no admission callback**. It reads the new
pool, but does not infer the new live account's regime flag.

Independent synthetic example, 24 November, a c20_9y CE expiring 1 December:

- Live admission: `regime: normal session trades t28 duo only`.
- Default saved-trade account simulation with the same pool: **one trade taken**.

Explicitly passing `policy='regime'` supplies routing, but that does not repair
default callers or establish that historical headline comparisons used it.
The mismatch is structural, not a disagreement caused by market noise.

**Required repair:** one dated policy definition consumed by the live account
and simulator. Add parity tests for normal and expiry sessions, unknown expiry,
same-tick conflicts, lapse/pending handling, vetoes and a historical boundary.

Sources: `apex/engine/conductor.py:635`,
`apex/conductor/account_sim.py:213`; probe `live_offline_regime_mismatch`.

### P1 — Dated pool rows do not preserve historical strategy behavior

The retirement dates and new pool rows are useful, but the claim that earlier
replays remain “100% bit-exact” is false for this change set.

`BE_LOCK`, `MID_KEEP` and stall behavior were changed in shared strategy classes
without a session-date/version boundary. Old dates still instantiate those new
classes. For example, an armed 20% normal gain previously had a floor of 100 on
entry 100; the new class returns 102 before the stall condition. No old session
date can restore the previous formula through the pool file.

This also changes c20 descendants and exit twins, including accounts intended
to remain controls. `conductor_v1` can preserve an old roster while silently
using new source exits. Old saved trades and newly replayed trades then describe
different strategy versions under the same names.

**Required repair:** preserve the old source implementation, register a new
exit version and date the routing to it. Pin configuration, source hashes and
model artifacts to every reported replay. Verify selected old sessions against
their old-version output before asserting reproducibility.

Sources: changes in `c20_8x.py`, `c20_9x.py`, `paper.py` and config's BE variants.

### P2 — The stall floor is not a ratchet

The new code recalculates the floor from the current stall condition rather
than retaining the highest floor already earned.

| State, entry 100 | Computed floor |
|---|---:|
| Peak 120, no new high for 120 seconds | 111 — STALL_LOCK |
| One second later, new peak 121 | 102 — BE_LOCK |

A higher peak therefore **loosens** the floor by nine premium points. The trade
can give back substantially more immediately after a new high. This contradicts
the description that the floor “ratchets up.”

The implementation measures elapsed array seconds, with no fresh-quote
accumulator in the stall condition. It does not implement the supporting
report's proposal to pause the stall clock during stale data. Existing execution
freshness checks can prevent an immediate stale fill; they do not make the
stall measurement itself freshness-aware.

Scope matters: this normal-day council defect affects the shared c20 strategies
and shadows. The new master generally routes normal days to t28, so it is not
the primary cause of the master's missing normal-session protection.

**Required repair:** persist a position-local maximum floor, reset it on a new
position, and define whether stall time means wall-clock or valid observed
seconds. Test the new-high, feed-gap and restart cases explicitly.

Source: `apex/engine/council/c20_9x.py:180`; probe `stall_floor_new_peak`.

### P1 for validation — Fastlab and the live exit formulas are different

There are now multiple incompatible definitions:

- Fastlab's new `sweet_normal` uses 8% activation; live c20 still uses 15%.
- At +10%, entry 100, fastlab sweet floor is 102; live floor is absent.
- Fastlab's existing default `ramp` still returns 100 at +20%; live returns 102.
- `SWEET_NORM` declares stall parameters, but the vectorized ladder does not
  track time since the peak or implement that stall condition.

Calling `fastlab.play` steps the actual strategy class, so that particular route
does see the class changes. Calling the vectorized ladder is different. A report
must identify which route produced each number. “Tested in fastlab” is not
sufficient evidence of live parity.

**Required repair:** a shared causal exit transition function or explicit
path-by-path parity tests. A fixed-entry exit overlay must also be distinguished
from a complete account replay that can take new entries after an earlier exit.

Sources: `apex/fastlab.py:54`, `apex/fastlab.py:321`, `apex/fastlab.py:381`.

### P2 — The regime shadow duplicates already-admitted members

After the new pool activates, `shadow_members('regime', ...)` returns:

`c20_9y, t28_fill, t28_fwd, t28_fwd, t28_fill`.

It appends both normal members without removing those already in the live pool.
This does not by itself prove two simultaneous positions: the account state
machine still prevents that. It does create duplicate candidate rows and can
distort rejection/priority event counts and comparisons between live and shadow.

**Required repair:** enforce unique book/rule membership and deterministic tie
priority. Test both the pre-activation and post-activation pool shapes.

Source: `apex/engine/conductor.py:1071`; probe `shadow_regime_members`.

## 3. The advertised economics are not established

### The baseline is nine sessions, not a comparable 25-session replay

I reproduced **Rs 272,350.00 exactly** by summing the saved live Conductor's
capital changes over nine sessions, 9–20 November. That is the headline baseline
in document 70. The c20_9y/t28 component books are not all present in the earlier
saved paper records. The claimed candidate has 14 green days out of 16, while
the baseline's 55.6% is five out of nine.

A longer candidate history can be useful, but it cannot be placed against the
nine-session baseline as an unqualified same-period “+204.2% improvement.” A
25-session full-tape rerun of both frozen versions could resolve this. I did not
find a source-linked script, daily ledger and frozen configuration reproducing
the claimed Rs 828,584.25 in the repository or the linked report directory.
That directory contains the report and its metadata, not the claimed research
programs and individual agent outputs. This is an evidence limitation, not a
claim about whether other undisclosed artifacts exist.

The table also mixes +Rs 11,277.50 and +Rs 48,454.25 for 20 November without
identifying the exact configurations. A production version should have one
deterministic result on a specified tape and execution model.

### Independent ablation: favorable, but narrower than the claim

I applied the promoted pool to saved source trades, with routing alone and with
both new vetoes. The comparison uses 11 days with all three source books present
(5–20 November), and a matched nine-day subset. It does **not** regenerate source
trades under the changed trailing code, account for lapsed unfilled orders, or
prove actual order-book executability. Quote repricing is before actual fees.

| Sample / pricing | Routing alone | Routing plus vetoes |
|---|---:|---:|
| 11 complete-source days, recorded LTP | Rs 626,606.50 | Rs 656,243.25 |
| Same 11 days, recorded ask/bid | Rs 580,255.00 | Rs 637,773.50 |
| Matched nine days, recorded ask/bid | Rs 555,685.00 | Rs 613,203.50 |
| 20 November, recorded ask/bid | Rs 42,422.25 | Rs 29,487.25 |

All figures are sums of daily P&L with daily capital reset. On 20 November,
routing alone takes 19 trades; the veto version takes nine. The gates improve
the aggregate but reduce this day's profit by Rs 12,935 and halve its trade
count. That is a real trade-off to assess against the owner's desire for more
productive activity. It is not evidence that all filtering is wrong.

The LTP routing-only calculation reproduces **Rs 48,454.25** for 20 November.
It does not reproduce the entire advertised production result. These favorable
numbers support continuing the experiment; they cannot validate unseen source
exit changes, net costs, or future performance.

### “Net”, guaranteed scratches and drawdown claims are misleading

The production paper engine still takes ordinary entries from `opt['ltp']` and
adds `(exit-entry) * qty` to capital without a brokerage/tax deduction. Its
ordinary sale path also uses LTP. Recording bid and ask alongside trades does
not convert that account into an executable-price, net-cost ledger.

A floor at 102 on entry 100 is a trigger, not a guaranteed sale price. A later
fresh quote can be 99 or 90 after a fast move or feed gap. Actual costs also vary
with premium, quantity and broker plan. If entry is already priced at ask and
exit at bid, the spread is already represented and must not be deducted twice.

The supporting report conflates STT on selling an option with exercise taxation.
NSE's current table specifies **0.15% of option premium on an option sale from
1 April 2026**; exercise has a separate taxable-value basis. Its generic
0.125%-of-intrinsic sale calculation is not the applicable sale model.
[NSE official STT table](https://www.nseindia.in/static/products-services/equity-derivatives-securities-transaction-tax).

The report then moves between friction per lot and Rs 100 per trade without
reconciling actual all-in quantities. Neither that arithmetic nor a 2% trigger
establishes positive net scratches.

Its maximum drawdown rises from Rs 41,171 to Rs 69,121. Calling the latter small
because it is below 10% of cumulative profits uses the wrong safety reference.
Rs 69,121 is 69.1% of the stipulated daily starting capital; this is not an
assertion that its correctly calculated intraday drawdown percentage is 69.1%.
That requires the timestamped equity curve and actual peak denominator.

Daily accounting resets and intraday square-off also do not eliminate cumulative
economic loss or ruin risk. All-in sizing remains the owner's explicit choice;
the review does not propose changing it. That choice still needs truthful risk
reporting.

## 4. The supporting quantitative narrative contains concrete contradictions

### Every named expiry-robustness date is wrong for these contracts

Agent 18's rebuttal to best-day concentration names four “weekly expiries”:

| Claimed expiry session | Tape's nearest option expiry |
|---|---|
| 23 October | 27 October |
| 30 October | 3 November |
| 6 November | 9 November |
| 13 November | 17 November |

None is a 0-DTE session in the recorded data. Therefore that purported
four-expiry distribution cannot validate the specific expiry strategy. This is
stronger than a small-sample objection: the claimed categories are wrong.

The accompanying European-open explanation is also unsupported. London's cash
session opens at 08:00 local; that is 13:30 IST in November, not the claimed
11:30–12:30 window. Other markets and futures trade at other times, so this does
not prove that no international influence exists. It does refute the stated
cash-open justification without a more precise venue/time analysis.
[London Stock Exchange hours](https://www.londonstockexchange.com/en/resources/faqs/personal-investing?accordionId=0-87cc6e10-b537-4fc8-9f19-7d5994ce1e52).

### Other claims need correction or original evidence

- **OI protection:** the supporting report recommends/credits expiry OI-wall
  protection. Existing c20_9y's `oi_wall` branch explicitly runs only when
  `not D.dte0`. The new master excludes that book on normal days, so this
  existing OI-wall veto is not providing the advertised protection in its
  admitted expiry trades. This is a pre-existing strategy restriction, not a
  new accidental removal; the new claim is what is wrong.
- **OU probabilities:** the claimed 240 ±45 second half-life, 82% snapback and
  <18% continuation rates lack the fitted model, estimation sample, confidence
  procedure and forward calibration. `regime_ext_pct` is a within-session
  percentile; `vwap_stretch_share` is current displacement divided by the day's
  largest same-side displacement. Neither means 2.5 standard deviations. The
  implemented threshold is not a demonstrated translation of that OU model.
- **Momentum definition:** `mv300` and `bar1_body` are side-adjusted spot
  movements. The rolling one-minute body is not a completed exchange candle.
  The document writes them as forward/futures movements. This distinction
  matters when claiming a mathematically calibrated cutoff.
- **Synthetic parity:** the report writes synthetic futures as `F + C - P`.
  The strike, not a second copy of the futures price, belongs in the parity
  reconstruction (with discounting as appropriate). The existing fastlab code
  correctly uses `K + C - P` as its approximation; this is a narrative error,
  not a newly found parity-engine defect.
- **Gamma explanation:** expiry can materially change option behavior. It does
  not imply that every 30-point move produces 150–300% returns, or that theta
  stays constant as time changes. Strike, premium, IV and moneyness matter.
- **Duo P&L:** the report's Rs 339,280.50 combined normal result is exactly
  Rs 214,535.75 + Rs 124,744.75, its two component results. That equality does
  not prove double-counting, but requires a merged one-position ledger. Adding
  two independent all-in accounts is not a valid one-account backtest. Few
  same-minute triggers would not eliminate overlapping holding periods.
- **Expiry trailing:** `MID_KEEP=.20` retains 20% of the gain below the higher
  threshold; it is not a 20% giveback margin. A `GB_ARM=.60` arms a giveback
  rule; it does not place a +60% take-profit order. These are different exits.
- **Statistical confidence:** profit factor 2, more trades and agreement among
  named agents do not establish significance. Correlated trades from the same
  sessions are not independent market experiments. An annualized Sharpe from
  a short selected sample needs uncertainty and a specified return series.

I cannot verify the claimed 20 independent research executions from the linked
artifacts. More importantly, even 20 genuine executions would not substitute
for correct data, disjoint evaluation and reproducible ledgers.

## 5. Does this address the owner's original requirements?

**More entries:** potentially yes. The selected normal books have materially
more opportunities than the c20-only account. But the newly hard-coded vetoes
also remove many entries. Measure net opportunity contribution and inactivity
reasons rather than assuming “more books” means more useful trades.

**Better exits:** not yet as documented. Most of the claimed normal protection
is absent from the selected books. The earlier 5% protection experiment also
showed why lower activation alone can damage profitable runners. The correct
comparison includes winners cut short, subsequent entries made possible,
spread/fees, and tail losses—not only today's givebacks.

**More independent entry styles:** only partly. t28_fwd uses the existing
strategy with a parity-forward input; its config does not turn it into a new
independent runaway-trend detector. The proposal still depends heavily on
related pullback/retest logic. It does not demonstrate a fresh continuation,
failed-break reversal or cross-index lead/lag entry family.

**Use of heavyweight/sister-index data:** the new routing and two vetoes do not
implement a new cross-asset decision model. Existing source features still
exist, but the supporting mathematical narrative should not be mistaken for
new production use of all the collected data.

**Clear explanation in the UI:** document 70 contains no verified UI work that
explains the new per-session pool, veto state or actual source exit package.
The visible commentary must identify the selected family, current blocking
condition, actual activation/floor and whether a sale is pending. A generic
“regime master” label would conceal the very implementation gaps found here.

## 6. A constructive repair and verification plan

1. **Separate implementation facts from performance claims.** Correct document
   70's descriptions and link each result to its exact code/configuration and
   daily ledger. An `approved` row records a decision; it does not establish
   profitability. Leave account selection and deployment decisions to the owner.
2. **Specify the actual implementation.** Record source names, tie order, expiry
   routing, both vetoes and a separately versioned exit policy. Keep the prior
   control implementation intact. Make the live and offline policy identical.
3. **Repair exit wiring and state.** Decide explicitly which t28 positions get
   the new floor; preserve mandatory exits; implement a monotonic floor and
   defined freshness semantics. Verify re-entry and freed-capital behavior.
4. **Run a small, predeclared ablation.** Compare the frozen old account,
   routing alone, each veto individually, both vetoes, and the separately tested
   exit package. Keep initial discovery results labelled as such. Do not sweep
   many thresholds on the same data and call the winner validated.
5. **Use matched days and actual accounting.** Re-run both versions on the same
   usable tapes, with a verified source-exit implementation. Publish every
   day's trade ledger, eligible session type, initial capital, costs, equity
   curve, missing data and source/config hashes. Separate LTP, bid/ask and
   broker-net results.
6. **Judge the objective the owner actually set.** Report paired daily P&L,
   worst day, within-day drawdown, losing streak, turnover, exposure minutes,
   peak-to-realized giveback, useful extra entries and missed opportunities.
   Remove the best day and assess expiry and normal sessions separately.
7. **Report new observations separately from development data.** Keep dated
   results from subsequent sessions distinct from reused historical samples.
   Show uncertainty and session-specific results as evidence accumulates.
   Reused historical data and agent consensus cannot establish unseen
   performance. This is an evaluation method, not an instruction to wait a
   specified number of sessions, move anything to shadow, or change deployment.

The useful contribution is the routing experiment. The unsupported leap is
presenting it as a fully implemented, cost-guaranteed, statistically established
master system. Correcting the implementation and its supporting evidence will
give the owner a sounder basis for decisions about the system.

## Reproduction

```powershell
py -3.13 -m research.audits.doc70_teardown
```

Audit artifacts: `data/research/doc70_teardown/probes.json` and
`doc70_teardown.log`. Advertised test rerun: `doc70_claimed_suite.log`, **145
passed in 65.73 seconds**. These are the advertised selected modules, not the
entire repository suite. Direct probes expose defects those tests do not cover.

Production source was inspected, not repaired, during this teardown. The
separate audit script/document are the changes produced by this review.
