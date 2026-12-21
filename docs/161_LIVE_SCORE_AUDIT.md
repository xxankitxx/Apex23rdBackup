# 161 · What the LIVE score counts

**ApexOptions · 21 December 2026 · Advisory dashboard**

Open **LIVE → Market evidence → Where the points came from**. Read the selected or held option at the top. Each row gives the support, opposition, unavailable weight and net points for that option. **Entry review → Points at entry** uses the observations available before the trigger. A subsequent win or loss cannot revise the grade.

[Example from generated inputs](../output/design/Apex_Live_Score_Ledger.png) · [Previous AVWAP release](160_LIVE_AVWAP_SCORE.md) · [Nifty data sources](158_NIFTY50_AND_AVWAP_COVERAGE.md)

### What was restricted

| Factor | What the audit found | Revised contribution |
|---|---|---|
| AVWAP · 15 | The eight-option basket already participated. Opening and swing lines on the same chart could disagree without raising the conflict measure. | Keep the eight contracts, four ordered confirmations and futures. Show disagreement between distinct levels within each chart. Coincident lines use one tick identity. The net allocation is unchanged. |
| Nifty stocks · 20 | The full 50-name stream was supported but only the last minute scored. The other horizons were context. | One weight per constituent. Allocate 60% to the most recent minute, 25% to the preceding four minutes and 15% to the preceding ten. A move that happened once cannot appear in three cumulative returns. |
| Order flow · 30 | Only the selected option, its same-strike opposite and futures contributed. Losing the selected depth hid all three. | 12 points for the selected contract, 10.5 divided among the remaining members of the eight-option basket, 7.5 for futures. The target leaves the peer set. Valid peers stay visible when the target goes missing. The consolidated score still needs its own verified queue and bid quantity. |
| Open interest · 12 | Five strikes and a moving reference could make an identical market look different when inspecting a different contract. | Up to 21 strikes around the engine's spot or futures chain centre, including ATM and ten steps each way. Match by strike and expiry across two distinct accepted chain receipts. A new selection or a websocket refresh creates no new OI observation. |
| Price reactions · 15 | Only futures and a fully tested pair of barriers could contribute. | 9 points for Nifty futures and 0.75 for each of eight premiums. Split each allocation equally between tested support and resistance. A single tested side can contribute its own share. Separate histories survive a move in ATM only for continuing contracts. |
| Seller pressure · 8 | A narrow set of legs, a dependence on all legs being available and a reset on an ATM change could conceal usable readings. | Use up to ten fresh IV and vega readings across five strikes. Combine CE and PE into one volatility change per strike, then evaluate two symmetric distances, each capped at four points. Match exact contracts across a shift in ATM. |
| Consolidated LIVE | Most factors could report a net zero despite strong evidence on both sides. | Recover both directions inside every fixed allocation. Show them separately now and at entry, including when the final score is withheld. |

The eight-option basket is ATM, first ITM, second ITM and one OTM on **each** side. The IV model also uses the other side of each outer strike where available. These extra quotes help estimate IV at the same strike. They add no separate directional votes. An existing holding outside the basket can still use its own queue if published. Neither the peer group nor futures may stand in for the holding.

### What the numbers mean

