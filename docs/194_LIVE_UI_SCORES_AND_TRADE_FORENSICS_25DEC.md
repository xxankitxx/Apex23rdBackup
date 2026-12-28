# 194  |  What the LIVE screen gets wrong and how the trades actually behaved

**Independent handover for Claude · 25 December 2026 · ApexOptions**

**Decision. Preserve the data safeguards. Repair the communication of evidence first.** The system can display a green recommendation while its own assessment cannot grade the trade. It also moves the most useful information out of sight just as the operator needs it. A trader cannot tell whether a missing vote means neutral, contradictory, late, unobserved or outside the calculated range. This is a product defect even when the underlying arithmetic is correct.

On 24 December the account earned **₹34,148.74** on its first two trades and surrendered **₹15,517.66** on the last two, leaving **₹18,631.08** after modelled charges. One losing put never showed a positive full-quantity exit estimate in the usable observations. The last call showed **+₹7,645** and finished **−₹2,054**. These deserve different investigations. The first calls for better evidence of follow-through. The second calls for an examination of what information invalidated the original trade while an exit was still available.

The largest winner had an adverse headline reading. The worst loser had a favourable one. Both winners on the 24th use touch estimates on both legs. **There is no evidence here for using the headline as a new entry veto, or for assuming that the recorded gains could have been executed in full.**

## How to use this pack

| Read | Purpose |
|---|---|
| Sections 1–4 | Reproduce the panel and score failures. Review all seven ideas and the conductor comparison. |
| Sections 5–7 | Audit the executions, eight recent account trades, entry pricing and exits. |
| Sections 8–9 | Implement and verify corrections without contaminating the historical record. |
| [194A · account trade by trade](194A_ACCOUNT_TRADE_BY_TRADE_25DEC.md) | Every one of 318 exported trades, day by day, plus 28 separately identified candidate rows on the two missing export dates. Each has the recorded reason, price, outcome, excursion and a question to test. |
| [194B · score evidence](194B_SCORE_EVIDENCE_25DEC.csv) | Counts by day and by held trade, including incomplete depth, grade transitions and coverage. |
| [194C · see the eight paths](194C_EIGHT_TRADE_PATHS_25DEC.html) | Offline charts. Dots show full-quantity net estimates. A diamond marks the paper close. Open in a browser and hover over a dot for the exact value. |
| [194D · file fingerprints](194D_FILE_FINGERPRINTS_25DEC.csv) | SHA-256 of the source files, ledgers, exports, observer logs and report artifacts used for reproduction. Verify the working files, as the commit alone does not identify the reviewed code. |
| [Observer windows](194_OBSERVER_WINDOWS_25DEC.csv) | 4,804 usable, time-stamped full-quantity exit estimates during the eight trades. Relative seconds since fill. Blank score means ungraded. |
| [Daily export index](194_DAILY_EXPORT_INDEX_25DEC.csv) | One matched record per exported trade. Includes aliases and which fields differ. |
| [All recorded trades](194_ALL_RECORDED_TRADES_25DEC.csv) · [book coverage](194_BOOK_COVERAGE_25DEC.csv) | 51,122 closed paper-book rows in 170 named books. Filter by session, book and row. The book table gives the observation counts for each. |

**Evidence boundary.** I inspected the working tree based on `c988723`, including uncommitted changes. The latest session available was 24 December. I read dated paper ledgers, daily exports and existing observer JSONL. I checked the current display helpers with isolated function calls. I did not run an engine, historical replay, tape player, broker connection or live dashboard. I did not change application code, settings, account routing, all-in sizing or trading windows. I cannot recover what a particular browser painted, its scroll position or a broker fill from an observer log. Findings below distinguish records, reachable code paths, direct function tests and hypotheses.

## 1. The measurement that explains the complaint

The relevant sequence is **input received → factor available → grade permitted → badge computed → visible on page → visible in the viewport**. Today these steps can disagree. A higher coverage count alone will not fix this.

| Date and state | Observer rows | All six had positive quality | Numeric six-factor score | Of those, graded Mixed | Numeric status changes¹ | Longest continuous ungraded run¹ |
|---|---:|---:|---:|---:|---:|---:|
| 23 Dec flat | 19,941 | 18,131 | 6,426 | 6,426 | 4,729 | 899.6 s |
| 23 Dec held | 3,500 | 3,420 | 969 | 969 | 799 | 123.9 s |
| 24 Dec flat | 17,796 | 6,590 | 6,649 | 6,649 | 234 | 118.8 s |
| 24 Dec held | 4,640 | 4,200 | 4,401 | 4,401 | 198 | 14.0 s |

¹ A change is numeric to unavailable or the reverse between consecutive active observations of the same contract, worker and held identity or flat reference, separated by more than zero and at most two seconds. Run length is elapsed time from first to last such consecutive ungraded observation, excluding pauses. Counts measure publications, not independent trades, seconds of screen time or browser flashes. The flat reference can reset at a strike change. The two dates differ in account, market, software and feed conditions. They are not a controlled experiment.

- **Every numeric assessment in the included rows on both days was Mixed.** All 8,140 matched held rows had the anchor-pending flag. In `apex/static/insight-model.js:71–81,603–604` pending forces Mixed whenever a score exists. This explains why the label could not distinguish the best and worst trades. Pending can mean waiting, failed alignment, missing input or disagreement. It does not establish that the market never formed a good setup.
- **Availability improved materially while held.** The numeric share rose from 27.7% to 94.8%. On 23 December the 14:16:55 winner had 137 of 146 samples with all six factors present and zero graded samples. On 24 December the 11:06:54 loser had 229 of 234 graded, yet no positive full-quantity sale in the retained observations. Availability and predictive usefulness answer different questions.
- **Depth is still a material blind spot.** On 24 December 1,808 of 4,401 graded held rows lacked a numeric observer sale estimate. Of the graded rows, 1,383 had an unknown exit-depth verdict and one explicitly had short depth. These are overlapping diagnostics. A valid directional score does not prove an obtainable sale price.
- **Flat mode deserves its own incident.** The research module reported paused on 7,354 of 17,796 flat rows on 24 December, versus 44 of 19,941 on 23 December. Among those 7,354, 7,143 had no guard text. Among the ungraded, unpaused flat rows on the 24th, 3,243 identified building queue history. `insight-research.js:953–964,1055–1058` produces a reason, while `apex/session_evidence.cjs:390–391` persists a pause bit and conditional guard. Save the precise pause reason, source ages and reset cause on each change. Doc 190 reports a slow clock and a network interruption. The guard field alone cannot assign those 7,143 rows to either cause.
- **The logging is useful.** Summing the six logged point contributions and the six quality-weighted budgets reproduces the recorded net and coverage to 0.0001 on all 45,877 included rows. The two source files contained 23,462 and 22,457 records. I separated 21 held rows per day with missing selected quantity, on the 23rd at the 10:22 trade and on the 24th at the 09:28 trade. These are additional interruptions, excluded from the table and price analysis. The logged scores do not measure phone or laptop viewport visibility.

