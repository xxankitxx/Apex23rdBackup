# 240 · Ten-option peaks, processor slowdown and live observer delivery

30 December 2026 IST · ApexOptions · Local working tree after [Doc 239](239_EIGHT_OPTION_LATENCY_AND_HELD_TRADE_VERIFICATION_30DEC.md)

**Verdict.** With a dashboard reader active, the wait before sending a ten-option held update fell from 192.914 to 58.591 ms at p95. The handler peak on the same generated cadence fell from 20.555 to 19.180 ms. The independent ten-option stress peak **increased from 25.558 to 37.444 ms**, and the alternating peak reached **41.251 ms**. The workload and host slowdown have been investigated together. I could reduce redundant work and delivery wait. I could not establish or remove a physical CPU limit, eliminate all tail pauses or certify live losslessness.

The [six production changes](evidence240/delta.patch) are local. No historical replay, broker connection, live app launch, Git push, deployment, battery pause, firmware, power profile or priority change. No change to strategy decisions, all-in sizing, execution prices, allocation, thresholds, routing or trading hours. No account was disabled. The tests use generated data and existing diagnostic logs.

## 1. Why 27.734 became 34.190 ms

I checked the 2,784 held timings per build in [Doc 239 first order](evidence239/burst1.json) and [reverse order](evidence239/burst2.json). Each of four processes contributed 696 warmed held updates. The increase was 6.456 ms or 23.28%. These are **different generated instants in a detached observer**. Neither is a measurement of buyer entry latency or exchange-to-screen latency.

| Evidence | Earlier worker | Doc 239 |
|---|---:|---:|
| Maximum, generated index / pipe sequence | 27.734 ms, 484 / 970 | 34.190 ms, 784 / 1570 |
| Generated clock | 10:02:01 | 10:03:16 |
| Same input in the other three workers, ms | 7.928, 4.689, 5.476 | 15.961, 5.180, 4.790 |
| Calls above 20 ms in each worker | 0, 1, 3, 0 | 21, 3, 0, 2 |
| Median of four maxima | 20.255 ms | 24.402 ms |
| Median of six lighter neighbours | 5.104 ms | 5.417 ms |
| Rank of neighbour median, slowest first | 2 / 692 | 12 / 692 |

Both peaks had slow neighbours. At 784 the three preceding and three following lighter calls had a median nearly five times the typical 1.125 ms local median for that build. All 26 updated calls above 20 ms were full seconds. The timing includes the anchor and state lines. For sequence 1570 the state-only summary recorded 33.9 ms. Rounded components were parse 0, file inputs 1, calculation 5, **research 15**, detail 2 and **snapshot 10** ms. The snapshot includes 4 encoding, 3 writing and 3 replacing. The earlier worker's summary retained its peak from a different, pre-warm-up event at sequence 722. It has no stage breakdown specifically for 970.

### The workload genuinely changed

[Section-level measurement](evidence240/sections.json) used the exact generator and checked the entire snapshot sequence against the archived Doc 239 hash. At the later peak the expansion event had already occurred at index 720, and the book contained seven still-visible events on each of eight depth ladders. Ten option rows are present. Eight have depth.

| Generated snapshot | 484 | 784 | 1004 |
|---|---:|---:|---:|
| Complete encoded bytes | 54,371 | **112,964** | 56,411 |
| Active order-book events | 0 | **56** | 0 |
| Order-book records, bytes | 1,913 | **51,217** | 1,913 |
| Queue summary, bytes | 2,994 | **9,158** | 2,999 |

The books and queue explain 55,468 of the 58,593 additional bytes, about 95%. The worker must update event ages, execution evidence, responses and visible quantities. All 56 stay visible. The larger snapshot makes the calculation more exposed to a slow period. Size alone does not explain 34.190 ms. The same index on the final build took 7.833, 5.030, 4.644 and 5.999 ms in the independent runs. Doc 239 also completed it in under 9 ms in each new independent run.

A separate [three-encoder test](evidence240/encoder.json) verified identical complete bytes against plain JSON at all 301 checkpoints. At 784 it measured 1.223 ms for the prior encoder, 1.379 for the current one and 2.782 for plain JSON. When I added the section-size inspection, the respective figures were 2.344, 17.751 and 6.073 ms. This one-off pause also occurred outside normal processing. The first test's 174 held snapshots gave p95 1.563 → 1.478 ms, maximum 4.993 → 5.222. The second gave p95 3.002 → 3.168, maximum 4.268 → 17.751. Inspection timings are diagnostic only.

