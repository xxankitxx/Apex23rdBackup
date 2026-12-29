# 239 · Eight-option latency and live trade updates

30 December 2026 IST · ApexOptions · Audit and local repairs

**Verdict.** The changes removed redundant work in the held observer and browser. In the normal-cadence eight-option test the held peak fell from 12.657 to 9.293 ms. In the alternating-load test it rose from 32.906 to 38.296 ms. The larger-message repeat and ten-row bursts also showed regressions. The latency problem remains open under load. The most significant actual session finding is a 1,601 ms held pause and an observer delivery delay of 1,756 ms nearby. See section 4.

The 40.905 and 71.968 ms values are maxima from **two different generated updates** in [Doc 238](238_150_OPTION_LATENCY_ROOT_CAUSE_AND_VERIFICATION_30DEC.md). Both measured the detached observer while the primary account was flat. The later maximum increased 31.063 ms (75.94%). It does not measure when an exchange tick reached the strategy or when the user saw a price. Those paths require separate checks.

## 1. What took 71.968 ms

I checked all four warmed series per build in [first order](evidence238/final1.json) and [reverse order](evidence238/final2.json), including 2,884 measurements per version at eight rows on the original fixture. Each measurement spans an anchor and a public-state line. The worker summary measures the state handler separately and rounds each stage to milliseconds.

| Evidence | Before Doc 238 | Doc 238 |
|---|---:|---:|
| Peak including the anchor | 40.905 | 71.968 |
| Generated index, sequence | 720, 1442 | 516, 1034 |
| Generated clock | 10:03:00 | 10:02:09 |
| Parse / inputs / calculations | 0 / 1 / 27 | 0 / 2 / 15 |
| Research sampling / detail / snapshot | 2 / 2 / 9 | **32** / 4 / **18** |
| Of the snapshot, encode / write / replace | 5 / 2 / 2 | 10 / 5 / 3 |
| Same input on the other three processes | 11.552, 11.178, 16.864 | 5.857, 5.521, 15.881 |
| Calls above 20 ms, by process | 0, 2, 1, 31 | 0, 0, 1, 14 |

At 720, the generated futures move first qualified for the 180-second expansion check. At 516 it was only 129 seconds old. [Account states](evidence239/points.json) independently check both builds. The primary trade was absent at both peaks. The latter pause happened during a regular full-second sample. Its three preceding lighter updates took 5.834, 5.082 and 9.938 ms. The following three took 6.011, 4.415 and 4.110. Their median of 5.458 ms ranked third slowest among 716 overlapping windows on that build. Fourteen of the fifteen calls above 20 ms were whole seconds.

The later peak spent about 30 ms more in the sampler and 9 ms more on the snapshot, while calculation took about 12 ms less. This locates the work and shows an unusually slow neighbourhood. The original archive lacks a thread trace or timed collection events for this call. It cannot divide the 32 ms into computation, allocation, scheduling and waits. A slower CPU, GC or file contention alone is an unproved explanation. The higher single maximum coexisted with fewer calls above 20 ms.

## 2. Code changes and guards

* [Research calculations](../apex/static/insight-research.js) project each recurring leg once per sample, by strike offset, side and bid/ask direction. Hedge lookup uses the original spread topology. The small ladders avoid repeated map, set and grouping allocations. Adjacent price changes and signed volume use compact arrays, preserving the same two-pass centred arithmetic, ordering, invalid intervals and minimum observations. No cross-publication quote reuse.
* [Evidence model](../apex/static/insight-model.js) returns only the held review to the detached sampler. Both of its consumers look up that review. The UI still receives the full list. Entry matching skips scans when there is no earlier candidate frame. Settlement, pinning, delayed closes and sale evidence run on the original list. Missing session storage in the worker no longer triggers exceptions during saves.
* [Worker](../apex/session_evidence.cjs) no longer keeps every prior closed trade in each historical holding frame. The stage mark, recorder and detail can share the same total only with the same state, reading and panel references. The scratch record clears in finally. Historic and unmatched vectors compute their own readings. Formatting of a held paragraph in an already written second waits until the worker knows it will publish. A same-second stage, changed position or paper event still gets its text. All scores, updates, accounting and evidence steps still run.
* [Browser](../apex/static/app.js) continues to paint the live quote, P&L and extrema. Ordinary intervening quotes cannot change the open detail chart unless the high changes. Only the redundant canvas redraw goes away. State updates, a new high, lock changes, resize and reopening the fold still redraw. The browser does not participate in the benchmark above.

