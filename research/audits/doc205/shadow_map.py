"""Book-specific hypotheses for Doc 205. Pure metadata, no trading imports or file IO.

Use only with this run's frozen profile. Validate every proposal on chronologically
later, previously unseen dates in separately funded all-in engine accounts. Match
each input clock, original and variant, and price fills independently with identical
fees, visibility and stale-quote rules. Each proposal is a separate experiment.
Always record coverage, unchanged triggers, refusals, later entries and missed
premium runners at +20% net. Keep the original if net fails to increase, if the
worst day worsens, or if evidence is insufficient. The per-row checks are additional
ways to falsify the proposed mechanism before comparison. A missing input always
leaves the original decision alone. The table does not modify an active rule.
"""

import re

PAPER = "apex/engine/paper.py"
ROUTER = "apex/engine/conductor.py"
POLICY = "apex/engine/summit_policy.py"
COUNCIL = "apex/engine/council/"
RULES = "apex/engine/rules.py"


def _item(family, code, mechanic, change, risk, check):
    return dict(family=family, code=code, mechanic=mechanic, change=change, risk=risk, check=check)


def _table(data):
    # Compact source register. Do not silently overwrite duplicate names.
    rows = {}
    for line in data.strip().splitlines():
        name, family, function, mechanic, change, risk, check = line.split('|')
        if name in rows or not all((family, function, mechanic, change, risk, check)):
            raise ValueError(name)
        rows[name] = (family, function, mechanic, change, risk, check)
    return rows


_PAPER = _table("""
m2.0_s0.5_bookexit|Impulse with depth exit|evaluate_entry and check_exit|The 2.0 impulse and 0.5 synchrony variant requests the additional book exit.|Compare the exit imbalance at the top level with the cumulative depth needed to sell all lots. Require deterioration through the executable levels before a discretionary sale.|The top level can move first.|Reject if bid recovery after those deferred exits fails to pay for deeper actual losses.
straddle_spike|Straddle expansion|evaluate_spike_entry|The anchored straddle must beat theta and the leading leg must gain delta.|Measure both legs at their bids. Confirm that the directional leg gained more than the round trip cost after subtracting common volatility expansion.|A volatility shock can precede direction.|Reject if the proportion of paid round trips that never reach fee break-even fails to fall.
futures_only|Futures control|evaluate_entry and _sync|An episode can pass with zero stock synchrony. A separate synchrony threshold applies at exit.|Keep this control intact. Test an otherwise identical copy that resolves the first post-impulse futures pullback at the bid and ask midpoint before buying.|Entries may slip after a clean impulse.|Reject if the copy loses net against this control on the same impulse IDs after including missed entries.
random_entry|Random control|random_schedule and evaluate_random_entry|A day and book seeded schedule supplies the baseline entries.|Preserve the original null. Add a separately seeded, quote-eligible control matching the evaluated strategy’s option side and expiry mix using prior days only.|Matching on the same day would leak the opportunities being evaluated.|Reject the claimed edge if the candidate fails to beat the 95th percentile of the preregistered control seeds across held-out sessions.
premium_momentum|Option momentum control|evaluate_momentum_entry|A rearmed five-minute premium increase plus a rise in delta can fire without a theta model.|Measure the move from the prior offer to the current executable bid so a widened spread cannot create an apparent breakout.|A real move can begin on a thin book.|Reject if the rate of momentum entries immediately underwater after fees does not fall at matched spread widths.
m2.0_s0.5_ivinterp|Interpolated volatility|evaluate_entry|The impulse book tests the interpolated ATM implied volatility rise since onset.|Freeze the onset strike pair and compare fixed-strike variance change with moving ATM change before treating an IV jump as late.|A fixed strike can become unrepresentative.|Reject if ATM changes explain no excess false refusals or if rescued entries lose net.
m2.0_s0.5_novol|Price synchrony|_sync and evaluate_entry|The stock agreement measure omits the volume test.|Weight constituent moves by available fresh quotes and cap the influence of any one issuer at its original weight. Leave volume absent.|Coverage loss can conceal real leadership.|Reject if concentration in a single issuer still explains as many losing triggers after controlling for tape gaps.
m2.0_s0.5_trend|Trend-aligned impulse|evaluate_entry|The 30-minute futures move must agree with the impulse by at least 20 points.|Measure travel efficiency over the same interval and retest a low-efficiency impulse at its prior breakout level instead of paying the first offer.|A renewed trend can escape without a retest.|Reject if reduced paid entry cost on fills fails to cover lost net from missed continuations.
m2.0_s0.5_d20|Wide impulse stop|check_exit|The futures stop distance parameter is 20 points versus 12 in the baseline.|Between the 12 and 20 point lines, exit only on a failed reclaim of the episode origin with an opposing premium bid advance. Retain the original hard boundary.|Reclaims can come after the early exit.|Reject if losses avoided between the two lines are less than recovered profits forfeited on the same entries.
m2.0_s0.5_tvfast|Fast thesis reversal|check_exit and _sync|The thesis test uses volume-free synchrony, an exit threshold of 0.30 and a one-second hold.|Require a second independently updated constituent basket before interpreting the same one-second reversal as sustained.|Extra confirmation can deepen a fast loss.|Reject if preserved winners fail to offset larger losses on delayed sales.
fade_switch|Follow or fade|evaluate_fade_switch|A 10-point impulse is followed or faded according to a 60-point threshold on the 15-minute range.|Separate expanding and contracting ranges using only the last two completed windows. On a contracting large range, test the fade branch after a failed fresh extreme.|A second trend leg can reverse the fade.|Reject if the switched branch loses net versus following on the same completed-range transitions.
spot_dc12_t12|Breakout retest|evaluate_spot_breakout|The 12-minute break arms a retest after a five-point extension. The spot trail is 12 points.|Use the first fresh option bid recovery after the retest to validate absorption at the broken level.|Waiting can worsen the premium paid.|Reject if first-minute adverse excursions fail to shrink or missed continuations consume the savings.
spot_dc12_t12_first|First break|evaluate_spot_breakout|The retest extension is zero so the first break can fire.|At the first print beyond the band, compare the aligned futures midpoint with the last midpoint inside the band. On divergence, wait for the next independent update.|Cash may lead futures.|Reject if divergent first breaks do not reverse more often than aligned ones or if the delay costs net.
spot_dc12_t12_1130|Expiry cutoff twin|evaluate_spot_breakout|The retest variant includes an existing 11.30 a.m. expiry cutoff.|In a copy replace that expiry cutoff with a new retest requiring positive full-size premium response to the last extension. Preserve mandatory flattening.|Late theta and wide spreads can overwhelm a bounce.|Reject if newly admitted expiry trades lose net or displace more profitable opportunities.
spot_dc12_t12_nolock|Unlocked spot trail|_spot_trail_exit and _premium_lock_exit|Both premium lock parameters are zero in the retest twin.|Arm a profit floor only after the spot breakout fails back through its retested level while the executable premium is still positive after fees.|A shallow retest can shake out a runner.|Reject if earlier sales on failed breaks reduce net or cut more 20% runners than the locked twin.
spot_ft_prem10|First break premium bracket|_premium_book_exit|The first-break source uses symmetric 10% premium target and stop levels.|Keep the stop. Extend the target only if the full-size bid clears the target and spot simultaneously extends its extreme. Trail the last completed higher bid low.|The apparent extension can reverse immediately.|Reject if incremental gain beyond the original target falls short of incremental giveback.
spot_pb45|Impulse pullback|evaluate_pullback|The 45-minute impulse must span at least 60 points. The retracement zone is 50% to 78%.|Record whether the premium bid has already bottomed inside the zone. Test buying the first higher bid low while spot is still inside it.|A V-shaped bounce can leave the zone first.|Reject if the average paid premium saving does not cover missed bounce profits and extra requotes.
spot_dual|Expiry-sensitive pullback|evaluate_spot_breakout and evaluate_pullback|Non-expiry sessions use the pullback. Expiry sessions use the breakout retest.|On expiry retests only, choose between the two nearest eligible ITM strikes by estimated net response to a replay of the just-completed extension.|A lagging ITM quote can look artificially cheap.|Reject if expiry net does not improve on the same retest IDs or any non-expiry entry changes.
spot_dual_rg|Pullback with range state|_pullback_closed and evaluate_pullback|An active day range state closes the pullback branch.|After the range flag clears, rebuild the impulse origin at the last rejection before using the pullback zone again.|Rebuilding can delay the first continuation.|Reject if post-range retracements measured from the old origin show no excess loss versus the rebuilt origin.
spot_dual_lvl|Level rejection|_level_book_exit|Near a watched level the book can exit after a 10-point reversal from its best spot mark.|Track a fresh premium bid high on each level test. Defer the rejection sale for one new quote only when the option makes a new paid bid high.|The premium can turn after the spot reversal.|Reject if delayed sales at those levels yield lower net or worsen the worst matched loss.
spot_orb45|Opening range breakout|evaluate_orb and check_exit|The 45-minute range break records its direction in orb_done before the purchase is filled. The premium hard stop is 10%.|After a failed unfilled attempt, test a single rearm only on a fresh return inside and a second break within original eligibility. Preserve one filled trade per side.|The second crossing can be late and more expensive.|Reject if the new orders lose net after displacement or any side can fill twice.
apex_edge|Buyer edge|buyer_edge_gate and _premium_book_exit|Dual entries require half gamma times 30-minute realized variance per minute divided by absolute theta per minute to reach 0.5. The bracket is +20% and −10% with an 1800-second maximum.|Retain the ratio and hard stop. Compare the two nearest eligible strikes using delta, gamma, theta and full order costs over the distance back to the trigger extreme. Select the higher net payoff only on fresh depth.|A volatility collapse can erase the modeled advantage.|Reject if paired realized net at the original source exit times fails to rise before any account-level effects.
edge_gate_only|Gamma gate control|buyer_edge_gate|The buyer edge test is added to the level exit without the premium bracket.|Estimate variance using completed one-minute returns with isolated stale-price jumps removed. Keep the original ratio threshold.|Removing a real directional jump can understate movement.|Reject if decisions that change because of a gap have no smaller net loss on fresh post-gap quotes.
edge_bracket_only|Bracket control|_premium_book_exit|Dual entries use the fixed premium bracket without the gamma gate.|Compare the target against the full quantity bid after charges. Keep the trigger's original downside limit.|A nominal target may never be sellable in size.|Reject if executable target exits fail to improve net on identical entries.
edge_breakout|Gamma breakout|evaluate_spot_breakout and buyer_edge_gate|Spot breakout retests use the buyer edge gate and premium bracket.|Compare variance generated before the break with variance including the break. If only the break clears the gate, require the retest bid to hold above the pre-break offer.|The first impulse may start a new volatility regime.|Reject if single-jump gate crossings are no worse than other entries after matching expiry and spread.
edge_gate_trail|Gamma and gain trail|buyer_edge_gate and _hard_stop_gain_trail|The buyer edge gate is paired with a smoothed premium gain trail.|After the gain trail arms, use a decline in the same gamma-to-theta ratio plus a lower bid high to tighten only the discretionary floor.|Cooling variance often precedes another breakout.|Reject if the extra floor cuts more paid runners than it saves net giveback.
lvl_trail|Level and gain trail|_hard_stop_gain_trail and _level_book_exit|A 10% hard stop and smoothed premium trail supplement the level exit.|Record which of level rejection and gain floor fires first. When only a level fires and bid highs still rise, use the next bid reversal as the sale event.|The extra quote costs money on fast reversals.|Reject if level-first delays lose net on the exact same entry quantities.
lvl_trail_re|Trail re-entry|reentry_check|A quick repeat needs a stronger trigger and a trailing exit can require a cheaper option.|Compare re-entry offers against the prior realizable sale after both fees. For a different strike, normalize the price gap by its delta exposure.|Delta normalization can favor thin strikes.|Reject if re-entry cost per unit of delta fails to fall or repeat losses rise.
lvl_trail_rx|Repeat after any exit|reentry_check|The repeat-entry variant extends its re-entry checks beyond trailing exits.|Tag the previous exit reason. After a stop require a new impulse extreme before measuring stronger re-entry evidence.|The first recovery can occur below the old extreme.|Reject if post-stop repeat losses fail to fall on matched impulses.
lvl_trail_rx_c10|Shorter cheap re-entry|reentry_check|The price comparison window after a trailing exit is shortened to 600 seconds.|Test keeping the price reference until the original swing is invalidated instead of expiring it by elapsed time alone.|A persistent old reference can miss a trend leg.|Reject if accepted repeat entries after minute ten do not improve net relative to this twin.
lvl_trail_rx_be|Repeat with gain floor|_hard_stop_gain_trail and reentry_check|The repeat-entry variant adds an 8% arm and 2% gain floor.|After a floor exit reset the comparison anchor to the actual sale bid and test a rebound from a lower ask before re-entering.|Floor exits can churn in a tight range.|Reject if the sum of floor-exit and repeat-entry P&L fails to rise after both round trips.
lvl_trail_be|Breakeven floor|_hard_stop_gain_trail|The level trail adds an 8% arm and 2% floor.|Arm from a realizable full-size bid gain and compute the protected 2% after modeled fees.|The executable peak may never reach the arm.|Reject if the share of armed trades sold at a net loss fails to fall.
""")

