# 211 · Comparing 24 improved shadow books with their originals during a live session

28 December 2026 · Live market data · Paper accounts only

> **Checked 28 December, 04:30** · [Doc 214](214_AUDIT_OF_DOCS_198_TO_213_AND_MENDS_28DEC.md) is the audit of this work. The 24-book comparison and the raised thread level are now **switched off unless asked for** (`APEX_SHADOW24=1`, `APEX_THREAD_BOOST=1`). Where this page says they start by themselves, Doc 214 is right. The 24 books called "improved" here were chosen with hindsight; none has traded a day it had not already seen.

> **Windows update** · [Doc 212](212_WINDOWS_LAUNCH_AND_SHADOW_CHECKS_28DEC.md) supersedes the earlier missing-environment note and initial timing checks below. The project environment now exists, and the standard Windows launcher passed its offline checks. The daily Breeze login is still required.

**The next normal live paper launch starts one additional process for all 24 comparisons.** Each improved book gets its own all-in cash account. Its baseline comes from the corresponding original book already running in the engine. The lead remains `conductor` with `apex_edge` first and `spot_orb45` second. No book was promoted, no broker orders are placed, and no trading hours, entry rules or exits in the original engine were changed.

This updates the standalone-only status in [Doc 210](210_ISOLATED_SHADOW_BOOK_CHANGES_28DEC.md). The earlier research explains the nominations. The new comparison is the first way to observe their actual decisions alongside the originals on incoming live data. **No session result or profit improvement is claimed here.**

## What to look for today

