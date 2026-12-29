# 238 · The 150-option pause, two rounds of fixes and the evidence

30 December 2026 IST · D:\ApexOptions · No market connection or session replay

**Verdict.** The patch reduces repeated work and retained memory. At the normal poll cadence the wide warm peak fell from 50.068 to 26.145 ms, with a worse result during the held subset. The ten-row held p95 improved from 8.461 to 6.296 ms. The independent wide burst maximum increased and the alternating-load comparison still reached 81.305 ms. The worst-case problem remains open. No change to the engine or its tick policy.

## What the number means

The measured maximum rose **19.700 ms (40.1%)** in [Doc 237](237_OBSERVER_SPIKES_AND_MATCHED_VERIFICATION_30DEC.md). The measured unit is one synchronous pair of anchor and public-state callbacks in the detached evidence observer. It includes parsing, scores, paper accounts, research, log output and any snapshot write and swap. It excludes generation of the test packet and the independent checks of the resulting files. This measures neither exchange-to-screen time nor the Python trading engine's decision latency.

The publisher normally assembles at most **ten** hero rows from five strikes and two sides. See [HERO_BAND](../apex/config.py) and [heroes and publish](../apex/engine_main.py). The [150-row fixture](../research/audits/observer_compare234.cjs) deliberately exceeds that width. It provides eight depth ladders, 150 raw rows, and 16 pre-trigger candidate slots. For this ATM, just ten rows meet the flow band's strike rule. The benchmark does exercise all eight observer accounts. It does not represent 150 executable legs or 150 trades.

### Why the two archived peaks differ

I extracted all 2,884 warmed timings per build for the wide case from [standard1](evidence237/standard1.json) and [standard2](evidence237/standard2.json). Both contain all 721 times per worker after warm-up. Each maximum occurred at a different whole-second publication.

| Original comparison | Before Doc 237 | Doc 237 |
|---|---:|---:|
| Peak | 49.132 ms | 68.832 ms |
| File, zero-based trial | standard1, 11 | standard2, 8 |
| Generated update / pipe sequence | 832 / 1666 | 848 / 1698 |
| Generated IST | 10:03:28 | 10:03:32 |
| Same input in the other three processes, ms | 6.241, 5.477, 8.076 | 5.842, 8.714, 14.134 |
| Median of six adjacent lighter calls | 12.180 ms | 8.049 ms |
| Neighbour median rank, slowest first | 2 of 716 | 1 of 716 |
| Median of four process maxima | 27.921 ms | 18.758 ms |
| Calls above 20 ms by process | 0, 4, 7, 3 | 0, 0, 4, 0 |

At 848 the three preceding calls were 6.274, 7.447 and 14.349 ms. The three following calls were 8.651, 5.610 and 11.131 ms. The comparison uses complete windows, skipping the full seconds on either side. Adjacent windows overlap. This is descriptive evidence only.

**A burst of slower processing amplified a regular full snapshot.** The [generated expansion account](evidence238/points.json) armed at 720, was held at 728 and 732, and had closed at 736. At both 832 and 848 it was flat with one closed trade. The 68.832 ms call did not coincide with a new breakout, a chain poll or the retracement. Both high maxima had unusually slow neighbours. The 49.132 ms control actually had slower neighbours, so the neighbourhood alone cannot explain the extra 19.700 ms. The original archive lacks the per-stage trace, collection intervals and scheduling data needed to isolate that difference. Attributing the whole increase to a trading change, disk lock, temperature, a particular program or power source would go beyond the evidence.

### What fresh tracing showed

[Two original-only traces](evidence238/phase0.json) peaked at 14.908 and 13.611 ms. [The first paired trace](evidence238/phase1.json) also stayed below 20 ms. In [alternating traced blocks](evidence238/phase2.json), both builds slowed. The monitor measured an identical 16,000-operation integer chain immediately **after** each timed call. That probe was outside the elapsed figure. It is a measure of execution speed around the call and can itself be interrupted.

