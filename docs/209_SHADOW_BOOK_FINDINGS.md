# 209 · How to improve the individual shadow and live books

[Search all 171 books](../data/replay/batch/doc205/Books-207.html) · [46-date engine comparison](208_ENGINE_REPLAY_AND_DAILY_RESULTS.md) · [Selection rules](207_SHADOW_BOOK_PROTOCOL_27DEC.md) · [Every proposal, risk and test](../data/replay/batch/doc205/tables/results_shadow_choices.csv)

**The most valuable change is to distinguish the source opportunity from the account that bought it.** In isolation the 166 Spot Pullback orders lost ₹228,085.77 after repricing. Summit took 12 of its signals and earned ₹229,498.09 on them. It would be a mistake either to include every Spot Pullback trade or to discard that source on its standalone record. Selection, prior cash, competing claims on the slot and separate exits all differ.

I originally tested the five changes around the pair and left the other books as controls. That did not test modifications to every shadow strategy. This follow-up measures six independent changes for each book on the fresh engine order stream, plus a separate prior-regime experiment. It also maps each book to a specific code proposal. The new proposals have not been deployed or independently rerun through the full engine.

## What survived

The first 22 non-defect dates ended on 20 November. The remaining 23 began on 23 November. A book could nominate only one of the six rules using its earlier dates. We required a net gain, fewer losses, no increase in red days, preservation of the number of 20% winners, positive extra-cost difference and changes on at least three dates. The later period additionally had to survive removal of the strongest improvement and show gains on the stricter recordings.

- **24 books passed relatively.** Fourteen did so by avoiding a fully retraced futures thrust, six by checking for a price recovery and four by refusing an opposing trend. Those 24 have only 18 distinct sequences of later daily profit differences. Several accounts copied the same orders. Counting them as 24 independent confirmations would inflate confidence.

- **None of those 24 ended positive both over its overall sample and over the later dates.** Loss reduction alone is insufficient. Of the remaining books, 50 nominations failed on the later dates, 96 never qualified and fade60x had no priced entries.

- **A useful exploratory exception emerged after looking across all rules.** Of 1,026 book and rule combinations, 37 would have passed the relative checks without restricting each book to one nomination. Only fade20 with the weak-recovery check was also positive overall and later. The originally nominated fade20 rule was the opposing-trend check. It failed later. Choosing the other rule now uses hindsight.

## The specific changes worth distinguishing

### 1. Do not buy a fade before the counter-option recovers

The fade20 source opposes a large 20-minute move. At the trigger compare futures and the intended premium at −60 s, −30 s and now. If both worsened in the first half-minute, require futures to turn in the trade direction and the current bid to be at least the offer seen 30 seconds ago. Keep the original decision when a required reading is absent. For puts, use declining futures as favorable. This is a refusal test at the trigger. It does not pretend a lower future offer was already available.

Over 44 priced dates the original 28 closes lost ₹54,434.83. The proposed 10 closes made ₹3,602.16. Losses fell from 17 to 6 and red days fell by five. It preserved the one 20% winner but sacrificed seven other winners. The earlier modified account still lost ₹33,888.06. The later gain over baseline was ₹35,698.69 on six affected dates, with only five purchases remaining. The 24 December exit could not be priced. Test the first higher low and quote recovery in the original fade transition before treating this as a reliable improvement.

### 2. Separate a failed breakout from a pullback

For the four-source conductor_p4, a favorable futures move from −60 s to −30 s that was fully lost by the trigger identified trades worth questioning. It improved the same-order path by ₹101,612.94 over 44 priced dates. Trades fell from 301 to 277, losses from 145 to 129 and 20% winners stayed at 21. Its later net still lost ₹115,643.58. The identical test cost Summit ₹83,998.40 over its 45 dates. Apply the test to the initiating setup and preserve the competing order in the experiment so that its opportunity cost can be measured.

For Leader (ts_c20_9y), refusing entries against a directional or breakout regime improved ₹48,880.06 overall but only ₹3,369.07 later. Removing the best later date makes the difference −₹11,198.82. Reversed thrust saved ₹40,835.39 overall on eight changed dates. It preserved the 20% count but still cost three wins. Neither observation establishes that all countertrend entries should disappear.

### 3. Protect the large moves that paid for the losing trades

In the full engine the 27 October 09:28:03 22,600 call made ₹19,289.92 for the pair. The premise exit sold at 09:33:00 for a ₹7,218.08 loss. On 23 November the 09:27:25 25,850 put was cut after 21 seconds for a ₹6,847 loss. The original exit made ₹17,413.07. These are matched entries at the same exposure. Earlier exits need better evidence of invalidation than an adverse premium path alone.

The separate test waits for consecutive negative full-size liquidation marks and weakening futures, protects earlier observed profitable marks and requires a fresh executable bid. It still cost Summit ₹173,412.16 and added 12 losses. The better experiment for Plan + Pressure is to change only its loss reference to all-lot sale proceeds less entry cost and both fees. Keep the peer vote, confirmation and original source exits fixed. Reject it if the gain comes from one date or if more profitable entries become losing exits.

### 4. Measure the opportunity that an account actually bought

On the 45 comparable dates, Summit took 127 Leader orders for ₹659,837.85, 43 Pullback orders for ₹186,467.06, 35 Opening Range orders for ₹151,716.75, 12 Spot Pullbacks for ₹229,498.09 and 27 Noise Break orders for ₹7,178.53. These contributions reconcile to ₹1,234,698.28. Profit per copied order is conditional on selection, so it cannot be applied to rejected orders.

Leader bought by Summit made ₹410,641.57 in DIRECTIONAL and ₹273,736.65 in WARMING, but lost ₹72,025.82 in UNCERTAIN. In COMPRESSION it lost ₹19,992.85 across 22 entries. The earlier 31-date snapshot suggested a much worse ₹120,665.33 loss. Pair Pullback earned ₹124,972.41 on 25 COMPRESSION trades. The final numbers argue against a blanket regime ban. A warming label also indicates that the classifier is not fully established.

### 5. Fix the audit trail before assigning a cause to silence

In apex/engine/paper.py, evaluate_orb stores the direction in orb_done at the signal. On 30 November the ordinary spot_orb45 call direction was consumed without a recorded purchase. Its r002 variation had 40 such direction records, r003 had six and r005 had one. Some variants intentionally reject a later condition. This evidence proves consumption without a fill, not the profit of an imaginary second attempt. Separate signal seen, confirmation passed, pending, bought, lapsed and rejected. Test a single rearm only after a true return inside the range and a fresh break. Preserve the original one-fill-per-side condition.

There were 251 closed account records where the sign of the raw source result and the sign after execution and fees disagreed. The pair’s 29 October 10:58:29 Pullback read +₹812.50 gross but −₹779.56 net. In P4 on 18 November, the 11:33:22 Leader trade read +₹321.75 gross but −₹213.78 net. Some rules deliberately use the source outcome. To test whether this is costly, compare those specific retry decisions against an account-net loss flag and trace the replacement trade. The discrepancies alone do not prove a bug in an intentionally gross rule.

## All six independent changes

Values are changes in rupees after costs versus the same book’s repriced original path. A positive number improves the comparison. The table does not imply the ending account was profitable. Different books can have different priced dates. See the interactive view for each denominator.

| Book | Opposing trend | Reversed thrust | Premium lag | Spread | Weak recovery | Early sale |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| conductor | 36,887.23 | 3,397.72 | −24,481.04 | 0.00 | −49,821.10 | −4,089.95 |
| trial_summit | −70,516.15 | −83,998.40 | −37,038.72 | 0.00 | −314,533.19 | −173,412.16 |
| trial_plan_pressure | −92,534.92 | −82,344.23 | −37,038.72 | 0.00 | −338,380.24 | −167,969.11 |
| trial_entry | −24,969.74 | −83,998.40 | −37,038.72 | 0.00 | −230,080.05 | −170,725.75 |
| conductor_y23 | −46,988.51 | −82,344.23 | −37,038.72 | 0.00 | −253,927.10 | −165,282.70 |
| conductor_s17 | −71,964.10 | −85,984.73 | −37,038.72 | 0.00 | −319,915.53 | −171,425.82 |
| conductor_p4 | 162,048.80 | 101,612.94 | −37,145.48 | 0.00 | −61,843.02 | −79,154.94 |
| apex_edge | 41,112.82 | −6,369.51 | −20,707.46 | 0.00 | −55,551.46 | 17,056.43 |
| spot_orb45 | 0.00 | 7,019.91 | 0.00 | 0.00 | 0.00 | −25,072.32 |
| spot_pb45 | 144,493.79 | 26,557.81 | 10,026.40 | 0.00 | 140,999.17 | −983.17 |
| ts_c20_9y | 48,880.06 | 40,835.39 | −3,848.15 | 0.00 | −70,784.73 | −106,394.31 |
| noise_brk | −3,796.53 | −14,442.43 | −12,685.98 | 0.00 | 5,358.22 | 36,118.62 |
| fade20 | 27,587.67 | −6,752.30 | 0.00 | 0.00 | 58,036.99 | 2,257.65 |

An opposing trend means a DIRECTIONAL or BREAKOUT regime in the other direction at the trigger. A reversed thrust fully gives up a favorable first half-minute. Premium lag requires two favorable futures moves but no advance in either side of the premium quote. Spread refuses a spread of at least 1% of the offer. Weak recovery and early sale are described above. The full definitions are in [the policy implementation](../research/audits/doc205/shadow_policies.py).

### All 24 relative improvements

The earlier and later differences compare the nominated fixed rule against that same book. Negative loss changes mean fewer losses. Net columns report the actual sign of the modified result. Missing dates do not receive a zero.

| Book | Nominated rule | Days | Earlier Δ | Later Δ | Later losses Δ | Later net | Overall net |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| conductor_alt | Reversed thrust | 44 | 47,589.98 | 46,139.34 | -6 | −272,179.18 | 302,069.72 |
| conductor_f2 | Reversed thrust | 44 | 47,589.98 | 46,139.34 | -6 | −272,179.18 | 302,069.72 |
| conductor_f6 | Reversed thrust | 44 | 53,815.17 | 53,072.27 | -8 | −280,594.66 | 299,847.11 |
| conductor_f8 | Reversed thrust | 44 | 49,795.67 | 40,132.62 | -5 | −229,232.25 | 340,514.83 |
| conductor_fd | Reversed thrust | 43 | 69,348.46 | 46,085.77 | -7 | −269,865.17 | 231,591.47 |
| conductor_fo | Weak recovery | 43 | 58,281.06 | 56,527.05 | -8 | 56,873.14 | −22,623.49 |
| conductor_four | Opposing trend | 44 | 85,728.60 | 23,514.20 | -16 | −137,566.83 | 400,668.30 |
| conductor_g3 | Reversed thrust | 44 | 11,819.17 | 15,070.22 | -4 | −191,793.94 | 489,483.18 |
| conductor_m | Reversed thrust | 44 | 47,589.98 | 46,139.34 | -6 | −272,179.18 | 302,069.72 |
| conductor_p4 | Reversed thrust | 44 | 55,583.77 | 46,029.17 | -6 | −115,643.58 | 485,518.76 |
| conductor_rg | Opposing trend | 44 | 85,728.60 | 23,514.20 | -16 | −137,566.83 | 400,668.30 |
| conductor_rt | Reversed thrust | 44 | 47,589.98 | 46,139.34 | -6 | −272,179.18 | 302,069.72 |
| conductor_sl | Opposing trend | 44 | 84,621.56 | 53,154.45 | -18 | −236,347.29 | 311,714.96 |
| conductor_ts | Reversed thrust | 44 | 47,589.98 | 46,139.34 | -6 | −272,179.18 | 302,069.72 |
| conductor_wp60 | Reversed thrust | 44 | 45,949.40 | 45,025.99 | -6 | −271,655.18 | 329,974.72 |
| conductor_xs | Reversed thrust | 44 | 47,589.98 | 46,139.34 | -6 | −272,179.18 | 181,489.68 |
| fade60 | Weak recovery | 44 | 45,531.64 | 27,621.94 | -6 | 21,865.05 | −31,156.67 |
| n01_absorb | Reversed thrust | 45 | 16,099.94 | 19,976.70 | -6 | −40,521.56 | −84,897.75 |
| n01_ctl_flow | Opposing trend | 44 | 20,040.92 | 21,748.90 | -7 | −210,106.61 | −442,916.61 |
| n06_ctl_breadth | Weak recovery | 43 | 49,280.63 | 18,227.63 | -31 | −858,056.02 | −1,656,443.65 |
| p02_clock | Weak recovery | 44 | 4,353.32 | 29,345.47 | -92 | −360,463.83 | −596,368.63 |
| p05_adaptive | Weak recovery | 44 | 25,738.95 | 64,787.90 | -103 | −329,041.57 | −563,651.43 |
| spot_dc12_t12_1130 | Weak recovery | 44 | 22,127.70 | 54,452.37 | -29 | −279,383.57 | −421,064.24 |
| spot_dc12_t12_first | Reversed thrust | 44 | 19,837.96 | 50,701.32 | -22 | −296,929.43 | −139,076.89 |

