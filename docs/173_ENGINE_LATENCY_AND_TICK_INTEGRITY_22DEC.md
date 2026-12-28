# 173 · One-second calculations, books and tick continuity
**22 December 2026 · Local installation for the next launch · No historical replay**

[Doc 172](172_PUBLICATION_LATENCY_AND_RECOVERY_22DEC.md) measured publication. This review covers the engine work that precedes it. [Machine-readable evidence](173_ENGINE_EVIDENCE_22DEC.json) contains source hashes, measured distributions, four-account comparisons, interruption results and retained outliers. The timings below are milliseconds unless marked otherwise.

## What changed for the next launch

The four configured accounts retain their existing rules and order of evaluation. No change to sizing, exits, entry thresholds, time windows, subscriptions, quote handling, champion, routing, trading frequency or production process priority. There is no new background service. The installer checked the runtime, ports and shared memory, backed up and replaced 14 Python source files, added 12 test files and verified 437 selected files against the tested build. No live process was restarted and no Git push was made.

**Measured conclusion.** With generated quotes and the engine's threaded panel code enabled in an isolated fixture, the bigger chain's p95 step fell from 32.45 to 19.95. Active one-second calculations fell from 7.13 to 6.17 and books from 5.58 to 4.73. Both the smaller and bigger chain improved at step p95. Most of the large-chain gain came from gamma-map rebuilds. Saving a book changed much more than routine dispatch. Several maxima still regressed. There is no live post-installation session from which to claim all spikes are gone.

## 1 · The live evidence and its limits

Source is the 22 December engine performance JSONL before the evening installations. Filtered the same 386 minute records as Doc 172, 09:15 through 15:40 with ordinary publication in the phase table. There were 195,513 loops. Of 3,852 loops over 300 ms, 1,945 were led by the one-second phase, 868 by books and 405 by ordinary publication. These are whole-loop thresholds. The leading phase can be shorter than 300 ms.

| Market-minute labels | Loops | Over 300 ms | Typical loop | Market | Books | One-second | Greeks | Publish |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 09:15–10:26 | 42,757 | 9 | 5.86 | 1.30 | 1.84 | 0.64 | 0.46 | 0.71 |
| 10:27–15:28 | 145,624 | 3,841 | 52.75 | 11.66 | 16.43 | 6.80 | 5.01 | 9.65 |
| 15:29–15:40 | 7,132 | 2 | 7.58 | 2.63 | 1.18 | 0.82 | 0.73 | 1.86 |

Typical loop is the median of the minute medians. Other phase columns are medians of minute means per loop including idle laps. The middle interval was identified retrospectively from 302 consecutive minutes with mean market processing at least 5 ms. It is a diagnostic grouping. There is no trading restriction at those times. Mean market and Greeks durations across minutes had correlation 0.982. Mean market and one-second durations had correlation 0.959. Several unrelated operations slowed together. Changing quote load, CPU availability, contention, interpreter waits and storage stalls cannot be separated reliably from this log. Windows recorded an AC connection at 10:19:28, earlier than the sustained slowdown. That timing does not establish power or thermal throttling. No machine power settings were changed.

The old logger retained at most five slowest qualifying loops per minute, 1,392 in total. Its detail names are tick-wide, sometimes nested and truncated. The following are conditional observations from that subset.

* **One-second work.** Among 853 retained loops led by that phase, the largest named detail was quant view in 670 and AVWAP in 83. Only 62 had main-thread CPU of at least 80% of whole-loop wall time. At 14:56:00.322 the loop took 1,003.41, one-second work 611.70, quant 339.98 and AVWAP 165.40. The feed counter advanced 217 times. A large timer here can include time waiting to run. The log cannot assign all of it to calculations.
* **Books.** Of 313 comparable retained loops, 264 spent at least 80% of whole-loop time on the main thread. At 13:28:43.078 a 1,377.80 loop contained 1,218.35 in books, including 441.39 in conductor work and 379.51 capturing a trade save. The feed advanced 286 times. Among retained details, 38 trade saves had median 246.2 and max 508.68, 63 shadow saves median 299.7 and max 464.07, and 23 exit-state saves median 286.4 and max 418.34. These selected cases are unsuitable as normal save averages.
* **Bad attribution.** A scheduling pause before the first book could be assigned to the previous loop's last book. The timer now uses a local previous-book name. An injected 50 ms delay before iteration remains in the total without accusing any book. The AVWAP timer also covered indicator processing, journal writes and panel dispatch. The new breakdown distinguishes them.

