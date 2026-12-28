# 176 · Latency, publication and save integrity
**22 December 2026 · Local source update · Doc 175 compared with Doc 176**

Publication, repeated saves and the original 150-option p95 improved. The engine still has deadline misses. In a controlled seven-minute run, the two versions each exceeded 100 ms 78 times. In the shorter check with normal live-launcher priority, the count rose from two to three. The worst call fell in both comparisons. Save handoff got much faster on distinct observations, with a cold disk-completion cost. The tables include the adverse results.

[Measurements and checksums](176_ENGINE_MEASUREMENTS_22DEC.json) · [Timing pairs, methods and independent verifier](176_PAIRED_TIMINGS_22DEC.zip)

No historical replay, broker call, live launch, feed restart, machine tuning or change to allocation, entries, exits, book routing, timing windows or recording policy. The test harness uses generated inputs, including tests of live-mode branches in private directories. The four trading accounts are represented in the outcome tests. The timed load experiment uses two isolated engine processes.

## 1 · What consumed time and what changed

**Minute panels.** The 139.37 ms first wide step in Doc 175 included 60.57 ms in the group of AVWAP display calls. Starting a Python thread waits for the new thread to begin. A panel that starts writing while the engine is preparing the next panel can also contend for the interpreter when the engine checks files. The first design merely reused workers. On a separate 36-boundary diagnostic its p95 rose from 36.10 to 60.29 ms. Shadow file work still waited behind other panel threads. Delaying release until the engine had prepared that same call's inputs changed a later 36-boundary comparison from 43.58 to 5.69 ms. Both pilots used sequential arms. Host speed varied.

The live engine now starts three dedicated workers before entering the run loop. It prepares each eligible minute's inputs, then releases that batch within the same call. No queue of old minutes accumulates. Each panel retains its busy check. A failed submission restores its minute and busy flags, so the next eligible call can retry. A dead worker can be recreated. Alerts are drained after the previous worker releases the busy flag. Shutdown attempts to join workers for up to one second overall and reports a worker that outlasts it. A stuck filesystem can still delay panels. Worker start time is measured separately. The index of prior samples for the basis median is maintained incrementally. The original upper-middle spot guard and NumPy middle mean for forward history remain distinct. Nonstandard series take the full calculation path.

**Market updates.** Depth aggregation and the paired quantity and order imbalances share work. Missing and stale depth retain their original masks. Signed volume, quote freshness, time windows and the input array stay on their previous paths. The review caught a partial-update difference on strict numeric overflow and an invalid timestamp path. Both are covered by tests. Money Map reads both views of the same snapshot in one pass. The panel writer has a finite JSON path and a fallback.

**Publication.** The dashboard previously rebuilt sorted book statistics and walked unchanged watch history on refresh. It can now reuse validated summaries for native books, and matched chart rows after checking every cell against an immutable snapshot. Every published payload still goes through the existing state handoff. Integer-valued display quantities avoid redundant rounding. Fresh ages and market fields are still refreshed. Changes of type or signed zero, edits inside the window, a different position state, reordered or replaced closed trades and customized statistics have dedicated checks or conservative fallbacks. A new per-record identity changes on mutation and explicit touch. That prevents same-length replacement by another record with the same numeric revision from silently reusing old statistics or save data.

**Position saves.** Repacking the account header for each open position and encoding its trigger observations was expensive even when only the last quote moved. The new code checks order, type, structure and scalar identity in a frozen header. It patches a finite quote only at a unique verified marker. The trigger encoder can patch up to six small edits on large flat observations. Nested values, fresh holds, unrecognized types and unsafe markers take the conservative route. No asynchronous reader sees an unfrozen live account. This does not change trade prices or when the engine requests a save.

## 2 · Matched 150-option and 26-option tests

All pairs read **Doc 175 → Doc 176** in ms unless labeled otherwise. P95 and p99 use the nearest rank. “Faster” counts matched calls where Doc 176 finished sooner. The tables keep startup spikes, slow reversals and missed deadlines. Phase p95 values refer to different observations and cannot be added. Synthetic quote construction, post-step hashing and engine warm-up are outside the stopwatch.

Each run has 600 matched steps. Each pair uses the same core with disjoint timed intervals. First mover alternates and reverses in the second run. A generated 1.01 second jump every sixth step exercises 100 active seconds per run. The original 150-option inputs match Doc 175 with aggregate SHA-256 b69374052672269ef6d5f2c80ab183072e02426379e11c16432f89cde55daad2. Additional wide and narrow tests supply changing market depth. Both registries have 166 books. This wide test puts all 150 options in one expiry. It leaves the council's existing 96-column capacity unchanged. The sustained test below splits expiries. The separate active stress case advances 1.01 seconds at every call.

