# Agent 023 Evidence Dossier — `conductor_d1`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Pre-expiry additions
- **Code pointer**: `apex/engine/conductor.py EXTRA_POOL and shadow_members`
- **Exact mechanic (Doc 209/choices)**: The pre-expiry account can append thr_sis and thr_hw to the pool. Policy tag prexp.
- **Prior candidate hypothesis (treat as unverified)**: When both thrusts coincide, compare heavyweight breadth excluding shared financial exposure and select the cheaper eligible full-size offer on independent confirmation. | Risk: Requiring independence can discard a genuine sector lead. | Check: Reject if these collisions do not occur or if the new selection loses on the same collision dates.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `198 of 335`, losing days `21 of 28`, avg `-0.70`, ex-best2 `-1.21`, cause: Added thrust books lose before costs, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +100,399.32 | +255,414.25 | +155,014.93 | +2,231.10 | -1,158.13 | 19/25/1 | -220,140.29 | -343,072.18 | 548 (289/259/0, 47.3%) | 36 | 234/412 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
| Early 22d (≤20 Nov) | 22 | +396,289.53 | +483,164.50 | +86,874.97 | +18,013.16 | +4,185.35 | 12/10/0 | +75,749.92 | -45,923.04 | 285 (168/117/0, 41.1%) | 19 | 106/237 | 2026-11-17 (+212,308.72) / 2026-10-22 (-24,742.35) |
| Later 23d (≥23 Nov) | 23 | -295,890.21 | -227,750.25 | +68,139.96 | -12,864.79 | -13,712.51 | 7/15/1 | -375,316.09 | -343,072.18 | 263 (121/142/0, 54.0%) | 17 | 128/175 | 2026-12-01 (+43,868.99) / 2026-12-22 (-74,962.64) |
| 21–24 Dec | 4 | -144,465.50 | -134,228.25 | +10,237.25 | -36,116.38 | -43,506.22 | 1/3/0 | -141,675.88 | -161,975.08 | 53 (21/32/0, 60.4%) | 2 | 34/21 | 2026-12-24 (+17,509.58) / 2026-12-22 (-74,962.64) |
| Strict whole | 32 | -79,910.89 | +20,952.75 | +100,863.64 | -2,497.22 | -8,705.17 | 11/20/1 | -338,357.38 | -322,331.98 | 373 (189/184/0, 49.3%) | 25 | 174/259 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
- Defective 19 Oct (excluded above): `+195,042.50`, closes `15`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 117, 'touch/sweep': 99, 'sweep/sweep': 234, 'touch/touch': 98}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+255,414.25` → after-fee `+100,399.32` (fees `+155,014.93`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+2,231.10` vs `conductor` `-2,637.26`, vs `futures_only` `-860.08`, vs `random_entry` `+6,098.16`
- Daily Pearson corr: vs `conductor` `0.347`, vs `futures_only` `0.172`, vs `random_entry` `-0.098`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (74.4%, 415/548 vs 425), `conductor_rt` (74.4%, 415/548 vs 425), `conductor_m` (74.4%, 415/548 vs 425), `conductor_f2` (74.4%, 415/548 vs 425), `conductor_alt` (74.4%, 415/548 vs 425), `conductor_f8` (72.3%, 414/548 vs 439)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 104 | 14.4% | -587,719.96 | -5,651.15 | +26,750.46 |
| `COUNCIL STALL_LOCK` | 85 | 100.0% | +532,520.49 | +6,264.95 | +23,723.51 |
| `COUNCIL BE_LOCK` | 80 | 95.0% | +224,954.03 | +2,811.93 | +26,066.22 |
| `COUNCIL SL` | 78 | 0.0% | -1,320,766.68 | -16,932.91 | +21,582.43 |
| `COUNCIL STALL` | 26 | 42.3% | -13,592.47 | -522.79 | +6,471.72 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +33,012.60 | +1,435.33 | +6,120.65 |
| `COUNCIL TIME` | 13 | 92.3% | +331,365.15 | +25,489.63 | +5,182.10 |
| `TAKEOVER by ts_c20_9y` | 12 | 66.7% | +32,575.85 | +2,714.65 | +2,826.40 |
| `COUNCIL TP` | 10 | 100.0% | +596,378.05 | +59,637.80 | +3,987.95 |
| `STOP (premium -10.1 %)` | 6 | 0.0% | -68,865.57 | -11,477.59 | +1,701.07 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -51,244.68 | -10,248.94 | +1,288.93 |
| `STOP (premium -10.2 %)` | 5 | 0.0% | -49,134.48 | -9,826.90 | +1,196.98 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 42 | 158 | 86/72 | +239,037.82 | +46,079.73 | 12 | +187,728.14 |
| `COMPRESSION` | 32 | 97 | 53/44 | +35,686.57 | -60,897.70 | 5 | -129,309.70 |
| `RANGE` | 34 | 97 | 51/46 | -82,845.80 | -142,983.71 | 8 | -25,564.26 |
| `UNCERTAIN` | 27 | 81 | 37/44 | -103,033.38 | -137,721.20 | 5 | -80,448.77 |
| `WARMING` | 29 | 71 | 40/31 | +126,795.33 | +25,256.54 | 4 | +14,645.64 |
| `EXHAUSTION` | 15 | 20 | 9/11 | -27,550.72 | -44,614.35 | 1 | -15,997.02 |
| `BREAKOUT` | 12 | 17 | 8/9 | -102,714.30 | -140,126.01 | 1 | -45,988.72 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 262t, 58%W, +377,429.91, `PE`: 286t, 48%W, -277,030.59
- **Month**: `2026-10`: 102t, 55%W, +103,934.28 (fees +35,337.97), `2026-11`: 233t, 58%W, +276,528.92 (fees +64,402.58), `2026-12`: 213t, 46%W, -280,063.88 (fees +55,274.38)
- **Entry IST**: `09:15-09:44`: 84t, 55%W, +164,524.73, `09:45-10:29`: 112t, 45%W, -147,233.26, `10:30-11:59`: 117t, 50%W, -103,489.45, `12:00-13:59`: 167t, 60%W, +436,186.42, `14:00-14:59`: 68t, 49%W, -249,589.12
- **Hold sec**: `<30s`: 6t, 50%W, -35,308.12, `30-119s`: 63t, 25%W, -503,047.79, `120-599s`: 246t, 52%W, -253,462.14, `600-1799s`: 188t, 61%W, +790,892.12, `>=1800s`: 45t, 60%W, +101,325.25

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,999.35`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-40,284.69`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-40,030.53`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +85,375.52 | -16,560.14 | -101,935.66 | 19 | -1 | 2/0 | -102,756.69 | +2,056.55 | -103,992.21 | 0/0 | -131,516.20 |
| `failed_followthrough` | early | 22 | +396,289.53 | +321,924.75 | -74,364.78 | 12 | -2 | 1/0 | -73,815.98 | +2,445.80 | -76,810.58 | 0/0 | -103,945.32 |
| `failed_followthrough` | later | 22 | -310,914.01 | -338,484.89 | -27,570.88 | 7 | 1 | 1/0 | -28,940.71 | -389.25 | -27,181.63 | 0/0 | -41,259.54 |
| `failed_followthrough` | strict | 31 | -94,934.69 | -193,246.78 | -98,312.09 | 14 | 1 | 1/0 | -98,768.16 | +2,046.81 | -100,358.90 | 0/0 | -112,000.75 |
| `failed_thrust` | all | 44 | +85,375.52 | +151,680.94 | +66,305.42 | -17 | -2 | 1/0 | +79,288.68 | +39,483.28 | +26,822.14 | 17/13 | +34,071.46 |
| `failed_thrust` | early | 22 | +396,289.53 | +414,029.47 | +17,739.94 | -11 | 0 | 1/0 | +27,196.81 | -469.82 | +18,209.76 | 11/9 | -14,494.02 |
| `failed_thrust` | later | 22 | -310,914.01 | -262,348.53 | +48,565.48 | -6 | -2 | 0/0 | +52,091.87 | +39,953.10 | +8,612.38 | 6/4 | +27,816.10 |
| `failed_thrust` | strict | 31 | -94,934.69 | -68,984.92 | +25,949.77 | -12 | -1 | 1/0 | +35,974.26 | +1,315.31 | +24,634.46 | 12/10 | -6,284.19 |
| `premium_refusal` | all | 44 | +85,375.52 | +55,865.68 | -29,509.84 | 0 | 1 | 0/0 | -27,624.27 | -31,487.08 | +1,977.24 | 0/2 | -29,509.84 |
| `premium_refusal` | early | 22 | +396,289.53 | +366,779.69 | -29,509.84 | 0 | 1 | 0/0 | -27,624.27 | -31,487.08 | +1,977.24 | 0/2 | -29,509.84 |
| `premium_refusal` | later | 22 | -310,914.01 | -310,914.01 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -94,934.69 | -94,934.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +85,375.52 | +85,375.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +396,289.53 | +396,289.53 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -310,914.01 | -310,914.01 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -94,934.69 | -94,934.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +85,375.52 | +164,453.33 | +79,077.81 | -39 | 0 | 2/0 | +110,241.80 | +56,791.33 | +22,286.48 | 39/31 | +60,579.17 |
| `trend_conflict` | early | 22 | +396,289.53 | +450,487.87 | +54,198.34 | -20 | 1 | 2/0 | +68,731.88 | +29,900.05 | +24,298.29 | 20/15 | +37,648.79 |
| `trend_conflict` | later | 22 | -310,914.01 | -286,034.54 | +24,879.47 | -19 | -1 | 0/0 | +41,509.92 | +26,891.28 | -2,011.81 | 19/16 | +6,380.83 |
| `trend_conflict` | strict | 31 | -94,934.69 | -68,073.93 | +26,860.76 | -27 | 0 | 2/0 | +50,974.34 | +7,615.58 | +19,245.18 | 27/22 | +8,362.12 |
| `unconfirmed_recovery` | all | 44 | +85,375.52 | +25,889.32 | -59,486.20 | -38 | 3 | 2/0 | -17,968.47 | -73,165.07 | +13,678.87 | 38/44 | -84,079.85 |
| `unconfirmed_recovery` | early | 22 | +396,289.53 | +363,501.18 | -32,788.35 | -20 | 1 | 1/0 | -8,311.13 | -67,396.46 | +34,608.11 | 20/25 | -55,855.68 |
| `unconfirmed_recovery` | later | 22 | -310,914.01 | -337,611.86 | -26,697.85 | -18 | 2 | 1/0 | -9,657.34 | -5,768.61 | -20,929.24 | 18/19 | -51,291.50 |
| `unconfirmed_recovery` | strict | 31 | -94,934.69 | -95,828.86 | -894.17 | -27 | 1 | 2/0 | +25,775.19 | +788.45 | -1,682.62 | 27/26 | -25,487.82 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `216` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`109`** (of which `≥+5%`: **`38`**, `≥+10%`: **`10`**, `≥+15%`: **`5`**)
- Closed daily balance went `>0` then ended `<0`: **`8`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 19 | -42,383.25 | +39,204.75 | pnl_rs(gross) |
| 2026-12-22 | 19 | -63,355.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 7 | -24,563.98 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 27 | -31,226.33 | +43,063.35 | net_rs |

### 2026-12-28 Trades (27 closes, day close `-31,226.33`, closed peak `+43,063.35`, metric `net_rs`)
- 09:16:02→09:16:42 `NIFTY|OPT|2026-12-29|25300|PE` 111.64→112.70 | peak `+17.35 pts (+15.5%)` worst `-1.25` | `COUNCIL BE_LOCK` | **+624.42**
- 09:20:26→09:21:00 `NIFTY|OPT|2026-12-29|25200|CE` 121.20→119.75 | peak `+3.15 pts (+2.6%)` worst `-1.5` | `TAKEOVER by noise_brk` | **-1,400.16**
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:31:45→09:36:44 `NIFTY|OPT|2026-12-29|25200|CE` 116.04→118.10 | peak `+13.25 pts (+11.4%)` worst `-8.649999999999991` | `COUNCIL BE_LOCK` | **+1,455.73**
- 09:36:46→09:41:14 `NIFTY|OPT|2026-12-29|25300|PE` 113.90→111.67 | peak `+17.30 pts (+15.2%)` worst `-13.700000000000003` | `COUNCIL BE_LOCK` | **-2,153.52**
- 09:42:16→09:45:32 `NIFTY|OPT|2026-12-29|25200|CE` 118.90→136.10 | peak `+13.00 pts (+10.9%)` worst `-4.75` | `TAKEOVER by apex_edge` | **+13,119.92**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+17,368.99**
- 09:57:08→10:03:10 `NIFTY|OPT|2026-12-29|25250|PE` 90.35→92.05 | peak `+11.35 pts (+12.6%)` worst `-2.8500000000000085` | `COUNCIL BE_LOCK` | **+1,976.45**
- 10:05:26→10:09:23 `NIFTY|OPT|2026-12-29|25300|PE` 137.60→123.25 | peak `+1.85 pts (+1.3%)` worst `-13.950000000000003` | `STOP (premium -10.5 %, hard stop -10 %)` | **-13,377.49**
- 10:10:20→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 100.87→81.60 | peak `+2.20 pts (+2.2%)` worst `-17.75` | `COUNCIL SL` | **-21,564.57**
- 10:17:23→10:22:05 `NIFTY|OPT|2026-12-29|25250|CE` 97.17→138.34 | peak `+58.95 pts (+60.7%)` worst `-0.05000000000001137` | `COUNCIL GIVEBACK` | **+39,788.61**
- 10:29:02→10:34:03 `NIFTY|OPT|2026-12-29|25300|CE` 110.55→116.85 | peak `+12.85 pts (+11.6%)` worst `-5.150000000000006` | `COUNCIL STALL_LOCK` | **+7,002.99**
- 10:34:14→10:44:53 `NIFTY|OPT|2026-12-29|25400|PE` 105.75→91.71 | peak `+2.50 pts (+2.4%)` worst `-16.0` | `COUNCIL SL` | **-18,586.84**
- 10:46:49→10:51:30 `NIFTY|OPT|2026-12-29|25400|PE` 95.15→80.55 | peak `+1.20 pts (+1.3%)` worst `-15.25` | `COUNCIL SL` | **-19,284.02**
- 10:58:11→11:39:42 `NIFTY|OPT|2026-12-29|25350|CE` 109.35→92.70 | peak `+7.65 pts (+7.0%)` worst `-16.799999999999997` | `COUNCIL SL` | **-15,405.52**
- ... (12 more trades on 28 Dec omitted for dossier brevity)