_T28 = _table("""
t28_d46|Strike target|choose_contract|The non-expiry strike selector targets absolute delta 0.46.|Break near-delta ties with the lower full-size spread and fees per unit of delta.|A cheap quote can be stale.|Reject if median entry drag per unit of delta fails to fall on changed strikes.
t28_gap|Gap-aware impulse|_track_gap and evaluate_pullback|A gap of at least 120 seconds can invalidate the 45-minute pullback window.|Rebuild a new impulse only from fresh observations after the gap. Never bridge the missing interval.|A short recovered window may mistake noise for an impulse.|Reject if all new fills after recovery lose net or their extreme timestamps include any missing interval.
t28_dur20|Impulse duration|evaluate_pullback|A measured impulse shorter than 1200 seconds fails the duration test.|Use active directional travel time excluding flat prints, and compare with original elapsed time on each impulse.|Slow accumulation can look inactive.|Reject if the proportion of stalled entries does not fall at equal measured impulse distance.
t28_ts|Progress stop|_hard_stop_gain_trail|After 240 seconds the book can exit when best premium progress stayed below 2%.|Measure progress at the full-size bid less charges instead of the highest print.|A wide spread can trigger a premature sale.|Reject if trades saved by the new progress measure earn less than later recoveries cut.
t28_fill|Retest filler|evaluate_spot_breakout and check_exit|A secondary retest can fill a vacant pullback slot. It has a +10% and −7% premium bracket plus gain protection.|Allow a retest to hand over to a fresh aligned pullback on the same contract without a second purchase. Preserve the tighter existing stop.|Switching management can surrender a short-lived profit.|Reject if same-contract handovers lose money after retaining the existing entry quantity and charging only real fills.
t28_core|Strike and path controls|choose_contract and evaluate_pullback|The 0.46 strike target, 120-second gap check and 20-minute impulse duration are bundled.|On qualifying long impulses select the eligible strike with the lowest cost of reaching the prior extreme using actual offers and a common underlying target.|Slow impulses may never revisit their extreme.|Reject if changed strikes underperform at identical original sale timestamps.
t28_core_fill|Core plus retest|evaluate_spot_breakout|The core pullback restrictions are combined with a secondary retest entry.|Record whether the impulse failed only the duration condition. Test a distinct retest with a new origin after the rejected spike.|A new origin can delay a genuine breakout.|Reject if secondary entries tied to rejected spikes show no excess loss over independent retests.
t28_all|Filler with progress stop|check_exit and _hard_stop_gain_trail|Core retests also share a four-minute progress test.|Measure the four-minute progress from a successful retest of the broken level separately from an ordinary pullback. For retests exit on loss of the level and a nonrecovering bid first.|Ranging action can cause premature exits.|Reject if the change fails to improve retest net or changes any primary pullback order before a slot changes.
t28_d46_fill|Retest strike selection|choose_contract and evaluate_spot_breakout|The 0.46 delta target applies alongside the retest filler.|Rank retest contracts by their net bid gain during the completed breakout extension, with the original delta target as tie-breaker.|The most responsive contract can be the most stretched.|Reject if retest purchases show higher immediate drag without higher three-minute net marks.
t28_gap_ts|Post-gap progress|_track_gap and _hard_stop_gain_trail|The gap check is paired with a 240-second progress exit.|Charge the discretionary progress clock only for observable premium intervals. Keep emergency and session exits on the original clock.|A thin option can retain the slot too long.|Reject if affected holds increase occupied time without improving net after including displaced entries.
t28_ivfall|Volatility decline|flow_veto|The contract can be declined after a relative IV fall of at least 2% over 15 minutes.|Compare the fixed strike with neighboring same-expiry IV changes. Distinguish one bad quote from a surface-wide fall using the median neighbor change.|Neighboring strikes can be illiquid too.|Reject if isolated IV declines have no better bid response than broad declines.
t28_bidpile|Bid quantity change|flow_veto|The configured 30-second relative bid quantity threshold is 0.007.|Separate replenishment with an improving executable bid from quantity that vanishes on the next update. Do not infer executions from cancellations.|Waiting for the next update may miss the move.|Reject if retained replenishment events do not earn more than their added spread cost.
t28_st20|Wider spot trail|_spot_trail_exit|The configured spot trail is widened to 20 points.|In the 12-to-20 point giveback band, compare the latest independently formed spot swing with the last defended swing. Tighten only on structural failure.|A shallow structural break may recover.|Reject if exits inside that band reduce aggregate matched net.
t28_nohigh|Recent premium high|flow_veto|The recent-high rule checks whether a pullback or retest premium is within 2% of its five-minute high.|Separate directional appreciation from richening by marking the same contract at the earlier IV and current forward. Recheck ambiguous highs at a fresh ask.|Fixed-IV estimates can miss a regime change.|Reject if directional highs released by the test fail to earn net after costs.
t28_req|Required move|flow_veto|The estimated move for a 10% premium gain is compared with the last 15-minute spot range.|Replace high-minus-low with the favorable excursion available from the current price. Include spread and fees in the move needed.|A range extension can exceed the measured room.|Reject if the cost-adjusted target hit rate fails to rise or removed winners outweigh saved losses.
t28_cheap|Premium room and recent high|flow_veto|The recent-high and required-move tests both apply.|When only the high rule objects, test a cheaper same-expiry contract that independently clears both original tests using the current full ask.|Strike substitution can sacrifice delta.|Reject if alternative-contract net fails to exceed the original rejection outcome including displaced trades.
t28_cheapK|Expiry lag chooser|cheap_strike and lag_cheapness|The expiry chooser compares 60-second premium lag across eligible strikes from ATM through two ITM steps and the baseline pick.|Subtract entry sweep and exit spread costs from the estimated lag before switching strikes.|A genuine lag can disappear while repricing.|Reject if switched strikes do not outperform the original pick on synchronized exits.
t28_fwd|Parity forward|evaluate_spot_breakout and _hard_stop_gain_trail|The underlying input is the basis-adjusted parity forward. Early cushion and stall floors supplement the gain trail.|At strike rolls form an overlap estimate using the old and new parity pairs at the same timestamp before updating the swing reference.|An overlap requirement can postpone a valid range break.|Reject if roll-associated false triggers fail to decline or stable-strike decisions change.
t28_mh15|Maximum hold|check_exit|An additional 900-second maximum hold applies subject to existing earlier exits.|Replace that discretionary timer with exit on loss of the initiating swing plus a flat net bid. Preserve all mandatory exits.|A stale swing may keep a losing slot occupied longer.|Reject if extra capital-minutes fail to increase net after displaced entries.
t28_tt8|Early gain trail|_hard_stop_gain_trail|The smoothed premium trail arms at 8% and retains 70% of the gain.|Protect the same fraction of executable gain after charges. Use independent bid changes to distinguish fresh highs from repeated marks.|The shorter gain runway increases turnover.|Reject if retained net per armed trade falls or additional re-entry costs absorb the gain.
""")

