# 264 · Why the 100 ms count rose and what changed in the observer

2 January 2027 · Windows · Generated inputs only · No historical replay

**Fewer slow updates in the main stress comparison, with several regressions still present.** The revised observer crossed 100 ms 14 times against 26 on the frozen Doc 263 build. The separate-process comparison went the other way, 3 → 6. Post-sale work, allocation and retention were reduced. Isolated ordering and account checks passed. The results do not establish a 100 ms ceiling or a general live speedup. The largest remaining pause was 1.414 seconds in a generated post-sale callback under concurrent load.

## 1. The six extra breaches in Doc 263

The earlier comparison was Doc 262 against Doc 263. The new comparison freezes Doc 263 as its control. All numbers in this section refer to **the earlier comparison**. They describe complete observer callbacks with generated input. Engine tick processing, the UI and network latency have different clocks.

[Every crossing and its paired measurement](evidence264/tails.json) · [Reconstruction code](../research/audits/tails264.py) · [Original records](evidence263/workloads.json)

| Where the observer was in the generated position | Doc 262 | Doc 263 | Change |
|---|---:|---:|---:|
| Before the buy | 1 | 0 | −1 |
| Buy publication | 1 | 1 | 0 |
| Holding, excluding buy | 3 | 3 | 0 |
| Sale publication | 0 | 0 | 0 |
| Later publications through session close | 7 | 14 | +7 |
| **Total above 100 ms** | **12** | **18** | **+6** |

* There were 14,652 matched warm inputs in 38 trials across 11 files. Each trial omits its first ten logical seconds from the warm count. The excluded callbacks remain in the raw results. The original breach rate went from **0.082% to 0.123%**, an increase of 0.041 percentage points. Only **two** inputs exceeded 100 ms on both sides. Ten crossed on the older side alone and sixteen on the newer side alone.
* Every crossing was in a 150-option trial. The populated 2 Hz runs moved from six to nine. The second CPU-load run moved from zero to two. The buffered populated case moved from zero to one. The two orders of ordinary 5 Hz moved in opposite directions and cancelled out. The remaining groups had the same counts.
* Collection intervals intersected **10 of 12** and **16 of 18** callbacks. In ten and fifteen respectively the measured overlap was at least as long as the excess over 100 ms. Counts with zero observed overlap stayed at two. Across **all** warm updates the number intersecting a collection actually fell from 958 to 919, while total overlapping time grew from 9,037 to 9,844 ms. The longest overlap rose from 116.11 to 213.05 ms. Summed overlap is elapsed time inside callbacks. Some of those intervals can also include scheduling and I/O waits.
* The largest updated callback took **239.10 ms** on publication index 790 after the sale, including 213.05 ms overlapping collection. The populated 2 Hz callback at index 374 took **234.09 ms**, including about 170 ms of overlap. At the same time pooled median improved from 8.450 to 8.376 ms and p99 worsened from 66.901 to 67.247 ms. A typical callback and the longest pause answer different questions.

### Why does the timing move?

The original [comparison](../tests/pressure259.cjs) keeps two module graphs and the generated future text together under one 96 MiB old-generation limit. It pays for parsing two complete inputs, scoring them twice and validating snapshots. The first update can create garbage that gets collected during the second. Reversing who goes first helps measure this effect. It cannot assign garbage to a single build. Snapshot checks and fixture preparation also allocate outside the clock. A stall under this workload is real. Its attribution to one code change requires independent evidence.

I retained the same workload and added [separate-process checks](../tests/isolate264.cjs). Each build gets its own fresh Node process with the 96/16 MiB settings and eager compilation. The parent creates generated files in a private directory. The worker reads one input at a time before starting its clock. The output digest covers the length and bytes of every snapshot in order, including repeated ones. The journal comparison excludes only the method identifier, which is checked separately. This changes heap sharing, fixture allocation, process lifetime, file access and compilation together. It cannot isolate the effect of a single flag.

## 2. Work removed from the observer

Ten assignments ran in batches, six for implementation and four for independent checks. Each implementation was compared with the frozen tree. The figures below describe particular mechanisms and fixtures. None is an estimate of live latency saved.

