# 232 · Why the pair stayed quiet and how the next opportunities will be measured

29 December 2026 · Local change set following Doc 231 · Base commit `eb3535773233a5d097e128db4b28cc7419b3875c`

## What the owner can verify

The existing pair remains first in the app. Pullback (`apex_edge`) has priority over Opening range (`spot_orb45`). Round 1 continues under its existing rules. The new experiments are independent of the engine, have no order route and cannot vote. They start with the existing evidence observer on the next normal launch when the default S/R paper setting is enabled. No current process has been switched to a different build.

**The last session cannot prove the new models would have made money.** They had no contemporaneous journals on 29 December. No past session was played through them. This document separates actual closed records, generated tests and the observations still required.

### 29 December, observed paper account

| Source | Bought IST | Sold IST | Entry / exit basis | Net after recorded charges |
|---|---|---|---|---:|
| Pullback | 09:33:37 | 09:40:47 | Sweep / sweep | +₹21,046.55 |
| Opening range | 11:21:24 | 11:34:27 | Touch / sweep | +₹14,911.63 |
| Pair, 0 losses and 2 wins | | | | **+₹35,958.18** |

The last exit was at 11:34:27. The conductor journal recorded two distinct eligible moments, two fills, zero rule blocks, zero occupied refusals and zero affordability refusals. Its no-eligible-trigger records imply 352 quiet minutes overall, including **297.6 minutes inside the existing buying hours**. This estimate uses the journal's time intervals and excludes its long unwitnessed gaps. It is neither a count of missed winners nor proof of all upstream decisions. The public state does not expose every internal rejection. Nothing here establishes that the pair passed up a profitable fill.

| Existing S/R book | Losses | Wins | Signals | Skips | Fees | Observed closed net |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 3 | 0 | 11 | 8 | ₹810.00 | −₹20,654.50 |
| Coverage-weighted | 4 | 0 | 18 | 14 | ₹1,078.10 | −₹23,022.10 |

The observer reported 42,280 publications, 36,060 rankable readings, 16 observation breaks, 170 missing publication slots, 19 rejected publications and 9 guard pauses. These are the saved **end checkpoints**. Their counts differ from Doc 231's earlier 14 and 145. A publication gap is not proof of a missed exchange tick. The paired S/R comparison is ineligible as clean evidence. The two accounts are independent and cannot be added to each other or to the pair.

[Ledger extract and source hashes](evidence232/29dec.json) · Reproduce locally with `py -3.13 -B -m research.audits.record232 2026-12-29`. This reads the three saved journals and never loads tick files.

## Five changes

### 1. Does the option itself have room to pay?

`apex/static/premium-lab.js` observes Nifty futures moving beyond the preceding minute's observed high or low after three minutes of history. The directional contract is the ATM call on an upside break and the ATM put on a downside break. It keeps the original strike and expiry even if ATM changes. The range includes within-second highs and lows. The start of the range is the last sample at or before 60 seconds ago, within 4.5 seconds. A continuous move beyond the same boundary is one excursion. A return across the boundary or an opposite break can create a new one.

The signal uses the current full-size swept ask, the same quantity's executable bid and each account's own cash. The existing `ApexResearch.shadowQuote` and `fees` enforce lot, slice, depth and cost rules. An unaffordable next lot and an unobservable next lot are different. The algorithm cannot deliberately shrink a position to make a signal pass.

For a signal with direction `d = +1` for calls and `−1` for puts, the one-minute scenario works as follows.

1. Take up to ten completed 30-second pairs of futures changes and same-strike IV changes ending before the most recent impulse. Require at least four pairs. The IV and futures observations stay together.
2. Set the continuation move to `d × min(median |ΔF|, max(0, d × ΔF30), max(0, d × ΔF60 / 2))`. Each scenario uses that move plus `√2 × (ΔF − median ΔF)` and `√2 × ΔIV`. IV cannot go below zero. A separate scenario holds IV fixed.
3. Apply the existing local delta, gamma, vega and theta calculation to the full bid. Delta saturates at its boundary. The one-minute theta conversion is `theta_min × 375 / 1440` because the published annual theta was divided by 365 and 375. Vega is per IV point. Charge the hypothetical sale and the fee-funded purchase. Reject a nonpositive median or stable-IV result. Recompute at the later purchase quote.
4. Display low, median and high net outcomes on starting cash for context. The books separately recompute on their own balances. The display range is a small group of stress scenarios. It has no calibrated probability, guaranteed minimum or guarantee that the next exit bid exists.

