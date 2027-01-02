# 266 · Why the stressed observer’s P99 rose and what changed

2 January 2027 · Windows · Local candidate against a frozen copy of the Doc 265 source

**The same-run comparison improved pooled P99 by 1.20 ms, from 61.59 to 60.39 ms. It did not eliminate latency regressions.** Above 100 ms, the count fell from 16 to 11. The maximum fell from 222.98 to 188.21 ms. P95 increased from 36.09 to 36.76 ms. Trial-by-trial P99 rose more often than it fell. This is a measured reduction in the aggregate tail alongside unresolved launch, sale and workload-specific regressions. It is not a blanket speed or lossless-live-feed certification.

## 1. Reconstructing 67.68 → 71.27 ms

The headline is the 99th percentile of a **pool of 14,652 warm callback pairs**. The harness sends a generated anchor and a state to one observer, then the same input to a second observer sharing its JavaScript heap. It reverses first mover, checks bytes and accounts, and counts each callback once after ten logical seconds of warm-up per trial. The first ten seconds are still processed and checked. This is a stress test of the downstream observer. It does not measure broker-to-screen delay or the Python engine’s individual feed ticks.

[Reconstruction](../research/audits/reconstruct266.py) · [Old row-level results](evidence266/old-p99.json) · [New results](evidence266/new-p99.json) · [Sensitivity](evidence266/sensitivity.json)

Nearest rank is 14,506 in ascending order, the **147th slowest** callback. The two values come from different inputs. Their difference is 3.5968 ms, or about 5.3%.

| Original measurement | Doc 264 control | Doc 265 candidate |
|---|---:|---:|
| Row at P99 | loadA, trial 1, index 178 | concurrent, trial 1, index 96 |
| Phase | after sale | holding |
| Elapsed, ms | 67.6778 | 71.2746 |
| Other build on that same input, ms | 30.7311 | 42.4968 |
| Calculation, including scores, ms | 28.3197 | 42.0534 |
| Scores alone, ms | 24.1767 | 32.3118 |
| Snapshot, ms | 22.7858 | 14.6696 |
| Of which write, ms | 3.5509 | 4.1464 |
| Overlap with observed garbage collection, ms | 0 | 21.1128 |

**Where the regression concentrated.** Keeping the old cutoff fixed at exactly 67.6778 ms, 146 control updates and 189 revised updates exceeded it. Just 26 did so on both sides. There were 120 control-only and 163 revised-only crossings. Of the net 43 extra crossings, 41 came from 1,776 populated 150-option pairs that overlapped Python tests. The three contributions were +7, +22 and +12. The other 12,876 pairs moved from 49 to 51 crossings. Their own P99 went from 52.5416 to 53.9090 ms. These rows all remain in the headline.

| Among updates above the original cutoff | Control | Doc 265 |
|---|---:|---:|
| Calculations were the longest stage | 89 | 119 |
| Snapshot was the longest stage | 47 | 56 |
| Some garbage collection overlapped | 67 | 82 |
| No observed garbage collection overlapped | 79 | 107 |
| Ran first in pair | 73 | 96 |
| Ran second in pair | 73 | 93 |
| Post-sale | 83 | 108 |
| Above 100 ms | 17 | 17 |

The rows of this table overlap. Both call orders deteriorated. GC contributed to some tails, but 28 extra crossings occurred without observed GC. In those Python-overlap trials the **paired median** elapsed difference was +0.4031 ms, snapshot +0.3031, write +0.1359, replacement +0.2317 and calculation −0.0687. Those separate medians cannot be added to explain a percentile. The earlier file ownership checks cost some time, and the longest slow stage was most often calculation. There is no evidence here of another 1.414-second write causing this increase.

Both workers allocate on the same heap. One build, the harness or the other build can create pressure that leads to a pause during either callback. Overall Windows clock samples are coarse. The data identify workload, ordering and timing, with no scheduler trace that would prove one OS cause. The callback clock also includes work outside the individual stage clocks. A GC overlap cannot simply be subtracted.

## 2. What changed

[All seven changed files, with hashes](evidence266/source.json) · [All 42 inputs](evidence266/sources.json) · [Patch back to the frozen control](evidence266/restore-control.patch)

