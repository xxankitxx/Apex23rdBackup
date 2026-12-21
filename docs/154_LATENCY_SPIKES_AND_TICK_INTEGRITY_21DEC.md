# 154 | Why the engine stalled on bursts of trades

**21 December 2026 · pre-market · paper engine**

Five of the six intraday stalls over a second on Friday occurred when many books requested entries on the same snapshot. The sixth occurred on the following fill step of a different group. In each case, book processing dominated the step. The most expensive work repeated **per book** even when dozens chose the **same one or two options**. Document 153 measured ordinary cycles with positions already open. That test could miss this failure mode.

I changed how the engine prepares entry evidence, copies positions and writes account logs. I kept all accounts, signals, priority, entry and exit rules, all-in sizing, timing gates, next-print policy and the 100 ms live sampling target. In three paired tests with 60 simultaneous requests, the median trigger step fell from **120.7 to 47.9 ms** and the largest observed step fell from **183.8 to 81.1 ms**. This is an isolated workload on this PC. It does not establish a live upper bound.

[Measurements, profiles and hashes](../research/audits/doc154/measurements.json) · [Exact production changes since the start of this investigation](../research/audits/doc154/changes.diff) · [Regression cases](../tests/test_burst_21dec.py)

## Friday's six stalls

I joined the market timestamp in [engine.log](../data/logs/engine.log) to trigger and fill times grouped by exact entry timestamp in the [saved books](../data/paper/2026-12-18.json). Each group below has a single underlying trigger time. The count is the number of saved fills, so rejected or expired requests are absent. Mirrored accounts are included. Elapsed time from signal to fill includes waiting for an eligible observation.

| Market time IST | Step ms | Books ms | Event at that second | Fills | Contracts | Trigger → fill | Delay s |
|---|---:|---:|---|---:|---:|---|---:|
| 09:50:11 | 1,173 | 1,034 | Trigger | 56 | 2 | 09:50:11 → 09:50:12 | 1.19 |
| 11:35:27 | 1,525 | 1,426 | Trigger | 63 | 2 | 11:35:27 → 11:35:28 | 1.53 |
| 12:03:17 | 1,049 | 872 | **Fill** | 48 | 1 | 12:03:16 → 12:03:17 | 1.14 |
| 12:25:10 | 1,623 | 1,529 | Trigger | 54 | 2 | 12:25:10 → 12:25:12 | 1.64 |
| 13:36:03 | 1,003 | 734 | Trigger | 13 | 1 | 13:36:03 → 13:36:04 | 1.01 |
| 14:39:15 | 1,087 | 936 | Trigger | 48 | 1 | 14:39:15 → 14:39:16 | 1.10 |

At 12:03:17, Conductor took 308 ms, preparing the trade save took 290 ms, commentary took 98 ms and publication took 91 ms. Several of these timings are nested. A background writer still needs a consistent snapshot prepared on the engine thread. Reducing only computation at the trigger would leave this second source of latency.

A separate **82.75 s** event at 15:46 spent 82.681 s in day processing after trading. The changes here leave the end-of-day saving and learning sequence intact. That duration remains a shutdown concern.

Across 374 minute records from 09:16 inclusive to 15:30 exclusive, [perf_2026-12-18.jsonl](../data/logs/perf_2026-12-18.jsonl) contains 204,425 steps, 1,898 above 300 ms and six above one second. Book work exceeded 250 ms in 73 minutes and the once-per-second work did so in 59. Shadow save preparation reached 552 ms and exit-state preparation reached 395 ms. Those are maxima for individual phases in a minute. The old data cannot attribute all 1,898 events to the same cause.

## What changed

1. **Entry calculation.** A profiler run on 393 requests attributed 2.164 of 2.197 seconds of request time to the trigger snapshot. The old peer calculation repeatedly walked and sorted closed trades. The expensive premium outcome calculation ran 393 times. With the change it ran 12 times for the same 393 requests. Profiler overhead is substantial, so I report separate unprofiled timings below.
2. **Scope of reuse.** [Engine](../apex/engine_main.py) creates a fresh cache for each book pass and a separate one for the forward-as-spot view. [Weather](../apex/engine/weather.py) keys on direction, time, spot, contract, price, bid, ask, Greeks, IV and age. [Peer totals](../apex/engine/weather4.py) check open positions and trade list changes during the pass, exclude the requesting book, preserve the generated/twin rules and maintain the original order for tied exits. This relies on the fixed book roster, unchanged snapshot and append-only closed-trade history during a pass. Book-specific trigger reasons, agreement, own history, request logs, [save state and lineage](../apex/engine/weather5.py) are still calculated at the individual request.
3. **Fill work.** In a 60-request test, 34 accounts copied owner positions. [Conductor](../apex/engine/conductor.py) now creates a fresh entry record for every account, copies immutable values directly and deep-copies nested evidence with the rest of the position. Calls into Python's deep-copy routine on the profiled step fell from 40,154 to 12,886. Nested values remain independent across accounts.
4. **Logging.** A live Conductor now reuses its own daily append handle and explicitly flushes each batch on the step. All 39 account logs remained byte-identical in the controlled runs. Handles close on day change, end of day and clean stop. Write errors close the handle and retain the existing retry buffer. On Windows, an open log may need to wait until shutdown for renaming or deletion. As before, a flush is not a disk durability guarantee. The books saver, save intervals and restart policy are unchanged.
5. **Panel writer.** [indpanel.py](../apex/engine/indpanel.py) encodes each panel in one pass and writes the result to the same temporary file with the same replacement policy. The 138-row panel was byte-identical at 120,842 bytes. Median isolated write time fell from 15.64 to 4.28 ms in 15 alternating pairs after warm-up.

