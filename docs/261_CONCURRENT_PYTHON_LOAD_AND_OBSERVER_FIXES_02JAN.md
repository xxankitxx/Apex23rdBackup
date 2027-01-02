# 261 · The 428.93 ms observer delay and the fixes tested against Doc 260

2 January 2027 · Windows · Generated inputs only

**Verdict.** Across 1,776 warm pairs measured alongside Python tests with the same 150-option workload, the maximum went from **47.44 to 39.51 ms**, p99 from **25.00 to 22.41 ms** and p95 from **17.55 to 16.80 ms**. The updated build was slower on 760 of those pairs. The first 888-pair block on its own had a worse maximum. The second block was better. Reporting just the better block or comparing today's maximum directly with 428.93 ms would overstate what changed.

Eight observer streams were checked. No entry, exit, price-selection, fee, all-in sizing, promotion, priority or market-time rule changed. No gateway, engine, transport or feed code was edited. No historical replays, production restarts, broker requests or trading configuration changes. These tests do not measure profit or guarantee a future maximum.

## 1. Why 307.93 became 428.93

The numbers were two adjacent measurements in the [original Doc 260 test](evidence260/concurrent.json), second run, logical index 32. The updated Doc 260 worker ran first. The position starts at index 40. This was a **flat observer callback in a shared test process** handling both anchors and state. It was not live engine execution, order latency or time blocked inside Python.

| Original callback component | Doc 259 control, ms | Doc 260 candidate, ms | Difference, ms |
|---|---:|---:|---:|
| Parse | 8.72 | 27.66 | +18.94 |
| Files | 4.69 | 5.12 | +0.43 |
| Calculation | 124.57 | 140.44 | +15.87 |
| Sampling | 19.65 | 57.76 | +38.10 |
| Row | 4.80 | 14.88 | +10.08 |
| Snapshot | 140.53 | 171.42 | +30.89 |
| **Entire interval** | **307.93** | **428.93** | **+121.00** |

The component intervals exclude some envelope work and are rounded. Within snapshots the cost of encoding rose from **30.77 to 103.92 ms**, while writing and replacing together fell from **109.58 to 67.19 ms**. The 73.15 ms encoding difference is already part of the snapshot row. Within calculation, scores cost 114.33 → 129.14 ms and books 6.65 → 6.54 ms. No measured garbage collection overlapped either interval. Blaming the entire increase on books, disk, GC or Python would contradict the trace.

A separate 16,000-step integer calculation ran just before and after each timed interval. On the candidate it took 36.0 µs at index 28, 324.0 µs at 31 and 325.9 µs at 32. The other arm's pre-probe at 32 was 215.3 µs. Both experienced a slowdown, at different rates. In the three other pairs at that index the control took 26.16, 56.73 and 34.60 ms and the candidate 31.20, 74.81 and 44.04 ms. That is sufficient reason to investigate extra work too. There was no synchronized CPU frequency or scheduler trace in Doc 260 to establish the original hardware cause.

I added [Windows host measurement](../research/audits/host261.py) to the test harness. It reads the existing performance counters about every 100 ms and records the actual sample intervals on the same machine clock. [The pressure test](../tests/pressure261.cjs) marks the instant **before** the pre-probe. These are machine-wide readings. They cannot identify the speed of a specific core or separate waits from execution within one sample. The counters are absent from production.

The first two concurrent runs saw median reported actual frequencies of 3,505 and 3,150 MHz. The [later sustained block](evidence261/host-sustained.json) saw a median near 1,506 MHz and a minimum near 899 MHz. Windows reported zero performance-limit flags in these blocks. Power was informational only. There was no battery pause, processor setting change, scheduling override or thermal override. The repeated input at index 32 was faster four times and slower four times across the eight new comparisons. The old magnitude was not reproduced. **The same Doc 260 control also ran much faster here.**

## 2. What changed

