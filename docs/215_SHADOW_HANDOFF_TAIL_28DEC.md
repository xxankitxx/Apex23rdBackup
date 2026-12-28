# 215 · The 3.8171 ms Shadow 24 measurement

28 December 2026, before market open. Offline generated inputs only. No replays, live connections, trading decisions or changes to start settings.

**The usual handoff became slightly faster. The long tail is unresolved.** The old figure was a maximum of 3,600 changing-input sends in [paired02](../research/audits/doc213/paired02.json). That file stores distinct percentiles for elapsed time and CPU cycles. It cannot identify the individual slow frame or prove its cause. This was a test of the optional comparison sender, outside the decision step. Doc 214 made Shadow 24 and the thread boost independent opt-ins. Neither was set in the inspected launch environment. A default launch will not run the 24 comparison pairs. This investigation did not switch them on.

## Evidence

The [new probe](../research/audits/doc215/probe.py) records every sample in a compressed CSV beside each summary. It splits preparation from publication, brackets the active send with dispatch and thread cycle readings, and records any coincident garbage collection. It uses the same scheduling priority for both conditions in each pair. It alternates the order of measurement. Timing instrumentation itself adds overhead. Samples are not new quotes. Each comparison verifies decoded metadata, ordered sequence and the whole 204,800-byte snapshot, including a changing end marker.

* [Unboosted baseline](../research/audits/doc215/unboosted.json) frame 2,218 took 18.3303 ms with two switches and a change of processor. Losing time off CPU can still dominate wall time.
* [Busy baseline](../research/audits/doc215/busy.json) frame 1 took 4.0877 ms with 3.9585 ms preparing, 8.72 million cycles and a garbage collection. This is a different pattern.
* [First iteration](../research/audits/doc215/first.json) frame 811 hit both Greek and forecast refreshes. Both versions slowed on CPU 10, without collection or a switch. Repeating with a performance-core selection in [soft1](../research/audits/doc215/soft1.json) reproduced a similar event on CPU 0. No CPU restriction was retained. A separate host sample under contention reported 761 MHz and five queued threads. That sample cannot prove thermal throttling or explain any specific historical event.
* The old stress fixture has 150 forecast entries. The engine normally requests a smaller set of nearby, executable and held contracts. Two additional tests used eight forecast entries and populated book controls.

## Changes and limits

[Sender](../research/audits/doc210/live_bridge.py) reuses the ordered JSON labels of Greek IDs but reads every refreshed value, including in-place changes. It uses an ordinary string-key serializer with the original fallback for numeric keys. Temporary forecast and instrument projections reuse growable storage. Each queued message owns its bytes before reuse. Empty controls have a shorter check that still tests trade count and prior state. Snapshot export avoids reconstructing a structured format description. There is no new dependency or change to the feed, account settings, scheduling, queue capacity or the order of acknowledgements. The isolated diagnostic explicitly opts in to the boost when requested, as required by the changed default.

Five final paired trials used the frozen [pre-change sender](../research/audits/doc215/before.py.txt) on the same inputs. Each row covers 3,600 sends per build. All times are milliseconds, before → after.

| Test | Median | p99 | Maximum |
|---|---:|---:|---:|
| [1 · changing](../research/audits/doc215/match1.json) | .452 → .414 | 1.356 → 1.362 | 3.179 → 3.996 |
| [2 · three competing processes](../research/audits/doc215/match2.json) | .365 → .338 | 1.051 → 1.076 | 2.117 → 2.395 |
| [3 · active book states](../research/audits/doc215/match3.json) | .567 → .566 | 1.717 → 1.834 | 3.271 → 2.709 |
| [4 · active, no boost](../research/audits/doc215/match4.json) | .292 → .304 | 1.960 → 2.187 | 4.803 → 3.972 |
| [5 · reversed order](../research/audits/doc215/match5.json) | .193 → .184 | 1.870 → 1.725 | 3.740 → 3.477 |
| Pooled, 18,000 per build | .386 → .372 | 1.673 → 1.672 | 4.803 → 3.996 |

All 18,000 pairs matched. The p99 was higher in four of five trials. The number over 1 ms increased from 1,153 to 1,185, and the number over 3.8171 ms rose from one to two. A lower pooled maximum cannot establish a reliable reduction in the risk of stalls. The new maximum included a thread switch. The other exceedance was the first frame during collection. Earlier experiments are also retained in the evidence directory.

An accelerated independent receiver test filled the 160-slot queue. It stopped the comparison visibly. That attempt did not retain enough evidence to isolate why the receiver fell behind. The diagnostic now includes counts and receiver errors on failure. The [repeat](../research/audits/doc215/checkrx.json) verified 1,200 messages with 41 pending at worst. The [near-cadence check](../research/audits/doc215/cadence.json) used 99 ms sleeps and 12 ms receiver polling. All 120 messages arrived, one pending at most, median 0.162 ms, p99 1.102 ms, peak 1.522 ms. The full 95 ms work budget was available. This short test cannot establish full-engine or market tick continuity. The offline regression suite passed 79 checks and matched 24 pairs against 171 original books without an engine step.

The priority change and 24-book comparison remain off by default. The earlier Breeze session and clock warnings require a current online preflight. No online readiness claim is made.
