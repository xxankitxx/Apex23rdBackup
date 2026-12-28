# ApexOptions · Requirements, delivery and open findings

**Document 177 · 22 December 2026 IST · Independent review copy**

This document covers the local working tree. Use the [file index](177_REVIEW_INDEX_22DEC.json) with the [PDF edition](../output/pdf/177_APEXOPTIONS_HANDOVER_22DEC.pdf). The reviewer brief is in [section 26](#p26).

## Contents

- [01 · What the system actually delivers](#p01)
- [02 · Review the right version](#p02)
- [03 · What can change a trade](#p03)
- [04 · Why weak trades can still pass](#p04)
- [05 · What the studies proved](#p05)
- [06 · What actually happened live](#p06)
- [07 · AVWAP and the entry sequence](#p07)
- [08 · Which stocks support the position](#p08)
- [09 · Visible orders and real buying power](#p09)
- [10 · Open interest and possible covering](#p10)
- [11 · How support changes through time](#p11)
- [12 · The six formulas you supplied](#p12)
- [13 · Seller stress and the buyer’s choice](#p13)
- [14 · One score without false confidence](#p14)
- [15 · Why the grade stayed blank](#p15)
- [16 · Which books agreed with the trade?](#p16)
- [17 · What the buyer can actually see](#p17)
- [18 · What the percentages mean](#p18)
- [19 · What a paper fill can prove](#p19)
- [20 · Faster sections, missed deadlines](#p20)
- [21 · Where the save cost moved](#p21)
- [22 · How the requests carried forward](#p22)
- [23 · What I would reopen first](#p23)
- [24 · What would change each verdict](#p24)
- [25 · The first observed holding](#p25)
- [26 · Independent teardown request](#p26)

---

<a id="p01"></a>

## 01 · What the system actually delivers

**Handover**

The buyer’s objective remains open. I improved observability and parts of the engine. I did not demonstrate a more profitable strategy, reliable live delivery of all seven readings, or a system free of deadline misses.

### Where I fell short

I treated successful component tests as stronger evidence of live readiness than they were. I also let performance work dominate the conversation while the original trading and visibility questions remained open. I should have kept a separate acceptance decision for each of those outcomes.

| Owner outcome | Best evidence by 22 December 2026 | Verdict |
| --- | --- | --- |
| More good entries | No controlled after-cost win for the installed policy. Advanced Entry can refuse an existing candidate. | Unproven |
| Protect runners and profit | 43 non-movers and 32 runners are historical labels. The corrected model has no accepted rerun. | Open |
| Six readings plus grade | 16 of 283 held publications had six numbers. Zero qualified. One holding in an earlier isolated live-feed reader. | Live failure |
| Conductor peers | Four peers reconciled on 283 of 283 held publications. Visibility had a smaller sample. | Partial live |
| Speed and integrity | 150-option p95 improved. Deadline misses and cold-save regressions remain. | Mixed |
| Four paper accounts | Isolated startup and selected outcome checks passed. The new build has no full-session receipt. | Local only |

### How to use this handover

Pages 2-6 cover the system, studies and live failure. Pages 7-15 cover the seven ideas and score arithmetic. Pages 16-19 cover the books, interface, odds and accounting. Pages 20-21 cover performance and saves. Pages 22-26 map earlier requests, outstanding work, evidence needed, the captured screen and a ready-to-copy reviewer brief.

> Do not turn these verdicts into a completion percentage. They answer different questions, on different builds, with different denominators.

*Docs 157-171 and 174-176  |  Earlier request trace in Doc 169, items 01-31*

[Contents](#contents)

---

<a id="p02"></a>

## 02 · Review the right version

**Evidence**

Git HEAD alone cannot identify this installation. The handover describes the local working tree on 22 December 2026 IST. A dashboard build label can survive several later Python changes.

### Version boundary

Repository D:/ApexOptions. Local Git HEAD c9887234deae49c70a722ed90d2dbf764e87ab16. Working files differ from that commit. UI compatibility label 171.1 appears in the gateway and session panel. The later engine updates did not rename that label.

| Evidence class | What it supports | What it cannot settle |
| --- | --- | --- |
| Observed live | Earlier live-feed paper events and measured screen states, with named times and counts. | Later code or market conditions. |
| Installed | A source path, a decision branch and a file digest can be checked locally. | That a feed populated it. |
| Isolated | A constructed counterexample, fault or benchmark passed on a named revision. | Out-of-sample profit or uptime. |
| Historical | A prior report or frozen calculation under its original assumptions. | Today’s funded all-in result. |
| Open | Missing receipts, unmeasured cases or unimplemented requirements. | Neither success nor impossibility. |

### What I checked for this document

I read the relevant earlier reports, the original buyer design, the current scoring, policy and publication paths, and the saved measurements. I also checked the earlier private reader’s saved aggregate and held screenshot directly. I matched the 22 Doc 176 changed paths to their post-installation hashes and checked the evidence ZIP digest. I counted 50 unique symbols and 100.00% total weight in the dated roster. I did not rerun the trading application or the historical studies.

### Reconciliation

The companion 177_REVIEW_INDEX_22DEC.json contains 510 selected file digests. Its scope differs from the 478-input Doc 176 readback. The index lists names and hashes only. Report a missing or changed path before relying on a line number.

> The prior market observation predates Docs 170-176. The strongest generated screen in Doc 171 cannot be substituted for the missing live observation.

*apex/gateway.py 329  |  apex/static/session-panel.js 75, 426  |  Docs 167, 170, 171, 176*

[Contents](#contents)

---

<a id="p03"></a>

## 03 · What can change a trade

**Trading mandate**

The intended system buys calls or puts, uses all available affordable lots, and exploits both directional continuation and reversals. The six market readings are advisory. Their presence on screen does not cause an order.

### Constraints that still apply

Preserve the all-in rule, no discretionary size reduction, no new time-of-day trading walls, no automatic promotion or demotion of books, and no change to the lead or comparison routing. A scenario involving short options describes a possible counterparty. It grants no permission to sell options as the strategy.

| Default paper account | Policy | Question it isolates |
| --- | --- | --- |
| conductor | Entry + Plan + Pressure | How do the three interact on one balance? |
| trial_summit | Original Summit | What did the reference policy do? |
| trial_plan_pressure | Plan + Pressure | What changed with those exit rules? |
| trial_entry | Entry only | What did the entry veto change? |

### Actual path

run_apex.py sets a default that an existing environment can override. config.py checks the live and comparison flags. The conductor selects among eligible source signals, applies permissions and priorities, requests a fill, and manages one occupied account. A source signal, an account request, a fill and a profitable exit are separate events. Each account has its own paper balance. Only the lead produces champion notifications. Doc 151 used conductor as the frozen replay name for original Summit. In the live layout above, that name belongs to the combined policy. A comparison by name alone can reverse the result.

### Why it can stay quiet

No new source event, an occupied source or account, a higher-priority owner, a re-entry rule, a failed guard, rejection, missing quote or failure to fill can all look like silence. Adding an advisory score changes none of these. Reconcile each missing opportunity at the earliest stage that stopped it.

> The four accounts can take the same trade. Agreement among copies of a decision is one opportunity, not four independent examples.

*run\_apex.py 90-103  |  apex/config.py 748-759  |  apex/engine/conductor.py 541, 639, 841, 1842  |  Docs 151, 170*

[Contents](#contents)

---

<a id="p04"></a>

## 04 · Why weak trades can still pass

**Strategy audit**

The entry check evaluates an already eligible Summit signal. Its job is narrow. It cannot generate a second opportunity or rescue a cheaper earlier trade refused upstream.

### Entry v1.2

The code checks the selected and opposite premium, futures, delta, gamma, vega, IV, time decay and full-size friction. It converts session theta using 375/1440. It uses 15- and 60-second comparisons, at least two usable peer series and at least six completed three-minute analogue paths. Peer series are bank, financial index and basket. Basket participation requires at least 70% coverage.

### When it actually declines

A refusal needs at most one third of paths reaching +3%, at most half clearing costs, two opposing peers, and a reversal or absorption. An own bid above the prior ask or a retreating opposite ask below its prior bid with favourable futures can override that refusal. The code also labels two supportive peers as protection. With only three voters, two supporting and two opposing cannot coexist. Count actual overrides via protected_override.

### Why clearing costs can mislead

Doc 165 gives a useful check. Suppose a driftless continuous price starts one point below break-even with barriers at -3 and +3. Over an unlimited horizon it has a 2/3 chance to touch zero before -3 and only a 1/3 chance to reach +3 before -3. The engine uses finite sampled paths. The example shows why frequent recovery alone cannot establish an edge.

### Exit scope

Plan changes genuine SPOT-PULLBACK positions from apex_edge or spot_pb45 with the required metadata. It chooses structure on the expiry day and premium otherwise. Other positions retain their source exit. Pressure needs a new opposite summit_turn event on that step, a losing bid versus the entry ask and peer support for the other direction. After arming it looks for a full bid sweep from signal +1 second through +5 seconds.

### Unfinished objective

A protected bounce can fail. A stale or thin book can prevent an exit estimate. An occupied pressure source can miss another event. A profitable position can give back gains before the losing-bid test is met. There is no demonstrated universal solution for flat 10-15 minute holds or 10-15% losses.

> Review the last rejected opportunity before each losing fill. A change downstream of that rejection could never have admitted it.

*apex/engine/summit\_entry.py 15-21, 234-386  |  summit\_policy.py 117-131, 182-246, 271 onward  |  Docs 151, 155, 165*

[Contents](#contents)

---

<a id="p05"></a>

## 05 · What the studies proved

**Historical evidence**

The prior work found real implementation faults and some promising historical differences. It did not establish a repeatable improvement over original Summit for the installed all-in policy.

| Study | Reported result | Reason to challenge it |
| --- | --- | --- |
| 149 · Pair / Trio | 41 scored dates. Summit ₹1,699,423 vs ₹432,085 / ₹404,278 at modeled quotes and fees. | Separate ₹100,000 days. These proposals lost to that control. |
| 150 · Clock + Plan + Pressure | ₹100,269.73 below its own Summit, five fewer trades and one more red day. | Clock differs from Advanced Entry. Do not transfer this result to the lead. |
| 150 · Plan + Pressure | ₹37,348.52 above its Summit. 237 entries, 85 losers, 13 red days. Median day fell. | Four better days, two worse, 35 ties. Remove two largest gains and ₹309.22 remains. |
| 151 · Advanced Entry | 43 of 85 control losses gained under 3% at best. 32 control trades closed up at least 20%. | Historical labels. Preserving a runner requires matching the actual trade and its path. |
| 155-156 · three proposals | Full-size profit lock, confirmed breakout re-entry and failed-rebound exit were defined for research. | Saved verification says finished 0, expected 42, complete false. No all-date verdict. |

### Why prior figures are fragile

Doc 165 reports 147 entry prints and 133 exit prints outside the contemporaneous quoted spread among 237 trades. The changed adaptive population altered one control date. A fixed-size reprice of the older quote ledger added ₹1,557.60 across 26 trades under revised fee slicing. That adjustment does not propagate affordability into later trades.

### Time spent

Doc 169 describes eight grouped accounts in Doc 150. The 114-hour estimate concerned a later serial extrapolation. There is no accepted speedup result for the unfinished comparison. No replay was resumed for this handover.

> No avoided-loss claim can be derived by deleting 43 rows. One changed all-in trade can alter the next quantity, account availability and every later outcome.

*Docs 148-151, 155-156, 163, 165, 169  |  research/audits/doc156/results/verification.json*

[Contents](#contents)

---

<a id="p06"></a>

## 06 · What actually happened live

**Observed failure**

On 22 December, the morning score was frequently unusable. A later isolated reader of the live feed observed one actual paper holding. Its peer comparison worked while the combined grade remained unavailable.

### The first two losses

At 10:40:55 each of the four accounts showed the same two council stops. The 25,500 PE at 09:28:45 fell from ₹79.40 to ₹67.10 on 1,235 units, losing ₹15,190.50 in 97 seconds. The 25,400 CE at 09:56:23 fell from ₹84.85 to ₹71.45 on 975 units, losing ₹13,065 in 63 seconds. Each account was down ₹28,255.50 gross. Only one trade had a depth price. This was an intraday reading. The funded net result remains unknown.

### The first cold probe

At 10:27-10:32 IST, 398 publications gave 796 side checks, 343 usable sides by that probe’s definition and zero qualified grades. The highest coverage was 67.39325. Six request errors occurred. The first proposed fix also produced zero grades in 726 checks and slightly lower mean coverage. The subsequent 48-check attempt had no matched transitions.

| Later observation | Count | Interpretation |
| --- | --- | --- |
| Accepted publications | 7,967 | Earlier isolated reader, actual feed, 13:59:55-15:23:07 IST. Flat CE qualified 6 / 7,684 and PE 1 / 7,647. |
| Held publications | 283 | Repeated observations of Filler’s 25,300 CE, 1,040 units. One holding. See page 25. |
| Six numeric readings | 16 / 283 | 5.65% of the held publications. This is an availability rate. |
| Qualified held grades | 0 / 283 | Best coverage 65.195175 out of 100. |
| Peers reconciled | 283 / 283 | A separate shorter browser sample had 139 / 139 complete peer markups. |

### The repeated pattern

On 21 December all four policies had the same three fills and each lost ₹14,446.25 gross in the reported comparison. On 22 December the first two losses again matched. No causal profit advantage follows from four working account processes.

> The one holding is enough to falsify a claim of reliable delivery on that build. It cannot estimate performance across trades or support an all-day percentage.

*Both Doc 167 reports, section 3 of the prompt audit  |  167\_LIVE\_UI\_MEASUREMENTS\_22DEC.json  |  Docs 155, 165, 170*

[Contents](#contents)

---

<a id="p07"></a>

## 07 · AVWAP and the entry sequence

**Idea 1 of 7   /   15 points**

You wanted the system to recognise significant swings as you do visually, keep only important levels prominent in SIDE WATCH, and wait for the premium itself to confirm a bullish or bearish futures reading.

### Requested sequence

For a call, inspect the ITM put against its preceding session’s 09:15 anchored VWAP. Require an entire completed 15-minute opposing sample below that moving line, a five-minute call bounce and a one-minute follow-through. Mirror the sequence for a put. Check the 100-point ITMs alongside ATM, the 50-point ITMs and one OTM. A bullish future alone should never imply buying a call at any price.

### Installed mechanism

For steps 0, 1, 2 and -1, CE strike = ATM - 50 × step and PE strike = ATM + 50 × step. The 15 points comprise eight one-point option budgets, four single sequence points and three futures points. Each option divides its point between session lines and distinct swings. Current-day and two prior session lines are considered. Shared expiry-day declines can suppress location points while retaining the prior anchor for the sequence.

### How significance is approximated

The option pivot must beat two completed bars on each side with positive incremental volume. Prominence and departure are scaled by the typical range, relative volume and recency. Breaking the earlier range adds weight. The highest-ranked high and low are retained. The pivot minute is included, but it is only knowable after the confirming bars. A conflict with the wider option basket or futures can leave confirmation pending.

### What remains

99 of 283 earlier held publications had a numeric AVWAP reading. Independent swings and cross-chart references do not establish full event-synchronised anchor coverage. Sampled points cannot certify every intrasecond wick. No validated match to your discretionary swing selection exists. The prior and latest 15-minute tests plus compulsory one-minute extension can be stricter than your discretionary practice. Outside the eight roles, confirmation may be unavailable.

> Challenge the sequence with a one-second wick, missing minute, ATM move, expiry change and a futures-only breakout. Ask for the exact confirmed-at time of each pivot and which stage failed.

*apex/option\_swings.py ranked  |  apex/dashboard\_anchors.py  |  apex/static/insight-levels.js 300-469  |  Docs 158-161, 171*

[Contents](#contents)

---

<a id="p08"></a>

## 08 · Which stocks support the position

**Idea 2 of 7   /   20 points**

You asked to see all 50 constituents, their weight in Nifty and how their moves support or oppose the proposed or held trade. A raw count can conceal weakness in a few large stocks.

### Installed mechanism

The independent cash-equity path uses apex/rules/nifty50_20261125.csv. The file contains 50 distinct symbols totaling 100.00%. The calculation uses a dated roster, distinct source histories and comparable endpoints. A verified equity fallback can recover some names. The dashboard can display contributions, opposing names, sector concentration, cash anchors and contextual levels. Direction flips for a put.

| Segment | Budget fraction | Why it matters |
| --- | --- | --- |
| Most recent minute | 60% | Fast impulse. Signed return scaled against a 0.10% move. |
| Prior four minutes | 25% | Acceleration context. Scaled against 0.20%. |
| Earlier ten minutes | 15% | Background. Scaled against 0.10% times the square root of 10. |

### Coverage versus contribution

The three segments do not overlap. The capped return of each stock is multiplied by its weight and the segment fraction. A flat matched return can supply coverage without supporting a direction. Unavailable names leave budget unused. The score is a normalized directional measure. It should not be read as a replication of index points.

### Observed limits

The earlier holding had 281 numeric stock observations. At 11:57:08 only 12 names in the independent file were fresh within five seconds. At 11:57:46 a file just 455 ms old contained 27 fresh names representing 72.16% weight. At 15:20:42 the file lagged by 272.08 seconds. Retaining two publications per second, clock checks and supervised recovery address failure modes, but do not guarantee all 50 matched returns.

> Demand four denominators at once. Which 50 were registered, which were fresh, which had like-for-like returns, and what index weight did those returns cover? Verify the effective roster and corporate actions independently.

*apex/breadth\_live.py 19, 78, 120, 332, 418  |  insight-stocks.js 46-320  |  insight-research.js 398  |  Docs 168, 170-171*

[Contents](#contents)

---

<a id="p09"></a>

## 09 · Visible orders and real buying power

**Idea 3 of 7   /   30 points**

You wanted a compact indication that a large buyer or seller appeared, traded, defended or abandoned a price. You also wanted changes in the number waiting on each side and enough information to decide whether entry was sensible.

### What the score uses

A matched ten-second comparison looks at quantity and order-count imbalance changes with weights 60% and 40%. It requires cumulative volume growth for directional credit. Bid change and midpoint change must agree with the force. No volume growth produces zero directional credit. A simultaneous common component in calls and puts is removed. The selected option owns 12 points, its peers in the eight-role basket share 10.5, and Nifty futures own 7.5.

### What the event detail uses

bookEvents compares the same top price across ordered snapshots, checks up to five levels and separates top order counts from changes over the ladder. A pulse requires a size change of at least half the old top size and at least a tenth of current combined visible quantity. Refill checks a recent depletion, timing and traded volume. The event logic and the ten-second score are distinct.

### What can block a grade

The primary qualification test takes the smaller of two matched top-bid sizes. It checks freshness after the fill and the complete quantity. A separate ladder sweep may show an exit estimate without restoring the grade. At the first held observation, 455 units were displayed for 1,040 held. A gap of 585 units at the top can coexist with a numeric flow reading. An executable peak can also disappear as size thins. Check that a new last price never retroactively creates a full-quantity high.

### Unfinished

250 of 283 earlier held publications had a numeric flow reading. A price moving from first to second level can break top-price continuity. No complete order lifecycle reconstruction, participant count, normal-size distribution by regime, or causal mapping from a specific order to a move is established. Bank and stock futures have no independent vote here.

> Ask which event was seen, which action was inferred and how often a cancellation would look identical. Verify that a newer thin quote cannot borrow quantity from an older ladder.

*apex/static/insight-flows.js 118-223  |  insight-research.js 41-78, 285-331  |  apex/engine/market.py and flow.py  |  Docs 165, 171*

[Contents](#contents)

---

<a id="p10"></a>

## 10 · Open interest and possible covering

**Idea 4 of 7   /   12 points**

You wanted to identify where large sellers may be positioned, what could trap them, and when their attempt to escape might accelerate a premium. Public open interest cannot identify the short side’s owner or hedge.

### Installed mechanism

The score compares two accepted chain receipts at a fixed centre and expiry. It matches call and put observations by strike across up to 21 current-week strikes. It requires at least three matched strikes including the centre. An excessive CE/PE receipt skew withholds evidence. A spot update or repeated publication cannot itself become a new poll.

### Directional assumption

For a call, call OI growth contributes negatively and put OI growth positively after netting within each side. Put orientation reverses the signs. The net effect is bounded with a hyperbolic tangent. Coverage depends on matched strikes and age. This is a directional hypothesis. Both a long and a short exist for each open contract.

### Context kept separate

The display can list up to three concentrations above and below the reference and show offsets within a side. Term views compare distinct expiries when data exists. A separate distress flag looks for falling OI and a new bid above the earlier ask on clock-aligned observations. This is compatible with covering and also with other changes in positioning.

### Unfinished

116 of 283 earlier held publications had numeric OI. The primary factor is a two-poll reading. A complete since-open and 3/5/15/30/60-minute attribution, all-strike migration across weekly and monthly expiries, actual opening cost, hedge inventory and a validated time-to-cover forecast are unproved. A matched weekly and monthly expiry must remain a single observation.

> Hold the chain fixed while spot crosses ATM. Then move exposure between strikes with total contracts unchanged. Look for false directional pulses, future timestamps or an extra vote for a repeated expiry.

*apex/static/insight-flows.js 33-70, 224-302  |  insight-research.js 332-389, 658-669  |  Docs 161, 165, 171*

[Contents](#contents)

---

<a id="p11"></a>

## 11 · How support changes through time

**Idea 5 of 7   /   15 points**

You asked for time-varying support and resistance, the difference between them, an uncluttered map and enough traceability to examine missed trades, premium room and giveback later.

### Installed mechanism

The structure model tracks independent price reactions. A departure of 2.5 zone widths can arm a visit. A return within one width starts a test. Escape by 2.5 widths on the defended side within 90 seconds can confirm it. A two-width breach in the wrong direction or a timeout records failure. Up to eight recent reactions are retained per zone within a 900-second window.

### Strength calculation

For the nearest tested zone, response averages 0.35 × min(travel in widths / 6, 1) + 0.20 / (1 + delay / 45). Defence equals (0.20 + 0.25 × min(count / 3, 1) + response) × exp(-age / 900). Strength rounds 100 × defence / (1 + distance / (6 × width)). These are chosen coefficients. No predictive validation is established.

### What the score and chart retain

Nifty futures own nine points. Each of eight premiums owns 0.75. Support and resistance split their instrument’s allocation. More reactions raise the usable share. The futures history stores strength, level identity and trade markers in five-second buckets for up to 30 minutes. Keep both strengths when comparing S minus R. A 90/90 market differs from a 10/10 market even though both differences are zero.

### Unfinished

Only 19 of 283 earlier held publications had numeric structure. A sparse reaction rule can legitimately stay silent. A stale series can also cause silence. No complete multi-source zone map, independently calibrated breakout likelihood or exhaustive archive of silent opportunities has been proved. Cash and cross-market context must not add AVWAP or depth points again.

> For every missing structure reading distinguish absent prices, no test yet, failed test, expired zone and changed identity. Check whether the strict retest requirement starves the grade even on clean data.

*apex/static/insight-levels.js 108-299  |  insight-research.js 398-418, 670 onward  |  session-panel.js  |  Docs 168-171*

[Contents](#contents)

---

<a id="p12"></a>

## 12 · The six formulas you supplied

**Idea 5   /   Method audit**

The original image proposed execution, market-making and price-impact models. Two related diagnostics are identifiable in the reviewed paths. I did not implement a six-model live predictor.

| Model | Current disposition | What would justify a stronger claim |
| --- | --- | --- |
| Kyle’s lambda | Engine rolling estimate and a separate 90-second dashboard slope proxy for signed volume versus price change. | Establish consistent units and quote timing. The browser estimator uses sampled last-price changes. Do not count both estimates. |
| Roll spread | Browser diagnostic uses 2 × sqrt(-covariance) after at least 20 adjacent pairs and negative lag covariance. | Compare with observed spreads. A nonnegative result withholds the estimate. |
| Square-root impact | No calibrated Y × volatility × sqrt(Q/V) contribution identified in the score. | Match Q, volume window and volatility units per instrument. Separate visible sweep cost from residual impact. |
| Almgren-Chriss | No validated execution schedule optimization in this buyer path. | Model impact and uncertainty without changing the all-in constraint. Any execution change requires separate authority. |
| Avellaneda-Stoikov | No verified inventory-based reservation-price input. | Actual dealer inventory and risk parameters are unobserved. Treat assumed positions as scenarios only. |
| Glosten-Milgrom | No identified informed-trader probability from the spread. | Separate tick size, inventory, news and temporary liquidity. A wide spread alone cannot identify informed activity. |

### An important discrepancy

The design described a midpoint response. The browser slope uses sampled price increments and assigns the sign of a volume increment against a prior quote. Multiple transactions can occur between samples. Engine and browser windows and conventions differ.

### Why this matters

Adding model names without checking independent information would inflate confidence. The strongest use for these diagnostics is to challenge an apparent opportunity after spread, size and impact. No model in this list establishes who is trapped.

> Audit the exact variable, horizon, units and consumers. For every formula ask which decision can change if its output changes while the other inputs stay fixed.

*Original design PDF p. 10  |  apex/quant/micro.py 105  |  apex/engine/quantview.py 67, 163  |  insight-research.js 419-450*

[Contents](#contents)

---

<a id="p13"></a>

## 13 · Seller stress and the buyer’s choice

**Idea 6 of 7   /   8 points**

The requested model would recognise competing selling strategies and distinguish a vulnerable short from a hedged position. The implementation provides conditional scenarios and a narrower wing-IV score.

### What earns eight points

The score combines calls and puts at each strike into a relative volatility reading, using IV and vega where available. Up to ten legs span five strikes. Two symmetric wing distances have up to four points each. A local quadratic smile adjustment aims to remove translation due to the future moving. Spread uncertainty can consume the residual. Extrapolating a badly changed smile is unsafe.

### What is scenario analysis

The research panel contains twelve templates. They cover short call, short put, straddle, strangle, call and put credit spreads, iron condor, iron butterfly, call and put 1×2 ratios, asymmetric short strangle and a delta-hedged straddle. It considers ±50 and ±100 point moves over five minutes. These hypothetical marks do not identify a real short account, its entry date, hedge, roll or margin call. Scenario losses are excluded from the wing vote.

### How the buyer comparison works

When flat the panel examines up to eight roles. It uses available full-size prices, charges, Greeks and a nearby tested futures barrier. It reports required moves for +10%, +20% and +30% net scenarios at unchanged IV and IV down one point. A sufficiently supported, confirmed contract with positive adverse-IV room may rank by that room, then friction. While holding it focuses on the actual contract. A blank ranking can be accurate.

### Unfinished

247 of 283 earlier held observations had numeric wing evidence. The broader catalogue of covered, inverted, rolling and cross-expiry portfolios is incomplete. There is no validated prediction of forced buying. A hypothetical five-minute best case is neither a return forecast nor a new trading source.

> Try two portfolios with identical option quotes and opposite net exposure. Check that the UI describes conditional stress and that the supposed best contract cannot rank on stale or partial size.

*apex/static/insight-flows.js 303-399  |  insight-research.js 79-272, 605-639  |  session-panel.js 247-323  |  Docs 165, 171*

[Contents](#contents)

---

<a id="p14"></a>

## 14 · One score without false confidence

**Idea 7 of 7   /   Composite**

You wanted one signed score, a detailed explanation of the likely action and a way to judge a decision independently of its result. The installed score is an advisory balance. Its thresholds are design choices.

### How the six votes combine

Each factor supplies a signed value from -100 to +100 and quality from 0 to 1. Points = budget × quality × value / 100. Coverage = sum of budget × quality. Positive and opposing evidence retain bounded within-factor disagreement. The same overlap enters both sides and cancels in the net. Missing evidence keeps its original budget.

| Decision | Exact behavior to check |
| --- | --- |
| Availability | At least 75 coverage, an eligible selected quote, matched flow, valid identity and full top-bid quantity. A stale held mark disqualifies the current reading. |
| Uncertainty | Let P and N be gross positive and opposing points. Net = P - N. Missing = 100 - coverage. Bounds = net ± missing. |
| Conflict | If P + N is at least 30 and 2 × min(P,N) / (P + N) is at least 0.5, the evidence is contested. |
| Robust direction | The smaller side plus missing budget must be strictly less than one third of the larger side. Pending confirmation, a counter-signal or conflict can force Mixed. |
| Grade | With all tests met, lower bound at least +35 earns Well supported. Upper bound at most -35 earns Poorly supported. Other available cases are Mixed. |

### What is still weak

Budgets restrict explicit reuse. They cannot eliminate correlation. One move can affect stocks, futures, premium, depth and IV simultaneously. No independent validation establishes the weights, cutoff, conflict rule or expected return of a grade. A partial balance can remain useful while the full grade is withheld.

> Ask whether directional evidence and full-size execution readiness should be displayed separately. Treat this as a product question. Do not change the threshold or sizing during the audit.

*apex/static/insight-model.js 4-115, 143-188  |  insight-flows.js 147-178  |  Docs 161, 169, 171*

[Contents](#contents)

---

<a id="p15"></a>

## 15 · Why the grade stayed blank

**Idea 7   /   Failure reconstruction**

At 14:22:52 the earlier private reader measured its highest held coverage. The best bid had 2,275 units for 1,040 held. Matched flow and the essential quote test both passed. The grade still fell short by 9.804825 covered points.

| Reading | Numeric / 283 | Covered / budget | Missing |
| --- | --- | --- | --- |
| AVWAP | 99 | 7 / 15 | 8 |
| Nifty stocks | 281 | 7.9608 / 20 | 12.0392 |
| Queue change | 250 | 30 / 30 | 0 |
| Open interest | 116 | 12 / 12 | 0 |
| Tested structure | 19 | 0.234375 / 15 | 14.765625 |
| Wing IV | 247 | 8 / 8 | 0 |
| Total at best coverage | 16 with all six | 65.195175 / 100 | 34.804825 |

### An audit of the arithmetic

The observed signed balance was +7.815047. Applying the missing-budget bounds gives -26.989778 to +42.619872. The range crosses zero. Reading that positive balance as a bullish probability would overstate confidence.

### Sensitivity to missing inputs

Holding everything else fixed, perfect AVWAP alone would yield 73.195175, still short. Perfect stocks alone would yield 77.234375. Perfect structure alone would yield 79.9608. These are arithmetic sensitivity checks. No such simultaneous observations have been established.

### Where the missing points concentrated

Across 283 held publications, mean coverage was 47.5042. Missing structure evidence, AVWAP and incomplete stock evidence left an average 14.9854, 13.1555 and 12.5662 points unused. Together they account for about 77.5% of missing coverage. Removing the top-bid requirement alone would still have yielded zero grades.

> Separate missing coverage, actual disagreement and the current quantity shortfall. Measure how many held seconds each cause explains, including overlaps and missing publications.

*Doc 170, actual feed  |  livecheck/measurements.json, phase.heldCE and best.heldCE  |  insight-model.js 33-57  |  Page 25*

[Contents](#contents)

---

<a id="p16"></a>

## 16 · Which books agreed with the trade?

**Conductor and accountability**

You wanted the source identified and every eligible peer in that conductor classified as for, against, neutral or unavailable. The peer strip and the market score use different evidence and should fail independently.

### Membership and direction

The five source roles are Leader (ts_c20_9y), Opening range (spot_orb45), Pullback (apex_edge), Breakout (noise_brk) and conditional Filler (spot_pb45). Start with the day’s eligible roster. Resolve aliases, exclude the source and deduplicate identities. A same-side holding supports the position, an opposite holding opposes it. Flat is neutral with pending shown separately. Missing or invalid is unavailable.

### What was observed

The 25,300 CE from Filler first appeared at 14:20:09 on 22 December. The first subsequent flat observation was 14:22:59. Leader and Pullback held 25,400 puts against the call. Opening range and Breakout were neutral. Pullback later flattened. Exposure does not establish that another book would initiate a new trade at this price. The three comparison accounts cast no votes.

### Entry review versus current state

The entry review looks for the last matching input at or before trigger, no more than 1.25 seconds earlier. It checks contract and row identity. Saved attribution includes signed factors, coverage and origin. A good exit or bad outcome cannot supply missing pre-trigger evidence. The two observed morning losses lacked usable entry evidence.

### Unfinished

A fresh real holding on the installed build still needs proof from trigger to exit. A supported loser and a poorly supported winner should be possible. An ungraded winner must stay ungraded. Current peers cannot be silently substituted for historical peer positions. A complete causal peer timeline for every prior trade is unproved.

> Verify text and visibility of every expected peer while one score module is unavailable. Valid positions must survive a scoring failure. A stale position must withdraw current claims.

*apex/engine/alignment.py 40 onward  |  apex/static/insights.js 27-81, 143-198  |  insight-model.js 190-325  |  Docs 157, 170*

[Contents](#contents)

---

<a id="p17"></a>

## 17 · What the buyer can actually see

**Interface   /   Delivery**

You asked to keep the earlier dashboard, add fast navigation at the top, avoid visual noise, and see both a quick decision and a paragraph that explains what the system would do now and why.

### Surface and behaviour

The LIVE area can show a call and put comparison while flat, then follow the held contract. The source and peer strip, score breakdown, confirmation steps, missing reasons and decision text serve different purposes. SIDE WATCH and the detailed panels carry the wider context. Panel jumps and the Scores control are meant to recover the view even after an earlier preference. A saved layout can affect visibility.

### One confirmed defect

At 11:57:47 the older indicator file contained 192 rows for 162 completed minutes, 45 indicators off and no phase. A 30-row offset could make healthy inputs look unusable. The corrected path links indicator history to the AVWAP bar capacity. This addresses one alignment defect. Other panels have their own histories, clocks and failure modes.

| Doc 171 private check | What it demonstrated | What remains unknown |
| --- | --- | --- |
| Cold generated fill | Four neutral peers, zero of six factors. History was absent. | How quickly a fresh actual tab recovers. |
| Warm generated CE and PE | Balances +63.40 and -63.40, both with 86.93 coverage. | Frequency and correctness under real changes. |
| Bid from 2,000 to 1 for 975 held | All six numeric, +63.23 observed. Grade withdrawn. Peers visible. | Held recovery through real feed gaps. |

### Receipts still missing

The observer and the browser record different things. A server publication, calculation, rendered text, expanded content and a foreground view are five separate checks. In the earlier QA11 sample 851 / 878 met the timed visibility criteria. Only 62 of those 851 showed six numbers. None qualified. The installed build still lacks a full user-screen receipt, acceptance of the redesign and an explanation of every skipped setup.

> Read the paragraph as a buyer. Does it name the decisive support, strongest objection, missing quantity or data, next confirmation and actual engine action? Challenge any implication that the advisory panel placed the trade.

*apex/engine/indpanel.py 233  |  static/insights.js 246-518  |  dashboard-health.js 47, 100  |  session-panel.js 247-426  |  apex/session\_evidence.cjs  |  Docs 167-171*

[Contents](#contents)

---

<a id="p18"></a>

## 18 · What the percentages mean

**Forecasts   /   Calibration**

You asked why a trade should run, how far it can run, what could invalidate it and why a high label so often precedes a loss. Several different numbers currently answer different questions.

| Reading | Meaning and boundary |
| --- | --- |
| Forecaster and Forecast Lab | Earlier forecast work provides a view and an observation path. No isolated incremental benefit to champion entries has been established. Inspect every proposed link to the conductor. |
| Target reach | A first-passage estimate concerns hitting a target before the competing boundary under assumptions. Keep raw and adjusted outputs separate. Neither is realized net profit. |
| Held odds | Early estimates use a source prior. From 60 seconds the held table uses information including top bid against entry ask. It cannot certify a whole-position liquidation. Beyond 1,800 seconds the table is unavailable. |
| Buyer scenarios | A move needed for +10%, +20% or +30% is a requirement under an IV assumption. It carries no empirical success rate. |
| Combined score | Signed evidence and its missing budget. A +63 balance does not mean a 63% probability. |

### The difficult cases

The two morning losses were labelled HIGHER ODDS in the audit. Their raw +20% reach readings were 35.0% and 34.6%, adjusted to 31% and 30%. The display used 30 minutes. Both holds ended inside 100 seconds. The revised table prefers adjusted values. Two losses warrant a trade review. They cannot by themselves establish probability calibration.

### Available calibration evidence

The reference covers 237 trades over 41 days through 18 December. Doc 165 reports Brier scores, lower being better. With equal weight per trade the revised estimate scored 0.14260 versus 0.14492 over 158 trades. With equal weight per observation it scored 0.15131 versus 0.14624 over 3,520 marks. At 60 seconds it scored 0.22283 versus 0.21034 over 157 observations. The reported uncertainty includes no difference.

> Require the event, horizon, as-of time, reference population and sample size beside a percentage. Compare calibration by independent date and by trade. Many marks from one long hold can dominate a pooled result.

*Docs 50, 56, 60-62, 115-123, 152, 165 and 167  |  apex/engine/reach.py, summit\_odds.py and its table  |  apex/static/app.js 966, 2449-2549*

[Contents](#contents)

---

<a id="p19"></a>

## 19 · What a paper fill can prove

**Accounting   /   Operations**

The earlier Claude and Gemini reviews found consequential errors. Some were corrected. Some findings described intentional rules. A charge estimate on the same quantity still leaves a different question from what the account could actually afford and execute.

### Corrections with a clear mechanism

Doc 165 C-01 to C-04 cover the Pressure sweep after the signal delay, flow classification against raw prints, a moving-smile adjustment and zero directional queue credit without traded-volume growth. H-01 to H-17 cover dated slicing, theta units, retained locks, stale marks, OI identity, bar gaps, breadth, restored reviews, clock and reference problems. Inspect the per-item dispositions. They are not 17 declarations of fixes.

### Four distinct ledgers

Separate reported gross paper capital, same-quantity quotes less estimated fees, a funded account recalculating affordable lots and available depth at every fill, and any broker-confirmed result. Doc 165 H-18 remains partial. Next prints can be unobtainable for the entire position. Emergency flattening can still occur without depth. Never convert missing depth into a zero-cost fill. The local slicing code uses 3,510 units from 5 October to 1 November 2026 and 1,755 from 2 November for 65-unit lots.

### Policy choices retained

An occupied summit_turn can hold for up to 1,800 seconds. The re-entry comparison can span owners. The premium-only mode can replace a spot trail deliberately. A stale holding, a safety rule and a missing entry are different failure modes. These deserve policy review if the owner asks. I did not authorize a change by treating them as bugs.

### Operations and custody

Earlier startup checks found session and calendar limitations. Calendar coverage alone can warn at launch. A partial 2027 list remains a maintenance issue. I have no verified clean-machine receipt from the friend or fresh broker authentication. A previous repository push does not establish that the current workspace is on GitHub. No secret, session or market recording belongs in this handover.

> Reconstruct one affordable full-size round trip with order slices, fee dates, depth, delay, available balance and the following entry. Mark unsupported legs explicitly. A broker result requires broker records.

*Docs 163-166  |  apex/config.py 52-63, 868-877, 1007  |  run\_apex.py 379-382  |  apex/engine/paper.py, flow.py, summit\_policy.py*

[Contents](#contents)

---

<a id="p20"></a>

## 20 · Faster sections, missed deadlines

**Performance   /   Engine**

Doc 176 compared generated workloads with Doc 175. Each row below reads old to revised. Times are milliseconds. A lower 95th percentile can coincide with more missed deadlines.

### Where the time went

The engine starts three minute-panel workers early and prepares the batch before releasing them. It maintains a rolling median index, shares depth calculations and reuses validated book summaries and chart cells. Direct minute dispatch improved in 69 of 72 pairs. That probe lacked a nightly levels file and excluded disk completion and browser paint.

| Test and scope | Pairs | p95 in ms | Adverse result or limit |
| --- | --- | --- | --- |
| 150 options, original | 1,200 | 30.09 → 24.31 | Over 100 ms fell from 3 to 2. Peak still 129.07. |
| 150 with depth | 1,200 | 20.52 → 19.15 | Peak rose 65.75 → 73.91. |
| Publication only | 1,600 | 7.53 → 7.21 | p99 rose 19.01 → 21.63. |
| Pinned whole loop | 4,200 | 64.75 → 63.57 | 78 misses each. Over 300 ms rose 2 → 3. |
| Pinned publish | 840 | 25.89 → 21.80 | Two misses each. |
| Launcher priority loop | 2,100 | 44.55 → 43.85 | Misses 2 → 3. p99 rose 70.32 → 71.27. |
| Launcher priority publish | 420 | 15.91 → 12.80 | No loop guarantee. |

### The more demanding clock

From scheduled start through completion, counts over 100 ms rose 346 to 375 on the pinned test and 4 to 6 at launcher priority. All three revised long loops in the latter coincided with the one-second calculation and publication. At index 1571 quant view used 44.77 ms. The three pinned loops over 300 ms had no publication. The longest spent 259.24 ms in books.

### Which code was measured

The first revision produced the 9,000 main pairs, 1,600 publication pairs and 1,701 synchronous save pairs. The final revision changed paper.py and added test176_queue.py. The private 2,100 scheduled pairs used that final version. These were two isolated engines. Task count, input count and independent market days are different units.

> Recalculate both duration and completion from the original schedule. Keep late wakes, first calls, reversed order, busy books and overlapping phases. Adding individual phase percentiles gives a misleading total.

*Docs 172-176  |  Doc 176 sections 2-4, 7 and archived timings  |  apex/engine\_main.py 372, 415, 1849, 1914, 3723, 3955*

[Contents](#contents)

---

<a id="p21"></a>

## 21 · Where the save cost moved

**Performance   /   Integrity**

On some workloads the engine returns sooner because the writer formats a frozen copy. The file can still finish later. Both clocks matter for recovery and for contention with the next update.

### What changed

The 256-position path can reuse validated headers and patch small changes to flat triggers. The final async writer can encode eligible immutable scalar snapshots. Unsafe shapes take a conservative path. The optional 32-index quota lost its 144-pair comparison and was rejected. Watch for same-length rule edits while flat, mutable nested values that bypass touch, retries and a superseded save.

| 256-position case | Median ms | p95 ms | Faster / 12 |
| --- | --- | --- | --- |
| Cold distinct capture | 116.08 → 55.51 | 350.08 → 209.37 | 11 |
| Cold distinct durable | 130.55 → 165.34 | 361.67 → 342.75 | 3 |
| Cold shared capture | 21.01 → 27.89 | 79.02 → 135.65 | 2 |
| Warm distinct capture | 20.89 → 16.51 | 40.57 → 124.89 | 11 |
| Edited distinct capture | 112.36 → 38.25 | 313.95 → 178.67 | 11 |

### Integrity evidence

All 72 paired files in the durable test matched. With 12 pairs per row, p95 equals the maximum. A separate 96-book exercise compared 220 delayed captures with 44 repeated reads. Doc 176 records 684 selected Python checks and 19 JavaScript suites on readback, plus startup and four policy scenarios with 14 selected trade records. The separate 62 checks before installation may overlap.

### Feed evidence

Two 30,000-callback experiments exercised an interrupted state writer. Two more exercised compressed recording. The reported checks recovered the expected sequence. A 10 Hz engine can sample several incoming events at once. Neither a saved sequence nor matching selected indicators certifies every possible trading decision or rules out a future feed gap.

### Earlier performance work

Doc 172 recovered interrupted state writes and matched 1,800 publication pairs. The actual 1.11-second stall remains unexplained. Doc 173 reduced gamma-map work. Doc 174 found a wide-chain regression. Doc 175 improved that p95 but its worst 150-option step rose from 115.49 to 139.37 ms. These trials used different conditions. Their percentage gains cannot be compounded.

> Trace exchange or broker delivery, callback, recording, strategy snapshot, publication, screen and durable file independently. A clean local sequence cannot account for a message the broker never delivered.

*Docs 172-175  |  Doc 176 sections 5-7  |  apex/engine/paper.py  |  tests/test176\_queue.py, test176\_capture.py, test176\_wire.py  |  176\_ENGINE\_MEASUREMENTS\_22DEC.json*

[Contents](#contents)

---

<a id="p22"></a>

## 22 · How the requests carried forward

**Accountability   /   Original requests**

Use Doc 169’s 31 numbered request groups as a cross-reference. These groups overlap. This is a reconstruction of the owner’s intent and the evidence available now, without guessing the meaning of missing multiple-choice options.

| Doc 169 IDs | Work and record | Where it stands |
| --- | --- | --- |
| 01-03 | Forecaster, silent periods, premium movement, heavyweights, sister indices, Greeks. Docs 50-63. | Pages 3-5, 8, 18. No measured entry advantage. |
| 04-07 | Completion claims, shadow comparisons, regime ensemble and Gemini reviews. Docs 66-74, 92, 95, 98, 105-113. | Earlier reviews exposed errors. No current independent funded ranking. |
| 08-12 | Giveback, runners, policy comparisons, latency, after-cost studies and the 114-hour estimate. Docs 115-156. | Pages 4-6, 18-21. Installed policy comparison unfinished. |
| 13-16 | Futures, eight option charts, visual swings, confirmation, 50 stocks. Docs 157-161. | Pages 7-8. Partial measured coverage. |
| 17-22 | Flow, OI, support, formulas, sellers, composite and decision quality. | Pages 9-15. Scope and inference limits remain. |
| 23-25 | Design, jump controls, preserving UI, live peers, widening score inputs. | Pages 16-17. One real peer sample. No full user-screen receipt. |
| 26-29 | Independent audit responses, four accounts, release, calendar, local process reporting. | Pages 2-3, 19, 23. Current release unverified. |
| 30-31 | Failures, live evidence, repeated reviews, honest scoring. Docs 167-171. | Pages 6, 15-17. Earlier failure established. |
| Later requests | Publication, one-second and book spikes, load and storage. Docs 172-176. | Pages 20-21, 23. Measured gains and regressions. |

### A concrete example from November

Doc 113 found that the claimed 12 green / 4 red days were gross. Under the study’s own later 50-basis-point deduction, 8 / 8 remained with R-032 and 9 / 7 without. Old source trades and incomplete expansion history were reused. The reported 43 matching hashes and 29 passing tests did not resolve those issues.

> Keep the old ensemble, the Summit baseline, later Summit variants and the current lead distinct. A shared name such as conductor does not imply the same roster or logic across dates.

*Doc 169 request trace and five specialist reports  |  Docs 71-74, 92, 95, 98, 105, 113, 148-176*

[Contents](#contents)

---

<a id="p23"></a>

## 23 · What I would reopen first

**Accountability   /   Open work**

The owner asked for reliable decisions during a trade. I should have kept that outcome open even as individual code changes passed. A list of tests and reviewers was a poor substitute for observing the result.

### 1   The product failed during the sampled holding

The strongest direct finding is zero qualified held grades in 283 publications. A correct refusal to grade thin evidence and a product that rarely supplies enough evidence can both be true. Check the loss of usable history, scarce structure tests and intermittent weight first. Preserve the actual evidence and explain each blocked condition to the buyer. Never award missing points to make the panel look complete.

### 2   The trading hypothesis remains unproved

The proposed fear signal needs a time-stamped chain of evidence before a move. Separate seller stress from ordinary trend, an IV shock, expiry effects and a refreshed quote. Compare otherwise similar opportunities with and without the signal. A panel-only inference cannot have caused a fill. Track what each policy would have received before any veto and what the occupied account missed.

### 3   Contention during the market deserves scrutiny

Doc 174 reports local task activity in 121 of the 302 affected minutes from 10:27 through 15:28. Loops over 300 ms occurred at 1.80 times the rate in those minutes. Slowdown preceded the first recorded local Apex job. Host conditions and storage also varied. I cannot assign a fraction of the slowdown to a particular process, or promise that a separate process had no effect. Separate a file edit, its load time and its actual runtime effect.

### 4   My process and the limits of the reviews

I ended earlier work with unresolved acceptance conditions and overstated readiness. Doc 169 records five specialist reviews. Doc 176 used four groups of three with three delegated slots at a time. Those are work assignments. They are not independent full product certifications. The standing preferences cover the right-side activity and memory monitor, truthful unavailable metrics, cleanup of task-owned work alone and no assumed personal details.

> This handover adds documentation only. I did not run a replay, start agents, launch the app, deploy or push changes. The earlier 24 December, 16:00 IST boundary gives no permission to resume. The latest instruction is still no replays.

*Docs 163-171  |  Doc 174 incident timeline and section 1  |  Doc 176 sections 3, 6-7  |  Standing owner instructions*

[Contents](#contents)

---

<a id="p24"></a>

## 24 · What would change each verdict

**Independent review   /   Acceptance**

Start with the admissible evidence already on disk. The later observations described below are acceptance criteria only. This document authorizes no replay, session, broker access or experiment.

### A   Static review available now

Compare local hashes first. Trace a call and put from source through trigger, account occupancy, fill, evidence, grade, publication and displayed text. Recompute the bounds on page 15. Challenge the selected strike, date, timezone, quote age, top size, stale fallback, aliasing and reset logic. Compare the historical result tables with the accompanying JSON. Preserve conflicting observations.

### B   Live delivery still needs direct evidence

With separate authorization, capture a fresh flat view and real held calls and puts through exit. Include cold start, recovery, ATM shift, a contract outside the usual roles, partial depth and an observer or UI interruption if observed. Match publication to the foreground browser and its viewport. Report elapsed seconds, gaps, numeric readings, qualified grades, reasons, peer identities and time to first visible value. Report missing intervals as unknown. Preserve pre-trigger and peak states.

### C   Strategy comparison still needs causal evidence

Freeze the exact source population, policies and control before comparison. Count proposals, source blocks, account occupancy, guard decisions, price and funding failures, fills and exits per rule. Include every date and zero-trade day. Use the same obtainable-price convention, all-in lots, latency, dated fees and independent balances. Separate entries avoided from trades displaced later. Track the original 43 and 32 identities and every new runner or loss.

### D   Evidence that could support a trading claim

Report gross, funded net, unpriced legs, trades, green and red dates, worst day, drawdown, median day, giveback and uncertainty by day. Compare trigger, first affordable price, peak full-size bid and exit. Hold out later days before fixing thresholds. For performance compare raw incoming and recorded counts, stale ages, backlog, p95, p99, worst lateness, writer completion and actual fills across all four accounts.

> No fixed number of tests proves daily profit, zero lost ticks or zero future bugs. A single contrary observation can invalidate a universal claim. Report the narrowest claim each test actually supports.

*Doc 165 limitations  |  Doc 169 trading and gate checks  |  Doc 170 live counts  |  Docs 171 and 176 generated checks*

[Contents](#contents)

---

<a id="p25"></a>

## 25 · The first observed holding

**Field evidence   /   22 December**

This archived isolated browser followed the real feed. It shows the first observed held state at 14:20:09 IST. The clock marks the screen observation. The user’s own tab and the later installed build were not measured by this image.

[Original archived screen, reproduced on PDF page 25](../output/pdf/177_APEXOPTIONS_HANDOVER_22DEC.pdf#page=25)

### What the image establishes

The strip identifies Filler, two opposing and two neutral peers. Six current readings are blank. The bid covers 455 of 1,040 units. The pre-trigger balance is -8.09 points with no grade. A separate calculator had three values in that wall second, without a shared publication ID for the image.

### What changed by 14:22:52

All six were numeric in the reader. The signed contributions were AVWAP -3.0000, stocks +2.3991, queues +9.1598, OI -2.5817, structure +0.0797 and wing IV +1.7582. Only 17 stocks scored. One of eight premiums had a tested reaction. The full bid passed, while coverage failed. See page 15.

### Sampling limits

The reader covered 4,709 of 4,993 wall seconds. There were 699 skipped publication numbers, 24 age rejections and 47 file errors. Full bid was present on 138 of 283 held observations. None of these counts identifies how many exchange ticks reached the broker.

> The screenshot captures a claim the code could make at that moment. It cannot establish continuous visibility or what the owner saw on another tab.

*D:/ApexRepair169-2b8e2e16/livecheck/  |  screen2/peer.png, MEASUREMENTS.md, REPORT.md, measurements.json  |  Doc 170*

[Contents](#contents)

---

<a id="p26"></a>

## 26 · Independent teardown request

**Reviewer brief   /   Copy to both reviewers**

Give Claude and Gemini the same request separately. Let each reach its own verdict before comparing their reports. The Markdown copy contains links to local evidence. A PDF alone cannot establish code correctness.

### Scope

Review D:/ApexOptions and Doc 177 independently. Use 177_REVIEW_INDEX_22DEC.json to identify the reviewed working tree. Treat every claim in Doc 177 and my earlier documents as contestable. Preserve the owner’s buyer-only, all-in, no added time walls, no unapproved routing changes and no-replay constraints. Use read-only inspection and arithmetic on saved evidence. Do not edit files, run project code, replays or tests, start services, touch workers, call a broker, inspect credentials, or publish anything.

### Challenge the product

Start with the original design, the Doc 169 request trace, both Doc 167 reports and the live measurements. For each idea identify the consumer, numerator, denominator, actual contract coverage, timing, missing-data behaviour and whether it changes an order. Recompute the held failure and verify which peer evidence reached the screen. Show counterexamples to stale grades, duplicated evidence and retrospective entry labels. Separate data unavailable by design from missing implementation.

### Challenge trading and engineering

Audit the actual lead and three controls. Trace source, veto, fallback, pressure, locks, fills, costs, compounding and the source of each probability. Challenge the Summit comparison and any claim that sellers were forced to cover. Identify how a failed policy can still pass every fixture. Recalculate selected performance results from saved pairs. Separate first and final revisions, duration and schedule, capture and durable completion. Identify risks to trade logic, tick integrity and host stability.

### Required return

For every requirement give a verdict, file and exact line or saved observation, revision, counterexample, user impact, smallest defensible correction, test that could falsify it, and remaining unknowns. Rank by harm and confidence. Name the strongest supported achievements too. List mistakes in this handover explicitly. If the source differs or evidence is missing, say so. Finish with separate verdicts for visible delivery, trading value, accounting, operational readiness and the limits of the evidence.

> Index SHA-256   2a9e4b81231c8ab6a73b3fa798ab4a2622a4c7f42286bf409c4a605799851995

*Doc 177  |  22 December 2026 IST  |  Source review only  |  Companion 177\_REVIEW\_INDEX\_22DEC.json*

[Contents](#contents)

---

## Local evidence links

The links below are conveniences for reviewers with repository access. Missing or changed paths should be reported. The index covers selected files and does not supply their contents.

### Additional primary observations outside the repository

The archived isolated browser image is reproduced on PDF page 25. These original field files are outside the 510-file workspace index. They may be missing on a second machine. Check these SHA-256 values on the original host.

- `D:/ApexRepair169-2b8e2e16/livecheck/measurements.json` · `74b1db703fe46c0131cc777b4319b09c7b50f81210e14bdad4477fdf2e969dff`
- `D:/ApexRepair169-2b8e2e16/livecheck/screen2/peer.png` · `c5cc1515e83776939153426e4b36d9c64f2199400dbcafd10da5ba126f7a25ba`
- `D:/ApexRepair169-2b8e2e16/livecheck/MEASUREMENTS.md` · `1e92ad4081a65b49f5ffa8383acc464f1e1da6670f266df1ad0169f29a23141a`
- `D:/ApexRepair169-2b8e2e16/livecheck/REPORT.md` · `116afdf6dfc07dd9144c70ae659e8c7818ed5badde61361d243682b9f9524f36`

The independent calculator observed the strongest held coverage at 2026-12-22 14:22:52 IST. These are selected aggregates from the archived field measurements. The mean over 283 observations and the contribution at one instant answer different questions.

| Factor | Numeric / 283 | Budget | Mean covered | Mean missing | Covered at 14:22:52 | Signed at 14:22:52 |
| --- | --- | --- | --- | --- | --- | --- |
| AVWAP | 99 | 15 | 1.844523 | 13.155477 | 7.0 | -3 |
| Nifty stocks | 281 | 20 | 7.433801 | 12.566199 | 7.9608 | 2.399122 |
| Queue change | 250 | 30 | 26.443463 | 3.556537 | 30 | 9.159763 |
| Open interest | 116 | 12 | 4.891472 | 7.108528 | 12 | -2.581678 |
| Support & resistance | 19 | 15 | 0.014576 | 14.985424 | 0.234375 | 0.079687 |
| Wing IV change | 247 | 8 | 6.876325 | 1.123675 | 8 | 1.758153 |

### Design and live measurements

- [output/pdf/Apex_Seven_Ideas.pdf](../output/pdf/Apex_Seven_Ideas.pdf)
- [output/design/Apex_Seven_Ideas.html](../output/design/Apex_Seven_Ideas.html)
- [research/release168/passive-live-check-22dec.json](../research/release168/passive-live-check-22dec.json)
- [research/audits/doc156/results/verification.json](../research/audits/doc156/results/verification.json)

### Policy and execution

- [run_apex.py](../run_apex.py)
- [apex/config.py](../apex/config.py)
- [apex/engine_main.py](../apex/engine_main.py)
- [apex/engine/conductor.py](../apex/engine/conductor.py)
- [apex/engine/summit_entry.py](../apex/engine/summit_entry.py)
- [apex/engine/summit_policy.py](../apex/engine/summit_policy.py)
- [apex/engine/summit_odds.py](../apex/engine/summit_odds.py)
- [apex/engine/reach.py](../apex/engine/reach.py)
- [apex/engine/paper.py](../apex/engine/paper.py)
- [apex/engine/alignment.py](../apex/engine/alignment.py)
- [apex/engine/market.py](../apex/engine/market.py)
- [apex/engine/flow.py](../apex/engine/flow.py)
- [apex/engine/indpanel.py](../apex/engine/indpanel.py)
- [apex/engine/dashboard_evidence.py](../apex/engine/dashboard_evidence.py)

### Evidence, scoring and display

- [apex/breadth_live.py](../apex/breadth_live.py)
- [apex/dashboard_anchors.py](../apex/dashboard_anchors.py)
- [apex/engine/summit_odds.json](../apex/engine/summit_odds.json)
- [apex/evidence_recorder.py](../apex/evidence_recorder.py)
- [apex/option_swings.py](../apex/option_swings.py)
- [apex/rules/nifty50_20261125.csv](../apex/rules/nifty50_20261125.csv)
- [apex/session_evidence.cjs](../apex/session_evidence.cjs)
- [apex/static/app.js](../apex/static/app.js)
- [apex/static/dashboard-health.js](../apex/static/dashboard-health.js)
- [apex/static/insight-flows.js](../apex/static/insight-flows.js)
- [apex/static/insight-levels.js](../apex/static/insight-levels.js)
- [apex/static/insight-model.js](../apex/static/insight-model.js)
- [apex/static/insight-research.js](../apex/static/insight-research.js)
- [apex/static/insight-stocks.js](../apex/static/insight-stocks.js)
- [apex/static/insights.css](../apex/static/insights.css)
- [apex/static/insights.js](../apex/static/insights.js)
- [apex/static/session-panel.js](../apex/static/session-panel.js)

### Earlier reviews and probability research

- [docs/50_FORECAST_LAB_V2_AND_PENDING_WORK.md](50_FORECAST_LAB_V2_AND_PENDING_WORK.md)
- [docs/56_BUILD_13NOV_EVENING.md](56_BUILD_13NOV_EVENING.md)
- [docs/60_THIRTY_AGENT_SEARCH_14NOV.md](60_THIRTY_AGENT_SEARCH_14NOV.md)
- [docs/61_CODE_REVIEW_15NOV.md](61_CODE_REVIEW_15NOV.md)
- [docs/62_REVIEWER_BRIEF_15NOV.md](62_REVIEWER_BRIEF_15NOV.md)
- [docs/69_SHADOW_PERFORMANCE_AND_NEXT_ACCOUNT_20NOV.md](69_SHADOW_PERFORMANCE_AND_NEXT_ACCOUNT_20NOV.md)
- [docs/71_FAIR_TEARDOWN_OF_DOC70_21NOV.md](71_FAIR_TEARDOWN_OF_DOC70_21NOV.md)
- [docs/72_GEMINI_REPAIR_HANDOFF_21NOV.md](72_GEMINI_REPAIR_HANDOFF_21NOV.md)
- [docs/74_DOC73_FOLLOWUP_REVIEW_21NOV.md](74_DOC73_FOLLOWUP_REVIEW_21NOV.md)
- [docs/92_INDEPENDENT_GEMINI_PROFITABILITY_AND_CODE_REVIEW_22NOV.md](92_INDEPENDENT_GEMINI_PROFITABILITY_AND_CODE_REVIEW_22NOV.md)
- [docs/95_DOC93_94_CORRECTION_VERIFICATION_23NOV.md](95_DOC93_94_CORRECTION_VERIFICATION_23NOV.md)
- [docs/98_INDEPENDENT_DOC96_97_CODE_AND_CLAIMS_REVIEW_23NOV.md](98_INDEPENDENT_DOC96_97_CODE_AND_CLAIMS_REVIEW_23NOV.md)
- [docs/105_INDEPENDENT_DOC99_104_AUDIT_AND_GEMINI_REPAIR_HANDOFF_24NOV.md](105_INDEPENDENT_DOC99_104_AUDIT_AND_GEMINI_REPAIR_HANDOFF_24NOV.md)
- [docs/113_INDEPENDENT_DOC111_112_VERIFICATION_AND_GEMINI_HANDOFF_25NOV.md](113_INDEPENDENT_DOC111_112_VERIFICATION_AND_GEMINI_HANDOFF_25NOV.md)
- [docs/115_27NOV_GIVEBACK_ENTRY_REACHABILITY_AND_RUNNER_RESEARCH_28NOV.md](115_27NOV_GIVEBACK_ENTRY_REACHABILITY_AND_RUNNER_RESEARCH_28NOV.md)
- [docs/116_WHY_IT_GIVES_BACK_FIRST_PASSAGE_STUDY_28NOV.md](116_WHY_IT_GIVES_BACK_FIRST_PASSAGE_STUDY_28NOV.md)
- [docs/117_CURRENT_SYSTEM_ON_ALL_RECORDED_DAYS_28NOV.md](117_CURRENT_SYSTEM_ON_ALL_RECORDED_DAYS_28NOV.md)
- [docs/118_REACH_CARD_V2_STOP_CHANCE_AND_OPENING_RANGE_28NOV.md](118_REACH_CARD_V2_STOP_CHANCE_AND_OPENING_RANGE_28NOV.md)
- [docs/119_FULL_ENGINE_REPLAY_OF_EVERY_TAPE_29NOV.md](119_FULL_ENGINE_REPLAY_OF_EVERY_TAPE_29NOV.md)
- [docs/120_WINNERS_LOSERS_AND_WHAT_LETS_A_TRADE_RUN_1DEC.md](120_WINNERS_LOSERS_AND_WHAT_LETS_A_TRADE_RUN_1DEC.md)
- [docs/122_LOSERS_DIPPERS_AND_WINNERS_COMPARED_1DEC.md](122_LOSERS_DIPPERS_AND_WINNERS_COMPARED_1DEC.md)
- [docs/123_STATED_PROBABILITIES_CHECKED_1DEC.md](123_STATED_PROBABILITIES_CHECKED_1DEC.md)

### Trading comparisons, design and corrections

- [docs/148_DAILY_CONSISTENCY_AND_EXECUTION_AUDIT_19DEC.md](148_DAILY_CONSISTENCY_AND_EXECUTION_AUDIT_19DEC.md)
- [docs/149_FULL_ENGINE_SUMMIT_VS_PAIR_AND_TRIO_19DEC.md](149_FULL_ENGINE_SUMMIT_VS_PAIR_AND_TRIO_19DEC.md)
- [docs/150_SUMMIT_THREE_CHANGES_FULL_ENGINE_20DEC.md](150_SUMMIT_THREE_CHANGES_FULL_ENGINE_20DEC.md)
- [docs/151_SUMMIT_ENTRY_FEASIBILITY_21DEC.md](151_SUMMIT_ENTRY_FEASIBILITY_21DEC.md)
- [docs/152_PREMARKET_AND_SUMMIT_PROBABILITY_21DEC.md](152_PREMARKET_AND_SUMMIT_PROBABILITY_21DEC.md)
- [docs/153_DASHBOARD_PERFORMANCE_21DEC.md](153_DASHBOARD_PERFORMANCE_21DEC.md)
- [docs/154_LATENCY_SPIKES_AND_TICK_INTEGRITY_21DEC.md](154_LATENCY_SPIKES_AND_TICK_INTEGRITY_21DEC.md)
- [docs/155_LIVE_LOSSES_AND_REPLAY_21DEC.md](155_LIVE_LOSSES_AND_REPLAY_21DEC.md)
- [docs/156_SUMMIT_EXECUTION_REPLAY_21DEC.md](156_SUMMIT_EXECUTION_REPLAY_21DEC.md)
- [docs/157_LIVE_CONDUCTOR_AND_MARKET_EVIDENCE.md](157_LIVE_CONDUCTOR_AND_MARKET_EVIDENCE.md)
- [docs/158_NIFTY50_AND_AVWAP_COVERAGE.md](158_NIFTY50_AND_AVWAP_COVERAGE.md)
- [docs/159_EIGHT_OPTION_SWING_AVWAPS.md](159_EIGHT_OPTION_SWING_AVWAPS.md)
- [docs/160_LIVE_AVWAP_SCORE.md](160_LIVE_AVWAP_SCORE.md)
- [docs/161_LIVE_SCORE_AUDIT.md](161_LIVE_SCORE_AUDIT.md)
- [docs/162_APEXOPTIONS_ENGINEERING_REVIEW_19_TO_21_DEC.md](162_APEXOPTIONS_ENGINEERING_REVIEW_19_TO_21_DEC.md)
- [docs/163_INDEPENDENT_AUDIT_OF_DOC162_22DEC.md](163_INDEPENDENT_AUDIT_OF_DOC162_22DEC.md)
- [docs/164_HANDOVER_TO_CHATGPT_OF_THE_DOC162_AUDIT_22DEC.md](164_HANDOVER_TO_CHATGPT_OF_THE_DOC162_AUDIT_22DEC.md)
- [docs/165_DOC162_AUDIT_CORRECTIONS_22DEC.md](165_DOC162_AUDIT_CORRECTIONS_22DEC.md)
- [docs/166_FOUR_ACCOUNT_READINESS_AND_DOC165_CLOSEOUT_22DEC.md](166_FOUR_ACCOUNT_READINESS_AND_DOC165_CLOSEOUT_22DEC.md)

### Live failure and subsequent changes

- [docs/167_LIVE_SESSION_TEARDOWN_22DEC.md](167_LIVE_SESSION_TEARDOWN_22DEC.md)
- [docs/167_LIVE_UI_MEASUREMENTS_22DEC.json](167_LIVE_UI_MEASUREMENTS_22DEC.json)
- [docs/167_LIVE_UI_PROMPT_AUDIT_22DEC.md](167_LIVE_UI_PROMPT_AUDIT_22DEC.md)
- [docs/168_SESSION_EVIDENCE_22DEC.md](168_SESSION_EVIDENCE_22DEC.md)
- [docs/169_REQUIREMENT_REVIEW_22DEC.md](169_REQUIREMENT_REVIEW_22DEC.md)
- [docs/170_AFTER_CLOSE_INTEGRATION_22DEC.md](170_AFTER_CLOSE_INTEGRATION_22DEC.md)
- [docs/170_AFTER_CLOSE_RECEIPTS_22DEC.json](170_AFTER_CLOSE_RECEIPTS_22DEC.json)
- [docs/171_PREOPEN_RECEIPTS_22DEC.json](171_PREOPEN_RECEIPTS_22DEC.json)
- [docs/171_PREOPEN_REPAIRS_AND_VERIFICATION_22DEC.md](171_PREOPEN_REPAIRS_AND_VERIFICATION_22DEC.md)

### Performance reports and saved evidence

- [docs/172_PUBLICATION_EVIDENCE_22DEC.json](172_PUBLICATION_EVIDENCE_22DEC.json)
- [docs/172_PUBLICATION_LATENCY_AND_RECOVERY_22DEC.md](172_PUBLICATION_LATENCY_AND_RECOVERY_22DEC.md)
- [docs/173_ENGINE_EVIDENCE_22DEC.json](173_ENGINE_EVIDENCE_22DEC.json)
- [docs/173_ENGINE_LATENCY_AND_TICK_INTEGRITY_22DEC.md](173_ENGINE_LATENCY_AND_TICK_INTEGRITY_22DEC.md)
- [docs/174_ENGINE_EVIDENCE_22DEC.json](174_ENGINE_EVIDENCE_22DEC.json)
- [docs/174_HOST_SLOWDOWN_AND_ENGINE_LATENCY_22DEC.md](174_HOST_SLOWDOWN_AND_ENGINE_LATENCY_22DEC.md)
- [docs/175_ENGINE_LATENCY_AND_LOAD_22DEC.md](175_ENGINE_LATENCY_AND_LOAD_22DEC.md)
- [docs/175_ENGINE_MEASUREMENTS_22DEC.json](175_ENGINE_MEASUREMENTS_22DEC.json)
- [docs/175_PAIRED_TIMINGS_22DEC.zip](175_PAIRED_TIMINGS_22DEC.zip)
- [docs/176_ENGINE_LATENCY_AND_TICK_INTEGRITY_22DEC.md](176_ENGINE_LATENCY_AND_TICK_INTEGRITY_22DEC.md)
- [docs/176_ENGINE_MEASUREMENTS_22DEC.json](176_ENGINE_MEASUREMENTS_22DEC.json)
- [docs/176_PAIRED_TIMINGS_22DEC.zip](176_PAIRED_TIMINGS_22DEC.zip)