| Work removed | Correctness boundary and evidence |
|---|---|
| [Stock scoring](../apex/static/insight-stocks.js) builds weight coverage, sectors, source changes and top-stock facts once per eligible frame. | [150 complete comparisons](../tests/score261.cjs) included 134 full and 16 brief inputs. Source table lookups at index 32 fell from 248 to 50. Total 24,174 → 6,700. Coverage and directional results stay separate. |
| [Support and resistance](../apex/static/insight-levels.js) constructs the fixed futures records directly and avoids intermediate reaction collections. | [2,880 comparisons](../tests/level261.cjs) checked full results and ordered JSON, with 280 changes of ATM. The populated speed fixture does not contain every dated AVWAP history. |
| [Held history and analysis](../apex/static/insight-research.js) reuses equivalent calculations in the same publication and avoids rebuilding fill details. | [460 matched samples](../tests/history261.cjs) included 399 held. Ladder mean calculations 9,040 → 1,548 and pause checks 859 → 460. Insufficient liquidity, fees, and sale estimates still use the same rules. |
| [Account processing](../apex/static/accounts254.js) builds the shared pair signal once, reuses admitted scalar contract checks and separates held processing. | [448 cases](../tests/books261.cjs). One generated trade needed 1 signal construction instead of 4 and 1 key reconstruction instead of 248. Current lot, slice and expiry terms remain checked on every applicable input. Each account still decides separately using its own funds, orders, and fills. |
| [Recorder and encoder](../apex/session_evidence.cjs) avoid extra copies and empty work. Unchanged closed chart prefixes and write-once journal records can reuse bounded encoded bytes. Source hashing avoids an extra whole-file join. | [98 edge checks and 320 paired snapshots](../tests/snapshot261.cjs). The focused 168,019-byte example cut buffer copies 160 → 3 and writes 161 → 4. These are **in-memory** operations. Disk journal writes and atomic replacement stay synchronous. The last chart point is re-encoded. Changed stage keys, order or values invalidate reuse. Three cached ranges can retain up to 256 KiB each plus keys. No heap limit changed. |
| [Browser ledger](../apex/static/insights.js) reuses the same summary until the day or ledger changes. | 160 generated renders with normal and denied storage matched. Full-ledger scans fell from 560 to 5 per mode. No change to dashboard layout or held-price cadence. This is a separate UI cost, excluded from the Node speed claim. |

The internal panel replaces its reason table before writing new reasons. An independent reviewer pointed out that callers of the exported recorder can instead mutate the same table. I kept defensive copies for those callers. The early pressure blocks preceded that export-only adjustment. The internal worker uses its own recorder directly throughout. Later Windows, normal, CPU, populated and standalone checks cover the revised source. Source-derived score, study, and learning IDs change with the edited files. Old evidence was not rewritten or relabelled as current.

## 3. Concurrent Python results

[Recorded process intervals](evidence261/timing.json) place the full [first block](evidence261/concurrent.json), [reversed block](evidence261/swap.json), [sustained block](evidence261/sustained.json) and the two sensitivity tests inside the same Python test job. This documents overlap, not constant CPU demand. The arithmetic competitor is a different test. Each block balances which build executes first. Times are elapsed milliseconds. Percentiles use nearest rank. The pool contains all matching 150-option, 1 Hz, standard-input pairs with Python overlap and excludes the different input storage and same-code control tests.

| Warm pairs | p50 | p95 | p99 | Max | Held max |
|---|---:|---:|---:|---:|---:|
| First block including reverse (888) | 10.20 → 9.96 | 17.36 → 16.76 | 23.56 → 22.46 | 27.87 → 39.23 | 25.02 → 31.63 |
| Sustained block (888) | 10.39 → 10.22 | 17.59 → 16.80 | 26.14 → 22.41 | 47.44 → 39.51 | 40.84 → 39.51 |
| Pooled (1776) | 10.27 → 10.08 | 17.55 → 16.80 | 25.00 → 22.41 | 47.44 → 39.51 | 40.84 → 39.51 |

The worse first-block maximum was [reverse run one](evidence261/swap.json), index 33. Control at this exact input took 12.11 ms. The update took 39.23 ms including 16.13 calculation and 19.29 snapshot, of which 11.48 was serialization. GC overlap was 5.65 ms inside the 39.23. The pre-probes were close at 30.0 and 31.4 µs. This is a measured regression and cannot be written off as a slower machine. Later at [index 45 in sustained run three](evidence261/sustained.json), the peak pair took 40.84 → 39.51 ms with no measured GC in the updated interval.