Futures changes approximate underlying changes. The range assumes a local Greek response, unchanged displayed depth costs and square-root scaling over two blocks. Intraminute jumps, basis moves, smile changes and future book depletion can break those assumptions. Same-strike observations when a contract leaves the available band can be missing. The model refuses to fill in an IV path with invented changes.

### 2. Is this continuation or just a recovery?

The first paper account, **Premium after costs**, tests the economics above. **Add trend confirmation** separately requires positive moves in the intended direction on the latest 30 seconds, the preceding 30 seconds and the 180-second interval. It also requires positive quality-weighted Nifty stock breadth, a same-source sister-index move over 30 seconds and positive contract flow. The source priority is Bank Nifty futures, Bank Nifty spot, then Fin Nifty spot. An observed opposing structure score vetoes this experiment. Missing structure is unknown. Missing required inputs cannot count as agreement.

These checks reuse existing directional scores for the exact strike and publication. They do not add the stock score and its overlapping index as independent votes. The inputs are correlated and still need forward evidence. The new experiments use the existing pair's buying hours, avoid arming while the pair is occupied and cancel a pending entry if it takes priority. They impose no new time blocks on the pair.

For each account there are three distinct clocks. The first identifies the break. Within 15 seconds a newer futures print must advance and a later **full-size bid** must exceed the original swept ask. Within another five seconds a still later quote and depth must fund the full purchase. If the premium check, bid or futures confirmation has faded the book skips. These limits are experimental settings. A purchase can never use the signal quote. An actual pair entry during a subsequent paper holding is recorded as a conflict. Independent results cannot be treated as incremental account income.

### 3. Can the book retain a smaller positive peak?

**Protect gains earlier** shares the second account's admission criteria. All three use the configured ₹100,000 daily starting cash, 10% net stop, 20% net target, 1,800-second hold limit and existing flatten rules. These are experimental controls. The live pair keeps its own exits. The existing two score-ranking books retain their original policies.

The protection book measures the net amount obtainable for the entire position, after both fees. It uses a prior futures observation entirely inside the holding, at least 15 seconds earlier. A reversal of that move can trigger an exit if current proceeds fall to 35% of a positive peak. A reversal with weakening flow, weakening breadth or loss of the initial futures move tightens retention to 65%. The floor scales continuously with the peak. The two retention choices and 15-second lookback are hypotheses, not fitted optima. An exit still needs a later full-size bid. The floor is not a fill or a guarantee.

#### Deliberately adverse test of the idea

The following numbers are **generated fixtures only**, under `tests/premium232.cjs`. Both paths have the same 975-unit purchase at ₹102.25, the same first peak of ₹6,285.05 and the same reversal. Only the later unprotected quote differs.

| Later path | Without protection | With protection | Difference |
|---|---:|---:|---:|
| Falls to ₹90 | −₹12,204.38 | +₹1,419.41 | +₹13,623.79 |
| Recovers to ₹125 | +₹21,855.09 | +₹1,419.41 | −₹20,435.68 |

The earlier exit executes at ₹104, after ₹286.84 in combined fees. Without it the respective fees are ₹260.63 and ₹326.16. The two paths expose the cost of leaving a runner. They have no assigned frequency. A profitable example alone would be misleading.

The nightly reader matches the same contract, trigger, entry time, price and quantity before it attributes a difference to the exit. It reports better and worse outcomes separately, winners turned into losses or scratches, losses avoided, unmatched trades and net changes. Matching uses the entire journal before the displayed trade list is limited. Account-level comparisons also reflect path-dependent capital and different availability for later signals.

### 4. Count distinct support and resistance visits

`apex/static/sr-level-books.js` now tracks approaches, touches, rejections, breaks, acceptance, failed breaks, reclaims, retests and invalidations separately from purchases. A single visit can pass through several stages. Repeated ticks do not become independent visits. The current band is 3 points, the break threshold is 6 points, departure is 7.5 points and the reclaim limit is five minutes. A jump across the level cannot create an imaginary touch.

Missing or stale futures data, reconnects, expiry changes and gaps interrupt ambiguous paths. A valid futures observation with no score can resolve an existing visit without making a new entry eligible. The three level accounts retain separate journals. Their market summary is the same observation, counted once. The nightly reader withholds conflicting summaries without inventing new P&L. Absorption stays unverified because unsigned futures prints cannot identify seller exits.

