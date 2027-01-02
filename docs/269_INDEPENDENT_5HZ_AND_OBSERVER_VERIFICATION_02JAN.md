# 269 · Why the 5 Hz tail rose and what changed in ApexOptions

**2 January 2027 · Windows · Review of the local build since 1 January**

**The original P99 rose because three more callbacks crossed the old cutoff, all net additions after sale.** The expensive work overlapped snapshot placement and calculation. The trace supports that explanation of the ranking change. It cannot isolate a single operating-system or code cause.

**Release verdict · Output checks passed. A general latency improvement failed verification.** I changed six observer and shared display files. The headline alternating 5 Hz tests improved, while sequential prepared runs, 2 Hz tests and both direct 5 Hz blocks still show adverse results. There is no evidence here that every live tick will be delivered or that the strategy is more profitable. No historical replay was run. No all-in rule, champion, eligible book, trading window, execution setting or live process was changed.

| Decision measure | Immediate control → current build | What I would sign off |
|---|---|---|
| Independent 5 Hz, ordinary, both trial sequences | P99 14.9539 → 14.6915 ms, writing callbacks 19.8765 → 21.4843 | The overall result improved. The most expensive subset still needs attention. |
| Independent 5 Hz, prepared, both sequences | P99 18.6844 → 18.2152 | Only one of the four individual trials improved its own P99. Pooling obscures that fact. |
| Sequential prepared 5 Hz | First P99 27.5429 → 36.1418, reverse 15.2819 → 17.7550 | An unresolved regression under this protocol. |
| Shared-process stress | P99 51.9298 → 52.3864 ms, peak 189.9292 → 148.1085, >100 ms 5 → 2 | Fewer extreme stalls and a slightly higher P99. |
| Real-time direct 5 Hz | P99 11.25 → 16.29 ms and 13.35 → 19.70 in the repeat | Higher end-to-end tail in both sequential blocks. See also the separate staggered control in §5. |
| Generated paced inputs | 2,864 primary and 1,266 in a separate diagnostic | All 4,130 expected publications accounted for in the stated generated tests. This is a publication count, not a count of exchange ticks. |

[Claude audit instructions](270_CLAUDE_AUDIT_PROMPT_01_02JAN.md) · [Two-day file inventory](evidence269/since01Jan.json) · [597-row measurement register](evidence269/register.md) · [Verification results](evidence269/summary.json)

## 1 · Why the earlier independent P99 went up

The [original alternating-worker results](evidence268/alt5.json) contain two trials, each with two distinct Node processes. Each processed 1,160 generated inputs in order, at five states per **logical** second. The harness alternated which process handled the same input first and reversed that pattern in trial two. It dispatched again after both acknowledgements. It did **not** sleep 200 ms between inputs. Both processes ran without a prepared image. This measures loaded callback duration and includes the terminal callback. It excludes process launch, time waiting before the measured callback, the trading engine and the browser.

After removing 50 warm-up inputs per trial on each arm, the pooled distribution has 2,220 observations per arm. The ceiling rank is 2,198, the 23rd slowest. The change was **+3.6007 ms, or +11.63%**. Subtracting those two ranked values does not measure an extra 3.6007 ms of work on one particular input.

| Earlier observation | Doc 267 control | Doc 268 revision | What happened on the same input |
|---|---:|---:|---|
| Control rank, trial 2, index 205 | 30.9602 | 32.4485 | The new arm was 1.4883 ms slower while held. |
| Revised rank, trial 1, index 880 | 48.8626 | 34.5609 | It was 14.3017 ms faster here, after sale. |
| Trial 1 P99 | 29.3281 | 23.5731 | 11 → 8 observations above 30.9602 ms. |
| Trial 2 P99 | 30.9602 | 40.4670 | 11 → 17 above that same cutoff. |
| Both trials | 30.9602 | 34.5609 | 22 → 25 above the cutoff. Ten on both arms, twelve control-only and fifteen revised-only. |

**What moved the tail.** All 37 distinct input pairs with at least one crossing wrote a snapshot. The additional three crossings net of improvements were after the sale. Of the 15 revised-only crossings, snapshot work was the biggest stage on 14. On 10 it was the largest *increase against the matched control*. Calculation was the largest increase on the other five. These are different questions. No warm callback overlapped a collection recorded by this trace. The longest revised callback was the terminal input of trial 2 at 59.2122 ms, of which 36.7167 ms were book work. Excluding both terminal inputs still gives 30.9602 → 33.5778 ms.

The 15 revised-only cases together took 294.36 ms longer. Snapshot work accounted for 127.84 ms of that difference, including serialization +43.94, writing +39.18 and replacement +43.05 ms. Calculation accounted for 109.19 ms, including scores +61.16 and books +41.49 ms. Those are sums **conditioned on the revised side being slow**. In the opposite twelve cases the control took 206.48 ms longer. Across all writes the paired median snapshot change was about −0.021 ms. This evidence points to expensive combinations of work on the same callback. It cannot establish a fixed serialization penalty, a defective processor, or a single cause for every outlier.

The [earlier machine counters](evidence268/host-alt5.json) show a median of 929 MHz and 19.61% busy during trial 1, versus 614 MHz and 26.71% in trial 2. These are whole-machine intervals. Twelve of the fifteen revised-only crossings occurred in the second trial. This is a confounder, with no per-thread scheduler trace establishing a thermal or power cause. In this investigation a [same-code comparison](evidence269/sameIndependent.json) also moved P99, 13.6758 → 12.4369 ms. It split the 2,220 pairs exactly 1,110 each way and the maximum moved in the opposite direction, 23.0933 → 26.6567 ms. A single A/A comparison is evidence of variation, not a confidence interval.

## 2 · Changes that remove work without changing a trade decision

The six differences from the immediate local control are in the [source manifest](evidence269/source.json) and [reverse diff](evidence269/restore-control.patch). All operation counts below are from instrumented synthetic inputs. They are useful even where elapsed time is inconclusive. They do not convert directly to a percentage gain in latency.

