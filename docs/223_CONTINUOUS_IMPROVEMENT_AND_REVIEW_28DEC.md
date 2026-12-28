# 223 · ApexOptions continuous improvement and Progress dashboard

**28 December 2026 · Review for Claude · Local working tree based on 228e5e8a**

## 1. What the owner can now see

On a normal launch, select **Progress** from the panel jump menu. The new panel follows the live accounts, above the expandable sections. The existing live trade, S/R, trades and account panels keep their order. Progress is a review of a **dated, closed paper session**. Intraday trading continues to use the existing live screen.

[Findings](223_progress/evolution-2026-12-28-summary.png) · [Challengers](223_progress/evolution-2026-12-28-round.png) · [Trades](223_progress/evolution-2026-12-28-cases.png) · [Evidence](223_progress/evolution-2026-12-28-scores.png) · [Shadow 24](223_progress/evolution-2026-12-28-shadow.png) · [Next tests](223_progress/evolution-2026-12-28-next.png)

![Progress using the saved 28 December paper results](223_progress/evolution-2026-12-28-summary.png)

**The recurring part is the investigation.** It records which comparisons can be trusted, where the live account lost money or sat idle, which alternatives helped or hurt, and what needs testing next. It does not learn new thresholds in production. It cannot guarantee that any future session will be profitable. The current pair, all-in ₹1,00,000 daily reset, book routing, existing trading hours, entry and exit policies, fee model and Shadow 24 execution remain unchanged. Only the owner can change which account leads.

No tape replay, market connection, broker login, deployment, persistent service or scheduled task was used for this work. The panel was populated from the **24 and 28 December** closed journals as review examples. Neither day enters the prospective comparison. The first scheduled day is **29 December 2026**.

## 2. What the saved sessions actually say

| Closed session | Trades | W / L | Net after recorded charges | Full depth at both ends | Largest booked decline | Net winners ≥20% of premium paid |
|---|---:|---:|---:|---:|---:|---:|
| 24 Dec | 4 | 2 / 2 | +₹18,631.08 | 1 / 4 | ₹15,517.66 | 1 |
| 28 Dec | 4 | 2 / 2 | +₹13,870.18 | 0 / 4 | ₹25,160.99 | 1 |

These two daily resets sum to +₹32,501.26. Only one of eight trades has depth supporting both prices. On the 24th the lead journal also has a 1,052.8 second gap. Cash reconciles, but this would disqualify the session in a formal round. The record cannot identify a battery failure or prove exchange tick completeness.

### 28 December, trade by trade

| Entry IST | Book and contract | Pre-trigger reading | Recorded win chance at fill | Highest observed full-size bid net | Time IST | Booked net |
|---|---|---|---:|---:|---|---:|
| 09:45:32 | Pullback 25350 PUT | Insufficient evidence | 52.2% | +₹15,448.40 | 09:54:16 | +₹16,032.28 |
| 10:05:26 | Opening range 25300 PUT | Mixed | 58.6% | +₹583.89 | 10:06:01 | −₹11,473.16 |
| 10:14:54 | Pullback 25300 PUT | Mixed | 52.2% | −₹2,681.76 | 10:14:57 | −₹13,687.83 |
| 10:19:47 | Opening range 25250 CALL | Well supported | 58.6% | +₹35,033.23 | 10:51:48 | +₹22,998.89 |

