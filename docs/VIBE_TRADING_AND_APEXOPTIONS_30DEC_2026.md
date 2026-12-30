# Vibe-Trading and ApexOptions | A research plan grounded in the 30 December books

**30 December 2026 · Read-only investigation of trading behaviour · No replay**

I inspected [HKUDS/Vibe-Trading at ad56dc37](https://github.com/HKUDS/Vibe-Trading/tree/ad56dc37b79c02b51910e308180e3fb792eacceb) and the ApexOptions working tree based on fd14a53e. I read the upstream source without running or installing it. All rupee comparisons below come from local paper journals. The suggested experiments have no measured profit attached to them.

## Decision in brief

There is more value here in **learning why two accounts diverged** than in importing another strategy. The current pair has a plausible exit challenger using exactly the same 15 entries. There is also a promising way to add entries when the pair is quiet. Both deserve testing. The present opportunity recorder discarded every one of its scheduled outcomes on 30 December, so it cannot yet tell us which quiet-period signals were worth taking.

Keep the current round intact. This review does not change the lead, any shadow, capital, order size, times, deployment or risk controls. For every proposed comparison, continue buying options only, with one all-in holding, whole lots, fees, the existing session rules and no new time exclusions.

## 1. What Vibe-Trading contributes

Vibe-Trading links natural-language research, strategies, factor tests, backtests, journals and paper accounts in a single workspace. Its [project overview](https://github.com/HKUDS/Vibe-Trading/tree/ad56dc37b79c02b51910e308180e3fb792eacceb#readme) describes that workflow. The useful parts can be checked independently in code.

| Mechanism I verified | What Apex already does | What I would borrow |
|---|---|---|
| [Frozen inputs](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/frozen.py#L23-L44) and [research records](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/factors/research_contract.py#L92-L145) | [Rounds](../apex/conductor/rounds.py#L1-L57) already freeze a lead, challengers and decision rules. | Link every exploratory result to inputs, rules, data availability, decision time and all trials attempted, including rejected ones. |
| [First disagreement](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/personal/divergence.py#L39-L89) and [control matching](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/personal/divergence.py#L271-L284) | [Apex attribution](../apex/conductor/evolution_shadow.py) already separates account effects. | Find the first changed decision, verify the control, then split immediate improvement from later changes in capital, availability and entries. Stop claiming attribution if the control cannot be matched. |
| [One-factor comparison](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/factors/incremental.py#L100-L137), [strict controls](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/factors/bench_runner_strict.py#L109-L196) and [dated coverage](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/factors/incremental.py#L173-L205) | Apex has many indicators and a six-factor display. The [current lead](../apex/engine/conductor.py#L1950-L1964) follows its source books. | Determine whether one extra piece of information adds after-cost value beyond existing evidence. Count what was unobservable. A change in the display score alone does not change the pair's trades. |
| [Past-only validation](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/quantlib/crossvalidation.py#L417-L489) and [multiple-testing tools](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/quantlib/multipletesting.py#L339-L488) | [Evolution checks](../apex/conductor/evolution_round.py#L415-L538) already include stability, price-quality and round-level comparisons. | Apply comparable discipline to the much wider research search before a candidate reaches the formal round. |
| [Correlation regimes](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/regime.py#L29-L110) and [changing constituent relationships](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/factors/zoo/academic/corr_rewire.py#L6-L34) | Apex has stock weights, breadth, sister-index context and flow. | Test whether agreement is independent, whether leadership is changing and whether the option bid confirms it. |
| [Depth comparison](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/portfolio/review_depth.py#L67-L99) and [journal reviews](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/portfolio/review_journal.py#L262-L335) | Apex has an intraday option book, actual quantities, fees and [paired studies](../apex/static/execution234.js). | Match a specific order to its observed depth and predeclare the alternative exit. Keep the local Nifty execution model. |

### Where the upstream project is a poor fit

- Its [India engine](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/engines/india_equity.py#L1-L27) models delivery equities on daily bars. Its [Indian broker loader](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/loaders/india_broker_loader.py#L1-L26) can bring in historical bars. These are different capabilities from pricing a whole Nifty option order at the moment of a signal.
- Its [option engine](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/engines/options_portfolio.py#L250-L262) rejects extra option slippage and uses [theoretical option prices](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/engines/options_portfolio.py#L349-L365). Its [chain tool](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/tools/options_chain_tool.py#L20-L40) targets US-listed contracts. Its [Nifty 100 universe](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/factors/universes/nifty100.py#L1-L6) explicitly warns about current membership in historical work. Importing these would not improve our full-size Nifty fill estimates.
- The routine called [walk_forward_analysis](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/backtest/validation.py#L249-L265) checks slices of one existing result. Genuine past-only splitting is in the separate cross-validation module above. A randomized comparison also does not, on its own, correct for thousands of experiments.
- A [daily symbol and side comparison](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/personal/comparison.py#L389-L423) could combine the 11:09 and 11:48 purchases of the same 25,400 put on 30 December. In Apex they were different entries from different books. Use session, expiry, strike, side, book instance, trigger time and exact purchase time.
- I found no evidence in these modules that the system has demonstrated profitable all-in intraday Nifty option buying. The research interface and market-specific trading performance are separate questions.

## 2. What the accounts actually recorded

I paired entries and exits in `data/paper/<account>_2026-12-DD.jsonl` for 24, 28, 29 and 30 December, used each exit's `net_rs` and reconciled each day's sum to final capital less ₹100,000. Daily accounts restart with ₹100,000. No hypothetical portfolio combines the accounts. Figures include modeled charges. These are four descriptive sessions, two before Round 1 began on 29 December, and **not a round verdict**.

| Paper account | 24 Dec | 28 Dec | 29 Dec | 30 Dec | Four-day sum | Losses / trades | Both legs depth-priced |
|---|---:|---:|---:|---:|---:|---:|---:|
| Current pair | 18,631.08 | 13,870.18 | 35,958.18 | 3,220.05 | **71,679.49** | 6 / 15 | 2 / 15 |
| PP · alternate opening-range exits | 27,363.59 | 8,706.11 | 46,643.12 | 8,738.43 | **91,451.25** | 6 / 15 | 3 / 15 |
| PF · fixed profit floor | 216.44 | −22,160.44 | 23,447.00 | −10,200.14 | **−8,697.14** | 7 / 15 | 3 / 15 |
| P4 · four sources with a loss rule | 12,058.77 | 17,191.11 | −19,585.55 | −4,177.62 | **5,486.71** | 9 / 21 | 5 / 21 |
| FD · broader pool plus reversal trades | 12,058.77 | 50,621.22 | 55,315.71 | 5,930.36 | **123,926.06** | 15 / 36 | 14 / 36 |
| Earlier Y23 policy | 18,631.08 | −19,246.26 | −59,581.31 | −484.39 | **−60,680.88** | 10 / 18 | 5 / 18 |

The late-entry variant has no 24 December journal here, so it has no four-day row. The PP and PF policies are defined in [PairConductor](../apex/engine/conductor.py#L1950-L1964) and [the account exit code](../apex/engine/conductor.py#L2028-L2087). P4 differs from Doc 244's unrestricted four-book combination. FD changes several things at once.

### What changed when the entries stayed the same

PP and PF each matched **all 15** lead entries on exact timestamp, contract and source. They could buy different numbers of lots after earlier sales changed cash. PP applies the Pullback premium plan to Opening Range. Across the five opening-range purchases PP recorded ₹67,370.65 versus ₹45,257.95. The ten Pullback purchases together made ₹2,340.94 less in PP. The resulting account difference was **+₹19,771.76**, with the same six losses. On 28 December PP sacrificed ₹5,164.07. On the other three days it finished ahead. There is no basis to say PP reduced losses.

PF arms on the best premium reaching 10% above rule entry, then tests the full bid against a 3% line. That is not a guaranteed 3% net profit. On the 28 December 09:45 purchase, the lead made ₹16,032.28 and PF lost ₹293.56. On 30 December the lead made ₹18,077.22 on the 11:48 put versus ₹1,624.87 in PF. On the 14:18 call PF did help, ₹1,984.59 versus ₹124.70. These cases show why optimizing for avoided giveback alone can destroy the account's profitable tail.

### How to get more trades without importing every book

FD made ₹52,246.57 more than the pair but recorded **nine additional losses**. Its two `orbfade` entries contributed ₹40,768.54, both depth-priced on entry and exit. Neither result proves the incremental profit of adding the setup to the lead. Both closed on a takeover by Pullback.

| FD purchase | Sale | Net | What complicates the comparison |
|---|---|---:|---|
| 28 Dec 09:40 · 25,200 CE | 09:45:32 | +28,997.18 | Same recorded instant as buying a 25,350 PE |
| 30 Dec 09:35 · 25,600 PE | 10:03:15 | +11,771.36 | Same recorded instant as buying a 25,450 CE |
| 30 Dec 12:43 · 25,150 CE, fade60 | 13:06:43 | −8,636.21 | No overlapping lead trade, an extra loss during silence |
| 30 Dec 13:57 · 25,050 CE, fade60 | 14:00:45 | +7,478.72 | Same recorded instant as buying a 25,150 PE |

[The takeover code](../apex/engine/conductor.py#L801-L862) does check replacement readiness and depth on sale. The question is whether the replacement quote would still have been available after the sale released cash. A strict comparison must wait for a new full ask after that point, recalculate affordable whole lots and count lost replacement trades. This is especially important under all-in sizing. It is a test of execution sensitivity, not an allegation that the paper journal is fabricated.

### The price of implementation

For the 15 lead trades I reconciled the rule prices, lots × 65, modeled fills and both fees. The 65 multiplier was checked against rule P&L for each record and is not a permanent lot-size assumption.

| From rule result to account result | Rupees |
|---|---:|
| Rule-price result | +85,624.50 |
| Net difference on purchases, including favourable fills | −5,889.00 |
| Net difference on sales, including favourable fills | −3,562.00 |
| Modeled charges | −4,494.01 |
| **Net paper result** | **+71,679.49** |

A touch uses the displayed best price without confirming sufficient size. Thirteen of the 15 trades used at least one touch. Six touch-entry then sweep-exit trades accounted for ₹9,025.25 of the ₹9,451 difference before fees. The exit type is unknown when buying, so it cannot be a filter. On 28 December the 09:45 winner and the 10:14 loser alone had ₹2,808 and ₹2,548 of adverse entry difference. Simply refusing expensive entries could have removed both. The [NSE derivatives order-matching description](https://www.nseindia.com/static/products-services/equity-derivatives-trading-system) explains why price, quantity and queue priority matter.

The three largest winners contributed ₹64,855.88. Subtracting them leaves ₹6,823.61 with all other results held fixed. This is a concentration check. It cannot predict the cash sequence without those trades.

## 3. Why the current research process cannot answer the silence question

The [prospective study](../apex/static/forward234.js#L80-L166) records hypothetical opportunities, not funded account trades. I counted every line in `data/evidence/opportunity-2026-12-30.jsonl`, including records before restarts. The final summary alone covered only the last process.

| Measurement | Count | Interpretation |
|---|---:|---|
| Starts / resets | 10 / 5,462 | 5,163 resets labeled market data unavailable and 299 continuity breaks |
| Signal records | 72 | All labeled breakout. This does not prove that no other opportunity existed. |
| Misses / priced observations | 45 / 27 | Each of the 27 reported insufficient same-strike history. |
| 60-second / 180-second net labels | 0 of 27 / 0 of 27 | All 54 were unknown. They cannot be counted as losses, wins or zero returns. |
| Delayed entry / capped entry / protective exit comparisons | 0 of 49 resolved in each | The same 49 control purchases in each arm, identified by book, contract and time. No 147 independent trials. |

**Mechanism.** The [forecast calculation](../apex/static/forward234.js#L44-L69) needs four separate minute changes ending before the latest 30 seconds. That takes at least 270 seconds. Every failure of the combined guard currently clears history, detector state, duplicate memory and pending outcomes. The 27 priced observations occurred a median **3.21 seconds** after a start or reset, at most **14.51 seconds**. Their two labels were abandoned a median **2.15 seconds** after purchase, at most **11.92 seconds**. Waiting another day without changing the measurement design may produce the same missing evidence.

**Independent clock check.** I matched exact publication timestamps from the 5,163 data-unavailable resets to `data/evidence/2026-12-30.jsonl`. Of 1,786 matches, 1,360 had a futures print more than three seconds old and 198 had a print later than publication. The remaining 228 had timestamps in this range and 3,377 resets had no exact match. This establishes two observed conditions, not an explanation for every reset. [dashboard_evidence.py](../apex/engine/dashboard_evidence.py#L23-L69) distinguishes a receipt from a trade print. A recent receipt does not make a stale or future-dated trade valid.

**Repeated signals.** The [one-minute suppression rule](../apex/static/forward234.js#L172-L197) loses its memory on reset. As a diagnostic I sorted the 72 emitted records by publication time and counted the first signal per identical contract, then required at least 60 seconds since the last retained one. That leaves **38** clusters and **34** repeat records. This intentionally ignores reset boundaries. It does not prove that 38 trades were possible or that each repeat was a mistake. It shows why 72 is a poor denominator for measuring independent chances.

### First engineering change I would make

Split the research state by the evidence that each calculation actually needs. The live entry and exit guards remain unchanged.

1. **Entry permission.** Keep every existing safety check. Record separate reason flags for print age, receipt age, timestamp ahead, reversal of timestamp order, sequence break, feed, session identity, account availability and missing contract or depth. Retain one primary and all concurrent causes.
2. **Forecast history.** Keep individually dated observations in bounded per-contract buffers. A bad observation is missing. Do not forward-fill it. Disallow a block spanning a real interruption, roll, corrupt sequence or unknown endpoint. Preserve earlier intact blocks only when the same contract, clock generation and feature definition remain verified. If four valid blocks cannot be assembled, show that explicitly.
3. **Outcome measurement.** A completed entry can have an independently measured terminal bid at +60 or +180 seconds if the original instrument, quantity, original window and fresh eligible full depth are independently verified. A missing futures predictor alone need not erase that endpoint. Maintain a distinct continuity flag. Stops, paths, extrema, first hits, queue fills and exits that require continuous observation stay unknown across a gap. Never price through a blackout or borrow a future quote outside the existing allowed window.
4. **Identity and continuity.** Persist the last accepted signal IDs and eligibility state across ordinary process resets. A real session or expiry change starts a new scope. Separate repeated sightings, true re-entries and genuinely new events. A restart during a held comparison must be visible in the report.
5. **Daily evidence health.** Show one compact line for unique signals, priced, forecast-ready, valid outcomes at each horizon, censored and matched controls. Show an unavailable result when evidence is absent. End-of-day totals must reconcile across all worker lifetimes. The test passes when each record has a traceable disposition and known eligible examples survive a predictor-only failure. Do not demand a fabricated 100% price-coverage rate.

This observation failure concerns the ability to **learn**. It does not establish that the live pair rejected a trade. The pair can be flat because neither source fired, because a source was already occupied, or because of an execution or safety condition. A rejected signal, a detector that was unready and a market move noticed in hindsight are three different events.

## 4. Five experiments that could improve the account

### A. Find the first decision that changed the result

The first question for each book is where its cash path separated from the control. Use [Vibe's control check](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/personal/divergence.py#L271-L284) and [Apex's existing account reconciliation](../apex/conductor/evolution_shadow.py) together. Match only comparable entries. Record the first different signal, refusal, price, size, holding period or takeover. Classify later effects separately.

For PP, start with the five matching Opening Range decisions. Record the full-size net value at each policy's actual sale, the first executable quote afterward, any lost runner, and any later trade the account could no longer buy. Always report the original whole-day result alongside fixed-quantity attribution. The sum of separate favourable exit choices after seeing the day is not a trading policy.

### B. Price the choice to buy now, wait, or miss

[execution234.js](../apex/static/execution234.js#L84-L132) already models later asks and a capped purchase. First make those studies measurable. Freeze a single alternative per experiment. Compare the original all-in buy with a later complete ask available within the existing deadline. Recompute the maximum affordable whole lots and entry charge at that ask. Reprice the sale for that actual size.

For a filled alternative, measure the complete net outcome difference. For an unfilled alternative, the standalone trade contribution is zero and the difference is minus the original net, including a missed winner. A missing quote stream is unknown, not an unfilled order. Track the later account path too. Never credit a better limit just because a last trade touched it. A passive order requires evidence on queue execution.

The useful new feature is **whether price responds to pressure**. Compare signed changes in available bid and ask size with subsequent price movement observed *before* committing. Strong demand with no price progress may mean replenishing supply. A rapid move on little depth may mean expensive pursuit. The [upstream impact estimator](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/quantlib/microstructure.py#L90-L131) and [order-book research](https://arxiv.org/abs/1011.6402) motivate testing this. That study used US stocks. It does not establish an edge in Nifty options. With quote snapshots, label depletion or replenishment as observed, never a confirmed cancellation or buyer identity.

### C. Distinguish broad participation from one crowded trade

Adapt Vibe's correlation idea to the 50 Nifty constituents. At each completed observation compute three quantities using only fresh, aligned returns and weights known then.

- **Directional participation.** Sum the weights moving with the contemplated option direction and separately the weights moving against it. Report missing weight. Keep the existing breadth score as the baseline.
- **Concentration.** For positive contributions in the chosen direction let `a_i = weight_i × max(direction × return_i, 0)`. Divide each by the sum to get `p_i`. The effective count is `1 / sum(p_i²)` when contributions exist. Compare that count with its own history conditional on coverage. Five equally contributing stocks give five. One stock carrying the move gives approximately one. This is concentration, not a count of statistically independent bets.
- **Changing leadership.** Compare each stock's correlations with the other stocks over a recent completed window against a preceding, disjoint window. Average absolute changes across the same valid pairs, then compare sectors and the largest contributors. Track common movement separately from direction. The upstream density uses absolute correlations, so an opposing sector can look strongly linked. Do not translate density directly into a bullish or bearish vote.

Test the added value conditional on the existing Nifty breadth, index momentum and volatility. Do not add three correlated votes to the LIVE score. One plain-language readout could say *Most weight favours the call, but two banks account for most of the push. The rest of the index has stopped following and the call bid is weakening.* Show this only if the underlying evidence exists.

### D. Find failed breaks during quiet intervals

Start with the existing `orbfade` behaviour and the [rotation and OI detectors](../apex/static/discovery234.js#L55-L166). Test a return inside a previously established range after an unsuccessful break. For a call candidate, require a failed downside extension, recovery in futures, improvement in independent stock participation and a rising executable call bid relative to the cost of buying. Mirror the logic for puts. Keep the owner's AVWAP requirements unchanged wherever they apply.

A separate seller-stress variant may use falling OI at previously stressed strikes, opposite-premium weakness, firming same-side bids and corroborating residual IV. Use only OI published by the decision instant, accounting for polling skew. The data cannot identify a particular writer or prove forced covering. Compare the base setup with and without the OI condition. Count how much the slower confirmation costs in late or missed entries.

Restrict the *comparison* to times when the pair could actually take a trade. No additional clock wall. Distinguish quiet because neither source triggered from quiet due to stale data. Compare the entire one-position cash path with strict takeover ordering. The two profitable ORB fades justify attention, not an assumption of repeatability.

### E. Protect profits when the option stops responding

Apex already estimates sensitivity to futures, IV and time in [forward234.js](../apex/static/forward234.js#L31-L69), and [execution234.js](../apex/static/execution234.js#L134-L166) already proposes an exit based on the full-bid peak, retracement and flow. The new question is whether the option has stopped converting favourable movement into **sellable net profit**.

Measure `N(t) = quantity × full bid VWAP(t) − sell fees(t) − actual purchase debit`. Over a completed interval compare the observed option change with the locally repriced effect of futures, convexity, elapsed time and IV. Use consistent Greek units, avoid counting IV twice, and estimate noise from earlier quotes only. Compute the same comparison at midpoint and full bid. A weakening bid alone with a stable midpoint suggests a liquidity problem. Both weakening while futures advance is more consistent with lost premium responsiveness. Neither single observation proves an impending reversal.

Test one addition to the existing protection rule at a time. For example, at the first verified deterioration compare selling at the next valid full bid with retaining the source exit. Compare against PP where relevant. Track losses prevented, profitable trades cut short, winners turned into losers, 20% runners preserved, execution costs and later opportunities displaced. The maximum recorded bid is a diagnostic upper bound on observed marks, never the proposed fill.

## 5. What would convince me the improvement is real

There is an important distinction between Apex's formal prospective round and the exploratory [Doc 244](244_FEWEST_LOSSES_WHICH_BOOKS_AND_CONDUCTOR_30DEC.md) search. The former has predefined safeguards. The latter's result of 20 profitable groups out of 20 selected for fewest losses, versus zero out of 20 selected for money, is not a clean second-half test.

- [count.py](../research/fewest30dec/count.py#L61-L94) uses the full period for trade-count eligibility, the order in which near-duplicate books survive, shortlisting for larger combinations and parts of tie priority. It requires a result in both halves before ranking on the first. The second half has already influenced the candidates. Correcting a timestamp earlier that evening does not address this separate problem.
- [count.py](../research/fewest30dec/count.py#L18-L25) uses the presence of a same-side trade on the day for corrected opening-range variants. [conditions.py](../research/fewest30dec/conditions.py#L17-L27) can borrow conditions from an original same-side entry up to five minutes either side of the corrected time. The original entry may be later. This cannot establish what [R-003](../apex/engine/rules.py#L59-L67) knew then.
- The reported 83% comparison uses available weighted heavyweight observations in [weather.py](../apex/engine/weather.py#L325-L342), not a verified 83% of all 50 constituents. The author already labels the split exploratory. Do not turn it into a buying threshold.
- Doc 244 deducts an estimated 0.52 percentage points per ordinary trade and compounds returns without whole-lot rounding. Its 30-session estimates answer a different question from the four-session cash journals above.

### Proposed acceptance procedure

1. List every planned candidate, timing convention, price source, control, choice of metric and stop condition before observing the next evaluation period. Preserve the total search count, including discarded variants. If a rule changes, create a new version.
2. For development use earlier sessions only, grouping identical trade histories and related market events. Select candidates and tie order inside training only. Purge training labels whose outcome interval reaches the test period. Split by complete session, never shuffle related tickets across train and test. An already inspected day remains exploratory.
3. Freeze the result before a genuinely untouched period. Test the same rule against a control acting with similar frequency in comparable market states. Preserve the original day's volatility and concentration of events. Random comparisons are diagnostic. They do not replace forward verification.
4. Preserve [Round 1](../apex/conductor/rounds.py#L29-L59) and its existing 20-session protocol. It requires at least 15 clean days and eight days with a difference. Show paired after-cost daily results, the result without the best incremental day, losing days, largest loss, trade count, runners kept, full-depth coverage, touch-price sensitivity and unknown outcomes. Existing account rules govern promotion. A supplementary study does not rewrite them.
5. Use selection-bias diagnostics only on comparable series with enough observations. The upstream [overfitting calculation](https://github.com/HKUDS/Vibe-Trading/blob/ad56dc37b79c02b51910e308180e3fb792eacceb/agent/src/quantlib/multipletesting.py#L463-L492) studies ranks by Sharpe. It would not by itself validate Doc 244's fewest-loss objective. Apply the actual selection procedure to each training partition when assessing it. A 30-day search through 18,411 combinations cannot establish a robust best book. See [Bailey and colleagues on backtest overfitting](https://doi.org/10.2139/ssrn.2326253).
6. Keep research outside the engine. Use completed publications in a separate consumer or completed journals after close. Start with a small candidate list and a cached incremental calculation. No web requests, model calls or all-pairs matrix work in the quote callback. Measure queue delay, sequence gaps, worker restarts and market-to-display age alongside research coverage. No latency improvement is claimed by this report.

### What to put on the dashboard

Keep the trade panel for current prices, full-size bids and a concise reason. Put the following detail in Evolution, with a drill-down to each exact entry.

| Question | Evidence to show |
|---|---|
| Did the idea actually earn more? | Net difference today and to date, losing-day change, contribution of best day and matched sample count |
| Did the account gain by staying quiet? | No source signal, already occupied, rejected, unsafe data, unpriced, eligible but not taken and later outcome unknown |
| Could a cheaper order have helped? | Immediate and delayed complete asks, resulting quantity, entry difference, missed winner cost and later trade displaced |
| Was the sale too early? | First point of disagreement, both net sale outcomes, avoided losses and clipped winners |
| Is the probability credible? | Exact target and horizon, comparable cases, calibration on earlier frozen forecasts, coverage and observed frequency. Keep forecast unavailable when outcomes are insufficient. |

The first three priorities are to fix the missing outcomes, check the matched Opening Range exits and test failed-break entries with realistic takeover timing. The fourth is the constituent-relationship experiment. An additional complicated score is useful only when it changes a decision and improves an independently measured account path.
