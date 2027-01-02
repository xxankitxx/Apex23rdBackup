# 258 · Why the observer still stalls and what changed

2 January 2027 IST · Follow-up to [Doc 257, section 7](257_DOC256_VERIFICATION_REPAIRS_AND_EVIDENCE_01JAN.md). All measurements below use generated inputs. No historical session, market subscription, live deployment or order was used.

**Verdict.** The observer does less duplicate work and kept every expected publication in the final generated checks. Large stalls remain reproducible. Peak latency and the 99th percentile did not improve in every workload. No change to all-in sizing, entry or exit criteria, quotes, strategy selection, fees, account routing, stops, capture frequency, OS settings or thread priority. The live engine and broker paths were left alone. There is no claim of a hard latency ceiling, complete exchange tick delivery or improved profits.

## 1. What the offending measurements actually mean

The gateway supplies a serialized *publication* to the Node observer. An engine tick, a gateway publication, a side-channel anchor line, a complete dashboard snapshot and a receipt are distinct events. Only the engine sees the original ticks. A 200 ms observer callback can fall behind a 5 Hz publisher. Whether data was actually lost requires checking sequences, rejected ages, queue health and recovery. A count of long callbacks alone cannot answer that.

* [Original timing at 1 Hz](evidence257/timing-1hz.json) has the 150-option, 114.24 ms maximum at generated input 82, sequence 166, 42 seconds after entry. Direct learning time at *any* warm input in that trial was at most 6.22 ms. At least 108 ms of the slow callback lay outside that step. The old trace cannot assign the rest to individual functions.
* [Original detail at 2 Hz](evidence257/profile-2hz.json) has a different 91.65 ms maximum on sequence 870, after exit. About 53 ms went into the snapshot including 45 ms for building and encoding, roughly 26 ms into calculation including 19.5 ms of scores and 2.03 ms in learning. An eight-option control with learning disabled hit 118.99 ms. Assigning all three events to the learner would be wrong.
* Full snapshot seconds, entry, sale, account changes and close do more work. A normal subsecond update can return early **after** calculating histories, scores and books. Across Doc 257's two multi-rate timing files and 2 Hz phase file, 22 of 24 warm maxima were on whole scheduled seconds. Increasing the event rate adds cheaper samples. Comparing overall p95 between rates can mislead.
* In a small generated flat example, 75,622 of about 94,000 serialized characters were candidate readings. Wide inputs must still scan every row for duplicated tokens, aliases and malformed contracts. The model considers up to 16 candidate rows and at most ten strike/side pairs in the active band can have verified quotes. A 150-row input is not 150 separate full calculations. Full account checks, order book updates, chart histories, repeated structures, disk writes and the atomic rename still matter.
* The old fixture is dated 23 December and lacks complete queue fields. It predates the 24 and 29 December switches. [The additional fixture](../tests/rich258.cjs) uses a generated 5 January clock, both sides of ATM, a 21-strike OI chain, 50 equity marks, orders, prints, a futures book and up to ten five-level ladders. It can produce a real sweep reading in the observer. Depth variations are deliberately small enough for the one-entry timing fixture. An early wider-amplitude version triggered another signal and failed its single-trade assumption. Separate ladder tests deliberately exercise much larger changes.

## 2. Ten reviews and resulting repairs

Ten distinct agent assignments ran in waves of at most three. I integrated their findings, ran the comparative trials and retained the failures as well as the successes.