| Measurement | Pairs | Median | p95 | p99 | Maximum | Δ p95 | Over 100 ms | Faster |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 150 · original · engine step | 1,200 | 5.90 → 5.83 | 30.09 → 24.31 | 64.49 → 63.44 | 182.38 → 129.07 | -19.2% | 3 → 2 | 658 |
| 150 · original · active second | 200 | 3.11 → 2.81 | 15.09 → 11.39 | 23.49 → 25.27 | 41.03 → 58.68 | -24.5% | 0 → 0 | 167 |
| 150 · original · books | 1,200 | 1.24 → 1.25 | 6.50 → 5.88 | 28.05 → 15.04 | 119.06 → 45.13 | -9.5% | 1 → 0 | 614 |
| 150 · original · market | 1,200 | 1.24 → 1.19 | 3.12 → 2.98 | 5.28 → 6.74 | 69.37 → 42.13 | -4.3% | 0 → 0 | 670 |
| 150 · original · pressure and gamma | 1,200 | 0.06 → 0.06 | 1.37 → 1.33 | 3.59 → 3.05 | 114.26 → 17.32 | -3.4% | 1 → 0 | 571 |
| 150 · original · active pricing | 400 | 1.48 → 1.49 | 3.70 → 4.18 | 11.10 → 11.89 | 28.18 → 18.04 | +13.0% | 0 → 0 | 187 |
| 150 · added depth · engine step | 1,200 | 5.54 → 5.31 | 20.52 → 19.15 | 31.07 → 29.19 | 65.75 → 73.91 | -6.7% | 0 → 0 | 696 |
| 150 · added depth · active second | 200 | 2.92 → 2.57 | 6.52 → 5.64 | 15.56 → 16.04 | 22.55 → 19.33 | -13.6% | 0 → 0 | 171 |
| 150 · added depth · books | 1,200 | 1.17 → 1.18 | 4.45 → 4.46 | 7.39 → 7.30 | 21.61 → 25.25 | +0.2% | 0 → 0 | 590 |
| 150 · added depth · market | 1,200 | 1.39 → 1.30 | 2.44 → 2.01 | 4.61 → 3.76 | 35.02 → 28.52 | -17.3% | 0 → 0 | 856 |
| 150 · added depth · pressure and gamma | 1,200 | 0.05 → 0.05 | 1.21 → 1.20 | 1.80 → 1.76 | 24.52 → 3.37 | -0.5% | 0 → 0 | 602 |
| 150 · added depth · active pricing | 400 | 1.38 → 1.38 | 2.55 → 1.90 | 5.02 → 2.83 | 38.52 → 4.48 | -25.6% | 0 → 0 | 211 |
| 26 · engine step | 1,200 | 4.44 → 4.39 | 16.28 → 15.80 | 27.84 → 23.72 | 40.52 → 52.81 | -2.9% | 0 → 0 | 677 |
| 26 · active second | 200 | 2.85 → 2.61 | 6.79 → 6.03 | 16.79 → 13.21 | 23.96 → 15.01 | -11.2% | 0 → 0 | 171 |
| 26 · books | 1,200 | 1.19 → 1.21 | 4.12 → 4.29 | 7.11 → 9.47 | 21.14 → 47.51 | +3.9% | 0 → 0 | 534 |
| 26 · market | 1,200 | 1.35 → 1.24 | 2.21 → 2.17 | 4.86 → 4.71 | 25.43 → 17.42 | -1.4% | 0 → 0 | 870 |
| 26 · pressure and gamma | 1,200 | 0.01 → 0.01 | 0.01 → 0.02 | 0.02 → 0.02 | 0.17 → 0.23 | +8.5% | 0 → 0 | 349 |
| 26 · active pricing | 400 | 0.83 → 0.82 | 1.23 → 1.19 | 2.68 → 3.36 | 4.41 → 4.82 | -3.6% | 0 → 0 | 211 |
| 26 · every call active · step | 1,200 | 18.02 → 17.03 | 62.04 → 58.62 | 113.26 → 102.05 | 207.90 → 284.38 | -5.5% | 18 → 14 | 786 |
| 26 · every call active · one second | 1,200 | 3.75 → 3.26 | 14.78 → 10.89 | 32.30 → 35.63 | 90.47 → 109.58 | -26.3% | 0 → 1 | 967 |

| Order | First step | Slowest index | Maximum | Other version at that index | Two longest step phases |
|---|---:|---:|---:|---:|---|
| wide · Doc 175 | 64.34 | 0 | 64.34 | 28.26 | market 35.02 / one-hz 14.93 |
| wide · Doc 176 | 28.26 | 144 | 33.61 | 39.02 | one-hz 18.03 / books 4.00 |
| wideRev · Doc 175 | 29.86 | 159 | 65.75 | 20.21 | greeks 38.52 / market 18.19 |
| wideRev · Doc 176 | 37.72 | 480 | 73.91 | 57.08 | post-books 29.78 / one-hz 13.61 |

