# 237 · The 48.501 ms pause and the limits of a peak comparison

29–30 December 2026 IST · Local code and generated verification only · No production switch, no session replay

**Result.** Across the three independent burst cases, calls over 20 ms fell from 68 to 25 out of 11,536 per build. The largest ordinary eight-option delay still increased in the new comparison. The exact cause of the old 48.501 ms call is unrecorded. No change to all-in sizing, trading decisions, feed or polling frequency.

## What happened in Doc 236

**The two peaks did not time the same work.** They are the largest recorded calls in two populations of 5,768 warmed calls. The harness times the evidence observer handling an anchor and a public state, including all synchronous work performed in those callbacks. A single maximum is sensitive to what else is happening on the machine. None of these numbers is an engine decision time or an exchange-to-screen price delay.

| Doc 236 ordinary eight-option series | Pre-edit | Updated |
|---|---:|---:|
| Highest elapsed time | 37.643 ms | 48.501 ms |
| Zero-based generated update | 1060 | 1032 |
| Sequence on the state pipe | 2122 | 2066 |
| Generated clock, IST | 10:04:25 | 10:04:18 |
| All calls above 20 ms | 39 | 34 |
| All calls above 30 ms | 5 | 6 |
| p99 | 18.358 ms | 16.935 ms |

The peak rose 10.858 ms, or 28.8%. The 48.501 ms observation is in [quiet8rev](evidence236/quiet8rev.json), with no phase tracing. At the same index the other seven updated processes took 3.923–8.893 ms. The median across those eight updated processes at that index was about 5.15 ms. That generated point is a whole-second snapshot during the retracement, with no new trade to explain the delay.

**The slow calls clustered.** Immediately before 48.501 the three intervening updates took 8.434, 6.663 and 10.366 ms. They did not do an ordinary whole-second save. To check the pattern, take eight updates on either side of every whole-second sample that has a complete window. Calculate the median of the 12 neighbouring calls off the whole-second boundary. Just 75 of 1,416 updated windows had a neighbour median over 3 ms. All six updated peaks above 30 ms occurred in those 75 windows. The windows overlap and the cutoff was examined after the fact. These observations are exploratory.

**Separate recurring work from one unusual episode.** Every one of the 16 Doc 236 ordinary process maxima was at a full snapshot. Index 720, the first 180-second premium breakout, had the highest median by index. At that point the worker checks entry economics and account state, writes any receipts and runs the opportunity diagnostics alongside normal scoring and publication. At 1032 there was no such new entry. The two most useful targets were work repeated inside a publication and the size of stalls across otherwise unrelated stages.

### Evidence for multiple causes

The [phase run](evidence237/phases.json) and [opposite order](evidence237/phases2.json) use instrumented copies. They are exploratory experiments with the smaller heap, separate from the final timed comparisons. After each timed call a short fixed chain of 16,000 integer operations is measured. It provides an independent check on execution speed at that instant. A scheduling interruption may also slow the check. It cannot identify processor temperature, battery behaviour, a competing program or a physical clock rate.

* At the 37.124 ms diagnostic peak the independent work took 192.2 microseconds against a process median of about 43.1. Calculations, sampling, encoding and both file stages were slower together. Collection overlapped 6.411 ms, already included in the total.
* At the 35.967 ms diagnostic breakout call, premium work took 7.395 ms, account work 3.569 ms, journals 5.511 ms and forward analysis 4.171 ms. The recorded collection overlap was zero. The fixed calculation took 92.2 microseconds, compared with a median of about 37.9.
* The largest recorded peak in the earlier [Doc 236 intermediate trace](evidence236/diagnostic.json) spent 26.497 of 37.748 ms in the write interval. A file operation includes any time waiting to run. The benchmark does not have a gateway reading the snapshot, so attributing the historical 48.501 to a gateway file lock would be incorrect.
* No retrospective trace exists for the original 48.501 ms. The defensible diagnosis is a recurring full-second workload amplified by a cluster of generally slow updates. The evidence cannot identify the precise part of that particular call that stalled.

## Changes and safety boundaries