## 2 · Code decisions

| Area | Work removed or corrected | Invariant |
|---|---|---|
| [Barrier probabilities](../apex/quant/passage.py) and [SVI](../apex/quant/svi.py) | Share integration factors between the two barriers and prepare fixed smile grid offsets once. | Same horizons, quadrature, grid order and model. No cached quote or probability. |
| [Gamma exposure](../apex/engine/gex.py) | Batch the 61 hypothetical prices. Calculate settlement payoffs in bounded groups of 64, with one reduction per strike row. | Same rebuild key, IV, OI, sign, order of operations and first-minimum tie behavior. Extra temporary arrays during rebuilds. The configured proximity filter still limits the strikes actually used. |
| [Engine](../apex/engine_main.py), [edge](../apex/engine/edge.py), [council](../apex/engine/council/c20_9y.py) | Read the OI column once, hoist forward cutoffs, reuse a single history traversal for two horizons, and move strike sorting behind the IV cache check. | Same inclusive and exclusive cutoffs, gap selection and decision clock. The engine still runs every book. |
| [Weather](../apex/engine/weather.py) and [ideas](../apex/engine/ideas/) | Reuse minute marks, masks and volatility intermediates. Consolidate quote normalization and reduce duplicate turning-point and lag work. | No new time subsampling. Tests compare threshold ties, plateaus, gaps and missing inputs. A review caught an integer-mask incompatibility. Applying the original in-place operation to a private Boolean copy restored prior behavior. |
| [AVWAP](../apex/engine/avwap.py) and [panel encoding](../apex/engine/indpanel.py) | Resolve extreme anchors without building all bar tuples. Keep one daily live append handle, flush every closed minute and close at rollover or shutdown. Avoid a redundant Python walk over closed trades when encoding finite shadow values. | Same anchor slices and bar visibility. Nonfinite values use the cleaning fallback. Failed journal I/O is counted and subsequent appends can reopen. An unsuccessful bar write is still best effort, with no durable retry guarantee. |
| [Book dispatch and saves](../apex/engine/paper.py) | Reuse the expiry check only under the same timestamp and expiry. Avoid unnecessary disabled-rule lookups. Freeze closed history as ordered immutable strings. Reuse encoded flat trigger weather only when ordered key and value identities still match. | Mutable and unusual data take the ordinary encoding path. Remaining live state is captured synchronously. The existing saver still writes, flushes, retries and checks generations. Full audits invalidate per-book caches. The next incremental save cannot restore a pre-repair snapshot. Scalar type and signed zero are preserved. |

A save already used a writer thread. The engine still had to freeze mutable state before it could hand off safe work. Passing references to the live books to that thread would risk a mixed-time recovery file. No such transfer was introduced. The existing trade revision and rolling audit convention still applies to nested edits. A caller modifying closed nested data must still register its revision for immediate visibility.

## 3 · Reproducible comparisons without historical data

Generated registry with 50 equity slots, Nifty futures and spot, 166 configured books including the four comparison accounts. Small uses 13 strikes and 26 contracts, without a loaded OI chain. Wide uses 75 strikes and 150 contracts plus generated OI, updates every 24 steps and the usual price-based rebuild condition. Inputs include a filled 2,700-sample impulse history. No recorded quotes, replay engine, real accounts, authenticated client or trading session were used.

Each paired test uses two separate private interpreters with identical CPU affinity, priority and single-thread math settings. A private counter alternates first mover by step. Each side sees the same 600 artificial steps with 100 active one-second calls. Quotes, comparison hashes, the handoff and reporting are outside the step timer. Percentiles below use nearest rank. The live logger preserves the existing sorted-index convention. One hundred observations provide little certainty in an extreme tail.

| Paired fixture | Active one-second p95 | Books p95 | Engine step p95 | Step p99 | Step maximum |
|---|---:|---:|---:|---:|---:|
| Small, simulation | 5.13 → 6.41 | 4.58 → 3.77 | 16.02 → 14.89 | 19.68 → 18.80 | 26.15 → 23.53 |
| Wide, simulation | 6.41 → 4.90 | 5.62 → 4.98 | 31.93 → 19.75 | 37.48 → 22.59 | 48.22 → 42.30 |
| Small, threaded panels | 6.20 → 5.77 | 4.25 → 3.93 | 16.03 → 15.10 | 18.67 → 18.24 | 39.35 → 35.55 |
| Wide, threaded panels | 7.13 → 6.17 | 5.58 → 4.73 | 32.45 → 19.95 | 38.08 → 24.55 | 70.03 → 55.41 |

