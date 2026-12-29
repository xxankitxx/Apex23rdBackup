# ApexOptions — learning report (2026-12-29)

Unit: return on premium per trade, % (all-in sizing). Day = log growth of the compounded trades, 100·Σln(1+r).

## Scoreboard — champion `conductor`
199 trades since 2026-11-09, Σ +188.1 %. GO line 1246.9, KILL line -312.2 → **COLLECTING**. Observed sd 17.1 % vs assumed 30 %.

### Observers (report only — they change no decision; owner items O-8 / O-9)

- Champion #6 since registration (2026-10-17); evening looks: 34 for this champion, 48 since registration. Every new champion and every look is another chance at a false GO.
- Wald lines with the observed sd 17.1 % (assumed 30 %): GO 572.8, KILL 66.6 → would be **COLLECTING**.
- SPRT on per-trade 100·ln(1+r): Σ -53.4 (mean -0.27/trade) vs GO 1246.9 / KILL -312.2 → would be **COLLECTING**.
- Betting e-value against "mean ≤ 0" (returns clipped to [−100, +300] %, λ mixture 0.05, 0.1, 0.2, 0.4, 0.8): **1.18** — ≥ 20 would reject at 5 % under any number of looks.

Day-level conditions for GO (§9.2; not wired into GO — owner item O-8e). Day = Σ ret% of the champion's trades since it took over; ≥ 1 trend day is not measured here:

- [x] ≥ 15 sessions (34)
- [x] ≥ 2 expiry days (8)
- [x] every leave-one-day-out mean > 0
- [x] total > 0 with the best day dropped
- [ ] no single day > 40 % of the total
- [x] ≥ 50 % of days net-green
- [ ] beats every control (0/3)

## Challengers (daily return vs champion since it took over; one-sided α 0.0003 each, 162 challengers; 2 passing evenings in a row to promote)

