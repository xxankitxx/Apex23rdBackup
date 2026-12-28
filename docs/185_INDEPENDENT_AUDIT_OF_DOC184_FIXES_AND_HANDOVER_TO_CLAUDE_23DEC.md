# 185 · What survived independent review of Doc 184

**23 December 2026 IST · ApexOptions · Engineering handover to Claude**

Read alongside [the owner requirements and earlier handover](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md), [Doc 182](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md), [Doc 183](183_INDEPENDENT_REVIEW_OF_DOC182_AND_HANDOVER_TO_CLAUDE_23DEC.md) and [Claude’s response, Doc 184](184_RESPONSE_TO_DOC183_FINDINGS_FIXES_AND_EVIDENCE_23DEC.md). The review target is the working directory as found, including uncommitted improvements. Section 10 of Doc 184 supersedes its opening status, first table and earlier open list wherever they differ.

## 1. Decision for the owner

**Claude made substantial corrections. The evidence does not support closing every finding.** The strongest results are the account loss example, separation of rolling and chart AVWAP, preservation of compatible histories, OI reconciliation and limits on assigning volume to price levels. I reproduced their core results independently of the prose. All eight Doc 184 JavaScript files passed before my changes. They still missed cases that can change what the owner sees.

The three most important consequences are these.

1. **An account loss can still count as a rule win.** The true-fill example is a ₹1,576.25 loss. The rule sees a ₹5,850 gain. The earlier dashboard fix corrected the closed result. The rule history deliberately still uses the source trade. I added counts for both directions of disagreement on the four account cards. No cooldown, source filter, quantity or capital decision has been changed.
2. **An apparent explanation can use evidence from after the signal.** For a Pressure sale, eligibility begins one second after the signal. Using eligibility as the decision could select the wrong reading. I separated these clocks where the published trade proves the relationship. I also corrected several ways an exit record could disappear or survive with inconsistent arithmetic.
3. **A fully populated panel can still lack a qualifying score.** Coverage, net support, corroboration, execution evidence and the probability of making money are different quantities. The old held-call measurements never reached the minimum coverage. A fresh real session is necessary to know whether the owner now sees qualifying readings. The six advisory factors still have no order vote. This work demonstrates reporting and evidence improvements. It establishes no increase in profit, participation or runner retention.

**Work boundary.** I ran isolated unit and integration fixtures, including generated quotes, actual calculation and presentation functions, a fake observer pipe and file system, and read-only arithmetic on saved aggregate results. No replay, historical account walk, parity execution, tape processing, engine start, gateway start, live subscription, deployment, commit or push. All-in sizing, four-account selection, rule inputs, entry and exit thresholds, time windows, score weights and top-bid qualification remain in place. No changes to credentials. No background task or agent was launched for this review.

## 2. All 14 findings against the code

The verdict column concerns **the version I received from Claude**. Later corrections in this document belong to this pass. “Fixture” means a deliberately constructed input. “Rendering” distinguishes a string or fake DOM from a seen live page.

| ID | Implementation on receipt and verdict | Independent isolated check and follow-up | Live observation | Owner-visible rendering evidence | Financial outcome |
|---|---|---|---|---|---|
| C-01 | Core repair stands. A hard reset could still leave future held history | Interruptions, reversal and negative control. Separated the clock watermark from short-window recovery | None | Page call sites and Node fixtures | Unknown |
| C-02 | Normal closed cash repaired. Open marks, damaged receipts and neutral outcomes still misleading | Rebuilt loss, tested 14 labelled exit and restart cases. Added missing-data handling, debit, divergence counts and explicit rule labels | None | Page functions and fake DOM. Claude reports a partial preview | Arithmetic verified on fixtures only |
| C-03 | Partial. Pending and normal closes work. Pressure timing, write failures, terminal sale and restoration incomplete | Added signal recovery, stage reconciliation, provenance, retry, closure and gap cases | None | Node model, observer and review paths | Unknown |
| C-04 | Intended producer sequence works. Consumer trusted invalid chart fields | Real producer plus consumer. Added invalid-grid, future, span, run and coverage checks | None | Generated matrix and wording | Unknown |
| H-01 | Correct manager and waiting-order wording. Clock and rule detail incomplete | Added fractional-second fix, published Council values, stop crossing and distinct clocks | None | Real paragraph functions | Unknown |
| H-02 | Tested copies agreed. Both could accept an inconsistent active expiry | One classifier now drives strip and paragraph. Independent expected-state tests retained | None | Fake DOM, labels and counts | No peer score credit |
| H-03 | Normal selection retained. Same totals could conceal different explanations | Compare all six rows, pending and counter flags. Allow stage-only journal updates | None | Exact observer and tab fixtures | Unknown |
| H-04 | Correct netting and small-change treatment. One misleading badge | 300 generated chains. Fixed all-proxy versus set-aside wording and added commentary | None | Table and text checks | Unknown |
| H-05 | Safety improvement stands. Strong claim normally unreachable | Verified cadence arithmetic, joint strike, polls and opposition. Added explicit chronology caution | None | Generated cases only | No covering signal demonstrated |
| H-06 | Shared-volume defect fixed. Futures interpretation remains limited | 3,998 eligible intervals. Verified shared allocation and no extra vote | None | Engine and page logic, Node tables | Unknown |
| H-07 | Labels corrected. Predictive claims remain open | Level failures, relative performance, endpoint and stock coverage checks | None | Generated facts, colours and labels | Unknown |
| E-01 | Corrected figures stand | Recomputed six means, full bids and coverage from the saved aggregate | Historical summary only | No original tab inspection | None inferred |
| E-02 | Current named checks supported. Historical totals only partly auditable | 165 targeted Python tests, 26 Node test files and nine research checks passed. See limitations below | None | No fresh browser test | No new parity evidence |
| V-01 | Open as Claude says | Better evidence collection. Live and outcome requirements remain open | None | No current four-account session observed | Unproved |

