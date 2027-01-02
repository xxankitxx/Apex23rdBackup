# 267 · Independent observer latency at 2, 4 and 5 Hz

2 January 2027 · Local Windows comparison · Generated publications only

**The three alternating independent-process P99 measurements fell slightly. There is still no consistent win across workloads.** The 2 Hz result was 9.94 → 9.79 ms, 4 Hz 12.73 → 12.69 ms and 5 Hz 6.95 → 6.75 ms. In separate, clock-paced Windows trials, both 4 Hz P99s improved but 5 Hz worsened from 7.75 to 8.96 ms. Across 14,652 shared-heap stress pairs, P95 improved 25.00 → 24.46 ms and the peak improved 80.00 → 77.98 ms. P99 worsened 36.50 → 37.10 ms. Only 18 of 38 stress trials improved on P99. Both builds had zero warm callbacks above 100 ms in that pool. Absolute times from different sessions on this laptop cannot establish the size of a code effect.

**What is settled.** Repeated index, account, history and encoding work was removed. All generated delivery, accounting and output checks passed. **What is open.** Worst-case scheduling, worker startup, and tail latency at some writes, entries and sales remain variable. I would not certify this as a general latency fix or use it to infer a live trading advantage.

## 1. Which updates got slower in Doc 266?

I reconstructed the earlier measurements from individual timing records. All 34 arms across 17 groups reproduced their sample counts, P95, P99, maxima and numbers above 100 ms. [Earlier group audit](evidence267/original.json) · [Current group audit](evidence267/current.json) · [Reconstruction code](../research/audits/phase_diff267.py)

The row at P99 is the observation at ascending rank `n − floor(n/100)`. Comparing two percentiles does not compare the same publication. At 196 observations the **second slowest** sets P99. At 422 it is the fifth slowest, at 888 the ninth and at 2,220 the 23rd. The data do not support a single root cause across the three rates.

| Original Doc 266 case | Control → revision P99, ms | What the original records show |
|---|---:|---|
| 2 Hz populated, separate processes after suites | 56.03 → 68.71 | All nine slowest revised callbacks wrote snapshots. Six spent most time in the snapshot stage. None overlapped recorded GC. |
| 2 Hz populated, repeat | 30.93 → 41.37 | All nine wrote. Five were calculation-dominated. Four overlapped GC. The no-write subset also deteriorated. |
| 4 Hz external Windows delivery | 42.83 → 94.07 | The worst three revised callbacks were the first state in separate launches. The one at P99 spent approximately 56 ms calculating and 15 ms building and placing the snapshot. The callback clock starts after process launch. |
| 4 Hz external repeat | 22.17 → 24.13 | The revised rank was a held-position write, sequence 58. Approximately 8 ms calculating and 11 ms in the snapshot stage. |
| 5 Hz basic separate processes | 17.28 → 18.65 | Writing P99 36.91 → 41.48. Nonwriting P99 12.29 → 10.24. Snapshots were the largest stage in 15 of the slowest 23 revised calls. |
| 5 Hz basic repeat | 15.67 → 18.46 | Writing P99 23.23 → 25.56. Nonwriting P99 9.18 → 6.66. Again 15 of 23 were snapshot-dominated. |
| 5 Hz paced pipe | 12.88 → 14.71 | The revised rank was the final write, sequence 422. It included 5.93 ms in journal appends. The worst callback was a sale, sequence 330 at 31.29 ms. Its three appends, underlying file calls and replacement together accounted for 7.46 ms. |

The 4 Hz regression persisted when every first state was excluded in a diagnostic calculation. The first block rose from 16.35 to 49.28 ms and the repeat rose from 10.10 to 16.08 ms. Launch time alone cannot explain the result. In the two original 2 Hz quiet comparisons and their reversed trials, the medians of the sampled processor speeds were 637 → 517, 1,220 → 1,036, 1,125 → 1,038 and 1,451 → 988 MHz. In all four trials the slower arm also recorded a higher P99. The same pattern does not hold in every 5 Hz trial. See `sequentialHost` in the [summary](evidence267/summary.json). Windows counters sample the whole machine. Neither a particular core nor a thermal or power event can be identified from them. The full sequential comparisons remain in this report.

## 2. What I changed

The [source manifest](evidence267/source.json) identifies eight edited observer and display files. The [full manifest](evidence267/sources.json) links 42 measured source files to the previous build. The tests are isolated from the market feed.

