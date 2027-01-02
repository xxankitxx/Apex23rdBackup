# 265 · The 1.414-second snapshot delay and the observer changes

2 January 2027 · Windows · Isolated, generated publications only

**The old 1,414 ms incident did not recur in either arm. Its precise OS cause is unresolved.** The new writer separates file preparation, transfer and close time and protects the last complete file when a save fails. The 100 ms count across 14,652 shared-heap warm pairs was unchanged at 17 per build. The revised maximum fell from 219.91 to 166.43 ms but p99 rose from 67.68 to 71.27 ms. One worker per process produced six breaches on the frozen build and five on the revision. There is no demonstrated guarantee of a 100 ms ceiling.

## 1. What caused 1,414 ms of delay?

**The worker was inside the synchronous save of a temporary file for 1,386.20 ms, about 98% of the elapsed time.** It was post-sale. The scoring, decision, history and serialization work had already finished at the start of that interval. The file containing the published snapshot was replaced afterwards. The observer cannot process the next input during a synchronous file call. The trading engine is a separate process.

The [original paired run](evidence264/swap.json) used the [Doc 259 harness](../tests/pressure259.cjs) with the Doc 264 wrapper. That harness passed no retry timers and read the two files only after both callbacks. Its cancel call had no pending job. Its clock measured open, write and close together inside Node's writeFileSync. There was no per-operation clock, I/O trace or Windows call stack. It would be inaccurate to name a particular disk, filter driver, scanner, power setting or system call as the proven cause.

| What the old data establish | Frozen side | Doc 264 side |
|---|---:|---:|
| Trial 1 publication index / sequence | 196 / 394 | 205 / 412 |
| Logical seconds after sale | 66 | 75 |
| Whole observer callback | 2,137.10 ms | 1,414.08 ms |
| Temporary file write interval | 1,917.95 ms | 1,386.20 ms |
| Replace and commit | 176.18 ms | 2.95 ms |
| Whole thread CPU, coarse | 31 ms | 1,391 ms |
| Recorded overlapping GC | 0 ms | 0 ms |
| Other build at the same input | 36.61 ms | 31.39 ms |
| Host sampling intervals wholly inside the estimated write interval | 15 | 10 |
| Median host frequency over those intervals | 541 MHz | 571 MHz |
| Median host disk transfers per second | 2,839 | 35 |

Both were second in a pair and only about 3.04 wall seconds apart. The earlier 2.14-second event was mostly off CPU. The 1.414-second one accrued nearly its full elapsed time as thread CPU. That is consistent with expensive execution in the file call, including possible kernel processing. Five of its ten interior host intervals had zero disk transfers. The system-wide counter measures all devices and processes. Completed transfers and average latency in a bin cannot identify or rule out a slow outstanding operation. High activity from the task monitor overlapped parts of the incident. No causal allocation to that monitor can be derived.

The [reconstruction](../research/audits/stall265.py) checks the [host samples](evidence264/host-swap.json) and [original evidence](evidence265/old-io.json). It also found that the old Doc 264 arm had **one** temporary-write interval over 100 ms in 8,446 shared-heap warm writes, with a median of about 1.52 ms and p99 about 6.65 ms. A separate 2,226 warm writes in single-worker tests peaked at about 31 ms on that arm. This was a rare event with a large effect on the worst-case figure.

## 2. Changes that reached the final local build

### Snapshot path

The [observer](../apex/session_evidence.cjs) now separates time acquiring the file, transferring the bytes and closing the handle. The logs also identify earlier background preparation. The normal peak summary and long-callback diagnostic keep the phase detail. Observed elapsed time includes any scheduling delay within an interval.

1. On a real Windows observer, after a successful non-terminal save the worker requests **one empty, exclusively created temporary file** for the next save. Its preparation may overlap idle time or calculations. No price data is copied into that asynchronous work.
2. If the file is ready, verify its identity and empty length. Otherwise the ordinary writer immediately uses a different path. It never waits for the preparation callback. If the optional open itself fails, the session continues on the synchronous path.
3. Write every byte, including the remainder after a partial write. Refuse zero progress. Close before publishing. Verify file identity, link count and expected size before each replacement attempt. Only a successful atomic rename permits the current generation to be acknowledged.
4. A new day cancels prior retry timers and clears their refusal clock. A late callback cannot publish the prior day's staging file. Failed final placement now leaves a diagnostic. A locked metadata read preserves the underlying Windows code so the existing bounded retry path still runs.
5. Existing primary or prepared paths are not blindly truncated. Shutdown also handles a preparation that completes after EOF. Identity checks reduce accidental replacement risk. They cannot exclude same-size edits in place or an external process racing the short interval between validation and rename.

