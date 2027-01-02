# 263 · Observer startup, updates during a position and the full regression register

2 January 2027 · Windows · Generated inputs only

**Verdict.** Five files now perform less redundant work. The new account cache passed the changed-ladder tests after a correction. The updated worker did not deliver a dependable reduction in the worst measured delays. All 540 Python checks, 58 JavaScript suites and 1,628 paced deliveries passed. No tape replay, live restart or broker access. Local prepared build `ffdad3bb` produced 19 cache files with empty input. The recorder selected this prepared configuration in a read-only check. No commit or push.

## Why this kept recurring

Previous reviews followed the largest number in the latest experiment. A peak can shift to another phase, input, execution order or condition even if both arms use identical code. There was also no single report to show every slower phase alongside its reference. This made it easy to revisit one maximum at a time.

The [full register](evidence263/all-phases.md) now lists launch, time to first file, handler completion, score and book work on startup, entry, holding, sale, close, delivery and the first **two writes**. The [machine-readable register](evidence263/all-phases.json) includes exceedance counts. The [generator](../research/audits/latency_register263.py) flags every increase at stored precision. It can also read the previous summary format. It does not turn a slower comparison into an automatic strategy change.

I used ten agent assignments in batches. The work covered startup, accounts, seller scoring, historical sampling, encoder allocation, transport, independent account isolation, independent timing and history tests, encoder failure recovery and wire verification. The [first session record](evidence263/before-restart.json) preserves the recorded statuses before Windows powered off. All ten delivered findings. The last review's 55 checks are included in the completed Python run.

## 1. Where the original 87.42 ms went

The [source measurement](evidence262/vflatMatch.json) used two matched temporary directories, basic 150-option input and 24 fresh starts per version. Times are elapsed milliseconds. The compared peaks came from **different launches**. In trial 14 the other worker took 308.54 ms. In trial 13 the old worker took 370.75 ms. The updated worker went first in trial 13.

| Phase | Old worst, trial 14 | Updated worst, trial 13 | Difference |
|---|---:|---:|---:|
| Before spawn through first marker in the test preload | 160.80 | 241.25 | +80.45 |
| First marker through entry to interface creation | 159.57 | 230.12 | +70.55 |
| Interface creation, anchor and state delivery | 21.80 | 4.68 | −17.12 |
| State delivery through first atomic replacement | 87.35 | 40.89 | −46.46 |
| **Launch to file** | **429.52** | **516.94** | **+87.42** |
| Launch through full first callback | 429.96 | 520.51 | +90.55 |

At **471.37 ms** the updated process was just reaching interface creation. The preload marker comes after loading the test's fs and readline dependencies and before invoking the observer. Most of the added time precedes any state. On the updated peak, the first five overlapping [Windows frequency samples](evidence262/host-vflatMatch.json) were about 695–893 MHz. They measure the machine as a whole. They do not establish a thermal, battery, disk or scheduler diagnosis.

### Attempts to reduce startup

* The [require trace](evidence263/profile.json) separated module loading from the first callback. The first crypto import ran inside entry253.js. Adding their inclusive times together would double count it. The version hashes and deterministic account logic still use the original implementations.
* The earlier test captured stderr through a pipe. The Windows recorder opens an append-mode file. I added both configurations. The [file trace](evidence263/logprobe.json) and [isolated experiment](evidence263/sinkonly.json) tested bypassing stream creation for a regular log. It reached the file sooner in only **7/24** paired starts. The median paired difference was **+14.80 ms**. I removed this experiment from production. Both final arms use the same ordinary log behavior.
* Both final builds use separate prepared caches and the same flags. The offline preparation and the external Node version/CPU probe are outside the spawn-to-file measurement. I did not disable the runtime checks, change the heap, bypass the source checks, raise the observer's priority, extend freshness limits or suppress logging. Node version preflight is a separate cost. No improvement to pre-spawn Windows scheduling is claimed.

