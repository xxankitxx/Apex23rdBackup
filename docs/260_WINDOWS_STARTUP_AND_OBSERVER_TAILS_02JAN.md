# 260 · Windows observer startup and delays under load

2 January 2027 · Local Windows tests · Node 24.22.1 · Python 3.13

**The 397.59 ms came from the detached observer processing its first full state.** This was a generated Windows test. It measured neither an exchange tick nor the time to decide or fill a trade. The first observer calculation improved materially in the new tests. The whole startup and held-trade tails remain variable. I would reject a claim that all latency regressions have been eliminated.

## 1. What happened in Doc 259

[Original fourth trial](evidence259/buffered-reverse.json), last element, build after, sequence 2, no position. Read the first handler, its successor and the worker peak together.

| Where the time went | Elapsed ms | Interpretation |
|---|---:|---|
| Parse | 1 | JSON parsing was a small part of this incident |
| Session and files | 61 | Includes initialization and file work |
| Calculation | 247 | About 62% of the handler. Scores, books and record work were aggregated in the old trace |
| Sampling | 43 | History and evidence |
| Row | 17 | Publication record |
| Snapshot | 27 | 20 encoding, 4 writing, 3 replacing |
| Handler measured by the outside clock | **397.5889** | Stage clocks are rounded separately |

GC overlapped 3.1 ms inside that total. The largest Python send in the trial was 0.6181 ms. An enlarged pipe can absorb a burst while the child is busy, but cannot accelerate those calculations. The second handler began at +409.05 ms versus the 250 ms publication interval. It took 20.91 ms. The third began just 31.27 ms after the second. All 49 sequences reached that worker.

The original receipt cannot assign the 247 ms to individual functions. In a [new unprepared trial](evidence260/channel.json) the changed code alone still took 479.75 ms. Of 292.35 ms calculating, 103.57 went to scores, 183.48 to books including 20.19 for learning, and 3.27 to recording. Sampling took 76.76 and the snapshot 59.81. Another first handler on this path took 267.09. The extra clocks are test instrumentation. This implicates several first-use costs and changing host throughput. It cannot establish how many milliseconds the earlier process spent compiling JavaScript, waiting for the CPU or in a particular Windows service.

## 2. Changes in this workspace

