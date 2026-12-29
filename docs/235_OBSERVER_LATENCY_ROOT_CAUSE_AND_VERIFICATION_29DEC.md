# 235 · Investigating the 250.630 ms observer pause

29 December 2026 IST · Windows · Node v24.22.1 · Local repair following Doc 234

## What the number means

The [saved Doc 234 measurements](evidence234/observer.json) time a pair of generated messages, an anchor and a dashboard publication, through the detached evidence observer. They include the synchronous calculation and disk work. They exclude the trading engine, exchange, feed callback, gateway pipe, UI and fixture generation. A pause here can delay diagnostics. The number alone cannot establish a lost exchange tick.

The two maxima came from different paths. In the 8-option runs the release's slowest repeat within a second took 119.627 ms, and its slowest whole-second update took 102.658 ms. Doc 234's maximum repeat was 113.424 ms. Its whole-second peak was 250.630 ms. In a second batch of that same updated build the overall maximum was 113.424 ms. Both batches had zero warmed projections. One opportunity was priced, but no fully warmed expansion forecast ran. The pre-234 release also reached 245.786 ms in a different, 150-option batch.

There is no stack, worker scheduling trace, allocation sample or phase breakdown for the original 250.630 ms event. The earlier rig used a frozen market clock inside the worker, with elapsed time measured externally. A definitive claim about that single historical event would be unsupported.

## What I could reproduce

The strongest reproducible explanation is memory collection delayed under CPU contention. Node creates short-lived objects when calculating scores, sampling events, encoding a snapshot, generating test input and verifying the previous output. A limit on old objects alone did not keep young collections small. Multiple runnable V8 tasks can also be competing for the same logical processor.

* The original Doc 234 worker was preserved before any repair. Its measured source digest is `12b3512b0902df6238b359da15bbd71f34b627e55341d675c21bc2c80edde1a3`, matching the earlier document's updated build. Each new paired trial uses this build as the reference. The older Git release is a separate cross-check.
* In the first unchanged 8-option trace, 15.852 ms of a 20.153 ms call coincided with garbage collection. Other examples landed inside scoring. In the final contention test, 630.044 ms of the worst 728.735 ms unchanged update coincided with collection. The repeatability across distinct phases argues against blaming a single formula. GC overlap includes time a thread might have waited to run. It is elapsed time and cannot measure CPU consumption.
* The stage probe instruments a private copy. It uses real monotonic time for durations and aligns Node GC events with the timed call. This separates scoring, premium work, accounts, forward analysis, journals, encoding, write and replace. Production has no GC event subscription. The burst harness itself creates allocation pressure, including snapshot validation between calls. It does not reproduce the exact laptop load from Doc 234.
* Seven young-space settings were tried with eight options, four with 150. A 1 MiB setting reduced the collection peak but cut 8-option throughput from 595.5 to 439.4 calls per second in that sweep. With 16 MiB the unchanged worker's largest GC overlap fell from 15.136 to 4.945 ms for eight options and from 17.540 to 3.546 ms for 150. Throughput for eight options was 566.2 calls per second in that trial.
* **The memory change and JS optimizations alone failed the single-CPU stress test.** When two benchmark processes competed for one logical CPU, 8-option crossings of 200 ms increased from 1 to 5 and the updated high reached 385.085 ms. 349.106 ms overlapped GC. This rejected configuration remains in [the first stress results](evidence235/cap_only_single_cpu.json).
* Pool changes, single-thread collection, disabling parallel scavenging, compiler changes and serial V8 were tested. Serial V8 produced 70.267 and 67.175 ms peaks in the two one-CPU explorations. In a concurrent unrestricted 8-option test its peak was 37.182 ms with p99 20.801 ms. It was inappropriate as a blanket setting. The new worker chooses serial V8 **only if its own allowance is one logical CPU** and the launch probe accepts the flag. High utilization on a multicore machine does not trigger serial mode. No process priority, system affinity, battery policy or machine-wide Node setting was changed.

## What changed in production code

1. [apex/evidence_recorder.py](../apex/evidence_recorder.py) keeps the 96 MiB old-space limit and adds a 16 MiB maximum per semi-space for this observer only. This is not a total memory quota. The existing startup probe checks the optional single-threaded flag and the CPU allowance. If the binary rejects the optional probe, the ordinary version check still runs. On the next startup it probes again.
2. [apex/session_evidence.cjs](../apex/session_evidence.cjs) avoids throwing exceptions for absent optional side files. Removing a file still invalidates the cache. Invalid or incomplete files are read again. It retains just the required breadth timestamps and weights date in delayed trade records instead of retaining the entire breadth packet through that reference.
3. The snapshot writer reuses identical OI and seller fact objects within one encoding, with no cache of mutable facts across publications. Finite numbers use their standard decimal representation. The reference writer still checks the output and remains the fallback. All writes, receipt ordering, atomic replacements, retry timers and journal rules remain synchronous or timed exactly where they were.
4. The existing worker summary, emitted every 15 minutes and on clean close, now retains the worst line's sequence and phase timings in milliseconds. Read the six values in order as parse, files, calculations, sample, row and snapshot. A dash means the phase was not reached. A completed snapshot also shows encode, write and swap durations. These times include waits. The summary does not assign a GC cause. It retains no market payload. The older rate-limited log for individual stalls over one second remains.
5. No change to execution, all-in sizing, fees, book selection, scores, opportunity logic, trade windows, quote subscriptions, feed, engine, pipe polling frequency or snapshot frequency. No change to the decision of any of the eight accounts was observed in paired checks. The working tree has earlier Doc 234 work. No deployment, push, broker session, historical replay or app restart was performed.