The 150-option p95 with added depth by order was 20.16 → 18.67 and 20.67 → 19.52. The paired block range for the difference in pooled p95 was -2.50 to -0.71 ms. The 26-option step range was -1.21 to +0.47 ms. These are resampling sensitivity ranges from the observed run, with 1,000 draws and 60-step paired blocks. They cannot predict live tails.

**Isolating the minute boundary.** A separate probe calls the AVWAP feed on 36 generated minute boundaries with 150 options and changing depth. The runs execute A then B, then B then A. They wait outside the stopwatch for panels to drain and capture method and write timings. They measure dispatch, excluding durable completion and browser rendering. Startup for the three workers ranged from 3.11 to 5.60 ms in these probes. Inputs are generated without prior sessions or prior levels files.

| Measurement | Pairs | Median | p95 | p99 | Maximum | Δ p95 | Over 100 ms | Faster |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A then B | 36 | 11.82 → 1.62 | 14.88 → 9.79 | 15.56 → 11.53 | 15.56 → 11.53 | -34.3% | 0 → 0 | 35 |
| B then A | 36 | 11.01 → 1.68 | 15.48 → 15.54 | 29.27 → 19.01 | 29.27 → 19.01 | +0.4% | 0 → 0 | 34 |
| Pooled | 72 | 11.56 → 1.67 | 14.88 → 9.79 | 29.27 → 19.01 | 29.27 → 19.01 | -34.3% | 0 → 0 | 69 |

Dispatch was faster in 69 of 72 matched observations. In the reverse order p95 was slightly worse at 15.48 → 15.54 ms. Each arm in each run made the same observed payload write calls, including 72 Money Map writes, 36 Side Watch writes, 35 premium-hold worker writes and one main-thread write. The isolated fixture lacked a nightly fall-levels file, so Side Watch showed its unavailable message. These timings do not establish latency for a populated live Side Watch panel.

## 3 · Scheduled load, publication and deadline misses

Each private engine ran on the same monotonic schedule for seven minutes at 10 Hz, publishing at 2 Hz with all 420 one-second calls coincident with publication. The engines exchanged cores every five seconds. This fixture used five changing levels of depth, stale depth, OI, long histories, 50 generated constituents with positive weights summing to 100, 90 near and 60 next-expiry options. Host probes measured CPU conditions. Two additional bounded workers compared the old and revised market and flow paths on 512-row generated arrays. Each helper targeted up to 65 ms of work per 100 ms, with safety pauses. Minute order was 0, 1, 2, 0, 2, 1, 0 helpers. Their total verified updates were 30,174, with 0 recorded safety pauses.

| Measurement | Pairs | Median | p95 | p99 | Maximum | Δ p95 | Over 100 ms | Faster |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Step alone | 4,200 | 13.24 → 13.07 | 57.99 → 58.13 | 113.77 → 121.32 | 372.06 → 343.76 | +0.2% | 58 → 56 | 2,338 |
| Whole loop | 4,200 | 14.20 → 13.99 | 64.75 → 63.57 | 130.73 → 131.79 | 378.35 → 343.81 | -1.8% | 78 → 78 | 2,341 |
| Active second | 420 | 7.93 → 6.98 | 30.27 → 27.16 | 121.31 → 59.42 | 358.03 → 191.70 | -10.3% | 5 → 1 | 294 |
| Books | 4,200 | 2.52 → 2.49 | 11.07 → 11.48 | 33.65 → 29.63 | 307.17 → 259.24 | +3.7% | 5 → 7 | 2,295 |
| Market | 4,200 | 2.71 → 2.56 | 9.70 → 9.23 | 21.66 → 24.19 | 171.87 → 144.90 | -4.8% | 3 → 1 | 2,825 |
| Publish alone | 840 | 7.00 → 6.25 | 25.89 → 21.80 | 45.02 → 41.83 | 224.30 → 139.99 | -15.8% | 2 → 2 | 499 |
| Loop with publication | 840 | 26.40 → 25.16 | 98.48 → 99.97 | 216.99 → 153.36 | 378.35 → 253.63 | +1.5% | 40 → 41 | 477 |
| Active second and publication | 420 | 39.19 → 37.18 | 119.40 → 111.52 | 256.96 → 176.25 | 378.35 → 244.15 | -6.6% | 33 → 32 | 235 |
| Finish relative to scheduled start | 4,200 | 25.64 → 26.17 | 125.52 → 135.11 | 255.50 → 267.17 | 566.81 → 699.15 | +7.6% | 346 → 375 | 2,222 |
| Under load · loop | 2,400 | 17.69 → 17.73 | 74.79 → 71.37 | 148.36 → 136.79 | 378.35 → 343.81 | -4.6% | 58 → 56 | 1,295 |
| Under load · publication | 480 | 8.90 → 8.18 | 28.81 → 24.06 | 44.63 → 55.69 | 140.83 → 139.99 | -16.5% | 1 → 2 | 278 |
| Under load · active second | 240 | 10.17 → 8.74 | 35.75 → 30.23 | 130.76 → 66.08 | 358.03 → 191.70 | -15.5% | 4 → 1 | 155 |
| Under load · books | 2,400 | 3.10 → 3.08 | 12.48 → 12.36 | 33.65 → 28.75 | 307.17 → 259.24 | -1.0% | 3 → 6 | 1,286 |
| Under load · overlap | 240 | 49.61 → 45.89 | 120.80 → 114.51 | 236.23 → 176.25 | 378.35 → 244.15 | -5.2% | 24 → 23 | 131 |

