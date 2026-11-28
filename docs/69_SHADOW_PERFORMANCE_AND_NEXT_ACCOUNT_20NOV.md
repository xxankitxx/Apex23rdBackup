# 20 November: losses, shadow evidence, and the next account experiment

## Decision and scope

The active Conductor has not established a profitable normal-session edge. The
previous completion work fixed execution, validation and research plumbing; it
did not establish that edge. Today's loss is not explained away by those fixes.

Owner instruction: **preserve all-in sizing; improve entries and exits only**.
That constraint is preserved. The active champion remains `conductor`. The
changes from this review are an independent normal-session shadow account,
quote-priced nightly comparisons, and reproducible experiments. They are not a
claim that the next active trade will be profitable.

## 1. What happened today

On 20 November the account ended at **Rs 68,452.25** from Rs 100,000: a
**Rs 31,547.75 loss**, four losing trades. Its recorded trades were:

| Entry | Owner / contract | Holding time | Return | Best observed bid gain |
|---|---|---:|---:|---:|
| 10:47:22 | c20_9y / 25500 CE | 12.0 min | -7.40% | about +10.8% |
| 11:16:26 | c20_9s / 25550 PE | 6.7 min | -14.13% | about +2.3% |
| 13:59:40 | c20_9y / 25700 CE | 32.7 min | -5.40% | about +14.7% |
| 14:42:40 | c20_9y / 25800 PE | 9.7 min | -10.72% | about +8.2% |

Three trades first made material gains and then lost. The normal-day exit ladder
has a 15% premium stop, a forward-price trail and a long maximum holding time;
its initial profit-floor activation is +15%. A gain below that threshold is not
protected by that floor. The 15-minute stall variant also does not solve every
giveback: it applies only to trades whose peak and current return satisfy its
specific small-movement conditions. It is not a universal 15-minute timeout.

The first trade's saved attribution was dominated by adverse delta movement
(about -9.16 premium points), compared with approximately -0.62 theta points.
Calling today's result simply “time decay” would misdiagnose it. Entry timing,
direction and giveback matter. Recorded peaks diagnose missed protection; they
are not prices a causal exit can assume it captured.

The fallback `c20_9s` contributed another losing entry. Removing every fallback
because of today would also be unjustified: on 11 November the Conductor gained
7.44% while `c20_9y` alone lost 5.17%.

## 2. Comparable shadow results

Each session starts with Rs 100,000. The figures below are **sums of daily return
percentages**, not cross-session compounded returns. Ask/bid repricing retains
recorded entry/exit times and resizes whole lots using available capital. It is
not an order-book execution replay or a net brokerage statement.

### Recent normal sessions: 18, 19 and 20 November

| Account | Trades | Gross sum | Ask/bid sum | With extra 0.50% round-trip premium friction |
|---|---:|---:|---:|---:|
| Active Conductor | 11 | -38.55 | -39.22 | -42.72 |
| conductor_f3 | 45 | +43.52 | +30.00 | +7.85 |
| Forecast exit twin, fx_c20_9y | 13 | +6.88 | +5.20 | -0.44 |
| Rent-trail priority, conductor_rt | 13 | -9.89 | -11.10 | -15.40 |
| Previously proposed candidate pool | 16 | -17.48 | -17.26 | -25.31 |
| New breakout strategy, ch_break | 9 | -26.30 | -27.69 | -29.41 |

Today alone `conductor_f3` showed +4.01% gross but approximately **+0.13% at
recorded ask/bid**, before actual fees. The forecast-exit twin's +0.68% gross
became approximately **-0.57%**. These are material differences, not rounding.

`f3` adds `t28_fill` behind the VWAP-side rule R-022 and a bench check while
preserving the main family's takeover privilege. It beat the active account on
each of its four recorded sessions, including at recorded ask/bid. Nevertheless:

- Those are four sessions, one being the exceptional 17 November expiry.
- Removing the best of its three normal sessions leaves a negative gross sum.
- The earlier six-session sealed test found its addition worse by 24.4 summed
  daily percentage points at ask/bid. That test used the proposed pool, so it is
  a different configuration, but its failure must not disappear from the record.

The `ch_break` implementation can be operationally correct and unprofitable.
Its nine forward trades over these three sessions had one winner. More complex
entry mathematics has not, by itself, delivered better returns.

### All seven recorded normal sessions in this review

Dates: 11, 12, 13, 16, 18, 19 and 20 November.

