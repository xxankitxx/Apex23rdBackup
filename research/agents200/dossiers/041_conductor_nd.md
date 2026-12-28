# Agent 041 Evidence Dossier — `conductor_nd`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Normal duo
- **Code pointer**: `apex/engine/conductor.py normal_duo_block and shadow_members`
- **Exact mechanic (Doc 209/choices)**: The t28_fwd and t28_fill account first becomes eligible on 21 November and requires a later contract expiry. Policy tag normal_duo.
- **Prior candidate hypothesis (treat as unverified)**: On concurrent signals prefer the retest only when spot confirms the basis-adjusted parity break. Retain the forward priority on missing data. | Risk: Synchronizing quotes can delay a strong lead. | Check: Reject if post-activation normal-day ties do not improve net. Exclude pre-activation silence from opportunity counts.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `167 of 262`, losing days `10 of 17`, avg `-0.82`, ex-best2 `-1.00`, cause: two t28 books traded all day: loses before costs, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -193,204.09 | -128,654.50 | +64,549.59 | -4,293.42 | +0.00 | 6/11/28 | -249,218.80 | -221,836.98 | 256 (98/158/0, 61.7%) | 2 | 51/285 | 2026-11-25 (+28,632.89) / 2026-12-04 (-69,434.89) |
| Early 22d (≤20 Nov) | 22 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0/22 | +0.00 | +0.00 | 0 (0/0/0, 0.0%) | 0 | 0/0 | 2026-10-21 (+0.00) / 2026-10-21 (+0.00) |
| Later 23d (≥23 Nov) | 23 | -193,204.09 | -128,654.50 | +64,549.59 | -8,400.18 | +0.00 | 6/11/6 | -249,218.80 | -221,836.98 | 256 (98/158/0, 61.7%) | 2 | 51/285 | 2026-11-25 (+28,632.89) / 2026-12-04 (-69,434.89) |
| 21–24 Dec | 4 | -61,482.79 | -48,698.00 | +12,784.79 | -15,370.70 | -11,788.56 | 0/3/1 | -60,662.30 | -61,482.79 | 48 (16/32/0, 66.7%) | 0 | 13/47 | 2026-12-22 (+0.00) / 2026-12-23 (-37,905.68) |
| Strict whole | 32 | -183,009.17 | -129,782.25 | +53,226.92 | -5,719.04 | +0.00 | 5/9/18 | -239,023.88 | -211,642.06 | 218 (83/135/0, 61.9%) | 1 | 43/244 | 2026-11-25 (+28,632.89) / 2026-12-04 (-69,434.89) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'touch/sweep': 73, 'touch/touch': 80, 'sweep/sweep': 51, 'sweep/touch': 52}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-128,654.50` → after-fee `-193,204.09` (fees `+64,549.59`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-4,293.42` vs `conductor` `-9,161.78`, vs `futures_only` `-7,384.60`, vs `random_entry` `-426.36`
- Daily Pearson corr: vs `conductor` `0.200`, vs `futures_only` `0.113`, vs `random_entry` `0.136`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `t28_fill` (27.9%, 209/256 vs 703)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `EARLY_CUSHION (was +4.5 %, now +0.5 %, 30-s average)` | 19 | 21.1% | -11,260.61 | -592.66 | +4,685.86 |
| `EARLY_CUSHION (was +4.5 %, now +0.4 %, 30-s average)` | 18 | 0.0% | -22,607.43 | -1,255.97 | +4,768.18 |
| `STOP (filler premium -7.2 %)` | 16 | 0.0% | -115,450.71 | -7,215.67 | +4,102.46 |
| `STOP (filler premium -7.1 %)` | 16 | 0.0% | -107,482.87 | -6,717.68 | +3,889.12 |
| `STOP (filler premium -7.0 %)` | 15 | 0.0% | -97,159.10 | -6,477.27 | +3,637.10 |
| `TARGET (filler premium +10.1 %)` | 14 | 100.0% | +115,963.98 | +8,283.14 | +3,857.02 |
| `STOP (filler premium -7.5 %)` | 9 | 0.0% | -63,266.06 | -7,029.56 | +2,140.06 |
| `STOP (filler premium -7.4 %)` | 8 | 0.0% | -53,772.03 | -6,721.50 | +1,866.28 |
| `TARGET (filler premium +10.0 %)` | 8 | 100.0% | +63,833.25 | +7,979.16 | +2,128.75 |
| `STOP (filler premium -7.3 %)` | 8 | 0.0% | -50,037.98 | -6,254.75 | +1,807.98 |
| `TARGET (filler premium +10.2 %)` | 7 | 100.0% | +57,369.73 | +8,195.68 | +1,897.27 |
| `TARGET (filler premium +10.3 %)` | 6 | 100.0% | +56,346.61 | +9,391.10 | +1,834.89 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 17 | 98 | 30/68 | -190,006.62 | -202,375.19 | 1 | -176,751.04 |
| `UNCERTAIN` | 15 | 43 | 20/23 | -2,585.52 | -20,479.49 | 0 | -33,763.49 |
| `COMPRESSION` | 13 | 33 | 14/19 | +47,438.84 | +20,383.95 | 1 | +45,089.09 |
| `RANGE` | 13 | 31 | 14/17 | +13,992.90 | -2,531.96 | 0 | +14,502.87 |
| `WARMING` | 15 | 27 | 12/15 | -17,809.60 | -28,719.78 | 0 | -4,210.21 |
| `EXHAUSTION` | 9 | 14 | 4/10 | -45,868.63 | -47,948.45 | 0 | -38,130.70 |
| `BREAKOUT` | 9 | 10 | 4/6 | +1,634.54 | -9,635.85 | 0 | +10,254.31 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 111t, 39%W, -73,357.17, `PE`: 145t, 38%W, -119,846.92
- **Month**: `2026-11`: 45t, 38%W, -29,989.09 (fees +11,522.59), `2026-12`: 211t, 38%W, -163,215.00 (fees +53,027.00)
- **Entry IST**: `09:15-09:44`: 29t, 41%W, +6,833.28, `09:45-10:29`: 45t, 44%W, -22,999.10, `10:30-11:59`: 65t, 38%W, -58,474.53, `12:00-13:59`: 84t, 38%W, -7,523.08, `14:00-14:59`: 33t, 27%W, -111,040.66
- **Hold sec**: `<30s`: 4t, 50%W, -1,251.03, `30-119s`: 32t, 31%W, -51,550.01, `120-599s`: 143t, 35%W, -183,361.58, `600-1799s`: 72t, 46%W, +27,002.79, `>=1800s`: 5t, 60%W, +15,955.74

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-03 `25850PE` 989.4s `TRAIL (kept +28.6 % of a +36.0 % peak gain, 30-s average) (locked +18 % at 09:39:37)` `+26,323.85`; 2026-11-25 `25650CE` 439.7s `BOOK at 25800 25800.0 (best 25804.0 could not break it) (locked +18 % at 09:29:51)` `+16,090.40`; 2026-11-27 `25800PE` 812.7s `TRAIL (kept +25.1 % of a +31.7 % peak gain, 30-s average) (locked +18 % at 11:20:02)` `+15,747.67`; 2026-12-07 `25650CE` 727.5s `BOOK at DAY HIGH 25788.5 (best 25792.0 could not break it)` `+12,257.00`; 2026-12-16 `25700CE` 1774.2s `TARGET (filler premium +10.3 %)` `+12,048.61`
**Losers**: 2026-12-03 `25700PE` 137.6s `STOP (premium -10.7 %, hard stop -10 %)` `-13,365.77`; 2026-12-24 `25400PE` 237.2s `STOP (premium -10.3 %, hard stop -10 %)` `-12,126.57`; 2026-12-07 `25800PE` 253.2s `STOP (premium -10.1 %, hard stop -10 %)` `-11,975.53`; 2026-12-07 `25850PE` 700.8s `STOP (premium -10.1 %, hard stop -10 %)` `-11,831.93`; 2026-12-21 `25550CE` 124.3s `STOP (premium -10.7 %, hard stop -10 %)` `-11,454.86`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -193,204.09 | -189,891.07 | +3,313.02 | 10 | -1 | 0/0 | +2,361.75 | +19,550.16 | -16,237.14 | 0/0 | -13,671.46 |
| `failed_followthrough` | early | 22 | +0.00 | +0.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | later | 23 | -193,204.09 | -189,891.07 | +3,313.02 | 10 | -1 | 0/0 | +2,361.75 | +19,550.16 | -16,237.14 | 0/0 | -13,671.46 |
| `failed_followthrough` | strict | 32 | -183,009.17 | -176,202.73 | +6,806.44 | 8 | -1 | 0/0 | +5,709.30 | +26,809.68 | -20,003.24 | 0/0 | -1,906.62 |
| `failed_thrust` | all | 45 | -193,204.09 | -203,055.11 | -9,851.02 | -22 | -1 | 1/0 | +7,715.43 | -17,250.63 | +7,399.61 | 22/19 | -26,829.40 |
| `failed_thrust` | early | 22 | +0.00 | +0.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 23 | -193,204.09 | -203,055.11 | -9,851.02 | -22 | -1 | 1/0 | +7,715.43 | -17,250.63 | +7,399.61 | 22/19 | -26,829.40 |
| `failed_thrust` | strict | 32 | -183,009.17 | -169,646.01 | +13,363.16 | -19 | -1 | 1/0 | +25,079.67 | +10,030.81 | +3,332.35 | 19/13 | -3,615.22 |
| `premium_refusal` | all | 45 | -193,204.09 | -194,942.07 | -1,737.98 | -1 | 1 | 0/0 | -448.72 | -3,351.04 | +1,613.06 | 1/2 | -14,113.24 |
| `premium_refusal` | early | 22 | +0.00 | +0.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -193,204.09 | -194,942.07 | -1,737.98 | -1 | 1 | 0/0 | -448.72 | -3,351.04 | +1,613.06 | 1/2 | -14,113.24 |
| `premium_refusal` | strict | 32 | -183,009.17 | -184,747.15 | -1,737.98 | -1 | 1 | 0/0 | -448.72 | -3,351.04 | +1,613.06 | 1/2 | -14,113.24 |
| `spread_toll` | all | 45 | -193,204.09 | -193,204.09 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +0.00 | +0.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -193,204.09 | -193,204.09 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -183,009.17 | -183,009.17 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -193,204.09 | -125,961.13 | +67,242.96 | -22 | 0 | 1/0 | +77,906.00 | +71,981.95 | -4,738.99 | 22/7 | +52,117.38 |
| `trend_conflict` | early | 22 | +0.00 | +0.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 23 | -193,204.09 | -125,961.13 | +67,242.96 | -22 | 0 | 1/0 | +77,906.00 | +71,981.95 | -4,738.99 | 22/7 | +52,117.38 |
| `trend_conflict` | strict | 32 | -183,009.17 | -113,020.64 | +69,988.53 | -19 | -1 | 0/0 | +77,648.60 | +74,345.96 | -4,357.43 | 19/6 | +54,862.95 |
| `unconfirmed_recovery` | all | 45 | -193,204.09 | -138,463.43 | +54,740.66 | -39 | 1 | 1/0 | +77,988.16 | +69,584.46 | -14,843.80 | 39/16 | +38,442.60 |
| `unconfirmed_recovery` | early | 22 | +0.00 | +0.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 23 | -193,204.09 | -138,463.43 | +54,740.66 | -39 | 1 | 1/0 | +77,988.16 | +69,584.46 | -14,843.80 | 39/16 | +38,442.60 |
| `unconfirmed_recovery` | strict | 32 | -183,009.17 | -121,945.03 | +61,064.14 | -34 | 0 | 0/0 | +79,098.55 | +77,927.99 | -16,863.85 | 34/14 | +45,930.37 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `204` across `14` active days
- Trades with positive `peak_pts > 0` that ended negative: **`115`** (of which `≥+5%`: **`38`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`4`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 10 | +9,129.25 | +25,883.00 | pnl_rs(gross) |
| 2026-12-17 | 16 | +28,720.25 | +34,580.00 | pnl_rs(gross) |
| 2026-12-18 | 13 | +27,407.25 | +37,053.25 | pnl_rs(gross) |
| 2026-12-21 | 20 | +43,007.25 | +79,904.50 | pnl_rs(gross) |
| 2026-12-22 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 15 | -46,572.14 | +7,940.15 | net_rs |
| 2026-12-24 | 12 | +12,707.96 | +34,758.09 | net_rs |
| 2026-12-28 | 14 | +24,122.95 | +24,122.95 | net_rs |

### 2026-12-28 Trades (14 closes, day close `+24,122.95`, closed peak `+24,122.95`, metric `net_rs`)
- 09:31:30→09:31:41 `NIFTY|OPT|2026-12-29|25300|PE` 129.85→120.70 | peak `+0.05 pts (+0.0%)` worst `-9.049999999999983` | `STOP (filler premium -7.0 %)` | **-6,797.00**
- 09:35:54→09:36:42 `NIFTY|OPT|2026-12-29|25200|CE` 127.20→118.07 | peak `+2.00 pts (+1.6%)` worst `-9.600000000000009` | `STOP (filler premium -7.6 %)` | **-6,782.79**
- 09:37:49→09:38:23 `NIFTY|OPT|2026-12-29|25200|CE` 127.52→117.90 | peak `+2.45 pts (+1.9%)` worst `-9.450000000000003` | `STOP (filler premium -7.5 %)` | **-6,481.45**
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→136.11 | peak `+23.05 pts (+18.5%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+6,588.85**
- 09:55:00→10:00:01 `NIFTY|OPT|2026-12-29|25300|PE` 114.80→127.00 | peak `+12.80 pts (+11.1%)` worst `-4.25` | `TARGET (filler premium +10.7 %)` | **+8,464.44**
- 10:05:40→10:09:14 `NIFTY|OPT|2026-12-29|25300|PE` 136.55→126.35 | peak `+3.00 pts (+2.2%)` worst `-10.150000000000006` | `STOP (filler premium -8.2 %)` | **-6,874.90**
- 10:13:20→10:15:01 `NIFTY|OPT|2026-12-29|25150|CE` 127.90→139.45 | peak `+13.00 pts (+10.2%)` worst `-0.3499999999999943` | `TARGET (filler premium +10.7 %)` | **+7,248.78**
- 10:23:53→10:24:34 `NIFTY|OPT|2026-12-29|25300|CE` 122.05→111.70 | peak `+2.60 pts (+2.1%)` worst `-8.5` | `STOP (filler premium -7.4 %)` | **-8,330.40**
- 10:39:08→10:44:19 `NIFTY|OPT|2026-12-29|25300|CE` 118.60→129.60 | peak `+12.10 pts (+10.2%)` worst `-3.1499999999999915` | `TARGET (filler premium +10.2 %)` | **+7,601.64**
- 10:45:19→10:51:22 `NIFTY|OPT|2026-12-29|25300|CE` 128.32→141.27 | peak `+13.35 pts (+10.4%)` worst `-5.799999999999997` | `TARGET (filler premium +10.7 %)` | **+8,979.99**
- 10:53:25→11:12:00 `NIFTY|OPT|2026-12-29|25300|CE` 143.20→131.80 | peak `+8.65 pts (+6.0%)` worst `-11.450000000000017` | `STOP (filler premium -8.3 %)` | **-8,425.30**
- 11:39:47→11:43:57 `NIFTY|OPT|2026-12-29|25450|PE` 118.85→128.62 | peak `+12.75 pts (+10.7%)` worst `-6.650000000000006` | `TARGET (filler premium +10.8 %)` | **+7,342.87**
- 12:00:20→12:01:53 `NIFTY|OPT|2026-12-29|25450|PE` 133.66→147.28 | peak `+14.25 pts (+10.7%)` worst `-2.5` | `TARGET (filler premium +10.3 %)` | **+9,444.52**
- 12:06:45→12:10:49 `NIFTY|OPT|2026-12-29|25400|PE` 114.70→127.50 | peak `+12.35 pts (+10.8%)` worst `-5.150000000000006` | `TARGET (filler premium +10.5 %)` | **+12,143.70**