**No trading-path edits.** The working tree already included changes from previous work. [The exact delta](evidence239/delta.patch) and [source hashes](evidence239/sources.json) identify the four production files touched in this pass. No order, strategy, all-in sizing, allocation, risk, book or routing changes. No process priority, heap setting, polling interval, quote coalescing, time gate or durability changes. No deployment or Git push.

## 3. Controlled comparisons

The reference is the exact archived Doc 238 worker. [The driver](../research/audits/observer239.py) runs both versions in fresh Node processes with the configured flags, private real files and deterministic generated data. The eight-row original fixture is the Doc 238 input, including the date used by that test. A second fixture uses newer rules and a five-level ladder. The sustained hold has 22 earlier closed trades and one synthetic open position with a varying win chance. At eight rows the published state and research are both exercised. Ten rows approximate the maximum hero count. The 150-row case is explicitly a stress test, with fewer tradeable rows than the headline width. These are generated clocks, with no historical session or order execution.

Each trial contains 1,201 updates and 301 checkpoints. Timing excludes generation and verification. The initial 480 updates are excluded from the warmed series. In the sustained-hold cases the synthetic entry occurs at 400, the last held state at 1175 and first flat update at 1176. Only 696 warmed observations per process, all held, enter those rows. The full entry, decision and sale still count in correctness checks.

### Independent bursts

[Order A B B A](evidence239/burst1.json) and [order B A A B](evidence239/burst2.json). Each row gives Doc 238 → updated in milliseconds, nearest rank. The last column counts updates strictly over 20 ms.

| Input | n per build | Median | p95 | p99 | Peak | Over 20 |
|---|---:|---:|---:|---:|---:|---:|
| 8 original, primary flat | 2,884 | 1.784 → 1.282 | 11.334 → 7.484 | 18.692 → 11.485 | 37.001 → 22.084 | 25 → 2 |
| 8 newer depth, primary flat | 2,884 | 1.415 → 1.340 | 7.505 → 7.629 | 11.957 → 13.549 | 45.045 → 27.795 | 5 → 3 |
| 8 held | 2,784 | 2.191 → 1.401 | 12.254 → 7.817 | 19.534 → 12.751 | 38.315 → 35.559 | 26 → 7 |
| 10 held | 2,784 | 1.610 → 1.425 | 7.022 → 10.384 | 11.218 → 19.667 | **27.734 → 34.190** | **4 → 26** |
| 150 held | 2,784 | 2.280 → 1.811 | 9.885 → 8.188 | 19.343 → 16.225 | 46.165 → 37.879 | 23 → 8 |

The exact old outlier input, index 516, took 4.943, 6.333, 5.260 and 4.163 ms on the new build. The old build also stayed below 9 ms there in these runs. The 71.968 ms maximum did not reproduce in either version. Comparing only that number with 22.084 would exaggerate the gain.

At 35.559 ms the eight-row held maximum was index 596. The observer measured about 31 ms inside the synchronous temporary-file write alone. At 34.190 ms the ten-row maximum was index 784, with 15 ms in sampling and 10 ms in snapshot work. Peak first-flat updates after a sale, by width 8 / 10 / 150, were 21.744 → 19.054, 16.277 → 26.925 and 10.979 → 9.283. An asynchronous or skipped write would change what failure and completion mean. The write and atomic replacement remain in the measured interval.

### Alternating load

[First order](evidence239/pairs1.json) and [reverse order](evidence239/pairs2.json) switch workers every 24 updates to bring their host conditions closer together. Waiting for the other worker sits outside the measured interval. Both workers maintain independent histories.

| Input | Median | p95 | p99 | Peak | Over 20 |
|---|---:|---:|---:|---:|---:|
| 8 original | 1.224 → 1.284 | 6.329 → 6.532 | 9.166 → 10.147 | 22.256 → 21.014 | 1 → 1 |
| 8 held | 1.487 → 1.259 | 6.428 → 6.383 | 11.784 → 12.216 | **32.906 → 38.296** | 7 → 7 |

The alternating held outlier was the first 180-second breakout. Calculation, including account steps and their journals, took about 26 ms. The identical event on the three other updated workers took 9.544, 9.143 and 12.358 ms. The worst first sale in this comparison rose 9.726 → 11.636 ms. The median improved for holding. The tail still varies. These consecutive calls are correlated and the four processes per variant do not establish a worst-case bound.

### Production poller, private generated quotes

[12 real-pipe trials](evidence239/poll.json) used the normal latest-state poll every 200 ms and 4 Hz generated publications. Each trial lasted 12 generated seconds. The handler durations below exclude the separate anchor, the polling wait and Python transport. There are 96 warm measurements and 40 held measurements per build per width. The hold runs from index 13 through 32, including first observation after entry. The first sale update is index 33. Peaks have considerable sampling uncertainty.

