# 167 · What the LIVE dashboard delivered on 22 December

**Prompt-by-prompt review of Monday 21 December 2026 against Tuesday's running paper dashboard**  
All clocks below are IST. Source baseline for comparisons is `c988723`. Some dashboard corrections from earlier today were already in the working tree. A browser tab, files on disk and an already running Python process can therefore contain three different versions.

## Decision

**The seven-idea build did not pass live acceptance.** The earlier statement that the seven ideas were implemented was too broad. I established that example inputs could create outputs. I did not establish that the live sources would sustain the inputs or that all the agreed information had a visible place on the screen. That distinction directly affected what you saw.

* **The most serious defect was a false time axis.** At 10:22, turns and setups extended to 10:52. All five phase scores and their composite were missing, and 51 of 127 indicators were unavailable. Two prior days supplied 30 extra rows of padding. I reproduced the same counts and timestamp error with made-up data, then corrected the producer and added an independent browser check.
* **The new combined grade really was absent.** In a five-minute cold-start check, 398 dashboard publications produced 796 side evaluations and zero full grades. The maximum covered evidence was 67.39 out of 100. At one separate observation in the warm dashboard, all six factors had numbers, but the call covered only 68.51. Opening more cards could not make the missing evidence appear.
* **Stock mapping and usable data were confused.** Fifty names can be mapped while the independent candle socket supplies no candles. I saw the socket disconnect and change generation while the main feed stayed connected. The browser needs two valid endpoints for each contributing interval. It cannot manufacture 50 fresh returns from a list of 50 symbols.
* **Some features have only a much narrower substitute.** Queue response cannot identify a filled order. One weekly chain cannot measure expiry migration. A change in wing volatility cannot identify a trapped seller. The combined evidence balance cannot measure the probability of a profitable exit.
* **The original agreement was larger than the dashboard.** A historical graph, continuous observation during silence, common-event chart anchors, individual stock AVWAPs, cross-expiry analysis, seller scenarios, opportunity ranking after execution costs and several in-trade warnings still have no complete implementation. These are product gaps even if the data feed is perfect.

No historical market replay, broker action, strategy change, account switch, position-size change, restriction on trading hours, forced restart, deployment or Git push was part of this review. The dashboard is advisory. Changing the display does not change a paper fill. No claim of profitability, absence of latency impact or zero missed ticks follows from these checks.

## 1 · What was on the live screen

