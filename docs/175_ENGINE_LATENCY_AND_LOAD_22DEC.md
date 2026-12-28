# 175 · Engine latency at 150 options and under load

**22 December 2026 · Local build for the next start · No historical replays.**

[Measurements, version hashes and adverse cases](175_ENGINE_MEASUREMENTS_22DEC.json) · [Pair-by-pair timings and independent verifier](175_PAIRED_TIMINGS_22DEC.zip) · [Previous findings](174_HOST_SLOWDOWN_AND_ENGINE_LATENCY_22DEC.md)

## What changed for the operator

**Same-core engine p95** for 150 options was **23.94 → 21.33 ms** (-10.9%). At 26 options it was 16.05 → 15.25 ms. **Loop p95 during additional load** was **54.85 → 51.54 ms** (-6.0%). The loaded p99 was 82.12 → 77.60 ms. Over the whole seven minutes the longest loop was 171.72 → 175.91 ms.

**Verdict.** Both high-priority p95 regressions reversed in the controlled comparisons. With extra load, loops taking longer than 100 ms fell from 7 to 5 across 2,400 matched steps. The active one-second calculation, book processing and publication all improved at p95 in those minutes. All 9,000 engine pairs matched on the selected input and output checks, including 1,200 comparisons with Doc 173. Across separate tests, 120,000 generated callbacks were accounted for in order.

**What remains.** The worst 150-option step rose from 115.49 to 139.37 ms. Publication alone across all seven minutes rose from 17.42 to 18.29 ms at p95. The 26-option active second and the 256-position save had mixed results. A slower processor can still stretch overlapping work past the next 100 ms deadline. Sections 2, 3 and 5 retain the slower results.

No installed trading process was restarted. The update did not change the all-in quantity rule, the trading windows, thresholds, fee model, book roster, trigger or exit policies, account order, source subscriptions, 10 Hz engine target or 2 Hz dashboard target. No power settings, process priorities or CPU affinity were changed for the installed application. Pinning below describes private test workers only.

## 1 · The original regression

Doc 174 measured a 150-option p95 of 23.82 → 24.31 ms and a busy-machine p95 of 47.28 → 53.12 ms. Those two results came from different experiments. The first measured engine steps on the same processor core. The second included publication and exposed the two versions to different outside loads. The 256-open save also went from 67.60 to 91.84 ms at p95 in an earlier run. The tables below use a fresh copy of the installed Doc 174 build as the main control, with a separately labeled comparison against Doc 173. Absolute milliseconds from different experiments should not be subtracted from one another.

The long steps line up with bursts of work. On an active second, a step may refresh IV and Greeks, rebuild pressure and gamma, update volatility estimates, write a shared council row, run the books and dispatch several panels together. The remaining delays depend on which CPU is available, how fast it is running and when publication is due. The comparison reports elapsed engine time and main-thread cycles separately. Clock rate and scheduling can move wall time even when the computation requires fewer cycles. No temperature, power-limit or hardware fault has been established.

## 2 · Same-core engine steps

The two engines consume identical generated snapshots. The two registries warm up before the stopwatch starts. The first timed live-mode dispatch still includes first use of several display paths. Each run alternates which build goes first. The second run reverses that order so the same build does not always go first on the active seconds. Both timed calls finish before either arm hashes the result. The audit checks each interval for overlap, verifies the call order and compares input, market, book and indicator fingerprints. Each build runs 600 steps twice at each width. A generated 1.01-second time jump every sixth step exercises 100 active seconds per run. These tests call Engine.step without publication. They do not measure arrival-to-screen latency.

Doc 174 → Doc 175 in milliseconds.

