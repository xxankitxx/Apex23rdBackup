# 262 · Why the observer took 557.95 ms to publish and what changed

2 January 2027 · Windows · Node 24.22.1 · Isolated generated inputs

**The new worker published sooner in 73 of 96 paired starts and returned from the full first callback sooner in 72.** All four median launch times improved. The two comparisons using the current working directory had lower peaks. Both comparisons using matching temporary directories had higher peaks. The main remaining delay occurred before the observer read the first market state. No hard ceiling has been established.

## 1. Reconstructing Doc 261

The [original populated launch records](evidence261/wide.json) measure elapsed time from just before process creation to successful replacement of `current.json`. The two maxima came from **different pairs**. In pair 6 the other build took 268.08 ms. In pair 17 the control took 329.34 ms. The difference between maxima describes the sample tails. It cannot establish a fixed extra cost per launch.

| Component of each peak | Doc 260 control, pair 6 | Doc 261, pair 17 |
|---|---:|---:|
| Spawn through first timing marker, including loading fs and readline | 228.08 | 205.99 |
| First marker through entry to readline.createInterface | 207.21 | 282.58 |
| Interface creation, anchor and delivery to state handler | 1.29 | 4.45 |
| State handler through atomic replacement | 36.07 | 64.94 |
| **Launch to replacement, ms** | **472.65** | **557.95** |

The largest increase was **75.37 ms during module loading and initialization**. Work after state delivery added 28.87 ms. The first marker came 22.09 ms earlier. Individual phases are rounded. At 488.57 ms, 87.6% of the slower launch had already elapsed before interface creation. There was no open position in either startup fixture. On the [basic shape](evidence261/flat.json) the 540.88 ms peak spent 495.6 ms reaching interface creation. The [58.88 ms first update at 5 Hz](evidence261/pipe.json) was a separate issue measured after a startup lead.

Neither those intervals nor machine-wide samples identify a specific blocking process, OS wait or temperature. A change to entry rules would not address the measured initialization delay.

## 2. Final comparison with the frozen Doc 261 worker

Each row has 24 separate processes per build. Adjacent pairs reverse order. Both sides have their own prepared code cache, the same Node flags, generated data, pinned receipt time and independent output directories. All final snapshots matched the corresponding control bytes within each input shape. Preparation, runtime preflight and process shutdown are outside launch-to-file. The final column includes work after the first replacement through return from the full state callback. Percentiles use nearest rank. All durations are milliseconds. Arrows show control → update.

| Source location and 150-option shape | Earlier file | p50 | p95 | Peak | Full callback completed since spawn, peak |
|---|---:|---:|---:|---:|---:|
| [Workspace, populated](evidence262/vwide.json) | 20/24 | 242.68 → 207.30 | 296.93 → 247.72 | 455.73 → 296.32 | 455.84 → 299.06 |
| [Workspace, basic](evidence262/vflat.json) | 20/24 | 248.78 → 217.50 | 326.10 → 298.47 | 338.74 → 310.11 | 338.84 → 312.25 |
| [Matched folders, populated](evidence262/vwideMatch.json) | 19/24 | 265.21 → 220.44 | 341.98 → 418.08 | 511.94 → 542.72 | 512.11 → 545.93 |
| [Matched folders, basic](evidence262/vflatMatch.json) | 14/24 | 243.70 → 212.58 | 370.75 → 493.22 | 429.52 → 516.94 | 429.96 → 520.51 |

The workspace comparison uses a frozen temporary control and the actual updated source tree. The matched comparison places both under one temporary parent with equal path lengths. Basic uses eight depth rows. Populated adds 50 stocks, ten depth ladders in total and a 21-strike chain. Both data shapes are generated. The [launch harness](../tests/startup262.cjs) retains [the original clock boundaries](../tests/startup260.cjs).

* In the matched populated peak, time through preload increased **181.57 → 273.54**. Time from preload to interface creation decreased **263.04 → 203.31**. State delivery to replacement decreased **62.04 → 60.75**. The preload marker precedes application code.
* In the matched basic peak, preload increased **160.80 → 241.25** and the initialization interval increased **159.57 → 230.12**. State delivery to replacement decreased **87.35 → 40.89**. Across both matched sets the peaks fell on launch index 13 for the revised worker. The [populated](evidence262/host-vwideMatch.json) and [basic](evidence262/host-vflatMatch.json) samples overlapping those two launches reached approximately 554 and 695 MHz, respectively. These are Windows aggregate readings. No processor, battery or process-priority settings were altered.
* Across all 96 pairs the preload-to-interface interval was shorter 80 times. First handler peaks alone were **44.26 → 48.91** and **46.12 → 46.91** in the populated and basic workspace tests, **71.89 → 63.85** and **87.53 → 69.54** in the matching folders. The new first callback includes the encoder self-check. A faster file alone would be insufficient evidence of faster processing.

