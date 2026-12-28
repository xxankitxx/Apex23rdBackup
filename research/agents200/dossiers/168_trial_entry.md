# Agent 168 Evidence Dossier — `trial_entry`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Advanced entry
- **Code pointer**: `apex/engine/summit_policy.py ManagedSummit._check and apex/engine/summit_entry.py decision`
- **Exact mechanic (Doc 209/choices)**: At least two adverse peer votes, weak completed three-minute paths and reversal or absorption can veto a purchase unless the runner safeguard holds. Policy tag summit.
- **Prior candidate hypothesis (treat as unverified)**: Separate peer votes sharing financial stocks. Estimate a residual basket vote after removing the overlapping component and keep all original numerical requirements. | Risk: Lower effective coverage can make the model fall back more often. | Check: Reject if incremental decisions lose net or the share of missing-evidence fallbacks rises without a paid benefit.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `10 of 17`, losing days `2 of 4`, avg `-1.56`, ex-best2 `-4.49`, cause: Leader: 6 trades, 5 lost, -56 %, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +1,035,424.29 | +1,117,382.50 | +81,958.21 | +23,009.43 | +5,979.45 | 28/16/1 | +555,536.92 | -126,777.54 | 240 (145/95/0, 39.6%) | 23 | 92/199 | 2026-11-17 (+317,158.88) / 2026-12-22 (-38,990.87) |
| Early 22d (≤20 Nov) | 22 | +780,896.96 | +825,435.00 | +44,538.04 | +35,495.32 | +12,684.80 | 17/5/0 | +301,009.59 | -49,143.17 | 127 (85/42/0, 33.1%) | 12 | 45/109 | 2026-11-17 (+317,158.88) / 2026-11-03 (-26,709.47) |
| Later 23d (≥23 Nov) | 23 | +254,527.33 | +291,947.50 | +37,420.17 | +11,066.41 | +0.00 | 11/11/1 | +69,216.57 | -126,777.54 | 113 (60/53/0, 46.9%) | 11 | 47/90 | 2026-12-08 (+96,494.10) / 2026-12-22 (-38,990.87) |
| 21–24 Dec | 4 | -64,986.30 | -61,610.25 | +3,376.05 | -16,246.58 | -11,642.26 | 0/4/0 | -54,908.18 | -64,986.30 | 14 (5/9/0, 64.3%) | 0 | 10/5 | 2026-12-23 (-2,710.91) / 2026-12-22 (-38,990.87) |
| Strict whole | 32 | +625,563.83 | +677,072.50 | +51,508.67 | +19,548.87 | +293.88 | 17/14/1 | +211,910.85 | -97,595.26 | 155 (87/68/0, 43.9%) | 17 | 63/123 | 2026-11-17 (+317,158.88) / 2026-12-22 (-38,990.87) |
- Defective 19 Oct (excluded above): `+74,203.24`, closes `11`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 45, 'touch/sweep': 52, 'touch/touch': 51, 'sweep/sweep': 92}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+1,117,382.50` → after-fee `+1,035,424.29` (fees `+81,958.21`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+23,009.43` vs `conductor` `+18,141.07`, vs `futures_only` `+19,918.25`, vs `random_entry` `+26,876.50`
- Daily Pearson corr: vs `conductor` `0.214`, vs `futures_only` `0.242`, vs `random_entry` `-0.134`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_y23` (100.0%, 240/240 vs 240), `trial_summit` (96.0%, 237/240 vs 244), `trial_plan_pressure` (96.0%, 237/240 vs 244), `conductor_s17` (94.8%, 237/240 vs 247), `conductor_rg` (57.8%, 214/240 vs 344), `conductor_four` (57.8%, 214/240 vs 344)

## 2b. Full-Engine Account Table (Doc 205/208, 45 non-defect days)
- Net: `+1,035,424.29`, Trades: `240` (`145W/95L`), Fees: `+81,958.21`, ≥20%: `23`
- Total `surrenderedFromPositivePeak` across all days: `+0.00` (0 days gave back from positive booked peak)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 37 | 24.3% | -1,419.06 | -38.35 | +11,097.56 |
| `COUNCIL STALL_LOCK` | 27 | 100.0% | +171,456.15 | +6,350.23 | +7,891.85 |
| `COUNCIL SL` | 25 | 0.0% | -555,686.45 | -22,227.46 | +8,867.45 |
| `COUNCIL BE_LOCK` | 24 | 100.0% | +108,792.37 | +4,533.02 | +10,862.88 |
| `COUNCIL STALL` | 20 | 40.0% | -18,317.79 | -915.89 | +5,792.29 |
| `TIME (max hold 30 min)` | 13 | 69.2% | +31,083.33 | +2,391.03 | +3,626.67 |
| `SUMMIT take: +3 % from minute 5 on a trade entered from 14:00` | 10 | 100.0% | +65,772.38 | +6,577.24 | +4,323.62 |
| `COUNCIL TIME` | 8 | 100.0% | +304,068.29 | +38,008.54 | +4,060.96 |
| `COUNCIL TP` | 6 | 100.0% | +418,262.28 | +69,710.38 | +2,758.97 |
| `TARGET (premium +20.1 %)` | 4 | 100.0% | +70,964.23 | +17,741.06 | +1,247.52 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 4 | 0.0% | -44,623.49 | -11,155.87 | +1,128.74 |
| `STOP (premium -10.3 %)` | 3 | 0.0% | -28,557.87 | -9,519.29 | +750.87 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 34 | 80 | 49/31 | +446,824.53 | +230,609.41 | 9 | +346,191.52 |
| `COMPRESSION` | 25 | 40 | 22/18 | +48,641.29 | -47,942.98 | 2 | -104,708.82 |
| `RANGE` | 30 | 40 | 27/13 | +297,848.59 | +187,972.98 | 4 | +244,889.37 |
| `UNCERTAIN` | 22 | 33 | 16/17 | -13,187.51 | -49,503.40 | 3 | -8,195.91 |
| `WARMING` | 25 | 33 | 25/8 | +333,812.04 | +206,271.99 | 4 | +186,340.22 |
| `BREAKOUT` | 6 | 7 | 3/4 | -72,697.34 | -87,413.67 | 0 | -33,518.18 |
| `EXHAUSTION` | 6 | 7 | 3/4 | -5,830.28 | -22,893.91 | 1 | -5,447.34 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 118t, 62%W, +539,044.65, `PE`: 122t, 59%W, +496,379.64
- **Month**: `2026-10`: 57t, 70%W, +397,536.26 (fees +22,516.49), `2026-11`: 97t, 68%W, +593,552.49 (fees +31,364.01), `2026-12`: 86t, 45%W, +44,335.54 (fees +28,077.71)
- **Entry IST**: `09:15-09:44`: 49t, 71%W, +377,689.87, `09:45-10:29`: 52t, 48%W, +72,306.35, `10:30-11:59`: 49t, 47%W, -4,877.33, `12:00-13:59`: 74t, 66%W, +541,494.37, `14:00-14:59`: 16t, 81%W, +48,811.03
- **Hold sec**: `<30s`: 4t, 75%W, -1,835.36, `30-119s`: 26t, 19%W, -306,304.19, `120-599s`: 98t, 60%W, +245,118.11, `600-1799s`: 86t, 70%W, +967,300.61, `>=1800s`: 26t, 69%W, +131,145.12

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+86,551.76`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+85,981.51`; 2026-10-26 `22450CE` 705.0s `COUNCIL FWD_TRAIL` `+82,349.56`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+79,298.35`
**Losers**: 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-44,707.90`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-08 `26000CE` 34.0s `COUNCIL SL` `-40,305.56`; 2026-12-01 `25950PE` 174.0s `COUNCIL SL` `-31,896.60`; 2026-12-08 `26050PE` 17.8s `STOP (premium -10.4 %)` `-31,728.61`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +1,035,411.32 | +864,685.57 | -170,725.75 | 12 | 0 | 0/0 | -169,113.79 | -69,815.42 | -100,910.33 | 0/0 | -196,468.34 |
| `failed_followthrough` | early | 22 | +780,896.96 | +627,276.64 | -153,620.32 | 7 | 2 | 0/0 | -151,627.89 | -56,370.03 | -97,250.29 | 0/0 | -161,185.97 |
| `failed_followthrough` | later | 23 | +254,514.36 | +237,408.93 | -17,105.43 | 5 | -2 | 0/0 | -17,485.90 | -13,445.39 | -3,660.04 | 0/0 | -42,848.02 |
| `failed_followthrough` | strict | 32 | +625,550.86 | +500,688.64 | -124,862.22 | 8 | -2 | 0/0 | -123,354.97 | -24,662.33 | -100,199.89 | 0/0 | -150,604.81 |
| `failed_thrust` | all | 45 | +1,035,411.32 | +951,412.92 | -83,998.40 | -8 | -1 | 1/0 | -71,837.44 | -95,709.05 | +11,710.65 | 8/10 | -101,965.77 |
| `failed_thrust` | early | 22 | +780,896.96 | +771,646.44 | -9,250.52 | -4 | 1 | 0/0 | -4,231.63 | -10,702.60 | +1,452.08 | 4/5 | -24,819.10 |
| `failed_thrust` | later | 23 | +254,514.36 | +179,766.48 | -74,747.88 | -4 | -2 | 1/0 | -67,605.81 | -85,006.45 | +10,258.57 | 4/5 | -92,715.25 |
| `failed_thrust` | strict | 32 | +625,550.86 | +521,237.68 | -104,313.18 | -4 | -1 | 1/0 | -95,974.64 | -113,164.97 | +8,851.79 | 4/8 | -116,211.16 |
| `premium_refusal` | all | 45 | +1,035,411.32 | +998,372.60 | -37,038.72 | 0 | 0 | 0/0 | -35,538.65 | -36,718.73 | -319.99 | 0/2 | -37,038.72 |
| `premium_refusal` | early | 22 | +780,896.96 | +743,858.24 | -37,038.72 | 0 | 0 | 0/0 | -35,538.65 | -36,718.73 | -319.99 | 0/2 | -37,038.72 |
| `premium_refusal` | later | 23 | +254,514.36 | +254,514.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +625,550.86 | +625,550.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +1,035,411.32 | +1,035,411.32 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +780,896.96 | +780,896.96 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +254,514.36 | +254,514.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +625,550.86 | +625,550.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +1,035,411.32 | +1,010,441.58 | -24,969.74 | -18 | -2 | 0/0 | -3,621.93 | -43,879.42 | +18,909.68 | 18/22 | -51,535.05 |
| `trend_conflict` | early | 22 | +780,896.96 | +806,398.15 | +25,501.19 | -8 | 0 | 0/0 | +33,872.12 | +7,255.66 | +18,245.53 | 8/9 | -342.84 |
| `trend_conflict` | later | 23 | +254,514.36 | +204,043.43 | -50,470.93 | -10 | -2 | 0/0 | -37,494.05 | -51,135.08 | +664.15 | 10/13 | -77,036.24 |
| `trend_conflict` | strict | 32 | +625,550.86 | +577,862.55 | -47,688.31 | -13 | -2 | 0/0 | -32,813.24 | -47,675.61 | -12.70 | 13/15 | -74,253.62 |
| `unconfirmed_recovery` | all | 45 | +1,035,411.32 | +805,331.27 | -230,080.05 | -17 | 8 | 2/0 | -199,309.56 | -251,789.36 | +21,709.31 | 17/36 | -247,094.14 |
| `unconfirmed_recovery` | early | 22 | +780,896.96 | +701,802.88 | -79,094.08 | -9 | 4 | 0/0 | -65,011.85 | -86,230.64 | +7,136.56 | 9/16 | -92,329.26 |
| `unconfirmed_recovery` | later | 23 | +254,514.36 | +103,528.39 | -150,985.97 | -8 | 4 | 2/0 | -134,297.71 | -165,558.72 | +14,572.75 | 8/20 | -168,000.06 |
| `unconfirmed_recovery` | strict | 32 | +625,550.86 | +467,226.84 | -158,324.02 | -12 | 6 | 2/0 | -138,528.11 | -172,595.98 | +14,271.96 | 12/23 | -175,338.11 |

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
