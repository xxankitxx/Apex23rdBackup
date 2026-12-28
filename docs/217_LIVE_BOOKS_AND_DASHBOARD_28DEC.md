# 217 · Live book review and missing dashboard information

28 December 2026 · Interim, all times IST · Local paper accounts · No replay

**Scope.** I read all 171 native book records at 10:31:52, then checked all 24 pairs and their decision and execution journals at 10:33:07. The cutoffs differ. This is an intraday snapshot. There were 134 native books with fills, including 42 with positions still open, and 37 without observed fills. A book without a fill may have had no eligible signal. Activity alone cannot diagnose a stalled book.

**Result.** The 573 native closes represented just 265 distinct combinations of exact entry timestamp and contract. Among the 42 native books with priced closes, four were ahead and 38 behind after modeled charges. One variant was ahead of its own original, four were behind and 19 had identical booked net results. These are overlapping accounts. Adding their money or interpreting their count as independent votes would be misleading.

## Champion

| Entry | Source | Contract | Rule buy | Account buy | Best / rule | Held | Rule ₹ | Net ₹ | Advisory flags |
|---|---|---|---|---|---|---|---|---|---|
| 09:45:32 | apex_edge | 25350 PE | 120.85 | 124.45 | 20.65% | 524 s | 19,422.00 | 16,032.28 | book, gex_room, regime |
| 10:05:26 | spot_orb45 | 25300 PE | 137.65 | 137.60 | 1.34% | 236 s | -11,232.00 | -11,473.16 | coherence, book, bank, regime |
| 10:14:54 | apex_edge | 25300 PE | 110.25 | 113.05 | 0.50% | 64 s | -10,783.50 | -13,687.83 | regime |

The booked high was +₹16,032.28. The next two trades lost ₹25,160.99 combined, leaving **−₹9,128.71** after estimated charges. Each purchase used a top-quote estimate. Prices in the paper account are not broker confirmations. Advisory flags are evidence recorded at entry. They did not necessarily have authority to reject a trade.