1. **Validate the publication once.** [session_evidence.cjs](../apex/session_evidence.cjs) creates a frame for one accepted state object, after its panel data is installed. It clears the frame in `finally`, including early returns and failure paths. The observer shares the [checked contract rows](../apex/static/insight-flows.js), [fresh quote lookup](../apex/static/insight-research.js) and [causal source selection](../apex/static/insight-levels.js). The source lookup remains tied to that exact state. Stale and off-band held data use a private map when exclusions or insertions are needed. Rejected duplicate rows remain explicit. Browser and independent callers without the observer frame still validate their inputs on each call.
2. **Keep account decisions independent.** Repeated lookups can share input validation. Each account still calculates its own available balance, maximum whole lots, trigger-time checks, sweep of displayed depth, fees, fill and exit. Tests cover different balances, a pre-decision quote, a sale, a duplicate and a stale held contract. Neither an execution nor a price estimate is reused across accounts by the new code.
3. **Do less repeated S/R work.** The same [level code](../apex/static/insight-levels.js) now accumulates reactions and failures in order without building and sorting temporary lists at every zone. A tie retains the previous last-test rule. The matching rated zone is reused for the ladder. Both sides share formatting work, with separate output arrays, inside one [evidence calculation](../apex/static/insight-model.js). The model stops its contract scan as soon as it proves ambiguity. It still checks ID conflicts. All weights, tested-level qualifications and amounts remain unchanged.
4. **Shorten the Windows read.** [gateway.py](../apex/gateway.py) reuses the file metadata already read and asks for at most that size plus one byte, with the original global limit. It releases the file before constructing the response. Unknown, stale, changed, short and oversize snapshots fail closed. The build and worker checks remain. A Windows rename can still be refused by an open reader. The timed retry and atomic replacement remain. The [eight reader tests](../tests/test_snapshot237.py) check both size limits and that the file is closed before response construction. This is a separate gateway improvement.
5. **Keep a slow start from hiding later stalls.** The existing observer summary retains the worst line, its stages and observed collection time. If the highest later state differs, it prints that sequence and its phases separately. State counts for at least 20, 40 and 200 ms include the first accepted state, exclude anchor-only lines and are nested. They do not throttle, suppress or influence trades. No market contents or per-tick logging were added.

## What I rejected

The [runtime exploration](evidence237/runtime.json) used the original source and two trials per configuration. Limiting each V8 semi-space to 8 MiB looked promising initially. Its longest collection overlaps were 3.508 and 5.933 ms, versus 8.671 and 10.309 ms at 16 MiB. It also collected about 110 times per process instead of 61. Forcing eager compilation did not consistently improve total startup. I kept the original compilation policy.

I then tested the code changes with the 8 MiB setting in [two](evidence237/burst1.json) [orders](evidence237/burst2.json) and [two additional](evidence237/eight1.json) [eight-option runs](evidence237/eight2.json). Across 5,768 ordinary calls per build, peak resident memory fell from 133.4 to 108.6 MiB, but calls over 20 ms rose from 6 to 10 and the maximum rose from 27.612 to 37.114 ms. I removed the new heap setting. The local build retains Doc 236's 96 MiB old space, 16 MiB maximum per semi-space and existing single-CPU fallback. No priority, affinity or power settings changed.

## Results for the local code

The following pairs are from this investigation. Comparing a new maximum directly to Doc 236's archived 48.501 would mix different runs and different machine conditions. The original source for every control is the unmodified working tree at the start of this investigation. Both sources use the same Node flags in the final comparisons. Durations are milliseconds. The 99th percentile means 99% of the measured observations were this fast or faster. It is not a maximum.

### Independent bursts in both orders

[ABBA](evidence237/standard1.json), [BAAB](evidence237/standard2.json), [additional eight-option ABBA](evidence237/extra1.json) and [additional eight-option BAAB](evidence237/extra2.json). Each new process sees the same 1,201 generated inputs. The first 480 are excluded only from performance, retaining 721 times per process. All 301 whole-second output checkpoints, all accounts and the event files are verified, including warm-up. In each row the left number is Doc 236 and the right is the current build.

| Case | Calls per build | Median | p95 | p99 | Maximum | Calls >20 ms |
|---|---:|---:|---:|---:|---:|---:|
| 8 ordinary | 5,768 | 1.429 → 1.365 | 8.133 → 7.836 | 14.444 → 12.996 | 31.500 → 36.721 | 13 → 11 |
| 8 with five levels | 2,884 | 1.748 → 1.486 | 11.601 → 8.391 | 22.583 → 15.160 | 48.399 → 28.070 | 41 → 10 |
| 150 ordinary | 2,884 | 2.313 → 2.232 | 10.392 → 9.707 | 16.556 → 14.267 | 49.132 → 68.832 | 14 → 4 |