| Area | Implementation | Protection |
|---|---|---|
| [Stock evidence](../apex/static/insight-stocks.js) | The private observer shares direction-independent sector, source and relative tables for one frame. With no usable direction, it also reuses the common evidence and rebuilds the side label and heavyweight note. A single pass finds extrema, preserving the first maximum and last minimum. | Directional votes remain separate. Browser objects stay independently mutable. A reset, cut or different frame invalidates reuse. [Stock tests](../tests/stocks267.cjs) |
| [Snapshot encoding](../apex/session_evidence.cjs) | Reuse bytes for the identical stock table object within a single snapshot. Copy known byte spans directly, including two common ladder separators. | No price or event is inferred from similar text. Native JSON verification, bounded size, synchronous placement and refusal handling remain. [Encoder tests](../tests/wire267.cjs) |
| [Flow validation](../apex/static/insight-flows.js) and [scores](../apex/static/insight-model.js) | Validate and build the private quote map in one pass on repeated identities, also on smaller frames. Use proven keys and create peer text only when requested. | A mismatch, even at the last strike, discards provisional maps and restores full checks. A late mismatch can cost extra work. [Contract tests](../tests/score267.cjs) |
| [Research sampling](../apex/static/insight-research.js) | Store factor value and quality together in private history. Share the bid and receipt clock only on an exact single-expiry match. Retain the independent ask. Avoid a second pass over unchanged ladders only where volume is insufficient for absorption. | Order counts still advance. Preserve qualifying unchanged-size absorption, event classification, multiple expiries and malformed data. [Depth tests](../tests/depth267.cjs) |
| [Accounts](../apex/static/accounts254.js), [learning](../apex/static/learning254.js), [execution](../apex/static/execution234.js) | Compute entry-window eligibility only where consumed. Reuse common peer, Greek time and futures checks within the publication. Copy fill fields directly. Reuse verified fees only for an unchanged control sale. | Each actual trigger, cash check, contract, execution quote and alternative exit remains independent. [Book tests](../tests/books267.cjs) |

In the [generated comparisons](evidence267/verifiedJS.json), the same 240 scored states required 11,466 index visits instead of 20,706 and 528 held-text formatting calls instead of 960. The account checks matched 990 rows over 534 steps, including 132 buys and 132 sales. They made 144 peer checks instead of 1,152 while retaining all 430 quote checks recorded by the fixture. All 271 encoder checks agreed on 39,237,672 bytes in total. The measured subset reduced the number of characters passed to the instrumented encoding path from 15,071,833 to 14,095,449. The depth fixtures retained 1,792, 3,584 and 4,480 counted history objects at the three rates, down from 3,136, 6,272 and 7,840. Counts in these tests demonstrate specific avoided operations. They do not imply a proportional latency reduction.

The first development pass reused an unscored roster even when an explicit interruption was injected between the two sides. Its second record could say no interruption. I added the missing interruption count to the reuse condition. All four directed cases now match the reference. The first concurrent runs are preserved [separately](evidence267/priorGuard/) and excluded from the final comparison. The identical-code checks use only the frozen source. No production settings, Python engine, time windows, fees, champion selection, position sizing, queue thresholds or input cadence changed. Source-derived study and build identifiers change with the source.


A subsequent JavaScript-only adversarial check found that a sparse factor array could pass the public validator and then fail in the compact history loop. JSON cannot encode such an array hole. The revised loop keeps factor positions aligned. When the previous observation lacks a factor and the new one includes it, it computes common coverage from actual pairs instead of throwing. [304 matched frames, 48 clock and weight checks, eight recovery checks](../tests/sparse267.cjs). I preserved [the intermediate tests and timings](evidence267/preSparse/) and used only the subsequent frozen-source runs for the revised build.

## 3. Independent worker tests

All arrows run from the Doc 266 control to the current source. Times are in milliseconds. The first two tables use a real Node process per arm in sequence. Logical cadence describes generated timestamps. The stress driver runs at full speed, so these are processing times. The paced 4 and 5 Hz experiments below use real clock intervals. For the stress groups every trial includes 232 logical seconds. Ten seconds are checked before the timing window, leaving 222. All startup and closing observations stay in the paced measurements.

