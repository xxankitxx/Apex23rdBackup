# Agent 051 Evidence Dossier — `conductor_ts`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Leader swap
- **Code pointer**: `apex/engine/conductor.py LEADER_SWAP and shadow_members`
- **Exact mechanic (Doc 209/choices)**: The eligible leader row can be replaced with ts_c20_9y. If already selected, the pool is unchanged. Policy tag ts.
- **Prior candidate hypothesis (treat as unverified)**: Compare the expiry target with a version that requires a full-size bid at the 60% line. Keep the normal stall branch identical. | Risk: Thin depth can defer a profitable sale. | Check: Reject if matched expiry exits lose net or the experiment counts dates with no leader difference as successes.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `153 of 262`, losing days `16 of 26`, avg `+0.59`, ex-best2 `-0.04`, cause: ts_c20_9y became the live Leader on 2 Dec, so the swap swaps nothing, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +223,364.20 | +348,253.75 | +124,889.55 | +4,963.65 | -5,458.35 | 19/25/1 | -97,175.41 | -350,476.69 | 425 (218/207/0, 48.7%) | 30 | 174/329 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
| Early 22d (≤20 Nov) | 22 | +526,658.92 | +593,560.50 | +66,901.58 | +23,939.04 | +9,035.67 | 13/9/0 | +206,119.31 | -45,923.04 | 208 (123/85/0, 40.9%) | 16 | 73/175 | 2026-11-17 (+212,308.72) / 2026-10-22 (-24,742.35) |
| Later 23d (≥23 Nov) | 23 | -303,294.72 | -245,306.75 | +57,987.97 | -13,186.73 | -13,712.51 | 6/16/1 | -382,720.60 | -350,476.69 | 217 (95/122/0, 56.2%) | 14 | 101/154 | 2026-12-01 (+43,868.99) / 2026-12-22 (-74,962.64) |
| 21–24 Dec | 4 | -106,354.51 | -98,803.25 | +7,551.26 | -26,588.63 | -24,450.72 | 1/3/0 | -103,564.89 | -123,864.09 | 37 (14/23/0, 62.2%) | 2 | 24/14 | 2026-12-24 (+17,509.58) / 2026-12-22 (-74,962.64) |
| Strict whole | 32 | -56,115.57 | +25,268.75 | +81,384.32 | -1,753.61 | -10,093.43 | 9/22/1 | -315,966.64 | -329,736.49 | 293 (140/153/0, 52.2%) | 21 | 133/213 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
- Defective 19 Oct (excluded above): `+195,042.50`, closes `15`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 93, 'touch/sweep': 80, 'sweep/sweep': 174, 'touch/touch': 78}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+348,253.75` → after-fee `+223,364.20` (fees `+124,889.55`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,963.65` vs `conductor` `+95.29`, vs `futures_only` `+1,872.47`, vs `random_entry` `+8,830.72`
- Daily Pearson corr: vs `conductor` `0.395`, vs `futures_only` `0.162`, vs `random_entry` `-0.164`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_rt` (100.0%, 425/425 vs 425), `conductor_m` (100.0%, 425/425 vs 425), `conductor_f2` (100.0%, 425/425 vs 425), `conductor_alt` (100.0%, 425/425 vs 425), `conductor_xs` (96.0%, 409/425 vs 410), `conductor_f8` (95.9%, 423/425 vs 439)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 83 | 16.9% | -385,918.61 | -4,649.62 | +21,538.36 |
| `COUNCIL BE_LOCK` | 58 | 98.3% | +207,708.54 | +3,581.18 | +20,090.46 |
| `COUNCIL SL` | 57 | 0.0% | -1,044,622.09 | -18,326.70 | +17,020.84 |
| `COUNCIL STALL_LOCK` | 49 | 100.0% | +300,842.03 | +6,139.63 | +14,069.97 |
| `COUNCIL STALL` | 27 | 44.4% | -11,441.27 | -423.75 | +7,034.27 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +33,215.58 | +1,444.16 | +6,258.92 |
| `COUNCIL TIME` | 12 | 100.0% | +337,198.92 | +28,099.91 | +4,961.08 |
| `COUNCIL TP` | 10 | 100.0% | +596,378.05 | +59,637.80 | +3,987.95 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -51,244.68 | -10,248.94 | +1,288.93 |
| `STOP (premium -10.2 %)` | 5 | 0.0% | -49,134.48 | -9,826.90 | +1,196.98 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -51,566.26 | -10,313.25 | +1,318.01 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +84,816.90 | +16,963.38 | +1,496.60 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 41 | 137 | 73/64 | +218,621.94 | +25,663.85 | 10 | +132,337.72 |
| `COMPRESSION` | 32 | 73 | 37/36 | +28,865.20 | -67,719.07 | 4 | -153,281.97 |
| `RANGE` | 33 | 68 | 35/33 | -6,116.10 | -66,254.01 | 7 | -6,915.84 |
| `UNCERTAIN` | 22 | 65 | 29/36 | -107,036.16 | -141,723.98 | 4 | -48,645.44 |
| `WARMING` | 28 | 49 | 29/20 | +200,888.06 | +87,345.13 | 3 | +59,361.64 |
| `BREAKOUT` | 10 | 14 | 6/8 | -104,888.91 | -142,300.62 | 1 | -38,278.19 |
| `EXHAUSTION` | 10 | 12 | 4/8 | -21,993.63 | -39,057.26 | 1 | -15,717.29 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 205t, 56%W, +328,122.75, `PE`: 220t, 47%W, -104,758.55
- **Month**: `2026-10`: 85t, 55%W, +155,563.77 (fees +29,276.73), `2026-11`: 173t, 57%W, +355,268.82 (fees +50,490.43), `2026-12`: 167t, 44%W, -287,468.39 (fees +45,122.39)
- **Entry IST**: `09:15-09:44`: 64t, 58%W, +249,515.00, `09:45-10:29`: 91t, 42%W, -76,989.87, `10:30-11:59`: 89t, 48%W, -121,898.10, `12:00-13:59`: 131t, 58%W, +409,261.80, `14:00-14:59`: 50t, 48%W, -236,524.63
- **Hold sec**: `<30s`: 6t, 50%W, -35,308.12, `30-119s`: 51t, 22%W, -467,525.95, `120-599s`: 180t, 50%W, -150,780.50, `600-1799s`: 151t, 60%W, +778,452.15, `>=1800s`: 37t, 65%W, +98,526.62

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,999.35`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-40,284.69`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-40,030.53`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +208,340.40 | +111,185.33 | -97,155.07 | 16 | -1 | 1/0 | -96,181.45 | +8,180.77 | -105,335.84 | 0/0 | -119,202.92 |
| `failed_followthrough` | early | 22 | +526,658.92 | +428,020.63 | -98,638.29 | 10 | -1 | 1/0 | -96,461.26 | -10,558.44 | -88,079.85 | 0/0 | -120,686.14 |
| `failed_followthrough` | later | 22 | -318,318.52 | -316,835.30 | +1,483.22 | 6 | 0 | 0/0 | +279.81 | +18,739.21 | -17,255.99 | 0/0 | -12,205.44 |
| `failed_followthrough` | strict | 31 | -71,139.37 | -154,887.77 | -83,748.40 | 12 | 0 | 0/0 | -83,037.14 | +2,562.57 | -86,310.97 | 0/0 | -97,437.06 |
| `failed_thrust` | all | 44 | +208,340.40 | +302,069.72 | +93,729.32 | -16 | -3 | 0/0 | +104,558.35 | +76,551.36 | +17,177.96 | 16/10 | +65,835.66 |
| `failed_thrust` | early | 22 | +526,658.92 | +574,248.90 | +47,589.98 | -10 | -1 | 0/0 | +55,098.45 | +36,764.06 | +10,825.92 | 10/6 | +19,696.32 |
| `failed_thrust` | later | 22 | -318,318.52 | -272,179.18 | +46,139.34 | -6 | -2 | 0/0 | +49,459.90 | +39,787.30 | +6,352.04 | 6/4 | +25,389.96 |
| `failed_thrust` | strict | 31 | -71,139.37 | -24,337.38 | +46,801.99 | -11 | -2 | 0/0 | +55,116.95 | +36,219.70 | +10,582.29 | 11/8 | +26,981.13 |
| `premium_refusal` | all | 44 | +208,340.40 | +173,095.40 | -35,245.00 | 0 | 1 | 0/0 | -33,455.07 | -32,945.16 | -2,299.84 | 0/2 | -35,245.00 |
| `premium_refusal` | early | 22 | +526,658.92 | +491,413.92 | -35,245.00 | 0 | 1 | 0/0 | -33,455.07 | -32,945.16 | -2,299.84 | 0/2 | -35,245.00 |
| `premium_refusal` | later | 22 | -318,318.52 | -318,318.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -71,139.37 | -71,139.37 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +208,340.40 | +208,340.40 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +526,658.92 | +526,658.92 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -318,318.52 | -318,318.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -71,139.37 | -71,139.37 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +208,340.40 | +343,992.59 | +135,652.19 | -37 | -1 | 1/0 | +163,148.98 | +117,275.22 | +18,376.97 | 37/25 | +115,831.33 |
| `trend_conflict` | early | 22 | +526,658.92 | +618,352.62 | +91,693.70 | -18 | 0 | 1/0 | +104,957.67 | +70,147.80 | +21,545.90 | 18/13 | +71,872.84 |
| `trend_conflict` | later | 22 | -318,318.52 | -274,360.03 | +43,958.49 | -19 | -1 | 0/0 | +58,191.31 | +47,127.42 | -3,168.93 | 19/12 | +25,459.85 |
| `trend_conflict` | strict | 31 | -71,139.37 | +11,928.78 | +83,068.15 | -27 | -1 | 1/0 | +103,099.61 | +72,843.17 | +10,224.98 | 27/17 | +63,247.29 |
| `unconfirmed_recovery` | all | 44 | +208,340.40 | +143,353.51 | -64,986.89 | -38 | 4 | 2/0 | -27,329.93 | -84,370.34 | +19,383.45 | 38/42 | -89,580.54 |
| `unconfirmed_recovery` | early | 22 | +526,658.92 | +462,529.22 | -64,129.70 | -20 | 2 | 1/0 | -41,437.33 | -92,896.88 | +28,767.18 | 20/25 | -87,197.03 |
| `unconfirmed_recovery` | later | 22 | -318,318.52 | -319,175.71 | -857.19 | -18 | 2 | 1/0 | +14,107.40 | +8,526.54 | -9,383.73 | 18/17 | -25,450.84 |
| `unconfirmed_recovery` | strict | 31 | -71,139.37 | -63,636.19 | +7,503.18 | -27 | 1 | 2/0 | +30,239.74 | +5,635.04 | +1,868.14 | 27/24 | -17,090.47 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `162` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`79`** (of which `≥+5%`: **`34`**, `≥+10%`: **`8`**, `≥+15%`: **`4`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 19 | -63,355.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 7 | -24,563.98 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+17,191.11`, closed peak `+17,191.11`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-22,062.04**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