All three p99 values and counts over 20 ms fell. The ordinary 8 and 150 maxima rose. The eight-option sample at index 1032 ranged from 5.487 to 8.194 ms on the updated build. The combined count over 20 ms was 68 → 25 across 11,536 timed calls per build. That count is specific to these three workloads. There were no 200 ms crossings.

The [final instrumented check](evidence237/finaltrace.json) is deliberately separate. Its updated worst of 58.388 ms was at index 1164. The fixed work took 325.3 microseconds versus a 38.0 median, and the surrounding probes measured 322.5, 447.7, 215.2 and 161.3. Observed collection overlap was zero. Scoring took 11.532 ms, sampling 8.587 ms, encoding 15.468 ms, writing 6.346 ms and replacement 8.532 ms. A broad slowdown remains possible even when no single phase has a specific fault.

### Closer pairing and the actual polling loop

[Alternating blocks](evidence237/matched.json) started the two workers in separate processes and gave each the same block of 24 generated states before advancing. First mover alternated. Waiting for permission to start a block was outside the timed call. Waiting changes the event-loop and GC pattern, and a fast dip in CPU performance can still affect only one worker.

| Test | Calls per build | Median | p95 | p99 | Maximum |
|---|---:|---:|---:|---:|---:|
| Alternating blocks | 2,884 | 1.461 → 1.395 | 7.857 → 7.853 | 12.795 → 13.348 | 22.514 → 36.627 |
| Actual poll, excluding first state | 192 | 1.743 → 1.650 | 8.590 → 7.372 | 15.654 → 10.895 | 15.808 → 43.708 |

[Four paced processes](evidence237/finalpoll1.jsonl) and [four in reverse order](evidence237/finalpoll2.jsonl) ran the actual 200 ms latest-state poll and Node stdin handler. Each private fixture published 49 states at 4 Hz with entry and sale. The handler clock includes synchronous processing. It excludes waiting to poll, transport, and the separately measured anchor packet. All 392 states were delivered in order. Each trial verified eight active accounts, zero recorded publication gaps, the final timestamp and the before, signal, fill and sale records. There was no replay or connection to a broker.

Cold starts ranged from 46.667 to 69.251 ms before, 41.204 to 57.468 after. A different cold sample is not evidence of a guaranteed maximum at market open. The four warm maxima were 15.808, 15.654, 11.259 and 8.590 ms before, 9.598, 43.708, 8.100 and 10.895 after. Sequence 34 in the third process of [the first set](evidence237/finalpoll1.jsonl) took 43.708 ms from outside the listener. The new internal summary showed 43.5 ms, including approximately 11 ms scoring and book work, 11 ms sampling, 4 ms detail and 16 ms snapshot. The worst overall call was the 43.746 ms startup and would have hidden sequence 34 in the previous log. A synchronous queueing interval is distinct from an execution delay.

The smaller-heap [paced pilot](evidence237/paced1.jsonl), [first trace](evidence237/trace1.json) and earlier [runtime experiment](evidence237/runtime.json) are separate exploratory measurements. Do not pool them with the final comparisons. The first trace predates the second peak counter. For the accepted build, there were no 200 ms crossings in the timed samples. This does not guarantee future CPU service, disk latency or exchange packet receipt.

## Verification scope