* [Recorder](../apex/evidence_recorder.py) checks a pre-existing publication immediately when the native wake handle is available. A fresh or restarted reader can miss the earlier wake and previously waited up to a polling interval of 200 ms. This fixes a separate pre-handler delay. It cannot explain time already inside a handler. The stop check runs first. Subsequent waits, sequence handling, 256 KiB pipe, watchdog and freshness checks are unchanged.
* [Windows preparation](../apex/observer_prepare.py) uses the [Node module compile cache](https://nodejs.org/api/module.html#module-compile-cache) with eager compilation in an isolated observer. A separate offline command runs the worker once with empty stdin and temporary output directories. It checks the exit, zero publications, absence of a snapshot and at least 16 nonempty cache files before marking the folder ready. No fake market state is used to prime production. The app does not spawn a warm-up child.
* I ran that command here. [Installation receipt](evidence260/python.json) records build `079799b2`, 19 files and 531.66 ms once, excluded from launch measurements. On the next matching observer launch the option applies for this Windows user. Nothing running was restarted. The user-local cache under `%LOCALAPPDATA%\ApexOptions\observer-compile` is keyed by script, executable path, size and modification time, plus application build. A changed build, different machine, single-thread mode, observer without paper settings, missing marker or cache directory, or `NODE_DISABLE_COMPILE_CACHE=1` keeps the ordinary launcher. The marker is a readiness hint, not a byte-by-byte audit on every start. The preparation command is `py -3.13 -B -m apex.observer_prepare` after an installation change. A build without preparation still runs.
* [Worker](../apex/session_evidence.cjs) keeps the first accepted state separately for its performance summary, even when another event wins the interval. It avoids duplicating the same first-held or wide peak. No continuous per-tick trace writer was added.
* [Stocks](../apex/static/insight-stocks.js) stops lookbacks at an unreachable history window, preserves independent longer summaries, and caches a stable top-ten ordering while rechecking missing stocks. [Flows](../apex/static/insight-flows.js) separates optional chain and wing work and avoids unnecessary history lookups. The strike band remains fixed at poll receipt.
* [Model](../apex/static/insight-model.js) trims only the expired prefix of the existing short window. [Research](../apex/static/insight-research.js) reuses private numeric work arrays for up to 512 history points. Larger inputs keep the full calculation. No observation cap was imposed by the optimization.
* [Premium lab](../apex/static/premium-lab.js) reuses the eligible active band for IV and skips an incomplete replacement sample that cannot qualify without peers. [Learning](../apex/static/learning254.js) avoids creating and ranking empty candidate maps. [Accounts](../apex/static/accounts254.js) skips an idle account's empty transition only after source and clock checks. A new source, extra offer, position, order or terminal state still calls the observer.

No change to engine or feed code, thresholds, all-in sizing, fees, order sequencing, entry/exit conditions, book routing, signal timing, priority, heap limits or publication rate. Some calculation files are shared with the dashboard. Code-derived method, study and score identities change. Previously incompatible evidence or plans stay separated. No history was rewritten to conceal the identity change. No tape, historical replay, broker session, deployment or live restart was used.

## 3. Measured delivery, including time before the worker runs

**4 Hz on Windows.** [Forward order](evidence260/final.json) and [reverse order](evidence260/final-reverse.json) used the Python shared-memory publisher, native wake, recorder, Windows pipe, actual Node process and private disk. Sequences 2 to 98 by twos, held at 28 through 66 and sold at 68. All 392 generated updates matched through read, send and handler. The separate slot reader also matched. It measures data availability, not browser paint. Each arm has four launches, 196 updates and 80 held readings. First-state medians here use the average of the two middle values. Other p50/p95 values in the receipts use nearest rank.

| Metric in ms | Doc 259 control | Updated and prepared |
|---|---:|---:|
| Each first handler in order | 544.17, 539.44, 291.67, 100.08 | 48.95, 117.72, 310.26, 50.74 |
| Median first handler | 415.56 | 84.23 |
| Median publication commit to first handler completion | 462.49 | 461.39 |
| Worst commit to first completion | 751.23 | 665.86 |
| Median process launch to first completion | 849.82 | 1,021.78 |
| Worst launch to first completion | 1,202.00 | 1,129.88 |
| All commits to handler completion, p95 | 216.88 | 133.61 |
| All handlers, p95 | 101.67 | 73.87 |
| Held handler, p95 / maximum | 81.67 / 175.84 | 56.70 / **202.56** |
| Held commit to completion, p95 / maximum | 87.96 / 187.02 | 58.91 / **204.72** |
| Max Python send | 1.14 | **4.21** |

The first prepared handler took 48.95 ms, following approximately 317 ms waiting after commit. Reporting 48.95 alone would hide most of that update's 366.18 ms. Eager loading moves work earlier and sometimes increases launch time. The first sequence also depends on when the generator starts publishing. The first four trials overlapped other test work during parts of the run. The second four ran in reverse order separately. A four-start sample cannot establish a bound. A [preliminary experiment](evidence260/early.json) even reached about 793 ms end to end, mostly before handling. Its old compileProbe flag was unreliable. Final evidence checks the actual child's flags and cache environment.

**5 Hz with populated inputs.** [Forward](evidence260/pipe.json) and [reversed](evidence260/pipe-reverse.json) Node producers used real timers, stdin and private disk. Each worker received 211 sequences with the first held input at index 73 and sale at 164. The 2.6 second lead deliberately allows startup. This measures sustainable delivery with 150 options, 50 stocks, depth and OI. It does not exercise the Python transport.

| Handler ms, 422 updates per build | Control | Prepared |
|---|---:|---:|
| All p50 / p95 / p99 | 4.72 / 36.85 / 97.07 | 3.65 / 20.01 / 46.95 |
| Max including first | 265.16 | 93.30 |
| Held p95 / maximum, 182 each | 33.36 / 103.71 | 15.94 / 93.30 |
| Max at entry, two per arm | 64.13 | 46.95 |
| Count over 40 ms | 15 | 9 |

All 844 updates were accepted in order. Eight observer streams ended enabled. A0, B, C, D, apex_edge_base and apex_edge_test bought 975 units apiece in this fixture and each recorded a sale. This quantity comes from the unchanged account rule for this data. No fixed lot sizing was introduced. The 392 and 844 are distinct generated publication counts. Neither experiment certifies an exchange tick stream.

### 192 additional worker starts

Each line contains 24 independent starts per build with order alternated. First-state clocks are pinned to prevent synthetic age rejection. Monotonic elapsed time continues running. The launcher here is a Node test harness using the corresponding flags, distinct from the Python experiment. The end point is the successful replacement of current.json. Within each comparison every snapshot had the same hash.

| First state and test environment | First handler p50 / p95 / max, ms | Launch to file p50 / p95 / max, ms |
|---|---|---|
| [Basic, busy, no preparation](evidence260/windows.json) | 149.67 / 491.20 / 552.82 → 201.27 / 447.35 / 496.97 | 715.26 / 1507.99 / 1753.76 → 798.97 / 1319.91 / 1732.91 |
| [Basic, busy, prepared](evidence260/primed.json) | 139.09 / 397.43 / 429.40 → 40.07 / 235.67 / 275.99 | 645.30 / 1056.02 / 1265.72 → 537.59 / 1076.91 / **1458.51** |
| [Basic, separate, prepared](evidence260/idle.json) | 94.08 / 272.85 / 418.28 → 41.44 / 86.96 / 102.02 | 454.25 / 794.06 / 1054.47 → 484.43 / 850.00 / 882.68 |
| [Populated, separate, prepared](evidence260/rich.json) | 134.61 / 498.88 / 535.32 → 56.14 / 333.38 / **463.08** | 565.53 / 1264.37 / 1491.60 → 554.10 / 1256.89 / 1274.32 |

The basic Windows fixture has 150 options, eight depth rows, no stock or OI payload. The populated fixture adds 50 stocks, ten depth ladders and a 21-strike chain. The 463.08 ms case exceeds the historical 397.59 ms on a different input. Do not present the best basic test as the populated limit. The separate tests had no deliberate competing workload. Background conditions were not identical across rows. [Flag experiments](evidence260/options.json), [prototype](evidence260/prototype.json) and [early preparation](evidence260/prepared-reverse.json) are exploratory, excluded from these tables.

## 4. Warm regression tests and attribution

[Full distribution by workload](evidence260/summary.json). Each cell reads control → updated, in ms except counts. The first row instead compares **two unmodified Doc 259 workers**. That separate 464-input control had 444 warm pairs with the same method, identical outputs, and a 26.62 ms difference between maxima.

| Fixture, options and logical rate | Warm pairs | p50 | p95 | p99 | Peak | Count >40 ms | Peak when held |
|---|---:|---:|---:|---:|---:|---:|---:|
| Same code twice, CPU 150 at 1 Hz | 444 | 16.45 → 16.60 | 58.27 → 56.53 | 100.04 → 124.22 | 136.46 → 163.08 | 44 → 44 | 118.67 → 124.22 |
| Concurrent Python, populated 150 at 1 Hz | 888 | 26.27 → 26.57 | 89.49 → 92.05 | 139.00 → 128.79 | 307.93 → 428.93 | 177 → 166 | 134.65 → 170.96 |
| CPU competitor, populated 150 at 1 Hz | 888 | 17.37 → 17.24 | 62.37 → 70.32 | 112.19 → 120.60 | 167.94 → 171.96 | 104 → 96 | 167.94 → 171.96 |
| Basic 8 at 1 Hz | 222 | 13.66 → 14.37 | 63.07 → 50.93 | 84.64 → 89.68 | 89.70 → 113.08 | 16 → 16 | 81.55 → 113.08 |
| Basic 150 at 1 Hz | 222 | 19.72 → 19.51 | 57.62 → 65.43 | 80.94 → 87.44 | 91.22 → 92.37 | 25 → 29 | 77.59 → 92.37 |
| Basic 8 at 5 Hz | 1110 | 3.74 → 3.63 | 19.27 → 19.71 | 45.11 → 48.46 | 107.37 → 122.84 | 13 → 19 | 81.65 → 65.23 |
| Basic 150 at 5 Hz | 1110 | 4.95 → 4.69 | 26.75 → 25.12 | 79.21 → 60.91 | 368.13 → 167.08 | 26 → 24 | 133.73 → 111.16 |
| Populated 150 at 1 Hz | 444 | 17.49 → 17.83 | 59.16 → 52.44 | 122.97 → 109.39 | 333.51 → 252.40 | 43 → 43 | 120.18 → 109.39 |
| Populated 150 at 2 Hz | 888 | 12.60 → 12.46 | 60.46 → 48.56 | 154.16 → 104.62 | 407.50 → 201.30 | 95 → 98 | 101.32 → 111.82 |
| Buffered test input, populated 150 at 2 Hz | 888 | 15.46 → 16.15 | 88.47 → 82.33 | 139.74 → 124.86 | 301.10 → 190.74 | 149 → 135 | 184.60 → 151.39 |
| Buffered test input, basic 150 at 5 Hz | 2220 | 4.36 → 4.32 | 24.37 → 23.67 | 58.01 → 65.77 | 180.70 → 152.33 | 32 → 40 | 153.22 → 114.69 |
| Buffered test input, basic 8 at 1 Hz | 444 | 10.56 → 10.61 | 30.42 → 34.79 | 79.46 → 71.19 | 89.66 → 92.70 | 16 → 18 | 74.13 → 59.75 |

[Pressure harness](../tests/pressure260.cjs) reuses [Doc 259's code](../tests/pressure259.cjs) and changes only the destination and overwrite check. The two isolated worker graphs run in one Node process for a paired comparison. Each measured input includes anchors and state, with alternating first mover. These are logical rates on generated data, not timer-paced delivery. Standard V8 limits are 96/16 MiB. The offline cache does not apply to this in-process comparison. Each group excludes the first ten logical seconds in its warm figures. Closing callbacks remain included. Buffered cases hold future test inputs outside the JS heap, convert before timing and request GC before measurement only. This is a test of harness sensitivity. Production neither forces GC nor stores future inputs.

**What happened at 428.93 ms.** In [concurrent](evidence260/concurrent.json), second run, zero-based input 32, the updated arm went first while other test work was active. Calculation cost 140.44 ms including 129.14 on scores. Sampling took 57.76. The snapshot took 171.42 including 103.92 serializing, 36.79 writing and 30.41 replacing. Neither handler showed overlapping GC. The original took 307.93 ms on the same input. Across the other run and [order reversal](evidence260/swap.json), the same input took 26.16 → 31.20, 56.73 → 74.81 and 34.60 → 44.04. The updated version was slower at that index in all four pairs, with very different magnitudes.

The independent 16,000-integer-operation probe just before the updated handler went from 36.0 microseconds at index 28 to 324.0 at 31 and 325.9 at 32. Median pre-probe time across these 888 pairs was 80.5 microseconds for both arms. On handlers taking at least 100 ms it was 323.7 for control and 322.65 for updated. Count at least 100 ms rose from 31 to 36 even though count above 40 fell. The updated arm was slower on 443 of 888 pairs. The median of the paired differences was −0.022 ms. A broad slowdown affected unrelated work. The probe cannot distinguish scheduling, CPU frequency changes, power limits or temperature. Thread CPU accounting is coarse. Subtracting the entire slowdown or discarding those updates would misrepresent the result.

**Trade entry still matters.** The 202.56 ms held peak in the separate Windows test occurred at sequence 28, the first position. Of 161.64 ms in calculation, books took 85.11 including learning 32.89, recording took 55.78 and scores took 16.07. The original held peak was at sequence 58, a different operation. The new worker retains the first-held trace. Nothing suppresses an account transition, skips a journal event or represents a pending write as confirmed to improve this measurement.

**What remains open.** A bounded Windows pipe cannot absorb arbitrary stalls. The engine publishes a latest-state slot. A long enough blocked reader can still miss an intermediate publication. The observer also shares physical CPU and disk with other processes. Loss-free delivery in these cases cannot establish zero engine interference, no future dropped ticks or a guaranteed upper bound. Lowering the age checks, sampling fewer states, coalescing required evidence, forcing priority or changing account rules would weaken the controls. None was done.

## 5. Correctness checks and audit trail

Ten review assignments covered Windows timing, cold JS execution, wake and watchdog safety, stock histories, flow and OI, IV and books, numeric allocations, independent account transitions, runtime compatibility and final arithmetic and boundary review. They ran in batches of up to three. The results below use retained outputs rather than a sum of agent-reported case counts.

| Check | What was verified |
|---|---|
| [JS checks](evidence260/jscheck.json) | 41 checks exited successfully. The three parity cases used 381 inputs, 342 matched snapshots and 535 ledger lines in 39 files with explicit code identity exceptions. A deliberate gap in one test exercised gap detection. |
| [Stocks](../tests/stocks260.cjs) and [flows](../tests/flow260.cjs) | 152 stock outputs matched, including 76 brief outputs. Cold 50-name endpoint calls went from 300 to zero before any history existed. All 464 flow frames matched including 20 held. Lookups fell from 2,320 to 1,597. |
| [Research](../tests/research260.cjs) and [paper](../tests/paper260.cjs) | 1,780 samples and 299 warm memory comparisons, median positive heap delta 43,512 → 30,080 bytes. Heap delta is a noisy proxy. 911 paper inputs matched with 27 ledger rows. IV visits 135,750 → 1,839 and account visits 4,616 → 1,084. |
| Paired runs | 9,744 inputs per build including 9,324 warm. Each pair checked current snapshot bytes. Journals matched after isolating the method identifier. Checks covered all eight streams, marks 1–36, six buys and sales, 975 units, continuity and finalization. The same-code control is extra. |
| [Python receipts](evidence260/python.json) | 467 passed before final launcher integration. 81 focused passes after integration. Three passed again after adding full-directory equality. These overlapping runs are not additive. |
| [Recorder test](../tests/test_recorder260.py) | Real launcher, temporary cache, fixed receipt times, 49 generated updates with a position, sale and finish. Every output file matched byte for byte across cache off/on for the same updated build. Includes missing marker, different build, single-thread fallback, explicit opt-out, first-slot and stop-first checks. |

### Independent verification without starting a worker or replay

From the repository root use the following command.

```powershell
py -3.13 -B research/audits/check260.py
```

[Verifier](../research/audits/check260.py) checks the [source manifest](evidence260/source.json), reconstructs the nine earlier files in a fresh temporary tree with the [reverse patch](evidence260/restore-control.patch), checks successful test receipts, validates recorded sequences, timestamps and cache mode, and recomputes the summary. Digest inputs are text normalized to LF. The new preparation file has no control counterpart. The patch is for scratch reconstruction only. The checker does not regenerate data or repeat the runtime assertions from the test suites.

For manual review inspect [Windows clock hooks](../research/audits/channel260.py), [cold launches](../tests/startup260.cjs), [stdin checks](../tests/pipe260.cjs), [same code twice](evidence260/identical.json), [CPU competition A](evidence260/loadA.json) and [B](evidence260/loadB.json), [basic](evidence260/normal.json), [populated](evidence260/depthrun.json) and [reversed](evidence260/depthrev.json), [buffered populated](evidence260/packed.json) and [buffered basic](evidence260/packedflat.json). Compare the full distributions and the first held input, not just whichever maximum is smallest.