_SIGNALS = _table("""
n01_absorb|Absorption reversal|gen2.py Gen2._n01|The reversal trades against signed pressure that price failed to follow.|Require an actual midpoint turn after the absorption episode and compare its offer with the last stalled quote.|A fast reversal can leave without a retracement.|Reject if the extra turn does not reduce the losing reversal count on the same pressure episodes.
n01_release|Absorption release|gen2.py Gen2._n01|The release branch follows pressure when the absorbing side gives way.|Distinguish a broken price level with continued signed volume from a quote withdrawal that refills immediately.|The first genuine breakout may have sparse updates.|Reject if release events with continued volume show no superior net forward mark after the spread.
n01_ctl_price|Price-turn control|gen2.py Gen2._ctl_px|A 60-second price excursion and reversal supply the price-only control under the model readiness path.|Pair every ready event with its equivalent independent price control and isolate failures that coincide with model warmup.|Changing readiness can change exposure to quiet periods.|Reject the readiness change if incremental independent events lose net.
n01_ctl_flow|Flow-only control|gen2.py Gen2._controls_1|A 60-second standardized imbalance sets the direction without the absorption decision.|Normalize imbalance by traded volume at a stable midpoint and compare with the current raw-flow trigger in thin bursts.|Normalization can exaggerate tiny prints.|Reject if low-volume trigger turnover rises without higher paid net.
n01_ctl_price_ind|Independent turn control|gen2.py Gen2._ctl_px|The price-only event runs independently of flow-model readiness.|Build a separate price-only twin using midpoint extremes with two distinct quote updates at the turn.|Sparse quotes can postpone the response.|Reject if the new turn rule loses net in periods when the flow model has no reading.
n02_relax|Transient impact decay|gen2.py Gen2._n02|The entry opposes a modeled transient displacement as its peak decays.|Separate impact decay from a reversal in order flow by recomputing the residual after the latest flow impulse.|Re-estimating the residual can delay the fade.|Reject if residual fades do not outperform the plain mean-reversion control on common displacements.
n02_ctl_mr|Mean reversion control|gen2.py Gen2._ctl_mr|A 30-second price displacement and one-point turn trigger a fade.|Scale the required turn by the prevailing futures spread using a minimum of the original one point.|Widening spreads may coincide with a genuine reversal.|Reject if immediate re-breaks fail to decline after adjusting for missed gains.
n06_lead|Heavyweight transmission|gen2.py Gen2._hw|A leading constituent group must be followed by broader movement.|Recompute the lagging group after removing the leader's contribution before judging recruitment.|A concentrated rally may never broaden.|Reject if isolated single-group losses persist or broadening entries have lower net.
n06_ctl_breadth|Breadth control|gen2.py Gen2._ctl_breadth|Weight moving in one direction supplies the control.|Compute a second breadth fraction excluding the largest contributor. Use its crossing only to distinguish single-name shocks.|Removing a legitimate leader can delay a trend.|Reject if the single-name shock subset has no higher loss rate after spread matching.
s01_transmit|Stock futures transmission|gen3.py Gen3.update|Single-stock futures, constituent cash and the index are compared for transmission.|Align futures and cash by exchange update time before estimating the lead. Keep the original estimate when timing metadata is absent.|Tighter synchronization can reduce coverage.|Reject if the apparent lead disappears after alignment or paid outcomes fail to improve.
s01_ctl_cash|Cash-only control|gen3.py Gen3.update|The cash basket movement drives the control.|Subtract the weighted index move already realized over the cash window to isolate incremental leadership.|Index adjustment can erase valid market-wide signals.|Reject if positive residuals do not predict greater next-window net premium gains.
s01_ctl_sfut|Stock-futures control|gen3.py Gen3.update|The stock futures basket drives this control.|Remove same-name basis jumps at contract changes before constructing the basket move.|A genuine repricing can be removed with the basis jump.|Reject if corrected events do not reduce sign reversals on contract-change intervals.
s03_recruit|Breadth recruitment|gen3.py Gen3.update|Successive breadth observations measure names joining the move.|Track the same constituent set through all four readings, counting only a new contributor that stays aligned on the next observed update.|Persistence can miss a rapid rotation.|Reject if apparent recruitment caused by disappearing quotes is rare or the delayed branch loses net.
p02_clock|Frozen forecast|pred.py Pred._signals|A frozen target-before-adverse edge chooses the eligible strike at the entry line.|Convert the two event probabilities and the unresolved mass to a payoff estimate using actual quotes, target, stop and fees before ranking strikes.|Thin historical paths may misestimate the unresolved value.|Reject if net expectancy by score bucket fails to improve on later dates.
p02_top1|Upper-tail forecast|pred.py Pred._signals|The same predictor uses its frozen 99th-percentile line.|Estimate tail calibration by expiry class on completed earlier days and rank qualified candidates by a conservative net payoff bound.|Sparse tails produce unstable rankings.|Reject if the upper tail does not beat the ordinary forecast after removing its best date.
p02_ctl_mom|Forecast momentum control|pred.py Pred._signals|A 30-second futures momentum line replaces forecast ranking at the same sampler.|Within the momentum side choose the lower full spread among otherwise eligible contracts and retain the original momentum line.|The narrower contract may have weaker convexity.|Reject if the liquidity choice fails to reduce round trip drag on identical signal times.
p05_adaptive|Intraday calibration|pred.py Pred._mature and Pred._signals|Completed 300-second outcomes adjust the forecast edge used by this twin.|Shrink each intraday adjustment toward the frozen edge according to the count of non-overlapping matured outcomes.|Excess shrinkage can hide a real regime shift.|Reject if the later-date probability error or paid net worsens versus both frozen and unshrunk scores.
""")