The write, close and atomic visibility of actual data stay synchronous. The measured handler still includes them. A slow write or close can still delay it. File metadata checks add work. There is no new payload queue, intentional sampling, early success acknowledgement or relaxed freshness limit. This preserves the prior atomic-visibility contract. No new guarantee about persistence after sudden power loss is implied.

### Other latency work

| File | Change | Generated evidence |
|---|---|---|
| [Observer preparation](../apex/observer_prepare.py) | Validate the prepared cache with one directory scan. Keep the marker, version-directory, rejection and fallback rules. | [Three new checks](../tests/test_launch265.py). This runs before spawn and cannot explain a change in spawn-to-first-file time. |
| [Accounts](../apex/static/accounts254.js) and [exit receipts](../apex/static/exit253.js) | Avoid copying duplicate price levels until a mark must be retained. Avoid unused sale indexes. Share the fee computation only for matching requests. Scan receipts without allocating a filtered list. | [1,086 steps](../tests/sale265.cjs), 620 matched journal rows, 132 buys, 34 sales and 22 protection triggers. Ladder copies 96,210 → 58,820, sale indexes 330 → 8, fee calls 2,280 → 2,208. Quote calls stayed at 1,814. [Separate account tests](../tests/acct265.cjs) cover 224 updates including 16 delayed sales. |
| [Research history](../apex/static/insight-research.js) | Keep clocks, volume and complete bid price and size pairs in validated historical depth. Keep unverified depth unchanged. Preserve first-book rules for delayed exits. | [217 frames](../tests/heap265.cjs) and seven delayed receipts. Distinct objects reachable from a 201-sample history fell from 26,325 to 4,281. This counts reachable objects only. [Independent depth checks](../tests/ladder265.cjs) cover invalid first books, liquidity, quote clocks and boundaries. |
| [Startup review](../tests/loader265.cjs) | Kept module loading order and the runtime flags. Trial changes to initialization had no demonstrated advantage. | Four empty-input launches across both versions checked 12 source digests. |

## 3. Errors found during independent review

Ten assignments ran in batches, with separate reviews of the writer lifecycle, instrumentation, history and account behavior. [Agent ledger](evidence265/agents.json) · [Execution windows](evidence265/timing.json)

* The first implementation could publish or remove a replacement file if a staged path had changed during a wait. A pre-existing primary path could also be overwritten or removed. The correction checks ownership and uses exclusive creation. The file tests cover renamed, replaced and truncated paths.
* A previous-day replacement could complete after the first input of the next day returned early. Timer and EOF tests now guard that boundary. A Windows lock at EOF used to fail silently.
* The first identity check lost Windows metadata lock errors, bypassing retries. The final revision preserves them. The [14-case suite](../tests/atomic265.cjs) covers EPERM, EBUSY and EACCES, supersession and shutdown.
* [Real-disk failure tests](../tests/io265.cjs) use 21 publications and seven deliberate failures. After each failed write the previous file must still be readable. The successful retry must preserve one detail row per eligible second.
* [Delayed-open test](../tests/snapshot265.cjs) holds the callback for at least 1,387 ms. The final spot check returned it after 1,405.6 ms. Six fallback updates completed while the callback was outstanding, followed by two prepared saves. All nine sequences were accounted for. This is an injected delay on the **next open**. It demonstrates fallback and continuity only. It does not reproduce a device stall or accelerate a blocked data transfer.

The [development](evidence265/development/) and [ownership-check](evidence265/ownership/) folders preserve earlier concurrent timing trials. Their JS checks overlapped development. Neither set is used as proof of the final build. The measurements below use the final frozen manifest. The source labels in the Windows harness come from the installed gateway on both sides. The actual paths, source digests and cross-checked method hashes distinguish the two workers.

## 4. Matched comparison against frozen Doc 264