| Width | Warm median | Warm p95 | Warm peak | Held p95 | Held peak | Worst first sale |
|---|---:|---:|---:|---:|---:|---:|
| 8 | 1.405 → 1.683 | 8.860 → 6.670 | 12.657 → 9.746 | **11.215 → 6.068** | **12.657 → 9.293** | 7.225 → 6.218 |
| 10 | 1.696 → 1.476 | 7.549 → 6.340 | 13.884 → 13.466 | 7.549 → 5.698 | 12.854 → 6.122 | 6.191 → 6.341 |
| 150 | 2.045 → 2.035 | 9.838 → 8.756 | 22.174 → 22.284 | 9.838 → 8.756 | 22.174 → 12.108 | 6.685 → 6.937 |

The worst eight-row first observation of the position improved from 11.404 to 6.068 ms. The worst eight-row cold start rose 47.700 → 58.923 ms. The held eight-row median rose 1.352 → 1.383 ms. The full 150-row warm maximum was slightly worse even though its held peak fell. No claim of universal improvement.

### Larger messages and the cost of waiting

Some of the old slow-message logs report about 137 KB. [The size experiment](../research/audits/paced239.py) added 22 prior trades and inert structured JSON to bring each eight-row message to exactly 137 KiB. This tests transfer and parsing. It does not recreate real state complexity. Both series used four private processes each, 49 messages per process, with 40 held samples per build per series.

* [First run](evidence239/sizepoll.json) held handler p95 was 9.880 → 7.010 ms, peak 23.234 → 10.020. Its separate attempt to estimate delivery by subtracting Python and Node wall clocks produced a physically impossible −4.81 ms reading. **Discard that series' toHandlerMs field.** The handler's duration uses its own monotonic timer.
* [Repeat on one clock](evidence239/monopoll.json) held handler p95 rose 7.858 → 9.638 ms and peak rose 8.223 → 12.352. This time the polling wait was measured entirely in Python, from scheduled publication to send start. Median wait was 86.297 → 98.506 ms, p95 182.092 → 198.824, maximum 201.326 → 211.679. It excludes the pipe and Node. The unchanged poller samples at 200 ms intervals, with further scheduler jitter. The new JS cannot directly shorten that interval. Polling is independent of the faster browser quote stream.
* All 588 regular and 392 larger-message publications were received in sequence, **980/980**, with the eight account clocks checked and complete before, signal, fill and sale stages per trial. These observations establish delivery for the tested 4 Hz schedule only. Altering the polling clock would affect observer sampling and its account comparisons. The existing 200 ms contract in [the observer tests](../tests/test_eight_observer233.py) remains intact.

## 4. What happened during actual trades on 29 December

[Counter summary](evidence239/session.json) · [Read-only calculation](../research/audits/session239.py). The earlier session was running score build 26f75778a0a766fa657bd665. I used only archived timing fields, health counters and trade flags between 09:15 inclusive and 15:30 exclusive. No historical quote was submitted to any engine, observer or UI. The 22,541 detail rows are selected evidence rows, not every publication. The following delay is the difference between the publication timestamp and the worker clock taken after parsing. It includes polling, transport, any queueing, scheduling and parsing. It excludes later calculations, persistence, the browser and quote movement before publication.

| Primary position by first and last held reading IST | Rows | Median | p95 | p99 | Worst | Increase in sequence gaps / age rejects |
|---|---:|---:|---:|---:|---:|---:|
| 09:33:37.647–09:40:47.369 | 432 | 154.959 | 318.291 | 401.495 | 767.142 | 0 / 0 |
| 11:21:24.734–11:34:27.240 | 787 | 190.821 | 373.114 | 826.093 | 1,755.962 | 15 / 1 |

* The first trade's worst delay occurred on the entry publication, sequence 24508.
* A handler in the second trade ended at 11:32:25.601, sequence 51222. It took 1,601 ms, including 1,283 in research sampling and 167 in calculations. Sequence 51228, published at 11:32:25.313, reached the worker clock at 11:32:27.069. Its age was already 1,755.962 ms. The earlier pause overlapped the start of that wait. The logs cannot explain every millisecond of the gap.
* Another held handler ended at 11:34:05.496, sequence 51576. Its 1,054 ms included 586 in calculations and 366 in sampling. These are two positively matched held events. Nine of the 35 individual slow messages could not be classified by exact sequence. The worker rate-limits reporting and mentioned another 35 pauses without individual timings.
* The largest individually reported delay was **8,848 ms at 09:24:10.285**, while flat, with 7,717 in sampling. Another flat update took 8,174 ms including 7,832 in calculations. Among 35 individually logged events, calculations dominated 21, parsing 9, sampling 3 and snapshots 2. The two most severe events are both in the same host minute.