I separately tested two alternatives that hand-assemble the changing fields of repeated book events. Across [run one](evidence240/pulse1.json) and [run two](evidence240/pulse2.json), 520 samples per method gave p95 2.099 ms for the current implementation versus 1.959 and 2.019 ms. Both alternatives increased the pooled maximum from 5.424 to 6.468 and 6.347 ms. They remain in the test only. There is no evidence that changing JSON escaping or suppressing book records would solve the system-wide stalls.

## 2. Processor investigation

[Four-session summary](evidence240/host.json) from [host240.py](../research/audits/host240.py). I selected existing host minutes starting between 09:15 inclusive and 15:30 exclusive and joined engine metrics by monotonic minute. The frequency is the Windows total-processor Actual Frequency sample, aggregated by minute. A 600 MHz dividing line describes the logs only.

| December 2026 | Host minutes | Minutes below 600 MHz | AC / battery samples in those minutes |
|---|---:|---:|---:|
| 23 | 375 | 244 | 2,869 / 41 |
| 24 | 357 | 224 | 2,216 / 457 |
| 28 | 375 | 317 | 3,775 / 0 |
| 29 | 375 | 242 | 2,887 / 1 |

The longest uninterrupted low-frequency stretches on the 29th ran 11:29:31–12:33:28, 12:42:30–13:52:29 and 14:14:35–15:30:27. The last minute extends past the selection cutoff. All three spans were entirely on AC. The 1,601 and 1,054 ms held pauses in Doc 239 fall inside the first of those stretches.

| 29 Dec, median across matched minutes | Below 600 MHz | At least 1,200 MHz |
|---|---:|---:|
| Reported clock | 462 MHz | 2,128 MHz |
| CPU busy | 59.1% | 13.1% |
| Processor queue | 1 | 1 |
| Available memory | 6,820 MB | 7,172 MB |
| Disk response | 0.405 ms | 0.247 ms |
| Median engine publication p95 | 59.262 ms | 5.915 ms |
| Median engine loop p95 | 163.285 ms | 19.825 ms |

These are medians of minute summaries using the average of the two middle values for an even count. Doc 239 used nearest rank, accounting for a slight numerical difference. The rough product of busy percentage and processor performance divided by 100 has minute medians 15.916 vs 15.816. That is a descriptive proxy, with different cores and workloads, not a measure of equal work. Extra runnable tasks or low RAM alone are weak explanations. The engine and detached processes both slowed. Every minute on the 29th had a median performance limit of 100%.