Unless indicated, values are **Doc 264 → Doc 265** in elapsed milliseconds. Every row has equally many observations on both sides. The same generated inputs were used in the same order. A callback includes delivery of an anchor and a state. The first ten logical seconds of each trial are excluded from warm summaries and retained in the raw records. Different test arms and trials run at different instants. The operator's machine, the test workload and Windows all contribute to variation.

| Context | Pairs | Median | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| All | 14652 | 7.14 → 7.28 | 47.75 → 49.16 | 67.68 → 71.27 | 219.91 → 166.43 | 17 → 17 |
| 8 options | 4884 | 5.71 → 5.90 | 21.16 → 21.87 | 42.75 → 44.11 | 86.45 → 85.75 | 0 → 0 |
| 150 options | 9768 | 9.06 → 9.13 | 52.78 → 54.56 | 72.57 → 76.40 | 219.91 → 166.43 | 17 → 17 |
| Before entry | 1980 | 6.15 → 6.41 | 48.30 → 51.57 | 72.57 → 75.48 | 101.42 → 101.98 | 1 → 2 |
| Buy only | 38 | 19.88 → 21.51 | 99.77 → 117.37 | 105.34 → 121.14 | 105.34 → 121.14 | 1 → 2 |
| Held after entry | 5902 | 6.71 → 6.79 | 42.80 → 42.39 | 60.97 → 61.49 | 211.54 → 103.15 | 2 → 1 |
| Sale only | 38 | 23.11 → 20.62 | 87.17 → 89.39 | 98.38 → 94.34 | 98.38 → 94.34 | 0 → 0 |
| After sale | 6694 | 7.65 → 7.80 | 50.68 → 52.04 | 70.04 → 74.49 | 219.91 → 166.43 | 13 → 12 |

The same input crossed 100 ms in both arms only once. All 17 events per arm involved 150 options. In both arms 14 overlapped a collection. Counts above 200 ms fell from two to zero, while counts above 40 ms rose from 1,221 to 1,261. The aggregate masks differences by trade phase.

* The largest revised pause was 166.43 ms in the populated 2 Hz trial at index 422, after the sale. About 110 ms overlapped GC. No revised warm sale callback exceeded 100 ms.
* During concurrent Python load the first two revised entry callbacks took 117.37 and 121.14 ms. Their calculation intervals were 85.42 and 79.95 ms. Books accounted for about 55 ms within each. File writes took 3.66 and 7.11 ms. In the reversed run the frozen side exceeded 100 ms at indices 20 and 160, before the buy and after the sale. Its entry callbacks took 87.37 and 74.59 ms. Ordinary and reverse-order revised 150-option entries under the lighter conditions were about 12–28 ms. These are different load conditions.
* All three revised 5 Hz ordinary and reverse-order breaches were post-sale. GC overlap was 81, 118 and 147 ms respectively. The third did not write a snapshot. It would be incorrect to assign those three events to the filesystem.
* The held row excludes entry. Its peak fell by about half, although p99 rose slightly. The two highest sale peaks fell within 100 ms. With only 38 entries and sales, their p95 is the second-highest time and p99 is the highest. The original Doc 264 candidate had 14 warm breaches in its own earlier comparison. Here the identical files were frozen as the control and recorded 17. This illustrates why cross-run subtraction is unreliable.

### How much of a pause was actual file work?

[Operation-level results](evidence265/file-calls.json) · [OS call clocks](../tests/filetap265.cjs) · [Verifier](../research/audits/operations265.py)