### Host speed is a material confounder

[Host instrumentation](../apex/host_perf.py) records the total processor Actual Frequency counter. I joined only timestamps within a measured interval, with no interpolation between minutes. Frequency bins are descriptive and have no role in trading. The engine column is the median across minutes of each minute's own publication p95. The observer column is p95 across matching detail rows.

| Sampled median MHz | Host minutes | Engine publication p95, median | Observer delivery p95 | Logged slow ends |
|---|---:|---:|---:|---:|
| Below 600 | 242 | 59.217 ms | 427.274 ms | 27 |
| 600 to below 1,200 | 59 | 37.291 ms | 308.779 ms | 6 |
| At least 1,200 | 74 | 5.914 ms | 209.697 ms | 0 |

Two slow log timestamps fell outside the matched intervals. The 1,601 and 1,054 ms held events ended in minutes with median 514 and 503 MHz respectively. The two longest waits occurred in a 439 MHz minute. The system slowed across independent processes. This association is strong, but the telemetry does not identify thermal, firmware, power or scheduling cause, or establish a frequency for the exact observer thread. Changing Windows power settings or boosting the observer ahead of the trading engine would put feed processing at risk. Neither was done.

The recorder maxima for dropped packets and packet errors were both zero in the saved rows. The observer recorded **170 sequence gaps and 19 age rejections** by the end of this measurement window. [Sequence accounting](../apex/session_evidence.cjs) counts skipped even-numbered public states separately from rejected old inputs. [The poller](../apex/evidence_recorder.py) sees the latest published state. Those gaps are real missing observer states. They cannot establish an equivalent number of missing exchange ticks. Present changes do not restore lost history, and future zero loss cannot be certified offline.

## 5. Residual latency and independent checks

[Baseline probes](evidence239/profile0.json), [first paired trace](evidence239/trace.json) and [final paired trace](evidence239/tracefinal.json) are separate from the uninstrumented tables. The intermediate source preceded the held formatting change. Its flat maximum rose 60.561 → **94.814** ms. The latter occurred at 536 with 54.235 ms in scores, zero observed collection overlap and a zero Windows thread-time delta. Thread counters are coarse. The observer's elapsed time can include being descheduled. A Chrome comparison overlapped part of this diagnostic run. No individual pause can be blamed on it from these counters.

* In the final trace, the eight-row held peak went 21.419 → 17.295 ms, the ten-row held peak 18.881 → 25.001. The ten-row peak was at 1152, with 9.004 ms in scores. Fixed integer work executed immediately **after** that update took 542 µs against a worker median of 35.9 µs. Both new ten-row held updates above 20 ms had elevated probe times and zero observed GC overlap. The probe is outside the measured duration. This is evidence of slower execution nearby. It cannot attribute a specific amount to throttling or scheduling.
* Across two traced workers per build, the median full-second held update improved from 4.768 to 4.214 ms for eight rows and 4.915 to 4.580 for ten. High waits remain possible when work coincides with the first premium breakout, saving journals or replacing the snapshot.
* [Isolated sampling](evidence239/sampling.json) used three fresh runs of 180 flat and 180 held samples per build, excluding 40 from each set for timing. Pooled held p95 improved 1.804 → 1.297 ms and peak 8.963 → 5.970 ms. Two individual flat peaks rose. The separate concurrent regression suite also recorded a worse held sample maximum of 9.471 → 14.101 ms. Both series are retained. Skipping samples or changing a strategy threshold would invalidate the comparison.
* [Equivalence results](evidence239/equivalence.txt) include 360 paired outputs, 121 irregular covariance and impact windows, and 750 changing, missing and repeated depth ladders. [Held checks](../tests/held239.cjs) compare 136 snapshot instances and three normalized journals including a delayed sale with a stale final mark. In 41 updates with 25 previous trades, reviews built fell 1,066 → 41, fill checks 2,297 → 86, call totals 95 → 43, paragraphs 42 → 12 and prior sale objects reachable after test collection 1,025 → 0. All 26 public reviews remained visible. Forced collection was confined to this diagnostic test.
* [Offline Chrome](../tests/live239.cjs) checked 12 cases on both builds. With trade details expanded, 16 ordinary quote frames went from 16 chart redraws and 89,712 line segments to zero unnecessary redraws. The test checks current price, high, low, money, peak, stale handling, reopening, resize, recovery and sale. The initial resize check used a width outside the CSS limit. I corrected that fixture and the comparison passed twice. This does not measure exchange-to-pixel latency.
* All 56 uninstrumented burst and alternating trials matched the relevant baseline for generated inputs, all eight accounts, snapshot checksums and normalized journal files at 301 checkpoints per worker. Only the verified source identifier is normalized in logs. The 32 uninstrumented timing trials with a sustained position each verified the pre-signal, signal, fill and sale vectors and the decision and close timestamps. The last accepted reading before a sale is distinct from the report of the sale.
* [268 Python checks](evidence239/pytest.txt), [32 Node suites](evidence239/node.txt) and [72 whole-lot boundaries](evidence239/boundary.txt) passed. The protected engine, rules, predictor, feed and table matched 6769ee83, and configuration syntax matched. [The feed test](../tests/test172_feed.py) separately checks 1,536 generated packets, ordered callback and recorder drain, and overflow reporting. No historical replays, live trading, market connection, launch or Git push.