_COUNCIL = _table("""
c20_8x|Forward buyer|c20_8x.py Strategy._inner and _pullback|The round-eight book uses forward geometry and separate expiry and non-expiry behavior.|When a normal pullback is disarmed by geometry, rearm only after a new signed extreme with fresh option bids.|A higher extreme may cost more premium.|Reject if additional rearmed entries have nonpositive net or increase repeat losses on the same swing.
c20_9x|Forward buyer|c20_9x.py LiveStrategy.on_second and _dfac|The round-nine selector combines a delta-adjusted trail and normal profit floor with expiry volatility and strike decisions.|Estimate the delta trail ratio from the median of the last three independently refreshed deltas. Preserve hard protection on each tick.|Smoothing can delay protection during convex moves.|Reject if exit changes near abrupt delta revisions do not improve same-entry net.
RAW|Raw reference|c20_9x.py LiveStrategy.on_second|The raw control uses the c20_9x class in this profile. It records its own paper results and duplicates the underlying strategy.|Keep the control fixed. Pair its trigger timestamps and strike keys with c20_9x before crediting the family with multiple independent signals.|Counting cloned triggers can exaggerate agreement.|Reject an independence claim whenever trigger, strike and occurrence match. Investigate any divergent eligibility before comparing exits.
c20_9t|Rent trail|c20_9t.py Strategy and apex/engine/council/c20_9x.py _rt_update|The rent trail is added to the round-nine book.|Use recent realized directional travel after spread cost to scale the discretionary rent trail only when the underlying is stalling.|Trend pauses can look like decay.|Reject if reduced giveback is smaller than surrendered upside versus c20_9x on the same orders.
c20_9v|Level and premium exit|c20_9v.py _V9Mixin.on_second|Normal days add round-level rejection and smoothed premium giveback exits.|Log the first binding exit. When only the round level fires, use deterioration of the executable bid as a second observation.|A lower bid may arrive abruptly.|Reject if level-only changes fail to improve net over the PGB-only twin after accounting for blocked trades.
c20_9e|Expiry point floor|c20_9e.py _XTMixin._floor|The expiry floor can arm after five premium points and allow a six-point giveback.|Express the giveback in spread-adjusted premium units and never loosen an earned floor.|Thin strikes can produce erratic floor changes.|Reject if low-premium trades still go from an armed gain to a realized net loss as often.
c20_9h|Expiry half-gain floor|c20_9h.py _HLMixin._floor|The expiry overlay locks half the peak gain after its percentage arm.|Calculate the peak from the full liquidatable quantity at each fresh update before setting the half-gain floor.|The full-depth peak can be materially lower.|Reject if realized retained gain after charges falls relative to the unchanged floor.
c20_9s|Impulse age|c20_9s.py _SIMixin.on_second|Normal pullbacks are vetoed when the arming impulse is over 660 seconds old.|Test renewing the origin only on a fresh forward extreme and a matching premium bid high. Retain the original age limit for an unchanged impulse.|A marginal new high may revive a dead setup.|Reject if renewed entries have negative net or increase the share of ten-minute non-movers.
c20_9y|Volatility and OI|c20_9y.py wall_ahead and _iv_rich|The book screens rich ATM volatility and nearby normal-day opposing open interest.|Follow the same opposing strike through the approach. Test allowing a previously blocked break only after open interest falls on two distinct updates and the bid clears its prior offer.|OI can lag and does not identify the closing participant.|Reject if these releases fail to produce positive net or depend on a change of center strike.
fx_c20_9y|Forecast exit twin|__init__.py Adapter.step|The forecast can sell a c20_9y position early after a gain and weakening edge.|Use a new forecast timestamp and the full bid gain at that timestamp before firing an early sale.|Waiting for confirmation can surrender the gain.|Reject if unusual early sales are not concentrated in stale or repeated forecasts, or if matched net drops.
fr_c20_9y|Forecast hold twin|__init__.py Adapter.step|A positive forecast can extend a profitable source sale.|Compare the forecast's remaining expected payoff with the amount at risk through the next bid gap before extending a sale.|A conservative estimate can cut strong continuations.|Reject if extra net after the source sale falls below zero or losses from reversal rise.
rx_c20_9y|Re-entry model|__init__.py Adapter.step and apex/engine/holdtwin.py want_reentry|A model can reopen a position after a c20_9y sale.|Measure the second entry at its full offer relative to actual sale proceeds. Include both transactions in the reopening hurdle.|The best continuation may never offer a discount.|Reject if repeated entries fail to beat retaining the original sale on combined net.
tp_c20_9y|Expiry target|c20_9y_tp60.py Strategy|The expiry target is set to a 60% premium gain.|Compare a full-size bid crossing that target with the ordinary premium trigger. Use the next independent depth update for execution.|A momentary target can disappear.|Reject if realized expiry proceeds fall on the affected trades or the change touches normal days.
pgb_c20_9y|Smoothed giveback|c20_9y_pgb.py Strategy|The normal-day premium giveback uses a smoothed bid peak without a round-level sale.|Run the smoothing recursion only on fresh bid observations using elapsed update time for the decay.|Sparse updates can delay a genuine decline.|Reject if stale intervals account for no false sales or realized net falls versus the original PGB.
pm_c20_9y|Expiry afternoon twin|c20_9y_pm.py Strategy|An existing expiry-afternoon rule restricts new purchases.|In a copy replace the clock cutoff with an expiry-specific estimate of spread plus calendar decay against recent favorable travel.|The estimate can understate end-of-session decay.|Reject if incremental opportunities after the original cutoff fail to earn net or raise the worst loss.
lw_c20_9y|Longer print wait|__init__.py Adapter.step and apex/engine/paper.py entry_wait_s|The expiry twin allows a ten-second print wait.|At a delayed print revalidate the original forward level and full offer before using that old trigger.|The underlying may move before liquidity returns.|Reject if fills after the ordinary deadline fail to add net after all later slot effects.
st15_c20_9y|Stall exit|c20_9y_st15.py _StallMixin.on_second|A normal-day position can be closed after 15 minutes if peak and current bid stay near entry.|Test an earlier exit on an independently confirmed swing failure while the full bid remains below fee break-even. Leave the native stall rule intact.|An early false break can cost a later recovery.|Reject if earlier sales lose more recovered profit than they save on stalled losers.
ts_c20_9y|Leader exits|c20_9y_ts.py Strategy|The Leader combines an expiry target with a normal-session stall exit.|On normal days evaluate a stall using the best full-quantity bid after charges.|Reliable depth can be sparse on distant strikes.|Reject if reclassified stalls do not save net or expiry transactions change.
thr_sis|Sister index thrust|thr_d1.py sister_thrust and SisStrategy|A day-before-expiry thrust from Bank Nifty and FINNIFTY supplies the entry.|Remove the overlapping financial-stock contribution from the second confirmation and retain its residual direction.|The real lead may be in the shared component.|Reject if independent confirmation adds no net over the common-bank component alone.
thr_hw|Heavyweight thrust|thr_d1.py heavy_thrust and HwStrategy|The day-before-expiry thrust uses heavyweight constituents.|Compute thrust with the largest contributing issuer removed as a diagnostic. On a single-name spike wait for a new participant before buying.|A legitimate concentrated index move may be missed.|Reject if the removed issuer explains no excess failures or missed single-name profits exceed savings.
fade20|Short fade|fade.py Fade20 and _FadeMixin.on_second|The normal-day fade opposes a 20-minute move of 0.6 day sigmas.|Test the first flattening of the signed 20-minute move combined with a rising counter-leg bid.|An immediate snapback can outrun confirmation.|Reject if entry against still-expanding moves has no larger loss and the delayed fill loses net.
fade60|Hour fade|fade.py Fade60 and _FadeMixin.on_second|The normal-day fade opposes a 60-minute move of 0.7 day sigmas.|Distinguish a one-way hour from a two-way path by signed travel divided by total travel. In one-way moves wait for a failed extreme before fading.|A fast exhaustion reversal can start at the extreme.|Reject if one-way hours show no excess continuation damage or adjusted net drops.
fade60x|Expiry hour fade|fade.py Fade60Expiry and _FadeMixin.on_second|The 60-minute fade operates only on expiry sessions.|Rank eligible ITM contracts at the fade by their break-even return to the prior hour midpoint after theta and transaction costs.|The hour midpoint may be unreachable.|Reject if expiry touch-to-touch drag and matched paid net both fail to improve.
fade3x|Expiry multi-fade|fade3x.py Strategy._f3_edge|The expiry variant combines two horizon fades and an opening range fade.|For coincident triggers keep a single episode ID and choose the strike with the lower fee-adjusted cost to the relevant reclaim level.|A short reversal can be overshadowed by the longer thesis.|Reject if overlapping fades are too scarce to test or chosen fills underperform the original ordering.
orbfade|Opening range fade|orbfade.py _OrbFadeMixin.on_second|The non-expiry book fades the first eligible excursion outside its initial range.|Test entry only on the first re-entry into the range by a fresh forward quote after that excursion.|A continuation can postpone the fade indefinitely.|Reject if avoided continuation losses fail to cover missed snapbacks.
sq_expand|Box expansion|sq_expand.py Strategy._signal|The book follows a break of a compressed box in the direction of the day.|Recompute the box with the breakout observation excluded. Price an alternative first executable retest when the break is entirely a spread jump.|True expansion can occur on that first wide quote.|Reject if spread-jump cases do not have higher initial adverse marks or the retest reduces net.
rev_fbreak|Failed extreme|rev_fbreak.py Strategy._tick and on_second|The normal-day book buys a reversal following a failed session extreme.|Require a fixed-strike counter-leg bid rise while the original premium retreats through its prior bid before buying the reclaim.|A real reversal may begin with both premiums rising.|Reject if failed reclaims repeat as often after the two-leg check or the extra spread exceeds the saving.
ch_break|Channel and rent|ch_break.py _a_on and on_second|A fresh forward must set a ten-minute extreme with adequate estimated gamma rent.|Recalculate rent using only pre-break variance to distinguish an old compression from a single outlying print.|New volatility can invalidate the pre-break estimate.|Reject if removing single-print confirmations cuts net on first breaks.
adv_expand|Expansion score|adv_expand.py Strategy._signal|The additive score uses compression, forward break, Bank Nifty and weighted stocks. The configured score line is 70.|Before adding constituent support, remove the weighted contribution already explained by the bank basket and rescale the remaining available weight.|Concentrated sector breakouts can be understated.|Reject if the residual reading does not reduce false expansions on bank-led signals or loses net on other sectors.
mem_brk|Prior premium memory|mem_brk.py Strategy.on_second|An early option recovery through a prior fall top needs volume confirmation.|Compare normalized cumulative volume with this contract's own earlier-session opening pace and require the bid to reclaim the fall top as well.|Low historical coverage can bias the comparison.|Reject if reclaimed trades fail to beat original net or the apparent lift vanishes when sessions missing prior levels are excluded.
itm_vw|Expiry VWAP|itm_vw.py _ItmMixin.on_second|ITM calls, puts and the future are compared with their own VWAP on expiry days.|At a change of selected strike, evaluate both the old and new ITM contracts before treating a changed VWAP side as a true reversal.|The old strike may no longer trade actively.|Reject if strike rolls explain no extra reversals or the dual observation loses net.
noise_brk|Noise breakout|noise_brk.py _NoiseMixin.on_second|A non-expiry forward crossing of the prior-session minute profile can fire on a change of side.|Compare the average absolute move profile with a median profile from the same earlier dates. Keep the original decision when evidence is sparse.|A robust center can ignore a persistent new volatility state.|Reject if incremental breakouts lose money or disappear when the largest historical day is omitted.
ec_noise_brk|Breakout early cut|noise_brk_ec.py _EarlyCutMixin.on_second|The ordinary noise exits have priority. A 7% bid loss inside 180 seconds can then cut the position.|Separate a widened bid spread from an actual return inside the noise band before an early cut. Keep native hard risk exits.|A decaying option can lose while the forward holds its breakout.|Reject if losses added by delaying the early cut exceed the profits preserved.
summit_turn|Pressure signal source|summit_turn.py Strategy.confirmed and on_second|A failed range break needs opposite option moves and futures confirmation. A held source position suppresses further arming.|Test an independent observation stream of confirmed turns while the source is occupied. Keep the single paid position rule and deduplicate a previously used level.|Repeated turns can trigger excess pressure exits in the consuming account.|Reject if newly observed turns fail to improve the managed account's net or increase winner-to-loser flips.
""")