| Path | Change retained | Focused check |
|---|---|---|
| [Stocks](../apex/static/insight-stocks.js) | Combine passes over ranked contributions, preserve summation order and share side-independent leadership and minute-order work within one publication. Each side keeps its own output. | [240 reads](../tests/stock264.cjs) with 52 held and 134 full-window readings. Leadership calls 832 → 520, minute-order calls 428 → 268. |
| [Flow and OI](../apex/static/insight-flows.js) | Retain only contract identity metadata for validated wide observer inputs. Recheck every token, side, strike, key, expiry and list position. Rebuild quote maps with fresh prices. Replace the OI list on new polls and resets so an older prepared view retains its original window. | [454 views](../tests/flow264.cjs) including 142 post-sale publications. Labels built 22,058 → 3,758, distinct OI windows 154 → 61. [Independent checks](../tests/indflow264.cjs) cover aliases, deferred evaluation and mutation. |
| [Scoring](../apex/static/insight-model.js) | Allocate score and quote fields together. Avoid a pin search only where no retained frame can precede the trigger. Old trades still count toward the three-row limit. | [130 frames and 1,534 candidate entries](../tests/model264.cjs) including 88 post-sale frames. Fill checks 175 → 91. |
| [Eight paper books](../apex/static/sr-paper.js), [levels](../apex/static/sr-level-books.js) and [premium lab](../apex/static/premium-lab.js) | Remove temporary stream keys and wrappers, repeated scenario ordering and cutoff construction. Account balances, ladders, execution and rules remain independent. | [382 publications, 3,056 account checks and two sales](../tests/book264.cjs). |
| [Sale history](../apex/session_evidence.cjs) | Older held readings retain the fields needed for delayed sale records and totals. Published values and the current reading retain their original objects. | [272 generated rows](../tests/record264.cjs), four sales and append retries. Four sampled histories reached 38,789 reading objects before and 3,232 after. This counts references to distinct objects, with no conversion to heap bytes. |
| [Chart encoding](../apex/session_evidence.cjs) | Reuse private UTF-8 bytes for the stable prefix of the rolling chart. Rebuild on identity mismatch and encode the mutable tail. | [1,129 checks and 1,020 rolling comparisons](../tests/snapshot264.cjs). Characters sent to Buffer.write at the first full shift 45,784 → 339. [Boundary review](../tests/boundary264.cjs) covers 262,143–262,145 bytes and delayed sales. |

[JS receipts](evidence264/verifiedJS.json) · [Independent test receipts](evidence264/independent.json) · [Changed source hashes](evidence264/source.json) · [Control reconstruction patch](evidence264/restore-control.patch)

The review also found two pre-existing behaviors. Views for the same poll share nested levels, and a prior-lean field depends on evaluation of the earlier poll. No production consumer was found mutating those levels. The checks use equal consumption order and cover delayed readers. These behaviors remain part of the existing interface. Changing the prior-lean semantics would alter scoring.

## 3. Frozen Doc 263 against the integrated build

All paired values below are **frozen → revised**, in milliseconds. A lower value is faster. Both sides accept every generated publication. A timed callback includes an anchor line and a state line. Phase timestamps begin inside the state callback. Some phases are nested. CPU time and collection time must never be added to elapsed time.

| Warm phase | Pairs | Median | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| All cases | 14,652 | 7.01 → 6.86 | 42.75 → 41.97 | 66.94 → 61.63 | 2,137.10 → 1,414.08 | 26 → 14 |
| 8 options | 4,884 | 5.86 → 5.76 | 22.85 → 22.57 | 43.39 → 42.18 | 150.01 → 112.97 | 1 → 1 |
| 150 options | 9,768 | 8.83 → 8.70 | 47.99 → 46.68 | 71.67 → 65.00 | 2,137.10 → 1,414.08 | 25 → 13 |
| Before entry | 1,980 | 6.30 → 6.34 | 44.34 → 41.64 | 65.68 → 63.05 | 92.43 → 74.31 | 0 → 0 |
| Entry only | 38 | 21.65 → 20.30 | 78.88 → 66.65 | 80.49 → 85.39 | 80.49 → 85.39 | 0 → 0 |
| Holding, excluding entry | 5,902 | 6.26 → 6.21 | 35.23 → 35.71 | 54.21 → 54.37 | 150.01 → 112.97 | 3 → 2 |
| Sale only | 38 | 28.08 → 25.28 | 68.54 → 84.80 | 127.97 → 132.12 | 127.97 → 132.12 | 1 → 1 |
| Post-sale through close | 6,694 | 7.86 → 7.70 | 47.22 → 45.96 | 71.86 → 64.90 | 2,137.10 → 1,414.08 | 22 → 11 |