**Current machine evidence.** The active Windows plan was High performance, with maximum processor state 100% on both AC and battery. No Dec 29 processor-firmware limiting event was found in the queried log. ACPI temperature data was unavailable and the Dell BIOS attribute provider denied access. The observed plan today cannot establish every setting from the earlier session. Dell documents [thermal settings that can reduce processor speed](https://www.dell.com/support/kbdoc/en-us/000133195/system-temperature-on-a-dell-inspiron-xps-vostro-latitude-and-precision-laptop-is-high-when-using-cpu-intensive-applications) and [adapter recognition problems that can reduce performance](https://www.dell.com/support/kbdoc/en-us/000125337/identify-ac-adapter-damage-on-dell-systems). Neither condition was established here. AC connectivity does not identify adapter wattage. There is no basis to disable protection, force clocks, elevate the observer above the engine or flash firmware.

**Fresh trace.** During the [instrumented comparisons](evidence240/probe.json), 54 host samples were on AC, with 1,700 MHz on the Windows Processor Frequency counter, 614–1,767 MHz actual, 100% limit, zero limit flags and package power 8.79–9.73 W. These are total or package readings over intervals. They do not establish a specific core frequency or a fixed power cap. In 5,568 warmed held updates, **all 48 above 20 ms** had an immediately subsequent fixed-work probe at least 1.5 times that process's median. Only 1,141 of all 5,568 met this criterion. Four of the 48 had observed garbage collection overlap. A fixed-work probe outside the timed call can also be interrupted. These associations locate broad slow periods without distinguishing firmware, scheduling and heat.

**Storage.** [Windows NTFS Event 170](evidence240/ntfs.json) shows D: volume-wide cached synchronous write maxima of 1,209.485 ms in the hour ending 10:42 and 131.727 ms in the hour ending 11:42. File flush maxima reached 233.815 ms by 14:42. These measurements cover all applications and cannot assign a particular pause to Apex. Writes and atomic replacements still count in all observer timings. I retained every receipt, retry and snapshot boundary.

## 3. What changed in the local build

1. **Delivery.** [gateway.py](../apex/gateway.py) sends an in-process wake hint when its existing state reader sees a new commit. [evidence_recorder.py](../apex/evidence_recorder.py) checks its own validated reader, independently of the tab. No payload is forwarded from the browser path. Hints cannot accumulate in an unbounded queue. The event clears before reading so a newer commit during a blocked write stays signalled. With no tab, a missed hint or a failed notification the 200 ms poll remains. This shortens observation delay. If the previous reader missed an intermediate publication, a paper observer can now see it. Observer timing and which real states become visible can therefore change. The engine, publisher, fast quote socket, feed and live trading decisions receive no signal from this code.
2. **Held premium computations.** [insight-research.js](../apex/static/insight-research.js) shares the fee basis, exact held quote and remaining time within a single sample. When the same quote object gives the same unrounded full-size execution price as the displayed bid, the target and cost rows can share six searches. Different sweep prices retain all twelve searches. Independent output arrays are preserved. Missing, stale, invalid and true-fill paths remain distinct.
3. **Scoring.** [insight-model.js](../apex/static/insight-model.js) derives the two lists of counted fields from frozen rules, reuses the existing rounding routine with its near-tie fallback, avoids rebuilding switch names and skips the cross-strike map when there is only one held reading. Weights and thresholds are unchanged.
4. **Snapshots and receipts.** [session_evidence.cjs](../apex/session_evidence.cjs) reuses bytes for four immutable S/R rank arrays. Mutable points or levels take the ordinary JSON route. Only common metadata within one account family in one publication is serialized once. Each account receives its own append and failure handling. Current clocks, events and account results are independent.
5. **Host diagnosis.** [host_perf.py](../apex/host_perf.py) now collects the Windows processor frequency, utility, limit flags and package power where supported, alongside the existing counters. It persists a compact time-aligned sample series, preserving unknown values and flag masks. One existing 5-second supervisor query and one minute write remain. There is no additional live poller. The five-second sample helps locate a sustained restriction. It cannot resolve every short interruption.

## 4. Timings with a dashboard reader and independent fallback

[Transport evidence](evidence240/pace.json) · [Driver](../research/audits/paced240.py). Each of five cases ran in old, new, new, old order. The driver used the corresponding Python recorder, production state reader function and Node worker. A generated latest-state source replaced market shared memory. A local thread simulated the tab's 50 ms state reads. The no-tab control omitted that thread. The test uses 4 Hz over 12 seconds. The normal engine's public state interval is 0.5 seconds in [engine_main.py](../apex/engine_main.py). Direct price quotes follow a different stream. The larger case adds 22 prior trades and inert JSON for a 137 KiB message.

Each held column has 40 updates per build per case. Wait is scheduled availability to Python send start on a single monotonic clock. Handler is the separate Node state callback, excluding the anchor line and pipe transport. Do not add the two percentiles. They do not measure browser paint time.

| Held input | Wait median | Wait p95 | Wait peak | Handler p95 | Handler peak |
|---|---:|---:|---:|---:|---:|
| 10 rows | 95.506 → 24.928 | 192.914 → 58.591 | 196.151 → 60.032 | 12.958 → 11.787 | 20.555 → 19.180 |
| 8 rows | 96.129 → 19.893 | 186.886 → 59.146 | 191.153 → 59.605 | 7.601 → 6.192 | 11.880 → 8.371 |
| 150 rows | 89.097 → 8.865 | 189.552 → 54.484 | 198.027 → 56.291 | 7.929 → 9.569 | 17.169 → 12.264 |
| 8 at 137 KiB | 92.367 → 24.349 | 185.864 → 48.723 | 186.108 → 51.574 | 6.362 → 7.697 | **11.979 → 16.236** |
| 10 with no tab | 91.733 → 85.758 | 191.644 → 194.635 | 210.537 → 210.167 | 7.926 → 7.574 | 31.073 → 10.809 |

Across the four active-reader cases, 160 held updates per build gave pre-send p95 **187.517 → 55.865 ms**. The first held update's worst wait went 93.311 → 59.109 ms and the first sale's worst wait 60.897 → 41.483 ms. The ten-row handler median rose 1.361 → 1.867 ms. The median of the individual tab-read p95 values rose 0.048 → 0.081 ms. This is a small measured cost on the public state reader. The fast quote pump is untouched. All 980 generated states were received in sequence, with eight account clocks, no observer gaps and complete before/signal/fill/sale evidence.

## 5. Accelerated measurements and exceptions

The [driver](../research/audits/observer240.py) uses the Doc 239 generator, isolated real files and the same Node flags. Each fresh worker receives 1,201 generated publications, with 301 checked snapshots. Exclude 480 warm-up calls. Held measurements cover indices 480 through 1175. The first sale is index 1176. The flat case covers all 721 warmed calls. Results in ms use nearest-rank percentiles. A/B order was reversed and every trial is retained.

| Test | n per build | Median | p95 | p99 | Peak | Above 20 ms |
|---|---:|---:|---:|---:|---:|---:|
| Independent 10 held | 2,784 | 1.300 → 1.336 | 6.343 → 7.238 | 10.430 → 13.124 | **25.558 → 37.444** | 1 → 4 |
| Independent 8 held | 2,784 | 1.314 → 1.183 | 7.693 → 5.797 | 12.945 → 8.935 | 24.712 → 16.075 | 1 → 0 |
| Independent 150 held | 2,784 | 1.692 → 1.875 | 6.878 → 7.825 | 10.933 → 15.177 | **25.210 → 32.575** | 3 → 5 |
| Independent 8 flat | 2,884 | 1.299 → 1.306 | 7.070 → 7.380 | 10.952 → 12.678 | **19.834 → 35.208** | 0 → 1 |
| Alternating 10 held | 2,784 | 1.367 → 1.391 | 6.715 → 7.317 | 12.206 → 13.416 | **26.873 → 41.251** | 7 → 5 |
| Alternating 8 held | 2,784 | 1.559 → 1.571 | 8.920 → 9.020 | 16.570 → 16.443 | 41.110 → 33.372 | 11 → 9 |

[Independent first](evidence240/ten1.json) · [Independent reverse](evidence240/ten2.json) · [Alternating first](evidence240/alt1.json) · [Alternating reverse](evidence240/alt2.json).

* **37.444 ms** occurred at 1004. The 56 events were absent, yet encoding took about 15 ms, with 2 ms writing and 2 ms replacing. End-to-end snapshot work was about 18 ms using unrounded intervals. The identical update took 0.539 and 2.107 ms for encoding alone in the two component tests. The independent first-sale peak improved 20.338 → 8.267 ms at ten rows.
* **41.251 ms** occurred at 716, before the first 180-second breakout. Its paired worker took 10.478 ms there. The state summary reports 12 ms calculation, 6 sampling, 4 detail and 18 snapshot, including 7/6/5 for encode/write/replace. The alternating first-sale maximum increased 12.736 → 17.773 ms at ten rows. Alternation swaps execution order every 24 updates. It does not equalize the exact processor conditions of two calls.
* The separately instrumented ten-row result was p95 11.618 → 10.015 ms and peak 65.415 → 30.238 ms. The eight-row result was p95 8.027 → 7.385 and peak 47.584 → 40.352 ms. These include instrumentation and are excluded from the table. They do not cancel out the uninstrumented regressions. The signed direction of the worst change depends on the run. Neither a hard ceiling nor an across-the-board reduction is established.

## 6. Integrity and reproducibility

* [297 Python checks](evidence240/pytest.txt), [34 Node and offline browser suites](evidence240/node.txt), [equivalence output](evidence240/equivalence.txt), and [72 all-in affordability boundaries](evidence240/boundary.txt) passed. Against 6769ee83 the protected engine, feed, table, rules, prediction code, live defaults and configuration syntax matched. The [current patch](evidence240/delta.patch) is relative to the dirty working tree as received for Doc 240.
* [Wake and stall tests](../tests/test_observer_wake240.py) verify failure isolation, duplicate/late/lost hints, reconnects, stop during waits, partial reads and alternating independent readers. One deliberately pathological stall held the observer inside its first flush while 512 new public states were written. The tab saw every committed state and **1,536 of 1,536 raw feed packets** drained in order with zero errors or drops. The observer read sequence 2 then 1026, skipping 511 intermediate states by design of the single latest-state slot. The wake hint cannot reconstruct overwritten states. It is incorrect to equate 980/980 in the paced test with guaranteed delivery under arbitrary stalls.
* [Sampler](../tests/sample240.cjs) checked 100 held samples and 1,200 call marks, including same-price and deeper-sweep cases. [Snapshot tests](../tests/snap240.cjs) verified 132 cases and 16 account receipts including same-second events. Earlier coverage added 360 samples, 121 irregular microstructure windows, 750 changing ladders, 136 snapshot comparisons and the offline browser suite. [Host tests](../tests/test_host240.py) cover missing sensors and time alignment. The 56 full workers matched Doc 239 on inputs, all eight accounts, full checkpoint bytes, normalized journal files and trade stages. Each source tag was verified separately before normalization.
* [Source hashes](evidence240/sources.json) · [Evidence hashes](evidence240/SHA256SUMS) · [Verifier](../research/audits/verify240.py). The verifier reconstructs the starting source from this patch in a private location. It does not start any trading program. The original files must retain their exact bytes. Node v24.22.1, Python 3.13 and Windows were used. Local Playwright and Chrome were available.

~~~powershell
py -3.13 -B research/audits/verify240.py
$ref = Join-Path $env:TEMP ("doc239-" + [guid]::NewGuid())
py -3.13 -B research/audits/verify240.py --reference $ref
py -3.13 -B research/audits/observer240.py $ref "$ref/ten1.json" ten held wide flat
py -3.13 -B research/audits/observer240.py $ref "$ref/ten2.json" ten held wide flat --reverse
py -3.13 -B research/audits/observer240.py $ref "$ref/alt1.json" ten held --matched
py -3.13 -B research/audits/observer240.py $ref "$ref/alt2.json" ten held --matched --reverse
py -3.13 -B research/audits/observer240.py $ref "$ref/probe.json" ten held --trace --matched
py -3.13 -B research/audits/paced240.py $ref "$ref/pace.json"
py -3.13 -B research/audits/encode240.py $ref "$ref/sections.json"
py -3.13 -B research/audits/pulses240.py "$ref/pulse.json"
py -3.13 -B research/audits/host240.py "$ref/host.json"
node tests/sample240.cjs "$ref/apex/static"
node tests/snap240.cjs $ref
py -3.13 -B research/audits/boundary229.py 6769ee83
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_gateway236.py tests/test_fast_quotes233.py tests/test_eight_observer233.py tests/test_ops169.py tests/test_recorder_24dec.py tests/test_mend_python_25dec.py tests/test171_ipc.py tests/test172_continuity.py tests/test172_feed.py tests/test_session_evidence_168.py tests/test_ideas185_account_integrity.py tests/test_opportunity234.py tests/test_premium232.py tests/test_sr_pair230.py tests/test_sr_level_books_29dec.py tests/test_install.py tests/test_snapshot237.py tests/test_live_price236.py tests/test_page_25dec.py tests/test_page188.py tests/test_ui_layout.py tests/test_live_card_25dec.py tests/test_observer_wake240.py tests/test174_host.py tests/test_laptop_24dec.py tests/test_host240.py
~~~

The first encoding trial recorded three index breakdowns. The inspection script now records six to include the later outliers and breakout. The pulse experiment uses two in-memory variants and does not change production. The host script reads the local performance logs. The NTFS data came from the Windows operational log, event 170, restricted to volume D: on 29 December. No device identifiers, trading tape or credentials are required for the saved-evidence verifier.

**Remaining uncertainty.** A future live session must distinguish the supervisor clock, engine publication, observer receipt and browser paint. Dashboard delivery improved substantially in isolation. The ten-row handler tail and the physical source of sustained low processor frequency remain open. The code is not certified free of spikes or missed exchange ticks.
