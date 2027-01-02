# 259 · Why the observer reached 319 ms and what changed
2 January 2027 · Review of [Doc 258](258_OBSERVER_LATENCY_AND_TICK_INTEGRITY_02JAN.md) · Generated inputs only

**The latency problem is reduced, with important exceptions.** Under concurrent Python tests, calls over 40 ms fell from 137 to 116 in 888 warm pairs. While a position was open, the worst call fell from 108.49 to 91.43 ms. Overall, one closing callback still took 215.63 ms. A separate paced Windows trial hit 397.59 ms at startup. There is no verified maximum latency or guarantee of future tick delivery.

**Scope.** Changed the detached observer's calculations, serialization and Windows input pipe. Kept every calculation opportunity, the all-in account terms, entries, exit tests, fee math, book selection, clock rules, subscriptions, publication cadence, CPU priority, V8 limits and atomic file replacement. No broker connection, historical replay, tape, app restart, live configuration change or deployment. This measures performance and equivalence, not profitability.

## 1 · What happened in the previous measurement

The [original loaded trace](evidence258/matched-load.json) used 232 generated seconds, excluded the first ten and ran both versions in one Node process alongside Python tests. The logical rate was 1 Hz. The loop did not wait a second between messages. There were 150 option rows, ten central five-level option ladders, 50 stocks and 21 chain strikes.

| Zero-based input | Sequence | Pre-258 ms | Doc 258 ms | Market state in the fixture |
|---|---:|---:|---:|---|
| 170 | 342 | 145.0143 | **319.1989** | 40 s after sale |
| 178 | 358 | **189.1258** | 126.9341 | 48 s after sale |

The 130.07 ms increase is the difference between maxima at two different inputs. At 170 the actual paired penalty was 174.18 ms. The earlier run's p99 also worsened from 161.43 to 223.28 ms. Neither maximum represents execution time on the market feed or a trade entry.

The old trace had no per-stage or GC timestamps for that call. A fixed loop of 16,000 integer operations immediately before and after the 319.20 ms call took 161.2 and 161.9 microseconds. It took 383.2 and 2,113.5 microseconds around the old 189.13 ms peak. That is consistent with slow or interrupted execution affecting even unrelated arithmetic. Neither temperature, Windows scheduling, clock frequency nor one precise function can be identified as the cause from that evidence.

Three cross-checks constrain the explanation.

* [Same-build control](evidence259/identical.json) ran the identical Doc 258 worker twice, alternating order under one competing arithmetic thread. The first pair peaked at 142.56 and 109.74 ms. Reversing order gave 67.23 and 67.02 ms. An isolated peak is unstable even with no code change.
* In four new Python-contention pairs, input 170 on the updated worker took 17.13, 22.87, 21.96 and 11.37 ms. On the frozen Doc 258 control it took 17.10, 17.88, 27.81 and 12.07 ms. There is no repeatable 319 ms calculation tied to this input. The competing suite does not execute the same instruction at the same moment on different runs.
* In [the new loaded run](evidence259/concurrent.json), the slowest updated nonterminal state, input 204, took 176.17 ms across several stages. Scores and serialization each took about 39 ms, history sampling 23 ms, file write 12 ms and replacement 33 ms. The slowest overall was the terminal state at 215.63 ms. Books occupied 128.73 ms including just 3.99 ms of learning. Replacement took 41.24 ms. The separate [real stdin trace](evidence259/pipe.json) confirms 12 synchronous journal appends at closing. It does not assign all 128.73 ms to disk. Each journal still has its own success or failure boundary.

## 2 · Repairs and independent challenges

Ten agents worked in batches. The parent integrated the changes, added the encoder and Windows transport fixes, and ran the comparisons. The [source hashes](evidence259/source.json) and [reverse patch](evidence259/restore-control.patch) cover nine production files. The [JS receipts](evidence259/verified.json) contain exact per-suite commands and results.