| Measurement | Pairs | Median | p95 | p99 | Max | p95 change | Faster |
|---|---:|---:|---:|---:|---:|---:|---:|
| 150 · whole step | 1,200 | 6.12 → 5.65 | 23.94 → 21.33 | 40.33 → 36.53 | 115.49 → 139.37 | -10.9% | 1,017 |
| 150 · active second | 200 | 3.16 → 3.08 | 9.40 → 9.12 | 18.26 → 19.88 | 48.38 → 75.54 | -3.0% | 91 |
| 150 · books | 1,200 | 1.27 → 1.26 | 6.22 → 5.40 | 12.14 → 10.58 | 57.96 → 26.67 | -13.2% | 748 |
| 150 · market | 1,200 | 1.35 → 1.27 | 2.67 → 2.75 | 4.01 → 4.34 | 9.43 → 18.18 | +3.0% | 860 |
| 150 · pressure and gamma | 1,200 | 0.07 → 0.06 | 2.35 → 1.35 | 4.24 → 2.16 | 17.58 → 8.39 | -42.5% | 1,061 |
| 150 · pricing when active | 400 | 1.71 → 1.51 | 3.90 → 3.14 | 5.72 → 5.05 | 12.74 → 16.09 | -19.6% | 367 |
| 26 · whole step | 1,200 | 4.49 → 4.05 | 16.05 → 15.25 | 23.76 → 22.67 | 99.49 → 58.80 | -5.0% | 1,026 |
| 26 · active second | 200 | 2.98 → 2.97 | 6.26 → 7.69 | 14.33 → 11.12 | 27.67 → 20.41 | +22.8% | 105 |
| 26 · books | 1,200 | 1.22 → 1.20 | 4.44 → 3.96 | 7.33 → 7.01 | 26.99 → 25.45 | -10.6% | 734 |
| 26 · market | 1,200 | 1.26 → 1.16 | 2.27 → 2.14 | 3.29 → 3.31 | 9.47 → 14.16 | -5.7% | 948 |
| 26 · pressure and gamma | 1,200 | 0.01 → 0.01 | 0.02 → 0.02 | 0.03 → 0.03 | 0.09 → 0.23 | -0.6% | 660 |
| 26 · pricing when active | 400 | 1.03 → 0.87 | 1.81 → 1.41 | 3.53 → 2.45 | 8.90 → 4.63 | -22.0% | 375 |

**Separate direct control from Doc 173.** An additional 1,200 pairs compared the same candidate against the older tree used as Doc 174’s starting point. For 150 options, Doc 173 → Doc 175 had a step p95 of 23.10 → 20.81 ms, p99 of 36.04 → 31.10 ms and maximum of 89.09 → 87.84 ms. The revised step was faster on 1,115 of those pairs. These runs are separate from the Doc 174 comparison.

**Where the 139.37 ms step went.** Against Doc 174 the worst 150-option call was the first timed step in the initial order. Its 75.54 ms one-second calculation included 60.57 ms in the group of AVWAP-related display calls, up from 41.91 ms on the matched control. At the same index in the reverse run the full step was 36.32 → 36.53 ms. The revised reverse run peaked later at 115.72 ms, including 26.67 ms in books and 23.79 ms in the one-second calculation. The 150-option count over 100 ms fell from 3 to 2. Neither the first spike nor the opposite order justifies removing the first observation.

The 150-option pressure and gamma phase improved by 42.5% at p95 and active pricing by 19.6%. Market processing went the other way at p95, from 2.67 to 2.75 ms. The all-in decision and live quote subscription rules did not change.

A value in the last column counts matched observations where the new duration was strictly smaller. P95 is the nearest rank at 95%, so one in twenty observations can take longer. The tails and maximum are shown even where they moved in the wrong direction.

| Order reversal | Step p95, ms | Active second p95, ms | Books p95, ms |
|---|---:|---:|---:|
| 150 · initial | 25.78 → 22.58 | 9.44 → 10.02 | 6.63 → 6.23 |
| 150 · reversed | 22.26 → 20.48 | 7.94 → 8.91 | 5.66 → 4.73 |
| 26 · initial | 16.14 → 15.33 | 8.23 → 8.76 | 4.96 → 3.90 |
| 26 · reversed | 15.90 → 15.04 | 5.99 → 5.62 | 4.29 → 3.99 |

**Follow-up on the 26-option active second.** Its original 200-sample p95 got worse even as p99 fell. The slower calls included forward history, the quant view and minute updates. To check that tail I ran a distinct sensitivity case advancing generated time by 1.01 s on every step in both orders. In these 1,200 active pairs the one-second phase had p95 10.41 → 10.37 ms, p99 21.75 → 19.64 ms and maximum 49.00 → 40.36 ms. These results do not replace the original comparison. Processing every call as an active second changes duty cycle.

**Why the combined and separate directions can differ.** At 150 options, the one-second p95 was worse in both individual orders, even though its pooled p95 was slightly lower. Pooling selects a different observation from the combined distribution. The matched block range for this one-second p95 change runs from −4.51 to +4.12 ms. There is no reliable isolated speed-up claim for that phase in the same-core test. The whole step improved in both orders.

