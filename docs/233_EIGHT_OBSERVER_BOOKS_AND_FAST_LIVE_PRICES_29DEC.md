# 233 · Eight observer books and faster LIVE prices

29 December 2026 IST · Release checks ahead of 30 December · Desktop base `eb353577` · ApexOptionsLatest base `bd7edda3`

**Verdict.** The installed launcher and eight observer accounts passed the offline checks below. The normal live launcher starts the existing observer with tracking enabled on this installation. A quote now reaches the held card one display callback earlier in the controlled browser test. Only an actual open can establish exchange delivery, live latency and session continuity. No historical replay, real order, market launch or account promotion was performed.

[Doc 232](232_FORWARD_PREMIUM_EVIDENCE_AND_QUIET_PERIODS_29DEC.md) explains the new premium hypotheses and the prior session's observed ledgers. Its generated output and source fingerprints predate the hardening in this release. Use this document for the subsequent launch and timing checks. No result here demonstrates profitability.

## 1. What will start

The live gateway starts `Recorder` in `apex/evidence_recorder.py` when `APEX_LAUNCH_MODE=live`. It creates one Node worker with the existing 96 MiB old-space limit. All eight below run there independently of the browser. They use published engine states and evidence inputs, have separate journals and cannot send orders or vote in the conductor. Running with the standalone check command does not start a live session.

| Paper account | Snapshot field | Evidence journal prefix | What it observes |
|---|---|---|---|
| Raw score | `srPaper` | `sr-paper-` | Raw S/R extremes |
| Coverage-weighted | `srPaperWeighted` | `sr-paper-weighted-` | Coverage-adjusted S/R extremes |
| Buy at the level | `srLevel` | `sr-level-` | Tests of a strong level |
| Level and score agree | `srAgree` | `sr-agree-` | Level touch with aligned score |
| Failed break | `srTrap` | `sr-trap-` | Return after a break |
| Premium after costs | `labExpansion` | `premium-expansion-` | Whether the option can clear estimated full-size costs |
| Add trend confirmation | `labContinuation` | `premium-continuation-` | Confirmation from trend, peers and flow |
| Protect gains earlier | `labProtection` | `premium-protection-` | Protection variant of the confirmed entry |

The environment check found Node, the default port 8780 and an enabled paper configuration with the same starting capital as the launcher. The existing `APEX_SR_PAPER_ON=0` override would disable the group. It was not active. The engine's Pullback / Opening range pair, all-in maximum affordable whole lots, schedules and Round 1 rules are unchanged. An idle paper account with no qualifying signal is a valid outcome.

### Evidence at the actual open

1. On the first accepted in-session publication from 09:15 IST, look in `data/evidence/worker.log` for the **new** `paper accounts 8/8 verified at …` line with all eight field names. An old line cannot establish the current session. The receipt checks that the accounts have processed the publication and that their journal initialization succeeded. It does not wait for a buy.
2. In `data/evidence/current.json`, confirm today's day, advancing `at`, eight matching account timestamps, each enabled, plus advancing `srObserver.publications` and `premium.seen`. Watch for `health.failures`, `publicationGaps`, `gapCount`, `guardCount`, `rejected` and worker restarts. A receipt by itself cannot prove uninterrupted operation. Missing, stale or damaged evidence should disqualify an affected comparison.
3. On the current dashboard, hover over tick age to see the sample count and p95 including the browser queue. Check the held card's NOW tooltip for quote timing. The numerical score, valuation, bid depth and probability can have different update times. A faster last trade cannot establish a full-size exit price. New gateway settings apply on normal launch and the page must load the updated scripts.

## 2. Fixes and fault tests