The 26 → 14 reduction is **46.2% fewer breaches in this matched run**. The 150-option count accounts for all twelve fewer. The **same Doc 263 code** had 18 in the earlier run, then 26 as the frozen side here. Exposure to processor contention, collector timing, shared test memory and file delays differs between runs. No cross-run percentage is a reliable estimate of a live speedup.

The over-40 count fell from 878 to 859. Over-200 **increased from three to four**. Above 100 ms, GC overlap fell from 23 to nine, while the count without observed overlap grew from three to five. Overlap summed over all warm callbacks fell from 8.75 s to 8.08 s. The independent 8-option tests show why to retain both orders. The 5 Hz peak rose 51.6 → 57.8 in the ordinary order and fell 58.6 → 51.4 in reverse.

### Where the remaining spikes went

* **File writes under Python load.** In [swap](evidence264/swap.json), trial 1, the frozen worker at index 196 took 2,137.10 ms. About 1,918 ms was in the write interval, 176 ms in replacement and 31 ms charged to the thread overall. At index 205 the revised worker took 1,414.08 ms, including 1,386 ms in the write interval and about 1,391 ms charged to the thread overall. Their peers took about 37 and 31 ms. Neither overlapped a recorded collection. These are real temporary-directory writes. The actual observer uses its configured data folder. The [host counters](evidence264/host-swap.json) do not identify the cause of individual file waits. Windows thread CPU counters are coarse and the write interval also wraps cancellation of any pending replacement. I preserved the atomic save, retry and durability behavior. A faster return without a readable checkpoint would be misleading.
* **Wide 2 Hz.** The populated test had 14 → 8 breaches but its largest revised pause reached 292.85 ms at index 456. It overlapped a 258.44 ms collection while system-wide frequency sampled about 295 MHz. A second peak at index 407 took 239.22 ms including 223.28 ms of overlap. The buffered populated run had two → zero breaches. Storing the exact same future input in buffers changes memory pressure. It is a sensitivity test, never a replacement for the adverse result.
* **Trade exits.** On 23 of 38 sales the revised handler was faster, with a paired median difference of roughly −0.30 ms. With 38 values, p95 is the second-largest and p99 is the maximum. On the revised slowest sale the frozen peer took about 38 ms. This was in the sustained Python test, with 36 ms in books, 23 ms in scoring, 20 ms in sampling and 23 ms in serialization. On the slowest frozen sale the revised peer took about 46 ms. Neither peak overlapped a measured collection. No rule skipped an exit.
* **Held 8-option peaks.** Both builds had one breach in the repeated entry and sale fixture, on different held inputs. The old maximum included 129.87 ms replacing a snapshot. The revised maximum included 59.15 ms in the write interval. A faster score alone cannot remove these delays.
* **No hidden exclusions.** No strategy function, risk limit, position size, order, price, charge, freshness check, cadence or queue policy was relaxed. Peak waits are included as measured. Host clock values are interval estimates across the machine. These data cannot prove thermal throttling, a physical disk fault, security scanner activity or a missed broker tick.

### Shared-heap comparisons by workload