- **Execution.** Rule result +₹21,196.50, recorded fill difference −₹6,168.50 and charges −₹1,157.82 give +₹13,870.18. Five of eight legs used a best quote, including all four buys. The quoted size may have been insufficient for an all-in position. These are paper results.
- **Different failure modes.** The first losing put briefly had a positive whole-position bid. The second had no positive full-size net bid in its 37 accepted samples. The call surrendered ₹12,034.34 relative to its best observed bid while still closing a large winner. A sampled high is neither a tradable exit rule nor an amount that could automatically be recovered. The first booked sale even exceeds the best earlier sampled bid.
- **Separate declines.** The day finished ₹2,162.10 below the highest booked balance. Its largest decline between booked balances was ₹25,160.99. With 2,698 accepted whole-position bid marks during holds, the largest observed decline was ₹30,629.34. Missing marks can hide a worse fall.
- **Silence.** All four distinct eligible trigger moments became entries. The lead recorded zero rule blocks and roughly 308 minutes flat without an eligible trigger in the 09:15–15:30 diagnostic interval. This points to the supply of signals in the pair on this day. There is no evidence here that loosening the lead's refusal rule would have created a fifth entry.
- **Other accounts.** 134 other-account fills outside lead holds formed 63 contract-and-second groups, 35 uniformly positive and 28 uniformly negative. The same contract can recur, other positions can overlap, and taking one may displace a later runner. These are research examples. Never add their rupees to the pair.
- **Scores.** Some pre-trigger evidence was linked on 4/4. An essential combined grade was available on 0/4 at purchase. All four lacked the recorded top bid size at purchase. This co-occurrence alone does not establish the cause. During holds, 2,193 of 3,824 readings had a usable grade. Exit evidence existed on 3/4. A later grade never fills an earlier hole.
- **Probabilities.** Four matched closes gave mean forecast 55.4%, two wins, Brier error about 0.254 versus 0.269 for the reference built from earlier reviewed source results. That tiny comparison cannot validate the model. Separately the five-minute option service issued 6,844 samples, with 5,786 scored, 726 lapsed, 46 unlinked and 286 excluded. Its target is +5% before −5% within five minutes. Its Brier error of about 0.240 measures that different event. Samples overlap.
- **Shadow 24.** One better, 17 equal, five worse, one excluded. The better variant was `spot_dc12_t12_first` (+₹4,020.97 vs its own control). `p05_adaptive` was excluded for missing exit forecast coverage on 94 updates. The comparison reported 12 outages. Same-frame delivery to two sides cannot establish an uninterrupted upstream feed.
- **Existing performance evidence.** In the saved performance windows starting 09:15 through 15:44, 3,400 of 194,165 engine cycles exceeded 300 ms. Peak 1,068.3 ms in the 13:56 window. This is a window-start filter and can differ from a per-event filter. Observer counters reached 4,250 publication gaps and 137 age rejections. These numbers predate this change and are not counts of exchange ticks lost.

## 3. Doc 222 cross-check and design choices

| Question | Implementation | Remaining limit |
|---|---|---|
| What was already done? | Doc 222 already had the five registered challengers, six tests including positive net, runner and estimate counts, settings mark, reminder, nightly scorecard and strip. The new evaluator reuses `rounds.standing`. | Do not credit the new work with inventing the six tests. |
| Can an absent day silently extend a trial? | Twenty scheduled market sessions come from the configured calendar. A missing date consumes its slot. Coverage, eligible counts and per-account reasons remain visible. | The configured calendar needs to remain current. An unverified calendar year cannot certify a result. |
| Can an incomplete journal look like an idle account? | The final dated save, entry/exit pairs, cash, units, timestamps, fees, completion, journal boundaries and the ordinary scorecard must agree. Bad or missing records receive no comparison credit. | A verified zero-trade day counts as a day. A gap within a journal can invalidate eligibility while leaving a reconciled result visible. |
| Is the comparison frozen? | Launch and close code/settings fingerprints, first observed round version, prospective register and per-day digests. A changed version blocks a pass on the affected comparison. | A local consistency check cannot certify the host or every dependency. See section 5. |
| Are fills obtainable? | Distinguish sweeps from best-quote estimates, unknown fills and unpriced records. Show both-legs coverage, estimated notional and an adverse-price illustration. | Best-quote estimates may still participate in Doc 222's six screens. A pass alone should never be read as execution proof. |
| Is profit being given back? | Booked drawdown on each eligible account and sampled intratrade drawdown for the lead. Individual bid peaks, clocks and reversals. | Only the lead has the detailed observer path. No invented path for other books. |
| Do improvements destroy the runners? | Report runner count, matched lead runners, lost or reduced runners, displaced entries and unmatched activity. | These are diagnostics. No seventh pass condition was added. |
| What happens after session 20? | Seal the window. Start another independent comparison on fresh sessions. A successor registered in advance at the next boundary takes precedence. Otherwise the same policies repeat. | Repetition is confirmation, not a new strategy. A warning from five sessions left asks for a genuinely new comparison. |
| What happened to the three proposals? | Next tests reports S/R paper status, observed refusals and the full-size bid exit question. Missing grades and quote depth create additional research items when detected. | There was no settled S/R paper journal on the 28th. No substitute trade, new exit rule or speculative challenger has been invented. |
| Can twenty sessions establish a durable edge? | Display daily paired differences, changes between windows, missing days, concentration, bracketed explanations and previous round decisions. | No. Repeated testing of several candidates increases selection risk. Reserve a fresh period for confirmation. |

