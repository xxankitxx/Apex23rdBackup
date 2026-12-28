# 174 · What slowed the machine and what changed in the engine

**ApexOptions · 22 December 2026 · India Standard Time**  
[Measurements and source fingerprints](174_ENGINE_EVIDENCE_22DEC.json) · [Previous investigation](173_ENGINE_LATENCY_AND_TICK_INTEGRITY_22DEC.md)

## Executive finding

The best-supported explanation is a **long fall in the machine's effective processing speed, compounded by bursts of competing work and slow storage**. The market loop, numerical analysis, book processing, dashboard publication and a separate Forecast Lab process slowed together. After hours, a very small calculation completely outside Apex slowed sharply when Windows reported low processor performance. The market-hours logs did not capture frequency, thermal state, per-process scheduling or disk queues. They cannot identify a particular firmware setting, temperature, charger, driver or process as the trigger.

The jobs I ran during market hours matter. Local task activity overlapped 121 of 302 affected minutes. The rate of loops over 300 ms was 1.80 times higher in those minutes. There was already a substantial slowdown before the first recorded local Apex job. The overlap is an association, with time of day, session state and machine conditions all varying. It is not an estimate of what would have happened without those jobs.

**Paired engine p95.** 26 options from 24.28 to 21.76 ms (-10.39%) and 150 options from 23.82 to 24.31 ms (+2.05%). The separate load experiment had worse tails during verification. Slow host conditions and occasional stalls remain possible.

## 1 · Reconstructing the trading session

I examined performance summaries, Windows records, Forecast Lab health messages and registration times. No market recording was played, no broker session started and no live account file was used for testing. The morning session preceded the after-close changes in Docs 173 and 174. Its numbers describe the incident. The comparison baseline for this work is the local build left by Doc 173.

The old minute label came from the first loop's market hour and minute. The flush happened on a monotonic clock rollover. On all 386 retained minutes the write stamp was **115 seconds after the truncated label**. The 302 labels 10:27 through 15:28 therefore cover approximately **10:27:55 through 15:29:55** in wall time, within about a second. Slow minutes were selected retrospectively by the average cost of the market phase reaching 5 ms per loop. This makes that specific series unsuitable as independent proof. Other calculations, a second process and Windows records are important cross-checks.

![Live loop latency and registered job intervals](174_SESSION_TIMELINE_22DEC.png)

| Session labels | Minute records | Loops | Typical p50, ms | Typical p95, ms | Above 300 ms | Above 1 s |
|---|---:|---:|---:|---:|---:|---:|
| 09:15–10:26 | 72 | 42,757 | 5.86 | 21.80 | 9 | 0 |
| 10:27–15:28 | 302 | 145,624 | 52.75 | 231.43 | 3,841 | 17 |
| 15:29–15:40 | 12 | 7,132 | 7.58 | 41.84 | 2 | 0 |

Typical here means the median of the logged one-minute percentiles. There are no raw timing records for every loop from which to calculate an exact pooled percentile. The final interval is short and the workload changes near close. Its recovery is useful evidence with that limitation.

| Phase | Before, ms | During, ms | After, ms | Correlation of minute-to-minute changes with market |
|---|---:|---:|---:|---:|
| Market history and order flow | 1.296 | 11.661 | 2.630 | Reference |
| Book loop | 1.838 | 16.427 | 1.178 | 0.598 |
| Greeks | 0.465 | 5.008 | 0.734 | 0.941 |
| Once-per-second work | 0.636 | 6.798 | 0.817 | 0.850 |
| Context for decisions | 1.029 | 7.657 | 2.149 | 0.967 |
| Guard, domino and regime | 0.669 | 6.816 | 1.876 | 0.951 |
| Publication | 0.706 | 9.652 | 1.857 | 0.908 |

Each entry is a median of per-minute totals divided by **all loops in the minute**. A once-per-second calculation can be expensive even when the per-loop average looks small. The denominator also changes as the engine slows. The new paired test times active calls directly.

