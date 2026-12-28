# 171 | LIVE scores, conductor peers and recovery before the 23 December open

**ApexOptions · 22 December 2026 · build 171.1 · four paper accounts**

## Decision

The local files for the next launch passed the checks below. The opening session still has to establish actual availability, live latency and delivery. No trading service was deployed or started. No recorded trading days, broker session, account files or login secrets were used for the tests. No replay was started or scheduled. The separate nightly research job was left alone. The embargo through 24 December at 16:00 IST remains in force and its expiry alone gives no permission to replay.

A mistake in my earlier handoff was treating the end of the scheduled integration as a sufficient stopping point. The additional work below found failures even after Doc 170 had passed. **A clean test suite cannot close the live acceptance item.** The most important open question is how often usable inputs and depth will actually coexist.

### What to expect when a trade appears

1. The LIVE status should say **171.1**. Check that browser, gateway and observer agree. The original-view preference remains available. Scores in the top navigation restores the expanded view. A saved entry review can remain available after a pause.
2. On a verified fill, the peer strip gives the actual source, strike and side followed by named positions in favour, against and neutral. A pending flat book has no holding. Unavailable and invalid references do not get counted as neutral. A failed score module can leave current peer positions visible. A stale price alone cannot earn a current grade. A stale publication or unresolved position invalidates the current comparison.
3. The held strip shows pre-trigger and current weighted contributions. The six detail cards show direction and coverage. A missing pre-trigger observation is reported as missing. An entry grade stays tied to evidence available at the trigger, independent of how the trade turns out.
4. The seventh reading needs at least 75 covered points, matched order-flow evidence and sufficient verified top-bid size for the whole holding. An observed partial balance can remain visible when that check fails. Neither peer counts nor the extra depth estimate vote. The score measures directional evidence. It has no calibrated win probability or order authority.
5. Check the diagnostics for the input time, receipt, tab or observer source, six card labels, peer labels, first eligible grade, visible state and reasons for withholding. A rendered element, an element inside the viewport and a numeric reading are different observations. A hidden tab cannot establish what was seen.

### Evidence from the browser

The page used the actual HTML, CSS and JavaScript in an isolated browser. Browser traffic was intercepted locally. No screen below represents an exchange event. These are deliberately constructed boundary cases.

| Input | What the page displayed |
|---|---|
| Untouched generated engine fill | Breakout 25,200 CE, four verified neutral peers, 0/6 numeric factors at cold start. The existence of a fill does not create history. |
| Generated call with history | +63.40, 86.93% coverage, 6/6 numeric. Leader and Filler supported, Opening range opposed and Pullback was neutral. |
| Generated put with mirrored pressure | −63.40, 86.93% coverage, 6/6 numeric. Opening range and Filler supported, Leader opposed and Pullback was neutral. |
| Bid drops from 2,000 to 1 against 975 held | All six numeric, +63.23 observed, grade withheld. The peer comparison still displayed. |
| Stale mark then fresh mark | The current grade disappeared. The label cleared and the qualifying grade returned with independent history intact on both CE and PE. |
| Guard pause or late wake | Current held-strip and peer claims withdrew. The wake test used 4.15 seconds of source age at receipt plus 0.50 seconds in the tab. |

[Call summary](D:/ApexRepair169-2b8e2e16/doc171/b171/screens/CE-summary.png) · [Whole put panel](D:/ApexRepair169-2b8e2e16/doc171/b171/screens/PE.png) · [Thin bid](D:/ApexRepair169-2b8e2e16/doc171/b171/screens/insufficient-bid-summary.png) · [Mobile call](D:/ApexRepair169-2b8e2e16/doc171/b171/screens/CE-mobile.png) · [Unmodified generated fill](D:/ApexRepair169-2b8e2e16/doc171/b171/screens/engine.png) · [Browser results](D:/ApexRepair169-2b8e2e16/doc171/b171/screens/results-all.json)

The real observations described in [Doc 170](170_AFTER_CLOSE_INTEGRATION_22DEC.md) remain the honest baseline. The 283 held publications were observations of **one** trade. Only 16 had all six readings together, no publication qualified, and the best coverage was about 65.2 points. The first held top bid observed was 455 for 1,040 units. The new code cannot reconstruct missing live observations or make those sizes sufficient after the fact. The most optimistic screenshot is a controlled example.