| Production area | Change and guard | Evidence against the frozen control |
|---|---|---|
| [Snapshot encoding](../apex/session_evidence.cjs) | For a compact unscored flow row, compare the exact ordered schema, scalar fields and item strings. A position in a list is only a lookup hint. Bound reuse to sixteen detached rows, at most 2,048 JSON characters per retained row. Bypass on a changed shape or richer data. | [338 byte comparisons](../tests/wire269.cjs) covering 11,670,348 bytes. Across four work probes, serialization calls fell from 1,536 to 397. The snapshot itself is still complete. |
| [Account processing](../apex/static/accounts254.js) | Reuse held contract keys, lazily construct offer lists and write the journal object directly. Retain independent positions, pricing, delayed fill and ledger order. | [2,808 account steps](../tests/books269.cjs), 1,110 journal records, 270 buys, 192 sells, 48 delayed cases, 78 faults and 54 misses. Key constructions 30,968 → 1,362 and offer lists 8,424 → 108. Both sides made 2,112 quote calls and 2,254 fee calls. |
| [Support and resistance](../apex/static/insight-levels.js) | Locate the first qualifying sample by binary search in the time-ordered history. Retain the existing resets for pair changes and time reversal. Cache two-digit clock text and count zones without transient arrays. | [86,535 clock outputs and 8,763 queries](../tests/levels269.cjs). Examined rows fell from 3,525,062 to 77,206. A separate structural test ran 2,880 comparisons before the final encoder guard. |
| [Stock confirmation](../apex/static/insight-stocks.js) | Calculate the common movement scale once for a paired view, with the same ordered constituent positions. Preserve freshness and directional tests. | [562 combined readings](../tests/stocks269.cjs) across browser and observer modes, 8,848,760 bytes. In each paired fixture scale calculations went from 19,710 to 9,855 and backward visits from 137,970 to 49,275. |
| [Flow and sellers](../apex/static/insight-flows.js) | Price a possible sale even on the compact path. Construct queue details only when displayed. Reuse the checked book and traverse seller observations once while matching the contract for OI and IV. | [1,440 views and 1,458 seller cases](../tests/flow269.cjs). Detailed routine entries 1,440 → 180. Sale estimates remained 1,440. Some old routine entries returned early, so this is a count of calls, not 1,260 complete tables saved. |
| [Price scenarios](../apex/static/insight-research.js) | Reuse common projections up to the bid and ask clamps. Reuse OI keys. Guard invalid expiry maps, a non-numeric ATM and strike loops where adding 50 cannot change the value. | [Scenario and malformed-input tests](../tests/research269.cjs). Projection calls 8,588 → 4,708 in the scenario fixture and 45,460 → 39,500 in the larger fixture. Twelve malformed cases. The intentionally changed behavior is in malformed inputs. |

**A defect found in the first candidate.** A JavaScript accessor could change the items array to null between validation and encoding. I reproduced a null-length exception on the next valid input. Plain parsed JSON does not have such getters. Small retained buffers could also keep entire shared allocation slabs alive. The final version validates the detached row, uses dedicated storage and rechecks the cached shape. [Recovery and storage tests](../tests/cache269.cjs) passed 16 recovery and 32 storage comparisons with the reference supplied. The retained test buffers used 24,342 backing bytes for 24,342 bytes of payload. That figure excludes JavaScript object overhead. Input objects are expected to be stable during serialization.

**One accounting issue still deserves a separate decision.** At ₹13,061.97 cash and an offer of ₹100.25, 130 units cost ₹13,032.50 before a raw fee of ₹29.470281105. The unrounded sum exceeds the cash by ₹0.000281105. A rounded check permits 130 units and a raw check admits 65. The [boundary fixture](../tests/books269.cjs) reproduces the same pending comparison on both builds. The rounded additional-lot check withholds the smaller fill. With unchanged prices for five seconds the comparison order expires. A one-paisa change below the boundary buys 65, and one paisa above buys 130. Inspect [the funded reader](../apex/conductor/challenge254.py), [the research sizing arithmetic](../apex/static/insight-research.js) and the account module together. I preserved both calculations in this latency change. Resolving the rounding convention can change actual quantities and is separate from speeding up an existing calculation.

## 3 · Independent measurements

Read every arrow from Doc 268 to the current six-file revision unless an A/A label indicates the same frozen code on both sides. Times are milliseconds. P50, P95 and P99 use pooled nearest ranks. Faster counts strictly shorter times on matching inputs. The first ten logical seconds per arm are excluded only in the generated stress and independent-worker tables. All measured callbacks, including the last and those overlapping GC, remain in the results after that warm-up. Startup and real-time delivery include first observations. For fewer than 100 observations P99 is simply the maximum.

[All trials by order and phase](evidence269/register.md) · [Timing summary](evidence269/summary.json) · [Repeated-index analysis](evidence269/sensitivity.json) · [Original job list](evidence269/jobs.json) · [Supplementary job list](evidence269/extra.json)

### Same input, alternating independent processes

The 5 Hz workload is basic. The 2 and 4 Hz workloads have richer fields. All have 150 options. A change across these rates measures a change of input mix as well as cadence. The alt tests use no prepared image on either side. The image tests use an image on both sides. Reverse changes which trial runs first. Each group already includes both starting orders. Worker callbacks include the paired anchor and generated line with real file operations. The synthetic process timers in this harness disable the production pre-open path.

| Group | Pairs | P50 | P95 | P99 | Peak | >100 ms | Faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| alt5 | 2220 | 1.70 → 1.69 | 8.55 → 8.51 | 13.40 → 13.21 | 24.12 → 22.62 | 0 → 0 | 1153 |
| alt5Reverse | 2220 | 1.68 → 1.67 | 8.46 → 8.50 | 16.12 → 15.51 | 45.26 → 47.58 | 0 → 0 | 1066 |
| image5 | 2220 | 1.84 → 1.79 | 9.97 → 9.68 | 19.42 → 18.22 | 35.28 → 43.37 | 0 → 0 | 1328 |
| image5Reverse | 2220 | 1.95 → 1.95 | 9.81 → 9.92 | 17.79 → 17.57 | 63.57 → 59.55 | 0 → 0 | 1152 |
| alt4 | 1776 | 3.87 → 3.87 | 16.72 → 16.92 | 26.44 → 25.89 | 67.49 → 41.43 | 0 → 0 | 964 |
| image4 | 1776 | 3.96 → 3.95 | 18.42 → 18.59 | 29.61 → 27.62 | 46.06 → 54.01 | 0 → 0 | 999 |
| alt2 | 888 | 6.47 → 6.28 | 14.74 → 14.47 | 27.99 → 28.73 | 113.78 → 92.02 | 1 → 0 | 475 |
| image2 | 888 | 6.85 → 6.80 | 19.56 → 20.48 | 29.09 → 30.50 | 53.10 → 52.24 | 0 → 0 | 492 |