At **10:22:31** the paper account was flat. On the running page at [LIVE scores](http://127.0.0.1:8780/#marketEvidence), 20 of 23 top-level sections were visible. Three were hidden. Five jump destinations were disabled including two nested in the LIVE section. Thirteen disclosure controls were closed. The main sections did not share a global opacity or greyscale filter. That does not excuse unavailable data, muted child controls or useful information accessible only after opening a disclosure.

The exact observation below is a single point in time. The separate samples in §2 are time series collected by a read-only client. They are not screenshots of this same instant.

| LIVE component | Observed scope | Call reading | Weighted contribution | Meaning of the shortfall |
|---|---|---:|---:|---|
| AVWAP | 8/8 option marks and futures | +9.09 | +1.00 / 15 | 11 covered points. A price on the screen is different from a complete sequence. |
| Nifty participation | 18/50 matched, 53.22% of index weight at 1m | +15.52 | +1.13 / 20 | Longer intervals and missing names reduce coverage further. |
| Queue response | 6/7 peer premiums | −15.84 | −4.51 / 30 | Visible bid covered only 455 of 1,495 estimated units. A queue reading can exist with insufficient exit size. |
| Open interest | 21/21 matched strikes | +16.03 | +1.92 / 12 | This is one expiry. It tells us nothing definitive about the next expiry. |
| Support and resistance | 6/8 option tests | +4.16 | +0.07 / 15 | A tiny effective contribution. Most of the budget was unobserved. |
| Wing IV | 10/10 IV legs | +15.10 | +1.21 / 8 | This is relative IV movement. Writer identity is unknown. |

The call balance was **+0.82 points**, the ATM put **−3.15**. The call's offsetting evidence measure was **96.11%**. Minor differences in sums reflect rounding. For the call, 31.49 points were unknown. The possible balance if those points all went one way was approximately **−30.67 to +32.31**. The visible bid was short by **1,040 units**. Both the 75-point coverage test and the full-quantity bid test failed. Rounding, rescaling or awarding zeroes for missing inputs would have made the display misleading.

### Every major panel

| Panel or destination | What was visible and what to conclude |
|---|---|
| Who agrees with the trade | Hidden while flat. It compares wider book activity, including recent activity. It cannot stand in for a current Conductor peer vote. |
| Premium held up | Visible. This is an event monitor. A quiet list is possible. An observation file was current at 10:40. Unverified whether every live event was detected. |
| Paper position and four accounts | Visible. The session, quantities, loss and missing cost estimates are detailed in §3. Three comparisons can take exactly the same trades. |
| Conductor books and held-trade changes | Two nested destinations disabled while flat. They need a source position. The entry journal must also have a matched observation to show change. No open position was available to verify real-life alignment during the observed intervals. |
| Trade card | Hidden while flat. The card file also has a held-state flag. An old card is unsafe to present as a new decision. |
| What I would do now | Visible. Existing voice/decision text and the new factor commentary have different input sets. Neither describes a multi-expiry seller stress test. |
| Side Watch | Visible. The legacy two-contract state and newer eight-contract assessment could disagree. The legacy state could persist across a crossing candle. See §5.1. |
| Forecast at a glance | Visible. Forecast context is independent of the six evidence budgets. There is no guarantee that a displayed target implies a profitable exit. |
| Indicator count | Visible container with bad inputs. 76/127 ready and no phase block. This was a calculation failure. |
| Indicator breaches | Visible container with future-dated turns, setup times and durations. Must be invalidated together with the count. |
| Forecast | Visible with supporting details behind disclosures. Does not incorporate every agreed seller, depth and stock scenario. |
| Live-trade commentary | Hidden while flat. It cannot supply the requested continuous flat-market buyer analysis. The LIVE evidence commentary remains the available flat-market alternative. |
| Trigger | Visible. The engine trigger and the advisory evidence grade are separate. A low or absent evidence score is not a strategy veto. |
| Futures trace | Visible. A price trace cannot substitute for a graph of support, resistance and their difference with entry markers. |
| Open-interest money map | Visible at inspection. An earlier UI repair today addressed a renderer exception. A valid-looking money map still depends on position-cost assumptions. |
| Shadow books | Visible. A total of 132 traded books was displayed during the inspection. Its universe is wider than the Conductor pool. |
| Ideas board | Visible. This does not record every rejected opportunity with six contemporaneous scores. |
| Straddle watch | Visible. Premium co-movement is insufficient to identify the two legs of one trader's strategy. |
| Hero contracts | Visible. Ten quoted contracts were present at a separate 10:38 check, two without depth. See §5.3. |
| Open interest map | Visible. Do not count its chain again as a second independent positioning vote. |
| Heavyweights | Visible. This is a short-horizon engine basket. The separate 50-name source feeds LIVE, with actual matched coverage shown there. |
| Paper trades | Visible. The former “HIGHER ODDS” chip obscured the exact target. New copy in §3. |
| Parallel books | Visible. The fixed heading claimed ten books, yet a later live state contained 166 variants. The heading now says “Comparison books”. This set differs from both the four paper accounts and the traded subset. |
| Event tape | Visible. It is a dashboard event list. It is not an archive of continuous six-factor observations. |

“Visible” records presence in the browser. It does not certify the calculation in every cell. The 23 main sections plus two nested destinations are deliberately separated. Visible sections, working feeds, valid calculations and accepted user features are four different counts.

## 2 · Live measurements and their limits

[Aggregate observations and probe details](167_LIVE_UI_MEASUREMENTS_22DEC.json) accompany this review. No broker secrets, orders or raw tick streams are in that file. Side evaluations share a market state and are highly correlated. These are diagnostic counts, not statistically independent trades.

### 2.1 · First sample, 10:27:23 to 10:32:23

I connected to the same local dashboard state socket and stock JSON as the page. The observer started cold and used the then-current JavaScript calculation. It did not place orders, connect to a broker or load a tape. This probe requested the stock file each second with a 1.6 s deadline, shorter than the page's 4 s deadline. It had six request failures. It had no open-tab history or legacy Side Watch poll. Its results measure availability for this client, not an uptime percentage for every browser or the whole day.

| Diagnostic across 398 updates | ATM call | ATM put |
|---|---:|---:|
| Some evidence in each of six inputs | 182 | 182 |
| Passed selected flow and all-in bid condition | 177 | 166 |
| At least 75 points covered | 0 | 0 |
| Full combined score | 0 | 0 |
| Coverage p10 / median / p90 / max | 31.22 / 56.89 / 63.43 / 67.39 | same |
| Failed coverage with depth condition satisfied | 177 | 166 |
| Failed both | 221 | 232 |

| Factor | First usable observation after start | Publications with any reading, per side | With full allocation | Mean allocated points, including missing |
|---|---:|---:|---:|---:|
| AVWAP | <1 s | 382 | 0 | 6.769 / 15 |
| Stocks | 61 s | 274 | 0 | 3.827 / 20 |
| Queues | 10 s | 350 | 0 | 25.003 / 30 |
| OI | 80 s | 251 | 233 | 7.537 / 12 |
| Levels | 18 s | 284 | 0 | 0.604 / 15 |
| Wing IV | 60 s | 267 | 266 | 5.362 / 8 |

The mean allocation measures usable input capacity, not bullishness. The biggest absolute holes in this sample were stocks (16.17 points on average) and tested levels (14.40). At startup, a 15-minute lookback is necessarily absent. Even the five-minute horizon could barely mature within the sample. A sustained longer check is necessary. The warm 10:22 observation independently demonstrates that missing grade was not solely a new-tab effect.

There is also a design problem. If eight premium opening lines and futures' opening lines are present but none of the swings or timing tests are confirmed, the AVWAP budget covers at most 5.5. With six of seven peers plus own depth and futures, flow covers 28.5. If stocks cover 6, OI and IV are full (12 and 8), and levels cover 1, the total is **61**. More reliable depth alone cannot bridge that gap. The right repair is to expose what is measured, improve the underlying inputs and validate availability separately from predictive usefulness. Treating “no retest happened” as a confirmed neutral retest would change the model and falsely inflate confidence.

### 2.2 · Same-publication comparison, 10:34:39 to 10:38:09

One read-only client passed the same state and stock reports into two isolated JavaScript instances. The baseline was the Git version above. The candidate included the first primary-pair and directional sequence changes. 363 publications, all flat, yielded 726 comparisons. 152 stock polls succeeded and three failed. No model exceptions were recorded. No full grade appeared in either instance.

* Stock input coverage improved on **210**, worsened on **214** and was unchanged on **302** side checks. Mean total coverage fell from **44.19 to 43.16**. The maximum went from **60.38 to 61.22**. Maximum alone would have concealed the regression.
* The first candidate incorrectly required the independent candle generation to match for primary-to-primary quotes. At 10:38 I observed the candle socket cycling between connecting and disconnected while the primary reconnect count remained zero. I removed that dependency for matching primary IDs. The primary feed's own reset still clears all primary history. Candle prices still cannot be paired across different stream generations.
* No AVWAP allocation changed in that interval. The directional correction is supported by synthetic counterexamples. I have no measured live uplift from it.
* No depth bid for the second ITM call was present on **363/363** publications. On **117** updates the first ITM call and first OTM put also lacked one. No usable depth bid does not by itself identify why it was absent.

### 2.3 · Retest after the reconnect correction, 10:40:32 to 10:44:03

This sample **failed as a paired validation**. The low-priority client was delayed, received only 24 state publications and did not establish any matched stock interval. Its requested 180 seconds took about 211 seconds on the wall clock. The 35 successful stock responses had zero populated candles, across four observer generations and three changes. The recorded statuses were 29 connecting and six disconnected. Five more requests failed. The 48 side checks cannot establish either improvement or equality. The client count is not a count of broker ticks, and the cause of the observer's connection problem is unresolved. A healthy main heartbeat did not guarantee an independent candle connection.

The next valid comparison must include sustained inputs beyond the 15-minute window, report generation switches and distinguish missing candles from slow client scheduling. Only a matched sample with usable primary endpoints can verify the repair in live conditions.

## 3 · Today's two trades and four accounts

At **10:40:55**, the live state had four active accounts with no account fault flag, two closed trades each, zero holdings and the same **−₹28,255.50 gross** per account. Do not add the comparison accounts together as one portfolio. Each reported 1/2 depth-priced trades and a missing funded estimate attributed to “exit timing or bid coverage”. This cannot be split further from that field. The latest missing cost record is not proof that a particular order was unfillable. The main trades table reports paper gross.

| Entry → exit | Premium | Units | Entry → exit price | Gross | Model reach +10% / +20% / +30% |
|---|---|---:|---:|---:|---:|
| 09:28:45 → 09:30:22 | 25500 PE | 1,235 | 79.40 → 67.10 | −₹15,190.50 | 51.3% / 35.0% / 26.8% |
| 09:56:23 → 09:57:26 | 25400 CE | 975 | 84.85 → 71.45 | −₹13,065.00 | 51.0% / 34.6% / 26.4% |

Both exited via the council stop. The two products of quantity and price change reconcile to the gross account total. Both carried “HIGHER ODDS”. The displayed raw values above are from the reach model. Both rows were explicitly tagged first_passage_v3_guide, outside the historical match. The live trade records also contained adjusted target-first estimates of **31% for the put and 30% for the call**. Those are the values that take precedence on the revised trade table. [The reach model](../apex/engine/reach.py) estimates first passage to a premium target within its specified model horizon and stop. There are different class thresholds by model. A relatively higher class can still be well below 50%. The displayed 30-minute horizon was much longer than the observed 97 s and 63 s holds. A reach estimate cannot be interpreted as an account win rate or net return probability. Two losses cannot establish calibration either.

[The trade renderer](../apex/static/app.js) now gives a complete valid recorded-trade correction priority, labels it “Target first · adjusted”, and separately distinguishes “+20% guide” from “+20% reach” when a correction is absent. Unknown or unsupported statuses do not silently acquire a probability. [The cost ledger](../apex/engine/summit_net.py) refuses to fill a missing execution leg from a later price. No replacement net rupee figure was constructed.

**Entry quality is unknown for these trades in the inspected session.** The available dashboard tab did not have contemporaneous pre-trigger evidence for either. A later market reading, either trade result, or agreement between four related accounts cannot recover what each factor knew at 09:28:45 or 09:56:23. I will not classify them as well or poorly supported in hindsight.

## 4 · Every request from 21 December

This ledger follows the 35 conversation turns from 02:21 through 22:57. A reply accepting a choice or adding a constraint belongs to its parent row. The time in each row identifies the conversation turn, not necessarily the time the implementation completed. The acceptance messages matter as much as the initial brainstorming. They added concrete features that the shorter implementation summaries later omitted.

| IST | Request or clarification | Verdict against today's running UI and code |
|---|---|---|
| 02:21 | Advanced entry for the 43 non-movers, preserve runners and all-in sizing, defer all-days comparison | **Outcome unproved.** The live accounts and entry logic exist. A label cannot show whether the 43 were avoided without sacrificing runners. No replay was performed here. |
| 02:44 | Which system runs, compare all four, then make the improvements live | **Observed in paper mode.** Conductor and three trials are active. All four had identical gross results in the checked interval. The later advice scores do not automatically control entries. |
| 02:56 | Pre-market check and improve probability presentation | **Partial.** Four loaded accounts did not establish indicator or breadth readiness. Trade history exposed the odds class without the numeric target. Repaired display in §3. |
| 03:40 | Production readiness | **Failed as a broad claim.** A synthetic 375-minute prior did not represent the 390-slot live input. A healthy launcher let a broken panel pass. |
| 03:53 | Fast code and refined UI | **Incomplete proof.** Deferred DOM paints and disclosure controls exist. Load, late publications and missing score visibility remain real problems. Prior isolated timing figures were not whole-system measurements. |
| 04:25 | Resolve extreme engine spikes without missing ticks | **Open.** Dashboard and engine have separate execution paths but compete for the same host. See §7 for today's measurements. No zero-loss or zero-overhead claim. |
| 11:55 | Investigate two losses in three and run due diligence within memory limits | **Historical question.** Today's two losses are separate observations. The UI lacks an always-on entry evidence archive to answer the decision-quality question reliably. |
| 12:47 | Implement three Doc 155 improvements, compare all-in on recorded days | **Outside a live UI demonstration.** Execution-based lock, confirmed breakout re-entry and failed-rebound exit must be assessed on event paths. Similar P&L across accounts proves none of the three. |
| 14:54 | Day-wise progress against Summit after costs | **Separate research output.** A partial funded ledger must not become an all-days comparison. |
| 15:09 | Accelerate comparisons after hours, preserve accuracy | **Separate scheduling task.** Today's browser is not evidence of replay speed or equivalence. |
| 15:47 | Stop unnecessary replays and unschedule | **Respected here.** No replay, schedule activation or operation on suspended workers. No current scheduler certification inferred. |
| 15:57 | Recent high/low anchors, 09:15 today and two preceding sessions, uncluttered Side Watch | **Partial.** Independent sessions and swing tables exist when data qualifies. Legacy pair is much more prominent. Missing sessions and swings cannot be inferred from a fresh mark. |
| 16:28 | Detect visually important swings and rank which merit attention | **Partial.** Confirmed local pivots and closest levels exist. No complete prominence, subsequent move, structural-break and redundancy ranking. |
| 16:54 | Futures, separate call and put charts, option D and conflicts | **Partial.** Displays disagreement and offsets. No full discretionary significance model or common timestamp attribution across the three charts. |
| 17:02 | Generally 100 ITM, inspect ATM, two ITMs and one OTM, both anchor approaches, wait for confirmation | **Partial.** Eight contracts have defined roles. Own pivots exist. Simultaneous event anchors across charts are missing. Existing reference pair can use another centre or a substitute. |
| 17:08 | Entire 15m opposing premium below yesterday's opening AVWAP, own 5m bounce, 1m detail | **Strict sampled approximation.** Missing samples block confirmation. The feed cannot certify an unobserved intrasecond high. Fixed an unrelated reverse-path dependency. |
| 17:13 | Numerical score and for/against evidence during a trade | **Partial.** Weighted points, opposition and held changes exist. Real held behavior was not observed during the inspected flat intervals. Remaining opportunity and all peak-to-now diagnostics are incomplete. |
| 17:19 | Weighted Nifty support and opposition | **Partial.** Contribution and concentration math exists. The live list was much smaller than 50 usable returns. |
| 17:30 | All 50, current weights, stock AVWAPs, sector warnings, always visible, automatic orientation, no extra latency | **Not accepted.** A dated roster is distinct from live weight verification. No individual stock AVWAP data series. Broken candle continuity and fallback restrictions matter. |
| 17:33 | Significant bid/ask arrivals, execution and queue changes, clean evidence score | **Proxy.** Snapshots support aggregate response. Number of orders is not a count of people. No identification of individual executions. |
| 17:43 | Include Bank Nifty and selected stock futures, defended levels, profit-at-risk alert and changes | **Incomplete.** Some of those subscriptions are present. Their matched depth histories do not enter the new score. Dedicated defended-level and profit-giveback warnings are absent. |
| 17:44 | OI changes by strike, trapped writers, big-money pressure and a score, including follow-up for a response | **Proxy.** Matched net OI change is available when receipts permit. No writer identities or verified risk limits. |
| 17:58 | Weekly, next weekly and monthly migration, vulnerability, three levels either side, exhaustion | **Incomplete.** Added explicitly single-expiry OI concentrations to the expanded Side Watch. Migration and squeeze exhaustion remain missing. |
| 18:02 | Dynamic multi-variable support and resistance, time differences and the six supplied microstructure models | **Partial.** Tested reactions exist. Missing instruments and history are detailed in §5.5. No credit for a formula name alone. |
| 18:15 | All instrument groups, 30m graph with markers, 10/20/30% room, silent-period recording | **Missing as specified.** No continuous graph or research path matching this agreement. A target probability is not the space to the next obstacle. |
| 18:19 | Seller strategies and intelligent positioning for a buyer | **Proxy.** A short-horizon relative volatility reading is present. No validated identification of strategy owners or their exits. |
| 18:37 | Full scenario list, stress map, independent ranking of eight contracts including costs, ongoing assessment, entry/peak/now | **Incomplete.** The new eight-row comparison shows observed evidence and visible size. It is intentionally unranked. Most context is shared. No complete stress map, ranking or peak tracking. |
| 18:42 | Combine six scores, handle conflicts, commentary and entry quality independent of outcome, top jumps, PDF and prototype, iterative UI review | **Partial.** The prototype and design document were prior deliverables. The real browser had a combined-grade availability failure. Fixed budgets and conflict arithmetic exist. Disabled destinations were unclear. The entry review lacks durable coverage. |
| 19:36 | Implement, show live Conductor alignment, integrate seven using verified inputs, clearly mark unavailable readings, preserve previous UI | **Partial.** Source exclusion and four peer states exist during a holding. The original view remains selectable. The UI now gives reasons for inactive navigation and exposes missing conditions. Design acceptance was overstated. |
| 20:44 | Resolve the 14-stock restriction and missing AVWAPs without tick impact | **Unresolved live coverage.** Separate 50-name observer exists. Both its connection state and actual matched count matter. No tick-integrity certification. |
| 21:20 | Swing highs and lows on all eight options | **Implemented scope, conditional data.** Eight contracts are eligible. Sparse or incomplete observations must stay unavailable. |
| 21:30 | Score all eight plus Nifty futures without double counting | **Implemented budget, incomplete live coverage.** Each chart has one bounded allocation and each pair one sequence. An 8/8 mark count does not mean a full 15 points. |
| 21:42 | Recheck remaining five scores and aggregate iteratively | **Previous sign-off failed.** The current review found a lost valid primary pair, source resets, thin coverage, a missing grade, and the indicator boundary defect. The first attempted repair also failed a paired comparison. |
| 22:29 | Doc 162 for critical review | **Document exists.** Its design and test claims must be qualified by this live evidence. The handover is not a live acceptance record. |
| 22:57 | Independent read-only critique prompt for Claude and Gemini | **Separate review handoff.** Subsequent audits and Docs 165–166 do not supersede the observed failures here. No other model or agent was invoked on this pass. |

The instructions to discuss first and avoid implementation were followed by an explicit implementation request at 19:36. The later request to use verified live inputs sets a limit on what can honestly be displayed. It does not turn a narrower proxy into the promised feature.

## 5 · Technical findings by idea

### 5.1 · AVWAP and Side Watch

**Where to look** — LIVE scores → AVWAP, and Side Watch → Anchor confirmations & nearby levels. [Observer](../apex/dashboard_anchors.py), [option swings](../apex/option_swings.py), [legacy pair](../apex/engine/sidewatch.py), [browser assessment](../apex/static/insight-levels.js).

For an anchor at a chosen time, the intended reference is accumulated price times volume divided by accumulated volume from that anchor. A futures anchor cannot be copied numerically to an option. Each option needs its own contract, expiry, prices and volume. Previous-session lines require prior observations for that same contract. A contract roll, missing yesterday data and a valid current tick can coexist.

* The eight roles are ATM, one and two steps ITM, and one step OTM per side. The primary comparison grid uses 50-point strike steps. At 25,450 ATM those calls are 25,450 / 25,400 / 25,350 / 25,500. The puts are 25,450 / 25,500 / 25,550 / 25,400. “Eight” counts option contracts, not eight distinct strikes. Do not double-count an ATM call and put as separate underlying moves.
* The two old badges use a different reference pair. At the 10:22 inspection the old put reference was 25,600 while the current two-step ITM put on the main grid was 25,550. The pair can choose a different reference or fall back to another available strike. A crossing candle can preserve the previous full-candle state, including a state from yesterday. “CLEAR” and claims about which sellers were winning went beyond the evidence. The new labels say “ALIGNED” or “OPPOSED” and explain the legacy state. An absent pair clears the old badges.
* The AVWAP budget is 15. Eight premiums get up to half a point for opening lines and half for distinct swing lines each. Four matched pairs get at most one point each for the ordered sequence. Futures get up to three points. Duplicate tick levels on one chart do not earn another comparison. Each side is reoriented, never a second vote for the same pair.
* A call test needs the **put** fully below its own prior 09:15 reference over the relevant closed 15-minute samples, then the **call** touching and reclaiming its own line over five minutes, followed by the one-minute extension. Current prices must remain aligned. The put setup mirrors this. A completed 15-minute close alone is insufficient. A missing sampled high and a high that broke the test are different outcomes.
* The old implementation required every timing field for both directions. An unrelated missing put bounce could suppress a fully measured call sequence. The revised logic accepts the complete aligned direction when the reverse is impossible at the current prices. Missing a required field still withholds that test. Directional mirroring, incomplete prior and stale-generation tests are in [live_avwap.cjs](../research/design157/live_avwap.cjs).
* Individual local pivots, confirmation times, gaps and freshness checks are useful. They do not establish how a discretionary trader would rank structural importance. A 1-second sample cannot certify every exchange tick. Also missing are a common-event anchor at a futures pivot on every option, distinct from each option's own pivot, and a clear ranking of rejected or superseded levels.

**Acceptance test.** Provide a case with bullish futures, a completed put clearance and no call reclaim. Show “waiting for the call reclaim”. Complete the five-minute bounce without the next minute and keep confirmation pending. Verify each mirror, one missing sample, stale marks, a new ATM, a changed expiry, equal levels, a later invalidation and disagreement with yesterday's legacy state. The trade engine must not infer approval from the display.

### 5.2 · Fifty stocks

[Observer](../apex/breadth_live.py) · [dated constituents](../apex/rules/nifty50_20261125.csv) · [stock calculation](../apex/static/insight-stocks.js) · [tests](../research/design157/live_coverage.cjs).

At 10:38 the primary state had 23 equity entries. Its weighted engine basket and the other contextual names are different from the independent roster. The roster's as-of date is 25 November, with verification metadata dated 21 December. This is not a fresh retrieval of today's float weights. The closing-price change beside a primary quote is context. It must not fill in the missing last minute.

| Quantity to display | Test | Failure that matters |
|---|---|---|
| Roster and resolved names | 50 unique symbols with valid positive weights and an acceptable total, dated metadata and resolved subscription mapping | A mapping is not evidence of a received candle. |
| Fresh quote count | A valid candle from a recent publication or a usable primary quote. Price age up to 5 s, observer publication up to 3.5 s for candles | A delayed report can be fresh on disk yet contain old prices. |
| Matched count | Usable prices at both ends of the interval for the same stock and compatible source, weight and identity | One endpoint can be missing even if every stock now has a quote. |
| Effective index weight | Constituent weights in the last minute, preceding four and preceding ten, allocated 60/25/15 | Fifty short returns do not cover the entire 15-minute observation. |
| Direction and concentration | Signed change times index weight, separated into support and opposition. Sector and top-three concentration are diagnostics | A few heavyweights can dominate the index even with weak broad participation. Do not add breadth and sector summaries as extra votes. |

If the stock weighs 8% and moves +0.10%, its approximate contribution is +0.8 index basis points, positive for a call and negative for a put. The normalized score caps those three interval moves at 0.10%, 0.20% and about 0.316% respectively. The normalization is a heuristic. It is not a forecast of index points.

**Corrections.** Preserve both available endpoints from the primary feed even when a candle is preferred. Prefer a valid candle pair. Otherwise compare primary with primary only when fresh and identical in instrument identity, weight and vintage. Keep a single source along each scored path. A main reconnect clears the history. An observer reconnect blocks candle pairing across generations without discarding an intact primary pair. Expose the degraded observer state alongside the score. Classify future connection failures without logging broker messages or credentials. On 22 December this was intermittent. At 10:53:22 the source was streaming with 50 populated latest values, after the empty retest. Neither extreme establishes continuous 50/50 freshness.

**Still missing.** Stock volume is validated on receipt but omitted from the observer's published stock tuples. Individual stock AVWAPs cannot be derived from two prices. A valid implementation needs cumulative turnover and volume for each stock since each anchor, gaps marked, and a sufficiently current weight source. Reconnection diagnostics must distinguish provider refusal, missing candles, local scheduling delays and invalid payloads. Do not widen the age limit to make a number green.

### 5.3 · Bids, asks and order events

[Quote subscriptions](../apex/feed_breeze.py) · [flow calculation](../apex/static/insight-flows.js) · [unit examples](../research/design157/live_flows.cjs).

The 30-point allocation is split 40% selected premium, 35% other premiums and 25% futures. It checks synchronized bid and depth, direction of movement, volume and queue response over about ten seconds. Common movement within a matched call and put is removed before comparing sides. A quote that has not changed can legitimately contribute zero. Unobserved depth must stay missing.

At **10:38:26**, all ten hero contracts were quoted but both 25,350 option depths were null. Nine seconds of a running quote cannot establish a ten-second comparison. The band configuration also has a structural boundary. [Configuration](../apex/config.py) sets HERO_BAND to 2 and recentering at a four-strike move sustained for 30 seconds. The feed requests depth within HERO_BAND + 1, or three steps from its subscription centre. If spot moves two steps from that centre, the far two-step ITM option can already be four steps from it. That is a concrete coverage gap before recentering. Missing depth on a particular update can also result from a stale quote or publication failure. The observed nulls do not prove the exact broker-side cause.

Bank Nifty futures and some heavyweight futures have depth subscriptions, but their synchronized queue histories do not feed this dashboard score. Depletion, cancellation, replacement and execution can yield indistinguishable snapshots. A bid/ask order count is not a count of distinct people. There is no defensible “big buyer filled” tag on the available evidence. A defended-level map would require repeated replenishment, volume movement and subsequent price response, time-stamped as a hypothesis. A deterioration warning would additionally need bid-side P&L and an entry/peak baseline.

**Next test before changing subscriptions.** Audit desired versus actually subscribed depth keys at offsets −4 through +4 and around re-centering. Test a quote-only contract promoted to depth and recovery through reconnect. Measure subscription limits, processing time and recorder losses before touching the primary live feed. This review left the live subscription band intact.

### 5.4 · OI and writer vulnerability

[Chain and openInterest functions](../apex/static/insight-flows.js) · [Side Watch renderer](../apex/static/insights.js).

The current model compares separate accepted chain receipts on the active expiry. It freezes the centre at receipt and uses up to 21 fixed strikes. It checks the centre and at least two nearby matched strikes, receipt freshness, rejected polls, skew where supplied and clock consistency. The normal age ceiling is 135 seconds, the leg-skew ceiling is five seconds, and the usable weight falls for older observations. A later ATM change on an identical receipt must not become new OI flow. The first snapshot can describe levels, but cannot describe a change.

The browser nets each side before scaling. Adding 100 contracts at one call strike and removing 100 at an adjacent strike should not look like a net 200-call build. The individual migration may still matter as context. Additional lookbacks are explanatory. A reduction may be closing longs, closing shorts or a mixed portfolio change.

**Implemented in this pass.** The expanded Side Watch shows up to three strikes on either side of the receipt reference, ranked by combined CE + PE OI within that band. It lists both amounts, the change in total since the last matching receipt, expiry and age. A missing baseline yields a dash. Invalid, duplicated and unavailable strike pairs are excluded. This uses existing chain data and awards zero extra points. A position concentration is neither a prediction of a bounce nor a writer-loss estimate.

**Missing.** Dated next-week and monthly matched chains, migration by moneyness and expiry, an explicit overlap rule when expiries coincide, separate exposure scenarios, rejection of stale/skewed roll hypotheses and a validated exhaustion warning. A single-chain score is a partial implementation.

### 5.5 · Support and resistance through time

[Independent reaction code](../apex/static/insight-levels.js) reserves 60% of this budget for futures and 5% for each of eight options. A line alone cannot earn a retest. For a given side of a chart, usable capacity is one half its chart weight times min(1, 0.5 + 0.125 × (test count − 1)). The measured strength then scales the signed effect. A single test on one side of one option can therefore contribute at most **15 × .05 × .5 × .5 = 0.1875** points. This explains why a screen showing several tested premiums can still show a very small weighted effect. Six tested charts are not equivalent to six full allocations.

Missing are distinct spot, sister-index and 50-stock reaction paths, a 30-minute support/resistance/difference plot with entry markers, durable recording through silence and a contract-specific estimate of room to the next obstacle. For a future graph, preserve S(t), R(t), S(t) − R(t), their changes, covered weight and threshold-crossing timestamps separately. Draw a gap when evidence expires. Mark a pivot at the time it became knowable as well as the price time. Do not backdate strength to the pivot.

A runner explanation should compare a current executable ask with conservative bid scenarios at the next confirmed obstacle. Reprice the same option at the scenario underlying price, elapsed time and plausible IV changes, checking delta/gamma approximation only locally. Compare full-quantity exit coverage and costs to +10%, +20% and +30%. Include invalidation, adverse IV and elapsed-time scenarios. Leave the result unknown when the option surface or execution inputs are inadequate. The existing reach card answers a different question.

**The six formulas supplied with the idea.** This is an applicability audit of the requested features, not an empirical validation.

| Model | Appropriate use and missing evidence |
|---|---|
| Almgren–Chriss | Execution shortfall under a specified schedule. It does not locate resistance. Splitting or rescheduling the user's orders is outside this work. |
| Avellaneda–Stoikov | A quoting model with inventory assumptions. The inventory and risk preference of a specific market maker are unobserved. |
| Kyle's lambda | Local signed-flow impact could contextualize absorption. It needs reliable signing and synchronized price response. The display does not establish informed identity. |
| Square-root impact | An execution-cost sensitivity conditional on volume, volatility and a calibrated impact coefficient. A cost sensitivity cannot replace a missing fill. |
| Glosten–Milgrom | Spread and adverse-selection context under assumptions. A spread alone cannot reveal the fraction of informed traders. |
| Roll | A diagnostic for bid/ask bounce from trade prices under restrictive conditions. A nonnegative lag covariance cannot be converted into a real spread using that formula. Prefer a verified executable quote where present. |

No complete, validated integration of these six techniques into the requested time-varying panel was established. Adding their outputs as six independent votes would repeatedly count shared price, volume and spread changes.

### 5.6 · Seller strategies and the buyer's assessment

[The wing model](../apex/static/insight-flows.js) compares short-horizon IV changes in ten legs including the ATM and ±50/±100 wings, with adjustments for local smile curvature, underlying movement and quote/vega uncertainty. A ten-leg reading can be present while the seller's position is unknowable. A strangle-like or condor-like change in a surface is not evidence that one particular strategy was initiated.

| Agreed strategy family | What would have to be compared | Current limit |
|---|---|---|
| Naked calls or puts | Strike concentration, breakeven ranges, premium expansion and reduction of OI under adverse price movement | Unknown entry price, hedge, owner and stop |
| Straddles and strangles | Joint stress on the centre and on either wing at multiple underlying prices | Can observe prices, not linked positions |
| Credit spreads and condors | Candidate short/long leg pairings, maximum loss, distance to long protection | A wing residual does not reveal leg ownership |
| Butterflies and ratios | Multiple plausible leg ratios, convexity and breakpoints | Aggregate OI does not identify the ratio |
| Calendars, rolls and hedging | Synchronized expiries and opposite legs, with day/expiry treatment | Current score has no matched multiple-expiry scenario engine |
| Adjustments and exhaustion | Persistent before/after price, OI, IV, bid size and continuing movement | No durable entry-to-peak seller stress trajectory |

**What was added.** While flat, “Compare eight premiums” exposes the eight requested roles from the same already-evaluated publication, using the existing entry journal's computations. Select a row to inspect its contract. The columns show observed points, coverage, top-bid size versus estimated all-in units and whether a grade exists. A missing quote remains a row. The view hides while held. It does not sort a partial balance as expected profit. Many inputs are common to a side, so the rows are not eight independent forecasts. A buyer ranking still needs separate cost, risk, Greek and obstacle estimates. The current view must not imply that it has those.

### 5.7 · Combined score, disagreement, commentary and books

[Model](../apex/static/insight-model.js) · [LIVE display](../apex/static/insights.js) · [held display](../apex/static/held.js) · [fixture checks](../research/design157/live_ui.cjs).

1. Each factor has one budget, in order 15 / 20 / 30 / 12 / 15 / 8. A raw reading has a signed range of −100 to +100. Weighted points equal budget × quality × reading / 100. Covered capacity equals budget × quality. A raw +100 with 10% coverage is very different from a complete +100.
2. Let P and N be total support and opposition after internal offsets. Internal disagreement contributes equally to P and N, so it cannot increase the net. Net = P − N. Conflict = 2 × min(P,N) / (P + N) when P + N is positive. A high conflict percentage can exist with little total conviction. The contested flag additionally requires gross evidence of at least 30.
3. The unknown budget is 100 minus coverage. The range extends that amount on either side of the net. It is a bound, not a statistical confidence interval. No missing allocation is distributed to the remaining inputs.
4. A full score needs at least 75 covered points, a valid selected contract and quantity, positive flow quality, synchronized order-flow history and adequate visible top bid for the full quantity. The all-in quantity while flat is calculated from paper capital, lot size and current ask. It is an estimate. A top bid says nothing about guaranteed execution at that price.
5. A directional grade also requires the pending, contested, counter-sequence and robustness checks to pass. The lower end must reach +35 for strong support or the upper end must reach −35 for strong opposition. The larger directional side must exceed three times the other side plus unknown weight combined. A qualified score can therefore still have a mixed grade.
6. **The display now separates availability from direction.** It shows weighted points and covered allocation per card, the shortfall to 75, the ten-second flow condition and the actual top bid versus all-in units. It exposes degraded stock status. “Observed” is a partial reading. “Withheld” is not a zero. A complete but mixed score is neither of those.
7. Accounting containment does not prove statistical independence. Futures drive AVWAP, level response, IV and parts of flow. A future validation must examine unique information after holding those shared moves constant. Do not sum Conductor votes, stock sector summaries, OI levels, the forecast and P&L again.
8. **Conductor comparison** excludes the source and deduplicates identities. Other books on the same side support, the opposite side opposes, flat books are neutral with pending flagged, and unavailable or inconsistent inputs are separate. It requires matching source, key, side and entry time. The broad agreement panel is different. A flat account has no source trade to compare. Navigation now labels inactive destinations by reason.
9. **Entry assessment** uses a matching observation no more than 1.25 seconds before the trigger. The session journal retains up to 32 records and the review displays recent trades. Reload, tab lifecycle, pauses, mismatched identities and missing pre-trigger frames can make an entry permanently ungradable in that session. A winning trade with weak evidence and a losing trade with strong evidence must retain their original assessment. Unknown entries need a visible “unavailable”, never a retrospective judgment.
10. **The remaining commentary gap** is an event-specific explanation of the strongest alternative, its entry conditions, obstacles, deterioration since peak and what would invalidate the original case. Today's text describes inputs and missing checks. It cannot make an honest claim about the best net opportunity, forced seller exits or remaining achievable premium.

## 6 · Why the older phase scores and 51 readings disappeared

This is independent of the six new evidence cards. [AVWAP storage](../apex/engine/avwap.py) reserves 390 slots through 15:45. [The indicator book](../apex/engine/indicators.py) traditionally used 375 regular minutes. Two prior sessions were concatenated for warm-up. The live prior arrays checked for 15, 16, 17, 18 and 21 December had length 390 with the last finite close at index 374. The old code copied full arrays for high, low, close and volume but allocated only 375 rows per day for the other columns. It also subtracted 750 prior rows when slicing out today.

| Controlled input with 67 completed minutes | Price rows | Day-label rows | Returned history | Latest “since” | Unavailable | Phase |
|---|---:|---:|---:|---|---:|---|
| Synthetic regular 375-row priors | 817 | 817 | 67 | 10:22 | 1 | present |
| Identical priors padded as in live, old code | 847 | 817 | 97 | 10:52 | 51 | missing |
| Same padded priors after correction | 817 | 817 | 67 | 10:22 | 1 | present, five scores and composite |

The direct phase call failed with incompatible shapes (847,) and (817,). The indicator fallback converted some failures into missing rows. The phase wrapper returned no result and the browser omitted the block. Meanwhile other rows still produced plausible readings. This is why a green process heartbeat and a nonempty JSON file were inadequate.

At the original live observation the 51 unavailable items comprised 17 options-chain items, eight flow, 14 levels, five quantitative, one volatility, two volume, three trend and one divergence. The synthetic regular and padded cases isolate the alignment defect. They do **not** establish that every real indicator will be available after restart. At 10:53, the old process still returned 98 completed minutes, 128 history rows, 50 unavailable and no phase. The count of missing rows can vary even while the 30-minute defect persists.

**Implemented safeguards**

* Build an identical span for every column of each prior. Ignore unused trailing storage after the regular session, retain real later closes, and preserve gaps within the session. Current dashboard capacity allows 390 rows without changing any session times or the default 375-row research fixture.
* Validate column lengths, current-day open-interest matrix length, the start of today and the completed minute indices. Reject an inconsistent report. Do not reuse a previous minute's last option row as if it were a fresh minute.
* The [browser](../apex/static/panels.js) now suppresses misaligned counts, turns and setups together, reports the observed and expected row counts, and explicitly labels a missing phase. It will accept a valid later publication. Subtracting 30 from times alone could leave calculations wrong.
* [The regression test](../tests/test_indicators_6dec.py) compares the complete synthetic rows, counts, history, breaches, setups and phase against the unpadded fixture. It also checks a real later close after an interior gap, inconsistent table, wrong minute count, final minute and stale option data.

The **source correction needs a fresh normal process start**. The current server can serve revised JavaScript immediately. A page already loaded holds its old scripts until refreshed. A dashboard refresh cannot reload the running engine's Python classes. Refreshing also loses the tab's in-memory warm-up history, even if pinned entry records survive in session storage. Avoid doing this during a trade.

## 7 · Verification and operational limits

| Check | Result and boundary |
|---|---|
| Actual dashboard | Live DOM inspection and state read, 23 primary sections, visibility and five disabled destinations. Reported values are time-stamped observations. No actual held state during the directly inspected intervals. |
| Server version | At 10:53 the local server returned HTTP 200 and matching contents for the HTML, six related JS files, CSS and app.js. The final adjusted target-label edit to app.js was verified separately at 10:54. A running tab is not automatically refreshed. |
| Python checks | 33 passed in the isolated indicator, UI layout and money-map selection including new indicator tests. The updated fake 50-room subscription and timeout diagnostic passed separately. No full suite or market replay. |
| Browser calculation suites | All seven JavaScript suites passed during the work, including 10,000 scoring invariants, 1,476 model comparisons and synthetic history checks. Re-ran the stock coverage suite after correcting observer reconnect behavior. An 81.363-point synthetic case demonstrated the qualification path. It does not establish live prevalence. |
| Focused checks | Synthetic calculations and generated markup for eight premium rows, top-bid conditions, three OI levels on each side, unchanged reference on an ATM move, missing status and corrected target labels passed. The latest live payload supplied the two adjusted trade labels directly. |
| Chrome | The interrupted fixture run passed the initial timing-error guard, missing-future-time display, flat label, money map, held and account checks, and position/account dimensions across 17 widths from 320 through 1,920 px against the saved baseline. The header differed by 1–3 px on several widths. This is not a pixel match. The run was stopped before its last interaction, recovery and screenshot checks. A complete end-to-end browser pass is outstanding. |
| Resources | The diagnostic observer encountered delays. The isolated browser reached about 965 MiB peak sampled working set including descendants. I stopped it under host contention. From 10:39–10:44, engine minute p95 values ranged from 179 to 226 ms. At 10:45–10:48 they ranged from 203 to 256 ms, with maxima up to 786 ms. There was no controlled attribution. These intervals do not establish zero impact. |
| Recorder | At 10:53:22 the live snapshot showed zero reported recorder drops, zero packet errors and backlog one, plus 1.4 s reported lag. These are instantaneous counters. There was no end-to-end tick sequence audit. |
| Scope and cleanup | No new production timers, input subscriptions or execution callbacks were added to compute the new dashboard rows. The observer diagnostic changes occur on failures. The indicator producer does extra prior normalization once per completed minute. Diagnostic clients and the test browser were stopped. The activity monitor was finished and its port checked. Existing production processes were left running. |

## 8 · Next session acceptance sheet

This is a display acceptance checklist. It introduces no order restriction, waiting window, position sizing or automatic account change. Times are relative to **continuous observation**, not a promise that a trade will occur.

| Moment | Require visible proof | Failure action |
|---|---|---|
| Normal fresh startup | Identify the actual build, active paper champion and three comparison accounts. Check for fault flags. Verify the main feed, recorder, stock observer and minute report separately. | Identify which component is behind. Do not declare the entire system ready just because four names loaded. |
| First complete minute | The history arrays must each equal nb. The last timestamp, latest turn, setup, phase and duration must be no later than the completed minute. | Reject a mismatch. If phase is absent, distinguish warm-up from a calculation exception. No silent blank area. |
| First 10 seconds with synchronized depth | Display actual eligible, quoted, depth-present, matched and full-bid counts. Verify the eight roles as ATM moves. | A missing bid, insufficient size and missing baseline must be distinct states. Never substitute a neighbouring strike. |
| First minute of stock and IV history | Show resolved, fresh and matched names, effective index weight, missing symbols and the current generation. Check for a stream repeatedly switching between connecting and disconnected. | Validate primary continuity and reject cross-source returns. Capture sanitized failure category and time. |
| Two independent valid OI receipts | Verify expiry, age, skew, centre, matched count, changes, three levels either side where data permits. | One receipt may show concentrations only. Never create changes from a repeated receipt. |
| Five and fifteen continuous minutes | Show eligible interval weight and the coverage budget. Record both directions, factor availability, shortfalls and depth sufficiency over a sustained interval. | Report zero qualifying grades explicitly. A theoretical maximum or a single synthetic green case is insufficient. |
| First eligible complete ordered sequence | Test completed opposing 15m, own 5m bounce, following 1m, current alignment, stale invalidation and futures conflict. | A missing required observation remains unknown. A missing unrelated reverse observation cannot cancel a complete direction. |
| First actual held trade | Match source, contract, account, trigger time, journal age and full quantity. Inspect for/against/neutral/unavailable peers and excluded source. Check entry versus current without changing the original grade. | If there was no frozen entry, mark it unavailable. Capture actual held-state evidence before declaring that path verified. |
| First exit | Preserve entry assessment and result separately. Reconcile units × price change to gross and reconcile both cost legs or report missing. | A missing price is never zero cost. Keep a missing net separate from a gross loss or gain. |
| Whole session | Compare publication gaps, stale duration, recorder drops, backlog, packet errors, minute latency and tails against comparable conditions. | Lack of evidence is not a zero. Avoid concurrent heavy browser stress while a primary session is running. |

### Remaining work in priority order

1. **Prove the fresh minute worker and sustained independent stock connection.** Track connected duration, generation transitions, last accepted candle per symbol, rejections by cause and observer publication delay. Test a reconnect and a failed login without printing broker errors or credentials. Investigate why this host delivered bursts and gaps before increasing load.
2. **Resolve depth coverage and verify held-state continuity.** Instrument actual desired versus received depths before changing subscriptions. Validate the new eight-row selection on desktop and narrow mobile and complete the browser run in isolation. A functioning flat display is insufficient proof of the held experience.
3. **Build an independent, bounded observation record.** Capture time, source generation, contract, weights, signed components, coverage, missing reasons, pre-trigger identity and execution evidence through quiet periods. Keep data loss observable. Do not place synchronous disk writes in the trading loop. This is needed to answer the original question about missed entries and decision quality.
4. **Complete the missing user-facing analyses on verified data.** Start with time-varying levels and entry markers, stock AVWAPs, anchored chart comparisons and explicit deterioration from entry and peak. Add matched cross-expiry scenarios and executable buyer comparisons only when the required sources exist. Separate inferred scenarios from observed data.
5. **Evaluate predictive claims separately.** Freeze definitions before measuring them. Compare same-observation coverage and stability first. Any later outcome study needs explicit replay authorization, obtainable prices, the same account and fees, and separate treatment of abstentions and missing outcomes. Neither today's losses nor synthetic scores establish profitability.

**Bottom line.** The repaired calculations and clearer display are useful, but I cannot sign off all seven ideas, reliable 50-stock participation, a stable combined grade, live held-trade commentary, or zero latency impact for the next session. That is the acceptance standard the earlier readiness reports should have applied.