1. **09:45:32 · Pullback winner.** A 125-point downswing had retraced about 52%. Despite warnings, the option made enough progress to reach its target. The rule entry was ₹3.60 cheaper than the account purchase, a ₹2,808 difference on 780 units. A blanket veto on all warnings would also have removed this winner.
2. **10:05:26 · Opening range put.** The recorded signal was 25,170.0 against 25,170.2. The trigger margin was roughly 0.2 points using the printed levels. By the fill, spot was 25,168.90. The best premium was only ₹139.50 versus ₹137.60 paid. Implied volatility fell from 14.08 to 13.54 by exit. The account actually bought ₹0.05 cheaper than the rule. Entry slippage cannot explain this loss. [The trigger](../apex/engine/paper.py#L704) allows the first strict crossing and marks the side used. It does not require continuation. The configured 15-point gap is for a booking level, not for proving a break.
3. **10:14:54 · Pullback put.** The recorded impulse was 77 points with about a 50% retracement. Spot at entry was 25,204.25 and its best favorable observation was 25,204.15. The option's best recorded premium, ₹110.80, was below the ₹113.05 estimated buy. The ₹2.80 difference from the rule cost ₹2,548 for 910 units. The exit-price difference cost another ₹91 and modeled fees were ₹265.33. Even the rule lost ₹10,783.50. Both lack of follow-through and execution mattered.
4. **10:19:47 · Opening range call, open at the cutoff.** The trigger was 25,295.4 against a high of 25,295.1. By entry spot was back inside at 25,293.65. A marginal crossing can also precede a meaningful rise. The rule bought at ₹136.65, the account estimate was ₹137.35, and the saved high and low through 10:31:52 were ₹161.10 and ₹130.05. The 10:30:12 commentary rounded the best return to +18% and the then-current return to +3%. The peak was actually **17.8924%**. [The lock](../apex/engine/paper.py#L1201) compares a fresh premium with the rule price using the full return. [Its 18% setting](../apex/config.py#L281) implies ₹161.247, displayed upwards to ₹161.25. ₹161.10 was short. An 18% label gave a false impression of protection. A browser print cannot by itself confirm that an engine lock armed.

## What is going wrong across books

- **Concentrated exposure.** The 10:02:01 25,250 PE appears in 35 native books. All 35 lost on rule prices. Of these, 33 priced losses came from the same noise breakout. For example, conductor_alt's rule premium rose from ₹101 to ₹107, then exited at ₹82.15 after 775 seconds. Its estimated net was −₹22,062.04. The 10:14:54 25,300 PE appears in another 33 books with the same entry time. Each lost. Treating the followers as independent corroboration would give one source disproportionate weight.
- **Different failures require different checks.** Among 64 after-cost losing records, 23 never reached +2% on rule premium, while 36 reached at least +4% before losing. Of the latter, 33 came from the single noise-break entry. Among 240 gross-only losing records, 157 stayed below +2% and 29 reached +4%. These descriptive cutoffs are for diagnosis only. A repeated record is not an independent sample.
- **Execution changes the sign.** Two gross winners became net losers. At 09:45:32 conductor_pf booked a rule floor of +3% after +10%, yet sold at approximately ₹124.43 against ₹124.45 paid. Gross +₹2,791.75 became −₹293.56. The other was conductor_d1 at 09:20:26, +₹156 gross and −₹1,400.16 net. Of 136 native closes carrying account costs, 91 used a top quote on at least one leg. For all 136, fills times quantity less fees reconcile to saved net within ₹0.02.
- **Veto quality.** The variant journals had 157 allows, 30 vetoes and 15 unknown decisions. Only 15 vetoes matched closed original trades using exact book, contract, trigger and then original fill timestamp. Nine of those trades won and six lost. Other vetoes cannot be valued from an unmatched signal. A rejection can also change later trades and all-in capital.
- **Concrete failure.** conductor_fd refused the 09:39:59 orbfade signal that became a +₹28,997.18 original winner. p02_clock removed several winners and took a different subsequent path. In n06_ctl_breadth, the 09:29:46 original loss of ₹6,187.96 was followed on the variant path by a 09:29:57 entry that lost ₹11,718. Avoiding one loss does not establish that the whole policy helps.

### What to measure before changing strategy

Group support by independent source and contract. Record whether the underlying still holds beyond the crossed level at the first obtainable buy, the option spread, the bid progression and whether the trigger immediately reversed. Compare shallow crossings that sustained momentum against failed ones. Record the exit value attainable for the entire position after costs alongside the peak premium, the distance to arming and the subsequent drawdown. Compare all refused winners, refused losers and replacement exposures together. One morning cannot establish a better parameter. No trading thresholds, sizing, time windows, champion selection or order behavior changed.

### Frequently repeated entries

Each row matches exact timestamp and full contract key. The time is displayed to one second. The last column shows up to four sources or standalone books. The first loss count uses rule P&L even when net is also available.

| Entry | Contract | Same entry | Rule losses | With costs | Net losses | Observed source(s) |
|---|---|---|---|---|---|---|
| 09:45:32 | 25350 PE | 52 | 0 | 26 | 1 | spot_pb45, spot_dual, spot_dual_rg, spot_dual_lvl … |
| 09:21:00 | 25300 PE | 36 | 0 | 34 | 0 | noise_brk, ec_noise_brk |
| 10:02:01 | 25250 PE | 35 | 35 | 33 | 33 | noise_brk, ec_noise_brk |
| 10:14:54 | 25300 PE | 33 | 33 | 6 | 6 | spot_pb45, spot_dual, spot_dual_rg, spot_dual_lvl … |
| 10:17:26 | 25200 CE | 17 | 0 | 0 | 0 | m1.5_s0.4, m1.5_s0.5, m1.5_s0.6, m2.0_s0.4 … |
| 09:35:54 | 25200 CE | 8 | 8 | 3 | 3 | spot_dc12_t12, spot_dc12_t12_1130, spot_dc12_t12_nolock, edge_breakout … |
| 10:05:26 | 25300 PE | 8 | 8 | 5 | 5 | spot_orb45, spot_orb45_r003, spot_orb45_r005 |
| 09:37:49 | 25200 CE | 7 | 7 | 2 | 2 | spot_dc12_t12, spot_dc12_t12_1130, spot_dc12_t12_nolock, edge_breakout … |
| 09:55:00 | 25300 PE | 7 | 0 | 3 | 0 | spot_dc12_t12, spot_dc12_t12_1130, spot_dc12_t12_nolock, t28_fill |
| 09:31:30 | 25300 PE | 6 | 6 | 1 | 1 | spot_dc12_t12, spot_dc12_t12_1130, spot_dc12_t12_nolock, edge_breakout … |
| 10:05:40 | 25300 PE | 6 | 6 | 1 | 1 | spot_dc12_t12, spot_dc12_t12_1130, spot_dc12_t12_nolock, n01_ctl_flow … |
| 10:13:20 | 25150 CE | 5 | 0 | 1 | 0 | spot_dc12_t12, spot_dc12_t12_1130, spot_dc12_t12_nolock, t28_fill |
| 10:23:53 | 25300 CE | 5 | 5 | 1 | 1 | spot_dc12_t12, spot_dc12_t12_1130, spot_dc12_t12_nolock, t28_fill |

## All 24 comparisons

Original and improved after-cost ledgers are compared only within their pair. All 252 combined journal closes reconcile to their respective counts and net figures. A tie can include different pending decisions. Open trades remain outside booked results. The 24 originals are also part of the 171 native books. Some ordinary native records contain rule prices only, and the comparison worker maintains separate costed accounts for them.

| Book | Rule | Original closes | Variant closes | Original ₹ | Variant ₹ | Change ₹ | Veto | Unknown | Held O/V |
|---|---|---|---|---|---|---|---|---|---|
| p02_clock | unconfirmed_recovery | 22 | 17 | 10,320.40 | -23,488.46 | -33,808.86 | 8 | 0 | no/no |
| conductor_fd | failed_thrust | 4 | 3 | 20,708.51 | -5,807.78 | -26,516.29 | 2 | 1 | yes/yes |
| n06_ctl_breadth | unconfirmed_recovery | 16 | 16 | -21,455.42 | -28,864.95 | -7,409.53 | 2 | 0 | yes/yes |
| p05_adaptive | unconfirmed_recovery | 21 | 18 | -29,773.87 | -35,867.64 | -6,093.77 | 5 | 0 | no/no |
| conductor_fo | unconfirmed_recovery | 1 | 0 | -564.46 | 0.00 | 564.46 | 1 | 0 | no/no |
| conductor_alt | failed_thrust | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 1 | 1 | yes/yes |
| conductor_f2 | failed_thrust | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 2 | 1 | yes/yes |
| conductor_f6 | failed_thrust | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 1 | 2 | yes/yes |
| conductor_f8 | failed_thrust | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 1 | 1 | yes/yes |
| conductor_four | trend_conflict | 2 | 2 | -19,246.26 | -19,246.26 | 0.00 | 0 | 0 | yes/yes |
| conductor_g3 | failed_thrust | 2 | 2 | -19,246.26 | -19,246.26 | 0.00 | 1 | 1 | yes/yes |
| conductor_m | failed_thrust | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 1 | 1 | yes/yes |
| conductor_p4 | failed_thrust | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 1 | 1 | yes/yes |
| conductor_rg | trend_conflict | 2 | 2 | -19,246.26 | -19,246.26 | 0.00 | 0 | 0 | yes/yes |
| conductor_rt | failed_thrust | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 1 | 1 | yes/yes |
| conductor_sl | trend_conflict | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 0 | 0 | yes/yes |
| conductor_ts | failed_thrust | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 1 | 1 | yes/yes |
| conductor_wp60 | failed_thrust | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 1 | 1 | yes/yes |
| conductor_xs | failed_thrust | 3 | 3 | -5,807.78 | -5,807.78 | 0.00 | 1 | 1 | yes/yes |
| fade60 | unconfirmed_recovery | 0 | 0 | 0.00 | 0.00 | 0.00 | 0 | 0 | no/no |
| n01_absorb | failed_thrust | 1 | 1 | -7,295.11 | -7,295.11 | 0.00 | 0 | 0 | no/no |
| n01_ctl_flow | trend_conflict | 8 | 8 | -15,770.30 | -15,770.30 | 0.00 | 0 | 0 | no/no |
| spot_dc12_t12_1130 | unconfirmed_recovery | 8 | 8 | -7,225.10 | -7,225.10 | 0.00 | 0 | 1 | no/no |
| spot_dc12_t12_first | failed_thrust | 11 | 11 | 28,576.47 | 28,576.47 | 0.00 | 0 | 1 | yes/yes |

### Every veto

Closures after the native cutoff and alternative sequences can cause unmatched entries. A veto with no exact match is unpriced here. Do not add the vetoed outcomes to infer a portfolio change.

| Book | Trigger | Source | Contract | Original time | After cost ₹ | Result in original |
|---|---|---|---|---|---|---|
| n06_ctl_breadth | 09:29:46 | n06_ctl_breadth | 25300 PE | 09:29:46 | -6,187.96 | Lost |
| p05_adaptive | 09:31:16 | p05_adaptive | 25150 CE | 09:31:16 | 1,021.65 | Won |
| p02_clock | 09:31:26 | p02_clock | 25150 CE | 09:31:26 | 3,024.55 | Won |
| p02_clock | 09:35:49 | p02_clock | 25350 PE | 09:35:49 | 5,036.44 | Won |
| p02_clock | 09:39:13 | p02_clock | 25150 CE | 09:39:13 | -6,224.10 | Lost |
| conductor_f2 | 09:39:59 | orbfade | 25200 CE | — | — | No exact closed match |
| conductor_fd | 09:39:59 | orbfade | 25200 CE | 09:40:00 | 28,997.18 | Won |
| p02_clock | 09:40:13 | p02_clock | 25150 CE | — | — | No exact closed match |
| p05_adaptive | 09:52:26 | p05_adaptive | 25350 PE | 09:52:26 | -246.94 | Lost |
| p02_clock | 09:55:23 | p02_clock | 25150 CE | 09:55:23 | 4,913.01 | Won |
| n06_ctl_breadth | 09:59:41 | n06_ctl_breadth | 25150 CE | 09:59:41 | -3,950.75 | Lost |
| p02_clock | 10:12:17 | p02_clock | 25300 PE | 10:12:17 | 1,367.69 | Won |
| conductor_alt | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_f2 | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_f6 | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_f8 | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_fd | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_g3 | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_m | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_p4 | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_rt | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_ts | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_wp60 | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| conductor_xs | 10:14:54 | apex_edge | 25300 PE | — | — | No exact closed match |
| p05_adaptive | 10:18:27 | p05_adaptive | 25400 PE | 10:18:28 | -6,212.31 | Lost |
| p05_adaptive | 10:19:28 | p05_adaptive | 25400 PE | — | — | No exact closed match |
| p05_adaptive | 10:20:38 | p05_adaptive | 25450 PE | 10:20:38 | 3,535.84 | Won |
| conductor_fo | 10:20:59 | fade20 | 25400 PE | 10:21:00 | -564.46 | Lost |
| p02_clock | 10:21:04 | p02_clock | 25450 PE | 10:21:05 | 5,675.27 | Won |
| p02_clock | 10:25:36 | p02_clock | 25250 CE | 10:25:36 | 4,637.61 | Won |

## All 171 native books

Net means modeled account fills and fees. Rule means the book provided rule P&L only. There were 136 net and 437 rule-only closes. W/L uses the basis printed on that row. Weak losses peaked below +2% at rule prices. Reversals peaked at +4% or more before losing. The worst loss column uses that same row's basis. Positions reflect the snapshot, not an instruction to act.

| Native book | Basis | W/L | Closed ₹ | Weak losses | Reversals | Largest loss or status | Open at snapshot |
|---|---|---|---|---|---|---|---|
| m1.5_s0.4 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| m1.5_s0.5 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| m1.5_s0.6 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| m2.0_s0.4 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| m2.0_s0.5 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| m2.0_s0.6 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| m2.5_s0.4 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| m2.5_s0.5 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| m2.5_s0.6 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| gap3_s0.4 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| gap5_s0.4 | — | 0/0 | — | 0 | 0 | No fills observed | — |
| m2.0_s0.5_bookexit | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| straddle_spike | Rule | 1/0 | 26,754.00 | 0 | 0 | No closed losses | — |
| futures_only | Rule | 2/3 | 19,269.25 | 2 | 1 | 09:25:26 25200 CE · -7,364.50 · STOP · best 1.12% · 47s | — |
| random_entry | Rule | 0/1 | -7,579.00 | 1 | 0 | 09:52:41 25200 CE · -7,579.00 · STOP · best 0.27% · 75s | — |
| premium_momentum | Rule | 2/7 | -51,629.50 | 4 | 1 | 09:26:44 25250 CE · -11,212.50 · STOP · best 3.97% · 80s | — |
| m2.0_s0.5_ivinterp | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| m2.0_s0.5_novol | Rule | 1/1 | 23,864.75 | 0 | 1 | 10:23:06 25300 CE · -2,340.00 · TRAIL · best 8.33% · 86s | — |
| m2.0_s0.5_trend | — | 0/0 | — | 0 | 0 | No fills observed | — |
| spot_dc12_t12 | Rule | 2/6 | -6,613.75 | 3 | 0 | 09:31:30 25300 PE · -6,470.75 · TRAIL · best 0.04% · 10s | — |
| spot_dc12_t12_first | Rule | 3/8 | 30,774.25 | 5 | 1 | 10:23:46 25300 CE · -8,508.50 · TRAIL · best 1.41% · 42s | 25300 CE 10:31:33 |
| spot_dc12_t12_1130 | Rule | 2/6 | -6,613.75 | 3 | 0 | 09:31:30 25300 PE · -6,470.75 · TRAIL · best 0.04% · 10s | — |
| spot_dc12_t12_nolock | Rule | 2/6 | -6,613.75 | 3 | 0 | 09:31:30 25300 PE · -6,470.75 · TRAIL · best 0.04% · 10s | — |
| spot_pb45 | Rule | 1/1 | -12,844.00 | 1 | 0 | 10:14:54 25300 PE · -19,747.00 · STOP · best 0.50% · 151s | — |
| spot_dual | Rule | 1/1 | -12,844.00 | 1 | 0 | 10:14:54 25300 PE · -19,747.00 · STOP · best 0.50% · 151s | — |
| spot_dual_rg | Rule | 1/1 | -12,844.00 | 1 | 0 | 10:14:54 25300 PE · -19,747.00 · STOP · best 0.50% · 151s | — |
| spot_dual_lvl | Rule | 1/1 | -8,794.50 | 1 | 0 | 10:14:54 25300 PE · -21,157.50 · STOP · best 0.50% · 151s | — |
| spot_ft_prem10 | Rule | 8/6 | 13,464.75 | 3 | 3 | 10:20:28 25250 CE · -13,013.00 · STOP · best 8.92% · 452s | 25300 CE 10:31:33 |
| spot_orb45 | Rule | 0/1 | -10,296.00 | 1 | 0 | 10:05:26 25300 PE · -10,296.00 · STOP · best 1.34% · 236s | 25250 CE 10:19:47 |
| m2.0_s0.5_d20 | Rule | 1/0 | 25,740.00 | 0 | 0 | No closed losses | — |
| m2.0_s0.5_tvfast | Rule | 1/0 | 33,319.00 | 0 | 0 | No closed losses | — |
| fade_switch | Rule | 4/11 | -34,661.25 | 5 | 2 | 10:13:09 25300 PE · -8,599.50 · STOP · best 2.81% · 125s | 25300 CE 10:29:28 |
| n01_absorb | Rule | 0/1 | -7,114.25 | 1 | 0 | 09:37:36 25200 CE · -7,114.25 · THESIS · best 1.78% · 46s | — |
| n01_release | — | 0/0 | — | 0 | 0 | No fills observed | — |
| n01_ctl_price | Rule | 9/8 | -12,746.50 | 6 | 0 | 09:39:25 25150 CE · -9,080.50 · STOP · best 1.28% · 42s | — |
| n01_ctl_flow | Rule | 3/5 | -11,696.75 | 3 | 0 | 10:05:40 25300 PE · -8,320.00 · STOP · best 2.20% · 223s | — |
| n02_relax | Rule | 6/3 | 4,007.25 | 3 | 0 | 10:18:10 25400 PE · -8,580.00 · STOP · best 0.56% · 45s | 25450 PE 10:31:13 |
| n02_ctl_mr | Rule | 7/12 | -18,297.50 | 5 | 2 | 09:40:56 25300 PE · -7,332.00 · STOP · best 1.06% · 16s | 25450 PE 10:30:56 |
| n06_lead | Rule | 1/1 | 3,042.00 | 1 | 0 | 10:22:21 25400 PE · -8,235.50 · STOP · best 0.08% · 37s | — |
| n06_ctl_breadth | Rule | 7/9 | -11,719.50 | 6 | 3 | 09:42:44 25350 PE · -8,092.50 · STOP · best 0.56% · 158s | — |
| n01_ctl_price_ind | Rule | 9/8 | -12,746.50 | 6 | 0 | 09:39:25 25150 CE · -9,080.50 · STOP · best 1.28% · 42s | — |
| s01_transmit | Rule | 4/7 | -6,604.00 | 7 | 0 | 09:25:07 25300 PE · -8,970.00 · STOP · best 0.53% · 16s | — |
| s01_ctl_cash | Rule | 4/2 | 21,092.50 | 1 | 1 | 09:35:34 25200 CE · -4,485.00 · STOP · best 5.08% · 68s | — |
| s01_ctl_sfut | Rule | 2/1 | 3,932.50 | 1 | 0 | 09:25:32 25200 CE · -3,038.75 · STOP · best 0.00% · 28s | — |
| s03_recruit | Rule | 4/8 | -10,065.25 | 8 | 0 | 10:00:06 25300 PE · -4,790.50 · RECRUITMENT REVERSED · best 0.00% · 11s | — |
| p02_clock | Rule | 14/8 | 16,893.50 | 5 | 1 | 09:39:13 25150 CE · -7,644.00 · STOP · best 3.86% · 53s | — |
| p02_top1 | Rule | 3/6 | -16,295.50 | 5 | 1 | 10:17:22 25350 PE · -6,591.00 · STOP · best 0.08% · 4s | — |
| p02_ctl_mom | Rule | 7/7 | 380.25 | 5 | 0 | 10:24:05 25300 CE · -7,436.00 · STOP · best 0.25% · 26s | 25300 CE 10:30:44 |
| p05_adaptive | Rule | 11/10 | -15,453.75 | 5 | 1 | 09:39:30 25150 CE · -7,686.25 · STOP · best 0.07% · 6s | — |
| apex_edge | Rule | 1/1 | 7,098.00 | 1 | 0 | 10:14:54 25300 PE · -12,324.00 · STOP · best 0.50% · 64s | — |
| edge_gate_only | Rule | 1/1 | -8,794.50 | 1 | 0 | 10:14:54 25300 PE · -21,157.50 · STOP · best 0.50% · 151s | — |
| edge_bracket_only | Rule | 1/1 | 7,098.00 | 1 | 0 | 10:14:54 25300 PE · -12,324.00 · STOP · best 0.50% · 64s | — |
| edge_breakout | Rule | 0/3 | -25,727.00 | 3 | 0 | 09:31:30 25300 PE · -9,795.50 · STOP · best 0.04% · 151s | — |
| edge_gate_trail | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| lvl_trail | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| lvl_trail_re | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| lvl_trail_rx | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| lvl_trail_rx_c10 | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| lvl_trail_rx_be | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| lvl_trail_be | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_d46 | Rule | 1/1 | 3,646.50 | 1 | 0 | 10:14:54 25250 PE · -12,012.00 · STOP · best 0.55% · 62s | — |
| t28_gap | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_dur20 | Rule | 0/1 | -10,013.25 | 1 | 0 | 10:14:54 25300 PE · -10,013.25 · STOP · best 0.50% · 64s | — |
| t28_ts | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_fill | Rule | 3/6 | -13,432.25 | 4 | 0 | 10:15:01 25300 PE · -10,101.00 · STOP · best 1.62% · 59s | — |
| t28_core | Rule | 0/1 | -10,296.00 | 1 | 0 | 10:14:54 25250 PE · -10,296.00 · STOP · best 0.55% · 62s | — |
| t28_core_fill | Rule | 4/7 | -17,468.75 | 3 | 1 | 10:14:56 25250 PE · -8,736.00 · STOP · best 0.30% · 57s | — |
| t28_all | Rule | 4/7 | -17,468.75 | 3 | 1 | 10:14:56 25250 PE · -8,736.00 · STOP · best 0.30% · 57s | — |
| t28_d46_fill | Rule | 5/6 | 3,510.00 | 3 | 0 | 10:14:56 25250 PE · -10,920.00 · STOP · best 0.30% · 57s | — |
| t28_gap_ts | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_ivfall | — | 0/0 | — | 0 | 0 | No fills observed | — |
| t28_bidpile | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_st20 | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_nohigh | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_req | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_cheap | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_cheapK | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_fwd | Rule | 1/1 | 1,511.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_mh15 | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| t28_tt8 | Rule | 1/1 | 809.25 | 1 | 0 | 10:14:54 25300 PE · -11,553.75 · STOP · best 0.50% · 64s | — |
| c20_8x | — | 0/0 | — | 0 | 0 | No fills observed | — |
| c20_9x | — | 0/0 | — | 0 | 0 | No fills observed | — |
| c20_9t | — | 0/0 | — | 0 | 0 | No fills observed | — |
| c20_9v | — | 0/0 | — | 0 | 0 | No fills observed | — |
| c20_9e | — | 0/0 | — | 0 | 0 | No fills observed | — |
| c20_9h | — | 0/0 | — | 0 | 0 | No fills observed | — |
| c20_9s | — | 0/0 | — | 0 | 0 | No fills observed | — |
| c20_9y | — | 0/0 | — | 0 | 0 | No fills observed | — |
| spot_dc12_t12_r002 | — | 0/0 | — | 0 | 0 | No fills observed | — |
| spot_pb45_r002 | — | 0/0 | — | 0 | 0 | No fills observed | — |
| spot_orb45_r002 | — | 0/0 | — | 0 | 0 | No fills observed | — |
| m1.5_s0.4_r002 | — | 0/0 | — | 0 | 0 | No fills observed | — |
| gap3_s0.4_r002 | — | 0/0 | — | 0 | 0 | No fills observed | — |
| fade_switch_r002 | Rule | 2/5 | -18,281.25 | 2 | 0 | 10:13:09 25300 PE · -10,510.50 · STOP · best 2.81% · 125s | — |
| c20_9x_r002 | — | 0/0 | — | 0 | 0 | No fills observed | — |
| spot_dc12_t12_first_r003 | Rule | 3/7 | 36,429.25 | 4 | 1 | 10:23:46 25300 CE · -9,009.00 · TRAIL · best 1.41% · 42s | 25300 CE 10:31:33 |
| spot_orb45_r003 | Rule | 0/1 | -10,296.00 | 1 | 0 | 10:05:26 25300 PE · -10,296.00 · STOP · best 1.34% · 236s | 25250 CE 10:19:47 |
| m1.5_s0.4_r003 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| gap3_s0.4_r003 | Rule | 1/0 | 23,595.00 | 0 | 0 | No closed losses | — |
| c20_9x_r004 | — | 0/0 | — | 0 | 0 | No fills observed | — |
| spot_orb45_r005 | Rule | 0/1 | -10,296.00 | 1 | 0 | 10:05:26 25300 PE · -10,296.00 · STOP · best 1.34% · 236s | 25250 CE 10:19:47 |
| conductor | Net | 1/2 | -9,128.71 | 2 | 0 | 10:14:54 25300 PE · -13,687.83 · STOP · best 0.50% · 64s | 25250 CE 10:19:47 |
| fx_c20_9y | — | 0/0 | — | 0 | 0 | No fills observed | — |
| fr_c20_9y | — | 0/0 | — | 0 | 0 | No fills observed | — |
| rx_c20_9y | — | 0/0 | — | 0 | 0 | No fills observed | — |
| tp_c20_9y | — | 0/0 | — | 0 | 0 | No fills observed | — |
| pgb_c20_9y | — | 0/0 | — | 0 | 0 | No fills observed | — |
| pm_c20_9y | — | 0/0 | — | 0 | 0 | No fills observed | — |
| conductor_sl | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_wp60 | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| thr_sis | Rule | 5/3 | 11,089.00 | 1 | 1 | 10:10:20 25250 PE · -16,971.50 · COUNCIL SL · best 2.18% · 276s | 25300 CE 10:29:02 |
| thr_hw | Rule | 4/4 | -19,444.75 | 1 | 3 | 09:52:21 25250 CE · -15,496.00 · COUNCIL SL · best 4.46% · 115s | — |
| st15_c20_9y | — | 0/0 | — | 0 | 0 | No fills observed | — |
| conductor_d1 | Net | 7/4 | 36,060.36 | 1 | 1 | 10:10:20 25250 PE · -21,564.57 · COUNCIL SL · best 2.18% · 276s | 25300 CE 10:29:02 |
| fade20 | Rule | 0/1 | -1,816.75 | 0 | 1 | 10:21:00 25400 PE · -1,816.75 · COUNCIL BE_LOCK · best 9.07% · 120s | — |
| fade60 | — | 0/0 | — | 0 | 0 | No fills observed | — |
| conductor_fd | Net | 3/1 | 20,708.51 | 0 | 1 | 10:02:01 25250 PE · -28,553.06 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| orbfade | Rule | 1/0 | 14,651.00 | 0 | 0 | No closed losses | — |
| conductor_fo | Net | 0/1 | -564.46 | 0 | 1 | 10:21:00 25400 PE · -564.46 · COUNCIL BE_LOCK · best 9.07% · 120s | — |
| fade60x | — | 0/0 | — | 0 | 0 | No fills observed | — |
| fade3x | — | 0/0 | — | 0 | 0 | No fills observed | — |
| conductor_xs | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_rt | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| lw_c20_9y | — | 0/0 | — | 0 | 0 | No fills observed | — |
| conductor_v1 | — | 0/0 | — | 0 | 0 | No fills observed | — |
| conductor_candidate | — | 0/0 | — | 0 | 0 | No fills observed | — |
| ts_c20_9y | — | 0/0 | — | 0 | 0 | No fills observed | — |
| conductor_m | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_g1 | Net | 1/1 | 1,370.12 | 1 | 0 | 10:14:54 25300 PE · -14,662.16 · STOP · best 0.50% · 64s | — |
| conductor_g2 | Net | 1/1 | 1,370.12 | 1 | 0 | 10:14:54 25300 PE · -14,662.16 · STOP · best 0.50% · 64s | — |
| conductor_g3 | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_g4 | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_f1 | Net | 3/2 | -4,066.69 | 1 | 1 | 10:02:01 25250 PE · -23,358.95 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_f2 | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_f3 | Net | 3/4 | -20,957.32 | 3 | 1 | 10:02:01 25250 PE · -20,765.14 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_f4 | Net | 2/3 | -15,062.49 | 1 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_f5 | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_f6 | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_ts | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_alt | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| sq_expand | — | 0/0 | — | 0 | 0 | No fills observed | — |
| rev_fbreak | Rule | 0/2 | -25,106.25 | 2 | 0 | 10:22:03 25400 PE · -12,870.00 · COUNCIL SL · best 1.21% · 104s | — |
| ch_break | Rule | 2/1 | 3,555.50 | 1 | 0 | 09:37:49 25250 CE · -14,868.75 · COUNCIL SL · best 1.54% · 57s | — |
| adv_expand | Rule | 1/2 | -29,354.00 | 0 | 1 | 09:20:55 25250 PE · -16,867.50 · COUNCIL SL · best 7.15% · 873s | — |
| conductor_f7 | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_f8 | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_nd | Net | 3/5 | -12,964.47 | 3 | 0 | 10:23:53 25300 CE · -8,330.40 · STOP · best 2.15% · 41s | — |
| conductor_rg | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_av | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_cy | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_p1 | Net | 3/5 | -34,250.53 | 4 | 1 | 10:02:01 25250 PE · -18,171.33 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_fl | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_c9s | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_cxe | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_four | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_alpha | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | — |
| conductor_s17 | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | — |
| conductor_pf | Net | 1/3 | -22,160.44 | 2 | 1 | 10:14:54 25300 PE · -11,739.17 · STOP · best 0.50% · 64s | — |
| conductor_p4 | Net | 2/1 | -5,807.78 | 0 | 1 | 10:02:01 25250 PE · -22,062.04 · COUNCIL SL · best 5.94% · 775s | 25250 CE 10:19:47 |
| conductor_pp | Net | 1/2 | -9,128.71 | 2 | 0 | 10:14:54 25300 PE · -13,687.83 · STOP · best 0.50% · 64s | 25250 CE 10:19:47 |
| conductor_pl | Net | 1/2 | -9,128.71 | 2 | 0 | 10:14:54 25300 PE · -13,687.83 · STOP · best 0.50% · 64s | 25250 CE 10:19:47 |
| mem_brk | Rule | 0/1 | -11,602.50 | 0 | 1 | 09:20:00 25250 PE · -11,602.50 · COUNCIL MEMORY BREAK stop: bid 88.05 is 10 % under 98.40 · best 5.18% · 323s | — |
| itm_vw | — | 0/0 | — | 0 | 0 | No fills observed | — |
| ec_noise_brk | Rule | 1/1 | -4,904.25 | 1 | 0 | 10:02:01 25250 PE · -6,581.25 · COUNCIL EARLY_CUT · best 0.00% · 62s | — |
| noise_brk | Rule | 1/1 | -16,701.75 | 0 | 1 | 10:02:01 25250 PE · -18,378.75 · COUNCIL SL · best 5.94% · 775s | — |
| summit_turn | — | 0/0 | — | 0 | 0 | No fills observed | — |
| trial_summit | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | — |
| trial_plan_pressure | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | — |
| trial_entry | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | — |
| conductor_y23 | Net | 1/1 | -19,246.26 | 0 | 1 | 10:02:01 25250 PE · -19,468.24 · COUNCIL SL · best 5.94% · 775s | — |
| RAW | — | 0/0 | — | 0 | 0 | No fills observed | — |

## Coverage and dashboard corrections

The engine recorded an opening stale-quote guard at 09:15, a feed interruption at 09:45:05 and another at 10:32:35, with entry permission restored at 10:33:07. Shadow 24 reported two outages and two steps over one second. Despite zero recorded comparison gaps, recorder drops, packet errors and torn reads, these observations rule out claiming uninterrupted coverage. The handoff had already crossed its budget 119 times. A previous pre-open measurement cannot describe this load.

[The card](../apex/static/live-card.js) explicitly kept the prior purchase's score until another signal. An additional 60-second sold status existed in [the trade view](../apex/static/app.js). The card now separates the sale receipt and current candidate immediately and refuses to borrow a stale held score. Current premium extrema come from the position and observations of that purchase. The lock status uses the engine state. [The header](../apex/static/index.html) now has futures LTP and strike-specific ATM CE and PE premiums. The daily S/R record is visible outside the closed evidence fold. The 09:15–15:00 eligibility rules and score calculation are unchanged.

At 8,271 eligible observer readings, the high was **+56.41 at 09:15:32.653** with spot **25,261.05** and futures **25,322.00**. The low was **−36.91 at 09:18:32.197** with spot **25,216.20** and futures **25,279.40**. These are signed Nifty-direction records, not the percentage chance of a bounce.

The offline checks exercised 50 live-card cases and 13 trade-view cases, the saved S/R record, ATM rollover, an unavailable put and futures last-trade fallback. The open Chrome window could not be read through accessibility, so visual layout and refresh behavior in that specific live tab remain unverified. The dashboard code applies on the next load. No live tab or engine was restarted.