| Minute | Helpers | Loop p95 | Publish p95 | Active p95 | Books p95 | Overlap p95 | Loops over 100 ms |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 54.67 → 63.77 | 25.89 → 21.80 | 14.86 → 12.22 | 9.18 → 9.84 | 65.98 → 129.37 | 8 → 12 |
| 2 | 1 | 60.50 → 64.84 | 29.65 → 21.51 | 28.26 → 23.32 | 10.74 → 11.57 | 91.43 → 95.92 | 5 → 8 |
| 3 | 2 | 61.16 → 56.56 | 24.88 → 23.20 | 25.94 → 31.68 | 13.26 → 12.62 | 96.82 → 101.01 | 4 → 6 |
| 4 | 0 | 44.19 → 47.53 | 24.21 → 20.93 | 20.67 → 22.68 | 9.74 → 7.42 | 63.99 → 90.35 | 6 → 4 |
| 5 | 2 | 81.55 → 77.45 | 21.40 → 24.79 | 36.82 → 39.79 | 12.90 → 12.40 | 154.77 → 116.22 | 21 → 21 |
| 6 | 1 | 96.35 → 82.32 | 28.92 → 22.78 | 97.04 → 26.59 | 12.81 → 11.69 | 149.94 → 144.31 | 28 → 21 |
| 7 | 0 | 47.18 → 46.94 | 15.53 → 11.21 | 23.15 → 23.03 | 7.26 → 9.83 | 100.25 → 94.65 | 6 → 6 |

| Doc | Over 100 ms | Including both phases | Including any publish | Worst index | Whole | Step | Publish | Active | Books |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 175 | 78 | 33 | 40 | 2721 | 378.35 | 372.06 | 6.24 | 358.03 | 1.50 |
| 176 | 78 | 32 | 41 | 2883 | 343.81 | 343.76 | 0.00 | 0.00 | 259.24 |

The 100 ms budget comes from the existing 10 Hz target. Whole loop covers the engine and any publication. Scheduled finish also includes wakeup, fixture construction, hashing the input and pre-step setup. Every generated index is retained even if it runs late. That differs from the production scheduler. Start skew between the two arms had a p95 of 109.26 ms. The block range for loop p95 change across the run was -6.77 to +4.00 ms, and -9.45 to +3.79 ms under load with 100-step blocks. The highest sampled resident memory was 373.1 → 373.3 MiB per engine. Shorter peaks may fall between samples.

The 253.63 ms revised call at index 2696 spent 236.11 ms in the guard, Domino and regime group. Its timed step used 24.37 million main-thread cycles against 36.23 million for the 33.02 ms control loop. The worst revised loop, index 2883, spent 259.24 ms in books, with 251.51 ms attributed to c20_8x. At index 1007 a different book took 212.93 ms and the step took 334.42 ms on only 16.43 million cycles. The three revised loops over 300 ms had no publication. The five-second host readings covering those three were about 518, 628 and 768 MHz. These are machine-wide estimates. They cannot identify a specific core stall, power limit, GC event or exact blocked interval. The contrast between elapsed time and work suggests some stalls include time the engine could not run. Dropping books or skipping signals would change behavior.

### Additional check with the launcher's scheduling settings

The seven-minute experiment restricts each engine to one core and uses below-normal worker priority for stress testing. The normal live launcher uses above-normal priority without this affinity restriction. A second test used the live launcher's scheduling settings for the two private benchmark processes only. Each arm ran 2,100 scheduled calls using the same first 2,100 generated inputs as the pinned run and shorter 30-second load windows in the same order. It records GC start and stop events, main-thread time and CPU number at the end of each sample. Windows thread time is coarse. Host conditions, duration, load windows, priority and affinity all differ from the first experiment. Comparing the two tests cannot isolate any single cause.

