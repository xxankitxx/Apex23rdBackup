# 268 · Windows worker startup and latency under load

2 January 2027 · Windows · Doc 267 control reproduced from local source · Generated publications only

**The startup repair worked in these matched tests. Some trading-session delays remain.** Including runtime selection, the revised observer wrote its first file earlier in 71 of 72 comparisons. On the narrower Doc 267 clock, P99 fell from **966.52 to 858.42 ms**, while the worst revised time was still **960.35 ms**. That exceeds Doc 267's peak of 778.08 ms. This run's unchanged baseline also rose to 991.61 ms.

The first 4 Hz external test and its repeat had lower callback P99. Shared-heap P99 and the worst external sale increased. The most important remaining risks are startup under processor contention, occasional slow scoring and account work during a sale, and file and garbage collection delays. No engine deadline, trade rule, order size or tick policy was changed. This report separates the observer from the live trading engine.

### What to take into market preparation

| Question | Finding | Confidence boundary |
|---|---|---|
| Why 778.08 ms? | In its own pair, 154.29 of the extra 159.93 ms occurred before the first state started. | The clocks locate the delay. The specific OS or hardware cause is unproven. |
| Was startup faster? | Including runtime selection after the suites, P50 was 360.07 → 202.46 ms. | Excludes offline preparation, connections and UI. The single-state image experiment added 12.56 MiB median peak resident memory. |
| What happened during trades? | At 5 Hz the extra clock test improved overall write-to-return P99 from 21.34 to 16.22 ms. While held, P99 rose 16.24 → 18.54 and peak rose 19.77 → 89.34 ms. | A single slow callback materially affects a small test. Only two entries and two sales per build were timed in this extra test. |
| Were updates lost? | All 2,864 generated paced publications arrived in order. | This does not establish complete live market tick coverage, UI paint times or behavior during a crash. |
| Does this prove higher profit or unchanged live latency? | No. No replay or live experiment was performed. | This work changed observer implementation and launcher overhead. Profit and live latency remain unmeasured. |
| What is actually ready? | Local source and a prepared cache for gateway build `cb4960b7` on the tested machine. | Other machines or mismatched builds may use the fallback. The app was not restarted or pushed. |

The retained evidence passed the source reconstruction and verification twice, including a readback after the original temporary control directory was removed. The [review record](evidence268/agents.json) contains 20 assignments across ten reviewers. The final sign-off is limited to the code and data checks below.

## 1. Why the previous worst startup rose

The 694.58 and 778.08 ms observations occurred in different trials. Their difference of **83.50 ms**, or **12.0%**, was a difference between two maxima. To locate the delay I matched each one to the other worker that took the same input in its own launch pair.

| Doc 267 group and pair | Control first file | Revised first file | Difference |
|---|---:|---:|---:|
| Basic under parallel tests, pair index 11 | 618.14 | 778.08 | +159.93 |
| Populated under parallel tests, pair index 15 | 694.58 | 474.68 | −219.90 |

For the first pair, **154.29 of the extra 159.93 ms elapsed before handling the first state**. The split was +81.13 ms from spawn to the first preload marker, +69.45 ms loading and setting up the worker, +3.71 ms to state arrival and +5.64 ms from state arrival to snapshot placement. In the slow arm the preload clock was 367.69 ms, the listener clock 686.60 ms and state start 692.90 ms. The whole state then took 93.56 ms, including work after placement. The host's overlapping median busy reading was 49.28% vs 76.31%. These are whole-machine counters. There is no per-thread scheduler or temperature trace proving a specific hardware cause.

Across all 192 earlier pairs, 97 had slower placement on the revised side. Of those, 51 had their largest increase in setup, 39 before the preload marker, and seven in state-to-file time. The listener marker was taken before the actual call to create the interface. The new test also records the return from that call, which separates construction from waiting for input.

[Original matched launch evidence](evidence267/vflatMatch.json) · [Other original peak](evidence267/vwideMatch.json) · [Reproducible phase analysis](../research/audits/launch268.py) · [Original method and workload timing reconstruction](evidence268/original.json)

## 2. Production changes and safeguards

### Starting the observer