_ACCOUNTS = _table("""
conductor|Current pair|PairConductor._check and Conductor._step|The pair gives apex_edge priority over spot_orb45 on a tie and otherwise takes the first eligible signal. The source owns the exit.|If the selected same-step signal lapses unfilled, retain the rival only until its original validity expires and require a new independently executable offer.|Late substitutions can chase a move after the first choice lapses.|Reject if there are no valid substitute fills or if the entire replacement sequence loses net including later displaced trades.
conductor_sl|Same-side history|AdaptiveConductor._read_tape and admit|The side lock reads up to 12 C20 outcomes per side. From three observations onward it compares nonpositive gross trades with positive ones.|Collapse copies of the same source episode into one directional observation before applying the existing vote.|Deduplication may leave sparse independent evidence.|Reject if changes in the vote do not reduce false refusals after grouping by source episode.
conductor_wp60|Alternating losses|AdaptiveConductor.admit and WHIPSAW_S|The opposite-side two-loss rule uses gross pnl_rs and a 900-second pause despite the name.|In a copy replace elapsed-time release with a fresh break beyond the two losing trades’ price range, using account net for the loss flags.|Price can remain inside the range while a profitable reversal develops.|Reject if the new release has lower net or loses more recovery trades than the original.
conductor_d1|Pre-expiry additions|EXTRA_POOL and shadow_members|The pre-expiry account can append thr_sis and thr_hw to the pool.|When both thrusts coincide, compare heavyweight breadth excluding shared financial exposure and select the cheaper eligible full-size offer on independent confirmation.|Requiring independence can discard a genuine sector lead.|Reject if these collisions do not occur or if the new selection loses on the same collision dates.
conductor_fd|Pool with fades|EXTRA_POOL and shadow_members|The pool can append 20-minute, 60-minute and opening-range fades.|When multiple fades compete, compare the net payout to the nearest actual reclaim level and rank only fresh quotes.|The farther target may offer the better reversal.|Reject if selected fades earn less than the original priority after including takeover costs.
conductor_fo|Fade-only account|ONLY_POOL and shadow_members|The restricted pool consists of fade20 and fade60. It does not contain orbfade.|Prefer the shorter fade on a local spike and the hour fade on deceleration of the full hour. Define a local spike as the last 20 minutes accounting for over half the signed hour move.|The two horizons often share the same underlying shock.|Reject if no divergent horizon decisions exist or matched net falls on conflicts.
conductor_xs|Expiry switch|xswitch_mode and AdaptiveConductor.admit|On expiry sessions prior expiry outcomes can select the pool or fade3x.|Compare the six prior expiry differences with a leave-largest-out vote. Retain the current choice if the evidence is insufficient.|A real regime change may first appear on an extreme day.|Reject if switches still depend on a single prior expiry or lose on later expiry dates.
conductor_rt|Rent-first routing|FIRST_BOOK and shadow_members|The account prioritizes c20_9t when it is present in the pool.|On ties alone choose the rent-trail owner when the current rent estimate exceeds the signed forward progress. Otherwise retain the baseline leader.|A near-term stall may precede a large run.|Reject if same-trigger exits lose net or the proposal claims changes on dates without that member.
conductor_v1|Historical pool|shadow_members and V1_DAY|This reference resolves the eligible pool as of 16 November.|Keep the fixed pool as control. Test a twin that deduplicates same-contract entries before assigning the owner by prior independent exits.|Most apparent diversity may vanish after grouping.|Reject if no owner changes occur or the new ownership lowers net on common entry IDs.
conductor_candidate|Candidate pool|shadow_members and active_entries|The candidate constructs the proposed pool with activation decisions cleared and a fixed as-of input.|Attribute candidate differences to one changed membership row at a time, retaining the original order of all unchanged members.|A membership change can alter later slot availability.|Reject each row that loses net after displacement or has no independent trigger.
conductor_m|Main tier only|shadow_members and tier_of|Only first-tier members survive the pool selection.|When a main-tier owner lapses, retest another still-valid first-tier signal at the next fresh quote without opening a second position.|Delayed orders can worsen the fill.|Reject if recovered opportunities do not pay the additional spread or duplicate a filled order.
conductor_g1|Room to a level|GUARDS and AdaptiveConductor.admit|Main-family entries add R-023 for room to the nearest level.|Convert measured room to estimated premium payoff after order cost at the actual strike before applying the level test.|Large volatility changes can invalidate a directional approximation.|Reject if level-near entries reclassified as affordable fail to earn positive net.
conductor_g2|Room to an extreme|GUARDS and AdaptiveConductor.admit|The main tier adds R-024 using room to the session extreme.|Tag previously rejected extremes separately from first visits. Admit a new break only on expanding fixed-strike bid support where a repeated rejection formerly blocked it.|The same level can fail again.|Reject if repeated visits with improved bid support have no higher paid payoff than first visits.
conductor_g3|Volatility and puts|GUARDS and AdaptiveConductor.admit|The main tier adds R-025 for put purchases after a VIX fall.|Compare broad VIX direction with the same-expiry put skew at a fixed delta. Test a put exception only on a fresh, rising local skew.|Rising skew can make protection expensive.|Reject if the local-skew exception loses net or depends on changing the sampled strike.
conductor_g4|Premium quietness|GUARDS and AdaptiveConductor.admit|The main tier adds the R-026 premium quietness rule.|Distinguish a stationary bid with fresh two-sided depth from a premium that is quiet only because its quote is old.|True compression can include few trades.|Reject if removing stale quietness does not reduce immediate spread losses.
conductor_f1|Retest filler|SHADOW_FILLERS and shadow_members|R-028 can add spot_dc12_t12 as a secondary source when absent from the pool.|Reserve the retest only while the forward is still on the broken side when the next offer arrives.|The band can briefly recross before the move.|Reject if incremental retests fail to pay their entry and handover costs.
conductor_f2|Opening fade filler|SHADOW_FILLERS and shadow_members|R-029 can add orbfade under the existing idle requirement.|Replace elapsed idleness in a copy with an actual failed first range excursion and an opposite premium reclaim.|A fresh first-tier signal can be displaced.|Reject if the added fades lose more from displacement than they make on their own.
conductor_f3|VWAP retest filler|SHADOW_FILLERS and shadow_members|R-022 can add t28_fill on the eligible VWAP side.|Compare the direction of the VWAP slope with the side at the retest and require an aligned change only for recrossings.|Flat VWAP can accompany a legitimate emergence.|Reject if repeated recrosses retain the same loss rate or the revised account loses net.
conductor_f4|Range fade filler|SHADOW_FILLERS and shadow_members|R-030 can add n02_ctl_mr while range mode is on.|Exit a fade on confirmed acceptance outside the range using a fresh midpoint and deteriorating counter-leg bid.|A temporary sweep can look like a real break.|Reject if damage on true breaks is smaller than recovered profit abandoned on false breaks.
conductor_f5|Tail forecast filler|SHADOW_FILLERS and shadow_members|The extra p02_top1 source has no additional row rule.|Require the forecast’s incremental gain to cover the cost of a forced handover using the recent actual bid depth.|Rare tail events have noisy estimates.|Reject if the forecast adds no net after pricing displaced main-tier orders.
conductor_f6|Relaxation filler|SHADOW_FILLERS and shadow_members|R-031 can append n02_relax under its existing clock restriction.|In a copy replace that restriction with decay in the signed displacement estimate and a current executable counter-leg bid.|A renewed impact burst can strand the fade.|Reject if newly eligible decay events add no net after taking over and releasing the slot.
conductor_f7|Compression filler|SHADOW_FILLERS and shadow_members|The secondary source can add sq_expand without a new row rule.|When the box breaks in the same direction as a pending primary thesis, test a single continuous hold instead of a redundant sell and rebuy of the same strike.|Keeping a position may inherit a stale stop reference.|Reject if saved transaction costs do not exceed losses from altered management.
conductor_f8|Failed-break filler|SHADOW_FILLERS and shadow_members|The secondary source can add rev_fbreak without a new row rule.|On opposite-direction takeover require the forward to break the failed extreme again before changing ownership.|The extra evidence can forfeit a genuine reversal.|Reject if added takeover delay loses more than avoided round trips.
conductor_ts|Leader swap|LEADER_SWAP and shadow_members|The eligible leader row can be replaced with ts_c20_9y. If already selected, the pool is unchanged.|Compare the expiry target with a version that requires a full-size bid at the 60% line. Keep the normal stall branch identical.|Thin depth can defer a profitable sale.|Reject if matched expiry exits lose net or the experiment counts dates with no leader difference as successes.
conductor_alt|Alternate leader|ALT_LEADER and shadow_members|The swap exists only for leaders in the two-way st15_c20_9y and c20_9y mapping.|Record unsupported leader rows. Test a direct two-way assignment between plain and stall exits on identical normal-day entries.|The direct assignment may no longer represent the historical pool.|Reject if independent sale differences are absent or repriced stall exits worsen net.
conductor_nd|Normal duo|normal_duo_block and shadow_members|The t28_fwd and t28_fill account first becomes eligible on 21 November and requires a later contract expiry.|On concurrent signals prefer the retest only when spot confirms the basis-adjusted parity break. Retain the forward priority on missing data.|Synchronizing quotes can delay a strong lead.|Reject if post-activation normal-day ties do not improve net. Exclude pre-activation silence from opportunity counts.
conductor_rg|Dated routing|regime_admit and shadow_members|Pool membership changes by date. Early normal and expiry routes differ, then later versions converge on common members.|Freeze the same explicit membership for each comparison period before testing expiry-sensitive routing against that fixed pool.|A later pool can leak retrospective selection into early dates.|Reject a routing claim if it disappears after equalizing membership within each historical version.
conductor_av|Leader AVWAP|AdaptiveConductor.admit and apex/engine/avwap.py refusal|A five-day anchored VWAP check is applied only to the designated leader after regime admission.|At the same gap to the anchor, distinguish an approach from a rejection using the last two completed forward bars and the observed bid response.|A fast reclaim may be late by the next bar.|Reject if signed approaches and rejections are indistinguishable after spread matching or if nonleader decisions change directly.
conductor_cy|Plain leader|REGIME_SHADOW and shadow_kw|The plain c20_9y can take the leader row in the regime account.|On identical plain and Leader triggers, choose the exit owner at entry from recent bid progress versus the expected stall band. Never use a later outcome.|Identical entry logic can diverge after the first sale.|Reject if the assignment loses net versus both fixed owners after all later entries.
conductor_p1|Forecast main tier|REGIME_SHADOW and regime_admit|The p02_top1 source can be added to the main family under its dated route.|Test the forecast solely as a tie-breaker on same-side conflicts.|A stand-alone forecast winner can be lost.|Reject if fewer conflicts fail to compensate for the net of discarded stand-alone entries.
conductor_fl|Losing-position flip|flip_ok and Conductor._takeover|A losing nonleader position can switch to an opposite Leader signal after its source fill.|Evaluate the held loss on full liquidation and compare it with the funded entry cost of the new contract before changing sides.|Requiring both depth observations can make the switch late.|Reject if net of the paired sale and purchase trails the unchanged hold at matched trigger times.
conductor_c9s|Stale-impulse leader|REGIME_SHADOW and shadow_kw|The regime account substitutes c20_9s for the usual leader.|When a stale pullback is declined, test the next fresh new extreme as a distinct signal with a new impulse anchor.|An extreme can be the final thrust of a trend.|Reject if this recovery loses net or the underlying stale-arm classification is unchanged.
conductor_cxe|Expiry-sensitive leader|shadow_members and shadow_kw|The normal route substitutes c20_9s while retaining the original leader on expiry days.|Compare the lead swap specifically in sessions with a contract rolling to the next weekly expiry. Freeze the expiry identity at trigger time.|An apparent improvement can come from relabeling one expiry.|Reject if any benefit disappears on excluding roll dates or any expiry-only priority changes.
conductor_four|Historical regime reference|REGIME_SHADOW and regime_admit|The four-book reference follows its dated regime route without the extra Summit decisions.|Check for a usable index level at the pending signal, then test the paid account net sign for the repeated-level rule. Keep the source entries intact.|Friction-only losses can overstate directional failure.|Reject if gross-to-net disagreements are absent or the reclassified repeated-level trades worsen net.
conductor_alpha|Alpha admission|AdaptiveConductor._summit_admit and apex/engine/summit.py ALPHA_RULES|Alpha has the six original rules including iv_line and lacks the Summit late sale.|Test the IV line against the same fixed-strike surface relative to prior intraday volatility.|Sparse early observations can make an extreme look ordinary.|Reject if the changed volatility decisions lose net after downstream slot effects.
conductor_s17|Earlier Summit|AdaptiveConductor._summit_admit and apex/engine/summit.py rules_for|S17 retains the earlier Summit rule set and late sale without the subsequent breakout rest addition.|Compare repeat failed noise breaks with new extremes before considering any re-entry decision. Use the failed band as the reference in a separate copy.|A valid second breakout can begin near the failed level.|Reject if same-level retries are no worse than new extremes or the re-entry distinction loses net.
conductor_pf|Pair profit floor|PairConductor._own_exit|The position can arm on a 10% observed peak. A full-size visible bid at the 3% line or lower can then trigger sale.|Use the funded entry and executable net gain for both arming and the floor, keeping the same 10% and 3% thresholds.|Some isolated peak prints will never arm the new floor.|Reject if armed-to-loss conversions fail to fall or matched runner profits decline more than total savings.
conductor_p4|Four-source rest|pair_rest and PairConductor.admit|The pair adds Leader and Breakout. The two-loss rest counts gross pnl_rs signs grouped by source.|In a copy change only the sign used by the existing loss count to the paid net_rs sign. Record which source retries differ.|A small fee-only loss can remove a later major winner.|Reject if gross and net never disagree or the missed source profit exceeds losses prevented.
conductor_pp|Opening-range premium plan|PairConductor._follow|Opening Range uses the apex_edge premium exit numbers while the other source keeps its exits.|Measure the opening-range target and stop against the funded entry and full bid instead of the source premium. Preserve emergency protection.|Wide spreads can trigger earlier stops.|Reject if matched Opening Range net falls or directly unaffected pullback exit logic changes.
conductor_pl|Opening-range distance|pair_late and index_move|Opening Range can be declined after a directional move of at least 0.5% from the index open.|Scale the measured move by the completed opening range to separate a meaningful extension from an ordinary move on a volatile day.|A very wide initial range can authorize an exhausted chase.|Reject if reclassified breaks fail to improve net across both narrow and wide opening ranges.
trial_summit|Summit reference|AdaptiveConductor._summit_admit and apex/engine/summit.py take_now|Summit combines entry refusals with a late sale on trades entered from 14h00. After five minutes the full-size visible bid must reach 3% above entry.|Test the same 3% late-sale line using the funded purchase and round-trip fees for the entire quantity. Preserve the existing trigger schedule.|A small realizable gain may disappear before reaching the adjusted target.|Reject if matched late-sale net declines or the revised policy changes earlier purchases before a slot changes.
trial_plan_pressure|Plan and pressure|ManagedSummit._own_exit and plan_for|Genuine pullbacks use a plan selected by expiry. An opposing turn requires a bid below the entry ask and at least two adverse peer votes to arm pressure. The sale needs visible size on a later quote.|For the pressure loss check replace the top bid versus entry ask comparison with the full liquidatable net against funded cost. Keep peer voting and sale delay fixed.|More trades may look marginally negative once fees are included.|Reject if revised pressure sales convert more winners to losers or reduce total net.
trial_entry|Advanced entry|ManagedSummit._check and apex/engine/summit_entry.py decision|At least two adverse peer votes, weak completed three-minute paths and reversal or absorption can veto a purchase unless the runner safeguard holds.|Separate peer votes sharing financial stocks. Estimate a residual basket vote after removing the overlapping component and keep all original numerical requirements.|Lower effective coverage can make the model fall back more often.|Reject if incremental decisions lose net or the share of missing-evidence fallbacks rises without a paid benefit.
conductor_y23|Entry plus managed exits|ManagedSummit._check and _own_exit|The Y23 factory enables entry, plan and pressure together under the Summit policy label.|Carry each admitted entry's actual break-even move into its pressure evaluation. Require the opposing turn to invalidate that measured move before an extra discretionary exit.|A deteriorating position can remain open longer.|Reject if the interaction costs more than either entry-only or plan-and-pressure on common triggers after slot effects.
""")

