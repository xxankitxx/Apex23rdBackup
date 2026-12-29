# 243 · Cold entries, processor slowdown and steady publication latency

30 December 2026 IST · Local code changes since [Doc 242](242_ENTRY_WIDE_CHAIN_AND_PROCESSOR_LATENCY_30DEC.md) · Generated data only

## Decision

The first-position code now performs less work on the entry callback. In 48 new cold fills on each build, median / p95 / maximum went from **11.543 / 24.037 / 31.507** to **10.365 / 21.901 / 24.267 ms**. Under two additional CPU threads the median went from 27.476 to 23.269 ms. Processor speed still fell under load. The 150-row maximum under that load worsened. In the two paced rounds, post-startup updates above 20 ms rose from 3 to 6 in 768 per build. There is no hard latency guarantee or live losslessness claim.

The affected paths are the detached observer, its shared dashboard analysis routines and the Forecast Lab's detached shared-memory reader. No order, strategy, risk or capital rule changed. These figures do not measure exchange acknowledgement, broker fills, trade decisions or end-to-end screen paint.

## 1. Reconstructing 103.449 → 119.767 ms

The [Doc 242 cold receipts](evidence242/entry.json) contain 24 entries per build, eight at each width. The two maxima occurred on **different widths and different fresh processes**. Both were on the very first held publication, sequence 28. Fourteen generated publications spanning 3.25 simulated seconds ran back-to-back. The benchmark deliberately gives the worker practically no idle time. The clock excludes launching Node and loading the modules. The test includes the same handler and synchronous file operations as the observer, with extra phase instrumentation. The private clock and notification harness differ from the separate paced publisher test.

| Stage, ms | Doc 241 peak, 10 options | Doc 242 peak, 8 options | Change |
|---|---:|---:|---:|
| Scores | 17.740 | 19.907 | +2.168 |
| Entry recording | 20.419 | 25.261 | +4.842 |
| Research sample | 17.953 | 21.174 | +3.221 |
| Detail | 12.285 | 8.660 | −3.625 |
| Encode | 11.569 | 17.077 | +5.508 |
| Write | 7.380 | 9.452 | +2.071 |
| Atomic replacement | 5.282 | 5.737 | +0.455 |
| **Complete callback** | **103.4488** | **119.7666** | **+16.3178** |

The table lists the main stages. Parsing, file checks, panels, rankings, paper books, journal events, forward analysis and timing overhead also count in the total. The increase is 15.77%. The snapshot part alone took 32.265 ms at the newer peak. Recording, sampling and scoring also ran slowly. There were five states above 20 ms in both workers, including a 302 ms initial flat callback on the older version and 177 ms on the newer one.

The eight-option comparison on its own is important. Its old maximum was 51.440 and the new one was 119.767, while its median fell from 15.749 to 12.937. The same eight-row code also produced 11.086, 12.888, 55.955, 55.776, 12.562, 12.986 and 12.031 ms. Ten rows went from 103.449 to 57.590 at the maximum. The archived outliers were real. They lacked per-callback core frequency, CPU scheduling and compilation traces. Their exact physical cause is unidentifiable from those files.

## 2. Changes and measured mechanisms

### Move first-use compilation ahead of an open position

