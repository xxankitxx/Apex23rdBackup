# 216 · Why the pre-open handoff reached 4.95 ms

28 December 2026 · ApexOptions · Shadow 24 · IST

**Decision impact.** The peak came after the engine completed its decisions. Frame 1,492 left 60.50 ms of work budget. No comparison handoff had pushed a cycle through its deadline by the observation below. The higher reading persisted on the panel because it records the maximum since launch.

**Status.** Two sources of avoidable delay in the comparison sender have been addressed on disk. This morning's running Python processes still have the old code loaded. No restart, hot patch, power change, process priority change to a live service, trading change or replay was performed. There is no live before/after performance claim.

## 1. What changed on the laptop

The earlier high was 1.5647 ms at frame 1,281. Frame 1,492 set 4.9457 ms, an increase of 3.3810 ms. There is no old per-frame stage trace for frame 1,281. The difference cannot be assigned entirely to one stage.

| Frame 1,492 | ms | Interpretation |
|---|---:|---|
| Work before comparison | 29.5497 | 95.0000 minus the budget reported at handoff start |
| Remaining before comparison | 65.4503 | Already reflects the decisions, saves and any dashboard publication |
| Preparation | 4.6078 | 93.2% of handoff. Includes health checks, queue check, book inspection and encoding |
| Publication to private ring | 0.3379 | Message and snapshot copy through publication of the sequence |
| Handoff total | 4.9457 | Preparation plus ring publication |
| Work through publication | 34.4954 | Excludes subsequent statistics and bookkeeping |
| Remaining at publication | **60.5046** | Before the 95 ms work target within the 100 ms cycle |

The separate 0.6313 ms maximum excess concerns a step that was already late. The recorded startup step took 995.45 ms, including 845.50 ms in day setup. This was the only step over 100 ms in the first 23,683 completed log observations through 08:53:30. The comparison's 1,044.7 ms maximum input age is also a different measurement. That clock starts at the engine's observation, before engine work and worker pickup.

**When it happened.** The old header preserved a sequence number and no timestamp. The first two engine log buckets contained 385 and 597 steps. Frame 1,492 falls at position 510 of 597 in the next bucket if one handoff was made per step from startup. Interpolation between 08:15:30.181 and 08:16:30.118 gives about **08:16:21.37**. The earlier observation of 1,303 frames at 08:16:02 is consistent with this estimate. That bucket's slowest one-second observer pass occurred on a 34.989 ms step at 08:16:21.361. The times fit, but the log does not contain a direct sequence-to-clock join. No specific thread switch, garbage collection, Greek refresh or worker check is proved for this frame.

## 2. Evidence for a broad slowdown

Join the engine and host JSONL files in `data/logs` for 2026-12-28 on `monotonic_minute`. The host samples are interval measurements of the whole laptop. They cannot identify the instantaneous speed of the engine thread.

| Engine interval start | Host median MHz | Steps | Engine median ms | p95 ms | Max ms |
|---|---:|---:|---:|---:|---:|
| 08:14:30 | 2,231 | 597 | 2.55 | 14.49 | 54.33 |
| **08:15:30** | **527** | **597** | **16.62** | **43.67** | **83.24** |
| 08:16:30 | 477 | 597 | 11.95 | 38.74 | 69.02 |
| 08:20:30 | 2,832 | 598 | 1.82 | 3.64 | 6.13 |
| 08:52:30 | 2,976 | 598 | 1.93 | 3.77 | 28.13 |

- All 12 samples in bucket 1536 were on AC. At 08:16:25.775, several seconds after the estimated peak, the host reported 402 MHz, 88.0% busy, a processor queue of 13, 4,767 MB available and 0.247 ms disk latency. The minimum frequency is a nearby observation. The reason Windows reported such a low frequency remains unknown.
- The engine's reported average market phase rose from 1.371 to 5.919 ms, books from 0.867 to 3.788 ms, Greeks from 0.272 to 1.191 ms and dashboard publication from 0.455 to 1.904 ms. The slowest book and dashboard events were at different times. Adding their maxima would overstate the cost of one cycle.
- Across 38 complete post-startup intervals, buckets 1535–1572 inclusive, 22,700 steps, the median of the minute p95s was 38.74 ms in the three intervals at or below 1 GHz, 21.82 ms in the five intermediate intervals and 3.025 ms in the 30 intervals at or above 2.5 GHz. These descriptive groups were chosen after observation. Demand and frequency changed together.
- Several other application processes started near the slowdown. A Windows System log check did not yield a matching processor-power warning. These observations cannot establish a thermal limit, battery fault or responsible application.
- At 08:15:47 the comparison worker was observed below normal priority. On recheck it and multiple other Python processes were above normal, including an independent monitor that requests below normal. The feed and engine still each had a thread at +2. The startup code assigns above normal to the feed and engine and below normal to the comparison. No evidence dates the later change to the peak. No process priority was overridden to test that hypothesis.

