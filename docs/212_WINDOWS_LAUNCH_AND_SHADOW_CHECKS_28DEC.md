# 212 · Windows launch and live shadow checks

28 December 2026 · Pre-market checks on this laptop · No replays

> **Checked 28 December, 04:30** · [Doc 214](214_AUDIT_OF_DOCS_198_TO_213_AND_MENDS_28DEC.md) is the audit of this work. The 24-book comparison and the raised thread level are now **switched off unless asked for** (`APEX_SHADOW24=1`, `APEX_THREAD_BOOST=1`). Where this page says they start by themselves, Doc 214 is right.

**Local installation passed. Online preflight returned NO-GO because the Breeze session key expired.** The saved login could not authorize quotes, instrument-token validation or authenticated streaming. Port 8780 was free. Both broker TLS checks, the raw websocket handshake, the calendar check, the pair configuration and the local forecast model passed. No live engine, subscriptions, broker orders or historical sessions were started.

## Before the market opens

1. Windows reported an unsynchronized local clock. Three Windows time-server samples measured the laptop **1.9960, 2.0003 and 1.9951 seconds slow**. Windows denied the command-line resync request. Use **Settings → Time & language → Date & time → Sync now**. Check that the clock warning clears. A slow clock can affect exchange timestamp checks. The app does not override the clock or weaken those checks.
2. In `D:\ApexOptions`, run the two commands below. Finish the daily login in the browser and use the launcher's hidden prompt. Do not send the session key in chat. The second command runs the online preflight before launching. A failed preflight prevents startup.
3. Check the console for `SHADOW 24 tracking 24 paper pairs`. Open **Other books → Shadow books today → [Compare 24 after costs](http://127.0.0.1:8780/shadow-24)**. Check the IST timestamp, market-input warnings, comparable-pair count, lag and increasing processed count. A starter message by itself does not establish a live feed. The [Doc 211 archive guide](211_LIVE_SHADOW_COMPARISON_28DEC.md) covers the after-cost files and exclusions.

```powershell
.\ApexOptions.cmd session
.\ApexOptions.cmd start
```

## Changes made

- **Environment.** The standard setup command created a private 64-bit Python 3.13.0 environment in `.venv`. User and global site packages are excluded. All 44 pinned packages were found inside it at their declared versions. The only extra distribution was pip. The first clean-environment test found a missing `psutil` import in the independent policy check. The [requirements](../requirements.txt) and [Windows pins](../requirements-win313.txt) now include it. Reapplying setup and running `ApexOptions.cmd check` both passed.
- **Windows priority.** The launcher requested above-normal priority for the engine and feed, but the actual Python child inside the Windows virtual environment started at normal priority. The [startup helper](../apex/host_perf.py) now verifies and restores above-normal priority once in those two live processes. It leaves the gateway, ordinary checks and comparison worker alone. Five disposable interpreter probes verified the live roles changed from normal to above normal, the worker remained below normal and the other two stayed normal. The helper makes no system-wide priority change.
- **Transport.** The old shared-memory header writer could expose a temporary zero to a concurrent reader while converting an integer. That could falsely indicate an exhausted queue or expired heartbeat. The [sender](../research/audits/doc210/live_bridge.py) now uses aligned native 64-bit field writes on the supported Windows x64 host. It measures polling time as part of the handoff. It reuses encoded forecast edges only for the same forecast map and timestamp. Orders, quotes and active signals remain current.
- **Failures.** A failed display note, dashboard alignment check or unrelated book no longer ends all 24 comparisons. A verified pre-day retry may continue before the first decision. A failed decision step after startup, failed relevant source, broken sequence, dead worker or exhausted queue still invalidates the comparison. A capture error records its exception type and code location without dumping the market payload.
- **Market evidence.** Strictly append-only instrument additions preserve valid lookbacks on existing contracts. New contracts cannot inherit old quote bytes. A remap, blackout or discontinuity still invalidates evidence. The page flags an ongoing feed guard or risk-only state separately from worker health. A missing exit forecast on a contract held only by a private variant is counted and the affected net difference is withheld. The original predictor receives no extra holdings or training inputs.
- **Scope.** No change to the lead pair, native signal decisions, all-in sizing, fees, exits, trading hours or broker behavior. Two council readers now explicitly close their daily-level files. The preflight also checks Windows priority support, the 24 original definitions and the dashboard refresh script.

## Verification

| Check | Observed result |
|---|---|
| Windows launcher | No broken requirements. Local installation, dashboard assets, Nifty 50 roster, session observer, model and lead checks passed. |
| Native account map | Zero engine steps. 171 original books in parallel mode. A separate empty-quote check used the saved registry of 137 instruments including 84 option contracts. All 24 pairs matched. A saved registry cannot establish today's broker token availability. |
| Isolated comparison suite | 71/71 passed in parallel mode and the same 71/71 in standalone mode. Standalone constructed 166 original books. |
| Launcher, time and priority regressions | 29/29 passed. Tests used temporary profiles, mock preflight results and isolated command targets. The successful-start test never launched the real app. |
| Real Windows worker | A single constructed observation crossed the process boundary. All 24 controls matched. The private gateway route returned the expected table and the worker exited, including its redirector, with its shared memory released. The final sample was about 202.5 MiB resident for the worker, not a peak or an all-day estimate. |
| Page | At 1440 × 900 and 420 × 850, all 24 pairs rendered. Refresh retained the selected search and fit the page width. |

## Latency and continuity

These tests copied a static non-market payload. No tape was opened and no engine tick or strategy sequence was replayed. The payload had 150 option definitions, 150 forecast edges and 50 equity identifiers. The two-process test refreshed the forecast mapping every tenth copy and the Greeks marker every third copy. A separate process checked the sequence, shape, expected updates and quote-table bytes. The sender slept briefly between copies. No real account decisions or feed subscriptions ran during these measurements.

**All 24,000 messages across ten tests were validated**, including 9,600 in four tests with the corrected priority. Each test covered 15 complete cycles of the 160-slot buffer. The maximum observed pending count across those four tests was three. This measures internal delivery only.

| Corrected priority test | Median ms | p95 ms | p99 ms | Maximum ms | Verified |
|---|---:|---:|---:|---:|---:|
| 1 | 0.1102 | 0.2743 | 0.5310 | 2.5001 | 2,400 |
| 2 | 0.1072 | 0.2150 | 0.3952 | 14.6834 | 2,400 |
| 3 | 0.1045 | 0.2228 | 0.3097 | 16.4066 | 2,400 |
| 4 | 0.1074 | 0.2202 | 0.3190 | 1.1303 | 2,400 |

The earlier normal-priority tests peaked at 19.1269 ms. The 16.4066 ms outlier after the change used 434,861 thread cycles, below that run's 99th percentile of 593,943 cycles. No garbage collection coincided with it. This is consistent with the thread being delayed while off CPU. The measurements cannot identify the precise scheduling cause or prove a general improvement from priority alone. A separate sender-only test on unchanged forecast data moved from 0.148 to 0.062 ms median after encoding reuse. Those measurements exclude the worker.

**Zero additional latency and zero market tick loss are unverified.** The app records peak handoff time, crossings of the 95 ms work budget, already-late cycles, transmitted and processed frames, feed interruptions, recorder drops, packet errors and unstable rows. Check those counters during the next authenticated session. An engine frame can contain the result of multiple market messages. An equal number of sent and processed frames does not prove every exchange tick arrived.

## Reproducible offline checks

```powershell
.\ApexOptions.cmd check
$py = '.\.venv\Scripts\python.exe'
& $py -B -m research.audits.doc210.verify --parallel-accounts --registry
& $py -B -m research.audits.doc210.verify
& $py -B -m research.audits.doc210.check_priority
& $py -B -m research.audits.doc210.check_bridge
& $py -B -m research.audits.doc210.check_page
& $py -B -m research.audits.doc210.benchmark_handoff --transport --priority
```

The optional registry check requires local symbol metadata. The browser check uses a disposable Chrome or Edge profile. The separate regression suite used temporary pytest tooling with `tests/test_install.py`, `tests/test_slow_clock_25dec.py` and the process-priority test in `tests/test_ops_10nov.py`. These tests do not require credentials.