## 3. Changes in six production files

| Area | Removed work, retained checks and verification |
|---|---|
| [Recorder startup](../apex/session_evidence.cjs) | Reuse the source of 16 loaded static modules for the existing normalized version hashes. The optional [Node module hook](https://nodejs.org/api/module.html#moduleregisterhooksoptions) delegates to the next loader, captures text only during direct initialization, and is removed when initialization returns. Missing source, missing API or failed registration uses the original read. [Direct CLI check](../tests/hooks262.cjs) measured 34 → 18 JavaScript reads and compared all 13 output files byte for byte between native, unsupported and deliberately failing registration. The [exploratory file probe](evidence262/probe.json) showed no clear standalone launch benefit despite fewer reads. |
| [Formatting](../apex/static/insight-model.js) | Skip eager locale construction in the worker for safe integer amounts. Handle the Indian grouping pattern and negative zero. Retain Intl for the browser and fallback values. [10,103 comparisons per mode](../tests/format262.cjs) matched the reference. The [exploratory timing](evidence262/locale.json) includes other initialization work. |
| [Flow scoring](../apex/static/insight-flows.js) and [model](../apex/static/insight-model.js) | Compute each queue result and bid change once. Omit only the empty fact containers that the compact unselected rows discard. Preserve diagnostics, size, price and later purchase checks. [360 comparisons](../tests/calc262.cjs) covered worker and browser. In the narrow worker subset, 720 calls eliminated 540 discarded containers and 720 metadata copies. |
| [Option projections](../apex/static/insight-research.js) | Reuse common endpoint and first midpoint calculations for price targets and IV shocks. Preserve the original arithmetic order, bounds and 15 bisection decisions. [640 frames and 12,000 cases](../tests/history262.cjs) matched. First-sample projections fell 1,264 → 1,084 and 1,276 → 1,096. |
| [Learning](../apex/static/learning254.js) and [discovery](../apex/static/discovery234.js) | Read the first matching factor in one pass, reuse branch statistics and allocate signal collections only when needed. Search the time-ordered window by binary search. Reuse extrema only for the same sample window and invalidate on mutation. [501 learning and 2,804 discovery comparisons](../tests/work262.cjs) included 351 held frames. Factor visits fell 3,254 → 1,736, window visits 86,112 → 34,392 and branch array constructions 982 → 2. |
| [Snapshot and late evidence](../apex/session_evidence.cjs) | Write long JSON segments directly, avoid intermediate age collections, and resolve late evidence only for unanswered readings while keeping the complete call total. [102 encoder comparisons](../tests/encode262.cjs) checked 11,614,090 bytes plus late receipts. The [first-snapshot tests](../tests/first262.cjs) cover permanent fallback, retries, missing and rejected input and later checks. |

### The first two actual writes

The initial prototype published canonical bytes first but initialized the fast encoder on the **next snapshot**. The [intermediate basic launch cohort](evidence262/flat.json) still peaked at 633.66 ms versus 573.50. Checking just the first file concealed second-write work. In [two early populated runs](evidence262/concurrent.json), second-write handlers rose from 17.95 to 23.42 and 34.19 to 56.15 ms. The prototype is excluded from all final timings.

The final version writes canonical bytes first. After that first replacement attempt, still inside the same synchronous handler, it checks accelerated bytes against the same bounded envelope, including any omissions. Only a match allows subsequent accelerated output. An exception or mismatch disables that path for the rest of the process. The ten-minute comparison remains. No extra timer, delayed journal, skipped source, shorter history, forced collection, feed sampling or time-window change was introduced. A blocked swap still follows the existing retry rules.

## 4. Callback work under load

The [pressure harness](../tests/pressure262.cjs) uses the [existing parity checks](../tests/pressure259.cjs). Each pair processes the same generated anchors and state with two independent module graphs sharing one process. Each logical frequency determines input timestamps. This test drives them as fast as possible. The paced tests in section 5 use real timing. Initial ten logical seconds per run are retained in the raw files and excluded from warm statistics. Each arm runs first equally often. A collection can land in either arm.

[Recorded intervals](evidence262/timing.json) put [the first concurrent block](evidence262/finalconcurrent.json) and [the second block](evidence262/finalswap.json) inside the Python checks. The update was slower in 382 of 888 warm pairs. The first block's maximum rose 58.29 → 60.70 and the second fell 65.79 → 61.92. The [extended block](evidence262/finalsustained.json) overlaps Python for only about ten seconds. Its higher held maximum remains visible. Doc 261's historical 39.51 ms cannot serve as the control for this machine load.

The labels give option count and input frequency in Hz. Normal uses the standard generator including a 50-stock array. Rich uses the enriched fixture with depth and chain. CPU adds a competing arithmetic thread to that enriched fixture. Packed stores the test generator's future input strings in buffers outside the timed callback. That last change is confined to the test harness.

| Test | Warm pairs | p50 | p95 | p99 | Maximum | Held max | Entry max |
|---|---:|---:|---:|---:|---:|---:|
| python-150@1 | 888 | 21.36 → 20.69 | 38.05 → 36.27 | 48.98 → 45.69 | 65.79 → 61.92 | 57.92 → 45.68 | 49.09 → 45.68 |
| extended-150@1 | 888 | 12.70 → 12.28 | 30.85 → 29.36 | 48.70 → 45.98 | 65.61 → 60.65 | 51.98 → 60.65 | 27.50 → 20.41 |
| normal-8@1 | 222 | 8.31 → 7.32 | 17.36 → 17.54 | 25.07 → 25.70 | 32.99 → 42.69 | 32.69 → 26.70 | 15.80 → 11.45 |
| normal-150@1 | 222 | 6.12 → 5.98 | 10.72 → 11.97 | 16.84 → 19.24 | 27.96 → 23.74 | 16.84 → 13.08 | 16.84 → 13.08 |
| normal-8@5 | 1110 | 1.39 → 1.36 | 7.48 → 7.43 | 13.27 → 13.16 | 19.15 → 25.12 | 19.15 → 19.66 | 19.15 → 16.02 |
| normal-150@5 | 1110 | 2.17 → 2.15 | 10.72 → 10.84 | 21.53 → 23.26 | 77.41 → 78.34 | 49.13 → 32.15 | 13.59 → 15.96 |
| cpu-150@1 | 888 | 12.57 → 12.34 | 24.94 → 24.19 | 39.41 → 33.42 | 57.38 → 48.49 | 35.91 → 33.42 | 35.91 → 30.85 |
| rich-150@1 | 444 | 11.73 → 11.37 | 28.94 → 26.28 | 35.89 → 39.62 | 54.09 → 48.45 | 40.79 → 48.45 | 17.94 → 16.10 |
| rich-150@2 | 888 | 8.44 → 8.19 | 33.55 → 28.63 | 71.87 → 60.67 | 144.54 → 109.74 | 69.86 → 37.78 | 23.92 → 26.20 |
| packed-150@2 | 888 | 8.03 → 7.82 | 26.13 → 24.91 | 37.09 → 34.37 | 57.09 → 46.58 | 43.41 → 38.38 | 21.11 → 18.63 |
| packedflat-150@5 | 2220 | 2.30 → 2.27 | 12.11 → 12.10 | 18.88 → 19.64 | 50.20 → 47.20 | 50.20 → 29.40 | 15.09 → 16.45 |
| packedflat-8@1 | 444 | 5.97 → 6.02 | 14.34 → 14.88 | 17.18 → 18.72 | 25.56 → 21.14 | 17.18 → 18.64 | 13.94 → 15.80 |

### Where the remaining peaks landed

In the [ordinary run](evidence262/normal.json), at eight options and 1 Hz the peak was the sale itself, index 130. Calculation rose 19.57 → 25.39, snapshot 9.34 → 11.55 and total 32.99 → 42.69, without measured collection overlap. The eight-option 5 Hz peak at index 1,070 included 4.32 ms sampling versus 1.13 in the paired control.

The ordinary 150-option 5 Hz peak at index 995 contained **64.52 ms of measured garbage collection overlap** in 78.34 ms total. The [populated 2 Hz](evidence262/rich.json) peak at 337 contained **98.95 ms of overlap** in 109.74 ms. Overlap is included in those durations. Do not add it twice or subtract it to claim a better result. The paired harness holds future data and both worker graphs. The [buffer experiment](evidence262/packed.json) reduces that artificial memory demand and also changes timing. Production has neither the paired graphs nor a heap override from this change.

### Follow-up after seeing the eight-option sale

The [eight additional trials](evidence262/exit8.json) repeat the exact 1 Hz inputs. The [opposite-order run](evidence262/opposite.json) reverses both the order of workloads and each pair's first mover. These **4,640 additional pairs** are kept separate from the main comparisons. The last column now measures the sale.

| Test | Warm pairs | p50 | p95 | p99 | Maximum | Held max | Sale max |
|---|---:|---:|---:|---:|---:|---:|---:|
| exit8-8@1 | 1776 | 6.22 → 6.18 | 14.83 → 15.03 | 21.79 → 21.11 | 30.33 → 38.94 | 25.60 → 38.94 | 17.33 → 18.32 |
| opposite-150@5 | 1110 | 2.39 → 2.29 | 13.04 → 11.91 | 20.77 → 19.72 | 102.88 → 49.61 | 35.70 → 19.72 | 36.17 → 49.61 |
| opposite-8@5 | 1110 | 1.48 → 1.48 | 8.87 → 8.02 | 16.38 → 15.67 | 49.37 → 29.75 | 30.46 → 29.75 | 8.40 → 8.86 |
| opposite-150@1 | 222 | 6.21 → 6.15 | 14.92 → 14.06 | 22.44 → 20.31 | 41.67 → 33.04 | 24.51 → 20.31 | 12.14 → 12.42 |
| opposite-8@1 | 222 | 8.81 → 8.02 | 21.79 → 19.47 | 28.68 → 29.80 | 35.40 → 68.86 | 35.40 → 68.86 | 21.79 → 19.47 |

Four repeat sales were quicker and four slower. The 42.69 ms sale did not repeat. The 38.94 ms held peak at index 64 included 15.98 ms collection overlap. The largest reversed-order eight-option peak was at entry, index 40. Total **31.94 → 68.86**, of which calculation took **22.30 → 51.04** including **14.98 → 31.67** for books. No collection was measured there. The revised worker went first. Its 16,000-step pre-check took 262.9 µs versus 107.2 on the control. The two [counter samples](evidence262/host-opposite.json) overlapping the revised entry reported about 713 and 629 MHz. The paired input was identical. Conditions were changing within the pair.

The first arm to process the entry was slower in all eight follow-up comparisons. To test whether different code was necessary for this result, I ran the same exercise with **two copies of each build**. These are additional controls, excluded from performance gains.

| Eight runs per group | First arm slower at entry | First arm slower at sale | Entry p50, first arm / second arm | Maximum callbacks, copy A / B |
|---|---:|---:|---:|---:|
| [Doc 261 versus itself](evidence262/sameOld.json) | 4/8 | 7/8 | 10.85 / 9.72 | 53.27 / 34.50 |
| [Doc 262 versus itself](evidence262/sameNew.json) | 8/8 | 6/8 | 12.91 / 9.74 | 54.29 / 66.99 |
| [Doc 261 versus Doc 262](evidence262/exit8.json) | 8/8 | 6/8 | 10.23 / 8.87 | 30.33 / 38.94 |

Execution order and changing host conditions can produce materially different results even with identical code. They do not exonerate every slower measurement. The updated build still has an observed entry tail, a slower 5 Hz first update in one order and two slower startup tails. No trading check was removed to force those numbers down.

## 5. Independent processes at market-like cadence

Here the first and second columns refer to handler durations on publications that actually replaced the file. The third column sums those two durations within each process and takes the maximum of those sums. It excludes time between the two updates. All times in milliseconds.

| Path | First max | Second max | First two max | Held p95 | Held max | All p99 | All max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Windows 4 Hz | 97.55 → 61.77 | 46.64 → 31.07 | 117.98 → 92.84 | 23.14 → 15.57 | 30.63 → 37.96 | 66.03 → 42.43 | 97.55 → 61.77 |
| Windows with stage tracing | 42.60 → 27.06 | 31.38 → 10.07 | 73.03 → 37.13 | 33.83 → 13.37 | 36.32 → 21.02 | 42.60 → 37.17 | 42.60 → 37.17 |
| Direct input 5 Hz | 28.31 → 33.73 | 8.38 → 7.14 | 33.25 → 39.45 | 6.41 → 6.65 | 32.10 → 14.03 | 13.87 → 12.55 | 32.10 → 39.73 |

* [Windows forward](evidence262/win.json) and [reverse](evidence262/win-reverse.json) used the real Python shared-memory recorder and 150-option generated input. Across eight worker launches, all 392 commits were observed by both the worker and a separate shared-memory reader. First and second writes occurred at sequences **2 and 10**. Maximum launch to first completion was 720.82 → 510.75 ms. Maximum publication commit to handler completion was 266.30 → 63.84 ms. The forward run overlapped the JavaScript tests for part of the interval. In reverse order alone the first maximum increased 18.91 → 29.69 and first-two sum increased 28.41 → 37.51. The forward held maximum increased 30.63 → 37.96. Both orders are retained.
* The [instrumented Windows group](evidence262/stages.json) processed 196 further updates across four workers. This adds stage clocks inside a test copy. The two updated second-write serializations took 0.93 and 1.52 ms. This group is reported separately.
* [Direct input forward](evidence262/pipe.json) and [reverse](evidence262/pipe-reverse.json) used 844 publications across four workers with 150 options, depth, stocks and OI. The producer waited for pipe drain and gave each worker 2.6 seconds before data. The first and second writes were sequences **2 and 12**. In forward order first handlers took 28.31 → 19.18, in reverse 20.06 → 33.73. These are monotonic handler intervals. The adjusted wall clock is unsuitable for transit estimates.
* **1,432 of 1,432 generated publications reached the handlers in sequence** across both builds. No unexpected gap, skip, reorder, input or age rejection, or snapshot failure in these groups. Deliberately invalid inputs are separate tests. A latest-state slot can still be overwritten before a reader sees an intermediate value. A pipe can still fill. Neither test measures raw exchange ticks, browser paint or a live engine's latency on a shared machine.

## 6. Evidence, review and deployment boundary

Ten agent assignments ran in batches of up to three. They covered cold launch attribution, scoring, encoder and journal behavior, research history, accounts and learning, loader and version integrity, delivery and backpressure, independent arithmetic comparisons, measurement bias and final review. Their overlapping sample counts are not added to the recorded totals.

* [Source digests](evidence262/source.json) cover the six modified production files. The [reverse patch](evidence262/restore-control.patch) reconstructs the pre-change state in a scratch folder and checks it against Doc 261. The [prototype digests](evidence262/early-source.json) and [prototype patch](evidence262/early-control.patch) keep the earlier results distinct. Text hashes use LF normalization.
* [Results](evidence262/summary.json) separate 10,672 initial pairs on the final implementation, 4,640 follow-up pairs, 3,712 identical-code pairs and 1,856 prototype pairs. They also separate 192 final process launches from 192 prototype launches. The phase probes are exploratory. The verification script reads the stored results, rebuilds source references in temporary storage, checks counters and timings, and recomputes the tables. Rounding in the report is to two decimals in most places.
* Each pressure pair checked snapshot bytes at every publication. The ledger comparison included prices, marks, fills, sells, fees and amounts. Only the source-derived method field was excluded. All eight observer streams stayed enabled. A0, B, C, D, apex_edge_base and apex_edge_test each bought 975 units and sold once in the fixture. That quantity follows the same all-in sizing rule. Real quantities still follow capital and the current contract. Changing the underlying source changes version identifiers. Prior learning records were never rewritten to qualify as current.
* [53 JavaScript checks passed](evidence262/verifiedJS.json). The first test driver stopped while verifying the temporary reference after Git applied Windows line endings. [The corrected driver](../research/audits/checks262.py) normalizes the temporary files for comparison and verifies their hashes. The original assertions remain. The separate CLI test verified version-bearing outputs with and without source reuse.
* [Python checks](evidence262/python.json) recorded 485 passes over the development interval. After the timing adjustment to encoder validation, three recorder tests and the focused 81-test set passed on the final build. The latter runs include repeat coverage. They are not 84 additional unique tests. Local preparation of build `4271feb8` took 283.02 ms with empty input, creating 19 cache files. The normal recorder selected the prepared flags and cache in a read-only check. That cache is local to this user and build. The Windows test arms used different script paths and isolated cache roots. The shared gateway build string alone does not identify a worker.
* No engine, feed, order, fee, strategy, time filter, promotion, sizing, throttling or transport change. No live restart, historical replay or broker access. This measures performance and output parity on the generated cases. It establishes neither a trading profit nor a worst-case guarantee.

From the project root, verify the [stored receipts](../research/audits/check262.py) without starting the app or opening tape data.

```powershell
py -3.13 -B research/audits/check262.py
```