| Path | Change | Safeguard and test |
|---|---|---|
| [Flows](../apex/static/insight-flows.js) and [model](../apex/static/insight-model.js) | Share the proof that all contract identities and tokens were checked within one immutable publication. Avoid rebuilding an index and rescan only when needed. | Missing or ambiguous cases retain the independent scan. [80 generated publications](../tests/score266.cjs) including 18 held, 984 candidates. Model loop visits 12,665 → 2,315. The validation in flows still runs. |
| [S/R](../apex/static/insight-levels.js) | Check grid-only sources without allocating map entry pairs. Avoid rewriting already ordered zone slots and scanning empty expiry lists. | Preserve coincident swings, expiry, grid overlap and ordering. [33,968 comparisons and 168 internal history checks](../tests/zones266.cjs). Source iterations 88,011 → 36,023. |
| [Research](../apex/static/insight-research.js) | Pack verified bid histories by publication, including both clocks, cumulative volume and every price and size. Read volume and reconstruct ladders when needed. Skip unused private cursor objects. | Preserve unverified input, public book shape, the first qualifying delayed observation and full ladder validation. [401 generated frames](../tests/depth266.cjs), 10 delayed receipts and 1,610 writer rows. Reachable objects in the test depth history 8,408 → 878. Object counts do not measure bytes. |
| [Accounts](../apex/static/accounts254.js) and [learning](../apex/static/learning254.js) | Reuse repeated lead identities and fixed grid definitions. Avoid redundant temporary views, pair text and signal copies. | [362 publications](../tests/books266.cjs), 252 journal rows, 44 buys, 44 sales and 254 quote calls in each arm. No fee, allocation, all-in or trigger changes. |
| [Observer](../apex/session_evidence.cjs) | Copy already printed identical fact tables only within the current snapshot. Emit lone commas directly. Avoid sliced key lists and repeated stage-filter callbacks. Compare side-file metadata fields directly. | [200 encoding checks](../tests/serial266.cjs) against plain JSON and the frozen observer. The first comparison, ten-minute verification, size cap, synchronous write and atomic commit remain. |
| [Snapshot collision recovery](../tests/start266.cjs) | Derive a fallback path from a constant stem and collision counter. The previous code appended to the previous fallback until the filename became too long. | The bounded-name regression produced 11 successful saves and 3 failures on the control. The new writer completed 34 saves, preserving all 32 foreign files. Still exclusive creation. This exceptional path does not account for the ordinary P99. |

**Operational visibility.** The existing 15-minute and final worker summaries now include a separate line for the number of timed states after the first state, strict count above 100 ms and nearest-rank P99 upper bound. A fixed histogram uses 10,002 unsigned counters (40,008 bytes of counter storage per tally). A state uses a constant-time counter update. Summary time scans bins, with no list of quotes or sort. The upper bound rounds up in 0.1 ms increments through 1,000 ms. Overflow is explicit. [24 boundary checks](../tests/rank266.cjs). This clock is for one state through the start of accounting. It excludes the first state of the process, standalone anchors and all later summary work. It differs from the paired test’s anchor-plus-state clock and its ten-second warm-up.

The Python engine, gateway, input cadence, priority rules, champion selection, all-in sizing and exit rules have no edits in this pass. No engine replay, taped trading day, broker connection or live process was used. A future load of the updated files will change source-derived version identifiers. Keep that boundary when comparing study histories. The observer’s retained data assume one immutable input per synchronous call. The browser’s independent paths remain covered by regression tests.

## 3. Stress results

Each pair reads **frozen Doc 265 → current candidate** in milliseconds unless labelled otherwise. Comparisons across documents conflate changes in Windows load and changes in code. Only same-run pairs here use the same input during the same workload. First-mover order is explicitly checked. Threshold counts are strict. No outlier trimming, subtraction of overlapping collection time or replacement of a final run with a faster development run.

