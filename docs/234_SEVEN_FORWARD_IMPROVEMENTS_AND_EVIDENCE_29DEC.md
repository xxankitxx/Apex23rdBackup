# 234 · Seven forward tests for missed trades, premiums and exits

29 December 2026 IST · Desktop base `6769ee83aa50e77064617dc89036b2a0f89df501` · Local working tree

## What changes at the next normal launch

The live pair keeps Pullback first and Opening range second. The eight existing observer books keep their own capital, entry rules and exits. The new analyses run in the existing detached Node observer and the after-close Python review. No changes to all-in sizing, source priority, order routing, the engine, gateway polling, feed, trade windows or the Round 1 trading rules. No historical replay, live market connection, promotion, deployment or GitHub push was performed for this work.

**What has been demonstrated** is that the code identifies controlled opportunities, tests full-size quotes arriving after decisions, distinguishes missed opportunities from fills, and reconciles recorded outcomes. **Market profitability is still an open question.** The screen and research estimates have no authority to issue orders. The new diagnostics do not create additional spendable accounts. Execution comparisons attach to each of the eight observer books, not the conductor’s actual trades.

* During the session, look under **S/R → When the pair is quiet** for Opportunity watch, Last 60-second forecast and Later full-size bids. Verify the current date and the observer status. The counters are session observations, possibly overlapping. A stale, closed or incomplete observation must not be treated as current.
* After the close, open **Progress → Evidence → Measurement checks**. The two new sections are **Missed moves, full-size bids and profit protection** and **Signal regimes and probability accuracy**. The per-book rupee differences cover matched alternatives. Missed control results are shown separately.
* Inspect `data/evidence/opportunity-YYYY-MM-DD.jsonl`, `data/evidence/current.json` under `opportunity`, and `data/conductor/evolution/reviews/YYYY-MM-DD.json` under `evidence.opportunity_study` and `evidence.calibration234`. The daily record is sealed by the existing after-close workflow. Earlier sealed days are left intact. No independent recurring job was installed.

## 1. Discover opportunities while flat

The prior premium studies started with a break of the preceding minute. The observer now also tests reversals that occur **inside** that range and a second pattern described in section 3. It still records qualifying breakouts for comparison. These studies respect the published buying window and live account priority. A pending probe is canceled when the pair takes priority. A later overlap is flagged and excluded from the forecast error comparison.

A range turn must follow a move into an extreme at least 5 futures points and at least 35% of the minute's range away from the starting observation. The extreme must be 10–30 seconds old. Test a 25–75% retracement inside the preceding range. The selected ATM bid must clear its old ask, the other premium's ask must fall below its old bid, and both must show volume changes. Current, identified flow and recent activity must support the selected leg. The contracts must match the earlier strike and side. The thresholds are experimental choices, not claims of optimality.

A contract gets one new opportunity per 60 seconds. A turn and a covering clue on the same publication do not receive two fills. Opposing evidence can invalidate the observation. Concurrent opportunities remain separate probes. For each, look for a newer quote **and** depth within five seconds of the signal. Require a full all-in purchase including the fee. Freeze contract, entry clock and quantity, then look for the first full-size sale bid strictly after 60 and 180 seconds from that purchase, with up to three seconds of grace. An interruption, insufficient depth or wrong contract cannot become a flat result. The 32-outstanding-probe bound records capacity issues explicitly. This is not a new trading time block.

## 2. Estimate premium expansion and test the forecast

`apex/static/forward234.js` uses up to ten disjoint 60-second changes in futures, IV and the same option's bid, ending before the most recent 30 seconds. At least four complete pairs and fresh signed Greeks are required. Until then the observer can still measure later prices. It leaves the forecast blank when it cannot establish the model inputs.

Let `M(x,v)` be the existing one-minute option repricing function using signed delta, gamma integrated up to its delta bound, the existing theta conversion and vega with IV change v. Let `d` be the mean of twice the most recent 30-second futures move and the latest 60-second move, capped in either direction by the median historical absolute one-minute move. For a completed block with futures change x, IV change v and same-strike bid change b, the modeled bid change is

```text
M(x − median(historical futures changes) + d, v) + 0.5 × (b − M(x, v))
```

Clamp IV at zero and the projected bid at zero. Use the initial **swept bid** as the base, subtract the actual later ask debit and both modeled fees, then compute the median net estimate. Separately calculate a flat-IV scenario and the approximate futures move needed for break-even at unchanged IV. A positive label requires both the median and flat-IV cases to be positive. The residual weight of 0.5 is a fixed hypothesis. The observed bid change uses top-of-book history. Future depth and volatility can change.