| Review | Production change or challenge | Direct check |
|---|---|---|
| 1. CPU and attribution | Reconstructed both old maxima, inspected the fixed arithmetic probes and distinguished a state handler from an engine tick. | Same-build control and reversed first movers. No clock, power or scheduling overrides. |
| 2. Option wings | [Flows](../apex/static/insight-flows.js) shares the current and prior implied-volatility comparison across the two sides and seller diagnostics of one prepared view. | [flow259](../tests/flow259.cjs) compared 2,781 views. The 40 full pairs needed 400 wing calculations instead of 1,200. OI stayed independent. |
| 3. Score model | [Model](../apex/static/insight-model.js) avoids redundant contract key construction and computing a complete dial just to describe a result. | [model259](../tests/model259.cjs) matched 160 complete frames, 2,176 candidates and two restorations. Keys 4,493 → 2,566. Extra dials 149 → 0. |
| 4. Equities | [Stocks](../apex/static/insight-stocks.js) shares direction-independent comparisons and ranking, avoids temporary 5/15-minute paths and retains source and reconnect checks. | [stocks259](../tests/stocks259.cjs) matched 1,080 comparisons including 346 full 15-minute readings, primary fallback, brief and held paths. |
| 5. Accounts | [Learning](../apex/static/learning254.js) builds full records directly. [Accounts](../apex/static/accounts254.js) copies price and size without sharing mutable fills. | [budget259](../tests/budget259.cjs) matched 2,784 steps, 174 ordered rows, six funded paths. Median sampled held heap delta 71,176 → 60,160 bytes. Unsampled post-sale 5,872 → 5,888. These are noisy allocation observations. |
| 6. Levels | [Levels](../apex/static/insight-levels.js) maintains speed and long balance windows only for the futures reader that consumes them. All stock and option levels, retests and rankings remain. | [levels259](../tests/levels259.cjs) matched 760 views and 19,000 stock results. Avoided 32,298 unused history writes, preserved all 377 futures speed and 367 balance writes. |
| 7. Depth | [Research](../apex/static/insight-research.js) reads signed prints from the validated quote map and delays quiet-ladder allocations. Flow and research histories stay separate. | [depth259](../tests/depth259.cjs) matched 120 samples and 5,088 pulse views. Map constructions 1,789 → 1,355. |
| 8. Benchmark | Reviewed first-mover bias, clocks and memory sharing. [pressure259](../tests/pressure259.cjs) captures stage and GC intervals. | Even and odd frequencies balance first mover. Thread CPU readings are too coarse to subtract from elapsed time. GC overlap is already inside elapsed time. |
| 9. Integrity | Independently reviewed all eight JS changes. [Encoder](../apex/session_evidence.cjs) copies adjacent anchor and stock bytes only for identical objects in one snapshot. Pulse age, state, size and response remain current. | [encode259](../tests/encode259.cjs) matched 180 snapshots per version with escaped text, changed rows, missing/non-finite numbers and growth. Writes 22,983 → 21,312, stringifications 8,444 → 7,706. |
| 10. Delivery | [channel259](../research/audits/channel259.py) follows commits, sends, receives, browser reads and trade vectors through the real Windows path. This exposed the separate Python writer stall. | [Recorder](../apex/evidence_recorder.py) and [pipe tests](../tests/test_pipe259.py) address startup blockage, broken readers, partial handle creation, fallback and EOF. See §4. |

**Versioning matters.** Changing the hashed score and learning sources changes the score, study and evolution identifiers. Their compatibility checks remain enabled. An old plan can be withheld after restart even when matched generated account outputs agree. No prior records were relabelled. The changes take effect on normal process restart.

## 3 · Paired performance

[Machine-readable summary](evidence259/summary.json) · [Timing harness](../tests/pressure259.cjs) · [Validator](../research/audits/check259.py)

All comparisons below use the actual Doc 258 JS as control. Times in ms. Each cell reads **control → updated**. Nearest-rank percentiles pool all warm calls in the named runs, including the close. The first ten logical seconds are excluded, not just ten inputs. The position runs from second 40 through immediately before 130.

