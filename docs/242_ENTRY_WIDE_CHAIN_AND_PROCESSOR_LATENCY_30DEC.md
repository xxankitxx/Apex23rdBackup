# 242 · First entry, 150-option stalls and processor load

30 December 2026 IST · Changes since [Doc 241](241_WINDOWS_PROCESSOR_AND_OBSERVER_LATENCY_30DEC.md) · Generated publications only

## Decision

The revised code removes redundant work and preserves the checked outputs. In the primary 4 Hz comparison, the highest first-held callback fell from **20.575 to 14.969 ms**. The remaining machine slowdown and tail latency are unresolved. Stress tests still produced individual regressions, including a cold 119.767 ms result. A fixed CPU workload slowed by more than 2× without ApexOptions. No change to trading logic or scheduling was justified by those results.

## What happened at the two original peaks

[Paired timings](evidence241/paired.json) and [publisher receipts](evidence241/pace.json) measure different intervals. Neither is the feed handler or the time to send an order.

* **29.387 → 35.415 ms** was a comparison of maxima at *different* complete journal seconds. Each maximum was chosen from 1,392 held callbacks per build, including anchors. Doc 240 peaked at index 1124. Doc 241 peaked at 1016. The increase was 6.028 ms, or 20.51%. At 1016, the first pair took 5.143 and 4.915 ms. The reverse pair took 25.541 and 35.415. On the slower pair the six adjacent lighter calls had medians of 4.520 and 4.559 ms, compared with 1.685 and 1.664 for the typical neighbourhood on those workers. Both neighbourhoods ranked fifth slowest out of 173 whole seconds. This supports a common slowdown. It leaves 9.874 ms between versions on that second unexplained. An earlier larger peak displaced the exact phase breakdown. The fixture contains 150 option rows and eight populated depth ladders.
* **48.3808 ms** was the first held Node callback in a paced ten-row run without a tab. It was sequence 28, 3.25 seconds into generated data. Sending began 0.2302 ms after the writer returned. The callback spent about 25 ms on calculation, 7 on sampling, 3 on the detail row and 13 on snapshot work. The other Doc 241 run took 7.3674 ms at the identical entry. The evidence rules out the publisher polling interval as the explanation for the callback itself. It cannot establish which subroutine, OS interruption or clock rate accounted for every millisecond.

## What changed in the application

1. [Observer](../apex/session_evidence.cjs). A before-signal vector and at-signal vector can share work only when both resolve to the exact same unpaused immutable frame and same candidate. The age, receipt and eligibility tests remain separate. A late receipt cannot retroactively qualify as a before-signal observation. The earlier .2 s receipt-offset study ordinarily takes two different frames, so this saving does not explain its change in elapsed time. A guarded decimal path avoids conversion through strings for simple numeric fields. Near ties and large non-integer magnitudes still use the previous conversion. [40,750 checks](../tests/observer242.cjs) cover ties, signed zero, large values and unavailable data.
2. [Position model](../apex/static/insight-model.js). Share one verified fill identity inside the current publication across journal pinning, stage capture and detached review. Check token conflicts during the contract scan. Keep all rejection, stale, off-band and mismatch rules. Build the same independent arrays with one visit to each factor. [Differential test](../tests/held242.cjs) compares browser and observer, three widths, 138 ordered publications. In the measured first held case, four identity serializations became one, three validation calls became one and the extra uniqueness scan disappeared.
3. [Flow model](../apex/static/insight-flows.js) and [research](../apex/static/insight-research.js). Every input row still enters validation. Only after late aliases and duplicates have been considered is there a compact traversal of the valid entries. The raw rejection map remains available. This removes three additional traversals of a wide map, 450 row visits in the instrumented fixture. The option target calculation hoists constants outside the 15-step search, with the same delta saturation and arithmetic order. A measured target search used 5 quote property reads instead of 221. [Tests](../tests/wide242.cjs) compared 1,024 readings across 128 generated publications and 12,000 Greek projections and required-move calculations.
4. [Browser](../apex/static/app.js). The price write stays synchronous. Multiple moves within a display frame now request one cosmetic flash using the final move, with expiry measured from that move. Reduced motion avoids re-drawing a stable triangle. State, spot changes and expiry, staleness, dimensions, pixel ratio, font load and context restoration invalidate the drawing. [Generated UI tests](../tests/test242_decoration.cjs) wrote 100 prices immediately and queued one flash. Thirty identical reduced-motion frames painted once. Normal drawing still runs. The [optional canvas comparison](../tests/test174_ui.cjs) used to require 120 scheduled frames despite six off-screen cases. It now checks the schedule of every input and expects 114 on both versions. The original and revised runs agreed across 130,409 drawing operations. Browser work cannot explain a headless callback.
5. The ordinary observer work summary separately preserves peaks for first held, continuing position and 100+ option rows. It now includes timings for scoring, S/R plus paper processing, and entry/held recording, alongside the original six phases and encode/write/swap. These categories can overlap. The first held after an observer restart may be an existing trade. Logging is aggregate, contains no quote contents and uses the existing summary interval. No per-tick logging, engine timer, synchronous feed callback or new process has been installed.

