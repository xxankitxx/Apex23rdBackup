# 162 | ApexOptions engineering review

**19-21 December 2026 | Independent review pack for Claude and Gemini | All times IST**

## 01 | What changed, and what it proved

The work addressed three separate problems. Summit was taking trades whose premiums did not follow the underlying. The engine sometimes stalled when many books fired together. The dashboard hid evidence a trader needed to judge a live position. Each problem now has a different intervention and a different standard of proof.

| Question | Finding at the 21 December close |
| Who owned the trade? | The combined Advanced Entry + Exits + Pressure policy ran as `conductor` on live market data with paper execution. |
| Did Advanced Entry prevent a loss? | Zero declines among three eligible triggers. All four accounts took the same three trades. Each lost ₹14,162.77 under the ask/bid cost model. |
| What improved historically? | Plan + Pressure gained ₹37,348.52 over its same-run Summit comparison across 41 dates. Losing trades stayed at 85. The median day fell by ₹2,906.41. |
| What improved operationally? | In matching intraday log windows, steps exceeding one second fell from six on 18 December to zero on 21 December. The two dates had different workloads. |
| What did the new LIVE score change? | The display, commentary and browser-local entry evidence. It has no authority to open, veto, size or close a trade. |

### The main conclusion

The clearest limitation is where the new logic sits. The entry check can refuse an eligible opportunity, but it cannot rescue a rejected one or initiate a trade. Exit Plan covers specific pullbacks. The Pressure exit requires a separate event. On 21 December, none of these changed a fill. The richer dashboard arrived after those decisions.

**Review priority.** Check the decision sequence on pages 7-10 before judging the score on pages 15-18. The question is whether a change reaches the decision it is meant to improve, at a price that can be obtained for the whole order.

> There is no evidence yet that the current four-policy configuration raises profit or reduces losses consistently. The historical improvement belongs to an earlier exit experiment. This handoff makes that distinction testable.

## 02 | Scope and evidence trail

This report covers the work recorded in Documents 148-161, including sessions processed on 19-21 December and the pre-existing Summit rules those changes depend on. All monetary amounts use Indian rupees. Dates refer to 2026.

| When | Documents | Deliverable and evidentiary status |
| 19 Dec | 148-149 | Recorded-account diagnosis, historical signal combinations and then independent full-engine comparisons. The second test reversed the initial preference. |
| 20 Dec to 21 Dec, 02:18 | 150 | Eight combinations of three changes, with an isolated control, saved daily ledgers and cost sensitivities. |
| 21 Dec, before open | 151-152 | Advanced Entry, four concurrent all-in paper accounts, persistence, fault checks and the held-trade probability display. |
| 21 Dec, before open | 153-154 | Browser and engine performance changes followed by investigation of simultaneous trigger and fill bursts. |
| 21 Dec, during trading | 155-156 | Three-trade investigation and experimental implementations of a lock, re-entry exception and failed-rebound exit. The latter study is incomplete. |
| 21 Dec, after trading | 157-161 | Conductor alignment, market evidence, 50-stock observer, eight premium charts, futures, consolidated ledger, entry review and performance checks. |

### Attribution and reproducibility

The latest repository commit available to this review is `70318f4` from 14 December. Later work exists as modified and untracked files. A comparison with HEAD also includes earlier work by others. I attribute changes through dated work records, code paths and experiments. I cannot certify sole authorship of every line from Git.

**Recomputed here** means an independent, read-only calculation from stored CSV or JSON. **Reported** means a prior experiment or test for which the result was read from the project record. **Proposed** means a hypothesis or reviewer test. No historical replay or broker connection was used to prepare this document.

> Evidence bundle. The companion CSV files contain day-level ledgers, the complete paper fill comparison and trigger decisions. The source manifest fingerprints the files reviewed. Hashes identify a snapshot and cannot establish authorship or prove a calculation correct.

## 03 | Who can actually change a trade?

The owner constraints remain all-in sizing, option purchases, one position per account, no new blanket time-of-day exclusion and no automatic change of champion based on a dashboard score. Existing session controls, strategy windows and risk exits still apply.

### From a candidate to a paper fill

Summit draws from Leader (`ts_c20_9y`), Opening Range (`spot_orb45`), Apex Edge (`apex_edge`), Noise Breakout (`noise_brk`) and the Pullback Filler (`spot_pb45`). The source proposes an option. Conductor priority, account availability, regime admission and Summit rules determine eligibility. Advanced Entry can then issue a veto. An accepted request still needs its fill conditions. Management is assigned to the resulting position.

| Policy | Default live paper journal | Frozen four-policy comparison |
| Combined | `conductor` | `trial_entry_plan_pressure` |
| Original Summit | `trial_summit` | `conductor` |
| Advanced Entry only | `trial_entry` | `trial_entry` |
| Exits + Pressure | `trial_plan_pressure` | `trial_plan_pressure` |

**Names can mislead.** In the earlier eight-policy study, `conductor` also means the original reference. The `clock_plan_pressure` variant is different from `entry_plan_pressure`. Clock is absent from the default combined policy.

### Isolation boundaries

The live launcher sets `APEX_SUMMIT_LIVE=entry_plan_pressure` by default when feature and comparison overrides are absent. A saved champion name alone does not prove which policy ran. Check the launcher environment, journal management records and loaded peers together.

The accounts share market observations, but maintain separate balances, pending requests and positions. Only the lead owns champion alerts. The intended forecast calibration reference is Original Summit. Comparison accounts are excluded from automatic promotion. Active settings can differ under an override.