### Why “all six” can coexist with no number

The budgets are AVWAP 15, stocks 20, queue 30, OI 12, structure 15 and seller pressure 8. A row with small positive quality counts as present. The signed contributions add to the net. The supported weight is the sum of quality × budget. Grading requires 75 covered points, an essential quote/quantity/flow test and queue evidence. The grade also tests missing evidence, internal opposition, anchor disagreement and pending confirmation. See `insight-model.js:4–9,28–81,586–614`. One can have six weak rows, or five good rows with sufficient total weight. A missing number needs its actual failed predicate beside it.

## 2. Why panels disappear, and what to change

Paths below are under `apex/static/` unless indicated. **Confirmed path** means the code directly executes the described branch. It does not count how often the user's tab hit that branch.

| Priority and surface | Confirmed path | Correction and acceptance condition |
|---|---|---|
| P0 · top call can survive a view change | `index.html:116,126–138` places `posCall` outside `liveEvidence`. `insights.js:718–724` hides the host in original view and clears the held strip. `646–647` returns before repainting the top call. `677,726–730` routes its click to a hidden target. | Clear both copies and the accessibility text on the same transition, or deliberately keep both live. Switch view during a green call, change position while hidden, then return. An earlier contract must never remain actionable or clickable. |
| P0 · panel cache and fill ordering | `app.js:193–209` invokes score update before `syncTradePanels` invalidates an old fill. `panels.js:397–422` clears agreement and desk data on changed identity and times out a desk after 12 s. `insights.js:644–659` can compute and paint first. | Invalidate before scoring and independently check identity and age at every consumer. Exercise held A → held B with a skipped flat frame, identical strike reopened, expiry switch and a card just outside its age limit. Verify the very first persisted call. I found a reachable stale-input path, no proof it affected a recorded trade. |
| P1 · titles and values disappear together | `insights.js:507–539,611–638` clears the calls, strip, watch and research on pause. `insights.css:132` hides peer books, score content and watch on stale state. Freshness includes state age, feed, blackout, phase, position integrity, lag and conductor input health. | Keep mounted headings in fixed order, remove unsafe live numbers immediately, show last-good time, cause and next requirement. Preserve scroll anchor, keyboard focus and expanded state. Never extend freshness to improve uptime. |
| P1 · five research panels disappear as a group | `session-panel.js:173–202,475–497` rejects mismatches, lag over 2.2 s, paused analysis, missing counts or unsuitable positions. Without a usable pack, clear hides the room, zones, breadth, queue and risk, leaving health. A matching older pack can supply context. Only an exact stamp can replace the current reading. Exceptions clear the surface. | Keep five stable placeholders. Keep usable tab-only factors visible. Give each panel a reason and source age. Test exact, 2.1 s old, 2.3 s old, wrong identity and out-of-order recovery. A historical pack must never overwrite a newer quote. |
| P1 · compare eight premiums disappears on fill | `index.html:129–162` opens LIVE scores but closes Details and its nested sections. `insights.js:432–441` hides the selector and basket and wipes its rows while holding. | Pin the owned contract first and show the eight-contract matrix read-only beside it. Retain the pre-fill selection separately. Switching inspection must never change the held contract. |
| P1 · peer strip, account and desk | `app.js:1723–1776`, `held.js:20–41` and `panels.js:381–429,673–677` intentionally require matching records. Valid flat, pending, incomplete and stale states are handled differently. Wider agreement has no equivalent 12 s age cap. | Keep two named sections. Show source, actual other member, direction, status and freshness in one. Label wider context separately. Keep one reserved status row on exit. Never turn unavailable into neutral. |
| P1 · commentary and forecast | `commentary.js:191–246` hides the verdict when voice is active and retires the review after about a minute. `index.html:212–227` separates forecast notes and details. | Keep the last closed trade in a permanent history rail, show which surface owns the current explanation and distinguish current evidence from the exit controller. Avoid two contradictory imperative verbs. |
| P1 · navigation and persisted preference | `insights.js:25–29,688–739` adds a dropdown to existing shortcuts. Hidden destinations are disabled. Original view is stored locally. The menu cannot recover every missing destination. | Retain familiar shortcuts and add sticky direct links for LIVE, factors, books, price, positions and review. Every link lands on a visible heading or reason, expands the necessary ancestors and returns focus. Show a persistent “scores hidden by view” indicator. |
| P1 · apparent health can be misleading | `dashboard-health.js:216–236,277–301` accepts a folded call containing a badge as painted. It increments six numeric from the computed mask. The separate held and viewport checks are valuable. The folded check alone does not validate the badge text, value, identity or visibility of every factor. | Count data, correct DOM text, not hidden, intersecting viewport and stable dwell separately. Assert side, strike, source, version, freshness and exact value. A hidden factor may count as computed only. |

**Important distinction.** A feed interruption properly invalidates a price. The layout jump is avoidable. Give each panel one of live, waiting for history, insufficient data, stale, conflicting, not applicable, paused or failed. Retain the title and geometry. Use “last seen” only with the old timestamp and a visibly inactive state. Show a zero only when the model truly computed zero.

## 3. Critical score findings for Claude

### 3.1 The headline is a second model

`insight-model.js:383–405,411–505` implements version 3. It averages the available counted inputs on a −100 to +100 scale, requires three, and changes state at ±20. There are up to six inputs while flat and nine while held. Win chance and target-before-stop are shown with zero weight. It is correct to tell the reader they are excluded. The six original ideas, however, are compressed into one vote. That vote uses **net divided by coverage from just 25 points**, including an ungraded assessment. It discards the grade's uncertainty and confirmation tests. The other inputs include the premium forecast, market conditions, side-now, wider books or peers, Side Watch, premium resilience, desk readings and a text-parsed forecaster lean.

A fraction of available opinions is being presented in the language of a decision. A green value can be produced by a thin, correlated subset. The denominator changes from frame to frame, so the badge can improve simply because an opposing input disappeared. `callState` also maps all central readings to “TAKE CHEAPER” when flat. A directional tie is no evidence that a bid will fill or that the option is cheap. The `cheaper` helper at `insights.js:129–134` displays a recent best bid for the side and strike. It never computes a price at which the trade has positive expected value.