### 5. Account for quiet periods and learn across days

`premium-decisions-YYYY-MM-DD.jsonl` records time intervals, pair state, the latest published source descriptions for each interval, refusal counts where available, range-break candidates and later outcomes. An interval also closes when source state, refusal count or observation continuity changes. These are published observations. The separate conductor journal remains the authority for recorded engine actions. No shadow reason is represented as the engine's decision.

At each priced break the observer freezes starting-cash quantity and ask. At 60 and 180 seconds it looks for the first full bid with quote and depth at or after the deadline, allowing up to three seconds. Missing quotes, interruptions and expired observations cannot become zero returns. These diagnostics include rejected candidates, can overlap and cannot be added into a portfolio. They differ from executable paper P&L because the diagnostic entry uses an immediate signal ask. They can reveal expensive false negatives, but do not prove a delayed purchase was possible.

The nightly report groups breaks into unpriced, premium failed, confirmation failed and both checks passed. It reports available future marks by sign and missing counts. Each book has independent signal counts, skips, reasons, fills, fees, drawdown, peak-to-loss count and overlap checks. The 20 most recent sealed daily records provide matching-session totals under the same observed build and settings. Missing, unusable and unresolved comparisons are excluded. The report identifies the number of clean days separately. Partial observations remain descriptive. No parameter, live order, book priority or promotion changes automatically.

## Code map and operational checks

| Area | Inspect |
|---|---|
| Independent worker, journal recovery and capped snapshots | `apex/session_evidence.cjs`, `apex/static/sr-paper.js`, `apex/static/premium-lab.js` |
| Level paths and checks | `apex/static/sr-level-books.js`, `apex/conductor/evolution_sr.py` |
| Evidence and rolling report | `apex/conductor/premium_review.py`, `evolution_evidence.py`, `evolution.py` |
| Live panel and layout | `apex/static/session-panel.js`, `insights.js`, `sr-paper-view.js`, `sr-paper.css`, `sr-view.css` |
| Quote identity, price and sound corrections | `apex/gateway.py`, `apex/static/app.js`, `live-card.js` |
| Offline launch validation | `run_apex.py` |

Under S/R, look for **When the pair is quiet**. A missing source should say so. The older score pair remains expandable. Coverage warnings stay visible above the level books. The new panel shows last break, reason, separate booked, open and closed results. The live card uses the last trade to describe trigger progress and keeps realizable bid estimates separate. Price position between stop and target is explicitly a distance. The existing model estimate for a premium move has its own basis. The spot range checks day, instrument registry and a stable feed row. The newer gateway is required. Newer browser cues supersede stale queued cues. Speaker playback was not tested.

[Desktop layout fixture](evidence232/desktop.png) · [Phone layout fixture](evidence232/phone.png). These isolated layouts use sample numbers. They demonstrate rendering and disclosure controls only.

### Evidence collection and failure handling

The normal launcher checks for `premium-lab.js`. The default observer is shared with S/R. Explicitly disabling `APEX_SR_PAPER_ON` also leaves these comparisons unavailable. There is no new subscription, strategy callback, broker access, timer service or external model. The observer handles accepted publications, not every exchange tick. It writes the decision file plus `premium-expansion-`, `premium-continuation-` and `premium-protection-` journals under `data/evidence`. Initial checkpoints distinguish missing data from a book with no signals.

The UI discards mismatched day or publication snapshots. The observer can omit the optional premium section first if the snapshot approaches its existing 1.5 MB cap. The ledger is separate. A restart cannot resume an unconfirmed signal from stale inputs. Interrupted marks may be unavailable. A changed account policy or inconsistent recovery is withheld. A valid settled sale can remain visible as provisional when observation coverage is incomplete.

On the next close run `py -3.13 -B -m apex.conductor.premium_review YYYY-MM-DD --data data --json` with the session date, or inspect Evolution. The ordinary nightly process includes the report automatically. The new evidence does not replace a previous sealed review.

### Acceptance criteria for the next actual session

