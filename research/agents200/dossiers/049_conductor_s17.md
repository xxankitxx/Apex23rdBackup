# Agent 049 Evidence Dossier — `conductor_s17`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Earlier Summit
- **Code pointer**: `apex/engine/conductor.py AdaptiveConductor._summit_admit and apex/engine/summit.py rules_for`
- **Exact mechanic (Doc 209/choices)**: S17 retains the earlier Summit rule set and late sale without the subsequent breakout rest addition. Policy tag s17.
- **Prior candidate hypothesis (treat as unverified)**: Compare repeat failed noise breaks with new extremes before considering any re-entry decision. Use the failed band as the reference in a separate copy. | Risk: A valid second breakout can begin near the failed level. | Check: Reject if same-level retries are no worse than new extremes or the re-entry distinction loses net.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `12 of 22`, losing days `2 of 5`, avg `-1.06`, ex-best2 `-3.20`, cause: Leader: 9 trades, 7 lost, -59 %, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +1,264,846.62 | +1,351,567.75 | +86,721.13 | +28,107.70 | +12,248.16 | 29/15/1 | +771,296.54 | -96,610.59 | 247 (152/95/0, 38.5%) | 24 | 94/206 | 2026-11-17 (+317,158.88) / 2026-12-22 (-38,990.87) |
| Early 22d (≤20 Nov) | 22 | +976,924.97 | +1,025,121.50 | +48,196.53 | +44,405.68 | +16,965.34 | 17/5/0 | +483,374.89 | -49,143.17 | 131 (90/41/0, 31.3%) | 13 | 45/114 | 2026-11-17 (+317,158.88) / 2026-11-03 (-26,709.47) |
| Later 23d (≥23 Nov) | 23 | +287,921.65 | +326,446.25 | +38,524.60 | +12,518.33 | +280.65 | 12/10/1 | +102,610.89 | -96,610.59 | 116 (62/54/0, 46.6%) | 11 | 49/92 | 2026-12-08 (+96,494.10) / 2026-12-22 (-38,990.87) |
| 21–24 Dec | 4 | -64,986.30 | -61,610.25 | +3,376.05 | -16,246.58 | -11,642.26 | 0/4/0 | -54,908.18 | -64,986.30 | 14 (5/9/0, 64.3%) | 0 | 10/5 | 2026-12-23 (-2,710.91) / 2026-12-22 (-38,990.87) |
| Strict whole | 32 | +675,057.96 | +727,775.75 | +52,717.79 | +21,095.56 | +691.53 | 18/13/1 | +261,404.98 | -84,773.37 | 158 (89/69/0, 43.7%) | 17 | 64/127 | 2026-11-17 (+317,158.88) / 2026-12-22 (-38,990.87) |
- Defective 19 Oct (excluded above): `+74,203.24`, closes `11`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 46, 'touch/sweep': 54, 'touch/touch': 53, 'sweep/sweep': 94}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+1,351,567.75` → after-fee `+1,264,846.62` (fees `+86,721.13`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+28,107.70` vs `conductor` `+23,239.34`, vs `futures_only` `+25,016.52`, vs `random_entry` `+31,974.77`
- Daily Pearson corr: vs `conductor` `0.191`, vs `futures_only` `0.231`, vs `random_entry` `-0.140`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `trial_summit` (98.8%, 244/247 vs 244), `trial_plan_pressure` (98.8%, 244/247 vs 244), `trial_entry` (94.8%, 237/247 vs 240), `conductor_y23` (94.8%, 237/247 vs 240), `conductor_alpha` (58.7%, 203/247 vs 302), `conductor_rg` (58.0%, 217/247 vs 344)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 38 | 26.3% | +14,710.99 | +387.13 | +11,445.01 |
| `COUNCIL STALL_LOCK` | 28 | 100.0% | +179,240.52 | +6,401.45 | +8,203.23 |
| `COUNCIL SL` | 24 | 0.0% | -597,517.54 | -24,896.56 | +9,495.04 |
| `COUNCIL BE_LOCK` | 23 | 100.0% | +110,892.54 | +4,821.41 | +10,852.46 |
| `COUNCIL STALL` | 19 | 42.1% | -13,615.51 | -716.61 | +5,477.51 |
| `TIME (max hold 30 min)` | 15 | 60.0% | +29,272.73 | +1,951.52 | +4,299.77 |
| `SUMMIT take: +3 % from minute 5 on a trade entered from 14:00` | 12 | 100.0% | +88,136.35 | +7,344.70 | +4,972.90 |
| `COUNCIL TIME` | 8 | 100.0% | +310,734.40 | +38,841.80 | +4,379.10 |
| `COUNCIL TP` | 7 | 100.0% | +575,414.61 | +82,202.09 | +3,761.39 |
| `TARGET (premium +20.1 %)` | 4 | 100.0% | +70,964.23 | +17,741.06 | +1,247.52 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 4 | 0.0% | -44,623.49 | -11,155.87 | +1,128.74 |
| `STOP (premium -10.3 %)` | 3 | 0.0% | -28,557.87 | -9,519.29 | +750.87 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 34 | 82 | 51/31 | +568,427.02 | +352,211.90 | 9 | +341,987.53 |
| `COMPRESSION` | 26 | 41 | 22/19 | +50,523.94 | -46,060.33 | 2 | -108,168.20 |
| `RANGE` | 30 | 40 | 27/13 | +267,064.98 | +157,189.37 | 4 | +244,846.15 |
| `UNCERTAIN` | 21 | 35 | 19/16 | +14,995.84 | -21,320.05 | 3 | +31,155.54 |
| `WARMING` | 25 | 33 | 25/8 | +340,478.15 | +212,938.10 | 4 | +186,340.22 |
| `BREAKOUT` | 7 | 8 | 4/4 | +11,324.73 | -72,697.34 | 1 | -33,518.18 |
| `EXHAUSTION` | 7 | 8 | 4/4 | +12,018.99 | -5,830.28 | 1 | +12,401.93 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 125t, 63%W, +698,733.76, `PE`: 122t, 60%W, +566,112.86
- **Month**: `2026-10`: 57t, 70%W, +400,653.73 (fees +22,551.52), `2026-11`: 102t, 70%W, +786,237.24 (fees +35,310.76), `2026-12`: 88t, 47%W, +77,955.65 (fees +28,858.85)
- **Entry IST**: `09:15-09:44`: 49t, 71%W, +377,689.87, `09:45-10:29`: 53t, 49%W, +94,431.82, `10:30-11:59`: 51t, 51%W, +123,975.95, `12:00-13:59`: 76t, 66%W, +628,314.37, `14:00-14:59`: 18t, 83%W, +40,434.61
- **Hold sec**: `<30s`: 4t, 75%W, +4,286.23, `30-119s`: 25t, 20%W, -342,283.99, `120-599s`: 103t, 62%W, +460,801.59, `600-1799s`: 87t, 71%W, +1,012,708.27, `>=1800s`: 28t, 64%W, +129,334.52

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-09 `25000PE` 409.0s `COUNCIL TP` `+121,766.45`; 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+86,551.76`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+85,981.51`; 2026-11-09 `24900CE` 235.0s `COUNCIL TP` `+84,022.07`
**Losers**: 2026-11-09 `24900CE` 66.0s `COUNCIL SL` `-51,087.11`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-44,707.90`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-08 `26000CE` 34.0s `COUNCIL SL` `-40,305.56`; 2026-11-09 `25050PE` 34.0s `COUNCIL SL` `-32,934.92`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +1,264,833.65 | +1,093,407.83 | -171,425.82 | 12 | 1 | 0/0 | -169,749.22 | -69,815.42 | -101,610.40 | 0/0 | -197,168.41 |
| `failed_followthrough` | early | 22 | +976,924.97 | +820,593.88 | -156,331.09 | 7 | 2 | 0/0 | -154,274.91 | -56,370.03 | -99,961.06 | 0/0 | -163,896.74 |
| `failed_followthrough` | later | 23 | +287,908.68 | +272,813.95 | -15,094.73 | 5 | -1 | 0/0 | -15,474.31 | -13,445.39 | -1,649.34 | 0/0 | -40,837.32 |
| `failed_followthrough` | strict | 32 | +675,044.99 | +552,193.47 | -122,851.52 | 8 | -1 | 0/0 | -121,343.38 | -24,662.33 | -98,189.19 | 0/0 | -148,594.11 |
| `failed_thrust` | all | 45 | +1,264,833.65 | +1,178,848.92 | -85,984.73 | -8 | -1 | 1/0 | -73,766.44 | -95,709.05 | +9,724.32 | 8/10 | -103,952.10 |
| `failed_thrust` | early | 22 | +976,924.97 | +967,674.45 | -9,250.52 | -4 | 1 | 0/0 | -4,231.63 | -10,702.60 | +1,452.08 | 4/5 | -24,819.10 |
| `failed_thrust` | later | 23 | +287,908.68 | +211,174.47 | -76,734.21 | -4 | -2 | 1/0 | -69,534.81 | -85,006.45 | +8,272.24 | 4/5 | -94,701.58 |
| `failed_thrust` | strict | 32 | +675,044.99 | +568,745.48 | -106,299.51 | -4 | -1 | 1/0 | -97,903.64 | -113,164.97 | +6,865.46 | 4/8 | -118,197.49 |
| `premium_refusal` | all | 45 | +1,264,833.65 | +1,227,794.93 | -37,038.72 | 0 | 0 | 0/0 | -35,538.65 | -36,718.73 | -319.99 | 0/2 | -37,038.72 |
| `premium_refusal` | early | 22 | +976,924.97 | +939,886.25 | -37,038.72 | 0 | 0 | 0/0 | -35,538.65 | -36,718.73 | -319.99 | 0/2 | -37,038.72 |
| `premium_refusal` | later | 23 | +287,908.68 | +287,908.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +675,044.99 | +675,044.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +1,264,833.65 | +1,264,833.65 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +976,924.97 | +976,924.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +287,908.68 | +287,908.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +675,044.99 | +675,044.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +1,264,833.65 | +1,192,869.55 | -71,964.10 | -19 | -2 | 0/0 | -48,110.69 | -58,331.30 | -13,632.80 | 19/23 | -98,529.41 |
| `trend_conflict` | early | 22 | +976,924.97 | +955,592.42 | -21,332.55 | -8 | 0 | 0/0 | -11,099.89 | -7,422.01 | -13,910.54 | 8/10 | -47,176.58 |
| `trend_conflict` | later | 23 | +287,908.68 | +237,277.13 | -50,631.55 | -11 | -2 | 0/0 | -37,010.80 | -50,909.29 | +277.74 | 11/13 | -77,196.86 |
| `trend_conflict` | strict | 32 | +675,044.99 | +627,582.47 | -47,462.52 | -14 | -2 | 0/0 | -32,005.34 | -47,449.82 | -12.70 | 14/15 | -74,027.83 |
| `unconfirmed_recovery` | all | 45 | +1,264,833.65 | +944,918.12 | -319,915.53 | -18 | 7 | 2/0 | -284,254.06 | -317,932.98 | -1,982.55 | 18/40 | -336,929.62 |
| `unconfirmed_recovery` | early | 22 | +976,924.97 | +826,653.82 | -150,271.15 | -9 | 3 | 0/0 | -133,500.51 | -126,956.50 | -23,314.65 | 9/18 | -163,506.33 |
| `unconfirmed_recovery` | later | 23 | +287,908.68 | +118,264.30 | -169,644.38 | -9 | 4 | 2/0 | -150,753.55 | -190,976.48 | +21,332.10 | 9/22 | -186,658.47 |
| `unconfirmed_recovery` | strict | 32 | +675,044.99 | +481,962.75 | -193,082.24 | -13 | 6 | 2/0 | -170,888.09 | -216,686.05 | +23,603.81 | 13/25 | -210,096.33 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `24` across `6` active days
- Trades with positive `peak_pts > 0` that ended negative: **`13`** (of which `≥+5%`: **`5`**, `≥+10%`: **`2`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`2`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-18 | 5 | +4,585.75 | +6,909.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | -14,446.25 | +11,456.25 | pnl_rs(gross) |
| 2026-12-22 | 6 | -34,411.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | +5,083.38 | +8,273.40 | net_rs |
| 2026-12-24 | 4 | +18,631.08 | +34,148.74 | net_rs |
| 2026-12-28 | 2 | -19,246.26 | +221.98 | net_rs |

### 2026-12-28 Trades (2 closes, day close `-19,246.26`, closed peak `+221.98`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