| Test | Warm pairs | p50 | p95 | p99 | Peak | Entry peak | Held peak | Sale peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| python-150@1 | 888 | 30.68 → 29.65 | 58.01 → 56.10 | 74.97 → 69.64 | 2137.10 → 1414.08 | 80.49 → 66.34 | 91.81 → 71.03 | 127.97 → 45.83 |
| sustained-150@1 | 888 | 36.42 → 35.83 | 67.80 → 64.31 | 84.82 → 81.67 | 120.70 → 132.12 | 78.88 → 66.65 | 111.99 → 73.64 | 65.66 → 132.12 |
| normal-8@1 | 222 | 9.49 → 9.58 | 37.19 → 36.68 | 53.04 → 46.86 | 64.13 → 73.81 | 19.49 → 13.69 | 46.99 → 51.90 | 11.68 → 11.49 |
| normal-150@1 | 222 | 7.80 → 7.61 | 28.54 → 29.07 | 37.41 → 50.95 | 81.98 → 57.05 | 13.49 → 10.48 | 81.98 → 44.76 | 15.65 → 15.33 |
| normal-8@5 | 1110 | 2.26 → 2.23 | 14.29 → 14.16 | 27.45 → 26.34 | 51.61 → 57.83 | 23.48 → 19.80 | 43.53 → 35.56 | 15.84 → 14.14 |
| normal-150@5 | 1110 | 3.17 → 3.11 | 17.03 → 15.22 | 40.22 → 37.12 | 179.84 → 76.51 | 20.76 → 21.51 | 79.72 → 54.45 | 19.57 → 19.21 |
| cpu-150@1 | 888 | 20.12 → 19.88 | 51.10 → 49.73 | 72.88 → 67.46 | 299.97 → 77.88 | 39.60 → 30.25 | 71.95 → 64.49 | 58.18 → 51.11 |
| rich-150@1 | 444 | 15.01 → 14.76 | 48.77 → 48.21 | 73.20 → 66.38 | 91.57 → 98.89 | 23.46 → 29.03 | 73.20 → 75.69 | 53.14 → 44.83 |
| rich-150@2 | 888 | 11.86 → 11.43 | 50.92 → 45.95 | 114.74 → 99.11 | 215.59 → 292.85 | 65.91 → 40.20 | 79.92 → 112.94 | 68.54 → 52.12 |
| packed-150@2 | 888 | 9.69 → 9.56 | 35.90 → 39.45 | 71.23 → 64.52 | 103.23 → 98.46 | 67.31 → 85.39 | 103.23 → 98.46 | 63.40 → 84.80 |
| packedflat-150@5 | 2220 | 2.40 → 2.30 | 12.35 → 12.05 | 24.81 → 21.86 | 85.60 → 58.25 | 22.55 → 19.11 | 54.18 → 46.64 | 25.90 → 22.68 |
| packedflat-8@1 | 444 | 8.68 → 8.55 | 31.53 → 33.20 | 45.27 → 43.60 | 61.03 → 54.69 | 11.59 → 14.79 | 44.80 → 53.59 | 33.83 → 38.58 |
| exit8-8@1 | 1776 | 7.29 → 7.16 | 24.95 → 25.25 | 47.06 → 46.98 | 150.01 → 112.97 | 29.27 → 21.47 | 150.01 → 112.97 | 52.70 → 48.89 |
| opposite-150@5 | 1110 | 3.64 → 3.38 | 19.30 → 17.83 | 41.28 → 41.72 | 141.78 → 217.46 | 22.97 → 27.49 | 52.39 → 50.83 | 11.59 → 10.65 |
| opposite-8@5 | 1110 | 2.65 → 2.45 | 15.52 → 15.53 | 36.90 → 33.23 | 58.57 → 51.38 | 13.61 → 16.81 | 36.90 → 30.70 | 10.94 → 10.79 |
| opposite-150@1 | 222 | 7.63 → 7.25 | 15.04 → 15.16 | 33.06 → 53.59 | 47.59 → 55.87 | 15.34 → 17.60 | 45.54 → 54.67 | 13.95 → 14.14 |
| opposite-8@1 | 222 | 7.23 → 6.78 | 14.82 → 16.83 | 21.50 → 22.04 | 27.39 → 34.50 | 24.28 → 23.94 | 24.28 → 23.94 | 10.43 → 10.14 |

The “held” column in this workload table **includes** the buy, matching the historical register. The pooled phase table above separates it out. The repeated groups use the same generated inputs, so observations within a run are correlated. The results show what happened in these runs, without assuming independent random trials.

### One observer per process

| 150-option workload | Warm samples per arm | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|
| [Populated, 1 Hz](evidence264/isoRich.json), changing load | 444 | 64.26 → 66.35 | 82.65 → 86.81 | 92.00 → 112.43 | 0 → 3 |
| Populated, 2 Hz, changing load | 888 | 50.23 → 53.88 | 79.64 → 74.27 | 107.67 → 101.86 | 2 → 2 |
| [Populated, 1 Hz](evidence264/isoQuiet.json), suites finished | 444 | 50.34 → 28.77 | 75.80 → 64.21 | 109.86 → 84.96 | 1 → 0 |
| Populated, 2 Hz, suites finished | 888 | 39.33 → 38.88 | 66.32 → 67.72 | 95.73 → 101.22 | 0 → 1 |
| [Basic, 5 Hz](evidence264/isoFlat.json), suites finished | 2,220 | 12.81 → 13.89 | 25.89 → 31.45 | 51.82 → 64.01 | 0 → 0 |