## Repairs and challenges

### 1. AVWAP and levels

The chart selector now checks for relevant, fresh instruments before a newer but unrelated packet can displace a usable backup. It selects a whole packet. It keeps option and futures identities separate, covers the ATM, two ITM and one OTM on each side, and rejects pre-open futures prints even in the fractional opening second. Missing average price or volume no longer discards a usable price-only observation for support and resistance. Volume-dependent anchors and swings still require valid inputs. Malformed prior data and Boolean volume cannot certify a candle. Confirmed pivots, a full opposing 15-minute candle, the selected 5-minute bounce and 1-minute extension keep their previous meanings.

### 2. Nifty 50

The old single slot could lose the causal endpoint to a second quote later in the same second. The fixed-size history now keeps the last two publications per second. The test uses all 50 stocks on 1-, 5- and 15-minute intervals. It compares against the exact earlier quote and separately rejects a future-only observation. The primary equity fallback requires an unambiguous row on the dated basis. The engine no longer presents an exchange print up to two seconds in the future as age zero, or a pre-session trade as a current return. Quote and depth clocks remain separate. A fast clock may become eligible on a later publication. The packet itself is retained.

The cash reader could remain indefinitely quarantined after a failed disconnect while fresh empty files satisfied the publisher watchdog. A monotonic lease bounds the unconfirmed disconnect. The child can be retired before another reader starts. Successful swaps, failures, phase, elapsed time and largest completed gap are distinguished. A private 20-byte marker reports the last worker stage across processes without a heartbeat file or another thread. The 45-second file guard and 60-second reader grace are unchanged. This does not identify the historic cause of the 272.08-second gap. In bursts above two frames per second a usable earlier endpoint can still age out. A mapped universe of 50 does not mean 50 fresh, matched returns.

### 3. Order book and exit liquidity

A held grade checks the same contract, key, row, side, expiry, size and fill clock. A stale mark invalidates that option's current bid without wiping out unrelated history. A fresh price with an older or pre-fill depth timestamp cannot earn full-size status. A thin new top cannot be combined with an older, deeper ladder. Without an observer ladder, a one-level estimate is allowed only when both matching engine top-bid sources independently cover the full holding after fill. Changing the strike or receipt order cannot borrow another instrument’s estimate. Queue changes remain proxies. They cannot establish trader identity, executions or spoofing.

### 4. Open interest

A stored calculation previously borrowed the next OI poll and produced +19.7375 in a one-observation test. Each prepared observation now retains its own poll set and IV reference. Both endpoints and the chain clock must be causal. Recentring cannot turn different strikes into the same observation. Invalid clocks, aliases and missing forwards cannot supply evidence.

### 5. Support and resistance

Tests now separate price-only reactions from AVWAP evidence and require departure, return and escape. Coverage still depends on fresh, independently tested levels. It can remain low when the market has not made a valid retest. Trading the same zone more than once or displaying additional research context does not create another factor budget.

### 6. Seller pressure

Wing IV remains relative repricing evidence. There is no direct observation of a particular writer, position or forced exit. The same market data can arrive through browser and observer, but the design selects one reading and never adds two votes for the two paths.

### 7. Combined score, history and conductor

A stale held mark, invalid or mismatched live identity, replaced trigger and nonmatching source cannot qualify a composite. Independently usable evidence remains visible. The original budgets are 15, 20, 30, 12, 15 and 8 points. The combination keeps its missing-weight bounds and opposing evidence. Coverage just below a boundary cannot round up to a misleading 75% on the score cards. A source repeated under an alias cannot cast a second vote. Trial accounts do not become source books. Current alignment and pre-trigger evidence have different clock rules.

The panel now checks rendered child labels, geometry, clipping, actual peer content and stale status. A late exact observer reply can supply the journal even when the tab retains better current evidence. Future and malformed replies cannot monopolise the saved state. The lag budget includes time already used at the gateway. The visible stale-mark label no longer causes the diagnostics to report that every card is absent. Flat peer commentary rejects invalid Boolean, nonfinite and out-of-range coverage inputs.

### Startup, recording and recovery

The feed verifies primary and extra depth tokens against the exact quote instrument. It recognises the installed SDK's message-only acknowledgement and rejects explicit failures. Already accepted batches survive a partial band failure. Missing primaries get a bounded retry, with optional requests behind them. The eight-extra cap stays in place. A partial final join is torn down before retry, and a still-connected handler cannot be silently replaced. The original session window and instrument-selection rules are retained. These checks establish request handling only. They cannot prove broker delivery.