## Processor investigation

* The [CPU-only control](evidence242/load.json) used seven six-second blocks of 0, 1, 2, 0, 2, 1, 0 in-memory compute threads in a private below-normal process. Each second included twelve identical one-MiB checksums. No trading algorithm, Node worker or market source ran in this control. Results use ordinary medians.

| Private load threads | Total Windows MHz | Busy % | Package W | Fixed calculation ms |
|---:|---:|---:|---:|---:|
| 0 | 3,271 | 4.925 | 7.752 | 5.170 |
| 1 | 1,919 | 9.415 | 8.414 | 8.658 |
| 2 | 1,442 | 17.357 | 9.192 | 11.075 |

* Throughput fell even for unrelated fixed work. Both two-thread blocks exhibited the fall. The final unloaded block recovered to 3,158–3,732 MHz except for one 2,617 MHz reading. These are aggregate readings across cores. A particular call may be descheduled or run on another core. Concurrent memory traffic, scheduling and the power controller can all affect the probe.
* Across 169 intervals during the per-publication pairs, the Windows reading ranged 435–1,780 MHz with a 712 MHz median, 1,700 MHz requested, 100% limit and flags 0. Median busy was 26.45% and package power 9.01 W. [Separate samples](evidence242/domain242.json) found no sustained DPC or interrupt surge. [AC processor settings](evidence242/power242.json) already permitted 100%, with no explicit maximum MHz. These readings do not establish a 9 W firmware limit or a failed cooling system.
* On this host the Dell BIOS attribute classes were discoverable, but enumeration of their values was denied. There was no elevated operation. [Dell documents adapter identification as one possible cause of reduced CPU speed](https://www.dell.com/support/kbdoc/en-yt/000125337/identify-ac-adapter-damage-on-dell-systems). Adapter recognition, the actual configured platform power limit and package temperature during a stall remain unverified. No firmware, power plan, thermal protection, service, system priority, battery policy or other application was changed.
* [Core placement experiment](evidence242/placement.json). [Windows CPU sets](https://learn.microsoft.com/en-us/windows/win32/procthread/cpu-sets) were [assigned](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-setprocessdefaultcpusets) only to generated test children. The first wide run peaked at 37.743 ms under automatic placement, 46.747 with the performance class and 37.495 with the efficient class. The reverse run gave 22.203, 19.538 and 44.812 respectively. Both ten-option performance-class peaks were worse than automatic. I rejected an override.
* [Eager compilation trial](evidence242/eager.json). On the revised source, compiling everything up front increased median first entry from 21.465 to 23.036 ms and median launch-to-exit from 569 to 752 ms across 24 starts per condition. Calls over 20 ms rose from 13 to 14. I kept normal compilation.

## Real delivery cadence with private inputs

[20 trials](evidence242/pace.json), each in a new process and private shared memory. An A/B/B/A order per condition. The same Windows commit event, below-normal observer and 4 Hz generated schedule on both sides. Every trial includes 49 states, one trade, 20 held states and a sale. Each held distribution below contains 40 states per build. Columns show Doc 241 → current in milliseconds. Times are from the Node input callback. The independent sender measures scheduled availability to send. Neither interval includes a browser paint. No real exchange session or recorded data was used.

| Condition | First held, Doc 241 | First held, current | Held p95 | Held max |
|---|---:|---:|---:|---:|
| 10, no tab | 7.731, 9.087 | 7.497, 11.230 | 9.955 → 8.131 | 11.546 → 12.989 |
| 150 | 10.439, 13.036 | 8.094, 8.233 | 10.439 → 11.085 | 30.926 → 16.312 |
| 10 | 8.321, 9.936 | 7.268, 6.088 | 7.643 → 7.268 | 9.936 → 11.655 |
| 8 | 7.724, 6.515 | 14.969, 12.558 | 7.724 → 7.849 | 10.309 → 14.969 |
| 8 padded to 137 KiB | 20.575, 14.183 | 14.095, 7.755 | 7.291 → 7.251 | 20.575 → 14.095 |

Over the 200 held states per version, p95 fell **9.862 → 8.514** and the maximum **30.926 → 16.312**. The lower median rose 1.615 → 1.684. The sender's held p95 was 16.277 → 14.204. Writer p95 was 3.556 → 3.186 but maximum rose 8.917 → 11.249. Across ten first-held calls per build, the conventional median was 9.511 → 8.163 and max 20.575 → 14.969. On the actual sale callbacks the maximum was 19.443 → 7.801. Startup peaked at 79.289 → 83.183. These are small independent samples, affected by scheduling and clock rate. The old 48.381 cannot be used as a controlled baseline for the new maximum.

**Exceptions.** Two revised callbacks after startup exceeded 20 ms. The first was 22.661 at no-tab sequence 10 while still flat, with 1.7 ms observed collection overlap. The second was 46.322 at sequence 74, three states after the sale in the padded case. Approximate parse/files/calc/sample/detail/snapshot was 6/1/13/8/2/16, of which encoding/writing/replacement took 9/4/3. The next call was 15.551. The surrounding host samples included an 880 MHz reading. They cannot establish the exact rate inside that callback. Four corresponding baseline calls after startup exceeded 20 ms.

**Reverse-order check.** [Eight further processes](evidence242/arrival.json) put a fixed calculation just outside both sides of the timer. First entries on the eight-row case took 6.459, 7.205, 6.029, 6.172 in new/old/old/new order. The earlier eight-option slowdown did not consistently reproduce. With ten rows and no tab they took 6.681, 8.620, 23.140, 5.667 in the same order. The 23.140 ms baseline entry had 55.1 and 80.0 µs control readings, against a 20.5 µs median pre-call control. All 1,372 generated states across both paced experiments arrived in order and all eight account clocks were verified at the end of each run. This is a latest-state transport and prolonged interruption can overwrite an intermediate public state.

## Stress tests and evidence against a general speedup

[Per-update pairs](evidence242/paired.json) and [flat pairs](evidence242/flat.json) alternate two private workers, swapping first mover and reversing process order. Each held width has 1,392 calls per build. Flat has 1,442. These include the separate anchor and disk work. During the first flat run, Windows denied replacement of an activity-panel status file. The six completed held pairs were preserved. Both flat orders were run again after adding retry for dashboard progress writes. No incomplete pair enters the table. Percentiles use nearest rank.

| Case | p50 | p95 | p99 | Peak | Count over 20 ms |
|---|---:|---:|---:|---:|---:|
| 150 held | 3.159 → 3.065 | 13.768 → 14.386 | 22.104 → 23.778 | 44.419 → 43.720 | 20 → 25 |
| 10 held | 2.668 → 2.721 | 14.395 → 14.758 | 25.097 → 24.102 | 51.343 → 42.277 | 21 → 26 |
| 8 held | 3.146 → 3.178 | 17.531 → 17.480 | 25.548 → 28.685 | 45.986 → 37.477 | 46 → 39 |
| 8 flat | 3.381 → 3.345 | 19.910 → 20.006 | 36.427 → 42.558 | 51.851 → 56.149 | 72 → 73 |

At the original 150-option index 1016, Doc 241 now took 4.929 and 6.636. The updated calls took 5.465 and 6.758. Pooled held calls over 20 ms rose from 87 to 90. Process CPU time over the held intervals, including fixture generation and checking, fell 42.500 → 40.844 seconds. Aggregate process cycles rose slightly, 87.784 → 87.943 billion. These comparisons do not establish a consistent latency reduction under stress.

[Fresh-process study](evidence242/entry.json) used 14 generated publications in rapid succession, .2 s simulated receipt age, private journals and extra timing markers. The median of 24 entries per version worsened from 16.325 to 18.141, maximum 103.449 to 119.767. The worst revised eight-row entry included 19.907 scoring, 25.261 recording, 21.174 sampling, 17.077 encoding and 15.188 writing plus replacement. This test repeatedly starts a cold worker and delivers its first 3.25 s of inputs without the 250 ms gaps. This is an adverse case and is retained.

[Instrumented diagnostic](evidence242/probe.json) alternates blocks of 24. It runs a fixed amount of integer work after each timer. Of 8,352 held observations, 1,697 had a control time at least 1.5 times their own process median. **All 27 callbacks above 20 ms** were in that group. Five overlapped observed garbage collection. This is a correlation. The probe itself can also be descheduled. Maxima were 24.041 → 40.626 on 150, 25.237 → 30.230 on ten and 21.937 → 23.495 on eight. At the revised wide peak, index 724, scoring took 12.100 ms, sampling 6.322, encoding 8.543, file write 3.405 and replacement 2.128. The control took 107.8 µs versus 40.5 µs typical, with no observed collection. The ten-row maximum spent 17.106 ms in writing alone. I preserved synchronous journal ordering, complete snapshots and atomic replacement. Moving these operations outside the timer or delaying them until after the next state would hide a cost or weaken recovery guarantees.


### Final isolation pass

After the specialists finished and all other test workers exited, I changed the order of the cases to 8, 10 and 150 and [repeated both process orders](evidence242/quiet.json). I launched no other measurements during these pairs. The activity tab remained open. Median Windows busy was 16.13% and the aggregate frequency reading 1,357 MHz. This was a different load interval, without control over the rest of the OS.

| Width | Held p95 | Held p99 | Held peak | Over 20 ms |
|---|---:|---:|---:|---:|
| 8 | 6.485 → 6.524 | 11.372 → 10.969 | 15.473 → 16.368 | 0 → 0 |
| 10 | 6.958 → 7.010 | 12.212 → 12.009 | 35.697 → 24.708 | 2 → 4 |
| 150 | 8.146 → 8.197 | 15.489 → 15.829 | 34.578 → 33.073 | 7 → 4 |

At 1016, the final two pairs took 5.064 → 4.441 and 5.787 → 5.257 ms. Across the final pass there were 9 → 8 calls over 20 ms. Looking at **both** sets of paired held tests together, the count was 96 → 98 out of 8,352 per version. Pooled p95 fell 11.661 → 11.529, p99 rose 20.824 → 21.034 and maximum fell 51.343 → 43.720. I would not use the smallest of several maxima as a new guaranteed target.

## Integrity, scope and reproduction

* [344 Python tests](evidence242/pytest.txt), [43 Node suites](evidence242/node.txt), [direct comparisons](evidence242/equivalence.txt), [focused decimal and trigger tests](evidence242/trigger.txt), [72 affordability boundaries](evidence242/boundary.txt). The dedicated receipt test checks .0009 and .002 second delays either side of the .001 allowance, and zero and .15. Both stage records must survive with prices from the correct publication. The last receipt-deadline check was added and rerun separately after the main suite.
* The [actual Windows signal fixture](../tests/test_publication241.py) and [older blocked consumer fixture](../tests/test_observer_wake240.py) each retained 1,536 generated raw packets in order. One deliberately left the public slot unread for 512 writes. A latest-state slot cannot recover those intermediate versions. The trading feed and the detached snapshots have separate delivery guarantees. These results do not establish zero drops in a future live session.
* The [isolated changes](evidence242/delta.patch) start at the local Doc 241 files. There were earlier changes in the working tree. [Changed-source hashes](evidence242/sources.json) and [unchanged launcher, engine, publisher and observer transport hashes](evidence242/unchanged.json) identify this comparison. There was no change to the engine's trading policy, account allocation, champion routing, trading times, feed or all-in sizing. No historical replay, broker connection, app start, Git push or live deployment. No claim about profit.
* Each completed 1,201-publication worker checks 301 checkpoints, eight account clocks, gap counters and the same generated inputs as the saved Doc 241 worker. The verifier checks the reference source digest, raw baseline proof and the input, account, snapshot and normalized file digests of both builds. Only the source tag is normalized in the day journal after validating it. Timing probes and test fixtures use private directories. Per-process placement and scheduling experiments do not persist.

[Verifier](../research/audits/verify242.py) · [Checksums](evidence242/SHA256SUMS) · [Paired and paced driver](../research/audits/compare242.py) · [Fresh entry driver](../research/audits/entry242.py) · [Probe around entry](../research/audits/arrival242.py) · [CPU-only test](../research/audits/load242.py) · [Placement test](../research/audits/placement242.py)

Run the first command to validate the saved evidence without launching any workers or accessing market data. The optional commands generate new measurements on Windows with Python 3.13 and Node. The reconstructed directory must be new. Latencies will vary. The status-file retry in the new driver is outside the callback timers. The placement driver expects this machine's two processor classes.

~~~powershell
py -3.13 -B research/audits/verify242.py
$ref = Join-Path $env:TEMP ("generated242-" + [guid]::NewGuid())
py -3.13 -B research/audits/verify242.py --reference $ref
py -3.13 -B research/audits/compare242.py paired $ref "$ref/paired.json" wide ten held
py -3.13 -B research/audits/compare242.py paired $ref "$ref/flat.json" flat
py -3.13 -B research/audits/compare242.py paired $ref "$ref/quiet.json" held ten wide
py -3.13 -B research/audits/compare242.py observer $ref "$ref/probe.json" wide ten held --trace --matched
py -3.13 -B research/audits/compare242.py paced $ref "$ref/pace.json" no_tab wide ten eight size
py -3.13 -B research/audits/arrival242.py $ref "$ref/arrival.json"
py -3.13 -B research/audits/entry242.py $ref "$ref/entry.json" 4
py -3.13 -B research/audits/entry242.py $ref "$ref/eager.json" 4 --eager
py -3.13 -B research/audits/placement242.py $ref "$ref/placement.json" wide ten
py -3.13 -B research/audits/load242.py "$ref/load.json"
py -3.13 -B research/audits/domain242.py "$ref/domain242.json"
node tests/held242.cjs $ref
node tests/wide242.cjs "$ref/apex/static"
node tests/observer242.cjs
node tests/test242_decoration.cjs
node tests/test174_ui.cjs "$ref/apex/static/app.js"
py -3.13 -B research/audits/boundary229.py 6769ee83
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_gateway236.py tests/test_fast_quotes233.py tests/test_eight_observer233.py tests/test_ops169.py tests/test_recorder_24dec.py tests/test_mend_python_25dec.py tests/test171_ipc.py tests/test172_continuity.py tests/test172_feed.py tests/test_session_evidence_168.py tests/test_ideas185_account_integrity.py tests/test_opportunity234.py tests/test_premium232.py tests/test_sr_pair230.py tests/test_sr_level_books_29dec.py tests/test_install.py tests/test_snapshot237.py tests/test_live_price236.py tests/test_page_25dec.py tests/test_page188.py tests/test_ui_layout.py tests/test_live_card_25dec.py tests/test_observer_wake240.py tests/test174_host.py tests/test_laptop_24dec.py tests/test_host240.py tests/test_publication241.py tests/test175_publish.py tests/test176_wire.py tests/test176_state.py tests/test176_serialcheck.py tests/test176_display.py tests/test_readings_log_24dec.py tests/test174_gateway_shutdown.py
~~~