This is important counterevidence. Across these **4,884** warm inputs per version, the count was **3 → 6**. The extra three came from the first 1 Hz trial while Python was active. They occurred before entry, at the sale and at the final close. The Python job ended during the first block of experiments. Both orders were run. After both suites finished the populated repeat had one breach per arm. No suite running does not imply an otherwise idle machine. The panel and ordinary OS processes remained active, and a short evidence check overlapped the repeat. The 5 Hz peak also increased. An across-the-board production improvement is unproven.

## 4. Startup, transaction delivery and continuity

| Test | Earlier file | p50 | p95 | Peak | Through first return, peak | Aggregate MHz |
|---|---:|---:|---:|---:|---:|---:|
| [vflat](evidence264/vflat.json) | 15/24 | 249.04 → 227.52 | 777.49 → 745.19 | 779.41 → 855.34 | 794.80 → 874.42 | 1214 |
| [vwide](evidence264/vwide.json) | 13/24 | 282.11 → 247.07 | 784.00 → 829.54 | 825.63 → 871.25 | 831.77 → 886.63 | 999 |
| [vflatMatch](evidence264/vflatMatch.json) | 12/24 | 1031.68 → 1030.68 | 1130.11 → 1171.39 | 1321.02 → 1199.57 | 1333.91 → 1206.40 | 489 |
| [vwideMatch](evidence264/vwideMatch.json) | 9/24 | 1074.55 → 1091.27 | 1199.55 → 1311.09 | 1440.59 → 1330.29 | 1455.29 → 1340.40 | 474 |
| [logFlat](evidence264/logFlat.json) | 13/24 | 226.70 → 226.76 | 537.54 → 571.80 | 580.28 → 868.62 | 582.72 → 882.44 | 1280 |
| [logWide](evidence264/logWide.json) | 12/24 | 228.04 → 236.26 | 607.99 → 708.79 | 704.05 → 750.16 | 706.45 → 752.91 | 1432 |
| [reverseFlat](evidence264/reverseFlat.json) | 14/24 | 225.75 → 214.87 | 494.49 → 697.69 | 572.45 → 950.57 | 575.10 → 955.37 | 1419 |
| [reverseWide](evidence264/reverseWide.json) | 10/24 | 232.09 → 240.23 | 1071.77 → 695.57 | 1179.11 → 876.07 | 1187.13 → 881.30 | 1316 |

These are 24 paired launches per row. Match uses matched temporary paths and ran with the regression suites. The other launches ran after those suites. Reverse starts the revised worker first. The log cases redirect stderr to an append-only file. All use separate prepared caches and compare the complete first snapshot. The startup clock starts at spawn and excludes preparing the compile cache and selecting the Node executable.

The revised worker reached the first file earlier in 98 of 192 pairs. Five of eight groups had a higher maximum. In the two loaded matched groups the revised maxima fell, but 1,074 ms and 1,094 ms elapsed before even reaching interface creation. In reverseFlat the revised 950.57 ms peak included 430.6 ms before preload, 447.0 ms through setup, 5.7 ms for delivery and 67.2 ms to the first file. The temporary observer runs separately from the trading engine. No reliable improvement to Windows launch latency was established.

| Test | First max | Second max | Both max | Entry max | Held max | p95 | p99 | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 Hz, stage clocks | 148.04 → 193.57 | 56.52 → 58.27 | 193.77 → 227.70 | 72.22 → 89.02 | 72.22 → 89.02 | 67.69 → 71.70 | 148.04 → 193.57 | 148.04 → 193.57 |
| 4 Hz, external clocks | 183.86 → 46.61 | 17.85 → 9.71 | 201.71 → 53.43 | 10.51 → 43.88 | 123.43 → 43.88 | 17.85 → 18.83 | 123.43 → 43.88 | 183.86 → 46.61 |
| 5 Hz, direct | 23.18 → 21.12 | 6.29 → 8.41 | 28.73 → 29.48 | 7.68 → 9.51 | 14.12 → 12.43 | 7.58 → 7.38 | 20.08 → 16.64 | 60.26 → 37.63 |
| 4 Hz, CPU trace | 208.79 → 147.49 | 62.38 → 71.96 | 271.17 → 219.46 | 106.07 → 74.37 | 106.07 → 74.37 | 78.36 → 73.83 | 208.79 → 147.49 | 208.79 → 147.49 |