| Workload | Pairs | Median | p95 | p99 | Maximum | >40 ms |
|---|---:|---:|---:|---:|---:|---:|
| [Python tests, 150 populated 1 Hz](evidence259/concurrent.json) and [reversed](evidence259/swap.json) | 888 | 19.19 → 18.25 | 58.56 → 57.75 | 107.44 → 103.85 | 226.53 → 215.63 | 137 → 116 |
| [One CPU thread, 150 populated 1 Hz](evidence259/loadA.json) and [reversed](evidence259/loadB.json) | 888 | 13.23 → 12.87 | 33.33 → 32.27 | 44.98 → 41.15 | 66.83 → 62.82 | 19 → 11 |
| [8 basic, 1 Hz](evidence259/normal.json) | 222 | 7.85 → 7.55 | 21.36 → 21.73 | 29.04 → 30.17 | 30.51 → 38.90 | 0 → 0 |
| 150 basic, 1 Hz | 222 | 7.24 → 7.14 | 20.13 → 20.07 | 29.96 → 30.52 | 37.89 → 37.14 | 0 → 0 |
| 8 basic, 5 Hz | 1,110 | 1.49 → 1.44 | 8.26 → 8.10 | 17.64 → 17.12 | 30.54 → 30.22 | 0 → 0 |
| 150 basic, 5 Hz | 1,110 | 2.31 → 2.21 | 14.91 → 11.44 | 27.62 → 27.91 | 58.13 → 108.23 | 4 → 6 |
| [150 populated, 1 Hz](evidence259/depthrun.json) and [reversed](evidence259/depthrev.json) | 444 | 14.02 → 13.12 | 42.52 → 39.47 | 74.71 → 96.20 | 102.07 → 113.41 | 25 → 22 |
| 150 populated, 2 Hz | 888 | 9.50 → 8.46 | 39.28 → 38.03 | 72.38 → 71.38 | 141.27 → 228.65 | 44 → 43 |
| [External input buffers, 150 populated, 2 Hz](evidence259/packed.json) | 888 | 8.13 → 7.94 | 28.42 → 26.57 | 46.59 → 43.07 | 91.79 → 89.02 | 16 → 12 |
| [External input buffers, 150 basic, 5 Hz](evidence259/packedflat.json) | 2,220 | 2.73 → 2.61 | 17.59 → 17.77 | 29.32 → 26.32 | 105.86 → 64.06 | 9 → 6 |
| External input buffers, 8 basic, 1 Hz | 444 | 9.89 → 9.55 | 26.47 → 26.89 | 48.84 → 43.98 | 73.33 → 67.34 | 7 → 5 |

### Where the tails moved

* **Python contention.** Of 888 pairs, 360 had an open position. Held p95 44.41 → 43.40, p99 86.79 → 67.82, maximum 108.49 → 91.43. Across all nonterminal warm inputs the maximum fell 226.53 → 176.17. Among four closing calls the maximum grew 126.86 → 215.63. Across all calls over 100 ms there were 11 → 10. Counting only post-sale nonterminal inputs there were 8 → 9. GC overlap fell from 142 calls to 114.
* **One competing arithmetic thread.** Held maximum fell 66.71 → 57.06 but held p95 rose 27.30 → 28.20 and p99 rose 33.62 → 38.04. These are distinct workloads. The earlier Python task's load was variable and not identical between runs.
* **Retained test inputs.** The 108.23 ms basic 5 Hz call overlapped a GC event for 86.16 ms. The 228.65 ms populated 2 Hz call overlapped GC for 165.55 ms. That time belongs inside the measured phases. The two workers and all future strings compete for the same 96 MiB V8 old generation in this test. Production runs one worker per process and receives future lines as they arrive.
* **Sensitivity check.** In the separate buffer rows, every input was round-tripped and checked before use. The first populated 2 Hz run measured 34.43 → 5.62 MiB of JS heap during setup. Total process memory need not fall because buffers use external storage. The test requests GC before timing only. The new maxima do not erase the earlier regressions. Even with external buffers the held 2 Hz maximum increased 70.03 → 89.02 ms. Different host conditions, input storage and timing of collection prevent a precise causal subtraction.
* **Controls.** No input was omitted to get the lower figures. The instrumented observer captures existing clocks in a private copy. Timing includes the anchor line and state handler. Stage fields describe the state line only. The two workers alternate order, using real temporary storage, and see the same simulated arrival time. Their shared V8 runtime can charge either participant for a collection. Paired snapshots must be byte-identical after every update. The separate generated equivalence suite also checks stale data, reversed rows, calls, puts and a deliberately missing sequence.