| Measurement | Pairs | Median | p95 | p99 | Maximum | Δ p95 | Over 100 ms | Faster |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Loop | 2,100 | 12.59 → 12.32 | 44.55 → 43.85 | 70.32 → 71.27 | 136.43 → 123.61 | -1.6% | 2 → 3 | 1,294 |
| Publish alone | 420 | 5.96 → 5.51 | 15.91 → 12.80 | 25.56 → 22.69 | 34.87 → 25.35 | -19.5% | 0 → 0 | 321 |
| Overlap | 210 | 29.84 → 28.98 | 81.73 → 81.64 | 97.81 → 100.11 | 136.43 → 123.61 | -0.1% | 2 → 3 | 152 |
| Active second | 210 | 5.97 → 5.15 | 21.87 → 19.85 | 30.27 → 30.69 | 75.10 → 62.55 | -9.3% | 0 → 0 | 170 |
| Books | 2,100 | 2.35 → 2.36 | 8.50 → 8.59 | 15.71 → 15.62 | 36.43 → 29.47 | +1.0% | 0 → 0 | 854 |
| Scheduled finish | 2,100 | 15.72 → 15.42 | 50.75 → 50.32 | 76.96 → 78.14 | 141.89 → 129.38 | -0.9% | 4 → 6 | 1,261 |
| Under load · loop | 1,200 | 17.36 → 16.92 | 52.72 → 50.75 | 81.67 → 77.16 | 136.43 → 123.61 | -3.7% | 2 → 3 | 692 |
| Under load · publish | 240 | 8.52 → 7.75 | 20.68 → 17.73 | 29.57 → 24.39 | 34.87 → 25.35 | -14.3% | 0 → 0 | 176 |

Publication p95 fell from 15.91 to 12.80 ms. All three revised calls over 100 ms occurred with an active second and publication. At index 1571, quant view used 44.77 ms within a 62.55 ms active calculation, and publication used another 24.46 ms. At 1651 the step and publication totaled 102.39 ms. At 1231 the total was 100.11 ms, against 97.81 ms on Doc 175. The longest recorded revised garbage collection, 16.87 ms, occurred at a different index. The scheduler settings were applied only to these private processes. No immediate entry or exit publication was deferred to change the measured overlap.

## 4 · Independent dashboard test

Two 800-pair runs alternate ABBA and BAAB on one core. The dashboard receives 150 options, equity and futures rows, 166 books with 12 closes each, and both held and flat states. A normal call alternates with a forced refresh. On refresh, steps 0–399 leave histories stable, 400–679 change one book and 680–799 change every book. Chart shifts and age changes are included. Each publication is read through a private state mapping and checked for a complete sequence, length and exact SHA-256 of the emitted bytes. All 1,600 pairs matched, including every book and the held trade in the serialized payload. This measures neither WebSocket transport nor browser rendering.

| Measurement | Pairs | Median | p95 | p99 | Maximum | Δ p95 | Over 100 ms | Faster |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 1,600 | 3.36 → 2.92 | 7.53 → 7.21 | 19.01 → 21.63 | 41.86 → 46.36 | -4.2% | 0 → 0 | 987 |
| Stable books | 800 | 3.23 → 2.70 | 5.70 → 5.29 | 9.88 → 18.70 | 38.75 → 36.83 | -7.2% | 0 → 0 | 558 |
| One book changes | 560 | 3.54 → 3.38 | 11.00 → 9.56 | 23.43 → 27.97 | 41.86 → 46.36 | -13.1% | 0 → 0 | 316 |
| Every book changes | 240 | 4.46 → 4.47 | 7.26 → 7.34 | 17.36 → 8.59 | 19.91 → 13.04 | +1.0% | 0 → 0 | 113 |
| Position open | 800 | 3.37 → 2.90 | 8.54 → 8.20 | 23.42 → 27.56 | 41.86 → 46.36 | -3.9% | 0 → 0 | 499 |
| Flat | 800 | 3.36 → 2.92 | 7.14 → 6.54 | 12.95 → 15.67 | 23.43 → 27.97 | -8.3% | 0 → 0 | 488 |
| Refresh | 800 | 3.98 → 3.54 | 9.13 → 7.95 | 21.38 → 27.36 | 41.86 → 46.36 | -12.9% | 0 → 0 | 576 |
| Between refreshes | 800 | 2.39 → 2.39 | 5.44 → 5.49 | 17.36 → 18.56 | 36.70 → 33.84 | +0.9% | 0 → 0 | 411 |
| Initial order | 800 | 3.34 → 2.93 | 9.72 → 8.60 | 22.13 → 27.13 | 41.86 → 46.36 | -11.6% | 0 → 0 | 466 |
| Reversed | 800 | 3.39 → 2.91 | 6.63 → 5.86 | 9.71 → 10.28 | 38.75 → 36.83 | -11.7% | 0 → 0 | 521 |