## 2. Repairs kept and independently checked

| Production change | Evidence and correctness boundary |
|---|---|
| [Account validation](../apex/static/accounts254.js) | Reuse priced sweep and fee validation only for identical requests within the publication. Retain the first matching factor. With eight additional branches, [604 generated steps across four cases](../tests/account263.cjs) showed 1,173 → 211 sweep calls and 1,170 → 208 fee calculations **per expanded case**. The 137 venue requests remained. Each account retains its own decision, fill and ladder. |
| [Changed ladder guard](../tests/isolate263.cjs) | An independent reviewer changed an ask from 100.25 to 102.25 inside a reused frame. The initial optimization incorrectly allowed four buys at the earlier price. I kept the correction that compares the retained scalar prices and quantities, request terms and relevant functions. **18 scenarios and 54 paired steps** covered changed or missing depth, stale terms, buy and sell mutations and independent receipts. The ordinary observer builds a new frame for each publication. This was a defect in the proposed optimization caught during review. |
| [Seller scoring](../apex/static/insight-flows.js) | Precompute fixed leg offsets only, rebuild quotes on every reading and avoid a second validation of the already matched endpoint. Keep the prior checkpoints, gap handling and OI order. [250 comparisons](../tests/sellers263.cjs) include 108 held readings. They removed 3,276 intermediate leg pairs and 949 redundant endpoint checks. |
| [History](../apex/static/insight-research.js) | Narrow the eligible window by whole second, then preserve reverse arrival order for fractional times. Avoid building unused marker and scenario collections. [680 frames, 430 held, 624 lookups](../tests/sample263.cjs) tested boundary behavior and marker retention. The measured lookup subset used 7,662 timestamp reads versus 176,262. |
| [Snapshot encoding](../apex/session_evidence.cjs) | Reuse at most 128 numeric offset pairs and a candidate printer. Object identities never survive the call. [130 cases](../tests/write263.cjs) exercised growth, oversized input, mutation and recovery. The repeated fixture created 13 offset pairs instead of 1,573. This count concerns those pairs only. Disk writes and atomic replacement remain synchronous. |
| [Python handoff](../apex/evidence_recorder.py) | Assemble each line once. Preserve anchor first, state second, one flush, the watchdog and accounting only after a successful flush. [55 generated checks](../tests/test_send263.py) covered exact bytes, 0–320 KiB, long sequences, UTF-8, partial writes that raise, failed flush, stop and a wake during transfer. |

The [58 JavaScript receipts](evidence263/verifiedJS.json) and [Python results](evidence263/python.json) cover these changes. The pressure tests compared current snapshot bytes after every pair. They checked ledger equality after excluding only the source-derived method ID. A0, B, C, D, apex_edge_base and apex_edge_test each bought and sold once in the fixture, with 975 units from the existing all-in sizing rule. Each real book continues to use its own eligible capital and contract terms. The eight observer streams stayed enabled. No entry, exit, fee schedule, time filter, champion, routing or allocation rule was changed.

## 3. Startup comparisons

The [harness](../tests/startup263.cjs) compares 24 pairs per row. Both arms run on the same Node executable, with separate prepared caches, 96/16 MiB limits, identical generated inputs, fixed quote age and one worker at a time. All starts compare complete snapshot bytes. “Earlier file” counts pairs where the update replaced the first file sooner. Through first return includes the rest of that first handler. Aggregate MHz is the median Windows machine-wide actual frequency during that row. It is neither a speed limit nor a per-core measurement.

