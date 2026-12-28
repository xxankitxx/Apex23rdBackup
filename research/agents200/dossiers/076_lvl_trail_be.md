# Agent 076 Evidence Dossier — `lvl_trail_be`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Breakeven floor
- **Code pointer**: `apex/engine/paper.py _hard_stop_gain_trail`
- **Exact mechanic (Doc 209/choices)**: The level trail adds an 8% arm and 2% floor.
- **Prior candidate hypothesis (treat as unverified)**: Arm from a realizable full-size bid gain and compute the protected 2% after modeled fees. | Risk: The executable peak may never reach the arm. | Check: Reject if the share of armed trades sold at a net loss fails to fall.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `122 of 197`, losing days `21 of 29`, avg `+0.03`, ex-best2 `-0.43`, cause: Copy of lvl_trail with the +8/+2 floor, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +65,393.89 | +158,252.25 | +92,858.36 | +1,453.20 | -5,656.17 | 18/26/1 | -99,061.14 | -183,835.93 | 330 (142/187/1, 56.7%) | 0 | 0/0 | 2026-10-23 (+90,789.50) / 2026-12-08 (-45,172.83) |
| Early 22d (≤20 Nov) | 22 | +196,898.33 | +242,570.25 | +45,671.92 | +8,949.92 | +3,988.97 | 13/9/0 | +49,672.40 | -57,360.93 | 157 (77/79/1, 50.3%) | 0 | 0/0 | 2026-10-23 (+90,789.50) / 2026-11-03 (-38,947.74) |
| Later 23d (≥23 Nov) | 23 | -131,504.44 | -84,318.00 | +47,186.44 | -5,717.58 | -12,318.68 | 5/17/1 | -243,170.27 | -183,835.93 | 173 (65/108/0, 62.4%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-45,172.83) |
| 21–24 Dec | 4 | -46,931.76 | -38,047.75 | +8,884.01 | -11,732.94 | -13,768.61 | 0/4/0 | -33,125.96 | -46,931.76 | 31 (11/20/0, 64.5%) | 0 | 0/0 | 2026-12-21 (-396.09) / 2026-12-24 (-18,998.45) |
| Strict whole | 32 | -123,672.92 | -60,502.00 | +63,170.92 | -3,864.78 | -8,280.74 | 10/21/1 | -235,338.75 | -170,245.97 | 231 (93/138/0, 59.7%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-45,172.83) |
- Defective 19 Oct (excluded above): `+104,220.02`, closes `14`
- Stale exits: `0`, gap trades: `37`; fill-basis counts: `{'source/source': 330}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+158,252.25` → after-fee `+65,393.89` (fees `+92,858.36`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+1,453.20` vs `conductor` `-3,415.16`, vs `futures_only` `-1,637.98`, vs `random_entry` `+5,320.27`
- Daily Pearson corr: vs `conductor` `0.491`, vs `futures_only` `-0.197`, vs `random_entry` `0.110`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `lvl_trail` (99.1%, 327/330 vs 327), `spot_dual_lvl` (93.4%, 309/330 vs 310), `spot_dual_rg` (90.1%, 299/330 vs 301), `spot_dual` (86.4%, 299/330 vs 315), `lvl_trail_rx_c10` (80.6%, 279/330 vs 295), `t28_st20` (80.3%, 277/330 vs 292)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 95 | 21.1% | -363,325.61 | -3,824.48 | +26,339.61 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 16 | 0.0% | -169,070.90 | -10,566.93 | +4,354.40 |
| `BREAKEVEN (was +8.0 %, now +1.9 %, 30-s average)` | 13 | 61.5% | +5,587.20 | +429.78 | +3,678.55 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 8 | 0.0% | -82,228.78 | -10,278.60 | +2,295.03 |
| `BREAKEVEN (was +8.0 %, now +2.0 %, 30-s average)` | 7 | 85.7% | +5,950.37 | +850.05 | +1,875.63 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 7 | 0.0% | -68,721.90 | -9,817.41 | +1,778.40 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 7 | 0.0% | -58,851.81 | -8,407.40 | +1,603.06 |
| `STOP` | 7 | 0.0% | -53,685.10 | -7,669.30 | +1,724.10 |
| `TIME (15:00 book flatten)` | 6 | 50.0% | +4,964.44 | +827.41 | +1,577.81 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 6 | 0.0% | -60,188.23 | -10,031.37 | +1,561.48 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 4 | 0.0% | -36,763.10 | -9,190.78 | +922.10 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 4 | 0.0% | -41,353.15 | -10,338.29 | +1,056.40 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 119 | 47/72 | +15,250.28 | -38,477.64 | 11 | +6,094.32 |
| `COMPRESSION` | 29 | 60 | 27/33 | +56,302.34 | +6,119.02 | 4 | +10,379.29 |
| `UNCERTAIN` | 23 | 60 | 29/31 | +212,847.74 | +110,622.80 | 7 | +91,786.64 |
| `RANGE` | 19 | 47 | 13/34 | -162,057.86 | -192,905.27 | 1 | -120,171.32 |
| `WARMING` | 17 | 22 | 9/13 | -48,090.42 | -75,014.35 | 0 | -86,454.76 |
| `EXHAUSTION` | 7 | 14 | 3/11 | -55,411.79 | -59,071.19 | 0 | -23,696.84 |
| `BREAKOUT` | 5 | 8 | 2/6 | -33,497.07 | -45,255.97 | 0 | -33,925.15 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 148t, 43%W, +133,798.89, `PE`: 182t, 39%W, -68,405.00
- **Month**: `2026-10`: 61t, 44%W, +78,332.71 (fees +17,818.54), `2026-11`: 131t, 47%W, +159,269.79 (fees +36,692.21), `2026-12`: 138t, 33%W, -172,208.61 (fees +38,347.61)
- **Entry IST**: `09:15-09:44`: 42t, 48%W, +88,126.78, `09:45-10:29`: 50t, 32%W, -62,322.88, `10:30-11:59`: 90t, 43%W, +15,594.11, `12:00-13:59`: 106t, 42%W, +96,326.05, `14:00-14:59`: 42t, 36%W, -72,330.17
- **Hold sec**: `<30s`: 17t, 6%W, -93,768.45, `30-119s`: 94t, 15%W, -510,521.94, `120-599s`: 137t, 49%W, +278,229.15, `600-1799s`: 66t, 67%W, +352,652.27, `>=1800s`: 16t, 56%W, +38,802.86

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-11-17 `25500PE` 389.3s `BOOK at 25400 25400.0 (best 25399.2 could not break it) (locked +18 % at 13:03:58)` `+49,400.91`; 2026-12-15 `25900CE` 347.8s `LOCK (104.70 fell 10.9 % from best 117.50; armed +18 % at 13:13:39)` `+48,388.59`; 2026-11-09 `24900CE` 335.0s `TRAIL (locked +18 % at 14:12:51)` `+45,279.11`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+40,986.16`
**Losers**: 2026-12-15 `26000PE` 86.1s `STOP (premium -10.8 %, hard stop -10 %)` `-23,799.93`; 2026-12-15 `25900CE` 56.0s `STOP (premium -11.2 %, hard stop -10 %)` `-21,690.31`; 2026-11-17 `25450PE` 101.6s `TRAIL` `-21,655.11`; 2026-11-09 `25100PE` 89.2s `STOP (premium -11.4 %, hard stop -10 %)` `-20,826.35`; 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %, hard stop -10 %)` `-18,107.48`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -14,656.78 | -26,062.20 | -11,405.42 | 7 | 1 | 1/0 | -10,774.84 | -18,680.81 | +7,275.39 | 0/0 | -20,625.27 |
| `failed_followthrough` | early | 22 | +125,701.51 | +121,977.13 | -3,724.38 | 3 | 1 | 0/0 | -4,113.40 | -11,771.61 | +8,047.23 | 0/0 | -12,944.23 |
| `failed_followthrough` | later | 23 | -140,358.29 | -148,039.33 | -7,681.04 | 4 | 0 | 1/0 | -6,661.44 | -6,909.20 | -771.84 | 0/0 | -14,810.47 |
| `failed_followthrough` | strict | 32 | -155,987.82 | -173,199.42 | -17,211.60 | 5 | 0 | 1/0 | -16,073.05 | -17,477.39 | +265.79 | 0/0 | -24,341.03 |
| `failed_thrust` | all | 45 | -14,656.78 | -32,810.99 | -18,154.21 | -37 | -1 | 5/0 | +16,482.03 | -13,949.15 | -4,205.06 | 37/29 | -88,582.91 |
| `failed_thrust` | early | 22 | +125,701.51 | +31,759.19 | -93,942.32 | -15 | 0 | 3/0 | -73,475.48 | -81,552.02 | -12,390.30 | 15/18 | -109,853.62 |
| `failed_thrust` | later | 23 | -140,358.29 | -64,570.18 | +75,788.11 | -22 | -1 | 2/0 | +89,957.51 | +67,602.87 | +8,185.24 | 22/11 | +5,359.41 |
| `failed_thrust` | strict | 32 | -155,987.82 | -119,962.25 | +36,025.57 | -27 | -1 | 3/0 | +57,204.07 | +22,131.91 | +13,893.66 | 27/20 | -34,403.13 |
| `premium_refusal` | all | 45 | -14,656.78 | -6,377.54 | +8,279.24 | -1 | 0 | 0/0 | +8,325.84 | +10,579.65 | -2,300.41 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | +125,701.51 | +133,980.75 | +8,279.24 | -1 | 0 | 0/0 | +8,325.84 | +10,579.65 | -2,300.41 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -140,358.29 | -140,358.29 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -155,987.82 | -155,987.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -14,656.78 | -14,656.78 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +125,701.51 | +125,701.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -140,358.29 | -140,358.29 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -155,987.82 | -155,987.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -14,656.78 | +9,793.33 | +24,450.11 | -38 | -3 | 6/0 | +55,698.06 | +24,271.71 | +178.40 | 38/28 | -11,623.64 |
| `trend_conflict` | early | 22 | +125,701.51 | +157,734.42 | +32,032.91 | -18 | 0 | 3/0 | +48,123.78 | +27,974.65 | +4,058.26 | 18/16 | -4,040.84 |
| `trend_conflict` | later | 23 | -140,358.29 | -147,941.09 | -7,582.80 | -20 | -3 | 3/0 | +7,574.28 | -3,702.94 | -3,879.86 | 20/12 | -25,123.90 |
| `trend_conflict` | strict | 32 | -155,987.82 | -163,693.11 | -7,705.29 | -24 | -4 | 3/0 | +11,437.50 | -2,297.88 | -5,407.41 | 24/18 | -25,246.39 |
| `unconfirmed_recovery` | all | 45 | -14,656.78 | -85,438.16 | -70,781.38 | -61 | -8 | 7/0 | -25,940.23 | -41,232.64 | -29,548.74 | 61/43 | -92,148.77 |
| `unconfirmed_recovery` | early | 22 | +125,701.51 | +66,198.76 | -59,502.75 | -31 | -5 | 4/0 | -31,966.26 | -48,930.28 | -10,572.47 | 31/28 | -80,870.14 |
| `unconfirmed_recovery` | later | 23 | -140,358.29 | -151,636.92 | -11,278.63 | -30 | -3 | 3/0 | +6,026.03 | +7,697.64 | -18,976.27 | 30/15 | -27,892.68 |
| `unconfirmed_recovery` | strict | 32 | -155,987.82 | -135,327.25 | +20,660.57 | -43 | -8 | 3/0 | +47,265.73 | +39,374.33 | -18,713.76 | 43/24 | -706.82 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `131` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`81`** (of which `≥+5%`: **`37`**, `≥+10%`: **`7`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -16,240.25 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +19,158.75 | +19,158.75 | pnl_rs(gross) |
| 2026-12-18 | 3 | -5,716.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 22 | +31,430.75 | +50,524.50 | pnl_rs(gross) |
| 2026-12-23 | 4 | -12,704.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -17,777.50 | +286.00 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