| Experiment | Writes / build | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Shared · open on thread | 8446 | 0.90 → 0.90 | 2.94 → 2.93 | 3.65 → 3.69 | 5.95 → 6.98 | 0 → 0 |
| Shared · data transfer | 8446 | 0.47 → 0.45 | 1.71 → 1.71 | 2.56 → 2.54 | 23.68 → 31.07 | 0 → 0 |
| Shared · close | 8446 | 0.19 → 0.19 | 0.67 → 0.68 | 0.96 → 1.01 | 4.31 → 5.74 | 0 → 0 |
| Shared · three calls combined | 8446 | 1.56 → 1.56 | 5.23 → 5.22 | 6.72 → 6.82 | 27.87 → 33.68 | 0 → 0 |
| Shared · full write interval | 8446 | 1.61 → 1.69 | 5.38 → 5.68 | 6.94 → 7.45 | 79.97 → 33.96 | 0 → 0 |
| Shared · replace and commit | 8446 | 1.50 → 1.61 | 5.49 → 5.91 | 7.29 → 7.73 | 28.55 → 69.60 | 0 → 0 |
| Separate · open on thread | 2226 | 1.27 → 1.17 | 3.29 → 3.22 | 4.25 → 4.08 | 7.05 → 15.44 | 0 → 0 |
| Separate · data transfer | 2226 | 0.71 → 0.62 | 2.22 → 2.15 | 2.96 → 3.15 | 14.78 → 17.49 | 0 → 0 |
| Separate · close | 2226 | 0.28 → 0.26 | 0.80 → 0.76 | 1.36 → 1.29 | 9.86 → 3.17 | 0 → 0 |
| Separate · three calls combined | 2226 | 2.31 → 2.11 | 6.32 → 6.19 | 7.71 → 7.82 | 18.00 → 19.80 | 0 → 0 |
| Separate · full write interval | 2226 | 2.40 → 2.28 | 6.51 → 6.66 | 7.94 → 8.49 | 18.27 → 28.35 | 0 → 0 |
| Separate · replace and commit | 2226 | 2.14 → 2.17 | 6.40 → 6.82 | 8.45 → 9.22 | 55.01 → 17.70 | 0 → 0 |
| Paced 5 Hz · open on thread | 90 | 0.29 → 0.00 | 0.84 → 0.00 | 1.33 → 0.37 | 1.33 → 0.37 | 0 → 0 |
| Paced 5 Hz · data transfer | 90 | 0.12 → 0.16 | 0.38 → 0.25 | 0.56 → 0.47 | 0.56 → 0.47 | 0 → 0 |
| Paced 5 Hz · close | 90 | 0.05 → 0.06 | 0.15 → 0.13 | 0.25 → 0.34 | 0.25 → 0.34 | 0 → 0 |
| Paced 5 Hz · three calls combined | 90 | 0.45 → 0.23 | 1.34 → 0.46 | 2.08 → 0.68 | 2.08 → 0.68 | 0 → 0 |
| Paced 5 Hz · replacement | 90 | 0.30 → 0.35 | 1.03 → 0.57 | 1.77 → 1.44 | 1.77 → 1.44 | 0 → 0 |

The clocks measure elapsed time inside Node's open, write and close operations. They cannot time the physical disk independently. A file's call total sums these intervals inside a callback. A prepared open gets zero on this clock because it completed outside the handler. Its submission-through-completion time is reported separately. The paired and single-worker fixture rigs use the real filesystem but supply a mock process without the production timer interface. They exercise the synchronous fallback in both arms. In those tests the full write interval includes metadata checks and preparation for the byte transfer. The swap includes the staging check, replacement and commit. In the real 5 Hz child, the write field is only the sum of the three instrumented file calls, excluding the extra checks. Whole-handler results retain all of this work.

The direct 5 Hz worker used the prepared file on 88 of 90 saves. Both first saves used the ordinary path. Preparation took 0.29 ms at the median and 3.34 ms at the maximum outside the handler. Median time inside the three synchronous file calls fell from 0.451 to 0.227 ms, and their peak fell from 2.081 to 0.675 ms. The largest rename itself fell from 1.77 to 1.44 ms. These are small samples and include clocks added by the test.

The fallback has real costs. In the shared experiment median full write time rose from 1.614 to 1.687 ms. Median replacement and commit rose from 1.496 to 1.610 ms, with the maximum rising from 28.55 to 69.60 ms. The median difference between the measured write interval and the three underlying calls increased from roughly 0.05 to 0.13 ms. That remainder includes file checks and any stalls outside the calls. The revised write maximum fell from 79.97 to 33.96 ms in this experiment, yet rose from 18.27 to 28.35 ms in the separate workers. Neither arm reproduced a second-long save. The data do not prove the original event has been eliminated.

### Shared-heap details