* Forecast Lab's rolling p50/p95 went from 17.6/101.2 ms at 10:22:37 to 148.0/901.5 at 10:42:37. Its p95 reached 920.6 at 12:12:43 and returned to 54.1 at 15:42:57. Lab p50 and the market phase tracked together at 0.909 correlation, 0.842 on first differences. These are overlapping summaries, so the coefficients are descriptive. The Lab's skipped-second counter reached 483. That measures sampling gaps in the Lab. It cannot count broker ticks.
* Selected slow-loop records where books were the largest phase had a median thread CPU to wall ratio of 0.920 across 313 records. For the 853 led by once-per-second work the median was 0.653. These are **whole loop** CPU measurements on selected extremes. They support both computation and time off CPU, without isolating exactly which function waited. OS accounting granularity can produce ratios slightly above one.
* This pattern predates the latest code. Of 16 available December diagnostic days through the 22nd, the longest run over the 5 ms market-phase criterion was 111 minutes on the 21st, 302 on the 22nd and 384 on the 8th. Versions and conditions differ. This is a recurrence check only.

## 2 · Competing explanations and evidence against them

### Foreground and delegated work

The minute ending 10:26:55 had already risen from 7.38/30.73 ms p50/p95 to 11.94/65.84. An unclassified activity panel opened at 10:26:57.333. Its first row began at 10:27:23.257. That proximity deserves attention. There is no reliable identity or CPU record for that earlier panel. The first recorded local Apex task started at 12:58. The last ended at 15:23:09 and the final Apex panel closed at 15:25:37, several minutes before the sustained recovery. The 150 full affected minutes before it already contained 1,487 loops over 300 ms.

| During the slowdown | Minutes | Loops | Over 300 ms per 1,000 | Median of p95, ms |
|---|---:|---:|---:|---:|
| Some registered local Apex task | 121 | 55,553 | 36.42 | 267.86 |
| No registered local Apex task | 181 | 90,071 | 20.18 | 218.02 |
| No registered local task or agent | 133 | 67,584 | 16.29 | 205.27 |
| Outside all four Apex panels | 117 | 60,105 | 14.04 | 201.47 |

These rows overlap. Counting the two unclassified panels as well still leaves a continuous **74 minutes without a panel** from approximately 10:50:55 to 12:04:55. There were 502 loops over 300 ms in 38,153 and a median p95 of 199.15 ms. The panel records omit unregistered software and foreground commands. They measure lifetimes, including idle time. A hosted agent's memory is unavailable. A local worker's peak is a different measure.

### Windows and storage

* AC returned at 10:19:28.957, about eight minutes before the affected interval. The event reported 4,125 of 23,700 capacity units. The slowdown and recovery both occurred on AC. The inspected logs had no matching Kernel-Processor-Power 37, thermal, sleep/wake, WHEA or power-plan event. Disabled or empty channels cannot exclude ordinary dynamic throttling. There was no adjustment to power, priority, cooling, antivirus or Windows settings.
* D and C share a physical device identifier. Complete NTFS hourly reports for D show the following file-flush distribution. These cover the whole volume. They include queueing and scheduling. No specific Apex file or hardware failure can be inferred.

| Wall interval | Flushes | Mean ms | Histogram above 64 ms | Above 1 s | Max ms |
|---|---:|---:|---:|---:|---:|
| 09:16–10:16 | 1,913 | 2.813 | 0 | 0 | 26.52 |
| 10:16–11:16, mixed | 1,956 | 10.684 | 65 | 2 | 1,684.36 |
| 11:16–15:16 | 11,029 | 18.930 | 715 | 18 | 4,263.21 |
| 15:16–16:16, mixed | 4,948 | 4.155 | 13 | 0 | 622.71 |
| 16:16–17:16 | 2,164 | 3.913 | 8 | 0 | 441.41 |

