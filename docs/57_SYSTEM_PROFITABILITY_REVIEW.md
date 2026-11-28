# 57. Profitability, participation, and holding decisions

> **15 November update:** See [doc 63](63_ADVANCED_DECISION_SYSTEM_REVIEW_15NOV.md), especially section 2.5, before relying on this review. It corrects my live-fill description, qualifies old expiry and exit-overlay results, and withdraws fade-promotion implications superseded by docs 60–62. This earlier report is retained as a dated research record.

Revised 14 November 2026 after the initial review proved insufficient. Implementation reviewed through revision `5a80e83`, including docs 50–56, the new Fastlab doc 57, four-year research doc 58, and the working doc 59. Live paper records end on 13 November. This revision includes independent account recomputations, individual quote-path analysis, exit counterfactuals, and a rendered UI fixture inspection. It supersedes the conclusions and scope of the earlier version of this file.

## Assessment

The system has a narrow entry pattern, a holding policy designed to wait for large runners, and a research process that repeatedly searches a small, heavily reused history. Those three choices explain much of the behaviour you dislike. More complicated forecasting has supplied little evidence about the decisions that determine your account's profit.

Your complaint about long, unproductive holds is supported by the actual trades. The current normal-day strategy explicitly allows a 90-minute hold, a 15% premium stop, and a 40-point forward trail. Its main profit floor activates only after a 15% peak gain. A trade that reaches +8%, stalls, and then loses money can satisfy those rules throughout. The Conductor follows the source book's exit and has no independent continuation assessment.

The work this week did produce valuable findings and runtime repairs. The newer Fastlab work is also a substantial improvement: it runs the actual strategy classes quickly and extends the history. However, actual strategy code on modeled prices is not the actual account. I found a research-only 60-second account cooldown, a capital convention that differs from your daily reset, and future-price substitution in an expiry test. These change the interpretation of the headline results.

My recommendation is to resolve execution/account parity first, keep `fade60` as the leading complementary-entry candidate, retain opening-range fade as a separate disputed candidate, and stop treating a generic 15-minute stall exit as the leading holding fix. Your 42-minute loser had already made useful progress at minute 15. Its later giveback is a different failure mechanism. The evidence below measures these distinctions. None of the tested combinations yet establishes a deployable, reliably more profitable replacement.

## 0. Independent measurements that change the recommendation

### 0.1 The historical account calculation was answering a different question

`apex/config.py:112` specifies fresh ₹100,000 each trading day. `s42_capital.py` starts at 100 and compounds across the entire year without resetting. Both calculations are useful, but they describe different funding policies. The latter cannot be called the account “as it is.” Daily reset also requires replenishing losses; it does not eliminate economic drawdown.

I recomputed the saved normal-day strategy-class trades before 19 October 2026. The common denominator is 180 sessions with a trade in at least one saved book, not a complete exchange calendar. Options in this historical set are **modeled**, not recorded executable bid/ask quotes. `c20_9x` is the study's representative champion class, not a replay of the live five-member Conductor with all its vetoes. The analysis uses deterministic same-second priority, one position, and no extra account cooldown. Source-book cooldowns remain embedded in their saved trade lists.

| Historical normal-day account | Trades | Active days | Mean trade return | Sum of daily returns, percentage points | Worst day | Daily-reset P&L with fixed 65-unit lots |
|---|---:|---:|---:|---:|---:|---:|
| Champion class | 393 | 135 | +0.65% | +248.74 | −45.27% | +₹239,164 |
| 15-minute stall twin | 419 | 135 | +0.14% | +55.26 | −45.27% | +₹61,471 |
| Champion + fade60 | 484 | 148 | +1.01% | +386.78 | −54.15% | +₹381,493 |
| Champion + opening-range fade | 531 | 179 | +0.97% | +419.70 | −41.65% | +₹396,816 |
| Champion + all three fades | 662 | 180 | +1.07% | +550.17 | −47.10% | +₹543,242 |
| Champion + fade60 + opening-range fade | 621 | 180 | +1.21% | +589.41 | −43.36% | +₹585,804 |
| Fade60 + opening-range fade, without champion | 299 | 180 | +2.04% | +619.99 | −38.61% | +₹606,835 |

The daily percentage columns assume fractional full deployment and intraday compounding. The rupee column independently rounds each trade down to whole 65-unit lots, starting each day at ₹100,000. It uses today's lot size throughout as a controlled sensitivity, not a reconstruction of historical exchange lot sizes. No selected trade was unaffordable. These are model-based research outputs before additional charges/slippage, **not earned profits or an income forecast**. The last row trades less than the champion and therefore does not satisfy your activity objective even though its modeled return is higher.

The same champion returns produce 100 → 25.22 under continuous compounding. Positive daily-reset cumulative P&L and negative continuous growth can coexist because large proportional losses compound asymmetrically. This is precisely why account conventions must be stated beside every result.

Including the saved expiry-class trades gives 1,032 trades over 228 represented sessions. The fractional daily-reset sum is −330.59 percentage points; the fixed-lot sensitivity loses ₹319,022 cumulatively and has an approximately ₹82,008 worst day. The expiry component therefore remains a serious adverse research signal even after correcting the capital convention. Its exact magnitude is not reliable enough for an execution claim because of the expiry simulation problems in section 0.5.

### 0.2 An undocumented account cooldown changes the conclusion

`data/research/14nov/work/s38_year_summary.py:one_account` sets `free = r.i_out + 60`. The live Conductor does not impose that global 60-second pause. Individual source strategies already determine their own cooldowns. The research merge consequently blocks opportunities from other books after the account exits.

| Champion plus all three fades, historical normal sessions | Extra 60-second pause | No extra pause |
|---|---:|---:|
| Trades | 647 | 662 |
| Mean trade return | +1.157% | +1.073% |
| Sum of daily return points | +576.77 | +550.17 |
| Continuous capital from 100 | 124.65 | 75.44 |
| Worst daily return | −42.77% | −47.10% |

