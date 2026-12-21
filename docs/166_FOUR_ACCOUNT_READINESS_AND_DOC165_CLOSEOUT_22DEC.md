# 166 · Four-account readiness and remaining findings from Doc 165

**Tuesday 22 December 2026, IST · local working tree · live-feed paper trading only**

## Decision before the open

The code passed the local four-account launch checks. **The full preflight returned NO-GO.** Breeze reported an expired session key. Credentials were not replaced. TLS and the raw WebSocket handshake passed. Contract-token resolution, the current Nifty quote, authenticated WebSocket access and live candle delivery remain unverified. The successful raw handshake proves transport access only.

Use the private session prompt in the project directory. A token must stay out of chat and Git.

```powershell
py -3.13 run_apex.py session
py -3.13 run_apex.py preflight
```

Use the usual launcher only after GO. Confirm four loaded accounts, a current feed heartbeat, advancing quote and depth times, and the breadth coverage displayed in LIVE. A working price socket does not establish that the independent stock candle socket is delivering all 50 stocks.

| Account | Role | Applied features |
|---|---|---|
| conductor | Lead | Advanced Entry + Exits + Pressure |
| trial_summit | Comparison | Original Summit |
| trial_plan_pressure | Comparison | Exits + Pressure |
| trial_entry | Comparison | Advanced Entry |

All four retain all-in whole-lot paper sizing. The next-print convention, existing exit and admission rules, allocation, routing, time windows and policy thresholds remain in place. No historical replay, live launch, order, deployment, commit or push was made. No worker or schedule was changed.

## Findings resolved or bounded

* **Launch and recovery.** [Launcher](../run_apex.py) and [engine](../apex/engine_main.py) share [policy checks](../apex/engine/summit_readiness.py). Each requires the expected name, type, source membership and feature set. A failure in a required comparison book uses the existing failed-start retry path. Other comparisons remain isolated. A wrong-day, unreadable or incomplete account checkpoint cannot silently restart these accounts at fresh capital. The strict reader leaves the original file intact. Operators should resolve a refused start before relying on signals. Errors while stepping an account appear on its card for that session.
* **Authentication.** The local session prompt hides its input, parses the full redirect or token including the API_Session spelling, rejects empty and malformed input and swaps in the credentials file only after a complete write. The token's validity is checked at preflight. Tests used dummy values in temporary directories. No personal token was collected.
* **C-01 and H-01/H-18.** A new [independent net ledger](../apex/engine/summit_net.py) carries costs through the day. It uses the [existing dated charges and validated ladder](../apex/engine/summit_entry.py). A cheap upper-bound check skips unnecessary late-take depth scans. A sale still has to satisfy the full-size sweep. Exit requests retain their time. Delayed source copies and stale prices cannot be priced using a later ladder. Emergency exits stay available. Saved depth no longer compresses gaps between levels or truncates fractional quantities. [The after-close report](../research/audits/doc151/live.py) recomputes the estimate from the stored fill photographs, verifies it against the account and withholds a result on mismatch. It uses the same pricing implementation, so the comparison checks consistency. Independent arithmetic tests check fees, proceeds and remaining cash.
* **C-02 to C-04 and H-07.** Retested the raw-print sign, translated IV smile, cancellation and matched-wing handling. The two REST requests are still separate. The poller now records both local receipt times, rejects an invalid or duplicated contract, checks supplied side and expiry, and requires at least 80% actual strike overlap relative to the larger side. Only matched pairs enter a new snapshot. This can affect OI-dependent inputs if the broker sends bad data. Existing coverage intent is preserved. An expiry change clears the OI change baseline. LIVE withholds the score when receipt skew exceeds five seconds or the earlier leg is too old. This five-second limit affects the display only. Receipt timing cannot establish exchange simultaneity, order intent or writer identity.
* **H-02 and H-16.** The scenario record now includes the zero-drift, continuous, infinite-horizon barrier references for cost recovery and the positive target, separate from the finite scenario counts. They have no vote. The first minute uses a historical source rate. The subsequent bid-conditioned estimate can jump even at a constant bid. The detail panel flags the older model and method change. These data cannot justify a new cutoff, higher win rate or calibrated probability for the advanced account. No new outcome model was trained.
* **H-03 to H-06.** Occupied Pressure now also shows elapsed minutes. A busy signal source can still miss a second reversal. The 1,800-second signal hold, premium-only exits and account-wide cheaper re-entry rule are intentional strategy choices under the standing constraints. There is no invented second signal. Detached peak and stale-mark handling were retested. An exit profit on the gross account need not be profitable after charges.
* **H-08 to H-12.** Preserved the existing instrument, expiry and volume resets, independent weight coverage, policy-scoped journals and warning language. The separate candle process is supervised from the background bootstrap with retries of 3, 6, 12 seconds and so on up to 60 seconds. A dead candle reader exits its child instead of leaving a permanently silent observer. There are no additional broker calls on the tick callback. Browser suspension and broker outages still create real gaps.
* **H-09.** The current session's weekly dates are 22 and 29 December, with the December monthly contract on the 29th. The [2026 F&O calendar](https://nsearchives.nseindia.com/content/circulars/FAOP71777.pdf) covers the current horizon. The [NSE 2027 trading-calendar endpoint](https://www.nseindia.com/api/holiday-master?type=trading&year=2027) returned an empty object during this check. A January closure alone cannot validate all of 2027. The coverage check now flags that incomplete year as soon as a required expiry crosses into it. Verify the complete F&O schedule before adding the year to NSE_COMPLETE_CALENDARS. No dates were guessed.
* **H-13/H-14.** Clean mid-session shutdown waits for outstanding writers and saves current history before exit. The entry checkpoint writer flushes and syncs the temporary file before the swap. Unexpected process loss can still lose the latest uncommitted interval. Registration snapshots are detached before queuing. Recorder failure, queue pressure, drops and packet-application exceptions reach the dashboard. These counters are sampled by the feed supervisor outside the quote handler. They cannot measure packets never sent by the broker.
* **H-15/H-17.** The time-based flow window and adaptive reference checks were retained. Profiling found repeated expiry-day IV reconstruction over empty rows during late startup. [Council](../apex/engine/council/__init__.py) reuses only the immutable strike set and current raw ATM observation. [Each strategy](../apex/engine/council/c20_9x.py) still owns its averages and variance. Only the leading interval with neither a usable forward nor spot is skipped. Later holes and missed strategy calls retain the original calculation. Exit checkpoint ordering now sorts only open books. Historical selection and attribution issues in [Doc 165](165_DOC162_AUDIT_CORRECTIONS_22DEC.md) still apply.