The corresponding P99 changes were favorable in all four of the original alternating 5 Hz groups. Several narrower measures disagree. On writes alone P99 rose 19.71 → 23.07 in alt5Reverse and 25.70 → 27.42 in image5Reverse. While held, P99 rose 13.45 → 13.65 and 16.32 → 16.55 in the two prepared groups. At the old 30.9602 ms cutoff, the four 5 Hz groups above had 0 → 0, 1 → 3, 5 → 3 and 4 → 4 crossings. The unchanged same-code comparison moved more than the first favorable change. There is no evidence that the patch by itself cut a 34.56 ms tail down to 13.21 ms.

### Further tests triggered by the 2 Hz result

Both initial alternating 2 Hz groups got worse. I retained those results and added reversed trial sequences at 2 and 4 Hz, plus two more identical-source controls. The final three rows here are all A/A. The host tool initially rejected the extra driver name before launching the 2 Hz control. The [attempt record](evidence269/attempts.json) explains the guard fix and repeat. They quantify variability observed on this machine. They are excluded from the pooled treatment comparisons below.

| Group | Pairs | P50 | P95 | P99 | Peak | >100 ms | Faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| alt2Reverse | 888 | 7.58 → 7.43 | 24.54 → 24.56 | 38.38 → 37.96 | 52.87 → 77.44 | 0 → 0 | 470 |
| image2Reverse | 888 | 7.24 → 7.26 | 23.40 → 23.37 | 33.03 → 37.08 | 49.32 → 79.86 | 0 → 0 | 505 |
| alt4Reverse | 1776 | 6.62 → 6.43 | 26.71 → 25.60 | 40.35 → 38.35 | 73.38 → 77.31 | 0 → 0 | 994 |
| image4Reverse | 1776 | 5.31 → 5.20 | 23.60 → 23.31 | 37.14 → 35.51 | 68.71 → 77.26 | 0 → 0 | 946 |
| sameIndependent | 2220 | 1.71 → 1.73 | 8.41 → 8.45 | 13.68 → 12.44 | 23.09 → 26.66 | 0 → 0 | 1110 |
| alt2Control | 888 | 8.66 → 8.68 | 27.49 → 28.52 | 35.73 → 42.64 | 78.36 → 87.54 | 0 → 0 | 446 |
| image5Control | 2220 | 2.64 → 2.63 | 14.39 → 14.71 | 25.45 → 24.41 | 43.95 → 52.29 | 0 → 0 | 1227 |

In the first alt2 order, the revised callback at input 30 took 92.0226 ms. An individual synchronous data transfer took 65.8255 ms for 169,432 bytes compared with 0.2166 ms on the paired control. In the other order that revised transfer took 0.2813 ms. Both prepared trials were below half a millisecond at that index. Among the original four 2 Hz trials, the revised-only slow inputs in the ordinary group had no index in common with those in the prepared group. The observed stall is real. The trace measures the file call including any descheduling and cannot separate media time, filesystem filters and scheduling. The writer still waits for complete placement. Moving this pause outside a timer by reporting success earlier would risk hiding a failure.

| Fixture | Pairs | P99 | Trials with lower P99 | Indices always slower | Always ≥1 ms slower | Max of min Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| alt5 | 4440 | 14.9539 → 14.6915 | 4 / 4 | 62 | 0 | +0.3442 |
| image5 | 4440 | 18.6844 → 18.2152 | 1 / 4 | 53 | 0 | +0.6792 |
| alt4 | 3552 | 34.0027 → 31.4668 | 2 / 4 | 33 | 0 | +0.4601 |
| image4 | 3552 | 32.8933 → 30.8737 | 3 / 4 | 39 | 2 | +1.3651 |
| alt2 | 1776 | 31.6196 → 33.0914 | 2 / 4 | 20 | 0 | +0.2602 |
| image2 | 1776 | 31.0446 → 30.9578 | 1 / 4 | 14 | 0 | +0.3664 |

This table pools both trial sequences per fixture. Each fixture contains four worker pairs. An index is a particular generated publication position. The last column is the largest, over indices, of the smallest revised-minus-control time across the four trials. It tests for an input that is consistently slow by the same minimum amount. Diffuse or intermittent regressions can escape that test. The 5 Hz groups repeat 1,110 indices per trial, 4 Hz repeats 888 and 2 Hz repeats 444.

### Sequential processes

Here one process finishes before the next one starts. These comparisons are more exposed to changes of processor availability. Additional prepared repeats are shown separately, with the word Reverse in their names. I separated the two frequencies within each mixed group.

| Group | Pairs | P50 | P95 | P99 | Peak | >100 ms | Faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| imageSeq2 · 2 Hz | 888 | 7.02 → 7.70 | 17.28 → 21.59 | 27.20 → 47.19 | 63.72 → 69.16 | 0 → 0 | 410 |
| imageSeq4 · 4 Hz | 1776 | 3.83 → 3.70 | 19.10 → 19.31 | 37.45 → 35.44 | 79.23 → 70.03 | 0 → 0 | 914 |
| imageSeq5 · 5 Hz | 2220 | 1.77 → 3.26 | 11.26 → 17.08 | 27.54 → 36.14 | 54.55 → 57.06 | 0 → 0 | 547 |
| isoFlat · 5 Hz | 2220 | 2.35 → 1.69 | 14.49 → 9.34 | 23.64 → 18.63 | 50.90 → 48.33 | 0 → 0 | 1392 |
| isoQuiet · 1 Hz | 444 | 20.24 → 19.66 | 44.25 → 47.48 | 59.55 → 62.37 | 82.81 → 81.83 | 0 → 0 | 235 |
| isoQuiet · 2 Hz | 888 | 8.37 → 7.92 | 32.78 → 31.29 | 45.85 → 53.55 | 62.63 → 67.73 | 0 → 0 | 477 |
| isoRepeatFlat · 5 Hz | 2220 | 2.08 → 1.59 | 11.42 → 7.91 | 22.74 → 13.70 | 54.45 → 55.92 | 0 → 0 | 1350 |
| isoRepeat · 2 Hz | 888 | 7.54 → 7.68 | 23.55 → 27.65 | 45.49 → 53.11 | 63.25 → 125.28 | 0 → 1 | 399 |
| isoRepeat · 1 Hz | 444 | 10.67 → 10.87 | 26.68 → 25.81 | 45.67 → 45.08 | 95.69 → 63.16 | 0 → 0 | 228 |
| imageSeq2Reverse · 2 Hz | 888 | 7.85 → 8.77 | 30.17 → 36.41 | 54.32 → 58.73 | 90.38 → 75.96 | 0 → 0 | 347 |
| imageSeq5Reverse · 5 Hz | 2220 | 1.71 → 1.80 | 8.93 → 8.86 | 15.28 → 17.75 | 44.10 → 48.51 | 0 → 0 | 988 |