| variant | days | mean diff/day % | t | t needed | LODO | passing evenings |
|---|---|---|---|---|---|---|
| m1.5_s0.4 | 34 | +1.26 | 0.20 | 3.78 | no | 0 |
| m1.5_s0.5 | 34 | +2.56 | 0.41 | 3.78 | no | 0 |
| m1.5_s0.6 | 34 | +3.14 | 0.49 | 3.78 | yes | 0 |
| m2.0_s0.4 | 34 | +1.26 | 0.20 | 3.78 | no | 0 |
| m2.0_s0.5 | 34 | +2.56 | 0.41 | 3.78 | no | 0 |
| m2.0_s0.6 | 34 | +3.14 | 0.49 | 3.78 | yes | 0 |
| m2.5_s0.4 | 34 | +1.35 | 0.21 | 3.78 | no | 0 |
| m2.5_s0.5 | 34 | +2.56 | 0.41 | 3.78 | no | 0 |
| m2.5_s0.6 | 34 | +3.14 | 0.49 | 3.78 | yes | 0 |
| gap3_s0.4 | 34 | +2.56 | 0.39 | 3.78 | no | 0 |
| gap5_s0.4 | 34 | +1.53 | 0.23 | 3.78 | no | 0 |
| m2.0_s0.5_bookexit | 34 | +2.38 | 0.36 | 3.78 | no | 0 |
| straddle_spike | 34 | +1.07 | 0.14 | 3.78 | no | 0 |
| m2.0_s0.5_ivinterp | 34 | +2.56 | 0.41 | 3.78 | no | 0 |
| m2.0_s0.5_novol | 34 | +1.46 | 0.24 | 3.78 | no | 0 |
| m2.0_s0.5_trend | 34 | +3.17 | 0.52 | 3.78 | yes | 0 |
| spot_dc12_t12 | 34 | +1.53 | 0.20 | 3.78 | no | 0 |
| spot_dc12_t12_first | 34 | -11.61 | -1.60 | 3.78 | no | 0 |
| spot_dc12_t12_1130 | 34 | -3.98 | -0.59 | 3.78 | no | 0 |
| spot_dc12_t12_nolock | 34 | -1.40 | -0.18 | 3.78 | no | 0 |
| spot_pb45 | 34 | -11.21 | -1.07 | 3.78 | no | 0 |
| spot_dual | 34 | -5.09 | -0.57 | 3.78 | no | 0 |
| spot_dual_rg | 34 | -2.08 | -0.24 | 3.78 | no | 0 |
| spot_dual_lvl | 34 | -1.06 | -0.13 | 3.78 | no | 0 |
| spot_ft_prem10 | 34 | -10.40 | -1.06 | 3.78 | no | 0 |
| spot_orb45 | 34 | +2.28 | 0.35 | 3.78 | no | 0 |
| m2.0_s0.5_d20 | 34 | +1.63 | 0.24 | 3.78 | no | 0 |
| m2.0_s0.5_tvfast | 34 | +2.67 | 0.42 | 3.78 | no | 0 |
| fade_switch | 34 | -3.35 | -0.36 | 3.78 | no | 0 |
| n01_absorb | 33 | +0.54 | 0.07 | 3.80 | no | 0 |
| n01_release | 33 | +3.26 | 0.49 | 3.80 | yes | 0 |
| n01_ctl_price | 33 | -23.17 | -2.36 | 3.80 | no | 0 |
| n01_ctl_flow | 33 | -1.83 | -0.28 | 3.80 | no | 0 |
| n02_relax | 33 | +2.07 | 0.28 | 3.80 | no | 0 |
| n02_ctl_mr | 33 | +1.91 | 0.23 | 3.80 | no | 0 |
| n06_lead | 33 | +2.64 | 0.41 | 3.80 | no | 0 |
| n06_ctl_breadth | 33 | -29.96 | -2.08 | 3.80 | no | 0 |
| n01_ctl_price_ind | 33 | -22.34 | -2.28 | 3.80 | no | 0 |
| s01_transmit | 33 | +0.38 | 0.05 | 3.80 | no | 0 |
| s01_ctl_cash | 33 | +4.32 | 0.58 | 3.80 | yes | 0 |
| s01_ctl_sfut | 33 | +2.57 | 0.40 | 3.80 | yes | 0 |
| s03_recruit | 33 | -3.34 | -0.42 | 3.80 | no | 0 |
| p02_clock | 33 | +4.82 | 0.55 | 3.80 | yes | 0 |
| p02_top1 | 33 | +1.13 | 0.19 | 3.80 | no | 0 |
| p02_ctl_mom | 33 | -2.29 | -0.27 | 3.80 | no | 0 |
| p05_adaptive | 33 | +4.86 | 0.59 | 3.80 | yes | 0 |
| apex_edge | 34 | +9.23 | 1.33 | 3.78 | yes | 0 |
| edge_gate_only | 34 | -0.23 | -0.03 | 3.78 | no | 0 |
| edge_bracket_only | 34 | +8.22 | 1.17 | 3.78 | yes | 0 |
| edge_breakout | 34 | -0.80 | -0.11 | 3.78 | no | 0 |
| edge_gate_trail | 34 | +2.88 | 0.40 | 3.78 | yes | 0 |
| lvl_trail | 34 | +0.87 | 0.12 | 3.78 | no | 0 |
| lvl_trail_re | 34 | -0.87 | -0.11 | 3.78 | no | 0 |
| lvl_trail_rx | 34 | -0.37 | -0.05 | 3.78 | no | 0 |
| lvl_trail_rx_c10 | 34 | +0.71 | 0.09 | 3.78 | no | 0 |
| lvl_trail_rx_be | 34 | +0.80 | 0.10 | 3.78 | no | 0 |
| lvl_trail_be | 34 | +2.04 | 0.28 | 3.78 | no | 0 |
| t28_d46 | 34 | -1.93 | -0.24 | 3.78 | no | 0 |
| t28_gap | 34 | -1.21 | -0.16 | 3.78 | no | 0 |
| t28_dur20 | 34 | -2.43 | -0.32 | 3.78 | no | 0 |
| t28_ts | 34 | +0.03 | 0.00 | 3.78 | no | 0 |
| t28_fill | 34 | +4.22 | 0.44 | 3.78 | yes | 0 |
| t28_core | 34 | -3.45 | -0.45 | 3.78 | no | 0 |
| t28_core_fill | 34 | -4.52 | -0.51 | 3.78 | no | 0 |
| t28_all | 34 | -5.46 | -0.64 | 3.78 | no | 0 |
| t28_d46_fill | 34 | -1.13 | -0.13 | 3.78 | no | 0 |
| t28_gap_ts | 34 | -0.31 | -0.04 | 3.78 | no | 0 |
| t28_ivfall | 34 | +1.18 | 0.15 | 3.78 | no | 0 |
| t28_bidpile | 34 | -2.24 | -0.29 | 3.78 | no | 0 |
| t28_st20 | 34 | -1.39 | -0.17 | 3.78 | no | 0 |
| t28_nohigh | 34 | +1.63 | 0.22 | 3.78 | no | 0 |
| t28_req | 34 | -0.50 | -0.06 | 3.78 | no | 0 |
| t28_cheap | 34 | +0.18 | 0.02 | 3.78 | no | 0 |
| t28_cheapK | 34 | -0.29 | -0.04 | 3.78 | no | 0 |
| t28_fwd | 34 | -4.74 | -0.62 | 3.78 | no | 0 |
| t28_mh15 | 34 | +1.35 | 0.18 | 3.78 | no | 0 |
| t28_tt8 | 34 | +2.26 | 0.29 | 3.78 | no | 0 |
| c20_8x | 34 | -3.66 | -0.58 | 3.78 | no | 0 |
| c20_9x | 34 | -0.92 | -0.16 | 3.78 | no | 0 |
| c20_9t | 34 | -2.16 | -0.51 | 3.78 | no | 0 |
| c20_9v | 34 | -0.65 | -0.11 | 3.78 | no | 0 |
| c20_9e | 34 | -6.30 | -0.85 | 3.78 | no | 0 |
| c20_9h | 34 | -3.77 | -0.61 | 3.78 | no | 0 |
| c20_9s | 34 | +0.65 | 0.12 | 3.78 | no | 0 |
| c20_9y | 34 | +0.50 | 0.10 | 3.78 | no | 0 |
| spot_dc12_t12_r002 | 34 | +5.71 | 0.77 | 3.78 | yes | 0 |
| spot_pb45_r002 | 34 | -0.86 | -0.09 | 3.78 | no | 0 |
| spot_orb45_r002 | 34 | +2.89 | 0.47 | 3.78 | no | 0 |
| m1.5_s0.4_r002 | 34 | +1.63 | 0.25 | 3.78 | no | 0 |
| gap3_s0.4_r002 | 34 | +2.17 | 0.33 | 3.78 | no | 0 |
| fade_switch_r002 | 34 | +1.90 | 0.20 | 3.78 | no | 0 |
| c20_9x_r002 | 34 | +2.21 | 0.39 | 3.78 | no | 0 |
| spot_dc12_t12_first_r003 | 34 | -12.32 | -1.61 | 3.78 | no | 0 |
| spot_orb45_r003 | 34 | +3.04 | 0.47 | 3.78 | no | 0 |
| m1.5_s0.4_r003 | 34 | +1.29 | 0.20 | 3.78 | no | 0 |
| gap3_s0.4_r003 | 34 | +2.56 | 0.39 | 3.78 | no | 0 |
| c20_9x_r004 | 34 | +0.64 | 0.11 | 3.78 | no | 0 |
| spot_orb45_r005 | 34 | +2.28 | 0.35 | 3.78 | no | 0 |
| fx_c20_9y | 33 | +0.93 | 0.15 | 3.80 | no | 0 |
| fr_c20_9y | 33 | +0.47 | 0.08 | 3.80 | no | 0 |
| rx_c20_9y | 32 | +1.60 | 0.29 | 3.81 | no | 0 |
| tp_c20_9y | 30 | +1.41 | 0.23 | 3.84 | no | 0 |
| pgb_c20_9y | 30 | +2.07 | 0.36 | 3.84 | no | 0 |
| pm_c20_9y | 30 | +3.94 | 0.75 | 3.84 | yes | 0 |
| conductor_sl | 30 | -1.46 | -0.30 | 3.84 | no | 0 |
| conductor_wp60 | 30 | +0.60 | 0.10 | 3.84 | no | 0 |
| thr_sis | 30 | -8.70 | -1.11 | 3.84 | no | 0 |
| thr_hw | 30 | -3.34 | -0.40 | 3.84 | no | 0 |
| st15_c20_9y | 30 | +1.02 | 0.18 | 3.84 | no | 0 |
| conductor_d1 | 30 | -11.53 | -2.13 | 3.84 | no | 0 |
| fade20 | 30 | +2.07 | 0.28 | 3.84 | no | 0 |
| fade60 | 30 | +0.70 | 0.10 | 3.84 | no | 0 |
| conductor_fd | 30 | +0.67 | 0.13 | 3.84 | no | 0 |
| orbfade | 30 | +4.73 | 0.62 | 3.84 | yes | 0 |
| conductor_fo | 30 | +0.34 | 0.05 | 3.84 | no | 0 |
| fade60x | 30 | +3.82 | 0.55 | 3.84 | yes | 0 |
| fade3x | 30 | +1.40 | 0.17 | 3.84 | no | 0 |
| conductor_xs | 30 | -1.55 | -0.34 | 3.84 | no | 0 |
| conductor_rt | 30 | -0.82 | -0.17 | 3.84 | no | 0 |
| lw_c20_9y | 30 | +1.86 | 0.32 | 3.84 | no | 0 |
| conductor_v1 | 29 | -1.71 | -0.25 | 3.86 | no | 0 |
| conductor_candidate | 29 | -0.42 | -0.07 | 3.86 | no | 0 |
| ts_c20_9y | 29 | +0.16 | 0.03 | 3.86 | no | 0 |
| conductor_m | 29 | -1.60 | -0.34 | 3.86 | no | 0 |
| conductor_g1 | 29 | -1.13 | -0.24 | 3.86 | no | 0 |
| conductor_g2 | 29 | -5.43 | -0.78 | 3.86 | no | 0 |
| conductor_g3 | 29 | -2.14 | -0.40 | 3.86 | no | 0 |
| conductor_g4 | 29 | +0.69 | 0.13 | 3.86 | no | 0 |
| conductor_f1 | 29 | -3.88 | -0.73 | 3.86 | no | 0 |
| conductor_f2 | 29 | -1.60 | -0.34 | 3.86 | no | 0 |
| conductor_f3 | 29 | -1.45 | -0.26 | 3.86 | no | 0 |
| conductor_f4 | 29 | -1.95 | -0.35 | 3.86 | no | 0 |
| conductor_f5 | 29 | -1.62 | -0.31 | 3.86 | no | 0 |
| conductor_f6 | 29 | -0.60 | -0.13 | 3.86 | no | 0 |
| conductor_ts | 29 | +2.81 | 0.45 | 3.86 | no | 0 |
| conductor_alt | 29 | -0.93 | -0.19 | 3.86 | no | 0 |
| sq_expand | 29 | +5.20 | 0.82 | 3.86 | yes | 0 |
| rev_fbreak | 29 | +1.79 | 0.22 | 3.86 | no | 0 |
| ch_break | 28 | +3.55 | 0.55 | 3.87 | no | 0 |
| adv_expand | 25 | -11.48 | -1.07 | 3.94 | no | 0 |
| conductor_f7 | 29 | -0.37 | -0.07 | 3.86 | no | 0 |
| conductor_f8 | 29 | -1.33 | -0.25 | 3.86 | no | 0 |
| conductor_nd | 25 | +1.32 | 0.14 | 3.94 | no | 0 |
| conductor_rg | 25 | +3.17 | 0.66 | 3.94 | yes | 0 |
| conductor_av | 16 | +7.97 | 1.00 | 4.31 | yes | 0 |
| conductor_cy | 11 | +1.11 | 0.13 | 4.91 | no | 0 |
| conductor_p1 | 11 | -5.98 | -0.67 | 4.91 | no | 0 |
| conductor_fl | 11 | -2.71 | -0.38 | 4.91 | no | 0 |
| conductor_c9s | 11 | -0.24 | -0.03 | 4.91 | no | 0 |
| conductor_cxe | 9 | +2.89 | 0.27 | 5.44 | no | 0 |
| conductor_four | 9 | +1.97 | 0.18 | 5.44 | no | 0 |
| conductor_alpha | 9 | -16.38 | -0.76 | 5.44 | no | 0 |
| conductor_s17 | 7 | -28.10 | -1.26 | 6.53 | no | 0 |
| conductor_pf | 3 | -22.24 | -2.74 | 40.23 | no | 0 |
| conductor_p4 | 3 | -17.75 | -0.99 | 40.23 | no | 0 |
| conductor_pp | 3 | +2.80 | 0.77 | 40.23 | yes | 0 |
| conductor_pl | 2 | +0.00 | 0.00 | 50.00 | no | 0 |
| mem_brk | 8 | +2.08 | 0.18 | 5.87 | no | 0 |
| itm_vw | 16 | -2.47 | -0.21 | 4.31 | no | 0 |
| ec_noise_brk | 11 | +0.82 | 0.10 | 4.91 | no | 0 |
| noise_brk | 19 | +0.17 | 0.02 | 4.14 | no | 0 |
| conductor_y23 | 3 | -55.17 | -1.47 | 40.23 | no | 0 |