The unregistered pause changes a positive continuously compounded result into a negative one when removed. That does not prove the pause is a good new rule: its benefit was discovered retrospectively. It establishes that the published combined account is not implementation-equivalent. Either remove it from the comparator or register it explicitly as a separate challenger.

The original merge also lacks an explicit strategy priority for simultaneous entries. I use champion, fade20, fade60, then opening-range fade. This makes the recomputation deterministic. Full parity still requires the production pool's actual order and event/fill semantics.

### 0.3 More trades help in the model, but displacement and uncertainty matter

With no global pause, all three fades add 324 trades and displace **55 champion trades**. The displaced trades sum to +90.65 trade-return points. The added trades sum to +544.08 points:

| Added family inside the combined account | Trades | Mean return | Sum of trade-return points |
|---|---:|---:|---:|
| Fade20 | 62 | −0.264% | −16.35 |
| Fade60 | 87 | +2.476% | +215.43 |
| Opening-range fade | 175 | +1.971% | +345.00 |

These sums explain trade-level attribution; they are not account P&L. Doc 58's claim that fades do not crowd the champion out is too strong. Net benefit can coexist with displacement. Removing fade20 and rerunning selection gives 621 trades and a higher daily-reset total than including it, but that too is retrospective selection.

The all-fade combined account improves the champion on 77 sessions and worsens it on 101, with two effectively unchanged. Its average paired daily improvement is +1.675 percentage points. A simple 10,000-draw day bootstrap gives a 90% interval of **−1.85 to +5.24 points**. Removing its best improvement day leaves +1.123 points on the remaining days. The median combined day is −2.43%, compared with 0% for the champion when both use the same 180-day denominator. More total profit in this model does not mean more reliable daily satisfaction.

This interval is descriptive: independent day resampling does not correct for serial market regimes, repeated strategy selection, or modeled-price error. It cannot certify superiority. A hypothetical extra 0.50 percentage point charge per trade reduces the daily-return sum to +50.42 for the champion and +209.49 for the combined account. That sensitivity does not establish real costs; it shows how much headline return survives one declared penalty.

There is conflicting evidence against promoting opening-range fade now. Doc 58 reports −0.46% per trade on the older real-option minute-bar experiment and −4.99% on 14 trades in the recent per-second recorded window, against +2.07% in the historical modeled per-second set. Those experiments are not matched populations or identical execution models, so they do not isolate the source of the discrepancy. Resolve it with matched days, entries, contracts, and executable prices before accepting the stronger modeled result. Fade60 is the more coherent first candidate across the reported splits, but its sample and downside remain insufficient for deployment confidence.

### 0.4 The actual long holds: what was visible at the time

I reconstructed checkpoint observations from `ds_v2` raw quote parts, retaining bids with quote age at most three seconds and an uncrossed positive market. These are causal observations: peak means the best quote seen **up to that checkpoint**, never the trade's final maximum. A hypothetical sale uses the first retained sample at least one second after the checkpoint, within a five-second allowance. This remains sampled execution, not the engine's full quote-arrival protocol.

| Actual live-paper trade | Bid return at 10 min | Bid return at 15 min | Peak by 15 min | Original final return |
|---|---:|---:|---:|---:|
| 12 Nov, 11:12:40, 25350 PE, held 69.75 min | −0.65% | +3.27% | +4.03% | +10.716% |
| 12 Nov, 12:53:26, 25200 CE, held 23.16 min | +2.72% | +2.67% | +4.92% | −2.931% |
| 13 Nov, 12:36:27, 25200 PE, held 42.57 min | +2.34% | +6.08% | +8.09% | −7.143% |

At minute 15, the long loser looked **stronger**, by current premium return and peak, than the eventual long winner. “It has not moved in 15 minutes” does not accurately describe that loser. At minute 20 it had fallen to −1.85%, about 5.9 minutes after its sampled high. The missing mechanism is protection of a modest gain after progress fails, not solely an entry timer.

The stall twin requires age ≥15 minutes, peak <8%, and current return strictly within ±4%. It is permanently disqualified once a trade has reached 8%. It therefore does not address that 42-minute loss, while it does exit the 70-minute winner. A one-second-delayed sale at minute 15 would have returned +3.45% on the winner, sacrificing 7.27 return points; on the 23-minute loser it returns +3.10%, saving 6.03 points.

The two other 13 November losses finished after 9m51s and 3m30s. A 10- or 15-minute rule cannot rescue them at all. They require entry discrimination or earlier risk/invalidation logic. On the first, the bid was already −8.79% at minute five with a best sampled gain only +1.29%. Its outcome alone does not prove that rejecting all such states improves expectancy.

I tested five direct exit overlays on the corrected 119-trade replay ledger and separately on 22 live-paper trades. Only normal days are eligible. The live and replay dates overlap, so their results must not be pooled as independent evidence.

| Conditional policy | Changed replay trades | Sum of direct exit advantages | Minutes freed | Changed live trades | Live advantage sum |
|---|---:|---:|---:|---:|---:|
| After 10 min, peak <8%, current within ±4% | 18 | −14.42 points | 479.5 | 3 | +3.36 points |
| Same rule after 15 min | 11 | +2.49 | 329.6 | 2 | −1.24 |
| Same rule after 20 min | 9 | −18.92 | 268.5 | 1 | −9.84 |
| After 10 min, peak <3%, current ≤−6% | 10 | −30.27 | 298.9 | 0 | No changes |
| After 15 min, no new peak for 10 min, current ≤0% | 17 | −34.09 | 329.9 | 2 | −3.83 |

The no-new-peak rule improves 11 of 17 replay trades yet loses 34.09 points overall. Avoiding more individual losses can still sacrifice valuable recoveries. This is why counting “rescued trades” is insufficient.