In the first six 2 Hz sequential pairs, pooled P99 rose 43.59 → 50.72. Both unprepared groups had higher write-only P99, 54.58 → 61.46 and 50.19 → 61.50. The largest unprepared revised time was 125.28 ms in isoRepeat, input 276. It included 58.18 ms of scoring, 31.44 of snapshot work and 21.75 of overlapping GC. At the same input with the other order, the callback went 10.91 → 8.27 ms. In the first prepared 2 Hz group the two trial P99s were 29.70 → 29.40 and 24.92 → 55.87. The latter coincided with warm whole-machine readings of 1,422 → 993 MHz.

The first prepared sequential 5 Hz trial had P99 15.07 → 31.30, with the adjacent fixed-work probe moving from 40.3 to 64.5 microseconds at its median. Trial two had P99 32.72 → 36.14. The extra prepared runs still gave higher P99 at both 2 Hz (54.32 → 58.73) and 5 Hz (15.28 → 17.76). The poor sequential results warrant attention even though the alternating protocol gave a different answer. No observations were divided by the processor clock or removed because the machine was slow.

## 4 · Shared-heap pressure, sales and stalls

These 38 trials use two instances in a shared V8 process. Memory management can affect either arm. The per-input assertions include a byte comparison of snapshots and equality of journals after excluding the source identifier. Each generated branch remains responsible for its own fill and depth. The stress driver deliberately retains future generated inputs. The packed groups place those bytes outside the managed JS heap and request collection before measurement. No callback invokes a forced collection. The loadA and loadB driver adds a CPU worker. Python load refers to overlap with the regression suites, not a change in the trading process.

| Group | Pairs | P50 | P95 | P99 | Peak | >100 ms | Faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 14652 | 5.46 → 5.45 | 35.70 → 35.89 | 51.93 → 52.39 | 189.93 → 148.11 | 5 → 2 | 7720 |
| 8 | 4884 | 4.85 → 4.79 | 14.54 → 14.47 | 23.24 → 22.41 | 69.76 → 72.51 | 0 → 0 | 2530 |
| 150 | 9768 | 6.62 → 6.57 | 40.10 → 39.84 | 56.64 → 56.05 | 189.93 → 148.11 | 5 → 2 | 5190 |
| pre | 1980 | 4.86 → 4.86 | 36.47 → 36.81 | 52.91 → 53.37 | 73.35 → 74.07 | 0 → 0 | 1020 |
| buy | 38 | 18.44 → 17.01 | 62.59 → 63.95 | 81.82 → 74.27 | 81.82 → 74.27 | 0 → 0 | 17 |
| held | 5902 | 5.26 → 5.23 | 31.75 → 31.95 | 46.30 → 47.08 | 81.61 → 76.05 | 0 → 0 | 3123 |
| sale | 38 | 15.64 → 15.03 | 76.29 → 62.64 | 78.35 → 87.65 | 78.35 → 87.65 | 0 → 0 | 21 |
| post | 6694 | 5.84 → 5.78 | 38.51 → 38.05 | 56.24 → 54.85 | 189.93 → 148.11 | 5 → 2 | 3539 |
| terminal | 38 | 16.21 → 16.02 | 57.46 → 54.48 | 109.55 → 59.09 | 109.55 → 59.09 | 1 → 0 | 16 |
| writing | 8446 | 9.57 → 9.48 | 41.29 → 41.15 | 57.38 → 57.55 | 133.81 → 148.11 | 4 → 2 | 4316 |
| other | 6206 | 1.75 → 1.72 | 6.07 → 5.91 | 11.42 → 11.09 | 189.93 → 61.34 | 1 → 0 | 3404 |
| python | 1776 | 31.75 → 31.87 | 55.97 → 55.03 | 72.78 → 71.60 | 133.81 → 87.65 | 2 → 0 | 888 |

The held group excludes the buy. The terminal group is a subset of post. The writing and other groups slice the same callbacks a second way. The python group is the first three workloads below. Neither the stage counts nor their percentiles should be added to each other.

| Group | Pairs | P50 | P95 | P99 | Peak | >100 ms | Faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| concurrent | 444 | 31.43 → 31.50 | 55.97 → 56.78 | 78.35 → 74.27 | 133.81 → 82.82 | 2 → 0 | 225 |
| swap | 444 | 32.04 → 32.55 | 57.36 → 54.85 | 76.29 → 69.46 | 90.41 → 87.65 | 0 → 0 | 220 |
| sustained | 888 | 31.71 → 31.39 | 53.76 → 54.59 | 65.24 → 69.11 | 82.11 → 84.06 | 0 → 0 | 443 |
| normal | 2664 | 2.29 → 2.29 | 12.23 → 12.21 | 22.39 → 21.19 | 85.45 → 61.34 | 0 → 0 | 1363 |
| opposite | 2664 | 2.54 → 2.43 | 13.69 → 13.69 | 23.10 → 21.71 | 189.93 → 72.51 | 2 → 0 | 1482 |
| exit8 | 1776 | 5.73 → 5.67 | 15.51 → 15.59 | 25.15 → 21.89 | 47.87 → 55.16 | 0 → 0 | 923 |
| loadA | 444 | 13.92 → 14.33 | 30.71 → 30.57 | 45.57 → 47.26 | 76.17 → 65.30 | 0 → 0 | 229 |
| loadB | 444 | 11.68 → 11.62 | 25.81 → 27.08 | 32.92 → 45.66 | 70.21 → 76.05 | 0 → 0 | 228 |
| rich | 1332 | 8.96 → 9.00 | 29.62 → 30.31 | 49.63 → 53.32 | 109.55 → 148.11 | 1 → 2 | 710 |
| packed | 888 | 6.84 → 6.68 | 19.00 → 19.36 | 33.59 → 35.17 | 66.82 → 71.37 | 0 → 0 | 471 |
| packedflat | 2664 | 2.30 → 2.27 | 14.36 → 13.61 | 25.65 → 26.86 | 69.76 → 55.98 | 0 → 0 | 1426 |