> Trace the wiring in `run_apex.py` near lines 93-96, `apex/config.py` 714 onward, `apex/engine_main.py` around 357-445 and `apex/engine/summit_policy.py`. The 21 December journal records entry, plan and pressure together for each main-account fill.

## 04 | Why the first recommendation changed

Document 148 reconstructed decisions across 14 December sessions. The recorded account changed policies during that period. Its estimated net was -₹70,878 on 79 trades. The first available signal from Apex Edge and Opening Range looked attractive at +₹140,414 on 40 trades. Adding Failed Break raised the reconstruction to +₹178,698 on 50 trades.

That comparison justified a stronger test. It could not tell us whether the alternative would have beaten a fixed Summit running on exactly the same observations.

### Document 149 | Full-engine comparison

| Policy | Trades | Losses | Green / red | Net after costs | Worst day |
| Summit | 237 | 86 | 28 / 13 | 1,699,423.40 | -42,096.71 |
| Pair | 154 | 72 | 26 / 15 | 432,084.79 | -22,441.25 |
| Trio | 172 | 84 | 27 / 14 | 404,278.08 | -33,358.70 |

Pair accepted the first available eligible signal from Apex Edge and Opening Range. Trio added Failed Break. Each mirrored its selected source through exit. Both kept general safety checks and omitted Summit-specific admission rules. This tested whole policies. Their lower trade counts also reduced the number of opportunities to lose.

**What changed my conclusion.** Summit earned more and had more green days. Pair had the smallest worst loss. All three lost on six common dates. I withdrew Pair and Trio as replacements. The original reconstruction remains useful for identifying candidate sources.

### Where the apparent profit came from

Across the same 14 December dates, retrospective Summit made about ₹577,524. Two expiry dates accounted for about ₹561,949, and neither passed the full five-level quantity test. Without the three best December dates, that total fell to about -₹15,856. The recorded policy mix and the historical simulation answer different questions.

> Audit path. See Documents 148-149, `daily_149.csv` and `comparisons.csv`. Both historical studies processed 42 recordings. The 19 October quote defect leaves 41 scored dates. Seven damaged file endings motivate the separate 34-date intact sample.

## 05 | The eight-way Summit experiment

Document 150 tested every combination of three switches on the same engine pass. I recalculated the totals and counts below from the saved daily rows. A fresh ₹100,000 was available each morning. These sums are across separate days, with no overnight compounding.

| Switches enabled | Trades | Losses | Green / red | Net after costs | vs Summit |
| Summit control | 237 | 85 | 28 / 13 | 1,713,839.34 | 0.00 |
| Clock | 232 | 85 | 27 / 14 | 1,576,947.69 | -136,891.65 |
| Plan | 237 | 84 | 29 / 12 | 1,735,317.21 | +21,477.87 |
| Pressure | 237 | 86 | 27 / 14 | 1,729,709.99 | +15,870.65 |
| Clock + Plan | 232 | 84 | 28 / 13 | 1,597,698.96 | -116,140.38 |
| Clock + Pressure | 232 | 86 | 26 / 15 | 1,592,818.35 | -121,021.00 |
| Plan + Pressure | 237 | 85 | 28 / 13 | 1,751,187.86 | +37,348.52 |
| All three | 232 | 85 | 27 / 14 | 1,613,569.61 | -100,269.73 |

### Why the two Summit controls differ

The difference of ₹14,415.94 is concentrated on 3 November. Document 149 shows -₹42,096.71 net. Document 150 shows -₹27,680.77. The stored baseline check reports adaptive voter differences and a recent crowd count of 101/152 versus 101/151. Experiment-only holdings could enter shared calibration. The study isolated those accounts, discarded the preliminary pass and checked a standalone control. The later study reports a match on the four Summit trades and 80 adaptive-voter trades that day.

**Clock calculation.** The independent Apex Edge variant uses closed one-second spot samples, averages squared 60-second returns over a rolling 30-minute window and requires five minutes of history with at least 90% valid pairs. It compares half gamma times variance with absolute one-minute theta. This ratio omits directional delta, IV changes and costs.

**Clock.** Replacing the variance sampling basis while keeping the 0.50 gamma-to-theta threshold removed five profitable trades and one loss, admitted one loss and changed later affordable quantities. It retained 29 of 32 original runners. The isolated loss from Clock invalidated the assumption that combining all three improvements would help.

> Use the control in the same run as each challenger. Inheriting Summit's name across versions does not establish parity. See `research/audits/doc150/results/baseline_check.csv` and the saved variations on page 6.

## 06 | What the exit improvement really bought

**Plan** assigns an exit method when the account opens an Apex Edge or Filler trade with `SPOT-PULLBACK` and pullback metadata. Expiry-day entries use underlying invalidation, extension and a profit lock. Other eligible pullbacks use a -10% / +20% premium bracket with a 30-minute limit. Expiry retests and unrelated setups retain the source exit. The account steps its own position. The signal source can continue independently.

**Pressure** watches a break of a 15-minute range that reverses within 180 seconds. Futures and two opposing premium moves must confirm over 15 seconds. A fresh opposite turn must appear while the held bid is below the original ask and at least two peers support reversal. A qualifying subsequent quote must be at least one second after the signal, within five seconds, with enough size. Existing risk and pending exits have priority.

| Plan + Pressure vs Summit | Common dates | Summit net | Combined exit net | Difference |
| Ask/bid and fees | 41 | 1,713,839.34 | 1,751,187.86 | +37,348.52 |
| Visible depth and fees | 28 | 726,513.73 | 757,010.31 | +30,496.59 |
| Extra 25 bp per side | 41 | 1,529,598.56 | 1,565,597.85 | +35,999.29 |
| Intact recordings only | 34 | 1,223,169.82 | 1,263,424.75 | +40,254.93 |