At 1 Hz, while held, the first block p95 rose 14.86 → 15.09 ms and the peak rose 25.02 → 31.63 ms. Across the full 720 held pairs p95 fell 15.40 → 15.17 ms, p99 fell 22.34 → 20.52 ms and maximum fell 40.84 → 39.51 ms. Across all 1,776, calls above 40 ms fell from three to zero. The two adjacent worker graphs share one V8 heap. A collection caused by one arm can land on the other. Neither a single peak nor a single paired difference isolates the cause.

### Other workloads

Same columns, times in milliseconds, the number in parentheses is the warm pair count. The final two controls compare two Doc 260 copies, never an updated worker. Each arm processes all inputs. No first-ten-second rows are discarded from the raw receipts.

| Fixture | p50 | p95 | p99 | Max | Held max |
|---|---:|---:|---:|---:|---:|
| Python, external buffers 150 at 1 Hz (444) | 11.31 → 10.97 | 21.82 → 23.60 | 36.85 → 31.29 | 49.51 → 43.92 | 43.23 → 32.42 |
| Basic 8 at 1 Hz (222) | 5.06 → 4.82 | 9.10 → 8.26 | 12.38 → 13.33 | 13.28 → 18.08 | 12.38 → 13.33 |
| Basic 150 at 1 Hz (222) | 5.41 → 5.27 | 9.52 → 8.59 | 15.34 → 11.31 | 31.86 → 14.84 | 8.59 → 14.84 |
| Basic 8 at 5 Hz (1110) | 1.13 → 1.07 | 6.03 → 5.79 | 8.42 → 8.43 | 14.33 → 15.92 | 14.33 → 14.78 |
| Basic 150 at 5 Hz (1110) | 1.53 → 1.44 | 8.30 → 6.84 | 17.02 → 15.31 | 33.36 → 32.01 | 19.75 → 32.01 |
| CPU competitor 150 at 1 Hz (888) | 9.38 → 9.06 | 14.63 → 14.13 | 18.39 → 18.07 | 25.70 → 32.29 | 23.16 → 25.89 |
| Populated 150 at 1 Hz (444) | 10.11 → 9.72 | 19.99 → 19.36 | 31.26 → 29.74 | 47.34 → 34.38 | 47.34 → 34.38 |
| Populated 150 at 2 Hz (888) | 7.02 → 6.89 | 20.96 → 18.56 | 45.24 → 34.09 | 77.64 → 51.40 | 38.30 → 32.17 |
| External buffers, populated 150 at 2 Hz (888) | 5.96 → 5.89 | 13.92 → 13.21 | 21.28 → 19.23 | 56.77 → 45.19 | 17.90 → 16.72 |
| External buffers, basic 150 at 5 Hz (2220) | 1.57 → 1.49 | 6.68 → 6.60 | 11.37 → 10.30 | 24.02 → 17.88 | 15.63 → 15.51 |
| External buffers, basic 8 at 1 Hz (444) | 5.27 → 5.01 | 8.21 → 7.49 | 11.90 → 10.71 | 25.53 → 13.07 | 17.86 → 13.07 |
| Same Doc 260, CPU competitor 150 at 1 Hz (444) | 7.23 → 7.27 | 12.00 → 10.91 | 15.04 → 13.54 | 17.33 → 16.30 | 16.11 → 13.54 |
| Same Doc 260, Python 150 at 1 Hz (444) | 11.20 → 11.47 | 21.55 → 22.33 | 38.27 → 33.94 | 58.20 → 61.44 | 51.84 → 55.74 |

The two 8-option peaks included 8.34 and 9.44 ms of overlapping collections. In the broad 5 Hz case the updated 32.01 ms peak included 30.53 ms of collection. We did not subtract any of these intervals from the results. Buffered variants keep future input strings as external buffers, with the same JS limits and a collection request only before timing. Their results are separate from the original workload. This does not imply a change to live buffering. All test-only instrumentation remains outside the live path.