P95 improved in each order. P99 rose from 22.13 to 27.13 ms in the first and from 9.71 to 10.28 ms in the second. The stable-book tail worsened. An earlier 800-pair development run under concurrent work had p95 19.75 → 19.84 ms and p99 33.89 → 39.30 ms. That run is excluded from the two final controlled orders.

## 5 · Account captures

The first two tables time the first implementation’s synchronous capture before disk I/O. The final table checks the complete asynchronous path after the additional correction. The control and revised serializers ran on independent books and compared joined JSON on every capture. The main test starts with cold caches and follows with 16 updates per batch. In the 256-position fixture, each position has a 400-field trigger, two holds and a changing quote. “Shared” uses shallow copies of one observation. “Distinct” gives each book its own values. A pinned run collects thread cycles and garbage collection. A further stress test also edits four trigger values and a hold in every position on every call. Cycle rows show millions of main-thread cycles. The small number of cold observations makes cold p95 sensitive to one delayed call.

| Batch | Pairs | Median | p95 | p99 | Maximum | Δ p95 | Faster |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main · 256 shared · warm | 192 | 20.68 → 16.54 | 61.27 → 48.89 | 79.19 → 70.27 | 82.48 → 75.69 | -20.2% | 176 |
| Main · 256 shared · cold | 12 | 19.33 → 26.27 | 34.70 → 37.40 | 34.70 → 37.40 | 34.70 → 37.40 | +7.8% | — |
| Main · 256 distinct · warm | 192 | 23.66 → 18.86 | 83.96 → 59.00 | 125.83 → 111.00 | 126.23 → 128.75 | -29.7% | 182 |
| Main · 256 distinct · cold | 12 | 113.57 → 138.18 | 404.98 → 522.12 | 404.98 → 522.12 | 404.98 → 522.12 | +28.9% | — |
| Main · 12 distinct · warm | 384 | 1.69 → 1.39 | 4.59 → 4.26 | 6.73 → 6.68 | 7.66 → 7.96 | -7.2% | 356 |
| Main · 12 distinct · cold | 24 | 9.52 → 10.97 | 26.21 → 27.13 | 38.93 → 45.26 | 38.93 → 45.26 | +3.5% | — |
| Pinned · 256 shared · warm | 256 | 24.83 → 19.35 | 42.11 → 38.14 | 89.35 → 55.44 | 130.45 → 91.00 | -9.4% | 241 |
| Pinned · 256 shared · cold | 16 | 24.96 → 30.88 | 91.59 → 67.20 | 91.59 → 67.20 | 91.59 → 67.20 | -26.6% | — |
| Pinned · 256 shared · cycles | 256 | 48.39 → 38.48 | 74.66 → 54.88 | 130.15 → 86.87 | 198.75 → 106.87 | -26.5% | 255 |
| Pinned · 256 distinct · warm | 256 | 25.12 → 19.51 | 43.16 → 32.87 | 82.13 → 53.97 | 115.53 → 104.89 | -23.8% | 241 |
| Pinned · 256 distinct · cold | 16 | 142.84 → 153.82 | 183.12 → 234.58 | 183.12 → 234.58 | 183.12 → 234.58 | +28.1% | — |
| Pinned · 256 distinct · cycles | 256 | 48.41 → 38.76 | 59.20 → 45.81 | 147.76 → 91.61 | 159.70 → 101.70 | -22.6% | 256 |
| Trigger and hold edits · 256 shared · warm | 80 | 108.33 → 37.81 | 135.75 → 53.01 | 195.45 → 58.84 | 195.45 → 58.84 | -60.9% | 80 |
| Trigger and hold edits · 256 shared · cold | 5 | 110.06 → 47.28 | 279.97 → 115.21 | 279.97 → 115.21 | 279.97 → 115.21 | -58.8% | — |
| Trigger and hold edits · 256 distinct · warm | 80 | 129.26 → 42.50 | 165.74 → 56.35 | 240.04 → 59.82 | 240.04 → 59.82 | -66.0% | 80 |
| Trigger and hold edits · 256 distinct · cold | 5 | 153.00 → 150.80 | 355.55 → 373.35 | 355.55 → 373.35 | 355.55 → 373.35 | +5.0% | — |

Separate generated history stress test. A stride of 1 updates the latest closed trade of every book. A zero leaves the closed trades unchanged. Cold order here always starts with the control.