## Paired timing results

Each row pools 2,884 measured calls per build from four independent child processes per build. Durations are milliseconds, previous → updated. The same 1,201 generated publications went through each process. The first 480 were excluded only from the performance distribution. All 301 whole-second checkpoints and the on-disk journals were checked. The latest ladder variant uses the later date guards and five levels with order counts. The original input lacks order counts. All figures are nearest-rank statistics over the saved samples, rounded to 0.001 ms.

| Input and workload | Median | p95 | p99 | Maximum | Calls ≥200 ms |
|---|---:|---:|---:|---:|---:|
| 8, ordinary | 0.959 → 0.958 | 5.114 → 5.100 | 7.648 → 7.149 | 21.852 → 24.556 | 0 → 0 |
| 150, ordinary | 1.848 → 1.567 | 7.082 → 6.681 | 10.312 → 9.146 | 38.665 → 13.109 | 0 → 0 |
| 8, five-level ladder | 1.250 → 1.165 | 6.537 → 6.196 | 10.989 → 9.065 | 31.565 → 36.211 | 0 → 0 |
| 8, competing multicore | 1.944 → 1.848 | 10.681 → 10.051 | 19.231 → 14.939 | 46.740 → 31.469 | 0 → 0 |
| 150, competing multicore | 3.565 → 3.089 | 14.348 → 13.956 | 25.861 → 21.346 | 75.595 → 35.121 | 0 → 0 |
| 8, two workers on one CPU | 1.197 → 1.408 | 29.566 → 10.308 | 79.655 → 27.905 | 728.735 → 54.068 | 7 → 0 |
| 150, two workers on one CPU | 2.428 → 2.364 | 45.705 → 13.726 | 114.382 → 37.906 | 695.210 → 157.496 | 11 → 0 |

**Limitations and regressions.** The two ordinary 8-option maxima rose, including the later ladder case. The constrained 8-option median rose 0.211 ms. There were 18 crossings of the 200 ms polling interval before and zero after in the final one-CPU trials. The crossing count is a warning metric. A crossing does not by itself prove lost data. Normal peak resident memory for eight options went from 215.738 to 130.281 MiB in the test process including verification. None of these numbers is a maximum guarantee.

The ordinary comparisons ran in opposite orders without stage instrumentation. The competing batches included instrumentation. Each pair of competing lanes used opposite orders, overlapped in wall time and could finish at different times. Concurrent regression or installation checks and the operating system could also compete for resources. The single-CPU run is an engineered scheduling constraint, not an estimate of this laptop's normal workload. No timing in one row should be compared as a speedup against an unrelated row or against the old 250.630 ms peak.

For completeness I also ran the original shared-process comparison with the new multicore Node flags for **both** the earlier Git release and the repaired working tree. The [separate result](evidence235/original.json) shows an 8-option p99 of 6.674 → 7.506 ms and a high of 10.001 → 33.017 ms. This control predates Doc 234's seven additions. It is not evidence that the additions have zero overhead. The 150-option peaks were 12.694 → 12.050 ms. Both input and account checks passed.

## Price, account and continuity checks