| Book | Trades | Ask/bid sum | Extra-friction sum |
|---|---:|---:|---:|
| Active Conductor | 22 | -71.36 | -80.08 |
| c20_9y alone | 20 | -73.16 | -80.91 |
| Forecast-exit twin | 24 | -23.99 | -34.73 |
| t28_fill | 84 | +151.43 | +111.98 |
| t28_fwd | 27 | +104.27 | +88.54 |
| apex_edge | 15 | +87.40 | +80.21 |

This is the strongest practical finding: useful entry/exit alternatives already
exist outside the champion family. `t28_fill` was positive on six of these seven
days after quote repricing, not seven: 19 November's gross gain became a loss.
`t28_fwd` also had six positive quote-priced days. `apex_edge` has fewer trades
and a substantial share of its gain on today, so it is not the first replacement
candidate from this review.

These books were selected by inspecting a broad shadow population. Their records
are promising observations, not independent proof of a winning strategy. Entry
quote age is not independently certified by the trade ledger. Exit quote ages,
missing quotes, crossed quotes and overlapping records are checked by the new
reporting code. A fresh-looking LTP must not substitute for a missing ask/bid.

## 3. Concrete entry/account change: conductor_nd

Implemented a new **shadow**, `conductor_nd`, using `normal_duo` policy:

1. Normal sessions only, determined from the actual contract expiry. Unknown,
   expired and same-day expiry contracts are refused.
2. Existing `t28_fwd` and `t28_fill` signals and exits; no new fitted indicator.
3. First eligible trigger while flat wins. A simultaneous tie uses `t28_fwd`
   first. There is no retrospective selection of whichever trade later won.
4. One all-in whole-lot position. The original source owns its exit.
5. Both members have equal tier. A new champion-family signal cannot force a
   takeover; neither member forcibly replaces the other's held position.
6. Existing account-level eligibility and operational protections remain in
   force. This account does not inherit unrelated live-pool research guards.
7. Observation starts after 20 November. Historical runs do not fabricate a
   forward record for the newly registered account. It does not trade expiry
   sessions and is not a proposed replacement for the expiry strategy.

The hypothesis is specific: **normal-session capital may be used more
productively by the two existing entry families and their shorter exits than by
waiting for the c20 family and surrendering ownership to it**. This tests a
capital-allocation decision while preserving all-in sizing.

### Exploratory combined-account result

Using the shared account simulator on actual recorded component triggers and
fills, with ask entry and bid exit, without forced takeovers:

| Date | Trades | Ask/bid daily return | Extra-friction daily return |
|---|---:|---:|---:|
| 11 Nov | 11 | +4.027% | -2.004% |
| 12 Nov | 6 | +14.118% | +11.422% |
| 13 Nov | 7 | +21.707% | +18.335% |
| 16 Nov | 10 | +83.340% | +77.610% |
| 18 Nov | 12 | +9.458% | +4.562% |
| 19 Nov | 18 | +11.001% | +0.777% |
| 20 Nov | 19 | +42.422% | +29.918% |

This is **83 simulated account trades**, selected exploratory evidence, not
83 new forward trades. The simulator cannot reconstruct lapsed source orders
from completed-trade records. Actual engine operation must therefore establish
parity and forward results. The large historical result must not be advertised
as money this account actually earned.

No grid of membership, order, stop or target variants was searched for this
account. It is still selected using the observed component results, and must be
treated accordingly. Existing `conductor_f3` remains the useful comparator for
the alternative of keeping the champion's priority and takeover behavior.

## 4. Exit experiment: smaller-gain protection

Implemented and tested research-only `c20_9y_pr5`: normal sessions, arm at a
5% smoothed bid gain, preserve 60% of that gain, using the existing 20-second
smoothing convention. The 5% activation comes from the existing forecast-exit
barrier. Original exits take precedence; expiry behavior is unchanged. Invalid,
crossed or stale quotes cannot arm or trigger it. Repeated timestamps cannot
simulate persistence. A feed gap resets smoothing while retaining the observed
peak, so a resumed loss is not hidden by old averages.

The comparison steps the actual strategy classes and uses next-second ask/bid
fills. Raw recorded quote ages replace fastlab's synthetic age values for this
experiment. Fastlab lacks the live OI-wall veto and other engine details, so this
is a paired strategy research replay, not a reconstruction of today's Conductor.

The completed results reject the simplistic assumption that earlier profit
protection always helps: 21 October improves, but 22, 23, 26, 28 and 29 October
lose substantial profitable-runner returns. The candidate is **not registered in the
live book list**. A better-looking result on today cannot override the broader
comparison. The forecast-exit twin is already collecting forward evidence for
conditional exits, and is more informative than promising a universal tight stop.