| Review | Change or finding | Verification |
|---|---|---|
| 1. Candidate weighting | [insight-model.js](../apex/static/insight-model.js) weights rows in the original order. Compact shared sources reuse an object within a publication. A common missing anchor can be reused by reference. Valid strike anchors and queues stay individual. | [score258](../tests/score258.cjs) compares both ordered JSON and values for 128 frames, 1,506 readings including 1,309 compact readings and 21 held frames. With 16 distinct anchors the test allocates eight shared entries and no sparse row arrays, down from 40 entries and 40 arrays. |
| 2. Research marks | [learning254.js](../apex/static/learning254.js) avoids repeated full quote requests and copying the complete hero to evaluate a few Greek fields. The cache lasts one step. | [probes258](../tests/probes258.cjs) generated 2,827 publications and 1,757 equal receipt rows. Each 1,213-frame simultaneous-probe scenario reduced requests from 5,147 to 1,697. The adversarial case stayed at 1,582 each. These are call counts, not speed ratios. |
| 3. Writer integrity | [session_evidence.cjs](../apex/session_evidence.cjs) reuses short escaped literals and byte ranges for identical adjacent compact rows. Offsets clear after every pack. Exact native JSON verification on startup and every ten minutes, fallback, successful-rename acknowledgement, lock retries and final flush remain. | A fire-and-forget writer could publish an overwritten buffer or acknowledge an uncommitted snapshot. That approach was excluded. [snap241](../tests/snap241.cjs) and [parity258](../tests/parity258.cjs) cover byte parity and publication order. |
| 4. Capacity | An oversized snapshot is encoded once. A UTF-8 scanner finds top-level field spans, removes optional groups in the old order and compacts bytes in place. Mandatory overflow still fails. Ordinary envelopes do not run the scanner. | [limits258](../tests/limits258.cjs) has 276 comparisons, including 34 direct fits, 226 with optional omissions and 16 mandatory failures. Escapes, Unicode, exact boundaries, reused buffers and encoder faults are covered. This was a separate worst-case risk. The ordinary measured fixture fit. |
| 5. Flow | [insight-flows.js](../apex/static/insight-flows.js) avoids assembling irrelevant peer labels for a missing queue response. Real zero, missing input, opposite sign and futures-only readings retain their meanings. | [flow258](../tests/flow258.cjs) compared 704 full views across 22 cases including token conflicts, excluded contracts, stale data, reconnect and changed ATM. |
| 6. Account pricing | [accounts254.js](../apex/static/accounts254.js) shares matching validated venue results within the same immutable publication. Checks include cash, quantity, identity, signal time, lot and slice limits. Accounts keep independent fill ladders. | [cash258](../tests/cash258.cjs) compares 24 accounts over 1,188 suite steps at widths 8 and 150. For each width, requests fell 154 → 14 with identical terms, 154 → 28 with split terms, 55 → 25 with interruptions. Decisions and account state matched without the cache. |
| 7. Complete outputs | [parity258](../tests/parity258.cjs) compares the worker before and after at every generated publication, including held calls, held puts, duplicate identities, reversed rows and one deliberately missing sequence. | 381 inputs per build, 342 distinct snapshots at identical sequences and 535 rows in 39 ledgers. All snapshot bytes matched. Ledger comparisons check and normalize source hashes only. Both workers detected the one deliberately introduced gap. Eighteen held inputs were within an already sampled second. They are not 18 new snapshots. |
| 8. Processor behavior | Compared worker flags, timing boundaries, fixed arithmetic probes and earlier scheduling trials. Kept existing Node heap bounds and worker priority. | A fixed loop near the slowest development frame took about eight times the typical elapsed time. No attribution to heat, battery, antivirus or a specific Windows scheduler decision is justified. |
| 9. Safety review | A strike supplied as text can create the same concatenated key as a valid number. The new probe cache now checks exact strike, right and expiry as well as token, key, time and quantity. Missing contract fields preserve the old empty components. | The malformed lead and simultaneous numeric source are in [probes258](../tests/probes258.cjs). A code change also changes source fingerprints. Old incompatible plans stay withheld. No version gate was weakened. |
| 10. Independent measurement design | Separated full and subsecond frames, restored the complete 36-mark path check, added the dated depth case and a continuously advancing pipe clock. | The old tests used a synthetic clock and different timing boundaries. Comparisons here are between versions inside the same harness. |

### Additional corrections found while testing

In [insight-levels.js](../apex/static/insight-levels.js), the 50 charts share the worker's two session identifiers. Each chart keeps its own history, gap rules, first-match order, reaction times and strength. [insight-research.js](../apex/static/insight-research.js) checks whether the old and new ladder prices match index for index. It then compares those sizes directly. Changed ladders retain the old price-union logic and tie order. Even an unchanged price and size can represent absorption.