| Test | Warm pairs | p50 | p95 | p99 | Peak | Entry peak | Held peak | Sale peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| python-150@1 | 888 | 41.49 → 41.67 | 68.19 → 76.71 | 87.37 → 91.29 | 115.88 → 121.14 | 87.37 → 121.14 | 87.37 → 121.14 | 98.38 → 94.34 |
| sustained-150@1 | 888 | 39.58 → 40.41 | 68.26 → 71.13 | 85.46 → 84.33 | 113.74 → 101.98 | 99.77 → 92.54 | 99.77 → 93.46 | 87.17 → 78.97 |
| normal-8@1 | 222 | 9.67 → 10.56 | 39.46 → 38.43 | 51.85 → 61.95 | 70.44 → 72.70 | 21.55 → 23.07 | 51.85 → 52.57 | 44.27 → 61.95 |
| normal-150@1 | 222 | 7.71 → 7.79 | 21.50 → 21.81 | 43.33 → 44.32 | 50.35 → 49.92 | 14.98 → 11.55 | 40.28 → 43.34 | 21.50 → 16.52 |
| normal-8@5 | 1110 | 1.88 → 1.94 | 11.42 → 10.93 | 22.96 → 19.04 | 63.69 → 55.13 | 14.26 → 10.91 | 44.65 → 37.60 | 12.83 → 11.08 |
| normal-150@5 | 1110 | 3.50 → 3.49 | 18.69 → 18.70 | 43.55 → 42.29 | 211.54 → 151.81 | 36.52 → 27.81 | 211.54 → 36.85 | 22.49 → 15.92 |
| cpu-150@1 | 888 | 21.48 → 21.58 | 50.77 → 51.32 | 70.04 → 69.08 | 100.37 → 98.72 | 32.87 → 23.44 | 80.02 → 63.36 | 53.67 → 41.54 |
| rich-150@1 | 444 | 14.74 → 15.07 | 50.80 → 53.91 | 72.34 → 77.69 | 88.10 → 109.09 | 17.16 → 18.59 | 83.81 → 78.95 | 24.28 → 22.01 |
| rich-150@2 | 888 | 10.41 → 10.69 | 41.22 → 44.97 | 97.76 → 96.08 | 219.91 → 166.43 | 69.95 → 61.61 | 100.47 → 61.61 | 22.92 → 27.17 |
| packed-150@2 | 888 | 9.68 → 9.72 | 32.26 → 31.93 | 61.84 → 57.75 | 105.34 → 92.10 | 105.34 → 71.00 | 105.34 → 71.00 | 77.73 → 38.02 |
| packedflat-150@5 | 2220 | 3.11 → 3.04 | 15.83 → 16.13 | 30.58 → 34.37 | 84.68 → 62.76 | 29.80 → 35.55 | 64.28 → 61.04 | 35.66 → 43.68 |
| packedflat-8@1 | 444 | 7.09 → 7.33 | 19.70 → 19.59 | 39.47 → 39.13 | 86.45 → 48.09 | 25.26 → 19.06 | 45.69 → 39.77 | 12.23 → 12.36 |
| exit8-8@1 | 1776 | 8.14 → 8.31 | 26.08 → 28.04 | 44.52 → 47.18 | 62.60 → 85.75 | 43.09 → 44.04 | 62.60 → 85.75 | 40.69 → 31.94 |
| opposite-150@5 | 1110 | 3.58 → 3.50 | 18.72 → 20.19 | 46.30 → 43.68 | 76.53 → 154.35 | 13.77 → 15.92 | 51.52 → 45.12 | 14.02 → 13.21 |
| opposite-8@5 | 1110 | 1.96 → 2.01 | 12.01 → 11.91 | 21.61 → 20.82 | 68.49 → 68.85 | 15.40 → 17.29 | 62.12 → 44.11 | 11.38 → 12.75 |
| opposite-150@1 | 222 | 7.88 → 8.02 | 16.96 → 17.60 | 25.76 → 23.37 | 99.00 → 30.87 | 16.02 → 18.80 | 99.00 → 30.87 | 9.97 → 10.32 |
| opposite-8@1 | 222 | 7.47 → 7.44 | 19.27 → 19.64 | 37.19 → 43.05 | 52.45 → 57.49 | 8.98 → 10.52 | 15.76 → 18.41 | 27.06 → 25.23 |

The comparison above covers 15,312 paired publications including warm-up. Each test stores two observer graphs and future fixtures in the same constrained V8 heap. This can charge collection work from one build to the other. The held column here includes the entry. Order alternates. The buffered trials keep unneeded future text in buffers. Generated market inputs, number of decisions and account sizes remain the same.

### Independent heaps