## Does a book learn which regimes to avoid?

The seventh test asks whether repeated losses in the same source and trigger regime justify requiring extra confirmation. It uses only earlier daily observations from an unchanged reference. A single large loser cannot trigger it. The exact conditions were set after seeing interim results. It was not eligible for the six-rule selection.

| Account | Priced dates | Net change | Losses Δ | Red days Δ | Later change | Stricter change |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| conductor | 45 | 7,987.29 | -3 | 0 | 0.00 | 8,978.36 |
| trial_summit | 45 | −19,903.57 | -1 | 0 | −19,299.28 | −11,442.24 |
| trial_plan_pressure | 45 | −20,740.44 | -1 | 0 | −20,136.15 | −12,279.11 |
| trial_entry | 45 | −19,903.57 | -1 | 0 | −19,299.28 | −11,442.24 |
| conductor_y23 | 45 | −20,740.44 | -1 | 0 | −20,136.15 | −12,279.11 |
| conductor_s17 | 45 | −20,965.11 | -1 | 0 | −19,299.28 | −11,442.24 |
| conductor_p4 | 44 | 17,621.88 | -3 | -1 | 0.00 | −794.15 |
| apex_edge | 45 | 3,409.62 | -3 | -1 | 0.00 | 4,217.01 |
| spot_orb45 | 45 | 0.00 | 0 | 0 | 0.00 | 0.00 |
| spot_pb45 | 45 | −32,573.68 | -1 | 1 | 0.00 | −192.16 |
| ts_c20_9y | 45 | 0.00 | 0 | 0 | 0.00 | 0.00 |
| noise_brk | 44 | 0.00 | 0 | 0 | 0.00 | 0.00 |
| fade20 | 44 | 0.00 | 0 | 0 | 0.00 | 0.00 |
| conductor_pp | 43 | 19,599.70 | -3 | -1 | 354.19 | 20,759.23 |
| spot_orb45_r003 | 45 | 10,351.79 | -1 | -1 | 10,351.79 | 10,351.79 |

This check added ₹7,987.29 for the pair with no later gain. It cost Summit ₹19,903.57. The PP account gained ₹19,599.70, but its gain disappears without the best affected day. The ₹10,351.79 gain for spot_orb45_r003 was entirely one skipped 10 December RANGE trade. None of those outcomes supports turning this into a universal rule.

## What exactly was measured

All 7,866 native book-days were inspected, containing 74,203 closes. All 414 control account-days reconciled, with zero unmatched copied source entries. The 127 signal books keep a gross record, whereas the 44 account books model execution and fees. They must not be ranked by mixing the two. Five native account-days had an unpriced fill. The separate fixed-order pricing test retained 7,749 book-days including the defective date for diagnostics. It excluded 117 book-days, comprising 97 unpriced or unresolved sales, 12 missing or stale exits, three missing or stale buys and the five unpriced native fills. See the exact exclusion ledger below.

For every retained path, the handling of signals and original exits stays fixed unless a tested rule declines a trade or sells earlier. Quantity and subsequent cash are recalculated, using a ₹100,000 reset per date, maximum affordable whole lots, fresh five-level quotes when available, best-quote fallback and dated charges. There are 46,494 comparisons across six rules before removing 19 October. The regime-history test has 7,617 book-days. Each book is a separate hypothetical account. Never sum these profits or counts as if they were one portfolio.

The independent baseline matched 16,515 of 16,555 native account closes on quantity, prices and net. Of the 40 differences, 38 were sale prices and two were quantities after a changed cash path. Four additional orders used different basis labels but matched in money. The pair and Summit each differed by −₹12.97 over matched dates. On 27 November the engine used ₹198.95 at the bid for a 520-unit order. The reconstructed depth averaged ₹198.925. Rebuilding displayed depth does not recreate every internal guard or snapshot. The engine ledger is authoritative for the main comparison. The additional tests always measure their own internally consistent baseline.

### Evidence for reviewers

[Native totals](../data/replay/batch/doc205/tables/results_native_summary.csv) · [Recorded regimes](../data/replay/batch/doc205/tables/results_native_regime.csv) · [Which source was actually bought](../data/replay/batch/doc205/tables/results_native_adoptions.csv) · [Repriced days](../data/replay/batch/doc205/tables/results_shadow_coverage.csv) · [Every rule](../data/replay/batch/doc205/tables/results_shadow_comparison.csv) · [All 171 decisions and proposed changes](../data/replay/batch/doc205/tables/results_shadow_choices.csv) · [Every changed order](../data/replay/batch/doc205/tables/results_shadow_orders.csv) · [Repriced regimes](../data/replay/batch/doc205/tables/results_shadow_regimes.csv) · [All exclusions](../data/replay/batch/doc205/tables/results_shadow_exclusions.csv) · [Price differences](../data/replay/batch/doc205/tables/results_shadow_differences.csv) · [Historical decisions](../data/replay/batch/doc205/tables/results_context_checks.csv) · [ORB attempts](../data/replay/batch/doc205/tables/results_context_orb.csv) · [Gross versus net](../data/replay/batch/doc205/tables/results_context_loss_sign.csv)

## Code-level handover for every book

These are proposals for full-engine testing. Their outcome is unknown unless separately identified in the measured tables. No capital, time-window, live deployment or routing change has been applied.

### RAW · Raw reference

Signal book · failed later checks · apex/engine/council/c20_9x.py LiveStrategy.on_second

The raw control uses the c20_9x class in this profile. It records its own paper results and duplicates the underlying strategy.

**Proposed test**  
Keep the control fixed. Pair its trigger timestamps and strike keys with c20_9x before crediting the family with multiple independent signals.

**Risk and rejection condition**  
Counting cloned triggers can exaggerate agreement. Reject an independence claim whenever trigger, strike and occurrence match. Investigate any divergent eligibility before comparing exits.

### adv_expand · Expansion score

Signal book · failed later checks · apex/engine/council/adv_expand.py Strategy._signal

The additive score uses compression, forward break, Bank Nifty and weighted stocks. The configured score line is 70.

**Proposed test**  
Before adding constituent support, remove the weighted contribution already explained by the bank basket and rescale the remaining available weight.

**Risk and rejection condition**  
Concentrated sector breakouts can be understated. Reject if the residual reading does not reduce false expansions on bank-led signals or loses net on other sectors.

### apex_edge · Buyer edge

Signal book · no candidate qualified · apex/engine/paper.py buyer_edge_gate and _premium_book_exit

Dual entries require half gamma times 30-minute realized variance per minute divided by absolute theta per minute to reach 0.5. The bracket is +20% and −10% with an 1800-second maximum.

**Proposed test**  
Retain the ratio and hard stop. Compare the two nearest eligible strikes using delta, gamma, theta and full order costs over the distance back to the trigger extreme. Select the higher net payoff only on fresh depth.

**Risk and rejection condition**  
A volatility collapse can erase the modeled advantage. Reject if paired realized net at the original source exit times fails to rise before any account-level effects.

### c20_8x · Forward buyer

Signal book · no candidate qualified · apex/engine/council/c20_8x.py Strategy._inner and _pullback

The round-eight book uses forward geometry and separate expiry and non-expiry behavior.

**Proposed test**  
When a normal pullback is disarmed by geometry, rearm only after a new signed extreme with fresh option bids.

**Risk and rejection condition**  
A higher extreme may cost more premium. Reject if additional rearmed entries have nonpositive net or increase repeat losses on the same swing.

### c20_9e · Expiry point floor

Signal book · failed later checks · apex/engine/council/c20_9e.py _XTMixin._floor

The expiry floor can arm after five premium points and allow a six-point giveback.

**Proposed test**  
Express the giveback in spread-adjusted premium units and never loosen an earned floor.

**Risk and rejection condition**  
Thin strikes can produce erratic floor changes. Reject if low-premium trades still go from an armed gain to a realized net loss as often.

### c20_9h · Expiry half-gain floor

Signal book · failed later checks · apex/engine/council/c20_9h.py _HLMixin._floor

The expiry overlay locks half the peak gain after its percentage arm.

**Proposed test**  
Calculate the peak from the full liquidatable quantity at each fresh update before setting the half-gain floor.

**Risk and rejection condition**  
The full-depth peak can be materially lower. Reject if realized retained gain after charges falls relative to the unchanged floor.

### c20_9s · Impulse age

Signal book · failed later checks · apex/engine/council/c20_9s.py _SIMixin.on_second

Normal pullbacks are vetoed when the arming impulse is over 660 seconds old.

**Proposed test**  
Test renewing the origin only on a fresh forward extreme and a matching premium bid high. Retain the original age limit for an unchanged impulse.

**Risk and rejection condition**  
A marginal new high may revive a dead setup. Reject if renewed entries have negative net or increase the share of ten-minute non-movers.

### c20_9t · Rent trail

Signal book · failed later checks · apex/engine/council/c20_9t.py Strategy and apex/engine/council/c20_9x.py _rt_update

The rent trail is added to the round-nine book.

**Proposed test**  
Use recent realized directional travel after spread cost to scale the discretionary rent trail only when the underlying is stalling.

**Risk and rejection condition**  
Trend pauses can look like decay. Reject if reduced giveback is smaller than surrendered upside versus c20_9x on the same orders.

### c20_9v · Level and premium exit

Signal book · failed later checks · apex/engine/council/c20_9v.py _V9Mixin.on_second

Normal days add round-level rejection and smoothed premium giveback exits.

**Proposed test**  
Log the first binding exit. When only the round level fires, use deterioration of the executable bid as a second observation.

**Risk and rejection condition**  
A lower bid may arrive abruptly. Reject if level-only changes fail to improve net over the PGB-only twin after accounting for blocked trades.

### c20_9x · Forward buyer

Signal book · failed later checks · apex/engine/council/c20_9x.py LiveStrategy.on_second and _dfac

The round-nine selector combines a delta-adjusted trail and normal profit floor with expiry volatility and strike decisions.

**Proposed test**  
Estimate the delta trail ratio from the median of the last three independently refreshed deltas. Preserve hard protection on each tick.

**Risk and rejection condition**  
Smoothing can delay protection during convex moves. Reject if exit changes near abrupt delta revisions do not improve same-entry net.

### c20_9x_r002 · Forward buyer with R-002

Signal book · no candidate qualified · apex/engine/council/c20_9x.py LiveStrategy.on_second and _dfac and apex/engine/rules.py r002

The round-nine selector combines a delta-adjusted trail and normal profit floor with expiry volatility and strike decisions. On non-expiry trend patterns the guard needs a full hour of aligned direction with ER60 at least 0.35.

**Proposed test**  
Rebuild the same hour's direction and efficiency on the council's parity forward using synchronized strikes. Test it against the weather reading for COUNCIL-NORM.

**Risk and rejection condition**  
Option spreads can distort parity. Reject if apparent disagreements vanish at executable parity bounds or the variant changes expiry triggers.

### c20_9x_r004 · Forward buyer with R-004

Signal book · failed later checks · apex/engine/council/c20_9x.py LiveStrategy.on_second and _dfac and apex/engine/rules.py r004

The round-nine selector combines a delta-adjusted trail and normal profit floor with expiry volatility and strike decisions. The council normal pattern on a non-expiry day is blocked from noon.

**Proposed test**  
Replace the noon restriction with measured net travel to the next council level after observed spread and expected time decay. Test positive remaining room.

**Risk and rejection condition**  
A level can move or be crossed too slowly. Reject if resumed afternoon entries lose net or the estimate systematically exceeds executable peak gain.

### c20_9y · Volatility and OI

Signal book · failed later checks · apex/engine/council/c20_9y.py wall_ahead and _iv_rich

The book screens rich ATM volatility and nearby normal-day opposing open interest.

**Proposed test**  
Follow the same opposing strike through the approach. Test allowing a previously blocked break only after open interest falls on two distinct updates and the bid clears its prior offer.

**Risk and rejection condition**  
OI can lag and does not identify the closing participant. Reject if these releases fail to produce positive net or depend on a change of center strike.

### ch_break · Channel and rent

Signal book · no candidate qualified · apex/engine/council/ch_break.py _a_on and on_second

A fresh forward must set a ten-minute extreme with adequate estimated gamma rent.

**Proposed test**  
Recalculate rent using only pre-break variance to distinguish an old compression from a single outlying print.

