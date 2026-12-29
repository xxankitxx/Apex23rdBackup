# 241 · The 41.251 ms observer peak and the Windows publisher

30 December 2026 IST • Local changes after [Doc 240](240_TEN_OPTION_LATENCY_PROCESSOR_AND_LIVE_DELIVERY_30DEC.md) • Generated inputs and read-only diagnostics only

## Decision

The direct publication wake is the main improvement. It removes most of the wait for a dashboard tick or the 200 ms fallback poll, including with no dashboard open. A second implementation removed a lock handoff found in the first. I also cut repeated work in the live display projection, chart histories, open interest and snapshot encoding. I rejected a scheduling override after a controlled test. The work does **not** establish a hard upper bound, solve a possible hardware restriction or demonstrate live market losslessness.

One number cannot cover all four intervals here. **Publisher** measures work before the engine completes its public state write. **Send delay** measures scheduled availability to the Python recorder beginning to send. **Handler** covers the detached Node callback. **Raw feed** is a separate path. None of these tests timed a broker fill, an order decision or a browser paint. The send interval already includes production of the generated data. Do not add these percentiles.

## 1. What actually increased

I recalculated the original [first order](evidence240/alt1.json) and [reversed order](evidence240/alt2.json). The two maximums differ by 14.378 ms, or 53.50%. Each was selected from 2,784 accelerated held updates. Both were generated, complete journal seconds. Two independent processes alternated blocks of 24. Neither was an operating-system measurement of the live engine.

| Measured detail | Before Doc 240 | Doc 240 |
|---|---:|---:|
| Maximum including anchor, ms | 26.873 | 41.251 |
| Generated index / public sequence | 796 / 1594 | 716 / 1434 |
| Generated clock IST | 10:03:19 | 10:02:59 |
| Other three workers on the same code and input, ms | 4.973, 6.862, 7.249 | 4.086, 5.339, 3.729 |
| Corresponding other build in that pair, ms | 16.826 | 10.478 |
| Median of six lighter neighbours, ms | 5.858 | 5.162 |
| Ordinary median of those neighbourhoods, ms | 1.166 | 1.177 |
| Neighbourhood rank by slowness | 1 of 692 | 3 of 692 |
| State callback alone, ms | 26.6 | 40.6 |
| Parse / files / calculation / sampling / detail / snapshot, rounded ms | 1 / 1 / 8 / 4 / 2 / 12 | 1 / 1 / 12 / 6 / 4 / 18 |
| Within snapshot, encode / write / replace | 5 / 3 / 4 | 7 / 6 / 5 |

Neighbourhoods use three calls immediately either side of an interior whole second. Timings are rounded independently. The 716 update had [54,649 bytes and zero active depth events](evidence240/sections.json), before the expansion at 720. More calculation, research **and** disk work all contributed. The six neighbours at 716 were 5.137, 5.186, 8.468, 4.785, 5.015 and 5.259 ms. Delays outside the snapshot were real. Exact processor rate, GC overlap and file-level storage contention at that old instant were not recorded. It would be unsound to name a particular hardware fault or blame the breakout.

For a direct check at 716, four new alternating runs of the exact Doc 240 code took 12.000, 3.962, 3.237 and 5.244 ms. The revised code took 8.732, 3.985, 3.432 and 4.076 ms. The maximum in the new distribution moved to another instant again.

## 2. Processor evidence and attempted remedies