* Basic uses 150 options and eight depth rows. Populated uses the larger stock, OI and depth fixture. vflat and vwide compare the working tree with the frozen temporary reference. Match and all additional tests use sibling temporary directories of equal path length. The log variants use a file for stderr, as the app does.
* Both Match rows ran alongside the Python suite, and the basic row overlapped JavaScript checks too. At the revised basic peak, 608.16 ms preceded the preload marker, 516.32 ms went from there to interface creation, 12.57 ms to state handling and 127.22 ms to the first file. The earlier handler itself had taken 132.49 ms at the control maximum. Windows was reporting a median of about 520 MHz for that block. On the populated Match test the median was about 464 MHz. The High performance scheme was already selected and its reported maximum processor setting was 100%. No power policy, CPU affinity, thermal control or app process priority was changed.
* Windows recorded an orderly power-off. The OS session ended before the first Python, JavaScript and Windows runs completed. I reran all three suites. Pre-restart measurements are kept as separate evidence. The script filenames beginning with “final” in the pressure receipts refer to completed JavaScript comparisons before that shutdown. The later Python line-assembly change does not run inside those JavaScript comparisons.

| Test | Earlier file | p50 | p95 | Peak | Through first return, peak | Aggregate MHz |
|---|---:|---:|---:|---:|---:|---:|
| [vflat](evidence263/vflat.json) | 12/24 | 307.76 → 268.40 | 682.32 → 635.30 | 714.21 → 935.77 | 717.41 → 944.11 | 928 |
| [vwide](evidence263/vwide.json) | 15/24 | 895.29 → 864.48 | 1175.72 → 1061.10 | 1178.09 → 1069.29 | 1186.82 → 1084.19 | 488 |
| [vflatMatch](evidence263/vflatMatch.json) | 10/24 | 875.50 → 926.11 | 1056.63 → 1111.26 | 1077.26 → 1264.27 | 1083.94 → 1276.60 | 520 |
| [vwideMatch](evidence263/vwideMatch.json) | 11/24 | 990.53 → 987.19 | 1223.19 → 1163.88 | 1317.56 → 1202.78 | 1323.96 → 1212.19 | 464 |
| [logFlat](evidence263/logFlat.json) | 9/24 | 274.50 → 467.43 | 858.77 → 910.57 | 988.08 → 997.70 | 994.17 → 1007.91 | 694 |
| [logWide](evidence263/logWide.json) | 11/24 | 246.45 → 224.33 | 877.85 → 642.84 | 1047.34 → 915.40 | 1051.13 → 926.48 | 965 |
| [singleFlat](evidence263/singleFlat.json) | 6/24 | 200.34 → 212.10 | 326.99 → 522.66 | 494.55 → 547.83 | 498.02 → 552.63 | 1745 |
| [singleWide](evidence263/singleWide.json) | 15/24 | 227.41 → 216.95 | 495.21 → 464.83 | 533.67 → 542.74 | 535.29 → 545.26 | 1656 |
| [reverseFlat](evidence263/reverseFlat.json) | 7/24 | 197.19 → 203.41 | 290.44 → 295.32 | 292.29 → 359.20 | 294.01 → 363.13 | 1858 |
| [reverseWide](evidence263/reverseWide.json) | 10/24 | 220.40 → 227.30 | 300.20 → 276.08 | 380.09 → 386.90 | 381.72 → 388.61 | 1734 |
| [directFlat](evidence263/directFlat.json) | 15/24 | 215.09 → 210.80 | 297.21 → 317.29 | 418.39 → 397.40 | 419.91 → 401.42 | 1733 |
| [directWide](evidence263/directWide.json) | 10/24 | 219.67 → 228.43 | 457.67 → 457.33 | 522.15 → 661.10 | 527.85 → 667.08 | 1649 |

### Activity monitor and final order check

The monitor was a measurable competing process. Shortly after the restart it had accumulated 461 seconds of CPU time in roughly 10 minutes of wall time while following several process trees. I reduced the priority of **only this temporary monitor** to Below Normal during logFlat. It remained visible. No global monitor configuration changed. That row spans the priority change.

After the regression suites finished, singleFlat and singleWide used the normal job wrapper. All six revised singleFlat launches over 330 ms overlapped high monitor CPU activity. Five slow trials clustered at indices 3, 7, 11, 15 and 19. The counter samples span intervals beyond individual trial boundaries. They do not prove that the monitor caused each delay.