**Risk and rejection condition**  
New volatility can invalidate the pre-break estimate. Reject if removing single-print confirmations cuts net on first breaks.

### conductor · Current pair

Account · no candidate qualified · apex/engine/conductor.py PairConductor._check and Conductor._step

The pair gives apex_edge priority over spot_orb45 on a tie and otherwise takes the first eligible signal. The source owns the exit.

**Proposed test**  
If the selected same-step signal lapses unfilled, retain the rival only until its original validity expires and require a new independently executable offer.

**Risk and rejection condition**  
Late substitutions can chase a move after the first choice lapses. Reject if there are no valid substitute fills or if the entire replacement sequence loses net including later displaced trades.

### conductor_alpha · Alpha admission

Account · no candidate qualified · apex/engine/conductor.py AdaptiveConductor._summit_admit and apex/engine/summit.py ALPHA_RULES

Alpha has the six original rules including iv_line and lacks the Summit late sale. Policy tag alpha.

**Proposed test**  
Test the IV line against the same fixed-strike surface relative to prior intraday volatility.

**Risk and rejection condition**  
Sparse early observations can make an extreme look ordinary. Reject if the changed volatility decisions lose net after downstream slot effects.

### conductor_alt · Alternate leader

Account · repeated improvement · apex/engine/conductor.py ALT_LEADER and shadow_members

The swap exists only for leaders in the two-way st15_c20_9y and c20_9y mapping. Policy tag alt.

**Proposed test**  
Record unsupported leader rows. Test a direct two-way assignment between plain and stall exits on identical normal-day entries.

**Risk and rejection condition**  
The direct assignment may no longer represent the historical pool. Reject if independent sale differences are absent or repriced stall exits worsen net.

### conductor_av · Leader AVWAP

Account · no candidate qualified · apex/engine/conductor.py AdaptiveConductor.admit and apex/engine/avwap.py refusal

A five-day anchored VWAP check is applied only to the designated leader after regime admission. Policy tag avwap.

**Proposed test**  
At the same gap to the anchor, distinguish an approach from a rejection using the last two completed forward bars and the observed bid response.

**Risk and rejection condition**  
A fast reclaim may be late by the next bar. Reject if signed approaches and rejections are indistinguishable after spread matching or if nonleader decisions change directly.

### conductor_c9s · Stale-impulse leader

Account · failed later checks · apex/engine/conductor.py REGIME_SHADOW and shadow_kw

The regime account substitutes c20_9s for the usual leader. Policy tag c9s.

**Proposed test**  
When a stale pullback is declined, test the next fresh new extreme as a distinct signal with a new impulse anchor.

**Risk and rejection condition**  
An extreme can be the final thrust of a trend. Reject if this recovery loses net or the underlying stale-arm classification is unchanged.

### conductor_candidate · Candidate pool

Account · no candidate qualified · apex/engine/conductor.py shadow_members and active_entries

The candidate constructs the proposed pool with activation decisions cleared and a fixed as-of input. Policy tag candidate.

**Proposed test**  
Attribute candidate differences to one changed membership row at a time, retaining the original order of all unchanged members.

**Risk and rejection condition**  
A membership change can alter later slot availability. Reject each row that loses net after displacement or has no independent trigger.

### conductor_cxe · Expiry-sensitive leader

Account · failed later checks · apex/engine/conductor.py shadow_members and shadow_kw

The normal route substitutes c20_9s while retaining the original leader on expiry days. Policy tag cxe.

**Proposed test**  
Compare the lead swap specifically in sessions with a contract rolling to the next weekly expiry. Freeze the expiry identity at trigger time.

**Risk and rejection condition**  
An apparent improvement can come from relabeling one expiry. Reject if any benefit disappears on excluding roll dates or any expiry-only priority changes.

### conductor_cy · Plain leader

Account · failed later checks · apex/engine/conductor.py REGIME_SHADOW and shadow_kw

The plain c20_9y can take the leader row in the regime account. Policy tag cy.

**Proposed test**  
On identical plain and Leader triggers, choose the exit owner at entry from recent bid progress versus the expected stall band. Never use a later outcome.

**Risk and rejection condition**  
Identical entry logic can diverge after the first sale. Reject if the assignment loses net versus both fixed owners after all later entries.

### conductor_d1 · Pre-expiry additions

Account · no candidate qualified · apex/engine/conductor.py EXTRA_POOL and shadow_members

The pre-expiry account can append thr_sis and thr_hw to the pool. Policy tag prexp.

**Proposed test**  
When both thrusts coincide, compare heavyweight breadth excluding shared financial exposure and select the cheaper eligible full-size offer on independent confirmation.

**Risk and rejection condition**  
Requiring independence can discard a genuine sector lead. Reject if these collisions do not occur or if the new selection loses on the same collision dates.

### conductor_f1 · Retest filler

Account · no candidate qualified · apex/engine/conductor.py SHADOW_FILLERS and shadow_members

R-028 can add spot_dc12_t12 as a secondary source when absent from the pool. Policy tag f1.

**Proposed test**  
Reserve the retest only while the forward is still on the broken side when the next offer arrives.

**Risk and rejection condition**  
The band can briefly recross before the move. Reject if incremental retests fail to pay their entry and handover costs.

### conductor_f2 · Opening fade filler

Account · repeated improvement · apex/engine/conductor.py SHADOW_FILLERS and shadow_members

R-029 can add orbfade under the existing idle requirement. Policy tag f2.

**Proposed test**  
Replace elapsed idleness in a copy with an actual failed first range excursion and an opposite premium reclaim.

**Risk and rejection condition**  
A fresh first-tier signal can be displaced. Reject if the added fades lose more from displacement than they make on their own.

### conductor_f3 · VWAP retest filler

Account · no candidate qualified · apex/engine/conductor.py SHADOW_FILLERS and shadow_members

R-022 can add t28_fill on the eligible VWAP side. Policy tag f3.

**Proposed test**  
Compare the direction of the VWAP slope with the side at the retest and require an aligned change only for recrossings.

**Risk and rejection condition**  
Flat VWAP can accompany a legitimate emergence. Reject if repeated recrosses retain the same loss rate or the revised account loses net.

### conductor_f4 · Range fade filler

Account · failed later checks · apex/engine/conductor.py SHADOW_FILLERS and shadow_members

R-030 can add n02_ctl_mr while range mode is on. Policy tag f4.

**Proposed test**  
Exit a fade on confirmed acceptance outside the range using a fresh midpoint and deteriorating counter-leg bid.

**Risk and rejection condition**  
A temporary sweep can look like a real break. Reject if damage on true breaks is smaller than recovered profit abandoned on false breaks.

### conductor_f5 · Tail forecast filler

Account · no candidate qualified · apex/engine/conductor.py SHADOW_FILLERS and shadow_members

The extra p02_top1 source has no additional row rule. Policy tag f5.

**Proposed test**  
Require the forecast’s incremental gain to cover the cost of a forced handover using the recent actual bid depth.

**Risk and rejection condition**  
Rare tail events have noisy estimates. Reject if the forecast adds no net after pricing displaced main-tier orders.

### conductor_f6 · Relaxation filler

Account · repeated improvement · apex/engine/conductor.py SHADOW_FILLERS and shadow_members

R-031 can append n02_relax under its existing clock restriction. Policy tag f6.

**Proposed test**  
In a copy replace that restriction with decay in the signed displacement estimate and a current executable counter-leg bid.

**Risk and rejection condition**  
A renewed impact burst can strand the fade. Reject if newly eligible decay events add no net after taking over and releasing the slot.

### conductor_f7 · Compression filler

Account · no candidate qualified · apex/engine/conductor.py SHADOW_FILLERS and shadow_members

The secondary source can add sq_expand without a new row rule. Policy tag f7.

**Proposed test**  
When the box breaks in the same direction as a pending primary thesis, test a single continuous hold instead of a redundant sell and rebuy of the same strike.

**Risk and rejection condition**  
Keeping a position may inherit a stale stop reference. Reject if saved transaction costs do not exceed losses from altered management.

### conductor_f8 · Failed-break filler

Account · repeated improvement · apex/engine/conductor.py SHADOW_FILLERS and shadow_members

The secondary source can add rev_fbreak without a new row rule. Policy tag f8.

**Proposed test**  
On opposite-direction takeover require the forward to break the failed extreme again before changing ownership.

**Risk and rejection condition**  
The extra evidence can forfeit a genuine reversal. Reject if added takeover delay loses more than avoided round trips.

### conductor_fd · Pool with fades

Account · repeated improvement · apex/engine/conductor.py EXTRA_POOL and shadow_members

The pool can append 20-minute, 60-minute and opening-range fades. Policy tag fade.

**Proposed test**  
When multiple fades compete, compare the net payout to the nearest actual reclaim level and rank only fresh quotes.

**Risk and rejection condition**  
The farther target may offer the better reversal. Reject if selected fades earn less than the original priority after including takeover costs.

### conductor_fl · Losing-position flip

Account · failed later checks · apex/engine/conductor.py flip_ok and Conductor._takeover

A losing nonleader position can switch to an opposite Leader signal after its source fill. Policy tag fl.

**Proposed test**  
Evaluate the held loss on full liquidation and compare it with the funded entry cost of the new contract before changing sides.

**Risk and rejection condition**  
Requiring both depth observations can make the switch late. Reject if net of the paired sale and purchase trails the unchanged hold at matched trigger times.

### conductor_fo · Fade-only account

Account · repeated improvement · apex/engine/conductor.py ONLY_POOL and shadow_members

The restricted pool consists of fade20 and fade60. It does not contain orbfade. Policy tag fadeonly.

**Proposed test**  
Prefer the shorter fade on a local spike and the hour fade on deceleration of the full hour. Define a local spike as the last 20 minutes accounting for over half the signed hour move.

**Risk and rejection condition**  
The two horizons often share the same underlying shock. Reject if no divergent horizon decisions exist or matched net falls on conflicts.

### conductor_four · Historical regime reference

Account · repeated improvement · apex/engine/conductor.py REGIME_SHADOW and regime_admit

The four-book reference follows its dated regime route without the extra Summit decisions. Policy tag four.

**Proposed test**  
Check for a usable index level at the pending signal, then test the paid account net sign for the repeated-level rule. Keep the source entries intact.

**Risk and rejection condition**  
Friction-only losses can overstate directional failure. Reject if gross-to-net disagreements are absent or the reclassified repeated-level trades worsen net.

### conductor_g1 · Room to a level

Account · failed later checks · apex/engine/conductor.py GUARDS and AdaptiveConductor.admit

Main-family entries add R-023 for room to the nearest level. Policy tag g1.

**Proposed test**  
Convert measured room to estimated premium payoff after order cost at the actual strike before applying the level test.

**Risk and rejection condition**  
Large volatility changes can invalidate a directional approximation. Reject if level-near entries reclassified as affordable fail to earn positive net.

### conductor_g2 · Room to an extreme

Account · failed later checks · apex/engine/conductor.py GUARDS and AdaptiveConductor.admit

The main tier adds R-024 using room to the session extreme. Policy tag g2.

**Proposed test**  
Tag previously rejected extremes separately from first visits. Admit a new break only on expanding fixed-strike bid support where a repeated rejection formerly blocked it.

**Risk and rejection condition**  
The same level can fail again. Reject if repeated visits with improved bid support have no higher paid payoff than first visits.

### conductor_g3 · Volatility and puts

Account · repeated improvement · apex/engine/conductor.py GUARDS and AdaptiveConductor.admit

The main tier adds R-025 for put purchases after a VIX fall. Policy tag g3.

**Proposed test**  
Compare broad VIX direction with the same-expiry put skew at a fixed delta. Test a put exception only on a fresh, rising local skew.

**Risk and rejection condition**  
Rising skew can make protection expensive. Reject if the local-skew exception loses net or depends on changing the sampled strike.

### conductor_g4 · Premium quietness

Account · failed later checks · apex/engine/conductor.py GUARDS and AdaptiveConductor.admit

The main tier adds the R-026 premium quietness rule. Policy tag g4.

**Proposed test**  
Distinguish a stationary bid with fresh two-sided depth from a premium that is quiet only because its quote is old.

**Risk and rejection condition**  
True compression can include few trades. Reject if removing stale quietness does not reduce immediate spread losses.

### conductor_m · Main tier only

Account · repeated improvement · apex/engine/conductor.py shadow_members and tier_of

Only first-tier members survive the pool selection. Policy tag main.

**Proposed test**  
When a main-tier owner lapses, retest another still-valid first-tier signal at the next fresh quote without opening a second position.

**Risk and rejection condition**  
Delayed orders can worsen the fill. Reject if recovered opportunities do not pay the additional spread or duplicate a filled order.

