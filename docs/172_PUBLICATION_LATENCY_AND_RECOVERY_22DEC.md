# 172 · Publication latency, interrupted writes and feed continuity

**22 December 2026 · Local installation verified at 17:37 IST · No historical replay**

ApexOptions published the same dashboard bytes in all 1,800 matched final comparisons. Mean publication time fell **19.86%**. The ordinary one-second refresh is where most of the saving occurs. The previous writer could leave the dashboard unreadable after one interrupted copy. The retry now restores a readable frame. A separate three-process test held a write open for 11.76 seconds while 30,000 generated packets arrived and the reader polled. Every packet was recorded in order and the next complete publication was visible.

The real 1.11-second delay on 22 December remains **unattributed beyond the thread timing evidence**. The original performance log cannot identify the precise blocking operation. The new code includes phase measurements for the next live session. The historical extreme did not occur naturally in either arm of the isolated comparison. No guarantee of zero future spikes or zero broker-side loss follows from these checks.

## 1. What actually happened in the market

The local [performance log](../data/logs/perf_2026-12-22.jsonl) and [engine log](../data/logs/engine.log) predate the evening installation of Doc 171. This matters when assigning a cause. I read diagnostic records only. All comparisons below used generated inputs and isolated storage. No session was run from recorded market data.

| Date | Reported minute buckets | Median of minute peak publication, ms | Minutes above 100 ms | Highest, ms |
|---|---:|---:|---:|---:|
| 16 Dec | 385 | 65.28 | 55 | 221.33 |
| 17 Dec | 386 | 91.67 | 123 | 172.62 |
| 18 Dec | 386 | 74.84 | 44 | 138.08 |
| 21 Dec | 386 | 73.62 | 42 | 129.75 |
| **22 Dec** | **386** | **113.24** | **264** | **1,112.48** |

These are records with a market-minute label from 09:15 through 15:40 inclusive and an ordinary publication phase in the top 40. The minute label is the start bucket. The log line is emitted later. Each phase pair in the older record is its mean per engine tick and its maximum. The table uses the latter. **264 measures minutes containing a spike.** The older records do not give the proportion of individual publications above 100 ms. Immediate entry and exit pushes also used separate phase names.

- At market time **11:47:43.447**, logged at **11:47:44**, the engine loop took 1,125.96 ms. Publication accounted for 1,112.48 ms. Its entire main thread was charged only 31.25 ms of CPU for the loop. The feed counter advanced by 11 during that loop. Zero torn rows were reported for that sample. This points to a long interval when the main thread was waiting or off CPU. The available counters cannot distinguish scheduling, file wait, interpreter contention, a page fault or another system pause. Windows thread timing on this machine advanced in roughly 15.625 ms increments in the short probes.
- Many other slow loops consumed substantial CPU. The log retained only the five worst qualifying loops per minute, 1,392 records out of 3,852 loops above 300 ms. Of the retained samples, 141 explicitly show publication above 100 ms in the largest four phases. Publication led in 35 of those, and 25 of the 35 used at least 80% of elapsed time on the main thread **over the whole loop**. This selection cannot estimate a population rate.
- Across all 3,852 loops above 300 ms, the dominant phase was the one-second calculations in 1,945, books in 868 and ordinary publication in 405. There were 198 minutes when both market processing and publication each peaked above 100 ms. The maxima can come from different ticks. A faster publisher addresses only part of the engine's overall latency.
- The evening control reproduced a 51.616 ms publication for 5.897 million thread cycles. An independent trace detected a cold import of `summit_net` inside the first account view. Cold module load, repeated computation, and a thread waiting for CPU require different explanations. No cyclic collection occurred within any of the three final paired measurement loops. Doc 171 observed an overlap with one collection. There is insufficient evidence to disable garbage collection, change process priority, or pin the production engine.

## 2. Changes applied