| 150-option fixture | Warm pairs | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Populated first block, 1 Hz | 444 | 7.04 → 6.92 | 10.90 → 10.92 | 13.07 → 14.03 | 18.76 → 18.77 | 0 → 0 |
| Populated first block, 2 Hz | 888 | 4.92 → 4.86 | 9.79 → 9.25 | 16.99 → 11.90 | 47.37 → 19.97 | 0 → 0 |
| Basic, 5 Hz | 2220 | 1.20 → 1.23 | 5.40 → 5.38 | 7.82 → 7.80 | 15.82 → 12.43 | 0 → 0 |
| Populated after suites, 1 Hz | 444 | 7.30 → 8.02 | 12.14 → 17.54 | 14.51 → 27.44 | 16.63 → 40.10 | 0 → 0 |
| Populated after suites, 2 Hz | 888 | 5.15 → 4.92 | 10.31 → 9.53 | 13.34 → 13.69 | 20.87 → 19.11 | 0 → 0 |

| Counterbalanced repeat | Warm pairs | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Populated 1 Hz | 444 | 7.32 → 6.63 | 12.43 → 10.36 | 22.34 → 12.60 | 39.28 → 14.35 | 0 → 0 |
| Populated 2 Hz | 888 | 4.29 → 4.49 | 9.38 → 8.47 | 13.37 → 11.85 | 22.41 → 19.87 | 0 → 0 |
| Basic 5 Hz | 2220 | 1.18 → 1.35 | 5.07 → 6.25 | 6.99 → 9.63 | 15.19 → 19.96 | 0 → 0 |

The separate blocks disagree, including within the same cadence. In the 1 Hz post-suite block, median sampled CPU MHz changed from 2,045 to 1,882 and 2,073 to 1,747 for the two trials. P99 rose under both orders. The 1 Hz repeat then improved. In the second 5 Hz repeat trial, the two arms ran at 2,050 and 1,760 MHz and P99 rose 7.47 → 11.00 ms. Both calculation and the snapshot stage deteriorated in that repeat. There is no basis for attributing all of that difference to CPU speed or all of it to the code. The next experiment places the two measurements much closer together in wall time.

### Same update, separate heaps, alternating order

The [new driver](../tests/alternate267.cjs) starts two independent Node workers. Each must complete the handler and the outside checks before the next is released. Both process the same publications in order. They alternate which goes first, with an extra rotation each second at even rates so that one arm does not always get a write first. The entire order is reversed on the second trial. These tests still include clock, filesystem and scheduling variation. They reduce drift between long sequential blocks. They cannot replace a test of the Windows transport.

The first three rows use the same frozen implementation in both arms. In all other rows the right-hand number is the revised implementation. Median change is the median of per-publication differences, in milliseconds. Faster counts strictly faster revised callbacks. The writing and nonwriting rows are partitions of the row marked all.

| Separate alternating workers | Warm pairs | Median change | Faster | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 Hz same code / all | 888 | +0.017 | 423 | 4.87 → 4.95 | 10.87 → 10.48 | 13.35 → 13.27 | 18.50 → 28.63 | 0 → 0 |
| 2 Hz same code / writing | 446 | +0.046 | 203 | 7.00 → 7.04 | 11.73 → 11.87 | 16.57 → 13.85 | 18.50 → 28.63 | 0 → 0 |
| 2 Hz same code / noWrite | 442 | +0.001 | 220 | 2.39 → 2.41 | 3.98 → 3.72 | 5.24 → 4.98 | 11.38 → 6.47 | 0 → 0 |
| 2 Hz populated / all | 888 | +0.008 | 429 | 4.53 → 4.49 | 8.25 → 8.34 | 9.94 → 9.79 | 16.05 → 40.85 | 0 → 0 |
| 2 Hz populated / writing | 446 | +0.009 | 218 | 6.51 → 6.53 | 8.87 → 8.82 | 10.28 → 10.26 | 16.05 → 40.85 | 0 → 0 |
| 2 Hz populated / noWrite | 442 | +0.008 | 211 | 2.22 → 2.20 | 3.05 → 2.95 | 3.85 → 3.67 | 4.91 → 4.63 | 0 → 0 |
| 4 Hz populated / all | 1776 | -0.002 | 892 | 2.44 → 2.43 | 8.89 → 8.85 | 12.73 → 12.69 | 27.39 → 21.34 | 0 → 0 |
| 4 Hz populated / writing | 446 | +0.011 | 220 | 7.07 → 7.05 | 12.25 → 12.28 | 17.20 → 17.49 | 27.39 → 21.34 | 0 → 0 |
| 4 Hz populated / noWrite | 1330 | -0.002 | 672 | 2.23 → 2.23 | 3.73 → 3.63 | 5.08 → 4.89 | 9.08 → 9.15 | 0 → 0 |
| 5 Hz basic / all | 2220 | +0.000 | 1109 | 1.23 → 1.23 | 4.94 → 4.96 | 6.95 → 6.75 | 19.18 → 15.23 | 0 → 0 |
| 5 Hz basic / writing | 446 | -0.023 | 228 | 4.42 → 4.39 | 6.95 → 6.75 | 9.72 → 9.48 | 19.18 → 15.23 | 0 → 0 |
| 5 Hz basic / noWrite | 1774 | +0.001 | 881 | 1.13 → 1.13 | 1.85 → 1.83 | 2.50 → 2.41 | 3.82 → 3.55 | 0 → 0 |