A first attempt incorrectly suppressed the old ladder average on an aligned book. A relative-size field became null instead of 1.736. The independent test failed on step 5. I restored the original average for every ladder. A separate test initially made zero defended stock levels, despite comparing 20,000 chart calls. It now forces approaches, touches and bounces and requires nonzero coverage. [The final comparison](evidence258/depthqa.json) checked 3,440 ladder rows, 12,739 pulse views including 1,900 absorption views, 20,000 chart calls and 3,970 chart results with levels. Repeated views are counted, not distinct exchange events.

The ordinary worker summary now separates pack construction from serialization and reports the learning step inside book time on the actual worst wide, entry and continuing calls. The two subdivisions must not be added to their parents. Measurements use existing peak records and the existing summary interval. No new timer, polling loop, price request, subscriber or engine callback was added.

## 3. Results on the corrected worker

### Paired callbacks on the same machine

[Matched test](../tests/matched258.cjs) · [original-style inputs](evidence258/matched-normal.json) · [populated depth](evidence258/matched-depth.json) · [concurrent CPU work](evidence258/matched-load.json).

Each pair gets the exact same generated packet. Two separate module sets and output directories share one Node process. The first worker alternates to limit bias from changing processor speed. Reading back the snapshots and comparing the receipts occurs outside the clocks. Shared garbage collection and any host interruptions remain sources of noise. Each scenario runs 232 logical seconds without real-time delays. The first ten logical seconds are in the files but excluded from the warm table. The 1/2/5 Hz labels describe input timestamps. The separate real-time pipe below checks delivery under actual pacing.

Each number is in milliseconds except the counts. Arrows go from the pre-edit worker to this build. A smaller value is faster. The 95th percentile is the time by which 95% of callbacks finished. The last column counts callbacks longer than 40 ms.

| Generated options and workload | Warm pairs | Median | p95 | p99 | Worst | Over 40 ms |
|---|---:|---:|---:|---:|---:|---:|
| 8 · 1 Hz | 222 | 13.09 → 12.44 | 37.08 → 35.26 | 83.29 → 69.82 | 89.75 → 80.47 | 7 → 9 |
| 8 · 5 Hz | 1,110 | 3.51 → 3.51 | 20.56 → 19.58 | 33.39 → 37.97 | 87.53 → 77.88 | 10 → 10 |
| 150 · 1 Hz | 222 | 12.73 → 13.02 | 30.47 → 31.29 | 69.05 → 47.68 | 73.69 → 66.04 | 6 → 4 |
| 150 · 2 Hz | 444 | 7.27 → 6.95 | 28.07 → 28.69 | 44.61 → 63.94 | 102.39 → 145.93 | 6 → 10 |
| 150 · 5 Hz | 1,110 | 4.82 → 4.49 | 24.83 → 23.93 | 55.88 → 46.25 | 186.17 → 213.81 | 22 → 14 |
| 150 · populated depth · 1 Hz | 222 | 17.99 → 17.38 | 58.14 → 54.16 | 132.84 → 148.86 | 153.54 → 155.71 | 26 → 30 |
| 150 · populated depth · 2 Hz | 444 | 14.21 → 13.71 | 70.49 → 63.11 | 140.47 → 133.67 | 459.67 → 289.93 | 57 → 52 |
| 150 · populated depth · 1 Hz during Python suite | 222 | 34.21 → 33.59 | 131.80 → 144.11 | 161.43 → 223.28 | 189.13 → 319.20 | 85 → 84 |

**Trade interval.** On the 150-option populated 1 Hz input, p95 while held fell from 44.83 to 44.35 and the held peak from 138.21 to 124.52. At 2 Hz, held p95 fell from 42.49 to 38.98 and the held peak from 132.56 to 108.57. Both largest 1 Hz callbacks occurred on the sale itself. In the concurrent run, held p95 rose from 72.44 to 109.38 and its maximum from 127.30 to 208.55. On the original 150-option 5 Hz input, held p95 fell from 19.96 to 19.36, yet its maximum rose from 50.60 to 121.17. The 213.81 ms overall outlier occurred at 17 seconds before the position was opened at 40 seconds. The 145.93 ms outlier at 2 Hz was the terminal frame.