- A card shows a signed reading on a −100 to +100 scale. Its points equal budget × covered fraction × reading / 100. A +100 stock reading after one minute from the complete 50-stock basket earns **12 of 20**, with 8 points still unknown. A 14-stock fallback covering 61.36% of index weight would earn at most **7.36** at that stage. The screen reports the actual matched count. The published weights are dated 25 November 2026, checked on 21 December. A cash fallback remains labelled and cannot be joined to a different price source to calculate a return.
- Each row preserves the smaller of its positive and negative contributions. For example, +9 and −3 yield +6 net and 12 gross. The two sides combined cannot exceed the covered allocation. Covered neutral points do not go into the missing column. Totals use unrounded values, so rounded cells can differ slightly from the displayed totals.
- For total support P, absolute opposition N and missing weight M, the balance is P − N, its sensitivity interval is (P − N) ± M and conflict is 2 × min(P,N) / (P + N) when the denominator is nonzero. The interval describes the unobserved budget. It has no statistical confidence interpretation.
- Keep the minimum of 75 covered points and a verified full-size bid on the selected option. The pre-entry estimate uses whole lots at the displayed ask and the current book capital. During a trade it uses the actual held quantity. The best bid is checked against fresh depth using the smaller published size. It gives no fill guarantee.
- A strong grade requires the full interval beyond +35 or −35, a completed chart sequence, agreement with that sequence and the larger side exceeding three times the sum of the smaller side and the missing points. At least 30 gross points with at least 50% conflict keeps the grade mixed. A withheld score can still show the observed balance.
- Raw price, OI and options data are economically related. The controls prevent duplicate votes, bound each budget and expose conflicts. They cannot make the six factors statistically independent. No extra points come from the conductor books, sister indices, other OI windows, illustrative option spreads or realised P&L. The weights and scales are design choices and have no measured win-rate interpretation.

### Calculation and data checks

1. **Breadth.** Signed constituent returns saturate at 0.10%, 0.20% and about 0.316% for the three disjoint segments. Use the same symbol, source generation, weight and tag at the segment endpoints. Earlier windows require the intervening endpoints. Cumulative index contribution, sectors and stock leaders remain visible for explanation.
2. **Queues.** Combine changes in displayed quantity imbalance and order-count imbalance in a 60/40 ratio. Require the bid and midpoint to follow the direction over about ten seconds. A price change on its own earns zero. The midpoint and bid confirm one response. Reject ambiguous identities, stale or crossed quotes and mismatching option depth prices. Queue changes cannot establish an execution, a genuine order, or the number of distinct traders.
3. **OI.** Net same-side changes across the matched band before dividing by the corresponding starting OI. A matched migration between two call strikes cancels. Calls and puts share one saturation scale. The calculation requires the centre and at least two additional strikes with valid starting and ending OI on both sides. Coverage scales with matched strikes out of 21 and diminishes for a receipt older than 90 seconds. Over 135 seconds, rejected chains, missing live timestamps and reversed timestamps withhold the comparison. OI cannot identify buyers, writers or multi-leg rolls.
4. **Support and resistance.** Fresh marks only. Each instrument maintains up to 48 zones, eight recent reactions per zone and 15 minutes of reaction history. A candidate must be approached from outside, touched and followed by a departure of at least 2.5 zone widths within 90 seconds. A new swing requires five consecutive closed 15-second buckets with at least ten sampled seconds each. Confirmation itself earns nothing. Nearby levels are merged. Only the nearest tested level on each side scores, with distance, age, reaction size, response speed and repeat visits affecting strength. The marks are sampled observations while this tab is open. This calculation never imports an AVWAP line, OI level or queue vote.
5. **Relative volatility.** Match prices, IV and positive vega about 60 seconds apart. Weight each estimate by inverse squared spread uncertainty, strip the common ATM change and allow for quote noise before measuring positive wing pressure. An absent side reduces quality. A missing symmetric pair leaves its distance unused. The iron-condor contrast is explanatory only. This is a proxy for relative pressure. It cannot observe an actual seller's inventory, hedge, fear or covering.
6. **Lifecycle.** A blackout, stale feed, disconnect, session switch or publication gap resets the applicable histories. Each trigger needs a matching flat observation at or before it, no more than 1.25 seconds earlier. The current tab keeps at most 32 entries under a new v3 session key so old scores cannot be silently reinterpreted. Reloading during a trade can restore an already captured v3 grade. A missing snapshot cannot be reconstructed from later data.

### Iterations and verification