**Observed arithmetic of the 11:06:54 put, 24 December.** The saved **version 2** fill call was +39.1 on 4 of 9 readings.

| Component | Recorded input | What it meant |
|---|---:|---|
| Six-factor evidence | +0.016 | AVWAP +10.00, stocks −0.44, queue −8.56, OI 0.00, structure +0.13, seller unavailable. Net +1.13 on 72.80 covered, ungraded. |
| Market conditions | −0.200 | Opposed. |
| Side now | +0.750 | Broad side signal. |
| Side Watch | +1.000 | Broad side signal. |
| Mean × 100 | **+39.1** | Favourable, despite a major conflict and no verified post-fill exit yet. |

The two broad signals supply +1.75 out of a signed total of roughly +1.566. The trade was bought on a pullback rule. The call was recorded at the fill and did not cause that purchase. `session_evidence.cjs:146–169,375–398` and `insight-model.js:704–721` distinguish observer data and stages. On the 24th the other fill calls were −39.6 on the ₹20,810 winner, +51.2 on the ₹13,338 winner and −38.5 on the ₹2,054 loser. Each direction had one win and one loss. The two favourable fills together earned **−₹125.57**, the adverse pair **+₹18,756.65**. Four observations cannot establish a reverse signal. On the 23rd the fill records have no stored call. Version 3 changes held forecast matching. None of these results measure its real-world performance.

### 3.2 Direct checks against the current JavaScript

I evaluated the actual exported pure functions of `insight-model.js` in isolation. These are boundary inputs for code verification. No saved market sequence was run through the model.

| Reproduction | Returned now | Why it matters |
|---|---|---|
| Select 25400 PE with score null, net 0, coverage 25, essential false, pending and depthShort true. Set voice.now side PE, score 3. Side Watch puts clear, same date, made 180 seconds before publication. | TAKE +58.33 from 3 | A 3-minute-old reading is accepted under the 200-second test. The call checks neither pending nor essential nor exit capacity. Each feature needs a stated horizon and a relevance test. |
| Use the same inputs held, one conductor peer against, no wider vote. Then add one wider agreement and zero wider disagreements. | HOLD · WEAK +18.75 becomes HOLD +68.75 | The headline silently swaps populations while the actual peer is still against. No independence or freshness check occurs inside that reader. |
| Same flat case without Side Watch. Supply a single same-side forecast row, strike **25100**, tag exe, up 0.5, down 0.1. | TAKE +58.33 on **25400** | `423–428` falls back to any same-side executable strike while flat. A strike-specific premium prediction is transferred to a different contract. Require exact contract identity, or show the forecast separately with its own strike. |
| Declare pair members Pullback and Opening range. Source apex_edge, 25400 CE, day’s matching key, t_in 10 and published_s 12. Give alignment.expected only noise_brk and a matching valid 25400 PE against row for that book. | `peerView` says **complete**, 1 of 1, Breakout against | `101–155` validates members for Summit and otherwise trusts a declared expected list. `app.js:1752–1757` checks a two-member list in a different helper. A contradictory pair payload should be unavailable, with a roster mismatch. This is a defensive defect. The 24th logs showed the genuine other peer. |
| Same key, previous valid green at t=1. At t=2 give null, then independently try valid red. | Returns previous green with held=true for the null case. The valid red replaces green immediately. | `520–528` bridges missing readings only. `insights.js:63–75` withholds the age until over two seconds. This is no protection against valid-to-valid flipping. A retained call can also be displayed with a newer quote or coverage number. |

Additional issues to correct together:

1. **Separate observation and execution.** From 24 December `insight-flows.js:243–272,337–363,1128` accepts a valid top object and quantity for its new size test. `insight-research.js:86–103` creates a top object even for partial depth. `insights.js:394–405` accepts positive top depth in sweep mode. `insight-research.js:986–996` correctly withholds a sale result without full coverage. Keep the directional evidence visible. Call the first test “fresh bid observed”. Show exact units covered, remaining and sale basis independently. Never label unknown depth as confirmed short. `insights.js:183` currently conflates the two in the tooltip. The first-screen call at 157–165 loses the warning.
2. **Do not let wider sentiment impersonate the conductor.** `insight-model.js:443–450` prioritises the wider feed and falls back to actual peers. `apex/engine/agree.py:21–51` permits recent entries even after sale for up to 600 seconds from entry. A book that has exited must never appear as a currently held peer. On 24 December the sole other member was neutral in all **4,640** matched held rows. That is meaningful information. Show “Pullback owns · Opening range flat · 0 for / 0 against / 1 neutral” or the reverse. Pending should be separate. Restore old multi-member denominators only for actual older policies.
3. **Do not mix sources or clocks silently.** The observer clears ancillary data while flat and refreshes it while held. The browser polls independently. `session_evidence.cjs:146–169` accepts named payloads under different age tests, including an unbounded backward age for matching agreement. `insight-model.js:452–479` reads side, premium, desks and even English words in the lab text. Publish typed signed values with instrument, as-of time, horizon, observation ID and invalidation reason. Freeze the entire contribution vector and provenance together. Only the matching authoritative snapshot should populate a historical call. A tab estimate should be named separately.
4. **Correct the record.** `insights.js:77–127` keeps the first counted call on that browser, then updates its win flag. `insight-model.js:533–545` can use fill or a later first observation. Never describe either as a pre-entry recommendation. Distinguish pre-trigger, fill, late first, decision and close. Preserve ungraded and excluded cases and versions. Include cash results, mean and median loss, maximum adverse move, observation count and applicable cost basis. A hit rate alone can reward a strategy with a few very large losses.
5. **Make the UI honest about conflict.** The six rows bound net points and include inside-row conflict. The headline reuses price direction, option pressure, Side Watch and forecasting through multiple pathways. Correlation is plausible and not a measured estimate of the amount of duplication. Assign ownership of primitive evidence, trace shared inputs and remove repeat votes. Show disagreement without counting every description of the same move as a new confirmation. Direction should use one fixed scale. A rounding edge such as +19.6 can display +20 while remaining amber under the unrounded rule. Show one decimal near thresholds and the actual rule state.

## 4. Original requirements, implementation and remaining work