* The median of recent last-successful book writes sampled at rollover went from 15.3 ms in 69 early samples to 389.6 ms in 256 affected samples. The measure excludes old samples. It describes the most recent completed write at inspection, with zero median lag and no reported errors. A long asynchronous write need not block an engine step. Synchronous capture, queue waits, file flush and replacement are distinct costs.
* Windows recorded page-file expansion. Approximate hourly available-memory averages in the hot period ranged from 5.31 to 6.10 GiB based on Kernel-Cache 102 page counts. The inspected events do not establish an out-of-memory incident or sustained paging. An increased page-file capacity does not measure traffic. Hourly averages cannot exclude brief memory pressure.
* Two Windows reports share one LiveKernelEvent 141 incident ID. Its filename points to the same 11:47 minute as a loop lasting 1,125.96 ms with 1,112.48 ms in publication and 31.25 ms of thread CPU across the whole loop. Microsoft describes [0x141 as a video engine timeout](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/bug-check-0x141---video-engine-timeout-detected). The precise incident time was unavailable. No dump was opened. The overlap is a clue for that individual pause. It does not explain five hours.

## 3 · Reproducing the machine effect without market data

I collected local counters every five seconds while running generated work after the close. At each reading a separate low-priority sampler executed 24,000 integer operations in a fixed loop and verified the result. The loop uses no Apex objects, market data, network or file operations. Its elapsed time includes time waiting for the OS. These are observational bands on a working PC, with no claim of a randomized power experiment.

| Processor performance | Observations | Fixed loop p50, ms | p95, ms | Median busy | Median available MiB |
|---|---:|---:|---:|---:|---:|
| Under 50% of nominal | 203 | 9.309 | 24.288 | 32.7% | 7966 |
| At or above nominal | 287 | 1.303 | 3.316 | 5.1% | 8415 |

Out of 691 observations from 18:37:57 to 19:35:27, 691 reported AC. The median elapsed-time ratio for these bands was 7.14×. Intermediate speeds are excluded only from this contrast and included in the evidence.