## Reading gross, depth and all-in net

1. **Gross** is the original decision account. Its balance is unchanged by either estimate.
2. **Depth net** uses that paper quantity against the available levels, less estimated charges. Its later quantities still come from the gross account.
3. **All-in net** starts each account at ₹100,000. It uses the most lots affordable after buy fees, sweeps the asks and bids and carries the net balance forward. A smaller quantity is allowed only for affordability. If the ask ceiling lacks visible depth, the estimate is withheld. The solver uses bounded binary searches. No partial fill is invented. The four accounts are alternative scenarios using the same market data. Their profits cannot be added as if all four orders executed together.
4. **Missing coverage** breaks the all-in chain for that day. It does not turn into a zero return, a last-price fill or a fresh ₹100,000. The fixed-size and gross records remain available separately. The two estimates use the same decision times as their source account. Neither models a different trading path, queue priority or the impact of an actual order.

At ₹100 per unit, the example buys 975 units. Selling 650 at ₹90 and 325 at ₹89 produces ₹87,425 before charges. After carrying the loss and charges, the next ₹100 order can fund 845 units. A second account with no intervening loss still funds 975. The tests also cover insufficient independent quote size, a bad ladder, wrong contract, crossed quote, blackout, delayed exit, future timestamp, save corruption and an altered report photograph.

## What ran and how fast

**278 passed, 1 XPASS, no failures.** The additional pass was a Windows scheduling-sensitive table snapshot test already marked as an expected failure. The selected tests include the paper-only interlock, launcher, four ledgers, entry, plan, pressure, save, restart, breadth and feed tests. An earlier pass caught a wrong dashboard import. A teardown on that run also caught the existing Doc 151 monitor updating its own health file. The clean final run kept the original live-data guard.

All seven Node suites passed, including 10,000 score invariants. The [Chrome fixture](../research/design157/live_ui.cjs) intercepted browser requests. A first comparison found that an open-position note enlarged the mobile accounts panel before any trade closed. That detail now uses the existing state tooltip while there are no closed trades. The rerun passed at 17 widths from 320 to 1,920 pixels. The two panels' held-state dimensions matched the pre-edit source at all 17 widths. These are geometry checks, not a pixel comparison. The closed-trade display has additional lines for its estimates.

The benchmark used a private 97-row registry, all four Summit accounts and generated 22 December prices. The engine ran in simulation mode with the live paper policies, a 0.1-second clock increment and one publication every five steps. Each process had 230 warm-up steps and 1,000 measured steps. Startup is the first step including initialization and publication. It is **excluded** from the steady-state figures. The 50-stock observer, live network and actual market load were absent. Rows below preserve run order. Times are milliseconds.

| Order | Source | First step | p50 | p95 | p99 | Max | Steps ≥100 ms after warm-up |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Before | 1339.587 | 3.441 | 12.307 | 15.137 | 29.244 | 0 |
| 2 | Revised | 596.982 | 4.708 | 15.977 | 21.065 | 56.676 | 0 |
| 3 | Revised | 594.176 | 3.493 | 11.704 | 14.366 | 25.126 | 0 |
| 4 | Before | 1608.463 | 3.640 | 12.941 | 15.123 | 25.241 | 0 |
| 5 | Before | 1382.234 | 3.654 | 12.982 | 15.440 | 23.489 | 0 |
| 6 | Revised | 602.326 | 3.361 | 11.605 | 14.389 | 22.422 | 0 |
| | **Median before** | **1382.234** | **3.640** | **12.941** | **15.137** | **25.241** | **0** |
| | **Median revised** | **596.982** | **3.493** | **11.704** | **14.389** | **25.126** | **0** |