| Open | Closed | Stride | Exact pairs incl cold | Cold ms | Warm p95 ms | Warm maximum ms |
|---|---:|---:|---:|---:|---:|---:|
| 100 shared | 1500 | 0 | 23 | 248.29 → 213.44 | 42.04 → 33.82 | 47.28 → 51.25 |
| 100 shared | 1500 | 1 | 23 | 522.44 → 502.12 | 76.05 → 82.88 | 146.72 → 89.11 |
| 256 shared | 0 | 0 | 51 | 24.03 → 29.45 | 45.16 → 45.07 | 58.12 → 53.23 |
| 256 distinct | 0 | 0 | 51 | 113.79 → 113.85 | 52.12 → 38.68 | 65.99 → 46.14 |
| 100 distinct | 1500 | 1 | 23 | 576.76 → 524.73 | 74.15 → 43.49 | 107.65 → 55.84 |

### Second change after the cold-save regression

The initial distinct cold p95 rose from 404.98 to 522.12 ms. A 256-position batch can contain over 100,000 trigger values. Constructing a string for each of these before the writer starts still holds up the engine. On the final build the async path freezes keys and values in order for large flat triggers. Only native immutable scalars qualify. Very large integers retain synchronous error handling. The same writer can format the snapshot, consume it again on retry and cache its completed text. The reader of a prior job never reads mutable book objects. When an earlier render is unfinished, an edited snapshot is captured separately. The existing generation, retry, full-audit and durable replace paths remain. The writer can still compete for the interpreter. Moving work there is not evidence of faster disk commits.

The table below includes the real async writer, flush and file replacement in a private directory. Each of 24 batches starts cold, changes the last price, then changes four trigger values and a hold. The comparison alternates order across batches. All 72 paired files matched after readback. The ordinary uncached encoder cross-checked the cold file in every batch plus all phases of every fourth batch. Twelve pairs per row make p95 the sample maximum. Each “durable” value starts before capture and ends when save_flush returns.

| Measurement | Pairs | Median | p95 | p99 | Maximum | Δ p95 | Over 100 ms | Faster |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cold · shared · capture | 12 | 21.01 → 27.89 | 79.02 → 135.65 | 79.02 → 135.65 | 79.02 → 135.65 | +71.7% | 0 → 1 | 2 |
| cold · shared · durable | 12 | 29.99 → 40.23 | 110.91 → 156.75 | 110.91 → 156.75 | 110.91 → 156.75 | +41.3% | 1 → 1 | 3 |
| cold · distinct · capture | 12 | 116.08 → 55.51 | 350.08 → 209.37 | 350.08 → 209.37 | 350.08 → 209.37 | -40.2% | 11 → 2 | 11 |
| cold · distinct · durable | 12 | 130.55 → 165.34 | 361.67 → 342.75 | 361.67 → 342.75 | 361.67 → 342.75 | -5.2% | 12 → 12 | 3 |
| warm · shared · capture | 12 | 23.30 → 18.54 | 68.95 → 42.23 | 68.95 → 42.23 | 68.95 → 42.23 | -38.8% | 0 → 0 | 10 |
| warm · shared · durable | 12 | 34.23 → 29.07 | 87.85 → 60.73 | 87.85 → 60.73 | 87.85 → 60.73 | -30.9% | 0 → 0 | 8 |
| warm · distinct · capture | 12 | 20.89 → 16.51 | 40.57 → 124.89 | 40.57 → 124.89 | 40.57 → 124.89 | +207.8% | 0 → 1 | 11 |
| warm · distinct · durable | 12 | 31.04 → 26.28 | 52.84 → 195.43 | 52.84 → 195.43 | 52.84 → 195.43 | +269.9% | 0 → 1 | 10 |
| edits · shared · capture | 12 | 91.35 → 34.54 | 479.93 → 174.09 | 479.93 → 174.09 | 479.93 → 174.09 | -63.7% | 4 → 2 | 12 |
| edits · shared · durable | 12 | 100.28 → 44.14 | 495.75 → 203.21 | 495.75 → 203.21 | 495.75 → 203.21 | -59.0% | 7 → 2 | 12 |
| edits · distinct · capture | 12 | 112.36 → 38.25 | 313.95 → 178.67 | 313.95 → 178.67 | 313.95 → 178.67 | -43.1% | 10 → 1 | 11 |
| edits · distinct · durable | 12 | 122.33 → 48.90 | 325.63 → 197.56 | 325.63 → 197.56 | 325.63 → 197.56 | -39.3% | 12 → 1 | 11 |

Cold, distinct captures were faster in 11 of 12 batches and the count over 100 ms fell from 11 to 2. Median time to complete the file rose from 130.55 to 165.34 ms in that group. Shared cold capture was slower in 10 of 12 batches. A follow-up trial limited creation of optional header indexes to 32 per save. The first capture improved, but across 144 pairs p95 rose from 46.91 to 62.61 ms, with only 45 faster captures. That trial was rejected. The installed version has no index creation quota. Cold completion, simultaneous work and the storage device remain sources of delay.