Python independently reconstructs the modeled scenarios from the frozen block data and compares them with the later sellable bid. It measures absolute error against a simple unchanged-bid forecast. It counts false positives and profitable candidates the model would reject. Rolling comparison considers up to 20 compatible complete records and excludes interruptions, late reviews, missing horizons, changed builds and settings. A partial day can still provide clearly identified descriptive outcomes. This is a scenario study, separate from the probability model in section 6.

## 3. Test for possible seller covering

`apex/static/discovery234.js` checks for directional futures and premium stress **before** an earlier chain receipt. It then requires falling same-strike, same-expiry OI at a later distinct receipt, followed by newer premium, futures, bid depth, traded volume and flow confirmation. Duplicate polls, a moved ATM during confirmation, excessive receipt skew, stale chain data, inconsistent quotes and unsupported directional flow are guarded. The chain timestamp is the file receipt clock. Falling OI cannot reveal who closed a position or whether a writer panicked. The display says **possible covering**.

## 4. Learn how the books behave by market regime

The after-close reader uses the regime recorded at the signal. A fill can have a different regime. Reconciled source paths are passed in memory once and removed before persistence. Group outcomes by funded account, source and trigger regime. Report trades, wins, losses, net per trade, losing dates and the range of means obtained by omitting one date at a time. The comparison asks whether weighting earlier same-regime closes twice as heavily as other regimes reduces later absolute error over a simple source mean. It measures each date separately first. No regime selects a book automatically.

This study covers the live and funded comparison ledgers carrying a verifiable trigger regime. The eight observer journals feed the execution experiments separately. They do not inherit the conductor's regime. Existing Round 1 visibility restrictions stay in place. A read-only check of 29 December's seven account ledgers found three regime changes between trigger and fill among 32 closes. Estimated legs, missing regime evidence and ledger gaps prevented a clean accuracy conclusion. No prior date was re-scored as a new live session.

## 5. Protect net profit dynamically

On an independently verified all-in control entry in any of the eight books, track later full-position bid net after both charges. A peak must exceed the estimated spread and round-trip fees. Require a favorable underlying excursion followed by a reversal. Let r be the fraction of the best signed futures advance that has reversed, clipped to 0–1. Let flow be quality-weighted same-contract flow on a −100 to +100 scale. Prior noise is an exponentially weighted mean of absolute changes in sellable net, with weight 0.2 on the latest prior change.

```text
retain = 0.35 + 0.35 × r + 0.15 × max(0, −flow/100)
floor  = max(0, peak net × retain − 0.25 × prior noise)
```

Missing flow adds no boost. Verify the trigger bid independently, then require both quote and depth to advance before filling. The floor cannot guarantee the sale price. If no protection trigger occurs, a verified unchanged sale is counted as equal. A missing control or unverifiable fill is unknown. Compare the actual source sale and the alternative on the same original quantity. The dashboard counts prevented losses and sacrificed winners.

## 6. Calibrate the probability people actually see

The outcome is a positive net close after charges for the same trade. The score, probability of hitting a target first and in-trade estimates answer different questions. The nightly reader requires the fill-stage probability, source, contract, timestamps, quantity, full sweeps and ledger result to agree. The reference odds table must predate the session.

The model starts with the displayed source probability carrying the weight of ten observations. It pools earlier other-regime results for that source toward this reference, then pools the matching regime toward that estimate using the same prior weight. All predictions for one date are frozen before any results of that date enter the counts. Up to 100 compatible records can supply history. Error is reported for the latest 20-date window using Brier score, probability bands, day-weighted differences and separate source totals. The next-session research percentage stays withheld below 25 verified trades across 15 dates for the same source and regime. The longer training window keeps that threshold attainable for sources trading just once per day. Live odds remain unchanged.

## 7. Test whether waiting buys the same opportunity more cheaply

The first comparison waits one second after a paper purchase and then accepts the first executable all-in ask for up to five seconds, including worse prices. The second fixes a cap halfway between the original swept ask and original top bid. It requires a genuinely marketable full-size ladder where even the last consumed level respects the cap and fee-adjusted unit price improves. No resting order is assumed filled. Both use the source's pre-purchase cash and recompute the maximum affordable whole lots. A different quantity is a consequence of price and fees, never fractional sizing.

Re-price sales for the entire new quantity on the original exit decision and later sale publication. This isolates entry execution while keeping the control exit clock fixed. It does not estimate an independent subsequent trading path. A missed alternative keeps the original outcome visible, including a missed winner. An unknown is never credited as a saving.

## Evidence and counterexamples

[Selected generated receipts and reconciled summaries](evidence234/paired.json) · [Raw timing measurements and account digests](evidence234/observer.json)