## 5. Reporting changes that prevent another misleading selection

The nightly standard now includes `recorded_quote_comparison` for every book
against the Conductor on common available days. It reports day-level quote
returns, extra-friction sensitivity, coverage, worst day, best-day removal and
the number of better days. It never fills missing book history with zero or
missing quotes with LTP. Open positions, adjustments requiring reconciliation,
invalid times, crossed quotes and stale recorded exit quotes cannot be presented
as complete repriced days. Missing entry quote-age certification is explicit.

This section is an **unfiltered diagnostic**. The existing quarantine-aware
frozen-rule promotion tests remain separate and unchanged. A positive diagnostic
sum is not a promotion decision. Configured lot size is used; a historical lot
revision requires explicit handling rather than silently applying today's size.

## 6. What should determine the next promotion

Freeze the two-member account as written. Judge it against the champion,
`conductor_f3`, and its component books on the same normal sessions. Do not
retune it each evening or count this retrospective sample as an unseen test.

For the next review, require at least ten completed eligible normal sessions and
30 distinct account entries, complete source/account fill reconciliation, and
the repository's existing promotion standard. These are a minimum observation
window, not statistical proof. Also require:

- Positive quote-priced aggregate after an explicit transaction-cost model,
  with the 0.50% sensitivity reported separately rather than called actual fees.
- Improvement over the champion on paired sessions, and a positive result
  after excluding the best session. Report worst session and within-session
  drawdown, not just terminal capital.
- Confirmation that extra trades add returns after costs. More trades alone
  are not a success measure.
- Reconciliation of blocked, occupied and lapsed triggers. Do not infer that
  every profitable standalone trade was simultaneously executable in one account.
- Explicit loss attribution: never gained; gave back a gain; adverse direction;
  IV move; execution/spread. Keep source ownership and exit reason attached.

If the new account fails, record the failure without shifting its thresholds.
If it passes, assess a **normal-session** champion change; do not transfer its
normal-day findings to expiry sessions. All-in sizing remains the owner's choice.

The reason for this discipline is concrete: repeated selection from many
backtests increases false discoveries. Bailey et al., *The Probability of
Backtest Overfitting*, discuss this problem and methods for assessing it:
[primary paper](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).
Our small selected sample does not support a reliable numerical overfitting
probability; no such estimate is claimed here.

## 7. Reproduction and artifacts

Run from the repository with the installed Python 3.13 environment:

```powershell
py -3.13 -m research.audits.shadow_review_20nov
py -3.13 -m research.audits.normal_duo_20nov
py -3.13 -m research.audits.profit_retention_20nov
py -3.13 -m research.conductor.standard_nightly 2026-11-20
```

Artifacts: `data/research/shadow_review_20nov/comparison.json` (including source
paper-file hashes), `normal_duo.json`, `profit_retention.json`, and
`data/conductor/standard/2026-11-20.json`. The selected experiments are labelled
as discovery evidence. Original paper records are not rewritten.

Code: `research/conductor/quote_comparison.py`,
`research/conductor/standard_nightly.py`, `apex/engine/conductor.py`,
`apex/conductor/account_sim.py`, `apex/config.py`, and the research-only
`apex/engine/council/c20_9y_pr5.py`.

## 8. Final experiment and verification results

The exit experiment covered **23 sessions, including 18 normal sessions**.
Normal-session summed daily returns fell from **+397.57 to +194.68 percentage
points**; with the extra cost stress they fell from **+363.14 to +161.65**.
The candidate increased normal-session trades from 62 to 69, improved eight
days, worsened eight and tied two. All five expiry-session outputs were identical.
There were no stale final exits in the experiment. Today's strategy replay loss
improved from -25.37% to -7.06%, but that does not rescue the broader failure.
**Disposition: reject promotion; retain the reproducible negative experiment.**

Targeted regression: **102 passed** across the new exit helper, quote repricing,
normal-duo admission/account lifecycle, existing Conductor, prior pool changes,
pending-takeover handling and previous completion tests. Log:
`review_20nov_tests.log`. This was a targeted suite, not a fresh run of every
repository test.

The independent configuration check returned no validation errors. Actual
`CHAMPION_OWNER` remains `conductor`, `PAPER_ONLY` remains true, and the active
pool remains c20_9y / c20_9s / c20_9v / c20_9x / c20_9t. The new shadow has
t28_fwd / t28_fill, both tier 1, with no inherited pool guards. Its startup
description explicitly identifies the experiment and expiry exclusion. The
configuration takes effect when the application next loads it; no running
trading process was restarted or real order submitted by this review.
