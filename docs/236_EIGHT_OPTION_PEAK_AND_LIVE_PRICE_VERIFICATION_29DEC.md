# 236 · Eight-option latency and the LIVE held price

29 December 2026 · Local working tree in D:\ApexOptions · Generated data only

## Findings

The LIVE price was unnecessarily coupled to the trade card's rendering cycle. That delay and two ways of restoring an older price were reproducible in Chrome. The code now writes the exact held quote directly during the quote callback. A full card refresh follows in the frame. This makes the displayed number ready much earlier. The refresh rate, socket transit and browser scheduling still limit when someone sees it.

The 21.852 and 24.556 ms numbers measure the **separate evidence observer** during an accelerated generated test. They do not measure a trade decision, a WebSocket round trip or a screen refresh. The claim that the ordinary eight-option peak has been eliminated would be false. There is evidence of less work in some paths and substantial host-dependent variation. Results below include the regressions.

No session replay, tape scan, broker login, live launch, machine policy change, deployment or push. No account, allocation, signal, voting, threshold, operating window, fee or execution change. The existing working tree already included Docs 234 and 235. [Scoped patch](evidence236/change.patch) and [source digests](evidence236/source.json) isolate this turn's production changes and the optional extensions to the diagnostic harness.

## Investigating the old peak

In the [archived ordinary runs](evidence235/ordinary.json), the first 480 handler intervals per process are warm-up. The following 721 are saved. Add 480 to the zero-based index in `times` to get the generated update index. The two largest numbers in Doc 235 were at **different** updates.

| Build in Doc 235 | Maximum | Generated index | Same index in its three other processes |
|---|---:|---:|---|
| Earlier | 21.852 ms | 1156 | 3.294, 3.341, 3.819 ms |
| Doc 235 | 24.556 ms | 1068 | 4.963, 3.398, 3.710 ms |

The difference was 2.704 ms, or 12.4%. In that same comparison the median went from 0.959 to 0.958 and p99 from 7.648 to 7.149 ms. Index 1068 is the 1,069th update, sequence 2138, at generated 10:04:27. It is a full second with calculations, account work, journal, encoding, write and atomic replacement. It is not a new entry. The same generated index did not repeat that delay in the other archived runs. The uninstrumented archive has no break-down that can identify which stage stalled on that particular call.

### What fresh traces can establish

* The observer repeated peer queue preparation at each strike and rebuilt a validated hero map in two consumers of one sample. It walked individual fields of private candidate rows in JavaScript. These were legitimate opportunities to remove work. They do not explain a single historical peak by themselves.
* In [one intermediate trace](evidence236/diagnostic.json), update 832 took 37.748 ms. The synchronous temporary snapshot write took 26.497 ms, the atomic replacement another 1.553 ms, and observed collection overlap was zero. In the same trial a 23.728 ms update overlapped 4.940 ms of collection. Time in a file call includes any scheduling delay during that call.
* In the [alternating block diagnostic](evidence236/matched8.json), update 776 took 61.852 ms with no recorded collection overlap. Scoring used 17.226 ms, sampling 8.462, encoding 15.237, writing 7.293 and replacement 5.983. Many unrelated stages slowed together. The corresponding comparison peak was 42.796 ms. Alternating blocks changes the event loop and is diagnostic only.
* Separate spot checks of Windows Processor Information during this investigation returned 201%, 113% and 32% for PercentProcessorPerformance. These refer to processor performance relative to nominal and are independent of CPU use. These readings are not aligned to any specific sample. They cannot establish a thermal cause, an application responsible, or the state of the laptop when Doc 235 was run.
* The observer now reports garbage collection overlap when observed during the slowest handler in the existing periodic summary. The observer clips GC intervals to the measured peak, counts overlapping intervals once and does not force a collection. Delivery is asynchronous. A missing label is inconclusive, especially at shutdown. The existing phase and encode/write/swap timings remain available.

## Fixes

**Quote delivery.** [gateway.py](../apex/gateway.py) retains the shared row sequence checks before and after copying. Packed NumPy rows are copied in blocks into private storage. A torn copy stays unsent for retry. Values which already exactly represent whole units or cents avoid redundant rounding. Other values retain Python rounding. The updated dashboard requests a four millisecond period including the previous encode and send, with a minimum one millisecond yield. Older URLs retain their delays. This may make the gateway poll more often than its previous effective rate. No new subscription, spin, priority or system timer policy was introduced.