* Across the four alternating diagnostic processes, 33 of 36 calls over 20 ms had a probe at least 1.5 times the respective process median. Across all 2,884 timed calls, 552 met that criterion. The 1.5 multiple is an exploratory comparison, never a trading rule.
* At 41.307 ms on the pilot, observed garbage collection overlapped 10.485 ms, within the total. The probe was 134.7 µs against a median 40.3. The encoding interval took 17.418 ms. At 36.154 ms in the same process the probe took 129.1 µs and observed collection overlap was zero.
* A control call took 38.717 ms with zero observed collection overlap and a 161.8 µs probe against 43.0. The control also had a 38.534 ms case with 13.910 ms observed collection overlap. Across both builds 24 of the 36 slow calls had zero observed overlap. Windows thread CPU counters are coarse, sometimes exceeding the measured interval. They cannot give precise sub-stage CPU attribution here.
* A Windows gateway reader cannot explain the archived pauses because there was no such reader during these private burst tests. The write and atomic replacement do exercise the actual filesystem. Elapsed time includes scheduling delays.

## What changed

1. **Raw identity and pricing.** [insight-model.js](../apex/static/insight-model.js) indexes the flat candidate prefix on wide publications. All later rows are inspected for duplicate strikes and reused IDs, including a malformed side. Contracts outside that index still take the complete lookup. The raw identity check remains separate from the narrower flow filter. Each held position still gets a full search. The candidate count, balance, lot rounding and ask used by the calculation are unchanged.
2. **Flow and history.** [insight-flows.js](../apex/static/insight-flows.js) keeps the full validated input, including explicit rejections. Historical matched endpoints no longer allocate an unknown classification for every rejected key. The selected rejected leg still produces “unknown” when a baseline exists. An absent leg stays absent. Stream reset, held-only exclusion, full-size sweep and peer arithmetic are unchanged.
3. **Quote lookup and scenarios.** [insight-research.js](../apex/static/insight-research.js) leaves wide rejected keys in the raw map. It uses that map to block a fallback exit estimate on a rejected contract. A genuinely missing held contract can still use independently dated terms and depth. The twelve seller templates are constructed once, spread protection checks still run, and observed and losing counts are collected from the same rounded values as before.
4. **Recorder memory.** [session_evidence.cjs](../apex/session_evidence.cjs) receives the actual candidate rows used by the scoring pass for a later pre-signal vector. A wide held frame keeps its first raw matching quote even at the far end of the array. All input validation and account decisions happen on the full public state. No cap was added to those paths.
5. **Snapshot output.** Cache the bytes of repeated compact rows by object identity for this snapshot alone. Preserve per-table sharing for detailed rows and continue writing contract-specific flow separately. The original comparison with plain JSON, fallback, write ordering, swap and retry policy remain. There is no extra queue or deferred trading decision.

### Two experiments that affected the final design

[The isolated encoder test](evidence238/encoder.json) compares five variants over 35 generated snapshots per width, including cold output checks. Reported p50, p95, p99 and max use 290 measurements per variant after the first six snapshots. A faster isolated encoder did not assure a faster end-to-end worker.

The first patch used a full secondary index, rebuilt the wide quote table and sent all repeated non-flow rows through native JSON. The independent wide comparison went from 9.933 to 11.133 ms at p99, 16.656 to 24.123 ms at peak, and zero to five calls over 20 ms. With alternating load, p99 rose 17.137 → 20.101 ms. The maximum fell 53.680 → 39.711 ms while calls above 20 ms rose 16 → 29. I revised all three paths. The [first](evidence238/burst1.json) and [reverse](evidence238/burst2.json) independent trials, [alternating](evidence238/match1.json) and [reverse alternating](evidence238/match2.json) trials and [intermediate source difference](evidence238/intermediate.patch) remain available. They are excluded from every final timing table. The saved encoder comparison was repeated on the final fixture. The mixed strategy most closely matches the chosen logic. It reduced wide isolated median encoding time from 0.968 to 0.870 ms, but ten-row peak encoding time rose from 3.830 to 6.794 ms.

## Final comparisons against the exact Doc 237 worker

Each cell reads Doc 237 → updated. Times are milliseconds. These are new comparisons with controls on this machine. Comparing any new measurement directly against the single 68.832 ms archive entry is unreliable.

### Separate processes in both orders

[ABBA](evidence238/final1.json) and [BAAB](evidence238/final2.json). The four cases each have 2,884 measured observations per build, with four processes per build per case. Timings start at update 480. Every input, including warm-up, contributes to the correctness checks. p99 uses nearest rank.