Four days improved, two worsened and 35 tied on the primary price basis. The median day fell from ₹11,810.57 to ₹8,904.16. The reported block interval for average daily improvement ran from -₹238.03 to +₹2,422.91. Plan alone reduced losing trades by one. Without its best improvement, it trailed by ₹2,561.85.

The largest gain was +₹24,039.71 on 18 December. The recorded paper account had already earned ₹5,102.50 gross on the relevant trade. The replay chose a different owner. Assigning this gain to the original live session would be incorrect.

### A specific execution issue to challenge

Only three distinct Pressure exits occurred, all Opening Range puts. On 30 October, 585 units were valued at a bid showing 390. On 13 November, 520 met 195. The swept exit prices were ₹159.2833 and ₹169.8188 against quoted bids of ₹159.30 and ₹169.85. The third trade had a buy-side depth mismatch.

> `summit_policy.liquid` can approve aggregate depth. `_own_exit` then supplies the top bid to `paper.close_trade` for the entire order. Verify the effect on capital and subsequent lots. A later depth calculation cannot change the decisions already taken.

## 07 | Advanced Entry, step by step

The objective was to avoid the 43 historical losing trades whose recorded premium peak stayed below +3%, while protecting 32 trades that closed at least 20% above their paper entry. Those are retrospective labels. The decision code never observes the future maximum. There were also 25 losses held at least 15 minutes. These groups can overlap.

### The evidence required

**1. Price the order.** Compute the maximum whole 65-unit lots at the current ask. Sweep up to five visible levels on each side for the indicative quantity with fresh aligned prices. Estimate friction F as the buy price minus liquidation price plus fees per unit. Incomplete depth produces a fallback. The quantity is never reduced solely for liquidity.

**2. Translate cost into movement.** Let B be the swept buy price, d the absolute delta, g gamma and theta the per-minute premium change. At unchanged IV the three-minute shortfall for +3% is C = F + 0.03B - 3θ. For C above zero the required favourable underlying move is 2C / (d + sqrt(d² + 2gC)). The break-even version drops 0.03B. A volatility scenario subtracts vega times the IV-point change from C.

**3. Count historical paths.** Use up to 90 minutes from this session. Sample non-overlapping three-minute intervals every 15 seconds within each interval. Leave out the most recent minute. Prefer at least six paths with matching preceding futures direction, otherwise use both directions. Fewer than six usable paths means fallback. The earliest theoretical warm-up is about 19 minutes.

**4. Revalue each path.** Apply current sensitivities to signed historical futures moves and same-contract IV changes, time decay and friction. Bound the delta extrapolation between zero and one. Stop counting a path at the first +3% or -3% barrier. Separately record cost recovery before termination.

### A worked illustration with invented inputs

Suppose B is ₹100, F is ₹0.60, delta magnitude is 0.50, gamma is 0.002 and theta is -₹0.10 per minute. Over three minutes, ₹0.90 must be recovered to break even. The quadratic gives approximately 1.79 favourable underlying points. The +3% target requires ₹3.90 or about 7.68 points. A fall of 0.5 IV points with vega of ₹4 adds ₹2 to that shortfall. These estimates can move materially even when the chart direction is right.

> Limit. These counts use a local approximation and sparse samples with a small number of dependent observations. A path can move through a barrier between samples. The market regime and future spread can change. No conversion of these counts into calibrated win odds is justified. See `summit_entry.py` 14-84 and 104-266.

## 08 | The full entry decision log

Advanced Entry first checks data validity. With enough evidence, it preserves a trade when two peers support it, the own bid clears the old ask over 15 or 60 seconds, or the opposite ask falls below its old bid while futures move favourably. If none protects it, **all three** tests below must hold to decline.

1. At most one third of completed paths reach +3% and at most half recover friction.
2. At least two of Bank Nifty futures, Fin Nifty spot and the weighted engine basket oppose the trade. Basket eligibility requires at least 70% paired coverage within that engine basket.
3. Either the 15-second futures and premium reversal test fires, or a favourable futures push reaches break-even without the own bid clearing the earlier ask.

### Every entry-model record for 21 December

| IST | Candidate | Upstream | Action | +3% / clear / paths | Peers for / against |
| 09:20:59 | Breakout PE | Eligible | Fallback | - / - / 1 | 0 / 3 |
| 09:58:59 | Breakout PE | Blocked | Keep | 3 / 4 / 7 | 3 / 0 |
| 09:59:35 | Leader CE | Eligible | Keep | 3 / 9 / 13 | 0 / 3 |
| 10:09:47 | Opening PE | Eligible | Keep | 5 / 5 / 9 | 3 / 0 |
| 10:31:47 | Filler PE | Blocked | Keep | 2 / 4 / 6 | 0 / 3 |
| 11:01:59 | Breakout PE | Blocked | Keep | 5 / 12 / 19 | 3 / 0 |
| 11:11:39 | Leader CE | Blocked | Keep | 4 / 9 / 15 | 1 / 2 |

Only three candidates reached an actionable check. One had insufficient history. Both fully evaluated eligible trades were kept. The fallback trade won. The two explicitly kept trades lost. Four additional readings were diagnostic. A keep on a blocked trigger cannot undo the refusal.

**Where the risk sits.** In the earlier Summit archive, 24 of the 43 stalled losses came from Leader, which also supplied 16 runners. Plan + Pressure retained all 32 original runners, added one and still had 44 stalled losses. No result in that experiment demonstrates that the later Advanced Entry check removed those 43 trades.