**Scope of improvement.** Across all 3,996 warm pairs, including the competing workload, 2,228 individual calls were faster. Calls over 20 ms went from 746 to 713, over 40 ms from 219 to 213, over 100 ms from 48 to 53. This heterogeneous mix is a test summary. It gives no probability for tomorrow's market. It does not establish lower tail risk for the full system.

**What points to processor or scheduling stalls.** Each measured callback is bracketed by 16,000 identical integer multiply-and-add iterations. The probe is outside the measured callback and absent from production. As a diagnostic after looking at the results, I compared the slower of the surrounding probes to twice that build and workload's median pre-call probe. In the corrected worker 53 of 53 calls above 100 ms had a slow probe, versus 906 of 3,943 at or below 100 ms. The old worker had 44 of 48 and 891 of 3,948 respectively. This strong association does not explain every millisecond. Similar host effects can slow both a probe and the callback. The probe does not measure physical clock frequency, battery policy, temperature or the cause of a preemption. It cannot separate a garbage collection or an OS wait that overlaps one sample. The result is a reason to avoid attributing a different maximum to the last function edited.

**Correctness.** In eight matched workloads per build, 4,176 publications produced 1,860 distinct snapshot updates, 720 during the held intervals. All compared bytes matched at every step, including when the prior snapshot was expected to remain. Each of eight scenarios produced 29 evolution receipts, 232 total per build. Only the method identifier was excluded from these comparisons. The separate parity test derives each source identifier before normalizing it. Each test required eight active observer books, both additional study paths, an uninterrupted 36-mark grid and all six generated comparison accounts buying 975 units and selling once. This quantity is the all-in result for these fixture prices, capital and lot size. There is no hard-coded quantity in the trading logic.

### Real clocks and private pipes

[Pipe test](../tests/pipe258.cjs) · [corrected build first, then original](evidence258/pipe-reverse.json). Two separate Node processes received 211 generated states each at 5 Hz through actual stdin, 150 options, 50 stocks, a held position and sale. Private disk, standard Node heap limits and a constant offset to the wall clock keep age checks active through stalls. The parent honors backpressure, so this tests delivery into the observer. It cannot detect an upstream overwrite. The worker counts an anchor and a state separately in the log. The 422 lines for each process represent 211 market publications, not 422 distinct prices.

| Direct pipe, confirmed source | Original | Updated |
|---|---:|---:|
| States sent and accepted | 211 / 211 | 211 / 211 |
| Sequence gaps, rejected states, snapshot faults | 0 | 0 |
| First held / continuing peak ms | 60.45 / 72.48 | 18.87 / 122.27 |
| Largest callback ms | 460.12 at startup | 153.90 at close |
| States at least 20 / 40 / 200 ms | 14 / 4 / 1 | 34 / 15 / 0 |
| Maximum publisher lateness ms | 132 | 19 |

The corrected 153.90 ms terminal frame spent 102.70 ms in book work, which included about 3.09 ms in the learner. The continuing peak at sequence 232 spent 48 ms in the snapshot including around 20 ms building and encoding, 13 writing and 15 swapping. Different publisher delays and startup costs preclude assigning the change in maxima to code alone. A 460 ms first frame is still a valid baseline observation. A 122 ms held callback is still a concern. No result here guarantees every exchange tick will arrive.

### Native Windows channel and gateway reader

[Windows test](../research/audits/channel258.py) reuses the generated [Doc 241 private publisher](../research/audits/paced241.py). Both worker versions use the same current Python recorder, latest-state shared memory, native commit signal, below-normal Node process priority and an isolated call to the real gateway reader every 50 ms. No server starts. A callback timer excludes the separate anchors line. The generated state advances at 4 Hz, so the interval is 250 ms. These 49-state sequences include an entry and sale, with 20 held frames. The timing distribution differs from the five-Hz direct pipe and from the unpaced tests.

[First order](evidence258/channel.json) ran old, new, new, old. The old worker peaked at 382.68 and 177.12 ms. The new worker peaked at 165.33 and 321.79 ms. In the latter run, the entry at index 13 took 273.69 ms. The 321.79 ms high came **after the sale** at index 43. The worker's own log attributed about 316 ms to calculation, with 43.7 ms of GC overlap. That particular call did not even reach encoding. In contrast, the first old run spent about 286 ms of its 382 ms peak in the encoding interval on sale. The held peaks in this first set were higher on the new worker.

