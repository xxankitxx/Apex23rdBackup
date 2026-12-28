# Agent 031 Evidence Dossier — `conductor_f8`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Failed-break filler
- **Code pointer**: `apex/engine/conductor.py SHADOW_FILLERS and shadow_members`
- **Exact mechanic (Doc 209/choices)**: The secondary source can add rev_fbreak without a new row rule. Policy tag f8.
- **Prior candidate hypothesis (treat as unverified)**: On opposite-direction takeover require the forward to break the failed extreme again before changing ownership. | Risk: The extra evidence can forfeit a genuine reversal. | Check: Reject if added takeover delay loses more than avoided round trips.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `154 of 260`, losing days `18 of 27`, avg `+0.00`, ex-best2 `-0.64`, cause: same Leader losses (80 trades, 50 lost, -208 %), prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +265,610.34 | +394,446.00 | +128,835.66 | +5,902.45 | -419.85 | 21/23/1 | -54,929.27 | -301,523.04 | 439 (227/212/0, 48.3%) | 33 | 177/346 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
| Early 22d (≤20 Nov) | 22 | +519,951.41 | +588,412.50 | +68,461.09 | +23,634.15 | +10,601.29 | 13/9/0 | +199,411.80 | -45,923.04 | 213 (126/87/0, 40.8%) | 16 | 74/182 | 2026-11-17 (+212,308.72) / 2026-10-22 (-24,742.35) |
| Later 23d (≥23 Nov) | 23 | -254,341.07 | -193,966.50 | +60,374.57 | -11,058.31 | -10,005.52 | 8/14/1 | -333,766.95 | -301,523.04 | 226 (101/125/0, 55.3%) | 17 | 103/164 | 2026-12-01 (+43,868.99) / 2026-12-22 (-74,962.64) |
| 21–24 Dec | 4 | -58,281.17 | -49,825.75 | +8,455.42 | -14,570.29 | -414.05 | 2/2/0 | -80,420.25 | -80,420.25 | 40 (17/23/0, 57.5%) | 4 | 26/15 | 2026-12-24 (+17,509.58) / 2026-12-22 (-74,962.64) |
| Strict whole | 32 | -42,896.19 | +41,700.75 | +84,596.94 | -1,340.51 | -8,617.26 | 11/20/1 | -302,747.26 | -280,782.84 | 305 (146/159/0, 52.1%) | 24 | 136/227 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
- Defective 19 Oct (excluded above): `+195,042.50`, closes `15`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 93, 'touch/sweep': 85, 'sweep/sweep': 177, 'touch/touch': 84}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+394,446.00` → after-fee `+265,610.34` (fees `+128,835.66`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+5,902.45` vs `conductor` `+1,034.09`, vs `futures_only` `+2,811.27`, vs `random_entry` `+9,769.52`
- Daily Pearson corr: vs `conductor` `0.395`, vs `futures_only` `0.162`, vs `random_entry` `-0.198`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (95.9%, 423/439 vs 425), `conductor_rt` (95.9%, 423/439 vs 425), `conductor_m` (95.9%, 423/439 vs 425), `conductor_f2` (95.9%, 423/439 vs 425), `conductor_alt` (95.9%, 423/439 vs 425), `conductor_xs` (92.1%, 407/439 vs 410)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 82 | 17.1% | -378,282.93 | -4,613.21 | +21,309.43 |
| `COUNCIL SL` | 62 | 0.0% | -1,104,978.73 | -17,822.24 | +18,204.73 |
| `COUNCIL BE_LOCK` | 58 | 98.3% | +207,708.54 | +3,581.18 | +20,090.46 |
| `COUNCIL STALL_LOCK` | 49 | 100.0% | +301,825.49 | +6,159.70 | +14,100.51 |
| `COUNCIL STALL` | 26 | 46.2% | -9,685.87 | -372.53 | +6,855.12 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +33,215.58 | +1,444.16 | +6,258.92 |
| `COUNCIL TIME` | 15 | 93.3% | +348,657.19 | +23,243.81 | +5,784.56 |
| `COUNCIL TP` | 14 | 100.0% | +670,089.23 | +47,863.52 | +5,147.02 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -52,191.57 | -10,438.31 | +1,309.57 |
| `STOP (premium -10.2 %)` | 5 | 0.0% | -49,134.48 | -9,826.90 | +1,196.98 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -51,566.26 | -10,313.25 | +1,318.01 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +84,816.90 | +16,963.38 | +1,496.60 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 41 | 138 | 75/63 | +251,568.04 | +58,609.95 | 11 | +157,426.63 |
| `COMPRESSION` | 33 | 78 | 40/38 | +52,479.83 | -44,104.44 | 4 | -138,244.42 |
| `RANGE` | 33 | 70 | 36/34 | -13,371.26 | -73,509.17 | 7 | -17,580.89 |
| `UNCERTAIN` | 26 | 69 | 30/39 | -144,983.29 | -179,671.11 | 4 | -86,013.66 |
| `WARMING` | 28 | 50 | 29/21 | +191,193.10 | +77,650.17 | 3 | +49,666.68 |
| `BREAKOUT` | 11 | 15 | 7/8 | -88,690.63 | -126,102.34 | 2 | -22,079.91 |
| `EXHAUSTION` | 10 | 12 | 5/7 | +2,390.75 | -14,672.88 | 2 | -1,094.42 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 210t, 56%W, +349,317.44, `PE`: 229t, 48%W, -83,707.10
- **Month**: `2026-10`: 87t, 56%W, +160,298.11 (fees +29,865.89), `2026-11`: 176t, 56%W, +343,826.97 (fees +51,460.78), `2026-12`: 176t, 45%W, -238,514.74 (fees +47,508.99)
- **Entry IST**: `09:15-09:44`: 64t, 58%W, +249,515.00, `09:45-10:29`: 91t, 42%W, -76,989.87, `10:30-11:59`: 93t, 49%W, -104,999.58, `12:00-13:59`: 138t, 58%W, +419,738.38, `14:00-14:59`: 53t, 49%W, -221,653.59
- **Hold sec**: `<30s`: 6t, 50%W, -35,308.12, `30-119s`: 52t, 21%W, -479,127.14, `120-599s`: 187t, 50%W, -171,935.97, `600-1799s`: 153t, 61%W, +823,387.80, `>=1800s`: 41t, 66%W, +128,593.77

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,999.35`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-40,284.69`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-40,030.53`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +250,586.54 | +170,332.41 | -80,254.13 | 16 | -1 | 1/0 | -79,540.05 | +13,244.28 | -93,498.41 | 0/0 | -102,301.98 |
| `failed_followthrough` | early | 22 | +519,951.41 | +430,230.43 | -89,720.98 | 10 | -1 | 1/0 | -87,709.66 | -7,979.65 | -81,741.33 | 0/0 | -111,768.83 |
| `failed_followthrough` | later | 22 | -269,364.87 | -259,898.02 | +9,466.85 | 6 | 0 | 0/0 | +8,169.61 | +21,223.93 | -11,757.08 | 0/0 | -5,100.10 |
| `failed_followthrough` | strict | 31 | -57,919.99 | -131,855.35 | -73,935.36 | 12 | 0 | 0/0 | -73,219.92 | +7,626.08 | -81,561.44 | 0/0 | -88,502.31 |
| `failed_thrust` | all | 44 | +250,586.54 | +340,514.83 | +89,928.29 | -15 | -1 | 0/0 | +100,265.03 | +73,991.24 | +15,937.05 | 15/10 | +60,881.70 |
| `failed_thrust` | early | 22 | +519,951.41 | +569,747.08 | +49,795.67 | -10 | -1 | 0/0 | +57,366.97 | +37,342.97 | +12,452.70 | 10/6 | +20,749.08 |
| `failed_thrust` | later | 22 | -269,364.87 | -229,232.25 | +40,132.62 | -5 | 0 | 0/0 | +42,898.06 | +36,648.27 | +3,484.35 | 5/4 | +19,383.24 |
| `failed_thrust` | strict | 31 | -57,919.99 | -15,396.13 | +42,523.86 | -10 | 0 | 0/0 | +50,340.32 | +33,080.67 | +9,443.19 | 10/8 | +22,703.00 |
| `premium_refusal` | all | 44 | +250,586.54 | +215,341.54 | -35,245.00 | 0 | 1 | 0/0 | -33,455.07 | -32,945.16 | -2,299.84 | 0/2 | -35,245.00 |
| `premium_refusal` | early | 22 | +519,951.41 | +484,706.41 | -35,245.00 | 0 | 1 | 0/0 | -33,455.07 | -32,945.16 | -2,299.84 | 0/2 | -35,245.00 |
| `premium_refusal` | later | 22 | -269,364.87 | -269,364.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -57,919.99 | -57,919.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +250,586.54 | +250,586.54 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +519,951.41 | +519,951.41 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -269,364.87 | -269,364.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -57,919.99 | -57,919.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +250,586.54 | +341,216.72 | +90,630.18 | -36 | 0 | 3/0 | +119,385.96 | +68,762.54 | +21,867.64 | 36/28 | +70,025.51 |
| `trend_conflict` | early | 22 | +519,951.41 | +605,776.80 | +85,825.39 | -18 | -1 | 1/0 | +99,729.78 | +64,025.90 | +21,799.49 | 18/14 | +66,004.53 |
| `trend_conflict` | later | 22 | -269,364.87 | -264,560.08 | +4,804.79 | -18 | 1 | 2/0 | +19,656.18 | +4,736.64 | +68.15 | 18/14 | -15,799.88 |
| `trend_conflict` | strict | 31 | -57,919.99 | -16,784.50 | +41,135.49 | -26 | 1 | 3/0 | +61,691.74 | +30,452.39 | +10,683.10 | 26/19 | +20,530.82 |
| `unconfirmed_recovery` | all | 44 | +250,586.54 | +190,733.01 | -59,853.53 | -39 | 2 | 2/0 | -21,894.41 | -78,061.16 | +18,207.63 | 39/42 | -84,447.18 |
| `unconfirmed_recovery` | early | 22 | +519,951.41 | +446,483.09 | -73,468.32 | -20 | 1 | 1/0 | -50,704.28 | -97,115.42 | +23,647.10 | 20/25 | -96,535.65 |
| `unconfirmed_recovery` | later | 22 | -269,364.87 | -255,750.08 | +13,614.79 | -19 | 1 | 1/0 | +28,809.87 | +19,054.26 | -5,439.47 | 19/17 | -10,978.86 |
| `unconfirmed_recovery` | strict | 31 | -57,919.99 | -39,240.19 | +18,679.80 | -28 | 0 | 2/0 | +41,505.05 | +16,162.76 | +2,517.04 | 28/24 | -5,913.85 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `156` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`78`** (of which `≥+5%`: **`31`**, `≥+10%`: **`7`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 10 | -30,192.50 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 9 | +25,268.75 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 5 | +119,210.00 | +119,210.00 | pnl_rs(gross) |
| 2026-12-22 | 19 | -63,355.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 8 | -11,239.86 | +11,747.32 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+17,191.11`, closed peak `+17,191.11`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-22,062.04**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