## 6. Reproduction and limits

[Verifier](../research/audits/verify239.py) · [Artifact hashes](evidence239/SHA256SUMS) · [Intermediate patch](evidence239/intermediate.patch) · [Session timing analysis](../research/audits/session239.py).

The first command checks the saved measurements and reconstructs both earlier sources in temporary directories. It needs the same source bytes and line endings. Additional lines are optional fresh generated checks. The session script only reads the locally retained evidence rows and diagnostic logs. Nothing in the verifier starts the trading engine. Fresh timings are expected to differ.

~~~powershell
py -3.13 -B research/audits/verify239.py
$ref = Join-Path $env:TEMP ("doc238-" + [guid]::NewGuid())
py -3.13 -B research/audits/verify239.py --reference $ref
py -3.13 -B research/audits/observer239.py $ref "$ref/a.json" flat held ten wide depth
py -3.13 -B research/audits/observer239.py $ref "$ref/b.json" flat held ten wide depth --reverse
py -3.13 -B research/audits/observer239.py $ref "$ref/c.json" flat held --matched
py -3.13 -B research/audits/observer239.py $ref "$ref/d.json" flat held --matched --reverse
py -3.13 -B research/audits/observer239.py $ref "$ref/stages.json" held ten --matched --reverse --trace
py -3.13 -B research/audits/paced238.py $ref "$ref/poll.json"
py -3.13 -B research/audits/paced239.py $ref "$ref/monopoll.json"
py -3.13 -B research/audits/session239.py "$ref/session.json"
node research/audits/events239.cjs $ref "$ref/events.json"
node --expose-gc tests/held239.cjs $ref
node tests/sample239.cjs "$ref/apex/static" --times
node tests/live239.cjs --baseline "$ref/apex/static/app.js"
py -3.13 -B research/audits/boundary229.py 6769ee83
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_gateway236.py tests/test_fast_quotes233.py tests/test_eight_observer233.py tests/test_ops169.py tests/test_recorder_24dec.py tests/test_mend_python_25dec.py tests/test171_ipc.py tests/test172_continuity.py tests/test172_feed.py tests/test_session_evidence_168.py tests/test_ideas185_account_integrity.py tests/test_opportunity234.py tests/test_premium232.py tests/test_sr_pair230.py tests/test_sr_level_books_29dec.py tests/test_install.py tests/test_snapshot237.py tests/test_live_price236.py tests/test_page_25dec.py tests/test_page188.py tests/test_ui_layout.py tests/test_live_card_25dec.py
foreach ($suite in "observer187 observer_24dec observer235 observer236 evidence194_25dec discovery234 execution234 forward234 forward_view234 sr_level_observer_29dec eight_observer233 flows171 ideas184_flows dashboard_169 mends_28dec_evening trade_view_25dec live_card_25dec live_card_prices_29dec price_frames233 observer237 ideas184_pipeline ideas184_levels ideas182_levels ideas186_levels levels_oi_25dec premium232".Split(' ')) { node "tests/$suite.cjs" }
node tests/levels237.cjs "$ref/apex/static"
node tests/width238.cjs "$ref/apex/static"
node tests/observer238.cjs $ref
~~~

For the full regression list see [the test record](evidence239/node.txt) and the Python command above. I used Windows, Node 24.22.1 and Python 3.13.0. The browser check uses local Playwright and Chrome with NODE_PATH and UI_CHROME set. The generated checks can reject value drift and sequence gaps within their inputs. They do not prove a hard real-time ceiling, a lossless upstream feed or live profitability. The remaining acceptance test is a real held interval on this build with the observer worker log, its sequence and age counters, engine publication timings, feed and recorder counters and browser freshness measured together.
