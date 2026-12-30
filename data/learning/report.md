# ApexOptions — learning report (2026-12-30)

Unit: return on premium per trade, % (all-in sizing). Day = log growth of the compounded trades, 100·Σln(1+r).

## Scoreboard — champion `conductor`
204 trades since 2026-11-09, Σ +196.1 %. GO line 1253.1, KILL line -305.9 → **KILL — limit reached, nothing changed (record-only)**. Observed sd 17.0 % vs assumed 30 %.

### Observers (report only — they change no decision; owner items O-8 / O-9)

- Champion #6 since registration (2026-10-17); evening looks: 35 for this champion, 49 since registration. Every new champion and every look is another chance at a false GO.
- Wald lines with the observed sd 17.0 % (assumed 30 %): GO 574.7, KILL 75.3 → would be **KILL**.
- SPRT on per-trade 100·ln(1+r): Σ -48.6 (mean -0.24/trade) vs GO 1253.1 / KILL -305.9 → would be **KILL**.
- Betting e-value against "mean ≤ 0" (returns clipped to [−100, +300] %, λ mixture 0.05, 0.1, 0.2, 0.4, 0.8): **1.20** — ≥ 20 would reject at 5 % under any number of looks.

Day-level conditions for GO (§9.2; not wired into GO — owner item O-8e). Day = Σ ret% of the champion's trades since it took over; ≥ 1 trend day is not measured here:

- [x] ≥ 15 sessions (35)
- [x] ≥ 2 expiry days (8)
- [x] every leave-one-day-out mean > 0
- [x] total > 0 with the best day dropped
- [ ] no single day > 40 % of the total
- [x] ≥ 50 % of days net-green
- [ ] beats every control (0/3)

## Challengers (daily return vs champion since it took over; one-sided α 0.0003 each, 162 challengers; 2 passing evenings in a row to promote)