## How the comparison worked

All benchmarks used an isolated data directory, private shared memory and the launcher policy defaults. No broker connection, recorded-day replay or order submission was required. The comparison uses a copy of the source at the start of this investigation. Earlier uncommitted work is in both versions.

**Trigger work under afternoon-like history.** The [burst harness](../research/audits/doc154/burst.py) uses the 162 Friday books, their histories closed before 12:20, the nine largest group sizes (63, 56, 54, 51, 48, 48, 31, 29, 13), original book names, sides and reasons. It maps relative strikes to synthetic contracts. It requests entries directly, simulates the next eligible quote at +100 ms, and separately times creation of the immutable save chunks. It excludes the disk write. This stresses the observed work pattern without reconstructing the day or testing signal selection.

| Milliseconds, median of three run statistics | Before median | After median | Before p95 | After p95 |
|---|---:|---:|---:|---:|
| Prepare entry requests | 144.51 | 22.68 | 174.58 | 33.62 |
| Fill source books | 13.84 | 14.57 | 19.99 | 19.48 |
| Prepare save chunks | 10.72 | 10.94 | 14.86 | 14.17 |
| Combined work across stages | 170.26 | 48.52 | 208.19 | 66.47 |

Each run contains five measured rounds after one warm-up round. Across all 135 measured groups, 96 original trigger batches exceeded 100 ms and zero updated batches did. The combined row spans different engine steps. Isolated source fills and save preparation had slightly higher medians. The checksum of positions, conviction, trigger records and agreement counts matched in every pair, excluding only four volatile saver fields.

**Concurrent feed and engine.** The [packet harness](../research/audits/doc154/packets.py) runs the real packet parser, shared table and compressed recorder in a second process. It sends bursts of ten packets to 128 spare rows while 46 deterministic instruments drive the engine. It injects 60 simultaneous signals, leaving pending orders, fills, other books, account processing, publication and the saver in place. It times the engine tick, excluding quote generation, scheduling sleeps and the production supervisor. The simulator clock advances by 100 ms per iteration, including when the prior step exceeded its budget. These are computation times. Live waiting times and prices can differ.

| Rate and run | Before trigger ms | After trigger ms | Before fill ms | After fill ms | Before max ms | After max ms |
|---|---:|---:|---:|---:|---:|---:|
| 1,000/s, pair 1 | 110.05 | 47.89 | 71.81 | 81.14 | 110.05 | 81.14 |
| 1,000/s, pair 2 | 120.73 | 40.45 | 83.62 | 57.05 | 120.73 | 57.05 |
| 1,000/s, pair 3 | 183.76 | 57.33 | 105.41 | 79.25 | 183.76 | 79.25 |
| 3,000/s, one extra pair in reverse order | 121.86 | 69.90 | 145.38 | 62.96 | 145.38 | 69.90 |

All three 1,000/s pairs used 15,000 packets and 151 engine ticks per run. The faster-rate pair used 30,000 packets and 101 ticks per run. **Every packet matched its input in sequence, every row count matched, no recorder drops or unresolved torn snapshots were observed, and each run filled 60 of 60 requests on the next eligible test snapshot.** The median per-run p95 at 1,000/s changed from 11.63 to 11.49 ms. Most of the gain is concentrated in bursts. Fill time improved less consistently, including one slower run.

**State comparison and an existing clock dependency.** With ordinary wall-clock publication, an initial comparison differed. A repeat with full state dumps isolated one value, `conductor.pos.best_prem`, at 97.7111534872 versus 97.7089847866. The prior build and the updated build each produced both results across repetitions. The dashboard publisher writes a sampled peak back to the position every half second. For controlled comparisons, I scheduled the normal twice-per-second publication on identical simulated ticks in both versions. The comparison retained the peak fields. All 166 saved book states and 39 account logs then matched for each pair. I excluded `save_pending_s`, `save_last_ms`, `save_ok_age_s` and `save_lag_n` from the book digest because they measure background timing. The publisher's production behavior is unchanged. This existing dependency means differing wall-clock schedules can still produce different stored peaks.