[Reverse order](evidence258/channel-reverse.json) ran new, old, old, new with no other test worker. This time the new held peaks were 28.62 and 42.55 ms. The old ones were 33.61 and 106.85 ms. One new run took 251.16 ms at startup. Pooling both orders gives a less flattering and more useful picture.

| All eight channel runs | Pre-edit | Updated |
|---|---:|---:|
| Worker states accepted / expected | 196 / 196 | 196 / 196 |
| Distinct commits observed by the simulated tab | 196 | 196 |
| All callbacks median / p95 / max ms | 6.62 / 75.16 / 382.68 | 6.53 / 103.12 / 321.79 |
| Held callbacks median / p95 / max ms | 4.40 / 37.20 / 106.85 | 5.24 / 42.55 / 273.69 |
| At least 20 ms / 40 ms / 250 ms | 37 / 15 / 1 | 29 / 16 / 3 |

Every trial checked eight account clocks, sequence order, pre-entry, signal, fill and sale evidence. All 392 commits were seen. The updated worker crossed one publication interval on three calls, compared with one on the old worker. This is a failed universal latency-improvement claim even though the overall maximum came down. Each test is short, and the shared-state reader may skip an intermediate commit in a longer stall. The raw-feed tests are separate. [The blocked-reader test](../tests/test_publication241.py) explicitly checks 1,536 ordered synthetic packets and zero recorder drops or packet errors even when only the latest publication is read.

### A real display error found under load

One of the offline browser checks failed on packet five. An executable 520-unit sweep should have displayed −₹463. The headline and tile retained −₹690 as a historical bid. The browser had sampled transit against one wall time, then dated the publication again after doing state and health work. Its estimated market time was about 3 ms behind the newer packet, so the valid quote looked like a future observation and the preview was withheld.

[app.js](../apex/static/app.js) now carries the time used to measure transit through the same state delivery, including reconnect and HTTP recovery. It bills the time spent inside the browser to the age of the state. It cannot extend an older publication's life. No relaxed future tolerance or new estimated price was introduced. The separate observer's trade logic is untouched.

[Controlled regression](../tests/clock258.cjs) reproduced exactly 1, 3, 17, 132 and 580 ms of clock error plus the zero-delay control in both simulated local and remote delivery. All 12 cases returned zero added clock error after correction. [Seven UI checks](evidence258/clockchecks.json) include repeated states, heartbeats, skew, recovery, market header and trade display. [Independent browser repeat](evidence258/browser.json) covered 40 changing bids at each of 8 and 150 options. Both the large after-fee figure and the tile were correct in the packet callback and on the next animation frame for all 80 updates, with no rollback. Partial depth, future depth, stale ladders, changed identity, blackout, exit and re-entry were exercised.

At 150 options the measured median, p95 and maximum from synthetic packet to headline DOM mutation were 1.5, 5.2 and 8.3 ms. The following animation frame took 23.0, 78.4 and 96.5 ms. At eight options those sets were 1.6, 4.0, 15.7 ms and 30.4, 76.0, 142.9 ms. These are browser callback and frame measurements. They exclude exchange delivery and cannot guarantee when a pixel becomes visible. The new client code takes effect when the browser loads the updated asset.

## 4. Development evidence and failed attempts

Earlier runs are preserved separately to avoid attributing a pre-correction result to the release candidate.