These are generated streams through temporary processes. The 4 Hz tests check the transport and include 49 publications per worker. The 5 Hz [direct pipe](../tests/pipe264.cjs) uses 150 populated contracts, 211 states per worker and a position at indices 73 through 163. “Both” sums the durations of the first two callbacks which placed snapshots. Handler timing excludes waiting before callback dispatch. Health counters, publication order and close receipts are checked separately.

At 5 Hz the direct handler peak fell from 60.26 to 37.63 ms. The held peak fell from 14.12 to 12.43 ms. Entry peak rose from 7.68 to 9.51 ms and the largest start delay against the scheduled time rose from 29 to 34 ms. This clock includes publisher lateness. In the 4 Hz external-clock tests the maximum from commit to callback completion fell from 186.43 to 102.61 ms, while the entry-handler maximum rose from 10.51 to 43.88 ms. The instrumented 4 Hz cases show higher costs during load, with a maximum revised commit-to-completion time of 508.58 ms in the CPU trace. Zero sequence gaps can coexist with visible delay.

## 5. Safety, evidence and limits

* **540 Python checks** passed. [Commands and results](evidence264/python.json) cover feed continuity, IPC, publication, recovery, costs, policy, scoring, studies and account behavior. The [JS runner](../research/audits/checks264.py) ran **64 suites** with older reference trees reconstructed for version-specific tests. I reran two additional review suites separately. The [ten assignment records](evidence264/agents.json) describe agent outcomes. These records are distinct from the independent test receipts.
* **15,312 matched publications per build** in the shared-heap comparison. All snapshots were compared byte for byte on each input. The harness requires all eight books to finish without a disabled book, complete sequence and path coverage, and identical economic journal content after removing the method identifier. It checks one buy and one sale for each of the six named experimental accounts and requires **975 units** at entry. These are fixture-specific all-in quantities. The stored journal digests also match their respective Doc 263 receipts. No claim that each observer book entered every fixture.
* The separate processes added **5,104 publications per arm**, 4,884 after warm-up, with both ordered snapshot digests and economic ledgers checked. The two process versions came from different source trees. The [Windows harness](../research/audits/channel264.py) imports the installed gateway stamp for both arms, so its build label alone cannot prove which worker was loaded. The recorder resolves the worker next to its own file. The launcher uses separate cache paths. The [full normalized manifest](evidence264/sources.json) pins the worker sources, and distinct method hashes are checked on the paired journal tests.
* **1,628 paced publications across both builds** checked separately from those throughput experiments. The 4 Hz local test reader observed all 784 generated updates. These are isolated transport and publication checks. Real exchange arrival, packet loss upstream, a browser paint deadline, real-money outcomes and the next live session were outside the experiment.
* A local empty-input preparation produced 19 cache files for build `6f292179`. A read-only command selection check confirmed the prepared flags. I did not start the live launcher, access a broker, alter live state, run historical tapes, change strategy or size, change Windows power settings, commit or push. The task monitor ran at Below Normal priority. It remained observable and can still contend for CPU. Short inspections and independent test work overlapped some measurements. [Timing receipts](evidence264/timing.json) show the registered windows. Jobs registered after a short foreground command crossed the reporting threshold have registration timestamps only.

### Verification from stored evidence

From the project root, run the following command to verify the recorded claims without replaying market data.

```powershell
py -3.13 -B research/audits/check264.py
```

[Verifier](../research/audits/check264.py) · [Test matrix](evidence264/workloads.json) · [Summary](evidence264/summary.json) · [Every measured phase](evidence264/all-phases.md) · [Raw exceedance audit](evidence264/tails.json)

The verifier reconstructs Doc 263 in a temporary directory, checks hashes and publication order, cross-checks the older ledgers, and recomputes the tables from the recorded results. It cannot recreate a past Windows scheduling decision. The all-phases register includes slower cases. A reader should evaluate startup, holding, sale, write completion and stream continuity separately before drawing conclusions from the pooled count.