I also tested the tempting fix suggested by the 42-minute loss: after peak ≥8%, exit when current return falls to half that peak. These two thresholds were chosen **after seeing the example** and have no holdout status.

| Giveback probe | Changed replay trades | Replay advantage sum | Changed live trades | Live advantage sum |
|---|---:|---:|---:|---:|
| Protect half the gain after an 8% peak | 34 | −209.61 points | 5 | +17.23 points |
| Same, only after minute 15 | 22 | −42.78 points | 4 | +10.59 points |

The first version improves 19 of 34 replay trades but worsens the aggregate substantially. The later version improves 13 of 22 but still loses overall. Neither should replace the champion's exits on this evidence. This is a concrete example of why optimizing around the latest frustrating trade can create an attractive recent result and a worse broader strategy. It also narrows the next question: does recent forward/IV behaviour or a genuinely available replacement opportunity distinguish the recoveries from the failed moves? Time and premium peak alone have not done so here.

These are **direct exit overlays**, not improved account returns. Original entries and later trades remain fixed. Releasing 330 minutes does not establish that profitable opportunities were available then. Some replay paths have retained-quote gaps as long as 116 seconds, so unobserved peaks can alter eligibility. Restricting to trades with a maximum gap ≤5 seconds leaves the 15-minute stall rule at only five replay changes and +2.86 points. That is too little evidence to promote. The live 70-minute winner has a six-second maximum gap and would be excluded by that strict filter, which also illustrates why coverage filters must be reported rather than selected for a better result.

The original `s06_holds.py` uses the uncorrected `p44_sim` ledger. This audit merges corrected days from `p44_simr`, as the account analysis requires. The earlier hold table has 103 trades versus the corrected ledger's 119; analyses of it do not cover the same account population.

### 0.5 Concrete research implementation problems

| Finding | Code location | Effect and required correction |
|---|---|---|
| Global cooldown absent from live Conductor | `s38_year_summary.py:one_account` | Changes accepted/displaced entries and profitability; register or remove it |
| Continuous capital labeled as implemented account | `s42_capital.py:path`, versus `config.START_CAPITAL` | Separate daily-reset funding, integer lots, and continuous-capital stress results |
| Future expiry print moved backwards | `s40_expiry_class.py:play_real` | When the fill second has no print, the first print within 30 seconds is copied into earlier seconds, but entry time stays unchanged. Wait for that actual timestamp, or expire the order |
| Expiry price carried beyond downloaded window | Same function | Last bid/ask is copied through the rest of the session. Stop accepting fabricated tradable quotes; fetch/require coverage through exit |
| LTP treated as executable quotes | Same function, `HALF=0.0011` | Broker last trades are converted to artificial bid/ask. They are not historical executable quotes. Model spread and fill uncertainty explicitly |
| Fastlab fills forward-filled prices | `apex/fastlab.py:live_day`, `play` | Bid/ask are carried forward; pending fills check price validity but not quote age/new arrival. Use a shared pending-order/fresh-quote execution policy |
| Full-day information in model inputs | `h4.py:build`, `lab1s.py:session` | Whole-day median futures/spot basis is used earlier that day; initial missing prices are backfilled. Replace with prior/causal basis and leave pre-first-print inputs unavailable |
| Calibration overlaps evaluated history | `h4.py:KIV` | IV multipliers fit on 145 sessions overlap part of the four-year evaluation. This particular overlap does not apply to the later November 2025 onward year. Use prior-only fitting for a causal four-year claim |
| Missing option-state inputs | `s32_real_classes.py:model_live`, Fastlab | Constant/modeled IV and missing OI disable relevant veto behaviour; label the experiment accordingly and reconcile actual veto events |

The full-day basis is a constant shift and need not change every impulse. Its effect on strike selection, levels, and option pricing needs sensitivity measurement. I have not established that it causes the reported gains. Likewise, the expiry problems do not prove that the expiry strategy is good. They mean its precise negative P&L is less trustworthy than the documents imply.

A high correlation between daily baseline returns is not enough to validate a policy comparison. Large winning days can dominate correlation while changed entries, missing vetoes, and local fill errors determine a challenger's incremental result. Validate event identities and the particular changed trades.

### 0.6 Reproduction and evidence limits

Run `py -3.13 research/audits/profitability_review.py` from this repository. It reads local saved data and writes only `data/research/codex_profitability_review/`. It does not download broker data, run a live engine, alter pools, or place trades.

Outputs: [account results and source hashes](../data/research/codex_profitability_review/results.json), [checkpoint observations](../data/research/codex_profitability_review/checkpoints.csv), [individual exit overlays](../data/research/codex_profitability_review/exit_overlays.csv), and [reproduction script](../research/audits/profitability_review.py). Quote provenance records paths, sizes, and modification times, not content hashes. The historical merge uses saved independent-book trades, so it is not a complete stateful account replay after changed source behaviour. Bootstrap uncertainty is not search-adjusted. Every threshold explored here is development research, including the giveback probes discussed later.

## 1. What happened in the actual account

These figures were read from the saved `conductor` books in `data/paper/<day>.json`. They are gross paper P&L with a fresh ₹100,000 each day. They include bid/ask execution but omit additional slippage and charges under the existing accounting convention.

| Session | Trades | Gross account P&L |
|---|---:|---:|
| 9 November | 12 | +₹59,663.50 |
| 11 November | 4 | +₹7,439.25 |
| 12 November | 3 | +₹3,675.75 |
| 13 November | 3 | −₹27,101.75 |

The three 13 November trades all came from c20_9y and all exited on FWD_TRAIL.