| variant | days | mean diff/day % | t | t needed | LODO | passing evenings |
|---|---|---|---|---|---|---|
| m1.5_s0.4 | 35 | +1.08 | 0.17 | 3.77 | no | 0 |
| m1.5_s0.5 | 35 | +2.34 | 0.39 | 3.77 | no | 0 |
| m1.5_s0.6 | 35 | +2.81 | 0.45 | 3.77 | no | 0 |
| m2.0_s0.4 | 35 | +1.08 | 0.17 | 3.77 | no | 0 |
| m2.0_s0.5 | 35 | +2.34 | 0.39 | 3.77 | no | 0 |
| m2.0_s0.6 | 35 | +2.81 | 0.45 | 3.77 | no | 0 |
| m2.5_s0.4 | 35 | +1.17 | 0.19 | 3.77 | no | 0 |
| m2.5_s0.5 | 35 | +2.34 | 0.39 | 3.77 | no | 0 |
| m2.5_s0.6 | 35 | +2.81 | 0.45 | 3.77 | no | 0 |
| gap3_s0.4 | 35 | +2.36 | 0.37 | 3.77 | no | 0 |
| gap5_s0.4 | 35 | +1.33 | 0.21 | 3.77 | no | 0 |
| m2.0_s0.5_bookexit | 35 | +2.19 | 0.34 | 3.77 | no | 0 |
| straddle_spike | 35 | +0.90 | 0.12 | 3.77 | no | 0 |
| m2.0_s0.5_ivinterp | 35 | +2.34 | 0.39 | 3.77 | no | 0 |
| m2.0_s0.5_novol | 35 | +1.29 | 0.22 | 3.77 | no | 0 |
| m2.0_s0.5_trend | 35 | +2.93 | 0.49 | 3.77 | no | 0 |
| spot_dc12_t12 | 35 | +0.44 | 0.06 | 3.77 | no | 0 |
| spot_dc12_t12_first | 35 | -12.07 | -1.71 | 3.77 | no | 0 |
| spot_dc12_t12_1130 | 35 | -4.92 | -0.75 | 3.77 | no | 0 |
| spot_dc12_t12_nolock | 35 | -2.41 | -0.32 | 3.77 | no | 0 |
| spot_pb45 | 35 | -10.79 | -1.06 | 3.77 | no | 0 |
| spot_dual | 35 | -4.85 | -0.56 | 3.77 | no | 0 |
| spot_dual_rg | 35 | -1.92 | -0.23 | 3.77 | no | 0 |
| spot_dual_lvl | 35 | -1.84 | -0.24 | 3.77 | no | 0 |
| spot_ft_prem10 | 35 | -9.10 | -0.95 | 3.77 | no | 0 |
| spot_orb45 | 35 | +2.27 | 0.36 | 3.77 | no | 0 |
| m2.0_s0.5_d20 | 35 | +1.51 | 0.23 | 3.77 | no | 0 |
| m2.0_s0.5_tvfast | 35 | +2.45 | 0.40 | 3.77 | no | 0 |
| fade_switch | 35 | -2.84 | -0.31 | 3.77 | no | 0 |
| n01_absorb | 34 | +0.39 | 0.05 | 3.78 | no | 0 |
| n01_release | 34 | +3.02 | 0.47 | 3.78 | no | 0 |
| n01_ctl_price | 34 | -22.50 | -2.36 | 3.78 | no | 0 |
| n01_ctl_flow | 34 | -2.52 | -0.40 | 3.78 | no | 0 |
| n02_relax | 34 | +1.81 | 0.25 | 3.78 | no | 0 |
| n02_ctl_mr | 34 | +2.64 | 0.32 | 3.78 | no | 0 |
| n06_lead | 34 | +2.39 | 0.38 | 3.78 | no | 0 |
| n06_ctl_breadth | 34 | -28.93 | -2.07 | 3.78 | no | 0 |
| n01_ctl_price_ind | 34 | -21.69 | -2.28 | 3.78 | no | 0 |
| s01_transmit | 34 | +0.00 | 0.00 | 3.78 | no | 0 |
| s01_ctl_cash | 34 | +4.16 | 0.57 | 3.78 | yes | 0 |
| s01_ctl_sfut | 34 | +2.19 | 0.35 | 3.78 | no | 0 |
| s03_recruit | 34 | -3.84 | -0.50 | 3.78 | no | 0 |
| p02_clock | 34 | +3.16 | 0.37 | 3.78 | no | 0 |
| p02_top1 | 34 | +0.85 | 0.15 | 3.78 | no | 0 |
| p02_ctl_mom | 34 | -3.20 | -0.38 | 3.78 | no | 0 |
| p05_adaptive | 34 | +5.60 | 0.70 | 3.78 | yes | 0 |
| apex_edge | 35 | +8.78 | 1.30 | 3.77 | yes | 0 |
| edge_gate_only | 35 | -1.03 | -0.14 | 3.77 | no | 0 |
| edge_bracket_only | 35 | +7.79 | 1.14 | 3.77 | yes | 0 |
| edge_breakout | 35 | +1.03 | 0.14 | 3.77 | no | 0 |
| edge_gate_trail | 35 | +2.22 | 0.31 | 3.77 | no | 0 |
| lvl_trail | 35 | +0.26 | 0.04 | 3.77 | no | 0 |
| lvl_trail_re | 35 | -1.43 | -0.19 | 3.77 | no | 0 |
| lvl_trail_rx | 35 | -0.94 | -0.12 | 3.77 | no | 0 |
| lvl_trail_rx_c10 | 35 | +0.10 | 0.01 | 3.77 | no | 0 |
| lvl_trail_rx_be | 35 | +0.20 | 0.03 | 3.77 | no | 0 |
| lvl_trail_be | 35 | +1.40 | 0.20 | 3.77 | no | 0 |
| t28_d46 | 35 | -2.46 | -0.32 | 3.77 | no | 0 |
| t28_gap | 35 | -1.76 | -0.23 | 3.77 | no | 0 |
| t28_dur20 | 35 | -2.94 | -0.39 | 3.77 | no | 0 |
| t28_ts | 35 | -0.56 | -0.07 | 3.77 | no | 0 |
| t28_fill | 35 | +6.29 | 0.66 | 3.77 | yes | 0 |
| t28_core | 35 | -3.95 | -0.53 | 3.77 | no | 0 |
| t28_core_fill | 35 | -2.93 | -0.33 | 3.77 | no | 0 |
| t28_all | 35 | -3.71 | -0.44 | 3.77 | no | 0 |
| t28_d46_fill | 35 | +0.44 | 0.05 | 3.77 | no | 0 |
| t28_gap_ts | 35 | -0.89 | -0.12 | 3.77 | no | 0 |
| t28_ivfall | 35 | +0.56 | 0.07 | 3.77 | no | 0 |
| t28_bidpile | 35 | -2.76 | -0.37 | 3.77 | no | 0 |
| t28_st20 | 35 | -1.93 | -0.25 | 3.77 | no | 0 |
| t28_nohigh | 35 | +1.01 | 0.14 | 3.77 | no | 0 |
| t28_req | 35 | -0.58 | -0.07 | 3.77 | no | 0 |
| t28_cheap | 35 | +0.08 | 0.01 | 3.77 | no | 0 |
| t28_cheapK | 35 | -0.86 | -0.11 | 3.77 | no | 0 |
| t28_fwd | 35 | -4.81 | -0.64 | 3.77 | no | 0 |
| t28_mh15 | 35 | +1.01 | 0.14 | 3.77 | no | 0 |
| t28_tt8 | 35 | +1.61 | 0.21 | 3.77 | no | 0 |
| c20_8x | 35 | -2.09 | -0.33 | 3.77 | no | 0 |
| c20_9x | 35 | +0.26 | 0.04 | 3.77 | no | 0 |
| c20_9t | 35 | -0.89 | -0.21 | 3.77 | no | 0 |
| c20_9v | 35 | -0.44 | -0.08 | 3.77 | no | 0 |
| c20_9e | 35 | -4.96 | -0.68 | 3.77 | no | 0 |
| c20_9h | 35 | -2.51 | -0.41 | 3.77 | no | 0 |
| c20_9s | 35 | +0.29 | 0.05 | 3.77 | no | 0 |
| c20_9y | 35 | +1.65 | 0.32 | 3.77 | no | 0 |
| spot_dc12_t12_r002 | 35 | +5.61 | 0.78 | 3.77 | yes | 0 |
| spot_pb45_r002 | 35 | -0.97 | -0.11 | 3.77 | no | 0 |
| spot_orb45_r002 | 35 | +2.86 | 0.48 | 3.77 | no | 0 |
| m1.5_s0.4_r002 | 35 | +1.42 | 0.23 | 3.77 | no | 0 |
| gap3_s0.4_r002 | 35 | +1.97 | 0.30 | 3.77 | no | 0 |
| fade_switch_r002 | 35 | +3.04 | 0.33 | 3.77 | yes | 0 |
| c20_9x_r002 | 35 | +2.27 | 0.41 | 3.77 | no | 0 |
| spot_dc12_t12_first_r003 | 35 | -12.82 | -1.72 | 3.77 | no | 0 |
| spot_orb45_r003 | 35 | +3.01 | 0.48 | 3.77 | yes | 0 |
| m1.5_s0.4_r003 | 35 | +1.11 | 0.18 | 3.77 | no | 0 |
| gap3_s0.4_r003 | 35 | +2.36 | 0.37 | 3.77 | no | 0 |
| c20_9x_r004 | 35 | +1.98 | 0.34 | 3.77 | no | 0 |
| spot_orb45_r005 | 35 | +2.27 | 0.36 | 3.77 | no | 0 |
| fx_c20_9y | 34 | +0.29 | 0.05 | 3.78 | no | 0 |
| fr_c20_9y | 34 | +1.64 | 0.30 | 3.78 | no | 0 |
| rx_c20_9y | 33 | +2.78 | 0.51 | 3.80 | no | 0 |
| tp_c20_9y | 31 | +2.67 | 0.44 | 3.82 | no | 0 |
| pgb_c20_9y | 31 | +3.31 | 0.58 | 3.82 | no | 0 |
| pm_c20_9y | 31 | +5.12 | 0.98 | 3.82 | yes | 0 |
| conductor_sl | 31 | -1.59 | -0.34 | 3.82 | no | 0 |
| conductor_wp60 | 31 | +0.41 | 0.07 | 3.82 | no | 0 |
| thr_sis | 31 | -8.58 | -1.13 | 3.82 | no | 0 |
| thr_hw | 31 | -3.38 | -0.42 | 3.82 | no | 0 |
| st15_c20_9y | 31 | +0.50 | 0.09 | 3.82 | no | 0 |
| conductor_d1 | 31 | -11.33 | -2.16 | 3.82 | no | 0 |
| fade20 | 31 | +1.95 | 0.28 | 3.82 | no | 0 |
| fade60 | 31 | +0.18 | 0.03 | 3.82 | no | 0 |
| conductor_fd | 31 | +0.83 | 0.16 | 3.82 | no | 0 |
| orbfade | 31 | +4.62 | 0.62 | 3.82 | yes | 0 |
| conductor_fo | 31 | -0.07 | -0.01 | 3.82 | no | 0 |
| fade60x | 31 | +3.54 | 0.53 | 3.82 | yes | 0 |
| fade3x | 31 | +1.19 | 0.15 | 3.82 | no | 0 |
| conductor_xs | 31 | -1.68 | -0.38 | 3.82 | no | 0 |
| conductor_rt | 31 | -0.97 | -0.21 | 3.82 | no | 0 |
| lw_c20_9y | 31 | +3.10 | 0.54 | 3.82 | no | 0 |
| conductor_v1 | 30 | -0.30 | -0.05 | 3.84 | no | 0 |
| conductor_candidate | 30 | +0.02 | 0.00 | 3.84 | no | 0 |
| ts_c20_9y | 30 | -0.35 | -0.06 | 3.84 | no | 0 |
| conductor_m | 30 | -1.73 | -0.38 | 3.84 | no | 0 |
| conductor_g1 | 30 | -1.34 | -0.29 | 3.84 | no | 0 |
| conductor_g2 | 30 | -5.87 | -0.88 | 3.84 | no | 0 |
| conductor_g3 | 30 | -2.48 | -0.48 | 3.84 | no | 0 |
| conductor_g4 | 30 | +0.71 | 0.14 | 3.84 | no | 0 |
| conductor_f1 | 30 | -3.93 | -0.76 | 3.84 | no | 0 |
| conductor_f2 | 30 | -1.73 | -0.38 | 3.84 | no | 0 |
| conductor_f3 | 30 | -0.01 | -0.00 | 3.84 | no | 0 |
| conductor_f4 | 30 | -2.05 | -0.38 | 3.84 | no | 0 |
| conductor_f5 | 30 | -1.75 | -0.35 | 3.84 | no | 0 |
| conductor_f6 | 30 | -0.76 | -0.17 | 3.84 | no | 0 |
| conductor_ts | 30 | +2.53 | 0.42 | 3.84 | no | 0 |
| conductor_alt | 30 | -1.08 | -0.23 | 3.84 | no | 0 |
| sq_expand | 30 | +5.29 | 0.86 | 3.84 | yes | 0 |
| rev_fbreak | 30 | +1.57 | 0.20 | 3.84 | no | 0 |
| ch_break | 29 | +6.40 | 0.93 | 3.86 | yes | 0 |
| adv_expand | 26 | -8.84 | -0.83 | 3.91 | no | 0 |
| conductor_f7 | 30 | -0.54 | -0.11 | 3.84 | no | 0 |
| conductor_f8 | 30 | -1.47 | -0.29 | 3.84 | no | 0 |
| conductor_nd | 26 | +4.17 | 0.43 | 3.91 | yes | 0 |
| conductor_rg | 26 | +2.83 | 0.62 | 3.91 | no | 0 |
| conductor_av | 17 | +7.22 | 0.96 | 4.25 | yes | 0 |
| conductor_cy | 12 | +2.32 | 0.29 | 4.73 | no | 0 |
| conductor_p1 | 12 | -5.16 | -0.63 | 4.73 | no | 0 |
| conductor_fl | 12 | -2.04 | -0.31 | 4.73 | no | 0 |
| conductor_c9s | 12 | -0.53 | -0.07 | 4.73 | no | 0 |
| conductor_cxe | 10 | +2.23 | 0.23 | 5.13 | no | 0 |
| conductor_four | 10 | +1.22 | 0.13 | 5.13 | no | 0 |
| conductor_alpha | 10 | -15.22 | -0.79 | 5.13 | no | 0 |
| conductor_s17 | 8 | -24.95 | -1.28 | 5.87 | no | 0 |
| conductor_pf | 4 | -20.28 | -3.35 | 15.21 | no | 0 |
| conductor_p4 | 4 | -14.69 | -1.13 | 15.21 | no | 0 |
| conductor_pp | 4 | +4.06 | 1.42 | 15.21 | yes | 0 |
| conductor_pl | 3 | +0.00 | 0.00 | 40.23 | no | 0 |
| mem_brk | 9 | +1.31 | 0.13 | 5.44 | no | 0 |
| itm_vw | 17 | -2.61 | -0.24 | 4.25 | no | 0 |
| ec_noise_brk | 12 | -0.05 | -0.01 | 4.73 | no | 0 |
| noise_brk | 20 | -0.32 | -0.05 | 4.09 | no | 0 |
| conductor_y23 | 4 | -42.10 | -1.43 | 15.21 | no | 0 |