* The [host check](evidence241/hostcheck.json) measured 16 logical processors with two efficiency classes. The fresh Python and both Node checks were OS-managed for execution speed. The default Node child was normal priority, the production-style child below normal. The earlier accelerated comparisons use default priority. The paced and scheduling comparisons use the actual below-normal observer priority.
* [Windows power and event checks](evidence241/hostpolicy.json) showed High performance, 100% maximum states and no explicit MHz cap. On 29 December Windows logged four interruptions during the market session, approximately 1, 1, 21 and 67 seconds. The last restoration at 10:39:29 preceded the long 11:29 slowdown by almost 50 minutes. On the 28th there were no logged in-session transitions despite 317 minutes below 600 MHz in the [older measurements](evidence240/host.json). This weakens the unplugging explanation. Short losses of external power can fall between five-second samples.
* [Thermal inspection](evidence241/thermal.json) found an active cooling device with status OK. Four SMBIOS probe entries returned status Error and null readings. The thermal counter query failed. [Microsoft documents that CurrentReading is unpopulated](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-temperatureprobe). These entries cannot establish a specific CPU temperature, failing fan, adapter identification or thermal throttle.
* In the new [trace](evidence241/probe.json), 55 AC intervals covered 591–1,707 actual MHz on the Windows total counter, requested 1,700, limit 100%, flags 0 and package readings 8.46–9.56 W. These intervals span many callbacks and processor cores. No physical wattage cap can be inferred. The fixed integer test following each timed update used at least 1.5 times its process median for **23 of 25** calls over 20 ms versus 1,117 of 5,568 overall. Four of 25 overlapped observed collection. The probe can itself be interrupted. Across both held widths the updated full-second median was 4.924 ms when that probe took under 60 µs and 14.868 ms at 120 µs or more. This is descriptive, with 540 and 40 observations respectively. All timings, including the slowest, are retained.
* Index 720 can be independently expensive. In the 31.239 ms instrumented ten-row case the first premium assessment took 9.223 ms, scores 5.994 and journal activity 5.034. The other updated worker took 11.681 at that instant. The maximum instrumented ten-row call was 36.496 at 728, including 14.237 for scores. The 43.143 ms eight-row peak at 900 included 9.091 for scores, 7.122 for replacement and 6.367 for encoding. The following fixed calculation took 388.2 µs against a median 43.0. None of these three peaks had observed GC overlap.

During the broader Python and Node checks I independently reproduced the load-related symptom. [Four one-second samples](evidence241/regressionhost.json) on AC measured 570–771 MHz with 25–33% CPU busy and 8.65–9.12 W package power. [Five samples after those workers exited](evidence241/cooledhost.json) measured 3,285–3,771 MHz at 1–6% busy and 7.20–7.76 W, also on AC. This rules out a continuously fixed low clock during the investigation. It does not identify the hardware controller. The different busy levels and mix of cores make it invalid to treat the ratio as the slowdown of one specific thread.

### Rejected scheduling change