- **Overall** · 7,720 of 14,652 warmed pairs ran faster. The paired median difference was −0.02135 ms. P99 increased by 0.4566 ms. The 150-option and eight-option subsets both had lower P99. The test labels 8 and 150 refer to the width of the option fixture. The pooled percentile uses all rows at one common rank and can move in the opposite direction.
- **Garbage collection** · On the control, five callbacks exceeded 100 ms. Two exceeded that threshold on the revision. All seven occurred after sale and overlapped measured collections. The control peak at opposite trial 1, index 932, had 183.656 ms of GC overlap in 189.9292 ms. The revised peak at rich trial 2, index 394, had 118.8155 ms of overlap in 148.1085 ms. The other revised event was index 440, 113.47 ms including 86.15 ms of overlap. The pause is already inside the reported time. There is no basis to subtract it or to attribute the entire pause to one implementation in a shared heap.
- **During a sale** · The revised peak was 87.65 ms in swap trial 1 at input 130. Calculation took 59.36 ms, with scores 24.17 and books 27.97. Snapshot work took 11.87. No observed GC overlapped it. Median paired sale time fell by 0.5084 ms but only 38 sale inputs per arm were present.
- **Eight options** · In the exit8 workload the revised 55.16 ms maximum occurred at input 37 before purchase. Snapshot time was 24.88 and calculation 15.95. The full eight-option subset includes other fixtures as well.
- **Concurrent CPU worker** · Across loadA and loadB, P99 rose 44.02 → 47.26 and calculation P99 rose 15.62 → 23.37. Median paired calculation time fell by 0.050 ms. Under the separate Python workload, exactly 888 of 1,776 paired callbacks improved. In the sustained subgroup P99 rose 65.24 → 69.11.
- **Preliminary build** · The [original measurements](evidence269/preliminary/), from before the final encoder guard and dedicated buffers, include the unfavorable Python-load P99 67.0445 → 73.0299, peak 115.30 → 96.92 and a −0.431 ms paired median. The preliminary launch and timed-stream runs are kept separate. The final runs used fresh processes. Build and host conditions both changed, so their differences cannot be attributed solely to the guard.

Actual suite overlap from the local activity records follows. These seconds include job setup and cleanup. Zero overlap means a job did not coincide with that particular suite, not that Windows was idle.

| Test | Elapsed s | Python overlap s | JS overlap s |
| --- | ---: | ---: | ---: |
| concurrent | 42.28 | 42.28 | 42.28 |
| swap | 44.74 | 44.74 | 44.74 |
| sustained | 83.03 | 83.03 | 83.03 |
| vwideMatch | 38.03 | 38.03 | 38.03 |
| vflatMatch | 35.49 | 35.49 | 35.49 |
| arrivalBusy | 45.66 | 45.66 | 45.66 |
| scores | 63.25 | 63.25 | 9.88 |
| stages | 59.01 | 16.65 | 0 |

## 5 · Startup and delivery

### First file

The spawn rows start immediately before launching a prepared worker and include placement of the first state. The arrival rows additionally include runtime selection and image verification. Log creation, build-label warm-up, cache preparation, login and UI startup remain outside these clocks. The six-file revision does not change the launcher. All of these groups use the same prepared-image policy on both arms. Comparing their two arms cannot re-estimate the value of adding the image to Doc 267.

| Origin or group | Pairs | P50 | P95 | P99 | Peak | Median Δ | Faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Spawn · all | 192 | 198.86 → 219.08 | 599.07 → 592.24 | 691.09 → 663.48 | 718.16 → 682.55 | +5.79 | 87 |
| vflat | 24 | 177.61 → 218.20 | 579.08 → 554.97 | 604.90 → 563.20 | 604.90 → 563.20 | +10.08 | 10 |
| vwide | 24 | 232.21 → 245.43 | 496.19 → 598.07 | 636.78 → 623.50 | 636.78 → 623.50 | -2.81 | 13 |
| vflatMatch | 24 | 475.99 → 499.62 | 552.71 → 553.24 | 566.99 → 590.73 | 566.99 → 590.73 | +12.02 | 9 |
| vwideMatch | 24 | 542.73 → 545.30 | 646.39 → 635.55 | 691.09 → 649.79 | 691.09 → 649.79 | -0.09 | 12 |
| logFlat | 24 | 157.47 → 163.13 | 212.18 → 382.77 | 291.49 → 387.12 | 291.49 → 387.12 | +13.04 | 8 |
| logWide | 24 | 169.06 → 167.02 | 387.59 → 348.10 | 466.48 → 463.84 | 466.48 → 463.84 | +0.02 | 12 |
| reverseFlat | 24 | 170.12 → 209.77 | 214.77 → 488.36 | 239.17 → 682.55 | 239.17 → 682.55 | +35.72 | 5 |
| reverseWide | 24 | 202.93 → 184.51 | 567.26 → 352.41 | 718.16 → 663.48 | 718.16 → 663.48 | -27.46 | 18 |
| arrivalBusy | 24 | 645.49 → 641.60 | 795.01 → 730.54 | 828.34 → 743.47 | 828.34 → 743.47 | -14.82 | 12 |
| arrivalQuiet | 24 | 263.92 → 220.37 | 620.28 → 618.27 | 858.90 → 647.79 | 858.90 → 647.79 | -9.62 | 15 |

Each spawn group is 24 pairs. Flat uses the Windows stream fixture and wide the populated alternative. Match ran alongside other checks. Sibling setup, stderr destination and reversed order are encoded in the [commands](evidence269/jobs.json). In the aggregate, 105 of 192 pairs placed later on the revised side. Their largest increases were before the preload marker in 68 pairs, in setup in 22 and between state arrival and placement in 15. The worst revised time was reverseFlat pair 15, 214.77 → 682.55 ms. The paired difference was +335.56 ms before the marker, +73.18 setup, +3.89 delivery and +55.15 state-to-file. The worst control time was a different input, reverseWide pair 17 at 718.16 → 352.41 ms.

