# ApexOptions — learning report (2027-01-01)

Unit: return on premium per trade, % (all-in sizing). Day = log growth of the compounded trades, 100·Σln(1+r).

## Scoreboard — champion `conductor`
215 trades since 2026-11-09, Σ +170.2 %. GO line 1266.9, KILL line -292.2 → **KILL — limit reached, nothing changed (record-only)**. Observed sd 16.7 % vs assumed 30 %.

### Observers (report only — they change no decision; owner items O-8 / O-9)

- Champion #6 since registration (2026-10-17); evening looks: 37 for this champion, 51 since registration. Every new champion and every look is another chance at a false GO.
- Wald lines with the observed sd 16.7 % (assumed 30 %): GO 579.3, KILL 94.3 → would be **KILL**.
- SPRT on per-trade 100·ln(1+r): Σ -81.2 (mean -0.38/trade) vs GO 1266.9 / KILL -292.2 → would be **KILL**.
- Betting e-value against "mean ≤ 0" (returns clipped to [−100, +300] %, λ mixture 0.05, 0.1, 0.2, 0.4, 0.8): **1.10** — ≥ 20 would reject at 5 % under any number of looks.

Day-level conditions for GO (§9.2; not wired into GO — owner item O-8e). Day = Σ ret% of the champion's trades since it took over; ≥ 1 trend day is not measured here:

- [x] ≥ 15 sessions (37)
- [x] ≥ 2 expiry days (8)
- [x] every leave-one-day-out mean > 0
- [x] total > 0 with the best day dropped
- [ ] no single day > 40 % of the total
- [x] ≥ 50 % of days net-green
- [ ] beats every control (0/3)

## Challengers (daily return vs champion since it took over; one-sided α 0.0003 each, 166 challengers; 2 passing evenings in a row to promote)

| variant | days | mean diff/day % | t | t needed | LODO | passing evenings |
|---|---|---|---|---|---|---|
| m1.5_s0.4 | 37 | +1.64 | 0.27 | 3.76 | no | 0 |
| m1.5_s0.5 | 37 | +2.80 | 0.48 | 3.76 | no | 0 |
| m1.5_s0.6 | 37 | +3.31 | 0.54 | 3.76 | yes | 0 |
| m2.0_s0.4 | 37 | +1.64 | 0.27 | 3.76 | no | 0 |
| m2.0_s0.5 | 37 | +2.80 | 0.48 | 3.76 | no | 0 |
| m2.0_s0.6 | 37 | +3.31 | 0.54 | 3.76 | yes | 0 |
| m2.5_s0.4 | 37 | +1.72 | 0.28 | 3.76 | no | 0 |
| m2.5_s0.5 | 37 | +2.80 | 0.48 | 3.76 | no | 0 |
| m2.5_s0.6 | 37 | +3.31 | 0.54 | 3.76 | yes | 0 |
| gap3_s0.4 | 37 | +3.00 | 0.48 | 3.76 | yes | 0 |
| gap5_s0.4 | 37 | +2.03 | 0.33 | 3.76 | no | 0 |
| m2.0_s0.5_bookexit | 37 | +2.98 | 0.48 | 3.76 | yes | 0 |
| straddle_spike | 37 | +1.73 | 0.25 | 3.76 | no | 0 |
| m2.0_s0.5_ivinterp | 37 | +2.80 | 0.48 | 3.76 | no | 0 |
| m2.0_s0.5_novol | 37 | +1.44 | 0.25 | 3.76 | no | 0 |
| m2.0_s0.5_trend | 37 | +3.39 | 0.58 | 3.76 | yes | 0 |
| spot_dc12_t12 | 37 | +1.61 | 0.21 | 3.76 | no | 0 |
| spot_dc12_t12_first | 37 | -12.15 | -1.81 | 3.76 | no | 0 |
| spot_dc12_t12_1130 | 37 | -3.45 | -0.51 | 3.76 | no | 0 |
| spot_dc12_t12_nolock | 37 | -1.08 | -0.14 | 3.76 | no | 0 |
| spot_pb45 | 37 | -9.09 | -0.93 | 3.76 | no | 0 |
| spot_dual | 37 | -3.47 | -0.42 | 3.76 | no | 0 |
| spot_dual_rg | 37 | -0.71 | -0.09 | 3.76 | no | 0 |
| spot_dual_lvl | 37 | -1.20 | -0.16 | 3.76 | no | 0 |
| spot_ft_prem10 | 37 | -9.67 | -1.07 | 3.76 | no | 0 |
| spot_orb45 | 37 | +2.88 | 0.47 | 3.76 | no | 0 |
| m2.0_s0.5_d20 | 37 | +1.57 | 0.25 | 3.76 | no | 0 |
| m2.0_s0.5_tvfast | 37 | +2.92 | 0.49 | 3.76 | yes | 0 |
| fade_switch | 37 | -1.30 | -0.15 | 3.76 | no | 0 |
| n01_absorb | 36 | +1.13 | 0.16 | 3.77 | no | 0 |
| n01_release | 36 | +3.76 | 0.60 | 3.77 | yes | 0 |
| n01_ctl_price | 36 | -20.40 | -2.24 | 3.77 | no | 0 |
| n01_ctl_flow | 36 | -1.08 | -0.18 | 3.77 | no | 0 |
| n02_relax | 36 | +3.74 | 0.52 | 3.77 | yes | 0 |
| n02_ctl_mr | 36 | +4.80 | 0.60 | 3.77 | yes | 0 |
| n06_lead | 36 | +3.02 | 0.50 | 3.77 | yes | 0 |
| n06_ctl_breadth | 36 | -30.52 | -2.28 | 3.77 | no | 0 |
| n01_ctl_price_ind | 36 | -19.63 | -2.16 | 3.77 | no | 0 |
| s01_transmit | 36 | +0.69 | 0.10 | 3.77 | no | 0 |
| s01_ctl_cash | 36 | +3.95 | 0.57 | 3.77 | yes | 0 |
| s01_ctl_sfut | 36 | +2.13 | 0.36 | 3.77 | no | 0 |
| s03_recruit | 36 | -2.46 | -0.33 | 3.77 | no | 0 |
| p02_clock | 36 | +3.77 | 0.45 | 3.77 | no | 0 |
| p02_top1 | 36 | +2.26 | 0.39 | 3.77 | no | 0 |
| p02_ctl_mom | 36 | -0.98 | -0.12 | 3.77 | no | 0 |
| p05_adaptive | 36 | +4.94 | 0.64 | 3.77 | yes | 0 |
| apex_edge | 37 | +8.45 | 1.32 | 3.76 | yes | 0 |
| edge_gate_only | 37 | -0.43 | -0.06 | 3.76 | no | 0 |
| edge_bracket_only | 37 | +7.24 | 1.12 | 3.76 | yes | 0 |
| edge_breakout | 37 | +1.81 | 0.24 | 3.76 | no | 0 |
| edge_gate_trail | 37 | +1.76 | 0.26 | 3.76 | no | 0 |
| lvl_trail | 37 | -0.34 | -0.05 | 3.76 | no | 0 |
| lvl_trail_re | 37 | -1.94 | -0.27 | 3.76 | no | 0 |
| lvl_trail_rx | 37 | -1.48 | -0.20 | 3.76 | no | 0 |
| lvl_trail_rx_c10 | 37 | -0.49 | -0.07 | 3.76 | no | 0 |
| lvl_trail_rx_be | 37 | -0.69 | -0.10 | 3.76 | no | 0 |
| lvl_trail_be | 37 | +0.45 | 0.07 | 3.76 | no | 0 |
| t28_d46 | 37 | -3.34 | -0.46 | 3.76 | no | 0 |
| t28_gap | 37 | -2.26 | -0.31 | 3.76 | no | 0 |
| t28_dur20 | 37 | -3.16 | -0.45 | 3.76 | no | 0 |
| t28_ts | 37 | -0.81 | -0.11 | 3.76 | no | 0 |
| t28_fill | 37 | +6.57 | 0.73 | 3.76 | yes | 0 |
| t28_core | 37 | -4.36 | -0.61 | 3.76 | no | 0 |
| t28_core_fill | 37 | -3.85 | -0.44 | 3.76 | no | 0 |
| t28_all | 37 | -4.07 | -0.48 | 3.76 | no | 0 |
| t28_d46_fill | 37 | -1.77 | -0.20 | 3.76 | no | 0 |
| t28_gap_ts | 37 | -1.13 | -0.16 | 3.76 | no | 0 |
| t28_ivfall | 37 | -0.38 | -0.05 | 3.76 | no | 0 |
| t28_bidpile | 37 | -2.64 | -0.38 | 3.76 | no | 0 |
| t28_st20 | 37 | -2.42 | -0.33 | 3.76 | no | 0 |
| t28_nohigh | 37 | +0.36 | 0.05 | 3.76 | no | 0 |
| t28_req | 37 | -0.64 | -0.09 | 3.76 | no | 0 |
| t28_cheap | 37 | -0.01 | -0.00 | 3.76 | no | 0 |
| t28_cheapK | 37 | -1.41 | -0.19 | 3.76 | no | 0 |
| t28_fwd | 37 | -4.89 | -0.69 | 3.76 | no | 0 |
| t28_mh15 | 37 | +0.62 | 0.09 | 3.76 | no | 0 |
| t28_tt8 | 37 | +0.76 | 0.11 | 3.76 | no | 0 |
| c20_8x | 37 | -1.32 | -0.21 | 3.76 | no | 0 |
| c20_9x | 37 | +0.90 | 0.16 | 3.76 | no | 0 |
| c20_9t | 37 | +0.00 | 0.00 | 3.76 | no | 0 |
| c20_9v | 37 | +0.33 | 0.06 | 3.76 | no | 0 |
| c20_9e | 37 | -4.04 | -0.57 | 3.76 | no | 0 |
| c20_9h | 37 | -1.72 | -0.28 | 3.76 | no | 0 |
| c20_9s | 37 | +0.85 | 0.16 | 3.76 | no | 0 |
| c20_9y | 37 | +2.44 | 0.47 | 3.76 | no | 0 |
| spot_dc12_t12_r002 | 37 | +6.12 | 0.88 | 3.76 | yes | 0 |
| spot_pb45_r002 | 37 | -0.04 | -0.00 | 3.76 | no | 0 |
| spot_orb45_r002 | 37 | +3.59 | 0.61 | 3.76 | yes | 0 |
| m1.5_s0.4_r002 | 37 | +2.22 | 0.36 | 3.76 | no | 0 |
| gap3_s0.4_r002 | 37 | +2.74 | 0.44 | 3.76 | no | 0 |
| fade_switch_r002 | 37 | +3.97 | 0.46 | 3.76 | yes | 0 |
| c20_9x_r002 | 37 | +3.03 | 0.56 | 3.76 | yes | 0 |
| spot_dc12_t12_first_r003 | 37 | -12.46 | -1.76 | 3.76 | no | 0 |
| spot_orb45_r003 | 37 | +3.58 | 0.60 | 3.76 | yes | 0 |
| m1.5_s0.4_r003 | 37 | +1.66 | 0.28 | 3.76 | no | 0 |
| gap3_s0.4_r003 | 37 | +3.00 | 0.48 | 3.76 | yes | 0 |
| c20_9x_r004 | 37 | +2.78 | 0.49 | 3.76 | no | 0 |
| spot_orb45_r005 | 37 | +2.88 | 0.47 | 3.76 | no | 0 |
| fx_c20_9y | 36 | +1.19 | 0.20 | 3.77 | no | 0 |
| fr_c20_9y | 36 | +2.33 | 0.42 | 3.77 | no | 0 |
| rx_c20_9y | 35 | +3.55 | 0.66 | 3.78 | yes | 0 |
| tp_c20_9y | 33 | +3.50 | 0.58 | 3.81 | yes | 0 |
| pgb_c20_9y | 33 | +4.09 | 0.72 | 3.81 | yes | 0 |
| pm_c20_9y | 33 | +5.80 | 1.11 | 3.81 | yes | 0 |
| conductor_sl | 33 | -2.09 | -0.47 | 3.81 | no | 0 |
| conductor_wp60 | 33 | +0.24 | 0.04 | 3.81 | no | 0 |
| thr_sis | 33 | -7.07 | -0.96 | 3.81 | no | 0 |
| thr_hw | 33 | -2.19 | -0.28 | 3.81 | no | 0 |
| st15_c20_9y | 33 | +1.28 | 0.23 | 3.81 | no | 0 |
| conductor_d1 | 33 | -11.13 | -2.26 | 3.81 | no | 0 |
| fade20 | 33 | +2.70 | 0.40 | 3.81 | no | 0 |
| fade60 | 33 | +1.42 | 0.21 | 3.81 | no | 0 |
| conductor_fd | 33 | +0.23 | 0.05 | 3.81 | no | 0 |
| orbfade | 33 | +5.69 | 0.79 | 3.81 | yes | 0 |
| conductor_fo | 33 | +0.50 | 0.07 | 3.81 | no | 0 |
| fade60x | 33 | +4.32 | 0.66 | 3.81 | yes | 0 |
| fade3x | 33 | +2.11 | 0.28 | 3.81 | no | 0 |
| conductor_xs | 33 | -2.06 | -0.50 | 3.81 | no | 0 |
| conductor_rt | 33 | -1.39 | -0.32 | 3.81 | no | 0 |
| lw_c20_9y | 33 | +3.90 | 0.69 | 3.81 | yes | 0 |
| conductor_v1 | 32 | +0.48 | 0.07 | 3.82 | no | 0 |
| conductor_candidate | 32 | +0.60 | 0.10 | 3.82 | no | 0 |
| ts_c20_9y | 32 | +0.51 | 0.08 | 3.82 | no | 0 |
| conductor_m | 32 | -2.12 | -0.50 | 3.82 | no | 0 |
| conductor_g1 | 32 | -1.87 | -0.42 | 3.82 | no | 0 |
| conductor_g2 | 32 | -5.52 | -0.87 | 3.82 | no | 0 |
| conductor_g3 | 32 | -2.94 | -0.61 | 3.82 | no | 0 |
| conductor_g4 | 32 | +1.07 | 0.22 | 3.82 | no | 0 |
| conductor_f1 | 32 | -4.18 | -0.87 | 3.82 | no | 0 |
| conductor_f2 | 32 | -2.12 | -0.50 | 3.82 | no | 0 |
| conductor_f3 | 32 | -0.29 | -0.06 | 3.82 | no | 0 |
| conductor_f4 | 32 | -2.42 | -0.48 | 3.82 | no | 0 |
| conductor_f5 | 32 | -2.14 | -0.45 | 3.82 | no | 0 |
| conductor_f6 | 32 | -1.21 | -0.28 | 3.82 | no | 0 |
| conductor_ts | 32 | +1.87 | 0.33 | 3.82 | no | 0 |
| conductor_alt | 32 | -1.51 | -0.34 | 3.82 | no | 0 |
| sq_expand | 32 | +6.94 | 1.09 | 3.82 | yes | 0 |
| rev_fbreak | 32 | +3.17 | 0.42 | 3.82 | no | 0 |
| ch_break | 31 | +5.98 | 0.86 | 3.83 | yes | 0 |
| adv_expand | 28 | -9.17 | -0.92 | 3.88 | no | 0 |
| conductor_f7 | 32 | -1.00 | -0.22 | 3.82 | no | 0 |
| conductor_f8 | 32 | -1.83 | -0.38 | 3.82 | no | 0 |
| conductor_nd | 28 | +5.06 | 0.55 | 3.88 | yes | 0 |
| conductor_rg | 28 | +3.37 | 0.78 | 3.88 | yes | 0 |
| conductor_av | 19 | +7.25 | 1.07 | 4.15 | yes | 0 |
| conductor_cy | 14 | +3.05 | 0.43 | 4.50 | no | 0 |
| conductor_p1 | 14 | -1.36 | -0.16 | 4.50 | no | 0 |
| conductor_fl | 14 | -0.26 | -0.05 | 4.50 | no | 0 |
| conductor_c9s | 14 | -0.45 | -0.07 | 4.50 | no | 0 |
| conductor_cxe | 12 | +1.86 | 0.23 | 4.75 | no | 0 |
| conductor_four | 12 | +2.75 | 0.34 | 4.75 | no | 0 |
| conductor_alpha | 12 | -10.57 | -0.65 | 4.75 | no | 0 |
| conductor_s17 | 10 | -17.42 | -1.05 | 5.15 | no | 0 |
| conductor_pf | 6 | -18.22 | -4.45 | 7.66 | no | 0 |
| conductor_p4 | 6 | -8.30 | -0.82 | 7.66 | no | 0 |
| conductor_pp | 6 | +3.35 | 1.74 | 7.66 | yes | 0 |
| conductor_pl | 5 | +0.00 | 0.00 | 9.82 | no | 0 |
| conductor_ee | 2 | +16.30 | 0.46 | 50.00 | no | 0 |
| conductor_e50 | 2 | +16.30 | 0.46 | 50.00 | no | 0 |
| conductor_cp | 2 | +2.30 | 3.68 | 50.00 | no | 0 |
| mem_brk | 11 | +4.04 | 0.42 | 4.92 | no | 0 |
| mem_day | 2 | +22.52 | 0.54 | 50.00 | no | 0 |
| itm_vw | 19 | -0.62 | -0.06 | 4.15 | no | 0 |
| ec_noise_brk | 14 | +1.58 | 0.22 | 4.50 | no | 0 |
| noise_brk | 22 | +0.74 | 0.12 | 4.03 | no | 0 |
| conductor_y23 | 6 | -20.45 | -0.82 | 7.66 | no | 0 |