_GUARD = {
    "R-002": "On non-expiry trend patterns the guard needs a full hour of aligned direction with ER60 at least 0.35.",
    "R-003": "On impulse patterns the guard requires directional breadth of at least 60%.",
    "R-004": "The council normal pattern on a non-expiry day is blocked from noon.",
    "R-005": "The ORB long-hold guard refuses entries from 14h30.",
}


# Compare the filtered book against both its ungated parent and its unchanged twin.
# A guard can be present but inapplicable for a given pattern or session.
_RULE_TESTS = {
    "spot_dc12_t12_r002": (
        "Measure trend efficiency independently at the original break and at the retest. Use the first reading while spot still defends the tested edge.",
        "A reversal between the two timestamps can invalidate the original direction.",
        "Reject if the two decisions rarely disagree or recovered retests lose net."
    ),
    "spot_pb45_r002": (
        "Freeze ER60 at the last confirmed impulse extreme and carry it to its first retracement. Attribute any later decline to retracement depth.",
        "An old extreme can describe a trend that has ended.",
        "Reject if new entries cluster in failed deep pullbacks and reduce net."
    ),
    "spot_orb45_r002": (
        "Calculate a second efficiency on the path since the opening range was set. Test the breakout path as an alternative when a choppy opening depresses ER60.",
        "A short path can make an isolated print look efficient.",
        "Reject if additions revert into the range before paying their spread more often than current ORB entries."
    ),
    "m1.5_s0.4_r002": (
        "Remove the current 15-second impulse from the hour used to diagnose trend. Test the same ER and alignment conditions on the preceding complete hour.",
        "An actual new trend may have begun on the impulse.",
        "Reject if switches caused by the final impulse have no excess losses or excluding it misses more runner net than is saved."
    ),
    "gap3_s0.4_r002": (
        "Test the lagged basket direction at the observed lead against the hour direction of futures. On disagreement use the direction of a fresh, sector-diverse basket.",
        "The lead can represent a stale future.",
        "Reject if switches fail to predict catch-up by futures within the original holding period or lose net."
    ),
    "fade_switch_r002": (
        "For FOLLOW entries evaluate hourly direction just before the switch signal formed. Leave FADE decisions untouched.",
        "The switch may be the first valid observation of a reversal.",
        "Reject if any FADE trigger changes before the first divergent FOLLOW or changed FOLLOW trades lose net."
    ),
    "c20_9x_r002": (
        "Rebuild the same hour's direction and efficiency on the council's parity forward using synchronized strikes. Test it against the weather reading for COUNCIL-NORM.",
        "Option spreads can distort parity.",
        "Reject if apparent disagreements vanish at executable parity bounds or the variant changes expiry triggers."
    ),
    "spot_dc12_t12_first_r003": (
        "Test breadth using only independent refreshed constituent observations across the initial spot break. Keep the 60% line on the full basket.",
        "A concentrated leader can break out before the basket updates.",
        "Reject if removing repeated observations fails to reduce failed first breaks or loses paid runner net."
    ),
    "spot_orb45_r003": (
        "Calculate constituent participation from each stock's own opening range break. Test that aligned weight at the index break with the same breadth line.",
        "A single large sector can drive the index without broad stock breakouts.",
        "Reject if own-range participation fails to separate ORB failures from successes at matched opening widths."
    ),
    "m1.5_s0.4_r003": (
        "Remove stocks already contributing to the synchrony vote from a second confirmation calculation and measure breadth among the remaining observed names.",
        "The remaining basket may be small or sector-skewed.",
        "Reject if independent breadth adds no separation of losing entries at fixed synchrony levels or reduces net."
    ),
    "gap3_s0.4_r003": (
        "Identify the largest contributor to the gap and test breadth with that name removed and remaining weights renormalized.",
        "A genuine heavyweight lead can be lost.",
        "Reject if single-name gaps do as well as diversified gaps after fees or recovered winners fail to cover missed leaders."
    ),
    "c20_9x_r004": (
        "Replace the noon restriction with measured net travel to the next council level after observed spread and expected time decay. Test positive remaining room.",
        "A level can move or be crossed too slowly.",
        "Reject if resumed afternoon entries lose net or the estimate systematically exceeds executable peak gain."
    ),
    "spot_orb45_r005": (
        "Replace the fixed cutoff with a race between time to the booking level at the completed breakout speed and time to the existing flatten instruction.",
        "Extrapolating the first move can overstate its speed.",
        "Reject if revived trades run out of time before covering costs or reduce net versus the same-day parent."
    ),
}