**Trade model.** [app.js](../apex/static/app.js) checks registry identity, purchase, time, market and feed before applying a quote. A returning off-band mark without an observation time cannot displace a confirmed newer quote just because the publication is newer. The tick expires normally. A changed authoritative mark can take over. A displaced quote with a different price no longer supplies its old spread. Crossed spreads are withheld. A reconnecting or delayed feed cannot present the held quote as live. Reused entry, day and probability information is restricted to the same purchase and state. Quote-sensitive risk, displayed price and extrema are still recomputed. Each received eligible high and low keeps its own timestamp.

**Card.** [live-card.js](../apex/static/live-card.js) directly updates the visible NOW tile, percentage and verified spread. It protects a newer pending print from a queued age refresh, a score event and a replacement state being installed. A pending sale, paused model or new purchase has priority. In particular, `installState → checkStale → ApexInsights.checkAge → announce → apex:view` could cause a price rollback before the new model was computed. The isolated setter traces caught [₹115 reverting to ₹113](evidence236/trace15012.jsonl) and [₹122 reverting to ₹121](evidence236/trace15016.jsonl). The [final trace](evidence236/traceFinal150.jsonl) caught none in this fixture.

**Observer.** [insight-flows.js](../apex/static/insight-flows.js) prepares the eight endpoints and signed labels once per publication. Each strike still excludes itself using the original order, arithmetic and missing-data treatment. [insight-research.js](../apex/static/insight-research.js) shares the validated map inside one sample. [session_evidence.cjs](../apex/session_evidence.cjs) reuses bounded schema keys, sends contract-specific rows through native JSON encoding and clears transient references even on exceptions. The existing plain writer check and fallback remain. Writes, swap, accounting and journal sequencing are retained. No pressure relief relies on deferring, dropping or replacing a market update.

## Measurements

All times below are milliseconds. Arrows point from the local pre-edit source to the updated source. Every performance claim here is limited to this test and host.

### LIVE card

The [offline Chrome check](../tests/live_price236.cjs) uses the full dashboard, actual JS, CSS and native frame scheduling. It replaces the socket, market clock and inputs. Timing starts at dispatch of the message into the browser handler. The DOM endpoint is the mutation callback, which runs after the synchronous handler. The frame endpoint is the first available animation callback with the correct number. Neither measures exchange latency or the physical panel. Fifty-five pure quote updates and five paired state updates per width. One order per width, reversed for 150.

| Contracts | Quote-only DOM median | Quote-only p95 | Quote-only peak | All 60 DOM p95 | First correct frame median | Frame p95 | Frame peak |
|---|---:|---:|---:|---:|---:|---:|---:|
| [8](evidence236/fin8.jsonl) | 11.2 → 0.6 | 14.0 → 1.1 | 15.5 → 1.8 | 14.0 → 5.6 | 10.9 → 10.3 | 14.0 → 14.8 | 26.8 → 16.6 |
| [150](evidence236/fin150.jsonl) | 10.0 → 1.6 | 13.2 → 2.1 | 17.5 → 3.0 | 14.5 → 9.6 | 10.5 → 10.9 | 14.5 → 12.9 | 25.8 → 14.2 |

* Correct NOW before the handler returned went from 0/60 to 60/60 at each width. Every updated number was present at the first available frame. The previous page needed a second frame at least once per width. The 8-option frame p95 and the 150-option frame median rose slightly. Sub-millisecond DOM writes do not mean sub-millisecond pixels.
* A burst of 256 successive price updates at each width matched all 256 immediate DOM readings. It preserved ₹148 high, ₹86 low and the timestamps, ending at ₹121. This tests processing within the frame. The monitor cannot physically draw 256 separate frames in that interval.
* Checked independent score and age refreshes, repeated prices, a new state during a quote, delayed and older packets, off-band marks, crossed spread, disconnect status, sale, new purchase of the same strike, rejected pre-fill prices and recovery. Intermediate negative evidence is retained, including [the earlier 150-option run](evidence236/price150.jsonl) with a 23.9 ms frame while a full state was dispatched in the same task. It predates the last spread check and worker edits.

### Gateway

[Private-array gateway measurements](evidence236/gateway.txt) use the release gateway from 6769ee83 and the modified gateway, running their actual pump functions with private NumPy rows and a local JSON consumer. They exclude network transmission. The paced test generates the next batch immediately after a sample. It intentionally includes a poll wait. These percentiles use NumPy's interpolation.