Champion `conductor` reached the KILL line. With decisions on it would be replaced by `t28_fill` (best surviving record). Record-only: the champion and its scoreboard stay as they are.

## Controls (current champion minus control, daily return % since registration; the champion must beat these)

| control | days | champion ahead by %/day | t | t needed | verdict |
|---|---|---|---|---|---|
| futures_only | 44 | +5.24 | 0.99 | 2.20 | not distinguishable yet |
| random_entry | 44 | +11.14 | 2.03 | 2.20 | not distinguishable yet |
| premium_momentum | 44 | +32.13 | 3.17 | 2.20 | champion beats it |

## Advisors (screen: would-have vetoes on the ungated champion; decision: the gated book)

| advisor | trades | vetoed | mean all % | mean kept % | gain/trade % | top-winners vetoed | LODO | status |
|---|---|---|---|---|---|---|---|---|
| iv_late | 327 | 1 | +0.98 | +0.99 | +0.00 | 0% | no | advisory |
| room | 327 | 30 | +0.98 | +0.74 | -0.24 | 10% | no | advisory |
| coherence | 327 | 231 | +0.98 | -0.14 | -1.13 | 77% | no | advisory |
| force | 327 | 16 | +0.98 | +1.14 | +0.16 | 5% | no | advisory |
| episode | 327 | 5 | +0.98 | +0.76 | -0.22 | 4% | no | advisory |
| book | 327 | 114 | +0.98 | +0.48 | -0.51 | 35% | no | advisory |
| premium | 327 | 66 | +0.98 | +1.33 | +0.35 | 14% | no | advisory |
| quiet | 327 | 0 | +0.98 | +0.98 | +0.00 | 0% | no | advisory |
| bank | 327 | 56 | +0.98 | +0.86 | -0.12 | 19% | no | advisory |
| event | 327 | 5 | +0.98 | +1.09 | +0.11 | 1% | no | advisory |
| gamma_leg | 327 | 3 | +0.98 | +1.01 | +0.03 | 1% | no | advisory |
| gex_room | 327 | 129 | +0.98 | +1.30 | +0.31 | 35% | no | advisory |
| regime | 327 | 204 | +0.98 | +2.27 | +1.29 | 60% | no | advisory |

## Trades by regime at entry

| book | regime | trades | mean return % | win rate |
|---|---|---|---|---|
| t28_fill | BREAKOUT | 24 | -0.96 | 33% |
| t28_fill | COMPRESSION | 93 | +3.15 | 53% |
| t28_fill | DIRECTIONAL | 221 | -0.61 | 38% |
| t28_fill | EXHAUSTION | 56 | +0.54 | 50% |
| t28_fill | RANGE | 77 | -0.42 | 36% |
| t28_fill | UNCERTAIN | 129 | +1.54 | 49% |
| t28_fill | WARMING | 52 | +2.14 | 52% |
| RAW | BREAKOUT | 10 | -7.33 | 20% |
| RAW | COMPRESSION | 54 | -2.13 | 28% |
| RAW | DIRECTIONAL | 109 | +4.01 | 50% |
| RAW | EXHAUSTION | 5 | -3.46 | 20% |
| RAW | RANGE | 58 | +0.47 | 52% |
| RAW | UNCERTAIN | 64 | -0.20 | 42% |
| RAW | WARMING | 27 | +2.79 | 56% |


## Candidates (every impulse that reached the champion's m*, taken or not)