**Best supported explanation.** Broadly reduced CPU throughput and scheduling contention amplified the cost of preparation. Forecast updates are gated before the session, while the engine still samples the table, evaluates state, refreshes Greeks when due and passes full snapshots. The peak was on the producer. The worker calculates its 24 comparisons separately. The old measurement cannot split CPU work from time spent waiting to resume.

## 3. Changes for the next normal launch

1. [Sender and worker checks](../research/audits/doc210/live_bridge.py). The installed CPython 3.13.0 implementation of `Popen.poll()` calls a zero-time Windows wait. [CPython releases its interpreter lock around that operation](https://github.com/python/cpython/blob/v3.13.0/Modules/_winapi.c#L2473-L2489). A competing Python thread can run before the sender reacquires it. The Windows 64-bit path now binds the child handle once and keeps the lock for that **zero-time check only**. [Microsoft documents the zero timeout](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-waitforsingleobject) and [Python documents PyDLL's lock behavior](https://docs.python.org/3.13/library/ctypes.html#ctypes.PyDLL). No new thread or polling loop is needed. A missing handle, unsupported host or unexpected result uses ordinary process polling. Shutdown still uses the standard process API.
2. Both checks can start on the engine's one-second boundary. When an already-running comparison checks on that boundary, the next check comes after 0.4 s instead of 1 s. Subsequent checks return to the usual interval unless they coincide again. This brings a check forward. It never postpones a due check, changes the 12 s running heartbeat timeout or changes the 300 s startup allowance. There is no trading time filter.
3. On a Greek refresh, reuse the string-key projection only when every ordered key and row is the identical object. Rebuild on replacement, reorder, registration or changed membership. Every value is serialized again, including mutations inside existing dictionaries. No quotes, order state or instrument rows are sampled out.
4. [Worker report](../research/audits/doc210/live_worker.py) and [comparison page](../research/audits/doc210/display.py). The session high now has an engine-step timestamp, check duration when due, other preparation, publication, refresh and observer flags, updated-book count, metadata size and queue depth. The latest two observed clock minutes retain independent peak records. The latest minute may be partial. An unexpected worker priority is visible on Windows. Older reports without these fields remain readable.
5. New diagnostics occupy previously unused header bytes 104–255. The slot map still begins at 256. A reader requires matching even version markers. No change to the 160 slots, full snapshot, acknowledgement after copying, overflow behavior or step ordering. The handoff timer still starts before the check and ends at sequence publication. Peak statistics are written afterwards inside the engine's overall loop time.

## 4. Verification and boundaries

- **86 offline tests passed** in a temporary data directory, with one math thread and the test process below normal priority. [New tests](../research/audits/doc210/test_handoff_health.py) cover real Windows event states, fallback behavior, collision timing, unchanged and mutated 150-row projections, budget arithmetic, interrupted headers, clock-minute rollover and legacy reports. Clock inputs in the accounting test are constructed examples. They cannot measure speed.
- Separately, 12 generated messages were checked against the [frozen pre-215 encoder](../research/audits/doc215/before.py.txt). All decoded metadata and each complete 204,800-byte snapshot matched, including three queued frames at a time, signed zero, row replacement, reordered IDs, changed forecasts and registry, takeover and return to flat. No recorded quotes or engine replay were used.
- **08:54:12 on the unchanged live build** · 24 pairs comparable, 24,106 sent, consumed and processed, zero recorded gaps, outages, long steps, recorder drops, packet errors, unstable rows and handoff budget crossings. One already-late step. Market coverage was still unverified before the open. Frame counts establish continuity at the comparison boundary only. They cannot prove completeness of upstream exchange ticks.
- A fresh launch is needed for the sender and worker changes to take effect. Measure the new minute highs against contemporaneous CPU conditions, check time, other preparation, publication, queue depth and missed-budget counters. A lower maximum from a different load or shorter session would not establish an improvement. No stress test was run alongside the live systems.