| Generated case | Median | p95 | p99 | Maximum | >20 ms | >40 ms |
|---|---:|---:|---:|---:|---:|---:|
| 150 rows | 2.105 → 1.930 | 9.030 → 8.802 | 15.648 → 14.384 | 41.843 → 47.560 | 14 → 7 | 1 → 1 |
| 10 rows | 1.611 → 1.629 | 10.230 → 9.979 | 18.046 → 17.982 | 29.189 → 33.881 | 17 → 27 | 0 → 0 |
| 8 rows | 1.454 → 1.483 | 10.749 → 9.364 | 21.989 → 16.543 | 40.905 → 71.968 | 34 → 15 | 2 → 3 |
| 8 rows with five-level depth | 1.956 → 1.626 | 12.374 → 9.880 | 19.839 → 18.370 | 55.681 → 48.375 | 28 → 24 | 2 → 3 |

On the 150-row case the 99th percentile improved 8.1% and calls above 20 ms halved. Maximum resident process memory in these four wide trials was 139.984 → 135.754 MiB. The new wide maximum was 5.717 ms worse than the contemporary control. All four p99s improved, with only a 0.064 ms difference on ten rows. Across these four equal-size collections, 93 → 73 observations exceeded 20 ms but 5 → 7 exceeded 40 ms. There was **no consistent improvement in maximum time**.

The modified harness keeps the worker's own summary after the test. The internal elapsed times cover each line separately, are rounded and exclude some harness work. The outer maximum includes the anchor, state and callback overhead. Only attribute a stage breakdown when the sequence matches.

* In the four new wide trials, index 848 on the modified worker took 4.925, 4.889, 5.578 and 5.787 ms. The new 47.560 ms maximum instead occurred at index 600, sequence 1202. The worker measured about 46.1 ms, including 29 ms of snapshot work divided into approximately 14 ms encoding/preparation, 8 ms writing and 7 ms replacing the file. Three lighter updates immediately after it took 14.378, 13.695 and 8.152 ms. The event occurred in another cluster.
* The **71.968 ms** ordinary eight-row case was index 516, sequence 1034. The worker summary attributes about 15 ms to calculations, 32 ms to the research sample and 18 ms to snapshot work. The old eight-row maximum instead hit index 720 at the first breakout. Assigning a fixed time to the trading rules from either number would be misleading.
* One Doc 237 control in the depth case reported **271 ms on its first state** before warm-up. That event appears in the saved summary. Cold and warmed behaviour are different. In the application the worker runs in a separate process from the trading engine. The tests launched no trading engine.

### Alternating blocks, slower machine conditions

[Wide first order](evidence238/pairs1.json), [wide reverse](evidence238/pairs2.json), [eight first order](evidence238/small1.json) and [eight reverse](evidence238/small2.json). Independent workers process the same block of 24 states in turn, switching the first mover. Waiting to start a block is excluded. That changes scheduling and collection opportunities. This is a second workload, kept separate from continuous bursts. Each table row again has 2,884 observations per build.

| Case | Median | p95 | p99 | Maximum | >20 ms | >40 ms |
|---|---:|---:|---:|---:|---:|---:|
| 150 rows | 3.320 → 3.156 | 16.645 → 17.075 | 28.102 → 28.772 | 80.900 → 81.305 | 96 → 97 | 7 → 6 |
| 8 rows | 1.808 → 1.936 | 11.830 → 12.947 | 21.444 → 22.273 | 60.800 → 64.987 | 41 → 51 | 2 → 6 |

At the wide control peak, index 720, the state itself took 80.2 ms including roughly 40 ms calculation and 22 ms sampling. The updated peak at 732, sequence 1466, is the price jump three generated seconds later. The state took 79.5 ms including about 26 ms calculation, 12 ms sampling and 36 ms snapshot work (19/9/8). The same updated index took 18.105, 25.711 and 10.126 ms in the other processes. The improved index and lower memory retention do not establish faster processing under this load. The eight-row alternating experiment also regressed. These results are part of the decision record.

A second cold control (eight rows, alternating order) recorded 213 ms on its first state. Across the 48 final uninstrumented workers, no warmed anchor-plus-state pair reached 200 ms. Two cold control states crossed that duration, zero updated states did. This does not establish a bound for future launches.

### Independent execution speed and collection overlap

The [final instrumented alternating experiment](evidence238/finalphase.json) is excluded from the tables above. The dataset retains every warmed call with its elapsed stages, a short fixed-work probe, observed collection time and thread counters. The maximum was 58.738 → 63.861 ms and p99 was 26.729 → 28.719 ms. The count above 20 ms went from 35 to 46.