I repeated both shapes with the host sampler registering its own PID directly. The same monitor still tracked the process and its children. The reverse rows use BAAB, followed by direct rows using ABBA. In the basic case the panel used **4.875 CPU seconds over 15.163 wall seconds** with the wrapper, **1.359 over 12.549** in the first direct test and **1.672 over 13.730** in the second. Both builds were faster in the basic direct comparisons than the wrapped basic maximum. The update lost on peak in the reverse basic test and won on peak in the other order. The last populated peak of **661.10 ms** comprised 101.52 ms through preload, 408.31 ms setup, 9.86 ms to first state and 141.40 ms to the file. Host load varied and job registration was not randomized. This is useful evidence about measurement costs, not an application speedup attributable to the monitor.

Across **288 pairs** of final launches, the update placed the file earlier in **131**. The populated p95 improved in all six settings, while the basic p95 was worse in five of six. **Startup is unresolved.** Any report showing just one of the lower maxima would be misleading.

## 4. Where latency remains

The [paired harness](../tests/pressure263.cjs) times the same generated inputs on two independent module graphs in one JavaScript heap. It drives them as fast as possible. Hz here describes the logical timestamps. Warm rows exclude the first ten logical seconds. The raw logs retain those rows. All times are milliseconds with nearest-rank percentiles. The arrows compare the frozen Doc 262 code with the update. The result includes the whole held interval from entry to just before sale.

* **17 post-restart timing groups** contain 15,312 paired inputs and 14,652 warm pairs. These include the reversed-order and eight-sale checks. Entry peaks improved in 12 groups, held peaks in nine, sale peaks in nine and overall peaks in five. Twelve groups improved on overall p95 and six on p99. Across this fixed mixture, callbacks over 20 ms fell 3,627 → 3,616. Counts above 40 rose 1,039 → 1,046, above 100 rose 12 → 18 and above 200 rose 0 → 2. These are sample counts across different workloads. They should not be interpreted as a probability for a live trading day.
* **Python competition.** The first two post-restart blocks together had higher peak and p99. At the 97.25 ms peak, logical index 78, the reference took 34.94 ms. The pre-handler 16,000-step integer probe took 129.3 → 350.1 µs and measured garbage collection overlapped 20.25 ms of the revised handler. In the sustained group the 147.55 ms peak at 96 contained 92.62 ms of calculation, including 52.87 for books, and 34.69 ms of collection overlap. That group also overlapped the Windows instrumented trial for part of its run.
* **Pressure with 150 options at 5 Hz.** In [ordinary](evidence263/normal.json) and [opposite](evidence263/opposite.json) order, the revised peaks were 161.71 and 239.10 ms. Collection overlapped 156.1 and 213.1 ms respectively. In [the rich 2 Hz case](evidence263/rich.json), snapshot work took 185.26 ms of 234.09, with 170.11 ms of collection overlap inside the full callback. Overlaps are not additive. Keeping the generator's future rows in buffers cut the 150-option 5 Hz peaks to 58.61 → 58.11. Buffering only changed the test data's storage. Production has one worker graph, does not retain all future inputs, and never requests a collection.
* **CPU competition and entry.** A competing arithmetic thread produced a revised maximum of 121.47 ms on entry. Of that, 90.32 was calculation including 56.12 for books, with no detected collection. The two local speed probes were similar. That observation cannot be dismissed as a GC event or solely attributed to processor speed. The new validation reduced duplicated calculations, but the cost of the whole entry can still rise.
* **Eight options.** In eight repeated 1 Hz comparisons the entry peak fell 55.21 → 38.42 and sale peak 92.27 → 47.75. Held peak increased 59.86 → 91.62. Two identical copies of the old code peaked at 128.07 and 86.37. Two copies of the update peaked at 77.96 and 91.91. Those controls demonstrate variability. They do not disprove the slower revised results.