The observer verifies the day, publication clock, generation and saved counters before reuse. A lower rejected sequence no longer invents gaps. A same-second change of pause, stale mark or position identity is visible. The journal and snapshot can fail separately. A temporarily unavailable byte count is accepted only with explicit evidence of failed detail logging. A same-second restart can recover the actual length without duplicating a valid entry. A crash between two separate file operations can still leave an unmatched detail. Independent native tests covered a locked destination, a regressive state, child loss, a 30-second retry and clean exit.

### Accounts and timing of costs

Both entry and later review now check the actual instrument and the lower timestamp bound. A reindexed valid contract can be priced. Missing, negative, Boolean and mismatched references are rejected. The funded and depth views check original fill, sale request and exit timing. A missing prior balance, a late source or a stale, unresolved sale cannot manufacture a priced result. The voice panel withdraws an invalidated quote even within its cache interval. All-in sizing, risk settings, routing, pressure rules and strategy thresholds are unchanged.

The four independent paper accounts remain conductor with entry, plan and pressure, trial_summit with original Summit, trial_plan_pressure with plan and pressure, and trial_entry with entry alone. All 16 account-by-case comparisons matched Doc 170 for the captured action and receipt fields. Sixteen is the number of comparisons, not a trade count.

| Constructed case | Account outcomes shared by both versions |
|---|---|
| Accepted | Four closes at 975 units each |
| Fallback | Four closes at 975 units each, with the deliberately induced context fault isolated |
| Decline | Conductor and entry-only refused the case. Summit and plan plus pressure held 975 units each. |
| Expiry | Four closes at 1,690 units each. The generated sale also verified charge arithmetic and insufficient bid rejection. |

The evidence compares contract, side, source, trigger, position, recorded times, quantity, entry, exit, plan, reported P&L and saved balance when present. A pricing omission is never substituted with a zero. No historical return, win rate, runner retention or new profitability is inferred.


## Latency and delivery evidence

### A blocking operation removed

The flat trade card wrote a JSON file synchronously in the engine. A reader holding that file could make the engine wait through the Windows retry budget. Held and flat writes also shared a temporary path. The current implementation serialises both through a short-lived writer, keeps at most one pending transition, retries failed updates, and joins at shutdown. The live startup now imports the optional display modules before the first step. An optional import failure can retry later.

In the repeated lock test, **median submission fell from 160.015 ms to 0.748 ms**. This measures the time the engine caller spent handing off one advisory card. Disk completion still took about 160 ms. The first original call took 206.75 ms. The first revised call took 3.48 ms following 85.92 ms of optional module loading during setup. All 11 attempts on each version recovered after release. A separate test blocked the actual writer and verified 20 opposing writes in order. An extended stall can still delay a card and an intermediate display transition can expire. That path does not carry trading ticks or account records.

The engine also calculates one futures change vector in place of two and computes two Boolean hit fractions without NumPy reductions. The test checks the original directional call order and numerical results including the threshold boundary, empty list and nonfinite scores.

### Measurements on the same machine

All phase times below are milliseconds except packet times in microseconds. Each private, CPU-pinned run used 700 generated engine steps, 140 publications and 32,768 generated quote or depth packets. These were tight-loop measurements, with no exchange clock pacing. The same core was reused. The machine's own research was running. These are observations under varying load. They do not establish a stable speedup or a worst-case bound.

| Run in order | Step median | Step p99 | Step maximum | Publish p99 | Publish maximum | Quote p99 µs | Depth p99 µs |
|---|---:|---:|---:|---:|---:|---:|---:|
| A original | 7.62 | 42.64 | 157.95 | 8.21 | 8.87 | 36.3 | 53.3 |
| A revised | 5.69 | 30.40 | 199.30 | 12.47 | 136.83 | 115.6 | 203.7 |
| B revised | 6.44 | 25.13 | 64.24 | 8.47 | 20.27 | 47.6 | 68.7 |
| B original | 6.49 | 29.68 | 72.14 | 23.48 | 54.19 | 78.2 | 124.8 |
| C original | 6.13 | 24.29 | 62.70 | 8.63 | 8.80 | 25.1 | 35.5 |
| C final | 5.58 | 16.01 | 23.97 | 10.74 | 51.42 | 26.4 | 39.2 |
| Traced original | 6.93 | 27.49 | 57.30 | 7.39 | 8.61 | 33.2 | 48.2 |
| Traced final | 6.05 | 19.74 | 39.98 | 11.54 | 16.75 | 25.3 | 36.8 |