### Registered comparison

The lead is `conductor` (Pullback first, Opening range second). The five independent alternatives are `conductor_pp` (Opening range uses Pullback exits), `conductor_p4` (adds Leader and Breakout), `conductor_pl` (skips an already extended opening move), `conductor_pf` (the existing +3% floor after +10%) and `conductor_fd` (the older policy plus three fades). The extension check is price based. No additional trading-time restrictions were introduced.

For challenger C and lead L, define Δ on the same eligible day as net(C) − net(L), rounded to paise. A winner for owner review must have all scheduled evidence, at least eight nonzero daily differences, more positive than negative differences, positive total Δ, positive total Δ after removing its largest daily Δ, no more losing days than L and positive own total net. A tie is not an advantage. A missing lead date affects all rows. A missing challenger date disqualifies that challenger. There is no early promotion or automatic change.

Under the installed calendar, Round 1 runs from 29 December 2026 through 25 January 2027. The next trading date is 27 January. If the twentieth close is absent, the next successful publication reconstructs that comparison **from saved daily summaries only** and records the gap before showing the new window. Explicit round definitions belong in `apex/conductor/rounds.py` on a boundary, with working journals in place before launch. A new policy mid-window is a different experiment.

## 4. How the daily review works

1. **Before subscriptions.** In live mode `run_apex.py` requests a single version stamp before 09:14 IST. At 09:14 or later it skips this scan so that market-hour startup and recovery never wait for it. A late first launch still trades and records cash. Without the earlier stamp, the comparison cannot qualify. The first stamp survives a restart and a changed early restart is flagged. This is a review cutoff only.
2. **In session.** Existing writers supply the data. No new tick callback, queue, trading process, strategy calculation, depth subscription, shared-memory field or market-time journal writer. The added frontend has its own small stylesheet and script. It does not subscribe to the websocket. Entering the panel or its 200 px vicinity requests the latest closed report at low priority. A visible stale report can be refreshed after 15:45 at five-minute intervals, or manually. A failed refresh keeps the previous view and says so.
3. **After shutdown.** The launcher calls the existing scorecard subprocess with the session's date and `--after-close` after the session has stopped at or after the configured close, currently 15:45 IST. The subprocess has a 120-second timeout. The CLI rejects publication during configured trading hours, future dates and an unfinished current day. There is no new background scheduler. Early shutdown or abrupt power loss can leave a missing result.
4. **Publication.** Dated JSON files are atomically replaced individually. The lightweight latest projection is written last. Regressing an active history to an earlier date is refused even if latest is unreadable. A conflicting rerun cannot replace a previously version-verified day's account evidence. A consistency failure on another day can invalidate an earlier apparent pass when the window is recomputed. A failed publication must be investigated. The existing scorecard can still be saved without a verified verdict on a first failure.
5. **Dashboard.** The gateway endpoint `/api/evolution` reads at most 192 KiB plus one byte from a single file. It returns 204 when absent and 503 on malformed or oversized data. The browser receives no raw journals. The strip above the live card reports incomplete comparisons and ties. An explicitly missing, unreadable, repeated, open or unreconciled lead record loses its last-session figure. The older mixed-history limit message no longer announces that the current lead was retired.
6. **Rolling review.** Findings shows up to five latest available reviews, with separate examples of losses, runners, reversals and outside-account outcomes. After ten consecutive covered reviews in the same comparison the latest five are compared with the previous five on net, losing days and trades. Up to 20 recent reviews supply session history, source/regime groupings, score signs and paired Shadow 24 differences. Missing archived reviews may reduce this sample. The formal window always uses scheduled dates, including absences. Rolling results have no promotion authority.