| Idea | What really exists | Where it falls short and how to verify the repair |
|---|---|---|
| 1 · AVWAP | `insight-levels.js:589–605,715–751,797–832,1019–1096,1275–1303` handles four mirrored pairs, futures, session and swing references and an ordered 15m → 5m → 1m sequence. Nearby equal levels are deduplicated. A rolling indication and a completed chart event are distinguished. | The overall basket and exact strike confirmation are different. A sampled candle cannot prove every exchange print stayed below yesterday's line. The entire held sample stayed pending. Display each stage as passed, failed, waiting or unobservable, the anchor date and time, samples covered and exact missing prerequisite. Keep current day, prior two session opens and genuine per-contract pivots independently visible. Verify wick above the line, an intraminute gap, missing previous expiry, rolling ATM and a confirmed opposite direction. Do not silently loosen the owner's full-candle requirement. |
| 2 · 50 weighted stocks | `insight-stocks.js:520–552` already ranks weighted support, drag, sector concentration and reversals. There are separate 60/25/15 allocations for the latest minute, prior four and prior ten. | “50 mapped”, fresh symbols, actual scored weight and usable history are different. A positive quality stock row is no guarantee all 50 contributed. Put fresh count, weight coverage, largest positive and negative points, top-three concentration and missing leaders in the visible strip. Verify as-of constituent weights, missing heavyweight, stale candles and direction inversion on a put. No full-50 uptime claim follows from the logs used here. |
| 3 · bids, asks and execution | `insight-flows.js:187–223,340–365,392–435` uses own queue 40%, other premiums 35% and futures 25%, excluding the selected leg from peer contributions. The target needs its own history. | Signed and unverified price responses can both contribute. A queue vanishing is consistent with cancellation, trades or a repricing. Orders are not unique people. Identify confirmed aggression, replenishment, unexplained depletion and unknowns separately. Pair directional flow with the account's actual sale capacity and spread. Test large cancellation with no prints, genuine hit and reload, quote gap, insufficient depth and ATM roll. |
| 4 · OI and trapped writers | `insight-flows.js:497,570–637` matches a 21-strike area, tracks coverage, nets offsets and reports several windows. | A build-up label is a price/OI convention. No participant identity, hedge or forced exit is observed. Show expiry, matched strikes, OI timestamp, matched quantity, pressure location and contradiction. Require subsequent behaviour before upgrading “pressure possible” to “consistent with covering”. Identical offsetting changes, a moving centre and a stale poll must not manufacture direction. |
| 5 · dynamic support and resistance | `insight-levels.js:118,222–253,328–350,403–451,527–544` includes decayed holds, failures, half-weight timeouts, response, distance, and depth of testing. It has a 2,700 s observation horizon and 900 s decay constant. | Score strength is a heuristic, not a calibrated probability. Show nearest relevant support and resistance in underlying and premium units, age, tests and failures, change in strength and remaining room after spread and fees. Keep untested distinct from broken. Show whether a previous AVWAP or OI level supplied the same evidence. Verify distance approaching zero, an old defence, a fresh breach, a retest and collapse of duplicate levels. |
| 6 · short-option risk | `insight-flows.js:952–1043` compares matched wings, removes common IV change, tests fixed versus moving smile assumptions and avoids a second vote for an iron condor using the same legs. | Eight points describe relative volatility pressure. They do not identify a seller portfolio, its margin, fear or hedge. A displayed quiet zero can also reflect conflicting smile assumptions. Show observations, possible exposed structures, alternative explanations and the next confirming event. Preserve opposing smile estimates in the summary. Verify parallel IV lift, a skew change, stale vega and one missing wing. |
| 7 · one useful judgement and review | `insight-model.js:48–81,383–545` supplies two scoring layers. `held.js:27–39` compares pre-trigger and current points when available. `insights.js:557–571` gives compact status. | Present one signed evidence balance with covered weight, price and execution risk beside it. Show two leading reasons, the strongest contradiction and the next observable change. Judge decision quality from information available before the trigger and report outcome separately. A winning trade can be poorly supported. A losing trade can meet the process. Test all four combinations plus unknown. |
| Conductor and navigation | Peer strip, wider panel, top shortcuts, panel dropdown and original-view recovery exist. | Separate the exact roster from the wider universe and persist the layout through waiting states. Test wrong roster, unknown peer, pending, flat, same-side other strike, wrong expiry and reconnect. Make direct jumps available even if the destination is waiting. |

**The six microstructure formulas.** `insight-research.js:791–886` treats Kyle impact and Roll spread as diagnostics with conditions, square-root cost as sensitivity, and marks the execution schedule, dealer inventory and informed-trader models unavailable where their assumptions cannot be supported. That restraint is correct. Do not turn an estimated impact, a spread proxy and the same measured spread into three independent votes. For the buyer, prioritise what fraction of the position can be liquidated, at what average price, how stable that estimate is and what moved it.

## 5. What was bought, what was sold and what the records support

### 5.1 Reconciliation before judging strategy

I enumerated all 48 dated `data/paper/YYYY-MM-DD.json` files from 17 October through 24 December, every book's closed trades list in those ledgers, and 46 corresponding daily trade exports. `apex/engine_main.py:1311` sends the chosen book to `apex/engine/paper.py:2940–2952`. Of the 46 exports, two were empty and 44 contained 318 rows. All 318 were matched in order at daily book level on times, side, strike, rule prices and rule P&L, then checked against available CSV columns for expiry, quantity, prices, reason, explanation, peak, quote, futures, account prices and charges. No compared fields differed in the chosen matches. All 318 rule gross calculations reconciled within two paise.

Identical daily sequences occur in multiple books. I used a matching conductor where available, otherwise matching RAW, otherwise first exact sequence. `csv_match` marks every matching book, so **do not sum the flagged rows**. The index shows alias counts. Five rows had at least one differing ancillary field across the alternatives. 194A suppresses the three ambiguous minima on 18 November rows 2 and 4 and 3 December row 2. The daily export supplies the reason on 21 October row 32 and peak on 11 December row 3. A matched alias does not establish its historical ownership.

Two dates have no daily trade export. 194A lists the candidate histories for 2 and 9 November separately. Three non-account snapshots on 2 November still contain open positions. There is no imputed exit. The ledger does not represent trades absent from saved ledgers, manual brokerage transactions or rejected signals.

| Population | Rows | Wins | Losses | Flat | Comparable result |
|---|---:|---:|---:|---:|---|
| All dated book rows, including duplicates | 51,122 | 22,655 | 28,353 | 114 | Mixed purposes and bases. No combined portfolio return. |
| Daily exports through 22 Dec | 310 | 123 | 186 | 1 | +₹104,292.50 at source prices, gross only |
| Daily export 23 Dec | 4 | 2 | 2 | 0 | +₹5,083.38 after ₹1,107.87 model fees |
| Daily export 24 Dec | 4 | 2 | 2 | 0 | +₹18,631.08 after ₹1,320.67 model fees |