A and B are the paired original and revised runs before preloading. C uses the final source. The last two rows add timing probes and must be compared with each other only. In the final uninstrumented pair, step p99 fell from 24.29 to 16.01 ms, while publication p99 rose from 8.63 to 10.74 ms. The first revised run had a 199 ms maximum step and a 137 ms maximum publication. These outliers remain in the receipts. One later measured slow publication coincided with a generation-one collection. Two file opens occurred on first publication in both instrumented runs. These observations do not identify the cause of the earlier maximum.

The engine harness used its private simulator mode. The live-only card path has a separate test with actual Windows locks. All eight runs matched on the digest of 140 sampled states covering the champion, ATM, owner and four accounts' capital, position key, quantity, trade count and pending key. This digest does not compare every byte of engine output.

Every packet trial verified the private table sequence and row count, and drained the ordered test queue without loss. The generator put each packet into the queue itself and drained it every 128 packets. This is a bounded unit workload. It cannot test loss before receipt, the live network, true recorder backpressure or all-day disk saturation. The cash scheduling check likewise used 8 × 7 generated seconds, one CPU and a separate artificial CPU load in half the cases. All 56 swaps succeeded with no skipped second. The maximum interval was about 1.052 seconds.

## Twelve independent reviews

The four teams worked in waves. Codex allowed three concurrent reviewers plus the integrating reviewer. The scores below are the reviewers' own assessments or measured passes on their stated cases. Their scales differ. No average or completion percentage is justified. The reports describe each private copy before later integration fixes.

| Team | Review | Local assessment | Challenged behavior |
|---|---|---|---|
| 1 | [Cash worker](D:/ApexRepair169-2b8e2e16/doc171/a1/scratch/report.md) | 9/10 | Reader lease, failed swaps, recovery |
| 1 | [Flow and liquidity](D:/ApexRepair169-2b8e2e16/doc171/a2/scratch/report.md) | 38/38 cases | Quote identity, later REST updates, bid evidence |
| 1 | [Anchors and weights](D:/ApexRepair169-2b8e2e16/doc171/a3/scratch/report.md) | 9/10 | Exact endpoints, session start, backup charts |
| 2 | [Visibility](D:/ApexRepair169-2b8e2e16/doc171/a4/scratch/report.md) | 8/10 | Actual labels, occlusion, clocks |
| 2 | [Peer comparison](D:/ApexRepair169-2b8e2e16/doc171/a5/scratch/report.md) | 9/10 | Source aliases, peer states and fills |
| 2 | [Observer](D:/ApexRepair169-2b8e2e16/doc171/a6/scratch/report.md) | 8/10 | Worker generation, clocks and atomic publication |
| 3 | [Engine path](D:/ApexRepair169-2b8e2e16/doc171/a7/scratch/report.md) | 8/10 | Blocking file calls and exact calculations |
| 3 | [Accounts](D:/ApexRepair169-2b8e2e16/doc171/a8/scratch/report.md) | 9/10 | Reindexed contracts, funding and voice |
| 3 | [Feed startup](D:/ApexRepair169-2b8e2e16/doc171/a9/scratch/report.md) | 9/10 | Incomplete batches, retries, depth capacity |
| 4 | [Latency challenge](D:/ApexRepair169-2b8e2e16/doc171/a10/scratch/report.md) | 11/11 cases | Failed writes, bounded handoff, parity |
| 4 | [Recovery challenge](D:/ApexRepair169-2b8e2e16/doc171/a11/scratch/report.md) | 33/33 cases | Corrupt restarts, same-second receipts, sale clocks |
| 4 | [Acceptance challenge](D:/ApexRepair169-2b8e2e16/doc171/a12/scratch/report.md) | 12/12 cases | Journal adoption, stale labels and partial log errors |

### Failed checks retained