**Coverage of the 150-contract case.** The original stress fixture registers all options in the nearest expiry. Its shared council has an existing 96-column limit. A full chain in that test does not mean 150 council columns. The original test is retained for comparison, including its simplified stock weights. The separate test below generates 90 contracts in the nearest expiry and 60 in the next, uses distinct synthetic symbols and 50 positive stock weights summing to 100, and supplies five levels of changing depth, stale depth, changing OI and long spot, futures and basis histories. The full chain receives pricing work. The council continues to use only the nearest expiry. I did not broaden its contract selection, which could change decisions.

## 3 · Publication at 10 engine steps per second

Both versions started on the same monotonic schedule and exchanged CPU cores every five seconds. Every fifth step publishes. Every active one-second calculation coincides with publication in this more demanding test. The fixture includes 166 books and all four account roles. The 420-second test varies extra generated work by minute in the sequence 0, 1, 2, 0, 2, 1, 0. Each extra process checks a 512-row market and flow update against the original code for up to 65 ms per 100 ms cycle. It yields on battery, low available RAM or high CPU usage. Windows counters are measured from a separate process. No separate test suite, other benchmark or live trading process ran alongside the measured interval.

**Scope of the clock.** These isolated tests use the live-mode computation and display paths after generated setup. They open the account logs using the live policy. The harness redirects the engine's generic JSONL append helper, retaining performance records in memory and suppressing generic event, strike and decision appends. It omits a real broker, the outer feed poll, production file paths and an attached browser. The engine still performs its own internal work, including display dispatch. The concurrent test runs two versions on the host. A single application on a live feed could have a different absolute latency.

Doc 174 → Doc 175 in milliseconds.

| Measurement | Pairs | Median | p95 | p99 | Max | p95 change | Faster |
|---|---:|---:|---:|---:|---:|---:|---:|
| Whole loop | 4,200 | 13.15 → 11.73 | 47.04 → 43.56 | 77.24 → 71.29 | 171.72 → 175.91 | -7.4% | 3,437 |
| Engine step | 4,200 | 12.37 → 11.11 | 41.38 → 37.44 | 64.75 → 57.74 | 162.92 → 126.17 | -9.5% | 3,474 |
| Publication alone | 840 | 6.55 → 6.40 | 17.42 → 18.29 | 29.96 → 28.24 | 46.14 → 66.80 | +5.0% | 550 |
| Second plus publication | 420 | 33.99 → 31.94 | 86.53 → 81.87 | 114.45 → 107.74 | 171.72 → 175.91 | -5.4% | 296 |
| Books | 4,200 | 2.39 → 2.31 | 9.07 → 8.06 | 16.38 → 14.11 | 31.40 → 33.59 | -11.1% | 3,180 |
| Active second | 420 | 7.19 → 6.89 | 21.02 → 19.10 | 40.94 → 35.03 | 48.23 → 51.30 | -9.1% | 277 |
| No extra worker | 1,800 | 7.77 → 6.93 | 23.63 → 21.85 | 48.14 → 41.49 | 171.72 → 175.91 | -7.5% | 1,459 |
| One worker | 1,200 | 15.52 → 14.02 | 45.47 → 42.72 | 70.15 → 64.00 | 119.52 → 107.74 | -6.0% | 1,003 |
| Two workers | 1,200 | 20.70 → 18.22 | 62.47 → 57.99 | 87.01 → 79.93 | 154.10 → 126.07 | -7.2% | 975 |
| All loaded intervals | 2,400 | 17.90 → 15.91 | 54.85 → 51.54 | 82.12 → 77.60 | 154.10 → 126.07 | -6.0% | 1,978 |
| Publication in loaded minutes | 480 | 9.07 → 8.79 | 22.30 → 20.64 | 37.02 → 28.50 | 46.14 → 36.94 | -7.4% | 305 |
| Both helpers, publication only | 240 | 10.32 → 10.05 | 24.77 → 22.60 | 37.02 → 31.97 | 45.97 → 36.94 | -8.7% | 150 |