Only 470 of all book rows carry the account-fill flag. Their recorded net reconciles with (sold − paid) × quantity − fees within ₹0.02. I found no within-book consecutive capital step discrepancy above ₹0.02 where calculable. This tests internal arithmetic, not pricing realism. The 2,315 gap flags and four stale-exit flags across books warrant filtering. The first row of a day has no prior close within that book/day for this test. An older gross line must not be restated as after-cost profit. An arithmetic sum across resets is not a compounded return.

Doc 193 §1–3 uses 23,332 different trades and 13,281 losses under a research selection. That denominator is not the raw ledger and is not the account. Its conclusion about random entries is a hypothesis to check within each setup, cost basis and regime. This audit does not reproduce its research or grant it authority over individual trades. The prior Doc 191 §5 describes four fixes dated 28 December. The code has that date at `config.py:1073–1077`. These records precede it. Even Doc 191's reported 1 December example got worse with the changed range. Correctness and profitability require separate evidence.

### 5.2 Which account actually traded

`apex/config.py:731–737` dates the pair policy to 24 December by default. The 23rd includes a Breakout trade. From the 24th the pair follows Pullback (`apex_edge`) and Opening range (`spot_orb45`) with Pullback first on a tie. `apex/engine/conductor.py:1941–1972,2018–2029` describes the one-position account, source exits and the separate policies. The live pair does not turn the dashboard's votes into an admission or exit rule. A red call alongside a purchase is therefore possible by design. Changing the display will not by itself change trading results.

`paper.py:1659–1751` handles print after trigger, lapse, delay and exceptions. `conductor.py:963–989` obtains an affordable account buy. `truefill.py:61–130` can use a visible sweep, a fresh touch or a source print. `paper.py:1845–1880,2097–2112` keeps source excursions and rule prices separate from the account sale and costs. This distinction is essential when diagnosing “it hit a profit target on the screen” or “the stop cost more than ten percent”.

| Day · entry IST | Position | Paid → sold per unit | Buy / sale basis | Gross ₹ at account prices | Charges ₹ | Paper net ₹ |
|---|---|---|---|---:|---:|---:|
| 23 · 09:24:01 | 25450 CE × 520 | 174.0125 → 154.1188 | sweep / sweep | -10,344.75 | 241.87 | **-10,586.62** |
| 23 · 09:33:48 | 25400 CE × 520 | 171.5500 → 208.3875 | sweep / sweep | 19,155.50 | 295.48 | **18,860.02** |
| 23 · 10:22:22 | 25450 PE × 585 | 182.5500 → 165.6056 | touch / sweep | -9,912.50 | 281.35 | **-10,193.85** |
| 23 · 14:16:55 | 25500 CE × 650 | 147.9250 → 159.1450 | sweep / sweep | 7,293.00 | 289.17 | **7,003.83** |
| 24 · 09:28:57 | 25500 PE × 715 | 135.7000 → 165.2500 | touch / touch | 21,128.25 | 317.81 | **20,810.44** |
| 24 · 10:00:13 | 25450 PE × 780 | 149.9000 → 167.4500 | touch / touch | 13,689.00 | 350.70 | **13,338.30** |
| 24 · 11:06:54 | 25400 PE × 845 | 154.0615 → 138.5192 | sweep / sweep | -13,133.25 | 330.62 | **-13,463.87** |
| 24 · 11:45:59 | 25350 CE × 845 | 138.6000 → 136.5500 | touch / sweep | -1,732.25 | 321.54 | **-2,053.79** |

Four trades used sweeps on both legs. Two used touch then sweep, two used touch on both legs. All four touch buys reported no book frame passing timing checks. Both touch sales reported no frame covering the full position under timing checks. The two 24 December winners therefore have less execution evidence than their apparent precision suggests. A touch may be better or worse than a real fill. The broker's order and fill identifiers are absent.

### 5.3 What happened between entry and exit

I matched each of the eight positions to existing observer output by contract key, exact fill timestamp, source book, side, strike, units and recorded holding interval. For a price row I required a positive bid sweep, numeric observer net, matching contract and quantity, post-fill quote and depth timestamps no later than observation, receipt by the logged validity deadline and before the ledger close. The observer uses modelled sale charges and a recorded entry basis. See `insight-research.js:226–257,976–992` and `apex/session_evidence.cjs:384–398`. This left 2,103 and 2,701 usable rows. Two raw numeric marks, one on each date, failed the stricter screen. Repeated samples may share a quote. No marks were interpolated.

Values below are **estimated net rupees for selling the entire position** at observed bids. Times are seconds since the recorded fill. The final column is the largest internal gap between retained observations, excluding the wait before the first and after the last. First available is not time zero. An observed high is an ex-post upper reference among retained marks. It is not a captured price or a recommended exit.

| Day · entry | Usable / matched | First estimate | First negative | Worst observed | Best observed | Gap |
|---|---:|---:|---:|---:|---:|---:|
| 23 · 09:24:01 | 261 / 449 | 484 @ 4.4s | -813 @ 5.5s | -10,142 @ 435.4s | 3,459 @ 30.5s | 6.4s |
| 23 · 09:33:48 | 479 / 768 | 533 @ 1.4s | -674 @ 44.6s | -6,960 @ 302.5s | 17,932 @ 757.3s | 6.4s |
| 23 · 10:22:22 | 1267 / 2137 | 546 @ 1.1s | -333 @ 17.1s | -9,912 @ 2,142.1s | 14,764 @ 373.1s | 21.5s |
| 23 · 14:16:55 | 96 / 146 | 507 @ 1.6s | -613 @ 2.1s | -1,621 @ 28.1s | 7,987 @ 92.1s | 4.1s |
| 24 · 09:28:57 | 611 / 1000 | -135 @ 0.8s | -135 @ 0.8s | -7,592 @ 78.8s | 19,390 @ 1,008.7s | 22.4s |
| 24 · 10:00:13 | 913 / 1591 | -23 @ 0.8s | -23 @ 0.8s | -8,032 @ 379.8s | 27,828 @ 1,247.9s | 14.0s |
| 24 · 11:06:54 | 131 / 234 | -859 @ 3.7s | -859 @ 3.7s | -13,120 @ 233.7s | -791 @ 13.7s | 7.3s |
| 24 · 11:45:59 | 1046 / 1815 | -445 @ 1.4s | -445 @ 1.4s | -10,598 @ 1,021.6s | 7,645 @ 133.0s | 13.9s |