A separate one-second Windows counter probe at 18:52:57–59 read **615, 738 and 973 MHz**. At 18:59:50–52 it read **3,237, 2,993 and 1,365 MHz**. The nominal frequency field stayed at 1,700 MHz, performance limit at 100% and flags at zero. Reading only the nominal field would have concealed the change. Windows counter formatting allows [performance above 100%](https://learn.microsoft.com/en-us/windows/win32/api/pdh/nf-pdh-pdhgetformattedcountervalue). The thread cycle counts retained with the tests are separate diagnostic fields. They are never converted into time or MHz, following [Microsoft's cycle-time guidance](https://learn.microsoft.com/en-us/windows/win32/api/realtimeapiset/nf-realtimeapiset-querythreadcycletime).

The processor was sometimes delivering substantially less work per second even at moderate aggregate utilization, on AC and with several GiB available. Low process priority can reduce scheduling interference but cannot guarantee isolation from shared power, temperature, memory or storage effects. A low frequency can itself be a response to workload. No direct sensor trace survives from the incident. The measurements support a mechanism and leave its original trigger unresolved.

## 4 · Changes included in the next launch

All changes are local. The feed, rules, risk limits, lot logic, capital, trading windows, four account routes, settlement rules, forecast horizons, path counts, quote cadence, publication cadence and save durability policy are unchanged. No account or broker operation was requested.

| Area | Change and safeguard |
|---|---|
| [Market history](../apex/engine/market.py) and [flow](../apex/engine/flow.py) | Batch the four depth columns on a private array with the original five-level reduction order. An empty depth book still uses bid and ask quantities. Mixed standalone types and strict floating-point errors fall back to the original reductions. Retain independent raw prints, futures midpoints and fresh total quantities. Reuse the positive volume mask and rate within a step. |
| [Engine](../apex/engine_main.py) | Read the live price arrays in order. Reuse bid and ask rounding only for an unchanged nonzero quote pair. Fresh age, last-trade checks, session boundary and Greek values still participate. Returned row dictionaries remain independent of the cache. Load the optional display code before the first live tick with guarded retries. Its data and models keep their previous loading paths. |
| [Revisit](../apex/engine/revisit.py) | Batch per-contract bid/ask averages, with partial sample fallback. Older visits that contribute only a vote still evaluate fair value. The displayed reference keeps the full breakdown. |
| [SVI](../apex/quant/svi.py), [passage](../apex/quant/passage.py) and [inversion](../apex/quant/greeks_hi.py) | Store independent SVI grid points together while preserving quote order and tie breaking. Reuse immutable log targets and grid powers. Skip double-precision exponentials only where they round to zero under the standard underflow policy. Restore the nine-image summation order. Reuse the price and delta calculation within Newton iterations. No numerical tolerance was loosened. |
| [Forecast Lab](../apex/forecast_lab/core.py) | Reuse the same quote anchor, time computations and forward/strike logarithms. Reuse matched quote histories only when strictly ordered, aligned, well-separated and inside the window. Otherwise perform the original timestamp join. Sum consecutive minute blocks in order. Keep both IV solves, every path and the RNG sequence. |
| [Book capture](../apex/engine/paper.py) | Cache checked immutable fragments for trigger and hold observations, including a single changed scalar if its encoded key is unique. Check key order, value identity and exact built-in types. Ambiguous markers, nesting or custom keys use normal JSON. Keep open and latest closed snapshots separate. The mutable portfolio stays on the engine thread until captured. Full audits and day changes retire old state. |
| [Writer](../apex/engine/paper.py) | Measure opening, writing, flushing, fsync, closing, waiting for the replacement lock and replacing the file. Only successful committed generations contribute. Superseded writes do not overwrite a newer file. No fsync was removed. The direct and worker paths have independent timing state. A diagnostic failure cannot override the tested commit. |
| [Gateway](../apex/gateway.py) | Convert each verified quote column once for display and retain Python rounding. Keep both sequence checks on the source rows. On request cancellation the sender and receiver are now canceled and drained before releasing the client slot. The fixture reproduced the old leftover-task condition. |
| [Dashboard](../apex/static/app.js) | Avoid duplicate canvas resets, hidden height multiplication, repeated constant spiral and bezel math, unnecessary sorts and identical book markup. Re-evaluate changes in order, weight, champion, name, open flag and P&L. No scoring channel, chart, data source or scheduled frame was removed. |
| [Supervisor](../run_apex.py) and [local counters](../apex/host_perf.py) | One interruptible Windows sampler thread in the existing live supervisor, once every five seconds. Imports, native queries and diagnostic file writes stay outside the engine and feed. Missing counters remain missing. No separate service was installed. Startup and shutdown failures in the sampler are isolated. |

### Failure cases caught while building

* A new timing error could initially throw after a successful write. The repaired writer passed injected timestamp faults at each added stage, partial-write, fsync, replacement and overlapping-generation tests. Existing trade revision registration is still required for immediate detection of a deep mutation inside a closed trade. A failed direct write still requires the existing caller's error handling.
* A string subclass could fool a field marker, and a custom metaclass could pass an ordinary set membership check. Independent tests caught both before installation. The final capture checks exact built-in types. A deliberately side-effectful iterator mixed with a non-JSON sibling can still execute more than once during a failed encoding followed by fallback. Normal engine snapshots are plain containers. There is no guarantee for arbitrary side-effectful Python objects.
* The first per-price optimization worsened the case where every quote moved. The selected variant checks the pair together. The retest with 150 rows went from 1.054 to 0.685 ms median with changing prints and stable quotes, 1.702 to 1.675 ms when all moved and 0.732 to 0.754 ms for mixed nonfinite and unusual values. It compared serialized rows after mutating prior results. These are component measurements under varying host load.
* A hidden position canvas at 2× density doubled its backing height at every zero-height read. Real offline Chrome measured 288, 576, 1,152, 2,304, 4,608, 9,216, 18,432 and 36,864 rows before the fix, and 144 on every read after the fix. Both returned to 720 × 144 with the same sampled RGBA pixel. A hidden canvas can have zero width, so a growing height attribute alone cannot establish GPU memory use or explain the Windows timeout.

### Component measurements

These are development comparisons, not additive millisecond savings. Results depend on the host and inputs. The end-to-end section below takes priority.

| Generated comparison | Before | After | Unit and limitation |
|---|---:|---:|---|
| First smile fit, 100 pairs | 14.833 | 9.778 | p95 ms |
| Coincident model update and fit, 100 pairs | 16.762 | 11.343 | p95 ms |
| Ordinary warm second, 251 pairs | 8.192 | 7.465 | p95 ms. Maximum rose from 13.532 to 14.457 |
| AVWAP panel dispatch, 48 paired minute closes | 83.679 | 63.622 | p95 ms. Some work shifts to startup |
| Through panel worker completion | 103.939 | 83.116 | p95 ms |
| Forecast Lab full update, 36 paired calls | 136.499 | 115.673 | p95 ms, five contracts and 600 paths |
| Forecast Lab between full updates, 32 pairs | 26.381 | 12.748 | p95 ms |
| Unchanged 166-book rows | 0.3245 | 0.0068 | Median ms in Node, excluding real layout |
| Book rows changed every update | 0.3650 | 0.3792 | Median ms in Node, small regression |
| 12 books with five hold observations | 4.067 | 2.420 | Median synchronous capture ms. Maximum rose from 5.932 to 6.410 |
| Same small capture with cold cache | 8.625 | 9.207 | Median ms, regression |

The math review included 19,000 generated comparisons, including matching exceptional cases. A separate adversarial pass exercised 8,841 comparisons on the staged math, market, revisit and forecast changes. Standalone depth discrepancies found there led to the fallback described above and a fresh read of total quantities. The forecast review checked 41 state comparisons and 706 boundary cases. The writer review matched 1,000 generated mutations and six injected write failures. Chrome was run offline on constructed data. It did not connect to a broker or live dashboard.

## 5 · Paired engine tests and the cases that got slower

### Matched work

Each arm ran the previous or updated code in its own Python process. Both workers used the same logical processor, took turns on each input and alternated who went first. The timing excludes the handshake, artificial price generation and output comparison. Each arm used 50 generated equities, 166 books and the normal four account routes. The narrow fixture used 13 strikes, the broad one 75. The clock advanced by generated 100 ms and 1.01 s gaps, with 100 active once-per-second calls among 600 steps. The following table pools two runs for each width, with the starting order reversed. Both enable the same persistent conductor log handles used during live startup. No tape, historical price or broker callback supplied these inputs. Values read **previous → updated**. Percentiles use nearest rank.

| Fixture | Phase | Observations | Median ms | p95 ms | p99 ms | Maximum ms | Faster paired calls |
|---|---|---:|---:|---:|---:|---:|---:|
| 26 options | Whole step | 1200 | 5.95 → 5.64 | 24.28 → 21.76 | 42.92 → 43.00 | 93.47 → 106.42 | 879 |
| 26 options | Market | 1200 | 1.71 → 1.46 | 3.90 → 3.29 | 6.08 → 4.99 | 35.81 → 12.42 | 1109 |
| 26 options | Context | 1200 | 0.58 → 0.58 | 1.73 → 1.50 | 3.37 → 3.26 | 16.51 → 7.41 | 543 |
| 26 options | Active one-second calls | 200 | 3.54 → 3.46 | 12.73 → 12.14 | 25.57 → 25.98 | 34.62 → 38.65 | 104 |
| 26 options | Quantitative view | 200 | 0.73 → 0.78 | 3.96 → 3.80 | 7.91 → 6.57 | 13.43 → 21.66 | 117 |
| 26 options | Books | 1200 | 1.53 → 1.50 | 7.17 → 6.94 | 11.79 → 12.30 | 24.45 → 31.64 | 672 |
| 150 options | Whole step | 1200 | 6.60 → 6.39 | 23.82 → 24.31 | 42.50 → 38.86 | 79.08 → 104.95 | 784 |
| 150 options | Market | 1200 | 1.65 → 1.40 | 3.02 → 2.69 | 4.41 → 3.73 | 6.66 → 7.57 | 1057 |
| 150 options | Context | 1200 | 1.37 → 1.39 | 3.05 → 3.10 | 4.69 → 4.81 | 6.82 → 11.32 | 508 |
| 150 options | Active one-second calls | 200 | 3.30 → 3.31 | 7.90 → 8.13 | 32.76 → 20.41 | 35.86 → 26.80 | 98 |
| 150 options | Quantitative view | 200 | 0.51 → 0.52 | 3.00 → 2.47 | 4.60 → 4.29 | 8.42 → 4.42 | 109 |
| 150 options | Books | 1200 | 1.34 → 1.34 | 6.29 → 6.44 | 10.60 → 10.04 | 19.68 → 31.33 | 597 |

Individual p95 results are retained below. The second run reversed which build went first on each input.

| Fixture | Step p95, ms | Active one-second p95, ms | Books p95, ms |
|---|---:|---:|---:|
| 26 options · first | 21.55 → 20.78 | 10.04 → 11.40 | 6.35 → 5.96 |
| 26 options · reverse | 26.77 → 25.26 | 12.99 → 12.42 | 7.40 → 7.27 |
| 150 options · first | 23.54 → 23.53 | 6.10 → 6.69 | 6.11 → 5.89 |
| 150 options · reverse | 24.36 → 25.82 | 9.03 → 9.16 | 6.63 → 6.66 |

**How to read the mixed result.** Across both orders, the new build was faster on 879 of 1,200 small-chain steps and 784 of 1,200 large-chain steps. Small-chain p95 improved in both orders. Large-chain p95 was nearly flat in the first run and worsened in the reversed run. Large-chain one-second p99 fell from 32.76 to 20.41 ms, but p95 rose from 7.90 to 8.13 ms. Book p95 rose slightly on the large chain and both chain sizes had a higher worst book call. The market calculation itself improved in 1,109 small-chain and 1,057 large-chain pairs. The strongest evidence is for that recurring cost, panel work and revisions to large saved histories. There is no general tail-latency guarantee.

These timings measure Engine.step. They include normal engine-side handoff to panel threads. They exclude publication in this paired test. The other process is blocked on the gate during the timed call, although background display workers can still overlap. The tests use isolated startup, then enable the live threading and diagnostics branches. The extra optional panel imports happen before measurement. No production trained-model directory, independent live indicator service, broker, unrelated programs or opening load was reproduced as an end-to-end session.

### Clock-paced run and deliberate load

The separate wall-paced fixture called the engine ten times a second and publication twice a second with generated prices. Times include publication on the steps on which it ran. The production polling or publication frequency was not changed. The fixture excludes real network arrival, quote-table acquisition by the outer loop, execution beyond the tested components and instrumentation after the measured call.

| Workload | Version | Steps | Publications | p50 ms | p95 ms | p99 ms | Maximum ms | Over 100 ms | Over 300 ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 8-minute control | Previous | 4800 | 960 | 4.26 | 15.36 | 27.66 | 70.59 | 0 | 0 |
| 8-minute control | Updated | 4800 | 960 | 3.52 | 11.40 | 25.12 | 138.21 | 2 | 0 |
| 7-minute varying load | Previous | 4200 | 840 | 15.58 | 47.28 | 67.84 | 125.79 | 3 | 0 |
| 7-minute varying load | Updated | 4200 | 840 | 16.19 | 53.12 | 77.56 | 132.59 | 12 | 0 |

The 8-minute cases ran at different times, with real background activity. For each 7-minute case the number of low-priority flow-comparison helpers by minute was 0, 1, 2, 0, 2, 1, 0. Each attempted up to 65 ms of work per 100 ms and yielded the rest, with backoff for high CPU use, low available memory and battery operation. Each checked 512 generated rows against the older calculation. Other short jobs coincided with the first test. The second also overlapped verification, including an offline browser. The earlier helper used an intermediate flow change. The final version reads fresh total quantities, with new tests for unusual depths. The second run used the final engine before the separate gateway cancellation-only change and its test. All other files match. **The loaded p95 rose from 47.28 to 53.12 ms and loops above 100 ms rose from 3 to 12.** These are real observations with unequal load. They cannot support either a controlled speed-up claim or a causal regression estimate.

**What took 138 ms?** In the quieter updated run, the very first measured step took 103.49 ms and step index 1,450 took 138.21 ms. On that step books took 37.76 ms, publication 21.20, pressure and gamma 17.11, Greeks 16.90 and market processing 13.36. It was not an active one-second call. The once-per-second p95 fell from 7.97 to 5.81 ms in this run and the book p95 from 3.20 to 2.70. Both whole-loop maxima and the same-core paired tests are also material. The results cannot establish consistent tail improvement.

**A test setup limitation.** The wall-paced runs used live behavior after isolated warm-up but left the conductor's account logs on one-shot append. Flat reasons appeared at 60-second intervals across accounts. Step 3,572 in the first loaded run spent 95.89 ms in the conductor, compared with 83.81 in the second. Live startup already holds these files open and flushes the same step. This cost cannot be assigned directly to the live code. With 39 independent files over 40 generated flat reasons, warm p95 fell from 40.40 to 12.77 ms using the existing live handle policy. Every file matched byte for byte. No production log frequency or visibility rule changed.

### Synchronous portfolio capture

The final writer comparison covered 92 old/new pairs. Each case used one cold and 22 alternating warm comparisons. Every captured JSON string was identical in corresponding calls. At this sample size p99 equals the maximum. The first three cases share observations within each book's synthetic history. The last one gives every position and close its own observations. These times measure the work before handing off a safe snapshot, excluding the disk.

| Case | Cold ms | Warm median ms | Warm p95 ms | Warm maximum ms |
|---|---:|---:|---:|---:|
| 100 open and 1,500 closed | 442.14 → 173.83 | 15.49 → 14.67 | 40.66 → 27.27 | 41.48 → 30.52 |
| Revise the last close on all 100 | 452.24 → 149.90 | 41.24 → 20.98 | 87.50 → 33.63 | 136.00 → 38.99 |
| 256 open | 99.69 → 112.30 | 34.79 → 28.04 | 67.60 → 91.84 | 78.75 → 101.79 |
| Revise all 100, independent observations | 1627.91 → 1338.65 | 52.81 → 24.58 | 160.04 → 70.77 | 186.45 → 97.39 |

A revised independent portfolio improved at warm p95 from 160.04 to 70.77 ms. The 256-open case worsened from 67.60 to 91.84 ms, and its cold cost rose from 99.69 to 112.30 ms. I kept the changes for the cost of revised histories and repeated holds, with the adverse case visible. A cold serialization of many independent histories can still take over a second. Replacing the full snapshot with references to live mutable objects would compromise the recovery guarantee.

## 6 · Decision, quote and recovery checks

* **Engine equivalence.** On each comparison the code checked every generated book-summary hash, all selected one-second indicator hashes, the clock and active-call flags. In total there were 11,400 matching step pairs and 1,300 matching one-second pairs. Book summaries include book name, capital, number of trades, current position key and quantity and pending key. Indicator checks include edge, basis, pullback view, quantitative output and gamma exposure. They do not cover every internal field. Quiet generated paths exercise few different portfolios.
* **Account events.** Four constructed cases exercised taking a trade, declining, falling back and expiry. For conductor, trial_summit, trial_plan_pressure and trial_entry the selected open and closed event fields matched saved Doc 173 test artifacts. The comparison includes timing, direction, quantity, prices, source, exit plan, reason, P&L and capital where present. Two positions were open on the decline case. The other three generated cases each closed four. The account scenarios are deliberately simple and establish no trading expectancy.
* **Tick continuity.** Two isolated runs accepted 30,000 generated callback packets each. One burst and one paced. The writer left a publication incomplete for 1.238 s in the burst and 13.797 s in the paced case. While it was incomplete, the readers skipped 326 and 3,450 unstable state reads. The paced table reader also encountered three row observations still changing after its bounded retry. These were marked unavailable for that snapshot. Neither run had a torn row in its final snapshot. The test checked every drained packet, order, timestamp, final per-row counts, queue drainage, reader recovery at sequence 4 and zero final torn rows. No recorded packet drops, callback errors or residual queue entries in those runs. The queue intentionally accumulated 30,000 packets before draining. This tests the callback and queue boundary. The real recorder disk and broker connection were outside it. A latest-state snapshot can combine multiple intermediate updates. Passing this test never implies one separate engine decision per quote or proves zero lost live ticks.
* **Regression suites.** 399 focused Python tests, 61 additional checks with one explicit deselection, 11 save checks, 19 JS suites, four account scenarios, isolated startup, evidence recorder restart and offline Chrome. Counts overlap and are not summed as distinct tests. The additional harness excluded a legacy voice-rendering case. This was a targeted selection, not the entire repository test tree. The recorder test used private mappings. Chrome ran with external requests blocked, a temporary profile and generated CE/PE holdings. The independent gateway comparison matched 13,004 rows across 62 frames.
* **Review method.** Twelve agents worked in four successive groups of three because three worker slots were available. The first examined power, storage and task timing. The next two worked on performance, host diagnostics, the Lab and UI. The final group challenged the changes. I integrated, profiled, ran comparative checks and verified the installation. The evidence records hashes of the 12 local reviews. Self-ratings have no bearing on acceptance.

## 7 · What the next session will record

* In the existing Windows live launcher, the supervisor writes local host_perf_YYYY-MM-DD.jsonl under the configured log directory, once per completed monotonic minute. It collects actual MHz, relative processor performance, limit, busy percentage, queue, available memory, page faults, page input, transfer time, transfer count and power source. Counter failures appear as unavailable when the query is working. A failed provider can leave the file absent. A delayed native call can survive in the daemon until process exit. The last partial record is best effort.
* Match the launcher and engine by **monotonic_minute within the same boot and session**. The old label remains. first_ist and last_ist are the first and last observed engine market timestamps or the first and last sample timestamps in the launcher. The wall field is the write time. The independent real Windows probe recorded 24 observations across three buckets. All three keys matched a concurrent 1,200-step generated engine test, even with the fixture's different market date. That verifies the join, not the original daytime state.
* For slow loops use the engine's phase_calls and tail, thread CPU, feed update count, active book and publication detail alongside the Windows row. Check for low processor performance across many phases, high queued work or simultaneous storage and page-input delays. Host fields are machine-wide. Rates cover the preceding sample interval. Instant readings cannot locate a sub-second pause reliably.
* book_commits counts successful writes **between summary reads**. The first tick of the next bucket can finish a write before the previous summary detaches it. Use the recorded completion time on the worst write for attribution. Do not assume every counted write fell inside the engine minute. Ring histories, book snapshots, quote ingestion and trading decisions never wait for these Windows samples.

## 8 · Verification record

Installed and read back 13 production files and 14 new test files. The selected source and test tree now has 452 files. Its aggregate SHA-256 is `1576a075f978ab86c572c96bb19c23e3b85a86d30f31a63a5aa08bfa9eacefd4`. The scope excludes local data, credentials, tapes, generated evidence and unrelated user work. No Git push or application restart was performed.

The 399 focused tests, 19 JavaScript suites and account startup checks ran again on a copy read back from the installed files. In a second offline Chrome run the prior and installed position and live-account panels matched in measured width and height at all 17 widths from 320 to 1,920 pixels. The tested held panels had no detected overflow or recorded browser errors. The checks included a held call, a held put, an insufficient bid and visibility recovery. They do not establish pixel equality everywhere.

The JSON attachment contains the initial and final fingerprints, individual file hashes, test-output hashes, selected daily aggregates, the host sample bands, pressure-test counts, phase distributions, per-block timings, component rates and account-event comparison hashes. Review scripts and raw comparison outputs remain under `D:/ApexRepair169-2b8e2e16/host174`. Duplicate transient job copies are disposable. The review scripts use private generated inputs and specific isolated paths. They are not startup dependencies.

**Open limit.** The evidence demonstrates specific corrections and identifies conditions that still produce slower loops. It cannot certify a spike-free session, recover absent historical CPU telemetry or establish that any live trade would have changed. No strategy, portfolio, broker or OS change was used to make the figures look better.
