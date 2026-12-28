# Agent 055 Evidence Dossier — `conductor_y23`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Entry plus managed exits
- **Code pointer**: `apex/engine/summit_policy.py ManagedSummit._check and _own_exit`
- **Exact mechanic (Doc 209/choices)**: The Y23 factory enables entry, plan and pressure together under the Summit policy label. Policy tag summit.
- **Prior candidate hypothesis (treat as unverified)**: Carry each admitted entry's actual break-even move into its pressure evaluation. Require the opposing turn to invalidate that measured move before an extra discretionary exit. | Risk: A deteriorating position can remain open longer. | Check: Reject if the interaction costs more than either entry-only or plan-and-pressure on common triggers after slot effects.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `2 of 4`, losing days `0 of 1`, avg `+5.10`, ex-best2 `-6.07`, cause: one day, the same 4 trades as the live pair, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +1,071,207.20 | +1,153,434.75 | +82,227.55 | +23,804.60 | +5,979.45 | 28/16/1 | +591,319.83 | -102,844.95 | 240 (145/95/0, 39.6%) | 24 | 92/199 | 2026-11-17 (+317,158.88) / 2026-12-22 (-38,990.87) |
| Early 22d (≤20 Nov) | 22 | +788,826.54 | +833,446.25 | +44,619.71 | +35,855.75 | +12,684.80 | 16/6/0 | +308,939.17 | -49,143.17 | 127 (84/43/0, 33.9%) | 13 | 45/110 | 2026-11-17 (+317,158.88) / 2026-11-03 (-26,709.47) |
| Later 23d (≥23 Nov) | 23 | +282,380.66 | +319,988.50 | +37,607.84 | +12,277.42 | +280.65 | 12/10/1 | +97,069.90 | -102,844.95 | 113 (61/52/0, 46.0%) | 11 | 47/89 | 2026-12-08 (+96,494.10) / 2026-12-22 (-38,990.87) |
| 21–24 Dec | 4 | -64,986.30 | -61,610.25 | +3,376.05 | -16,246.58 | -11,642.26 | 0/4/0 | -54,908.18 | -64,986.30 | 14 (5/9/0, 64.3%) | 0 | 10/5 | 2026-12-23 (-2,710.91) / 2026-12-22 (-38,990.87) |
| Strict whole | 32 | +670,756.89 | +722,553.00 | +51,796.11 | +20,961.15 | +1,191.07 | 18/13/1 | +257,103.91 | -73,662.67 | 155 (88/67/0, 43.2%) | 18 | 63/123 | 2026-11-17 (+317,158.88) / 2026-12-22 (-38,990.87) |
- Defective 19 Oct (excluded above): `+74,203.24`, closes `11`
- Stale exits: `0`, gap trades: `9`; fill-basis counts: `{'sweep/touch': 45, 'touch/sweep': 52, 'touch/touch': 51, 'sweep/sweep': 92}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+1,153,434.75` → after-fee `+1,071,207.20` (fees `+82,227.55`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+23,804.60` vs `conductor` `+18,936.25`, vs `futures_only` `+20,713.43`, vs `random_entry` `+27,671.67`
- Daily Pearson corr: vs `conductor` `0.214`, vs `futures_only` `0.249`, vs `random_entry` `-0.134`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `trial_entry` (100.0%, 240/240 vs 240), `trial_summit` (96.0%, 237/240 vs 244), `trial_plan_pressure` (96.0%, 237/240 vs 244), `conductor_s17` (94.8%, 237/240 vs 247), `conductor_rg` (57.8%, 214/240 vs 344), `conductor_four` (57.8%, 214/240 vs 344)

## 2b. Full-Engine Account Table (Doc 205/208, 45 non-defect days)
- Net: `+1,071,207.20`, Trades: `240` (`145W/95L`), Fees: `+82,227.55`, ≥20%: `24`
- Total `surrenderedFromPositivePeak` across all days: `+0.00` (0 days gave back from positive booked peak)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 37 | 24.3% | -1,888.23 | -51.03 | +11,114.98 |
| `COUNCIL STALL_LOCK` | 27 | 100.0% | +171,456.15 | +6,350.23 | +7,891.85 |
| `COUNCIL SL` | 25 | 0.0% | -556,671.35 | -22,266.85 | +8,880.60 |
| `COUNCIL BE_LOCK` | 24 | 100.0% | +108,910.24 | +4,537.93 | +10,881.51 |
| `COUNCIL STALL` | 20 | 40.0% | -19,161.02 | -958.05 | +5,855.52 |
| `TIME (max hold 30 min)` | 15 | 73.3% | +37,038.77 | +2,469.25 | +4,180.98 |
| `SUMMIT take: +3 % from minute 5 on a trade entered from 14:00` | 9 | 100.0% | +65,240.35 | +7,248.93 | +4,098.40 |
| `COUNCIL TIME` | 8 | 100.0% | +304,068.29 | +38,008.54 | +4,060.96 |
| `COUNCIL TP` | 6 | 100.0% | +418,262.28 | +69,710.38 | +2,758.97 |
| `TARGET (premium +20.1 %)` | 4 | 100.0% | +70,964.23 | +17,741.06 | +1,247.52 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 4 | 0.0% | -44,623.49 | -11,155.87 | +1,128.74 |
| `STOP (premium -10.3 %)` | 3 | 0.0% | -28,557.87 | -9,519.29 | +750.87 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 34 | 80 | 50/30 | +468,374.13 | +252,159.01 | 10 | +370,654.02 |
| `COMPRESSION` | 25 | 40 | 22/18 | +57,950.01 | -38,634.26 | 2 | -95,400.10 |
| `RANGE` | 30 | 40 | 26/14 | +291,351.34 | +181,475.73 | 4 | +244,889.37 |
| `UNCERTAIN` | 22 | 33 | 16/17 | -11,153.01 | -47,468.90 | 3 | -6,161.41 |
| `WARMING` | 25 | 33 | 25/8 | +335,758.20 | +208,218.15 | 4 | +188,286.38 |
| `BREAKOUT` | 6 | 7 | 3/4 | -72,697.34 | -87,413.67 | 0 | -33,518.18 |
| `EXHAUSTION` | 6 | 7 | 3/4 | +1,610.90 | -15,452.73 | 1 | +1,993.84 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 118t, 62%W, +541,805.00, `PE`: 122t, 59%W, +529,402.20
- **Month**: `2026-10`: 57t, 70%W, +411,963.09 (fees +22,610.66), `2026-11`: 97t, 67%W, +593,888.88 (fees +31,433.87), `2026-12`: 86t, 47%W, +65,355.23 (fees +28,183.02)
- **Entry IST**: `09:15-09:44`: 49t, 71%W, +377,689.87, `09:45-10:29`: 52t, 48%W, +79,747.53, `10:30-11:59`: 49t, 47%W, +6,064.07, `12:00-13:59`: 74t, 68%W, +564,200.68, `14:00-14:59`: 16t, 75%W, +43,505.05
- **Hold sec**: `<30s`: 4t, 75%W, -1,835.36, `30-119s`: 27t, 19%W, -315,192.90, `120-599s`: 97t, 60%W, +259,544.95, `600-1799s`: 86t, 70%W, +980,968.84, `>=1800s`: 26t, 73%W, +147,721.67

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+86,551.76`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+85,981.51`; 2026-10-26 `22450CE` 705.0s `COUNCIL FWD_TRAIL` `+82,349.56`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+79,298.35`
**Losers**: 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-44,707.90`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-08 `26000CE` 34.0s `COUNCIL SL` `-40,305.56`; 2026-12-01 `25950PE` 174.0s `COUNCIL SL` `-31,896.60`; 2026-12-08 `26050PE` 17.8s `STOP (premium -10.4 %)` `-31,728.61`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +1,071,194.23 | +905,911.53 | -165,282.70 | 11 | -1 | 0/0 | -163,684.36 | -64,005.84 | -101,276.86 | 0/0 | -191,025.29 |
| `failed_followthrough` | early | 22 | +788,826.54 | +641,703.47 | -147,123.07 | 6 | 1 | 0/0 | -145,146.91 | -49,872.78 | -97,250.29 | 0/0 | -154,688.72 |
| `failed_followthrough` | later | 23 | +282,367.69 | +264,208.06 | -18,159.63 | 5 | -2 | 0/0 | -18,537.45 | -14,133.06 | -4,026.57 | 0/0 | -43,902.22 |
| `failed_followthrough` | strict | 32 | +670,743.92 | +545,194.04 | -125,549.88 | 8 | -2 | 0/0 | -124,040.90 | -25,350.00 | -100,199.88 | 0/0 | -151,292.47 |
| `failed_thrust` | all | 45 | +1,071,194.23 | +988,850.00 | -82,344.23 | -8 | -2 | 1/0 | -70,050.75 | -94,865.82 | +12,521.59 | 8/10 | -100,311.60 |
| `failed_thrust` | early | 22 | +788,826.54 | +780,386.96 | -8,439.58 | -4 | 0 | 0/0 | -3,422.72 | -10,702.60 | +2,263.02 | 4/5 | -24,008.16 |
| `failed_thrust` | later | 23 | +282,367.69 | +208,463.04 | -73,904.65 | -4 | -2 | 1/0 | -66,628.03 | -84,163.22 | +10,258.57 | 4/5 | -91,872.02 |
| `failed_thrust` | strict | 32 | +670,743.92 | +567,273.97 | -103,469.95 | -4 | -1 | 1/0 | -94,996.86 | -112,321.74 | +8,851.79 | 4/8 | -115,367.93 |
| `premium_refusal` | all | 45 | +1,071,194.23 | +1,034,155.51 | -37,038.72 | 0 | 0 | 0/0 | -35,538.65 | -36,718.73 | -319.99 | 0/2 | -37,038.72 |
| `premium_refusal` | early | 22 | +788,826.54 | +751,787.82 | -37,038.72 | 0 | 0 | 0/0 | -35,538.65 | -36,718.73 | -319.99 | 0/2 | -37,038.72 |
| `premium_refusal` | later | 23 | +282,367.69 | +282,367.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +670,743.92 | +670,743.92 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +1,071,194.23 | +1,071,194.23 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +788,826.54 | +788,826.54 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +282,367.69 | +282,367.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +670,743.92 | +670,743.92 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +1,071,194.23 | +1,024,205.72 | -46,988.51 | -17 | -1 | 1/0 | -25,448.87 | -65,898.19 | +18,909.68 | 17/23 | -72,832.54 |
| `trend_conflict` | early | 22 | +788,826.54 | +813,328.65 | +24,502.11 | -8 | 0 | 1/0 | +32,875.55 | +6,256.58 | +18,245.53 | 8/9 | -1,341.92 |
| `trend_conflict` | later | 23 | +282,367.69 | +210,877.07 | -71,490.62 | -9 | -1 | 0/0 | -58,324.42 | -72,154.77 | +664.15 | 9/14 | -83,388.60 |
| `trend_conflict` | strict | 32 | +670,743.92 | +598,123.94 | -72,619.98 | -12 | -1 | 1/0 | -57,545.79 | -72,607.28 | -12.70 | 12/16 | -86,446.96 |
| `unconfirmed_recovery` | all | 45 | +1,071,194.23 | +817,267.13 | -253,927.10 | -16 | 8 | 3/0 | -222,923.45 | -276,479.65 | +22,552.55 | 16/37 | -270,229.29 |
| `unconfirmed_recovery` | early | 22 | +788,826.54 | +708,733.38 | -80,093.16 | -9 | 4 | 1/0 | -66,008.42 | -87,229.72 | +7,136.56 | 9/16 | -93,328.34 |
| `unconfirmed_recovery` | later | 23 | +282,367.69 | +108,533.75 | -173,833.94 | -7 | 4 | 2/0 | -156,915.03 | -189,249.93 | +15,415.99 | 7/21 | -190,136.13 |
| `unconfirmed_recovery` | strict | 32 | +670,743.92 | +485,659.95 | -185,083.97 | -11 | 6 | 3/0 | -165,047.61 | -200,199.17 | +15,115.20 | 11/24 | -201,386.16 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `6` across `2` active days
- Trades with positive `peak_pts > 0` that ended negative: **`3`** (of which `≥+5%`: **`2`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`1`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-24 | 4 | +18,631.08 | +34,148.74 | net_rs |
| 2026-12-28 | 2 | -19,246.26 | +221.98 | net_rs |

### 2026-12-28 Trades (2 closes, day close `-19,246.26`, closed peak `+221.98`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