### 5.4 Every recent trade examined individually

**23 Dec, 09:24:01 · Breakout CE · −₹10,586.62.** The saved trigger was an upside break to 25,493 outside a 25,352–25,485 range. The first priced sale was profitable. The first red estimate followed just over one second later. The observed best was about +₹3,459 at 30.5 seconds. 241 of 261 retained marks were below zero. Futures ultimately lost 28.8 points. The book recorded COUNCIL FWD_TRAIL. A ₹1.94 improvement versus the trigger print already occurred. Investigate failed acceptance above the broken boundary and loss of bid support after the first push. A more patient limit cannot explain away the subsequent decline.

**23 Dec, 09:33:48 · Pullback CE · +₹18,860.02.** A 93-point impulse retraced about half. This trade suffered about ₹6,960 of observed heat around five minutes and 243 negative marks out of 479. Futures ultimately rose 66 points and the book took its premium target. This is the control for any new early-loss rule. Ask whether the impulse origin remained intact and bids recovered, using contemporaneous evidence. A lower bid touched later is not proof the same order would have filled and survived.

**23 Dec, 10:22:22 · Opening range PE · −₹10,193.85.** Spot 25,357.6 was only 0.2 below the recorded low. Nevertheless the put did run. The observed sale reached +₹14,764 around 6m13s and the premium later hit its hard stop about 35m43s into the trade. That is an observed-high-to-final swing of about ₹24,957. The rule high was about 13.1%, short of the 18% lock shown on the following day's opening-range winner. Price improved ₹0.15 versus trigger. Prioritise a test of range re-entry, adverse flow and loss of *net executable* profit together. Compare against the following day's almost identical break distance. Reject the assumption that a small break itself caused this loss.

**23 Dec, 14:16:55 · Opening range CE · +₹7,003.83.** Spot was 0.6 above the range high. The account paid ₹2.075 above trigger, the largest positive difference of the eight. It was below zero by the second usable observation, fell to about −₹1,621 and booked near 25,500. No six-factor grade was available for the entire held trade. A compulsory grade or a tight chase cap would have endangered a winner. Ask what nearby level allowed a timely exit.

**24 Dec, 09:28:57 · Pullback PE · +₹20,810.44.** A 77-point downward impulse retraced 51%. At fill AVWAP, stocks and queue all opposed the put. The old call said away. Net was −₹135 at the first usable mark, positive by 2.9 seconds, then about −₹7,592 after 79 seconds. The trend eventually resumed, futures fell 53 and the premium target fired. Both legs are touch estimates. Preserve this as a counterexample to an automatic red-score veto and to the idea that the first profitable quote confirms success.

**24 Dec, 10:00:13 · Opening range PE · +₹13,338.30.** The recorded break was also just 0.2 below the range. Observed net dipped to −₹8,032 before reaching +₹27,828. The stamped exit says the lock armed at +18%, then price fell 10.1% from the best premium. The approximately ₹14,490 difference between observed high and booked profit is a real diagnostic, not all recoverable. The trade illustrates the cost of allowing a runner room. Compare the existing lock, an invalidation-sensitive lock and false early sales on equivalent runners. Both legs used touch prices.

**24 Dec, 11:06:54 · Pullback PE · −₹13,463.87.** The 61-point impulse retraced 51%, close in shape to the early winner. Yet at fill queue contributed −8.56 against +10 from AVWAP. Seller pressure was missing. The first clean estimated exit was already −₹859 at 3.7 s. **All 131 usable marks were negative**. The best was still −₹791. The source peak was only ₹0.15 per unit versus an entry spread of ₹0.40. Futures rose 26.8 points against the put. The entry delta alone projects roughly −₹14.90 of its ₹15.54 per-unit gross decline. The recorded premium stop triggered. Buying ₹0.088 below the signal print did not compensate. Test whether the break of the pullback actually resumed, the opposing premium weakened and the held-side full bid improved before paying. The fill-time contradiction can diagnose a trade, but cannot be retrospectively moved before the trigger.

**24 Dec, 11:45:59 · Pullback CE · −₹2,053.79.** A 67-point impulse retraced 50%. The old call said away. Estimated net was negative at first, reached only +₹84 by the end of the first minute, then peaked around +₹7,645 at 2m13s. It fell to approximately −₹10,598 around 17 minutes before recovering to a smaller loss at the 30-minute time exit. The observed high-to-final swing was roughly ₹9,699. Test a failure-to-extend condition tied to a lost bounce level and weaker executable bid, with recovery controls. A compulsory 10-minute exit lacks support from these observations. This was neither a continuously flat premium nor an entry that never offered a profitable mark.

## 6. Can this be solved by buying cheaper?

**There is room to improve execution measurement. A spread discount alone is too small to explain most losses.** In the 310 gross export rows, 182 of the 186 losses required more than a full contemporaneous displayed spread to break even at the same exit and size. Among older directional outcomes with a positive trigger print, 79 of 170 losses and 56 of 117 wins paid above it. Thus 46.5% of those losses and 47.9% of those wins had that property. These are conditional descriptions of a changing set of books. They do not establish causal equivalence or an optimal price rule.

All four recent winners paid above the recorded trigger **print**. All four losers paid at or below it. The earlier winner at 14:16 paid ₹2.075 over its print. Screening out that difference would classify it as suspect. The later loser at 11:06 paid below its print and would pass. A trigger print can come from the opposite side of the spread, be stale or represent too few units. Doc 193's new trigger bid/offer and lapsed-signal logging at `paper.py:1709–1712` is a step forward. Collect this prospectively and preserve the quote ladders and fill clocks. Do not backfill earlier trigger offers with the entry quote.

| Day · entry | Entry bid / offer | Paid − trigger | Paid vs bid ₹¹ | Needed discount / break-even buy² | F³ | Initial delta component | Other move | IV change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 23 · 09:24:01 | 173.6 / 173.9 | -1.938 | 214.50 | 20.359 / 153.654 | -28.80 | -15.81 | -4.08 | -0.09 |
| 23 · 09:33:48 | 171.2 / 171.55 | 0.650 | 182.00 | — | 66.00 | 36.04 | 0.80 | -0.19 |
| 23 · 10:22:22 | 182.15 / 182.55 | -0.150 | 234.00 | 17.425 / 165.125 | -17.70 | -10.12 | -6.82 | -0.14 |
| 23 · 14:16:55 | 147.65 / 147.9 | 2.075 | 178.75 | — | 19.95 | 10.67 | 0.55 | -0.07 |
| 24 · 09:28:57 | 135.35 / 135.7 | 0.700 | 250.25 | — | 53.00 | 27.98 | 1.57 | 0.01 |
| 24 · 10:00:13 | 149.5 / 149.9 | 0.350 | 312.00 | — | 30.05 | 16.98 | 0.57 | 0.33 |
| 24 · 11:06:54 | 153.65 / 154.05 | -0.088 | 347.75 | 15.934 / 138.128 | -26.80 | -14.90 | -0.64 | -0.20 |
| 24 · 11:45:59 | 138.25 / 138.6 | 0.000 | 295.75 | 2.431 / 136.169 | -6.55 | -3.55 | 1.50 | 0.03 |