## 4 · Windows delivery and cold starts

A separate failure mode was visible even when the aggregate calculation improved. In [the diagnostic run](evidence259/channel.json) the second write took 447.52 ms while the first handler took 420.13 ms. The next send started 237.29 ms behind its scheduled time. The recorder waits synchronously for its pipe and reads a latest-state slot. A busy child can delay the next read long enough to skip an intermediate publication.

The recorder now requests a **256 KiB bounded anonymous pipe on Windows**. Both handles start private. The child receives a duplicate of the read side. The parent closes its read copy and retains a buffered writer with the existing flush per publication, shutdown, broken-pipe and watchdog logic. Setup failure falls back to the original pipe. Non-Windows launch is unchanged. No extra reader, queue thread, signal batching, early rejection or modified staleness limit. Only a short burst fits. A persistently slow child can still block the next write, and queued states can still age out. An accepted write is not evidence that JS has processed it.

[Forced-stall check](evidence259/python.json) used four 48 KiB states with anchors followed by a 320 KiB state. Both streams matched the same SHA-256 over 524,348 bytes. The old first flush waited 600.45 ms. The updated first four took 0.05, 0.03, 0.03 and 0.03 ms. The fifth still waited 600.36 ms. This localizes the gain and its limit. No claim that buffering accelerates calculation.

### Wall-clock results

[Windows ABBA](evidence259/buffered.json) · [Windows BAAB](evidence259/buffered-reverse.json) · [separate stdin pair](evidence259/pipe.json) · [reverse pair](evidence259/pipe-reverse.json)

| Test and scope | Per build | p95 ms | Maximum ms |
|---|---:|---:|---:|
| 4 Hz Windows recorder write including flush | 196 | 1.58 → 0.29 | 172.13 → 0.62 |
| 4 Hz schedule to start of send | 196 | 18.10 → 18.51 | 25.26 → 36.43 |
| 4 Hz Node handler, all | 196 | 49.28 → 48.54 | 209.84 → 397.59 |
| 4 Hz after first call of each start | 192 | 42.22 → 38.53 | 132.16 → 77.55 |
| 4 Hz with a position | 80 | 39.42 → 32.74 | 62.09 → 77.55 |
| 5 Hz separate rich stdin processes, all | 422 | 42.05 → 38.10 | 246.30 → 313.47 |
| 5 Hz after first call of each start | 420 | 39.98 → 36.76 | 158.07 → 119.28 |
| 5 Hz with a position | 182 | 60.95 → 28.85 | 158.07 → 58.04 |

The 4 Hz test used the current Python harness and unchanged polling method around both versions. The control used the old standard pipe. The revised arm used the new launch function. In the reversed run other generated jobs overlapped parts of the run. Handler timing includes processing through the end of the line, not the earlier IPC wait. The 5 Hz test uses a Node producer with actual stdin and disk, independent of the Python buffer change. Background loads varied, including Python tests in the first pair and some browser verification near the end of the second pair. Small numbers of independent launches limit tail comparisons.

**Continuity.** Across both final Windows orders, all 392 scheduled publications had matching read, send and handler sequences. The simulated tab also saw all 49 distinct states in each trial. Signal, fill and last held reading used sequences 26, 28 and 66. The sale first appears on 68. At 5 Hz, 844/844 generated states arrived across four child processes. All eight books reported and all six funded comparison accounts bought 975 units and sold. These are generated dashboard publications, not exchange ticks. No inference about live exchange receipt or the absence of a gap under prolonged overload is justified.