| Context | Pairs | Median | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| All | 14652 | 6.36 → 6.34 | 36.09 → 36.76 | 61.59 → 60.39 | 222.98 → 188.21 | 16 → 11 |
| 8 options | 4884 | 5.52 → 5.51 | 18.20 → 18.52 | 36.86 → 39.57 | 122.14 → 95.69 | 1 → 0 |
| 150 options | 9768 | 7.99 → 8.09 | 40.74 → 41.63 | 66.20 → 64.92 | 222.98 → 188.21 | 15 → 11 |
| Before entry | 1980 | 6.41 → 6.51 | 39.93 → 38.99 | 64.86 → 64.39 | 88.55 → 98.69 | 0 → 0 |
| Buy only | 38 | 22.62 → 23.35 | 122.14 → 86.27 | 134.10 → 95.69 | 134.10 → 95.69 | 2 → 0 |
| Held after entry | 5902 | 6.03 → 5.97 | 32.14 → 33.02 | 51.98 → 54.53 | 121.16 → 103.31 | 3 → 1 |
| Sale only | 38 | 20.36 → 23.28 | 79.94 → 71.94 | 89.49 → 79.15 | 89.49 → 79.15 | 0 → 0 |
| After sale | 6694 | 6.59 → 6.52 | 37.73 → 38.62 | 65.49 → 63.04 | 222.98 → 188.21 | 11 → 10 |

The 38 trials accepted 15,312 inputs **per arm**, including 660 in warm-up. The table uses 14,652 warm pairs. Held after entry excludes the initial entry. In the workload register “held” includes entry. Each row groups existing observations. Counts across overlapping rows cannot be added.

The old 67.6778 ms cutoff had **93 → 81** exceedances in this new experiment. At the current control cutoff, 61.5879 ms, the counts were 146 → 136, with 30 common crossings. The concurrent Python subset moved from 78.2812 to 76.1501 ms at P99, with a peak of 121.16 → 101.79. It also had **328 → 369** updates above 40 ms. The rest moved from 48.8522 to 48.5187 ms at P99.

One 101.79 ms post-sale update spent 31.06 ms calculating, 30.92 ms sampling and 30.38 ms on the snapshot, with 20.32 ms of GC overlap. A 103.31 ms held update in the normal 150-option case overlapped 97.1 ms of collection. The remaining nine revised updates above 100 ms were populated 2 Hz cases. Their worst was 188.21 ms, including 120.4 ms of observed GC overlap. The other build on that same input took 187.1 ms. These stalls were included in full.

### Complete workload table