### Calculation and evidence rules

- **Cash.** A closed trade must be consistent with quantity × (sale fill − purchase fill) − recorded charges, starting cash and ending cash. This checks the recorded fee amount against the cash path. It does not independently certify the broker tariff. A `sweep` uses depth and a `touch` uses a best-quote estimate. Missing prices, invalid quantities, unclosed positions, overlaps, duplicate exits and conflicting saves are adverse evidence. A non-primary idle account can legitimately be absent from the legacy scorecard table.
- **Coverage.** A session must have journal witnesses by 09:25 and at or after 15:40. Gaps over 180 seconds inside those boundaries make comparison evidence ineligible. This threshold tests the existing periodic journal. It has no effect on trading. A clean journal still cannot prove that every tick arrived.
- **Matched risk.** The round's runner definition is net profit ≥20% of actual premium paid, rather than a percentage of the whole daily balance. Matching uses source, contract and exact entry timestamp. Missing that identity or falling below 20% counts as a lost runner. Re-entering later can therefore count as a different opportunity. The stress illustration deducts 0.0025 × the challenger’s estimated-leg notional from its relative lead. It keeps size unchanged and does not reprice the lead. It is deliberately one-sided and never changes a verdict.
- **Bid marks.** Observer bids require the same held contract, whole quantity, valid quote and depth timestamps and a valid interval before sale. Older or repeated marks are excluded. The drawdown uses the worse of a decline from an earlier account peak, a within-hold fall in time order, and a decline at a booked sale. The separate minute journal metric asks whether a full-size bid reached +5% gross before a losing close. Trades also flags a reversal when an observed full-order net bid was positive before a loss, even below that gross threshold. The detailed view prioritizes up to 18 lead trades on busy days.
- **Evidence.** The six contributions are AVWAP, Nifty breadth, order flow, open interest, S/R and seller pressure. Combined evidence is displayed separately. It is not a seventh independent signal. The review checks trade identity and timing at the trigger, fill and sale. Positive and negative signs show wins over matched closes, with neutral and unavailable separated. Rolling means use the matching score version. The Brier score is the mean of (p − outcome)², where p is scaled to 0–1 and the outcome is a positive booked net result. The reference is (prior source wins + 1) / (prior source closes + 2). Same-day outcomes are excluded from their own baseline.
- **Refusals.** For each covered selected account, exact source, contract and original trigger identify any outcomes in the other covered selected accounts. Multiple peer outcomes become one positive, negative, mixed/flat or unknown classification per blocked trigger. The page shows up to 12 high-count groups. Detailed rows live in the review JSON. These comparisons are distinct from the existing scorecard’s nearby-time book lookup. Even a perfect identity cannot tell us which later trade would have been displaced.
- **Shadow 24.** Exactly one terminal dated session, same frame totals, valid profiles, complete forecast exits and matching native controls are required. Reconcile cash, charges, trade counts, original fills, hidden losses and unresolved positions. Variant minus original is an after-cost difference for that book. Do not sum independent accounts. The separate native-book inventory distinguishes charged, gross, idle and unavailable records.
- **S/R and forecast data.** S/R requires a dated revision sequence, consistent policy, closed sales, settled cash and no pending or open state. Futures Forecast Lab requires a matching dated PR-003 report. If that report is produced after shutdown, the captured view may lack it. Later files do not silently change an archived view. The option service, futures forecasts and a held-trade win chance have different targets.