## Controls (current champion minus control, daily return % since registration; the champion must beat these)

| control | days | champion ahead by %/day | t | t needed | verdict |
|---|---|---|---|---|---|
| futures_only | 34 | -1.35 | -0.20 | 2.22 | control is ahead |
| random_entry | 34 | +4.16 | 0.47 | 2.22 | not distinguishable yet |
| premium_momentum | 34 | +21.76 | 2.04 | 2.22 | not distinguishable yet |

## Advisors (screen: would-have vetoes on the ungated champion; decision: the gated book)

| advisor | trades | vetoed | mean all % | mean kept % | gain/trade % | top-winners vetoed | LODO | status |
|---|---|---|---|---|---|---|---|---|
| iv_late | 318 | 1 | +0.85 | +0.85 | +0.00 | 0% | no | advisory |
| room | 318 | 30 | +0.85 | +0.59 | -0.26 | 10% | no | advisory |
| coherence | 318 | 223 | +0.85 | -0.19 | -1.03 | 77% | no | advisory |
| force | 318 | 16 | +0.85 | +1.00 | +0.16 | 5% | no | advisory |
| episode | 318 | 5 | +0.85 | +0.62 | -0.23 | 4% | no | advisory |
| book | 318 | 112 | +0.85 | +0.28 | -0.57 | 36% | no | advisory |
| premium | 318 | 64 | +0.85 | +1.16 | +0.31 | 15% | no | advisory |
| quiet | 318 | 0 | +0.85 | +0.85 | +0.00 | 0% | no | advisory |
| bank | 318 | 55 | +0.85 | +0.91 | +0.07 | 19% | no | advisory |
| event | 318 | 5 | +0.85 | +0.95 | +0.11 | 1% | no | advisory |
| gamma_leg | 318 | 3 | +0.85 | +0.87 | +0.03 | 1% | no | advisory |
| gex_room | 318 | 126 | +0.85 | +1.30 | +0.45 | 35% | no | advisory |
| regime | 318 | 198 | +0.85 | +1.77 | +0.92 | 60% | no | advisory |