### conductor_nd · Normal duo

Account · no candidate qualified · apex/engine/conductor.py normal_duo_block and shadow_members

The t28_fwd and t28_fill account first becomes eligible on 21 November and requires a later contract expiry. Policy tag normal_duo.

**Proposed test**  
On concurrent signals prefer the retest only when spot confirms the basis-adjusted parity break. Retain the forward priority on missing data.

**Risk and rejection condition**  
Synchronizing quotes can delay a strong lead. Reject if post-activation normal-day ties do not improve net. Exclude pre-activation silence from opportunity counts.

### conductor_p1 · Forecast main tier

Account · no candidate qualified · apex/engine/conductor.py REGIME_SHADOW and regime_admit

The p02_top1 source can be added to the main family under its dated route. Policy tag p1.

**Proposed test**  
Test the forecast solely as a tie-breaker on same-side conflicts.

**Risk and rejection condition**  
A stand-alone forecast winner can be lost. Reject if fewer conflicts fail to compensate for the net of discarded stand-alone entries.

### conductor_p4 · Four-source rest

Account · repeated improvement · apex/engine/conductor.py pair_rest and PairConductor.admit

The pair adds Leader and Breakout. The two-loss rest counts gross pnl_rs signs grouped by source. Policy tag p4.

**Proposed test**  
In a copy change only the sign used by the existing loss count to the paid net_rs sign. Record which source retries differ.

**Risk and rejection condition**  
A small fee-only loss can remove a later major winner. Reject if gross and net never disagree or the missed source profit exceeds losses prevented.

### conductor_pf · Pair profit floor

Account · no candidate qualified · apex/engine/conductor.py PairConductor._own_exit

The position can arm on a 10% observed peak. A full-size visible bid at the 3% line or lower can then trigger sale. Policy tag pf.

**Proposed test**  
Use the funded entry and executable net gain for both arming and the floor, keeping the same 10% and 3% thresholds.

**Risk and rejection condition**  
Some isolated peak prints will never arm the new floor. Reject if armed-to-loss conversions fail to fall or matched runner profits decline more than total savings.

### conductor_pl · Opening-range distance

Account · no candidate qualified · apex/engine/conductor.py pair_late and index_move

Opening Range can be declined after a directional move of at least 0.5% from the index open. Policy tag pl.

**Proposed test**  
Scale the measured move by the completed opening range to separate a meaningful extension from an ordinary move on a volatile day.

**Risk and rejection condition**  
A very wide initial range can authorize an exhausted chase. Reject if reclassified breaks fail to improve net across both narrow and wide opening ranges.

### conductor_pp · Opening-range premium plan

Account · no candidate qualified · apex/engine/conductor.py PairConductor._follow

Opening Range uses the apex_edge premium exit numbers while the other source keeps its exits. Policy tag pp.

**Proposed test**  
Measure the opening-range target and stop against the funded entry and full bid instead of the source premium. Preserve emergency protection.

**Risk and rejection condition**  
Wide spreads can trigger earlier stops. Reject if matched Opening Range net falls or directly unaffected pullback exit logic changes.

### conductor_rg · Dated routing

Account · repeated improvement · apex/engine/conductor.py regime_admit and shadow_members

Pool membership changes by date. Early normal and expiry routes differ, then later versions converge on common members. Policy tag regime.

**Proposed test**  
Freeze the same explicit membership for each comparison period before testing expiry-sensitive routing against that fixed pool.

**Risk and rejection condition**  
A later pool can leak retrospective selection into early dates. Reject a routing claim if it disappears after equalizing membership within each historical version.

### conductor_rt · Rent-first routing

Account · repeated improvement · apex/engine/conductor.py FIRST_BOOK and shadow_members

The account prioritizes c20_9t when it is present in the pool. Policy tag rtfirst.

**Proposed test**  
On ties alone choose the rent-trail owner when the current rent estimate exceeds the signed forward progress. Otherwise retain the baseline leader.

**Risk and rejection condition**  
A near-term stall may precede a large run. Reject if same-trigger exits lose net or the proposal claims changes on dates without that member.

### conductor_s17 · Earlier Summit

Account · no candidate qualified · apex/engine/conductor.py AdaptiveConductor._summit_admit and apex/engine/summit.py rules_for

S17 retains the earlier Summit rule set and late sale without the subsequent breakout rest addition. Policy tag s17.

**Proposed test**  
Compare repeat failed noise breaks with new extremes before considering any re-entry decision. Use the failed band as the reference in a separate copy.

**Risk and rejection condition**  
A valid second breakout can begin near the failed level. Reject if same-level retries are no worse than new extremes or the re-entry distinction loses net.

### conductor_sl · Same-side history

Account · repeated improvement · apex/engine/conductor.py AdaptiveConductor._read_tape and admit

The side lock reads up to 12 C20 outcomes per side. From three observations onward it compares nonpositive gross trades with positive ones. Policy tag sidelock.

**Proposed test**  
Collapse copies of the same source episode into one directional observation before applying the existing vote.

**Risk and rejection condition**  
Deduplication may leave sparse independent evidence. Reject if changes in the vote do not reduce false refusals after grouping by source episode.

### conductor_ts · Leader swap

Account · repeated improvement · apex/engine/conductor.py LEADER_SWAP and shadow_members

The eligible leader row can be replaced with ts_c20_9y. If already selected, the pool is unchanged. Policy tag ts.

**Proposed test**  
Compare the expiry target with a version that requires a full-size bid at the 60% line. Keep the normal stall branch identical.

**Risk and rejection condition**  
Thin depth can defer a profitable sale. Reject if matched expiry exits lose net or the experiment counts dates with no leader difference as successes.

### conductor_v1 · Historical pool

Account · failed later checks · apex/engine/conductor.py shadow_members and V1_DAY

This reference resolves the eligible pool as of 16 November. Policy tag v1.

**Proposed test**  
Keep the fixed pool as control. Test a twin that deduplicates same-contract entries before assigning the owner by prior independent exits.

**Risk and rejection condition**  
Most apparent diversity may vanish after grouping. Reject if no owner changes occur or the new ownership lowers net on common entry IDs.

### conductor_wp60 · Alternating losses

Account · repeated improvement · apex/engine/conductor.py AdaptiveConductor.admit and WHIPSAW_S

The opposite-side two-loss rule uses gross pnl_rs and a 900-second pause despite the name. Policy tag whipsaw.

**Proposed test**  
In a copy replace elapsed-time release with a fresh break beyond the two losing trades’ price range, using account net for the loss flags.

**Risk and rejection condition**  
Price can remain inside the range while a profitable reversal develops. Reject if the new release has lower net or loses more recovery trades than the original.

### conductor_xs · Expiry switch

Account · repeated improvement · apex/engine/conductor.py xswitch_mode and AdaptiveConductor.admit

On expiry sessions prior expiry outcomes can select the pool or fade3x. Policy tag xswitch.

**Proposed test**  
Compare the six prior expiry differences with a leave-largest-out vote. Retain the current choice if the evidence is insufficient.

**Risk and rejection condition**  
A real regime change may first appear on an extreme day. Reject if switches still depend on a single prior expiry or lose on later expiry dates.

### conductor_y23 · Entry plus managed exits

Account · no candidate qualified · apex/engine/summit_policy.py ManagedSummit._check and _own_exit

The Y23 factory enables entry, plan and pressure together under the Summit policy label. Policy tag summit.

**Proposed test**  
Carry each admitted entry's actual break-even move into its pressure evaluation. Require the opposing turn to invalidate that measured move before an extra discretionary exit.

**Risk and rejection condition**  
A deteriorating position can remain open longer. Reject if the interaction costs more than either entry-only or plan-and-pressure on common triggers after slot effects.

### ec_noise_brk · Breakout early cut

Signal book · no candidate qualified · apex/engine/council/noise_brk_ec.py _EarlyCutMixin.on_second

The ordinary noise exits have priority. A 7% bid loss inside 180 seconds can then cut the position.

**Proposed test**  
Separate a widened bid spread from an actual return inside the noise band before an early cut. Keep native hard risk exits.

**Risk and rejection condition**  
A decaying option can lose while the forward holds its breakout. Reject if losses added by delaying the early cut exceed the profits preserved.

### edge_bracket_only · Bracket control

Signal book · no candidate qualified · apex/engine/paper.py _premium_book_exit

Dual entries use the fixed premium bracket without the gamma gate.

**Proposed test**  
Compare the target against the full quantity bid after charges. Keep the trigger's original downside limit.

**Risk and rejection condition**  
A nominal target may never be sellable in size. Reject if executable target exits fail to improve net on identical entries.

### edge_breakout · Gamma breakout

Signal book · no candidate qualified · apex/engine/paper.py evaluate_spot_breakout and buyer_edge_gate

Spot breakout retests use the buyer edge gate and premium bracket.

**Proposed test**  
Compare variance generated before the break with variance including the break. If only the break clears the gate, require the retest bid to hold above the pre-break offer.

**Risk and rejection condition**  
The first impulse may start a new volatility regime. Reject if single-jump gate crossings are no worse than other entries after matching expiry and spread.

### edge_gate_only · Gamma gate control

Signal book · no candidate qualified · apex/engine/paper.py buyer_edge_gate

The buyer edge test is added to the level exit without the premium bracket.

**Proposed test**  
Estimate variance using completed one-minute returns with isolated stale-price jumps removed. Keep the original ratio threshold.

**Risk and rejection condition**  
Removing a real directional jump can understate movement. Reject if decisions that change because of a gap have no smaller net loss on fresh post-gap quotes.

### edge_gate_trail · Gamma and gain trail

Signal book · no candidate qualified · apex/engine/paper.py buyer_edge_gate and _hard_stop_gain_trail

The buyer edge gate is paired with a smoothed premium gain trail.

**Proposed test**  
After the gain trail arms, use a decline in the same gamma-to-theta ratio plus a lower bid high to tighten only the discretionary floor.

**Risk and rejection condition**  
Cooling variance often precedes another breakout. Reject if the extra floor cuts more paid runners than it saves net giveback.

### fade20 · Short fade

Signal book · failed later checks · apex/engine/council/fade.py Fade20 and _FadeMixin.on_second

The normal-day fade opposes a 20-minute move of 0.6 day sigmas.

**Proposed test**  
Test the first flattening of the signed 20-minute move combined with a rising counter-leg bid.

**Risk and rejection condition**  
An immediate snapback can outrun confirmation. Reject if entry against still-expanding moves has no larger loss and the delayed fill loses net.

### fade3x · Expiry multi-fade

Signal book · no candidate qualified · apex/engine/council/fade3x.py Strategy._f3_edge

The expiry variant combines two horizon fades and an opening range fade.

**Proposed test**  
For coincident triggers keep a single episode ID and choose the strike with the lower fee-adjusted cost to the relevant reclaim level.

**Risk and rejection condition**  
A short reversal can be overshadowed by the longer thesis. Reject if overlapping fades are too scarce to test or chosen fills underperform the original ordering.

### fade60 · Hour fade

Signal book · repeated improvement · apex/engine/council/fade.py Fade60 and _FadeMixin.on_second

The normal-day fade opposes a 60-minute move of 0.7 day sigmas.

**Proposed test**  
Distinguish a one-way hour from a two-way path by signed travel divided by total travel. In one-way moves wait for a failed extreme before fading.

**Risk and rejection condition**  
A fast exhaustion reversal can start at the extreme. Reject if one-way hours show no excess continuation damage or adjusted net drops.

### fade60x · Expiry hour fade

Signal book · no priced entries · apex/engine/council/fade.py Fade60Expiry and _FadeMixin.on_second

The 60-minute fade operates only on expiry sessions.

**Proposed test**  
Rank eligible ITM contracts at the fade by their break-even return to the prior hour midpoint after theta and transaction costs.

**Risk and rejection condition**  
The hour midpoint may be unreachable. Reject if expiry touch-to-touch drag and matched paid net both fail to improve.

### fade_switch · Follow or fade

Signal book · failed later checks · apex/engine/paper.py evaluate_fade_switch

A 10-point impulse is followed or faded according to a 60-point threshold on the 15-minute range.

**Proposed test**  
Separate expanding and contracting ranges using only the last two completed windows. On a contracting large range, test the fade branch after a failed fresh extreme.

**Risk and rejection condition**  
A second trend leg can reverse the fade. Reject if the switched branch loses net versus following on the same completed-range transitions.

### fade_switch_r002 · Follow or fade with R-002

Signal book · failed later checks · apex/engine/paper.py evaluate_fade_switch and apex/engine/rules.py r002

A 10-point impulse is followed or faded according to a 60-point threshold on the 15-minute range. On non-expiry trend patterns the guard needs a full hour of aligned direction with ER60 at least 0.35.