| File and scope | Cost or failure mechanism | Change and safeguard |
|---|---|---|
| [Engine startup](../apex/engine_main.py#L178) | First account or held-side render could resolve multiple modules while trading | Resolve the account, odds and conviction modules in the existing guarded live startup warmup. Actual data loads keep their prior timing. Optional imports can retry. This shifts work to startup. |
| [Chart refresh](../apex/engine_main.py#L237) | Up to 721 five-value points were encoded again every second, although a new point normally arrives every ten seconds | Retain immutable numeric cells and reuse only the exact shared portion of the prior JSON. Check identities to catch signed zero, type changes, edits, shifts and resets. Rebuild on nonstandard shapes. Clear the cache when starting a day. |
| [Strike projection](../apex/engine/levels.py#L46) | Repeated sorting and numeric conversion of every strike for the dashboard and weather | Reuse the ordered selection for the same native string-key grid, ATM and width. Read current and opening OI again and construct fresh rows on every request. Tests covered in-place corrections, replacements, equal numeric keys in different order, boundary prices and both weather directions. |
| [Account summaries](../apex/engine/summit_net.py#L121) and [display](../apex/engine_main.py#L2684) | Multiple scans of the same four histories and temporary revision tuples | Compare ordered identity and revision, date and capital. Reuse only validated summaries. Ordinary dictionaries recompute. Funding and open positions remain current. A display copy protects the cached totals and pending record. Keep the prior handling of missing, adjusted and invalid depth marks. |
| [JSON and state writer](../apex/table.py#L237) | Cached fragments copied several times and unnecessary type checks on the nonfinite cleanup path | Assemble fragments in one join before acquiring the write sequence. Keep the original JSON encoder, scalar subclass behavior, nonfinite cleanup and byte limit. Oversize skips now have a separate counter. |
| [Shared state recovery](../apex/table.py#L232) | An interrupted write left an odd sequence. An uncorrected retry could expose an even sequence during the copy and finish odd indefinitely | Start each retry from the preceding committed even sequence. Tests forced a partial copy and observed the transition 2 → 3 → 3 → 4 → 6. Normal sequence, header layout and independent reader cursors are unchanged. This is a separate freeze defect. There is no evidence that it caused the 11:47 event. |
| [Feed snapshot retry](../apex/table.py#L163) | Field-by-field structured NumPy indexing widened the collision window for rows under continuous writes | Copy each numeric row as one fixed-size block and use a single-row retry when possible. Preserve both sequence checks, minimum attempts, yield, retry budget and fail-closed treatment of a row that stays unstable. No change to the packet writer. |

The established 100 ms loop target, 0.5 second ordinary publication interval, immediate lead pushes and one-second slow refresh remain in force. No change to all-in sizing, entry or exit rules, capital, routing, book membership, market hours, data subscriptions or recording policy. Serializing mutable references later in another thread could mix different trading instants. The writer continues to finish the coherent snapshot before advancing.

## 3. Matched performance tests

The two implementations operated on corresponding copies of generated state in the same process. The order alternated within both refresh and reuse cases. Setup and payload comparison were outside the timers. The test advanced the published clock by 0.5 seconds, changed the quote and OI, shifted the chart, corrected prior points and trade data, and rotated through flat, call and put states. Each side retained its own caches. Every corresponding pair had identical JSON bytes. Different runs can have different computed timing values in the ideas board.

Each test used 166 books, 30 generated closed records per book, 50 equities, ten option rows, four parallel accounts, 721 chart points and 280 OI strikes. The resulting states ranged from 108,604 to 110,426 bytes. The test called the real publication method in live display mode against private synthetic objects. It did not start the trading service.

| Workload | Pairs | Median before → after, ms | p95 before → after, ms | p99 before → after, ms | Maximum before → after, ms |
|---|---:|---:|---:|---:|---:|
| Launch priority A | 600 | 4.56 → 3.48 | 8.14 → 6.36 | 10.43 → 8.54 | 15.71 → 11.65 |
| Fixed CPU, lower priority | 600 | 5.72 → 4.22 | 8.40 → 6.51 | 10.97 → 9.71 | 48.17 → 14.30 |
| Launch priority B | 600 | 4.31 → 3.30 | 6.64 → 5.19 | 7.46 → 6.01 | 9.19 → 8.05 |
| **Pooled** | **1,800** | **4.53 → 3.46** | **7.51 → 5.98** | **10.38 → 8.12** | **48.17 → 14.30** |
| Refresh calls only | 900 | 5.86 → 4.32 | 8.63 → 6.65 | 10.93 → 9.53 | 48.17 → 13.43 |
| Other calls only | 900 | 3.00 → 2.74 | 4.37 → 3.89 | 5.84 → 5.51 | 20.05 → 14.30 |

The revised call was faster in 1,622 of 1,800 pairs and in elapsed totals for each of 30 consecutive 60-pair blocks. Mean time moved from 4.602 to 3.688 ms, with 19.18% fewer measured thread cycles. Refresh calls saved 25.47% of total elapsed time and other calls saved 8.91%. Percentiles here use nearest ranks. The live minute summary follows the existing engine percentile indexing convention.

**What did not consistently improve.** An earlier intermediate candidate's pinned p99 increased from 15.08 to 16.60 ms. Its unpinned maximum rose from 36.86 to 37.12 ms. In the final fixed-CPU sample, the cache-hit subset alone had a higher p99, 6.67 to 7.63 ms. A separate small-engine test of 700 generated steps and 140 publications saw step p99 fall from 16.03 to 10.35 ms but one step reached 55.82 ms versus the control maximum of 39.54 ms. That step occurred outside publication. The smaller test's publication p99 fell from 7.08 to 3.40 ms. Host load varies. No result here is a guaranteed bound.

## 4. Continuity and correctness

Three isolated Windows processes acted as feed, state writer and reader. The writer deliberately left an odd sequence and a partial payload until the feed completed its burst. The reader rejected partial frames while continuing to take quote snapshots. The writer then published through the actual recovery path. The injected pause tests isolation and recovery, not the cause of the live delay.

| Test | Pause | Packets accepted and drained in order | Incomplete frames rejected | Temporary unavailable quote rows | Final rejected rows |
|---|---:|---:|---:|---:|---:|
| Prior to packed retry | 1.15 s | 30,000 | 273 | 11 | 0 |
| Final burst | 1.27 s | 30,000 | 334 | 0 | 0 |
| Final paced burst | 11.76 s | 30,000 | 3,098 | 0 | 0 |

All three runs had zero recorder drops and zero packet application errors. The two final tests used a combined 60,000 generated cash, futures and depth callbacks. The feed used its real callback, bounded queue and drain logic, a substitute SDK, private shared memory and an in-memory recording sink. No real broker messages, compression throughput, Internet delivery, disk durability or market decisions during an actual stall were measured. Separate negative tests deliberately filled the queue and injected a parser failure and verified the counters. A latest-value table can coalesce several price changes between engine decisions. **Receiving every test packet is different from acting on every packet.**

- Four generated paths exercised retained, declined, fallback and expiry decisions across `conductor`, `trial_summit`, `trial_plan_pressure` and `trial_entry`. All 16 account and scenario pairs matched the installed Doc 171 reference on the recorded comparison fields, including trigger and fill times, quantities, entry and exit prices, source, plan, reason, P&L and remaining capital. The separate 700-step check produced matching account digests.
- 229 focused Python checks passed. An additional 61 selected checks passed with one excluded. The four-account startup harness reported 40 direct checks, 14 pytest cases and two unittest groups of 10 and 4. These suites overlap. They should not be added into one unique-test count.
- All 18 JavaScript suites passed. The isolated browser exercised real dashboard scripts with generated call, put, absent input, insufficient bid, stale, blackout and wake cases. It showed six components plus the composite and peer comparisons with the supplied evidence. It showed awaiting inputs when evidence was absent. The Windows observer test verified locked output, an older sample, child restart and recovery. No external page or broker was contacted.
- The installer checked the preimages of 414 selected files, verified the application was idle and retained originals. It installed four application files and 11 regression files. A second copy of the resulting 425 selected files matched the tested digest. Another 229 focused checks, startup inspection and the offline browser run passed from that copy. No Git commit, push, deployed service, background replay or change to a running account was made.

## 5. Evidence available at the next normal launch

The existing minute file under `data/logs/perf_YYYY-MM-DD.jsonl` now includes a `publication` record. It counts measured completed calls, retained samples and oversize skips, gives p95, p99 and maximum, and identifies the worst measured call with its own timestamp, thread CPU, change in feed count and four elapsed sections. The sections cover display rows and the held position, state assembly and enrichment, cached panel refresh, then serialization and shared-memory writing. Lead pushes count here without being added twice to step totals. Memory is bounded to 4,096 timings per minute. The existing dashboard performance fields and logging cadence are unchanged. Missing counters or a broken optional probe cannot prevent publication.

This distinguishes computation inside publication from an engine loop that reaches publication late. The system-wide outlier still needs real session evidence. The new readings cannot identify an operating-system wait reason on their own. No performance claim here establishes improved profitability.

## 6. Independent review trail

[Machine-readable measurements and hashes](172_PUBLICATION_EVIDENCE_22DEC.json) · [Paired timing harness](D:/ApexRepair169-2b8e2e16/pub172/paired.py) · [Three-process fault injection](D:/ApexRepair169-2b8e2e16/pub172/stress.py) · [Installation record](D:/ApexRepair169-2b8e2e16/pub172/installed.json) · [Readback browser evidence](D:/ApexRepair169-2b8e2e16/pub172/installed172ui/screens/results-fast.json)

Twelve assignments ran in groups of three. Scores below are the reviewers' confidence in their individual scope. They do not measure live reliability.

| Team | Reviews and self-assessments |
|---|---|
| 1 | [Encoding 8/10](D:/ApexRepair169-2b8e2e16/pub172/a1/scratch/report.md) · [Account costs 8/10](D:/ApexRepair169-2b8e2e16/pub172/a2/scratch/report.md) · [Cold imports 8/10](D:/ApexRepair169-2b8e2e16/pub172/a3/scratch/report.md) |
| 2 | [Rolling panels 9/10](D:/ApexRepair169-2b8e2e16/pub172/a4/scratch/report.md) · [Feed 9/10](D:/ApexRepair169-2b8e2e16/pub172/a5/scratch/report.md) · [Collection and scheduling 8/10](D:/ApexRepair169-2b8e2e16/pub172/a6/scratch/report.md) |
| 3 | [Writer recovery 9/10](D:/ApexRepair169-2b8e2e16/pub172/a7/scratch/report.md) · [Mutable data 9/10](D:/ApexRepair169-2b8e2e16/pub172/a8/scratch/report.md) · [Measurement 9/10](D:/ApexRepair169-2b8e2e16/pub172/a9/scratch/report.md) |
| 4 | [Timing challenge 9/10](D:/ApexRepair169-2b8e2e16/pub172/a10/scratch/report.md) · [Interruption challenge 9/10](D:/ApexRepair169-2b8e2e16/pub172/a11/scratch/report.md) · [Held state and weather 9/10](D:/ApexRepair169-2b8e2e16/pub172/a12/scratch/report.md) |

The private verification directory retains per-run arrays, harnesses, source snapshots and the corrected test setup. The preliminary `ab2` attempt failed on an undefined fixture variable before timing began. The correction was exercised by `pair3` and all final measurements. The final results above use only the installed revision. The hashes identify the selected source and test files rather than a Git commit.