## Trades by regime at entry

| book | regime | trades | mean return % | win rate |
|---|---|---|---|---|
| conductor | BREAKOUT | 8 | +3.83 | 50% |
| conductor | COMPRESSION | 32 | -0.34 | 34% |
| conductor | DIRECTIONAL | 65 | -0.14 | 37% |
| conductor | EXHAUSTION | 10 | +6.91 | 70% |
| conductor | RANGE | 23 | +2.04 | 48% |
| conductor | UNCERTAIN | 41 | -1.63 | 39% |
| conductor | WARMING | 20 | +6.43 | 60% |
| RAW | BREAKOUT | 10 | -7.33 | 20% |
| RAW | COMPRESSION | 54 | -2.13 | 28% |
| RAW | DIRECTIONAL | 107 | +3.49 | 49% |
| RAW | EXHAUSTION | 5 | -3.46 | 20% |
| RAW | RANGE | 54 | +0.34 | 50% |
| RAW | UNCERTAIN | 62 | +0.17 | 44% |
| RAW | WARMING | 26 | +2.75 | 54% |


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
The learning loop does not change books during the Conductor's forward tests. It would not have changed anything tonight.

Champion for the next session: **`conductor`** · gates: none · candidates: none

## Record integrity

- 1 recorded non-trading day(s) carry trades (special session, or sim/test data?): 2026-10-18