* **Journal and publication integrity.** The worker checkpoints an idle account, publishes an execution change within the same second, and still writes only one market detail row per second. A file-lock retry yields to incoming publications. Recovery refuses incomplete journals and prevents duplicate close events if the last dashboard snapshot was behind the journal. A failed book stays visibly unavailable. A damaged shared premium decision log withholds the three dependent accounts.
* **S/R books.** Repaired stale ranking status and tightened quote and restart validation. Matching requests can reuse the same full-size quote inside one publication. Decisions, account capital and later publications remain independent. The level benchmark now exercises active inputs.
* **Premium books.** Reject mismatched expiry, key, duplicate rows and stale IV input. A missing ATM reading no longer consumes the first valid break. Handle incomplete initial packets and overlapping measurement windows. Equivalent quote work and repeated history scans were reduced. Three premium accounts were exercised for both calls and puts with a non-expiry fixture.
* **Startup and restart.** Six generated tests launched real child Node processes through the gateway's command and environment with a controlled clock and private files. The healthy case initialized all eight journals, recovered after restart and closed once, including a subsequent terminal restart. Separate missing, unterminated and torn journal cases showed seven healthy accounts. A damaged shared premium log left five. A stale snapshot did not duplicate final records.
* **Intrasecond execution.** Five publications over 0.8 seconds exercised all eight snapshots. Two level accounts each bought 975 units and exited on later publications. One market detail sample was recorded. The other six accounts were not required to trade in this fixture.

### Generated load with disk writes

`research/audits/observer_load233.cjs` used the worker's line handler with a test clock, 150 generated option rows, one instrument with simulated depth, a private directory and real journal writes. The 1,201 inputs have timestamps spaced 250 ms apart and were delivered as fast as the test could generate them. All 301 whole-second checkpoints contained eight current, enabled accounts. Final counters matched 1,201 observer and premium publications with zero rejected inputs, gap counters, guard events or recorded failures. There were 301 detail rows.

| Handler timing in this run | Median | p95 | p99 | Maximum |
|---|---:|---:|---:|---:|
| Combined observer, ms | 2.506 | 11.572 | 16.776 | 61.377 |

This includes input encoding and synchronous disk work in the fixture. It excludes the live feed, gateway pipe scheduling and trading engine. A separate two-account pricing benchmark measured 16.4 versus 29.0 microseconds median and 56.8 versus 101.4 microseconds p95 for shared versus separate work. Its maximum was worse at 3,567.6 versus 2,520.1 microseconds. There is no claim that all latency tails improved.

## 3. Why the LIVE price looked late

The gateway slept 20 ms per poll even though a comment said 4 ms. Windows sometimes extended that wait. The card then queued a second animation callback after the quote callback. A later state publication could also overwrite an already displayed quote with an older price. Before a trade had its first score, the card reread previous score and chart storage at quote frequency.