Champion `conductor` reached the KILL line. With decisions on it would be replaced by `edge_bracket_only` (best surviving record). Record-only: the champion and its scoreboard stay as they are.

## Controls (current champion minus control, daily return % since registration; the champion must beat these)

| control | days | champion ahead by %/day | t | t needed | verdict |
|---|---|---|---|---|---|
| futures_only | 43 | +5.04 | 1.14 | 2.20 | not distinguishable yet |
| random_entry | 43 | +11.22 | 2.40 | 2.20 | champion beats it |
| premium_momentum | 43 | +33.00 | 3.49 | 2.20 | champion beats it |

## Advisors (screen: would-have vetoes on the ungated champion; decision: the gated book)

| advisor | trades | vetoed | mean all % | mean kept % | gain/trade % | top-winners vetoed | LODO | status |
|---|---|---|---|---|---|---|---|---|
| iv_late | 321 | 1 | +1.02 | +1.02 | +0.00 | 0% | no | advisory |
| room | 321 | 30 | +1.02 | +0.78 | -0.24 | 10% | no | advisory |
| coherence | 321 | 226 | +1.02 | -0.19 | -1.21 | 77% | no | advisory |
| force | 321 | 16 | +1.02 | +1.18 | +0.16 | 5% | no | advisory |
| episode | 321 | 5 | +1.02 | +0.80 | -0.22 | 4% | no | advisory |
| book | 321 | 113 | +1.02 | +0.53 | -0.49 | 35% | no | advisory |
| premium | 321 | 66 | +1.02 | +1.39 | +0.37 | 15% | no | advisory |
| quiet | 321 | 0 | +1.02 | +1.02 | +0.00 | 0% | no | advisory |
| bank | 321 | 56 | +1.02 | +0.90 | -0.12 | 19% | no | advisory |
| event | 321 | 5 | +1.02 | +1.13 | +0.11 | 1% | no | advisory |
| gamma_leg | 321 | 3 | +1.02 | +1.05 | +0.03 | 1% | no | advisory |
| gex_room | 321 | 128 | +1.02 | +1.32 | +0.30 | 36% | no | advisory |
| regime | 321 | 200 | +1.02 | +2.25 | +1.23 | 59% | no | advisory |