- The first pass compared the engine's published fields with the formulas and the UI. It found four different universes being silently reduced, a breadth score that only used one horizon, and hidden opposing evidence. Earlier tests assumed a five-strike chain or credited full breadth from a one-minute observation. Revised tests assert the specified fractional budgets.
- A second pass changed one input at a time. It caught a second dependency on the selected quote. The panel now keeps peer evidence while withholding the full score. The tests cover an ATM move, round-to-even at a half strike, repeated and out-of-order chain receipts, aliases, reconnects, an unconfirmed pivot, a later retest and a held strike that leaves the published band.
- In browser testing the ledger initially overflowed at 320 pixels. The smaller layout now fits, and the tests check individual data cells. Entry splits remain frozen independently of the current display. When the selected leg is missing, the table distinguishes unavailable cells from observed zeros. The commentary separates chart evidence, other factors and the reason for the grade.
- The first overload trial showed that a busy browser could coincide with slower callbacks. The revised version shares one stock snapshot and one set of queue changes per publication, evaluates common OI and volatility evidence once per direction and defers writing unused candidates’ commentary until a trade matches. During flat bursts with the same display status, only redraws within 240 ms are combined. Every state publication still reaches the calculation and journal. A targeted browser case confirms that the last bid reaches the page even if the burst stops. Held trades, grade changes, explicit selections and pauses bypass that delay.
- Seven [synthetic JavaScript suites](../research/design157/live_scores.cjs) passed. Checks include 1,476 design comparisons, 3,640 stock evaluations, 2,500 price observations, each queue and IV leg, each of 21 strikes and 10,000 deterministic combinations of missing, positive and negative evidence. The latter assert that gross evidence cannot exceed coverage and that preserving internal conflict cannot inflate net points.
- **108 focused Python tests passed.** These exercise the observer, option swings, Side Watch, quote publication, feed handling, layout and live alignment. The [intercepted Chrome test](../research/design157/live_ui.cjs) compared 17 widths from 320 to 1,920 pixels. Position and account dimensions were preserved. The top bar differed by one pixel at 390, 821 and 900 pixels.

### Performance evidence

The production changes are confined to static browser assets. No new subscriptions, network requests, data fields, trade rules, sizing changes or work in the engine, broker callback or recorder. The engine publishes dashboard state every 0.5 s. The display cannot observe or score every individual exchange tick.

The [isolated stress harness](../research/design157/observer_check.py) generates numbered equity packets, calls the real callback and recorder with temporary data and dummy credentials, reads back the generated records in order and checks the table using a separate 10 Hz reader. The headless page receives generated market observations via an intercepted, separate fixture. The two streams share the computer, not a socket. The numbers measure contention and delivery in this setup. They do not time a full strategy loop.

In the first sequential trial all 800,000 generated packets arrived in order. With the observer running, the median callback across batches was 22.10 µs with an idle panel and 36.15 µs at 20 updates per second. This prompted the additional browser work and a second trial with the normal cadence included.

| Revised sequential trial, observer running | Idle page | Normal 2 Hz | Overload 20 Hz |
|---|---:|---:|---:|
| Packets verified per condition, including observer-off controls | 400,000 | 400,000 | 400,000 |
| Lost, reordered or malformed packets | 0 | 0 | 0 |
| Callback median, µs | 24.55 | 25.45 | 50.40 |
| Callback p99, µs | 88.40 | 101.70 | 211.20 |
| Reader wake delay p95, ms | 2.943 | 1.976 | 0.973 |
| Table read p95, µs | 2,121.6 | 1,265.2 | 2,393.4 |
| Reads still overlapping writes after retries | 2 / 64 | 2 / 71 | 13 / 141 |
| Synchronous browser call median / p95, ms | — | 2.0 / 2.8 | 2.0 / 4.9 |

The 20 Hz overload result remained slower. That phase also had much slower callback medians with the observer off (53.70 µs versus 25.60 µs during the 2 Hz phase). Sequential measurements cannot isolate thermal, scheduling or other host effects. Browser timings include fixture cloning and synchronous JS. Deferred rendering, layout, paint and network transit are excluded. All callback summaries use the median of the corresponding batch statistics. A reader can encounter an unstable row even when every packet was recorded.

### Alternating normal-cadence checks

