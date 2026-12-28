# Agent 028 Evidence Dossier — `conductor_f5`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Tail forecast filler
- **Code pointer**: `apex/engine/conductor.py SHADOW_FILLERS and shadow_members`
- **Exact mechanic (Doc 209/choices)**: The extra p02_top1 source has no additional row rule. Policy tag f5.
- **Prior candidate hypothesis (treat as unverified)**: Require the forecast’s incremental gain to cover the cost of a forced handover using the recent actual bid depth. | Risk: Rare tail events have noisy estimates. | Check: Reject if the forecast adds no net after pricing displaced main-tier orders.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `299 of 531`, losing days `17 of 27`, avg `-0.20`, ex-best2 `-0.51`, cause: Too many trades: the filler makes 0.16 % before costs, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +296,012.73 | +518,180.00 | +222,167.27 | +6,578.06 | -5,458.35 | 17/27/1 | -178,250.79 | -422,503.80 | 765 (387/378/0, 49.4%) | 31 | 192/814 | 2026-11-17 (+333,829.02) / 2026-12-22 (-78,908.16) |
| Early 22d (≤20 Nov) | 22 | +690,241.50 | +794,352.00 | +104,110.50 | +31,374.61 | +4,671.33 | 12/10/0 | +215,977.98 | -45,923.04 | 309 (179/130/0, 42.1%) | 16 | 75/333 | 2026-11-17 (+333,829.02) / 2026-10-22 (-24,742.35) |
| Later 23d (≥23 Nov) | 23 | -394,228.77 | -276,172.00 | +118,056.77 | -17,140.38 | -13,712.51 | 5/17/1 | -463,533.51 | -422,503.80 | 456 (208/248/0, 54.4%) | 15 | 117/481 | 2026-11-26 (+35,556.89) / 2026-12-22 (-78,908.16) |
| 21–24 Dec | 4 | -110,300.03 | -98,553.00 | +11,747.03 | -27,575.01 | -24,450.72 | 1/3/0 | -107,510.41 | -127,809.61 | 77 (35/42/0, 54.5%) | 2 | 27/61 | 2026-12-24 (+17,509.58) / 2026-12-22 (-78,908.16) |
| Strict whole | 32 | -27,381.27 | +132,928.25 | +160,309.52 | -855.66 | -7,977.67 | 9/22/1 | -409,689.74 | -389,409.13 | 585 (284/301/0, 51.5%) | 22 | 151/620 | 2026-11-17 (+333,829.02) / 2026-12-22 (-78,908.16) |
- Defective 19 Oct (excluded above): `+195,042.50`, closes `15`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 241, 'touch/sweep': 91, 'sweep/sweep': 192, 'touch/touch': 241}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+518,180.00` → after-fee `+296,012.73` (fees `+222,167.27`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+6,578.06` vs `conductor` `+1,709.70`, vs `futures_only` `+3,486.88`, vs `random_entry` `+10,445.13`
- Daily Pearson corr: vs `conductor` `0.260`, vs `futures_only` `0.082`, vs `random_entry` `-0.122`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_p1` (72.3%, 666/765 vs 822), `conductor_ts` (54.5%, 420/765 vs 425), `conductor_rt` (54.5%, 420/765 vs 425), `conductor_m` (54.5%, 420/765 vs 425), `conductor_f2` (54.5%, 420/765 vs 425), `conductor_alt` (54.5%, 420/765 vs 425)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TARGET (premium)` | 154 | 100.0% | +925,968.21 | +6,012.78 | +48,063.29 |
| `STOP (premium)` | 151 | 0.0% | -904,902.47 | -5,992.73 | +40,155.47 |
| `COUNCIL FWD_TRAIL` | 83 | 16.9% | -388,613.15 | -4,682.09 | +21,109.65 |
| `COUNCIL BE_LOCK` | 56 | 98.2% | +201,858.14 | +3,604.61 | +19,128.86 |
| `COUNCIL SL` | 56 | 0.0% | -1,035,989.96 | -18,499.82 | +16,718.46 |
| `COUNCIL STALL_LOCK` | 48 | 100.0% | +289,928.12 | +6,040.17 | +13,456.13 |
| `COUNCIL STALL` | 27 | 44.4% | -11,090.00 | -410.74 | +6,985.25 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +32,734.90 | +1,423.26 | +6,144.85 |
| `COUNCIL TIME` | 12 | 100.0% | +390,718.77 | +32,559.90 | +5,579.73 |
| `COUNCIL TP` | 10 | 100.0% | +591,638.99 | +59,163.90 | +3,965.76 |
| `STOP (premium -10.2 %)` | 5 | 0.0% | -48,907.95 | -9,781.59 | +1,191.45 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -51,566.26 | -10,313.25 | +1,318.01 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 40 | 182 | 96/86 | +312,558.23 | +58,515.08 | 10 | +213,630.25 |
| `RANGE` | 35 | 180 | 92/88 | -31,818.25 | -103,038.06 | 7 | -28,538.46 |
| `COMPRESSION` | 35 | 156 | 77/79 | +26,902.27 | -65,834.66 | 4 | -172,686.12 |
| `UNCERTAIN` | 25 | 125 | 58/67 | -116,588.53 | -168,954.94 | 5 | -88,412.49 |
| `WARMING` | 29 | 53 | 31/22 | +188,016.21 | +74,473.28 | 3 | +50,554.05 |
| `EXHAUSTION` | 18 | 35 | 13/22 | -41,992.11 | -56,334.07 | 1 | -27,912.10 |
| `BREAKOUT` | 13 | 27 | 15/12 | -56,088.89 | -93,500.60 | 1 | +10,959.80 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 514t, 52%W, +299,243.67, `PE`: 251t, 47%W, -3,230.94
- **Month**: `2026-10`: 110t, 56%W, +190,116.43 (fees +39,977.07), `2026-11`: 268t, 56%W, +480,602.30 (fees +81,134.20), `2026-12`: 387t, 45%W, -374,706.00 (fees +101,056.00)
- **Entry IST**: `09:15-09:44`: 93t, 52%W, +198,683.21, `09:45-10:29`: 128t, 45%W, -43,110.32, `10:30-11:59`: 163t, 47%W, -147,298.86, `12:00-13:59`: 259t, 55%W, +490,958.96, `14:00-14:59`: 121t, 50%W, -200,252.67, `15:00+`: 1t, 0%W, -2,967.59
- **Hold sec**: `<30s`: 174t, 51%W, +56,334.78, `30-119s`: 190t, 42%W, -495,557.25, `120-599s`: 215t, 49%W, -194,023.64, `600-1799s`: 149t, 60%W, +825,447.60, `>=1800s`: 37t, 65%W, +103,811.24

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+110,685.71`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+103,281.05`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+103,166.19`; 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+89,214.24`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-92,426.53`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-52,910.33`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-42,542.57`; 2026-11-09 `24900CE` 194.0s `COUNCIL SL` `-36,750.51`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +280,988.93 | +117,209.59 | -163,779.34 | 17 | -3 | 1/0 | -163,170.07 | -5,112.18 | -158,667.16 | 0/0 | -183,932.68 |
| `failed_followthrough` | early | 22 | +690,241.50 | +534,943.25 | -155,298.25 | 11 | -3 | 1/0 | -147,100.70 | -17,688.25 | -137,610.00 | 0/0 | -175,451.59 |
| `failed_followthrough` | later | 22 | -409,252.57 | -417,733.66 | -8,481.09 | 6 | 0 | 0/0 | -16,069.37 | +12,576.07 | -21,057.16 | 0/0 | -21,327.34 |
| `failed_followthrough` | strict | 31 | -42,405.07 | -174,002.62 | -131,597.55 | 13 | -2 | 0/0 | -133,799.25 | -9,170.10 | -122,427.45 | 0/0 | -145,619.34 |
| `failed_thrust` | all | 44 | +280,988.93 | +349,163.63 | +68,174.70 | -51 | -3 | 0/0 | +97,450.20 | +86,961.06 | -18,786.36 | 51/38 | +33,953.40 |
| `failed_thrust` | early | 22 | +690,241.50 | +657,519.99 | -32,721.51 | -16 | -1 | 0/0 | -15,398.59 | -14,663.68 | -18,057.83 | 16/14 | -66,942.81 |
| `failed_thrust` | later | 22 | -409,252.57 | -308,356.36 | +100,896.21 | -35 | -2 | 0/0 | +112,848.79 | +101,624.74 | -728.53 | 35/24 | +77,638.58 |
| `failed_thrust` | strict | 31 | -42,405.07 | -859.18 | +41,545.89 | -43 | -2 | 0/0 | +65,040.60 | +64,041.02 | -22,495.13 | 43/33 | +7,324.59 |
| `premium_refusal` | all | 44 | +280,988.93 | +268,679.02 | -12,309.91 | -7 | 1 | 0/0 | -6,809.87 | -13,030.19 | +720.28 | 7/7 | -22,705.30 |
| `premium_refusal` | early | 22 | +690,241.50 | +659,124.60 | -31,116.90 | 0 | 1 | 0/0 | -29,182.32 | -32,945.16 | +1,828.26 | 0/2 | -31,116.90 |
| `premium_refusal` | later | 22 | -409,252.57 | -390,445.58 | +18,806.99 | -7 | 0 | 0/0 | +22,372.45 | +19,914.97 | -1,107.98 | 7/5 | +8,411.60 |
| `premium_refusal` | strict | 31 | -42,405.07 | -23,598.08 | +18,806.99 | -7 | 0 | 0/0 | +22,372.45 | +19,914.97 | -1,107.98 | 7/5 | +8,411.60 |
| `spread_toll` | all | 44 | +280,988.93 | +280,988.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +690,241.50 | +690,241.50 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -409,252.57 | -409,252.57 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -42,405.07 | -42,405.07 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +280,988.93 | +329,279.99 | +48,291.06 | -51 | -1 | 1/0 | +89,782.96 | +52,609.68 | -4,318.62 | 51/43 | +29,792.42 |
| `trend_conflict` | early | 22 | +690,241.50 | +682,704.60 | -7,536.90 | -20 | 1 | 1/0 | +15,189.09 | -13,495.61 | +5,958.71 | 20/21 | -25,938.55 |
| `trend_conflict` | later | 22 | -409,252.57 | -353,424.61 | +55,827.96 | -31 | -2 | 0/0 | +74,593.87 | +66,105.29 | -10,277.33 | 31/22 | +37,329.32 |
| `trend_conflict` | strict | 31 | -42,405.07 | -29,712.18 | +12,692.89 | -39 | -1 | 1/0 | +43,955.63 | +24,561.68 | -11,868.79 | 39/32 | -5,805.75 |
| `unconfirmed_recovery` | all | 44 | +280,988.93 | +182,372.15 | -98,616.78 | -73 | 3 | 2/0 | -27,605.97 | -83,379.05 | -15,237.73 | 73/79 | -120,897.17 |
| `unconfirmed_recovery` | early | 22 | +690,241.50 | +584,324.72 | -105,916.78 | -30 | 2 | 1/0 | -63,895.21 | -129,899.90 | +23,983.12 | 30/40 | -127,703.58 |
| `unconfirmed_recovery` | later | 22 | -409,252.57 | -401,952.57 | +7,300.00 | -43 | 1 | 1/0 | +36,289.24 | +46,520.85 | -39,220.85 | 43/39 | -14,980.39 |
| `unconfirmed_recovery` | strict | 31 | -42,405.07 | -63,285.43 | -20,880.36 | -56 | 1 | 2/0 | +27,152.53 | +20,612.58 | -41,492.94 | 56/56 | -43,160.75 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `390` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`181`** (of which `≥+5%`: **`39`**, `≥+10%`: **`7`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 58 | -73,342.75 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 7 | -24,563.98 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+17,191.11`, closed peak `+17,191.11`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-22,062.04**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
