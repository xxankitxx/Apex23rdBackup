# 213 · Investigating the 16.4066 ms handoff

28 December 2026 · Windows x64 · Pre-market · No replays

> **Checked 28 December, 04:30** · [Doc 214](214_AUDIT_OF_DOCS_198_TO_213_AND_MENDS_28DEC.md) is the audit of this work. The 24-book comparison and the raised thread level are now **switched off unless asked for** (`APEX_SHADOW24=1`, `APEX_THREAD_BOOST=1`). Where this page says they start by themselves, Doc 214 is right. The 0.10 ms median here is a warm, standing test; measured again on 28 December a hand-off costs 0.2 to 1 ms and now counts inside the engine's own pass time.

## Verdict

The old 16.4066 ms sample was a **static measurement of the sender for the 24 shadow comparisons** in [Doc 212](212_WINDOWS_LAUNCH_AND_SHADOW_CHECKS_28DEC.md). It measured one transfer after the engine's decision work. It cannot establish that a live trade was 16.4 ms late or that a market tick was lost.

I reproduced the same class of stall. Windows interrupted the sender during **all eight** baseline transfers over 5 ms. An independent receiver stopped polling over the same intervals. An arithmetic-only control with no active receiver or transport stalled for **15.776 ms**. The evidence supports loss of CPU execution time as the dominant cause of this particular long tail. The original sample did not record dispatch counters, and these tests cannot identify the individual interrupt, driver or competing program responsible.

I changed Windows scheduling for the live socket reader and engine loop together, reduced memory and state handling on the sender, and made the time budget visible. The same-machine paired tests peaked at **16.9859 ms before and 3.8171 ms after**. All 21,600 comparisons matched. Lower tail latency is demonstrated in these tests. An upper bound on Windows scheduling latency, live exchange completeness and live trading performance remain unproven.

## 1 · Where the time went

The [engine loop](../apex/engine_main.py) completes the trading step, updates its loop statistics and calls `Link.after_step`. The live target is 100 ms with a minimum 5 ms sleep. That leaves 95 ms before the final sleep and other loop work. The handoff checks worker health, encodes the selected native observations, copies the entire existing snapshot, and publishes its sequence. It never waits for a shadow calculation. It still occupies the engine thread while it runs.

A 16.4066 ms handoff beginning 75 ms into a cycle finishes at 91.4066 ms. The same handoff beginning at 90 ms finishes at 106.4066 ms, adding 11.4066 ms beyond the work budget. Neither case describes an observed live order. If the engine was already late, only the portion consumed by the sender is charged to the sender.

The [dispatch probe](../research/audits/doc210/diagnose_handoff.py) brackets the operation with Windows thread counters and splits time between preparation and publication. It runs only in an isolated test process. An independent consumer checks the sequence and copied bytes. The process uses handcrafted inputs with 150 option rows, 150 forecast entries, 50 equity IDs and 204,800 bytes of raw snapshot data. The tests never advance a market clock or read a recording.

| Evidence | What it establishes |
|---|---|
| [First baseline](../research/audits/doc213/base1.json), copy 1,617 | 15.8171 ms elapsed, 15.7588 ms during preparation, 0.0583 ms in publication, 260,477 thread cycles, three switches, no GC, receiver gap covering 15.8171 ms. |
| Same test, copy 1,896 | 14.5544 ms elapsed, only 0.0321 ms preparing and 14.5223 ms publishing. The pause moves between phases. |
| [Control](../research/audits/doc213/control2.json), iteration 3,963 | 15.776 ms in two integer sums, 252,997 thread cycles, four switches, no GC. No encoding, ring copy or receiver in the measurement. |
| [Early load test](../research/audits/doc213/loadfix.json), first message | 6.4322 ms with GC and 11,880,258 cycles. This is a separate, CPU-expensive cold start. It would be wrong to attribute every slow operation to scheduling. |

The five original-sender runs `base1`, `base2`, `base3`, `before4` and `beforevar` produced 24,000 checked transfers. All eight over 5 ms had one or more sender switches, mask `0x80000000`, no coincident GC and a receiver polling gap covering the interval. A polling gap is corroboration, not a kernel trace of a whole-machine freeze. The matching control used 5,300 and 4,300 integer terms. An earlier lighter control in `control1` peaked at 3.8231 ms.