| Minute | Load workers | Loop p95, ms | Loop p99, ms | Longest, ms | Over 100 ms |
|---|---:|---:|---:|---:|---:|
| 1 | 0 | 21.11 → 19.20 | 38.14 → 38.84 | 98.17 → 175.91 | 0 → 1 |
| 2 | 1 | 41.66 → 38.44 | 58.58 → 54.34 | 85.90 → 78.85 | 0 → 0 |
| 3 | 2 | 57.91 → 52.72 | 74.54 → 71.49 | 90.41 → 93.63 | 0 → 0 |
| 4 | 0 | 23.74 → 22.29 | 50.64 → 41.49 | 171.72 → 152.05 | 1 → 1 |
| 5 | 2 | 67.47 → 62.59 | 95.83 → 87.11 | 154.10 → 126.07 | 6 → 1 |
| 6 | 1 | 48.17 → 45.67 | 77.75 → 79.36 | 119.52 → 107.74 | 1 → 4 |
| 7 | 0 | 26.55 → 23.21 | 51.68 → 47.12 | 125.22 → 117.98 | 2 → 1 |

**Variation by minute.** Whole-loop p95 was lower in each of the seven minutes. The 100 ms overruns did not improve in every minute. Minute five improved from six overruns to one, and minute six deteriorated from one to four. In the 2,400 loaded steps, the worst duration fell from 154.10 to 126.07 ms. Across the entire run, the worst revised step occurred in the first minute.

**What counts as late.** A timed loop includes the engine step and the publication when due. Generation, input hashing and comparison work are outside the stopwatch. The CSV also records time from the scheduled deadline through completion, including any wake-up delay and quote construction. A late step is still processed in this test. The production engine reads the latest shared state and can observe several intervening updates as a single current quote. A normal average or zero recorder drops cannot guarantee that no transient opportunity will be missed.

The two helpers completed 29,443 additional paired market and flow checks. 83 host frequency samples overlapping the run spanned 510–1729 MHz with median 745 MHz. Those estimates describe host intervals and cannot resolve individual steps. The two engines' measured start times differed by 4.00 ms at p95. The main thread used fewer cycles on 3,813 of 4,200 engine steps. Per-step p95 was 79.48 → 72.29 million cycles. The largest sampled process working sets were 372.4 and 371.8 MiB, including retained benchmark history.

The whole loop exceeded 100 ms 10 → 8 times and exceeded 300 ms 0 → 0 times. Including the generated workload setup and wake-up delay, 21 → 14 completions crossed the next 100 ms deadline.

**The largest pause.** The revised loop at generated index 151 took 175.91 ms. The top-level publication timer measured 66.80 ms of that duration. The instrumented body of the publication used 66.17 ms elapsed and 31.25 ms of reported thread CPU time. Its four phases took 4.94 ms for display rows, 23.67 ms for state assembly, 22.56 ms for slower-changing fields and 15.00 ms for encoding and writing. The caller and internal timing scopes differ slightly. That same step spent 25.02 ms on the ideas board. This event was outside the helper intervals. Scheduling or waiting accounts for part of the elapsed time. These counters do not say which thread or device caused it.

The average reported frequency in the two busiest minutes was about 580 MHz in each. For 2,598 scheduled pairs falling in host samples below 1 GHz, whole-loop p95 was 54.12 → 49.52 ms. In the 1,552 pairs in samples from 1 to 2 GHz it was 21.81 → 20.26 ms. The initial interval without a valid reading is excluded. This is an association, with different active work across intervals. No fixed processor frequency was set.

**Variation.** I resampled matched blocks 1,000 times, keeping paired observations together. Approximate central 95% ranges for the change in p95 were -3.87 to -1.60 ms for 150 options, -1.42 to -0.19 ms for 26 options, -5.18 to -1.81 ms for the full timed loop and -5.87 to -1.70 ms during extra work. The engine comparison uses blocks of 60 calls. The paced test uses 100 calls per block. Negative values favor the revision. A range crossing zero leaves the sign uncertain. These ranges describe variation inside these tests only. They cannot remove a long host slowdown or turn one machine into independent sessions.

## 4 · Where the time went and what the code now does