1. **Skip one redundant process on a verified start.** Before a normal launch the recorder ran a separate Node process solely to check its version and CPU allowance. The old spawn clock excluded it. Offline preparation now records a successful multi-CPU check. Reuse requires the matching build cache, executable path, device, file identity, size, timestamp, CPU mask and minimum version. The Windows check requires a single processor group, unrestricted multi-CPU affinity and no CPU-rate flags in a queried job. Ambiguity takes the original path. Public preflight and every recovery still probe directly. The check does not establish future CPU speed.
2. **Prepare built-in modules only.** The optional Node startup image contains initial state for `fs`, `path`, `url`, `net` and `crypto`. The builder receives only the Windows root environment and a short built-in loader. It never receives worker source, market data, settings, live accounts, or credentials. The trading and observer sources load separately. An isolated empty-input test checks the actual worker. The prepared build and heap settings are validated before use. [Node 24 command-line support and its limitations](https://nodejs.org/download/release/latest-v24.x/docs/api/cli.html#--build-snapshot)
3. **Guard against corruption or replacement.** The launcher checks the file under a deny-write and deny-delete Windows handle. The manifest, executable and flags must match. A missing or malformed image, hash mismatch, write conflict, or missing handle owner keeps the normal compile-cache path. The digest checks accidental corruption. It does not authenticate a malicious replacement of a user's entire local cache. The first attempt alone can use the image. An early child exit takes a one-time immediate fallback after termination has been confirmed. Other restart backoff and the prohibition on overlapping workers remain. A failed OS process creation still follows normal exception handling.
4. **Keep the lock through shutdown.** The first implementation allowed the lock to close before the worker finished opening the image if shutdown interrupted launch. A generated test demonstrated the race. We now close it after the child exits. If exit remains unconfirmed, the recorder retains the lock through a later stop check. An initially open writer, invalid cache, failed child, ordinary stop, exception, timeout and later-confirmed exit were exercised. These changes do not acknowledge an unprocessed publication.

[Preparation and selection](../apex/observer_prepare.py) · [Worker lifecycle](../apex/evidence_recorder.py) · [Runtime cases](../tests/test_runtime268.py) · [Real child and file locks](../tests/test_delivery268.py) · [Stop and recovery cases](../tests/test_prepared268.py)

### While processing a publication

| Area | What changed | Evidence and limit |
|---|---|---|
| [Snapshot encoder](../apex/session_evidence.cjs) | Cache only a bounded list of recurring field labels. Recheck actual keys and values, omissions and order. | [244 checks](../tests/wire268.cjs) including Unicode, cycles, oversized objects and an actual own `__proto__` key. Schema lookups fell from 90,578 to 29,125 in 162 instrumented snapshots. |
| [Research history](../apex/static/insight-research.js) | Reuse common bisection work across premium targets. Skip a malformed non-array stock slot in display research to protect the rest of the publication. | [Boundary tests](../tests/research268.cjs). The earlier implementation could throw on JSON null. In 5,324 test cases, the projection calls fell from 425,038 to 336,617. Malformed tests compare against a reference with an empty slot, preserving other rows. |
| [Stock evidence](../apex/static/insight-stocks.js) | Use a validated ordered symbol map directly and reuse minute order and gap scale only for the exact marked history and cutoff. | [Held, sold and browser fixtures](../tests/stocks268.cjs). In repeated 40-update windows symbol normalization fell from 4,000 to 2,000. |
| [Flow evidence](../apex/static/insight-flows.js) | Share peer metadata and futures formatting, use existing ordered slots for seller detail. | [3,597 comparisons](../tests/flow268.cjs) including missing data. Futures formatting calls fell from 2,044 to 236. Isolated operation counts and elapsed time are different measures. |
| [Account depth](../apex/static/accounts254.js) | Compare the capped book before allocating a second copy. Reconstruct independent ladders when they are actually retained or journaled. | [848 publications](../tests/books268.cjs) matched 240 purchases and 240 sales. Ladder-pair allocations fell from 21,960 to 17,310. Quote, sweep, affordability and fee call counts matched. |

None of these changes alter the all-in rule, book selection, entry window, trigger, stop, price source, fees, queue timeout, publication frequency or snapshot commit boundary. The generated tests check those outputs for the cases exercised. The pre-existing Doc 266 cash-rounding discrepancy at ₹13,061.97 was reproduced on both versions and deliberately left unchanged in this latency work.


## 3. Results from starting the process

All times are milliseconds unless labelled otherwise. The left side of an arrow is the frozen Doc 267 worker and the right side the revised worker, except where the same source is explicitly compared with itself. P50 and P99 use nearest rank. The median paired change is computed from individual differences. It can disagree with a difference of marginal percentiles.

### Actual launcher, including the runtime check

These experiments run the Windows recorder's startup selection, private pipe and child with a generated 150-option state. The clock starts before runtime selection. It covers checking the image under lock, launching the worker below normal priority, and placing a complete first snapshot. All cache preparation was performed before timing. Each of the three groups uses 24 matched pairs, alternates first mover and checks the actual child command, snapshot digest, sequence and eight observer books. Importing the gateway, prior source labelling, opening a live broker connection and rendering the UI are outside this clock.

| Experiment | Stage | Pairs won | Median paired change | p50 | p95 | Maximum |
|---|---|---:|---:|---:|---:|---:|
| During suites | Runtime check | 24/24 | -395.10 | 409.17 → 16.65 | 471.99 → 29.94 | 535.77 → 32.12 |
| During suites | Through first marker | 23/24 | -267.95 | 790.20 → 501.29 | 854.97 → 581.05 | 920.38 → 661.38 |
| During suites | File visible | 24/24 | -496.67 | 1293.84 → 790.55 | 1413.41 → 911.55 | 1480.25 → 1293.74 |
| During suites | First callback complete | 24/24 | -500.07 | 1307.34 → 802.02 | 1428.36 → 927.13 | 1490.02 → 1322.47 |
| During suites | First state only | 12/24 | +0.05 | 132.16 → 127.37 | 168.39 → 175.70 | 181.37 → 433.06 |
| During repeated suites | Runtime check | 24/24 | -446.46 | 468.77 → 18.13 | 543.02 → 30.17 | 544.67 → 41.24 |
| During repeated suites | Through first marker | 24/24 | -311.27 | 841.58 → 551.94 | 968.93 → 643.23 | 987.31 → 645.11 |
| During repeated suites | File visible | 24/24 | -565.93 | 1444.16 → 869.10 | 1694.16 → 994.34 | 1697.32 → 1019.62 |
| During repeated suites | First callback complete | 24/24 | -571.15 | 1464.76 → 881.33 | 1711.45 → 1006.19 | 1714.07 → 1032.02 |
| During repeated suites | First state only | 11/24 | +1.63 | 151.12 → 146.08 | 185.00 → 179.03 | 188.16 → 187.65 |
| After suites | Runtime check | 24/24 | -121.94 | 126.06 → 5.59 | 255.53 → 8.88 | 354.39 → 45.57 |
| After suites | Through first marker | 22/24 | -95.79 | 231.91 → 136.28 | 338.89 → 284.23 | 450.35 → 482.90 |
| After suites | File visible | 23/24 | -163.03 | 360.07 → 202.46 | 597.01 → 344.52 | 754.55 → 593.28 |
| After suites | First callback complete | 23/24 | -163.34 | 362.66 → 205.38 | 602.44 → 346.82 | 759.11 → 596.94 |
| After suites | First state only | 11/24 | +1.19 | 31.49 → 30.44 | 83.40 → 47.55 | 166.57 → 65.04 |

**What was saved.** In the two blocks overlapping the broad regression suites the earlier worker first ran a separate Node probe. Median paired savings through placement were 496.67 ms and 565.93 ms. In the second block P50 for the probe itself fell **468.8 → 18.1 ms**. Only 11 of 24 first states were faster in that block. That distinction matters. Avoiding process and initialization work did most of the saving. The second block used the final shutdown guard, and the first preceded it.

Across those two blocks the first file exceeded one second in 47 of 48 baseline and two of 48 revised runs. From the end of runtime selection it was still earlier in 42 of 48 pairs. Neither result guarantees the first calculation will be fast. In the largest revised outlier (arrivalBusy, trial 13), the first state increased from 123.25 to 433.06 ms, with 404.34 ms between state entry and the file becoming visible. Overall the file arrived at 1,293.74 ms against 1,480.25 ms. No matching host trace was collected for those two arrival groups.

After the broad tests finished, the full launch P50 improved **360.07 → 202.46 ms**, with 23/24 earlier placements. In the exception, trial 21, the runtime check saved 112.26 ms but the state began 243.17 ms later and first placement slipped from 335.68 to 593.28 ms. Overall, 71 of 72 were earlier, including 47 of 48 with the final shutdown correction. The arrival checks all matched their paired output bytes. The first group used an earlier build, with output digest prefix `ad62e3c6`. The final two groups shared prefix `11981080`. The worker clock for the generated state was fixed, and the log was open before timing.

[Full-clock measurement](../research/audits/arrival268.py) · [First busy run](evidence268/arrivalBusy.json) · [Busy rerun](evidence268/arrivalRecheck.json) · [After other tests](evidence268/arrivalQuiet.json)

### Same boundary as Doc 267

The next 384 launches start at child creation. This excludes the separate Node probe and the Python image validation. Each arm gets its own prepared compile cache. A private built-in image is prepared for the revised child only. Match groups use adjacent temporary copies under concurrent regression work. Basic means the generated Windows-shaped state. Populated includes the extra order and option evidence. The remaining six groups are measured after the broad suites. The total through first return includes processing after first placement. Windows MHz is a machine-wide median for the group.

| Test | Earlier file | p50 | p95 | Peak | Through first return, peak | Aggregate MHz |
|---|---:|---:|---:|---:|---:|---:|
| [vflat](evidence268/vflat.json) | 16/24 | 222.33 → 198.22 | 589.34 → 573.00 | 991.61 → 684.13 | 1002.38 → 692.50 | 1437 |
| [vwide](evidence268/vwide.json) | 21/24 | 225.56 → 181.96 | 464.23 → 417.05 | 474.21 → 448.11 | 477.02 → 451.09 | 1658 |
| [vflatMatch](evidence268/vflatMatch.json) | 23/24 | 782.93 → 617.80 | 880.75 → 657.35 | 916.58 → 733.04 | 930.75 → 748.09 | 585 |
| [vwideMatch](evidence268/vwideMatch.json) | 23/24 | 819.10 → 653.60 | 937.61 → 767.27 | 966.03 → 960.35 | 982.59 → 975.30 | 580 |
| [logFlat](evidence268/logFlat.json) | 21/24 | 216.37 → 167.11 | 427.45 → 329.17 | 440.40 → 330.87 | 443.51 → 333.60 | 1492 |
| [logWide](evidence268/logWide.json) | 18/24 | 224.16 → 179.57 | 313.20 → 397.63 | 429.85 → 414.19 | 433.66 → 420.36 | 1581 |
| [reverseFlat](evidence268/reverseFlat.json) | 21/24 | 252.22 → 197.68 | 508.99 → 331.42 | 642.65 → 544.44 | 653.60 → 547.68 | 1413 |
| [reverseWide](evidence268/reverseWide.json) | 15/24 | 259.12 → 235.13 | 775.60 → 789.72 | 966.52 → 858.42 | 1001.32 → 870.40 | 922 |

**Pooled result.** The worker placed the first snapshot earlier in **158 of 192 pairs**, including 82 of 96 when the original ran first and 76 of 96 with the order reversed. P50 / P95 / P99 / maximum went from **258.95 / 880.75 / 966.52 / 991.61** to **212.90 / 686.18 / 858.42 / 960.35 ms**. The paired median saving was 52.43 ms. Setup saved 64.32 ms at the paired median, whereas reaching the preload marker added 18.36 ms. The state itself added 2.24 ms. These medians cannot be summed.

**Where the longer waits remain.** Placement over 500 ms rose from 57 to 59, while over 750 ms fell from 46 to four. P95 rose in logWide and reverseWide. Across the 34 slower pairs, the largest extra interval was before the preload marker in 21, in setup in two and between state start and placement in 11. The revised maximum in vwideMatch pair 4 was 32.36 ms slower than its own control. The state started 46.55 ms earlier, yet needed 78.91 ms more to place the file. Scoring and books grew by 29.85 and 22.44 ms respectively. In the worst relative loss, reverseFlat pair 16, 307.97 of 323.55 ms extra arose before the state. Median host speed during that pair fell from about 1,709 to 483 MHz.

**Which baseline to use.** Today's 960.35 ms maximum is 182.28 ms higher than Doc 267's 778.08 ms maximum. The unchanged version also reached 991.61 ms in this run. The same source reached 778.08 ms in the earlier run. Subtracting peaks across runs mixes build effects with a large change in host conditions. The new paired results include every group. Worker process exit, which follows the publication, peaked at 1,066.91 → 1,083.16 ms.

**Direct comparison to the two groups behind the original question.** In vflatMatch and vwideMatch alone, placement was earlier in 46/48 pairs, with median saving 169.93 ms. P50 moved 797.01 → 639.76, P95 927.99 → 733.04 and peak 966.03 → 960.35. Setup was faster in all 48. The first handler peak still rose 186.50 → 225.95. Earlier Doc 267 traces recorded battery operation and the new launch traces recorded AC. Neither those labels nor different processor counters establish a hardware cause.

### Isolating the memory and speed cost

Keeping the revised worker identical, I started 24 pairs with and without the built-in image. The heap limit was **144 MiB** in both probes. The image added **12.56 MiB** at the median of paired differences in peak resident memory. P50 peak resident memory rose 53.48 → 66.02 MiB in this one-publication experiment. All 13 output file digests matched in each of 48 measured launches. Working memory over an entire session is outside this experiment.

The first file was earlier in 21/24 pairs, a median paired saving of **51.42 ms**. P50 fell 236.89 → 182.14 ms, while P95 rose 407.60 → 488.42 and the maximum rose 418.98 → 597.93. In pair 11, the first preload marker itself rose 83.0 → 426.2 ms. The earlier typical placement comes with a real memory cost and longer waits in some launches. The image took 957.75 ms to generate and occupied 14,360,054 bytes in this independent experiment, outside the startup clock. The main Windows path also verifies its image before launch.

[Runtime-only comparison](../tests/loader268.cjs) · [Measured processes](evidence268/loader.json) · [Launch clocks](evidence268/launch-analysis.json)

## 4. Trading-session processing

The callbacks start after process creation. Even a large reduction in worker startup time cannot be counted as faster trading decisions. Tests send synthetic publications in sequence. They do not run a market tape.

### Clock-paced tests

The two external 4 Hz blocks used native Windows delivery to a private worker and a test dashboard reader. Stage and CPU traces added instrumentation and ran during the regression workload. At 5 Hz the test used a direct pipe. The first, second and both columns refer to the first two snapshot-producing callbacks and the maximum of their sum within a trial. Held includes the entry. The other phase columns are maxima.

| Test | First max | Second max | Both max | Entry max | Held max | Sale max | Last max | p95 | p99 | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 Hz, stage clocks | 157.67 → 174.61 | 62.50 → 87.51 | 220.16 → 213.32 | 44.63 → 10.51 | 76.16 → 20.24 | 10.53 → 7.89 | 8.40 → 7.68 | 44.63 → 28.62 | 157.67 → 174.61 | 157.67 → 174.61 |
| 4 Hz, external clocks | 93.28 → 24.88 | 37.24 → 11.02 | 130.52 → 31.24 | 7.36 → 8.23 | 80.99 → 16.49 | 15.21 → 9.43 | 9.97 → 15.97 | 18.65 → 8.60 | 80.99 → 20.63 | 93.28 → 24.88 |
| 4 Hz, external repeat | 35.43 → 25.24 | 12.79 → 14.67 | 41.55 → 32.44 | 19.31 → 13.06 | 19.31 → 16.20 | 6.62 → 57.47 | 5.65 → 9.31 | 12.79 → 11.65 | 44.39 → 25.24 | 45.80 → 57.47 |
| 5 Hz, direct | 114.96 → 19.75 | 21.00 → 7.96 | 125.58 → 26.18 | 8.05 → 8.45 | 18.66 → 13.57 | 7.39 → 11.90 | 9.11 → 11.29 | 6.54 → 7.26 | 18.66 → 11.90 | 114.96 → 19.75 |
| 4 Hz, CPU trace | 189.36 → 155.24 | 63.17 → 52.92 | 252.53 → 208.16 | 11.10 → 64.65 | 39.40 → 78.85 | 9.09 → 83.76 | 34.86 → 38.64 | 36.20 → 64.65 | 189.36 → 155.24 | 189.36 → 155.24 |

In the first external block P99 fell 80.99 → 20.63 ms. In the second it fell 44.39 → 25.24 ms. Only one of the eight revised 4 Hz external sales exceeded 10 ms, yet that one increased the repeat peak. [Repeat, trial index 2, sequence 68](evidence268/repeat-win.json) reached the handler after 2.08 ms. The file was visible 57.13 ms into a 57.47 ms callback. The external trace does not separate the calculation from the write. The other seven revised sales were between 5.45 and 9.93 ms.

In the separate under-load [CPU trace](evidence268/scores.json), entry took 64.65 ms with about 62 ms of thread time. The worst sale took 83.76 ms with about 78 ms of thread time. Calculation used 47.38 ms (16.17 scoring, 26.16 books including learning), snapshot work 19.24 ms, of which 11.88 was serialization. Thread CPU is coarsely quantized. This evidence points to substantial CPU work within that sale. It does not identify the cause of the independent 57.47 ms sale. The original 5 Hz callback P99 improved, while its P95, entry and sale maxima increased.

**End-to-end checks.** In the 24 Windows trials all 49 sequence numbers per trial agreed at publication, handoff, handler and test reader. In the four direct-pipe trials the worker accepted 211 per trial. In those 2,020 callbacks, all eight above 100 ms were first callbacks, four per build. Zero of 1,992 subsequent callbacks exceeded 100 ms. This is a handler threshold. The time waiting to start can grow too. Repeat external P99 from commit to handler start rose 1.59 → 9.12 ms, and in the loaded diagnostic groups a subsequent control callback twice finished over 100 ms from commit. A file does not have to be replaced on every callback. Each Windows trial placed 15 snapshots and each direct trial placed 45.

### Correcting the timing of delivery

The original 5 Hz sender and worker used wall time in separate processes. Subtracting publisher lateness from handler lateness yielded **396 impossible negative intervals out of 844** (211, 185, 0, 0 by run). The constant synthetic offset cancels in that subtraction. The wall readings cannot measure transport reliably. The previously reported callback durations used a local elapsed timer and remain available.

The [additional test](../tests/clock268.cjs) records monotonic nanoseconds immediately before writing the input, on the state line at handler entry and at return. It also times the producer's write and drain. All 844 new publications respected monotonic ordering, even though the two wall readings produced 187 more negative differences. No old times were adjusted. Order was reversed in the [second block](evidence268/clock-reverse.json) after the [first](evidence268/clock.json).

| 5 Hz, generated | Pairs | P50 | P95 | P99 | Peak |
|---|---:|---:|---:|---:|---:|
| Write start to state handler | 422 | 0.58 → 0.56 | 1.69 → 1.39 | 4.53 → 3.55 | 11.44 → 14.76 |
| Write start to return | 422 | 2.43 → 2.44 | 9.08 → 7.44 | 21.34 → 16.22 | 64.69 → 89.34 |
| While held, including entry, to return | 182 | 2.38 → 2.24 | 8.36 → 8.40 | 16.24 → 18.54 | 19.77 → 89.34 |
| Producer write and drain | 422 | 0.24 → 0.24 | 0.92 → 0.67 | 2.57 → 1.49 | 11.19 → 14.01 |

Time to the handler includes framing and processing the anchor line. Producer wait overlaps the other clocks. Do not sum them. The test starts at the write, excludes upstream quote processing and ends before any browser render. The biggest revised delay was sequence 152, two logical updates after entry. It reached the handler after 5.42 ms. Transfer of 90,550 bytes took 2.10 ms, close 0.82 ms and replacement 7.47 ms. The extra test does not break down the rest of the computation. The two entry maxima moved 9.64 → 14.39 ms and the two sale maxima 9.06 → 10.73 ms, too few for stable tail estimates.

### Shared-heap stress

| Context | Pairs | Median | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| All | 14652 | 6.07 → 6.06 | 35.93 → 36.19 | 51.66 → 52.45 | 189.02 → 211.40 | 8 → 9 |
| 8 options | 4884 | 5.22 → 5.18 | 18.04 → 17.79 | 39.24 → 39.48 | 72.80 → 81.97 | 0 → 0 |
| 150 options | 9768 | 7.72 → 7.73 | 39.26 → 39.24 | 56.09 → 57.99 | 189.02 → 211.40 | 8 → 9 |
| Before entry | 1980 | 6.24 → 6.28 | 39.55 → 39.66 | 57.20 → 58.97 | 95.23 → 89.09 | 0 → 0 |
| Buy only | 38 | 25.61 → 20.45 | 65.99 → 69.99 | 67.77 → 72.08 | 67.77 → 72.08 | 0 → 0 |
| Held after entry | 5902 | 5.76 → 5.77 | 32.34 → 31.82 | 46.58 → 46.35 | 69.01 → 81.65 | 0 → 0 |
| Sale only | 38 | 17.97 → 17.18 | 60.35 → 53.18 | 82.38 → 62.83 | 82.38 → 62.83 | 0 → 0 |
| After sale | 6694 | 6.24 → 6.22 | 37.31 → 37.70 | 53.42 → 55.10 | 189.02 → 211.40 | 8 → 9 |

Across **14,652 paired observations**, P99 increased **51.6612 → 52.4519 ms**, or 0.7907 ms. Using the control cutoff of 51.6612 ms, exceedances rose 146 → 157, with only 37 in common. Updates above 100 ms increased 8 → 9. All 17 overlapped recorded GC, and none occurred on the same publication on both arms. The worst observations were in the 150-option populated group, **189.02 → 211.40 ms**, overlapping 155.02 and 184.96 ms of GC. Fifteen of the 17 were populated 2 Hz inputs. The 211.40 ms callback at index 433 in rich trial two did not write a snapshot. That delay cannot be fixed by optimizing the snapshot writer. The harness shares a heap across builds and retains its generated inputs. GC may run during a different callback from the one that caused the pressure. The overlap is not a time saving that can be subtracted.

At 1,776 warm pairs overlapping Python tests, P99 rose **65.45 → 66.89 ms** and the peak fell **98.14 → 85.89 ms**. None exceeded 100 ms. Host counters changed substantially during testing. Consecutive controls and interleaving limit that problem but do not eliminate garbage collection, file-system and processor differences. Outside the 1,776 Python-overlap pairs, the remaining 12,876 had P99 of 45.42 → 44.75 ms. The pooled result includes all groups. In 15 of 38 trials P99 was lower on the revised side. The number above 200 ms rose from zero to one.

| Test | Warm pairs | p50 | p95 | p99 | Peak | Entry peak | Held peak | Sale peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| python-150@1 | 888 | 25.65 → 25.05 | 47.35 → 48.76 | 65.45 → 67.68 | 95.23 → 85.89 | 67.77 → 69.99 | 69.01 → 75.14 | 58.18 → 48.55 |
| sustained-150@1 | 888 | 31.42 → 31.72 | 51.24 → 51.81 | 65.90 → 66.89 | 98.14 → 83.10 | 65.99 → 72.08 | 67.76 → 77.05 | 60.35 → 53.18 |
| normal-8@1 | 222 | 6.67 → 6.85 | 30.95 → 30.47 | 50.56 → 55.68 | 57.16 → 68.30 | 15.77 → 11.92 | 57.16 → 64.66 | 9.04 → 7.87 |
| normal-150@1 | 222 | 7.32 → 7.41 | 18.43 → 18.32 | 30.92 → 31.19 | 47.12 → 48.09 | 14.63 → 11.85 | 47.12 → 31.19 | 16.15 → 15.51 |
| normal-8@5 | 1110 | 1.78 → 1.71 | 12.86 → 11.58 | 22.64 → 25.65 | 48.59 → 59.66 | 15.65 → 13.41 | 35.21 → 52.70 | 18.41 → 16.72 |
| normal-150@5 | 1110 | 2.56 → 2.58 | 13.96 → 13.01 | 25.12 → 26.85 | 62.63 → 105.97 | 19.83 → 16.72 | 42.98 → 36.39 | 8.99 → 8.03 |
| cpu-150@1 | 888 | 17.61 → 17.67 | 38.59 → 38.94 | 58.53 → 59.44 | 76.96 → 81.59 | 28.65 → 36.86 | 64.41 → 65.68 | 56.37 → 62.83 |
| rich-150@1 | 444 | 12.58 → 12.78 | 40.92 → 37.86 | 74.55 → 66.33 | 82.38 → 75.20 | 45.60 → 30.86 | 65.02 → 66.33 | 82.38 → 50.95 |
| rich-150@2 | 888 | 9.19 → 9.21 | 35.78 → 37.89 | 98.92 → 89.09 | 189.02 → 211.40 | 25.30 → 42.59 | 61.73 → 81.65 | 30.98 → 27.23 |
| packed-150@2 | 888 | 7.78 → 7.61 | 25.39 → 26.19 | 46.15 → 46.57 | 92.21 → 77.23 | 27.32 → 41.07 | 60.78 → 70.36 | 16.18 → 18.07 |
| packedflat-150@5 | 2220 | 2.64 → 2.60 | 14.61 → 14.07 | 30.84 → 28.98 | 49.89 → 77.30 | 35.44 → 38.75 | 44.75 → 52.11 | 21.33 → 20.74 |
| packedflat-8@1 | 444 | 6.14 → 6.19 | 17.31 → 15.70 | 40.78 → 40.58 | 70.04 → 56.23 | 17.31 → 15.17 | 17.31 → 16.24 | 13.87 → 13.73 |
| exit8-8@1 | 1776 | 6.66 → 6.69 | 22.74 → 24.55 | 45.73 → 44.30 | 72.80 → 81.97 | 36.68 → 35.56 | 59.87 → 50.24 | 39.16 → 31.12 |
| opposite-150@5 | 1110 | 2.52 → 2.52 | 14.05 → 12.95 | 26.76 → 22.90 | 145.13 → 67.51 | 19.10 → 20.55 | 33.68 → 22.90 | 9.98 → 9.53 |
| opposite-8@5 | 1110 | 1.60 → 1.60 | 9.79 → 9.29 | 16.64 → 17.53 | 55.72 → 46.86 | 12.10 → 15.05 | 55.72 → 24.79 | 11.41 → 12.60 |
| opposite-150@1 | 222 | 6.50 → 6.77 | 20.15 → 19.92 | 28.20 → 42.73 | 47.74 → 44.31 | 10.96 → 16.01 | 33.88 → 43.36 | 11.15 → 11.89 |
| opposite-8@1 | 222 | 7.21 → 6.81 | 15.78 → 16.93 | 20.62 → 26.94 | 29.91 → 43.78 | 6.72 → 9.69 | 29.91 → 43.78 | 11.77 → 12.37 |

### Independent Node heaps

The next three tables keep runtime flags the same to isolate the changed observer code. The processes receive generated clocks at 1, 2, 4 or 5 Hz, but the driver advances at full speed. They are separate from clock-paced Windows delivery. Ten logical seconds are processed and verified as warm-up. Nothing was removed from paced or startup results.

| 150-option fixture | Warm pairs | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Populated first block, 1 Hz | 444 | 10.51 → 10.95 | 25.64 → 41.91 | 46.86 → 66.92 | 74.71 → 142.31 | 0 → 2 |
| Populated first block, 2 Hz | 888 | 9.37 → 6.61 | 35.32 → 20.27 | 48.39 → 37.55 | 85.67 → 86.61 | 0 → 0 |
| Basic, 5 Hz | 2220 | 2.88 → 3.02 | 16.20 → 16.78 | 32.31 → 30.35 | 56.52 → 55.27 | 0 → 0 |
| Populated after suites, 1 Hz | 444 | 12.51 → 12.97 | 40.99 → 50.20 | 80.87 → 72.84 | 90.84 → 81.71 | 0 → 0 |
| Populated after suites, 2 Hz | 888 | 7.56 → 7.81 | 24.02 → 26.41 | 44.00 → 50.15 | 81.68 → 73.44 | 0 → 0 |

| Counterbalanced repeat | Warm pairs | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Populated 1 Hz | 444 | 12.21 → 10.61 | 31.98 → 36.95 | 44.37 → 53.11 | 70.94 → 69.88 | 0 → 0 |
| Populated 2 Hz | 888 | 8.91 → 6.89 | 29.67 → 21.11 | 42.23 → 37.34 | 73.04 → 62.38 | 0 → 0 |
| Basic 5 Hz | 2220 | 1.98 → 1.81 | 11.52 → 11.38 | 20.62 → 20.48 | 43.47 → 49.38 | 0 → 0 |

In the first isolated 1 Hz group P99 rose **46.86 → 66.92 ms**. Two revised warm callbacks exceeded 100 ms. Both were in the same trial, revised worker first. The 142.31 ms held state at index 64 wrote exactly 108,637 bytes on both sides. Transfer alone rose **1.30 → 62.90 ms**, while encoding fell **7.98 → 7.67 ms**. This state had no candidate table, so the revised candidate-label cache was not used. The 104.79 ms update at index 140, after exit, included 36.42 ms calculating and 22.95 ms in the snapshot stage. Another 31.09 ms fell outside the six state clocks, including work the outer clock can see on the anchor line. Neither callback overlapped recorded GC. At the same indices in the other order the revised times were 9.42 and 12.23 ms. These are above the fifth-highest observation that sets P99 in a sample of 444. They explain the peak. Other samples also contributed to the P99 shift.

The 1 Hz gain in maximum time in the counterbalanced repeat coexists with a higher P99 (44.37 → 53.11). The populated 2 Hz P99 rose after the suites, then fell in the counterbalanced repeat (42.23 → 37.34). The basic 5 Hz repeat had P99 of 20.62 → 20.48 with a higher maximum, 43.47 → 49.38. The repeat changes test order. It cannot undo the earlier slower runs.

The alternating harness gives each independent worker the same input, rotating first mover and waiting for completion. The first block runs identical control code twice. The same publication can have different costs when the scheduler or garbage collector intervenes.

| Separate alternating workers | Warm pairs | Median change | Faster | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 Hz same code / all | 888 | -0.016 | 467 | 4.73 → 4.74 | 9.12 → 9.02 | 11.20 → 11.92 | 29.47 → 18.93 | 0 → 0 |
| 2 Hz same code / writing | 446 | +0.021 | 219 | 6.87 → 6.82 | 9.91 → 9.91 | 12.47 → 13.00 | 29.47 → 18.93 | 0 → 0 |
| 2 Hz same code / noWrite | 442 | -0.020 | 248 | 2.30 → 2.26 | 3.55 → 3.47 | 4.38 → 4.35 | 9.54 → 11.65 | 0 → 0 |
| 2 Hz populated / all | 888 | -0.000 | 444 | 7.58 → 7.52 | 27.35 → 26.65 | 39.10 → 38.46 | 68.66 → 64.31 | 0 → 0 |
| 2 Hz populated / writing | 446 | +0.030 | 220 | 10.66 → 10.84 | 30.34 → 32.73 | 48.96 → 45.02 | 68.66 → 64.31 | 0 → 0 |
| 2 Hz populated / noWrite | 442 | -0.006 | 224 | 3.63 → 3.60 | 10.45 → 10.45 | 20.55 → 17.12 | 25.13 → 22.08 | 0 → 0 |
| 4 Hz populated / all | 1776 | -0.061 | 974 | 5.73 → 5.64 | 25.08 → 23.38 | 40.80 → 33.92 | 77.59 → 79.63 | 0 → 0 |
| 4 Hz populated / writing | 446 | -0.127 | 250 | 13.44 → 13.19 | 36.30 → 33.00 | 59.19 → 66.37 | 77.59 → 79.63 | 0 → 0 |
| 4 Hz populated / noWrite | 1330 | -0.045 | 724 | 4.22 → 4.20 | 10.53 → 10.83 | 21.14 → 20.15 | 40.80 → 35.48 | 0 → 0 |
| 5 Hz basic / all | 2220 | +0.011 | 1066 | 2.54 → 2.62 | 14.91 → 14.83 | 30.96 → 34.56 | 50.46 → 59.21 | 0 → 0 |
| 5 Hz basic / writing | 446 | +0.010 | 222 | 7.67 → 7.82 | 30.96 → 34.56 | 44.94 → 48.11 | 50.46 → 59.21 | 0 → 0 |
| 5 Hz basic / noWrite | 1774 | +0.011 | 844 | 2.04 → 2.03 | 6.85 → 7.34 | 12.13 → 12.20 | 29.40 → 19.27 | 0 → 0 |

With independent, alternating workers and common runtime flags, P99 improved at 2 and 4 Hz. At 5 Hz it rose from 30.96 to 34.56 ms and the peak rose from 50.46 to 59.21 ms. No callback in those 4,884 warm pairs crossed 100 ms. The two same-code arms already differed at P99 (11.20 vs 11.92 ms). This is one control for variation, too little to set a universal tolerance. At 4 Hz, the subgroup writing files went the other way, 59.19 → 66.37 ms. At each rate the sign of the median difference flipped with first mover. In both common-runtime 5 Hz sequential groups (four trials), the second arm always had the lower P99 and higher whole-machine median MHz. That association does not establish causality.

### Testing the built-in image during trading

The first six rows compare Doc 267 with the candidate and its startup image. In the last three rows both arms run the revised code and only the second uses the image. The series preserve identical input order and the ordinary maximum heap settings. Only the first process launch normally uses the image, so the common-runtime comparison above also matters for recovery.

| Runtime experiment | Rate | Warm pairs | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sequential, updated image vs old build | 2 Hz | 888 | 7.54 → 8.27 | 25.06 → 30.91 | 44.77 → 64.13 | 71.91 → 95.49 | 0 → 0 |
| Sequential, updated image vs old build | 4 Hz | 1776 | 4.91 → 6.74 | 24.18 → 30.26 | 52.52 → 56.26 | 108.50 → 103.33 | 1 → 1 |
| Sequential, updated image vs old build | 5 Hz | 2220 | 2.06 → 2.00 | 12.25 → 11.61 | 24.31 → 25.83 | 57.78 → 56.23 | 0 → 0 |
| Alternating, updated image vs old build | 2 Hz | 888 | 8.71 → 8.76 | 34.07 → 34.57 | 59.41 → 62.22 | 127.92 → 78.30 | 1 → 0 |
| Alternating, updated image vs old build | 4 Hz | 1776 | 6.21 → 6.10 | 25.53 → 26.28 | 58.54 → 50.97 | 83.95 → 90.21 | 0 → 0 |
| Alternating, updated image vs old build | 5 Hz | 2220 | 3.12 → 3.09 | 16.10 → 16.18 | 30.92 → 30.56 | 59.37 → 59.54 | 0 → 0 |
| Alternating, identical new source | 2 Hz | 888 | 9.21 → 9.20 | 32.65 → 32.97 | 70.03 → 65.35 | 81.48 → 99.05 | 0 → 0 |
| Alternating, identical new source | 4 Hz | 1776 | 5.63 → 5.62 | 23.68 → 23.92 | 52.39 → 54.70 | 75.80 → 115.07 | 0 → 1 |
| Alternating, identical new source | 5 Hz | 2220 | 2.71 → 2.69 | 14.15 → 13.94 | 34.23 → 32.94 | 64.04 → 75.01 | 0 → 0 |

All three sequential tests with the image had higher revised P99. In the alternating tests with the image, P99 was higher at 2 Hz, lower at 4 and 5 Hz. With identical new code, adding the image improved P99 at 2 and 5 Hz but increased it at 4 Hz and increased all three maxima. The 4 Hz image-only outlier (150@4r, index 628) used 53.65 ms in serialization, with 33.31 ms of collection observed across the 115.07 ms callback. The data transfer took 2.03 ms. There were four observations over 100 ms across the nine experiments, two per arm. These trials show a first-publication benefit alongside mixed session costs. They do not justify promising a lower P99 at every frequency.

### File and CPU outliers

| Experiment | Writes / build | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Shared / open on thread | 8446 | 0.72 → 0.71 | 2.11 → 2.10 | 3.14 → 3.17 | 8.04 → 21.98 | 0 → 0 |
| Shared / data transfer | 8446 | 0.40 → 0.40 | 1.33 → 1.35 | 2.44 → 2.26 | 26.05 → 15.37 | 0 → 0 |
| Shared / close | 8446 | 0.15 → 0.15 | 0.53 → 0.53 | 0.79 → 0.82 | 1.95 → 3.38 | 0 → 0 |
| Shared / three calls combined | 8446 | 1.26 → 1.25 | 3.95 → 3.90 | 6.03 → 5.98 | 29.23 → 23.74 | 0 → 0 |
| Shared / full write interval | 8446 | 1.37 → 1.36 | 4.27 → 4.24 | 6.49 → 6.50 | 29.56 → 24.11 | 0 → 0 |
| Shared / replace and commit | 8446 | 1.26 → 1.25 | 4.38 → 4.52 | 6.67 → 6.57 | 29.96 → 30.90 | 0 → 0 |
| Separate / open on thread | 2226 | 0.64 → 0.61 | 1.87 → 1.90 | 3.21 → 3.17 | 5.44 → 4.99 | 0 → 0 |
| Separate / data transfer | 2226 | 0.35 → 0.32 | 1.08 → 1.04 | 1.77 → 1.98 | 2.67 → 62.90 | 0 → 0 |
| Separate / close | 2226 | 0.13 → 0.12 | 0.47 → 0.43 | 0.77 → 0.81 | 1.86 → 1.52 | 0 → 0 |
| Separate / three calls combined | 2226 | 1.12 → 1.06 | 3.33 → 3.26 | 5.60 → 6.01 | 7.87 → 65.59 | 0 → 0 |
| Separate / full write interval | 2226 | 1.21 → 1.15 | 3.67 → 3.58 | 6.04 → 6.52 | 10.32 → 65.88 | 0 → 0 |
| Separate / replace and commit | 2226 | 1.15 → 1.10 | 4.21 → 3.84 | 6.74 → 7.28 | 29.83 → 13.97 | 0 → 0 |
| Paced 5 Hz / open on thread | 90 | 0.00 → 0.00 | 0.00 → 0.00 | 1.08 → 0.50 | 1.08 → 0.50 | 0 → 0 |
| Paced 5 Hz / data transfer | 90 | 0.18 → 0.25 | 0.41 → 0.39 | 0.86 → 0.43 | 0.86 → 0.43 | 0 → 0 |
| Paced 5 Hz / close | 90 | 0.06 → 0.06 | 0.18 → 0.11 | 0.23 → 0.15 | 0.23 → 0.15 | 0 → 0 |
| Paced 5 Hz / three calls combined | 90 | 0.26 → 0.31 | 0.59 → 0.53 | 1.75 → 0.67 | 1.75 → 0.67 | 0 → 0 |
| Paced 5 Hz / replacement | 90 | 0.35 → 0.36 | 1.19 → 0.71 | 2.64 → 0.94 | 2.64 → 0.94 | 0 → 0 |

The P99 of the shared data-transfer step fell 2.44 → 2.26 ms, even as the maximum open grew 8.04 → 21.98 ms. In the separate workers, transfer peaked at 62.90 ms. No narrow file clock here reproduces the earlier 1.414 s stall. Data transfer, close, replacement and a prepared open on a different turn are different costs. The failure tests deliberately delayed a file open by 1,387 ms and allowed six callbacks to return before the delayed open returned. They check the synchronous fallback and availability, without moving the commit boundary.

**Host evidence.** Aggregate median frequency was 2,128 MHz over the two initial same-source comparisons, 665 MHz in the concurrent Python stress block, 583 MHz across the two matched launch groups, and 1,454 MHz over the six later launch groups. The median reported limit was 100% and median limit flag zero in those groups. The [Windows event count](evidence268/processor-event.json) found no matching processor-power event 37 during the query interval. Those readings cannot exclude scheduler contention, power management, storage interruptions or temperature effects. Changing firmware, forcing a CPU frequency or raising the observer above the trading process would go beyond what this evidence supports.

## 5. Acceptance and review

| What was checked | Result | What it establishes |
|---|---|---|
| Broad Python checks | 543 passed twice | Two complete executions of the selected regression set, before and after the shutdown correction. |
| JavaScript scenarios | 92 programs passed twice, including all 87 retained from Doc 267 | Same results across both runs for each of the five new programs. |
| Python runtime and recovery | 46 passed, then 36 selected checks and six existing launcher cases passed | These groups overlap. The shutdown tests include the image lock after an unconfirmed exit. |
| Failure and journal checks | Seven injected failures, nine delayed-open publications, 211 journal inputs | Normal, delayed and error paths in isolated directories. Three distinct entry destinations and three sale destinations were checked. |
| Original paced clocks | 1,176 Windows and 844 direct-pipe publications, 1,010 per build in total | Every expected sequence appeared. All ten skip or error counters checked were zero. The test reader polls shared state and does not render the real browser UI. |
| Follow-up clocks | 844 more direct-pipe publications | Separate forward and reversed orders, positive send-to-return time, same checks of counts and order. |
| Eight observer books | Enabled and checked separately from the account journal | Six accounts each bought 975 units once and sold in the direct-pipe fixture. Eight active book streams do not imply eight fills. |
| All-in accounting | 848 matched account steps including 240 buys and 240 sales | Same fill and cost outputs under the tested cash, quote and depth inputs. No change to deployed sizing or capital. |
| Installed build | Empty-input offline preparation, followed by a check of effective launch options | Verified runtime and image available here. Starting the application or exercising the actual live feed was outside scope. |

A successful pipe write proves the producer handed off bytes. The tests also checked accepted publication counts and actual sequence numbers or output hashes, as applicable. They cannot prove that a broker delivered every market tick, that a future child cannot crash after taking data, or that a live UI rendered every price. The latest-state shared slot is unchanged. No live process, power profile, deployment, GitHub repository or trading parameter was changed. No historical replays were run. Offline preparation writes a local cache for this installed build.

### Ten reviewers, two rounds each

| Reviewer | First task | Second task |
|---|---|---|
| 1 | Reconstruct the two Doc 267 peaks and pair each with its own control. | Independently check all current launch groups and identify any slower tail. |
| 2 | Reduce schema work in the snapshot encoder. | Trace the two long 1 Hz updates and test mutated or malformed readings. |
| 3 | Remove repeated target projections. | Check sparse packets and fix the JSON-null stock-row failure. |
| 4 | Evaluate Node loading alternatives and measure built-in images. | Check effective heap limit, settings isolation, corrupted files and process memory. |
| 5 | Reduce repeated peer and futures calculations. | Verify reconnect, quote age and held-to-sold transitions with mutated inputs. |
| 6 | Avoid repeated depth copies while keeping independent fills. | Recheck all-in cash limits, simultaneous comparisons and recovery. |
| 7 | Reuse only validated stock and minute data. | Recheck clock transitions, stale quotes, output mutation and missing rows. |
| 8 | Test current executable and processor conditions. | Reproduce lock release during shutdown, test the repair and later-confirmed exit. |
| 9 | Reproduce an image changed between selection and open, then test the lock and fallback. | Audit paced delivery, lost-sequence and file-handling evidence. |
| 10 | Reconstruct prior results and check the original matrix. | Independently challenge the final assertions and aggregate calculations. |

The agent pool allowed three agents at a time beside the coordinator. The [recorded milestones](evidence268/agents.json) distinguish their findings from automated test output. The [job intervals](evidence268/timing.json) include preliminary experiments. These do not contribute to the headline unless explicitly included.

### Reproduction and limitations

1. Run `py -3.13 -B research/audits/check268.py` from the project root to reconstruct the previous source in temporary storage and recheck the measured receipts. This command uses no tape and launches no trading session. See [verification code](../research/audits/check268.py) and [additional controls](../research/audits/supplement268.py).
2. Review [the seven production changes](evidence268/source.json), [42 source hashes](evidence268/sources.json), the [reverse patch](evidence268/restore-control.patch), [JS results](evidence268/verifiedJS.json), [second JS pass](evidence268/rerunJS.json), [Python and launcher tests](evidence268/python.json), and [fault injections](evidence268/independent.json). Hashes normalize source line endings. Study identifiers change with the source.
3. Compare [37 original workload definitions](evidence268/workloads.json), [extra measurements](evidence268/additional.json), [four follow-up commands](evidence268/followup.json), [actual command record](evidence268/verifiedCommands.json), [phase register](evidence268/all-phases.md), [pooled rank calculations](evidence268/new-p99.json), [trial sensitivity](evidence268/sensitivity.json), [file clocks](evidence268/file-calls.json), [tails](evidence268/tails.json), [updated 2/4/5 Hz analysis](evidence268/current.json) and [summary](evidence268/summary.json). The 211-row register covers the inherited groups. The additional launch and independent-worker controls are separate.
4. The [first instrumented Windows pilot](evidence268/pilots.json) used two preload scripts and selected the ordinary fallback. That caught a harness discrepancy. All comparison arms now assert their expected runtime. The initial busy arrival and both instrumented Windows groups preceded a Python shutdown-only correction. The CPU and stage groups carried gateway label `39e5e1a9`. All four external Windows groups used `cb4960b7`. Both arms shared the gateway label. Their worker source identities are listed separately. The [earlier source manifest](evidence268/beforeStopGuard/sources.json) differs only in the recorder. The revised code holds the lock through process cleanup. The worker code and launch selection were unchanged. The full Python and JavaScript suites and the launcher test were repeated. No failing timing was replaced with a faster repeat.