**Cold-start challenge.** [48 isolated launches](evidence259/cold.json) alternated order and gave each worker a fresh process and fully populated first state. Median first handler 72.28 → 74.25 ms, p95 112.17 → 110.43, maximum 295.48 → 136.07. All snapshots had the same hash. This cannot overrule the separate 397.59 ms Windows result. During development, a moving test clock made an exact byte check fail. [A four-process diagnostic](evidence259/trial.json) happened to pass. Repetition isolated a journal length of 6,484 versus 6,482 bytes in health.bytes. A common receipt time makes the comparison meaningful. The final test also matches the actual file length and times with monotonic clocks. Production time is unchanged.

## 5 · Verification and reproducibility

* [37 JS suites](evidence259/verified.json) passed. Their command arrays use `<control>` for the reconstructed reference. [parity258](../tests/parity258.cjs) checked 381 inputs, 342 snapshots and 535 ledger lines in 39 files per build, with only verified version fields normalized. Both detected the injected gap. [pressure259](../tests/pressure259.cjs) checked another 9,744 matched inputs per build, 9,324 warm. The same-build negative control is counted separately. It verifies snapshots, health counters, terminal status, fills, 36 path marks and ordered evolution entries except the source method ID.
* [Python and browser receipts](evidence259/python.json) contain a 401-test core pass on the finalized JS before the Windows launcher change, 34 focused pipe and continuity passes and 62 recorder/integration passes after the change, plus three offline browser checks. Suites overlap. This is not a claim of 500 unique tests or a post-change run of every repository test.
* The [checker](../research/audits/check259.py) verifies current source digests, recreates the reference in a fresh temporary folder, checks receipt consistency and recomputes summary statistics. It does not reproduce the original timings or authenticate the machine. All source digests use UTF-8 and LF. The baseline is the local tree before these edits, including prior uncommitted changes. No Git branch or external working tree was substituted.

From the repository root with the same Python and Node dependencies, verify existing receipts first. Generate additional examples only into fresh names.

```powershell
py -3.13 -B research/audits/check259.py
$ref = Join-Path $env:TEMP ("audit259_" + [guid]::NewGuid().ToString("N"))
py -3.13 -B research/audits/check259.py --restore $ref
node tests/parity258.cjs $ref
node tests/encode259.cjs $ref
node tests/budget259.cjs $ref
node tests/levels259.cjs $ref
node tests/depth259.cjs $ref
node tests/flow259.cjs $ref
node tests/model259.cjs "$ref/apex/static"
node --expose-gc --max-semi-space-size=32 tests/stocks259.cjs $ref --heap
py -3.13 -B -m pytest -p no:cacheprovider -q -s tests/test_pipe259.py
node --max-old-space-size=96 --max-semi-space-size=16 tests/pressure259.cjs $ref auditload 150@1r 150@1@1r --load
node --expose-gc --max-old-space-size=96 --max-semi-space-size=16 tests/pressure259.cjs $ref auditpacked 150@2r 150@2@1r --packed
py -3.13 -B research/audits/channel259.py $ref --buffered --stem auditbuffer
node tests/cold259.cjs $ref 12 auditcold.json
```

For exact case ordering see the specs in each receipt. The suffix `r` selects populated data. The second @ reverses first mover. Use `--same --load` for the negative control. To check concurrent Python conditions use the core command in python.json alongside the 150@1r pair without the artificial load thread. Use [pipe259](../tests/pipe259.cjs) in a disposable copy with a clean output directory. It refuses to overwrite existing receipts. Run both ordinary and `--reverse` orders.

**Remaining limits.** These changes reduce duplicate work and bound the effect of a short blocked reader. A slow cold start, a collection, a busy host or a delayed file operation can still breach a publication interval. The normal latest-state reader has no infinite backlog. Deferring journal receipts, suppressing a quote, accepting stale input, raising priority over trading threads or cutting the scored universe would change safety or data semantics. None was used to reduce a measured peak.