The median startup improved about 57%. The worst revised step was 56.676 ms against 29.244 ms before. The second run had a slower p99 as well. No measured steady step exceeded the 100 ms sampling interval. Startup still exceeds one sampling interval. The first set of paired measurements after the IV change alone showed slightly **higher** median p99, 15.507 ms against 15.009 ms. The final measurements include the subsequent option-cache, import and photograph-scan changes. Six short runs cannot guarantee unchanged live latency.

**Packet verification.** A separate generated burst applied 100,000 quote and depth packets to a private table and queued them for the ordinary asynchronous recorder. All 100,000 updates were counted and every generated record, timestamp and the final line count matched in order. The recorder reported zero drops. Packet application plus enqueue ran at about 47,952 per second in this test. It excludes broker delivery, socket decoding, final disk drain and strategy evaluation. The feed records individual messages while the engine samples a latest-value table. Multiple updates can occur between engine samples. Zero drops in this test cannot establish that every exchange tick arrives or causes its own decision.

## Reproducible checks

[Expiry and recovery integration](../tests/test_summit_live_21dec.py) runs inside a private process with generated prices. [Focused fault and arithmetic tests](../tests/test_readiness_166.py) cover the cache, startup files, independent balances, REST pairing, shutdown, session parsing and observer recovery. The IV equivalence check compares two books with an independent full loop on generated values. The integration test changes the saved best quantity after a priced exit and requires the report to withhold net.

The synthetic timing harness takes an optional source root, measured step count and generated packet count. It uses a private registry and generated expiry-day values. It does not log in. Zero packets were replayed. The third argument sends a new separate burst through packet application and the asynchronous recorder, then verifies sequence numbers and the trailer in the generated file. It does not drive an engine from that file.

```powershell
py -3.13 -B research/audits/doc166/check_synthetic.py . 1000 0
py -3.13 -B research/audits/doc166/check_synthetic.py . 50 100000
```

Focused regression command

```powershell
$env:PYTHONUTF8=1
$env:PYTHONDONTWRITEBYTECODE=1
py -3.13 -B -m pytest -q -p no:cacheprovider --tb=short `
  tests/test_summit_entry_21dec.py `
  tests/test_summit_policy_20dec.py `
  tests/test_summit_live_21dec.py `
  tests/test_summit_16dec.py `
  tests/test_avwap_5dec.py `
  tests/test_summit_odds_21dec.py `
  tests/test_summit_fixes_17dec.py `
  tests/test_summit_engine_16dec.py `
  tests/test_quant_greeks.py `
  tests/test_dashboard_evidence.py `
  tests/test_option_swings.py `
  tests/test_breadth_observer.py `
  tests/test_trade_conviction.py `
  tests/test_save_fast.py `
  tests/test_live_alignment.py `
  tests/test_review_165.py `
  tests/test_live_pick_17dec.py `
  tests/test_wp2.py::test_d124_live_mode_tick_and_warm_state_round_trip `
  tests/test_doc65_16nov.py::test_the_log_rows_wait_when_the_file_is_locked_and_a_junk_bid_is_not_a_sale_price `
  tests/test_speed_21dec.py `
  tests/test_wp6.py::test_holiday_coverage_gap `
  tests/test_readiness_166.py `
  tests/test_chain_budget_13dec.py `
  tests/test_wp1.py::test_f_partial_chain_not_published `
  tests/test_fsutil.py::test_a_refused_chain_snapshot_does_not_raise_or_move_the_version `
  tests/test_live_path_15nov.py::test_a_day_that_fails_to_start_is_not_started_and_nothing_trades_until_it_does `
  tests/test_live_path_15nov.py::test_live_does_not_start_on_a_configuration_problem `
  tests/test_wp1.py::test_c_meta_header_and_footer `
  tests/test_wp1.py::test_d_depth_level_none_keeps_seq_even `
  tests/test_wp1.py::test_e_registry_add_stores_late_depth_token `
  tests/test_wp1.py::test_h_snapshot_retries_a_row_held_odd `
  tests/test_wp1.py::test_on_message_records_inside_the_lock `
  tests/test_wp1.py::test_engineio_messages_dispatched_in_order_on_the_read_thread `
  tests/test_c15_council.py::test_live_day_shapes `
  tests/test_c15_council.py::test_council_strategies_import_and_build `
  tests/test_wp6.py::test_interlock_install_blocks_orders_keeps_data `
  tests/test_wp6.py::test_interlock_spares_every_breeze_call_the_live_code_makes `
  tests/test_wp6.py::test_interlock_patch_requests_allowlist `
  tests/test_wp6.py::test_no_order_calls_ast_guard -rxX
```

These are selected unit and integration tests. No blanket suite or historical replay was authorized. The previous working source used for the timing comparison was a local snapshot taken before this pass. It was not a clean Git checkout. The tree already contained extensive changes. The current implementation and earlier reports need to be packaged separately from private data and credentials before any GitHub push.