### Complete pressure table

Labels give option count and logical frequency. Python and sustained ran alongside the Python tests. preRestart and preLong completed before the shutdown, and stay separate from post-restart results. Normal and opposite vary workload order and which side runs first. CPU adds an arithmetic competitor. Rich adds depth and OI. Packed and packedflat vary how the test inputs are stored. exit8 repeats the eight-option sale. The two same-code rows are controls and bring another 3,712 pairs.

| Test | Warm pairs | p50 | p95 | p99 | Peak | Entry peak | Held peak | Sale peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| python-150@1 | 888 | 29.36 → 28.91 | 56.82 → 55.95 | 74.37 → 77.23 | 82.24 → 97.25 | 66.15 → 53.40 | 80.99 → 97.25 | 46.72 → 92.13 |
| sustained-150@1 | 888 | 36.17 → 36.55 | 66.90 → 67.36 | 82.42 → 88.28 | 118.59 → 147.55 | 118.59 → 90.06 | 118.59 → 147.55 | 92.99 → 65.39 |
| preRestart-150@1 | 888 | 20.79 → 20.63 | 37.36 → 36.81 | 49.30 → 45.29 | 65.18 → 59.53 | 45.68 → 59.53 | 52.05 → 59.53 | 43.46 → 48.03 |
| preLong-150@1 | 888 | 20.22 → 20.26 | 38.02 → 40.39 | 48.12 → 51.30 | 68.75 → 69.44 | 43.05 → 40.39 | 43.98 → 63.81 | 36.31 → 35.69 |
| normal-8@1 | 222 | 9.28 → 9.44 | 41.12 → 38.72 | 47.88 → 50.09 | 59.95 → 62.85 | 19.83 → 16.58 | 46.58 → 45.44 | 13.45 → 14.19 |
| normal-150@1 | 222 | 12.45 → 13.51 | 46.89 → 39.98 | 60.88 → 62.81 | 85.49 → 74.76 | 17.49 → 15.05 | 57.31 → 74.76 | 11.50 → 11.02 |
| normal-8@5 | 1110 | 2.68 → 2.66 | 18.49 → 18.13 | 39.72 → 39.90 | 72.02 → 74.02 | 14.70 → 12.81 | 34.39 → 74.02 | 27.03 → 22.51 |
| normal-150@5 | 1110 | 4.02 → 3.94 | 20.25 → 20.01 | 43.38 → 42.28 | 123.01 → 161.71 | 20.15 → 21.82 | 72.59 → 161.71 | 16.41 → 14.51 |
| cpu-150@1 | 888 | 23.54 → 23.53 | 58.20 → 59.47 | 75.24 → 79.00 | 97.91 → 121.47 | 60.96 → 121.47 | 76.89 → 121.47 | 68.70 → 57.62 |
| rich-150@1 | 444 | 16.70 → 16.76 | 55.37 → 53.36 | 75.22 → 68.70 | 121.08 → 102.36 | 41.82 → 56.92 | 121.08 → 68.70 | 34.98 → 52.30 |
| rich-150@2 | 888 | 11.36 → 11.36 | 52.30 → 55.51 | 93.34 → 103.40 | 141.65 → 234.09 | 76.60 → 44.05 | 118.00 → 71.19 | 55.55 → 45.44 |
| packed-150@2 | 888 | 10.73 → 10.83 | 45.08 → 43.46 | 68.83 → 70.90 | 84.58 → 132.49 | 80.08 → 91.76 | 84.58 → 91.76 | 27.24 → 30.69 |
| packedflat-150@5 | 2220 | 3.01 → 3.01 | 16.07 → 15.72 | 32.94 → 31.85 | 58.61 → 58.11 | 24.04 → 16.09 | 51.98 → 39.85 | 38.39 → 36.49 |
| packedflat-8@1 | 444 | 9.45 → 9.46 | 36.13 → 33.97 | 55.04 → 52.64 | 71.10 → 82.64 | 18.02 → 17.14 | 55.04 → 52.31 | 71.10 → 82.64 |
| exit8-8@1 | 1776 | 10.02 → 10.20 | 35.65 → 35.11 | 50.42 → 50.20 | 92.27 → 91.62 | 55.21 → 38.42 | 59.86 → 91.62 | 92.27 → 47.75 |
| opposite-150@5 | 1110 | 4.64 → 4.52 | 22.94 → 24.34 | 47.00 → 49.17 | 83.34 → 239.10 | 83.34 → 46.53 | 83.34 → 50.33 | 16.67 → 18.66 |
| opposite-8@5 | 1110 | 3.52 → 3.56 | 18.97 → 18.88 | 34.88 → 36.70 | 61.64 → 50.75 | 58.01 → 47.90 | 61.64 → 49.15 | 25.40 → 23.28 |
| opposite-150@1 | 222 | 9.02 → 9.02 | 30.71 → 33.86 | 50.52 → 48.87 | 56.32 → 77.64 | 42.64 → 40.63 | 51.32 → 44.60 | 34.89 → 77.64 |
| opposite-8@1 | 222 | 8.12 → 8.05 | 31.83 → 29.83 | 48.73 → 52.30 | 56.67 → 70.84 | 11.60 → 15.75 | 44.79 → 43.14 | 28.36 → 70.84 |
| sameOld-8@1 | 1776 | 22.94 → 22.70 | 43.28 → 41.67 | 54.94 → 52.21 | 128.07 → 86.37 | 54.26 → 86.37 | 104.53 → 86.37 | 45.10 → 58.65 |
| sameNew-8@1 | 1776 | 22.92 → 22.92 | 46.32 → 45.58 | 63.45 → 59.47 | 77.96 → 91.91 | 67.47 → 67.19 | 70.25 → 71.95 | 72.52 → 68.52 |