| Area | Change and safety boundary |
|---|---|
| [Option rows, history and IV](../apex/engine_main.py) | Rebuild each row from its current metadata, exchange time, print and Greeks. Reuse only rounded bid and ask when both prices match. Signed zero is recomputed. Bisection still checks both edges of the price window on each call. Price extrema are reused only for the same history and slice and discarded after an update or restore. |
| [Greek solver](../apex/greeks.py) | Use typed views for double inputs and hoist constants. The strike and side arrays belong to the registry plan. Missing and duplicate parity legs keep the general path. No different root-finding tolerance or probability model was introduced. |
| [GEX](../apex/engine/gex.py) and [pressure](../apex/engine/levels.py) | For a grid needing only gamma, avoid computing unused Greeks. Keep full calculations for exceptional input and strict floating-point policies. Select an exact integral quartile on a private array where valid. Preserve percentile interpolation for other ranks. The usual one or two positive IVs per strike avoid many tiny mean calls. |
| [Quant view](../apex/engine/quantview.py) and [barriers](../apex/quant/passage.py) | Reuse matching scalar calculations within one call and evaluate both barrier directions together on the eligible default grid. Preserve each direction's summation order and keep the original exceptional and boundary paths. |
| [Stock signals](../apex/engine/domino.py), [flow](../apex/engine/flow.py) and [market](../apex/engine/market.py) | Share the raw stock moves between learning and scoring within a snapshot. Apply updated scales before scoring. Reuse the eligibility masks and total quantities. Bypass classification work only when no row can qualify. Keep exchange prints separate from midpoint pricing, preserve history tie rules and retain all rows. |
| [Council](../apex/engine/council/__init__.py) | Write the same per-second values through local row views. Preserve carry-forward, zero, NaN, explicit missing age, duplicate contracts and first-error order. Tests caught issues with Decimal NaN, malformed input and replaced mapping columns. General mappings still read fields in their original order. |
| [Book processing](../apex/engine/paper.py) and [conductor](../apex/engine/conductor.py) | Reuse identical reason strings only with matching inputs in the current step, reduce gain-window overhead and avoid sorting an empty trigger list. Do not cache the decision itself. The account sees the same entries, exits and waiting states in the constructed cases. |
| [Panel indicators](../apex/engine/indicators.py), [premium comparisons](../apex/engine/revisit.py), [money map](../apex/engine/moneymap.py), [side watch](../apex/engine/sidewatch.py) | Avoid repeated construction of missing columns and candle, comparison and strike-grid work. Keep the same source rows, timing and minute boundaries. |
| [Shadow display](../apex/engine_main.py) | A single writer handles the replaceable shadow display in order. After a stall, at most two frames wait beyond the active one. A recovery message counts superseded display frames. Neither quote recording nor account persistence uses this queue. Cache reset on session, book-map or champion change prevents yesterday's same-count trade summary appearing today. |
| [Publication](../apex/engine_main.py) and [dashboard](../apex/static/app.js) | Reuse field views for a single publication. Reuse unchanged book-row markup only when the scale, champion and row inputs match. A scale change rebuilds all widths. The screen layout is unchanged. |

## 5 · Saving the portfolio

The snapshot still captures immutable strings synchronously. An open trigger can remain a separate string chunk instead of being copied repeatedly. One or two scalar differences may be substituted only after checking ordered keys, value identities and unambiguous JSON field boundaries. Larger changes, nested data and unusual objects fall back to ordinary encoding. An empty malformed position can no longer reuse a flat header. Trade revision checks, full saves, atomic replacement and recovery remain in place.

| Open / closed | Observations | Latest exit revised | Cold ms, one pair | Warm median ms | Warm p95 ms | Warm max ms |
|---|---|---|---:|---:|---:|---:|
| 100 / 1500 | shared scalars | No | 160.59 → 133.91 | 10.83 → 10.09 | 20.68 → 28.96 | 34.63 → 29.82 |
| 100 / 1500 | shared scalars | Yes | 258.79 → 130.61 | 26.83 → 25.94 | 185.72 → 106.78 | 231.57 → 110.92 |
| 256 / 0 | shared scalars | No | 246.87 → 48.76 | 22.00 → 21.22 | 76.46 → 77.63 | 115.55 → 100.10 |
| 256 / 0 | distinct | No | 106.68 → 107.88 | 21.60 → 20.81 | 43.54 → 39.63 | 68.60 → 64.06 |
| 100 / 1500 | distinct | Yes | 643.77 → 562.07 | 21.97 → 21.09 | 89.98 → 80.99 | 146.52 → 137.19 |

Each engine owns its own Book and ClosedTrade instances in the corrected test. The older harness gave both engines one build's ClosedTrade class, which could bypass a fast path guarded by exact type. Earlier comparisons of closed-history timings need that qualification. The shared 256-position case has many repeated scalar objects. The distinct version changes the values by position. Both remain synthetic. These capture timings exclude the disk write and final replacement.