| Test | Warm pairs | p50 | p95 | p99 | Peak | Entry peak | Held peak | Sale peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| python-150@1 | 888 | 28.81 → 29.11 | 65.49 → 64.46 | 78.61 → 79.56 | 98.99 → 101.79 | 98.99 → 64.46 | 98.99 → 90.87 | 89.49 → 71.94 |
| sustained-150@1 | 888 | 25.54 → 25.56 | 56.94 → 54.47 | 71.93 → 73.28 | 121.16 → 92.58 | 37.71 → 30.92 | 121.16 → 76.35 | 79.94 → 79.15 |
| normal-8@1 | 222 | 6.68 → 6.85 | 20.04 → 24.25 | 86.96 → 43.03 | 122.14 → 95.69 | 122.14 → 95.69 | 122.14 → 95.69 | 10.83 → 10.73 |
| normal-150@1 | 222 | 7.68 → 7.92 | 24.95 → 24.81 | 34.94 → 46.77 | 52.23 → 51.65 | 34.94 → 24.81 | 34.94 → 24.95 | 9.38 → 7.77 |
| normal-8@5 | 1110 | 2.19 → 2.14 | 13.63 → 13.83 | 30.18 → 26.69 | 71.63 → 56.97 | 42.43 → 30.12 | 55.95 → 40.60 | 9.23 → 9.42 |
| normal-150@5 | 1110 | 3.27 → 3.23 | 18.02 → 18.14 | 40.84 → 41.01 | 199.01 → 103.31 | 21.91 → 19.00 | 50.05 → 103.31 | 11.21 → 10.42 |
| cpu-150@1 | 888 | 20.71 → 20.55 | 45.91 → 46.96 | 61.96 → 65.11 | 79.54 → 86.70 | 30.08 → 37.49 | 60.00 → 86.70 | 40.60 → 30.32 |
| rich-150@1 | 444 | 13.46 → 13.62 | 41.02 → 37.49 | 84.01 → 58.65 | 134.10 → 98.69 | 134.10 → 72.62 | 134.10 → 74.09 | 31.10 → 42.63 |
| rich-150@2 | 888 | 10.56 → 10.11 | 40.74 → 40.49 | 100.40 → 107.69 | 222.98 → 188.21 | 54.51 → 36.30 | 69.57 → 66.81 | 62.70 → 41.71 |
| packed-150@2 | 888 | 9.23 → 9.38 | 30.84 → 33.19 | 54.38 → 58.06 | 101.78 → 100.00 | 65.86 → 86.27 | 101.78 → 86.27 | 49.55 → 50.97 |
| packedflat-150@5 | 2220 | 2.06 → 2.02 | 10.68 → 10.85 | 19.58 → 20.51 | 80.69 → 55.02 | 16.12 → 17.46 | 47.75 → 43.33 | 15.65 → 21.14 |
| packedflat-8@1 | 444 | 6.83 → 6.91 | 18.94 → 19.27 | 40.85 → 43.41 | 67.47 → 47.19 | 21.25 → 19.27 | 42.33 → 45.30 | 16.99 → 21.59 |
| exit8-8@1 | 1776 | 6.83 → 6.82 | 21.82 → 22.34 | 39.58 → 44.65 | 69.78 → 61.78 | 20.27 → 22.70 | 46.71 → 61.78 | 42.76 → 48.36 |
| opposite-150@5 | 1110 | 2.30 → 2.31 | 12.64 → 11.72 | 26.58 → 20.15 | 129.50 → 55.97 | 34.99 → 33.80 | 46.78 → 33.80 | 18.77 → 18.82 |
| opposite-8@5 | 1110 | 1.88 → 1.87 | 11.82 → 11.55 | 20.16 → 25.85 | 41.63 → 45.08 | 21.58 → 29.55 | 40.94 → 39.39 | 9.42 → 11.10 |
| opposite-150@1 | 222 | 7.33 → 7.36 | 18.59 → 19.35 | 43.16 → 29.76 | 51.07 → 45.46 | 12.83 → 15.25 | 51.07 → 45.46 | 15.99 → 15.31 |
| opposite-8@1 | 222 | 7.07 → 6.87 | 17.88 → 18.68 | 37.35 → 30.77 | 49.56 → 48.95 | 16.56 → 18.68 | 17.88 → 18.68 | 13.94 → 15.43 |

“python” and “sustained” ran during the regression suite. “cpu” uses a separate test-only competitor. The packed variants keep generated future inputs outside the timed heap. The normal shared-heap workloads include generated future inputs in memory. All versions process the same supplied sequence and all branches retain the same publication and freshness policy.

### Timing variation and causality

A separate control ran the frozen source on both sides, including identical method hashes. Its 444 warm pairs yielded 64.5278 → 64.7279 ms at P99 and 85.8373 → 75.1068 ms at the maximum. Both arms had three readings over 67.6778 and none over 100 ms. This single smaller control is a variability check. It cannot establish a confidence interval for the larger experiment. A common machine, shared heap, serially dependent callbacks, finite trial counts and different processor speeds preclude a clean independent-observation interpretation.

P99 fell in **15 of 38** trials and rose in **23**. Each trial has its own cutoff and sample size. The pooled tail uses every callback and can improve while many individual cutoffs worsen. Removing one whole workload group at a time still left the pooled difference favorable by 0.56 to 2.07 ms. Conversely, the original increase persisted in each such check, by 1.73 to 4.59 ms.

A large part of the apparent change since the earlier report is present in the repeated control itself. For the concurrent, swap and sustained blocks, median aggregate Windows MHz rose from 471/446/456 in Doc 265 to 534/512/570 here. The frozen source previously measured 71.27 ms and now measures 61.59 ms. **Do not attribute the difference between 71.27 and 60.39 entirely to the code.**

## 4. Independent processes and snapshot operations

| 150-option fixture | Warm pairs | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Populated first block, 1 Hz | 444 | 25.71 → 16.63 | 54.64 → 50.29 | 78.90 → 69.23 | 103.66 → 117.17 | 1 → 1 |
| Populated first block, 2 Hz | 888 | 9.46 → 8.65 | 38.02 → 34.54 | 70.56 → 62.80 | 109.47 → 81.09 | 1 → 0 |
| Basic, 5 Hz | 2220 | 1.93 → 1.79 | 10.91 → 10.18 | 17.28 → 18.65 | 60.79 → 58.98 | 0 → 0 |
| Populated after suites, 1 Hz | 444 | 12.85 → 11.76 | 41.84 → 35.85 | 69.43 → 72.62 | 73.00 → 85.34 | 0 → 0 |
| Populated after suites, 2 Hz | 888 | 8.94 → 9.76 | 30.63 → 41.24 | 56.03 → 68.71 | 70.28 → 97.19 | 0 → 0 |