The first attempt at alternating the page between idle and active periods tripped the stale-feed reset during a long idle interval. I discarded that comparison. The corrected fixture gives both conditions a fresh update between timed batches, verifies warm 50-name coverage and measures eight 50,000-packet batches per condition in the same processes. The observer stays on. The order was idle, active, active, idle, active, idle, idle, active, repeated twice. The controller also verifies separate 50,000-packet batches before and after the observer starts and stops.

After the first warmed run, I separated the chart tables from changing prices so a bid update can leave stable table nodes intact. Hidden tabs keep calculating and recording entry snapshots while skipping dashboard redraws. Tests check node reuse, a hidden-tab price change and the visible result on return.

| Metric | First warmed idle | First warmed 2 Hz | Final idle | Final 2 Hz |
|---|---:|---:|---:|---:|
| Generated packets verified during measurement | 400,000 | 400,000 | 400,000 | 400,000 |
| Lost, reordered or malformed | 0 | 0 | 0 | 0 |
| Median callback, µs | 26.90 | 28.00 | 26.75 | 27.85 |
| Callback p99, µs | 107.50 | 124.35 | 109.50 | 127.30 |
| Reader wake delay p95, ms | 2.761 | 2.974 | 2.653 | 2.441 |
| Table read p95, µs | 2,191.3 | 2,060.4 | 2,061.7 | 2,060.9 |
| Reads overlapping writes after retries | 8 / 147 | 4 / 173 | 0 / 148 | 3 / 166 |
| Timed dashboard updates | — | 56 | — | 54 |
| Browser median / p95, ms | — | 2.5 / 4.9 | — | 2.4 / 3.4 |

**Interpretation.** The final run recorded all 900,000 packets including the two control batches. Its median feed callback was 1.10 µs slower with the active panel and its p99 was 17.80 µs slower. Both warmed runs show a small absolute callback penalty relative to an idle page. The final table-read p95 was essentially unchanged. Three active reads still overlapped a write, which can leave a sample unusable. A successful recorder check does not mean that every intermediate state was available to the reader. The idle control is not a measurement of the previous dashboard version, so this cannot isolate the incremental effect of these edits. The architecture adds no code to the trading loop, but zero overhead on shared hardware remains unproved.

### Reproduction and scope

The JavaScript tests are in [research/design157](../research/design157). Run these from the repository root with Node and Python 3.13.

```powershell
foreach ($suite in 'stocks','levels','coverage','avwap','flows','model','scores') {
    node "research/design157/live_$suite.cjs"
    if ($LASTEXITCODE -ne 0) { throw "Failed $suite" }
}
py -3.13 -B -m pytest -p no:cacheprovider -q tests/test_breadth_observer.py tests/test_sidewatch_samples.py tests/test_sidewatch_16dec.py tests/test_avwap_5dec.py tests/test_burst_21dec.py tests/test_core.py::test_apply_packet_segments tests/test_core.py::test_previous_session_snapshot_does_not_freeze_the_quote tests/test_ui_layout.py tests/test_live_alignment.py tests/test_dashboard_evidence.py tests/test_option_swings.py
```

The browser checks also require Playwright, local Chrome, the isolated generated dashboard fixtures and a public symbol master. The optional final argument selects the interleaved load test. Without the archive argument the script runs the browser checks alone.

```powershell
$test=Join-Path $env:TEMP "apex-liveinsights-157"; $deps=Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies'; $env:NODE_PATH=Join-Path $deps 'node/node_modules'; $python=Join-Path $deps 'python/python.exe'; node research/design157/live_ui.cjs "$test" "$env:TEMP\apex158-data\MasterFull.zip" --alternate
```

- The implementation lives in [stock inputs](../apex/static/insight-stocks.js), [flow, OI and IV inputs](../apex/static/insight-flows.js), [price and AVWAP inputs](../apex/static/insight-levels.js), [grade and frozen entries](../apex/static/insight-model.js) and [browser rendering](../apex/static/insights.js).
- No market replay, broker login, order, live process restart, subscription change or strategy change was involved. The code takes effect on the next dashboard load. The tests establish arithmetic, coverage behaviour, UI operation and recorder integrity for these fixtures. They do not establish profitability, zero production latency or guaranteed delivery of future ticks.