## 5. Files Claude should inspect

| File or location | What to trace |
|---|---|
| `run_apex.py` | Dashboard asset checks, pre-subscription stamp, live-only shutdown hook and subprocess timeout. |
| `apex/conductor/rounds.py` | Existing register, settings fingerprint and original six comparison screens. |
| `apex/conductor/evolution_round.py` | Session window, rule manifest, restart checks, daily eligibility, paired differences and closure. |
| `apex/conductor/evolution_accounts.py` | Dated cash reconciliation, actual fills, refusal identities, outside-hold alternatives, native books and Shadow 24. |
| `apex/conductor/evolution_evidence.py` | Decision funnel, time-qualified evidence, sampled drawdown, S/R, calibration and performance windows. |
| `apex/conductor/evolution.py` | Cards, rolling review, research items, missed boundaries, archive checks and publication. |
| `apex/conductor/scorecard.py` | CLI gates, saved review validation, printed risks, eligible days, estimate labels and verdict. |
| `apex/gateway.py` | Record strip and bounded read-only Progress endpoint. |
| `apex/static/index.html`, `insights.js`, `evolution.js`, `evolution.css`, `record-strip.js`, `app.js` | Order, jump link, loading, presentation, failure states, and legacy limit wording. |
| `research/ui30/build/B6_work/mk.py` | Page regeneration keeps the panel. |

The SHA-256 launch mark covers the selected launcher, configuration, engine and quant Python sources, rules, evaluation code, active account settings, active comparison, tests and a digest of selected policy overrides. The register's future declarations and proposal list are excluded from its source fingerprint. The active contract is separately hashed. Three fresh Python processes produced a consistent mark in the check. This is conservative. A change to a covered file can invalidate an otherwise equivalent strategy. It does not attest all dynamic models, external libraries, every runtime override, or intraday memory changes. Local hashes protect against accidental changes. They are not signatures.

### Audit trail on this machine

- `data/conductor/evolution/open/YYYY-MM-DD.json` stores the pre-open stamp once the round starts.
- `days/YYYY-MM-DD.json` contains the dated facts and digest. `reviews/YYYY-MM-DD.json` contains the panel, review detail, observer evidence and comparison. `closed/YYYY-MM-DD.json` stores a completed window. These paths are relative to `data/conductor/evolution`.
- `data/conductor/evolution/latest.json` held 27,374 bytes for the captured 28 December view. Its SHA-256 was `9AC773C6ED44F1E03F8FFE189D18D1BA1C72BD9850979237D5AFFCFB390859ED`. The next publication changes it. The screenshot files travel with this document.
- Audit original inputs in `data/paper/YYYY-MM-DD.json`, `data/paper/<account>_YYYY-MM-DD.jsonl`, `data/evidence/YYYY-MM-DD.jsonl`, `data/shadow24/YYYY-MM-DD/<session>/`, `data/logs/perf_YYYY-MM-DD.jsonl`, the dated forecasts and outcomes, and `data/forecast_lab/record_summary.json`. Normal dated scorecards remain under `data/conductor/scorecards`.

## 6. Verification and limitations

| Check | Observed result |
|---|---|
| Selected pytest suite | 97 passed and 24 subtests passed. Includes account and evidence tests, calendar, six screens, missing day 20, fresh windows, restart mismatch, corruption, exact trigger joins, no early pass, gateway limits and missing journals. |
| Existing page and layout suite | 98 passed. Updated the fixed order assertion to place Progress after live accounts and before the folds. |
| Node checks | Record strip, UI geometry, 95 changing book frames, 16 score checks and Progress render, recovery and escaping passed. |
| Chrome offline | All six tabs at 320, 360, 390, 600, 768, 820, 996, 1101, 1366, 1536 and 1920 px. Checked jump destination, expanded disclosures, table labels and overflow. Six 1366 px panel captures are linked above. |
| Page regeneration | Generated index had the same file hash as the installed index. No lost or duplicate IDs in the generator report. |
| Installation | `.venv\\Scripts\\python.exe -B run_apex.py check` passed offline. This exercises installation checks, not live authentication or runtime scheduling. |
| End to end after close | The actual launcher scorecard subprocess ran on isolated copies of the 28 December ledgers. The gateway functions returned the same +₹13,870.18, seven evidence rows, 24 shadow rows and zero round days. The final call took 5.60 seconds after shutdown. Temporary copies were removed. |