A substantial part of startup occurs before observer code processes any state. These measurements do not identify the scheduler, processor temperature, a security filter or one machine setting as the cause. I kept the operating system’s safety, priority, power and file integrity settings intact.

### Paced under real clocks

Windows uses the recorder, an isolated shared state publisher and a test reader at 4 Hz. The origin is the synthetic producer commit. The end is return from the handler. The reader polls state and verifies the expected sequence. The cpu group adds thread counters and the stage group adds internal clocks. Windows and repeat use the external clock. The direct 5 Hz pipe uses monotonic send and return stamps. Its send clock begins before delivery of the paired messages and its narrower handler timer excludes anchor handling. The direct clocks and Windows clocks answer different questions. Handler, wait and total have different individual percentile ranks.

| Clock and phase | N / arm | Handler P99 | Total P50 | Total P95 | Total P99 | Total peak | >100 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cpu · all | 98 | 85.88 → 72.64 | 5.73 → 6.29 | 33.99 → 51.54 | 114.51 → 74.91 | 114.51 → 74.91 | 1 → 0 |
| stage · all | 98 | 78.42 → 19.02 | 3.02 → 2.31 | 20.90 → 11.23 | 84.25 → 19.71 | 84.25 → 19.71 | 0 → 0 |
| windows · all | 196 | 21.04 → 28.47 | 2.15 → 2.34 | 10.48 → 11.12 | 21.92 → 29.77 | 31.91 → 29.97 | 0 → 0 |
| windows · afterFirst | 192 | 12.95 → 15.70 | 2.13 → 2.29 | 7.86 → 10.08 | 13.67 → 16.34 | 31.91 → 18.14 | 0 → 0 |
| windows · entry | 4 | 12.95 → 10.36 | 7.13 → 7.45 | 13.67 → 10.76 | 13.67 → 10.76 | 13.67 → 10.76 | 0 → 0 |
| windows · held | 80 | 12.95 → 11.46 | 2.13 → 2.10 | 7.13 → 10.08 | 13.67 → 13.79 | 13.67 → 13.79 | 0 → 0 |
| windows · sale | 4 | 10.20 → 8.35 | 6.27 → 6.33 | 10.61 → 8.85 | 10.61 → 8.85 | 10.61 → 8.85 | 0 → 0 |
| repeat · all | 196 | 21.23 → 19.67 | 2.04 → 2.26 | 12.93 → 8.36 | 21.81 → 20.37 | 22.47 → 48.58 | 0 → 0 |
| repeat · afterFirst | 192 | 18.47 → 13.13 | 2.04 → 2.24 | 9.47 → 7.33 | 18.74 → 15.92 | 19.92 → 16.05 | 0 → 0 |
| repeat · entry | 4 | 8.71 → 7.50 | 7.04 → 7.33 | 9.08 → 15.92 | 9.08 → 15.92 | 9.08 → 15.92 | 0 → 0 |
| repeat · held | 80 | 8.71 → 15.10 | 1.81 → 2.06 | 7.38 → 7.82 | 9.47 → 16.05 | 9.47 → 16.05 | 0 → 0 |
| repeat · sale | 4 | 8.41 → 6.87 | 7.78 → 6.47 | 15.58 → 7.21 | 15.58 → 7.21 | 15.58 → 7.21 | 0 → 0 |
| clock · all | 422 | 7.59 → 10.31 | 2.24 → 2.25 | 7.14 → 7.50 | 11.25 → 16.29 | 22.82 → 50.40 | 0 → 0 |
| clock · afterFirst | 420 | 7.23 → 10.08 | 2.24 → 2.24 | 6.87 → 7.40 | 9.17 → 10.77 | 19.42 → 50.40 | 0 → 0 |
| clock · entry | 2 | 6.93 → 9.70 | 7.49 → 7.40 | 7.79 → 10.33 | 7.79 → 10.33 | 7.79 → 10.33 | 0 → 0 |
| clock · held | 182 | 6.73 → 10.16 | 2.26 → 2.19 | 6.73 → 6.15 | 9.17 → 10.75 | 11.25 → 17.77 | 0 → 0 |
| clock · sale | 2 | 7.59 → 9.62 | 7.59 → 6.69 | 8.30 → 9.95 | 8.30 → 9.95 | 8.30 → 9.95 | 0 → 0 |
| clock2 · all | 422 | 10.35 → 15.35 | 2.26 → 2.33 | 7.10 → 8.74 | 13.35 → 19.70 | 39.01 → 39.60 | 0 → 0 |
| clock2 · afterFirst | 420 | 9.10 → 11.47 | 2.25 → 2.31 | 6.48 → 8.43 | 11.00 → 18.36 | 39.01 → 39.60 | 0 → 0 |
| clock2 · entry | 2 | 10.35 → 9.36 | 7.77 → 8.56 | 11.23 → 10.13 | 11.23 → 10.13 | 11.23 → 10.13 | 0 → 0 |
| clock2 · held | 182 | 7.04 → 9.36 | 2.22 → 2.30 | 5.61 → 6.08 | 11.00 → 19.08 | 11.23 → 39.60 | 0 → 0 |
| clock2 · sale | 2 | 9.10 → 11.08 | 7.91 → 9.41 | 10.00 → 11.52 | 10.00 → 11.52 | 10.00 → 11.52 | 0 → 0 |

The paced held rows include entry. In the direct test there are only two buys and two sales per build in each block. For the Windows and repeat groups there are four of each per build. The peaks on those tiny samples are individual events.

The first Windows block increased overall P99 by 7.85 ms and the repeat reduced it by 1.44 ms. P99 while held rose in both. The first Windows placement can dominate these small groups. The stage-instrumented group’s large apparent reduction came mainly from one 84.25 ms first control run. Its other control run peaked at 17.03 ms.

Both direct orders in the first block had higher send-to-return P99. Together they were 11.25 → 16.29 ms. The revised peak at sequence 22 before the buy took 50.3964 ms including 1.7855 before the handler and 48.6109 between the receipt and return stamps. Its internal stage record reports about 17 ms of calculation, 9 ms of sample work and 16 ms of snapshot production. File data plus close in the external trace took 1.62 ms and replacement took 3.39. The main issue on this input was inside the handler. The measurements use monotonic clocks because comparisons of integer wall-clock fields sometimes show impossible ordering.