For comparison, two counterbalanced repeats appear below.

| Counterbalanced repeat | Warm pairs | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Populated 1 Hz | 444 | 10.12 → 9.90 | 18.21 → 20.80 | 39.19 → 32.00 | 84.57 → 58.87 | 0 → 0 |
| Populated 2 Hz | 888 | 7.47 → 7.32 | 21.38 → 23.85 | 30.93 → 41.37 | 50.31 → 74.77 | 0 → 0 |
| Basic 5 Hz | 2220 | 1.71 → 1.86 | 8.77 → 9.34 | 15.67 → 18.46 | 45.08 → 40.45 | 0 → 0 |

Each arm gets a separate process with its own heap. The two arms run sequentially with order reversal across trials. No large array of future publications sits in either worker. Input generators and host clocks differ between the two arms. The test verifies matching snapshot streams, evolution ledgers, write sizes, quantities and health counters. Its 4,884 warm pairs are separate from section 3.

The first populated block overlapped the end of the JS suite for 21.42 s. The basic and quiet blocks ran after both suites. Only one revised warm update in the original isolated set exceeded 100 ms, versus two for the frozen control. That 117.17 ms revised callback spent 63.87 ms calculating, 28.87 ms on the snapshot and overlapped 41.56 ms of GC. Both builds stayed below 100 ms in the 3,552 warm repeat pairs.

**A repeatable concern remains at 2 Hz and 5 Hz.** The quiet populated 2 Hz P99 was higher in both comparisons. In the initial two trial pairs the control and revision saw approximate median Windows MHz of 637 → 517 and 1,220 → 1,036 during the timed arms. In the repeat they saw 1,125 → 1,038 and 1,451 → 988. These interval medians come from the corresponding host files, taking complete intervals between the first warm and final handler timestamps. They show different conditions, without proving causality. All nine callbacks at or above the revised 2 Hz P99 per quiet block wrote snapshots. In the first block six were snapshot-dominated and none had recorded GC overlap. In the repeat five were calculation-dominated and four overlapped GC. In both 5 Hz blocks 15 of the slowest 23 revised callbacks were snapshot-dominated. The profile varies. No freshness, validation, file-ownership or write-frequency check was removed to make these timings shorter.

The repeat reversed the chronological starting arm at each trial position and swapped the cadence order in the populated block. Each cadence retained one pair in each direction. These are additional checks selected because of slower readings. They do not replace any original measurement.