## Shadow accounts beside the live Conductor (from 2026-11-16; report only)

Each day's figure compounds that day's all-in trades. The total adds the days: capital is fresh every day. The last column is the same total with every trade priced at the ask going in and the bid coming out (where both quotes were recorded): read that one for a book that trades many times a day.

`conductor` is the pair account from 2026-12-24 and the account before it on earlier days: its total here (and every comparison with `conductor` above) mixes the two. The account that traded on 23 Dec goes on as `conductor_y23`. For the new account alone read the daily scorecard.

| account / book | days | trades | winners | sum of day % | 12-17 | 12-18 | 12-21 | 12-22 | 12-23 | 12-24 | 12-28 | 12-29 | at the ask and the bid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **conductor** (live) | 30 | 177 | 76 | +191.5 | -38.4 | +5.0 | -15.9 | -35.3 | +2.5 | +19.1 | +22.2 | +41.8 | +156.9 |
| conductor_v1 | 26 | 183 | 84 | +281.5 | +2.5 | +5.4 | -28.2 | -77.0 | . | -15.3 | . | +63.3 | +248.7 |
| conductor_candidate | 27 | 225 | 100 | +456.5 | +0.2 | -2.0 | -28.2 | -66.1 | . | -15.3 | . | +26.9 | +424.4 |
| conductor_m | 29 | 266 | 118 | +215.5 | -21.3 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | +147.1 |
| conductor_ts | 28 | 281 | 127 | +404.9 | -21.3 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | +333.3 |
| conductor_alt | 29 | 266 | 118 | +241.1 | -21.3 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | +171.1 |
| conductor_g1 | 27 | 216 | 92 | +195.3 | -3.3 | +27.0 | +34.9 | -65.3 | -4.4 | +6.6 | +7.6 | +84.0 | +140.4 |
| conductor_g2 | 27 | 201 | 85 | +121.0 | -3.3 | +11.5 | +50.4 | -10.7 | -4.4 | +4.8 | +7.6 | +51.5 | +84.7 |
| conductor_g3 | 28 | 213 | 93 | +44.9 | -22.0 | +37.6 | -23.3 | -58.4 | -27.8 | +2.8 | +4.9 | +59.0 | -12.0 |
| conductor_g4 | 24 | 187 | 83 | +252.5 | +2.5 | -4.7 | +48.0 | -65.3 | -8.4 | +8.8 | +26.6 | +84.0 | +207.5 |
| conductor_f7 | 29 | 285 | 127 | +497.7 | -21.3 | +27.5 | +50.4 | -51.7 | -27.8 | +15.0 | +26.6 | +98.9 | +433.8 |
| conductor_f8 | 29 | 279 | 124 | +257.1 | -31.0 | +27.1 | +121.3 | -65.3 | -13.2 | +15.0 | +26.6 | +84.0 | +186.8 |
| conductor_f1 | 29 | 348 | 146 | +308.8 | -21.3 | +27.5 | +54.6 | -65.3 | -27.8 | +15.0 | +22.5 | -21.4 | +224.3 |
| conductor_f2 | 29 | 266 | 118 | +215.5 | -21.3 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | +147.1 |
| conductor_f3 | 29 | 370 | 161 | +306.7 | -21.3 | +27.5 | +50.4 | -65.3 | -45.1 | +15.0 | +19.8 | +9.0 | +230.5 |
| conductor_f4 | 29 | 500 | 238 | +208.1 | -12.9 | +19.9 | +50.4 | -65.3 | -27.8 | +15.0 | +45.9 | +84.0 | +127.0 |
| conductor_f5 | 29 | 570 | 262 | +305.9 | -21.3 | +27.5 | +50.4 | -73.7 | -27.8 | +15.0 | +26.6 | +126.5 | +151.3 |
| conductor_f6 | 29 | 302 | 139 | +251.4 | -21.3 | +27.5 | +50.4 | -61.5 | -27.8 | +15.0 | +26.6 | +108.6 | +170.1 |
| conductor_rt | 30 | 271 | 128 | +170.0 | -21.3 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | +72.8 |
| conductor_fd | 30 | 285 | 126 | +295.4 | -21.3 | +52.4 | +50.4 | -65.3 | -13.7 | +15.0 | +66.2 | +84.0 | +226.6 |
| conductor_fo | 7 | 11 | 2 | -68.3 | . | . | . | . | . | . | +1.5 | . | -65.4 |
| conductor_d1 | 30 | 377 | 170 | -38.4 | -21.3 | +27.5 | -44.3 | -65.3 | -27.8 | +15.0 | -16.4 | +84.0 | -111.5 |
| conductor_sl | 30 | 183 | 78 | +70.9 | -21.3 | +27.5 | +50.4 | -54.4 | -27.8 | +10.5 | +26.6 | -25.0 | +37.4 |
| conductor_wp60 | 30 | 238 | 109 | +64.7 | -21.3 | +27.5 | +50.4 | -60.5 | -27.8 | +15.0 | +26.6 | +12.0 | -3.9 |
| conductor_xs | 30 | 267 | 118 | +200.5 | -21.3 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | +132.5 |
| conductor_cy | 11 | 79 | 39 | -37.6 | -19.5 | +29.9 | +50.4 | -22.0 | -19.1 | +15.0 | +4.9 | -14.0 | -54.8 |
| conductor_p1 | 11 | 231 | 110 | -99.2 | -21.5 | +21.0 | +39.5 | -53.7 | -13.4 | +10.4 | -13.4 | -11.0 | -146.5 |
| conductor_fl | 11 | 83 | 37 | -92.4 | -12.4 | +27.5 | -16.0 | -20.0 | -19.1 | +15.0 | +4.9 | -14.0 | -110.1 |
| conductor_c9s | 11 | 79 | 39 | -47.3 | -19.5 | +29.9 | +50.4 | -35.5 | -19.1 | +15.0 | +4.9 | -14.0 | -63.4 |
| conductor_cxe | 9 | 59 | 29 | +20.8 | -19.5 | +29.9 | +50.4 | -20.0 | -19.1 | +15.0 | +4.9 | -14.0 | +7.4 |
| conductor_four | 9 | 59 | 27 | +12.8 | -21.3 | +27.5 | +50.4 | -20.0 | -19.1 | +15.0 | +4.9 | -14.0 | -2.0 |
| conductor_alpha | 9 | 47 | 19 | -88.1 | -29.2 | +15.6 | +50.4 | -19.3 | -19.1 | +22.1 | -17.2 | -74.2 | -98.0 |
| conductor_s17 | 7 | 32 | 13 | -112.5 | . | +5.0 | -15.9 | -35.3 | +2.5 | +19.1 | -17.2 | -70.7 | -116.5 |
| conductor_y23 | 3 | 11 | 3 | -58.1 | . | . | . | . | . | +19.1 | -17.2 | -60.0 | -59.5 |
| conductor_pf | 3 | 10 | 6 | +10.2 | . | . | . | . | . | +0.7 | -16.6 | +26.2 | +5.4 |
| conductor_p4 | 3 | 14 | 9 | +24.8 | . | . | . | . | . | +15.0 | +26.6 | -16.7 | +14.7 |
| conductor_pp | 3 | 10 | 6 | +94.9 | . | . | . | . | . | +28.0 | +17.0 | +49.9 | +88.4 |
| conductor_pl | 2 | 6 | 4 | +64.0 | . | . | . | . | . | . | +22.2 | +41.8 | +52.9 |
| fade20 | 4 | 4 | 1 | -20.7 | . | . | . | . | . | . | -1.9 | . | -17.6 |
| fade60 | 7 | 8 | 1 | -59.0 | . | . | . | . | . | . | +3.5 | . | -58.7 |
| orbfade | 23 | 23 | 13 | +78.4 | +5.9 | +14.9 | +3.2 | . | +9.8 | -14.7 | +15.5 | . | +74.5 |
| fade60x | 3 | 3 | 2 | +41.7 | . | . | . | +3.2 | . | . | . | . | +39.7 |
| fade3x | 7 | 12 | 4 | -24.8 | . | . | . | -5.4 | . | . | . | -16.3 | -32.8 |
| thr_sis | 7 | 119 | 60 | -251.5 | . | . | -46.3 | . | . | . | -23.0 | . | -257.8 |
| thr_hw | 7 | 115 | 62 | -120.5 | . | . | -28.1 | . | . | . | -58.4 | . | -138.1 |
| st15_c20_9y | 27 | 169 | 76 | +342.5 | +0.2 | -2.0 | -28.2 | -66.1 | . | -15.3 | . | +63.3 | +314.6 |
| tp_c20_9y | 27 | 166 | 76 | +371.2 | +2.5 | +5.4 | -28.2 | -65.2 | . | -15.3 | . | +59.0 | +339.6 |
| pgb_c20_9y | 27 | 164 | 75 | +387.4 | +2.5 | +5.4 | -28.2 | -66.1 | . | -15.3 | . | +63.3 | +359.3 |
| pm_c20_9y | 27 | 137 | 63 | +337.6 | +2.5 | +5.4 | -28.2 | -61.9 | . | -15.3 | . | +68.2 | +321.6 |
| lw_c20_9y | 27 | 164 | 75 | +381.6 | +2.5 | +5.4 | -28.2 | -66.1 | . | -15.3 | . | +63.3 | +353.9 |
| ts_c20_9y | 26 | 170 | 77 | +335.7 | +0.2 | -2.0 | -28.2 | -65.2 | . | -15.3 | . | +59.0 | +303.2 |
| c20_9y | 27 | 164 | 75 | +381.6 | +2.5 | +5.4 | -28.2 | -66.1 | . | -15.3 | . | +63.3 | +353.9 |
| lvl_trail_re | 29 | 196 | 78 | -19.8 | +9.6 | -6.8 | +0.1 | +33.6 | -12.8 | -1.8 | +1.0 | -17.6 | -38.9 |
| sq_expand | 27 | 65 | 30 | +184.8 | -19.5 | -11.7 | +17.9 | +19.5 | -9.8 | -11.4 | -15.2 | +29.2 | +169.5 |
| rev_fbreak | 19 | 29 | 11 | +19.8 | -12.6 | +14.3 | +47.1 | . | +20.2 | . | -25.9 | . | +13.4 |
| noise_brk | 12 | 28 | 16 | -17.7 | -31.7 | +1.5 | +50.4 | . | -30.0 | +14.1 | -17.2 | . | -24.7 |
| itm_vw | 4 | 27 | 14 | -14.9 | . | . | . | +90.0 | . | . | . | -34.7 | -14.5 |
| ec_noise_brk | 8 | 20 | 8 | -59.5 | -26.6 | +1.5 | +16.1 | . | -26.8 | +14.1 | -5.0 | . | -66.4 |
| mem_brk | 1 | 1 | 0 | -12.1 | . | . | . | . | . | . | -12.1 | . | -12.3 |