> This is the complete entry-model log for the lead account, not an inventory of every possible market opportunity. The 60-second and 180-second reviews are diagnostic. The final logged event was at 15:49:01. See `triggers_21dec.csv` and `ManagedSummit._check`.

## 09 | What the four accounts actually earned

I checked the saved end-of-day journal independently. The four account records match on source, contract, exact fill times, print prices, units, ask and bid references, gross result and exit reason. Each finished flat at ₹85,553.75 in gross paper capital from ₹100,000. The intraday three-trade report remained accurate through close.

| Entry to exit IST | Contract | Units | Paper gross | Buy ask / sell bid | Net at quotes |
| 09:21:00 - 09:29:20 | 25,650 PE | 975 | +11,456.25 | 102.10 / 113.95 | +11,248.35 |
| 09:59:36 - 10:03:03 | 25,600 CE | 1,040 | -16,536.00 | 102.50 / 86.70 | -16,700.38 |
| 10:09:48 - 10:31:46 | 25,650 PE | 715 | -9,366.50 | 122.15 / 110.30 | -8,710.74 |
| Total per account | 1 win, 2 losses | | -14,446.25 | | -14,162.77 |

The options expired on 22 December. Four copies are three market outcomes. Adding them together would exaggerate the evidence. The after-cost balance reached ₹111,248.35, then fell to ₹85,837.23. Closed-trade giveback was ₹25,411.12 from that peak. This is different from an individual option's open gain.

### How much could have traded at the displayed price?

At the three exits, the best bid displayed 390 of 975 units, 910 of 1,040 and 585 of 715 respectively. **All three exits needed deeper levels** for the full order. Sweeping the saved prices produced -₹14,269.97. Worsening the ask and bid by 25 basis points each produced -₹15,595.81. The quote result includes ₹811.77 in modeled charges.

The quote loss is smaller than the paper gross loss because repricing changed execution prices. The final put used a ₹122.15 ask versus a ₹123.40 paper entry. Fees alone cannot explain the difference.

### Reconciliation of the opening winner

At the printed prices, (₹113.95 - ₹102.20) × 975 gives ₹11,456.25. Replacing the buy print with the recorded ask gives ₹11,553.75 before modeled fees of ₹305.40. Only 260 units were displayed at that ask. Sweeping both sides instead reduces its estimated net from ₹11,248.35 to ₹11,154.12.

> Evidence. `paper_21dec.csv` contains all 12 account rows, including sizes and unrounded fee estimates. The new verifier checked journal consistency and the stored snapshots. It did not reopen market tapes or verify broker queue priority.

## 10 | Why the account lost and then stayed quiet

### The cheaper put was unavailable to the new filter

At 09:58:59 the 25,650 PE reference was ₹98.95, below the ₹113.95 previous sale. The cheaper re-entry restriction refused it even though three peers supported it. A different account later showed a profitable path. Document 155 estimated +₹35,369.57 at its quotes. That number assumes the alternative position and changes what the account can do afterwards. It cannot be added to the actual ledger. Five earlier matching cases together lost about ₹1,372.

### A short bounce overruled weak context

At 09:59:35 the call's bid exceeded its earlier 15-second ask by ₹4.55. The one-minute comparison was -₹9.80, the opposite put had gained ₹7.35, futures moved 22.75 points against the call and all three peers opposed it. The short push protected entry. Removing that safeguard alone would still leave 9 of 13 paths clearing costs, above the veto threshold. The sampled best bid of ₹102.20 stayed below the ₹102.50 ask.

### The winning put never armed its original lock

The Opening Range put needed ₹123.40 × 1.18 = ₹145.612. Its reported high of ₹145.30 missed by ₹0.312. Relative to the buy ask, the ₹144.85 high bid would exceed the threshold. The one opposing turn at 10:12:41 had neither a losing bid nor peer confirmation. The reported alternative quote-path exit of +₹6,836.59 is a development example. It has no place in the realized result.

### After the third exit

The 10:31:47 Filler put failed the same-side Leader-loss condition. The 11:01:59 Breakout put repeated the cheaper-entry refusal at ₹95.05 versus ₹110.30. The 11:11:39 Leader call met a same-side regime restriction. No later entry-model candidate appears in the lead log. Neither the economic quality of every skipped move nor the cause of every quiet minute can be inferred from seven rows.

**Test the missing denominator.** Reconstruct the sequence from all source proposals to eligible account requests, then accepted requests, actual fills and later exits. Count fully observed flat minutes with no source proposals separately from occupied, stale or refused minutes. A veto model cannot create entries during the first category.

> The evidence points to three different failure locations. Candidate admission, bounce protection and exit price basis each need a separate falsification test. Adding more display inputs cannot repair those decisions by itself.

## 11 | The unfinished three-rule experiment

Document 156 implements alternatives under `research/audits/doc156`. These are isolated experimental policies. The live lead configuration still uses Advanced Entry + Plan + Pressure. No historical run was started for this handoff.

| Variant | Proposed mechanism | What would invalidate it? |
| Lock | For Opening Range, use the buy price for the full original quantity and the sellable bid value. Arm at +18%, then trail 10% below the best value. | Missing depth, an unfilled request, worse later fills, premature exits or lost runners erase the gain. |
| Re-entry | Reconsider only a Breakout refusal caused by the cheaper-contract rule. Require a fresh crossing, own expansion, opposite retreat and favourable futures over both 15 and 60 seconds, plus two peers. | The retry displaces a better trade, fails remaining Summit checks or adds more losses than recoveries. |
| Bounce | Keep the Leader entry. Identify a 15-second bounce against broader weakness. Check full-size loss and adverse peers at both 15 and 30 seconds after entry. | Missing checkpoints, recovery between samples, or forced exits on eventual winners undermine the benefit. |