Using the control P99 of each group as a common cutoff, the identical-code run had eight exceedances per side with only three in common. At 2 Hz the count was 8 → 6, at 4 Hz 17 → 17, and at 5 Hz 22 → 16. The per-pair median changes at 2, 4 and 5 Hz were **+0.0078, −0.0017 and +0.0002 ms**. The evidence supports less work in specific functions, with a small measured reduction in these three P99s. The typical paired time was near parity. Two orderings per rate cannot establish durable gains this small.

The separate 2 Hz peak increased **16.05 → 40.85 ms** even though P99 declined. At index 248 both revised trials wrote exactly 113,056 bytes. In the first, the data transfer took 0.2093 ms. In the second it took **25.9850 ms**. The slow trial encoded in 0.78 ms, spent 26.55 ms in the write interval and 9.47 ms replacing the file. The calculation took 2.04 ms and there was no recorded GC overlap. This identifies a blocking transfer on that observation. It cannot distinguish storage from OS scheduling during the call. Advancing the receipt before that write and replacement finish would falsely report a successful publication.

[Verification of ordering, bytes, host bounds and outcomes](../research/audits/interleave267.py) · [Unchanged workers](evidence267/sameIndependent.json) · [2 Hz](evidence267/alt2.json) · [4 Hz](evidence267/alt4.json) · [5 Hz](evidence267/alt5.json)

### Clock-paced delivery

First and second refer to the first two snapshot-producing updates. Both is the largest sum from the same trial. Held includes the entry observation. Entry and sale columns report maxima.

| Test | First max | Second max | Both max | Entry max | Held max | Sale max | Last max | p95 | p99 | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 Hz, stage clocks | 41.98 → 18.90 | 10.25 → 13.20 | 52.24 → 30.07 | 9.88 → 9.91 | 24.35 → 13.40 | 6.11 → 7.97 | 20.95 → 7.53 | 12.27 → 11.38 | 41.98 → 18.90 | 41.98 → 18.90 |
| 4 Hz, external clocks | 32.87 → 19.33 | 13.87 → 7.63 | 40.84 → 25.20 | 9.34 → 8.33 | 11.03 → 13.49 | 7.22 → 6.76 | 5.52 → 6.55 | 8.71 → 7.40 | 18.43 → 14.40 | 32.87 → 19.33 |
| 4 Hz, external repeat | 21.23 → 88.49 | 19.52 → 7.37 | 35.11 → 95.87 | 9.74 → 7.88 | 9.74 → 9.54 | 5.90 → 7.17 | 5.53 → 7.30 | 7.89 → 7.37 | 19.52 → 18.46 | 21.23 → 88.49 |
| 5 Hz, direct | 17.34 → 18.61 | 6.97 → 4.76 | 24.30 → 23.37 | 7.50 → 9.95 | 7.86 → 10.22 | 7.75 → 8.40 | 6.10 → 8.81 | 5.20 → 5.21 | 7.75 → 8.96 | 17.34 → 18.61 |
| 4 Hz, CPU trace | 50.08 → 61.60 | 30.34 → 32.51 | 80.42 → 94.11 | 27.13 → 19.67 | 39.00 → 27.23 | 11.92 → 28.94 | 13.29 → 20.05 | 27.13 → 27.23 | 50.08 → 61.60 | 50.08 → 61.60 |

Both main 4 Hz P99s fell. Excluding each worker's first update as a diagnostic, P99 changed **11.03 → 12.79 ms** in the first block and **9.74 → 9.41 ms** in the repeat. The latter also contained a substantially slower maximum of **88.49 ms**, in the first state of the reverse arm. Dispatch waited 1.22 ms. The snapshot was placed 76.36 ms into the handler. External timing has no calculation or serialization breakdown for that observation. Separately, in the CPU-instrumented test under load, the first revised state waited **61.15 ms** from commit to dispatch and then spent **61.60 ms** in the callback, together **122.75 ms**. The CPU trace and the ordinary repeat are different experiments.