**What “no ticks missed” means here.** Friday's [feed log](../data/logs/feed.log) reports 4,060,157 recorded lines, zero drops and zero bad packets. That only covers data received locally. The separate traded-row check passed 10,000 prints through [apply_packet](../apex/feed_core.py) on the active option in 100 batches of 100. Both versions recorded every tested packet in order and read the latest quote correctly 100 times. On the tested fill batch, the first premium was ₹97.15 and the last was ₹97.90. The existing [fill logic](../apex/engine/paper.py) used ₹97.90 in both versions. The engine sees the latest quote on each snapshot. The recorder can capture intermediate prices that the strategy never evaluates. I added no packet filter, skipped step, quote throttle or altered fill policy. An action on every exchange print would require different execution semantics. A feed outage, a queue overflow or a host stall remains possible.

## Remaining risk under live load

The laptop slowed down across multiple unrelated phases for long stretches on Friday. I matched local Windows Kernel-Power event 105 changes to the wall time at the end of each minute record. I excluded minutes within 120 seconds after a change or 30 seconds before the next. The two groups are observational and differ in time of day and workload.

| 18 December power state | Stable minutes | Median of minute p50 | Median of minute mean market update | Steps over 300 ms |
|---|---:|---:|---:|---:|
| Plugged in | 269 | 47.7 ms | 12.7 ms | 1,816 / 142,935 |
| Battery | 88 | 8.6 ms | 2.0 ms | 21 / 52,017 |

A similar association appeared on 14–17 December. The direction reversed on 3 and 9 December. The evidence cannot establish heat, firmware limits, power settings, other applications or CPU scheduling as the cause. I left power settings and process priorities alone. There is no basis here for trading on battery power as a fix.

The live minute file now includes `tail.over100`, `tail.over300_by_phase` and up to five worst steps above 300 ms. Each sample ties elapsed time to main-thread CPU time, trigger calculations and reuse, feed counter movement, torn rows and phase durations **on that same step**. Inspect the dominant phase first, then its nested details. Wall time far above thread CPU suggests waiting, contention or scheduling. CPU near wall time points toward expensive work or low throughput. Windows thread timing is coarse. A feed counter increase says updates arrived during computation. It does not count skipped decisions.

## Verification and reproduction

- **512 passed, one expected failure, one unexpected pass, one warning** in the selected regression suite. The expected failure concerns the absent CI workflow. A timing-sensitive shared-row retry test passed despite its expected-failure marker. The complete test selection is in the measurements file.
- [Independent parity checks](../research/audits/doc154/parity.py) matched 648 peer outputs across 162 books, two directions and two position states. 1,237 copied ledger trades with trigger evidence matched standard deep copies. The earlier [700-step four-account benchmark](../research/audits/doc153/engine_bench.py) retained its prior decision digest `aebcf0cd9e0b71d16f05516c507f4de1c7734e8df69cd02029fc487483545679`.
- Local launcher defaults, all four policies, paper-only mode, next-print fills, static trigger checks and the dashboard port passed. The champion remains Advanced Entry + Exits + Pressure. Original Summit, Exits + Pressure and Advanced Entry run alongside it. The fresh Breeze session and broker preflight remain unverified. No live process was started. The full recorded-day replay stays scheduled separately.

Run from the repository root with Python 3.13. For the baseline, use a disposable source tree with the earlier `apex` directory. The reverse patch in the evidence folder applies to the measured post-change files. Only reverse it in a disposable copy. Pass the directory containing that earlier `apex` folder as `--source` to the first two scripts for baseline runs. Use `--wall-publish --dump` to inspect the original scheduling dependency. Profile runs are separate from timing runs.

~~~powershell
$out = Join-Path $env:TEMP ("apex-latency-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $out
py -3.13 -B research/audits/doc154/burst.py (Join-Path $out 'burst.json') --repeat 5
py -3.13 -B research/audits/doc154/packets.py (Join-Path $out 'packets.json')
py -3.13 -B research/audits/doc154/packets.py (Join-Path $out 'active.json') --count 3400 --active
py -3.13 -B research/audits/doc154/packets.py (Join-Path $out 'fast.json') --count 30000 --hz 3000
py -3.13 -B research/audits/doc154/parity.py (Join-Path $out 'parity.json') --source $priorRoot
~~~

The final command uses `$priorRoot` for the earlier source directory. The packet bench uses synthetic packets. The burst and parity scripts read the local 18 December ledger. Timing varies with laptop load. The measurements include the raw run summaries and source hashes so the results can be checked independently.