The second block produced a higher send-to-return P99 again, 13.35 → 19.70 ms, including a rise while held from 11.00 to 19.08 ms. In the original and repeat direct comparisons the smallest measured gap between a handler returning and the next transmission was 144.39 ms. In the six Windows groups the smallest gap to the next commit was 136.37 ms. These synthetic feeds left time to catch up. They did not simulate arbitrarily fast bursts.

### Follow-up · Staggered 5 Hz sends

The earlier direct tests complete one worker before starting another. To test temporal drift I ran a [separate driver](../tests/offset269.cjs) with both workers alive at once. Each receives the same 211 inputs at 5 Hz. The intended offset is 100 ms. The median measured separation was 99.83, 100.13 and 100.10 ms for the three comparisons. No measured callback overlapped the next send, even across the workers. Minimum slack was 74.09 ms. OffsetAB sends to the control first. OffsetBA sends to the revision first. OffsetAA uses control code on both sides and is excluded from the pooled treatment rows.

| Clock and phase | N / arm | Handler P99 | Total P50 | Total P95 | Total P99 | Total peak | >100 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| offsetAB | 211 | 12.26 → 12.30 | 2.57 → 2.42 | 8.53 → 9.80 | 12.72 → 13.23 | 22.99 → 21.44 | 0 → 0 |
| offsetBA | 211 | 13.71 → 10.65 | 2.55 → 2.44 | 8.92 → 8.78 | 14.66 → 11.36 | 20.65 → 21.58 | 0 → 0 |
| offsetAA | 211 | 17.99 → 13.81 | 2.70 → 2.62 | 8.19 → 8.19 | 18.93 → 18.50 | 21.18 → 22.08 | 0 → 0 |
| pooled | 422 | 13.21 → 12.30 | 2.57 → 2.43 | 8.53 → 9.36 | 14.54 → 13.23 | 22.99 → 21.58 | 0 → 0 |
| pooled held | 182 | 13.21 → 12.27 | 2.49 → 2.32 | 8.19 → 7.80 | 14.29 → 12.91 | 14.66 → 14.16 | 0 → 0 |

This protocol gave lower pooled P99 overall and while held. The revised arm finished faster on only 215 of 422 inputs and total P95 rose from 8.53 to 9.36 ms. The two workers affect host load and competing caches. This improves time matching and changes the experiment. The sequential outcomes still stand. In the supplemental runs the [independent reader](../research/audits/offset269.py) checked another 1,266 publications, event-by-event write sizes, append positions, 975-unit purchases, health, real monotonic clocks and fills against the earlier reference. [Additional results](evidence269/offset-results.json) · [Job intervals](evidence269/offset-jobs.json).

### Traceability and loss checks

- **Windows** · Six groups of four child runs × 49 expected publications give 1,176. Every recorded sent, read, handler and sampled-view sequence matched the expected even sequence 2 through 98. Fifteen saves per run include entry and sale. One early pre-signal vector in the fourth CPU-instrumented run referenced sequence 20 rather than 22. The signal, fill and sale references were 26, 28 and 66. The paced runs establish sequence, count and scenario checks. They do not establish byte-for-byte identity of paced journals. This validates delivery for these experiments, including the private single-slot transport at these rates.
- **Direct pipe** · Two blocks of four runs × 211 give 1,688. The [second block](evidence269/pacedRepeat.json) reverses which pair is tested first. Every expected even sequence 2 through 422 appeared. Each run had 45 writes at their expected positions and 33 appends at the eight verified input indices. The six funded test accounts each purchased 975 units once. Eight enabled observer streams do not imply eight fills. Output and journal checks apply to the tested generated data.
- **Scope** · 2,864 total paced publications with no observed loss in the checked sequence and health counters. A real market tick may never reach the gateway, several quotes can contribute to one publication and the dashboard can paint fewer frames than the stream delivers. These tests cannot certify a future market session or the absence of dropped exchange ticks. There was no production connection, restart, historical replay, book switch or change to all-in sizing.

## 6 · What passed and what remains open

| Check | Result | What it means |
|---|---|---|
| Python | 589 passed in the final selected suite. Also 589 on the preliminary build. | The suites overlap. These are generated regression tests, not a broker or exchange exercise. |
| JavaScript | 99 programs passed, including the 92 carried forward. The preliminary pass had 98. | The final pass included the cache recovery test. Earlier controls for version-specific assertions were reconstructed separately. |
| Chrome | Three tests passed. In the money fixture at each width, all 40 tested updates were correct immediately and at the first frame callback. No rollbacks. | The large-number DOM update peaked at 4.7 ms with eight options and 3.4 with 150. The next frame callback still took up to **221.5 ms** and **18.3 ms**, respectively. The eight-option case also had a 124.3 ms second callback. The browser was local with generated sockets. This is neither a feed clock nor actual pixel paint evidence. |
| Snapshot faults | Seven injected failures, 21 publications in the fault harness, then nine with an injected 1,387 ms open delay. Six callbacks returned before that open returned. | This tests the overlap of empty-file preparation. Data transfer and replacement can still block. |
| Local runtime | Offline preparation and selection both identified `84ae00eb`, Node `v24.22.1`, with the image selected. | Tests the current machine with a working cache. The application was not started. |
| Source and evidence | Reconstructed the control and checked timing identities, flags, generated sequences, writes, fills, logs and the measured build. | Static method prefixes changed from `8cf3c4dd` to `2663e526`. This can split future study series. The two candidates shared the latter method but used prepared build labels `f1885841` and `84ae00eb`. |

Browser timing deserves its own caveat. The two slow frame callbacks in the eight-option money case were the first two updates. A long-frame trace in the same test included layout work and a timer. It does not establish which piece caused the delay. Treat this as an open display risk rather than claiming that every price was painted in a few milliseconds.

### Evidence for an independent reviewer