The experiment retains priority for existing risk exits. New sales need a later eligible bid, a minimum delay of one second and a five-second expiry. A valid trigger is distinct from a sale. Single changes, pairs, all three, a Summit copy and two Pressure controls form ten study accounts.

### Actual evidence at handoff

`doc156/results/verification.json` says **0 of 42 finished, complete=false**. The archived control check of 42 prior runs and 2,078 fields is a check of the reference reader. It supplies no challenger outcome. A separate older four-account comparison completed 18 December. Both exit-enabled policies made ₹1,763.92 at quotes versus -₹22,275.80 for both others. Under stress the positive result became -₹713.35.

> A 3 November work folder retains a running marker. That file alone cannot establish a live process or a completed result. The user paused historical work. This report makes no scheduling changes. The 21 December cases inspired all three rules and cannot serve as independent validation.

## 12 | Three numbers that must stay separate

| Display or model | Quantity estimated | Trading authority |
| Advanced Entry | Count of past three-minute paths clearing cost or reaching a +3% target before a loss barrier | May veto an eligible trigger |
| Held-trade estimate | Chance of closing net positive under the historical Exits + Pressure policy | Display only |
| LIVE evidence | Balance of signed, budgeted observations and their coverage | Display only |

### How the held estimate works

The reference table ends on 18 December and contains 152 net wins in 237 trades across 41 dates. During the first minute a source with w wins from n trades displays (w + 20 × 152/237) / (n + 20). From 60 through 1,800 seconds a regularized logistic model uses source, expiry day, log minutes, gain from entry ask to current bid and a time-by-gain interaction. Gain is clipped to the range -12% to +20%. It stops extrapolating after 30 minutes. Invalid quotes suppress the held estimate.

The target is positive net P&L at the eventual close. It does not predict an option touching +20%, how far a super-runner might go, or whether the order could liquidate at the displayed bid. The training labels predate Advanced Entry.

### Recomputed walk-forward error

| Evidence | Trades | Marks | Earlier comparator | Held estimate |
| All eligible observations | 167 | 3,857 | 0.23220 flat | 0.14006 |
| Paired with the prior display | 158 | 3,520 | 0.14492 | 0.14260 |
| Paired at 60 seconds | 157 | 157 | 0.21034 | 0.22283 |

The Brier score is mean squared probability error. Lower is better. I averaged within each trade, then across trades. The paired improvement is small. The prior study's 90% paired interval on the difference spans -0.01447 to +0.00866. At 60 seconds the new estimate was worse. Repeated marks are dependent.

> Check `summit_odds.py`, `summit_odds.json` and `doc152/fit.py`. Challenge the transfer to a different entry policy, calibration by source and the first-minute transition before accepting a display advantage.

## 13 | Performance work before the session

Document 153 addressed routine work. The dashboard indexes instrument IDs, reuses stable probability content, separates clocks from commentary and skips off-screen canvas painting. A queued price draw cannot overwrite a newer position. It still collects relevant state, handles alerts and distinguishes lots, units, unrealized last-price P&L and held-bid estimates.

| Earlier controlled benchmark | Before | After |
| Chrome, open trade, median update | 14.2 ms | 8.3 ms |
| Chrome, open trade, p95 update | 18.5 ms | 13.0 ms |
| Synthetic engine, mean cycle | 5.229 ms | 4.919 ms |
| Synthetic engine, p99 cycle | 12.586 ms | 12.582 ms |
| 60 simultaneous requests, median trigger step | 120.7 ms | 47.9 ms |
| 60 requests, largest observed step | 183.8 ms | 81.1 ms |

### What the first benchmark missed

Five of six prior intraday stalls above one second coincided with large trigger groups. The sixth occurred at the next fill step. Many books requested the same contract and repeated premium evidence, peer history, deep copies and logging. A running position benchmark did not cover that path.

**Document 154 changes.** Engine caches are scoped to one book pass with separate forward-as-spot context. Matching premium outcome calculations fell from 393 to 12 in the profile. Peer totals account for the requesting book and changes in trade lists. Conductor copies nested evidence independently. Daily log handles are reused and flushed, with retry handling. The indicator panel is encoded in one pass.

**Persistence.** Four-account trade changes and transient pressure arming or clearing queue asynchronous saves. Private restart tests exercised interrupted feeds, missing spot or futures and a replacement engine. A queued save can still be lost in an abrupt shutdown. The earlier 82.75-second post-close stall was a distinct problem.

> Review `doc153/changes.diff` and `doc154/changes.diff` alongside their measurement files. Test cache invalidation on a same-pass trade close, nested mutation, reordered book requests and forward/spot switching. Synthetic maxima do not bound production latency.

## 14 | What the operating logs show

I recomputed the following from the two minute-level performance logs. Both windows run from 09:16 inclusive to 15:30 exclusive, with 374 unique minute labels. The mean divides accumulated step milliseconds by total steps. The two days differ in volume, activity, processing demand and background work.

| Engine log measure | Friday 18 Dec | Monday 21 Dec |
| Steps | 204,425 | 211,520 |
| Weighted mean step | 52.003 ms | 44.760 ms |
| Steps over 300 ms | 1,898 | 456 |
| Steps over one second | 6 | 0 |
| Largest step | 1,622.98 ms | 881.65 ms |
| Largest books phase | 1,529.11 ms | 544.19 ms |
| Largest once-a-second phase | 526.71 ms | 595.11 ms |