- An earlier stock test expected no reading when a later quote had overwritten the exact endpoint. The revised test proves equality with the clean endpoint and rejection when only the later quote exists. A test that expected a future print to have age zero was corrected to require causal session timing.
- An older generated holding lacked the row ID supplied by the quote. Its positive fixture now has the matching ID. Mismatch and single-missing-ID cases are explicit negatives. The observer fixture's clock object also lacked the Date constructor used by the new checks. A generated Date subclass keeps the mocked time and constructor.
- The cross-process marker test first pointed at another private copy, then hit a Windows subprocess allowlist mismatch. The corrected private check permits the specified helper and confirms recovery and cleanup in two processes.
- The first stale-mark browser check exposed lost history across all three flow-related factors. The revised code invalidates the specific held endpoint. The subsequent wake check accidentally used the unchanged simulator entry, where live aging is disabled. The corrected test uses the generated live-mode envelope with a controlled source clock and verifies actual withdrawal.
- The observer suite deliberately throws on a file failure. Its expected error message is retained in the output. The fallback account test separately injects a clock and peer fault and checks containment. No failed run was counted as a successful rerun.
- The first flat-card handoff still took 131 ms. A separate import experiment took about 51 ms to load optional modules. This led to the final preloading change and repeat file-lock trial described above.

## Installation and retained evidence

Installed locally at 17:11:50 IST. The 49 changed paths comprise 25 application files, four research test harnesses and 20 test files. Existing credentials, recording folders, account state, execution settings and unrelated changes were excluded. No Git commit, push or service restart was performed. The active nightly scheduler was identified by process ancestry, creation time and script. Integration waited for its indicator stage to finish. A separate import check of the remaining premium research steps found no overlapping application files along the checked paths. No trading process, trading port or live shared table was present during the swaps. Files were backed up, swapped individually with preimage checks, then verified. This is not a single transactional filesystem operation.

- The preloading change and its test were the only differences between the full UI verification candidate and final candidate. The private test runner set a private root, generated inputs and separate mappings. The final code passed 173 focused Python cases, account construction and the four generated scenarios. The dashboard passed 18 JavaScript suites and two browser runs across 17 widths, including comparison of the prior position and account dimensions. The additional selection passed 61 checks with one saved holding case explicitly excluded. That case's three prose assertions passed separately on a generated engine holding. The clock suite passed 23 checks. Some suites exercise the same paths. These numbers should not be added.
- A new copy made by rereading 414 files from the workspace passed 173 Python checks, 18 JavaScript suites, account construction and a fresh browser check of the two held sides, stale mark, delayed wake and thin bid. Its peer groupings, factor values and account counts matched the full screen run. [Installed-file screen results](D:/ApexRepair169-2b8e2e16/doc171/installed171ui/screens/results-fast.json).
- The hashes below cover an allowlist of 414 source, test and dependency files. They are not commit hashes. The last digest includes original line endings in unchanged files. The installer also verified all 49 changed files byte for byte. The report and receipts themselves are outside that allowlist.

| Source | SHA-256 |
|---|---|
| Doc 170 baseline | f65c89a9326f93bc0bb59b011c3a42b6892c6a78883679b5238ded11ff7dab2b |
| Full browser candidate | 54a5fe809045e5d5d9db92421e7332a4b579232d46be50126dba6416a32868d8 |
| Final assembled candidate | 2f872806380fabe6f5fdee38e84618e86221287b754bb71b39feac7bcf7437b4 |
| Read back from the workspace | 7b2a8d6beb88a0057dbd5c728cec035b42f898e1e91d73509dbb09334fac295b |

[Machine-readable receipts](171_PREOPEN_RECEIPTS_22DEC.json) · [File-by-file installation record](D:/ApexRepair169-2b8e2e16/doc171/installed.json) · [Private check outputs](D:/ApexRepair169-2b8e2e16/doc171/) · [Generated scenario comparison](D:/ApexRepair169-2b8e2e16/doc171/compare.py)

### What only the next session can settle

Live acceptance still needs real authentication and symbol resolution, a genuinely current 50-name stream, sufficient 1/5/15-minute and prior-session history, correct CE and PE transitions through changing strikes, real top-bid depth and visible peers, actual pause and reconnect recovery, source-to-screen timing and end-of-day recorder reconciliation. When an input is absent, its exact reason matters more than a coloured number. Nothing in this report guarantees a grade, gain, uninterrupted session or zero missed ticks. No authority to change trading strategy or run a replay is implied by these repairs.