* [Doc 257 peak index audit and aggregate CPU samples](evidence258/profile.json) cover 40 old trials and a development CPU profile. The sampling run also includes fixture generation, startup and process overhead. Sample counts for printing, file opens, writes, renames, level calculations and garbage collection show these paths are active. They are not measured fractions of a particular slow callback.
* [First diagnostic](evidence258/first.json) has eight trials in one process, a ten-frame cutoff and limited synthetic depth. The updated prototype still hit 164.49 ms at 2 Hz. [Early depth test](evidence258/depth.json) reached 203.88 ms during entry. About 75.5 ms went into book work including 21.6 in the learning step. [Separate workers](evidence258/wide.json) and [reverse order](evidence258/reverse.json) retained all 24 subsequent trials and all 10,208 generated states. The 316.46 ms outlier at input 142 spent 123.6 ms in scores, 49.5 in history sampling and 45.3 in serialization. The two arithmetic probes were 328.6 and 325.0 microseconds. There was also time outside those components. The Windows thread CPU counter has coarse resolution.
* The [first pipe comparison](evidence258/pipe.json) looked promising at 221.55 → 78.34 ms continuing. It preceded the correction to relative size. The later pipe result above has the opposite direction for the continuing peak. Using only the first pair would overstate performance.
* [Early assertions](evidence258/verifyjs.json) caught the ladder and anchor-cache issues. [Second pass](evidence258/finaljs.json) left only the insufficient level fixture, subsequently covered in [the focused pass](evidence258/depthqa.json). [Consolidated successful checks](evidence258/verified.json) preserve the last run of each of 28 scripts, including command arguments, output and status. These are 28 scripts with multiple cases, not 28 full market sessions.
* A full Python run overlapped the two source corrections. It caught a changed fingerprint between the start and end of the sealed-plan test. This is the expected sensitivity to a method changing mid-check. Three optional browser tests also lacked their local runtime path. The stable-source suite was run again using the existing Playwright installation and Chrome. That stable run passed 403 tests including the seal test. One of the browser cases exposed the delivery-clock fault described above. All three browser cases passed on the corrected client in a focused rerun, followed by the independent 80-update test. There was no single 404-pass run after the client-only fix. Neither the fingerprint check nor the browser checks were disabled.

## 5. Reproduction without a replay

[Verification program](../research/audits/check258.py) · [source hashes](evidence258/source.json) · [control patch](evidence258/restore-control.patch) · [Python results](evidence258/python.json). The local pre-edit state, including earlier work outside Git, is the reference. Applying a patch to the live tree is unnecessary. Source hashes are SHA-256 after UTF-8 LF normalization. The checker reconstructs the old files in a fresh scratch folder, verifies all eight pre-edit identities and checks the saved results. Its default temporary directory is removed automatically. The explicit restore command below keeps a scratch copy for independent testing.

```powershell
py -3.13 -B research/audits/check258.py
$ref = Join-Path $env:TEMP ('observer-reference-' + [guid]::NewGuid().ToString('N'))
py -3.13 -B research/audits/check258.py --restore $ref
node tests/score258.cjs "$ref/apex/static"
node tests/flow258.cjs "$ref/apex/static/insight-flows.js"
node tests/cash258.cjs --control "$ref/apex/static/accounts254.js"
node tests/probes258.cjs --control "$ref/apex/static/learning254.js"
node tests/limits258.cjs
node tests/ladder258.cjs $ref
node tests/parity258.cjs $ref
node tests/clock258.cjs $ref
node --max-old-space-size=96 --max-semi-space-size=16 tests/matched258.cjs $ref audit-normal 150@1 8@1 150@2 8@5 150@5
node --max-old-space-size=96 --max-semi-space-size=16 tests/matched258.cjs $ref audit-depth 150@1r 150@2@1r
```

The timing arguments use width, logical Hz and an optional first-mover reversal. The trailing r selects populated depth. [latency258.cjs](../tests/latency258.cjs) is the separate fresh-process phase profiler. Its third workload field instead means the physical delay between packets in ms. Use different output stems for any new timing runs. The fixed-name pipe and Windows channel scripts write receipts under docs/evidence258. Run those in a disposable source copy to keep the original evidence intact.

## 6. Operational boundary

The observer runs separately from the engine. Even a correct observer can compete for laptop resources. The live state store exposes the latest completed value. A late reader can miss an intermediate publication even while the independent recorder retains every tick. The generated tests distinguish these cases. They do not include a broker connection, live tick reconciliation, an entire trading day, a battery-policy experiment or tests of profitability.

Changes to the signed scoring and learning modules change the score, study and evolution method identifiers. The [method check](../apex/static/learning254.js) still withholds incompatible plans. Previous evidence has not been rewritten to make it look current. Actual recommendations may therefore differ when the old plan is ineligible, despite equal simulated outputs under matched inputs. No worker was hot-reloaded. No Git push or account change was made.