[Quality of Service](https://learn.microsoft.com/en-us/windows/win32/procthread/quality-of-service) can affect processor selection independently of priority. In [twelve generated child trials](evidence241/qos.json), the same revised source ran twice under each setting at each width. I applied the [Windows execution-speed request](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-setprocessinformation) only to private benchmark children. Their priority remained below normal. Running order was reversed. No setting survived their exit.

| Case | p95 ms, OS → explicit HighQoS | Peak ms | Calls above 20 ms |
|---|---:|---:|---:|
| 10 held | 10.181 → 8.998 | 31.002 → 28.668 | 3 → 6 |
| 150 held | 8.700 → 11.300 | 25.692 → 48.815 | 9 → 12 |
| 8 flat | 12.533 → 12.078 | 31.148 → 60.298 | 11 → 18 |

Forcing this policy would increase observed slow-call counts in every case. I left the live process priorities, scheduler, affinity, cooling safeguards and machine plan unchanged. Battery status was informational throughout.

## 3. What changed and why

[Production diff from the saved working tree](evidence241/delta.patch) • [Existing file hashes](evidence241/sources.json) • [New module hash](evidence241/added.json)

**Live delivery.** The live launcher path in [engine_main.py](../apex/engine_main.py) uses [LiveStateBlob](../apex/publication.py), a subclass of the original public state writer. It completes the same seqlock write first, checks for oversize and then signals a local Windows event. One event per state name. The engine never waits for an observer response. No queue, synchronous disk operation, additional worker, timer or per-tick signal. [Recorder](../apex/evidence_recorder.py) independently validates the shared-memory copy. The dashboard hint and 200 ms timeout still work. A failed API call cannot undo a state write. On unsupported platforms the dashboard and timeout remain. The signal carries no payload. [Windows event semantics](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-createeventw) allow coalescing. Multiple overwritten publications cannot be reconstructed by this mechanism.

Faster observation can expose a state to a shadow account that the slower consumer would have missed. This can change its real observation and paper fill timing. No paper rule has been changed to force the same outcome. The engine's 0.5 second public-state cadence, the separate fast price stream, account timing and all-in rules are unchanged.

**Second implementation.** The [first paced experiment](evidence241/preview.json) used the ordinary Python event call. [CPython 3.13 releases the interpreter lock around SetEvent](https://github.com/python/cpython/blob/3.13/Modules/_winapi.c#L1985-L1998). On 64-bit Windows the final publisher resolves that one nonwaiting function at startup through [PyDLL](https://docs.python.org/3.13/library/ctypes.html#ctypes.PyDLL), keeping the lock during the signal. Waiting in the separate gateway process still releases it. No long-running work or waits occur inside the signal. [Seven thousand two hundred private writes](evidence241/signal.json) checked identical bytes and wake results. Each test shape rotated all six calling orders, 1,200 samples per implementation. The contention case deliberately added another busy Python thread to the publishing process. This isolates a risk in the proposed change. The old Doc 240 build did not have that call, so it cannot explain the old 41.251 ms.

| Writer test | Original p95 / max ms | First wake p95 / max | Final p95 / max |
|---|---:|---:|---:|
| Ordinary | 0.0271 / 0.2331 | 0.0284 / 0.1622 | 0.0299 / 0.1484 |
| Rival thread | 0.1340 / 1.1875 | 15.4370 / 20.3322 | 0.1541 / 0.7852 |

The first wake had 148 contended calls at least 3 ms. Both other versions had zero. The final signal still has a measurable small cost. There was no waiting consumer in that component test. The paced measurements below include a consumer.

**Display CPU.** One OI column view per frame for both heroes and equity futures. Dashboard quantities and aggregate volumes keep exact nearest-even rounding. Non-integral finite binary64 numbers round to an exactly representable integer, converted back to float with the correct negative zero. The previous missing-data behavior is preserved. The option and equity views use the exact same flow readings. [The display test](../research/audits/display241.py) compiles the relevant projection loops from both sources. It runs the original writer and final writer including the signal against the same 50 equities plus each option width. It excludes the rest of the engine. Every one of [720 pairs](evidence241/display.json) produced identical public bytes and sequences. The first harness version incorrectly reset its expected sequence at each width. The writer persisted across widths. I corrected the assertion to check the cumulative sequence and reran all widths.

| Width + 50 equities | Median ms | p95 | p99 | Maximum |
|---|---:|---:|---:|---:|
| 8 | 0.750 → 0.686 | 1.261 → 1.168 | 1.653 → 1.751 | 3.898 → 4.905 |
| 10 | 0.653 → 0.605 | 0.898 → 0.884 | 1.043 → 1.355 | 1.189 → 1.514 |
| 150 | 4.660 → 4.269 | 6.093 → 5.629 | 6.932 → 6.621 | 8.926 → 6.927 |

**Scoring and snapshots.** [Levels](../apex/static/insight-levels.js) keep stock histories in their own map, expire ordered reactions and failures in place, preserve ties and sort only when the order changes. [Flows](../apex/static/insight-flows.js) reuse strike comparisons and historical window summaries for one fixed OI receipt. Age, validity, direction and trade-specific wording are still evaluated. The [paired input test](../tests/observer241.cjs) matched 9,387 chart outputs and 149 OI readings, including discontinuities. An unchanged receipt over 13 publications avoided 3,276 redundant strike lookups.

[The encoder](../apex/session_evidence.cjs) lets native JSON handle quiet ladders together and uses the shared-event path when events exist. No event has been filtered to meet a speed goal. [150 cases](../tests/snap241.cjs) cover transitions and changing facts. In one quiet held fixture, calls to stringify fell from 45 to 16 and in-memory buffer writes from 21 to 7. No journal append or atomic file replacement was removed.

## 4. Scheduled delivery including first hold and first sale

[Driver](../research/audits/paced241.py) • [All 20 final runs](evidence241/pace.json)

The test uses private, randomly named real shared memory, separate reader cursors, a producer thread, a simulated tab reading the actual gateway state function, and the actual below-normal Node child through stdin. The generator publishes at 4 Hz for 12 seconds, twice the nominal public state rate. The tab is omitted for the fifth case. No engine was started. The 137 KiB case includes inert fields and 22 previous trades. The driver checks all bytes against the committed generation, the sequence, account clocks, stage evidence and gap counters. The optional real market backup reader and minute log are not invoked. The same-process writer and reader share Python scheduling in this test. A separate test covers a writer in another process, including exit and restart.

Measurements are in ms, old → new. Forty held readings per build in each case, indices 13–32. Two runs per build in ABBA order. Wait includes producer jitter, JSON production and local send preparation. Handler excludes the preceding anchors line and transport.

| Case | Wait median | Wait p95 | Wait peak | Handler p95 | Handler peak |
|---|---:|---:|---:|---:|---:|
| 10 | 28.313 → 7.876 | 67.696 → 10.716 | 76.097 → 15.697 | 10.654 → 6.705 | 26.071 → 8.061 |
| 8 | 25.063 → 10.096 | 58.126 → 11.681 | 59.244 → 12.901 | 6.057 → 7.224 | 16.850 → 21.832 |
| 150 | 31.473 → 8.562 | 64.415 → 14.191 | 66.331 → 20.037 | 6.628 → 7.598 | 11.674 → 8.253 |
| 137 KiB | 30.576 → 12.333 | 62.443 → 16.578 | 79.040 → 21.796 | 7.941 → 8.566 | 11.502 → 11.692 |
| 10, no tab | 115.437 → 8.397 | 215.472 → 13.305 | 216.215 → 21.709 | 7.547 → 8.418 | **10.294 → 48.381** |

Across the four tab cases the held send p95 went **64.415 → 15.807 ms**, and the gap from writer return to send start went **52.342 → 0.185 ms** at p95. The paired handler p95 went 8.818 → 7.598. The worst first-held wait went 45.984 → 14.068, and first sale wait 67.488 → 25.782. Each transition maximum covers eight samples per build. Under this test the tab-case write-only p95 rose 3.161 → 4.106 ms. This includes serializing the large inert test payload. The separate projection exercise is the better measure of the optimized rows.

All 980 final states reached all eight accounts in order. The initial implementation also delivered 980. Neither comparison proves the absence of arbitrary long stalls. Specific exceptions include 16 ms in the files phase of eight-row sequence 50, a 36.123 ms large-message peak after exit including approximately 15 ms snapshot work and the 48.381 ms no-tab first-held callback at sequence 28. Its own summary attributes approximately 25 ms to calculation, 7 to sampling, 3 to detail and 13 to snapshot. The other no-tab first hold on that code took 7.367 ms. The slow callback is real even though observation started sooner.

A [targeted second check](evidence241/arrival.json) used a [separate hook](../research/audits/arrival241.py) doing the same integer work immediately before and after the callback. Four independent no-tab processes delivered 196 ordered states. Their first-held calls were 32.451, 9.572, 18.942 and 8.973 ms in old/new/new/old order. In the slower updated run the before/after control times were 66.2 and 48.8 µs compared with a 20.9 µs median preceding probe. That run also spent 43.083 ms on the immediately preceding flat state. This supports a slow interval around entry. It cannot reconstruct the uninstrumented 48.381 ms event or prove a specific hardware cause. No additional warm-up, suppressed first reading or delayed entry was introduced.

## 5. Handler peaks and regressions, including the wide case

Every worker uses its own real temporary journals. There are 1,201 generated updates and 301 checked snapshots per worker. The first 480 are warm-up. Held windows include indices 480–1175, the first sale is 1176, and all 721 warmed samples count when flat. Each row below compares four fresh workers on each build. All results use nearest rank. The first four rows compare independent processes. The last two switch every 24 generated updates. [First](evidence241/ten1.json) • [Reverse](evidence241/ten2.json) • [Alternating](evidence241/alt1.json) • [Reverse alternating](evidence241/alt2.json)

| Workload, ms | Median | p95 | p99 | Maximum | Above 20 ms |
|---|---:|---:|---:|---:|---:|
| 10 held | 1.395 → 1.430 | 7.307 → 8.638 | 12.823 → 14.213 | 43.608 → 39.940 | 9 → 8 |
| 8 held | 1.787 → 1.558 | 9.912 → 10.032 | 14.646 → 18.301 | 62.017 → 32.015 | 10 → 17 |
| 150 held | 1.911 → 1.898 | 7.936 → 9.077 | 13.943 → 15.502 | 29.899 → 29.510 | 8 → 8 |
| 8 flat | 1.511 → 1.903 | 9.580 → 12.152 | 16.374 → 18.660 | 36.543 → 35.318 | 14 → 23 |
| Alternating 10 held | 1.615 → 1.768 | 9.891 → 10.789 | 18.445 → 16.775 | **54.162 → 39.095** | **23 → 10** |
| Alternating 8 held | 1.561 → 1.520 | 9.371 → 9.349 | 15.761 → 17.610 | 53.836 → 47.309 | 13 → 14 |

Across these six comparisons the maximum went down every time, but **five p95 results increased**. Across all 17,304 warmed samples per build, including those after sale, the 95th percentile increased 8.996 → 10.172, p99 increased 15.825 → 16.985 and calls over 40 ms fell 8 → 2. A late 56.452 ms call at index 1200 was outside the ten-row held measurement. Rounded snapshot time was 24 ms, calculation 20. In the independent tests, first-sale maxima rose 9.727 → 10.848 at ten, 13.438 → 18.208 at eight and 8.523 → 17.700 at 150. In alternating tests they fell 41.147 → 10.736 and 22.340 → 20.426 at ten and eight. These results rule out claiming consistent improvement in the handler.

### Checking the result with a different comparison

In [the update-by-update test](evidence241/paired.json) both workers used the same below-normal priority as the detached production worker. A parent waited for completion and validation of each update before allowing the other child to run. The first mover reverses on successive whole seconds and the starting build is swapped for the second pair. This reduces exposure to different multi-second slow periods, though switching itself changes scheduling. Each build now has 1,392 held timings per width and 1,442 flat. These trials are separate from the table above.

| Input | p95 ms | p99 ms | Maximum ms | Above 20 ms |
|---|---:|---:|---:|---:|
| 10 held | 7.469 → 7.619 | 11.542 → 12.820 | 39.318 → 24.817 | 4 → 3 |
| 150 held | 9.035 → 9.038 | 16.808 → 16.949 | 29.387 → 35.415 | 6 → 6 |
| 8 flat | 11.026 → 11.296 | 18.932 → 18.929 | 38.143 → 31.424 | 13 → 11 |
| 8 held | 9.496 → 9.465 | 16.122 → 17.330 | 52.086 → 42.515 | 7 → 10 |

Both builds slowed at 1016 in the second wide pair, 25.541 vs 35.415. The per-process summaries kept larger early peaks, so they do not give exact stage times at 1016. The 150-row fixture has 150 option rows and eight populated depth ladders. It tests parsing and filtering a larger set, not 150 independent order books.

[Separate instrumented comparisons](evidence241/probe.json) showed ten held p95 7.636 → 7.690 and peak 29.415 → 36.496. Eight held p95 10.155 → 10.476 and peak 36.025 → 43.143. Measurements include instrumentation. The host, fixture generation, dependency on slower full seconds, scheduling and storage all contribute. The evidence cannot isolate a single cause for every maximum. A single successful rerun does not reverse an observed regression.

## 6. Integrity, limits and reproduction

* [344 Python tests](evidence241/pytest.txt), [36 Node suites](evidence241/node.txt) and [72 maximum-affordability cases](evidence241/boundary.txt) passed. The comparison with commit 6769ee83 checks the protected engine package, rules, prediction, table, feed, config syntax and launch defaults. Against the immediate starting tree, only publish changed among 111 Engine methods. The other changes in that Python file concern the display conversion helper and selecting and closing the writer in main.
* [Equivalence output](evidence241/equivalence.txt) includes earlier test names and hardcoded captions. For the new chart and snapshot comparisons the harness used the saved Doc 240 directory. The older live239 and held239 tests use the earlier reference they were written for. Timing samples embedded in the regression suites ran under concurrent load. For example, the 180-sample flat and held research tests had worse maxima, 10.638 → 24.043 and 15.422 → 27.860 ms, despite exact output parity and improved p95. They are not mixed with the sequential worker comparisons.
* [New tests](../tests/test_publication241.py) include closed handles, failed API calls, a separate restarted writer, independent names, torn/oversize safeguards, duplicate wakes and 18,010 floating-point comparisons including half steps and negative zero. [The earlier stall test](../tests/test_observer_wake240.py) and the new real-signal test each delivered 1,536 generated raw packets in order with no recorded drops or errors. In the latter the public slot was deliberately overwritten 512 times without a read. Only sequence 1024 was then available. This is a single latest-state consumer. It cannot guarantee every intermediate publication during a long interruption. Retaining every raw tick in a controlled fixture cannot guarantee an exchange session without missing ticks.
* The 56 main accelerated workers, 16 update-by-update workers and 12 scheduling workers used generated data only. The verifier checks against the archived Doc 240 inputs, complete snapshot hashes, account hashes, eight account clocks, gap counts and normalized journal digests. The driver validates the score source tag before normalizing only that field. These comparisons check output integrity for the exercised states. They are not a profitability test.
* No real market input, broker connection, live startup, historical replay, deployment, Git push, strategy edit, sizing change, time restriction, new resident task or change to another running application. No live sign-off. A cold start, a sustained processor restriction and a storage stall can still exceed the reported latencies. No thermal control or power safety mechanism was disabled.

### Reproducibility

[Saved evidence verifier](../research/audits/verify241.py) • [SHA-256 manifest](evidence241/SHA256SUMS) • [Host collector](../research/audits/hostcheck241.py) • [Power event query](../research/audits/hostpolicy241.ps1)

The first command verifies the existing evidence and reverses the isolated diff in a private temporary directory. It starts no market or test session. The others regenerate isolated comparisons on Windows x64, under Python 3.13 and the installed Node runtime. The comparison workers create temporary test files. The timing distributions will differ across runs. Paired process-cycle counters include fixture generation and checking. They are recorded separately from elapsed handler time. The display test is a partial publication benchmark. The event probes are local, never a trade replay.

~~~powershell
py -3.13 -B research/audits/verify241.py
$ref = Join-Path $env:TEMP ("generated241-" + [guid]::NewGuid())
py -3.13 -B research/audits/verify241.py --reference $ref
py -3.13 -B research/audits/observer241.py $ref "$ref/ten1.json" ten held wide flat
py -3.13 -B research/audits/observer241.py $ref "$ref/ten2.json" ten held wide flat --reverse
py -3.13 -B research/audits/observer241.py $ref "$ref/alt1.json" ten held --matched
py -3.13 -B research/audits/observer241.py $ref "$ref/alt2.json" ten held --matched --reverse
py -3.13 -B research/audits/observer241.py $ref "$ref/probe.json" ten held --trace --matched
py -3.13 -B research/audits/paired241.py $ref "$ref/paired.json"
py -3.13 -B research/audits/paced241.py $ref "$ref/pace.json"
py -3.13 -B research/audits/arrival241.py $ref "$ref/arrival.json"
py -3.13 -B research/audits/display241.py $ref "$ref/display.json"
py -3.13 -B research/audits/signal241.py "$ref/signal.json"
py -3.13 -B research/audits/qos241.py "$ref/qos.json" ten wide flat
py -3.13 -B research/audits/hostcheck241.py "$ref/hostcheck.json"
node tests/observer241.cjs "$ref/apex/static"
node tests/snap241.cjs $ref
py -3.13 -B research/audits/boundary229.py 6769ee83
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_gateway236.py tests/test_fast_quotes233.py tests/test_eight_observer233.py tests/test_ops169.py tests/test_recorder_24dec.py tests/test_mend_python_25dec.py tests/test171_ipc.py tests/test172_continuity.py tests/test172_feed.py tests/test_session_evidence_168.py tests/test_ideas185_account_integrity.py tests/test_opportunity234.py tests/test_premium232.py tests/test_sr_pair230.py tests/test_sr_level_books_29dec.py tests/test_install.py tests/test_snapshot237.py tests/test_live_price236.py tests/test_page_25dec.py tests/test_page188.py tests/test_ui_layout.py tests/test_live_card_25dec.py tests/test_observer_wake240.py tests/test174_host.py tests/test_laptop_24dec.py tests/test_host240.py tests/test_publication241.py tests/test175_publish.py tests/test176_wire.py tests/test176_state.py tests/test176_serialcheck.py tests/test176_display.py tests/test_readings_log_24dec.py tests/test174_gateway_shutdown.py
~~~

The size-matched case pads compact JSON to exactly 137 KiB. The earlier Python event-call design can also be exercised by adding `--preview` to the paced command. The host checks describe this machine at collection time. The two short additional host samples use the same counters as the trace with one-second intervals. The full report deliberately keeps failures of performance targets alongside passing correctness tests.