## Trades by regime at entry

| book | regime | trades | mean return % | win rate |
|---|---|---|---|---|
| edge_bracket_only | BREAKOUT | 10 | -5.35 | 20% |
| edge_bracket_only | COMPRESSION | 33 | +6.54 | 61% |
| edge_bracket_only | DIRECTIONAL | 99 | -0.78 | 35% |
| edge_bracket_only | EXHAUSTION | 19 | +4.20 | 47% |
| edge_bracket_only | RANGE | 36 | -0.32 | 36% |
| edge_bracket_only | UNCERTAIN | 57 | +2.54 | 47% |
| edge_bracket_only | WARMING | 21 | +7.03 | 62% |
| RAW | BREAKOUT | 10 | -7.33 | 20% |
| RAW | COMPRESSION | 54 | -2.13 | 28% |
| RAW | DIRECTIONAL | 108 | +4.02 | 49% |
| RAW | EXHAUSTION | 5 | -3.46 | 20% |
| RAW | RANGE | 56 | +0.30 | 50% |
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
The learning loop does not change books during the Conductor's forward tests. It would have made these changes, none applied: champion edge_bracket_only.

Champion for the next session: **`conductor`** · gates: none · candidates: none

## Record integrity

- 1 recorded non-trading day(s) carry trades (special session, or sim/test data?): 2026-10-18