Measured **Engine.step** only. Publication, the outer loop and the broker are outside these numbers. Simulation runs some minute work inline. The threaded fixtures switched to the live branch after isolated warm-up, directed files to private paths and retained the real threaded panel dispatch and live diagnostic collection. An audit hook blocked network, shell and subprocess launches. The separate indicator process, live-only trained files, actual market fan-out, external system load and production restart are outside this comparison. No claim of real-session end-to-end latency follows.

On the wide threaded fixture the updated code was faster on 88/100 active seconds and 480/600 book calls. The biggest AVWAP reading was the first call at 35.01, with 34.95 in panels, 0.035 in indicator work and 0.011 in bars. The largest book call still grew from 15.22 to 15.81. The small simulation's one-second p95 increased even though 82/100 calls were faster. On the wide simulation, pressure and gamma p95 dropped from 12.75 to 2.14, while market p95 was 2.00 to 1.93. The larger step improvement cannot all be credited to books or quant.

**Independent serial runs.** The order was updated, original, original, updated. Across 1,200 steps per build the wide-chain p95 improved from 31.46 to 21.47 and p99 from 36.19 to 27.09. Median worsened from 5.54 to 6.17, worst from 48.33 to 65.77 and book p95 from 5.50 to 5.91. The worst step on both sides was index 384, a minute transition. A separate profile isolated premium revisit, money map and indicator work there. Simulated inline work differs from threaded dispatch. Earlier unpaired runs also showed large movement in the unchanged market phase. Both sets of results are retained.

### Separate capture and durability checks

The routine wide threaded sample contained two shadow saves and no priority trade or exit-state saves. It cannot establish heavy-save behavior. A second benchmark alternated original and updated capture in the same interpreter, building synthetic moving positions with 400 weather fields. Every cold and warm text snapshot matched byte for byte, 23 per case. These are synchronous capture times, excluding disk activity.

| Workload | Warm p50 | Warm p95 | Warm max | Cold, one sample |
|---|---:|---:|---:|---:|
| 100 open, 1,500 closed, about 19.1 MB | 29.54 → 10.86 | 108.85 → 41.22 | 138.02 → 41.48 | 442.12 → 419.54 |
| Same, revise each book's latest exit | 66.86 → 43.38 | 108.53 → 91.22 | 112.85 → 128.84 | 466.62 → 426.84 |
| 256 open, no history | 75.31 → 22.94 | 136.12 → 43.36 | 157.29 → 52.82 | 72.71 → 87.74 |

Cold capture can still take hundreds of milliseconds. The photo optimization favors stable flat trigger fields. Replacing those fields on every save or introducing nested values cost more in the adversarial probe. The running system records the trigger at entry and tracks subsequent observations separately. Repeated cold work is not hidden by a delay or a skipped save.

The generated 166-book, 242,230-character shadow panel encoded in 15.91 → 5.62 ms at p50 and 18.86 → 6.68 at p95. This isolates encoding from file replacement. Journal update p95 was 242.6 → 35.1 **microseconds** over 380 calls. Its single worst rose from 628.1 to 1,169.0 microseconds. A synthetic extended-precision NumPy long double can recurse in the old and new panel cleaner. No such input was identified in the normal book payload. This is a remaining serialization limitation.

## 4 · What was verified