| Changed rows | Conversion p50 | Conversion p95 | Paced p50 | Paced p95 | Paced p99 | Paced peak |
|---|---:|---:|---:|---:|---:|---:|
| 8 | 0.1486 → 0.1080 | 0.2438 → 0.2348 | 5.3644 → 4.2675 | 7.5112 → 5.7495 | 19.4360 → 22.1252 | 21.8659 → 28.6917 |
| 150 | 1.6822 → 1.2162 | 2.5083 → 1.8011 | 5.9578 → 4.3211 | 6.9314 → 5.7815 | 16.5680 → 12.7866 | 25.0379 → 15.4678 |

There were 600 unpaced samples per build and width, 200 paced. The 8-row paced tail regressed, despite earlier typical delivery. The 150-row unpaced maximum also went up, from 4.1785 to 5.2655. Do not add the browser and gateway percentiles to infer end-to-end latency.

### Evidence observer

[First order](evidence236/final1.json) and [reversed order](evidence236/final2.json) used four fresh processes per build and case. [Extra eight-option series](evidence236/quiet8.json) and [its reverse](evidence236/quiet8rev.json) had no additional foreground diagnostics during timing. These are all uninstrumented final-build ordinary runs. The figures are nearest ranks across the stored samples. The combined row includes both eight-option series, not the ladder. A test at maximum generated throughput does not represent the intervals between live updates.

| Case | Calls per build | Median | p95 | p99 | Maximum |
|---|---:|---:|---:|---:|---:|
| 8, initial final-build set | 2,884 | 1.549 → 1.753 | 9.800 → 11.182 | 19.393 → 19.753 | 37.643 → 40.971 |
| 8, extra set | 2,884 | 1.524 → 1.540 | 9.388 → 8.434 | 17.273 → 12.749 | 31.142 → 48.501 |
| **8, combined** | **5,768** | **1.535 → 1.621** | **9.605 → 9.602** | **18.358 → 16.935** | **37.643 → 48.501** |
| 8, five-level ladder | 2,884 | 1.649 → 1.897 | 9.322 → 11.727 | 17.308 → 18.399 | 28.724 → 38.599 |
| 150 | 2,884 | 2.390 → 2.265 | 11.037 → 10.533 | 20.124 → 17.864 | 70.011 → 51.878 |

All 32 ordinary processes matched the archive's input digest, account digest and byte-for-byte snapshot digest. This checks 38,432 generated publications and 9,632 checkpoints across both builds. Account digests include all eight books. Code changes must change the score-source fingerprint. The harness checks that fingerprint against the exact code of each worker on every row before replacing only that field for journal comparison. The normalized output digests matched. Original digests remain available. No 200 ms crossing was recorded. This does not exclude loss upstream.

The [isolated encoder comparison](evidence236/encoder.json) alternated the same generated object with the original shared references. It checked 90,945 bytes every time. The measured 320 calls per build had p50 0.6885 → 0.6761, p95 1.0385 → 1.0073, p99 1.2869 → 1.5170 and peak 3.1391 → 3.8021. This is a modest central improvement with a worse tail. Intermediate runs are kept in [probe A](evidence236/probeA.json), [probe B](evidence236/probeB.json), [early ordinary runs](evidence236/ordinary1.json) and [reverse](evidence236/ordinary2.json). They tested earlier revisions and are excluded from final timings.

### Actual 200 ms poll, private generated inputs

[Four short paired sessions](evidence236/paced.jsonl) ran the real poll and Node stdin consumer under the worker's normal priority settings. The generated latest-state publisher advances at 4 Hz. The test observes the sequence on each state handler, checks all 49 states per process and requires the before, signal, fill and sale records. It does not fill in missing updates. After excluding the first cold call from each process, n=96 per build. Median 1.5534 → 1.5695, p95 10.9780 → 8.8481, maximum 17.3316 → 49.8154. Both before cold starts took 51.3314 and 58.7600. The updated cold starts took 179.0382 and 47.6059. The slower start included 116 ms of calculations and only 1.9 ms of observed collection overlap. The two starts differ too much for a reliable startup improvement claim.

[Separate current-build pipe checks](evidence236/pipe.jsonl) delivered another 49/49 states at each width. All six processes together received 294/294 state publications. Gaps were zero, all eight books reached the final timestamp and all trade record stages were present. The 200 ms gateway poll is a latest-state interface. The WebSocket also reads latest rows. Neither promises one screen draw per exchange tick. An upstream overwrite, network outage or delayed render is still possible.

## Checks, review and reproduction