## 4. Actual child processes, generated states

The most representative delivery checks use native Windows events and the real child launcher. Both arms used their own prepared code cache. Cold-start preparation ran **before** setting the simulated clock. The two principal trials left the worker source intact. A preload observed monotonically timed input callbacks. The earlier Doc 260 harness placed preparation between setting its test clock and launching the child, which inflated simulated first age on the first prepared run. That extra delay is excluded in the new harness. Cache selection and the build marker can be verified. The tests cannot prove a cache hit for every V8 module.

| Elapsed time, ms | Frozen Doc 260 | Updated |
|---|---:|---:|
| Windows 4 Hz, first update maximum | 29.82 | 23.99 |
| Windows 4 Hz, held p95 / peak | 12.05 / 36.43 | 11.74 / 27.37 |
| Windows 4 Hz, entry maximum | 12.55 | 11.74 |
| Windows 4 Hz, commit to handler end p95 / peak | 21.26 / 37.82 | 15.05 / 27.70 |
| Windows 4 Hz, launch to first completion median / peak | 332.28 / 355.57 | 334.38 / 338.73 |
| Direct stdin 5 Hz, all p95 / p99 | 8.36 / 16.18 | 7.10 / 10.90 |
| Direct stdin 5 Hz, first update maximum | 27.63 | **58.88** |
| Direct stdin 5 Hz, entry maximum | 9.80 | 8.90 |
| Direct stdin 5 Hz, held p95 / peak | 7.62 / 19.24 | 5.98 / 8.98 |

* [Windows forward](evidence261/win.json) and [reverse](evidence261/win-reverse.json) matched all 392 generated commits at the worker and separate shared-memory reader. Four launches per arm, 196 updates each, 80 held. The first signal, purchase and final held quote were validated at sequences 26, 28 and 66. The sale arrives at 68. These are software handoff timings. They do not include browser paint.
* [Separate stage-instrumented run](evidence261/stages.json) delivered another 196 updates under competing JS test work. It modifies the test worker source in memory and measures a different environment. Peak rose 41.79 → 59.53 ms and held peak 21.75 → 25.84. Its worst update at sequence 10 contained 29.84 ms of calculations, 9.84 sampling, 15.02 snapshot. It is excluded from the principal 4 Hz table.
* [Full depth forward](evidence261/pipe.json) and [reverse](evidence261/pipe-reverse.json) tested four actual Node processes, each with 211 inputs, 150 options, 50 stocks, depth and OI at 5 Hz. A 2.6 second lead separates first-use work from process boot. The two updated first handlers took 58.88 and 19.69 ms. The producer awaited drain on each write, with no input deletion. The shifted wall clock had an apparent negative offset in one worker. Only monotonic handler duration is used for this comparison. It is not a cross-process transit estimate.

These checks total **1,432 generated publications**. All reached their handlers in sequence. No unexpected gap, skip, reorder, age rejection or snapshot failure in those runs. The deliberate-gap tests are separate. The eight observer streams remained enabled. Account checks covered A0, B, C, D, apex_edge_base and apex_edge_test buying 975 units each in this generated example and recording the corresponding sales. The unit count follows the unchanged all-in rule for the fixture.

### Isolated first-snapshot results

[Basic](evidence261/flat.json) and [populated](evidence261/wide.json) each have 24 separate starts per build, alternating which launches first, with the same snapshot hash within each test. Monotonic launch timing runs through successful replacement of current.json. Quote age is pinned. The benchmark includes process startup but excludes preparation and Node version preflight. Each basic test has 150 options and eight depth rows. The populated variant has 50 stocks, ten depth ladders and a 21-strike chain as well.

| p50 / p95 / max in ms | Frozen Doc 260 | Updated |
|---|---:|---:|
| Basic first handler | 25.50 / 33.17 / 34.62 | 31.86 / 43.97 / **45.85** |
| Basic launch to file | 227.53 / 284.05 / 335.39 | 231.93 / 441.69 / **540.88** |
| Populated first handler | 36.10 / 56.27 / 119.23 | 33.96 / 64.98 / **67.34** |
| Populated launch to file | 247.53 / 358.75 / 472.65 | 252.77 / 468.43 / **557.95** |