At 5 Hz the fifth largest observation determines P99. The control rank was a sale at sequence 330. The revised rank was a purchase at sequence 148. That purchase took **8.96 ms**, of which three appends took 3.41 ms. Its snapshot file calls took 0.18 ms writing and 0.34 ms replacing. These are overlapping requirements for the same state, with independent records to preserve. Both revised entry calls were among that arm's five slowest observations.

The externally timed 4 Hz trials include the real Windows path with the application isolated from the market. The extra stage and CPU runs use additional instrumentation. The 5 Hz driver uses a pipe. A callback measures execution once dispatched. Waiting for dispatch and process creation are different measurements. A late observation can still be delivered in sequence. A late-count test alone would miss lost or duplicated publications.

## 4. Stress, startup and storage

| Context | Pairs | Median | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| All | 14652 | 4.05 → 4.03 | 25.00 → 24.46 | 36.50 → 37.10 | 80.00 → 77.98 | 0 → 0 |
| 8 options | 4884 | 3.83 → 3.81 | 6.98 → 6.98 | 11.04 → 10.61 | 25.23 → 26.29 | 0 → 0 |
| 150 options | 9768 | 4.70 → 4.64 | 28.04 → 27.89 | 38.82 → 40.25 | 80.00 → 77.98 | 0 → 0 |
| Before entry | 1980 | 3.93 → 3.84 | 26.04 → 25.77 | 39.36 → 37.55 | 80.00 → 67.07 | 0 → 0 |
| Buy only | 38 | 12.85 → 12.82 | 50.46 → 50.86 | 50.57 → 52.85 | 50.57 → 52.85 | 0 → 0 |
| Held after entry | 5902 | 3.81 → 3.84 | 22.92 → 23.01 | 33.95 → 33.82 | 65.30 → 63.44 | 0 → 0 |
| Sale only | 38 | 10.91 → 10.74 | 36.85 → 41.05 | 51.27 → 41.94 | 51.27 → 41.94 | 0 → 0 |
| After sale | 6694 | 4.31 → 4.27 | 25.73 → 25.38 | 36.91 → 38.96 | 71.13 → 77.98 | 0 → 0 |