The rate above 300 ms fell from about 0.93% to 0.22%. The largest Monday minute was labelled 15:23. Peak phase values can come from different steps. Adding their maxima would misstate total latency. The once-a-second phase still deserves scrutiny. This comparison cannot isolate the effect of a particular patch.

### New data path after the session

The later dashboard extension does require some backend work. `dashboard_evidence.attach_quotes` enriches published copies of option quotes, age, depth and chain metadata. `alignment.py` compares actual member holdings. The primary feed keeps its earlier subscriptions. A separate low-priority process requests one-second candles for the 50 constituents and reads stable existing derivative observations. The browser receives the observer report separately.

The latest scoring revision in Document 161 changed the browser logic. Earlier Documents 157-160 added backend collection and publication. The morning logs cannot validate those later additions. A separate candle feed can give complete breadth without capturing every constituent tick. It cannot reconstruct the full cash order book.

> Trace `engine_main.py` near 2960, `apex/feed_breeze.py`, `apex/breadth_live.py` and `apex/dashboard_anchors.py`. The synthetic observer used dummy access. Successful symbol matching is distinct from verifying all 50 live subscriptions at the next authenticated session.

## 15 | AVWAP from display to decision evidence

The initial display inherited the watched call and put. Later versions expanded the table, then the swing calculations, then the LIVE points. A displayed line alone is insufficient evidence that the chart contributes. Document 161 also preserves disagreement between distinct lines on the same chart.

| Role at ATM 25,600 | Call | Put | Maximum AVWAP points |
| ATM | 25,600 CE | 25,600 PE | 2 chart + 1 sequence |
| First ITM | 25,550 CE | 25,650 PE | 2 chart + 1 sequence |
| Second ITM | 25,500 CE | 25,700 PE | 2 chart + 1 sequence |
| First OTM | 25,650 CE | 25,550 PE | 2 chart + 1 sequence |
| Nifty futures | Same underlying | Direction adjusted | 3 |

**Opening anchors.** Reconstruct current, previous and two-sessions-back values from summed turnover divided by summed volume. Daily average times cumulative quantity is a proxy for turnover. Missing intermediate sessions invalidate an older anchor. The historical futures fallback uses 375 completed one-minute HLC3 bars with volume and limits cross-expiry joins. These can differ from exact chart-provider 09:15 anchors.

**Swings.** Each option retains up to 45 completed minute summaries, futures up to 90. A strict extreme needs two minutes on each side and positive pivot volume. Score prominence and retreat relative to typical range, temper by age and volume, select one high and one low. Subtract turnover and volume just before the pivot. A 10:00 pivot first becomes knowable at 10:03.

**Ordered confirmation.** For a call, sampled put highs must clear below the prior-session line in the required completed 15-minute windows. The call must start above, touch and reclaim its own line on the completed five-minute sample. The next minute must hold above and extend. Puts mirror this. This uses sampled marks and clock-aligned bars, so short excursions between samples can be missed.

> Each premium gets 0.5 for session lines and 0.5 for distinct swing lines. Coincident ticks count once. One ordered event per pair. Selection controls the explanation and pending state. Extra watched strikes earn no additional AVWAP points. See `option_swings.py` and `insight-levels.js`.

## 16 | Breadth, queues and positioning

### Nifty stocks | 20 points

The 50-stock overlay uses a dated allocation from 25 November, with identities checked on 21 December. Each company contributes once at its own weight. The latest minute gets 60%, the four minutes before it 25%, the preceding ten 15%. Signed returns saturate at 0.10%, 0.20% and approximately 0.316%. Cumulative windows, sectors and concentration remain context.

The observer report expires after 3.5 seconds and individual prices after five seconds. Endpoints must match symbol, weight, source generation and tag. The original smaller basket can remain visible if the observer is absent. A one-minute 50-name unanimous move can spend 12 of 20 points. Coverage at 61.36% weight can spend about 7.36 at that stage.

**Important boundary.** The Advanced Entry and Pressure peer check still uses the engine's weighted basket alongside Bank Nifty and Fin Nifty. Its 70% check is relative to that configured basket. The 50-stock advisory display does not expand the trading peer formula.

### Order flow | 30 points

The selected option gets 12 points, other contracts in the canonical eight share 10.5 and futures get 7.5. Remove the target from the peer pool. Over about ten seconds, combine changes in quantity and order-count imbalance in a 60/40 proportion. Require the bid and midpoint to follow. A bounded response scales with pressure and the smaller price move relative to spread. An opposite premium reverses direction.

A displayed order can be cancelled. Order counts are neither verified people nor identified fills. Missing target depth leaves peers visible but withholds the overall score. The full-quantity best-bid test is stricter than a multi-level sweep.

### Open interest | 12 points

Compare up to 21 fixed strikes across two distinct same-expiry receipts around the market centre. Require the centre plus two other matched strikes. Net within each side before normalizing by its starting OI. Relative call reductions and put additions support calls. Calls and puts share one saturation scale. Coverage uses matched count divided by 21 and decays after 90 seconds. Reject stale data beyond 135 seconds.

> A 21-strike panel cannot observe every roll. Changes outside the band, hedges and who initiated a trade remain unknown. Test the impact of a moving centre on an otherwise unchanged chain.

## 17 | Price reactions and seller pressure

### Independent support and resistance | 15 points

Futures receive nine points. Each of eight exact weekly premiums receives 0.75. Divide each allowance between support and resistance. The earlier requirement for both barriers could hide a valid one-sided reaction. The opposite side now remains missing until tested.