| Experiment | Writes / build | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Shared · open on thread | 8446 | 0.76 → 0.76 | 2.02 → 2.08 | 3.41 → 3.33 | 21.36 → 6.42 | 0 → 0 |
| Shared · data transfer | 8446 | 0.40 → 0.40 | 1.25 → 1.26 | 2.21 → 2.22 | 23.49 → 34.07 | 0 → 0 |
| Shared · close | 8446 | 0.16 → 0.16 | 0.52 → 0.52 | 0.83 → 0.87 | 5.00 → 4.05 | 0 → 0 |
| Shared · three calls combined | 8446 | 1.34 → 1.33 | 3.73 → 3.77 | 6.42 → 6.27 | 26.85 → 36.73 | 0 → 0 |
| Shared · full write interval | 8446 | 1.44 → 1.44 | 4.04 → 4.08 | 6.96 → 6.80 | 36.80 → 37.12 | 0 → 0 |
| Shared · replace and commit | 8446 | 1.36 → 1.35 | 4.01 → 4.14 | 7.00 → 7.26 | 28.36 → 32.00 | 0 → 0 |
| Separate · open on thread | 2226 | 0.71 → 0.67 | 2.12 → 1.95 | 3.41 → 3.52 | 11.26 → 7.85 | 0 → 0 |
| Separate · data transfer | 2226 | 0.40 → 0.37 | 1.31 → 1.30 | 2.39 → 2.34 | 6.71 → 46.18 | 0 → 0 |
| Separate · close | 2226 | 0.15 → 0.14 | 0.53 → 0.50 | 0.88 → 0.84 | 3.80 → 5.85 | 0 → 0 |
| Separate · three calls combined | 2226 | 1.24 → 1.18 | 3.85 → 3.77 | 6.36 → 6.69 | 18.58 → 48.08 | 0 → 0 |
| Separate · full write interval | 2226 | 1.35 → 1.28 | 4.19 → 4.07 | 6.84 → 7.29 | 18.83 → 48.30 | 0 → 0 |
| Separate · replace and commit | 2226 | 1.24 → 1.18 | 4.20 → 3.86 | 6.90 → 6.99 | 22.29 → 11.82 | 0 → 0 |
| Paced 5 Hz · open on thread | 90 | 0.00 → 0.00 | 0.00 → 0.00 | 0.52 → 0.31 | 0.52 → 0.31 | 0 → 0 |
| Paced 5 Hz · data transfer | 90 | 0.20 → 0.23 | 0.34 → 0.44 | 0.44 → 0.92 | 0.44 → 0.92 | 0 → 0 |
| Paced 5 Hz · close | 90 | 0.07 → 0.07 | 0.12 → 0.13 | 0.15 → 0.32 | 0.15 → 0.32 | 0 → 0 |
| Paced 5 Hz · three calls combined | 90 | 0.28 → 0.31 | 0.48 → 0.57 | 0.81 → 1.16 | 0.81 → 1.16 | 0 → 0 |
| Paced 5 Hz · replacement | 90 | 0.37 → 0.37 | 0.60 → 0.73 | 1.54 → 1.25 | 1.54 → 1.25 | 0 → 0 |

The write interval in the shared and separate fixtures includes handle checks. The three-call sum covers synchronous open, byte transfer and close. Prepared opens are logged separately in the paced pipe test. Atomic replacement, metadata validation and commit timing have different boundaries in each harness. The file probe covers ordinary named staging files. Collision and refusal behavior are checked separately. These tests establish successful synchronous operations within the measured cases, without an upper bound on subsequent Windows I/O.

## 5. Launch and paced delivery

| Test | Earlier file | p50 | p95 | Peak | Through first return, peak | Aggregate MHz |
|---|---:|---:|---:|---:|---:|---:|
| [vflat](evidence266/vflat.json) | 15/24 | 255.84 → 222.34 | 819.05 → 870.14 | 842.99 → 902.37 | 855.60 → 913.88 | 1296 |
| [vwide](evidence266/vwide.json) | 15/24 | 248.55 → 244.01 | 607.53 → 555.61 | 622.74 → 758.90 | 632.77 → 762.15 | 1507 |
| [vflatMatch](evidence266/vflatMatch.json) | 10/24 | 938.53 → 954.34 | 1041.98 → 1058.25 | 1068.72 → 1096.36 | 1076.28 → 1110.68 | 509 |
| [vwideMatch](evidence266/vwideMatch.json) | 11/24 | 993.65 → 1001.67 | 1101.24 → 1115.71 | 1141.99 → 1121.12 | 1153.66 → 1134.49 | 491 |
| [logFlat](evidence266/logFlat.json) | 11/24 | 219.63 → 220.40 | 733.12 → 567.02 | 773.93 → 907.54 | 794.41 → 914.90 | 1421 |
| [logWide](evidence266/logWide.json) | 16/24 | 239.84 → 218.24 | 702.61 → 604.51 | 920.55 → 744.72 | 930.48 → 752.45 | 1294 |
| [reverseFlat](evidence266/reverseFlat.json) | 13/24 | 245.43 → 231.56 | 569.24 → 860.73 | 585.34 → 1196.90 | 593.98 → 1216.81 | 1325 |
| [reverseWide](evidence266/reverseWide.json) | 13/24 | 270.98 → 279.58 | 645.94 → 894.73 | 984.88 → 951.86 | 1005.59 → 961.82 | 1044 |

Each launch group has 24 paired starts. The timing starts at process creation, after cache preparation. “Earlier file” counts paired first placements favoring the revision. Reverse groups invert the launch order. Log groups include a file-backed stderr. Aggregate MHz is the median of the sampled Windows counters for that block.