## 5. Paced delivery and the held score spike

The first and second maxima below refer to the handlers that actually wrote the file. Both max sums the two handlers within a process and takes the maximum of those sums, excluding time between updates. The Windows second write was sequence 10, the direct-input second write sequence 12. These tests are distinct from the paired shared-heap experiment.

| Test | First max | Second max | Both max | Entry max | Held max | p95 | p99 | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 Hz, stage clocks | 126.95 → 136.23 | 79.76 → 87.60 | 206.71 → 223.83 | 56.64 → 49.04 | 56.64 → 460.72 | 65.53 → 76.32 | 126.95 → 460.72 | 126.95 → 460.72 |
| 4 Hz, external clocks | 54.70 → 42.25 | 12.31 → 16.84 | 63.42 → 59.09 | 10.98 → 10.36 | 29.13 → 28.33 | 14.98 → 17.84 | 29.13 → 45.28 | 54.70 → 54.87 |
| 5 Hz, direct | 23.05 → 40.29 | 8.89 → 15.80 | 31.94 → 46.53 | 8.82 → 9.94 | 14.48 → 57.59 | 7.97 → 9.33 | 23.05 → 36.60 | 38.30 → 57.59 |
| 4 Hz, CPU trace | 23.37 → 28.08 | 19.76 → 8.76 | 36.59 → 34.88 | 7.75 → 7.07 | 21.86 → 14.62 | 19.37 → 12.57 | 65.50 → 28.08 | 65.50 → 28.08 |