A price pivot creates a candidate. It cannot award itself a successful retest. Candidate zones include nearby round prices, independently observed extrema and, for futures, published session levels and prior close. A new swing needs five consecutive closed 15-second buckets, each with at least ten observed seconds. The price must approach from outside, touch the band and move away at least 2.5 widths within 90 seconds.

Nearby candidates merge. Only the nearest tested level on each side contributes. Travel, delay, repetition, age and distance affect strength. Keep at most 48 zones per instrument and eight recent reactions per zone within 15 minutes. Support on a put premium opposes a call. No AVWAP, queue or OI level is imported as another price reaction.

### Relative seller pressure | 8 points

The previous narrow comparison could disappear when the ATM strike moved. The current calculation uses up to ten CE and PE observations at five strikes. Match the same contracts about one minute apart. Each strike combines the two IV changes by inverse squared quote uncertainty, using spread and positive vega. Remove the common ATM change, translate wing changes into approximate premium exposure, and apply a spread allowance.

The symmetric distances of 50 and 100 points own four points each. An absent leg reduces quality. An unmatched distance earns no weight. The short-strangle interpretation and iron-condor comparison describe the same legs. Only the relative wing calculation contributes points.

### What remains an assumption

A change in skew can reflect hedging, demand, expiry effects, quote noise or changes in the fitted forward. Aggregated IV, OI and depth cannot identify seller inventory, strategy ownership, fear or forced covering. No calibrated dealer inventory, Kyle impact coefficient or classification of actual multi-leg positions is claimed.

> Challenge the model with changing skew but flat spot, a common IV shock, asymmetric bid spreads and false wall cancellations. Check correlation with the queue factor. Separate formulas still share underlying price and liquidity risk.

## 18 | How the consolidated LIVE grade works

For each factor, multiply its budget by its covered fraction and signed reading, then divide by 100. Missing weight stays unused. Preserve the smaller offsetting direction within that allocation. The total of positive and negative magnitudes cannot exceed the covered budget.

![Synthetic LIVE points table from the isolated browser test](../output/design/Apex_Live_Score_Ledger.png)

In this generated call example, support P is 67.86, opposition N is 4.99 and missing weight M is 14. The resulting balance is +62.87. The sensitivity interval runs from +48.87 to +76.87. The AVWAP row alone contains +9.50 and -3.50. Displaying only +6 would hide disagreement. Totals use unrounded inputs.

### When the display withholds conviction

- At least 75 points of coverage and verified selected-contract flow are required. The best bid must cover all estimated or held units using the smaller of quote and matching depth size. Peer evidence cannot release this requirement.
- With a nonzero gross reading, conflict equals 2 × min(P,N) / (P+N). At least 30 gross points and 50% conflict keep the grade mixed. A pending or opposing chart sequence can also prevent a strong grade.
- The dominant side must exceed three times the sum of the weaker side and missing evidence. The entire interval must reach +35 or higher, or -35 or lower, for a strong directional grade.

> The interval allocates unseen points to either side. It has no statistical coverage interpretation. The example is synthetic. A +62.87 score is neither a 62.87% win probability nor a historical result for any of the three trades on 21 December.

## 19 | How to read the LIVE screen

The original position, account, probability, forecast and sound controls remain. The top navigation retains direct jumps and adds a Panels menu. The original-view preference is browser-local. The entries below describe the intended reading order when an actual position is selected.

| Surface | What to inspect | What it cannot establish |
| Position and accounts | Source, strike, expiry, units, paper P&L and independent account status | Broker fill or return after liquidation costs |
| Conductor books | Current eligible members holding the same side, opposite side, flat or unavailable | Independent votes on the quality of the trade |
| Market evidence | Six factor cards, grade, signed points, coverage and conflict | Calibrated win rate or an automatic order instruction |
| Side Watch | Exact expiry, anchor dates, pivot and confirmation times, tested barriers | Trade-by-trade highs and lows between sampled marks |
| Entry review | Frozen evidence before the trigger and changes since entry | An earlier grade for a tab that was closed or missing data |

### Conductor comparison

Exclude the source and its resolved instance, then deduplicate aliases and underlying book identities. A held call supports another call even at a different strike. An unfilled request is still flat and marked pending. Missing or unresolved books are unavailable. This is a current holding comparison. The broader agreement panel has a different universe. Neither earns additional LIVE points.

### Capturing evidence without hindsight

While flat, the browser calculates eligible display candidates from each published frame. It retains a bounded history and selects the last matching observation at or before the trigger, no more than 1.25 seconds earlier. It checks side, strike, contract and trigger chronology. The v3 journal stores at most 32 snapshots within the current tab, day, mode and champion. The entry grade, text and six splits are frozen. Realized outcomes remain separate.

> The estimate before entry uses all affordable lots at the displayed ask. A later actual paper quantity can differ. The dashboard cannot retroactively grade the morning from the evening code. Earlier session-storage versions are left separate. Audit `alignment.py`, `insight-model.js` and `insights.js`.

## 20 | Performance of the expanded dashboard

The last scoring pass changed browser computation. It shares a constituent snapshot, queue changes and per-direction results across candidate strikes. The browser formats unused candidates' commentary only if a trade matches. It reuses stable chart tables and defers redraws while hidden. Every delivered state still enters scoring. A flat burst with equivalent status can combine paints within 240 ms. Held trades and manual selections bypass this delay.

### Final alternating test at two publications a second

The test alternated eight 50,000-packet batches per condition with the observer active, plus two control batches. The isolated recorder wrote and verified every sequence number. The separate dashboard received synthetic observations. This measures contention on the same computer. It does not measure the full strategy loop.