¹ Paid less displayed best bid, multiplied by quantity. A scale estimate before charges. The bid may not cover that quantity. It is neither an executed exit nor automatically avoidable slippage.

² For losses, required discount per unit = −net / quantity. Hypothetical break-even buy = paid − discount. Both hold the sale, quantity and fees fixed and use hindsight. Changing an all-in entry can change affordable lots, fees, later exits and the sequence of trades. The exact alternative is unknowable from these rows.

³ F signs the recorded futures move positively for a favourable move. The initial delta component uses the signed entry delta × the **raw** futures move. Other move is sale − buy − that component. The last column is the difference of the stored IV observations in their original units. Delta changes, nonlinear payoffs, elapsed time, volatility, basis, spread, stale quotes and mark timing all live in the residual. No causal percentage is assigned to theta, gamma, vega or an individual seller.

### The three distinct costs

- **Immediate red.** An option bought at or through the ask is being valued for resale on bids. At 11:06, ₹154.0615 paid against ₹153.65 bid implies roughly ₹348 of friction for 845 units even before charges and any depth walk. The first usable net estimate was about −₹859. The rest cannot be assigned entirely to fees. There was a 3.7-second observation gap and potentially different available bids.
- **Lack of follow-through.** The same trade's model fees were ₹330.62, while account-price deterioration was ₹13,133.25. Improving a tick or a spread cannot explain the adverse underlying move. Track whether the option bid responds when the underlying breaks in the intended direction. A rising last print or an ask alone is insufficient.
- **Giving back gains.** A favourable move that reverses while the book waits for a target, high activation level, lock or time exit can erase much more than the original crossing cost. Separate the decision time, first eligible sell quote and booked exit. Record peak net and current net together, with ages and quantities. No peak is treated as automatically realisable.

### A defensible price question at the trigger

For the full affordable quantity Q, define B as the average visible bid for selling Q and A as the average visible offer for buying Q. Show **cash hurdle = Q × (A − B) + buy fee + estimated sale fee**. Show an incomplete result if the ladder cannot price Q. Calculate the hurdle on current evidence and distinguish it from the older source-rule return. An opportunity can have positive directional evidence and unattractive execution simultaneously.