| 150-option fixture | Warm pairs | p50 | p95 | p99 | Peak | Above 100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Populated under load, 1 Hz | 444 | 35.74 → 37.56 | 72.58 → 75.22 | 87.07 → 92.52 | 119.70 → 108.32 | 1 → 2 |
| Populated under load, 2 Hz | 888 | 22.90 → 19.41 | 65.35 → 66.18 | 90.56 → 86.33 | 130.24 → 104.25 | 2 → 2 |
| Basic, 5 Hz | 2220 | 3.00 → 2.30 | 18.18 → 13.40 | 39.70 → 26.45 | 91.54 → 59.70 | 0 → 0 |
| Populated after suites, 1 Hz | 444 | 12.38 → 17.61 | 50.92 → 55.32 | 83.42 → 81.61 | 108.20 → 132.27 | 1 → 1 |
| Populated after suites, 2 Hz | 888 | 10.31 → 10.79 | 46.36 → 39.60 | 78.27 → 65.11 | 103.64 → 81.86 | 2 → 0 |

Across all 4,884 warm inputs in independent heaps the maximum moved from 130.24 to 132.27 ms. The new peak at 1 Hz, index 196, spent 56.96 ms in serialization, 9.75 ms in the write interval and 8.10 ms in replacement. The coincidence with the old control index does not reproduce the old operation. The basic 5 Hz check had zero breaches in 2,220 warm inputs per arm. The first populated block spanned the end of the Python suite. The second populated block ran after the two large regression suites ended. The machine still ran the task monitor and ordinary processes.

## 5. Startup and delivery under load

| Test | Earlier file | p50 | p95 | Peak | Through first return, peak | Aggregate MHz |
|---|---:|---:|---:|---:|---:|---:|
| [vflat](evidence265/vflat.json) | 11/24 | 259.23 → 255.29 | 752.45 → 959.40 | 983.99 → 973.89 | 1002.67 → 991.37 | 1099 |
| [vwide](evidence265/vwide.json) | 12/24 | 304.50 → 281.64 | 848.13 → 851.42 | 1052.57 → 970.10 | 1058.69 → 983.48 | 946 |
| [vflatMatch](evidence265/vflatMatch.json) | 9/24 | 1022.44 → 1045.31 | 1127.75 → 1167.17 | 1165.36 → 1197.40 | 1171.73 → 1211.51 | 451 |
| [vwideMatch](evidence265/vwideMatch.json) | 11/24 | 1101.89 → 1115.02 | 1239.45 → 1268.81 | 1245.51 → 1339.10 | 1254.91 → 1354.77 | 428 |
| [logFlat](evidence265/logFlat.json) | 15/24 | 217.85 → 214.64 | 507.92 → 233.47 | 560.74 → 256.71 | 566.97 → 258.77 | 1536 |
| [logWide](evidence265/logWide.json) | 14/24 | 231.93 → 222.86 | 644.80 → 407.13 | 839.39 → 453.67 | 843.85 → 456.32 | 1483 |
| [reverseFlat](evidence265/reverseFlat.json) | 13/24 | 225.24 → 227.75 | 581.69 → 587.45 | 638.49 → 612.07 | 643.93 → 616.99 | 1500 |
| [reverseWide](evidence265/reverseWide.json) | 14/24 | 285.52 → 256.15 | 805.92 → 776.99 | 934.06 → 800.24 | 939.91 → 805.19 | 1048 |

Each launch group contains 24 pairs. The Match groups use equal-length paths and overlapped regression work. Log groups use file stderr. Reverse groups run the revised build first. Preparation and selecting a Node executable precede the spawn clock. Host MHz is the median aggregate Windows frequency during each block. System-wide counters cannot prove a thermal fault or measure a specific core's clock during one file operation.

The first file arrived sooner in 99 of 192 pairs. Six groups had lower revised peaks, and both loaded Match peaks were higher. For the largest revised launch, the first marker arrived at 600.38 ms and setup took another 549.42 ms. It took 10.62 ms to reach the state handler and another 178.68 ms to the first file. Windows and Node setup explain most of this particular elapsed time. The launch and hot-path clocks are not interchangeable.