Across all 192 pairs, first placement was earlier in 104. The paired median difference was −4.22 ms. The first handler itself was faster in 106 pairs, paired median −1.87 ms. The worst first-file time increased from 1,141.99 to 1,196.90 ms. At the revised maximum (reverseFlat pair 19), 535.10 ms elapsed to preload, 485.09 ms more to the listener, 11.76 ms more to the first state and 164.96 ms more to first placement. Roughly 85% elapsed before the listener was ready. A writer-only change cannot recover that earlier interval. These launches are independent generated processes, without a market feed.

| Test | First max | Second max | Both max | Entry max | Held max | Sale max | Last max | p95 | p99 | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 Hz, stage clocks | 157.80 → 105.17 | 53.94 → 73.72 | 208.01 → 146.92 | 71.95 → 55.31 | 71.95 → 72.21 | 25.72 → 71.13 | 22.34 → 47.42 | 64.97 → 71.13 | 157.80 → 105.17 | 157.80 → 105.17 |
| 4 Hz, external clocks | 88.34 → 137.31 | 11.34 → 49.28 | 99.67 → 186.58 | 10.59 → 16.58 | 42.83 → 38.34 | 6.77 → 16.43 | 6.35 → 28.26 | 10.99 → 28.26 | 42.83 → 94.07 | 88.34 → 137.31 |
| 4 Hz, external repeat | 29.30 → 40.72 | 16.83 → 9.82 | 35.94 → 47.78 | 6.90 → 7.35 | 8.14 → 24.13 | 9.14 → 6.33 | 8.76 → 7.57 | 8.85 → 9.82 | 22.17 → 24.13 | 29.30 → 40.72 |
| 5 Hz, direct | 42.68 → 22.44 | 10.58 → 6.03 | 49.44 → 28.45 | 9.05 → 11.88 | 15.56 → 11.88 | 7.88 → 31.29 | 9.23 → 14.71 | 7.10 → 6.96 | 12.88 → 14.71 | 42.68 → 31.29 |
| 4 Hz, CPU trace | 148.28 → 186.75 | 112.25 → 85.21 | 196.89 → 271.96 | 38.62 → 69.56 | 61.73 → 115.67 | 53.55 → 90.33 | 37.24 → 38.31 | 59.71 → 90.33 | 148.28 → 186.75 | 148.28 → 186.75 |

These clocks measure state handling. “Both” sums the first two **writing** handlers. The second write can follow several inputs. Held includes the entry, sale is the first state carrying a closed trade and last is the final generated input of that stream. The independent [phase register](evidence266/all-phases.md) reports every comparison, including regressions.

All 784 checks on the 4 Hz Windows channel produced an exact sent-versus-received sequence match. Another 844 inputs at 5 Hz were verified at the worker, including the expected quantities, sale records and health counters. The last 4 Hz held reading is sequence 66 and the closed trade arrives at 68. At 5 Hz, sale is sequence 330.

The two diagnostic 4 Hz blocks used additional probes while regression work overlapped. Their sale maxima rose from 25.72 to 71.13 ms and 53.55 to 90.33 ms. Coarse thread CPU counters cannot explain a specific small substage. The external clock runs without these probes show 6.00 → 16.43 ms for the first sale block and 6.77 → 5.13 ms for the reversed block. The 5 Hz sale peaked at 31.29 ms on the revision, with 5.04 ms in three appends, 1.16 ms in underlying synchronous file calls and 1.25 ms in replacement. The remaining time is not resolved at the same granularity. No outcome or sale was skipped to improve the clock.

I repeated the external 4 Hz comparison with the two block orders swapped. All 392 additional deliveries matched. P99 was 22.17 → 24.13 ms instead of 42.83 → 94.07 ms in the initial external measurement. The maximum sale handler went from 9.14 to 6.33 ms in the repeat, while the maximum held handler went from 8.14 to 24.13 ms. The repeat narrowed the P99 gap but confirmed the direction. The 5 Hz direct comparison also showed higher P99 (12.88 to 14.71 ms), even as its maximum fell from 42.68 to 31.29 ms. I cannot certify an improvement in paced 4 Hz delivery. The primary paced tests plus this separate repeat checked 2,020 paced publications across both builds.