For a possible better entry, compare current full ask with a predeclared marketable limit and a passive price under the same setup. The passive price must remain marked unfilled or partial unless queue and trading evidence support it. The [NSE derivatives trading system](https://www.nseindia.com/static/products-services/equity-derivatives-trading-system) describes price-time matching and partial fills. The [NSE explanation of impact cost](https://www.nseindia.com/static/products-services/indices-impact-cost) explains why order size matters beyond the best quotes. The latter is a concept reference, not an estimate for this option.

A modelled maximum acceptable premium could be the largest price P at which a prespecified conservative estimate of future **full-quantity bid proceeds**, net of sale charges and a forecast-error allowance, still exceeds Q(P) × P plus buy fees. Recompute Q(P) by the existing all-in rule at each price tick. Forecast the actual exit policy at a defined horizon from information available then. If the training support, quote ladder or calibration is missing, print **“No defensible price estimate”**. Never convert the current bid into a forecast. The counterfactual must include missed winners, partial fills, adverse selection and the later positions displaced by waiting.

## 7. What to investigate before changing any trading rule

### The recorded controls

Of 186 earlier gross losses, 164 finished with adverse futures movement. Six of 123 gross winners also finished against. Endpoint direction helps explain realised results. The final futures price cannot be an entry feature. Among the older losses, 65 showed at least +5% at the source-price high, 24 at least +10%, and two at least +20%. Among the winners, 117, 90 and 43 reached those respective thresholds. The 65 and 24 counts overlap. An excursion is never a full-depth exit.

After excluding ambiguous historical minima, **66 of 71** earlier winners with usable minima had negative rule-price excursions. **35 of 71** reached −5% or worse. Of 99 older losses with usable minima, 98 went negative and 86 reached −5% or worse. These samples omit 52 winners and 87 losses. Do not generalise the rates to the missing cohort. All four recent winners also went negative in the observation windows. A narrower stop may help some losers and harm some winners. There is no proof of a loss-free intervention.

### Proposed tests, in order of evidence value

| Question | Predeclare the observable event | Controls and falsification |
|---|---|---|
| A · Did the pullback actually resume? | Freeze the impulse origin, retracement, local turning point and direction before the signal. At the decision record whether the underlying reclaimed the turn, the held-side size-adjusted bid improved and opposite-side premiums weakened. Distinguish conflicting signals and incomplete evidence. | Contrast both 24 Dec puts and the 23 Dec call. The earlier put winner also had poor queue points. Reject a queue-only filter. Measure winners missed and whether the confirmation merely purchases the same premium later and dearer. |
| B · Was an opening-range break accepted? | Store original high/low, distance normalised to prevailing range noise, persistence beyond the line, retest, bid response and range re-entry. Use the range known at the decision. | 23 Dec 10:22 and 24 Dec 10:00 both broke by 0.2. A penetration cutoff alone cannot separate them. Verify that exit invalidation is observed before the loss, not inferred from the later close. |
| C · Was a once-profitable trade invalidated? | From post-fill records only, follow high-water net bids after fees, current executable net, available quantity, failure of the underlying level and adverse response. Compare one simple precommitted invalidation rule against the current controller and the existing `pf` alternative. | Include both runners and losing reversals. A source premium peak is not the account high. Preserve the original if missed upside and additional costs offset saved losses. Never optimise on the four examples. |
| D · Was waiting cheaper? | At each eligible signal preserve the full quote, queue ahead, quote age, underlying and opposite premium, decision latency and first acceptable opportunity. Analyse each proposed limit from its placement time only. | Report all signals. Include no-fill, ambiguous, partial, missed target before fill, worse later entry and winners that left without filling. No full fill from a touched price. |
| E · Do sellers under pressure add independent evidence? | Record cross-strike repricing above quoted uncertainty, same-expiry OI changes with economic timestamps, weakness on the other side and underlying level acceptance. Attribute each primitive once. | Compare against the same setup after controlling for direction, volatility, expiry and liquidity. Require incremental results on held-out dates. Do not infer who traded from aggregate OI. |

All five are research proposals. None was run, promoted or used to remove a trade. Preserve the owner's all-in rule, avoid blanket clock exclusions and retain existing champion and shadow assignments. No intervention can guarantee all winners survive. The relevant test is whether the loss avoided remains larger than missed upside and extra costs across genuinely unseen opportunities.

## 8. What the operator should see

Preserve the familiar dashboard. Keep the first screen stable. Put the contract, position owner, evidence completeness and price reality in a fixed band above the deep panels. Use text, sign and colour together. Keep long explanations available without requiring a jump to another screen.

**Worked example using the 11:06:54 fill snapshot, without future facts**

> **25400 PE · 845 units · Pullback owns · Opening range neutral**  
> **Evidence unresolved · +1.13 points on 72.80 covered · 5 of 6 observed**  
> The pullback followed a 61-point fall and retraced 51%. The AVWAP basket supports the put by 10 points, but order flow opposes it by 8.56. Stocks are slightly against, OI contributes zero, structure adds 0.13 and seller pressure is unavailable. The ordered anchor confirmation is pending. Broad direction favours the put, but the option has yet to show a verified full-position post-fill sale. The paper buy was ₹154.0615. The displayed top bid is ₹153.65. Watch for a fresh bid covering all 845 units and evidence that the decline has resumed. The source book still controls the stop and exit.

At the later 3.7-second sample, show the updated **estimated sale at ₹153.465 average, net −₹859**, with its timestamp. The eventual hard stop and final loss belong only in the review. Do not display facts from the later observation in the entry explanation.

| Persistent area | Minimum content |
|---|---|
| Position | Source, exact contract and expiry, quantity, buy basis, actual exit owner and next rule condition. |
| One evidence balance | Positive and negative contributions, unknown weight, covered points and largest conflict. If coverage is 72.8, there are 27.2 unknown points. The simple uncertainty bounds here are −26.07 to +28.33. This is a missing-information bound, not a statistical confidence interval. |
| Six factors | State, signed contribution / budget, coverage, fresh timestamp, change since pre-trigger and a short reason. Preserve separate values for missing, observed zero and withheld conflict. |
| Price and risk | Full bid availability, units short, spread, fee hurdle, cash if sold, peak after charges, giveback and distance to the actual rule stop. Never blend a historical best with a live price. |
| Books | Conductor peers by name, then wider sentiment with a distinct population and observation age. |
| Commentary | What caused the order, what supports or contests it now, what would change the reading and what controls the next action. Distinguish descriptive evidence from a validated recommendation. |
| Review | Pre-trigger quality, fill quality, price path, exit decision, actual paper result and evidence gaps. Keep separate outcome and process labels. |

## 9. Claude handover and acceptance gates

**First patch.** Fix wrong-strike fallbacks, roster validation, cache invalidation, stale top call, depth wording and retained-age disclosure. Add tests for each direct reproduction in §3. No order path needs to change. Keep the legacy call and its recorded version available for audit.

**Second patch.** Stabilise the layout. Retain the headings and panel order across flat → pending → held → review → flat, stale → recovered, tab sleep, reconnect, expired observer, slow machine, original view and narrow screens. At typical desktop and mobile widths capture both DOM values and screenshots. Record minimum visible dwell, displacement after an update, time to recover, and the clicked panel's final position. No blank heading, disabled dead end or old trade text under a new identity. The performance test must include engine step and publication p50/p95/p99/max, recorder drops and queue backlog against an unchanged baseline. These are future acceptance checks. I did not run a load test.

**Third patch.** At each publication retain a versioned, immutable evidence snapshot with per-input origin, quote/depth clocks, as-of stock weights, contributing contract, covered quantity, pending cause, unknown vs opposed, display version and explicit invalidation reason. Do not add blocking IO to the tick path. Match pre-trigger evidence by when it was available, including delivery time. Do not silently substitute a fill-time badge or late first observation for missing pre-trigger data. A separate panel should disclose tab versus observer disagreement.

**Only after separate authorisation for strategy work.** Make a frozen full-account baseline with one active position and the same all-in discipline. Evaluate incremental changes separately. Use date-blocked out-of-sample comparisons with purged overlapping holding windows. Group aliases and correlated trades by underlying decision and date. Record every eligible signal, refusal, no-fill, alternative purchase and downstream displacement. Publish daily net, worst day, drawdown, profit concentration, loss count, missed winners, size of preserved runners and coverage by execution basis. Compare full-sweep records separately from touches and unknown fills. Include uncertainty across days and adjust for repeated testing. Do not choose a threshold from these eight trades or claim guaranteed profitability.

### Reproduction checklist without a replay

1. Read `data/paper/trades_YYYY-MM-DD.csv` and match against the dated JSON books using §5.1. Cross-check every record in the companion index. Reconcile source gross and account net separately. Each raw record is keyed by date, book and one-based row. Rule minimum and peak refer to the source entry. Missing numbers remain blank. The fields `result_class`, `entry_context` and `path_class` are mechanical classifications. A “no positive recorded peak” label is evidence about the saved field only.
2. Read `data/evidence/2026-12-23.jsonl` and `2026-12-24.jsonl` directly. `reading` contains net, coverage, numeric score or null, grade, essential, pending. Each detail row contains budget, quality, raw value, contribution and missing reason. Count positive quality for availability. Recalculate sums. Check the four 24 December fill-stage calls and the missing 23 December calls. Reconcile 194B against §1. `sell_mark` counts recorded numeric values before the stricter clock checks in §5.3.
3. Join the recent held windows under §5.3. Read extrema from existing records only. Compare the first usable mark, any negative mark, observed high and recorded close. Do not infer fills at minima. Do not feed any of these rows into an engine.
4. Review `insight-model.js` directly using the boundary cases in §3.2. Independently challenge the presentation defects in §2. The claims about historical browser appearance, broker execution, unobserved moments and future performance remain explicitly open.
5. Return a finding-by-finding disposition with source lines, before/after evidence and regression tests. Preserve the user's original decisions. Any order-affecting change requires its own review.

**Bottom line.** The highest-confidence correction is to make the screen say what was observed, what it means for this exact option and whether the whole position can actually be priced. The strongest trading question is why a setup lost support after a profitable move or failed to attract a bid at all. Those are distinct problems. The evidence is strong enough to prioritise both investigations, and insufficient to promise a profitable replacement rule.