1. Confirm all eight observer accounts have distinct identities and matching day and publication times. Confirm all original engine accounts are still independent. Verify the rolling valid-futures and ready counts grow. A warming or absent reading is not an inactive market.
2. Match one break across the decision journal, arm or refusal, confirmation, later purchase, and sale or outstanding state. Compare the fees and depth clocks. Investigate any missing observations before making a growth claim.
3. Check the price-progress label, full-size bid, fixed exit deadline, alert order and S/R rankings in an actual open trade and immediately after exit. Confirm the printed pair reason agrees with the published source.
4. Check the end receipt, gaps, conflicts, missing marks, unresolved positions, fees, matched losers saved and runner value sacrificed. Inspect recovery days separately from continued moves. Compare multiple sessions with the same build and settings.
5. This change is not evidence of a profitable edge, improved market latency, guaranteed fills or zero lost ticks. An apparent gain caused by different capital, a missed opportunity, a shorter holding, an unfilled quote or a single exceptional trade must be challenged before a future rule change.

## Verification log

The combined targeted run passed **350 tests and 24 subtests in 203.38 seconds** with Python 3.13.0 and Node v24.22.1. It included the three tests explicitly named in Doc 231. That does not establish that the previous whole-suite ordering problem is fixed. No full historical replay or live engine session was run.

| Check | Evidence |
|---|---|
| Direction and premium | Both sides, declining IV despite a favorable move, stale Greeks, missing sister index, inadequate depth and a widened spread at purchase in `tests/premium232.cjs` |
| Continuation | Recovery with a negative earlier interval, wrong-way stock evidence, neutral flow, conflict with structure, ATM rollover, reversal, thin bid, faded bid, active pair, reconnect and missing futures samples |
| Protection | Same initial path, opposite later outcomes, delayed full-size exit, positive peak below 10%, elapsed-time and stale-price handling. `tests/test_premium232.py` independently checks earlier and later net charges and matches identical trades before comparison. |
| S/R | `tests/sr_events232.cjs` and `tests/test_sr_level_books_29dec.py` cover repeated visits, direction changes, stale data, missing score, held positions, journal disagreement and a torn file. |
| Silence and evolution | Generated observer I/O, later marks of both signs, restart with missing marks, independently altered times, fees, policies, cash, quantity, contracts, checks on matched builds and exclusion of incomplete records. The diagnostic CLI reports no verified premium ledger for 29 December. |
| UI | Early checks exposed the old Chrome fixture attempting to click a hidden disclosure. The test now opens it explicitly. The next run caught clipped rank cells at 600 and 1,220 px. All 13 widths from 360 to 1,920 px then passed. Chrome used an offline page and mocked sound. |
| Boundaries | `research/audits/boundary229.py eb353577` passed 72 maximum-affordability cases. The protected Round 1 paths have no diff from the base. The installed virtual environment passed `run_apex.py check` offline. |

[Generated outcomes, measurements, and source hashes](evidence232/generated.json) are separate from the actual journal extract. The measurement runs 7,200 generated inputs per case, excluding 1,800 warm-up calls. It times the new lab, the three incremental accounts, event encoding and occasional in-memory snapshot encoding. It excludes the S/R calculation, disk, gateway, browser and engine. Each case had 30 measured calls with events. The largest incremental snapshot in these cases was 2,528 bytes. Larger real accounts are possible.

| Option rows | Median | p95 | p99 | Largest call |
|---|---:|---:|---:|---:|
| 8 | 31.9 µs | 134.7 µs | 404.1 µs | 9.322 ms |
| 150 | 37.4 µs | 153.6 µs | 405.9 µs | 3.076 ms |

These are a single measurement on this laptop. They vary with scheduling, warm-up and allocation. A higher maximum with eight rows does not establish that more rows are faster. An earlier development run during other tests reached 13.166 ms. The final code shares identical quote and scenario requests within a publication only. The benchmark does not reproduce all open-position and depth combinations. No exchange-tick loss or engine-latency guarantee follows from it.

### Reproduction in PowerShell

Use the repository root. The browser test uses an existing Playwright installation and local Chrome. Adjust only their paths if the environment differs. The commands below do not start the trading app.

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:NODE_PATH = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules"
$env:UI_CHROME = "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
py -3.13 -B -m pytest -q --tb=short -p no:cacheprovider `
  tests/test_evolution_223.py `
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
  tests/test_page_scripts.py tests/test_page_25dec.py tests/test_page188.py tests/test_ui_layout.py
py -3.13 -B research/audits/boundary229.py eb353577
.\.venv\Scripts\python.exe -B run_apex.py check
node tests/premium232.cjs
node research/audits/observer_cost232.cjs
py -3.13 -B -m research.audits.record232 2026-12-29
```