| Test | First max | Second max | Both max | Entry max | Held max | p95 | p99 | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 Hz, stage clocks | 155.88 → 185.05 | 72.10 → 43.77 | 227.98 → 219.89 | 72.31 → 76.88 | 72.31 → 82.13 | 70.15 → 76.88 | 155.88 → 185.05 | 155.88 → 185.05 |
| 4 Hz, external clocks | 23.87 → 22.49 | 17.47 → 13.29 | 34.51 → 34.99 | 8.92 → 13.57 | 9.73 → 38.70 | 8.93 → 18.32 | 18.54 → 46.27 | 23.87 → 74.22 |
| 5 Hz, direct | 22.90 → 26.76 | 13.01 → 7.01 | 35.91 → 33.78 | 8.40 → 7.09 | 26.98 → 7.76 | 8.29 → 6.23 | 19.43 → 10.45 | 28.67 → 26.76 |
| 4 Hz, CPU trace | 146.55 → 199.58 | 60.13 → 53.60 | 206.68 → 253.18 | 56.04 → 64.56 | 89.11 → 82.42 | 77.39 → 69.60 | 146.55 → 199.58 | 146.55 → 199.58 |

The 4 Hz experiments use private processes, 49 updates each. The phase and CPU traces include internal instrumentation. The exterior clock measures callback duration outside the handler. The two 5 Hz launch orders use the real 150-option worker over stdin at 211 states per run. First and second refer to handlers that placed snapshots. Both sums their durations. No market session was replayed.

At 5 Hz the time from the scheduled publication to handler start peaked at 30 → 27 ms, including publisher lateness. The peak handler time during a trade fell from 26.98 to 7.76 ms. The first handler got slower. At 4 Hz the largest external-clock callback rose to 74.22 ms at sequence 68, the sale. The maximum time from commit to handler completion rose from 24.73 to 78.67 ms. That run has an external clock only and cannot identify the particular slow function. On the instrumented stage run, the corresponding end-to-end maximum rose from 424.11 to 540.97 ms. The test reader saw all 784 generated 4 Hz states. Ordered delivery can coexist with visible delay.

## 6. Verification and boundaries

* [543 Python checks](evidence265/python.json) passed. The [74 JS suites](evidence265/verifiedJS.json) include the fault tests, order and fee behavior, depth history, startup, recovery and independent comparisons. Earlier references were reconstructed for tests whose assertions depend on older code. The [two final spot checks](evidence265/independent.json) repeat the writer fault and stalled-open tests.
* All 15,312 shared-heap pairs compared complete snapshot bytes on every input. The audit compares economic journal entries after removing only the method identifier, then separately checks the two method identifiers and cross-checks the prior Doc 264 hashes. Ordinary contract logic, all-in funding, stops, fees, book selection and subscriptions are unchanged. For six generated experimental accounts the fixture requires one purchase of 975 units and one sale per account.
* Single-worker tests add 5,104 inputs per arm, 4,884 warm. They compare ordered snapshot digests and the economic journals. Independent processes remove the other build from the measured heap. Other differences include compilation, input allocation and fixture file reads. Comparing them to shared-heap tests is not a controlled estimate of GC cost.
* The 1,628 paced publications are separate from those experiments. The checks cover the transport through handler completion, all eight observer books, close receipts and relevant health counters. They cannot establish a guarantee for future exchange ticks, browser rendering or real account outcomes.
* The local [prepared build](../apex/observer_prepare.py) was warmed using empty input. Build `c50efbfb` created 19 cache files. A read-only check confirmed cache selection, eager compilation and unchanged 96/16 MiB flags. No live launcher, broker, installation changes, OS power changes, historical replay, commit or push. The temporary activity panel used Below Normal priority and remained a possible source of contention. One agent stopped its own slow path lookup and reported it separately. All timing conditions are recorded at the job level.
* [Reconstruction patch](evidence265/restore-control.patch) · [Changed hashes](evidence265/source.json) · [42 worker sources](evidence265/sources.json) · [Workloads](evidence265/workloads.json) · [Timing distributions](evidence265/summary.json) · [Phase register](evidence265/all-phases.md) · [Individual breaches](evidence265/tails.json)

### Check the evidence without launching a benchmark

From the repository root, the following command reconstructs the frozen observer in a temporary folder, validates source and journal hashes and recomputes the audit from saved receipts. It does not launch the app or process recorded market data.

```powershell
py -3.13 -B research/audits/check265.py
```

The [verifier](../research/audits/check265.py) also checks both historical write incidents, the new file clocks and recorded coverage. The register flags timing differences for investigation. Live performance requires separate measurement.