* Across 56 accepted comparison batches, 67,256 generated publications reached the line handler. All 16,856 sampled checkpoints, eight account journals, intermediate whole-second snapshot bytes, final output files and control inputs matched by digest for the corresponding fixture. Account verification includes full-lot opening, closing and charges. The integrity checks still run during warmup. Intermediate event-only snapshots within the same second are tested separately by the 233 eight-account suite. The comparison digests do not cover every possible market condition.
* The real stdin test used a temporary folder, test clocks, the installed command builder and the Windows priority class used in production. **244/244** publications arrived in four 5 Hz direct-send tests. In the deliberate no-wait launch, the first 150-option pipe send blocked for 399.555 ms on multicore and 409.910 ms on a single CPU. This measures cold process startup and pipe backpressure. The test queues every scheduled send and cannot establish that a latest-only publisher would have kept all of them.
* In a separate test, the real polling loop read a generated latest-only source at the production 200 ms poll interval. Its publisher advanced every 250 ms. It could only see the latest publication, with no catch-up from old samples. **196/196** arrived in the four 12-second trials. The first sends took 0.218 and 0.412 ms on multicore, 76.979 and 107.576 ms when constrained. The maximum following send across all four was 1.135 ms. Peak worker durations of 77, 163, 67 and 120 ms all came on sequence 2, the first market publication. No cold-start waiting time was removed from the normal gateway. Each trial checked all eight books plus before, signal, fill and sale records. The generated source substitutes for shared memory and the unrelated minute-log consumer is disconnected. A slow restart in a real session can still miss a publication.
* The feed test delivered and drained **1,536 synthetic packets** in order with zero recorder drops and zero packet errors. The separate queue-overflow and interrupted-publication tests deliberately create losses to verify they are counted. Engine tick delivery and dashboard publication continuity are different checks. No exchange connection was used. Real-session performance and absence of missed market ticks cannot be certified here.
* The Python regression selection passed 212 tests and the additional feed file passed three tests. Five new Node checks exercise phase attribution, same-second handling, JSON fidelity, side-file disappearance and recovery, and timestamps on delayed trade vectors. Additional Node checks covered file-lock replacement, session recovery, held prices, all eight accounts, full-size depth, forward exits and signal history. The generated offline price test passed 120 frames. The first Playwright invocation lacked the module path and was rerun with the installed module and Chrome path. The first later-date harness assumed the older filename and was corrected to read the fixture's actual date before inclusion.
* The offline installed launcher check passed. The release guard reported protected sources unchanged and 72 full-lot maximum-affordability boundaries passed. This work did not run market preflight or check credentials against any service.

## Evidence and reproduction

[Aggregate results and source digests](evidence235/summary.json) · [ordinary samples](evidence235/ordinary.json) · [multicore contention](evidence235/competing.json) · [one-CPU contention](evidence235/single_cpu.json) · [earlier unsuccessful settings](evidence235/cap_only_single_cpu.json) · [exploratory traces](evidence235/exploration.json) · [pipe receipts](evidence235/pipe.json).

The [receipt checker](../research/audits/observer_verify235.py) uses the [worker diff](evidence235/worker.patch) in a private temporary directory to reconstruct the original Doc 234 Node sources without touching the working copy. It checks byte hashes at this working tree, including local line endings. Subsequent source edits or a checkout with different line endings will require distinguishing those changes from the archived results. The traces include the slowest 12 measured events per instrumented trial. In the raw phase records the index `i` is zero-based. `max_gc_overlap_ms` is elapsed overlap with the entire publication. The heap readings are MiB. No market tape is required.

```powershell
py -3.13 -B research/audits/observer_verify235.py
py -3.13 -B research/audits/boundary229.py 6769ee83
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_eight_observer233.py tests/test_ops169.py tests/test_recorder_24dec.py tests/test_mend_python_25dec.py tests/test171_ipc.py tests/test172_continuity.py tests/test_session_evidence_168.py tests/test_ideas185_account_integrity.py tests/test_fast_quotes233.py tests/test_opportunity234.py tests/test_premium232.py tests/test_sr_pair230.py tests/test_sr_level_books_29dec.py tests/test_install.py
py -3.13 -B -m pytest -p no:cacheprovider -q tests/test172_feed.py
node tests/observer235.cjs
node tests/observer187.cjs
node tests/observer_24dec.cjs
node tests/evidence194_25dec.cjs
node tests/eight_observer233.cjs
node tests/forward_lab233.cjs
node tests/sr_level_observer_29dec.cjs
node tests/discovery234.cjs
node tests/execution234.cjs
node tests/forward234.cjs
# Requires NODE_PATH for Playwright and UI_CHROME for the local browser.
node tests/price_frames233.cjs
.\.venv\Scripts\python.exe -B run_apex.py check
```

Optional new generated measurements use separate outputs. Run only one ordinary batch at a time. For paired contention, run the two opposite lanes concurrently in separate terminals with distinct output paths. The `--cpu` option needs psutil and a valid logical CPU index. It applies only to that benchmark process and its descendants. The original shared-process script uses the old Git release as control and the same memory flags for both versions.

```powershell
$prior = Join-Path $env:TEMP ('observer235-' + [guid]::NewGuid().ToString('N'))
py -3.13 -B research/audits/observer_verify235.py --prior-copy $prior
py -3.13 -B research/audits/observer_pairs235.py $prior "$prior/ordinary.json" --ladder
py -3.13 -B research/audits/observer_pairs235.py $prior "$prior/reverse.json" --ladder --lane 1
# Use the same $prior in both terminals. Omit --cpu 3 on both for unrestricted scheduling.
py -3.13 -B research/audits/observer_pairs235.py $prior "$prior/lane0.json" --lane 0 --cpu 3 --trace
py -3.13 -B research/audits/observer_pairs235.py $prior "$prior/lane1.json" --lane 1 --cpu 3 --trace
py -3.13 -B research/audits/observer_pipe235.py
py -3.13 -B research/audits/observer_pipe235.py --poll
node --max-old-space-size=96 --max-semi-space-size=16 research/audits/observer_compare234.cjs
```

The working tree contains the local repair. New launch settings take effect the next time the normal gateway starts its observer. Nothing was restarted to apply them.