1. Use the normal live launcher after the usual login and preflight. The installed Python 3.13 environment passed `py -3.13 run_apex.py check`. Its live command in this folder is `py -3.13 run_apex.py live`. The separate `ApexOptions.cmd` launcher requires its own setup. This checkout had no `.venv`. The machine's default `python` points to 3.15 and lacks the application packages.
2. Once the engine receives its first native decision frame, look for `SHADOW 24 tracking 24 paper pairs` in the console. The initial `starting` line alone does not establish that any frames were processed.
3. Open **Other books → Shadow books today → Compare 24 after costs ↗** or [the local page](http://127.0.0.1:8780/shadow-24) while the gateway is running. Use the application's own port if different.
4. Look for **Tracking**, **24 book pairs**, a current IST timestamp and increasing processed steps. **Comparable** counts pairs with a usable booked comparison. It says nothing about sample size. A flat pair with zero trades has no performance evidence. The page refreshes every five seconds while visible, retaining filters and sort order. The worker also writes a report when a priced trade closes.
5. At the end of the session use the archived file. Check the recording period, status, open and pending positions, pricing warnings, and that sent and processed counts agree. A completed time window does not prove every exchange tick reached the broker or the laptop.

## Reading the comparison

| Column | Meaning |
|---|---|
| Original | Native paper book observed directly after its decisions. For gross signal books, the displayed result is separately costed at the original decision times. |
| Shadow | The Doc 210 version making its own entry decisions and maintaining independent positions and cash. |
| Trades, wins, losses | Closed, priced trades counted by net result. A zero-net trade is neither a win nor a loss. |
| Net, fees | Booked rupees after modeled buy and sell charges, with total fees shown separately. Open gains and losses are excluded. |
| Δ net | Shadow net less original net. Positive means the improved book is ahead for the observed period. While one side is holding, the two sides can have different amounts of unrealized exposure. |
| Touch | Number of closed trade legs priced at the best quote when a full-size order-book sweep was unavailable. These fills are less certain. |
| Vetoes, unknown | Declined proposals and proposals with insufficient evidence. An unverified input preserves the ordinary decision. A veto does not establish that a trade would have filled or lost. |

Every ledger starts at ₹100,000 with the existing whole-lot, all-in sizing rule. The 16 conductors already use their own fill and net accounting. The comparison checks their recorded quantity, buy fee, sell result and cash balance without deducting fees twice. The other eight books express signals at gross prices. A separate ledger prices their orders using the corresponding frame, the affordable quantity including charges and the same execution functions on each side. It records unaffordable orders separately. It cannot turn a paper execution into a confirmed broker fill.

An unpriced, stale or unreconciled leg can invalidate subsequent sizing. The affected calculation is withheld. A lost source, an interrupted handoff or a worker exception is never repaired with a later price. A per-book native-rule control checks ownership, pending state, contract, fill time and price, quantity, execution basis, exit, fees and cash. If it diverges, that book's improved result is excluded. The other valid pairs remain readable. Shared feed diagnostics are shown separately from handoff failures.

**Do not sum the 24 rows.** Several books trade the same market move. To evaluate a variant, compare its net, number of losses, total losses from its trade ledger, surrendered profitable trades, changes in exposure, touch count and missing evidence against its own original over the same period. A new entry after a veto can change the rest of a book's day.

## Where the records go

The default archive is `data/shadow24/YYYY-MM-DD/<session-id>/`. The most recent relative path is in `data/shadow24/current.txt`. A non-default port gets `shadow24_<port>`. A new launch creates a separate archive rather than appending orders to an earlier run.

| File | Use |
|---|---|
| `comparison.html` | Self-contained snapshot viewable after the application closes. Only the gateway adds automatic refresh. |
| `comparison.json` | Per-pair amounts, validity, period, intervention counts, capture timing, worker lag, packet errors, recorder drops, unstable rows and sequence counts. |
| `decisions.jsonl` | Created on decisions. Includes source, trigger, contract, rule, evidence, result and lookback offsets when applicable. |
| `trades.jsonl` | Created on priced closes. Includes side, contract, quantity, entry and exit times, execution basis, fees, net and cash after the trade. Consult the final JSON for any later invalidation. |
| `worker_error.txt` | Exception details if the worker could record an interruption. Engine startup or handoff failures also appear under `SHADOW 24` in the engine log. |

**Closed** means the comparison stopped at or after the usual flatten time without a remaining holding or pending order. **Stopped** means it ended early or with unfinished orders. **Interrupted** excludes the session comparison. A late start is marked as partial. A restart with prior positions or trades is flagged and net differences are withheld. There is no invented history or automatic stitching. A tracking snapshot older than 45 seconds shows a stale warning and hides the difference column.

## Isolation and limitations

- The [engine hook](../apex/engine_main.py) runs after native trade, publication and heartbeat work. The [producer](../research/audits/doc210/live_bridge.py) copies one complete raw quote table and a small decision summary to a fixed 160-slot, 80 MiB shared buffer plus header. Registry and Greeks are sent on changes or recomputation. No additional subscriptions, second broker connection, second engine, synchronous disk writes or waiting for the worker are required on the handoff.
- The [worker](../research/audits/doc210/live_worker.py) runs at below-normal priority on Windows with the numerical thread limits set to one. It runs the [comparison](../research/audits/doc210/live_session.py), maintains [cash ledgers](../research/audits/doc210/net.py) and publishes the [report](../research/audits/doc210/display.py). The extra process consumes memory and CPU. Its results do not feed back into the lead or original books.
- The [24 profiles](../research/audits/doc210/rules.py) are unchanged. The 16 conductor variants read the original pool's offers. The seven independent paper strategies and Fade60 each run a private order lifecycle. A private control with the filter disabled is used only to detect discrepancies. Neither private set joins the original pool.
- The [live sampling rule](../research/audits/doc210/live_evidence.py) uses the trigger itself and the latest observed frame at or before each 30- and 60-second lookback, at most 250 ms early. Futures evidence requires the futures row. Stale or invalid inputs, guard interruptions and registry changes cannot silently borrow later observations. This live timing adaptation differs from an exact millisecond lookup.
- The engine normally runs on a 100 ms cadence with at least 5 ms sleep. The report measures peak send time, handoffs crossing 95 ms from the start of a cycle and handoffs that began already late. These counters supplement the engine's own timing. They do not prove causality. A full queue, missing heartbeat, bad step or failed comparison stops the comparison rather than blocking the engine or overwriting pending frames. No automatic restart merges incompatible state. `APEX_SHADOW24=0` is the explicit opt-out for a future launch.
- The comparison observes completed engine cycles. The native market feed can receive multiple exchange messages per cycle. Frame counts are **not** exchange tick counts. Even perfect reconciliation cannot guarantee no latency impact or no missed ticks.

## Evidence before the open

No replay, live application, market login or historical tape was used for these checks. The startup and browser checks used isolated observation fixtures.

| Check | Observed result |
|---|---|
| Offline launcher check | Python 3.13 reported Installation OK. The lead pair, comparison modules, local model and paper settings passed. This was not broker preflight. |
| Parallel account configuration | 57 tests passed. Cold construction found 171 originals and 24 private variants with zero engine steps. |
| Standalone account configuration | Same 57 tests passed. Cold construction found 166 originals and 24 private variants with zero engine steps. |
| Windows worker and gateway | One constructed observation received, all 24 controls matched and 24 rows were served. Tested rejection of an earlier launch's report, final save, clean exit and shared-memory release. |
| Conductor and order tests | Concurrent proposals on 16 conductors preserved all 16 control owner choices. A separate test kept a native pending order while its filtered version declined it. A two-level buy produced 975 units at ₹101.9333 with the same ₹68.37 buy fee on both sides. |
| Browser | Headless checks at 1440×900 and 420×850 verified 24 rows, replacement of the snapshot, retained search and page width. |
| Sender with two forecast edges | 1,200 copies of one static buffer with 150 option definitions, refreshed Greeks every third send, and an immediately advanced acknowledgment. Median 0.0733 ms, p95 0.1563 ms, p99 0.2470 ms, maximum 0.8007 ms. |
| [Reproducible sender benchmark](../research/audits/doc210/benchmark_handoff.py) | The same number of copies with 150 option definitions, 150 forecast edges and 50 equity identifiers. Median 0.1012 ms, p95 0.1807 ms, p99 0.2728 ms, maximum 0.7758 ms. Both measurements cover serialization and copying only. They exclude contention, live order bursts, consumer computation and broker traffic. |

Reproducible offline commands from the repository root follow. The last two create disposable processes. None starts a feed or a replay.

```powershell
py -3.13 -B -X utf8 run_apex.py check
py -3.13 -B -X utf8 -m research.audits.doc210.verify --parallel-accounts
py -3.13 -B -X utf8 -m research.audits.doc210.verify
py -3.13 -B -X utf8 -m research.audits.doc210.benchmark_handoff
py -3.13 -B -X utf8 -m research.audits.doc210.check_bridge
py -3.13 -B -X utf8 -m research.audits.doc210.check_page
```

The outstanding evidence is the first actual live session, including how many controls stay aligned at real fills, how many signals lack evidence, fill quality, after-cost outcomes and the measured load on the machine.