| Entry and exit | Contract | Holding time | Return on premium | Best observed bid gain |
|---|---|---:|---:|---:|
| 10:53:36–11:03:27 | 25200 CE | 9m 51s | −12.359% | +1.37% |
| 12:36:27–13:19:02 | 25200 PE | 42m 34s | −7.143% | +8.58% |
| 14:29:47–14:33:17 | 25150 PE | 3m 30s | −12.403% | +0.30% |

The middle trade is a direct example of your concern. It never reached the 15% threshold that activates the normal-day ramp floor. The new checkpoint reconstruction in section 0.4 establishes that it was +6.08% at minute 15 and had given that back by minute 20. Its problem was failed continuation after a modest gain, rather than no movement throughout the hold.

There is also a counterexample worth retaining in the experiment. On 12 November, the 11:12:40 PE held for 69m 45s and finished +10.716%. A universal 15-minute exit changes both examples. The research needs to determine whether information available during the hold can distinguish them.

Sources are [13 November](../data/paper/2026-11-13.json), [12 November](../data/paper/2026-11-12.json), [11 November](../data/paper/2026-11-11.json), and [9 November](../data/paper/2026-11-09.json).

## 2. Why it enters a trade that subsequently stalls or loses

An entry certifies that a pattern occurred. It does not establish that the option will rise promptly. On normal days the shared c20 pattern needs approximately a 40-point impulse over 20 minutes, a 50–75% retracement, and a five-point resumption within the arm's lifetime. The source books add particular vetoes and exit differences. The account still has no demonstrated model of the probability that the selected option will achieve useful progress within your desired 10–15 minutes.

The future can move in the expected direction while the premium disappoints because the entry spread, falling IV, and time decay absorb the gain. The research found the forecaster's strongest apparent directional advantage largely disappears after a short delay or when measured on the option-implied forward. Its premium median scarcely improves on an unchanged premium. Consequently its apparent futures accuracy supplies little basis for rejecting these specific option trades.

The entry problem should be measured using executable option outcomes. At a causal trigger, measure time to a favourable bid return, adverse movement before that progress, and return under the actual exit policy. Keep no-progress, immediate failure, and successful-then-reversed trades distinct. A model trained only on final winner/loser labels mixes these different problems.

Sources are [entry teardown](research/13nov/R01_c20_entry_teardown.md), [forecaster study](research/13nov/R10_forecaster_stand_model.md), and [c20 implementation](../apex/engine/council/c20_08.py).

## 3. Why it keeps holding

| Mechanism | Current behaviour | Consequence |
|---|---|---|
| Normal-day maximum hold | 90 minutes | Ten or fifteen quiet minutes do not trigger a clock exit |
| Normal forward trail | 40 points, with delta scaling down to approximately 32 | Premium losses can become substantial before the forward trail is breached |
| Premium stop | About −15% from the ask paid | A −10% or −12% position may still satisfy the holding rules |
| Normal ramp floor | Starts after +15% peak | Smaller gains can disappear without activating protection |
| Conductor | Mirrors the owning book | It does not compare continuing the position with releasing capital |
| Position allocation | One position, effectively all-in | A stagnant trade can tie up most of the account |

Expiry uses a different configuration, including a shorter clock and forward trail. Expiry and normal-day exit experiments must be evaluated separately. Bid gaps and delayed execution also mean a stop threshold is not a guaranteed fill price.

The right question at minute 15 is the incremental value of holding from the current executable bid, conditional on what has happened so far. The original entry forecast and the current unrealised loss cannot answer that on their own. A continuation decision must consider recent forward progress, premium response, elapsed time since the last favourable excursion, IV movement, current spread, and whether another eligible opportunity exists.

Sources are [exit teardown](research/13nov/R02_exit_hold_teardown.md), [base strategy](../apex/engine/council/c20_08.py), [ramp and trails](../apex/engine/council/c20_9x.py), and [Conductor](../apex/engine/conductor.py).

## 4. Why it stays quiet and misses moves

The five pool members are closely related versions of the same strategy. The research counted 543 pool trades but only 140 distinct trigger seconds, with normal days producing about 4.8 distinct triggers per day. Adding another sibling supplies little entry coverage. On normal days approximately 69% of the measured entry window was flat with no pool book busy.

The arm census found 18 of 26 reconstructed arms expired, often after pullbacks shallower than the required 50%. On the +257-point trend day of 5 November, five reconstructed CE arms expired while the account's sole PE trade lost. This is a structural coverage gap. A sustained trend can keep moving without presenting the deep retracement the strategy requires.

The Conductor's historical priority also favours c20_9y using discovery-period returns. It sourced 95 of 119 reconstructed trades from that book. The selection order therefore mostly resolves ties among near-identical triggers. It does not choose the best current market opportunity across the whole strategy universe.

Three separate questions need separate counts. Was there no eligible trigger, was a trigger rejected, or was the account occupied? A missed upward move identified after the fact is useful for describing coverage, but it cannot be treated as an available buy without a causal trigger and executable quote. The existing research's 398 priority ties and 26 occupied events describe overlapping pool books. They do not count all potentially useful market opportunities.

The doc 56 side-loss lock, whipsaw pause, and expiry-afternoon restriction mainly reduce entries. Its profit-taking shadows alter exits. Docs 57–58 subsequently add thrust/fade shadows, which do address different entry patterns. That is progress. Their separate shadow results still need account-level acceptance and displacement accounting; existing pool membership has not thereby become diverse.

Sources are [pool](../apex/rules/pool.json), [entry study](research/13nov/R01_c20_entry_teardown.md), [book universe](research/13nov/R15_book_universe_ensemble.md), and [doc 56](56_BUILD_13NOV_EVENING.md).

## 5. What went wrong in the research

### Reusing the same history

The master report records approximately 16,000 policy variants and more than 500,000 weather-line tests on a small set of sessions. Replaying those sessions for longer creates no additional independent evidence. Discovery winners, parameter choices, pool selection, and later comparisons repeatedly depend on overlapping days.