- [Worker control](evidence269/sources.json) · [The six changes](evidence269/source.json) · [Reviewers](evidence269/reviews.json) · [Actual job windows](evidence269/timing.json) · [Original tests](evidence269/preliminary/suites.json) · [Final tests](evidence269/suites.json) · [JavaScript receipts](evidence269/verifiedJS.json)
- [Verification code](../research/audits/verify269.py) reconstructs the earlier source in a temporary directory, checks 42 normalized inputs, source methods, build selection, scenario identities, run orders, timestamps, parity, event counts and saved results. [The register](../research/audits/register269.py) and [sensitivity calculations](../research/audits/sensitivity269.py) have independent readback modes. To reproduce locally with scratch space, run each with regular Python 3.13, bytecode disabled and no save flag. For a strictly read-only review, inspect these files as text and calculate from the raw JSON in memory as requested in [Doc 270](270_CLAUDE_AUDIT_PROMPT_01_02JAN.md).
- Temporary profile-directory names were replaced with a generic placeholder in the two process flag lists. All numeric measurements are retained. Two CPU profile summaries cover the entire generated process, including its driver and assertions, and cannot assign a trading cost per function. Direct comparison across builds uses the full input trace. The study method is derived from static sources, so two encoder-only variants can share it. The preliminary and final builds are distinguished by separate manifests and prepared labels. Host and job intervals provide an additional cross-check for native programs. Neither a receipt nor an ordinary file digest proves tamper-free capture.
- Ten agents worked in waves with at most three alongside the coordinator. Their review topics were timing attribution, encoding, accounts, flow, stock evidence, research and levels, startup, runtime, transport and independent verification. Follow-up checks revisited the final encoder, account edge cases, 2 Hz regressions and result verification. The [review record](evidence269/reviews.json) shows the last reported milestone per agent. Unavailable agent RAM is left unmeasured.

## 7 · Two-day handover map

Start at the [39 application paths](evidence269/since01Jan.json) that differed locally from Git `19acc0ff` at capture. This is a **scope inventory**, not a claim that all 39 changed in this pass or that every statement from yesterday was reverified today. Ten of these files were untracked. A review restricted to GitHub or a tracked diff misses them. The separate 42-file worker comparison is against the local Doc 268 build. These two sets overlap and have different purposes.

| Work and prior record | Path to inspect | What Claude should try to disprove |
|---|---|---|
| 1 Jan · Research claims, Docs 249–251 | Opportunity and study code, including [opportunity234](../apex/conductor/opportunity234.py), [forward234](../apex/static/forward234.js) and [evolution_studies](../apex/conductor/evolution_studies.py) | Check that causal timestamps, expiry, DTE, quote availability, fees and competing uses of the same capital survive from capture to the reported comparison. Research on a saved mark cannot establish a realizable trade. |
| 1 Jan · Held prices, Doc 252 | [Gateway](../apex/gateway.py) → [app](../apex/static/app.js) → [valuation](../apex/static/insight-research.js) → [card](../apex/static/live-card.js) → [health](../apex/static/dashboard-health.js) | Test registration changes, quote and depth ages, bid quantity at unchanged price, exit and same-strike re-entry. A last known bid, a price-only P&L and a currently executable full-depth estimate must be distinguishable. |
| 1 Jan · Entry, protection and comparison, Docs 253–255 | [Entry](../apex/static/entry253.js), [exit](../apex/static/exit253.js), [studies](../apex/static/studies253.js), [accounts](../apex/static/accounts254.js), [learning](../apex/static/learning254.js) | Follow a signal to a later obtainable fill, fees, independent cash, displacement of a later opportunity and the final ledger. Check the handling of missed orders, quiet periods and phantom gains on non-executable depth. |
| 1 Jan · D1–D22, Docs 256–257 | [Learning reader](../apex/conductor/evolution_learning.py), [model](../apex/conductor/evolution_model257.py), [funded comparison](../apex/conductor/challenge254.py), [dashboard](../apex/static/evolution.js) | Reconcile interruptions, missing dates, day weights, verification against actual official fills, protection of runners, removing the best day, source changes and eligibility. Challenge progress that cannot survive a version change. |
| 2 Jan · Observer under load, Docs 258–264 | [Evidence worker](../apex/session_evidence.cjs), [recorder](../apex/evidence_recorder.py), [preparation](../apex/observer_prepare.py) and the static modules in the manifests | Follow every acknowledgement, short write, retry, account update, launch and shutdown. Separate startup from calculation, producer backpressure and loss of unobserved revisions from sequence checks. |
| 2 Jan · Persistence and independent workers, Docs 265–269 | [Writer](../apex/session_evidence.cjs), [Doc 268 source](evidence268/source.json), [Doc 269 controls](evidence269/source.json), [clock driver](../tests/bench269.cjs) | Challenge ownership of staging files, true atomic placement, cached runtime identity, the first and second write, memory retention, sensitivity to cadence and unchanged timing boundaries. Recompute slower groups along with faster ones. |

The dates and version labels describe the local record. The working tree has not been pushed as part of this investigation. This document makes no claim of improved profitability or automatic adoption of any research rule. The full [review brief](270_CLAUDE_AUDIT_PROMPT_01_02JAN.md) separates those questions from the latency work.

## 8 · Residual risks and exact sign-off

1. **Verified by this work** · The six changes removed repeated operations on specified inputs. Frozen-source and generated-output checks passed. The release build selected the prepared runtime locally. The generated paced streams had complete tested sequence coverage. The dedicated guard detects a malformed row and avoids a retained slab.
2. **Still adverse** · P99 rose in the two prepared sequential 5 Hz comparisons and both direct 5 Hz blocks. Pooled over the eight sequential 2 Hz trial pairs, P99 rose 44.1007 → 53.8718 ms. More complete timing evidence does not cancel these results. The slower sale under load, elevated held tails, sporadic synchronous file transfer stalls, shared-heap GC and delayed first browser frames are open risks.
3. **No finding of trading benefit** · These measurements cannot establish a better or worse entry, exit, net return or trade count. They do establish that the tested control outputs remain obtainable for the same generated inputs. The inherited rounding boundary may suppress a comparison purchase. Changing it without a policy decision would violate the scope of this work.
4. **What the implementation deliberately preserves** · No reduction in feed rate, loss of book detail, later unacknowledged save, stale price held out as executable, observer priority boost or relaxation of a trading constraint was used to improve the numbers. A prepared launch and passing fixtures are insufficient to certify real tick integrity, screen paint time, thermal stability, a full session or broker behavior. No rollout occurred.

The review can therefore accept the specific correctness and work-reduction claims while withholding a blanket performance clearance. The evidence should be challenged at the individual timing and transaction boundaries described in Doc 270.