| Diagnostic | Doc 237 | Updated |
|---|---:|---:|
| Probe ≥1.5 times that worker's median | 271 / 1,442 | 377 / 1,442 |
| Same criterion among calls >20 ms | 32 / 35 | 46 / 46 |
| Slow calls without observed GC overlap | 27 / 35 | 38 / 46 |
| Observed collection events in entire processes | 243 | 218 |

The 63.861 ms updated case was index 768. Scoring occupied 24.424 ms, decoding 6.086, sampling 7.078, encoding 10.274, writing 4.408 and replacement 5.567. There was zero observed collection overlap. A fixed amount of integer work took 208.5 µs against a median of 53.7. Other pauses did include garbage collection. Example index 748 on the other modified worker took 33.421 ms including 13.772 ms observed collection. These are overlapping measurements, so do not add collection time again.

The updated workers also saw more slow-probe observations overall. Timing comparisons cannot completely isolate source changes in these conditions. This instrumentation does **not** prove that any particular delay was caused by power limiting, heat, background applications or a scheduling decision. I did not change process priority, affinity, power plans, safety controls, heap configuration, publication rate or polling interval.

### Real transport and isolated generated clock

[Twelve trials](evidence238/poll.json) used the actual Python 200 ms latest-state poll, pipe and Node handler with isolated generated quotes at 4 Hz. Each trial covers a 12-second fixture with 49 states, entering a synthetic hold at 3.25 seconds and reporting a sale at 8.25 seconds. Per width and build this leaves 96 warm timings, including 40 held timings. The outer handler clock excludes polling wait, Python transport and separate anchor processing. With 96 values the nearest-rank p99 is the maximum. Tiny samples are sensitive to a single pause.

| Width | Warm median | Warm p95 | Warm peak | Held p95 | Held peak | Worst sale update |
|---|---:|---:|---:|---:|---:|---:|
| 150 | 2.035 → 2.368 | 11.680 → 10.133 | 50.068 → 26.145 | 7.706 → 10.063 | 12.900 → 26.145 | 6.613 → 6.519 |
| 10 | 1.865 → 1.785 | 9.991 → 8.991 | 11.174 → 11.240 | 8.461 → 6.296 | 10.683 → 10.466 | 11.174 → 6.618 |
| 8 | 1.849 → 1.706 | 21.550 → 10.547 | 49.402 → 17.148 | 19.510 → 10.547 | 45.392 → 12.144 | 5.995 → 5.510 |

**Holding a 150-row position remains an exception.** The 50.068 ms original peak was before entry, sequence 10. The 26.145 ms new peak was during the hold, sequence 42. The latter took around 7 ms in calculation, 4 ms sampling and 12 ms in snapshot work. Comparing just the two overall peaks conceals the slower held subset. The maximum updated first-state duration was 144.869 ms on eight rows against a maximum of 111.497 ms across the three original widths.

The [poll driver](../research/audits/paced238.py) checked every even sequence from 2 through 98 in each process, 588/588 in all. Eight accounts, the premium comparison and the opportunity record reached the expected final clock. There were no recorded gaps and every run had before, signal, fill and sale evidence. A generated publication is not an exchange tick. The poller reads the latest state and can skip intermediate versions if upstream publishes faster, or the worker falls behind. These results do not establish live-market completeness or the time to paint the screen.

## Correctness gates and scope