The 17-day replay made about ₹10.92 lakh gross, but roughly 73% came from 26 and 27 October, and 82% after adding 6 November. Those days helped select the system. The November 5 onward split is a chronological research split, but the pool was selected using information through November 6. Only November 9 onward supplies later observations for that pool. For ideas designed on November 13 using these results, those same November days have also become development data.

R19 correctly highlights uncertainty but overstates some interpretations. An adjusted p-value is not the probability that an edge is luck. One minus a deflated Sharpe statistic is not automatically that probability either. A bootstrap fraction below zero is a resampling result, not a posterior probability about the true mean. Its suggestion to plan on ₹6,500 geometric profit per day from nine reused sessions is too strong. Report the observed distribution and uncertainty without turning it into an income expectation.

Sources are [master study](research/13nov/00_MASTER_PLAN.md), [R19](research/13nov/R19_statistics_overfitting.md), and [replay summary](54_WHY_QUIET_12NOV.md). The statistical reason to account for the entire search process is developed in [Bailey and colleagues](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf) and [Harvey and Liu](https://people.duke.edu/~charvey/Research/Published_Papers/P116_Evaluating_trading_strategies.pdf).

### Exit experiments do not reproduce the baseline closely enough

The R02 Phase B output reports that only 413 of 523 rebuilt baseline trades are within two percentage points of the actual return. That leaves 110 trades, about 21%, with larger discrepancies. The hand-built path evaluator omits some specialised source-book exits. Differences of that scale can overwhelm a proposed exit improvement.

The studies also commonly retain the original trade list after changing exit times. An earlier exit changes availability, capital, later triggers, and sometimes the source strategy's own state. Scoring the shorter version of an existing trade is a useful preliminary screen. It does not establish the return of the modified trading system.

The blanket conclusion that time stops and tighter exits fail should be narrowed to the particular tested policies and approximations. A simple universal clock did poorly. A conditional no-progress policy with subsequent opportunities remains a distinct question.

Evidence is in [Phase B baseline fidelity](../data/research/13nov/work/SYN/phaseB_out/043_R02_merge.txt), [R02](research/13nov/R02_exit_hold_teardown.md), and [research harness](../data/research/13nov/work/R19/harness.py).

### The earlier research table lacks the champion's held-position features

The earlier research table has no regular hold photographs for the 543 pool trades because council positions bypass the generic `weather5.hold_tick` path. This does not mean all historical prices are lost: section 0.4 reconstructs premium paths from raw tapes. It means the multivariate, point-in-time continuation dataset was not available in the table the researchers were using. Testing hold features on other strategies cannot substitute for observing this champion.

Record snapshots while the position is open, with data known at that time. Include source book, episode identity, entry ask, current bid, peak bid so far, time since peak, current IV, signed forward progress, spread and quote age, remaining time, applicable exits, and other eligible opportunities. Outcomes belong in separate fields filled later. Preserve an explicit missing-data state.

Sources are [council adapter](../apex/engine/council/__init__.py), [R02](research/13nov/R02_exit_hold_teardown.md), and [R19](research/13nov/R19_statistics_overfitting.md).

### The test harness does not implement all the stated promotion checks

In R19's harness, `pass_all` explicitly excludes keys starting with `6`, including its minimum changed-sample check. For exit policies it reuses a sign-flip p-value calculated on return differences to support the win-rate claim. Win-rate improvement needs its own statistic and dependence treatment. The formal doc 28 standard also asks for two forward windows, while the exploratory reports use much shorter historical partitions.

These are useful research screens, but their pass/fail labels cannot certify the official standard. Conversely, failure to meet every criterion on a small development sample cannot prove that an entire mechanism has no value.

The existing seven-test standard came from documented owner decisions. It should remain visible as a contractual scorecard. Alongside it, show the actual tradeoffs among profit, activity, downside, and time tied up. If a candidate improves the combination you now value while failing a previous requirement, present that precise tradeoff for a decision. Do not conceal it by changing the comparator or calling the candidate universally better.

Sources are [harness](../data/research/13nov/work/R19/harness.py) and [official standard](28_APEX_CONDUCTOR_PLAN.md).

### Operational work is interfering with reliable evidence

Doc 54 reports a replay-only losing trade on November 12 that the live engine never armed, with severe live latency around the impulse offered as the likely explanation. That cause still needs event-by-event verification. Doc 55 records partial replays after refused file swaps. A completion marker, day coverage, and restart boundaries must be verified before a session enters a result table.

The saved November 13 nightly status/log records missed work: the November 12 Lab step failed after 7,460 seconds, with four empty converted tape parts and a timeout converting p5. This identifies the failed stage, while the underlying delay remains unverified. Subsequent November 14 work has produced November 12/13 research quote files, which this audit successfully used. A later conversion success does not establish that the earlier automated nightly learning run succeeded. Track each pipeline stage and its recovery separately.

Sources are [runtime fixes](55_RUNTIME_FIXES_13NOV.md), [nightly status](../data/nightly_status.json), and [nightly log](../data/forecast_lab/nightly_2026-11-13.log).

## 6. A concrete path to improvement

### A. Finish execution and account parity in the existing Fastlab

Keep the new `apex/fastlab.py`; do not build another strategy replica. It already reuses the strategy classes and caches market data. Correct the stale-price, quote-arrival, cooldown, veto-input, and accounting differences in section 0.5. Compare the unchanged bench with the engine on trigger, contract, entry request, fill, exit request, fill, and account capital. Investigate mismatches explicitly before using it to rank variants. Use a compact event ledger keyed by dataset and code version so a disagreement can be inspected without rerunning every day.

The ledger should distinguish same-episode sibling votes, separate opportunities, opportunities while occupied, stale data, and unavailable contracts. A timestamped identity is essential so a filter cannot reject one sibling only for another sibling to take the same setup.

Keep complete manifests with source revision, configuration, pool effective dates, dataset hash, full-session coverage, initial state, and cost assumptions. The original p43 empty-pool problem was addressed in p44 with `APEX_POOL_ASOF=all`. That reconstructs today's pool historically and should retain that label.

### B. Reframe holding as a continuation decision

The direct tests above do not support promoting the current 15-minute stall twin, an unconditional early loss cutoff, or the tested half-gain protection. Keep the user-relevant checkpoints at 10 and 15 minutes, and add an event checkpoint when a modest gain has materially reversed. Label no initial progress, immediate adverse movement, and progress-then-giveback separately. The same elapsed-time cutoff should not silently stand in for all three.

Compare a small, declared set of policies. Include the current exit, a plain checkpoint exit as a control, and a conditional checkpoint exit that requires weak progress plus weakening continuation evidence. Treat any numerical progress threshold as a development choice and freeze it before the next evaluation window.

Measure the bid proceeds available at the checkpoint against the actual future proceeds under the original policy, with delay and costs. Report rescued losses, runners truncated, average extra loss prevented, time freed, and the whole account after later opportunities are admitted. A policy can improve a trade-level statistic while damaging the account sequence.

Initially use a short, interpretable rule or a heavily regularised continuation estimate. The sample is too small to support a large feature search. Give each trade or episode a bounded total training weight so a 60-minute hold does not count as dozens of independent examples.

The decision target should be future proceeds from the **current** executable bid, rather than whether the trade eventually closes above its original entry. Define `hold_value` as the conditional value of keeping the position under its exit policy. Define `release_value` as sale proceeds plus the expected value of the next causally eligible trade, after switching costs and delays. Compare these on the same horizon with uncertainty. A position currently below entry can still have positive continuation value; a profitable position can have negative continuation value. Entry P&L is not the decision target.

Start with only three feature groups: signed forward movement/efficiency over the last 2–5 minutes, premium response relative to forward movement and IV change, and time since useful progress. Include spread/quote freshness as eligibility checks. Evaluate each added group against the current-return/peak/age baseline before combining them. Reject the model if it only reproduces the failed price/time rules or fails chronological day-level evaluation. Do not use every second of a long trade as an independent training example.

### C. Add a complementary entry family

The first candidate should now be the existing `fade60` family, because the newer history gives it more consistent support than another pullback threshold sweep. Test it while flat with its current source-book exits and no hidden global pause. Keep opening-range fade in a separate arm until its real-price/model-price conflict is resolved. Do not include fade20 merely because it belongs to the same family: its marginal contribution in the combined historical account is negative.

This does not solve every missed trend. A shallow-pullback continuation family addresses a different structural gap, but the expanded research has already found weak momentum/breakout results. Retain it only as a narrowly specified secondary hypothesis tied to logged causal opportunities, not as a justification for another large parameter search. More trade count is useful only if the incremental account sequence has positive value.

Use the same option selection and execution rules for the first comparison so entry quality can be assessed. Test the new family alone, while the current account is flat, and in the combined account. Count distinct added episodes and the old trades displaced by the new ones.

R01's preliminary filler and shallow-pullback experiments supply hypotheses, but their simplified futures-based replicas and approximate pre-emption prices do not establish executable profitability. Retain their negative findings as screening evidence and verify a finalist through the actual code.

For the first combined challenger, accepting an additional trade while flat is easier to interpret than forcibly replacing an open trade. Test replacement only after the continuation experiment can quantify the cost of releasing the existing position.

### D. Evaluate entry and exit together

Run a small two-by-two comparison using the same chronological inputs.

| Account | Existing entry family | Complementary family | Conditional exit |
|---|---|---|---|
| Baseline | Yes | No | No |
| Entry challenger | Yes | Yes | No |
| Exit challenger | Yes | No | Yes |
| Combined challenger | Yes | Yes | Yes |

This directly tests the interaction missing from many saved-trade overlays. A shorter hold can be valuable because it allows a later trade. An additional family can be harmful because it occupies the account just before a better setup. Replay both effects in chronological order.

### E. Treat expiry as a separate experiment

Study entry spread as a fraction of premium, IV response, remaining time, and adverse movement before progress. The 15% raw-bid stop can be reached rapidly on a cheap option. Removing or widening that stop can increase losses even when the underlying has barely moved.

The +60% expiry take-profit shadow has a concrete implementation and a plausible mechanism, but the doc 56 test gain is concentrated on November 9. Keep its evidence separate from the normal-day no-progress problem. Score the whole sequence after its earlier exits. The newer year-long expiry results warrant focused investigation, but first fix future-print substitution and quote coverage. The working doc 59 records an owner preference to keep expiry live and all-in sizing; this audit has not altered either. If corrected evidence supports an expiry restriction, present that specific account tradeoff for an explicit decision.

### F. Use the forecaster only where it adds measured decision value

At an actual trigger or holding checkpoint, compare a small baseline model with and without forecast-derived range, break-even, and hazard features. The target is incremental executable option value under the policy being tested. Directional accuracy on an asynchronously updated futures quote is insufficient.

Score an added feature on account decisions and net economic outcomes as well as calibration. If the simple baseline performs equally well, its lower complexity is preferable. The direction banner and voice card can explain current conditions and rules without becoming evidence that the rule is profitable.

## 7. The scorecard should answer your questions

Report the following on identical sessions with daily capital and integer-lot rules held fixed.

| Question | Measure |
|---|---|
| Does it make more? | Gross and cost-adjusted daily return, paired daily improvement, median day, uncertainty |
| Does it trade more usefully? | Distinct entries per normal/expiry day, extra trades' net expectancy, displaced trades |
| Does it waste less time? | Minutes in low-progress holds, duration distribution, time since last favourable excursion |
| Does it control losses? | Worst day, drawdown, loss tail, realised stop overshoot |
| Does it retain upside? | Winners truncated, large-runner participation, best-day-removed results |
| Does it capture opportunities? | Fraction of causally defined eligible episodes taken, with rejection reasons |
| Can it execute? | Quote age, fill delay, spread, lapse rate, live/replay agreement |

P&L per occupied minute is a diagnostic, not the sole optimisation target. It can favour very short trades and discard valuable runners. Likewise win rate alone can rise while total profit falls. Report the tradeoff explicitly.

Existing all-in sizing amplifies ordinary option losses into large account losses. A separate, optional sizing study could reduce drawdown, but it changes the account mandate and cannot be credited as evidence that entries improved. Keep the initial strategy comparisons on the existing sizing convention.

## 8. Spend computation on decisive tests

1. Validate data and baseline identity using selected representative sessions, including a restart, an expiry day, a quiet normal day, and a large-runner day.
2. Build the reusable event and held-position dataset. Verify coverage before searching it.
3. Screen a small declared set of entry and continuation hypotheses with cached paths. Record every variant and its assumptions.
4. Run the actual engine for the few finalists and the baseline on the same complete sessions. Recompute subsequent triggers after changed exits.
5. Freeze the surviving policy and evaluate on newly arriving sessions. Continue collecting evidence when uncertainty is large.

Choose replay concurrency from measured throughput and live latency. Eight jobs are useful only if they finish more validated work per hour without starving collection. Report completed market hours, failed parts, elapsed time, and resumed work. Cache successful conversions by input hash and diagnose empty parts and timeouts before repeating the entire nightly pipeline.

The historical 17 days remain useful for debugging, mechanism discovery, and stress examples. Each newly designed rule needs later observations for a claim of prospective improvement. Resampling can measure instability in the available sample but cannot manufacture unseen market regimes.

## 9. Implementation order and acceptance evidence

| Priority | Deliverable | Evidence required to move on |
|---|---|---|
| 1 | Correct existing Fastlab execution and account merge | Entry/exit/account identity verified, every mismatch explained |
| 2 | Council hold snapshots and opportunity ledger | Real champion episodes have usable 10/15-minute observations and causal timestamps |
| 3 | Fade60 account challenger and separate opening-range reconciliation | Incremental executable opportunities, displaced champion trades, and veto/fill differences measured |
| 4 | Continuation comparison beyond the failed time/peak rules | Rescued losses and truncated runners measured, including later account trades |
| 5 | Combined account comparison | Same sessions, actual state transitions, gross and cost stress results |
| 6 | Frozen forward evaluation | Dated policy and untouched later observations, official scorecard plus explicit tradeoffs |
| 7 | Decision-focused UI | Explains waiting, progress since entry, active exit levels, and next checkpoint |

The UI should say which condition currently keeps a trade open. For example, it can show elapsed time, best gain so far, time since the last new high, current bid loss, and whether the profit floor has armed. Once the checkpoint challenger is tested, its view can state the measured continuation case. A generic HOLD message hides the precise behaviour you are trying to judge.

### A bounded next research cycle

The next work should produce four reviewable results, in this order, rather than another report of thousands of parameter combinations:

1. **Execution reconciliation.** Use a normal winning day, a normal losing day, an expiry day, and a restarted/partial tape. Run the unchanged strategy through the engine and corrected Fastlab. Require identical accepted decision episodes and contract selection where inputs match. For each fill difference record quote timestamps and the exact cause. Do not average away discrepancies with a return correlation. Verify daily capital, integer lots, simultaneous-book priority, and source exits separately.
2. **Two entry challengers.** Baseline plus fade60; baseline plus fade60 and opening-range fade. Keep the baseline pool fixed, explicitly specify all ordering rules, and do not add the unregistered 60-second pause. Compare on identical complete recorded days. Report added trades, displaced trades, daily net P&L, worst day, median day, long-hold occupancy, and costs. Reconcile the opening-range real/model discrepancy on their intersecting sessions. If candidate profits disappear on executable quotes, reject the candidate rather than add a filter fitted to that loss.
3. **Continuation labels and one challenger.** Reconstruct the existing champion's checkpoint feature groups, then test whether any improve continuation prediction beyond age/return/peak. Keep the failed overlays above as negative controls. Only run a stateful account challenger if this stage supports a specific rule. Count all discarded rules in the research register. The small recorded sample may justify only shadow data collection, which is a finding, not permission to search harder until a winner appears.
4. **Frozen evaluation.** Freeze the surviving code/configuration and record the freeze date. The four-year and year-long historical sets overlap and have already influenced choices; they are development/stress data now. Use newly arriving observations for prospective claims. Preserve the official two forward-window standard from doc 28, show the full scorecard, and disclose any requested change in the owner's priorities. No automatic promotion based on a favorable bootstrap or a few new winning days.

The decision rule for the research program is explicit: a candidate must improve **incremental cost-adjusted daily account outcomes** with an acceptable loss tail, while showing the desired change in activity and holding time. An increase in trades accompanied by worse net expectancy is a failure. A faster-exiting strategy that loses the large winners must disclose that cost. If a revised activity/holding mandate knowingly trades away some profit, that is an owner preference to document rather than a universal statistical improvement.

### The forecaster and UI: does the design communicate the actual system?

**The doc 50 Forecast Lab does not improve the champion directly.** Its separate-process range, option-path, and market-stand outputs are display/shadow information. The engine's hazard forecasts also feed separate forecast books; a more sophisticated prediction display is not evidence that the five-book Conductor takes better entries or exits. The useful volatility/range improvements reported in doc 50 can help describe uncertainty, but the lead-lag directional result and weak premium median do not establish incremental option-trading value. Integration should earn its place through the feature-ablation experiment in section 6F.

Current code is better than the old R11 teardown in one important respect: `apex/engine/voice.py` now reads the actual source strategy and held-position rules, and `apex/static/voice.js` renders that explanation above the forecast section. It exposes impulse/pullback/resumption progress while flat and the exit ladder while holding. It is incorrect to repeat the older claim that the current page cannot show the trigger at all.

I inspected the current HTML, CSS, and render functions and rendered the existing holding/stand fixtures with the real stylesheet and `voice.js` in an isolated local server. The engine was unavailable at localhost:8780, so this was **not a live-market end-to-end UI test**. The isolated page was labeled “AUDIT FIXTURE, NOT LIVE”; unused live-data widgets were blank. The actual voice/stand panels rendered successfully. Existing layout and voice tests also passed: 12 tests. This checks contracts and representative presentation, not user comprehension or all responsive states.

At the inspected approximately 1270-pixel width, the holding explanation precedes the forecast and the exit ladder is readable. That placement is appropriate. Nevertheless, the large green **HOLD** pill and large green **BULLISH / MY STAND** banner look like two expressions of one recommendation. The fact that the latter has no account authority is conveyed by much smaller text. “What I would do now” describes actual rules, “My stand” describes the market, and other forecast reads may supply another HOLD/WATCH word. The user must mentally reconcile independent outputs.

| Current element | Assessment | Concrete design change |
|---|---|---|
| Top voice card and exit ladder | Useful explanation of the running rules | Title it “Account action — Conductor”; distinguish pending order from an active position |
| “Nothing says sell yet. I hold.” | Accurate about rule state, but easily heard as an affirmative continuation forecast | Say “No configured exit has triggered”; separately show whether continuation value is measured or unavailable |
| Large directional stand with small authority disclaimer | Visual emphasis exceeds decision value | Label “Market description — does not control this account” beside the stand, at readable prominence |
| Return and best gain | Useful but insufficient for stagnation | Add elapsed time, time since last useful progress, giveback from peak, and profit-floor activation status |
| Silent flat state | A single WAIT does not explain missed opportunities | Show no setup / armed / rejected / occupied as distinct states, with the exact current blocker |
| Numerical trigger odds | Small reused calibration sample can look precise | Keep the calibration window and episode count visible; do not imply independent evidence from every sampled second |
| Forecast ranges and simulations | Helpful for uncertainty and scenario exploration | Keep them below account action; compare against a simple unchanged-premium/volatility baseline in the record |
| Futures/spot labels | Header tooltip says champion trades spot although c20 uses the parity forward | Label spot, futures, and strategy forward consistently; quote the strategy's actual trigger basis |
| Old “TEN BOOKS” heading | Current strategy universe is larger | Generate the count and distinguish live pool members from shadows |

For the 13 November holding example at minute 20, a useful card would read: **“25200 PE held 20m. Current bid return −1.85%; best sampled return +8.09%; no new high for about 5.9m. Profit floor has not armed: it requires +15%. The source book remains open because no configured exit has triggered.”** The figures here come from the audit path and are not a newly deployed UI feature. A separate research line can explain a shadow exit and its evidence without presenting it as the account's instruction.

For flat periods, the first screen should answer: “Which entry families are active? What exact event is missing? Did a book reject a setup, or is there no setup? Was an opportunity blocked by the existing position?” A quiet system with these reasons is understandable. Replacing WAIT with a more confident market adjective does not make the system more profitable or explain its silence.

This design should also keep independent timestamps and freshness indicators for account state and forecasts. A stopped forecasting process must not make an active account position appear stale, and an old bullish stand must not look current beside a live HOLD card. The code has stale-state handling; verify this specific mixed-freshness scenario in a future complete UI test.

## 10. What this review establishes

The present rules explain the observed long holds and large premium losses. The narrow pool explains much of the silence. New fade shadows genuinely expand the types of entry being investigated, but their account benefit is still uncertain. The historical combined account contains an unregistered cooldown, the expiry harness can substitute future prints for earlier fills, and headline capital results use a different funding convention from the live account. The frequency and P&L effect of that expiry code path have not been measured here. These are concrete reasons to correct the research before choosing a replacement.

A profitable replacement has not been established by this audit. It has established a more specific direction: validate fade60 as an additional entry family, resolve the opening-range price-model conflict, and require new information to justify a continuation policy beyond the tested time/peak rules. The obvious quick exits and half-gain protection fail broader direct-exit checks even where they improve the recent examples. The champion is a comparator with concentrated development profits, not a presumption of optimality. The alternatives must also be judged on their whole account sequence rather than attractive standalone numbers.

Review scope includes docs 50, 51, 53–59, the 13 November research reports and selected scripts/results, the new four-year and year-long research implementation, entry/exit/account paths, saved live trades, and current UI code. Doc 52 was absent from the top-level listing. New work comprises independent account recomputation, corrected-ledger raw-quote checkpoint reconstruction, seven exit probes, a fixture-based visual inspection, and the 12 passing layout/voice tests. This audit did not change any pool, live strategy, execution engine, or trading setting.

Final verification checked all saved source hashes and the 32 quote-file manifests, 119 corrected replay trades plus 22 live trades, non-overlap of the 662-trade merged account, daily-return and overlay arithmetic, and local document links. Outputs contain 224 checkpoint observations and 138 policy/trade overlay rows. While this review was running, separate working-tree edits appeared in `conductor.py`, three shadow entry files, and `test_fade_14nov.py`. I inspected those differences: chronological ordering of the adaptive loss tape and reset-validation ordering. They do not remove the research cooldown or change the saved result files used here. Those edits are not part of this audit and have not been overwritten.

Outstanding uncertainty is specific: exact production event parity, historical model-price bias, the fresh-quote expiry result, continuation value conditional on forward/IV state, later opportunities after an altered exit, realistic additional costs, and prospective performance. The deliverables and rejection criteria above identify what would resolve each; none is answered merely by spending more hours replaying the same selected history.