Both launch-to-file tails got worse. On the slowest updated basic start the input listener was ready at 495.6 ms and on the populated start at 488.6 ms. Approximate median actual frequencies over the overlapping [basic host samples](evidence261/host-flat.json) and [populated samples](evidence261/host-wide.json) were 1,035 MHz and 1,577 MHz respectively. This is context, not proof of a thermal cause. Moving the timer to after initialization would conceal most of that delay. The normal launch path and CPU controls are unchanged.


## 5. Reproduction and remaining limits

Ten assignments ran in batches of three at most. They covered snapshot encoding, stock scoring, held history, levels and AVWAP, account transitions, Windows initialization, delivery and pauses, benchmark design, encoder integrity and independent calculation review. Case counts here refer to the stored tests, not a sum of overlapping reviewer reports.

* [Source manifest](evidence261/source.json) and [reverse patch](evidence261/restore-control.patch) identify all six changed production files. The frozen tree matched every entry in [Doc 260's manifest](evidence260/source.json) after normalizing line endings. The reverse patch is for a scratch directory.
* The [complete distributions](evidence261/summary.json) cover **11,136 generated comparison pairs** and **928 additional identical-build pairs**. Every matched pair checked current snapshot bytes. Final ledger comparisons exclude the method identifier and include all journal events, trading marks, orders and account amounts. Held and entry subsets are also stored. Warm rows exclude only the first ten seconds of each logical workload. The 1,776 pooled pairs are a subtotal and must not be added again.
* [Python receipts](evidence261/python.json) include 485 passes and a final repeat of three recorder tests. The latter compared the entire output directory for identical generated inputs with and without the prepared launcher. All three are included in the earlier suite. Local build `6b5e2eab` was prepared with empty input, creating 19 cache files in 282.45 ms for this user. The matching launcher selected the prepared path. The local cache persists as intended. The normal fallback still works without the cache.
* [First JS run](evidence261/jscheck.json) had 45 passes and a reference-selection error. The 260 flow check intentionally asserts 720 fewer lookups at its first checkpoint than Doc 259. Passing Doc 260 as both sides gave a difference of zero. [Corrected driver](../research/audits/checks261.py) restores only the two required Doc 259 files to temporary storage and checks their hashes. [All 46 then passed](evidence261/verifiedJS.json) with the original assertion untouched. The 464-frame final count differs by 723 because three additional calls are saved after that checkpoint.
* [Pressure](../tests/pressure261.cjs), [startup](../tests/startup261.cjs), [Windows](../research/audits/channel261.py) and [stdin](../tests/pipe261.cjs) harnesses are separate. For raw pairs see [basic](evidence261/normal.json), [populated](evidence261/rich.json), [CPU A](evidence261/loadA.json), [CPU B](evidence261/loadB.json), [buffered populated](evidence261/packed.json), [buffered basic](evidence261/packedflat.json), [Python with buffers](evidence261/loadedPairs.json), [Python control](evidence261/loadedSame.json) and [CPU control](evidence261/same.json). Files prefixed with `host-` record the corresponding counter windows.

To verify the receipts from the repository root, without requesting a replay or starting the app, run the following.

```powershell
py -3.13 -B research/audits/check261.py
```

[The checker](../research/audits/check261.py) reconstructs the control in temporary storage, verifies source digests and test exits, checks overlap and sequences, and recomputes the distribution tables. It reads existing results. It does not rerun the timing tests.

**Acceptance boundary.** The code removes repeated work, and most warm p95 values improved. There are still higher maxima at 8 options, with the separate CPU competitor, in some first-use cases and in process startup. A bounded pipe can fill. A delayed consumer reading a latest-state slot can still miss intermediate publications. A generated publication does not represent every underlying exchange tick. No run here verifies live feed continuity, the absence of every future spike or zero engine interference on a shared host. No evidence, marker, age limit, calculation or journal write was dropped to make a number look better.