**Proposed test**  
For FOLLOW entries evaluate hourly direction just before the switch signal formed. Leave FADE decisions untouched.

**Risk and rejection condition**  
The switch may be the first valid observation of a reversal. Reject if any FADE trigger changes before the first divergent FOLLOW or changed FOLLOW trades lose net.

### fr_c20_9y · Forecast hold twin

Signal book · failed later checks · apex/engine/council/__init__.py Adapter.step

A positive forecast can extend a profitable source sale.

**Proposed test**  
Compare the forecast's remaining expected payoff with the amount at risk through the next bid gap before extending a sale.

**Risk and rejection condition**  
A conservative estimate can cut strong continuations. Reject if extra net after the source sale falls below zero or losses from reversal rise.

### futures_only · Futures control

Signal book · failed later checks · apex/engine/paper.py evaluate_entry and _sync

An episode can pass with zero stock synchrony. A separate synchrony threshold applies at exit.

**Proposed test**  
Keep this control intact. Test an otherwise identical copy that resolves the first post-impulse futures pullback at the bid and ask midpoint before buying.

**Risk and rejection condition**  
Entries may slip after a clean impulse. Reject if the copy loses net against this control on the same impulse IDs after including missed entries.

### fx_c20_9y · Forecast exit twin

Signal book · failed later checks · apex/engine/council/__init__.py Adapter.step

The forecast can sell a c20_9y position early after a gain and weakening edge.

**Proposed test**  
Use a new forecast timestamp and the full bid gain at that timestamp before firing an early sale.

**Risk and rejection condition**  
Waiting for confirmation can surrender the gain. Reject if unusual early sales are not concentrated in stale or repeated forecasts, or if matched net drops.

### gap3_s0.4 · Basket lead

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 1 and synchrony of at least 0.4 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points. The basket must lead futures by at least 3 signed points.

**Proposed test**  
At the first gap contraction separate futures catch-up from a cash basket retreat. Test entry on futures-led contraction while the original gap and impulse lines still hold.

**Risk and rejection condition**  
A small gap can close before the option can be bought. Reject if the paid catch-up move fails to cover the additional wait or the lost runners.

### gap3_s0.4_r002 · Basket lead with R-002

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit and apex/engine/rules.py r002

Episode z of at least 1 and synchrony of at least 0.4 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points. The basket must lead futures by at least 3 signed points. On non-expiry trend patterns the guard needs a full hour of aligned direction with ER60 at least 0.35.

**Proposed test**  
Test the lagged basket direction at the observed lead against the hour direction of futures. On disagreement use the direction of a fresh, sector-diverse basket.

**Risk and rejection condition**  
The lead can represent a stale future. Reject if switches fail to predict catch-up by futures within the original holding period or lose net.

### gap3_s0.4_r003 · Basket lead with R-003

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit and apex/engine/rules.py r003

Episode z of at least 1 and synchrony of at least 0.4 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points. The basket must lead futures by at least 3 signed points. On impulse patterns the guard requires directional breadth of at least 60%.

**Proposed test**  
Identify the largest contributor to the gap and test breadth with that name removed and remaining weights renormalized.

**Risk and rejection condition**  
A genuine heavyweight lead can be lost. Reject if single-name gaps do as well as diversified gaps after fees or recovered winners fail to cover missed leaders.

### gap5_s0.4 · Large basket lead

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 1 and synchrony of at least 0.4 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points. The basket must lead futures by at least 5 signed points.

**Proposed test**  
At a large gap reconstruct the basket and futures from their last common timestamp. Test resetting the lead anchor only when both sides update.

**Risk and rejection condition**  
A stale common timestamp can erase genuine fast leadership. Reject if clock skew accounts for no failed large gaps or if delayed buying loses net.

### itm_vw · Expiry VWAP

Signal book · no candidate qualified · apex/engine/council/itm_vw.py _ItmMixin.on_second

ITM calls, puts and the future are compared with their own VWAP on expiry days.

**Proposed test**  
At a change of selected strike, evaluate both the old and new ITM contracts before treating a changed VWAP side as a true reversal.

**Risk and rejection condition**  
The old strike may no longer trade actively. Reject if strike rolls explain no extra reversals or the dual observation loses net.

### lvl_trail · Level and gain trail

Signal book · no candidate qualified · apex/engine/paper.py _hard_stop_gain_trail and _level_book_exit

A 10% hard stop and smoothed premium trail supplement the level exit.

**Proposed test**  
Record which of level rejection and gain floor fires first. When only a level fires and bid highs still rise, use the next bid reversal as the sale event.

**Risk and rejection condition**  
The extra quote costs money on fast reversals. Reject if level-first delays lose net on the exact same entry quantities.

### lvl_trail_be · Breakeven floor

Signal book · no candidate qualified · apex/engine/paper.py _hard_stop_gain_trail

The level trail adds an 8% arm and 2% floor.

**Proposed test**  
Arm from a realizable full-size bid gain and compute the protected 2% after modeled fees.

**Risk and rejection condition**  
The executable peak may never reach the arm. Reject if the share of armed trades sold at a net loss fails to fall.

### lvl_trail_re · Trail re-entry

Signal book · no candidate qualified · apex/engine/paper.py reentry_check

A quick repeat needs a stronger trigger and a trailing exit can require a cheaper option.

**Proposed test**  
Compare re-entry offers against the prior realizable sale after both fees. For a different strike, normalize the price gap by its delta exposure.

**Risk and rejection condition**  
Delta normalization can favor thin strikes. Reject if re-entry cost per unit of delta fails to fall or repeat losses rise.

### lvl_trail_rx · Repeat after any exit

Signal book · no candidate qualified · apex/engine/paper.py reentry_check

The repeat-entry variant extends its re-entry checks beyond trailing exits.

**Proposed test**  
Tag the previous exit reason. After a stop require a new impulse extreme before measuring stronger re-entry evidence.

**Risk and rejection condition**  
The first recovery can occur below the old extreme. Reject if post-stop repeat losses fail to fall on matched impulses.

### lvl_trail_rx_be · Repeat with gain floor

Signal book · no candidate qualified · apex/engine/paper.py _hard_stop_gain_trail and reentry_check

The repeat-entry variant adds an 8% arm and 2% gain floor.

**Proposed test**  
After a floor exit reset the comparison anchor to the actual sale bid and test a rebound from a lower ask before re-entering.

**Risk and rejection condition**  
Floor exits can churn in a tight range. Reject if the sum of floor-exit and repeat-entry P&L fails to rise after both round trips.

### lvl_trail_rx_c10 · Shorter cheap re-entry

Signal book · no candidate qualified · apex/engine/paper.py reentry_check

The price comparison window after a trailing exit is shortened to 600 seconds.

**Proposed test**  
Test keeping the price reference until the original swing is invalidated instead of expiring it by elapsed time alone.

**Risk and rejection condition**  
A persistent old reference can miss a trend leg. Reject if accepted repeat entries after minute ten do not improve net relative to this twin.

### lw_c20_9y · Longer print wait

Signal book · failed later checks · apex/engine/council/__init__.py Adapter.step and apex/engine/paper.py entry_wait_s

The expiry twin allows a ten-second print wait.

**Proposed test**  
At a delayed print revalidate the original forward level and full offer before using that old trigger.

**Risk and rejection condition**  
The underlying may move before liquidity returns. Reject if fills after the ordinary deadline fail to add net after all later slot effects.

### m1.5_s0.4 · Synchronous impulse

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 1.5 and synchrony of at least 0.4 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points.

**Proposed test**  
Measure the largest stock's share of synchrony. If removing it breaks the original line, wait for an independent stock to confirm within the same episode.

**Risk and rejection condition**  
One heavyweight can genuinely lead. Reject if single-name impulses show no excess failed moves or runner net sacrificed exceeds losses avoided.

### m1.5_s0.4_r002 · Synchronous impulse with R-002

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit and apex/engine/rules.py r002

Episode z of at least 1.5 and synchrony of at least 0.4 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points. On non-expiry trend patterns the guard needs a full hour of aligned direction with ER60 at least 0.35.

**Proposed test**  
Remove the current 15-second impulse from the hour used to diagnose trend. Test the same ER and alignment conditions on the preceding complete hour.

**Risk and rejection condition**  
An actual new trend may have begun on the impulse. Reject if switches caused by the final impulse have no excess losses or excluding it misses more runner net than is saved.

### m1.5_s0.4_r003 · Synchronous impulse with R-003

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit and apex/engine/rules.py r003

Episode z of at least 1.5 and synchrony of at least 0.4 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points. On impulse patterns the guard requires directional breadth of at least 60%.

**Proposed test**  
Remove stocks already contributing to the synchrony vote from a second confirmation calculation and measure breadth among the remaining observed names.

**Risk and rejection condition**  
The remaining basket may be small or sector-skewed. Reject if independent breadth adds no separation of losing entries at fixed synchrony levels or reduces net.

### m1.5_s0.5 · Synchronous impulse

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 1.5 and synchrony of at least 0.5 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points.

**Proposed test**  
For a marginal impulse test the same synchronization calculation on quotes refreshed since onset, retaining the original total basket weight as denominator.

**Risk and rejection condition**  
Slowly updating constituents may still be informative. Reject if stale votes are rare or revised votes fail to reduce first-minute adverse marks.

### m1.5_s0.6 · Synchronous impulse

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 1.5 and synchrony of at least 0.6 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points.

**Proposed test**  
At broad early confirmation compare the current ask with the onset bid plus the delta-implied move. For overpayment wait for an offer back inside that bound.

**Risk and rejection condition**  
Convexity can make a fair option look expensive. Reject if saved premium on filled orders fails to cover net missed on unfilled orders.

### m2.0_s0.4 · Synchronous impulse

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 2 and synchrony of at least 0.4 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points.

**Proposed test**  
Estimate the futures move already explained by the largest aligned sector. For isolated sector impulses test a same-episode retest at the last defended futures bid or ask.

**Risk and rejection condition**  
Sector shocks can drive sustained index moves. Reject if sector-only moves do not reverse more often or retests lose net on common episodes.

### m2.0_s0.5 · Synchronous impulse

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 2 and synchrony of at least 0.5 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points.

**Proposed test**  
Test the same z line on a futures midpoint return with volatility measured on prior completed midpoint observations. Keep the raw move floor.

**Risk and rejection condition**  
Wide or stale quotes can contaminate the midpoint. Reject if the direction of disputed prints does not predict reversals inside the next 15 seconds or net falls.

### m2.0_s0.5_bookexit · Impulse with depth exit

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and check_exit

The 2.0 impulse and 0.5 synchrony variant requests the additional book exit.

**Proposed test**  
Compare the exit imbalance at the top level with the cumulative depth needed to sell all lots. Require deterioration through the executable levels before a discretionary sale.

**Risk and rejection condition**  
The top level can move first. Reject if bid recovery after those deferred exits fails to pay for deeper actual losses.

### m2.0_s0.5_d20 · Wide impulse stop

Signal book · no candidate qualified · apex/engine/paper.py check_exit

The futures stop distance parameter is 20 points versus 12 in the baseline.

**Proposed test**  
Between the 12 and 20 point lines, exit only on a failed reclaim of the episode origin with an opposing premium bid advance. Retain the original hard boundary.

**Risk and rejection condition**  
Reclaims can come after the early exit. Reject if losses avoided between the two lines are less than recovered profits forfeited on the same entries.

### m2.0_s0.5_ivinterp · Interpolated volatility

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry

The impulse book tests the interpolated ATM implied volatility rise since onset.

**Proposed test**  
Freeze the onset strike pair and compare fixed-strike variance change with moving ATM change before treating an IV jump as late.

**Risk and rejection condition**  
A fixed strike can become unrepresentative. Reject if ATM changes explain no excess false refusals or if rescued entries lose net.

### m2.0_s0.5_novol · Price synchrony

Signal book · no candidate qualified · apex/engine/paper.py _sync and evaluate_entry

The stock agreement measure omits the volume test.

**Proposed test**  
Weight constituent moves by available fresh quotes and cap the influence of any one issuer at its original weight. Leave volume absent.

**Risk and rejection condition**  
Coverage loss can conceal real leadership. Reject if concentration in a single issuer still explains as many losing triggers after controlling for tape gaps.

### m2.0_s0.5_trend · Trend-aligned impulse

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry

The 30-minute futures move must agree with the impulse by at least 20 points.

**Proposed test**  
Measure travel efficiency over the same interval and retest a low-efficiency impulse at its prior breakout level instead of paying the first offer.

**Risk and rejection condition**  
A renewed trend can escape without a retest. Reject if reduced paid entry cost on fills fails to cover lost net from missed continuations.