## Shadow accounts beside the live Conductor (from 2026-11-16; report only)

Each day's figure compounds that day's all-in trades. The total adds the days: capital is fresh every day. The last column is the same total with every trade priced at the ask going in and the bid coming out (where both quotes were recorded): read that one for a book that trades many times a day.

`conductor` is the pair account from 2026-12-24 and the account before it on earlier days: its total here (and every comparison with `conductor` above) mixes the two. The account that traded on 23 Dec goes on as `conductor_y23`. For the new account alone read the daily scorecard.

| account / book | days | trades | winners | sum of day % | 12-18 | 12-21 | 12-22 | 12-23 | 12-24 | 12-28 | 12-29 | 12-30 | at the ask and the bid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **conductor** (live) | 31 | 182 | 79 | +196.5 | +5.0 | -15.9 | -35.3 | +2.5 | +19.1 | +22.2 | +41.8 | +4.9 | +160.7 |
| conductor_v1 | 27 | 186 | 86 | +338.7 | +5.4 | -28.2 | -77.0 | . | -15.3 | . | +63.3 | +57.2 | +306.9 |
| conductor_candidate | 28 | 229 | 104 | +475.7 | -2.0 | -28.2 | -66.1 | . | -15.3 | . | +26.9 | +19.2 | +442.1 |
| conductor_m | 30 | 273 | 122 | +214.8 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | +145.9 |
| conductor_ts | 29 | 288 | 131 | +404.2 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | +332.1 |
| conductor_alt | 30 | 273 | 122 | +240.4 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | +169.9 |
| conductor_g1 | 28 | 220 | 94 | +192.6 | +27.0 | +34.9 | -65.3 | -4.4 | +6.6 | +7.6 | +84.0 | -2.7 | +136.5 |
| conductor_g2 | 28 | 206 | 87 | +108.1 | +11.5 | +50.4 | -10.7 | -4.4 | +4.8 | +7.6 | +51.5 | -12.9 | +70.9 |
| conductor_g3 | 29 | 219 | 96 | +37.7 | +37.6 | -23.3 | -58.4 | -27.8 | +2.8 | +4.9 | +59.0 | -7.2 | -19.8 |
| conductor_g4 | 25 | 188 | 84 | +259.1 | -4.7 | +48.0 | -65.3 | -8.4 | +8.8 | +26.6 | +84.0 | +6.5 | +214.5 |
| conductor_f7 | 30 | 292 | 131 | +497.0 | +27.5 | +50.4 | -51.7 | -27.8 | +15.0 | +26.6 | +98.9 | -0.7 | +432.6 |
| conductor_f8 | 30 | 286 | 128 | +256.4 | +27.1 | +121.3 | -65.3 | -13.2 | +15.0 | +26.6 | +84.0 | -0.7 | +185.6 |
| conductor_f1 | 30 | 355 | 150 | +308.1 | +27.5 | +54.6 | -65.3 | -27.8 | +15.0 | +22.5 | -21.4 | -0.7 | +223.1 |
| conductor_f2 | 30 | 273 | 122 | +214.8 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | +145.9 |
| conductor_f3 | 30 | 385 | 171 | +366.3 | +27.5 | +50.4 | -65.3 | -45.1 | +15.0 | +19.8 | +9.0 | +59.6 | +285.3 |
| conductor_f4 | 30 | 511 | 244 | +207.9 | +19.9 | +50.4 | -65.3 | -27.8 | +15.0 | +45.9 | +84.0 | -0.2 | +126.0 |
| conductor_f5 | 30 | 577 | 266 | +305.2 | +27.5 | +50.4 | -73.7 | -27.8 | +15.0 | +26.6 | +126.5 | -0.7 | +150.1 |
| conductor_f6 | 30 | 309 | 143 | +250.7 | +27.5 | +50.4 | -61.5 | -27.8 | +15.0 | +26.6 | +108.6 | -0.7 | +168.9 |
| conductor_rt | 31 | 278 | 132 | +169.3 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | +71.6 |
| conductor_fd | 31 | 295 | 132 | +306.4 | +52.4 | +50.4 | -65.3 | -13.7 | +15.0 | +66.2 | +84.0 | +11.0 | +236.8 |
| conductor_fo | 8 | 16 | 5 | -75.4 | . | . | . | . | . | +1.5 | . | -7.1 | -73.1 |
| conductor_d1 | 31 | 384 | 174 | -39.1 | +27.5 | -44.3 | -65.3 | -27.8 | +15.0 | -16.4 | +84.0 | -0.7 | -112.7 |
| conductor_sl | 31 | 189 | 81 | +70.1 | +27.5 | +50.4 | -54.4 | -27.8 | +10.5 | +26.6 | -25.0 | -0.8 | +36.6 |
| conductor_wp60 | 31 | 245 | 113 | +64.0 | +27.5 | +50.4 | -60.5 | -27.8 | +15.0 | +26.6 | +12.0 | -0.7 | -5.1 |
| conductor_xs | 31 | 274 | 122 | +199.8 | +27.5 | +50.4 | -65.3 | -27.8 | +15.0 | +26.6 | +84.0 | -0.7 | +131.3 |
| conductor_cy | 12 | 86 | 42 | -15.0 | +29.9 | +50.4 | -22.0 | -19.1 | +15.0 | +4.9 | -14.0 | +22.6 | -31.9 |
| conductor_p1 | 12 | 244 | 118 | -90.2 | +21.0 | +39.5 | -53.7 | -13.4 | +10.4 | -13.4 | -11.0 | +9.1 | -138.7 |
| conductor_fl | 12 | 91 | 42 | -81.7 | +27.5 | -16.0 | -20.0 | -19.1 | +15.0 | +4.9 | -14.0 | +10.7 | -100.8 |
| conductor_c9s | 12 | 87 | 43 | -46.2 | +29.9 | +50.4 | -35.5 | -19.1 | +15.0 | +4.9 | -14.0 | +1.1 | -62.6 |
| conductor_cxe | 10 | 67 | 33 | +21.9 | +29.9 | +50.4 | -20.0 | -19.1 | +15.0 | +4.9 | -14.0 | +1.1 | +8.1 |
| conductor_four | 10 | 66 | 31 | +12.1 | +27.5 | +50.4 | -20.0 | -19.1 | +15.0 | +4.9 | -14.0 | -0.7 | -3.2 |
| conductor_alpha | 10 | 54 | 23 | -88.1 | +15.6 | +50.4 | -19.3 | -19.1 | +22.1 | -17.2 | -74.2 | +0.0 | -98.3 |
| conductor_s17 | 8 | 39 | 18 | -110.6 | +5.0 | -15.9 | -35.3 | +2.5 | +19.1 | -17.2 | -70.7 | +2.0 | -114.3 |
| conductor_y23 | 4 | 18 | 8 | -56.2 | . | . | . | . | +19.1 | -17.2 | -60.0 | +2.0 | -57.2 |
| conductor_pf | 4 | 15 | 9 | +1.1 | . | . | . | . | +0.7 | -16.6 | +26.2 | -9.1 | -4.0 |
| conductor_p4 | 4 | 21 | 13 | +24.1 | . | . | . | . | +15.0 | +26.6 | -16.7 | -0.7 | +13.5 |
| conductor_pp | 4 | 15 | 9 | +108.4 | . | . | . | . | +28.0 | +17.0 | +49.9 | +13.5 | +100.4 |
| conductor_pl | 3 | 11 | 7 | +69.0 | . | . | . | . | . | +22.2 | +41.8 | +4.9 | +56.8 |
| fade20 | 5 | 6 | 3 | -17.3 | . | . | . | . | . | -1.9 | . | +3.4 | -14.7 |
| fade60 | 8 | 11 | 2 | -69.1 | . | . | . | . | . | +3.5 | . | -10.1 | -69.0 |
| orbfade | 24 | 24 | 14 | +84.8 | +14.9 | +3.2 | . | +9.8 | -14.7 | +15.5 | . | +6.4 | +81.7 |
| fade60x | 3 | 3 | 2 | +41.7 | . | . | +3.2 | . | . | . | . | . | +39.7 |
| fade3x | 7 | 12 | 4 | -24.8 | . | . | -5.4 | . | . | . | -16.3 | . | -32.8 |
| thr_sis | 7 | 119 | 60 | -251.5 | . | -46.3 | . | . | . | -23.0 | . | . | -257.8 |
| thr_hw | 7 | 115 | 62 | -120.5 | . | -28.1 | . | . | . | -58.4 | . | . | -138.1 |
| st15_c20_9y | 28 | 172 | 78 | +332.8 | -2.0 | -28.2 | -66.1 | . | -15.3 | . | +63.3 | -9.7 | +304.2 |
| tp_c20_9y | 28 | 169 | 78 | +428.4 | +5.4 | -28.2 | -65.2 | . | -15.3 | . | +59.0 | +57.2 | +397.9 |
| pgb_c20_9y | 28 | 167 | 77 | +444.6 | +5.4 | -28.2 | -66.1 | . | -15.3 | . | +63.3 | +57.2 | +417.5 |
| pm_c20_9y | 28 | 140 | 65 | +394.9 | +5.4 | -28.2 | -61.9 | . | -15.3 | . | +68.2 | +57.2 | +379.9 |
| lw_c20_9y | 28 | 167 | 77 | +438.8 | +5.4 | -28.2 | -66.1 | . | -15.3 | . | +63.3 | +57.2 | +412.1 |
| ts_c20_9y | 27 | 173 | 79 | +326.0 | -2.0 | -28.2 | -65.2 | . | -15.3 | . | +59.0 | -9.7 | +292.7 |
| c20_9y | 28 | 167 | 77 | +438.8 | +5.4 | -28.2 | -66.1 | . | -15.3 | . | +63.3 | +57.2 | +412.1 |
| lvl_trail_re | 30 | 201 | 80 | -34.2 | -6.8 | +0.1 | +33.6 | -12.8 | -1.8 | +1.0 | -17.6 | -14.4 | -53.6 |
| sq_expand | 28 | 67 | 31 | +198.1 | -11.7 | +17.9 | +19.5 | -9.8 | -11.4 | -15.2 | +29.2 | +13.3 | +182.8 |
| rev_fbreak | 19 | 29 | 11 | +19.8 | +14.3 | +47.1 | . | +20.2 | . | -25.9 | . | . | +13.4 |
| noise_brk | 13 | 30 | 17 | -22.3 | +1.5 | +50.4 | . | -30.0 | +14.1 | -17.2 | . | -4.7 | -28.7 |
| itm_vw | 4 | 27 | 14 | -14.9 | . | . | +90.0 | . | . | . | -34.7 | . | -14.5 |
| ec_noise_brk | 9 | 22 | 9 | -64.2 | +1.5 | +16.1 | . | -26.8 | +14.1 | -5.0 | . | -4.7 | -70.4 |
| mem_brk | 1 | 1 | 0 | -12.1 | . | . | . | . | . | -12.1 | . | . | -12.3 |