| Test | Warm pairs | p50 | p95 | p99 | Peak | Entry peak | Held peak | Sale peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| python-150@1 | 888 | 23.41 → 23.22 | 39.57 → 42.68 | 51.27 → 53.12 | 71.13 → 77.98 | 50.57 → 50.86 | 65.30 → 63.44 | 51.27 → 41.05 |
| sustained-150@1 | 888 | 22.29 → 22.07 | 37.58 → 39.04 | 49.12 → 52.85 | 80.00 → 67.07 | 50.46 → 52.85 | 52.47 → 52.85 | 36.85 → 41.94 |
| normal-8@1 | 222 | 5.59 → 5.60 | 13.65 → 11.39 | 17.52 → 16.29 | 22.42 → 21.55 | 13.74 → 10.63 | 22.42 → 21.55 | 14.97 → 15.13 |
| normal-150@1 | 222 | 5.04 → 5.05 | 8.28 → 8.82 | 10.31 → 11.45 | 12.19 → 17.03 | 12.19 → 9.73 | 12.19 → 11.45 | 10.31 → 10.68 |
| normal-8@5 | 1110 | 1.13 → 1.14 | 5.88 → 5.66 | 9.79 → 9.08 | 25.23 → 26.29 | 10.72 → 8.35 | 12.21 → 8.35 | 8.85 → 9.08 |
| normal-150@5 | 1110 | 1.42 → 1.45 | 7.25 → 7.06 | 14.68 → 13.74 | 47.93 → 39.85 | 15.21 → 13.35 | 28.26 → 23.72 | 8.74 → 8.31 |
| cpu-150@1 | 888 | 8.87 → 8.81 | 17.04 → 15.84 | 26.31 → 24.69 | 36.91 → 51.36 | 14.13 → 15.16 | 26.33 → 28.32 | 22.95 → 21.76 |
| rich-150@1 | 444 | 7.68 → 7.58 | 13.35 → 13.60 | 17.21 → 18.49 | 27.88 → 25.92 | 14.46 → 16.24 | 27.88 → 25.92 | 14.72 → 15.31 |
| rich-150@2 | 888 | 5.13 → 5.42 | 12.85 → 13.03 | 29.05 → 29.77 | 51.08 → 65.37 | 21.76 → 22.95 | 21.76 → 22.95 | 11.91 → 12.72 |
| packed-150@2 | 888 | 5.29 → 5.43 | 11.47 → 11.45 | 15.58 → 18.95 | 43.43 → 30.55 | 23.82 → 22.52 | 23.82 → 22.52 | 13.95 → 15.37 |
| packedflat-150@5 | 2220 | 1.24 → 1.23 | 5.93 → 5.79 | 9.24 → 9.70 | 22.60 → 25.03 | 12.19 → 12.12 | 22.60 → 25.03 | 7.99 → 7.98 |
| packedflat-8@1 | 444 | 4.27 → 4.34 | 6.94 → 7.14 | 9.14 → 9.06 | 12.40 → 12.44 | 12.40 → 11.38 | 12.40 → 11.38 | 8.93 → 8.67 |
| exit8-8@1 | 1776 | 4.38 → 4.33 | 7.28 → 7.39 | 11.29 → 11.15 | 18.46 → 18.49 | 13.03 → 16.01 | 14.70 → 17.64 | 17.81 → 18.03 |
| opposite-150@5 | 1110 | 1.30 → 1.32 | 6.38 → 6.15 | 10.75 → 11.20 | 37.09 → 20.51 | 11.14 → 13.70 | 28.12 → 20.51 | 9.52 → 8.20 |
| opposite-8@5 | 1110 | 1.01 → 1.01 | 5.13 → 4.90 | 7.16 → 6.29 | 10.49 → 13.17 | 10.49 → 12.79 | 10.49 → 12.79 | 7.16 → 7.94 |
| opposite-150@1 | 222 | 4.94 → 4.80 | 8.00 → 7.24 | 10.76 → 8.73 | 13.49 → 10.79 | 8.95 → 10.79 | 13.49 → 10.79 | 9.64 → 10.17 |
| opposite-8@1 | 222 | 4.38 → 4.27 | 7.00 → 6.00 | 9.05 → 8.51 | 10.70 → 9.69 | 7.37 → 9.21 | 10.70 → 9.21 | 7.13 → 6.46 |

At the fixed **36.5043 ms** control cutoff, 146 control callbacks and 161 revised callbacks exceeded it. Only 55 of those crossings were on both arms. The three Python-overlap groups accounted for 136 → 155, and the other 12,876 pairs for 10 → 6. The three groups' individual increases in crossings were +5, +3 and +11. In the other groups P99 fell **16.03 → 15.78 ms**, but their maximum rose **51.08 → 65.37 ms**. The latter revised callback overlapped 59.92 ms of recorded GC. A shared heap makes it impossible to assign all of that collection to one build.

For the concurrent groups, the number of crossings overlapping GC rose from 55 to 76. Crossings with no observed GC went from 81 to 79. The number where calculation was the largest measured stage rose from 70 to 89. Those classifications overlap. At the exact revised rank, update 193 in the first concurrent block, no collection was observed. The snapshot took 18.38 ms, including 9.03 ms encoding, 4.35 ms writing and 4.91 ms replacing and committing. The control rank was a different update, number 69 in the reversed block. Both the same-run P99 increase and the change in which arm suffered a collection matter. [Cutoffs and paired stages](evidence267/new-p99.json) · [All 38 trials](evidence267/sensitivity.json)

The three concurrent groups were entirely inside the final Python regression job. In the unchanged-code shared-heap control P99 moved from **58.76 to 65.71 ms** across 444 pairs. In the unchanged-code separate-worker control it moved from **13.35 to 13.27 ms** across 888 pairs. These controls illustrate variability under different conditions. They are not error bars to subtract from any regression. The full [phase register](evidence267/all-phases.md) reports the direction of each comparison, including increases.

### Worker launches