| Metric | Idle page | Active page |
| Generated packets in measured conditions | 400,000 | 400,000 |
| Dropped, reordered or malformed | 0 | 0 |
| Median callback across batches | 26.75 µs | 27.85 µs |
| Median of batch callback p99 | 109.50 µs | 127.30 µs |
| 10 Hz table read p95 | 2,061.7 µs | 2,060.9 µs |
| Reads overlapping a write after retries | 0 of 148 | 3 of 166 |

For 54 timed dashboard updates the median was 2.4 ms and p95 was 3.4 ms, including fixture cloning and synchronous JavaScript. Deferred work, layout, paint and network transit were outside that measure. The active callback penalty was +1.10 µs at the median and +17.80 µs at p99 versus idle. Results at ten times the publication cadence were slower still.

### What the earlier checks covered

The last dashboard pass reported 108 focused Python tests, seven JavaScript suites, 17 viewport widths, 1,476 design comparisons and 10,000 budget-invariant cases. A 320-pixel overflow was fixed. The top bar differed by one pixel at three widths. The first alternating fixture let the feed grow stale and was discarded. The final fixture refreshed both conditions before each batch.

> The detailed runs are in Document 161. No lost generated packets in the 900,000-packet final run is useful evidence. The comparison cannot establish zero latency cost, parity with the previous UI, or guaranteed live tick delivery.

## 21 | What Claude and Gemini should challenge

Please audit these changes independently before reading the other reviewer's conclusions. Treat the owner constraints as fixed. Classify each finding as a demonstrated defect, a modeling assumption, a missing test or a preference. A plausible objection deserves a falsifiable test rather than an automatic rejection.

| Priority and claim | Adversarial check | Evidence that would change the conclusion |
| 1. Execution realism | Trace a pressure sale with top size below quantity. Reconcile the quote, swept value, fees, remaining capital and next lots. | A later order changes size or direction after correcting the sale value. |
| 2. Entry selectivity | Separate upstream refusal, unavailable model, protected signal, true veto, pending order and fill. Test losing bounces and genuine runners. | Apparent avoided losses come from missing data or are outweighed by displaced winners. |
| 3. Causality | Shift one input past the decision, change expiry, roll ATM, duplicate an ID and inject stale quotes. Inspect time alignment at the trigger and swing confirmation. | A later observation changes an earlier grade, or a duplicate changes its budget. |
| 4. Dependency | Apply one common futures shock to all readings. Compare marginal information from each family, conditioning on the rest. | Correlated factors generate apparent conviction with no incremental information. |
| 5. Generalization | Separate rule-development dates, records with incomplete depth and untouched later sessions. Remove the best contribution. | Advantage disappears on common dates or is concentrated in a few events. |
| 6. Operations | Check app startup, isolated candle failure, disconnection, repeated bursts and restarts. Compare engine-step tails and recorder sequence separately. | Main registrations change, stale evidence survives, the recorder loses data or delay rises materially. |

### Requested review format

For each material objection give the exact file and symbol, minimal input that exposes the issue, expected and observed results, number of distinct events affected, economic impact if measurable, and the smallest correction with a regression test. Separate mathematical errors from choices needing empirical validation. Record disagreements explicitly.

> Review only. Preserve all-in sizing and the option-buyer constraint. Do not start market replays, change the selected book, introduce trading windows, demote a policy or alter deployment as part of this review.

## 22 | Reproduce the checks and locate the code

### Accounting conventions

Each historical session starts at ₹100,000. Risk compounds within the day through the maximum affordable whole 65-unit lots. For quantity q and one-side turnover V, the study charge is 1.18 × (₹20 × ceil(q / 3,510) + 0.0003563 × V), plus 0.00003 × V on purchases or 0.0015 × V on sales. It is a fixed study assumption. No broker contract notes were supplied.

A touch calculation uses the entry ask and exit bid. Depth sweeps displayed levels. Stress multiplies the ask by 1.0025 and bid by 0.9975. Missing depth remains missing. Only common priced dates are compared for a given basis. A reprice can recompute affordable quantities while holding decisions fixed. It cannot regenerate the entire decision path.

### Read-only evidence checks

**Portable check.** Extract the ZIP and run `python -B check_bundle.py` in that folder with Python 3.10 or later. It checks file hashes and the supplied arithmetic offline. Selected production and research source excerpts are in `code_review.md`. Keep this package private.

**Original inputs.** Run `py -3.13 -B research/audits/doc162/verify.py` in the reviewed repository. It reads saved records and rewrites only its own evidence directory. It never initializes the engine or opens market tapes. Rebuilding those extracts requires the original local inputs.

| Review area | Primary file or evidence |
| Historical results | `daily_149.csv`, `daily_150.csv` and `comparisons.csv`. Touch totals and win/loss counts cross-check the published summaries. |
| Session reconstruction | `paper_21dec.csv` and `triggers_21dec.csv`. Join by account, source, contract and time. Trigger and fill times differ. |
| Probability and performance | `checks.json` contains recomputed trade-weighted Brier scores and performance-log aggregates. |
| Review snapshot | `source_sha256.csv` lists paths, sizes and file hashes. Selected documents, source, saved reports and test inputs are covered. |
| Code boundaries | `apex/engine/summit*.py`, `apex/option_swings.py`, `apex/static/insight*.js` and `research/audits/doc156/policy.py`. |

> Final assessment. The change with the strongest operating evidence is lower observed burst latency. The live grade is more transparent. Whether the current trading policy preserves runners, adds profitable opportunities and reduces losses remains unresolved. No replay result is claimed for the unfinished work.
