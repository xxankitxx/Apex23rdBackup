# Agent 039 Evidence Dossier — `conductor_g4`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Premium quietness
- **Code pointer**: `apex/engine/conductor.py GUARDS and AdaptiveConductor.admit`
- **Exact mechanic (Doc 209/choices)**: The main tier adds the R-026 premium quietness rule. Policy tag g4.
- **Prior candidate hypothesis (treat as unverified)**: Distinguish a stationary bid with fresh two-sided depth from a premium that is quiet only because its quote is old. | Risk: True compression can include few trades. | Check: Reject if removing stale quietness does not reduce immediate spread losses.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `101 of 168`, losing days `13 of 22`, avg `+0.35`, ex-best2 `-0.65`, cause: Quiet-premium rule leans the right way, not beyond luck, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +545,471.61 | +635,479.00 | +90,007.39 | +12,121.59 | +7,045.57 | 27/16/2 | +221,083.84 | -215,372.05 | 293 (160/133/0, 45.4%) | 28 | 126/218 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
| Early 22d (≤20 Nov) | 22 | +645,043.98 | +691,515.50 | +46,471.52 | +29,320.18 | +8,975.28 | 15/7/0 | +320,656.21 | -27,524.12 | 132 (83/49/0, 37.1%) | 14 | 46/111 | 2026-11-17 (+212,308.72) / 2026-10-30 (-27,524.12) |
| Later 23d (≥23 Nov) | 23 | -99,572.37 | -56,036.50 | +43,535.87 | -4,329.23 | +4,692.16 | 12/9/2 | -181,338.96 | -215,372.05 | 161 (77/84/0, 52.2%) | 14 | 80/107 | 2026-12-01 (+43,868.99) / 2026-12-22 (-74,962.64) |
| 21–24 Dec | 4 | -48,818.79 | -43,371.25 | +5,447.54 | -12,204.70 | -4,435.87 | 2/2/0 | -90,879.95 | -90,879.95 | 29 (12/17/0, 58.6%) | 2 | 21/8 | 2026-12-24 (+35,015.59) / 2026-12-22 (-74,962.64) |
| Strict whole | 32 | +182,623.44 | +242,368.75 | +59,745.31 | +5,706.98 | +2,900.07 | 17/14/1 | -141,764.33 | -215,372.05 | 210 (106/104/0, 49.5%) | 20 | 103/142 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
- Defective 19 Oct (excluded above): `+195,042.50`, closes `15`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 66, 'touch/sweep': 50, 'sweep/sweep': 126, 'touch/touch': 51}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+635,479.00` → after-fee `+545,471.61` (fees `+90,007.39`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+12,121.59` vs `conductor` `+7,253.23`, vs `futures_only` `+9,030.41`, vs `random_entry` `+15,988.66`
- Daily Pearson corr: vs `conductor` `0.339`, vs `futures_only` `0.076`, vs `random_entry` `-0.148`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (65.8%, 285/293 vs 425), `conductor_rt` (65.8%, 285/293 vs 425), `conductor_m` (65.8%, 285/293 vs 425), `conductor_f2` (65.8%, 285/293 vs 425), `conductor_alt` (65.8%, 285/293 vs 425), `conductor_f8` (63.8%, 285/293 vs 439)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL BE_LOCK` | 54 | 98.1% | +204,583.94 | +3,788.59 | +19,061.56 |
| `COUNCIL FWD_TRAIL` | 53 | 26.4% | -39,739.34 | -749.80 | +13,872.59 |
| `COUNCIL SL` | 53 | 0.0% | -978,387.61 | -18,460.14 | +15,952.11 |
| `COUNCIL STALL_LOCK` | 23 | 100.0% | +146,998.28 | +6,391.23 | +6,785.22 |
| `COUNCIL TIME` | 12 | 100.0% | +337,198.92 | +28,099.91 | +4,961.08 |
| `TIME (max hold 30 min)` | 11 | 81.8% | +51,083.56 | +4,643.96 | +3,129.69 |
| `COUNCIL TP` | 10 | 100.0% | +596,378.05 | +59,637.80 | +3,987.95 |
| `COUNCIL STALL` | 6 | 33.3% | -3,329.26 | -554.88 | +1,675.01 |
| `STOP (premium -10.2 %)` | 4 | 0.0% | -39,772.58 | -9,943.14 | +961.08 |
| `TARGET (premium +20.1 %)` | 4 | 100.0% | +70,823.72 | +17,705.93 | +1,245.03 |
| `TARGET (premium +20.2 %)` | 4 | 100.0% | +75,607.82 | +18,901.96 | +1,274.18 |
| `STOP (premium -10.3 %)` | 3 | 0.0% | -28,557.87 | -9,519.29 | +750.87 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 32 | 90 | 55/35 | +325,480.14 | +132,522.05 | 9 | +230,441.79 |
| `UNCERTAIN` | 19 | 57 | 25/32 | -86,696.73 | -121,384.55 | 4 | -50,436.87 |
| `COMPRESSION` | 23 | 46 | 22/24 | +107,869.97 | +11,285.70 | 4 | -42,329.44 |
| `RANGE` | 23 | 42 | 24/18 | +61,240.80 | +1,102.89 | 7 | -1,366.41 |
| `WARMING` | 26 | 39 | 26/13 | +234,077.01 | +120,534.08 | 3 | +76,203.23 |
| `BREAKOUT` | 10 | 14 | 7/7 | -80,505.65 | -117,917.36 | 1 | -13,894.93 |
| `EXHAUSTION` | 4 | 5 | 1/4 | -16,006.90 | -25,414.85 | 0 | -16,006.90 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 134t, 60%W, +335,122.87, `PE`: 159t, 50%W, +210,348.74
- **Month**: `2026-10`: 55t, 60%W, +277,728.75 (fees +21,775.00), `2026-11`: 114t, 59%W, +365,959.66 (fees +33,650.59), `2026-12`: 124t, 48%W, -98,216.80 (fees +34,581.80)
- **Entry IST**: `09:15-09:44`: 61t, 62%W, +291,981.14, `09:45-10:29`: 69t, 42%W, -48,067.23, `10:30-11:59`: 58t, 59%W, +91,916.07, `12:00-13:59`: 74t, 59%W, +416,969.21, `14:00-14:59`: 31t, 48%W, -207,327.58
- **Hold sec**: `<30s`: 6t, 50%W, -35,308.12, `30-119s`: 51t, 22%W, -469,835.51, `120-599s`: 142t, 53%W, +575.31, `600-1799s`: 79t, 73%W, +883,443.50, `>=1800s`: 15t, 87%W, +166,596.43

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-10-21 `23000PE` 4514.0s `COUNCIL FWD_TRAIL` `+85,557.83`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,999.35`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-40,284.69`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-40,030.53`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +545,458.64 | +450,272.80 | -95,185.84 | 10 | 2 | 1/0 | -94,833.00 | +7,833.65 | -103,019.49 | 0/0 | -111,326.78 |
| `failed_followthrough` | early | 22 | +645,043.98 | +519,420.28 | -125,623.70 | 6 | 0 | 1/0 | -122,852.95 | -27,552.51 | -98,071.19 | 0/0 | -133,630.99 |
| `failed_followthrough` | later | 23 | -99,585.34 | -69,147.48 | +30,437.86 | 4 | 2 | 0/0 | +28,019.95 | +35,386.16 | -4,948.30 | 0/0 | +14,296.92 |
| `failed_followthrough` | strict | 32 | +182,610.47 | +138,082.30 | -44,528.17 | 7 | 2 | 0/0 | -44,983.73 | +29,946.36 | -74,474.53 | 0/0 | -60,669.11 |
| `failed_thrust` | all | 45 | +545,458.64 | +535,883.44 | -9,575.20 | -6 | -1 | 0/0 | -3,396.57 | -20,747.62 | +11,172.42 | 6/8 | -20,433.33 |
| `failed_thrust` | early | 22 | +645,043.98 | +654,089.40 | +9,045.42 | -3 | 0 | 0/0 | +11,494.42 | +1,320.60 | +7,724.82 | 3/2 | -1,812.71 |
| `failed_thrust` | later | 23 | -99,585.34 | -118,205.96 | -18,620.62 | -3 | -1 | 0/0 | -14,890.99 | -22,068.22 | +3,447.60 | 3/6 | -28,236.00 |
| `failed_thrust` | strict | 32 | +182,610.47 | +181,204.44 | -1,406.03 | -5 | -1 | 0/0 | +3,714.49 | -12,930.63 | +11,524.60 | 5/7 | -12,264.16 |
| `premium_refusal` | all | 45 | +545,458.64 | +526,657.32 | -18,801.32 | 0 | 0 | 0/0 | -17,642.50 | -16,011.27 | -2,790.05 | 0/1 | -18,801.32 |
| `premium_refusal` | early | 22 | +645,043.98 | +626,242.66 | -18,801.32 | 0 | 0 | 0/0 | -17,642.50 | -16,011.27 | -2,790.05 | 0/1 | -18,801.32 |
| `premium_refusal` | later | 23 | -99,585.34 | -99,585.34 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +182,610.47 | +182,610.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +545,458.64 | +545,458.64 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +645,043.98 | +645,043.98 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -99,585.34 | -99,585.34 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +182,610.47 | +182,610.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +545,458.64 | +508,235.69 | -37,222.95 | -10 | 0 | 1/0 | -24,652.28 | -51,488.11 | +14,265.16 | 10/18 | -55,624.60 |
| `trend_conflict` | early | 22 | +645,043.98 | +646,185.43 | +1,141.45 | -6 | -1 | 1/0 | +6,887.70 | -12,636.53 | +13,777.98 | 6/8 | -17,260.20 |
| `trend_conflict` | later | 23 | -99,585.34 | -137,949.74 | -38,364.40 | -4 | 1 | 0/0 | -31,539.98 | -38,851.58 | +487.18 | 4/10 | -50,894.30 |
| `trend_conflict` | strict | 32 | +182,610.47 | +147,060.05 | -35,550.42 | -8 | 0 | 1/0 | -24,687.35 | -39,310.94 | +3,760.52 | 8/15 | -48,080.32 |
| `unconfirmed_recovery` | all | 45 | +545,458.64 | +385,924.50 | -159,534.14 | -19 | 3 | 2/0 | -137,707.56 | -149,652.46 | -9,881.68 | 19/30 | -184,127.79 |
| `unconfirmed_recovery` | early | 22 | +645,043.98 | +526,457.34 | -118,586.64 | -11 | 1 | 1/0 | -104,635.21 | -126,739.99 | +8,153.35 | 11/17 | -135,678.99 |
| `unconfirmed_recovery` | later | 23 | -99,585.34 | -140,532.84 | -40,947.50 | -8 | 2 | 1/0 | -33,072.35 | -22,912.47 | -18,035.03 | 8/13 | -65,541.15 |
| `unconfirmed_recovery` | strict | 32 | +182,610.47 | +114,320.33 | -68,290.14 | -15 | 2 | 2/0 | -53,317.97 | -49,605.57 | -18,684.57 | 15/20 | -92,883.79 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `105` across `17` active days
- Trades with positive `peak_pts > 0` that ended negative: **`52`** (of which `≥+5%`: **`24`**, `≥+10%`: **`6`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | -27,469.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +2,769.00 | +2,769.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -4,878.25 | +1,521.00 | pnl_rs(gross) |
| 2026-12-21 | 2 | +47,479.25 | +47,479.25 | pnl_rs(gross) |
| 2026-12-22 | 19 | -63,355.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 5 | -5,547.41 | +8,273.40 | net_rs |
| 2026-12-24 | 2 | +8,382.36 | +20,810.44 | net_rs |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+17,191.11`, closed peak `+17,191.11`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-22,062.04**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