### m2.0_s0.5_tvfast · Fast thesis reversal

Signal book · no candidate qualified · apex/engine/paper.py check_exit and _sync

The thesis test uses volume-free synchrony, an exit threshold of 0.30 and a one-second hold.

**Proposed test**  
Require a second independently updated constituent basket before interpreting the same one-second reversal as sustained.

**Risk and rejection condition**  
Extra confirmation can deepen a fast loss. Reject if preserved winners fail to offset larger losses on delayed sales.

### m2.0_s0.6 · Synchronous impulse

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 2 and synchrony of at least 0.6 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points.

**Proposed test**  
Record the first broad synchrony crossing and reset the premium reference only on an independent new high in breadth. Test entry on renewed breadth with a lower paid ask.

**Risk and rejection condition**  
A clean move may offer no second chance. Reject if the later full-size ask saves less than the additional missed-winner net.

### m2.5_s0.4 · Synchronous impulse

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 2.5 and synchrony of at least 0.4 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points.

**Proposed test**  
Separate genuine futures leadership from a temporarily stale cash basket by clock-aligning both observations at the last common update before the episode.

**Risk and rejection condition**  
A common clock can delay evidence. Reject if clock alignment fails to reduce reversals at the next basket update or loses net.

### m2.5_s0.5 · Synchronous impulse

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 2.5 and synchrony of at least 0.5 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points.

**Proposed test**  
Compare fixed-strike volatility at onset and at the strong impulse. Test incremental option cost paid above the signed delta and gamma move as an alternative to nearest-strike IV rise.

**Risk and rejection condition**  
IV repricing can persist beyond the impulse. Reject if excess cost fails to predict subsequent option underperformance at matched futures returns.

### m2.5_s0.6 · Synchronous impulse

Signal book · no candidate qualified · apex/engine/paper.py evaluate_entry and _sync and check_exit

Episode z of at least 2.5 and synchrony of at least 0.6 are required. The 15-second move floor is 15 points when known. The onset distance cap is 3 sigma and the futures stop distance is 12 points.

**Proposed test**  
On broad extreme moves arm the existing trail from an executable premium advance sufficient to fund the original stop distance. Preserve the hard stop.

**Risk and rejection condition**  
The trail can surrender a larger continuation. Reject if peak-to-close giveback fails to shrink or realized net on original 20% runners falls.

### mem_brk · Prior premium memory

Signal book · no candidate qualified · apex/engine/council/mem_brk.py Strategy.on_second

An early option recovery through a prior fall top needs volume confirmation.

**Proposed test**  
Compare normalized cumulative volume with this contract's own earlier-session opening pace and require the bid to reclaim the fall top as well.

**Risk and rejection condition**  
Low historical coverage can bias the comparison. Reject if reclaimed trades fail to beat original net or the apparent lift vanishes when sessions missing prior levels are excluded.

### n01_absorb · Absorption reversal

Signal book · repeated improvement · apex/engine/gen2.py Gen2._n01 and apex/engine/paper.py evaluate_gen

The reversal trades against signed pressure that price failed to follow. Signal key n01_rev.

**Proposed test**  
Require an actual midpoint turn after the absorption episode and compare its offer with the last stalled quote.

**Risk and rejection condition**  
A fast reversal can leave without a retracement. Reject if the extra turn does not reduce the losing reversal count on the same pressure episodes.

### n01_ctl_flow · Flow-only control

Signal book · repeated improvement · apex/engine/gen2.py Gen2._controls_1 and apex/engine/paper.py evaluate_gen

A 60-second standardized imbalance sets the direction without the absorption decision. Signal key ctl_flow.

**Proposed test**  
Normalize imbalance by traded volume at a stable midpoint and compare with the current raw-flow trigger in thin bursts.

**Risk and rejection condition**  
Normalization can exaggerate tiny prints. Reject if low-volume trigger turnover rises without higher paid net.

### n01_ctl_price · Price-turn control

Signal book · failed later checks · apex/engine/gen2.py Gen2._ctl_px and apex/engine/paper.py evaluate_gen

A 60-second price excursion and reversal supply the price-only control under the model readiness path. Signal key ctl_price.

**Proposed test**  
Pair every ready event with its equivalent independent price control and isolate failures that coincide with model warmup.

**Risk and rejection condition**  
Changing readiness can change exposure to quiet periods. Reject the readiness change if incremental independent events lose net.

### n01_ctl_price_ind · Independent turn control

Signal book · failed later checks · apex/engine/gen2.py Gen2._ctl_px and apex/engine/paper.py evaluate_gen

The price-only event runs independently of flow-model readiness. Signal key ctl_price_ind.

**Proposed test**  
Build a separate price-only twin using midpoint extremes with two distinct quote updates at the turn.

**Risk and rejection condition**  
Sparse quotes can postpone the response. Reject if the new turn rule loses net in periods when the flow model has no reading.

### n01_release · Absorption release

Signal book · no candidate qualified · apex/engine/gen2.py Gen2._n01 and apex/engine/paper.py evaluate_gen

The release branch follows pressure when the absorbing side gives way. Signal key n01_rel.

**Proposed test**  
Distinguish a broken price level with continued signed volume from a quote withdrawal that refills immediately.

**Risk and rejection condition**  
The first genuine breakout may have sparse updates. Reject if release events with continued volume show no superior net forward mark after the spread.

### n02_ctl_mr · Mean reversion control

Signal book · failed later checks · apex/engine/gen2.py Gen2._ctl_mr and apex/engine/paper.py evaluate_gen

A 30-second price displacement and one-point turn trigger a fade. Signal key ctl_mr.

**Proposed test**  
Scale the required turn by the prevailing futures spread using a minimum of the original one point.

**Risk and rejection condition**  
Widening spreads may coincide with a genuine reversal. Reject if immediate re-breaks fail to decline after adjusting for missed gains.

### n02_relax · Transient impact decay

Signal book · no candidate qualified · apex/engine/gen2.py Gen2._n02 and apex/engine/paper.py evaluate_gen

The entry opposes a modeled transient displacement as its peak decays. Signal key n02_relax.

**Proposed test**  
Separate impact decay from a reversal in order flow by recomputing the residual after the latest flow impulse.

**Risk and rejection condition**  
Re-estimating the residual can delay the fade. Reject if residual fades do not outperform the plain mean-reversion control on common displacements.

### n06_ctl_breadth · Breadth control

Signal book · repeated improvement · apex/engine/gen2.py Gen2._ctl_breadth and apex/engine/paper.py evaluate_gen

Weight moving in one direction supplies the control. Signal key ctl_breadth.

**Proposed test**  
Compute a second breadth fraction excluding the largest contributor. Use its crossing only to distinguish single-name shocks.

**Risk and rejection condition**  
Removing a legitimate leader can delay a trend. Reject if the single-name shock subset has no higher loss rate after spread matching.

### n06_lead · Heavyweight transmission

Signal book · no candidate qualified · apex/engine/gen2.py Gen2._hw and apex/engine/paper.py evaluate_gen

A leading constituent group must be followed by broader movement. Signal key n06_lead.

**Proposed test**  
Recompute the lagging group after removing the leader's contribution before judging recruitment.

**Risk and rejection condition**  
A concentrated rally may never broaden. Reject if isolated single-group losses persist or broadening entries have lower net.

### noise_brk · Noise breakout

Signal book · no candidate qualified · apex/engine/council/noise_brk.py _NoiseMixin.on_second

A non-expiry forward crossing of the prior-session minute profile can fire on a change of side.

**Proposed test**  
Compare the average absolute move profile with a median profile from the same earlier dates. Keep the original decision when evidence is sparse.

**Risk and rejection condition**  
A robust center can ignore a persistent new volatility state. Reject if incremental breakouts lose money or disappear when the largest historical day is omitted.

### orbfade · Opening range fade

Signal book · failed later checks · apex/engine/council/orbfade.py _OrbFadeMixin.on_second

The non-expiry book fades the first eligible excursion outside its initial range.

**Proposed test**  
Test entry only on the first re-entry into the range by a fresh forward quote after that excursion.

**Risk and rejection condition**  
A continuation can postpone the fade indefinitely. Reject if avoided continuation losses fail to cover missed snapbacks.

### p02_clock · Frozen forecast

Signal book · repeated improvement · apex/engine/pred.py Pred._signals and apex/engine/paper.py evaluate_gen

A frozen target-before-adverse edge chooses the eligible strike at the entry line. Signal key p02_clock.

**Proposed test**  
Convert the two event probabilities and the unresolved mass to a payoff estimate using actual quotes, target, stop and fees before ranking strikes.

**Risk and rejection condition**  
Thin historical paths may misestimate the unresolved value. Reject if net expectancy by score bucket fails to improve on later dates.

### p02_ctl_mom · Forecast momentum control

Signal book · failed later checks · apex/engine/pred.py Pred._signals and apex/engine/paper.py evaluate_gen

A 30-second futures momentum line replaces forecast ranking at the same sampler. Signal key p02_ctl_mom.

**Proposed test**  
Within the momentum side choose the lower full spread among otherwise eligible contracts and retain the original momentum line.

**Risk and rejection condition**  
The narrower contract may have weaker convexity. Reject if the liquidity choice fails to reduce round trip drag on identical signal times.

### p02_top1 · Upper-tail forecast

Signal book · no candidate qualified · apex/engine/pred.py Pred._signals and apex/engine/paper.py evaluate_gen

The same predictor uses its frozen 99th-percentile line. Signal key p02_top1.

**Proposed test**  
Estimate tail calibration by expiry class on completed earlier days and rank qualified candidates by a conservative net payoff bound.

**Risk and rejection condition**  
Sparse tails produce unstable rankings. Reject if the upper tail does not beat the ordinary forecast after removing its best date.

### p05_adaptive · Intraday calibration

Signal book · repeated improvement · apex/engine/pred.py Pred._mature and Pred._signals and apex/engine/paper.py evaluate_gen

Completed 300-second outcomes adjust the forecast edge used by this twin. Signal key p05_adaptive.

**Proposed test**  
Shrink each intraday adjustment toward the frozen edge according to the count of non-overlapping matured outcomes.

**Risk and rejection condition**  
Excess shrinkage can hide a real regime shift. Reject if the later-date probability error or paid net worsens versus both frozen and unshrunk scores.

### pgb_c20_9y · Smoothed giveback

Signal book · failed later checks · apex/engine/council/c20_9y_pgb.py Strategy

The normal-day premium giveback uses a smoothed bid peak without a round-level sale.

**Proposed test**  
Run the smoothing recursion only on fresh bid observations using elapsed update time for the decay.

**Risk and rejection condition**  
Sparse updates can delay a genuine decline. Reject if stale intervals account for no false sales or realized net falls versus the original PGB.

### pm_c20_9y · Expiry afternoon twin

Signal book · failed later checks · apex/engine/council/c20_9y_pm.py Strategy

An existing expiry-afternoon rule restricts new purchases.

**Proposed test**  
In a copy replace the clock cutoff with an expiry-specific estimate of spread plus calendar decay against recent favorable travel.

**Risk and rejection condition**  
The estimate can understate end-of-session decay. Reject if incremental opportunities after the original cutoff fail to earn net or raise the worst loss.

### premium_momentum · Option momentum control

Signal book · failed later checks · apex/engine/paper.py evaluate_momentum_entry

A rearmed five-minute premium increase plus a rise in delta can fire without a theta model.

**Proposed test**  
Measure the move from the prior offer to the current executable bid so a widened spread cannot create an apparent breakout.

**Risk and rejection condition**  
A real move can begin on a thin book. Reject if the rate of momentum entries immediately underwater after fees does not fall at matched spread widths.

### random_entry · Random control

Signal book · no candidate qualified · apex/engine/paper.py random_schedule and evaluate_random_entry

A day and book seeded schedule supplies the baseline entries.

**Proposed test**  
Preserve the original null. Add a separately seeded, quote-eligible control matching the evaluated strategy’s option side and expiry mix using prior days only.

**Risk and rejection condition**  
Matching on the same day would leak the opportunities being evaluated. Reject the claimed edge if the candidate fails to beat the 95th percentile of the preregistered control seeds across held-out sessions.

### rev_fbreak · Failed extreme

Signal book · no candidate qualified · apex/engine/council/rev_fbreak.py Strategy._tick and on_second

The normal-day book buys a reversal following a failed session extreme.

**Proposed test**  
Require a fixed-strike counter-leg bid rise while the original premium retreats through its prior bid before buying the reclaim.

**Risk and rejection condition**  
A real reversal may begin with both premiums rising. Reject if failed reclaims repeat as often after the two-leg check or the extra spread exceeds the saving.

### rx_c20_9y · Re-entry model