The first archive test exposed a stale name in the previous-round display. The original fixed page-order test exposed the new section. Both were corrected and rechecked. A later test session reported a teardown error when a concurrent report refresh updated the five intended local review files. The unmodified live-data guard correctly detected it. The final test run was separated from publication and passed.

The browser check used the production page structure, styles, panel navigation and a local saved report with an offline response. It did not connect to the trading websocket or exercise every live script together. Rollover and failure tests used small fixtures. They are software checks, never performance evidence. No market-load measurement has been made on the new version. There is no defensible claim of zero latency increase, no missed ticks or higher profit. No code was added to the engine or the feed. Dashboard rendering, startup hashing and post-close work still consume resources at their respective times.

### Verification inventory

The 97-test selection was `test_evolution_223.py`, `test_evolution_accounts_223.py`, `test_evolution_evidence_223.py`, `test_scorecard_24dec.py`, `test_rounds_28dec.py`, `test_record_strip_28dec.py`, `test_install.py` and `test_ops169.py` in `tests/`. The separate page selection was `test_page_scripts.py`, `test_page_25dec.py`, `test_page188.py` and `test_ui_layout.py`. Both used Python 3.13, bytecode disabled, pytest with its cache provider disabled. Individual JavaScript checks were `record_strip_28dec.cjs`, `test174_ui.cjs`, `mend_score2_25dec.cjs` and `evolution_223.cjs`. The page suite also calls script checks, so adding their counts as independent tests would overstate coverage.

For the archived browser check, `tests/evolution_223.cjs` used `UI_BROWSER_EVO=1`, `UI_CHROME` pointing to local Chrome, `EV_SNAPSHOT` pointing to the dated view in `data/conductor/evolution/latest.json` and `EV_SHOTS` pointing to a separate capture folder. The script aborts network requests. These details document the performed checks for review. They are not a request to run anything.

### First real-session acceptance

Use the normal launcher. Launching before 09:14 IST is required only for the initial verification stamp. A standard post-close shutdown should print the dated Progress result. After the next gateway start confirm that the report date advanced and the first round shows one scheduled session. Check its eligible count separately. Verify that dashboard net agrees with the dated final cash less the daily reset, and inspect the coverage of all five comparisons. If the machine shuts down early, a version changes, or a file is unavailable, retain the original records and investigate the gap. Do not overwrite it with a synthetic flat day.

Check the existing live logs for engine latency distribution, feed continuity, publication gaps, observer age rejections and Shadow 24 frame equality. Compare similar market loads. A code inspection alone cannot settle those questions. A repeated window with no adequate challenger is a reason to investigate the evidence and design a prospective test. It is never a reason to change the declared tests retroactively.

## 7. Review brief for Claude

Read Docs 222 and 223 against the working tree, including untracked source and test files. Conduct a read-only review. Do not run replays, start the app, alter code or data, contact a broker, or change a strategy. Verify the arithmetic directly from the dated records. Trace the exact launch and shutdown conditions. Challenge the fingerprint, calendar, comparison eligibility, runner denominator, sampled bid chronology, duplicate and unmatched triggers, incomplete shadow controls, forecast leakage, UI refresh and archive recovery. Try to identify a way for an incomplete window to appear as a pass or a missing observation to appear as zero. Distinguish proof from assumptions. For each issue give severity, file and line, concrete evidence, material consequence, smallest correction and a regression check. State which claims survive the review and which still require an actual market session.
