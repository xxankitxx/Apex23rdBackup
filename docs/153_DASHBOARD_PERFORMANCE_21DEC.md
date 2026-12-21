# 153 | Summit dashboard and engine performance

**21 December 2026 · pre-market · paper execution**

The largest gain was in Chrome. An open trade took **42% less time** to update at the median. A typical run of the engine benchmark averaged **5.9% less time per cycle**. The slowest engine cycles still need observation under a real feed. This pass changed neither trading rules nor account assignments.

[Desktop with a simulated position](../research/audits/doc153/screens/ticks1440.png) · [Laptop](../research/audits/doc153/screens/ticks1366.png) · [Phone](../research/audits/doc153/screens/ticks390.png) · [Flat with all four accounts](../research/audits/doc153/screens/flat.png) · [Measurements and source hashes](../research/audits/doc153/measurements.json) · [Exact change set](../research/audits/doc153/changes.diff)

## What you will see

- **Position, Accounts, Decision, Forecast and Trades** jump directly to their sections. The header leaves enough room at 1366 × 768 for the open trade, stop, premium path, probability and supporting evidence in the test case. The sound control and feed health have separate space on phones.
- **Unrealised P&L** uses the last price before costs. Lots and total units are shown separately. The adjacent bid-based estimate uses entry ask and current bid, which can differ from the paper fill and last print. The estimate shows the entry reference, change in percentage points, time held, quote age and observed results for similar estimates. No model coefficients or validation boundaries changed. [Document 152](152_PREMARKET_AND_SUMMIT_PROBABILITY_21DEC.md) describes the estimate and the limitations of transferring it to Advanced Entry.
- **Fast price changes** no longer let a queued display update from one position overwrite a newer position. The dashboard records intraframe highs even when it combines updates to the last-price display. That high is a display observation. Engine stop and exit decisions still use their original data.
- **Less repeated work.** The dashboard reuses the probability panel while its history band is unchanged, updates clocks separately from decision text, indexes instrument IDs when the registry loads and skips off-screen canvas drawing. It continues to collect state and quote history. Alerts are processed first as before. The active position keeps its status colour without a continuous profit glow.

## Timings on this computer

Each cell is the median of that statistic across three runs. Values are milliseconds unless indicated. The two experiments measure different parts of the application.

| Dashboard work per update | Before | After |
|---|---:|---:|
| Flat, median | 7.9 | 2.5 |
| Flat, 95th percentile | 10.6 | 10.2 |
| Open position, median | 14.2 | 8.3 |
| Open position, 95th percentile | 18.5 | 13.0 |
| Nodes added per 100 flat updates | 3,745 | 1,346 |
| Nodes added per 100 held updates | 5,632 | 2,920 |

Chrome ran three alternating pairs at 1440 × 900 with a local mock WebSocket. Each scenario used 10 warm-up frames and 100 changing state messages, one per animation frame. Timings include synthetic serialization, parsing, synchronous JavaScript and forced layout. They exclude network delay, GPU presentation and real exchange timing. The same number of nodes were removed as added. Font requests were intercepted and Chrome used local fallback fonts. Open-position medians ranged from 12.6–15.1 ms before and 5.8–9.2 ms after. In one pair the flat 95th percentile worsened from 10.6 to 12.4 ms.

| Synthetic engine work | Before | After |
|---|---:|---:|
| Cycle mean | 5.229 | 4.919 |
| Cycle median | 4.422 | 4.132 |
| Cycle 95th percentile | 10.597 | 10.525 |
| Cycle 99th percentile | 12.586 | 12.582 |
| Market update mean | 1.622 | 1.325 |
| Book processing mean | 1.585 | 1.520 |
| Book processing 95th percentile | 4.932 | 5.096 |
| Publish mean per publication | 1.281 | 1.341 |

The engine copies packed numeric rows in one pass, retains sequence checks and torn-row retries, stores each new time slice contiguously, avoids allocating lookup indices, simplifies flow array assembly and computes the session clock once per engine step. All-in allocation, session boundaries, order of book evaluation, market sampling rate and publication schedule are unchanged.

Three original runs preceded three updated runs. Each used a warmed, isolated engine with 46 simulated instruments, five depth levels, 166 books, all four Summit accounts holding the same test entry, 700 steps and 140 publications. A cycle includes the step and any publication due on that step. Generating quotes and checking the output are outside the timer. The ranges of mean cycle times overlap. Publishing took slightly longer and the book-processing tail rose. These measurements provide no evidence of improved trading returns or a solution to every latency spike.

### What to watch under live load

On 18 December between 09:16 inclusive and 15:30 exclusive, the [local performance log](../data/logs/perf_2026-12-18.jsonl) recorded 204,425 cycles over 374 minutes. **1,898 exceeded 300 ms and six exceeded one second.** The worst was 1,623 ms. The median of minute medians was 43.96 ms and the median of minute 95th percentiles was 157.25 ms. These figures describe a much heavier workload than the synthetic test. Compare the next live session over the same interval, including rates above 300 ms and 1 s, feed age and book processing. The historical log by itself cannot establish the cause of each stall.

## Verification and startup

- **361 passed**, one known expected failure due to a missing CI workflow, one Windows scheduling-sensitive test passed unexpectedly, one warning and zero unexpected failures. The eight new [regression checks](../tests/test_speed_21dec.py) cover row independence, byte equality and session boundaries. The local preflight constructed all four Summit policies, validated the model dates and confirmed paper-only configuration. The app port was free at the check.
- The six engine runs shared the same SHA-256 fingerprint of the sampled conductor views, win estimates and final account balances, positions and trade lists. Separately, 740 seeded updates across 512 rows matched the original market snapshots, 25 flow arrays, final ring contents and 5,920 lookups, including missing or old depth, wide and one-sided quotes and a ring rollover.
- In Chrome, a high of 110.65 followed immediately by 101.10 retained both values in their proper fields. A queued 107 tick from the previous contract could not replace the next contract's 94.35. The tests also covered registry refresh, stale and recovered probability, missing data, account count, navigation, off-screen suspension and return of four charts. Widths spanned 320–1920 px. No errors or tested container overflows were observed in the final runs.
- The launch selection remains **Advanced Entry + Exits + Pressure** and the three parallel paper accounts remain Original Summit, Exits + Pressure and Advanced Entry. The earlier Breeze authentication failure still requires a fresh session and a passing broker preflight. No live feed was started, no orders were sent, and the full recorded-day replay was left for after close.

## Reproducing the measurements

Use the project root, Python 3.13, Chrome and Node with Playwright available. The UI generator and engine harness use synthetic data and temporary storage. The tick and navigation checks run after timing. The optional final argument to the UI benchmark supplies a directory of earlier static files for baseline timings.

~~~powershell
$bench = Join-Path $env:TEMP ("summit-perf-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $bench
py -3.13 -B research/audits/doc153/engine_bench.py (Join-Path $bench 'engine.json')
py -3.13 research/audits/doc152/ui_probe.py $bench
node research/audits/doc153/ui_bench.cjs $bench current
node research/audits/doc152/view.cjs $bench recovery
~~~

The saved diff is relative to the working files at the start of this pass. For an independent baseline, use the pre-change working files or reverse the diff **only in a disposable copy** of the measured source tree. The [flow comparison](../research/audits/doc153/compare_flow.py) accepts a directory containing the prior market.py and flow.py. The raw JSON contains all run summaries and before/after hashes of the nine production files.