Signal book · failed later checks · apex/engine/council/__init__.py Adapter.step and apex/engine/holdtwin.py want_reentry

A model can reopen a position after a c20_9y sale.

**Proposed test**  
Measure the second entry at its full offer relative to actual sale proceeds. Include both transactions in the reopening hurdle.

**Risk and rejection condition**  
The best continuation may never offer a discount. Reject if repeated entries fail to beat retaining the original sale on combined net.

### s01_ctl_cash · Cash-only control

Signal book · no candidate qualified · apex/engine/gen3.py Gen3.update and apex/engine/paper.py evaluate_gen

The cash basket movement drives the control. Signal key s01_ctl_cash.

**Proposed test**  
Subtract the weighted index move already realized over the cash window to isolate incremental leadership.

**Risk and rejection condition**  
Index adjustment can erase valid market-wide signals. Reject if positive residuals do not predict greater next-window net premium gains.

### s01_ctl_sfut · Stock-futures control

Signal book · no candidate qualified · apex/engine/gen3.py Gen3.update and apex/engine/paper.py evaluate_gen

The stock futures basket drives this control. Signal key s01_ctl_sfut.

**Proposed test**  
Remove same-name basis jumps at contract changes before constructing the basket move.

**Risk and rejection condition**  
A genuine repricing can be removed with the basis jump. Reject if corrected events do not reduce sign reversals on contract-change intervals.

### s01_transmit · Stock futures transmission

Signal book · failed later checks · apex/engine/gen3.py Gen3.update and apex/engine/paper.py evaluate_gen

Single-stock futures, constituent cash and the index are compared for transmission. Signal key s01_trans.

**Proposed test**  
Align futures and cash by exchange update time before estimating the lead. Keep the original estimate when timing metadata is absent.

**Risk and rejection condition**  
Tighter synchronization can reduce coverage. Reject if the apparent lead disappears after alignment or paid outcomes fail to improve.

### s03_recruit · Breadth recruitment

Signal book · failed later checks · apex/engine/gen3.py Gen3.update and apex/engine/paper.py evaluate_gen

Successive breadth observations measure names joining the move. Signal key s03_recruit.

**Proposed test**  
Track the same constituent set through all four readings, counting only a new contributor that stays aligned on the next observed update.

**Risk and rejection condition**  
Persistence can miss a rapid rotation. Reject if apparent recruitment caused by disappearing quotes is rare or the delayed branch loses net.

### spot_dc12_t12 · Breakout retest

Signal book · no candidate qualified · apex/engine/paper.py evaluate_spot_breakout

The 12-minute break arms a retest after a five-point extension. The spot trail is 12 points.

**Proposed test**  
Use the first fresh option bid recovery after the retest to validate absorption at the broken level.

**Risk and rejection condition**  
Waiting can worsen the premium paid. Reject if first-minute adverse excursions fail to shrink or missed continuations consume the savings.

### spot_dc12_t12_1130 · Expiry cutoff twin

Signal book · repeated improvement · apex/engine/paper.py evaluate_spot_breakout

The retest variant includes an existing 11.30 a.m. expiry cutoff.

**Proposed test**  
In a copy replace that expiry cutoff with a new retest requiring positive full-size premium response to the last extension. Preserve mandatory flattening.

**Risk and rejection condition**  
Late theta and wide spreads can overwhelm a bounce. Reject if newly admitted expiry trades lose net or displace more profitable opportunities.

### spot_dc12_t12_first · First break

Signal book · repeated improvement · apex/engine/paper.py evaluate_spot_breakout

The retest extension is zero so the first break can fire.

**Proposed test**  
At the first print beyond the band, compare the aligned futures midpoint with the last midpoint inside the band. On divergence, wait for the next independent update.

**Risk and rejection condition**  
Cash may lead futures. Reject if divergent first breaks do not reverse more often than aligned ones or if the delay costs net.

### spot_dc12_t12_first_r003 · First break with R-003

Signal book · failed later checks · apex/engine/paper.py evaluate_spot_breakout and apex/engine/rules.py r003

The retest extension is zero so the first break can fire. On impulse patterns the guard requires directional breadth of at least 60%.

**Proposed test**  
Test breadth using only independent refreshed constituent observations across the initial spot break. Keep the 60% line on the full basket.

**Risk and rejection condition**  
A concentrated leader can break out before the basket updates. Reject if removing repeated observations fails to reduce failed first breaks or loses paid runner net.

### spot_dc12_t12_nolock · Unlocked spot trail

Signal book · no candidate qualified · apex/engine/paper.py _spot_trail_exit and _premium_lock_exit

Both premium lock parameters are zero in the retest twin.

**Proposed test**  
Arm a profit floor only after the spot breakout fails back through its retested level while the executable premium is still positive after fees.

**Risk and rejection condition**  
A shallow retest can shake out a runner. Reject if earlier sales on failed breaks reduce net or cut more 20% runners than the locked twin.

### spot_dc12_t12_r002 · Breakout retest with R-002

Signal book · failed later checks · apex/engine/paper.py evaluate_spot_breakout and apex/engine/rules.py r002

The 12-minute break arms a retest after a five-point extension. The spot trail is 12 points. On non-expiry trend patterns the guard needs a full hour of aligned direction with ER60 at least 0.35.

**Proposed test**  
Measure trend efficiency independently at the original break and at the retest. Use the first reading while spot still defends the tested edge.

**Risk and rejection condition**  
A reversal between the two timestamps can invalidate the original direction. Reject if the two decisions rarely disagree or recovered retests lose net.

### spot_dual · Expiry-sensitive pullback

Signal book · no candidate qualified · apex/engine/paper.py evaluate_spot_breakout and evaluate_pullback

Non-expiry sessions use the pullback. Expiry sessions use the breakout retest.

**Proposed test**  
On expiry retests only, choose between the two nearest eligible ITM strikes by estimated net response to a replay of the just-completed extension.

**Risk and rejection condition**  
A lagging ITM quote can look artificially cheap. Reject if expiry net does not improve on the same retest IDs or any non-expiry entry changes.

### spot_dual_lvl · Level rejection

Signal book · no candidate qualified · apex/engine/paper.py _level_book_exit

Near a watched level the book can exit after a 10-point reversal from its best spot mark.

**Proposed test**  
Track a fresh premium bid high on each level test. Defer the rejection sale for one new quote only when the option makes a new paid bid high.

**Risk and rejection condition**  
The premium can turn after the spot reversal. Reject if delayed sales at those levels yield lower net or worsen the worst matched loss.

### spot_dual_rg · Pullback with range state

Signal book · no candidate qualified · apex/engine/paper.py _pullback_closed and evaluate_pullback

An active day range state closes the pullback branch.

**Proposed test**  
After the range flag clears, rebuild the impulse origin at the last rejection before using the pullback zone again.

**Risk and rejection condition**  
Rebuilding can delay the first continuation. Reject if post-range retracements measured from the old origin show no excess loss versus the rebuilt origin.

### spot_ft_prem10 · First break premium bracket

Signal book · failed later checks · apex/engine/paper.py _premium_book_exit

The first-break source uses symmetric 10% premium target and stop levels.

**Proposed test**  
Keep the stop. Extend the target only if the full-size bid clears the target and spot simultaneously extends its extreme. Trail the last completed higher bid low.

**Risk and rejection condition**  
The apparent extension can reverse immediately. Reject if incremental gain beyond the original target falls short of incremental giveback.

### spot_orb45 · Opening range breakout

Signal book · no candidate qualified · apex/engine/paper.py evaluate_orb and check_exit

The 45-minute range break records its direction in orb_done before the purchase is filled. The premium hard stop is 10%.

**Proposed test**  
After a failed unfilled attempt, test a single rearm only on a fresh return inside and a second break within original eligibility. Preserve one filled trade per side.

**Risk and rejection condition**  
The second crossing can be late and more expensive. Reject if the new orders lose net after displacement or any side can fill twice.

### spot_orb45_r002 · Opening range breakout with R-002

Signal book · no candidate qualified · apex/engine/paper.py evaluate_orb and check_exit and apex/engine/rules.py r002

The 45-minute range break records its direction in orb_done before the purchase is filled. The premium hard stop is 10%. On non-expiry trend patterns the guard needs a full hour of aligned direction with ER60 at least 0.35.

**Proposed test**  
Calculate a second efficiency on the path since the opening range was set. Test the breakout path as an alternative when a choppy opening depresses ER60.

**Risk and rejection condition**  
A short path can make an isolated print look efficient. Reject if additions revert into the range before paying their spread more often than current ORB entries.

### spot_orb45_r003 · Opening range breakout with R-003

Signal book · no candidate qualified · apex/engine/paper.py evaluate_orb and check_exit and apex/engine/rules.py r003

The 45-minute range break records its direction in orb_done before the purchase is filled. The premium hard stop is 10%. On impulse patterns the guard requires directional breadth of at least 60%.

**Proposed test**  
Calculate constituent participation from each stock's own opening range break. Test that aligned weight at the index break with the same breadth line.

**Risk and rejection condition**  
A single large sector can drive the index without broad stock breakouts. Reject if own-range participation fails to separate ORB failures from successes at matched opening widths.

### spot_orb45_r005 · Opening range breakout with R-005

Signal book · no candidate qualified · apex/engine/paper.py evaluate_orb and check_exit and apex/engine/rules.py r005

The 45-minute range break records its direction in orb_done before the purchase is filled. The premium hard stop is 10%. The ORB long-hold guard refuses entries from 14h30.

**Proposed test**  
Replace the fixed cutoff with a race between time to the booking level at the completed breakout speed and time to the existing flatten instruction.

**Risk and rejection condition**  
Extrapolating the first move can overstate its speed. Reject if revived trades run out of time before covering costs or reduce net versus the same-day parent.

### spot_pb45 · Impulse pullback

Signal book · no candidate qualified · apex/engine/paper.py evaluate_pullback

The 45-minute impulse must span at least 60 points. The retracement zone is 50% to 78%.

**Proposed test**  
Record whether the premium bid has already bottomed inside the zone. Test buying the first higher bid low while spot is still inside it.

**Risk and rejection condition**  
A V-shaped bounce can leave the zone first. Reject if the average paid premium saving does not cover missed bounce profits and extra requotes.

### spot_pb45_r002 · Impulse pullback with R-002

Signal book · failed later checks · apex/engine/paper.py evaluate_pullback and apex/engine/rules.py r002

The 45-minute impulse must span at least 60 points. The retracement zone is 50% to 78%. On non-expiry trend patterns the guard needs a full hour of aligned direction with ER60 at least 0.35.

**Proposed test**  
Freeze ER60 at the last confirmed impulse extreme and carry it to its first retracement. Attribute any later decline to retracement depth.

**Risk and rejection condition**  
An old extreme can describe a trend that has ended. Reject if new entries cluster in failed deep pullbacks and reduce net.

### sq_expand · Box expansion

Signal book · no candidate qualified · apex/engine/council/sq_expand.py Strategy._signal

The book follows a break of a compressed box in the direction of the day.

**Proposed test**  
Recompute the box with the breakout observation excluded. Price an alternative first executable retest when the break is entirely a spread jump.

**Risk and rejection condition**  
True expansion can occur on that first wide quote. Reject if spread-jump cases do not have higher initial adverse marks or the retest reduces net.

### st15_c20_9y · Stall exit

Signal book · failed later checks · apex/engine/council/c20_9y_st15.py _StallMixin.on_second

A normal-day position can be closed after 15 minutes if peak and current bid stay near entry.

**Proposed test**  
Test an earlier exit on an independently confirmed swing failure while the full bid remains below fee break-even. Leave the native stall rule intact.

**Risk and rejection condition**  
An early false break can cost a later recovery. Reject if earlier sales lose more recovered profit than they save on stalled losers.

### straddle_spike · Straddle expansion

Signal book · no candidate qualified · apex/engine/paper.py evaluate_spike_entry

The anchored straddle must beat theta and the leading leg must gain delta.

**Proposed test**  
Measure both legs at their bids. Confirm that the directional leg gained more than the round trip cost after subtracting common volatility expansion.

**Risk and rejection condition**  
A volatility shock can precede direction. Reject if the proportion of paid round trips that never reach fee break-even fails to fall.

### summit_turn · Pressure signal source

Signal book · no candidate qualified · apex/engine/council/summit_turn.py Strategy.confirmed and on_second

A failed range break needs opposite option moves and futures confirmation. A held source position suppresses further arming.

**Proposed test**  
Test an independent observation stream of confirmed turns while the source is occupied. Keep the single paid position rule and deduplicate a previously used level.

**Risk and rejection condition**  
Repeated turns can trigger excess pressure exits in the consuming account. Reject if newly observed turns fail to improve the managed account's net or increase winner-to-loser flips.