The two scenarios below were constructed with identical decision histories and different later prices. Values are rupees after the paper fee model. The reference purchase was 975 units at ₹102.25. Both alternative entries could buy 975 at ₹100.25 in these particular examples. The same marketable purchase satisfied both rules, so their improvements cannot be added.

| Generated path | Reference net | Adaptive sale | Difference | Delayed ask net | Price cap net |
|---|---:|---:|---:|---:|---:|
| Fades | −13,177.51 | +2,392.54 | +15,570.05 | −11,226.63 | −11,226.63 |
| Recovers | +23,801.34 | +2,392.54 | −21,408.80 | +25,752.22 | +25,752.22 |

The same previous inputs produced the same earlier sale in both cases. On the recovery, protection surrendered more than it saved in the fade. Cheaper entry saved ₹1,950.88 in each example and still lost money on the fade. A separate case rejected a cheaper average when one consumed level was above the limit. A control sold before the delayed ask is counted as missed. The tests do not establish how frequently any of these paths occurs.

A separate opportunity probe in those same generated paths paid ₹101.25 for 975 units. Its median one-minute forecast was +₹6,012.90, versus −₹524.53 for an unchanged bid. The later net was −₹9,282.68 in the fade and +₹22,830.53 in the recovery. The model's absolute errors were ₹15,295.58 and ₹16,817.63 respectively. The unchanged-bid errors were ₹8,758.15 and ₹23,355.06. This illustrates both a false positive and a useful prediction. The two hand-built cases cannot establish a forecast advantage.

### Processing cost and integrity

There is no new engine import, subscription, shared-memory writer, market process, browser poll or tick callback. The additional work uses published state in the detached observer. Additional computation and journal writes still consume shared CPU and disk. Book events are processed first. The optional output is omitted ahead of existing data under snapshot size pressure. Failed diagnostic writes disable this study without changing the trading accounts. A restart marks the diagnostic session partial and does not fabricate open probes. A terminal receipt prevents duplicate close rows.

The first concurrent comparison showed a slowdown in the worker with 150 rows, from 7.538 to 9.646 ms median. The final implementation shares the exact publication's validated option map with the premium lab when available. The table below gives a second comparison using the existing 96 MiB Node old-space limit, under variable background load. Timing changed substantially between batches. The difference is not a causal estimate of time saved by the optimization.

| Option rows | Version | Median ms | p95 ms | p99 ms | Max ms |
|---:|---|---:|---:|---:|---:|
| 8 | Base | 6.747 | 44.520 | 55.859 | 119.627 |
| 8 | Updated | 4.959 | 42.911 | 62.767 | 250.630 |
| 150 | Base | 7.611 | 43.010 | 70.249 | 245.786 |
| 150 | Updated | 4.723 | 29.740 | 64.640 | 152.999 |

Each width ran four batches in base, updated, updated, base order. Each batch consumed 1,201 generated publications with 250 ms timestamps, as fast as the harness allowed. That is 9,608 total publications across both versions, 4,804 on the updated version. Each batch excluded its first 480 calls from timing. There were 1,442 timed calls per width and version. All 301 whole-second checkpoints per batch and the eight account journals matched across versions. All measured publication gap and rejection counters were zero. The timing covers the detached handler and temporary disk, excluding input generation, verification and engine work. This test's first priced break preceded full forecasting warm-up. The longer generated forecast tests cover that path separately.

**The 8-row p99 and peak worsened.** One updated call exceeded the fixture's 250 ms nominal interval. This is why identical ledgers and zero fixture gaps cannot certify live engine latency, sustained queue behavior or exchange tick completeness. No live feed was used. During an actual session, compare engine cycle timing, recorder drop counts and packet errors separately from observer sequence gaps, rejected publications, starts, failures, missing quotes and incomplete journals. A healthy worker does not prove a complete exchange tape.

### Verification record

* Eight generated positive discovery cases passed through the production evidence calculator, including calls, puts and repeated within-second updates. 120 negative cases checked clocks, OI continuity, stale or contradictory rows and other disqualifiers.
* All eight account types were exercised in generated execution checks. Twelve end-to-end cases covered both sides of fades, recoveries, turns, potential covering, interruptions and restarts. Tests use private files. They do not run historical sessions.
* The final independent attribution suite passed 25 tests, including 15 deliberately invalid or absent evidence cases. It checks later purchase and sale clocks, quantity, charges, unaltered control receipts, alternate net results, forecasts, overnight isolation and the amounts in the report. It cannot independently reconstruct an entire market ladder from a summary receipt.
* The selected regression run passed 403 tests and 24 subtests. The focused run after the final training horizon and ledger checks passed 131 tests and 24 subtests. These counts overlap. Initial integration tests run before the new reader existed failed and were rerun successfully once it was present.
* Offline Chrome passed 85 observer-panel states at 320, 390, 1050, 1051 and 1440 pixels. The separate Progress browser run used the saved 29 December dashboard with generated metrics added in memory. It passed six views at eleven widths from 320 to 1920 pixels. Its first invocation lacked the required fixture path. The successful run specified the snapshot explicitly.
* The installed launcher passed its offline check. The protected path comparison passed, including 72 all-in sizing boundaries. No credential validation, market login, regular trading run or real-money order was attempted.