* [342 selected pytest checks](evidence236/pytest.txt) passed, including generated feed continuity, IPC, recorder, gateway, installation stubs, observer accounts and page suites. [19 Node suites](evidence236/node.txt) were also run directly. They overlap the pytest selection. The Node log columns are script, exit status and stdout line count, not test count. [Three follow-up checks](evidence236/offline.txt) passed after adding an explicit optional browser test and verifying the page test selector. Browser tests require Playwright and Chrome or Chromium on the audit machine only.
* [test172_feed.py](../tests/test172_feed.py) covers 1,536 synthetic packets, deferred recorder draining, preserved ordering, zero drops and zero packet errors in the non-overflow case. The separate overflow test verifies refusal counting. Neither test is evidence of an actual live session. [test_gateway236.py](../tests/test_gateway236.py) covers cadence, sequence races, clock stalls and wire rounding. [observer236.cjs](../tests/observer236.cjs) tests overlap accounting and encoder recovery.
* [Boundary guard](evidence236/boundary.txt) verified the trading paths, exact configuration syntax tree, policy defaults and 72 all-in affordability boundaries against 6769ee83. Normal launch uses the new code. An existing page or process does not upgrade itself. No Git commit or push was performed. A changed score fingerprint can separate score-history cohorts. No historical file was rewritten or stamped with an earlier ID.
* The harness checks versioned source digests. [SHA256SUMS](evidence236/SHA256SUMS) protects the included evidence files against accidental changes. [verify236.py](../research/audits/verify236.py) checks saved measurements without running a market session. It reverses the scoped patch **in a private copy**, verifies the baseline hashes and checks the current observer hash and output digests. The hashes are byte-sensitive, including file line endings. Use the original Windows checkout convention. Commands below are intended for that checkout. The reference target must be a new directory.

```powershell
py -3.13 -B research/audits/verify236.py
py -3.13 -B research/audits/boundary229.py 6769ee83
$ref = Join-Path $env:TEMP ("observer-before-" + [guid]::NewGuid())
py -3.13 -B research/audits/verify236.py --reference $ref
py -3.13 -B research/audits/observer236.py $ref "$ref/set1.json"
py -3.13 -B research/audits/observer236.py $ref "$ref/set2.json" --reverse
py -3.13 -B research/audits/observer236.py $ref "$ref/set3.json" --ordinary-only
py -3.13 -B research/audits/observer236.py $ref "$ref/set4.json" --ordinary-only --reverse
py -3.13 -B research/audits/observer236.py $ref "$ref/diagnostic.json" --trace --ordinary-only --matched
node research/audits/encoder236.cjs $ref
py -3.13 -B research/audits/paced236.py $ref
py -3.13 -B research/audits/observer_pipe235.py --poll
py -3.13 -B -m tests.test_gateway236
node tests/live_price236.cjs --baseline "$ref/apex/static" --options 8 --count 60 --samples
node tests/live_price236.cjs --baseline "$ref/apex/static" --options 150 --count 60 --samples --reverse
node tests/live_price236.cjs --baseline "$ref/apex/static" --options 150 --count 60 --samples --trace
py -3.13 -B -m pytest -p no:cacheprovider -q tests/test_gateway236.py tests/test_fast_quotes233.py tests/test_eight_observer233.py tests/test_ops169.py tests/test_recorder_24dec.py tests/test_mend_python_25dec.py tests/test171_ipc.py tests/test172_continuity.py tests/test172_feed.py tests/test_session_evidence_168.py tests/test_ideas185_account_integrity.py tests/test_opportunity234.py tests/test_premium232.py tests/test_sr_pair230.py tests/test_sr_level_books_29dec.py tests/test_install.py tests/test_page_scripts.py tests/test_page_25dec.py tests/test_page188.py tests/test_ui_layout.py tests/test_live_card_25dec.py
py -3.13 -B -m pytest -p no:cacheprovider -q tests/test_live_price236.py tests/test_page_scripts.py::test_the_list_is_not_empty
```

The original 342-test invocation preceded registration of the optional Chrome wrapper. On a new collection it moves that browser check out of the generic page selector, changing the first count. Set NODE_PATH if Playwright is installed outside the project and UI_CHROME to the local executable if the bundled browser is unavailable. No benchmark depends on a real account.

**Verdict.** The LIVE price reaches the page sooner, and the reproduced transient reversals have regression coverage. The evidence is mixed for the observer. Neither its worst call nor the full-depth eight-option workload consistently improved. A worst-case bound and live tick-loss measurement remain open. The timing record should be read with the handler's sequence, stages, observed GC overlap, gateway gaps and feed recorder counters before attributing a future spike to trading logic.