### t28_all · Filler with progress stop

Signal book · failed later checks · apex/engine/paper.py check_exit and _hard_stop_gain_trail

Core retests also share a four-minute progress test.

**Proposed test**  
Measure the four-minute progress from a successful retest of the broken level separately from an ordinary pullback. For retests exit on loss of the level and a nonrecovering bid first.

**Risk and rejection condition**  
Ranging action can cause premature exits. Reject if the change fails to improve retest net or changes any primary pullback order before a slot changes.

### t28_bidpile · Bid quantity change

Signal book · no candidate qualified · apex/engine/paper.py flow_veto

The configured 30-second relative bid quantity threshold is 0.007.

**Proposed test**  
Separate replenishment with an improving executable bid from quantity that vanishes on the next update. Do not infer executions from cancellations.

**Risk and rejection condition**  
Waiting for the next update may miss the move. Reject if retained replenishment events do not earn more than their added spread cost.

### t28_cheap · Premium room and recent high

Signal book · no candidate qualified · apex/engine/paper.py flow_veto

The recent-high and required-move tests both apply.

**Proposed test**  
When only the high rule objects, test a cheaper same-expiry contract that independently clears both original tests using the current full ask.

**Risk and rejection condition**  
Strike substitution can sacrifice delta. Reject if alternative-contract net fails to exceed the original rejection outcome including displaced trades.

### t28_cheapK · Expiry lag chooser

Signal book · no candidate qualified · apex/engine/paper.py cheap_strike and lag_cheapness

The expiry chooser compares 60-second premium lag across eligible strikes from ATM through two ITM steps and the baseline pick.

**Proposed test**  
Subtract entry sweep and exit spread costs from the estimated lag before switching strikes.

**Risk and rejection condition**  
A genuine lag can disappear while repricing. Reject if switched strikes do not outperform the original pick on synchronized exits.

### t28_core · Strike and path controls

Signal book · no candidate qualified · apex/engine/paper.py choose_contract and evaluate_pullback

The 0.46 strike target, 120-second gap check and 20-minute impulse duration are bundled.

**Proposed test**  
On qualifying long impulses select the eligible strike with the lowest cost of reaching the prior extreme using actual offers and a common underlying target.

**Risk and rejection condition**  
Slow impulses may never revisit their extreme. Reject if changed strikes underperform at identical original sale timestamps.

### t28_core_fill · Core plus retest

Signal book · failed later checks · apex/engine/paper.py evaluate_spot_breakout

The core pullback restrictions are combined with a secondary retest entry.

**Proposed test**  
Record whether the impulse failed only the duration condition. Test a distinct retest with a new origin after the rejected spike.

**Risk and rejection condition**  
A new origin can delay a genuine breakout. Reject if secondary entries tied to rejected spikes show no excess loss over independent retests.

### t28_d46 · Strike target

Signal book · no candidate qualified · apex/engine/paper.py choose_contract

The non-expiry strike selector targets absolute delta 0.46.

**Proposed test**  
Break near-delta ties with the lower full-size spread and fees per unit of delta.

**Risk and rejection condition**  
A cheap quote can be stale. Reject if median entry drag per unit of delta fails to fall on changed strikes.

### t28_d46_fill · Retest strike selection

Signal book · failed later checks · apex/engine/paper.py choose_contract and evaluate_spot_breakout

The 0.46 delta target applies alongside the retest filler.

**Proposed test**  
Rank retest contracts by their net bid gain during the completed breakout extension, with the original delta target as tie-breaker.

**Risk and rejection condition**  
The most responsive contract can be the most stretched. Reject if retest purchases show higher immediate drag without higher three-minute net marks.

### t28_dur20 · Impulse duration

Signal book · no candidate qualified · apex/engine/paper.py evaluate_pullback

A measured impulse shorter than 1200 seconds fails the duration test.

**Proposed test**  
Use active directional travel time excluding flat prints, and compare with original elapsed time on each impulse.

**Risk and rejection condition**  
Slow accumulation can look inactive. Reject if the proportion of stalled entries does not fall at equal measured impulse distance.

### t28_fill · Retest filler

Signal book · failed later checks · apex/engine/paper.py evaluate_spot_breakout and check_exit

A secondary retest can fill a vacant pullback slot. It has a +10% and −7% premium bracket plus gain protection.

**Proposed test**  
Allow a retest to hand over to a fresh aligned pullback on the same contract without a second purchase. Preserve the tighter existing stop.

**Risk and rejection condition**  
Switching management can surrender a short-lived profit. Reject if same-contract handovers lose money after retaining the existing entry quantity and charging only real fills.

### t28_fwd · Parity forward

Signal book · failed later checks · apex/engine/paper.py evaluate_spot_breakout and _hard_stop_gain_trail

The underlying input is the basis-adjusted parity forward. Early cushion and stall floors supplement the gain trail.

**Proposed test**  
At strike rolls form an overlap estimate using the old and new parity pairs at the same timestamp before updating the swing reference.

**Risk and rejection condition**  
An overlap requirement can postpone a valid range break. Reject if roll-associated false triggers fail to decline or stable-strike decisions change.

### t28_gap · Gap-aware impulse

Signal book · no candidate qualified · apex/engine/paper.py _track_gap and evaluate_pullback

A gap of at least 120 seconds can invalidate the 45-minute pullback window.

**Proposed test**  
Rebuild a new impulse only from fresh observations after the gap. Never bridge the missing interval.

**Risk and rejection condition**  
A short recovered window may mistake noise for an impulse. Reject if all new fills after recovery lose net or their extreme timestamps include any missing interval.

### t28_gap_ts · Post-gap progress

Signal book · no candidate qualified · apex/engine/paper.py _track_gap and _hard_stop_gain_trail

The gap check is paired with a 240-second progress exit.

**Proposed test**  
Charge the discretionary progress clock only for observable premium intervals. Keep emergency and session exits on the original clock.

**Risk and rejection condition**  
A thin option can retain the slot too long. Reject if affected holds increase occupied time without improving net after including displaced entries.

### t28_ivfall · Volatility decline

Signal book · no candidate qualified · apex/engine/paper.py flow_veto

The contract can be declined after a relative IV fall of at least 2% over 15 minutes.

**Proposed test**  
Compare the fixed strike with neighboring same-expiry IV changes. Distinguish one bad quote from a surface-wide fall using the median neighbor change.

**Risk and rejection condition**  
Neighboring strikes can be illiquid too. Reject if isolated IV declines have no better bid response than broad declines.

### t28_mh15 · Maximum hold

Signal book · no candidate qualified · apex/engine/paper.py check_exit

An additional 900-second maximum hold applies subject to existing earlier exits.

**Proposed test**  
Replace that discretionary timer with exit on loss of the initiating swing plus a flat net bid. Preserve all mandatory exits.

**Risk and rejection condition**  
A stale swing may keep a losing slot occupied longer. Reject if extra capital-minutes fail to increase net after displaced entries.

### t28_nohigh · Recent premium high

Signal book · no candidate qualified · apex/engine/paper.py flow_veto

The recent-high rule checks whether a pullback or retest premium is within 2% of its five-minute high.

**Proposed test**  
Separate directional appreciation from richening by marking the same contract at the earlier IV and current forward. Recheck ambiguous highs at a fresh ask.

**Risk and rejection condition**  
Fixed-IV estimates can miss a regime change. Reject if directional highs released by the test fail to earn net after costs.

### t28_req · Required move

Signal book · no candidate qualified · apex/engine/paper.py flow_veto

The estimated move for a 10% premium gain is compared with the last 15-minute spot range.

**Proposed test**  
Replace high-minus-low with the favorable excursion available from the current price. Include spread and fees in the move needed.

**Risk and rejection condition**  
A range extension can exceed the measured room. Reject if the cost-adjusted target hit rate fails to rise or removed winners outweigh saved losses.

### t28_st20 · Wider spot trail

Signal book · no candidate qualified · apex/engine/paper.py _spot_trail_exit

The configured spot trail is widened to 20 points.

**Proposed test**  
In the 12-to-20 point giveback band, compare the latest independently formed spot swing with the last defended swing. Tighten only on structural failure.

**Risk and rejection condition**  
A shallow structural break may recover. Reject if exits inside that band reduce aggregate matched net.

### t28_ts · Progress stop

Signal book · no candidate qualified · apex/engine/paper.py _hard_stop_gain_trail

After 240 seconds the book can exit when best premium progress stayed below 2%.

**Proposed test**  
Measure progress at the full-size bid less charges instead of the highest print.

**Risk and rejection condition**  
A wide spread can trigger a premature sale. Reject if trades saved by the new progress measure earn less than later recoveries cut.

### t28_tt8 · Early gain trail

Signal book · no candidate qualified · apex/engine/paper.py _hard_stop_gain_trail

The smoothed premium trail arms at 8% and retains 70% of the gain.

**Proposed test**  
Protect the same fraction of executable gain after charges. Use independent bid changes to distinguish fresh highs from repeated marks.

**Risk and rejection condition**  
The shorter gain runway increases turnover. Reject if retained net per armed trade falls or additional re-entry costs absorb the gain.

### thr_hw · Heavyweight thrust

Signal book · no candidate qualified · apex/engine/council/thr_d1.py heavy_thrust and HwStrategy

The day-before-expiry thrust uses heavyweight constituents.

**Proposed test**  
Compute thrust with the largest contributing issuer removed as a diagnostic. On a single-name spike wait for a new participant before buying.

**Risk and rejection condition**  
A legitimate concentrated index move may be missed. Reject if the removed issuer explains no excess failures or missed single-name profits exceed savings.

### thr_sis · Sister index thrust

Signal book · no candidate qualified · apex/engine/council/thr_d1.py sister_thrust and SisStrategy

A day-before-expiry thrust from Bank Nifty and FINNIFTY supplies the entry.

**Proposed test**  
Remove the overlapping financial-stock contribution from the second confirmation and retain its residual direction.

**Risk and rejection condition**  
The real lead may be in the shared component. Reject if independent confirmation adds no net over the common-bank component alone.

### tp_c20_9y · Expiry target

Signal book · failed later checks · apex/engine/council/c20_9y_tp60.py Strategy

The expiry target is set to a 60% premium gain.

**Proposed test**  
Compare a full-size bid crossing that target with the ordinary premium trigger. Use the next independent depth update for execution.

**Risk and rejection condition**  
A momentary target can disappear. Reject if realized expiry proceeds fall on the affected trades or the change touches normal days.

### trial_entry · Advanced entry

Account · failed later checks · apex/engine/summit_policy.py ManagedSummit._check and apex/engine/summit_entry.py decision

At least two adverse peer votes, weak completed three-minute paths and reversal or absorption can veto a purchase unless the runner safeguard holds. Policy tag summit.

**Proposed test**  
Separate peer votes sharing financial stocks. Estimate a residual basket vote after removing the overlapping component and keep all original numerical requirements.

**Risk and rejection condition**  
Lower effective coverage can make the model fall back more often. Reject if incremental decisions lose net or the share of missing-evidence fallbacks rises without a paid benefit.

### trial_plan_pressure · Plan and pressure

Account · no candidate qualified · apex/engine/summit_policy.py ManagedSummit._own_exit and plan_for

Genuine pullbacks use a plan selected by expiry. An opposing turn requires a bid below the entry ask and at least two adverse peer votes to arm pressure. The sale needs visible size on a later quote. Policy tag summit.

**Proposed test**  
For the pressure loss check replace the top bid versus entry ask comparison with the full liquidatable net against funded cost. Keep peer voting and sale delay fixed.

**Risk and rejection condition**  
More trades may look marginally negative once fees are included. Reject if revised pressure sales convert more winners to losers or reduce total net.

### trial_summit · Summit reference

Account · no candidate qualified · apex/engine/conductor.py AdaptiveConductor._summit_admit and apex/engine/summit.py take_now

Summit combines entry refusals with a late sale on trades entered from 14h00. After five minutes the full-size visible bid must reach 3% above entry. Policy tag summit.

**Proposed test**  
Test the same 3% late-sale line using the funded purchase and round-trip fees for the entire quantity. Preserve the existing trigger schedule.

**Risk and rejection condition**  
A small realizable gain may disappear before reaching the adjusted target. Reject if matched late-sale net declines or the revised policy changes earlier purchases before a slot changes.

### ts_c20_9y · Leader exits

Signal book · failed later checks · apex/engine/council/c20_9y_ts.py Strategy

The Leader combines an expiry target with a normal-session stall exit.

**Proposed test**  
On normal days evaluate a stall using the best full-quantity bid after charges.

**Risk and rejection condition**  
Reliable depth can be sparse on distant strikes. Reject if reclassified stalls do not save net or expiry transactions change.