Windows documents [thread performance data](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-performance_data), [thread profiling](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-enablethreadprofiling), [sampling](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-readthreadprofilingdata) and [priority levels](https://learn.microsoft.com/en-us/windows/win32/procthread/scheduling-priorities). The cycle counts are evidence about work done on the thread. They are never converted to milliseconds using a presumed CPU frequency.

## 2 · What changed locally

* [Host scheduling](../apex/host_perf.py) uses the existing ABOVE_NORMAL process class. Windows reports base 10 for its normal thread and base 12 for relative +2. The helper verifies the process class, a default initial thread level and at least four eligible logical CPUs. It sets and checks the current thread once on loop entry and restores its original level on exit. It never raises the worker or gateway. No real-time priority, affinity pinning, machine timer change, spin loop or power policy change is used. Setting `APEX_THREAD_BOOST=0` before launch disables this adjustment.
* [Feed](../apex/feed_breeze.py) wraps the installed Engine.IO WebSocket read loop once per connection. No priority calls, waits or logging were added to individual packet callbacks. The existing synchronous handling, lock, packet application and recorder order are unchanged. [Engine](../apex/engine_main.py) scopes the matching adjustment to the live run with synchronous feed dispatch configured. Windows can deny a request independently on either side. Check for `websocket scheduling verified base 12` and `engine scheduling verified base 12` in the respective logs. A warning or missing confirmation means the corresponding level is unverified. A hook or priority failure must not abort live decisions.
* [Sender](../research/audits/doc210/live_bridge.py) initializes the first 512 KiB slot before launch. It previously rotated over 160 slots even when the worker had acknowledged everything. It now restarts at slot zero when empty. With pending items it advances to the next slot modulo 160. A sequence-indexed map selects the physical slot. The sender writes metadata, every raw byte, framing and the map before publishing HEAD. The consumer copies both payloads before moving TAIL. A reader advancing concurrently only frees space. A full ring still stops the comparison explicitly. There is no overwrite, omission policy or wait in the engine. The live pair uses a new private mapping on each launch, so both processes must come from this build.
* Flat books reuse a short state when there is no pending order, holding, owner or takeover wait and the trade count is unchanged. Every return from active to flat emits an update. A trade count reduction is still an error. No feed sampling rate, book selection, capital, entry, exit, risk control, fee calculation or cadence changed.
* [Health report](../research/audits/doc210/live_worker.py) and [comparison page](../research/audits/doc210/display.py) show the peak frame, time remaining at its start, preparation and publishing times, crossings of 95 ms, pre-existing lateness and maximum additional time beyond budget. A version check prevents mixing peaks across updates. Preparation includes the periodic worker check. The peak frame is a comparison sequence, not an exchange tick identifier. The maximum excess can belong to a different frame. These timings do not include every other part of the loop.

### Alternatives measured before selection

All paths below point into [the raw evidence directory](../research/audits/doc213/). Trials are finite, conducted at different times and subject to changing background load. The numbers are not a probability model.

| Experiment | Sample count | Peak ms | Over 5 ms |
|---|---:|---:|---:|
| Original process priority alone, five runs above | 24,000 | 15.9642 | 8 |
| Preferred CPU set, `prefer1` | 4,800 | 18.7574 | 3 |
| Ideal processor, `ideal1` | 4,800 | 20.3172 | 1 |
| Temporary 1 ms timer request, `timer1` | 4,800 | 10.6258 | 3 |
| Execution-speed throttling opt-out, `qos1` | 4,800 | 15.8962 | 2 |
| Slot and state changes alone, `slots1/2`, `try0a/b` | 19,200 | 19.1746 | 7 |
| Relative +1, `boost1/3/4`, `slots3/4`, `try1a/b` | 33,600 | 16.7432 | 3 |
| Relative +2, `boost2`, `try2a/b`, `long2` | 25,200 | 2.9373 | 0 |
| Production helper, `final1/2/3`, before slot initialization | 19,200 | 2.4556 | 0 |

Slot reuse reduced the median publishing phase from 23.4 µs in `beforevar` to 15.9 µs in `slots2`. The latter still had a 19.1746 ms interruption. That is why reducing copy work alone was insufficient. The +1 and +2 screening groups span more than one sender revision. Use the following paired comparison for the combined change.

## 3 · Paired comparison with the exact old sender

The [saved original](../research/audits/doc213/before.py.txt) has SHA-256 `1650a72c6609c4b667b5f7c62c00cbac4b83783f3beadcd450310da0d4b88a87`. The [paired test](../research/audits/doc213/paired.py) sends the same object through two independent mappings, one for each build, on the same interpreter thread. It alternates ABBA or BAAB to balance which goes first. Each condition's thread level is set outside the timed region. It reads both payloads after timing, checks the sequence, decoded metadata and raw bytes and then sleeps 1 ms. This isolates the sender and excludes independent worker backlog. Comparing the two builds this way is more informative than comparing unrelated maximums across different laptop conditions.

Each row contains 3,600 paired sends. Both workloads refresh Greeks every third send and replace the forecast mapping every tenth. The changing workload replaces all 150 IV values on refresh. Times are milliseconds.

| Run | Greek values | Median before → after | p99 before → after | Maximum before → after | Over 5 ms before → after |
|---|---|---:|---:|---:|---:|
| [1](../research/audits/doc213/paired01.json) | Fixed | 0.1095 → 0.1020 | 1.1878 → 0.7246 | 15.5990 → 2.8717 | 2 → 0 |
| 1 | Changing | 0.0981 → 0.0916 | 0.2833 → 0.2164 | 1.6459 → 0.8364 | 0 → 0 |
| [2](../research/audits/doc213/paired02.json) | Fixed | 0.1105 → 0.0993 | 0.4918 → 0.4151 | 16.5418 → 1.4028 | 1 → 0 |
| 2 | Changing | 0.1090 → 0.1019 | 1.5990 → 1.5150 | **2.7502 → 3.8171** | 0 → 0 |
| [3](../research/audits/doc213/paired03.json) | Fixed | 0.1174 → 0.1065 | 0.5871 → 0.5124 | 16.9859 → 0.9933 | 2 → 0 |
| 3 | Changing | 0.1028 → 0.0986 | 0.2880 → 0.2313 | 1.4035 → 1.2329 | 0 → 0 |

**All six medians and p99 values improved. One individual maximum increased.** The total over 5 ms went from 5 to 0. There is no guarantee that the next maximum stays below 5 ms. Runs 1 and 2 used the investigation script. Run 3 repeated its method with the packaged checker. These are repeated measurements on one laptop.

## 4 · Independent receiver, load and start-up checks

The independent receiver verifies every logical sequence and complete snapshot against the original. In changing mode it also checks a distinct eight-byte sentinel per message and every refreshed IV. The receiver is a validation process, not the entire 24-book calculation. A separate integration check exercises that calculation with one constructed observation.

| Final initialized sender | Transfers checked | Median ms | p99 ms | Maximum ms | Peak pending |
|---|---:|---:|---:|---:|---:|
| [Running with worker health poll](../research/audits/doc213/fresh2.json) | 4,800 | 0.1101 | 0.7668 | 2.2477 | 15 |
| [Repeat](../research/audits/doc213/retryfresh.json) | 4,800 | 0.1158 | 1.2506 | 3.5952 | 7 |
| [Four normal-priority CPU competitors](../research/audits/doc213/cold2.json) | 3,600 | 0.4877 | 1.0087 | 4.3147 | 3 |
| [Repeat under load](../research/audits/doc213/retrycold.json) | 3,600 | 0.4940 | 1.0921 | 3.7448 | 2 |
| [99 ms sleep, 12 ms receiver poll](../research/audits/doc213/finalpace.json) | 210 | 0.1474 | 0.8650 | 1.1314 | 1 |

All **17,010** messages passed. At near-normal spacing, the largest gap from the end of a call to the next start was **109.475 ms** despite 99 ms requested sleep. This includes scheduling and test bookkeeping. Windows can still wake a thread late. The test supplies a fresh 95 ms budget with no preceding engine calculations, so zero crossings here cannot prove zero live crossings.

Four further Doc 212 style runs, `reference1.txt` through `reference4.txt`, verified 9,600 messages. Their peaks were 1.2409, 4.1998, 3.4638 and 4.5180 ms. Their p99 values were 0.7353, 1.5642, 2.0890 and 1.3313 ms, **higher than Doc 212's earlier runs**. The raw output labels the first 160 messages as first slot visits. After the queue change this means the first logical wrap only. The benchmark now prints the corrected label. The unfavorable standalone numbers prompted the paired checks above.

Early load runs before first-slot initialization were `loadbase`, `loadbase2`, `loadfix` and `loadfix2`. Their worst times were 5.4116, 3.045, 6.4322 and 4.6811 ms respectively. Both peaks over 5 ms coincided with first-message GC. The earlier spacing run `pace` peaked at 3.490 ms. Initializing the hot slot addresses first writes. It does not suppress GC or prove that startup spikes cannot recur. Two runs named `cold1` and `fresh1` failed the diagnostic's thread-restoration assertion when its new benchmark wrapper also applied the boost. The diagnostic now selects process-only setup and owns the thread setting exactly once. The failed runs produced no accepted measurements. Both were repeated as `retrycold` and `retryfresh`.

## 5 · Integrity and operational checks

* An additional check compared original and updated encoded metadata and all snapshot bytes on 720 constructed states across 46 tracked books. It included transitions to flat, pending orders, owners, takeovers, changing Greeks and registries. All matched.
* A separate saturation check filled all 160 physical slots and maintained an unread suffix through 640 accepted sends. A deliberate 641st send while full raised the comparison fault. All 640 accepted frames were read intact. Full-buffer behavior remains visible and the main engine never waits for space.
* The [transport unit checks](../research/audits/doc210/test_transport.py) cover repeated fills and drains, corrupt mappings, cancellations, restored flat states, expired budgets and an interrupted peak update. Both account configurations passed 76 tests apiece. The parallel startup check matched 171 originals, 137 local instrument definitions, 84 options and 24 pairs with zero engine steps.
* The [Windows check](../research/audits/doc210/check_priority.py) verified 0 → +2 → 0 for both roles and no boost for the gateway, non-live engine or worker. Two batches of 5,000 constructed Engine.IO messages arrived in order on the read thread across a deliberately raised disconnect and a second connection. The network read itself was stubbed. A separate set of 47 feed and startup tests passed, including 1,536 generated quote and depth packets through the callback and recorder queue.
* The [private worker check](../research/audits/doc210/check_bridge.py) matched all 24 controls, timing fields and the gateway page. The worker exited and its mapping was released. The [offline page check](../research/audits/doc210/check_page.py) verified updated timing text, refresh, retained filtering and width at 1440 × 900 and 420 × 850. The Windows offline launcher passed.
* The evidence distinguishes test messages, engine frames and market ticks. Production completeness still depends on broker delivery, feed guard state, recorder drops, packet errors, unstable rows, handoff crossings, backlog and final sent versus processed counts. There was no authenticated stream, historical replay, transaction, account change or deployment in this work.

## Reproduction

Run from the project root in Windows PowerShell. The probes use their own mappings and do not require a market login. The dispatch probe requires Windows x64 and thread profiling support. Its written output uses exclusive creation, so choose an unused filename when adding `--out`.

```powershell
$py = '.\.venv\Scripts\python.exe'
.\ApexOptions.cmd check
& $py -B -m research.audits.doc210.verify --parallel-accounts --registry
& $py -B -m research.audits.doc210.verify
& $py -B -m research.audits.doc210.check_priority
& $py -B -m research.audits.doc210.check_bridge
& $py -B -m research.audits.doc210.check_page
& $py -B -m research.audits.doc210.benchmark_handoff --transport --priority
& $py -B -m research.audits.doc213.paired
& $py -B -m research.audits.doc213.paired --reverse
& $py -B -m research.audits.doc210.diagnose_handoff --control
& $py -B -m research.audits.doc210.diagnose_handoff --deployed --changing --with-poll
& $py -B -m research.audits.doc210.diagnose_handoff --deployed --changing --with-poll --load 4 --copies 3600
& $py -B -m research.audits.doc210.diagnose_handoff --deployed --changing --with-poll --poll-ms 12 --pause-ms 99 --copies 210
```

**Pre-open status** · The earlier online preflight in Doc 212 failed with an expired Breeze session. The laptop clock was about two seconds slow. Neither was rechecked or changed by these offline tests. Sync the Windows clock, renew the daily session with `.\ApexOptions.cmd session`, then use `.\ApexOptions.cmd start` for the online preflight and normal launch.