**Longer save check.** I reset both builds’ caches at the start of each block and alternated which build went first. Every cold and warm joined JSON string matched in the following 816 pairs. The first trial above used 22 warm pairs with histories and 50 warm pairs for each 256-open case. The longer trial below uses 16 warm pairs after each cold pair.

| Open positions | Cold pairs | Cold median ms | Warm pairs | Warm median ms | Warm p95 ms | Warm p99 ms | Faster warm pairs |
|---|---:|---:|---:|---:|---:|---:|---:|
| 256 shared scalars | 12 | 100.88 → 20.70 | 192 | 21.20 → 19.92 | 52.46 → 55.32 | 117.63 → 78.45 | 135 |
| 256 distinct | 12 | 127.18 → 121.01 | 192 | 23.08 → 21.22 | 56.90 → 63.96 | 96.21 → 99.33 | 132 |
| 12 distinct with larger hold samples | 24 | 10.60 → 10.52 | 384 | 1.67 → 1.62 | 5.81 → 5.62 | 18.35 → 18.41 | 282 |

**Does the longer tail reflect more computation?** A further 544 matched captures ran on one core with Windows thread cycle counters, covering 32 cold and 512 warm pairs. All bytes matched. The revision took fewer cycles on 405 warm pairs. Cyclic garbage collection did not start during any warm timed call. With shared scalars, warm p95 fell from 53.88 to 47.28 ms. With distinct values it rose from 37.11 to 39.54 ms even as median thread cycles fell from 49.26 to 46.79 million and p95 cycles fell from 59.17 to 58.92 million. The p99 cycles there rose from 71.46 to 79.51 million. The experiments support a lower typical capture cost. The 256-distinct p95 remains unresolved. The data cannot assign that change to one function or to the OS. The engine still verifies every mutable position before handing a snapshot to the writer.

In an additional 135-frame shadow-display exercise the files matched after normalizing the test clock. With 165 books, each holding a position and 12 closed records, warm dispatch p95 measured 23.30 → 0.93 ms. Through file replacement it was 26.83 → 8.87 ms. These arms ran separately, so the result is descriptive. The assertion covers the contents of all 135 frames.

## 6 · What was verified

The first two checks held a separate display publication incomplete while generated packets reached the socket callback. The real bounded recorder queue was deliberately left to accumulate 30,000 packets, then drained through its normal serialization loop into a memory buffer. This isolates queue and publication behavior.

* **Burst delivery.** 30,000 callbacks were accepted and 30,000 records matched in order with no packet errors or recorder drops. The recording queue drained to zero. The display writer was interrupted for 2.581 s. The reader rejected 608 incomplete publications. Quote rows still being written were withheld on 0 checks, with zero unresolved at the final read.
* **Paced delivery.** 30,000 callbacks were accepted and 30,000 records matched in order with no packet errors or recorder drops. The recording queue drained to zero. The display writer was interrupted for 12.886 s. The reader rejected 3,310 incomplete publications. Quote rows still being written were withheld on 1 checks, with zero unresolved at the final read.
* **Real compressed files and restart.** A separate 60,000 generated callbacks exercised the actual asynchronous gzip writer with a private output directory. The two back-to-back recorder instances claimed parts 1 and 2. Both contained the correct header, 30,000 exact payloads with their receive times in order and the correct 30,002-line footer. Both closed cleanly with zero errors, drops and final backlog. Sampled queue peaks were 20,947 in the burst and 31 in the paced run. Stop and drain required 322 ms and 245 ms. The proof checked the files directly. It did not feed them back to the engine.