## 6. Verification, failures and scope

The verifier checked 211 phase comparisons across 33 identified workloads, including the same-build control and additional diagnostic runs.

**Ten agents worked in batches**, with separate checks for identity reuse, account and grid calculations, S/R and depth histories, first launch, snapshot behavior and timing integrity. All 543 targeted Python checks and 81 JavaScript suites passed on their final runs. The second Python run was already in progress when the last two JavaScript corrections landed. The full JavaScript rerun and final candidate timing blocks started afterwards. Six recorder and launcher checks in the two Python modules referencing the worker or preparation code also passed on a separate final rerun. The local worker cache and normal launcher selection both reported build `918f6453` and the existing `--no-lazy`, 96 MB old-space and 16 MB semispace flags. No memory limit was increased. The timed trials used their specified flags in the workload file.

The independent I/O checks included 13 checks across 21 publications and seven induced failures. Delaying an optional empty file open by about 1.4 seconds still allowed six of nine publications to complete before that open returned. Both builds used prepared handles on 88 of 90 writes in the paced pipe tests. Slow synchronous writes, closes or replacements can still hold up the observer. The delayed-open test does not simulate a slow transfer of the snapshot itself.

The first integrity pass incorrectly expected reversal of both the sequence of trials and the order of their builds in the two-trial 5 Hz repeat. The checker now explicitly verifies the cadence sequence against the reverse of the earlier sequence and the starting arm against the opposite at each chronological position, in addition to exact workload strings and independent timing boundaries. The raw rows stayed unchanged.

- **What was held constant.** Same all-in rules, costs, trigger paths, fill checks, score thresholds, recovery clocks and account processing. The paired harness checks every published snapshot byte in shared trials. It checks the ordered evolution journal excluding the deliberate source-method hash change and compares the resulting hashes with Doc 265. This proves equivalence within those fixtures.
- **What failed during development.** [The first three stress blocks](evidence266/development/) include the development period around the collision change. [The next group](evidence266/preSummary/) includes the first 81-suite result, with two failures. The file-reader test extracts a specific function from source, and the new histogram text exceeded the existing summary line budget. I restored the reader boundary and split the histogram onto its own line. The original assertions are intact. Earlier measurements of affected groups were retained separately. The identical-build control uses only frozen code. The final paired timings were collected after the last source edit.
- **An independent issue kept out of this change.** A reviewer reproduced a pre-existing all-in paper-account rounding discrepancy on both builds. With ₹13,061.97 cash, 65-unit lots, an ask of ₹100.25, 5,000 units offered and slice 1,755, the unrounded 130-unit debit is ₹13,061.970281105. The affordable quantity is 65 under that calculation. Another check rounds the additional lot to ₹13,061.97 and can withhold the paper buy. The user requested unchanged trading behavior. No silent decision about this cash boundary was made in a latency patch.
- **Limits.** Generated delivery counters cover the observer boundary under test. They cannot establish an exchange-to-engine tick count, future Windows scheduling behavior, or a universal latency ceiling. No source of the original 1.414-second operating-system delay was positively identified. No historical replay, live restart, commit, or deployment took place.

## 7. Independent review

1. Run `py -3.13 -B research/audits/check266.py` from the project root to rebuild the aggregates from retained timings, verify the source and reconstruct the control in temporary storage. It does not run a replay or the trading application.
2. Check [all 33 workload definitions](evidence266/workloads.json), [task intervals](evidence266/timing.json), [agent summaries](evidence266/agents.json), [JS results](evidence266/verifiedJS.json), [Python results](evidence266/python.json), [failure injection](evidence266/independent.json), [file timings](evidence266/file-calls.json), [slow callbacks](evidence266/tails.json) and [aggregates](evidence266/summary.json). Task intervals include orchestration. Host counters cannot identify time spent in a particular driver or CPU core.
3. Audit the raw data using [the nearest-rank calculation](../research/audits/reconstruct266.py), [identical-build control](../research/audits/sensitivity266.py), [worker traces](../tests/pressure266.cjs), [separate heaps](../tests/isolate266.cjs) and [Windows delivery](../research/audits/channel266.py). Compare the same workloads and all the percentiles, including increases.