* **Uninstrumented end-to-end bursts.** 32 independent processes plus 16 alternating processes. 57,648 generated inputs total, 14,448 complete snapshot checkpoints, 34,608 warmed observations. The unmodified worker matches Doc 237 on every archived workload. Ten rows is a new case using the same reference source. For each workload, both builds matched input hashes, all eight account digests, snapshot bytes, journal bytes after verifying and normalizing only the score code fingerprint, and continuity counters. An actual source edit changes the historical cohort ID. The checksum of the original file is retained. The [harness](../research/audits/observer238.py) asserts these conditions. These repetitions exercise the same generated paths, not independent trading days.
* **Contract identity and entries.** [Observer scenarios](../tests/observer238.cjs) cover a target at rows 1, 16, 17 and 149, a missing target, conflicting IDs and a bad expiry. The held position can move to row 149. Before, signal, fill and sale evidence is compared with the old worker. A separate held-leg test checks that absent, rejected and absent-then-rejected states retain their distinct meanings.
* **Flow and seller evidence.** [Width tests](../tests/width238.cjs) compare 372 readings across 31 generated states plus full scenario results. They include ATM changes, stale quotes, invalid IDs, duplicated keys, interrupted streams and genuinely absent contracts. See [exact comparison output](evidence238/equivalence.txt).
* **Retention.** The [lifetime test](../research/audits/retained238.cjs) instruments a private script copy with weak references. It collects after 41 generated publications while keeping the worker reachable, outside every timed run. [Raw counts](evidence238/retain.json) were 6,010 → 650 quoted objects at 150, 410 → 410 at ten, and 328 → 328 at eight. The 89.2% reduction applies to this specific retained object count. It does not represent an 89% reduction in process RAM or time. Both final snapshot and normalized log matched. No forced collection in production.
* **Protected boundary.** The [boundary check](evidence238/boundary.txt) verifies the engine, feed, prediction, rules, table, config syntax, launcher defaults and 72 whole-lot affordability boundaries against 6769ee83. No change to all-in sizing, fees, entry or exit criteria, routing, order timing, allocation or book selection. The [feed test](../tests/test172_feed.py) uses 1,536 generated packets with ordered callback and recorder drain, and separately tests an overflow. It does not certify live brokerage or network delivery.
* **Regression runs.** [268 Python checks](evidence238/pytest.txt) and [29 Node suites](evidence238/node.txt) include UI and observer integrity. Node columns give the script, exit status and output line count. No historical replays, live gateway, live trading sessions or broker calls. No Git push or deployment.

## Reproduction

[Production diff from Doc 237](evidence238/delta.patch) · [Per-file source hashes](evidence238/sources.json) · [Checksums](evidence238/SHA256SUMS) · [Verifier](../research/audits/verify238.py)

Use the first command to check saved evidence, recompute the comparisons and reconstruct both the original and intermediate sources in temporary folders. Files must have the original bytes, including line endings. The following optional lines perform new generated checks using private files and a new reference folder. Fresh timings will differ. I used Windows, Node 24.22.1 and Python 3.13. The browser tests use local Playwright and Chrome via NODE_PATH and UI_CHROME.

```powershell
py -3.13 -B research/audits/verify238.py
$ref = Join-Path $env:TEMP ("doc237-" + [guid]::NewGuid())
py -3.13 -B research/audits/verify238.py --reference $ref
py -3.13 -B research/audits/observer238.py $ref "$ref/final1.json"
py -3.13 -B research/audits/observer238.py $ref "$ref/final2.json" --reverse
foreach ($n in 150,8) {
  py -3.13 -B research/audits/observer238.py $ref "$ref/a$n.json" --case $n --matched
  py -3.13 -B research/audits/observer238.py $ref "$ref/b$n.json" --case $n --matched --reverse
}
py -3.13 -B research/audits/observer238.py $ref "$ref/profile.json" --case 150 --matched --trace
py -3.13 -B research/audits/paced238.py $ref "$ref/poll.json"
node --expose-gc research/audits/retained238.cjs $ref
node research/audits/encoder238.cjs $ref
node research/audits/events238.cjs
node tests/observer238.cjs $ref
node tests/width238.cjs "$ref/apex/static"
node tests/levels237.cjs "$ref/apex/static"
py -3.13 -B research/audits/boundary229.py 6769ee83
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_gateway236.py tests/test_fast_quotes233.py tests/test_eight_observer233.py tests/test_ops169.py tests/test_recorder_24dec.py tests/test_mend_python_25dec.py tests/test171_ipc.py tests/test172_continuity.py tests/test172_feed.py tests/test_session_evidence_168.py tests/test_ideas185_account_integrity.py tests/test_opportunity234.py tests/test_premium232.py tests/test_sr_pair230.py tests/test_sr_level_books_29dec.py tests/test_install.py tests/test_snapshot237.py tests/test_live_price236.py tests/test_page_25dec.py tests/test_page188.py tests/test_ui_layout.py tests/test_live_card_25dec.py
foreach ($suite in "observer187 observer_24dec observer235 observer236 evidence194_25dec discovery234 execution234 forward234 forward_view234 sr_level_observer_29dec eight_observer233 flows171 ideas184_flows dashboard_169 mends_28dec_evening trade_view_25dec live_card_25dec live_card_prices_29dec price_frames233 observer237 levels237 ideas184_pipeline ideas184_levels ideas182_levels ideas186_levels levels_oi_25dec premium232 width238 observer238".Split(' ')) { node "tests/$suite.cjs" }
```
