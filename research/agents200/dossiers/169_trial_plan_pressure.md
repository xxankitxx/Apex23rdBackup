# Agent 169 Evidence Dossier — `trial_plan_pressure`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Plan and pressure
- **Code pointer**: `apex/engine/summit_policy.py ManagedSummit._own_exit and plan_for`
- **Exact mechanic (Doc 209/choices)**: Genuine pullbacks use a plan selected by expiry. An opposing turn requires a bid below the entry ask and at least two adverse peer votes to arm pressure. The sale needs visible size on a later quote. Policy tag summit.
- **Prior candidate hypothesis (treat as unverified)**: For the pressure loss check replace the top bid versus entry ask comparison with the full liquidatable net against funded cost. Keep peer voting and sale delay fixed. | Risk: More trades may look marginally negative once fees are included. | Check: Reject if revised pressure sales convert more winners to losers or reduce total net.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `10 of 17`, losing days `2 of 4`, avg `-1.56`, ex-best2 `-4.49`, cause: Leader: 6 trades, 5 lost, -56 %, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +1,270,481.19 | +1,356,511.00 | +86,029.81 | +28,232.92 | +8,501.32 | 28/16/1 | +776,931.11 | -90,527.27 | 244 (149/95/0, 38.9%) | 25 | 91/206 | 2026-11-17 (+317,158.88) / 2026-12-22 (-38,990.87) |
| Early 22d (≤20 Nov) | 22 | +976,008.64 | +1,023,945.00 | +47,936.36 | +44,364.03 | +16,093.23 | 16/6/0 | +482,458.56 | -49,143.17 | 130 (88/42/0, 32.3%) | 14 | 44/115 | 2026-11-17 (+317,158.88) / 2026-11-03 (-26,709.47) |
| Later 23d (≥23 Nov) | 23 | +294,472.55 | +332,566.00 | +38,093.45 | +12,803.15 | +280.65 | 12/10/1 | +109,161.79 | -90,527.27 | 114 (61/53/0, 46.5%) | 11 | 47/91 | 2026-12-08 (+96,494.10) / 2026-12-22 (-38,990.87) |
| 21–24 Dec | 4 | -64,986.30 | -61,610.25 | +3,376.05 | -16,246.58 | -11,642.26 | 0/4/0 | -54,908.18 | -64,986.30 | 14 (5/9/0, 64.3%) | 0 | 10/5 | 2026-12-23 (-2,710.91) / 2026-12-22 (-38,990.87) |
| Strict whole | 32 | +702,401.75 | +755,101.75 | +52,700.00 | +21,950.05 | +1,191.07 | 18/13/1 | +288,748.77 | -61,344.99 | 157 (89/68/0, 43.3%) | 18 | 63/127 | 2026-11-17 (+317,158.88) / 2026-12-22 (-38,990.87) |
- Defective 19 Oct (excluded above): `+74,203.24`, closes `11`
- Stale exits: `0`, gap trades: `9`; fill-basis counts: `{'sweep/touch': 46, 'touch/sweep': 54, 'touch/touch': 53, 'sweep/sweep': 91}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+1,356,511.00` → after-fee `+1,270,481.19` (fees `+86,029.81`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+28,232.92` vs `conductor` `+23,364.56`, vs `futures_only` `+25,141.74`, vs `random_entry` `+32,099.98`
- Daily Pearson corr: vs `conductor` `0.185`, vs `futures_only` `0.238`, vs `random_entry` `-0.145`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `trial_summit` (100.0%, 244/244 vs 244), `conductor_s17` (98.8%, 244/244 vs 247), `trial_entry` (96.0%, 237/244 vs 240), `conductor_y23` (96.0%, 237/244 vs 240), `conductor_alpha` (58.3%, 201/244 vs 302), `conductor_rg` (57.6%, 215/244 vs 344)

## 2b. Full-Engine Account Table (Doc 205/208, 45 non-defect days)
- Net: `+1,270,481.19`, Trades: `244` (`149W/95L`), Fees: `+86,029.81`, ≥20%: `25`
- Total `surrenderedFromPositivePeak` across all days: `+0.00` (0 days gave back from positive booked peak)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 38 | 26.3% | +14,241.82 | +374.78 | +11,462.43 |
| `COUNCIL STALL_LOCK` | 27 | 100.0% | +171,456.15 | +6,350.23 | +7,891.85 |
| `COUNCIL SL` | 24 | 0.0% | -598,502.44 | -24,937.60 | +9,508.19 |
| `COUNCIL BE_LOCK` | 23 | 100.0% | +111,010.41 | +4,826.54 | +10,871.09 |
| `COUNCIL STALL` | 19 | 42.1% | -14,458.74 | -760.99 | +5,540.74 |
| `TIME (max hold 30 min)` | 17 | 64.7% | +35,228.17 | +2,072.25 | +4,854.08 |
| `SUMMIT take: +3 % from minute 5 on a trade entered from 14:00` | 9 | 100.0% | +65,240.35 | +7,248.93 | +4,098.40 |
| `COUNCIL TIME` | 8 | 100.0% | +310,734.40 | +38,841.80 | +4,379.10 |
| `COUNCIL TP` | 7 | 100.0% | +575,414.61 | +82,202.09 | +3,761.39 |
| `TARGET (premium +20.1 %)` | 4 | 100.0% | +70,964.23 | +17,741.06 | +1,247.52 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 4 | 0.0% | -44,623.49 | -11,155.87 | +1,128.74 |
| `STOP (premium -10.3 %)` | 3 | 0.0% | -28,557.87 | -9,519.29 | +750.87 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 34 | 81 | 51/30 | +581,130.71 | +364,915.59 | 10 | +366,450.03 |
| `COMPRESSION` | 26 | 41 | 22/19 | +59,832.66 | -36,751.61 | 2 | -98,859.48 |
| `RANGE` | 30 | 40 | 26/14 | +260,567.73 | +150,692.12 | 4 | +244,846.15 |
| `UNCERTAIN` | 21 | 34 | 18/16 | +13,577.18 | -22,738.71 | 3 | +33,190.04 |
| `WARMING` | 25 | 33 | 25/8 | +342,424.31 | +214,884.26 | 4 | +188,286.38 |
| `BREAKOUT` | 7 | 8 | 4/4 | +11,324.73 | -72,697.34 | 1 | -33,518.18 |
| `EXHAUSTION` | 6 | 7 | 3/4 | +1,610.90 | -15,452.73 | 1 | +1,993.84 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 122t, 62%W, +671,345.77, `PE`: 122t, 60%W, +599,135.42
- **Month**: `2026-10`: 57t, 70%W, +415,080.56 (fees +22,645.69), `2026-11`: 101t, 68%W, +777,727.72 (fees +35,038.78), `2026-12`: 86t, 47%W, +77,672.91 (fees +28,345.34)
- **Entry IST**: `09:15-09:44`: 49t, 71%W, +377,689.87, `09:45-10:29`: 53t, 49%W, +101,873.00, `10:30-11:59`: 51t, 51%W, +134,917.35, `12:00-13:59`: 75t, 67%W, +643,236.31, `14:00-14:59`: 16t, 75%W, +12,764.66
- **Hold sec**: `<30s`: 4t, 75%W, +4,286.23, `30-119s`: 26t, 19%W, -351,172.70, `120-599s`: 99t, 61%W, +445,080.09, `600-1799s`: 87t, 71%W, +1,026,376.50, `>=1800s`: 28t, 68%W, +145,911.07

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-09 `25000PE` 409.0s `COUNCIL TP` `+121,766.45`; 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+86,551.76`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+85,981.51`; 2026-11-09 `24900CE` 235.0s `COUNCIL TP` `+84,022.07`
**Losers**: 2026-11-09 `24900CE` 66.0s `COUNCIL SL` `-51,087.11`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-44,707.90`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-08 `26000CE` 34.0s `COUNCIL SL` `-40,305.56`; 2026-11-09 `25050PE` 34.0s `COUNCIL SL` `-32,934.92`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +1,270,468.22 | +1,102,499.11 | -167,969.11 | 11 | -1 | 0/0 | -166,248.80 | -64,005.84 | -103,963.27 | 0/0 | -193,711.70 |
| `failed_followthrough` | early | 22 | +976,008.64 | +826,174.80 | -149,833.84 | 6 | 1 | 0/0 | -147,793.93 | -49,872.78 | -99,961.06 | 0/0 | -157,399.49 |
| `failed_followthrough` | later | 23 | +294,459.58 | +276,324.31 | -18,135.27 | 5 | -2 | 0/0 | -18,454.87 | -14,133.06 | -4,002.21 | 0/0 | -43,877.86 |
| `failed_followthrough` | strict | 32 | +702,388.78 | +576,863.26 | -125,525.52 | 8 | -2 | 0/0 | -123,958.32 | -25,350.00 | -100,175.52 | 0/0 | -151,268.11 |
| `failed_thrust` | all | 45 | +1,270,468.22 | +1,188,123.99 | -82,344.23 | -8 | -2 | 1/0 | -70,050.75 | -94,865.82 | +12,521.59 | 8/10 | -100,311.60 |
| `failed_thrust` | early | 22 | +976,008.64 | +967,569.06 | -8,439.58 | -4 | 0 | 0/0 | -3,422.72 | -10,702.60 | +2,263.02 | 4/5 | -24,008.16 |
| `failed_thrust` | later | 23 | +294,459.58 | +220,554.93 | -73,904.65 | -4 | -2 | 1/0 | -66,628.03 | -84,163.22 | +10,258.57 | 4/5 | -91,872.02 |
| `failed_thrust` | strict | 32 | +702,388.78 | +598,918.83 | -103,469.95 | -4 | -1 | 1/0 | -94,996.86 | -112,321.74 | +8,851.79 | 4/8 | -115,367.93 |
| `premium_refusal` | all | 45 | +1,270,468.22 | +1,233,429.50 | -37,038.72 | 0 | 0 | 0/0 | -35,538.65 | -36,718.73 | -319.99 | 0/2 | -37,038.72 |
| `premium_refusal` | early | 22 | +976,008.64 | +938,969.92 | -37,038.72 | 0 | 0 | 0/0 | -35,538.65 | -36,718.73 | -319.99 | 0/2 | -37,038.72 |
| `premium_refusal` | later | 23 | +294,459.58 | +294,459.58 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +702,388.78 | +702,388.78 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +1,270,468.22 | +1,270,468.22 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +976,008.64 | +976,008.64 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +294,459.58 | +294,459.58 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +702,388.78 | +702,388.78 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +1,270,468.22 | +1,177,933.30 | -92,534.92 | -18 | -1 | 1/0 | -68,613.99 | -79,288.53 | -13,246.39 | 18/24 | -118,378.95 |
| `trend_conflict` | early | 22 | +976,008.64 | +954,738.55 | -21,270.09 | -8 | 0 | 1/0 | -11,097.47 | -7,359.55 | -13,910.54 | 8/10 | -47,114.12 |
| `trend_conflict` | later | 23 | +294,459.58 | +223,194.75 | -71,264.83 | -10 | -1 | 0/0 | -57,516.52 | -71,928.98 | +664.15 | 10/14 | -83,162.81 |
| `trend_conflict` | strict | 32 | +702,388.78 | +629,994.59 | -72,394.19 | -13 | -1 | 1/0 | -56,737.89 | -72,381.49 | -12.70 | 13/16 | -86,221.17 |
| `unconfirmed_recovery` | all | 45 | +1,270,468.22 | +932,087.98 | -338,380.24 | -17 | 8 | 3/0 | -303,164.63 | -338,108.57 | -271.67 | 17/40 | -354,682.43 |
| `unconfirmed_recovery` | early | 22 | +976,008.64 | +826,667.59 | -149,341.05 | -9 | 4 | 1/0 | -132,690.97 | -126,894.04 | -22,447.01 | 9/18 | -162,576.23 |
| `unconfirmed_recovery` | later | 23 | +294,459.58 | +105,420.39 | -189,039.19 | -8 | 4 | 2/0 | -170,473.66 | -211,214.53 | +22,175.34 | 8/22 | -205,341.38 |
| `unconfirmed_recovery` | strict | 32 | +702,388.78 | +482,546.59 | -219,842.19 | -12 | 6 | 3/0 | -197,407.59 | -244,289.24 | +24,447.05 | 12/26 | -236,144.38 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `19` across `5` active days
- Trades with positive `peak_pts > 0` that ended negative: **`11`** (of which `≥+5%`: **`5`**, `≥+10%`: **`2`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`2`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-21 | 3 | -14,446.25 | +11,456.25 | pnl_rs(gross) |
| 2026-12-22 | 6 | -34,411.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | +5,083.38 | +8,273.40 | net_rs |
| 2026-12-24 | 4 | +18,631.08 | +34,148.74 | net_rs |
| 2026-12-28 | 2 | -19,246.26 | +221.98 | net_rs |

### 2026-12-28 Trades (2 closes, day close `-19,246.26`, closed peak `+221.98`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