## `conductor` net of the spread (report only)

Fills are at the last traded price (owner's rule). The right-hand column prices the same trades at the ask going in and the bid coming out.

| day | trades | with both quotes | day % at the last price | day % at the ask and the bid |
|---|---|---|---|---|
| 2026-12-17 | 5 | 5 | -38.4 | -38.9 |
| 2026-12-18 | 5 | 5 | +5.0 | +2.9 |
| 2026-12-21 | 3 | 3 | -15.9 | -14.8 |
| 2026-12-22 | 6 | 6 | -35.3 | -38.7 |
| 2026-12-23 | 4 | 4 | +2.5 | +5.3 |
| 2026-12-24 | 4 | 4 | +19.1 | +20.5 |
| 2026-12-28 | 4 | 4 | +22.2 | +14.7 |
| 2026-12-29 | 2 | 2 | +41.8 | +38.2 |

## Where `conductor`'s day went on 2026-12-29 (report only)

| State, 09:15 to 15:30 | Minutes | Share |
|---|---|---|
| Holding a trade | 20 | 5 % |
| Waiting for a fill | 0 | 0 % |
| Flat: data blackout | 3 | 1 % |
| Flat: no eligible trigger | 352 | 94 % |

| What happened to the pool's triggers | Count |
|---|---|
| Moments a pool book fired (sibling books on one second count once) | 2 |
| Taken by the account | 2 |
| ... filled | 2 |
| ... released without a fill | 0 |
| Not taken: the account was occupied | 0 |
| Not taken: refused by a rule, the bench or the delta line | 0 |
| Filler trades handed over to the main family (take-over) | 0 |
| ... sold, and the main family's entry then did not open (account left flat) | 0 |
| Filler entries dropped for the main family before they filled | 0 |
| ... dropped, and the main family's entry then did not open (account left flat) | 0 |
| Not taken: one lot was unaffordable | 0 |
| Trades closed | 2, 2 in profit |

| Pool book | Times it fired | Times the account chose it | Trades it gave the account |
|---|---|---|---|
| apex_edge | 1 | 1 | 1 |
| spot_orb45 | 1 | 1 | 1 |

A market move that fired no pool book is not counted here.

## The bench: may each filler trade, by its own record (docs/65)

A filler is a book that trades only while the main family is silent. The record is the filler's own trades inside the scenario of its rule. Live filler(s): lvl_trail_re; the others run in shadow accounts (conductor_f1 to f6).

| Filler | Kind of day | Verdict from its own earlier trades |
|---|---|---|
| lvl_trail_re | normal | **benched**: last 8 normal sessions, 16 trades, mean -3.3 %, -77 % without its best: BENCHED on normal days until its record recovers |
| lvl_trail_re | expiry | **benched**: last 4 expiry sessions, 47 trades, mean +0.4 %, -15 % without its best: BENCHED on expiry days until its record recovers |
| n02_ctl_mr | normal | in: last 8 normal sessions, 142 trades, mean +0.3 %, +29 % without its best |
| n02_ctl_mr | expiry | **benched**: last 4 expiry sessions, 61 trades, mean +0.1 %, -18 % without its best: BENCHED on expiry days until its record recovers |
| n02_relax | normal | **benched**: last 8 normal sessions, 36 trades, mean -0.5 %, -24 % without its best: BENCHED on normal days until its record recovers |
| n02_relax | expiry | in: last 4 expiry sessions, 15 trades, mean +3.3 %, +36 % without its best |
| orbfade | normal | in: last 8 normal sessions, 8 trades, mean +3.7 %, +14 % without its best |
| orbfade | expiry | in: 0 trade(s) on its last 0 expiry session(s): too few to bench |
| p02_top1 | normal | **benched**: last 8 normal sessions, 59 trades, mean -0.7 %, -48 % without its best: BENCHED on normal days until its record recovers |
| p02_top1 | expiry | in: last 4 expiry sessions, 258 trades, mean +0.2 %, +11 % without its best |
| rev_fbreak | normal | in: last 8 normal sessions, 15 trades, mean +1.9 %, +6 % without its best |
| rev_fbreak | expiry | in: 0 trade(s) on its last 0 expiry session(s): too few to bench |
| spot_dc12_t12 | normal | in: last 8 normal sessions, 94 trades, mean +1.2 %, +87 % without its best |
| spot_dc12_t12 | expiry | **benched**: last 4 expiry sessions, 33 trades, mean +0.4 %, -24 % without its best: BENCHED on expiry days until its record recovers |
| sq_expand | normal | **benched**: last 8 normal sessions, 13 trades, mean -6.3 %, -102 % without its best: BENCHED on normal days until its record recovers |
| sq_expand | expiry | in: last 4 expiry sessions, 12 trades, mean +7.6 %, +55 % without its best |
| t28_fill | normal | in: last 8 normal sessions, 80 trades, mean +0.6 %, +25 % without its best |
| t28_fill | expiry | in: last 4 expiry sessions, 47 trades, mean +0.9 %, +8 % without its best |

## Candidate activation: rejected

The six-session test failed (docs/65 section 6; docs/66). The proposed pool was not activated. The live account retains the previous pool; conductor_candidate records the rejected proposal in shadow. The ten-session live-promotion brake has not started.

Expiry switch history extended: 2026-12-29 (data/learning/expiry_switch.json).

## Edge features at entry (D-136: evidence only, nothing here gates a trade)

53777 trades over 46 day(s), all books. Signed features: positive = with the trade.

| feature | n | winners median | losers median | Spearman vs return |
|---|---|---|---|---|
| basis_dev | 52926 | 0.2 | 0.65 | -0.0211 |
| iv_atm | 53777 | 16.7 | 16.6 | -0.0505 |
| iv_chg5 | 53608 | -0.04 | -0.03 | -0.0189 |
| rv15 | 52835 | 9.69 | 9.64 | -0.00703 |
| iv_rv | 52835 | 1.71 | 1.75 | -0.053 |
| fut_imb5 | 53777 | -0.045 | -0.077 | 0.0264 |
| fut_tot_imb | 53777 | 0.033 | 0.018 | 0.0318 |
| wall_up | 45605 | 115 | 117 | -0.0206 |
| wall_dn | 40680 | 104 | 118 | -0.0103 |
| pcr | 52926 | 0.909 | 0.908 | 0.0194 |
| imp_rng | 52020 | 82.2 | 84.9 | -0.0366 |
| imp_d | 52020 | 1 | -1 | 0.0419 |
| imp_f | 52020 | 0.246 | 0.24 | 0.0259 |
| fut_ofi60 | 53776 | 2.31 | 2.44 | -0.0239 |
| syn_dev | 52926 | 0.4 | 0.44 | -0.0317 |
| fut_micro | 53776 | 0 | 0 | 0.00894 |
| v_min30 | 51458 | 60.6 | 61.1 | -0.0236 |
| imp_with | 52020 | 1 | 1 | -0.0332 |
| wall_room | 42902 | 127 | 116 | 0.018 |

A feature earns a pre-registered gate only when its sign holds on every recorded day and on new days, including an up day (council 8 bar).