* The two independent burst series plus the standalone eight-option cases used 32 processes, 38,432 generated inputs and 9,632 whole-second checkpoints. The alternating tests add eight processes, 9,608 generated inputs and 2,408 checkpoints. All digest checks referenced the actual Doc 236 saved results. The original build matched exactly. The updated build matched inputs, byte-level snapshot hashes and account digests, including all eight books. The raw journal identity changes when scoring source changes. The harness validates the actual code fingerprint on every row and substitutes a common marker only for that field before checking all remaining journal bytes. No old record was modified. A new source ID can separate old and new history cohorts.
* [S/R output comparison](evidence237/comparison.txt) includes both directions, held and flat, data interruptions, duplicate quotes and quantities. [Observer tests](../tests/observer237.cjs) cover independent cash balances, stale marks, held rows, invalid duplicate rows, new data on the same object, cleanup on exception and the separate peak counters. [Protected-path checks](evidence237/boundary.txt) compare engine, feed, rules, shared table, configuration and policy against 6769ee83. The existing 72 whole-lot affordability checks passed.
* [Feed tests](../tests/test172_feed.py) include an isolated 1,536-packet callback and deferred recorder drain, preserved order, zero recorded drops or packet errors in the ordinary case, and a separate overflow check. A feed packet is not the same thing as an observer state. Neither a 4 Hz observer nor a browser sampling the latest shared row can guarantee visibility of every individual exchange update.
* [Scoped changes](evidence237/delta.patch), [original and current source hashes](evidence237/sources.json) and [saved evidence checksums](evidence237/SHA256SUMS) are included. No live process was started or stopped, no capital or strategy setting changed, and no account was moved. No commit, deployment or push was requested for this round.
* [268 Python checks](evidence237/pytest.txt) and [26 Node suites](evidence237/node.txt) passed, including isolated browser checks. The Node log records the script, exit status and number of output lines. The suites overlap in what they exercise. They do not represent independent market sessions.

## How to check these claims

Run the first line to verify the existing files, reconstruct the prior worker in a temporary directory, recompute the statistics and check the saved digests. This needs the original file bytes including line endings. The remaining lines are optional for generating fresh evidence with isolated fixtures. The reference directory must be new. The harness uses the repository's Python dependencies, Node 24.22.1 and Python 3.13 on Windows here. The browser checks use local Playwright and Chrome, with `NODE_PATH` and `UI_CHROME` set to those installations. Do not expect identical timing on a second run.

```powershell
py -3.13 -B research/audits/verify237.py
$ref = Join-Path $env:TEMP ("original236-" + [guid]::NewGuid())
py -3.13 -B research/audits/verify237.py --reference $ref
py -3.13 -B research/audits/observer237.py $ref "$ref/standard1.json"
py -3.13 -B research/audits/observer237.py $ref "$ref/standard2.json" --reverse
py -3.13 -B research/audits/observer237.py $ref "$ref/extra1.json" --small
py -3.13 -B research/audits/observer237.py $ref "$ref/extra2.json" --small --reverse
py -3.13 -B research/audits/observer237.py $ref "$ref/finaltrace.json" --small --trace
py -3.13 -B research/audits/matched237.py $ref "$ref/matched.json"
py -3.13 -B research/audits/paced237.py $ref
py -3.13 -B research/audits/paced237.py $ref --reverse
node tests/levels237.cjs "$ref/apex/static"
py -3.13 -B research/audits/boundary229.py 6769ee83
py -3.13 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_gateway236.py tests/test_fast_quotes233.py tests/test_eight_observer233.py tests/test_ops169.py tests/test_recorder_24dec.py tests/test_mend_python_25dec.py tests/test171_ipc.py tests/test172_continuity.py tests/test172_feed.py tests/test_session_evidence_168.py tests/test_ideas185_account_integrity.py tests/test_opportunity234.py tests/test_premium232.py tests/test_sr_pair230.py tests/test_sr_level_books_29dec.py tests/test_install.py tests/test_snapshot237.py tests/test_live_price236.py tests/test_page_25dec.py tests/test_page188.py tests/test_ui_layout.py tests/test_live_card_25dec.py
foreach ($suite in "observer187 observer_24dec observer235 observer236 evidence194_25dec discovery234 execution234 forward234 forward_view234 sr_level_observer_29dec eight_observer233 flows171 ideas184_flows dashboard_169 mends_28dec_evening trade_view_25dec live_card_25dec live_card_prices_29dec price_frames233 observer237 levels237 ideas184_pipeline ideas184_levels ideas182_levels ideas186_levels levels_oi_25dec".Split(' ')) { node "tests/$suite.cjs" }
```

## Verdict

The evidence supports removing the repeated calculations and recording post-startup pauses. It does **not** establish a lower worst case under ordinary load. In particular, the alternating-block comparison got worse at both p99 and the maximum. The poll test had a single large warm outlier on the changed build. There is no measured basis for a time guarantee. A smaller maximum achieved by suppressing states, shortening the account path or deleting slow observations would invalidate this comparison. No such shortcut was used.