The opening sentence “thirteen in full and one in part” has no uniquely identified partial row in Doc 184. It is a statement of acceptance, with no completion denominator. Its §2 says no browser and §7 lists unfinished work that §10 subsequently revisits. Its §8 reports 24 Node files, §10 reports 25 after adding the surfaces test. I found 25 before this pass. There are now 26. The differences in those successive counts are explainable.

## 3. Money, trading policy and what a person sees

### C-02 · Reproduction and the distinction that still matters

[Account opening](../apex/engine/conductor.py#L884) takes the affordable all-in quantity. [Account closure](../apex/engine/paper.py) computes proceeds and charges, keeps separate source values, and changes capital using actual paper-account money. [Summit’s loss predicate](../apex/engine/summit.py#L142) uses `pnl_rs <= 0`. [Conductor history](../apex/engine/conductor.py#L221) uses source fields for win, loss and same-side features. Some history paths treat exact zero differently. A source win here removes a loss condition from consideration. It does not prove that a particular next order would otherwise have been blocked.

| Worked example, 975 units | Calculation | Amount |
|---|---|---:|
| Source gross | (103 − 97) × 975 | +₹5,850.00 |
| Account purchase premium | 100.166666… × 975 | ₹97,662.50 |
| Purchase charge | Recorded once | ₹67.59 |
| Purchase debit | Premium plus purchase charge | ₹97,730.09 |
| Account sale premium | 98.833333… × 975 | ₹96,362.50 |
| Sale charge | Modelled once | ₹208.66 |
| Account gross | Sale premium less purchase premium | −₹1,300.00 |
| Account net | Gross less ₹276.25 | **−₹1,576.25** |
| Closing capital | ₹100,000 plus account net | **₹98,423.75** |

The ₹7,426.25 distance between the two results comprises ₹3,087.50 extra purchase premium, ₹4,062.50 lower sale proceeds and ₹276.25 charges. In this example the main difference is execution price. There is no evidence that the same decomposition holds on a live day. “True fill” is the project’s name for a paper model. Top-quote and fallback prints cannot prove a fill of the whole quantity.

**The open-trade counterexample.** At a last price of ₹99 the source reads +₹1,950. The paid-price account reads (₹99 × 975) − ₹97,730.09 = **−₹1,205.09** before sale charges. On the received code the prominent tag still said “IN PROFIT”. If the purchase was missing the header could revert to the source gain. If the buy fee was missing it could use zero. The old rule label below the amount helped but the primary conclusion remained unsafe.

**Changes in this pass**

- [Account totals](../apex/engine/paper.py#L224) preserve missing fees and reference totals as unknown. Count incomplete receipts separately. Opposite signs are counted for both rule gain to cash loss and rule loss to cash gain, excluding adjustments, unknown amounts and zeros. The counters do not attempt to compute which subsequent decision would differ.
- [Publisher](../apex/engine_main.py#L453) marks unavailable or incomplete evidence with `net_unverified` and an inactive true-fill account with `inactive`. Both legs, pricing methods and the cash bridge are distinct. An empty active book with no transactions retains the configured basis. That describes a convention until it has a fill. The closed list now also carries `buy_fee` and `pressure_delay`. The underlying trade and CSV format are untouched.
- [Dashboard](../apex/static/app.js) uses “Rule P&L” and “RULE GAIN / RULE LOSS” on the live account band. It keeps the account mark below and uses the paid-price mark in equity. Missing or invalid purchase price or fee leaves deployment, cash left, open result and equity unavailable. The receipt shows the rounded premium, precise buy charge and precise total debit when supplied. The comparison cards flag opposite signs and incomplete pricing. A confirmed zero account result has a break-even banner. An unknown account result cannot borrow a profitable source cue. Browser neutral events use the UI sound. The engine speaker’s existing binary treatment of zero as a non-win remains a difference. [Entry review](../apex/static/insights.js) keeps an unknown account outcome unknown.
- [Held research](../apex/static/insight-research.js#L220) labels a top-quote or unspecified purchase method estimated. A known purchase charge enters the debit once. Future sale charges remain estimates. The reference-only worked projection of +₹1,512.64 is a different calculation from account −₹1,576.25. Room, peak and queue illustrations do not prove an executable order at every historical high.

**Independent verdict on the other surfaces.** Claude’s normal-result change stands for the headline, announcement, receipt, log, closed-trade counts, comparison bar and account cards. The comparison bar rounds to whole rupees. The voice line and review sentence can round too. The agreement row and commentary show both bases. The Lab explains the entry difference while still modelling its rule-price alternatives. It does not recompute an account-specific outcome distribution. “Every surface red, every surface shows both amounts and counts” would overstate the actual contracts. See [accounts tests](../tests/ideas184_accounts.cjs), [smaller surfaces](../tests/ideas184_surfaces.cjs) and [Python wiring](../tests/test_ideas184_surfaces.py).

**Limits of the 14 exit cases.** The harness calls `_open`, sets distinguishing fields or tags, calls `paper.close_trade` and optionally round-trips the book through JSON. It extracts the actual whitelist from `Engine.publish`, calls the real conductor view and selected rendering functions. It does not execute the complete publisher, broker path, browser layout, each branch’s trigger or a process restart. Seven labels times two storage states are useful tests of representation. Pressure and late-take fixtures mark an already priced bid sweep. They do not establish ladder execution. The description inside §10.2 acknowledges this boundary. The section heading alone overstates it.

### C-02 · Adjudication of Doc 184 §4 and §5

| Claude’s point | Result of tracing the implementation |
|---|---|
| Ordinary quote packets do update both sides | **Agree within the normal decoder.** [feed_core.py](../apex/feed_core.py#L202) writes bid and ask even when the trade price is not advanced. A depth packet retains the quote receipt stamp. The unexpected price-only layout at lines 229–236 can update receipt time without changing either side. The comparison narrows the carried-quote concern. |
| Only odd packets leave timing open | **Too broad.** Even with ordinary packets, [the top-quote fallback](../apex/engine/truefill.py#L75) checks freshness without the full earliest-trigger test used in [the depth path](../apex/engine/summit_net.py#L23). A quote just before decision may still be fresh. Some sales without an explicit trigger use entry time as the lower bound. These are separate from an odd-layout packet. The receipt now says packet age and labels quote age unverified. I left the pricing gates unchanged. |
| Engine and browser cues used different outcomes | **Agree.** The browser’s former points parsing was a distinct defect. The engine uses account net for a true-fill exit. The browser’s loss example now follows net. I also isolated missing and zero account results. |
| The open row has no final `unpriced` flag | **Agree.** It arises at closure. Inspect `fill_in` for the purchase. A top quote is estimated even when `unpriced` is false. |
| The 90-second poll cannot ordinarily meet a 60-second chronology test | **Agree for the configured normal path.** See H-05. It is an operational limitation. The condition depends on actual receipt timestamps. Other feeds and clocks can behave differently. |
| No previous reader of `basis` | **Limited agreement.** I found no earlier direct consumer of the parallel account’s basis in the principal render path I inspected. A scoped search cannot establish the absence of every external reader. The label was a public reporting defect. The new card does read `net_unverified`. |
| Four extra issues uncovered | Browser cue above, the no-stamp stale futures interruption in [structure](../apex/static/insight-levels.js#L396), the best-bid pulse in [bookEvents](../apex/static/insight-research.js#L526), and retention of completed [stock history](../apex/static/insight-stocks.js#L65) are supported by source and fixtures. These are worthwhile repairs. |

## 4. Decision evidence, recovery and AVWAP

### C-01 · What survives a break

The [shared controller](../apex/static/insight-model.js) distinguishes a hard reset from an interruption. The [page](../apex/static/insights.js) pauses short windows, the observer runs the shared calculator, and the processors own their admissible history. A completed candle can survive a break. A return built from primary quotes may require a fresh interval. S/R can keep confirmed tests while abandoning an open visit. OI can retain date-valid polls without matching premium across a break. The sampler handles a single failure by recording a hole and rebuilds on repeated failure or an unsuitable sampler.

I ran the real calculation modules under the tab flag and observer flag and the level module separately. In a separate **in-memory negative control** I forced the old reset dispatch. The completed-level reconnect case failed. The regular suite passed. A calculator with the observer flag is only one layer of the production observer. The pipe, storage and restart checks below exercise a different layer.

| Break at synthetic second 95 | AVWAP | Stocks | Queue | OI | S/R | Wing IV | Six numeric | Qualifies again |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Reconnect | 0 s | 60 s | 10 s | 0 s | 0 s | 60 s | 60 s | 60 s |
| Gap count increases | 0 s | 60 s | 10 s | 0 s | 0 s | 60 s | 60 s | 60 s |
| Five-second silence | 0 s | 60 s | 10 s | 0 s | 0 s | 60 s | 60 s | No later qualification in fixture |
| Five-second blackout | 0 s | 60 s | 10 s | 0 s | 0 s | 60 s | 60 s | No later qualification in fixture |

These are the actual outputs of [live_model.cjs](../research/design157/live_model.cjs) on generated inputs. The uninterrupted control also falls below 75 late in this fixture. The immediate stock recovery in the separate candle-end cases in Doc 184 and the main quote path’s 60-second rebuild can both be true. Valid candles have to exist first. The test does not establish that the independent cash feed always remains healthy.

I corrected two remaining boundaries. An interruption had cleared the only clock used to detect backward publications. A later rewind could therefore show stages from the future. A separate watermark protects the journal. A continuity cut also prevents a pre-break held observation from being reused to explain a later exit. Entry and completed stages remain as dated evidence on compatible soft breaks. Session, policy, expiry and clock discontinuities have stricter handling. No interpolation fills missing quotes.

### C-03 · What was still wrong with the journal

The normal 103.5 observation → 103.7 decision → 104 observation → 104.6 close case passes. The decision uses 103.5 and the close uses 104. A vanished position without a matching sale cannot create a final sale. Most normal exits first show `exit_trigger_t` on the closed row. `pending.since` is the right source while a deferred exit is still open. That repair stands.

| Reproduction on the received version | Failure | Change and regression test |
|---|---|---|
| Signal 103.2, first eligible time 104.2, sale 104.6, observations at 103 and 104 | Pressure could use 104 to explain a 103.2 signal | The [actual policy](../apex/engine/summit_policy.py#L288) sets trigger to signal + 1, then records rounded signal-to-sale delay. The public list now carries that delay. Recover 103.2 only for the named path with consistent arithmetic. Choose 103 for signal, keep 104.2 for eligibility and 104 for the sale reading. |
| Actual lag 2.0004 seconds | Rounding before classifying called the observation a fill | Apply the two-second threshold first. Display rounding never decides eligibility. |
| Future pending timestamp or future sale | An immutable event could be recorded too soon | Bound against publication and trade identity. Earlier evidence beyond five seconds remains a gap. |
| Reconnect, pause, rewind, stale held mark | A wrong-side-of-break observation could explain the decision | Cut the transient window. Ignore stale marks for event selection. Reversed clocks cannot retain later stages. |
| Closed or DONE publication carries the only matching sale | Page and observer returned before settlement | Terminal handling settles from existing evidence only, without another market observation or an extra coverage second. |
| Same second, unchanged position identity, pending becomes known | Observer could suppress the changed stage | Revision-aware coalescing. An additional detail is allowed for a stage change. Counts still describe seconds. |
| First detail append denied, next accepted | The old code marked a stage seen before disk success | Acknowledge only successful appends. Retain the changed stage for retry. The synthetic failure on sequence 2 is recovered on sequence 4 with the original sequence 2 attached to the observation. |
| Restart after holding and before sale | No in-memory lookback remained | Preserve the fill from the matching saved journal and mark unavailable signal/sale samples as gaps. A typed gap can be supplied by the other source if a qualifying observation exists. |
| Restored score, grade, factor, age, sale time or lag altered | Individual limits alone allowed mutually inconsistent values | New records carry unrounded per-factor support, opposition and coverage. Check totals and grade using the same verdict function, clock bounds and sale when available. A valid alternate keeps its peers, timing and provenance beside the original. |

Inspect [model and stage validation](../apex/static/insight-model.js), [observer](../apex/session_evidence.cjs), [gateway worker environment](../apex/evidence_recorder.py#L124), [page history](../apex/static/insights.js) and [observer chooser](../apex/static/session-panel.js). Evidence rows now distinguish protocol `171.1`, schema `185`, gateway build ID where available, observer worker generation and receipt sequence. The gateway’s known source ID is passed once at observer launch. The leading gateway envelope and trailing worker check are preserved. A different known gateway build prevents reuse of its saved aggregate.

**Limits.** The worker ID identifies an observer process. Separate identifiers are needed for a broker order and the underlying engine run. The sequence identifies the delivered publication. It cannot count exchange ticks. A gateway ID is a cached source fingerprint. It cannot prove that an already-running engine and every browser have matching code. Legacy records lack a full split and permit only weaker validation. A lost pre-trigger sample cannot be reconstructed. Without coherent Pressure metadata, an old generic trigger is only the recorded trigger. If a pending exit is superseded by another path, a first recorded decision is evidence of that first request, not proof of every later intervention.

The journal retains 32 trades, up to 120 transient held readings per tracked trade, and four parked identities. The worker limits detail to 128 MiB and the atomic snapshot to 1,500,000 bytes. Retries require another accepted publication and available capacity. A crash between durable append and replace can still yield duplication. Permanent disk failure, truncation, cap exhaustion and a missing terminal publication remain real limits. Listeners must deduplicate by identity, stage and provenance. No claim of lossless recording or exact reconstruction of every quote is justified.

### C-04 · Which chart earns a point

[The Python sampler](../apex/option_swings.py#L200) tests completed one-minute samples on the 09:15 grid. [The UI](../apex/static/insight-levels.js#L714) now reserves confirmation for a completed opposing 15-minute chart candle wholly below its own previous-session anchored line, a subsequent five-minute bounce on the purchase leg, and a completed one-minute follow-through. The rolling pattern can be early. It earns none of the four pair confirmations by itself.

At 10:13 the reproduced result has value 100 on the available inputs, **11 of 15 points covered**, no confirmation and pending true. At 10:15 a newly closed opposing candle cannot validate a bounce that started earlier. In the aligned fixture the bounce closes at 10:20 and earns confirmation only at 10:21. Both sides, missing minutes, previous-session absence, current-line bounce, reclaims and different selections are exercised.

I was able to move the bounce close to **10:25 in a 10:21 publication** and still obtain confirmation on the received consumer. I added grid, age, order, span, run, reference, look-count and follow-through validation. The test also mutates an off-grid candle, empty confirmation minute, impossible 301 observations, insufficient span, impossible opposing run and missing 15-minute coverage. A genuinely pending follow-through remains pending.

This is still sampled evidence. A 45-of-60 accepted minute can miss a wick. The mirrored put setup and requiring the opposing premium to remain below the line until now are design choices. They are stricter or broader than some of the owner’s examples. No marked chart comparison has established agreement with the owner’s visually chosen pivots.

## 5. LIVE interpretation and scoring

### H-01 · Manager, clocks and pending state

[Plan selection](../apex/engine/summit_policy.py#L122) applies to qualifying Pullback and Filler impulse entries. [Management](../apex/engine/summit_policy.py#L246) either follows the source or temporarily uses the premium or structure parameters. [Source following](../apex/engine/conductor.py#L914) copies the source’s current rules and pending state. A premium-managed Filler can legitimately use Pullback rules. The page now distinguishes that assignment from the originating book. A pending order is different from a flat, idle account. Both of Claude’s corrections stand.

I fixed fractional-second clocks and rejected future pending and Pressure labels. In the received conversion, an event at 104.1 reported at 104.9 could display one second too early. The clock now subtracts the difference between whole seconds. The [paragraph](../apex/static/insight-model.js) reads [published Council rules](../apex/engine/council/__init__.py#L407) for a source-managed trade, including the stop, current bid floor, premium or forward trail, duration and time remaining where present. Those values cannot leak into a Plan override. A crossed stop is described as past the stop. The fourth-field cutoff no longer hides a later flatten time.

Still check the exceptional expiry path. [paper.check_exit](../apex/engine/paper.py) distinguishes expiry and ordinary duration limits, book flatten time, exchange flatten and a delta exception at the expiry cutoff. The published `time_exit` alone cannot describe every exception. A published floor is a rule threshold, never a promised sale price. This pass does not create new exit instructions or infer missing limits.

### H-02 and H-03 · Conductor positions and selected contracts

- [ApexEvidence.peerView](../apex/static/insight-model.js#L76) now owns both classifications. [ApexPeers.show](../apex/static/app.js) renders that result. It checks source identity and aliases including `edge_clock`, active expiry, direction, pending state, freshness, duplicates and missing members. The strip remains callable if the calculator instance throws. If the shared model file itself fails to load, the strip cannot validate positions and explicitly becomes unavailable. A known neutral position and an unverified book are different. No displayed position is a new signal.
- I counted **2,857** comparisons in the current mutation harness. With a shared classifier this is a wiring consistency check. It cannot demonstrate correctness independently of the shared code. Explicit expected directions, unavailable-state tests, the 128 peer checks and an independent expiry mismatch remain important.
- [The session chooser](../apex/static/session-panel.js#L183) previously compared only aggregate score, balance, coverage and grade before keeping the detailed tab view. The new counterexample reduces stocks from 85 to 80 and increases queue by 3⅓ on full budgets. Each shift moves one point in opposite directions. Totals do not change. The histories disagree. The chooser now checks factor ID, value, quality, contribution, overlap and pending/counter flags. Equal readings retain tab detail. A different compact result identifies its observer origin and unavailable detail. A stage-only update can refresh the review without a new entry.
- The “eight non-ATM” test means four off-centre strike selections per side. The owner’s standard eight are ATM, two ITMs and one OTM on each side. These are different universes. The selection test checks the chooser over a wider set. The AVWAP matrix test covers the owner’s eight and futures. Neither proves simultaneous fresh live coverage.

### H-04 · OI netting and corroboration

[Open interest](../apex/static/insight-flows.js#L546) matches the same contracts across valid polls. Let `R` be the raw change on one side and `W` the weighted change. The counted amount is zero when `R × W ≤ 0`. Otherwise it is `sign(R) × min(abs(R), abs(W))`. Residual is `W − counted`. Gross change less twice the offset gives the absolute raw net. Strike contributions are scaled to reconcile to the counted amount.

In the original +10,000 fully supported and −10,000 half-weight example, raw change is zero, weighted change +5,000 and counted change zero. That fixes the false directional residual. It also changes unequal nonzero offsets and opposite-sign cases. Changes below 0.1% remain half-weight proxies and are labelled. The 300 generated chain cases passed. The new badge distinguishes a mixture of proxy and rejected legs from “all proxy”. All rejected legs get their own description. The paragraph warns when none of the changed legs has both confirmations.

**Coverage is still about available matched data.** A fresh 21-strike chain can have 42 legs but at most ten hero premium legs in the ±2-strike band. Full 12-point availability is possible with zero corroborated changes. Changing the budget or quality function would change grades. I kept it intact. The reviewer should challenge the distinction on a real panel before interpreting coverage as confidence.

### H-05 · What the seven checks can establish

[The seller story](../apex/static/insight-flows.js#L757) distinguishes a chain move, strike order and stress from the last four same-contract tests. A bid above the earlier offer is a quote change. It does not establish which position closed. The strong wording requires coherent evidence including the older OI receipt no earlier than stress onset. Opposing evidence at a stressed strike blocks that wording.

For the configured [90-second chain cadence](../apex/config.py#L857), suppose stress first becomes observable inside a 60-second window ending now. If the latest receipt is no later than now, the older receipt is normally at least 90 seconds old. It precedes every onset inside that window. The inequality cannot hold under that cadence. It is honest to refuse the strong label. It would be wrong to call this a working live detector of forced covering. The 8-point row remains a wing-IV proxy. The seven checks add no separate points.

The paragraph now flags ambiguous timing when the poll interval exceeds the stress window. **A future test worth attempting under separate authority** is a delayed confirmation record. Freeze the stressed contract, direction, expiry and onset. Wait for one complete later OI interval with both endpoints after onset. Invalidate on a stream break or missing identity. Report delayed corroboration only at the later receipt. Never backfill the grade at onset. This could test persistence without changing poll load or inventing trader identity. It is a proposed study, outside these changes.

### H-06 and H-07 · Volume, levels and stocks

[The queue tracker](../apex/static/insight-research.js#L526) spends a contract’s volume delta once per interval. Two offers losing 500 each on 500 traded units produce a shared ambiguous event. I independently counted 3,998 eligible comparisons across two generated 2,000-step runs, 362 shared cases and 611 aggression and 180 absorption counts in the test counters. The first observation of each contract has no preceding interval. The sum bound passed. This conservation check cannot identify fills versus cancellations. Repricing, refill and an inferred aggressor stay distinct. Order counts cannot identify people.

The [engine rate](../apex/engine/flow.py#L87) is smoothed with a ten-second half-life. A ten-second hard bucket would be a different statistic. The option evidence can include older prints, and the 25% futures portion of the queue rule still lacks both signed rates. That fraction of a 30-point row is at most 7.5 budget points. The retained rule is disclosed. The event tracker itself creates no additional score. No extra impact fee was applied after a visible sweep.

[Level evidence depth](../apex/static/insight-levels.js) can rise from 50% after one hold to 75% after adding one failure. Directional defence weakens separately. Neither percentage is a measured hold probability. [Stock participation](../apex/static/insight-stocks.js) distinguishes 50 mapped names from fresh, matched and scored names. The comparison with futures is relative performance over the same minute. A lead would require directional timing evidence against the reverse order. A page allowance of ten seconds cannot recover a candle the [producer](../apex/breadth_live.py) discarded beyond five seconds.

### Why a score can still be withheld

The six maximum budgets remain **15 / 20 / 30 / 12 / 15 / 8** for AVWAP, stocks, queue, OI, S/R and seller pressure. [The verdict](../apex/static/insight-model.js#L47) requires at least 75 covered points, essential evidence and a usable queue for a numeric score. It separately tests dominance, unresolved confirmation, conflict and the ±35 conservative bound for a directional grade. At 75 unanimous points the missing 25 exactly equals one-third of 75. Strict dominance fails. “Numeric”, “qualified” and “directional” are separate milestones.

Fixed budgets prevent unbounded addition. They do not establish independence across prices, IV, futures, OI and the anchors. The same price shock can influence more than one factor. Peers, realised result, estimated impact and the extra seller checks do not cast new votes. An entry grade is evidence at the time, never a hindsight award for a win. Treating it as a probability of a 20–30% move would be unjustified.

## 6. Historical arithmetic, test claims and reproducibility

### E-01 · Independent arithmetic from the retained aggregate

I read `D:/ApexRepair169-2b8e2e16/livecheck/measurements.json`, SHA-256 `74b1db703fe46c0131cc777b4319b09c7b50f81210e14bdad4477fdf2e969dff`. I used the held-call phase, denominator 283, and computed budget less the accumulated missing weight divided by 283. These are covered points, independent of whether the readings supported or threatened the position.

| Factor | AVWAP | Stocks | Queue | OI | S/R | Sellers |
|---|---:|---:|---:|---:|---:|---:|
| Mean covered | 1.8445 | 7.4338 | 26.4435 | 4.8915 | 0.0146 | 6.8763 |

The total mean is **47.5042**, the maximum **65.1952** and full bids **138/283**. All six were numeric on 16 observations. Zero met the 75-point threshold. I agree with the erratum in Doc 182 and Doc 184 §3. This is an older aggregate. Its observations cannot show how the revised software behaves today. There is no defensible translation from this to the percentage of the owner’s requests completed.

### E-02 · Which claims I could verify

| Claim | Evidence and boundary |
|---|---|
| Six named research files | `live_flows`, `live_scores`, `live_model`, `live_levels`, `live_flow_repairs_169` and `live_session` all exited successfully. So did `live_avwap`, `live_coverage` and `live_stocks`. They use generated inputs. |
| 24 then 25 Node files | Consistent with adding `ideas184_surfaces.cjs`. My final tree contains one more, `ideas185_integrity.cjs`. I checked individual exit codes. A pipeline ending in `tail` by itself can conceal failures. |
| Ninth older failure | Claude names `test_tradecard_13dec.py::test_wiring_is_display_only`. It exists and passed here. That cannot prove what failed at 00:53 without that original run log. |
| 1,460 → 1,498 → 1,518 Python passes | The four Doc 184 Python files account for 58 current passes. The sequence is arithmetically plausible. The earlier 1,436/9-failure, 1,497/1-failure, 1,498, 1,517/1-failure and 1,518 claims, skips, expected failures, unexpected passes, subgroup counts and runtimes remain Claude’s run history. I did not execute or certify the full suite. Both previously described harness failures now pass in the selected tests. |
| Negative controls and previous bugs | Reproduced the forced-reset failure and new before/after cases. I did not independently reconstruct the exact earlier snapshots for the claimed 35/40 flow failures, 11/12 page failures or every pre-184 red run. Editing an expectation is persuasive only with an independent expected value. |
| Browser preview | Twelve external script tags exist. Playwright was unavailable in the project’s Node and Python resolution checks. The earlier console result, screenshot, shutdown history and element colours are Claude-reported. I did not open the app. A canned cash example cannot verify seven live factors in a real browser. |
| Historical parity | [Saved result](../research/summit16dec/parity.json) SHA-256 `2300fdb56488672d79d6f201b027b7467d2d21a25238b55ac06d109f14989974`. Modification time 01:45:56 IST. The local Summit source file timestamps precede it. Timestamps do not prove unchanged inputs. The selected-key Summit comparison does not establish four-account execution, per-tick equivalence, UI performance or profit. I did not execute it. |
| Unchanged trading logic | My before/after inventory excludes Summit, policy, conductor, order pricing, feed decoder, configuration and launcher from the edited set. In `paper.py` the edits concern account statistics. In `engine_main.py` they concern the publication basis and whitelisted fields. I cannot establish every author’s earlier actions from a dirty working directory. |

### My executable evidence

The final selected Python groups total **77 + 32 + 56 = 165 passing tests**. They include the 58 Doc 184 cases. The 26 Node files and nine research files are separate file counts. Python integration cases sometimes invoke the same Node renderers. Do not sum the categories into a single case count.

**The following are the isolated checks I used.** If the owner asks for a read-only review, inspect their contents instead of running them. These commands document my checks. They confer no standing authority to execute tests. The port is an environment setting for the isolated fixtures and no server is needed.

```powershell
$env:APEX_PORT = '8942'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
py -3.13 -B -m pytest -q --tb=short -p no:cacheprovider tests/test_ideas185_account_integrity.py tests/test_ideas184_accounts.py tests/test_ui_layout.py tests/test_trading_169.py tests/test_tradecard_13dec.py::test_wiring_is_display_only tests/test_ideas182_avwap_producer.py
py -3.13 -B -m pytest -q --tb=short -p no:cacheprovider tests/test_ideas184_avwap_producer.py tests/test_ideas184_breadth.py tests/test_ideas184_surfaces.py
py -3.13 -B -m pytest -q --tb=short -p no:cacheprovider tests/test_truefill_23dec.py tests/test_session_evidence_168.py tests/test_dashboard_evidence.py tests/test171_ipc.py::test_only_current_session_and_generation_pass_even_if_file_touched
$checks = @(Get-ChildItem tests/*.cjs) + @(Get-ChildItem research/design157/live*.cjs | Where-Object { $_.Name -ne 'live_ui.cjs' })
foreach ($file in $checks) {
    node $file.FullName
    if ($LASTEXITCODE -ne 0) { throw $file.Name }
}
```

The file set above applies to this snapshot only. The tests use synthetic inputs. Some assert that non-live mode flags are rejected or isolated. They never require recorded market data. I skipped the full-engine rig and every historical study. The final source edit refined the Council paragraph. I then repeated all 26 Node files and all nine self-contained research checks.

**Changes to tests, including existing assertions**

- [New JavaScript integrity tests](../tests/ideas185_integrity.cjs) and [new Python checks](../tests/test_ideas185_account_integrity.py) cover stage timing, altered fields, signal versus eligibility, conflicting histories, missing financial inputs, restart, published fields and disagreements. Before the first model corrections, all 18 initial integrity tests failed. Later additions take this file to 23. A deliberately denied write, same-second decision and terminal close also failed against the earlier observer. A future 10:25 bounce passed as valid in the earlier 10:21 example.
- [challenge171](../tests/challenge171.cjs) extends the fake pipe and disk tests with those failures and two restart cases. [dashboard_169](../tests/dashboard_169.cjs) and [ideas184_model](../tests/ideas184_model.cjs) now load the real shared classifier. The observer signature assertion includes sequence and worker. Repeated pause fixtures now advance their timestamps to isolate pause handling from clock reversal. The explicit reversal test remains.
- [ideas182_model](../tests/ideas182_model.cjs) used to change the alternate net to −1 while retaining the positive score and factor contributions. The new input has a genuine −1 breakdown. The one-point coverage amendment in the 184 model test now also adjusts the stock budget and quality. Independent cases reject bad sums, coverage, grades, ages and future events.
- [Account UI tests](../tests/ideas184_accounts.cjs) and [publisher tests](../tests/test_ideas184_accounts.py) explicitly expect the packet-age caveat, debit and sign disagreement. A zero true-fill result now expects a neutral banner. The historical legacy rule-only zero convention was left unchanged. [Chart tests](../tests/ideas184_levels.cjs) and [OI tests](../tests/ideas184_flows.cjs) extend the prior assertions. The test for missing `pnl_rs` recognises that the older mandatory source-key calculation can reject a damaged row altogether. Its independently available net remains checked directly.

### Performance boundary

I extracted the old and updated account helpers in memory. I used one or 25 copies of the worked trade and seven batches of 1,000 calls, comparing median microseconds per call. The second path used a fixed cached aggregate, actual account row calculation, basis helper and compact standard-library JSON. It excludes the engine loop, token-cache validation, transport, browser, observer, competing workload and disk.

| Operation | Received, 1 close | Updated, 1 close | Received, 25 closes | Updated, 25 closes |
|---|---:|---:|---:|---:|
| Recompute account totals, µs | 5.10 | 8.20 | 34.22 | 76.62 |
| Account row, basis and compact JSON, µs | 18.67 | 18.61 | 16.39 | 18.64 |
| Compact basis payload, bytes | 389 | 452 | 397 | 461 |

The 25-close recomputation cost increased by 42.40 µs in that sample. The normal [book cache](../apex/engine/paper.py#L164) avoids repeating the aggregate when eligible rows are unchanged. Plain dictionaries or rewritten closed trades can take the slower path. These are distinct from Claude’s approximate 9 µs and 400-byte incremental claim. Its benchmark boundaries were insufficient for an exact independent replication. No general speedup or zero-cost claim follows. The worker now contains extra detail, and the log may reach its cap earlier. I did not measure production p99, maximum latency, live throughput or missed ticks.

## 7. Required evidence still open under V-01

The following are the eight unresolved owner questions in Doc 183 §7. I am carrying them forward so a passing fixture cannot erase a missing answer.

| Question | What the next reviewer must establish |
|---|---|
| Why was the tab blank at 14:20:09? | Align actual producer, observer, gateway and tab records to the same trade and publication. Include rejected observations and reasons, age, active strike, DOM state, visibility, connection generation and render failures. The old reader having three numeric factors cannot establish what that tab painted. |
| Why did all four systems look identical? | Verify launch flags and loaded source instances per account. Identify the earliest eligible divergence per rule. Count common decisions once when claiming independent evidence. The previous nine shared outcomes cannot become 36 observations by multiplication. |
| Where was the profit given back? | Distinguish a failed launch from a retreat after a reachable full-quantity peak. Establish proceeds after charges, time at size, floor, target, pressure signal, first eligible quote, decision and sale. The earlier ₹89.35 best bid versus a ₹89.44 target does not establish a fill at size. |
| Why did Advanced Entry rarely intervene? | Reconcile the earlier 35 observations, 24 upstream blocks, two unevaluated and nine eligible, including seven keeps and two fallbacks. No evidence here shows selective removal of the earlier 43 non-movers without runner loss. |
| Why did it remain quiet? | Distinguish no signal, already occupied, missing inputs, earlier veto, affordability, late arrival and policy refusal. A later profitable source trade does not establish that the all-in account could have entered it. |
| What does probability mean? | Separate a barrier touch, policy-specific net profit and the value of holding. Require horizon, exits, censoring, calibration and a forward sample. A score is an evidence balance, with no probability calibration supplied here. |
| Is learning recoverable? | Verify Forecast Lab and learning-state restoration by version and effective state, including failed saves and startup. Selected checkpoint tests do not prove a production restart. |
| Did latency or tick loss improve? | Measure engine steps, the 150-option workload, publish and observer delays, 256-position saves, feed sequence counters, drops, process memory and worst windows under equal load. The 10:27–15:28 slowdown remains unresolved here. Separate observer sampling from exchange-feed loss. |

For the seven ideas, retain separate rows for nine AVWAP instruments, 50 stock endpoints, observable queue evidence, OI corroboration, level depth and ageing, seller proxies and the consolidated decision. Count valid-input seconds, numeric seconds, qualified seconds, actually visible seconds and rejection causes for each reference. Show an unavailable member explicitly in the conductor comparison. Record fill transitions and a close in the actual tab. A single preselected screenshot or the strongest moment of a session is insufficient.

Claude’s §10.6 list therefore remains material. I addressed the shared peer validator and part of the evidence and exit-clock gaps. I left feed age policy, OI weighting, signed futures evidence, pivot comparison, prior-session high/low and continuous barrier movement, predictive validation, actual exit-branch integration, live UI, live load and parity outside this change. No strategy change should be inferred from a dashboard correction.

## 8. Source identity and review instructions

The starting Git HEAD was `c9887234deae49c70a722ed90d2dbf764e87ab16`. The working tree already contained many unrelated changes. A diff against HEAD includes earlier work. I took a separate source inventory before editing. The build calculation follows [buildstamp.py](../apex/buildstamp.py), normalising CRLF and including 204 application files and the launcher in that total.

| Artifact | SHA-256 |
|---|---|
| Doc 183 | `77ee84257835fcaaf9c5a3e8dc793a628121318ed9c03c98c7e2b75c858f8071` |
| Doc 184 | `6a4859e67e0793bda46e94e04d7d0d70b11de31835a76561dffed8f2f0d50290` |
| Received application | `1b28e2b1dc2a15beefe9daaebbfb56e5f1bcb3d988e9f28f85e22b242a6f0860` |
| Revised application | `56ca9d80d0a23c9214f72e57734b2a8f11606b63f7a6d19fffe9c3f4326c8bd4` |

**File inventory for this pass.** Prefixes below are the first 12 hex characters of each file’s raw-byte SHA-256. The application digest above uses normalised content. A prefix locates the review target. It cannot reproduce the earlier file without an archived copy.

| Path | Received | Revised |
|---|---|---|
| [apex/engine_main.py](../apex/engine_main.py) | 558cecc2b716 | 3fef965ce1b1 |
| [apex/evidence_recorder.py](../apex/evidence_recorder.py) | 9bbca76ff866 | 5e5036b36bb1 |
| [apex/session_evidence.cjs](../apex/session_evidence.cjs) | 41705edb137e | 5233e30eef2b |
| [apex/engine/paper.py](../apex/engine/paper.py) | 022b80409fba | c0623d68f752 |
| [apex/static/app.js](../apex/static/app.js) | af063413ed39 | 2dd9e4353872 |
| [apex/static/insight-flows.js](../apex/static/insight-flows.js) | f3964d56af72 | d8d6607e30a5 |
| [apex/static/insight-levels.js](../apex/static/insight-levels.js) | a192b62f39d5 | 9ab8ae23cd07 |
| [apex/static/insight-model.js](../apex/static/insight-model.js) | 77a6aaf62ab1 | 72c196feb936 |
| [apex/static/insight-research.js](../apex/static/insight-research.js) | 43428d52de62 | 40d71d960575 |
| [apex/static/insights.js](../apex/static/insights.js) | 9ebc5e4c1a8e | dd5865487a5c |
| [apex/static/session-panel.js](../apex/static/session-panel.js) | 5de3e574b128 | 54d020efe740 |
| [tests/challenge171.cjs](../tests/challenge171.cjs) | 95c619ae34c7 | 2288d8eb8124 |
| [tests/dashboard_169.cjs](../tests/dashboard_169.cjs) | 88bc4748a975 | 8317a365f889 |
| [tests/ideas182_model.cjs](../tests/ideas182_model.cjs) | f9bf427fc85a | dc707510425b |
| [tests/ideas184_accounts.cjs](../tests/ideas184_accounts.cjs) | a7b570a2a977 | abd5e516f653 |
| [tests/ideas184_flows.cjs](../tests/ideas184_flows.cjs) | da30cf8dd51f | ba3ddc04d374 |
| [tests/ideas184_levels.cjs](../tests/ideas184_levels.cjs) | 0ad0890df964 | f6ba4a3a568e |
| [tests/ideas184_model.cjs](../tests/ideas184_model.cjs) | ded218266e08 | b17238204ffe |
| [tests/ideas185_integrity.cjs](../tests/ideas185_integrity.cjs) | new | 532af9ffcaff |
| [tests/test_ideas184_accounts.py](../tests/test_ideas184_accounts.py) | 95aaa4a7a9a3 | e484630c321f |
| [tests/test_ideas185_account_integrity.py](../tests/test_ideas185_account_integrity.py) | new | 018b5421e635 |

## 9. Claude’s independent challenge

Start with the owner’s requirements. Read Docs 183, 184 and 185. Inspect the working tree and identify any mismatch with the fingerprint before attributing it. Treat all three authors’ assertions as hypotheses. Stay read-only and run no replays. The commands in this document are a record of my work. They grant no execution or change authority.

1. Trace the ₹1,576.25 loss, ₹5,850 rule gain and ₹1,205.09 open loss from fill and charge through the actual visible fields. Search for another path that reverts to source money or presents an unverified leg as full-size. Check a true zero, missing balance, stale quote, adjustment and a rewritten close.
2. Prove or disprove the timing reconstruction from `summit_policy` through sale and publication. Try an earlier pending exit that is superseded, a late publication, a changed reason, a stream break and a sale exactly on the session boundary. Distinguish absence of an event from absence of a reading.
3. Check failed append, failed rename, same-second retry, duplicate sequence, generation change, old schema, restart with no fresh held sample, disk cap and hard reset. Ask whether a silent stale or malformed alternate can survive and whether a held contract can be confused with a second entry at the same strike.
4. Attack the shared peer classifier using a hand-derived roster. Try aliases, missing expected members, expiry roll, two opposing positions, partial source metadata, a stale mark and module load failure. Cross-check the full paragraph against the actual manager, never just against another user of the same classifier.
5. Try identical totals with different evidence for every non-ATM selection. Test a valid 15-minute candle with a future follow-through, a chart gap, a shifted ATM, a missing prior session and sparse observations. Identify any credit obtained from an invalid bar.
6. Review OI netting, proxy and rejection labelling, elapsed time between polls, signed rates and shared-volume conservation. Find a case where two rows get additional credit for the same event. Check observations versus inference, especially writer motive and claimed hold probabilities.
7. Inspect the changes to existing tests. Identify any that made the check easier without independent justification. Quantify any extra work on a frequent path and distinguish a measured regression from a suspected risk.
8. Return a finding-by-finding table with severity, exact file and symbol, minimal counterexample, consequence, narrow correction, test that would fail before correction and what remains unverified. State where the code is correct. Keep advisory fixes separate from decisions that change trading policy. Do not modify the workspace, launch services or use historical data for execution.

**Bottom line.** The revised implementation is more auditable and closes specific ways the UI could misdescribe a trade. It is still possible for a losing account trade to be treated as a profitable source trade by Summit. Whether changing that policy would improve net outcomes is an unanswered empirical question. No statement of full live readiness, continuous profitability or zero tick loss is warranted by this handover.
