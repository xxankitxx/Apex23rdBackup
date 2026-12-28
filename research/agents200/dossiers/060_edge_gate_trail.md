# Agent 060 Evidence Dossier — `edge_gate_trail`

- **Cluster**: `01_live_pair_and_edge`
- **Family**: Gamma and gain trail
- **Code pointer**: `apex/engine/paper.py buyer_edge_gate and _hard_stop_gain_trail`
- **Exact mechanic (Doc 209/choices)**: The buyer edge gate is paired with a smoothed premium gain trail.
- **Prior candidate hypothesis (treat as unverified)**: After the gain trail arms, use a decline in the same gamma-to-theta ratio plus a lower bid high to tighten only the discretionary floor. | Risk: Cooling variance often precedes another breakout. | Check: Reject if the extra floor cuts more paid runners than it saves net giveback.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `44 of 79`, losing days `15 of 24`, avg `+0.36`, ex-best2 `-0.28`, cause: 99 of 102 buys are edge_gate_only's; the stop and trail change little, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +151,923.37 | +187,388.50 | +35,465.13 | +3,376.07 | -1,331.33 | 17/25/3 | -12,531.66 | -121,076.13 | 127 (58/69/0, 54.3%) | 0 | 0/0 | 2026-10-23 (+90,789.50) / 2026-10-28 (-22,336.52) |
| Early 22d (≤20 Nov) | 22 | +206,236.59 | +224,432.00 | +18,195.41 | +9,374.39 | +4,988.95 | 13/9/0 | +67,265.66 | -52,680.70 | 63 (36/27/0, 42.9%) | 0 | 0/0 | 2026-10-23 (+90,789.50) / 2026-10-28 (-22,336.52) |
| Later 23d (≥23 Nov) | 23 | -54,313.22 | -37,043.50 | +17,269.72 | -2,361.44 | -6,902.62 | 4/16/3 | -150,465.14 | -121,076.13 | 64 (22/42/0, 65.6%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-04 (-22,094.46) |
| 21–24 Dec | 4 | -33,876.54 | -29,942.25 | +3,934.29 | -8,469.14 | -8,256.11 | 0/3/1 | -31,491.83 | -33,876.54 | 14 (4/10/0, 71.4%) | 0 | 0/0 | 2026-12-21 (+0.00) / 2026-12-22 (-17,364.32) |
| Strict whole | 32 | +62,157.91 | +86,294.00 | +24,136.09 | +1,942.43 | -3,175.68 | 11/18/3 | -59,689.05 | -114,500.00 | 88 (38/50/0, 56.8%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-04 (-22,094.46) |
- Defective 19 Oct (excluded above): `+35,112.26`, closes `3`
- Stale exits: `0`, gap trades: `24`; fill-basis counts: `{'source/source': 127}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+187,388.50` → after-fee `+151,923.37` (fees `+35,465.13`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+3,376.07` vs `conductor` `-1,492.28`, vs `futures_only` `+284.90`, vs `random_entry` `+7,243.14`
- Daily Pearson corr: vs `conductor` `0.580`, vs `futures_only` `-0.128`, vs `random_entry` `-0.046`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `edge_gate_only` (94.5%, 120/127 vs 120), `apex_edge` (87.3%, 117/127 vs 124), `conductor_pl` (69.9%, 116/127 vs 155), `conductor_pf` (63.5%, 115/127 vs 169), `conductor` (63.3%, 114/127 vs 167), `conductor_pp` (56.5%, 100/127 vs 150)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 18 | 16.7% | -61,728.82 | -3,429.38 | +4,844.07 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 13 | 0.0% | -127,589.16 | -9,814.55 | +3,357.91 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 5 | 0.0% | -47,125.48 | -9,425.10 | +1,238.73 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 4 | 0.0% | -41,563.77 | -10,390.94 | +1,085.02 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 4 | 0.0% | -37,317.20 | -9,329.30 | +972.45 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 4 | 0.0% | -38,048.01 | -9,512.00 | +955.76 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 3 | 0.0% | -28,287.76 | -9,429.25 | +744.01 |
| `TIME (15:00 book flatten)` | 2 | 50.0% | +2,269.96 | +1,134.98 | +690.79 |
| `STOP (premium -11.2 %, hard stop -10 %)` | 2 | 0.0% | -20,308.48 | -10,154.24 | +522.48 |
| `BOOK at PDC 22873.5 (best 22874.8 could not break it) (locked +18 % at 11:19:20)` | 1 | 100.0% | +28,402.93 | +28,402.93 | +307.57 |
| `BOOK at DAY LOW 22703.3 (best 22705.6 could not break it)` | 1 | 100.0% | +14,659.08 | +14,659.08 | +342.92 |
| `LOCK (213.15 fell 10.1 % from best 237.15; armed +18 % at 13:48:11)` | 1 | 100.0% | +9,475.64 | +9,475.64 | +371.86 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 29 | 53 | 22/31 | -6,783.95 | -40,051.21 | 6 | +11,972.17 |
| `COMPRESSION` | 20 | 25 | 14/11 | +13,537.66 | +1,331.78 | 2 | +18,695.64 |
| `UNCERTAIN` | 13 | 20 | 9/11 | +135,457.74 | +33,232.80 | 3 | +44,457.65 |
| `WARMING` | 11 | 13 | 7/6 | +28,328.15 | +1,404.22 | 0 | -10,161.39 |
| `RANGE` | 11 | 12 | 5/7 | -24,434.89 | -34,120.04 | 0 | -11,354.31 |
| `EXHAUSTION` | 3 | 3 | 1/2 | -13,373.94 | -16,667.85 | 0 | -2,599.64 |
| `BREAKOUT` | 1 | 1 | 0/1 | -7,935.95 | +0.00 | 0 | -7,935.95 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 55t, 51%W, +104,045.64, `PE`: 72t, 39%W, +47,877.73
- **Month**: `2026-10`: 33t, 48%W, +100,956.23 (fees +9,849.27), `2026-11`: 45t, 56%W, +158,375.80 (fees +12,388.95), `2026-12`: 49t, 31%W, -107,408.66 (fees +13,226.91)
- **Entry IST**: `09:15-09:44`: 41t, 44%W, +92,008.76, `09:45-10:29`: 25t, 40%W, -15,221.48, `10:30-11:59`: 25t, 32%W, -36,102.72, `12:00-13:59`: 25t, 64%W, +122,332.02, `14:00-14:59`: 11t, 36%W, -11,093.21
- **Hold sec**: `<30s`: 6t, 0%W, -31,608.34, `30-119s`: 17t, 6%W, -94,052.03, `120-599s`: 41t, 41%W, -33,790.07, `600-1799s`: 43t, 67%W, +277,026.38, `>=1800s`: 20t, 45%W, +34,347.43

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+40,986.16`; 2026-11-25 `25750CE` 3413.0s `TARGET (25892.8) (locked +18 % at 10:39:03)` `+40,112.03`; 2026-11-25 `26000PE` 1142.8s `BOOK at 25800 25800.0 (best 25803.0 could not break it) (locked +18 % at 12:31:01)` `+33,553.50`; 2026-10-21 `23050PE` 2986.9s `BOOK at PDC 22873.5 (best 22874.8 could not break it) (locked +18 % at 11:19:20)` `+28,402.93`
**Losers**: 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %, hard stop -10 %)` `-18,107.48`; 2026-10-23 `22450CE` 1715.6s `STOP (premium -11.1 %, hard stop -10 %)` `-16,824.40`; 2026-12-03 `25700PE` 137.6s `STOP (premium -10.7 %, hard stop -10 %)` `-12,969.68`; 2026-12-24 `25400PE` 237.2s `STOP (premium -10.3 %, hard stop -10 %)` `-12,671.52`; 2026-11-27 `25900PE` 2128.0s `STOP (premium -13.2 %, hard stop -10 %)` `-11,767.22`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +124,794.82 | +139,340.92 | +14,546.10 | 4 | 0 | 0/0 | +14,190.10 | +6,532.92 | +8,013.18 | 0/0 | +3,965.62 |
| `failed_followthrough` | early | 22 | +186,996.73 | +198,950.08 | +11,953.35 | 2 | 1 | 0/0 | +11,786.63 | +1,417.52 | +10,535.83 | 0/0 | +1,372.87 |
| `failed_followthrough` | later | 23 | -62,201.91 | -59,609.16 | +2,592.75 | 2 | -1 | 0/0 | +2,403.47 | +5,115.40 | -2,522.65 | 0/0 | -3,883.14 |
| `failed_followthrough` | strict | 32 | +43,074.17 | +43,992.59 | +918.42 | 3 | 0 | 0/0 | +869.14 | -1,994.93 | +2,913.35 | 0/0 | -9,662.06 |
| `failed_thrust` | all | 45 | +124,794.82 | +67,643.16 | -57,151.66 | -16 | -2 | 3/0 | -42,251.92 | -45,294.95 | -11,856.71 | 16/13 | -79,432.48 |
| `failed_thrust` | early | 22 | +186,996.73 | +116,135.73 | -70,861.00 | -8 | 0 | 2/0 | -61,590.82 | -57,687.34 | -13,173.66 | 8/9 | -89,056.53 |
| `failed_thrust` | later | 23 | -62,201.91 | -48,492.57 | +13,709.34 | -8 | -2 | 1/0 | +19,338.90 | +12,392.39 | +1,316.95 | 8/4 | -8,571.48 |
| `failed_thrust` | strict | 32 | +43,074.17 | -16,991.71 | -60,065.88 | -9 | 0 | 2/0 | -50,576.92 | -56,894.30 | -3,171.58 | 9/10 | -77,565.82 |
| `premium_refusal` | all | 45 | +124,794.82 | +124,794.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | +186,996.73 | +186,996.73 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -62,201.91 | -62,201.91 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +43,074.17 | +43,074.17 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +124,794.82 | +124,794.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +186,996.73 | +186,996.73 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -62,201.91 | -62,201.91 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +43,074.17 | +43,074.17 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +124,794.82 | +109,106.33 | -15,688.49 | -25 | -5 | 6/0 | +5,945.23 | -10,605.91 | -5,082.58 | 25/21 | -35,999.92 |
| `trend_conflict` | early | 22 | +186,996.73 | +152,960.09 | -34,036.64 | -10 | 0 | 3/0 | -23,333.48 | -29,352.55 | -4,684.09 | 10/12 | -46,019.07 |
| `trend_conflict` | later | 23 | -62,201.91 | -43,853.76 | +18,348.15 | -15 | -5 | 3/0 | +29,278.71 | +18,746.64 | -398.49 | 15/9 | -1,963.28 |
| `trend_conflict` | strict | 32 | +43,074.17 | +11,277.22 | -31,796.95 | -17 | -5 | 4/0 | -17,245.69 | -29,362.03 | -2,434.92 | 17/14 | -52,108.38 |
| `unconfirmed_recovery` | all | 45 | +124,794.82 | +23,155.95 | -101,638.87 | -32 | -7 | 6/0 | -71,072.66 | -81,896.26 | -19,742.61 | 32/31 | -128,946.11 |
| `unconfirmed_recovery` | early | 22 | +186,996.73 | +135,989.98 | -51,006.75 | -18 | -4 | 2/0 | -32,303.58 | -42,166.13 | -8,840.62 | 18/20 | -78,313.99 |
| `unconfirmed_recovery` | later | 23 | -62,201.91 | -112,834.03 | -50,632.12 | -14 | -3 | 4/0 | -38,769.08 | -39,730.13 | -10,901.99 | 14/11 | -65,963.51 |
| `unconfirmed_recovery` | strict | 32 | +43,074.17 | -10,013.34 | -53,087.51 | -21 | -4 | 3/0 | -34,659.91 | -38,044.15 | -15,043.36 | 21/18 | -72,415.63 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `46` across `14` active days
- Trades with positive `peak_pts > 0` that ended negative: **`30`** (of which `≥+5%`: **`16`**, `≥+10%`: **`4`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`3`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 2 | -15,970.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 3 | +14,872.00 | +14,872.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -5,716.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 7 | +17,904.25 | +19,610.50 | pnl_rs(gross) |
| 2026-12-23 | 4 | -12,704.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -1,332.50 | +20,520.50 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