* The paired runs compared per-step capital, count of closed trades, position key and quantity and pending key for 166 books. The hashes matched on every step. They represent only four distinct book summaries per run. One hundred distinct indicator hashes per run matched, covering edge, basis, impulse, quant view and gamma state. Timing probes identified all active calls on each threaded run.
* Four separate generated account scenarios compared the installed candidate against Doc 172 outcomes for conductor, trial_summit, trial_plan_pressure and trial_entry. All 16 account cases matched on selected persisted fields including contract, side, timing, entry and exit prices, quantity, source, reason, plan, P&L and capital where present. Decline left two comparison accounts open and two flat. Keep, fallback and expiry each closed four. The scenarios include 975 and 1,690 unit quantities. No live settings changed.
* The dispatcher check matched 31,850 generated decisions across 91 configured books, including 1,303 fires. Independent review compared 12,056 cases across quant, edge, weather and ideas. Gamma tests compared 192 input arrays and 456 maps. Separate AVWAP tests compared levels, refusal outcomes, restarts, failed handles and exact closed-bar bytes.
* The installed copy passed the focused 301-case suite and four-account checks again. Additional pre-install checks included 61 observer tests with one voice test excluded, 11 persistence tests, 18 JS suites, browser checks and a private observer restart. The installed offline browser pass reported no errors or layout differences for the exercised fixtures. The initial test for scalar identity expected a different dictionary key order. Its expected string now follows the actual on-disk order. The first threaded fixture guard required explicit test mode before exercising the live branches. Both arms were rerun after that setup change.
* **Tick continuity at the tested boundary.** Three isolated processes used private Windows mappings. The callback accepted 30,000 generated packets in each of a burst and a paced run. The publisher was deliberately held at an incomplete sequence for 2.20 and 11.42 seconds respectively, long enough for the inputs to finish. The reader ignored incomplete states, observed intervening updates and recovered at sequence 4. Exact queue drain matched all 60,000 ordered records. Errors, drops, final backlog and final torn rows were zero. This did not test upstream broker delivery or a production recording disk. The engine reads the latest consistent quote snapshot. Multiple callbacks can update the same instrument before the next decision. Processing every intervening callback as a separate trade decision would change the strategy.
* **New live evidence.** The minute performance JSONL includes phase_calls with active one_hz, run_books, run_books_with_save, run_books_without_save and book_save counts and tails. Worst-call details include market time, loop time and the largest measured subphase. Whole-phase main-thread time is coarse on Windows and can read zero or exceed short wall times. AVWAP-leading samples include bars, indicator and panel timings. Journal errors are recorded separately. Groups overlap. A save timer measures the synchronous request and cannot certify disk durability. Publication remains separately instrumented under Doc 172.

## 5 · Audit trail

The installation fingerprint is **b60f781bab73b9224867f829cab1ae2c5c1a1e9f5eaebe971d6d7642da87671c**. The source manifest is a selected set, independent of Git history. The [local verification directory](D:/ApexRepair169-2b8e2e16/engine173/) retains base, final, verified, originals, the isolated drivers and arrays. The paired experiments are regular, cycle, thread and active in table order. A is original and B is updated. The four serial comparisons are wide1, wide0, wide2 and wide3. The evidence file records all reported timings including unfavorable tails. Its historical detail tables are count, median and maximum for retained named details. No market data replay was used for any result.

Twelve assignments ran in four groups of three. These are individual estimates of evidence coverage, with self-assessed limitations in the linked local notes. They are not market success probabilities.

| Group | Evidence and reviewer scores out of ten |
|---|---|
| One-second calculations | [Quant 8](D:/ApexRepair169-2b8e2e16/engine173/a1/scratch/report.md) · [AVWAP 9](D:/ApexRepair169-2b8e2e16/engine173/a2/scratch/report.md) · [Ideas 8](D:/ApexRepair169-2b8e2e16/engine173/a3/scratch/report.md) |
| Books and inputs | [Dispatch 8](D:/ApexRepair169-2b8e2e16/engine173/a4/scratch/report.md) · [Capture 8](D:/ApexRepair169-2b8e2e16/engine173/a5/scratch/report.md) · [Weather 8](D:/ApexRepair169-2b8e2e16/engine173/a6/scratch/report.md) |
| Attribution and persistence | [Diagnostics 9](D:/ApexRepair169-2b8e2e16/engine173/a7/scratch/report.md) · [Gamma 9](D:/ApexRepair169-2b8e2e16/engine173/a8/scratch/report.md) · [Save challenge 8](D:/ApexRepair169-2b8e2e16/engine173/a9/scratch/report.md) |
| Independent challenges | [Parity 9](D:/ApexRepair169-2b8e2e16/engine173/a10/scratch/report.md) · [Recovery 9](D:/ApexRepair169-2b8e2e16/engine173/a11/scratch/report.md) · [Attribution 9](D:/ApexRepair169-2b8e2e16/engine173/a12/scratch/report.md) |

The next live session is the first opportunity to measure the residual tail under the actual feed and machine workload. These results establish specific reductions in measured work and generated-case parity. They do not establish a zero-spike guarantee.