## `conductor` net of the spread (report only)

Fills are at the last traded price (owner's rule). The right-hand column prices the same trades at the ask going in and the bid coming out.

| day | trades | with both quotes | day % at the last price | day % at the ask and the bid |
|---|---|---|---|---|
| 2026-12-18 | 5 | 5 | +5.0 | +2.9 |
| 2026-12-21 | 3 | 3 | -15.9 | -14.8 |
| 2026-12-22 | 6 | 6 | -35.3 | -38.7 |
| 2026-12-23 | 4 | 4 | +2.5 | +5.3 |
| 2026-12-24 | 4 | 4 | +19.1 | +20.5 |
| 2026-12-28 | 4 | 4 | +22.2 | +14.7 |
| 2026-12-29 | 2 | 2 | +41.8 | +38.2 |
| 2026-12-30 | 5 | 5 | +4.9 | +3.9 |

## Where `conductor`'s day went on 2026-12-30 (report only)

| State, 09:15 to 15:30 | Minutes | Share |
|---|---|---|
| Holding a trade | 119 | 32 % |
| Waiting for a fill | 0 | 0 % |
| Flat: data blackout | 2 | 1 % |
| Flat: no eligible trigger | 254 | 68 % |

| What happened to the pool's triggers | Count |
|---|---|
| Moments a pool book fired (sibling books on one second count once) | 5 |
| Taken by the account | 5 |
| ... filled | 5 |
| ... released without a fill | 0 |
| Not taken: the account was occupied | 0 |
| Not taken: refused by a rule, the bench or the delta line | 0 |
| Filler trades handed over to the main family (take-over) | 0 |
| ... sold, and the main family's entry then did not open (account left flat) | 0 |
| Filler entries dropped for the main family before they filled | 0 |
| ... dropped, and the main family's entry then did not open (account left flat) | 0 |
| Not taken: one lot was unaffordable | 0 |
| Trades closed | 5, 3 in profit |

| Pool book | Times it fired | Times the account chose it | Trades it gave the account |
|---|---|---|---|
| apex_edge | 4 | 4 | 4 |
| spot_orb45 | 1 | 1 | 1 |

A market move that fired no pool book is not counted here.

## The bench: may each filler trade, by its own record (docs/65)

A filler is a book that trades only while the main family is silent. The record is the filler's own trades inside the scenario of its rule. Live filler(s): lvl_trail_re; the others run in shadow accounts (conductor_f1 to f6).

| Filler | Kind of day | Verdict from its own earlier trades |
|---|---|---|
| lvl_trail_re | normal | **benched**: last 8 normal sessions, 14 trades, mean -2.7 %, -62 % without its best: BENCHED on normal days until its record recovers |
| lvl_trail_re | expiry | **benched**: last 4 expiry sessions, 47 trades, mean +0.4 %, -15 % without its best: BENCHED on expiry days until its record recovers |
| n02_ctl_mr | normal | in: last 8 normal sessions, 119 trades, mean +0.2 %, +13 % without its best |
| n02_ctl_mr | expiry | **benched**: last 4 expiry sessions, 61 trades, mean +0.1 %, -18 % without its best: BENCHED on expiry days until its record recovers |
| n02_relax | normal | **benched**: last 8 normal sessions, 38 trades, mean -0.4 %, -22 % without its best: BENCHED on normal days until its record recovers |
| n02_relax | expiry | in: last 4 expiry sessions, 15 trades, mean +3.3 %, +36 % without its best |
| orbfade | normal | in: last 8 normal sessions, 8 trades, mean +4.0 %, +17 % without its best |
| orbfade | expiry | in: 0 trade(s) on its last 0 expiry session(s): too few to bench |
| p02_top1 | normal | **benched**: last 8 normal sessions, 68 trades, mean -0.5 %, -39 % without its best: BENCHED on normal days until its record recovers |
| p02_top1 | expiry | in: last 4 expiry sessions, 258 trades, mean +0.2 %, +11 % without its best |
| rev_fbreak | normal | in: last 8 normal sessions, 15 trades, mean +1.9 %, +6 % without its best |
| rev_fbreak | expiry | in: 0 trade(s) on its last 0 expiry session(s): too few to bench |
| spot_dc12_t12 | normal | in: last 8 normal sessions, 94 trades, mean +1.2 %, +87 % without its best |
| spot_dc12_t12 | expiry | **benched**: last 4 expiry sessions, 33 trades, mean +0.4 %, -24 % without its best: BENCHED on expiry days until its record recovers |
| sq_expand | normal | **benched**: last 8 normal sessions, 13 trades, mean -2.9 %, -70 % without its best: BENCHED on normal days until its record recovers |
| sq_expand | expiry | in: last 4 expiry sessions, 12 trades, mean +7.6 %, +55 % without its best |
| t28_fill | normal | in: last 8 normal sessions, 75 trades, mean +1.7 %, +101 % without its best |
| t28_fill | expiry | in: last 4 expiry sessions, 47 trades, mean +0.9 %, +8 % without its best |

## Candidate activation: rejected

The six-session test failed (docs/65 section 6; docs/66). The proposed pool was not activated. The live account retains the previous pool; conductor_candidate records the rejected proposal in shadow. The ten-session live-promotion brake has not started.

## Edge features at entry (D-136: evidence only, nothing here gates a trade)

55338 trades over 47 day(s), all books. Signed features: positive = with the trade.

| feature | n | winners median | losers median | Spearman vs return |
|---|---|---|---|---|
| basis_dev | 54487 | 0.3 | 0.65 | -0.017 |
| iv_atm | 55338 | 16.5 | 16.4 | -0.0524 |
| iv_chg5 | 55168 | -0.04 | -0.03 | -0.0185 |
| rv15 | 54394 | 9.71 | 9.68 | -0.00706 |
| iv_rv | 54394 | 1.68 | 1.73 | -0.0541 |
| fut_imb5 | 55338 | -0.048 | -0.08 | 0.0225 |
| fut_tot_imb | 55338 | 0.034 | 0.018 | 0.0341 |
| wall_up | 47166 | 118 | 120 | -0.0195 |
| wall_dn | 41788 | 102 | 116 | -0.00992 |
| pcr | 54487 | 0.909 | 0.909 | 0.0159 |
| imp_rng | 53581 | 82.8 | 85.2 | -0.0311 |
| imp_d | 53581 | 1 | -1 | 0.0319 |
| imp_f | 53581 | 0.24 | 0.239 | 0.0204 |
| fut_ofi60 | 55337 | 2.39 | 2.42 | -0.0159 |
| syn_dev | 54487 | 0.39 | 0.43 | -0.0326 |
| fut_micro | 55337 | 0 | 0 | 0.00581 |
| v_min30 | 53017 | 60.8 | 61.5 | -0.0243 |
| imp_with | 53581 | 1 | 1 | -0.0242 |
| wall_room | 44188 | 127 | 116 | 0.0158 |

A feature earns a pre-registered gate only when its sign holds on every recorded day and on new days, including an up day (council 8 bar).