## Reproduce without replay

Use local Python 3.13, Node and Playwright. For Chrome set `UI_CHROME` to the browser executable and make Playwright resolvable via `NODE_PATH` if needed. The archived Progress smoke test requires the local saved dashboard. A fresh installation without the snapshot cannot reproduce that archived check.

```powershell
.\.venv\Scripts\python.exe -B run_apex.py check
py -3.13 -B research/audits/boundary229.py 6769ee83
node tests/discovery234.cjs
node tests/execution234.cjs --cost
node tests/forward234.cjs
node tests/forward_view234.cjs
node --max-old-space-size=96 research/audits/observer_compare234.cjs
node research/audits/observer_compare234.cjs --forecast
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_calibration234.py `
  tests/test_opportunity234.py `
  tests/test_eight_observer233.py `
  tests/test_premium232.py `
  tests/test_evolution_223.py `
  tests/test_evolution_accounts_223.py `
  tests/test_evolution_evidence_223.py
$env:EV_SNAPSHOT=(Resolve-Path data/conductor/evolution/latest.json).Path
$env:UI_BROWSER_EVO='1'
$env:EV_FORWARD_TEST='1'
node tests/evolution_223.cjs
```

The broader selected suite was invoked separately.

```powershell
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_evolution_223.py `
  tests/test_evolution_accounts_223.py `
  tests/test_evolution_evidence_223.py `
  tests/test_session_evidence_168.py `
  tests/test_integration226.py `
  tests/test_sr_compare230.py `
  tests/test_sr_pair230.py `
  tests/test_sr_level_books_29dec.py `
  tests/test_install.py `
  tests/test_ops169.py `
  tests/test_review229.py `
  tests/test_audio.py `
  tests/test_dayrange_29dec.py `
  tests/test_premium232.py `
  tests/test_plan19.py::test_d115_signal_recorded_on_the_trade_and_in_the_learning_record `
  tests/test_summit_engine_16dec.py::test_engine_accounts_decide_a_real_trigger_each_by_its_own_rules `
  tests/test_xswitch_15nov.py::test_offline_account_pools_the_shadow_books_like_the_engine `
  tests/test_fast_quotes233.py `
  tests/test_eight_observer233.py `
  tests/test174_prices.py `
  tests/test172_continuity.py `
  tests/test_page_scripts.py `
  tests/test_page_25dec.py `
  tests/test_page188.py `
  tests/test_ui_layout.py `
  tests/test_live_card_25dec.py `
  tests/test_calibration234.py
```

## Code map and audit questions

| Concern | Where to inspect |
|---|---|
| Flat opportunities, OI clocks and conflict resolution | `apex/static/discovery234.js`, `tests/discovery234.cjs` |
| Forecast blocks, sign, full-lot marks, overlap and interruptions | `apex/static/forward234.js`, `apex/static/premium-lab.js`, `tests/forward234.cjs` |
| Exit protection and price cap | `apex/static/execution234.js`, `apex/static/insight-research.js`, `tests/execution234.cjs` |
| Journal recovery, optional payload and preflight | `apex/session_evidence.cjs`, `run_apex.py` |
| Accounting and delayed outcomes | `apex/conductor/opportunity234.py`, `tests/test_opportunity234.py` |
| Trigger regime and probability evaluation | `apex/conductor/calibration234.py`, `evolution_accounts.py`, `evolution.py`, `evolution_evidence.py`, `tests/test_calibration234.py` |
| Observer and nightly presentation | `apex/static/session-panel.js`, `sr-paper-view.js`, `sr-paper.css`, `evolution.js`, `tests/forward_view234.cjs`, `tests/evolution_223.cjs` |

The critical questions are whether opportunities survive a delayed full-size ask, whether the forecast beats an unchanged bid on unseen dates, whether coverage exclusions systematically hide difficult markets, whether the price cap misses disproportionate winners, and whether protected gains outweigh sacrificed recoveries. Consider account exposure, overlap and trade displacement before interpreting any comparison as potential incremental profit. No automated promotion or parameter adjustment follows from this report.