| Test | Earlier file | p50 | p95 | Peak | Through first return, peak | Aggregate MHz |
|---|---:|---:|---:|---:|---:|---:|
| [vflat](evidence267/vflat.json) | 14/24 | 163.79 → 163.27 | 233.27 → 203.78 | 265.00 → 232.79 | 267.61 → 235.78 | 2270 |
| [vwide](evidence267/vwide.json) | 8/24 | 172.50 → 172.22 | 229.77 → 269.55 | 266.89 → 321.67 | 269.61 → 326.72 | 2262 |
| [vflatMatch](evidence267/vflatMatch.json) | 13/24 | 504.88 → 502.62 | 618.14 → 653.46 | 639.12 → 778.08 | 646.94 → 786.46 | 814 |
| [vwideMatch](evidence267/vwideMatch.json) | 21/24 | 487.06 → 432.52 | 663.03 → 537.69 | 694.58 → 589.00 | 707.73 → 595.99 | 847 |
| [logFlat](evidence267/logFlat.json) | 12/24 | 154.52 → 150.15 | 168.84 → 231.26 | 212.94 → 396.53 | 216.01 → 403.36 | 2298 |
| [logWide](evidence267/logWide.json) | 5/24 | 152.28 → 157.98 | 160.16 → 180.06 | 167.09 → 184.47 | 169.35 → 187.01 | 2351 |
| [reverseFlat](evidence267/reverseFlat.json) | 13/24 | 161.19 → 159.65 | 181.81 → 205.31 | 191.58 → 212.01 | 194.51 → 215.31 | 2347 |
| [reverseWide](evidence267/reverseWide.json) | 9/24 | 165.52 → 168.43 | 184.19 → 186.86 | 188.23 → 206.07 | 190.40 → 207.84 | 2307 |

Across 192 pairs the revised worker placed the first file earlier in **95**. The paired median placement change was **+0.182 ms**. Time spent on the first state improved in 112 pairs, median **−1.360 ms**. Scoring improved in 149 pairs, median **−0.995 ms**. Book processing improved in only 89, median **+0.100 ms**.

The worst first placement increased **694.58 → 778.08 ms**. Those were different processes under concurrent load. For the 778.08 ms launch, the preload clock was already at **367.69 ms**, the listener clock at **686.60 ms**, and state handling began at **692.90 ms**. The entire first state took 93.56 ms. This is a start-of-process delay before most of the scoring work. The maximum first-state time over all launches fell **214.77 → 111.03 ms**. Neither the maximum placement nor the score improvement can be used as a substitute for the other.

Each group has 24 matched launches, 48 processes. The first-file clock measures time to snapshot placement. Through first return also includes the remaining first callback work. Aggregate MHz is the median sampled Windows counter across the group. It does not identify the speed of the worker thread.

### File work

| Experiment | Writes / build | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Shared / open on thread | 8446 | 0.42 → 0.42 | 1.40 → 1.40 | 2.08 → 2.05 | 10.64 → 13.23 | 0 → 0 |
| Shared / data transfer | 8446 | 0.21 → 0.21 | 0.87 → 0.88 | 1.40 → 1.34 | 43.09 → 19.95 | 0 → 0 |
| Shared / close | 8446 | 0.08 → 0.08 | 0.33 → 0.30 | 0.54 → 0.54 | 3.16 → 1.52 | 0 → 0 |
| Shared / three calls combined | 8446 | 0.72 → 0.72 | 2.61 → 2.58 | 3.85 → 3.77 | 44.39 → 22.32 | 0 → 0 |
| Shared / full write interval | 8446 | 0.77 → 0.77 | 2.81 → 2.78 | 4.19 → 4.06 | 44.54 → 22.59 | 0 → 0 |
| Shared / replace and commit | 8446 | 0.71 → 0.70 | 2.66 → 2.59 | 4.35 → 4.35 | 8.79 → 27.10 | 0 → 0 |
| Separate / open on thread | 2226 | 0.40 → 0.40 | 0.58 → 0.61 | 0.76 → 0.87 | 1.63 → 2.10 | 0 → 0 |
| Separate / data transfer | 2226 | 0.21 → 0.21 | 0.39 → 0.40 | 0.52 → 0.60 | 8.46 → 12.88 | 0 → 0 |
| Separate / close | 2226 | 0.08 → 0.08 | 0.13 → 0.13 | 0.22 → 0.20 | 0.61 → 0.68 | 0 → 0 |
| Separate / three calls combined | 2226 | 0.69 → 0.69 | 1.02 → 1.06 | 1.30 → 1.60 | 9.16 → 13.43 | 0 → 0 |
| Separate / full write interval | 2226 | 0.75 → 0.74 | 1.10 → 1.14 | 1.38 → 1.77 | 9.31 → 13.53 | 0 → 0 |
| Separate / replace and commit | 2226 | 0.65 → 0.66 | 0.98 → 1.05 | 1.33 → 1.59 | 9.61 → 5.22 | 0 → 0 |
| Paced 5 Hz / open on thread | 90 | 0.00 → 0.00 | 0.00 → 0.00 | 0.21 → 0.44 | 0.21 → 0.44 | 0 → 0 |
| Paced 5 Hz / data transfer | 90 | 0.15 → 0.15 | 0.30 → 0.28 | 0.71 → 0.36 | 0.71 → 0.36 | 0 → 0 |
| Paced 5 Hz / close | 90 | 0.06 → 0.06 | 0.10 → 0.09 | 0.18 → 0.28 | 0.18 → 0.28 | 0 → 0 |
| Paced 5 Hz / three calls combined | 90 | 0.21 → 0.21 | 0.37 → 0.39 | 0.89 → 0.64 | 0.89 → 0.64 | 0 → 0 |
| Paced 5 Hz / replacement | 90 | 0.33 → 0.32 | 0.68 → 0.47 | 0.97 → 0.65 | 0.97 → 0.65 | 0 → 0 |