## 6 · What was checked for decision and tick integrity

* **Matched paths.** All 9,000 main engine pairs and 2,100 additional scheduled pairs matched input hashes, selected flow and market evidence, book snapshots and selected active indicators. The checks cover registered quote rows, each book's capital, trade count, current key and quantity, pending key, flow arrays, Domino state, episode view, Greeks, ATM IV, forward, edge, basis, pullback, quant and GEX as applicable. The archive describes the exact scope. Matching these fields cannot prove every possible strategy path.
* **Outcomes in all four accounts.** Generated keep, decline, expiry and fallback cases were compared to the retained Doc 175 outcomes for conductor, trial_summit, trial_plan_pressure and trial_entry, including quantities, entry and exit fields. There were 14 selected trade records across the four cases. These outcome checks are separate from the high-width timings. No decision to change which account is live is part of the work.
* **Feed handling.** Burst and paced tests processed 30,000 callbacks apiece with an interrupted state writer. Every expected record was drained in order with zero final backlog, drops or errors. The reader recovered at sequence 4. Two further 30,000-callback tests verified closed compressed logs by reading the records back in order. They exercised the asynchronous recorder independently of the speed tests. Raw results are in the measurement file.
* **Limits.** The feed can record multiple updates between engine snapshots. A 10 Hz strategy does not evaluate every exchange event individually. These checks cannot rule out future broker, network, OS scheduler, CPU or storage stalls. The installed feed and recording code did not change. No historical profit, market-day latency or fill claims follow from generated tests.
* **Cache boundary.** The pre-existing flat-account fast path assumes that rule dictionaries and fired-episode collections do not undergo in-place same-length replacement while flat. A reviewer demonstrated a stale-cache case if that assumption is violated. These are static rules and an append-only collection on the audited trading path. An optional deeper scan cost about 0.56 ms per 161-book warm save in the review test and was kept out. New closed-trade revision checks do cover same-length replacement, reordering and explicit touch. The marker path does not excuse mutating nested closed-trade data without the existing touch mechanism.

## 7 · Local installation and verification

Four groups of three agents worked in separate scratch directories, followed by integration and independent controls. The session allowed three concurrent delegated agents alongside the coordinator. The working source was compared with the baseline before installation and checked for active Apex processes, mappings and ports. Seven production files changed and fifteen test modules were added. The old files were backed up outside the repository. Readback verified 478 selected source, test and fixture files. No release, commit or remote push was performed.

**Build boundaries.** The 9,000 main engine pairs, 1,600 publication pairs and 1,701 synchronous save pairs used the first integrated change, tree `6e577ea79f66018ebab0753b00557687a7532cdf03745df377e6e8f664eaf8b8`. The next revision changed only paper.py and added test176_queue.py to address the observed cold-save regression. The additional 2,100 paired scheduled steps, direct panel probes, 72 durable-save pairs, recording stress tests, outcome fixtures and final integration suites used the second revision. The archive includes both source manifests. The first tests measure the earlier code, even where the affected path was idle.

Before installation, the selected Python suites passed 684 checks and a separate group passed 62. The isolated startup harness checked the roster and assets for 23 December. The JavaScript harness reported 19 suites passed. The writer checks included a partial write failure, delayed consumption, replacement, retry and a synchronous full audit while jobs were held. A separate 96-book test matched 220 delayed captures to independently encoded whole accounts, including 44 repeated reads and seven intervening full audits. After installation, a fresh copy read from the workspace passed 684 selected Python checks, 19 JavaScript suites, the account startup harness and all four outcome scenarios again. These are targeted suites and some overlap. No totals across suites are presented as unique test counts.

The seven runtime files are `apex/engine_main.py`, `apex/engine/paper.py`, `apex/engine/indpanel.py`, `apex/engine/dashboard_evidence.py`, `apex/engine/market.py`, `apex/engine/flow.py` and `apex/engine/moneymap.py`. The measurement file lists pre- and post-change hashes and verification jobs.

* Baseline tree SHA-256 `7ec03c68836d4a6fc3b2fe7e27d54fd4b1f040c7123b02d5af63520a974f63ca`
* Installed and reread tree SHA-256 `0b48fba4a3a0820ca8e1380a2715f85724777581396f7c4aa14076ce65f72740`
* Archive SHA-256 `0a13db9641db9206f479be484475117661af36c13f3a39541fb2b389b96cd805`

Extract the ZIP and run `py -3.13 -B verify_results.py` from the extracted directory. It reads timings and hashes and recalculates the paired statistics using only standard-library code. It never starts Apex. The archive includes generated workload methods for inspection. It contains no recorded market stream.