* **Position and account checks.** The constructed keep, decline, expiry and fallback cases matched Doc 174 on the selected entry and exit timestamps, strike, option side, prices, quantity, source, plan, P&L, ending capital and reason fields. They used conductor, trial_summit, trial_plan_pressure and trial_entry. A keep, expiry or fallback path generated four closed events per scenario. The decline case preserved two open positions and two declined entries. These fixtures exercise accounting, including the existing all-in quantities. They cannot predict actual fills.
* **Numerical comparisons.** The independent reviewer matched 3,256 generated checks including barrier cases, Greek solves, GEX, pressure, history boundaries, option rows and worker calculations. The final council check covered 1,500 generated rows at two chain widths and 10,008 strike means. The market check compared 1,760 updates with changing depth, unavailable and stale quotes, reset histories, clock reversal, unavailable stock coverage and scale changes. It digests the results after each update. These comparisons cover the inspected outputs. They do not prove equivalence for every possible input.
* **Automation.** 518 focused Python checks, 62 additional cases, 11 save tests and 19 JavaScript suites passed. Groups can overlap. Four account scenarios, a separate startup check, recorder-child loss and restart, file faults, display shutdown and offline Chromium checks ran separately. Two baseline test assumptions were obsolete and the revised tests explicitly check the enriched pivot fields and the money-map markup independent of line endings. The legacy voice fixture missing in the isolated harness was supplied from the repository. The test passed. No legacy test was silently counted as passing.
* **UI.** Call and put holdings were rendered from generated inputs in offline Chromium. The corrected pre-change control and the candidate both kept the hidden canvas at 144 physical pixels across eight size changes. The first comparison script still expected the old 36,864-pixel bug on the control. The corrected assertion requires both builds to stay at 144. Browser logs were clear. The Node comparison also exercised 95 changing frames against fresh markup. This checks rendering behavior on constructed inputs, not live data availability.
* **Worker failures.** Under a forced 1,000-frame display stall the pending queue stayed bounded. The tested worker recovered after a refused replacement, disk errors and a broken logger. A permanently blocked OS write can outlive the one-second shutdown wait. It is a daemon handling the display only. Account saves keep their own completion checks.

## 7 · Evidence against overclaiming

The work used twelve agents in four groups, up to three at once, and a separate integration pass. The initial review and experiments were isolated. Integration required matching source hashes, matching outputs, clean test results and no active application. None of the earlier pilot timings was pooled into the final comparisons.

| Earlier check | Adverse observation |
|---|---|
| First 330-step timed pilot | Loop p95 17.09 → 18.30 ms. Each arm spent unequal time on the two cores. |
| 600-step 150-option development pair | Whole-step p95 19.57 → 18.15 ms, but active second p95 5.87 → 6.90 ms. The slowest seconds included panel dispatch. |
| 600-step split-expiry pre-release run | Loop p95 27.02 → 27.50 ms. Two revised loops exceeded 100 ms against zero in the original. That trial changed cores only once and both stalls occurred before the swap. |
| Unchanging option-row microtest | Rebuilding the full row from fresh metadata cost more on entirely static calls. Stable 150-row p95 was 290 → 447 µs. A changing off-grid quote test improved from 2,020 to 1,157 µs. The two cases cannot substitute for the whole engine. |
| Publication-only microtest | A 160-pair run improved p95 8.27 → 8.18 ms but p99 rose 13.98 → 21.74 ms. A 26-option run also had slightly worse p95. |
| Recalculation of changed histories | Encoding heterogeneous records still has substantial cold cost. A cash or fill decision was never deferred to improve the score. |

The same number of closed trades can still mask unusual, unsupported in-place edits to a historical trade in an otherwise unchanged same-day dashboard map. The flat-book serializer also assumes rule dictionaries are not mutated in place during a running session and fired episode IDs are append-only. I found no such edits on the trading path. The new code does not attempt to support arbitrary live rule edits.

## 8 · Verification and provenance

The isolated baseline used 452 inputs. The local readback verified 463 files, including 31 updated or added paths. The machine-readable report gives pre/post hashes per changed file. The aggregate fingerprint covers the selected source and test tree. It is not a Git commit ID.

* Original tree `1576a075f978ab86c572c96bb19c23e3b85a86d30f31a63a5aa08bfa9eacefd4`
* Installed and tested tree `7ec03c68836d4a6fc3b2fe7e27d54fd4b1f040c7123b02d5af63520a974f63ca`
* Timing archive SHA-256 `59fb0276aa3d14baf8aa4ccb8d85d08d941312b6a59a3289ed010a2db0179456`

The archive contains selected CSV fields for both arms, raw timing and phase boundaries, fingerprints, twelve reviewer notes and the workload drivers as text. The individual notes describe isolated work at different stages. The measured build hashes and final comparison in this report take precedence. Extract it and run **python verify_results.py** inside that folder to recompute the main percentiles and paired counts. The verifier reads only the timing CSV and the two save-result JSON files and never imports the application. The hashes identify the files and outputs measured here. They cannot establish that a broker delivered every market packet.

No market replay, historical tape, live order, broker login, Git push or change to the live account was used to establish these results. The evidence supports the measured scope only. It provides no guarantee of profit, no guarantee of zero future stalls and no claim that every intermediate market state reaches the decision loop.
