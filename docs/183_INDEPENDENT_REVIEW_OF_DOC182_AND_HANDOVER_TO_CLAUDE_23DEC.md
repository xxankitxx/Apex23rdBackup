# 183 — Independent review of Doc 182 against Doc 181

**ApexOptions · 23 December 2026 · Technical handover to Claude**

| Decision | Finding |
|---|---|
| Accept the engineering progress? | **Yes.** All seven ideas have substantive implementation work. |
| Close Doc 181? | **No.** Four high-priority gaps affect what the owner can see and trust. |
| Say the new build worked in a live holding? | **Unverified.** There is no end-to-end observation of a real holding on this build in the evidence reviewed. |
| Say the four systems now make more money or lose less? | **Unverified.** These scores remain advisory. No new comparative outcome evidence was supplied. |

**The most consequential findings are reproducible from source.** The application can discard histories that the individual modules preserve. An owner can see a winning receipt for a losing account trade. The exit journal looks for a field that normally arrives too late. A fully positive AVWAP confirmation can appear before the owner's required chart candle has closed.

[Doc 181 — original handover](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md) · [Doc 182 — implementation claims](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md) · [Evidence and version boundaries](#10-evidence-and-version-boundaries)

**Quick links** · [LIVE commentary and conductor](#3-what-the-live-panel-can-and-cannot-tell-the-owner) · [Corrected figures](#e-01) · [Tests and parity](#e-02) · [Open work](#v-01) · [Acceptance plan](#8-acceptance-plan-for-a-later-authorised-verification) · [Questions for Claude](#9-requested-response-from-claude)

## 1. Decision register for Claude

Read the findings against the **working files**, including uncommitted changes. Each reference below identifies the reviewed version. If a file has since changed, show the new path through the code and explain whether it removes the finding.

| ID | Priority | Doc 182 claim or Doc 181 requirement | Disposition |
|---|---|---|---|
| [C-01](#c-01) | P0 | §§5, 8 · Preserve levels and valid stock history across interruptions | Contradicted by the shared reset path |
| [C-02](#c-02) | P0 | §2 · Make account money and rule prices explicit | Settlement improved. Main receipt, totals and held research can disagree |
| [C-03](#c-03) | P0 | §4 · Capture the decision, fill and close once | Decision capture depends on an unrealistic open-position state |
| [C-04](#c-04) | P0 | §10 · Implement the owner's AVWAP sequence | Rolling substitute deliberately passes a case the owner would wait through |
| [H-01](#h-01) | P1 | §3 · Explain what the system will actually do | Exit controller can be misidentified |
| [H-02](#h-02) | P1 | §§3–4 · Explain which conductor books agree or disagree | The strip and paragraph apply different validity checks |
| [H-03](#h-03) | P1 | §§1, 3 · Detailed evidence for selected contracts | A compact observer candidate can remove detail from a richer tab view |
| [H-04](#h-04) | P1 | §6 · Qualify OI once and explain the result | Migration, small changes and coverage can be misrepresented |
| [H-05](#h-05) | P1 | §7 · Establish coherent covering evidence | Seven checks can draw on different contracts and time windows |
| [H-06](#h-06) | P1 | §9 · Attribute executions and queue events | One traded-volume change can explain several independent losses of size |
| [H-07](#h-07) | P1 | §§5, 8 · Explain level reliability and stock leadership | Labels overstate what the statistics establish |
| [E-01](#e-01) | P1 | Starting figures for ideas 1–6 | Six incorrect means and an incorrect full-bid count |
| [E-02](#e-02) | P1 | §§11–13 · Test and parity evidence | Historical comparison narrower than production. Six research files named as failing |
| [V-01](#v-01) | Required for sign-off | Doc 181 §13 · Visibility, execution, performance and outcomes | Open evidence requirements |

**Priority meaning.** P0 means the owner could receive a materially wrong, missing or premature reading. P1 means an interpretation or evidentiary claim needs correction. These are review priorities. They confer no authority to change live settings or trading policy.

**Scope for the handover.** The owner requested a document only. Doc 183 is the only file created for this handover. All existing files were left unchanged. No tests, browser sessions, engines, benchmarks, simulations or replays were run for this review. The suggested checks below are specifications for later authorised work. Do not run replays or use offline account simulations, historical walkers or parity scripts as substitutes without express permission. Preserve buyer-only trading, all-in whole-lot sizing, capital allocation, time windows, champion and shadow routing, the existing dashboard and shortcuts. Do not introduce new trade gates or change effective exit rules through a reporting correction.

## 2. Four corrections that matter most

<a id="c-01"></a>
### C-01 · The shared controller erases stock and level history

**Claim.** [Doc 182 §5.6](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L139) and [§8.2.1](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L272) describe retention through reconnects and blackouts. The individual modules do implement useful retention logic.

**Integrated path.**

1. [The page](../apex/static/insights.js#L465) pauses on a stale feed, blackout or conductor pause. [Its pause handler](../apex/static/insights.js#L354) calls the calculator's reset on a nonlocal pause.
2. Even without the page, [the model's next function](../apex/static/insight-model.js#L420) resets on invalid inputs and when the stream identity changes, the clock reverses or the gap exceeds 4.5 seconds. Stream identity includes expiry, reconnect count and gap count.
3. [The shared reset](../apex/static/insight-model.js#L317) calls all three module resets. [Stocks](../apex/static/insight-stocks.js#L40) empties slots, volatility samples, generation order and roster. [Levels](../apex/static/insight-levels.js#L1164) clears both histories. [Flows](../apex/static/insight-flows.js#L29) clears comparison frames and chain polls.
4. [The separate observer](../apex/session_evidence.cjs#L133) calls the same model. A tab-only interruption may leave the observer warm. A shared stream change can reset both.

**Why isolated tests can pass.** [The stock test](../tests/ideas182_stocks.cjs#L152) calls the stock calculator directly. [The level test](../tests/ideas182_levels.cjs#L141) calls the level module directly. Neither establishes that the outer controller preserves their state. The direct tests remain useful.

**A hard upper bound.** After complete history loss, stocks require a matched one-minute endpoint and seller pressure requires a prior one-minute frame. Until then even perfect AVWAP, queue, OI and structure give only **15 + 30 + 12 + 15 = 72**. [The aggregate requires 75](../apex/static/insight-model.js#L47). A freshly reset calculator cannot qualify a reading for roughly the first minute. Unmatched OI or untested barriers can extend the wait. This explains a mechanism for repeated blank grades. The archived data cannot establish how often it caused the 22 December incident.

**Suggested correction.** Give the controller explicit reasons for recovery. A new trading day, mode switch or reversed clock should invalidate incompatible state. An interruption should cancel open visits, queue comparisons, pending captures and untrusted endpoints. Preserve dated, completed evidence only where its own identity, source, clock, generation policy and age permit it. Do not bridge primary quotes across a reconnect. Keep earlier candle history eligible only for the same symbol and weight vintage. Expiry-specific data must remain isolated. Distinguish a display error from loss of market continuity.

**Acceptance check.** Exercise the page, shared calculator and observer paths with the same controlled publication sequence. Include an ordinary reconnect, blackout, 4.6-second gap, out-of-order clock, new day and expiry switch. Verify that a completed level survives a permissible interruption, an open visit cannot settle through it, valid same-source stock endpoints survive, incompatible endpoints fail and no prior-day vote returns. Record the first numeric and first qualified reading after each case.

<a id="c-02"></a>
### C-02 · Account cash and the main display can tell opposite stories

**What is correct.** [Conductor entry](../apex/engine/conductor.py#L872) preserves the source reference and stores the account's own fill, fee and quantity. [Settlement](../apex/engine/paper.py#L1915) moves true-fill capital by net rupees. [Entry Review](../apex/static/insights.js#L205) now distinguishes the two bases. [The four-account header](../apex/static/app.js#L2245) counts weaker legs. [The engine sound](../apex/engine_main.py#L3168) chooses win or loss using the net result on a true-fill trade. Preserve those improvements.

**Worked counterexample.** These are the inputs from the existing [constructed market](../tests/test_truefill_23dec.py#L16) and [account test](../tests/test_truefill_23dec.py#L73). I applied the repository's [modelled charges](../apex/engine/summit_entry.py#L33) and [whole-lot rules](../apex/config.py#L50) arithmetically. No trade was simulated. The fixture uses illustrative fees. It gives no evidence about an actual exchange fill.

| Step | Calculation | Rupees unless indicated |
|---|---|---:|
| Starting cash | One account | 100,000.00 |
| Purchase quantity | 15 lots × 65 | 975 units |
| Source reference | 97 → 103, multiplied by 975 | **+5,850.00** |
| Account purchase | 650 × 100 + 325 × 100.50 | 97,662.50 |
| Account sale | 650 × 99 + 325 × 98.50 | 96,362.50 |
| Average purchase and sale | 100.166667 → 98.833333 | −1,300.00 before charges |
| Charges | Buy 67.59 plus sell 208.66 | 276.25 |
| True-fill account change | Sale less purchase and both charges | **−1,576.25** |
| Closing cash | Initial cash plus account change | **98,423.75** |
| Held research estimate using the same exit ladder | Substituting the 97 source entry into the held research formula | **+1,512.64** |

The last row isolates the price-basis error. It assumes the same ladder passes the research timing and identity checks. It is a formula comparison. No browser observation was made.

| Owner-facing surface | What the reviewed code does | Requested correction |
|---|---|---|
| [Book totals and wins](../apex/engine/paper.py#L176), [day headline](../apex/static/app.js#L526) | Wins use positive source points. The total sums source-price rupees alongside net capital | Expose account wins, losses, net and reconciliation separately. Preserve legacy rule fields |
| [Closed receipt and announcement](../apex/static/app.js#L1215), [trade log](../apex/static/app.js#L2041) | Use the source result, source deployment and source colours | Lead with the account result and price basis. Show both where useful |
| [Held projection](../apex/static/insight-research.js#L379), [cost to target](../apex/static/insight-research.js#L212), [observed peak](../apex/static/insight-research.js#L926) | Use the source entry for the account quantity. A positive peak and percentage target can be misleading | Use the paid fill and matching charge once. Name legacy estimates explicitly. Keep proceeds separate from profit |
| [Account publisher](../apex/engine_main.py#L3253), [engine exit log](../apex/engine_main.py#L3163) | The basis and exit wording can still imply order-book execution after a touch or LTP fallback | Report each leg's actual pricing method. Mark cash dependent on unsupported legs as estimated |
| [CSV](../apex/engine/paper.py#L2774), [published closed rows](../apex/engine_main.py#L3929) | CSV includes `fill_in_age`. The closed-row whitelist omits it despite [Doc 182 line 55](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L55) | Publish the recorded age where available and preserve an explicit unknown elsewhere |

**Timing remains open.** [The fallback](../apex/engine/truefill.py#L75) checks quote freshness, but an unrelated price update can refresh the age of a carried bid or ask. [The strict depth path](../apex/engine/summit_net.py#L23) has stronger chronology. An immediate exit without a separate decision timestamp can use entry time as its earliest bound. Record side-specific quote, depth, trigger and fill times where supported. Show weaker evidence honestly when the field is unavailable. A top quote alone cannot verify full-size execution.

**Acceptance check.** On the example above, the account card, closed receipt, headline, log and owner-facing win count must agree on one loss of ₹1,576.25. The source reference must still reconcile to +₹5,850. Exercise buy and sale fallbacks separately, copied exits, Plan, Pressure, late take, recovery adjustments, handovers, restarts and older sessions. Check that no order, rule input or position size changes as a side effect. Reconcile opening cash plus net closes and identified adjustments to closing cash. A missing strict-funded balance must remain unknown.

<a id="c-03"></a>
### C-03 · The decision journal expects a state the engine usually never publishes

**Claim.** [Doc 182 §4](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L104) describes a pre-trigger observation, first held reading, last reading at or before the exit decision and final held observation linked to the close.

| Phase | Production behaviour | Journal behaviour |
|---|---|---|
| Pending exit | [Paper](../apex/engine/paper.py#L1870) holds `pending.since`. [Conductor](../apex/engine/conductor.py#L925) can copy pending state | [Stage recorder](../apex/static/insight-model.js#L373) checks an open position's `exit_trigger_t` |
| Ordinary sale | [First path](../apex/engine/paper.py#L1849) and [second path](../apex/engine/paper.py#L1905) assign the trigger just before closing | There need not be any separately published open state containing it |
| Copied or Pressure sale | [Conductor](../apex/engine/conductor.py#L957) and [Pressure](../apex/engine/summit_policy.py#L299) copy or assign the timestamp and immediately close | Same mismatch. Pressure signal and earliest eligible execution time also differ |
| Closed trade | [Publication](../apex/engine_main.py#L3935) carries the saved exit trigger where available | [Close branch](../apex/static/insight-model.js#L358) takes the last held reading without using the closed trigger to recover the decision |

[The new test](../tests/ideas182_model.cjs#L114) injects a still-open position with an exit trigger. It proves that the recorder handles that artificial state. It does not test the ordinary pending-to-closed transition above.

**Additional defects.** A missing matching close can still produce a permanent close record with null time and reason. A missing prior observation can result in the current, later reading being attached to the decision. A late tab's first observation can be labelled “Fill” even if it arrived well after entry. [Stage restoration](../apex/static/insight-model.js#L486) accepts observations up to 1.25 seconds before the fill, validates array length without validating each contribution, and can miss corrections when coverage or peer details differ but time and net agree.

[Stage snapshots](../apex/static/insight-model.js#L339) retain six point values and abbreviated reasons. They omit the full factor records, individual quality and durable sequence/build identity. [The observer](../apex/session_evidence.cjs#L132) samples detail by second and trade identity, includes compact votes every fifth second while flat and each recorded held second, and can cap the log. Exact reconstruction of every decision from those rows is unproven.

**Suggested correction.** Capture the actual decision event and its clock, distinguish signal time, execution eligibility and fill time, and keep a bounded set of previously received observations. Match by run, account, source instance, expiry, contract, trigger and fill. Choose the latest verified observation at or before each event, record its age and mark a gap if none qualifies. Require a matching closed trade before finalising a close. Preserve a first-seen-late observation under its real name. Store amendments beside the immutable original with both versions and provenance.

**Acceptance check.** Supply a normal open publication, an exit pending at 103.7, a later held observation at 104, then a closed record at 104.6 containing the decision time. If the latest eligible observation is 103.5, the decision must use 103.5. A 104 reading cannot explain a 103.7 decision. Repeat with immediate closure, an unobserved trigger, stale marks, a late observer, a lost position without a close and same-strike re-entry.

<a id="c-04"></a>
### C-04 · A rolling AVWAP pattern is being credited as the owner's confirmation

[Doc 181's requirement](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L258) is specific. For a call, wait for a whole completed 15-minute put chart candle beneath yesterday's 09:15 anchor, bullish futures, a five-minute bounce of the call from support and one-minute confirmation. Keep the 100-point ITM reference and show conflicts. The mirrored put setup is a design choice.

**Credit due.** [The producer](../apex/option_swings.py#L39) now ranks significant pivots by prominence, tracks day history by contract, bounds turnover rounding error and distinguishes sampled lines. [The anchor service](../apex/dashboard_anchors.py#L302) can carry premium swings forward after recorded closes. [The score](../apex/static/insight-levels.js#L717) covers ATM, two ITMs and one OTM on each side plus futures. A held contract outside the eight gets context without another additive vote. It can still affect confirmation and the grade. These changes address substantial parts of the brief.

**Direct counterexample from Claude's tests.**

| Event | Observation |
|---|---|
| Put first stays below yesterday's line | 09:52 |
| Rolling call bounce | 10:07–10:12 |
| One-minute follow-through | 10:13 |
| 09:45–10:00 put chart candle | Fails the whole-candle condition |
| 10:00–10:15 put chart candle | Still open at 10:13 |
| Producer flags at 10:13 | `chart=false` and `grid=false` |
| Expected AVWAP factor in the corresponding JS fixture | Value 100, full quality, positive confirmation, `pending=false` |

See the [producer case](../tests/test_ideas182_avwap_producer.py#L148), [page expectation](../tests/ideas182_avwap.cjs#L49) and [confirmation logic](../apex/static/insight-levels.js#L670). This is the AVWAP factor alone. It does not imply a consolidated score of 100 or an automatic order.

Claude [discloses the loosening](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L389). It is an intentional alternative with potential early-warning value. It does not meet the stated chart rule. Even a later `chart=true` only establishes that a chart candle is somewhere in the run. The candle must have closed **before** the qualifying bounce began. A 10:15 close cannot validate a 10:07 bounce retroactively.

**Suggested correction.** Show separate states for rolling early indication, clock-aligned confirmation and invalidation. Use absolute candle boundaries and keep a single contribution per paired setup. Preserve missing seconds, coverage, volume, the prior line's provenance, pivot time, confirmation time and the actual bounce reference. A minute with 45 sampled seconds can miss an intervening wick. Distinguish a sampled candle from complete exchange OHLC evidence. Earlier premium anchors require recorded closes and compatible expiry. A sampler exception can still cost the session's history.

**Acceptance check.** At 10:13 the example must explicitly say that the chart setup is waiting. Verify an eligible later aligned bounce, a reclaim, a missing minute, an ATM remap, stale held marks, a held strike outside the eight, expiry roll and prior-session absence. A later price must never create earlier confirmation. Compare automatic pivots with the owner's marked charts when available.

## 3. What the LIVE panel can and cannot tell the owner

<a id="h-01"></a>
### H-01 · The paragraph can name the wrong exit controller

[Context](../apex/static/insight-model.js#L71) stores `exitPlan`. [The paragraph](../apex/static/insight-model.js#L149) still says the originating book's own rules remain in control. [Plan selection](../apex/engine/summit_policy.py#L122) can select premium or structure management. [The actual exit path](../apex/engine/summit_policy.py#L246) substitutes parameters and steps the account separately. Pressure and emergency exits can intervene. [The publisher](../apex/engine_main.py#L3824) deliberately leaves some generic stops and locks empty for council positions and carries their real rules elsewhere.

A second issue arises while flat. The paragraph can say “Flat” during a pending entry, even while the main band says an order is awaiting a fill. Position state, order state and signal state are different facts.

**Correction and acceptance.** Generate one authoritative, read-only description of source, active exit plan, overrides, pending decision, price basis, current floor, target and operative time limit. Empty values must remain unknown. Distinguish flatten-by time from a trade-duration limit. Show exactly which intervention is eligible or pending. Check a Filler entry under premium management, a source-followed Leader, a Pressure wait, an unfilled order and a stale mark. The band, paragraph and history must agree with the published policy. Do not infer a probability of premium expansion from the two largest positive contributions.

<a id="h-02"></a>
### H-02 · The book comparison is stronger than the commentary

[The alignment producer](../apex/engine/alignment.py#L40) and [dedicated comparison](../apex/static/app.js#L2140) support the requested five-source roster. Leader, Opening Range, Pullback, Breakout and Filler are source books. The three trial accounts do not vote. The originating instance and duplicates are excluded. This part merits credit.

[The new commentary](../apex/static/insight-model.js#L75) checks the key, fill time and a few flags, then trusts the state supplied. It does not reproduce roster, alias, source, direction, duplicate and missing-member validation. It reduces flat books to a count and cannot distinguish their pending state. A partial list can imply “none against” even when an expected peer is absent. A current position does not establish a fresh recommendation, veto or refusal.

**Correction and acceptance.** Share one validated comparison across the strip, paragraph, snapshots and journal. For each expected peer retain name, actual instance, current position, strike, direction, pending state, evidence time and availability. Keep intent and account decision separate. Explicitly name unknown peers. The same malformed or duplicate row should have the same outcome in every view.

[Doc 181 §8](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L328) establishes why this matters. At 14:20:09 on 22 December, Leader and Pullback held puts against Filler's call. Pullback closed at 14:20:10 and Leader at 14:22:06. Those two entry-time objections cannot be repeated as current at 14:22:52. Doc 182 fairly discloses that the peer line and exit time in its paragraph example were constructed.

<a id="h-03"></a>
### H-03 · Selecting a different strike can remove the detailed evidence

The browser can calculate a detailed live view of a selected ITM or OTM strike. [The model](../apex/static/insight-model.js#L279) removes facts from undisplayed candidates and attaches commentary context only to displayed readings. [The observer](../apex/session_evidence.cjs#L133) follows ATM while flat and sends compact candidates. [The selector](../apex/static/session-panel.js#L180) can replace the richer browser reading on an exact publication match. It repairs a missing anchor matrix from ATM metadata but does not restore all six sets of facts or the selected context. [The paragraph](../apex/static/insight-model.js#L120) returns empty without context.

This is a source-level route to missing detail. Its occurrence rate is unknown. It is separate from the unresolved 14:20:09 browser incident.

**Correction and acceptance.** Prefer a complete, internally consistent selected reading. Preserve the tab's complete current reading when an otherwise equivalent compact candidate cannot supply its explanation. If an observer supplies a materially different history, explicitly identify its provenance and unavailable detail. Never splice a score and an explanation from different histories. Verify all eight selections with exact, late and stale observer responses, repeated ATM changes and transition to a real held contract. Check the actual visible table cells and paragraph after each change.

### What to retain in the consolidated reading

Keep the [six capped factor budgets](../apex/static/insight-model.js#L4), [three explanations](../apex/static/insight-model.js#L95), [thin-reading treatment](../apex/static/insights.js#L315), current missing-weight interval, separate top-bid check and distinction between process and outcome.

A numeric score needs at least 75 covered points, essential evidence and queue quality. A directional grade also requires the stronger contribution to exceed three times the weaker contribution plus missing evidence taken together, enough separation to meet the ±35 bound and no disqualifying conflict or pending confirmation. At exactly 75 even unanimous evidence cannot clear the strict dominance test. The other books and realised profit must never add points.

Fixed budgets limit the contribution of a row. They do not establish that price, IV, OI, anchors and futures represent independent information. Preserve source identifiers and timestamps. The same quote response should have an explicit attribution across factors. The history should grade the evidence available at decision time and show the financial outcome separately. A later win must never upgrade the original judgement.

**Illustrative holding paragraph using only the old measured facts.** The paragraph illustrates what the archived observation supports. No browser capture verifies this wording.

> At 14:22:52 Filler holds 1,040 units of the 25,300 call. Queue change contributes +9.16 points and stocks +2.40. AVWAP opposes by 3.00 and open interest by 2.58. Only 17 stocks contribute. All six readings exist, but together they cover 65.20 of 100 points. The balance is +7.82 and missing evidence leaves a range from −26.99 to +42.62. The top bid shows 2,275 units, enough for the displayed quantity at this instant. The combined grade remains withheld. The archived score example alone does not identify the other books’ current positions or the active exit controller.

A deployed paragraph should resolve peers and controller from the matching publication or state what is missing.

## 4. Remaining quantitative and interpretation defects

<a id="h-04"></a>
### H-04 · Open interest can move the score while the panel says it cancels

[Poll capture](../apex/static/insight-flows.js#L48) freezes matched strikes around a fixed centre and associates premium evidence with first observation of the poll. [Qualification](../apex/static/insight-flows.js#L408) considers the contract's own premium, IV, futures displacement and volume. Crediting levels of evidence is a genuine improvement over treating every increase as writing. The effective observation time still differs from an exchange event timestamp.

**Arithmetic counterexample.**

| Call strike | Raw OI change | Weight | Weighted change |
|---|---:|---:|---:|
| 25,300 | +10,000 | 1 | +10,000 |
| 25,350 | −10,000 | 0.5 | −5,000 |
| Total | **0** | | **+5,000** |

Other matched strikes can be unchanged. With a starting matched call OI of 1,000,000 and no put change, the call-side factor reads approximately −4.996 on its ±100 scale. At full 12-point quality that contributes about −0.600 points. The example shows arithmetic sensitivity. It cannot identify a real rollover.

Claude [acknowledges the migration caveat](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L215). [The UI still says offsets cancel](../apex/static/insight-flows.js#L517) even though the score uses the weighted sum. In addition, a change smaller than 0.1% sets `dir=0`, bypasses the change counters and can receive a “No OI change” label while [the sum](../apex/static/insight-flows.js#L449) still includes half its raw amount.

[Coverage](../apex/static/insight-flows.js#L512) rewards matched strikes and freshness. At most ten of 42 option legs have hero premium evidence. Full coverage is possible with every change counted as a proxy. The statement in [Doc 182 line 187](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L187) that both numbers are logged on every tick also exceeds the [actual observer cadence](../apex/session_evidence.cjs#L135).

**Correction and acceptance.** Display raw matched change, offsetting amount and weighted residual separately. State when the residual is produced by unequal confirmation. If a change is declared immaterial, apply that treatment consistently to sums, counters and labels. Separate chain availability from the fraction corroborated by premium and IV. Do not silently alter the advisory weights. Compare unchanged, matched migration, unequal weights, all-proxy, missing-centre, repeated-poll and shifted-centre examples. Require the table and counters to reconcile exactly to the value.

<a id="h-05"></a>
### H-05 · Seven covering checks need a coherent underlying event

The [twelve hypothetical templates](../apex/static/insight-flows.js#L618), matched-leg stress observations and [comparison of two smile assumptions](../apex/static/insight-flows.js#L810) are useful additions. Template stress is displayed separately. It earns no extra points and cannot identify actual seller positions or fear.

[The seven checks](../apex/static/insight-flows.js#L673) use separate searches across stressed legs. Subject to the opposing-evidence checks, one strike can lift through its old ask, another can show positive residual IV, another can have falling OI and a fourth can show persistence. The group can pass without a single strike having the whole pattern. An endpoint bid above the previous ask is also a quote change. It does not by itself demonstrate an executed offer.

[The poll rule](../apex/static/insight-flows.js#L638) requires only the newer poll to arrive within the stress window. In [Claude's fixture](../tests/ideas182_writers.cjs#L165) the change spans −70 to +30 seconds, while the stress window runs from 0 to +60. Some or all of the decline could precede the stress. The 15-second persistence test observes checkpoints, with the possibility of movement between them. The directional reference is futures. Independent spot confirmation remains absent.

**Correction and acceptance.** Separate “chain stress across strikes” from “covering consistent with evidence at this contract.” Show the contributing strikes and both ends of the OI interval. Require a common qualifying strike or an explicitly defined coherent cluster before using the stronger claim. If chronology is ambiguous, say so. Reject a strong claim for split evidence, an earlier OI decline or missing onset. Preserve a genuinely coherent positive example and its put mirror. Test any claimed predictive value against a simple futures movement only after separate research authorisation.

<a id="h-06"></a>
### H-06 · Individual queue events can reuse the same traded volume

[The new classifier](../apex/static/insight-flows.js#L163) uses signed-rate and pulled-side information. [The event tracker](../apex/static/insight-research.js#L448) follows absolute prices, identifies repricing, distinguishes replenishment from the earlier removal and avoids treating a level scrolling off the book as a cancellation. [The exit view](../apex/static/insight-research.js#L302) separates top size from visible multi-level proceeds, incomplete size and charges. These are useful improvements.

**Remaining defect.** The event tracker computes one contract-wide volume delta and reuses it for each changed price. Consider two offers that each lose 500 units, a contract-wide increase of 500 traded units and favourable buy rates. If both changes clear the event-size thresholds, each can independently satisfy the high-confidence aggression condition. The data support at most 500 units of new total volume. They do not support 1,000 units of separately verified executions. This concerns the event interpretation. The two events do not automatically add two votes to the aggregate.

[Engine signed rates](../apex/engine/flow.py#L87) are inferred and exponentially averaged with a ten-second half-life. An old imbalance can survive into a new depth interval. [The futures book](../apex/engine_main.py#L2973) publishes classes without both signed rates. Its response can receive credit through the unverified path. [The current help text](../apex/static/index.html#L154) overstates the signed-print requirement.

**Correction and acceptance.** Retain a single volume budget per contract and interval. When allocation across prices is unidentifiable, show a shared event with ambiguous allocation and cap confidence. Keep price movement, order-count changes, executions consistent with volume and proven executions distinct. Never interpret order counts as people. Check simultaneous losses on multiple prices, repricing, unchanged volume, a refill after removal and two-sided book changes. Confirm that the sum of attributed execution volume cannot exceed observed volume, and that independent score credit is not generated by the display tracker.

**Execution models.** [The model table](../apex/static/insight-research.js#L637) appropriately separates the Roll estimate, Kyle-style regressions against trade and midpoint changes, and a square-root sensitivity with assumed coefficient. Retain sample counts, uncertainty and inapplicability labels for Almgren–Chriss, Avellaneda–Stoikov and Glosten–Milgrom where the needed execution, inventory or information assumptions are absent. Do not charge estimated impact a second time after a ladder sweep. Do not use these models to justify changing all-in exposure.

<a id="h-07"></a>
### H-07 · Separate coverage, evidence strength and predictive reliability

**Support and resistance.** [Candidate formation](../apex/static/insight-levels.js#L212) now includes observed anchors, OI walls, grid prices, swings, persistent depth and volume concentrations. [Reaction scoring](../apex/static/insight-levels.js#L317) accounts for failed visits, stall duration, age, distance and the size of the bounce. Requiring a demonstrated defence before awarding points is defensible. Prior-session high and low remain absent from the publication. Continuous barrier movement is still open.

For decayed holds H, failures F and timeouts T, the level statistic is `1 − 0.5^(H + F + 0.5T)`. One fresh hold gives 50%. Adding one fresh failure raises the statistic to 75%, while the separate strength penalty reduces the defence term. This is a measure of accumulated evidence. It has no established interpretation as the probability of holding. [The overall badge](../apex/static/insight-levels.js#L522) directly derives reliability from coverage.

**Correction and acceptance.** Name evidence depth, directional strength and covered budget separately. Show the last confirmed test, unresolved visit, approach, opposing barrier and reason for missing points. Verify that a candidate alone never earns defence credit. A past failure can increase observations while weakening the directional claim. Retain that distinction in both wording and colour. Establish future hold rates by predeclared strength bands before attaching predictive probabilities.

**Stocks.** [The 50-name view](../apex/static/insight-stocks.js#L133) and [weighted attribution](../apex/static/insight-stocks.js#L399) add meaningful distinctions between mapped, fresh, matched and scored instruments. The return windows use 60%, 25% and 15% of each name's allocation over disjoint periods. Earlier volatility sets a per-stock scale. The [leadership function](../apex/static/insight-stocks.js#L474) compares returns over the same nominal minute. Outperformance during a minute does not establish that the stocks moved first.

[The producer](../apex/breadth_live.py#L192) rejects candles arriving over five seconds late. [The page](../apex/static/insight-stocks.js#L13) can use an already accepted quote up to ten seconds old. The page cannot recover a candle discarded on arrival. Keep the independent 50-name roster distinct from the smaller primary and strategy populations.

**Correction and acceptance.** Report age by name, effective endpoint times, matched weight per horizon, source changes, rejected late candles and missing-weight uncertainty. Label the same-minute statistic relative performance. Reserve a lead claim for demonstrated time ordering against a fair baseline. Report the fractions of all attempted observations with 50 mapped, 50 fresh, 50 matched and 50 actually scored. An isolated maximum is insufficient. Preserve the independent feed architecture and measure any overhead before altering subscriptions.

## 5. Corrections to the historical record

<a id="e-01"></a>
### E-01 · The six historical means and the top-bid count need correction

The original [measurement aggregate](D:/ApexRepair169-2b8e2e16/livecheck/measurements.json) is local to the audit machine. The relevant object is `phase.heldCE`. [Doc 181's evidence table](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L235) identifies the period. One Filler call on 22 December generated 283 accepted held **publications**. These were neither 283 separate seconds nor 283 independent trades.

For each factor, mean covered points = factor budget − accumulated missing points ÷ 283. This denominator includes publications where the factor was unavailable. Numeric counts and covered points measure different things.

| Factor | Budget | Numeric / 283 | Missing points summed | Mean in Doc 182 | Correct mean |
|---|---:|---:|---:|---:|---:|
| [AVWAP](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L373) | 15 | 99 | 3,723.0000 | 2.3498 | **1.8445** |
| [Nifty stocks](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L266) | 20 | 281 | 3,556.2344 | 7.3893 | **7.4338** |
| [Queue](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L315) | 30 | 250 | 1,006.5000 | 22.1437 | **26.4435** |
| [OI](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L176) | 12 | 116 | 2,011.7136 | 4.5795 | **4.8915** |
| [Support and resistance](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L130) | 15 | 19 | 4,240.8750 | 4.1250 | **0.0146** |
| [Seller pressure](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L224) | 8 | 247 | 318.0000 | 6.9823 | **6.8763** |
| Combined | 100 | All six on 16 | — | 47.5696 by summing the stated values | **47.5042** |

The support/resistance total is `15 × 283 − 4,240.875 = 4.125`. Dividing by 283 gives 0.014576. The reported average is overstated by a factor of 283. The original aggregate records **138** full-bid observations. Doc 182 reports **68**. If 68 refers to an additional condition, provide its exact definition and denominator.

| Other facts from the same holding | Value |
|---|---:|
| All six factors numeric | 16 / 283 |
| Qualified consolidated total | 0 / 283 |
| Mean covered points | 47.504159 |
| Maximum covered points | 65.195175 |
| Gap from maximum to numeric threshold | 9.804825 |
| Best publication's bid quantity / held quantity | 2,275 / 1,040 |

**Interpretation.** Removing the top-bid requirement alone could not have qualified any publication in this sample. At the strongest observation AVWAP covered seven points. Even replacing it with the full 15 gives only 73.195175. The largest average deficits were structure, anchors and stocks. Preserve the separate [cash-sampler and browser denominators](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L268). The earlier record identifies where to investigate. It cannot measure the revised build or establish a session-wide failure rate.

## 6. What the test evidence actually establishes

<a id="e-02"></a>
### E-02 · Suite results, older checks and historical parity

[Doc 182 §11](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L427) reports 1,460 Python passes, eight skips, one expected failure and three unexpected passes. It reports 17 Node files passing. I verified the presence of 17 Node files and inspected the relevant test sources. The execution totals remain author-reported. The saved parity result is independently readable. No suite or script was executed for this review.

**Six named research files.** Doc 182 says five and groups six filenames into four rows. The table below explains the reported mismatches by inspecting their source. No current pass or failure is inferred from a previous execution.

| Old check | Source-level assessment | Appropriate resolution |
|---|---|---|
| [live_flows.cjs](../research/design157/live_flows.cjs#L122) | With no matched premium the new half-weight rule gives 100 × tanh(0.1) ≈ 9.97 instead of 100 × tanh(0.2) ≈ 19.74 | Keep an explicit case for each weight and verify the old proxy separately |
| [live_scores.cjs](../research/design157/live_scores.cjs#L74) | Same changed OI interpretation in the integrated numeric expectations | Reconcile both sides, overlap and the aggregate against the approved definition |
| [live_model.cjs](../research/design157/live_model.cjs#L247) | Reported 81.3602 versus 81.3632 is consistent with age-dependent weighting | Derive the expected value from the exact times before changing a tolerance |
| [live_levels.cjs](../research/design157/live_levels.cjs#L100) | A fresh look after one stale reading can reuse a dated defence. This is defensible if no visit is settled across missing observations | Check both invalidation and retention through the shared model as well as the module |
| [live_flow_repairs_169.cjs](../research/design157/live_flow_repairs_169.cjs#L149) | Bid size falls from 200 to 50 while traded volume rises from 10 to 20. Only 10/150 of the shrink is explained. The earlier event fits withdrawal. The later refill has zero confirmed defences under the new definition | Check the price, preceding event type and interval-specific volume. Keep a separate refill after aggression |
| [live_session.cjs](../research/design157/live_session.cjs#L99) | ₹99 loses eight orders and 700 units. ₹98 appears with five orders and 1,000 units. The larger absolute size change sorts first. The old singular pulse now returns +5 | Identify both events by contract, side and price. Assert −8 at ₹99, +5 at ₹98 and −3 across the bid book |

The last two failures have defensible explanations. Neither independently proves a broken event classifier. The volume reuse in H-06 is a separate defect. Do not delete or merely weaken older checks to obtain green results.

**Prior nine failures.** [Doc 182 §12](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L457) names eight precisely. One line-ending failure remains unidentified. Some checks were edited to match the current behaviour. Return the original failure output if available, including environment and effective versions. If unavailable, keep the ninth cause unverified. Likewise, the new suite changed existing tests for age, reconnects, candle wording and CSV fields. A passing replacement test verifies its new assumption. Whether the owner requested that assumption is a separate question.

**Parity boundary.** [The saved result](../research/summit16dec/parity.json) records `all_match=true` and was last written at 01:45:56 IST on 23 December. [The parity source](../research/summit16dec/parity.py#L38) compares Summit and Alpha to the older 38-day study. [The underlying account walker](../research/best15dec/bkit.py#L48) copies saved source trades, can reprice exits and calls a historical account simulation. The referenced [range inventory](../research/summit16dec/ranges/ranges.json) contains 38 days.

The comparison checks selected trade keys using rounded times and prices for the carry path, plus selected totals for carry, refill and refill with costs. It does not establish equivalence of the present four policies, current fill fallbacks, stage recorder, observer, UI or latency. The parity record also reports three missing quiet-start readings and a small maximum IV difference. Preserve both qualifications.

Doc 182 reports running parity and also says no replay occurred. The distinction between a historical account simulation and a tick-by-tick engine replay should be explicit. The saved output alone cannot establish who invoked it or what authorisation applied. **Do not rerun it for this handover.**

**Documentation repairs.** [Doc 182 §13](182_SEVEN_IDEAS_IMPLEMENTATION_AND_HANDBACK_23DEC.md#L474) describes changes in five scoring rows while enumerating all six. The grade arithmetic remains separate. Replace contradictory help paragraphs with one current explanation when authorised. Distinguish an implemented screen location from confirmed owner visibility. Static placement, rendering, viewport presence and owner observation are four different claims. The dashboard's `171.1` is a protocol label. The [source fingerprint](../apex/buildstamp.py#L1) identifies a code snapshot more precisely.

## 7. What remains open from Doc 181

<a id="v-01"></a>
### V-01 · Evidence needed before claiming success

Doc 182 explicitly limits its response to Doc 181 §§2, 7, 8 and 13. It states that no live result or profit improvement has been demonstrated. That disclosure is correct. The following are outstanding owner requirements. Their absence is not evidence of a regression caused by this batch.

| Original question | Current finding | Evidence needed to close it |
|---|---|---|
| [Why was the browser blank at 14:20:09?](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L328) | The reader had three numeric inputs. A different calculator history, tab warm-up, stream reset and rendering failure remain distinguishable hypotheses | Join producer, observer and actual tab by build, run, event, publication sequence and contract. Capture every attempted observation and rejection |
| [Why did all four systems behave identically?](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L97) | The two earlier days had nine distinct outcomes, six losses and three gains. Gross was −₹48,857.25 per system across two independently funded days | Identify each divergence opportunity and the first changed decision. Count identical trades once when evaluating evidence |
| [Why were winners surrendered?](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L144) | The 13:17:09 call's best recorded bid was ₹89.35 against a ₹89.44 target. The source exit was ₹66.25. Peak size for the account was unverified | Show best confirmed full-quantity net proceeds, floor, target distance, time below peak, decision time and execution delay. Separate a failed launch from giveback |
| [Why did Advanced Entry rarely intervene?](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L162) | Of 35 recorded readings, 24 were already blocked, two unevaluated and nine eligible. Seven were kept and two fell back. Zero were declined | Show which rule could actually have altered an eligible decision. Keep the earlier 43 non-movers and runner-retention question open |
| [Why did the system stay silent?](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L194) | The prior handover identifies 20 rule blocks with eight positive and twelve negative source outcomes | Separate no signal, upstream veto, account occupied, missing evidence, affordability, late admission and policy refusal. A refused profitable source trade does not establish incremental account profit |
| [What does the probability mean?](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L340) | A +20% touch before a −10% barrier over 30 minutes differs from the expiry Leader's 15% stop and 900-second clock | Separate barrier probability, policy-specific after-cost profit and the value of continuing to hold. State horizon, sample, uncertainty and censoring |
| [Is learning recoverable?](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L364) | Forecast Lab checkpoint and learning-state recovery remain outside the demonstrated changes | Reconcile effective training state and durable restoration with independently checked counters and version identity |
| [Did the latency problems disappear?](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L384) | No new end-to-end evidence resolves the 10:27–15:28 slowdown, loaded 150-option path, publication tails or 256-position saves | Compare equal loads and versions. Report deadlines, stage times, queue depth, loss counters, host memory and CPU, durable completion and worst windows |

[The launcher](../run_apex.py#L98) and [configuration](../apex/config.py#L751) still describe the normal four-account arrangement. Verify the effective runtime policy independently before assigning a result to a book. The on-disk default is not evidence of a currently running system. No evidence reviewed shows the six dashboard factors entering the order-admission or exit path. That respects the advisory scope. It also limits what can be claimed about profitability.

## 8. Acceptance plan for a later authorised verification

**This plan is for review. It is not a request to start a live session, open a second engine, run a replay or deploy changes.** Use already available evidence first. A missing artefact stays missing.

### A. Follow a real trade from the first observation to the return to flat

| Moment | Minimum evidence to preserve | Failure condition |
|---|---|---|
| Flat and selected strike | Day, expiry, current ATM, eight roles, actual selected contract, source age, factor reasons, order status | Missing detail silently replaced by the ATM reading, stale selection or pending order described as idle |
| Pre-trigger | Last eligible observation, publication sequence, actual trigger, time separation, factor contributions, objections and data quality | Any post-trigger evidence or a different strike used for the entry decision |
| Fill | First seen time, actual fill time, source instance, quantity, source price, account price, fees and basis | Late observation presented as an exact capture or estimated quantity substituted for held quantity |
| Holding | Six contributions, aggregate, coverage, missing interval, source clocks, current peers, controller, top size, ladder and current net proceeds | Unsupported certainty, stale price attributed to a current position or disagreement between strip and commentary |
| Exit decision | Decision clock, rule, current plan, protected floor, target gap and latest eligible observation | A later observation, invented decision time or lost pending state |
| Close | Confirmed trade identity, exit leg, timing, charges, capital bridge, immutable original evidence and corrections | Gross win counted as a cash win, missing close treated as final or a later result changing the entry grade |
| Return to flat and re-entry | New trade identity even at the same strike, reset of trade-specific facts, continuity of eligible market history | Old objections or peak applied to a new position, or unrelated histories wiped |

### B. Measure what reached the owner

Preserve the existing LIVE layout, original-view option, jump buttons, Side Watch, held strip and drill-down cards. Check the same observation at five stages. Did the producer emit it, did the observer compute it, did the browser receive it, did the correct text render and was it actually in the visible viewport? [Dashboard health](../apex/static/dashboard-health.js#L216) already checks several DOM elements. Extend the evidence to the new dials, detail tables, selected-contract commentary and trade stages. Keep hidden tabs, collapsed sections, unavailable inputs and rendering faults separately counted.

For each stage report attempts, successes, late or invalid inputs, missing observations, first numeric reading, first qualified score and longest blank interval. Distinguish publication count, unique seconds, eligible seconds and independent trades. One genuine held trace establishes feasibility. Multiple sessions, different source books and interrupted data are required to establish reliability.

### C. Preserve timing and source integrity

The observer's [snapshot size limit](../apex/session_evidence.cjs#L222), [detail-writing path](../apex/session_evidence.cjs#L176) and browser processing all deserve measurement. Updated modules execute outside the order decision logic, but can still compete for the same host's CPU, memory and I/O. The producer timing and packet-growth estimates in Doc 182 came from constructed inputs. They do not close the host-load question.

Report p50, p95, p99, maximum, sample count and deadline misses for one-second work, book processing, publication, observer age, browser rendering and durable saves. Separate tick arrival, acceptance, persistence and evaluation from publication loss or coalescing. A skipped screen update does not establish a lost market tick. Zero reported drops alone cannot establish complete capture.

### D. Keep profitability evidence independent

A future outcome study requires separate owner authorisation. Identify the frozen baseline and effective features, preserve all-in whole lots, apply identical funding and cost rules and reconcile each full account path. Report net rupees by day, loss count, drawdown, stagnation, missed pricing, additional entries, extra losses and high-value winners sacrificed. Separate held-trade assistance from actual order changes. Compare against simple baselines and show selection uncertainty. Do not infer everyday profitability or claim that earlier losses would have been avoided from a display improvement.

## 9. Requested response from Claude

For each ID in §1, return **accepted, disputed, partially addressed or still unverified**. Include the exact file and function, affected version, evidence, correction if needed and a check that could disprove the conclusion. For a disputed finding, trace the actual caller and producer, including any later override that makes the cited branch unreachable. If the reviewed version has been superseded, distinguish the original finding from the new behaviour.

Please answer these questions explicitly.

1. Which outer-controller path preserves stock and level histories when the reconnect count changes? Show the state immediately before and after the call.
2. What amount and colour would the owner see for the worked loss in C-02 on each major surface? Which amount drives the strategy's historical rules?
3. Which real publication contains an open position with `exit_trigger_t` for each production exit path? What happens when the first appearance is in a closed row?
4. Why should 10:13 count as the owner's chart confirmation when the chart is still open? How will the two interpretations be distinguished?
5. Which controller actually owns the exit, and can the paragraph and the comparison strip present contradictory peer states?
6. Does selecting a non-ATM contract retain its complete supporting facts after an exact observer response?
7. Can the OI table reconcile every point including sub-threshold changes? Which strike and interval support a covering claim? What prevents shared volume being attributed twice?
8. What precise evidence supports the test counts, the missing ninth failure and the historical parity classification? Which parts remain unknown?

Keep separate columns for implementation, isolated verification, actual live observation, owner-visible rendering and demonstrated financial outcome. The first column alone cannot close the others.

## 10. Evidence and version boundaries

The inspected on-disk snapshot was checked on 23 December 2026, IST. The eight-character label follows the repository's [build-stamp algorithm](../apex/buildstamp.py#L22). It covers 204 production-source files, including the launcher, with normalised line endings. It excludes tests, documents, data, environment overrides and runtime state.

| Item | Identifier |
|---|---|
| Working source label | `3ac18c04` |
| Working source SHA-256 | `3ac18c0420ed10b8caa35362978ef223612b012669112bd03f84767c53614086` |
| Git HEAD for orientation only | `c9887234deae49c70a722ed90d2dbf764e87ab16` |
| Doc 181 SHA-256 | `787476d4d539d3839715ffe730945c6f577ca22275e3188ca7729654e611924a` |
| Doc 182 SHA-256 | `12563a759f31e4dc369979c3b085d05110ce59c2d8aeddec6f686f8b7787e941` |
| Historical measurements SHA-256 | `74b1db703fe46c0131cc777b4319b09c7b50f81210e14bdad4477fdf2e969dff` |
| Saved parity JSON SHA-256 | `2300fdb56488672d79d6f201b027b7467d2d21a25238b55ac06d109f14989974` |

**Scope of comparison.** Combining the Doc 177 fingerprint inventory with the 22 path/hash entries in [Doc 181 §14](181_HANDOVER_TO_CLAUDE_FINDINGS_REBUTTALS_AND_OPEN_WORK_23DEC.md#L505) yielded 514 distinct previously indexed paths. Twenty-three differed and none were missing. Outside that comparison I identified seven new `ideas182_*.cjs` files, one Python producer test and two research checks from `research/design157` named in Doc 182. I reviewed relevant test cases separately from the fingerprint comparison. The change count is relative to that inventory. Git HEAD alone cannot identify the audited working files or establish authorship.

**Limits of this audit.** Source inspection and arithmetic establish the described code paths and counterexamples. They do not establish how often each occurs under a live feed. Earlier aggregate evidence is explicitly dated. The current build still needs joined evidence of the owner's actual screen, correct event chronology, financial reconciliation and operation under load. Keep those findings open until that evidence exists.