[V8's lazy parser](https://v8.dev/blog/preparser) can defer compiling a function until its first call. The [diagnostic](../research/audits/compile243.py) brackets the entire generated first-held handler with two unique function events and reads the installed runtime's own interpreter events. The measurement excludes the start marker and includes named and anonymous functions in the interval. The unmodified performance trials use no V8 event logging.

| Named interpreter events at entry | Doc 242 | After removing repeated work | Final |
|---|---:|---:|---:|
| 8, 10 and 150 options, each | 51 | 37 | 23 |

[Initial trace](evidence243/initialMarkers.json) · [Final trace](evidence243/markers.json)

Fourteen entry-sensitive helpers in [the model](../apex/static/insight-model.js), [research](../apex/static/insight-research.js) and [recorder](../apex/session_evidence.cjs) use named parenthesized function expressions. The specific installed Node runtime prepared them outside the first entry, including peer validation, journal stage capture, quote selection, basis, proceeds and evidence vectors. Their bodies still run only when called on actual input. This is an implementation-dependent V8 optimization. Correctness does not depend on it. No invented positions, dummy fills, fabricated scores or production warm-up session. Browser startup time was not measured.

This is a timing tradeoff. The full process lifetime in the primary cold benchmark, including startup, fixture work, validation and exit, had median 323.366 → 331.850 ms. The driver's measured first flat callback in the separate instrumented trial had median 60.268 → 58.596 ms. The full lifetime cannot be called a startup-only measurement.

### Remove repeated recording, depth and price calculations

* [Recorder cases](../tests/record243.cjs). The recorder reuses a previously calculated flat call only for the identical stored publication, candidate and associated panel inputs. It keeps the receipt deadline separate from the published timestamp and still emits before, signal, fill, later and sale records as appropriate. It stops reading the forecast and premium lists once their existing evidence limits are satisfied. In a measured 150-item configuration the forecast reads changed from 301 to 22 and event reads from 450 to 24. In the separate before/signal case the changes were 452 to 33 and 750 to 36. There were 138 byte-identical detail rows over 24 scenarios.
* [Depth cases](../tests/depth243.cjs). Two independent event consumers can use the same validated raw depth totals during one publication. No event history or trade decision is shared. Both clocks, top quote match, required quantity, price order and order-count eligibility remain checked. Missing counts can prohibit an order-flow event without prohibiting an otherwise valid exit estimate. Two consumers of eight five-level books read 192 size properties versus 512. The comparison checked 128 generated frames and 40 publication samples.
* [Sale-cost cases](../tests/cost243.cjs). Compute the unrounded gross, charges and net once for the identical quantity and exit price within a row. A projected price, a full sweep and a displayed bid keep their own costs. The generated exercise used 26,069 fee calls instead of 35,474, with all 2,400 results identical, including 88 unavailable bases. No change to the fee equation or position sizing.
* [Forecast Lab](../apex/forecast_lab/live.py). The old reader copied the entire structured array field by field every second. It could also return the last torn quote after five unsuccessful retries. It now uses the packed numeric copy helper with sequence checks on both sides. An unresolved row receives the same unavailable marker as the main table snapshot. [The isolated comparison](evidence243/lab243_private.json) showed the original returning price 102, receipt time 1000 and volume 930 for a row still being written. The revised reader withheld that row. The other 511 rows were byte-identical and neither reader altered the writer. [Tests](../tests/test_lab243.py) cover the final retry succeeding, release of the mapping and exceptions. A row can be unavailable in the detached analysis until the next stable sample. Raw feed capture continues independently. The lab did not run inside the Node benchmarks. [400 stable reads per build](evidence243/labtime.json) including attaching and closing the private mapping had median 194.75 → 141.15 µs, p95 323.1 → 247.9 and maximum 474.8 → 484.5. Each returned byte-for-byte identical numeric rows.

## 3. Cold results by width

[Primary cold trials](evidence243/final.json) are 16 entries per build per width. Each worker starts from scratch. The A/B/B/A order repeats with the archived Doc 242 and current sources. The phase clock and 14 inputs are those of Doc 242. Nearest-rank p95, conventional median. The two builds have the same flags. All times below are ms. Columns read Doc 242 → Doc 243.

| Options | Median | Maximum | Over 20 ms | Median record | Median sample |
|---|---:|---:|---:|---:|---:|
| 8 | 10.912 → 10.091 | 24.037 → 15.479 | 1 → 0 | 1.794 → 0.930 | 1.564 → 1.299 |
| 10 | 11.038 → 8.647 | 21.351 → 24.262 | 1 → 2 | 1.780 → 0.817 | 1.596 → 1.131 |
| 150 | 13.737 → 12.577 | 31.507 → 24.267 | 3 → 1 | 1.957 → 0.943 | 1.813 → 1.338 |
| All 48 | 11.543 → 10.365 | 31.507 → 24.267 | 5 → 3 | 1.835 → 0.925 | 1.626 → 1.269 |

Median score computation fell 3.224 → 2.658. Median encoding rose 0.985 → 1.053. The ten-row peak rose 2.911. The worst revised first fill was a wide publication with 8.285 ms scoring, 1.927 recording, 2.689 sampling and 4.658 total snapshot work. The 119.767 ms old peak is not the appropriate denominator for the improvement percentage.

[Instrumented repeat](evidence243/finaldiag.json) added an independent fixed arithmetic probe and thread/process CPU readings outside the callback timer. Over 36 entries per version, median fell 13.038 → 9.892, p95 34.270 → 24.583, peak 49.566 → 25.665 and calls over 20 ms 5 → 3. The old ten-row maximum had a fixed-work probe of 60.9 µs before and 3,275.4 µs after. The spike can include preemption. Windows thread times are coarse and cannot be subtracted from a short wall measurement to get exact wait time.

**Earlier iteration retained.** Before the targeted compile changes, [ordinary cold tests](evidence243/entry.json) had 48 entries per build with median 11.755 → 12.618, peak 33.873 → 29.058 and 3 → 4 over 20 ms. The first [controlled repeat](evidence243/diagnostic.json) had a 56.165 ms revised eight-option maximum including 26.368 ms sampling. That regression prompted the compilation work. Only the final comparison uses the resulting source.

## 4. Processor slowdown and stress results

[Pressure trial](evidence243/pressure.json). Two separate threads repeatedly checksummed independent one-MiB buffers in the below-normal test process. The two threads stopped and joined at the end. All builds stayed on the same Windows settings. 24 additional cold entries per build, in mirrored order, with control work immediately outside the timer.

| Width | Entry median | Entry peak | Over 20 ms |
|---|---:|---:|---:|
| 8 | 27.392 → 19.980 | 37.313 → 25.543 | 7 → 4 |
| 10 | 22.648 → 25.576 | 39.467 → 31.426 | 5 → 6 |
| 150 | 29.535 → 28.819 | 32.552 → 38.187 | 8 → 7 |
| All | 27.476 → 23.269 | 39.467 → 38.187 | 20 → 17 |

Pooled p95 was 37.313 → 32.064. Under pressure, median scoring improved 7.685 → 5.968, recording 4.132 → 2.108 and research sampling 3.996 → 3.013. The revised wide peak spent 12.256 ms on the detail phase alone. It includes construction, JSON conversion and synchronous journal I/O. This does not prove a disk-only cause. The phase also included a fresh fill's stage objects. The previous build's largest call was on ten options and spent 9.358 on scoring and 7.348 on recording.

**What the machine measured.** The instrumented cold run without the extra threads had 28 usable Windows total-counter readings, median 1,742 MHz. The pressure run had 35 usable readings out of 37, median 884 MHz. All 37 intervals reported AC. The updated build's fixed calculation immediately before the entry went from a median 37.55 µs to 83.45 µs between those workloads. The comparable post-call probe went from 40.2 to 97.0 µs. These are cross-run associations, with other desktop work uncontrolled. The [separate earlier CPU-only control](evidence242/load.json) had already reproduced the slowdown without an observer. An aggregate MHz reading is not an instantaneous reading of the observer's core. No software speedup in one handler repairs the physical processor.

| Windows counters, medians | Ordinary instrumented | Two additional threads | Paced 4 Hz |
|---|---:|---:|---:|
| Busy | 13.14% | 28.03% | 4.87% |
| Effective aggregate MHz | 1,742 | 884 | 3,034 |
| CPU package W | 9.98 | 9.46 | 8.12 |
| Processor queue | 0 | 0 | 0 |
| Available MB | 8,095 | 8,098 | 8,123 |
| Disk ms | 0.31 | 0.24 | 0.32 |

The valid Windows samples reported 100% performance limit and zero limit flags in all three groups. The pressure trial had at least 8,053 MB available and at most one queued processor request at the sample times. This weakens a sustained memory shortage or runnable queue explanation. These averages cannot exclude short preemptions, hard faults or individual slow writes. The frequency rebounded in the [later paced trial](evidence243/pace.json) with less concurrent work. Counter measurements do not identify a specific package cap or the reason for that cap.

**Power evidence.** The [sanitized local report](evidence243/adapter243.json) captured a 25,005 mWh full-charge estimate against 54,000 mWh design capacity, 46.31%. AC was online with no net battery current reported at collection. Windows recorded 116 power-source changes over 23–29 December and 56 matched off/on periods, 35 shorter than three seconds. On 29 December the final market-hours restoration at 10:39:29 preceded the long slowdown. The next recorded switch to battery was 22:13:33. This weakens a battery-only explanation. It does not authenticate the adapter or rule out shorter interruptions. [Dell describes limited performance as one possible symptom of failed adapter identification](https://www.dell.com/support/kbdoc/en-us/000125337/identify-ac-adapter-damage-on-dell-systems). The power-meter budget was unavailable. The hardware cause remains unverified. I did not change the power plan, disable any thermal or battery protections, modify firmware, apply global affinity or priority changes, or stop another service. Work continues regardless of the AC indication.

**Rejected changes.** [96 private process starts](evidence243/runtime.json) compared the same Doc 242 code and four runtime settings. Default, baseline-only optimization, one V8 pool thread and disabling Maglev produced medians of 12.00, 11.45, 14.19 and 13.95 ms, respectively. Limiting optimization increased median process lifetime from about 321 to 404 ms and substantially slowed the fixed computation. The single pool thread reached 35.504 ms. Disabling Maglev reached 66.194 ms. I kept the original Node launch flags. A separate [encoder comparison](evidence243/enc1.json) showed the existing encoder beating whole-object JSON encoding on all 11 generated snapshot shapes. It also compared identical bytes on the intermediate build. The production encoder and atomic replace path were retained. A queue that deferred writes, dropped updates or hid synchronous time would undermine the comparison.

## 5. Sustained processing

[Alternating paired runs](evidence243/steady.json) used private workers at observer priority, with the first mover alternating and each case run again with process order reversed. Each held width has 1,392 timed updates per build, the flat case 1,442. They include the anchor callback. Two 1,201-state workers for each build and shape verify all 301 saved checkpoints per worker, including the pre-entry period and the sale. Case names in the raw file use “held” for eight rows and “wide” for 150. Eight depth ladders are populated in the wide fixture.

| Case | p95 | p99 | Peak | Over 20 ms |
|---|---:|---:|---:|---:|
| 8 held | 5.329 → 5.384 | 9.881 → 9.816 | 17.028 → 16.194 | 0 → 0 |
| 10 held | 8.048 → 7.963 | 14.947 → 14.758 | 50.532 → 22.931 | 3 → 4 |
| 150 held | 7.810 → 7.908 | 13.578 → 13.766 | 22.573 → 22.808 | 2 → 1 |
| 8 flat | 9.083 → 9.071 | 16.392 → 16.407 | 37.834 → 24.254 | 6 → 7 |
| All held | 6.897 → 6.984 | 13.050 → 13.631 | 50.532 → 22.931 | 5 → 5 |

The measured process CPU time across the six held windows decreased slightly from 24.750 to 24.531 seconds, including fixture work. The pooled maximum improved while p95 and p99 moved slightly higher. These data support a targeted first-entry improvement. They do not support a blanket claim of faster continuous processing.

## 6. Publisher and observer at four updates per second

[Private Windows commit-event tests](evidence243/pace.json) used the same publication path and below-normal worker priority as Doc 242. Each of five cases ran four times in A/B/B/A order. Each process received 49 generated publications, including a first position, 19 further held updates and a sale. The dashboard reader called the gateway’s latest-state function every 50 ms except in the no-tab case. It observed all 49 states in each of its 16 runs. This measures a local data request without browser rendering. All 980 observer publications arrived in order. Every run verified eight account clocks and the required journal stages.

| Case | Entry maximum | Held p95 | Held maximum | Sale maximum |
|---|---:|---:|---:|---:|
| 10, no dashboard reader | 60.634 → 39.083 | 11.826 → 7.166 | 60.634 → 39.083 | 7.110 → 7.039 |
| 8, with reader | 11.721 → 5.934 | 11.017 → 5.934 | 12.621 → 12.664 | 13.955 → 6.021 |
| 150, with reader | 9.330 → 6.113 | 7.357 → 9.122 | 9.330 → 26.028 | 5.615 → 6.531 |
| 10, with reader | 9.344 → 7.940 | 9.344 → 7.940 | 16.796 → 8.861 | 5.500 → 21.509 |
| 8, padded to 137 KiB | 7.766 → 6.202 | 6.251 → 6.202 | 7.766 → 6.372 | 6.159 → 7.258 |

Each cell uses milliseconds. There are only two entries and two sales per build in each row, with 40 held observations including entry. Pooled entry median was 8.548 → 6.024. Across 200 held updates per build, median / p95 / peak went from 1.461 / 9.344 / 60.634 to 1.535 / 7.820 / 39.083. Initial flat callback median rose from 48.827 to 52.495. Sale median rose 5.842 → 6.186. After the sale, p95 was 6.946 → 6.291 and peak 21.406 → 11.744 across 150 states per build.

The Python writer and sender were unchanged. Held writer p95 rose 2.375 → 2.680, with peaks of 10.061 → 15.815. Time from scheduled release to the start of sending, which includes scheduling delay and publication, had median / p95 / maximum 9.330 / 17.035 / 25.056 → 6.744 / 17.827 / 23.960. The individual clocks overlap. Do not add their percentiles.

**Where the revised over-20 ms events went.** Excluding startup there were four, compared with two on Doc 242. Sequence numbers advance by two per publication. The internally logged times are rounded and omit a small amount of outer harness time.

* At sequence 28 with no dashboard reader, first position took 39.083 including about 17 calculation, 6 sampling, 3 detail and 13 snapshot. Scoring was 7.12, book work 4.86 and recording 4.10. A browser is unnecessary to reproduce a stall.
* The wide continuing update at sequence 42 took 26.028 including 6.24 in scoring, about 6 sampling and 7 snapshot. Recording took 0.14. This is a different distribution of delay from the cold peak.
* The ten-row run with a dashboard reader had a 23.815 flat callback at sequence 18 with about 14 on file handling, then a sale at 21.509. The process saved the largest post-startup phase breakdown for the flat callback. The sale's exact split is unavailable.

I retained the atomic snapshot, full journal, all observation stages and feed ordering. Suppressing cold measurements or waiting for a later update to flush the trade would make the numbers look better at the expense of recovery or visibility.

### Independent repetition of the three cases that exceeded 20 ms

I repeated ten rows, 150 rows and ten rows without a tab in reverse case order after all regression workers exited. [Repeat receipts](evidence243/recheck.json) cover another 588 generated publications, all delivered in sequence. This time the largest updated entry was 7.379, the wide held maximum was 9.055 and the ten-row sale maximum with the reader was 5.751. The earlier 26.028 and 21.509 events did not recur in those roles. Doc 242 had a 29.204 wide sale. The revised ten-row held maximum with a reader rose from 12.115 to 14.879. Two revised flat observations crossed 20 ms, one before the wide entry at 20.596 and one after sale without a tab at 20.588. Their snapshot phases were approximately 9 and 10 ms respectively. Revised startup reached 81.863 versus 56.380, and scheduled-to-send reached 29.748 versus 24.502. These remain real exceptions.

| Both rounds, ms | Count per build | Median | p95 | p99 | Peak | Over 20 ms |
|---|---:|---:|---:|---:|---:|---:|
| Post-startup | 768 | 1.755 → 1.781 | 9.139 → 8.171 | 13.955 → 15.301 | 60.634 → 39.083 | 3 → 6 |
| Entry | 16 | 7.653 → 6.091 | same as peak | same as peak | 60.634 → 39.083 | 1 → 1 |
| Held, including entry | 320 | 1.443 → 1.431 | 9.139 → 7.611 | 15.281 → 12.664 | 60.634 → 39.083 | 1 → 2 |
| Sale | 16 | 7.032 → 5.769 | same as peak | same as peak | 29.204 → 21.509 | 1 → 1 |

The two rounds cover **1,568 ordered observer deliveries**. The pooled table gives extra weight to the three repeated conditions, equally for both versions. It counts the initial flat callback separately by excluding it from the post-startup row. Entry, held and sale are subsets. The number of long post-startup events doubled in this small sample, even as their maximum fell. That rules out claiming a uniformly better tail. Measurements from the unmodified writer also moved. Higher machine load explains part of the variation across experiments, but the receipts cannot separate underlying scheduling from every application cost.

## 7. Integrity and handover

The [source patch](evidence243/delta.patch) is relative to the files saved at the start of this task. It excludes unrelated earlier work in the checkout. The [source hashes](evidence243/sources.json), [unchanged files](evidence243/unchanged.json), [audit and test hashes](evidence243/checks.json) and [evidence manifest](evidence243/SHA256SUMS) are separate. No engine, gateway, feed code, all-in sizing, account routing, trading times, broker or shared-memory writer changed. The only Python production edit was in the separate Forecast Lab reader. No historical replay, market data load, restart, deployment, commit or push.

* [351 passing Python tests](evidence243/pytest.txt) include the two deliberately blocked consumer tests in [test_publication241](../tests/test_publication241.py) and [test_observer_wake240](../tests/test_observer_wake240.py). Each checks 1,536 generated feed packets in order. The real commit-event test demonstrates that the latest-state slot can be overwritten 512 times during a stall. This protocol does not guarantee retention of intermediate dashboard publications. It does not discard the underlying feed packets in the test. No finite test proves a live exchange session cannot miss a tick.
* [49 passing Node suites](evidence243/node.txt) include receipt deadlines, reconnects, malformed book data, browser scoring and held-trade state. [Differential outputs](evidence243/equivalence.txt) include source changes and desk calculations. [All-in boundaries](evidence243/boundary.txt) check the same 72 maximum-affordability examples against the prior policy.
* The cold driver requires each width's entry snapshot, account digest, journal digest and stage set to match the saved Doc 242 reference. The test verifies the score-source tag before removing it from the journal comparison. The steady driver compares full generated inputs, accounts, snapshots, normalized files, checkpoint counts and gaps. Both versions pass the original sale checks. The stamped score build changed from `b3db6799ca730a2f51a57a8c` to `083e4562b0d9c41affc26a2e`. This is not a profit study.
* [Independent verifier](../research/audits/verify243.py). The first command verifies the saved evidence and reverses the isolated patch into a private temporary folder. Further commands generate fresh test results. No production server is required. The optional CPU-pressure test starts two bounded threads only for the duration of the generated test. Windows, Python 3.13 and the measured Node v24.22.1 environment were used here. Another runtime can schedule compilation differently.

~~~powershell
py -3.13 -B research/audits/verify243.py
$ref = Join-Path $env:TEMP ("generated243-" + [guid]::NewGuid())
py -3.13 -B research/audits/verify243.py --reference $ref
py -3.13 -B research/audits/entry243.py $ref "$ref/final.json" 16
py -3.13 -B research/audits/entry243.py $ref "$ref/finaldiag.json" 12 --control
py -3.13 -B research/audits/pressure243.py $ref "$ref/pressure.json"
py -3.13 -B research/audits/compile243.py $ref "$ref/markers.json"
py -3.13 -B research/audits/paired243.py $ref "$ref/steady.json" held ten wide flat
py -3.13 -B research/audits/compare242.py paced $ref "$ref/pace.json" no_tab eight wide ten size
py -3.13 -B research/audits/compare242.py paced $ref "$ref/recheck.json" ten wide no_tab
py -3.13 -B research/audits/lab243_private.py "$ref/apex/forecast_lab/live.py" "$ref/lab243_private.json"
py -3.13 -B research/audits/labcopy243.py "$ref/apex/forecast_lab/live.py" "$ref/labtime.json"
node tests/record243.cjs $ref
node tests/depth243.cjs "$ref/apex/static"
node tests/cost243.cjs $ref
py -3.13 -B research/audits/boundary229.py 6769ee83
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_gateway236.py tests/test_fast_quotes233.py tests/test_eight_observer233.py tests/test_ops169.py tests/test_recorder_24dec.py tests/test_mend_python_25dec.py tests/test171_ipc.py tests/test172_continuity.py tests/test172_feed.py tests/test_session_evidence_168.py tests/test_ideas185_account_integrity.py tests/test_opportunity234.py tests/test_premium232.py tests/test_sr_pair230.py tests/test_sr_level_books_29dec.py tests/test_install.py tests/test_snapshot237.py tests/test_live_price236.py tests/test_page_25dec.py tests/test_page188.py tests/test_ui_layout.py tests/test_live_card_25dec.py tests/test_observer_wake240.py tests/test174_host.py tests/test_laptop_24dec.py tests/test_host240.py tests/test_publication241.py tests/test175_publish.py tests/test176_wire.py tests/test176_state.py tests/test176_serialcheck.py tests/test176_display.py tests/test_readings_log_24dec.py tests/test174_gateway_shutdown.py tests/test_lab243.py tests/test_forecast_lab_state.py::test_table_is_read_per_call_and_never_held tests/test_forecast_lab_state.py::test_chain_trusts_instruments_only_at_the_tables_version tests/test_forecast_lab_state.py::test_engine_freshness_uses_engine_age_ms
~~~