Hit = futures reached +1R (the champion's d*) before −1R within 15 min. Option +5m = the would-be contract's return on premium 5 min later, mean.

283 candidate(s) inside a feed-defect window are quarantined (D-101) and not counted below.

No candidates recorded yet.


## Closing Auction Session test (D-094) — study only, not evidence

Entries allowed until 15:30, flatten 15:40. The heavyweights stop printing when the auction starts (15:15 until 4 Dec 2026, 15:30 from 7 Dec), so synchrony is blind in this window.

| book | trades | mean ret % | win | worst / best % | TIME exits | entered in |
|---|---|---|---|---|---|---|
| fade_switch | 3 | +3.38 | 100% | +0.4 / +6.1 | 0 | CAS-ENTRY 3 |
| futures_only | 1 | +2.07 | 100% | +2.1 / +2.1 | 0 | CAS-ENTRY 1 |
| random_entry | 3 | +0.86 | 67% | -3.1 / +4.2 | 1 | CAS-ENTRY 3 |
| spot_dc12_t12 | 1 | +0.49 | 100% | +0.5 / +0.5 | 0 | CAS-ENTRY 1 |
| spot_dc12_t12_1130 | 1 | +0.49 | 100% | +0.5 / +0.5 | 0 | CAS-ENTRY 1 |
| spot_dc12_t12_first | 3 | -0.76 | 33% | -1.9 / +0.2 | 0 | CAS-ENTRY 3 |
| spot_dc12_t12_nolock | 1 | +0.49 | 100% | +0.5 / +0.5 | 0 | CAS-ENTRY 1 |
| spot_ft_prem10 | 3 | -1.38 | 33% | -4.2 / +0.0 | 1 | CAS-ENTRY 3 |

## Quarantined evidence (D-101) — kept on file, NOT counted anywhere above

- 2026-10-19: defect window(s) whole session (declared) — trades entered inside are excluded for every book.

| day | book | time in-out | contract | entry → exit | recorded ret % | why |
|---|---|---|---|---|---|---|
| 2026-10-19 | RAW | 09:44:11-09:44:34 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | RAW | 12:53:10-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 105.3 → 101.95 | -3.18 | whole session declared defective |
| 2026-10-19 | RAW | 12:53:41-12:54:10 | NIFTY|OPT|2026-10-19|22850|CE | 92.25 → 86.85 | -5.85 | whole session declared defective |
| 2026-10-19 | RAW | 12:54:22-12:54:42 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 110.35 | -1.78 | whole session declared defective |
| 2026-10-19 | RAW | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | RAW | 13:05:29-13:07:16 | NIFTY|OPT|2026-10-27|23000|PE | 203.85 → 198.6 | -2.58 | whole session declared defective |
| 2026-10-19 | RAW | 13:12:54-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 81.55 → 80.0 | -1.90 | whole session declared defective |
| 2026-10-19 | RAW | 13:17:10-13:17:43 | NIFTY|OPT|2026-10-19|22950|PE | 75.15 → 73.0 | -2.86 | whole session declared defective |
| 2026-10-19 | RAW | 13:17:44-13:17:52 | NIFTY|OPT|2026-10-19|22850|CE | 78.3 → 72.55 | -7.34 | whole session declared defective |
| 2026-10-19 | RAW | 13:17:57-13:20:47 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 88.3 | +8.88 | whole session declared defective |
| 2026-10-19 | RAW | 13:20:47-13:22:56 | NIFTY|OPT|2026-10-19|22800|CE | 98.7 → 91.5 | -7.29 | whole session declared defective |
| 2026-10-19 | RAW | 13:25:02-13:25:57 | NIFTY|OPT|2026-10-19|22900|PE | 75.25 → 64.5 | -14.29 | whole session declared defective |
| 2026-10-19 | RAW | 13:25:57-13:27:18 | NIFTY|OPT|2026-10-19|22800|CE | 85.2 → 79.0 | -7.28 | whole session declared defective |
| 2026-10-19 | RAW | 13:27:19-13:35:15 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 64.65 | -10.95 | whole session declared defective |
| 2026-10-19 | RAW | 13:42:11-13:42:23 | NIFTY|OPT|2026-10-19|22800|CE | 98.8 → 93.15 | -5.72 | whole session declared defective |
| 2026-10-19 | RAW | 13:42:23-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.25 → 90.0 | +0.84 | whole session declared defective |
| 2026-10-19 | RAW | 13:42:44-13:42:49 | NIFTY|OPT|2026-10-19|22800|CE | 93.25 → 90.15 | -3.32 | whole session declared defective |
| 2026-10-19 | RAW | 13:42:49-13:45:10 | NIFTY|OPT|2026-10-19|22950|PE | 93.1 → 108.25 | +16.27 | whole session declared defective |
| 2026-10-19 | RAW | 13:49:43-13:50:29 | NIFTY|OPT|2026-10-19|22800|CE | 83.45 → 75.65 | -9.35 | whole session declared defective |
| 2026-10-19 | RAW | 14:22:13-14:24:43 | NIFTY|OPT|2026-10-19|22800|CE | 73.3 → 62.7 | -14.46 | whole session declared defective |
| 2026-10-19 | futures_only | 09:28:15-09:29:19 | NIFTY|OPT|2026-10-19|23200|PE | 238.15 → 249.5 | +4.77 | whole session declared defective |
| 2026-10-19 | futures_only | 09:31:14-09:32:40 | NIFTY|OPT|2026-10-19|22950|CE | 182.0 → 182.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 09:34:03-09:34:03 | NIFTY|OPT|2026-10-19|23200|PE | 156.75 → 151.6 | -3.29 | whole session declared defective |
| 2026-10-19 | futures_only | 09:37:03-09:37:16 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 09:39:03-09:39:31 | NIFTY|OPT|2026-10-19|23200|PE | 113.65 → 114.35 | +0.62 | whole session declared defective |
| 2026-10-19 | futures_only | 09:41:12-09:41:55 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 09:44:44-09:44:52 | NIFTY|OPT|2026-10-19|23200|PE | 106.65 → 104.3 | -2.20 | whole session declared defective |
| 2026-10-19 | futures_only | 09:52:38-09:53:20 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 09:53:21-09:53:39 | NIFTY|OPT|2026-10-19|23200|PE | 121.65 → 120.35 | -1.07 | whole session declared defective |
| 2026-10-19 | futures_only | 09:57:42-09:57:45 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 09:58:57-09:59:20 | NIFTY|OPT|2026-10-19|23200|PE | 181.25 → 189.15 | +4.36 | whole session declared defective |
| 2026-10-19 | futures_only | 10:00:43-10:01:03 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 10:01:45-10:02:10 | NIFTY|OPT|2026-10-19|23200|PE | 165.25 → 151.25 | -8.47 | whole session declared defective |
| 2026-10-19 | futures_only | 10:08:10-10:10:14 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 10:10:23-10:11:40 | NIFTY|OPT|2026-10-19|23200|PE | 163.75 → 156.0 | -4.73 | whole session declared defective |
| 2026-10-19 | futures_only | 10:16:57-10:17:53 | NIFTY|OPT|2026-10-19|23200|PE | 163.0 → 152.2 | -6.63 | whole session declared defective |
| 2026-10-19 | futures_only | 10:17:53-10:17:55 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 10:42:16-10:42:56 | NIFTY|OPT|2026-10-19|22950|CE | 182.0 → 182.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 10:42:56-10:44:07 | NIFTY|OPT|2026-10-19|23250|PE | 227.05 → 216.05 | -4.84 | whole session declared defective |
| 2026-10-19 | futures_only | 10:50:59-10:52:09 | NIFTY|OPT|2026-10-19|23250|PE | 232.55 → 216.3 | -6.99 | whole session declared defective |
| 2026-10-19 | futures_only | 10:56:10-11:00:23 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 11:00:23-11:00:40 | NIFTY|OPT|2026-10-19|23250|PE | 208.1 → 200.9 | -3.46 | whole session declared defective |
| 2026-10-19 | futures_only | 11:01:23-11:04:06 | NIFTY|OPT|2026-10-19|23250|PE | 208.85 → 203.15 | -2.73 | whole session declared defective |
| 2026-10-19 | futures_only | 11:06:22-11:06:48 | NIFTY|OPT|2026-10-19|23250|PE | 206.1 → 197.1 | -4.37 | whole session declared defective |
| 2026-10-19 | futures_only | 11:06:49-11:10:23 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 11:11:28-11:11:39 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 11:11:43-11:11:56 | NIFTY|OPT|2026-10-19|23250|PE | 183.2 → 183.75 | +0.30 | whole session declared defective |
| 2026-10-19 | futures_only | 11:11:57-11:12:27 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 11:13:42-11:14:09 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 11:16:22-11:17:48 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | futures_only | 11:28:15-11:30:13 | NIFTY|OPT|2026-10-19|23250|PE | 208.65 → 206.95 | -0.81 | whole session declared defective |
| 2026-10-19 | futures_only | 12:28:30-12:42:44 | NIFTY|OPT|2026-10-19|23350|PE | 421.85 → 429.1 | +1.72 | whole session declared defective |
| 2026-10-19 | futures_only | 12:42:44-12:45:01 | NIFTY|OPT|2026-10-19|22500|CE | 425.75 → 414.65 | -2.61 | whole session declared defective |
| 2026-10-19 | futures_only | 12:46:10-12:48:00 | NIFTY|OPT|2026-10-19|23000|PE | 100.55 → 107.5 | +6.91 | whole session declared defective |
| 2026-10-19 | futures_only | 12:52:32-12:52:42 | NIFTY|OPT|2026-10-19|23000|PE | 99.8 → 99.5 | -0.30 | whole session declared defective |
| 2026-10-19 | futures_only | 12:52:47-12:53:06 | NIFTY|OPT|2026-10-19|22850|CE | 93.6 → 89.8 | -4.06 | whole session declared defective |
| 2026-10-19 | futures_only | 12:53:10-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 105.3 → 101.95 | -3.18 | whole session declared defective |
| 2026-10-19 | futures_only | 12:53:41-12:54:10 | NIFTY|OPT|2026-10-19|22850|CE | 92.25 → 86.85 | -5.85 | whole session declared defective |
| 2026-10-19 | futures_only | 12:54:22-12:54:42 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 110.35 | -1.78 | whole session declared defective |
| 2026-10-19 | futures_only | 12:57:44-13:04:38 | NIFTY|OPT|2026-10-19|22850|CE | 77.75 → 103.2 | +32.73 | whole session declared defective |
| 2026-10-19 | futures_only | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | futures_only | 13:05:03-13:05:29 | NIFTY|OPT|2026-10-27|22900|CE | 203.95 → 201.0 | -1.45 | whole session declared defective |
| 2026-10-19 | futures_only | 13:05:29-13:07:16 | NIFTY|OPT|2026-10-27|23000|PE | 203.85 → 198.6 | -2.58 | whole session declared defective |
| 2026-10-19 | futures_only | 13:07:16-13:07:57 | NIFTY|OPT|2026-10-27|22900|CE | 206.45 → 203.8 | -1.28 | whole session declared defective |
| 2026-10-19 | futures_only | 13:08:00-13:12:54 | NIFTY|OPT|2026-10-27|23000|PE | 201.55 → 209.25 | +3.82 | whole session declared defective |
| 2026-10-19 | futures_only | 13:12:54-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 81.55 → 80.0 | -1.90 | whole session declared defective |
| 2026-10-19 | futures_only | 13:14:58-13:17:43 | NIFTY|OPT|2026-10-19|23000|PE | 106.2 → 110.1 | +3.67 | whole session declared defective |
| 2026-10-19 | futures_only | 13:17:44-13:17:52 | NIFTY|OPT|2026-10-19|22850|CE | 78.3 → 72.55 | -7.34 | whole session declared defective |
| 2026-10-19 | futures_only | 13:17:57-13:20:47 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 88.3 | +8.88 | whole session declared defective |
| 2026-10-19 | futures_only | 13:20:47-13:22:56 | NIFTY|OPT|2026-10-19|22800|CE | 98.7 → 91.5 | -7.29 | whole session declared defective |
| 2026-10-19 | futures_only | 13:23:21-13:25:01 | NIFTY|OPT|2026-10-19|22800|CE | 86.7 → 75.6 | -12.80 | whole session declared defective |
| 2026-10-19 | futures_only | 13:25:01-13:25:57 | NIFTY|OPT|2026-10-19|22900|PE | 75.25 → 64.5 | -14.29 | whole session declared defective |
| 2026-10-19 | futures_only | 13:25:57-13:27:18 | NIFTY|OPT|2026-10-19|22800|CE | 85.2 → 79.0 | -7.28 | whole session declared defective |
| 2026-10-19 | futures_only | 13:27:19-13:35:15 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 64.65 | -10.95 | whole session declared defective |
| 2026-10-19 | futures_only | 13:35:18-13:36:13 | NIFTY|OPT|2026-10-19|22800|CE | 87.25 → 81.85 | -6.19 | whole session declared defective |
| 2026-10-19 | futures_only | 13:36:27-13:42:22 | NIFTY|OPT|2026-10-19|22800|CE | 91.15 → 94.9 | +4.11 | whole session declared defective |
| 2026-10-19 | futures_only | 13:42:22-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.15 → 90.0 | +0.95 | whole session declared defective |
| 2026-10-19 | futures_only | 13:42:33-13:42:49 | NIFTY|OPT|2026-10-19|22800|CE | 95.0 → 90.15 | -5.11 | whole session declared defective |
| 2026-10-19 | futures_only | 13:42:49-13:45:10 | NIFTY|OPT|2026-10-19|22950|PE | 93.1 → 108.25 | +16.27 | whole session declared defective |
| 2026-10-19 | futures_only | 13:49:42-13:50:29 | NIFTY|OPT|2026-10-19|22800|CE | 83.05 → 75.65 | -8.91 | whole session declared defective |
| 2026-10-19 | futures_only | 14:10:32-14:12:54 | NIFTY|OPT|2026-10-19|22800|CE | 90.4 → 81.1 | -10.29 | whole session declared defective |
| 2026-10-19 | futures_only | 14:16:17-14:17:55 | NIFTY|OPT|2026-10-19|22800|CE | 77.8 → 71.85 | -7.65 | whole session declared defective |
| 2026-10-19 | futures_only | 14:22:07-14:24:03 | NIFTY|OPT|2026-10-19|22800|CE | 71.55 → 62.8 | -12.23 | whole session declared defective |
| 2026-10-19 | futures_only | 14:32:04-14:38:20 | NIFTY|OPT|2026-10-19|22800|CE | 75.7 → 62.0 | -18.10 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 09:37:09-09:37:16 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 09:44:07-09:44:34 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 12:28:30-12:31:14 | NIFTY|OPT|2026-10-19|23350|PE | 421.85 → 414.9 | -1.65 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 12:54:27-12:54:42 | NIFTY|OPT|2026-10-19|22950|PE | 77.75 → 73.25 | -5.79 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 13:04:20-13:04:33 | NIFTY|OPT|2026-10-27|22950|CE | 185.0 → 178.75 | -3.38 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 13:05:32-13:07:15 | NIFTY|OPT|2026-10-27|23000|PE | 205.2 → 198.9 | -3.07 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 13:18:00-13:20:43 | NIFTY|OPT|2026-10-19|22950|PE | 82.75 → 87.8 | +6.10 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 13:25:57-13:27:18 | NIFTY|OPT|2026-10-19|22800|CE | 85.2 → 79.0 | -7.28 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 13:27:19-13:28:13 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 67.55 | -6.96 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 13:30:20-13:32:02 | NIFTY|OPT|2026-10-19|22800|CE | 78.6 → 77.3 | -1.65 | whole session declared defective |
| 2026-10-19 | gap3_s0.4 | 13:41:31-13:42:23 | NIFTY|OPT|2026-10-19|22800|CE | 97.5 → 94.45 | -3.13 | whole session declared defective |
| 2026-10-19 | gap5_s0.4 | 09:37:10-09:38:15 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | gap5_s0.4 | 09:44:07-09:44:34 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | gap5_s0.4 | 13:04:20-13:04:33 | NIFTY|OPT|2026-10-27|22950|CE | 185.0 → 178.75 | -3.38 | whole session declared defective |
| 2026-10-19 | gap5_s0.4 | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | gap5_s0.4 | 13:05:32-13:07:15 | NIFTY|OPT|2026-10-27|23000|PE | 205.2 → 198.9 | -3.07 | whole session declared defective |
| 2026-10-19 | gap5_s0.4 | 13:18:00-13:20:43 | NIFTY|OPT|2026-10-19|22950|PE | 82.75 → 87.8 | +6.10 | whole session declared defective |
| 2026-10-19 | gap5_s0.4 | 13:26:01-13:27:18 | NIFTY|OPT|2026-10-19|22800|CE | 86.85 → 79.0 | -9.04 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 09:37:09-09:37:16 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 09:44:07-09:47:13 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 11:00:26-11:00:40 | NIFTY|OPT|2026-10-19|23250|PE | 206.85 → 200.9 | -2.88 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 11:16:27-11:17:35 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 12:28:30-12:31:14 | NIFTY|OPT|2026-10-19|23350|PE | 421.85 → 414.9 | -1.65 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 12:52:54-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 100.9 → 101.95 | +1.04 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 12:53:40-12:53:57 | NIFTY|OPT|2026-10-19|22850|CE | 93.15 → 90.8 | -2.52 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 12:54:22-12:54:42 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 110.35 | -1.78 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 12:57:45-13:04:33 | NIFTY|OPT|2026-10-19|22850|CE | 77.05 → 104.95 | +36.21 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:04:37-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.1 → 199.5 | +2.25 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:05:29-13:07:16 | NIFTY|OPT|2026-10-27|23000|PE | 202.7 → 198.6 | -2.02 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:12:54-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 82.2 → 80.0 | -2.68 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:15:04-13:17:32 | NIFTY|OPT|2026-10-19|23000|PE | 108.55 → 111.8 | +2.99 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:17:44-13:17:52 | NIFTY|OPT|2026-10-19|22850|CE | 78.3 → 72.55 | -7.34 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:17:57-13:20:43 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 87.8 | +8.26 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:20:43-13:22:56 | NIFTY|OPT|2026-10-19|22800|CE | 98.65 → 91.5 | -7.25 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:24:22-13:24:59 | NIFTY|OPT|2026-10-19|22800|CE | 85.35 → 76.65 | -10.19 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:25:02-13:25:51 | NIFTY|OPT|2026-10-19|22900|PE | 75.25 → 67.8 | -9.90 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:25:57-13:27:18 | NIFTY|OPT|2026-10-19|22800|CE | 85.2 → 79.0 | -7.28 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:27:19-13:28:13 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 67.55 | -6.96 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:28:14-13:28:52 | NIFTY|OPT|2026-10-19|22800|CE | 82.9 → 77.8 | -6.15 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:41:27-13:42:23 | NIFTY|OPT|2026-10-19|22800|CE | 94.6 → 94.45 | -0.16 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:42:23-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.25 → 90.0 | +0.84 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:42:43-13:42:49 | NIFTY|OPT|2026-10-19|22800|CE | 97.65 → 90.15 | -7.68 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:42:49-13:45:07 | NIFTY|OPT|2026-10-19|22950|PE | 93.1 → 106.4 | +14.29 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 13:49:43-13:50:29 | NIFTY|OPT|2026-10-19|22800|CE | 83.45 → 75.65 | -9.35 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 14:10:33-14:12:54 | NIFTY|OPT|2026-10-19|22800|CE | 90.4 → 81.1 | -10.29 | whole session declared defective |
| 2026-10-19 | m1.5_s0.4 | 14:22:13-14:24:41 | NIFTY|OPT|2026-10-19|22800|CE | 73.3 → 63.0 | -14.05 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 09:44:11-09:44:34 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 12:53:06-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 104.9 → 101.95 | -2.81 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 12:53:40-12:54:10 | NIFTY|OPT|2026-10-19|22850|CE | 93.15 → 86.85 | -6.76 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 12:54:22-12:54:42 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 110.35 | -1.78 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:05:29-13:07:16 | NIFTY|OPT|2026-10-27|23000|PE | 203.85 → 198.6 | -2.58 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:12:54-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 81.55 → 80.0 | -1.90 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:17:10-13:17:43 | NIFTY|OPT|2026-10-19|22950|PE | 76.5 → 73.0 | -4.58 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:17:44-13:17:52 | NIFTY|OPT|2026-10-19|22850|CE | 78.3 → 72.55 | -7.34 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:17:57-13:20:47 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 88.3 | +8.88 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:20:47-13:22:56 | NIFTY|OPT|2026-10-19|22800|CE | 98.7 → 91.5 | -7.29 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:24:27-13:24:59 | NIFTY|OPT|2026-10-19|22800|CE | 87.15 → 76.65 | -12.05 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:25:02-13:25:57 | NIFTY|OPT|2026-10-19|22900|PE | 75.25 → 64.5 | -14.29 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:25:57-13:27:18 | NIFTY|OPT|2026-10-19|22800|CE | 85.2 → 79.0 | -7.28 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:27:19-13:35:15 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 64.65 | -10.95 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:42:11-13:42:23 | NIFTY|OPT|2026-10-19|22800|CE | 98.8 → 93.15 | -5.72 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:42:23-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.25 → 90.0 | +0.84 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:42:44-13:42:49 | NIFTY|OPT|2026-10-19|22800|CE | 93.25 → 90.15 | -3.32 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:42:49-13:45:10 | NIFTY|OPT|2026-10-19|22950|PE | 93.1 → 108.25 | +16.27 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 13:49:43-13:50:29 | NIFTY|OPT|2026-10-19|22800|CE | 83.45 → 75.65 | -9.35 | whole session declared defective |
| 2026-10-19 | m1.5_s0.5 | 14:22:13-14:24:43 | NIFTY|OPT|2026-10-19|22800|CE | 73.3 → 62.7 | -14.46 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 12:53:06-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 104.9 → 101.85 | -2.91 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 12:53:40-12:54:10 | NIFTY|OPT|2026-10-19|22850|CE | 93.15 → 86.85 | -6.76 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 12:54:22-12:56:02 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 112.3 | -0.04 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 13:05:30-13:07:15 | NIFTY|OPT|2026-10-27|23000|PE | 203.85 → 198.9 | -2.43 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 13:12:55-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 81.55 → 80.0 | -1.90 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 13:17:10-13:17:43 | NIFTY|OPT|2026-10-19|22950|PE | 76.5 → 73.0 | -4.58 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 13:17:57-13:20:56 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 84.1 | +3.70 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 13:25:03-13:25:57 | NIFTY|OPT|2026-10-19|22900|PE | 75.05 → 64.5 | -14.06 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 13:27:19-13:35:15 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 64.65 | -10.95 | whole session declared defective |
| 2026-10-19 | m1.5_s0.6 | 13:42:11-13:43:56 | NIFTY|OPT|2026-10-19|22800|CE | 98.8 → 84.05 | -14.93 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 09:37:09-09:37:16 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 09:44:07-09:47:13 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 11:00:26-11:00:40 | NIFTY|OPT|2026-10-19|23250|PE | 206.85 → 200.9 | -2.88 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 11:16:27-11:17:35 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 12:28:32-12:42:44 | NIFTY|OPT|2026-10-19|23350|PE | 421.85 → 429.1 | +1.72 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 12:52:54-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 100.9 → 101.95 | +1.04 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 12:53:41-12:53:57 | NIFTY|OPT|2026-10-19|22850|CE | 92.25 → 90.8 | -1.57 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 12:54:22-12:54:42 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 110.35 | -1.78 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 12:57:45-13:04:33 | NIFTY|OPT|2026-10-19|22850|CE | 77.05 → 104.95 | +36.21 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:04:37-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.1 → 199.5 | +2.25 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:05:29-13:07:16 | NIFTY|OPT|2026-10-27|23000|PE | 202.7 → 198.6 | -2.02 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:12:54-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 82.2 → 80.0 | -2.68 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:15:04-13:17:32 | NIFTY|OPT|2026-10-19|23000|PE | 108.55 → 111.8 | +2.99 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:17:44-13:17:52 | NIFTY|OPT|2026-10-19|22850|CE | 78.3 → 72.55 | -7.34 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:17:57-13:20:43 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 87.8 | +8.26 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:20:43-13:22:56 | NIFTY|OPT|2026-10-19|22800|CE | 98.65 → 91.5 | -7.25 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:24:22-13:24:59 | NIFTY|OPT|2026-10-19|22800|CE | 85.35 → 76.65 | -10.19 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:25:02-13:25:51 | NIFTY|OPT|2026-10-19|22900|PE | 75.25 → 67.8 | -9.90 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:25:57-13:27:18 | NIFTY|OPT|2026-10-19|22800|CE | 85.2 → 79.0 | -7.28 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:27:19-13:28:13 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 67.55 | -6.96 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:28:14-13:28:52 | NIFTY|OPT|2026-10-19|22800|CE | 82.9 → 77.8 | -6.15 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:41:27-13:42:23 | NIFTY|OPT|2026-10-19|22800|CE | 94.6 → 94.45 | -0.16 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:42:23-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.25 → 90.0 | +0.84 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:42:43-13:42:49 | NIFTY|OPT|2026-10-19|22800|CE | 97.65 → 90.15 | -7.68 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:42:49-13:45:07 | NIFTY|OPT|2026-10-19|22950|PE | 93.1 → 106.4 | +14.29 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 13:49:43-13:50:29 | NIFTY|OPT|2026-10-19|22800|CE | 83.45 → 75.65 | -9.35 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 14:10:33-14:12:54 | NIFTY|OPT|2026-10-19|22800|CE | 90.4 → 81.1 | -10.29 | whole session declared defective |
| 2026-10-19 | m2.0_s0.4 | 14:22:13-14:24:41 | NIFTY|OPT|2026-10-19|22800|CE | 73.3 → 63.0 | -14.05 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 09:44:11-09:44:34 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 12:53:10-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 105.3 → 101.95 | -3.18 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 12:53:41-12:54:10 | NIFTY|OPT|2026-10-19|22850|CE | 92.25 → 86.85 | -5.85 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 12:54:22-12:54:42 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 110.35 | -1.78 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:05:29-13:07:16 | NIFTY|OPT|2026-10-27|23000|PE | 203.85 → 198.6 | -2.58 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:12:54-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 81.55 → 80.0 | -1.90 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:17:10-13:17:43 | NIFTY|OPT|2026-10-19|22950|PE | 75.15 → 73.0 | -2.86 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:17:44-13:17:52 | NIFTY|OPT|2026-10-19|22850|CE | 78.3 → 72.55 | -7.34 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:17:57-13:20:47 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 88.3 | +8.88 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:20:47-13:22:56 | NIFTY|OPT|2026-10-19|22800|CE | 98.7 → 91.5 | -7.29 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:25:02-13:25:57 | NIFTY|OPT|2026-10-19|22900|PE | 75.25 → 64.5 | -14.29 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:25:57-13:27:18 | NIFTY|OPT|2026-10-19|22800|CE | 85.2 → 79.0 | -7.28 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:27:19-13:35:15 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 64.65 | -10.95 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:42:11-13:42:23 | NIFTY|OPT|2026-10-19|22800|CE | 98.8 → 93.15 | -5.72 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:42:23-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.25 → 90.0 | +0.84 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:42:44-13:42:49 | NIFTY|OPT|2026-10-19|22800|CE | 93.25 → 90.15 | -3.32 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:42:49-13:45:10 | NIFTY|OPT|2026-10-19|22950|PE | 93.1 → 108.25 | +16.27 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 13:49:43-13:50:29 | NIFTY|OPT|2026-10-19|22800|CE | 83.45 → 75.65 | -9.35 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5 | 14:22:13-14:24:43 | NIFTY|OPT|2026-10-19|22800|CE | 73.3 → 62.7 | -14.46 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 09:44:11-09:44:31 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 12:53:10-12:53:30 | NIFTY|OPT|2026-10-19|23000|PE | 105.3 → 104.25 | -1.00 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 12:53:41-12:54:03 | NIFTY|OPT|2026-10-19|22850|CE | 92.25 → 89.05 | -3.47 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 12:54:22-12:54:42 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 110.35 | -1.78 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:05:29-13:07:16 | NIFTY|OPT|2026-10-27|23000|PE | 203.85 → 198.6 | -2.58 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:12:54-13:13:17 | NIFTY|OPT|2026-10-19|22850|CE | 81.55 → 85.3 | +4.60 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:17:10-13:17:34 | NIFTY|OPT|2026-10-19|22950|PE | 75.15 → 74.55 | -0.80 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:17:44-13:17:52 | NIFTY|OPT|2026-10-19|22850|CE | 78.3 → 72.55 | -7.34 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:17:57-13:20:47 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 88.3 | +8.88 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:20:47-13:21:17 | NIFTY|OPT|2026-10-19|22800|CE | 98.7 → 101.7 | +3.04 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:25:02-13:25:22 | NIFTY|OPT|2026-10-19|22900|PE | 75.25 → 70.2 | -6.71 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:25:57-13:26:40 | NIFTY|OPT|2026-10-19|22800|CE | 85.2 → 87.45 | +2.64 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:27:19-13:27:42 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 71.5 | -1.51 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:42:11-13:42:23 | NIFTY|OPT|2026-10-19|22800|CE | 98.8 → 93.15 | -5.72 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:42:23-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.25 → 90.0 | +0.84 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:42:44-13:42:49 | NIFTY|OPT|2026-10-19|22800|CE | 93.25 → 90.15 | -3.32 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:42:49-13:43:10 | NIFTY|OPT|2026-10-19|22950|PE | 93.1 → 97.05 | +4.24 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 13:49:43-13:50:22 | NIFTY|OPT|2026-10-19|22800|CE | 83.45 → 77.15 | -7.55 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_bookexit | 14:22:13-14:22:33 | NIFTY|OPT|2026-10-19|22800|CE | 73.3 → 69.45 | -5.25 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 09:44:11-09:44:34 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 12:53:10-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 105.3 → 101.95 | -3.18 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 12:53:41-12:54:10 | NIFTY|OPT|2026-10-19|22850|CE | 92.25 → 86.85 | -5.85 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 12:54:22-12:54:42 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 110.35 | -1.78 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:05:29-13:07:16 | NIFTY|OPT|2026-10-27|23000|PE | 203.85 → 198.6 | -2.58 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:12:54-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 81.55 → 80.0 | -1.90 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:17:10-13:17:43 | NIFTY|OPT|2026-10-19|22950|PE | 75.15 → 73.0 | -2.86 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:17:44-13:17:52 | NIFTY|OPT|2026-10-19|22850|CE | 78.3 → 72.55 | -7.34 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:17:57-13:20:47 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 88.3 | +8.88 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:20:47-13:22:56 | NIFTY|OPT|2026-10-19|22800|CE | 98.7 → 91.5 | -7.29 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:25:02-13:25:57 | NIFTY|OPT|2026-10-19|22900|PE | 75.25 → 64.5 | -14.29 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:25:57-13:27:18 | NIFTY|OPT|2026-10-19|22800|CE | 85.2 → 79.0 | -7.28 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:27:19-13:35:15 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 64.65 | -10.95 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:42:11-13:42:23 | NIFTY|OPT|2026-10-19|22800|CE | 98.8 → 93.15 | -5.72 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:42:23-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.25 → 90.0 | +0.84 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:42:44-13:42:49 | NIFTY|OPT|2026-10-19|22800|CE | 93.25 → 90.15 | -3.32 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:42:49-13:45:10 | NIFTY|OPT|2026-10-19|22950|PE | 93.1 → 108.25 | +16.27 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 13:49:43-13:50:29 | NIFTY|OPT|2026-10-19|22800|CE | 83.45 → 75.65 | -9.35 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_ivinterp | 14:22:13-14:24:43 | NIFTY|OPT|2026-10-19|22800|CE | 73.3 → 62.7 | -14.46 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 12:53:10-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 105.3 → 101.95 | -3.18 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 12:53:41-12:54:10 | NIFTY|OPT|2026-10-19|22850|CE | 92.25 → 86.85 | -5.85 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 12:54:22-12:54:42 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 110.35 | -1.78 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 12:57:49-12:58:50 | NIFTY|OPT|2026-10-19|22850|CE | 77.8 → 80.3 | +3.21 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:02:37-13:04:33 | NIFTY|OPT|2026-10-27|22900|CE | 195.7 → 206.25 | +5.39 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:04:37-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.1 → 199.5 | +2.25 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:05:29-13:06:19 | NIFTY|OPT|2026-10-27|23000|PE | 202.7 → 208.4 | +2.81 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:06:44-13:07:36 | NIFTY|OPT|2026-10-27|22900|CE | 200.0 → 204.3 | +2.15 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:07:41-13:08:05 | NIFTY|OPT|2026-10-27|23000|PE | 203.2 → 200.9 | -1.13 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:12:54-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 81.55 → 80.0 | -1.90 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:17:10-13:17:43 | NIFTY|OPT|2026-10-19|22950|PE | 75.15 → 73.0 | -2.86 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:17:44-13:17:52 | NIFTY|OPT|2026-10-19|22850|CE | 78.3 → 72.55 | -7.34 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:17:57-13:20:47 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 88.3 | +8.88 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:20:47-13:22:20 | NIFTY|OPT|2026-10-19|22800|CE | 98.7 → 98.4 | -0.30 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:22:29-13:24:17 | NIFTY|OPT|2026-10-19|22950|PE | 89.45 → 99.1 | +10.79 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:24:18-13:24:56 | NIFTY|OPT|2026-10-19|22800|CE | 87.05 → 78.65 | -9.65 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:25:00-13:25:15 | NIFTY|OPT|2026-10-19|22900|PE | 74.5 → 68.85 | -7.58 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:25:16-13:27:09 | NIFTY|OPT|2026-10-19|22800|CE | 81.55 → 83.85 | +2.82 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:27:19-13:28:13 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 67.55 | -6.96 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:28:14-13:28:45 | NIFTY|OPT|2026-10-19|22800|CE | 82.9 → 78.55 | -5.25 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:32:02-13:35:15 | NIFTY|OPT|2026-10-19|22900|PE | 73.25 → 64.65 | -11.74 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:35:18-13:35:55 | NIFTY|OPT|2026-10-19|22800|CE | 87.25 → 80.75 | -7.45 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:36:27-13:37:13 | NIFTY|OPT|2026-10-19|22800|CE | 91.15 → 87.6 | -3.90 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:37:13-13:37:46 | NIFTY|OPT|2026-10-19|22950|PE | 98.85 → 96.6 | -2.28 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:37:47-13:42:23 | NIFTY|OPT|2026-10-19|22800|CE | 90.1 → 93.15 | +3.38 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:42:23-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.25 → 90.0 | +0.84 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:42:38-13:42:49 | NIFTY|OPT|2026-10-19|22800|CE | 96.05 → 90.15 | -6.14 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:42:49-13:45:06 | NIFTY|OPT|2026-10-19|22950|PE | 93.1 → 106.9 | +14.82 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 13:49:43-13:50:29 | NIFTY|OPT|2026-10-19|22800|CE | 83.45 → 75.65 | -9.35 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 14:10:32-14:12:54 | NIFTY|OPT|2026-10-19|22800|CE | 90.4 → 81.1 | -10.29 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 14:16:17-14:17:55 | NIFTY|OPT|2026-10-19|22800|CE | 77.8 → 71.85 | -7.65 | whole session declared defective |
| 2026-10-19 | m2.0_s0.5_novol | 14:22:07-14:24:03 | NIFTY|OPT|2026-10-19|22800|CE | 71.55 → 62.8 | -12.23 | whole session declared defective |
| 2026-10-19 | m2.0_s0.6 | 12:54:22-12:56:02 | NIFTY|OPT|2026-10-19|23000|PE | 112.35 → 112.3 | -0.04 | whole session declared defective |
| 2026-10-19 | m2.0_s0.6 | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | m2.0_s0.6 | 13:05:30-13:07:15 | NIFTY|OPT|2026-10-27|23000|PE | 203.85 → 198.9 | -2.43 | whole session declared defective |
| 2026-10-19 | m2.0_s0.6 | 13:12:55-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 81.55 → 80.0 | -1.90 | whole session declared defective |
| 2026-10-19 | m2.0_s0.6 | 13:17:10-13:17:43 | NIFTY|OPT|2026-10-19|22950|PE | 75.15 → 73.0 | -2.86 | whole session declared defective |
| 2026-10-19 | m2.0_s0.6 | 13:17:57-13:20:56 | NIFTY|OPT|2026-10-19|22950|PE | 81.1 → 84.1 | +3.70 | whole session declared defective |
| 2026-10-19 | m2.0_s0.6 | 13:25:03-13:25:57 | NIFTY|OPT|2026-10-19|22900|PE | 75.05 → 64.5 | -14.06 | whole session declared defective |
| 2026-10-19 | m2.0_s0.6 | 13:27:19-13:35:15 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 64.65 | -10.95 | whole session declared defective |
| 2026-10-19 | m2.0_s0.6 | 13:42:11-13:43:56 | NIFTY|OPT|2026-10-19|22800|CE | 98.8 → 84.05 | -14.93 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 09:37:09-09:37:16 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 09:44:10-09:44:34 | NIFTY|OPT|2026-10-19|23050|CE | 112.2 → 112.2 | +0.00 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 11:16:27-11:17:35 | NIFTY|OPT|2026-10-19|23000|CE | 144.0 → 144.0 | +0.00 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 12:52:55-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 100.0 → 101.95 | +1.95 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 12:57:45-13:04:33 | NIFTY|OPT|2026-10-19|22850|CE | 77.05 → 104.95 | +36.21 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:05:29-13:07:16 | NIFTY|OPT|2026-10-27|23000|PE | 202.7 → 198.6 | -2.02 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:13:02-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 82.25 → 80.0 | -2.74 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:17:58-13:20:43 | NIFTY|OPT|2026-10-19|22950|PE | 80.2 → 87.8 | +9.48 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:21:25-13:21:25 | NIFTY|OPT|2026-10-19|22800|CE | 103.55 → 103.25 | -0.29 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:21:45-13:22:30 | NIFTY|OPT|2026-10-19|22800|CE | 104.6 → 96.0 | -8.22 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:24:22-13:24:59 | NIFTY|OPT|2026-10-19|22800|CE | 85.35 → 76.65 | -10.19 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:25:04-13:25:51 | NIFTY|OPT|2026-10-19|22900|PE | 74.15 → 67.8 | -8.56 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:27:19-13:28:13 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 67.55 | -6.96 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:28:14-13:28:52 | NIFTY|OPT|2026-10-19|22800|CE | 82.9 → 77.8 | -6.15 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:41:27-13:42:23 | NIFTY|OPT|2026-10-19|22800|CE | 94.6 → 94.45 | -0.16 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:42:23-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.25 → 90.0 | +0.84 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 13:49:43-13:50:29 | NIFTY|OPT|2026-10-19|22800|CE | 83.45 → 75.65 | -9.35 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 14:10:33-14:12:54 | NIFTY|OPT|2026-10-19|22800|CE | 90.4 → 81.1 | -10.29 | whole session declared defective |
| 2026-10-19 | m2.5_s0.4 | 14:22:13-14:24:41 | NIFTY|OPT|2026-10-19|22800|CE | 73.3 → 63.0 | -14.05 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 12:53:10-12:53:40 | NIFTY|OPT|2026-10-19|23000|PE | 105.3 → 101.95 | -3.18 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 13:05:29-13:07:16 | NIFTY|OPT|2026-10-27|23000|PE | 203.85 → 198.6 | -2.58 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 13:13:04-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 82.6 → 80.0 | -3.15 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 13:17:58-13:20:47 | NIFTY|OPT|2026-10-19|22950|PE | 80.2 → 88.3 | +10.10 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 13:25:04-13:25:57 | NIFTY|OPT|2026-10-19|22900|PE | 74.15 → 64.5 | -13.01 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 13:27:19-13:35:15 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 64.65 | -10.95 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 13:42:12-13:42:22 | NIFTY|OPT|2026-10-19|22800|CE | 98.0 → 94.9 | -3.16 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 13:42:23-13:42:31 | NIFTY|OPT|2026-10-19|22950|PE | 89.25 → 90.0 | +0.84 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 13:49:43-13:50:29 | NIFTY|OPT|2026-10-19|22800|CE | 83.45 → 75.65 | -9.35 | whole session declared defective |
| 2026-10-19 | m2.5_s0.5 | 14:22:13-14:24:43 | NIFTY|OPT|2026-10-19|22800|CE | 73.3 → 62.7 | -14.46 | whole session declared defective |
| 2026-10-19 | m2.5_s0.6 | 13:04:38-13:04:55 | NIFTY|OPT|2026-10-27|23000|PE | 195.6 → 199.5 | +1.99 | whole session declared defective |
| 2026-10-19 | m2.5_s0.6 | 13:05:30-13:07:15 | NIFTY|OPT|2026-10-27|23000|PE | 203.85 → 198.9 | -2.43 | whole session declared defective |
| 2026-10-19 | m2.5_s0.6 | 13:13:04-13:13:34 | NIFTY|OPT|2026-10-19|22850|CE | 82.6 → 80.0 | -3.15 | whole session declared defective |
| 2026-10-19 | m2.5_s0.6 | 13:17:58-13:20:56 | NIFTY|OPT|2026-10-19|22950|PE | 80.2 → 84.1 | +4.86 | whole session declared defective |
| 2026-10-19 | m2.5_s0.6 | 13:27:19-13:35:15 | NIFTY|OPT|2026-10-19|22900|PE | 72.6 → 64.65 | -10.95 | whole session declared defective |
| 2026-10-19 | m2.5_s0.6 | 13:42:12-13:42:22 | NIFTY|OPT|2026-10-19|22800|CE | 98.0 → 94.9 | -3.16 | whole session declared defective |
| 2026-10-19 | premium_momentum | 09:25:00-09:25:57 | NIFTY|OPT|2026-10-19|23150|PE | 96.1 → 122.45 | +27.42 | whole session declared defective |
| 2026-10-19 | premium_momentum | 09:42:09-09:44:04 | NIFTY|OPT|2026-10-19|23150|PE | 86.1 → 74.7 | -13.24 | whole session declared defective |
| 2026-10-19 | premium_momentum | 09:49:17-09:49:38 | NIFTY|OPT|2026-10-19|23150|PE | 77.2 → 79.3 | +2.72 | whole session declared defective |
| 2026-10-19 | premium_momentum | 09:59:10-09:59:20 | NIFTY|OPT|2026-10-19|23150|PE | 145.25 → 151.5 | +4.30 | whole session declared defective |
| 2026-10-19 | premium_momentum | 12:54:26-12:54:42 | NIFTY|OPT|2026-10-19|22900|PE | 49.4 → 46.25 | -6.38 | whole session declared defective |
| 2026-10-19 | premium_momentum | 12:56:52-12:58:01 | NIFTY|OPT|2026-10-19|22900|PE | 50.25 → 44.2 | -12.04 | whole session declared defective |
| 2026-10-19 | premium_momentum | 12:58:42-13:02:27 | NIFTY|OPT|2026-10-19|22900|PE | 48.25 → 41.1 | -14.82 | whole session declared defective |
| 2026-10-19 | premium_momentum | 13:02:27-13:04:38 | NIFTY|OPT|2026-10-19|22900|CE | 54.65 → 67.2 | +22.96 | whole session declared defective |
| 2026-10-19 | premium_momentum | 13:06:48-13:07:57 | NIFTY|OPT|2026-10-19|22900|CE | 59.3 → 60.6 | +2.19 | whole session declared defective |
| 2026-10-19 | premium_momentum | 13:08:29-13:12:54 | NIFTY|OPT|2026-10-19|22900|PE | 37.65 → 42.3 | +12.35 | whole session declared defective |
| 2026-10-19 | premium_momentum | 13:17:55-13:20:47 | NIFTY|OPT|2026-10-19|22900|PE | 48.6 → 54.5 | +12.14 | whole session declared defective |
| 2026-10-19 | premium_momentum | 13:29:15-13:31:13 | NIFTY|OPT|2026-10-19|22900|PE | 73.2 → 68.0 | -7.10 | whole session declared defective |
| 2026-10-19 | premium_momentum | 13:31:44-13:39:45 | NIFTY|OPT|2026-10-19|22900|PE | 70.15 → 59.3 | -15.47 | whole session declared defective |
| 2026-10-19 | premium_momentum | 13:40:51-13:42:22 | NIFTY|OPT|2026-10-19|22850|CE | 55.75 → 58.9 | +5.65 | whole session declared defective |
| 2026-10-19 | premium_momentum | 13:42:22-13:42:23 | NIFTY|OPT|2026-10-19|22850|CE | 58.9 → 59.15 | +0.42 | whole session declared defective |
| 2026-10-19 | premium_momentum | 13:44:20-13:45:10 | NIFTY|OPT|2026-10-19|22850|PE | 37.15 → 41.3 | +11.17 | whole session declared defective |
| 2026-10-19 | premium_momentum | 13:51:43-14:07:24 | NIFTY|OPT|2026-10-19|22850|CE | 47.65 → 55.6 | +16.68 | whole session declared defective |
| 2026-10-19 | premium_momentum | 14:09:59-14:10:32 | NIFTY|OPT|2026-10-19|22850|PE | 30.35 → 26.0 | -14.33 | whole session declared defective |
| 2026-10-19 | premium_momentum | 14:12:10-14:16:41 | NIFTY|OPT|2026-10-19|22850|PE | 30.85 → 27.95 | -9.40 | whole session declared defective |
| 2026-10-19 | premium_momentum | 14:18:00-14:19:30 | NIFTY|OPT|2026-10-19|22850|PE | 33.3 → 29.0 | -12.91 | whole session declared defective |
| 2026-10-19 | premium_momentum | 14:21:11-14:23:19 | NIFTY|OPT|2026-10-19|22850|PE | 33.45 → 31.7 | -5.23 | whole session declared defective |
| 2026-10-19 | premium_momentum | 14:24:30-14:29:54 | NIFTY|OPT|2026-10-19|22850|PE | 34.7 → 33.9 | -2.31 | whole session declared defective |
| 2026-10-19 | premium_momentum | 14:31:13-14:36:28 | NIFTY|OPT|2026-10-19|22850|CE | 34.75 → 32.2 | -7.34 | whole session declared defective |
| 2026-10-19 | premium_momentum | 14:37:54-14:43:17 | NIFTY|OPT|2026-10-19|22850|PE | 33.4 → 23.35 | -30.09 | whole session declared defective |
| 2026-10-19 | premium_momentum | 14:44:17-14:49:46 | NIFTY|OPT|2026-10-19|22850|CE | 45.15 → 33.75 | -25.25 | whole session declared defective |
| 2026-10-19 | random_entry | 09:59:10-09:59:20 | NIFTY|OPT|2026-10-19|23200|PE | 184.95 → 189.15 | +2.27 | whole session declared defective |
| 2026-10-19 | random_entry | 12:31:46-12:41:02 | NIFTY|OPT|2026-10-19|22800|CE | 310.0 → 310.0 | +0.00 | whole session declared defective |
| 2026-10-19 | random_entry | 12:49:01-12:50:03 | NIFTY|OPT|2026-10-19|22850|CE | 92.85 → 86.7 | -6.62 | whole session declared defective |
| 2026-10-19 | random_entry | 13:00:00-13:04:38 | NIFTY|OPT|2026-10-27|22900|CE | 192.85 → 205.0 | +6.30 | whole session declared defective |
| 2026-10-19 | random_entry | 14:02:48-14:07:24 | NIFTY|OPT|2026-10-19|22800|CE | 90.5 → 92.55 | +2.27 | whole session declared defective |
| 2026-10-19 | random_entry | 14:26:03-14:32:04 | NIFTY|OPT|2026-10-19|22900|PE | 71.9 → 56.45 | -21.49 | whole session declared defective |
| 2026-10-19 | straddle_spike | 09:25:00-09:25:57 | NIFTY|OPT|2026-10-19|23150|PE | 96.1 → 122.45 | +27.42 | whole session declared defective |
| 2026-10-19 | straddle_spike | 09:42:10-09:44:04 | NIFTY|OPT|2026-10-19|23150|PE | 88.05 → 74.7 | -15.16 | whole session declared defective |
| 2026-10-19 | straddle_spike | 09:49:23-09:49:38 | NIFTY|OPT|2026-10-19|23150|PE | 81.05 → 79.3 | -2.16 | whole session declared defective |
| 2026-10-19 | straddle_spike | 09:59:21-10:00:43 | NIFTY|OPT|2026-10-19|23150|PE | 147.9 → 132.35 | -10.51 | whole session declared defective |
| 2026-10-19 | straddle_spike | 13:03:29-13:04:38 | NIFTY|OPT|2026-10-19|22900|CE | 69.4 → 67.2 | -3.17 | whole session declared defective |
| 2026-10-19 | straddle_spike | 14:44:35-14:47:56 | NIFTY|OPT|2026-10-19|22850|CE | 55.25 → 36.85 | -33.30 | whole session declared defective |

Per book: RAW 20, futures_only 64, gap3_s0.4 12, gap5_s0.4 7, m1.5_s0.4 28, m1.5_s0.5 21, m1.5_s0.6 11, m2.0_s0.4 28, m2.0_s0.5 20, m2.0_s0.5_bookexit 20, m2.0_s0.5_ivinterp 20, m2.0_s0.5_novol 32, m2.0_s0.6 9, m2.5_s0.4 20, m2.5_s0.5 11, m2.5_s0.6 6, premium_momentum 25, random_entry 6, straddle_spike 6

## Record-only (config.LEARN_DECIDE = False)
The learning loop does not change books during the Conductor's forward tests. It would have made these changes, none applied: champion t28_fill.

Champion for the next session: **`conductor`** · gates: none · candidates: none

## Record integrity

- 1 recorded non-trading day(s) carry trades (special session, or sim/test data?): 2026-10-18

## Shadow accounts beside the live Conductor (from 2026-11-16; report only)

Each day's figure compounds that day's all-in trades. The total adds the days: capital is fresh every day. The last column is the same total with every trade priced at the ask going in and the bid coming out (where both quotes were recorded): read that one for a book that trades many times a day.

`conductor` is the pair account from 2026-12-24 and the account before it on earlier days: its total here (and every comparison with `conductor` above) mixes the two. The account that traded on 23 Dec goes on as `conductor_y23`. For the new account alone read the daily scorecard.

| account / book | days | trades | winners | sum of day % | 12-22 | 12-23 | 12-24 | 12-28 | 12-29 | 12-30 | 12-31 | 01-01 | at the ask and the bid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **conductor** (live) | 33 | 193 | 83 | +177.1 | -35.3 | +2.5 | +19.1 | +22.2 | +41.8 | +4.9 | -40.4 | +21.0 | +141.7 |
| conductor_v1 | 29 | 192 | 90 | +330.7 | -77.0 | . | -15.3 | . | +63.3 | +57.2 | -1.5 | -6.5 | +297.3 |
| conductor_candidate | 30 | 235 | 107 | +462.3 | -66.1 | . | -15.3 | . | +26.9 | +19.2 | -1.5 | -11.9 | +426.6 |
| conductor_m | 32 | 290 | 129 | +179.1 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | -42.3 | +6.6 | +109.0 |
| conductor_ts | 31 | 305 | 138 | +368.5 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | -42.3 | +6.6 | +295.2 |
| conductor_alt | 32 | 290 | 129 | +204.7 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | -42.3 | +6.6 | +132.9 |
| conductor_g1 | 30 | 233 | 99 | +147.1 | -65.3 | -4.4 | +6.6 | +7.6 | +84.0 | -2.7 | -29.1 | -16.4 | +87.7 |
| conductor_g2 | 30 | 220 | 93 | +80.2 | -10.7 | -4.4 | +4.8 | +7.6 | +51.5 | -12.9 | -29.1 | +1.2 | +39.8 |
| conductor_g3 | 31 | 235 | 102 | -0.1 | -58.4 | -27.8 | +2.8 | +4.9 | +59.0 | -7.2 | -44.4 | +6.6 | -58.8 |
| conductor_g4 | 27 | 197 | 87 | +245.0 | -65.3 | -8.4 | +8.8 | +26.6 | +84.0 | +6.5 | -28.0 | +14.0 | +198.8 |
| conductor_f7 | 32 | 309 | 138 | +461.4 | -51.7 | -27.8 | +15.0 | +26.6 | +98.9 | -0.7 | -42.3 | +6.6 | +395.7 |
| conductor_f8 | 32 | 304 | 136 | +222.3 | -65.3 | -13.2 | +15.0 | +26.6 | +84.0 | -0.7 | -42.3 | +8.2 | +149.7 |
| conductor_f1 | 32 | 372 | 157 | +272.5 | -65.3 | -27.8 | +15.0 | +22.5 | -21.4 | -0.7 | -42.3 | +6.6 | +186.2 |
| conductor_f2 | 32 | 290 | 129 | +179.1 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | -42.3 | +6.6 | +109.0 |
| conductor_f3 | 32 | 417 | 185 | +334.1 | -65.3 | -45.1 | +15.0 | +19.8 | +9.0 | +59.6 | -37.4 | +5.3 | +246.9 |
| conductor_f4 | 32 | 528 | 251 | +172.3 | -65.3 | -27.8 | +15.0 | +45.9 | +84.0 | -0.2 | -42.3 | +6.6 | +89.1 |
| conductor_f5 | 32 | 594 | 273 | +269.6 | -73.7 | -27.8 | +15.0 | +26.6 | +126.5 | -0.7 | -42.3 | +6.6 | +113.2 |
| conductor_f6 | 32 | 326 | 150 | +215.0 | -61.5 | -27.8 | +15.0 | +26.6 | +108.6 | -0.7 | -42.3 | +6.6 | +131.9 |
| conductor_rt | 33 | 295 | 139 | +133.7 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | -42.3 | +6.6 | +34.6 |
| conductor_fd | 33 | 318 | 143 | +276.8 | -65.3 | -13.7 | +15.0 | +66.2 | +84.0 | +11.0 | -50.1 | +20.5 | +207.5 |
| conductor_fo | 10 | 21 | 8 | -87.5 | . | . | . | +1.5 | . | -7.1 | -17.2 | +5.1 | -84.8 |
| conductor_d1 | 33 | 401 | 181 | -74.7 | -65.3 | -27.8 | +15.0 | -16.4 | +84.0 | -0.7 | -42.3 | +6.6 | -149.6 |
| conductor_sl | 33 | 205 | 87 | +32.3 | -54.4 | -27.8 | +10.5 | +26.6 | -25.0 | -0.8 | -44.4 | +6.6 | -2.4 |
| conductor_wp60 | 33 | 261 | 120 | +35.2 | -60.5 | -27.8 | +15.0 | +26.6 | +12.0 | -0.7 | -35.4 | +6.6 | -34.9 |
| conductor_xs | 33 | 291 | 129 | +164.2 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | -42.3 | +6.6 | +94.4 |
| conductor_cy | 14 | 101 | 50 | -27.8 | -22.0 | -19.1 | +15.0 | +4.9 | -14.0 | +22.6 | -26.0 | +13.2 | -45.2 |
| conductor_p1 | 14 | 303 | 151 | -79.6 | -53.7 | -13.4 | +10.4 | -13.4 | -11.0 | +9.1 | +4.7 | +5.9 | -140.6 |
| conductor_fl | 14 | 104 | 48 | -87.6 | -20.0 | -19.1 | +15.0 | +4.9 | -14.0 | +10.7 | -26.0 | +20.1 | -107.7 |
| conductor_c9s | 14 | 101 | 49 | -69.2 | -35.5 | -19.1 | +15.0 | +4.9 | -14.0 | +1.1 | -36.2 | +13.2 | -86.6 |
| conductor_cxe | 12 | 81 | 39 | -1.2 | -20.0 | -19.1 | +15.0 | +4.9 | -14.0 | +1.1 | -36.2 | +13.2 | -15.9 |
| conductor_four | 12 | 79 | 37 | +6.2 | -20.0 | -19.1 | +15.0 | +4.9 | -14.0 | -0.7 | -26.0 | +20.1 | -10.1 |
| conductor_alpha | 12 | 63 | 27 | -90.1 | -19.3 | -19.1 | +22.1 | -17.2 | -74.2 | +0.0 | -23.1 | +21.0 | -99.1 |
| conductor_s17 | 10 | 49 | 24 | -115.7 | -35.3 | +2.5 | +19.1 | -17.2 | -70.7 | +2.0 | -16.4 | +11.3 | -118.5 |
| conductor_y23 | 6 | 27 | 14 | -42.7 | . | . | +19.1 | -17.2 | -60.0 | +2.0 | +5.7 | +7.8 | -41.2 |
| conductor_pf | 6 | 26 | 13 | -43.2 | . | . | +0.7 | -16.6 | +26.2 | -9.1 | -47.0 | +2.7 | -47.1 |
| conductor_p4 | 6 | 34 | 19 | +4.8 | . | . | +15.0 | +26.6 | -16.7 | -0.7 | -25.9 | +6.6 | -6.1 |
| conductor_pp | 6 | 26 | 13 | +93.8 | . | . | +28.0 | +17.0 | +49.9 | +13.5 | -40.4 | +25.8 | +84.8 |
| conductor_pl | 5 | 22 | 11 | +49.6 | . | . | . | +22.2 | +41.8 | +4.9 | -40.4 | +21.0 | +37.7 |
| conductor_ee | 0 | 0 | 0 | +0.0 | . | . | . | . | . | . | . | . | . |
| conductor_e50 | 0 | 0 | 0 | +0.0 | . | . | . | . | . | . | . | . | . |
| conductor_cp | 2 | 11 | 4 | -14.7 | . | . | . | . | . | . | -39.4 | +24.6 | -15.9 |
| fade20 | 7 | 9 | 5 | -20.8 | . | . | . | -1.9 | . | +3.4 | -7.4 | +3.9 | -17.6 |
| fade60 | 10 | 15 | 5 | -60.0 | . | . | . | +3.5 | . | -10.1 | +1.4 | +7.7 | -61.1 |
| orbfade | 26 | 26 | 16 | +96.8 | . | +9.8 | -14.7 | +15.5 | . | +6.4 | +6.7 | +5.4 | +93.0 |
| fade60x | 3 | 3 | 2 | +41.7 | +3.2 | . | . | . | . | . | . | . | +39.7 |
| fade3x | 7 | 12 | 4 | -24.8 | -5.4 | . | . | . | -16.3 | . | . | . | -32.8 |
| thr_sis | 7 | 119 | 60 | -251.5 | . | . | . | -23.0 | . | . | . | . | -257.8 |
| thr_hw | 7 | 115 | 62 | -120.5 | . | . | . | -58.4 | . | . | . | . | -138.1 |
| st15_c20_9y | 30 | 177 | 81 | +327.9 | -66.1 | . | -15.3 | . | +63.3 | -9.7 | +6.9 | -11.9 | +298.1 |
| tp_c20_9y | 30 | 174 | 82 | +428.8 | -65.2 | . | -15.3 | . | +59.0 | +57.2 | +6.9 | -6.5 | +397.6 |
| pgb_c20_9y | 30 | 172 | 81 | +445.0 | -66.1 | . | -15.3 | . | +63.3 | +57.2 | +6.9 | -6.5 | +417.3 |
| pm_c20_9y | 30 | 145 | 69 | +395.3 | -61.9 | . | -15.3 | . | +68.2 | +57.2 | +6.9 | -6.5 | +379.6 |
| lw_c20_9y | 30 | 172 | 81 | +439.2 | -66.1 | . | -15.3 | . | +63.3 | +57.2 | +6.9 | -6.5 | +411.9 |
| ts_c20_9y | 29 | 178 | 82 | +321.1 | -65.2 | . | -15.3 | . | +59.0 | -9.7 | +6.9 | -11.9 | +286.6 |
| c20_9y | 30 | 172 | 81 | +439.2 | -66.1 | . | -15.3 | . | +63.3 | +57.2 | +6.9 | -6.5 | +411.9 |
| lvl_trail_re | 32 | 212 | 82 | -62.7 | +33.6 | -12.8 | -1.8 | +1.0 | -17.6 | -14.4 | -53.7 | +25.2 | -80.8 |
| sq_expand | 30 | 74 | 34 | +236.9 | +19.5 | -9.8 | -11.4 | -15.2 | +29.2 | +13.3 | +45.2 | -6.3 | +222.6 |
| rev_fbreak | 21 | 32 | 14 | +43.5 | . | +20.2 | . | -25.9 | . | . | +20.8 | +2.9 | +36.6 |
| noise_brk | 14 | 31 | 17 | -31.8 | . | -30.0 | +14.1 | -17.2 | . | -4.7 | -9.5 | . | -38.4 |
| itm_vw | 4 | 27 | 14 | -14.9 | +90.0 | . | . | . | -34.7 | . | . | . | -14.5 |
| ec_noise_brk | 10 | 23 | 9 | -73.6 | . | -26.8 | +14.1 | -5.0 | . | -4.7 | -9.5 | . | -80.1 |
| mem_brk | 1 | 1 | 0 | -12.1 | . | . | . | -12.1 | . | . | . | . | -12.3 |
| mem_day | 1 | 3 | 3 | +13.2 | . | . | . | . | . | . | +13.2 | . | +12.1 |

## `conductor` net of the spread (report only)

Fills are at the last traded price (owner's rule). The right-hand column prices the same trades at the ask going in and the bid coming out.

| day | trades | with both quotes | day % at the last price | day % at the ask and the bid |
|---|---|---|---|---|
| 2026-12-22 | 6 | 6 | -35.3 | -38.7 |
| 2026-12-23 | 4 | 4 | +2.5 | +5.3 |
| 2026-12-24 | 4 | 4 | +19.1 | +20.5 |
| 2026-12-28 | 4 | 4 | +22.2 | +14.7 |
| 2026-12-29 | 2 | 2 | +41.8 | +38.2 |
| 2026-12-30 | 5 | 5 | +4.9 | +3.9 |
| 2026-12-31 | 8 | 8 | -40.4 | -41.5 |
| 2027-01-01 | 3 | 3 | +21.0 | +22.5 |

## Where `conductor`'s day went on 2027-01-01 (report only)

| State, 09:15 to 15:30 | Minutes | Share |
|---|---|---|
| Holding a trade | 49 | 13 % |
| Waiting for a fill | 0 | 0 % |
| Flat: data blackout | 1 | 0 % |
| Flat: no eligible trigger | 325 | 87 % |

| What happened to the pool's triggers | Count |
|---|---|
| Moments a pool book fired (sibling books on one second count once) | 3 |
| Taken by the account | 3 |
| ... filled | 3 |
| ... released without a fill | 0 |
| Not taken: the account was occupied | 0 |
| Not taken: refused by a rule, the bench or the delta line | 0 |
| Filler trades handed over to the main family (take-over) | 0 |
| ... sold, and the main family's entry then did not open (account left flat) | 0 |
| Filler entries dropped for the main family before they filled | 0 |
| ... dropped, and the main family's entry then did not open (account left flat) | 0 |
| Not taken: one lot was unaffordable | 0 |
| Trades closed | 3, 2 in profit |

| Pool book | Times it fired | Times the account chose it | Trades it gave the account |
|---|---|---|---|
| apex_edge | 2 | 2 | 2 |
| spot_orb45 | 1 | 1 | 1 |

A market move that fired no pool book is not counted here.

## The bench: may each filler trade, by its own record (docs/65)

A filler is a book that trades only while the main family is silent. The record is the filler's own trades inside the scenario of its rule. Live filler(s): lvl_trail_re; the others run in shadow accounts (conductor_f1 to f6).

| Filler | Kind of day | Verdict from its own earlier trades |
|---|---|---|
| lvl_trail_re | normal | **benched**: last 8 normal sessions, 14 trades, mean -5.2 %, -85 % without its best: BENCHED on normal days until its record recovers |
| lvl_trail_re | expiry | **benched**: last 4 expiry sessions, 47 trades, mean +0.4 %, -15 % without its best: BENCHED on expiry days until its record recovers |
| n02_ctl_mr | normal | in: last 8 normal sessions, 119 trades, mean +0.2 %, +13 % without its best |
| n02_ctl_mr | expiry | **benched**: last 4 expiry sessions, 61 trades, mean +0.1 %, -18 % without its best: BENCHED on expiry days until its record recovers |
| n02_relax | normal | **benched**: last 8 normal sessions, 50 trades, mean +0.1 %, -1 % without its best: BENCHED on normal days until its record recovers |
| n02_relax | expiry | in: last 4 expiry sessions, 15 trades, mean +3.3 %, +36 % without its best |
| orbfade | normal | in: last 8 normal sessions, 8 trades, mean +5.9 %, +32 % without its best |
| orbfade | expiry | in: 0 trade(s) on its last 0 expiry session(s): too few to bench |
| p02_top1 | normal | in: last 8 normal sessions, 118 trades, mean +0.1 %, +6 % without its best |
| p02_top1 | expiry | in: last 4 expiry sessions, 258 trades, mean +0.2 %, +11 % without its best |
| rev_fbreak | normal | in: last 8 normal sessions, 14 trades, mean +4.1 %, +36 % without its best |
| rev_fbreak | expiry | in: 0 trade(s) on its last 0 expiry session(s): too few to bench |
| spot_dc12_t12 | normal | in: last 8 normal sessions, 94 trades, mean +1.2 %, +87 % without its best |
| spot_dc12_t12 | expiry | **benched**: last 4 expiry sessions, 33 trades, mean +0.4 %, -24 % without its best: BENCHED on expiry days until its record recovers |
| sq_expand | normal | **benched**: last 8 normal sessions, 17 trades, mean +2.1 %, -31 % without its best: BENCHED on normal days until its record recovers |
| sq_expand | expiry | in: last 4 expiry sessions, 12 trades, mean +7.6 %, +55 % without its best |
| t28_fill | normal | in: last 8 normal sessions, 86 trades, mean +1.1 %, +83 % without its best |
| t28_fill | expiry | in: last 4 expiry sessions, 47 trades, mean +0.9 %, +8 % without its best |

## Candidate activation: rejected

The six-session test failed (docs/65 section 6; docs/66). The proposed pool was not activated. The live account retains the previous pool; conductor_candidate records the rejected proposal in shadow. The ten-session live-promotion brake has not started.

## Edge features at entry (D-136: evidence only, nothing here gates a trade)

58566 trades over 49 day(s), all books. Signed features: positive = with the trade.

| feature | n | winners median | losers median | Spearman vs return |
|---|---|---|---|---|
| basis_dev | 57715 | 0.3 | 0.6 | -0.0122 |
| iv_atm | 58566 | 16.1 | 16.1 | -0.0442 |
| iv_chg5 | 58396 | -0.04 | -0.03 | -0.0202 |
| rv15 | 57622 | 9.78 | 9.78 | -0.00883 |
| iv_rv | 57622 | 1.64 | 1.68 | -0.0461 |
| fut_imb5 | 58566 | -0.043 | -0.077 | 0.0313 |
| fut_tot_imb | 58566 | 0.034 | 0.018 | 0.0327 |
| wall_up | 49892 | 121 | 126 | -0.029 |
| wall_dn | 43593 | 97 | 111 | -0.00826 |
| pcr | 57715 | 0.919 | 0.916 | 0.0121 |
| imp_rng | 56809 | 82.5 | 84.6 | -0.0305 |
| imp_d | 56809 | 1 | -1 | 0.0346 |
| imp_f | 56809 | 0.249 | 0.247 | 0.0166 |
| fut_ofi60 | 58565 | 2.26 | 2.2 | -0.0151 |
| syn_dev | 57715 | 0.4 | 0.39 | -0.0245 |
| fut_micro | 58565 | 0 | 0 | 0.012 |
| v_min30 | 56245 | 61 | 62.1 | -0.0231 |
| imp_with | 56809 | 1 | 1 | -0.0253 |
| wall_room | 46500 | 126 | 119 | 0.0104 |

A feature earns a pre-registered gate only when its sign holds on every recorded day and on new days, including an up day (council 8 bar).