The worst shared write fell 44.54 → 22.59 ms and the worst replace-and-commit interval increased 8.79 → 27.10 ms. In the separate-process sample the maximum write increased 9.31 → 13.53 ms. In paced delivery both arms used 88 prepared handles for 90 writes. During a deliberately delayed open, six of nine generated updates completed before the open returned. [Independent fault and delay receipts](evidence267/independent.json).

I added [a journal destination check](../tests/journals267.cjs) to distinguish repeated writes from required independent records. It uses a private clock and contributes no timing measurements. Both builds made 33 append calls over 211 updates. Each entry and sale wrote to **three distinct destinations**. The mapping and sequence matched on all 211 publications. Removing two calls as duplicates would lose records. Each journal retains its original error and recovery path.

The open, transfer and close clocks are nested in the full interval. The snapshot clock also includes serialization. A slow interval can include time off CPU. Stage percentiles are not additive. Fault injection and a deliberately delayed open exercise the original failure handling. The injected delay does not simulate a 1.414-second synchronous transfer.

## 5. Delivery, integrity and limits

- **543 Python tests passed**, followed by six launcher and recorder rechecks. **87 JavaScript suites passed**. The original builds used for comparisons were reconstructed and hashed. The installed observer preparation and selection agreed on build `da6b5849` with 19 cache files. Preparation used empty input.
- The verifier rechecked **15,312 shared-heap pairs** including warm-up, **4,884 + 3,552 warm sequential pairs** and **4,884 warm alternating pairs**. The unchanged-code controls are separate. Each receipt carries its own delivery, hash, sequence or timing checks. Shared runs verified matching snapshots, account results and the normalised journal. Deliberate source identifiers differ. The alternating driver also checks publication byte counts and per-run snapshot and ledger hashes.
- **2,020 clock-paced publications** across both builds comprise 1,176 Windows publications and 844 pipe publications. The expected sequence and account assertions passed. The pipe checks verified 211 accepted publications per worker and all eight observer books ended without a disabled flag. All six selected purchase checks agreed at 975 units in that fixture. Injected disk errors are a separate test, with seven expected failures.

These checks bound what happened to the supplied publications. They cannot establish what a broker sent, tick-level engine latency, UI paint delay or the absence of future live drops. I did not change the live feed or power settings, replay sessions, restart the application, place an order, commit or deploy. There is no claim of higher trading profits. The pre-existing cash rounding edge documented in Doc 266 remains outside this performance change.

## 6. Reproduce or challenge these findings

1. From the project root run `py -3.13 -B research/audits/check267.py` to rebuild the control in temporary storage and recompute the retained receipts. This reads generated results and does not launch trading or perform a replay. [Verifier](../research/audits/check267.py) · [Reverse patch](evidence267/restore-control.patch)
2. Check [all 37 workload definitions](evidence267/workloads.json), [job intervals](evidence267/timing.json), [review assignments](evidence267/agents.json), [JavaScript checks](evidence267/verifiedJS.json), [Python and launcher checks](evidence267/python.json), [injected conditions](evidence267/independent.json) and [the summary](evidence267/summary.json). The ten agents worked in groups under the available concurrency limit.
3. Inspect [individual long calls](evidence267/tails.json), [file timings](evidence267/file-calls.json), [the original trial groups](evidence267/original.json) and [the current trial groups](evidence267/current.json). The workload list gives the basename for each raw trace. The host samples cover processes and the activity panel. They do not prove why Windows delayed one particular call.