* [Stage timing](evidence263/stages.json) recorded **460.72 ms at sequence 44**. Scoring accounted for 436.58, books for 2.52 and recording for about 6.34. There was no snapshot in that update. Parsing also took 12.32 ms. No GC overlap was reported for that specific peak. The two updated measurements of that same sequence were 5.93 and 460.72 ms. The Python competition and sustained pressure test were active for parts of this batch. The original event lacks per-thread CPU timing, so the split between waiting and computation is unknown.
* [External Windows timing](evidence263/win.json) and [reverse order](evidence263/win-reverse.json) left the worker source unmodified. In four new launches of the revised worker sequence 44 took 1.62, 1.50, 2.70 and 1.11 ms. The peak from commit to callback return rose 56.37 → 57.61. Launch through first return rose 412.13 → 424.14. The entry and held maxima improved slightly. The overall p95 and second-write maximum both rose.
* [Direct 5 Hz](evidence263/pipe.json) and [reverse](evidence263/pipe-reverse.json) tested four Node processes with 211 populated inputs each. The first handler follows a 2.6-second process lead. The largest updated duration was a held update at sequence 192. The worker's internal timer included a 5.6 ms collection and a 25 ms calculation there. The external timer measured 57.59 ms. The retained peak is higher than the control's 38.30 ms.
* [The follow-up](../research/audits/phase263.py) added thread CPU readings at handler and scoring boundaries inside an isolated test worker, reversing the launch order. In this [CPU trace](evidence263/scores.json), updated sequence 44 took 1.65 and 2.85 ms. The scoring intervals were 0.91 and 1.85 ms. Thread-counter granularity was too coarse for those short intervals. A zero reading does not mean no work occurred. The original outlier was not reproduced. No CPU diagnostic runs per tick in the application.
* **All 1,628 generated publications** arrived in sequence across both builds. That is 196 in the first instrumented batch, 392 with external timing, 844 through direct input and another 196 with thread measurements. No unexpected gaps, reorders, age rejections or snapshot failures were recorded in those groups.

## 6. What is verified, and what remains unresolved

**Output integrity.** The source under test is the actual workspace. [Five changed production files](evidence263/source.json) are measured against a frozen copy taken before this work. The [broader manifest](evidence263/sources.json) covers 42 observer, static and launcher files. The [reverse patch](evidence263/restore-control.patch) reconstructs the control in a temporary directory with LF-normalized digests. It is for reference reconstruction only. Prior evidence is unchanged. Source-derived IDs change as intended when the implementation changes.

**Limits.** The startup interval through file replacement still includes Windows scheduling and Node initialization. The callback tests still show long tails, including an isolated held score outlier and occasional collection-heavy calls. The publication stress tests measure this observer. They do not measure exchange delivery, every raw tick, browser paint, profitability or engine decision latency. The feed and trading engine were not launched. I cannot certify zero interference on a shared CPU.

**Delivery.** Windows tests verified the observer handler, recorder and independent tab reader from the first generated commit. They include a publishing lead after launch, synthetic backup anchors and no real minute logger. They cannot show what happened to a value published before the first read. The shared slot exposes the latest value. A slow consumer can still miss intermediate states, including before it has a prior sequence for gap detection. A bounded pipe can fill. The cold-start test pins receipt age, so it cannot establish real-time freshness. The direct 5 Hz test waits on pipe backpressure. No reporting filter removes slow or stale inputs from the running application.

**Review in one pass.** From the repository root run the checker below. It reconstructs the old source privately, checks the hashes, workload membership, paired order, timing intervals, successful exits and receipt sequences, then recomputes the summary and both versions of the register. It uses stored results. It does not start the application, read market tapes or repeat the timing workload.

```powershell
py -3.13 -B research/audits/check263.py
```

[Verification code](../research/audits/check263.py) · [Workload inventory](evidence263/workloads.json) · [Timing windows](evidence263/timing.json) · [Distributions and peak samples](evidence263/summary.json) · [All phase comparisons](evidence263/all-phases.md)

For the next iteration, compare the same phase and both launch orders and retain every slower result. A higher maximum triggers review of its phase, the nearby workload, the paired value, CPU and collection evidence. It is not sufficient on its own to change the trading code. A mismatch in a snapshot, receipt, fee, decision or sequence is an independent correctness failure whatever the speed.
