# Agent 033 Evidence Dossier — `conductor_fl`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Losing-position flip
- **Code pointer**: `apex/engine/conductor.py flip_ok and Conductor._takeover`
- **Exact mechanic (Doc 209/choices)**: A losing nonleader position can switch to an opposite Leader signal after its source fill. Policy tag fl.
- **Prior candidate hypothesis (treat as unverified)**: Evaluate the held loss on full liquidation and compare it with the funded entry cost of the new contract before changing sides. | Risk: Requiring both depth observations can make the switch late. | Check: Reject if net of the paired sale and purchase trails the unchanged hold at matched trigger times.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `41 of 71`, losing days `7 of 9`, avg `-0.81`, ex-best2 `-2.77`, cause: Breakout (-78 %); loses before costs, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +337,631.94 | +445,464.50 | +107,832.56 | +7,502.93 | -1,419.39 | 19/25/1 | -7,945.01 | -248,010.55 | 350 (184/166/0, 47.4%) | 24 | 138/282 | 2026-11-17 (+212,308.72) / 2026-12-22 (-63,514.89) |
| Early 22d (≤20 Nov) | 22 | +507,703.60 | +567,859.50 | +60,155.90 | +23,077.44 | +10,574.75 | 12/10/0 | +162,126.65 | -69,912.67 | 186 (109/77/0, 41.4%) | 13 | 65/156 | 2026-11-17 (+212,308.72) / 2026-10-22 (-38,074.16) |
| Later 23d (≥23 Nov) | 23 | -170,071.66 | -122,395.00 | +47,676.66 | -7,394.42 | -7,807.75 | 7/15/1 | -247,012.63 | -248,010.55 | 164 (75/89/0, 54.3%) | 11 | 73/126 | 2026-11-25 (+41,384.08) / 2026-12-22 (-63,514.89) |
| 21–24 Dec | 4 | -101,150.79 | -95,478.50 | +5,672.29 | -25,287.70 | -18,108.26 | 0/4/0 | -83,814.09 | -101,150.79 | 24 (8/16/0, 66.7%) | 1 | 16/9 | 2026-12-24 (-1,419.39) / 2026-12-22 (-63,514.89) |
| Strict whole | 32 | +120,576.02 | +191,571.25 | +70,995.23 | +3,768.00 | -4,281.64 | 12/19/1 | -139,275.05 | -227,480.69 | 235 (115/120/0, 51.1%) | 18 | 100/183 | 2026-11-17 (+212,308.72) / 2026-12-22 (-63,514.89) |
- Defective 19 Oct (excluded above): `+188,675.32`, closes `14`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 74, 'touch/sweep': 68, 'sweep/sweep': 138, 'touch/touch': 70}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+445,464.50` → after-fee `+337,631.94` (fees `+107,832.56`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+7,502.93` vs `conductor` `+2,634.57`, vs `futures_only` `+4,411.75`, vs `random_entry` `+11,370.00`
- Daily Pearson corr: vs `conductor` `0.435`, vs `futures_only` `0.276`, vs `random_entry` `-0.154`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_rg` (97.7%, 343/350 vs 344), `conductor_four` (97.7%, 343/350 vs 344), `conductor_cy` (94.1%, 334/350 vs 339), `conductor_cxe` (86.4%, 319/350 vs 338), `conductor_c9s` (82.6%, 313/350 vs 342), `conductor_ts` (76.9%, 337/350 vs 425)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 70 | 14.3% | -332,504.32 | -4,750.06 | +20,150.07 |
| `COUNCIL STALL_LOCK` | 48 | 100.0% | +301,335.53 | +6,277.82 | +14,031.47 |
| `COUNCIL BE_LOCK` | 45 | 100.0% | +152,268.03 | +3,383.73 | +15,867.47 |
| `COUNCIL SL` | 37 | 0.0% | -767,582.48 | -20,745.47 | +12,142.73 |
| `COUNCIL STALL` | 27 | 40.7% | -21,443.43 | -794.20 | +7,513.93 |
| `TIME (max hold 30 min)` | 14 | 71.4% | +30,500.79 | +2,178.63 | +4,007.71 |
| `COUNCIL TIME` | 8 | 100.0% | +294,841.04 | +36,855.13 | +3,811.21 |
| `COUNCIL TP` | 7 | 100.0% | +460,316.35 | +65,759.48 | +3,058.90 |
| `TAKEOVER by ts_c20_9y` | 6 | 0.0% | -26,549.41 | -4,424.90 | +1,943.66 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -47,998.37 | -9,599.67 | +1,230.87 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +80,405.84 | +16,081.17 | +1,432.41 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 5 | 0.0% | -46,951.27 | -9,390.25 | +1,272.52 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 40 | 117 | 64/53 | +187,407.95 | -5,550.14 | 8 | +118,962.52 |
| `COMPRESSION` | 31 | 61 | 31/30 | +75,173.87 | -21,410.40 | 5 | -61,915.74 |
| `RANGE` | 30 | 50 | 27/23 | +8,553.14 | -50,309.88 | 3 | +1,394.83 |
| `UNCERTAIN` | 24 | 50 | 21/29 | -47,550.83 | -95,972.57 | 4 | +12,829.38 |
| `WARMING` | 28 | 44 | 28/16 | +223,376.02 | +109,833.09 | 3 | +89,835.19 |
| `BREAKOUT` | 9 | 11 | 4/7 | -117,416.73 | -123,463.22 | 0 | -49,001.62 |
| `EXHAUSTION` | 8 | 11 | 5/6 | -6,758.38 | -23,822.01 | 1 | -6,375.44 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 169t, 57%W, +301,464.03, `PE`: 181t, 49%W, +36,167.91
- **Month**: `2026-10`: 80t, 55%W, +237,414.08 (fees +28,458.67), `2026-11`: 141t, 60%W, +338,047.07 (fees +42,420.68), `2026-12`: 129t, 43%W, -237,829.21 (fees +36,953.21)
- **Entry IST**: `09:15-09:44`: 58t, 64%W, +326,705.40, `09:45-10:29`: 80t, 44%W, -44,120.35, `10:30-11:59`: 76t, 47%W, -67,798.33, `12:00-13:59`: 101t, 57%W, +281,246.34, `14:00-14:59`: 35t, 51%W, -158,401.12
- **Hold sec**: `<30s`: 4t, 75%W, +5,041.72, `30-119s`: 37t, 22%W, -371,777.06, `120-599s`: 144t, 52%W, -105,131.36, `600-1799s`: 135t, 57%W, +650,898.79, `>=1800s`: 30t, 70%W, +158,599.85

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-44,707.90`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-10-26 `22650CE` 405.0s `COUNCIL FWD_TRAIL` `-29,558.06`; 2026-12-08 `26100PE` 84.0s `COUNCIL SL` `-28,863.89`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +322,785.04 | +245,828.46 | -76,956.58 | 14 | -4 | 0/0 | -76,198.34 | -8,050.96 | -68,905.62 | 0/0 | -93,371.69 |
| `failed_followthrough` | early | 22 | +507,703.60 | +439,972.62 | -67,730.98 | 8 | -3 | 0/0 | -66,471.79 | -3,675.15 | -64,055.83 | 0/0 | -81,514.57 |
| `failed_followthrough` | later | 22 | -184,918.56 | -194,144.16 | -9,225.60 | 6 | -1 | 0/0 | -9,726.55 | -4,375.81 | -4,849.79 | 0/0 | -25,640.71 |
| `failed_followthrough` | strict | 31 | +105,729.12 | +16,675.82 | -89,053.30 | 11 | -1 | 0/0 | -87,776.77 | -15,887.92 | -73,165.38 | 0/0 | -105,468.41 |
| `failed_thrust` | all | 44 | +322,785.04 | +399,987.07 | +77,202.03 | -12 | -2 | 0/0 | +85,286.03 | +64,291.12 | +12,910.91 | 12/6 | +57,381.17 |
| `failed_thrust` | early | 22 | +507,703.60 | +553,278.54 | +45,574.94 | -8 | 0 | 0/0 | +51,512.69 | +35,887.47 | +9,687.47 | 8/4 | +25,754.08 |
| `failed_thrust` | later | 22 | -184,918.56 | -153,291.47 | +31,627.09 | -4 | -2 | 0/0 | +33,773.34 | +28,403.65 | +3,223.44 | 4/2 | +14,542.31 |
| `failed_thrust` | strict | 31 | +105,729.12 | +162,231.63 | +56,502.51 | -9 | -1 | 0/0 | +62,760.32 | +47,360.94 | +9,141.57 | 9/5 | +36,681.65 |
| `premium_refusal` | all | 44 | +322,785.04 | +293,576.51 | -29,208.53 | 0 | 1 | 0/0 | -27,653.24 | -32,945.16 | +3,736.63 | 0/2 | -29,208.53 |
| `premium_refusal` | early | 22 | +507,703.60 | +478,495.07 | -29,208.53 | 0 | 1 | 0/0 | -27,653.24 | -32,945.16 | +3,736.63 | 0/2 | -29,208.53 |
| `premium_refusal` | later | 22 | -184,918.56 | -184,918.56 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +105,729.12 | +105,729.12 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +322,785.04 | +322,785.04 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +507,703.60 | +507,703.60 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -184,918.56 | -184,918.56 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +105,729.12 | +105,729.12 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +322,785.04 | +438,869.94 | +116,084.90 | -31 | -1 | 0/0 | +140,870.53 | +85,533.82 | +30,551.08 | 31/23 | +78,818.71 |
| `trend_conflict` | early | 22 | +507,703.60 | +610,569.28 | +102,865.68 | -15 | -1 | 0/0 | +113,535.72 | +68,734.87 | +34,130.81 | 15/10 | +65,599.49 |
| `trend_conflict` | later | 22 | -184,918.56 | -171,699.34 | +13,219.22 | -16 | 0 | 0/0 | +27,334.81 | +16,798.95 | -3,579.73 | 16/13 | -5,279.42 |
| `trend_conflict` | strict | 31 | +105,729.12 | +194,007.08 | +88,277.96 | -24 | 0 | 0/0 | +106,418.23 | +65,855.94 | +22,422.02 | 24/15 | +51,011.77 |
| `unconfirmed_recovery` | all | 44 | +322,785.04 | +214,527.12 | -108,257.92 | -33 | 3 | 1/0 | -70,759.68 | -143,874.85 | +35,616.93 | 33/37 | -131,919.13 |
| `unconfirmed_recovery` | early | 22 | +507,703.60 | +435,600.77 | -72,102.83 | -20 | 1 | 0/0 | -48,708.34 | -103,426.75 | +31,323.92 | 20/22 | -95,764.04 |
| `unconfirmed_recovery` | later | 22 | -184,918.56 | -221,073.65 | -36,155.09 | -13 | 2 | 1/0 | -22,051.34 | -40,448.10 | +4,293.01 | 13/15 | -51,568.49 |
| `unconfirmed_recovery` | strict | 31 | +105,729.12 | +72,694.51 | -33,034.61 | -24 | 2 | 1/0 | -9,658.93 | -59,424.78 | +26,390.17 | 24/21 | -56,695.82 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `74` across `10` active days
- Trades with positive `peak_pts > 0` that ended negative: **`41`** (of which `≥+5%`: **`15`**, `≥+10%`: **`4`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`4`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -12,148.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 9 | -12,044.50 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 5 | -15,070.25 | +11,456.25 | pnl_rs(gross) |
| 2026-12-22 | 12 | -17,699.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 6 | -16,774.95 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 3 | +1,448.02 | +1,448.02 | net_rs |

### 2026-12-28 Trades (3 closes, day close `+1,448.02`, closed peak `+1,448.02`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+20,694.28**