* The dashboard requests `/ws/ticks?clock=1&fast=1` on its existing socket. Only this combination requests a 4 ms polling interval. Other clients retain 20 ms. No new feed subscription or engine thread was added. The gateway rejects copies spanning two registry versions, retries on a consistent version and retains the row sequence checks.
* On Windows 10 build 19041 or newer, the fast socket requests 1 ms timer resolution in the gateway and balances a successful request when the pump exits, fails or is cancelled. The ordinary timer remains available on unsupported systems. This can add wakeups, power draw and scheduler contention. It cannot guarantee a 4 ms deadline. See [Microsoft's timer resolution notes](https://learn.microsoft.com/en-us/windows/win32/api/timeapi/nf-timeapi-timebeginperiod).
* The card updates in the already scheduled frame, remembers received intraframe extremes, and skips unrelated source-wait rendering. When the exact current expiry, strike, side and instrument match, the comparison uses the held quote's age instead of treating the state envelope's time as the price time. Late rows and pending callbacks from a sold purchase are kept out of the next position.
* A same-owner quote uses in-memory history. Restore checks still run on an owner change, state refresh and regular age refresh. The score and chart remain available on reload. Queue time is included in the top strip's recent tick-age tooltip.

### Gateway timing and integrity

Private 512-row array, 12 changed rows per interval immediately after sampling, 100 intervals per mode. These measurements include a full interval plus conversion and parsing into a local sink. They exclude the broker, network, rendering and exchange transit.

| Request | Median ms | p95 ms | Max ms |
|---|---:|---:|---:|
| 20 ms default | 33.288 | 42.311 | 51.207 |
| 4 ms alone | 16.653 | 19.010 | 32.798 |
| 4 ms with Windows timer request | 5.365 | 16.109 | 22.076 |

The 150-row integrity case verified every expected ID and price on 100 successive polls, or 15,000 row observations. A separate private shared-memory torn-row test also passed. **The browser is a latest-price display.** Two writes to the same instrument between reads can produce just the latest price. The test checks that case explicitly. The observer consumes publications. Neither counter is a market tick audit. No change was made to the engine's input, feed or tape writer.

### Controlled Chrome comparison

The test loads the real page markup and price scripts in offline Chrome with a simulated socket, a previous trade in storage, generated prices and stepped animation callbacks. Four batches of 1,200 updates used the same browser. The updated scripts ran first and last. The old scripts came directly from public main at `bd7edda3`.

| Batch | DOM callback count per price | Old history reads | Median / p95 / p99 synchronous ms |
|---|---:|---:|---|
| Updated 1 | 1 | 0 | 0.3 / 1.0 / 3.2 |
| Prior 1 | 2 | 3,600 | 0.8 / 2.2 / 3.4 |
| Prior 2 | 2 | 3,600 | 0.7 / 2.7 / 4.3 |
| Updated 2 | 1 | 0 | 0.5 / 1.4 / 2.9 |

Each updated batch kept ₹118 after a delayed ₹103 state and an even older ₹18 quote. The prior card fell back to ₹103. A burst retained ₹147 high and ₹87 low. A pending ₹156 print at exit did not leak into a new ₹90 trade. The test checks DOM changes before actual screen refresh. Shorter runs varied, including one p95 of 7.6 ms updated versus 3.3 ms prior. The repeatable improvement was one fewer callback and no repeated history reads. The table does not promise a user-visible millisecond deadline.

## 4. Verification record

* The installed virtual environment passed `run_apex.py check`, including paper-only mode. This is an offline installation check. It does not authenticate a market session.
* The trading-boundary check passed 72 sizing boundaries. Config syntax, live policy defaults, launch gate, child environment, strategy, prediction, shared table and feed paths passed the comparison against the local base. The engine, rules and trading config were also compared with public main.
* The first combined run passed 367 tests and 24 subtests. After the last price-history change, the expanded run passed 369 tests and 24 subtests in 236.61 seconds. The suites overlap. Do not add the counts. The independent WP5 torn-row test used optional HTTP test libraries in a disposable folder. Nothing was installed into the runtime.
* This release adds only the scoped source, tests, audit utilities, documentation and selected Doc 232 exhibits. The public repository has its own parent history. Neither historical tapes nor local secrets or cache changes belong in this release.

### Reproduction

Use Python 3.13, Node, Chrome and Playwright with the local browser dependencies available. The two-version comparison requires Git history containing the public base. A normal run of the frame test uses just the current scripts. The full regression selection below is explicit to avoid invoking replay jobs.

```powershell
.\.venv\Scripts\python.exe -B run_apex.py check
# In the original desktop history
py -3.13 -B research/audits/boundary229.py eb353577
py -3.13 -B -m tests.test_fast_quotes233
node tests/eight_observer233.cjs
node tests/forward_lab233.cjs
node tests/sr_quote233.cjs
node tests/sr_book_230.cjs --cost
node research/audits/observer_load233.cjs
node tests/price_frames233.cjs --compare
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_evolution_223.py `
  tests/test_evolution_accounts_223.py `
  tests/test_evolution_evidence_223.py `
  tests/test_session_evidence_168.py `
  tests/test_integration226.py `
  tests/test_sr_compare230.py `
  tests/test_sr_pair230.py `
  tests/test_sr_level_books_29dec.py `
  tests/test_install.py `
  tests/test_ops169.py `
  tests/test_review229.py `
  tests/test_audio.py `
  tests/test_dayrange_29dec.py `
  tests/test_premium232.py `
  tests/test_plan19.py::test_d115_signal_recorded_on_the_trade_and_in_the_learning_record `
  tests/test_summit_engine_16dec.py::test_engine_accounts_decide_a_real_trigger_each_by_its_own_rules `
  tests/test_xswitch_15nov.py::test_offline_account_pools_the_shadow_books_like_the_engine `
  tests/test_fast_quotes233.py `
  tests/test_eight_observer233.py `
  tests/test174_prices.py `
  tests/test172_continuity.py `
  tests/test_page_scripts.py `
  tests/test_page_25dec.py `
  tests/test_page188.py `
  tests/test_ui_layout.py `
  tests/test_live_card_25dec.py
```