# One distinct test on each synchrony and impulse combination.
_GRID_TESTS = {
    (1.5, 0.4): (
        "Measure the largest stock's share of synchrony. If removing it breaks the original line, wait for an independent stock to confirm within the same episode.",
        "One heavyweight can genuinely lead.",
        "Reject if single-name impulses show no excess failed moves or runner net sacrificed exceeds losses avoided."
    ),
    (1.5, 0.5): (
        "For a marginal impulse test the same synchronization calculation on quotes refreshed since onset, retaining the original total basket weight as denominator.",
        "Slowly updating constituents may still be informative.",
        "Reject if stale votes are rare or revised votes fail to reduce first-minute adverse marks."
    ),
    (1.5, 0.6): (
        "At broad early confirmation compare the current ask with the onset bid plus the delta-implied move. For overpayment wait for an offer back inside that bound.",
        "Convexity can make a fair option look expensive.",
        "Reject if saved premium on filled orders fails to cover net missed on unfilled orders."
    ),
    (2.0, 0.4): (
        "Estimate the futures move already explained by the largest aligned sector. For isolated sector impulses test a same-episode retest at the last defended futures bid or ask.",
        "Sector shocks can drive sustained index moves.",
        "Reject if sector-only moves do not reverse more often or retests lose net on common episodes."
    ),
    (2.0, 0.5): (
        "Test the same z line on a futures midpoint return with volatility measured on prior completed midpoint observations. Keep the raw move floor.",
        "Wide or stale quotes can contaminate the midpoint.",
        "Reject if the direction of disputed prints does not predict reversals inside the next 15 seconds or net falls."
    ),
    (2.0, 0.6): (
        "Record the first broad synchrony crossing and reset the premium reference only on an independent new high in breadth. Test entry on renewed breadth with a lower paid ask.",
        "A clean move may offer no second chance.",
        "Reject if the later full-size ask saves less than the additional missed-winner net."
    ),
    (2.5, 0.4): (
        "Separate genuine futures leadership from a temporarily stale cash basket by clock-aligning both observations at the last common update before the episode.",
        "A common clock can delay evidence.",
        "Reject if clock alignment fails to reduce reversals at the next basket update or loses net."
    ),
    (2.5, 0.5): (
        "Compare fixed-strike volatility at onset and at the strong impulse. Test incremental option cost paid above the signed delta and gamma move as an alternative to nearest-strike IV rise.",
        "IV repricing can persist beyond the impulse.",
        "Reject if excess cost fails to predict subsequent option underperformance at matched futures returns."
    ),
    (2.5, 0.6): (
        "On broad extreme moves arm the existing trail from an executable premium advance sufficient to fund the original stop distance. Preserve the hard stop.",
        "The trail can surrender a larger continuation.",
        "Reject if peak-to-close giveback fails to shrink or realized net on original 20% runners falls."
    ),
}


def _grid(name, p):
    z, sync, late, stop = (p[k] for k in ("m_star", "s_star", "L_star", "d_star"))
    mechanic = (f"Episode z of at least {z:g} and synchrony of at least {sync:g} are required. "
                f"The 15-second move floor is 15 points when known. The onset distance cap is {late:g} sigma "
                f"and the futures stop distance is {stop:g} points.")
    code = PAPER + " evaluate_entry and _sync and check_exit"
    if name.startswith("gap"):
        gap = p["gap_star"]
        if name != f"gap{gap:g}_s{sync:.1f}" or gap not in (3, 5):
            raise ValueError(name)
        mechanic += f" The basket must lead futures by at least {gap:g} signed points."
        if gap == 3:
            return _item(
                "Basket lead", code, mechanic,
                "At the first gap contraction separate futures catch-up from a cash basket retreat. Test entry on futures-led contraction while the original gap and impulse lines still hold.",
                "A small gap can close before the option can be bought.",
                "Reject if the paid catch-up move fails to cover the additional wait or the lost runners."
            )
        return _item(
            "Large basket lead", code, mechanic,
            "At a large gap reconstruct the basket and futures from their last common timestamp. Test resetting the lead anchor only when both sides update.",
            "A stale common timestamp can erase genuine fast leadership.",
            "Reject if clock skew accounts for no failed large gaps or if delayed buying loses net."
        )
    if name != f"m{z:.1f}_s{sync:.1f}":
        raise ValueError(name)
    return _item("Synchronous impulse", code, mechanic, *_GRID_TESTS[z, sync])


def _one(name, p):
    if name in _RULE_TESTS:
        parent, fn = name.rsplit("_", 1)
        rule = "R-" + fn[1:]
        if p.get("rules") != [rule]:
            raise ValueError(f"Unrecognized rules on {name}")
        base = _one(parent, {k: v for k, v in p.items() if k != "rules"})
        return _item(
            base["family"] + " with " + rule,
            base["code"] + " and " + RULES + " " + fn,
            base["mechanic"] + " " + _GUARD[rule],
            *_RULE_TESTS[name],
        )
    if p.get("rules"):
        raise ValueError(f"Unmapped guard on {name}")
    if name in _ACCOUNTS:
        family, fn, mechanic, *rest = _ACCOUNTS[name]
        if not p.get("conductor"):
            raise ValueError(f"Expected a conductor account for {name}")
        code = (POLICY if fn.startswith("ManagedSummit.") else ROUTER) + " " + fn
        if p.get("shadow_policy"):
            mechanic += f" Policy tag {p['shadow_policy']}."
    elif name in _COUNCIL:
        family, fn, mechanic, *rest = _COUNCIL[name]
        code = COUNCIL + fn
        if not p.get("council"):
            raise ValueError(f"Expected a council strategy for {name}")
    elif name in _SIGNALS:
        family, fn, mechanic, *rest = _SIGNALS[name]
        code = "apex/engine/" + fn + " and " + PAPER + " evaluate_gen"
        mechanic += f" Signal key {p['gen']}."
    elif name in _PAPER or name in _T28:
        family, fn, mechanic, *rest = (_PAPER if name in _PAPER else _T28)[name]
        code = PAPER + " " + fn
    elif re.fullmatch(r"(?:m\d+\.\d+|gap\d+)_s\d+\.\d+", name):
        return _grid(name, p)
    else:
        raise ValueError(f"Unmapped Doc 205 profile {name}")
    return _item(family, code, mechanic, *rest)


def mapping(paper):
    """Map paper account names to research proposals, independent of outcomes."""
    return {name: _one(name, raw["p"]) for name, raw in paper.items()}

