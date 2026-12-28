# Agent 030 Evidence Dossier — `conductor_f7`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Compression filler
- **Code pointer**: `apex/engine/conductor.py SHADOW_FILLERS and shadow_members`
- **Exact mechanic (Doc 209/choices)**: The secondary source can add sq_expand without a new row rule. Policy tag f7.
- **Prior candidate hypothesis (treat as unverified)**: When the box breaks in the same direction as a pending primary thesis, test a single continuous hold instead of a redundant sell and rebuy of the same strike. | Risk: Keeping a position may inherit a stale stop reference. | Check: Reject if saved transaction costs do not exceed losses from altered management.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `155 of 264`, losing days `18 of 27`, avg `+0.08`, ex-best2 `-0.56`, cause: Leader ts_c20_9y (79 trades, 49 lost, -207 %); one day (17 Nov, +545 %) carries it, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +412,685.45 | +549,510.00 | +136,824.55 | +9,170.79 | -7,163.99 | 19/25/1 | -106,336.98 | -361,584.21 | 462 (233/229/0, 49.6%) | 38 | 198/345 | 2026-11-17 (+424,018.19) / 2026-11-23 (-69,740.08) |
| Early 22d (≤20 Nov) | 22 | +723,507.77 | +799,740.50 | +76,232.73 | +32,886.72 | +11,509.90 | 13/9/0 | +204,485.34 | -53,690.30 | 235 (132/103/0, 43.8%) | 23 | 89/189 | 2026-11-17 (+424,018.19) / 2026-11-03 (-28,065.41) |
| Later 23d (≥23 Nov) | 23 | -310,822.32 | -250,230.50 | +60,591.82 | -13,514.01 | -13,712.51 | 6/16/1 | -390,248.20 | -361,584.21 | 227 (101/126/0, 55.5%) | 15 | 109/156 | 2026-12-01 (+43,868.99) / 2026-11-23 (-69,740.08) |
| 21–24 Dec | 4 | -96,546.42 | -88,439.00 | +8,107.42 | -24,136.60 | -24,450.72 | 1/3/0 | -93,756.80 | -114,056.00 | 39 (16/23/0, 59.0%) | 3 | 25/15 | 2026-12-24 (+17,509.58) / 2026-12-22 (-65,154.55) |
| Strict whole | 32 | +183,237.48 | +273,276.25 | +90,038.77 | +5,726.17 | -11,438.88 | 10/21/1 | -302,352.08 | -339,979.35 | 313 (151/162/0, 51.8%) | 26 | 143/225 | 2026-11-17 (+424,018.19) / 2026-11-23 (-69,740.08) |
- Defective 19 Oct (excluded above): `+426,298.48`, closes `16`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 96, 'touch/sweep': 87, 'sweep/sweep': 198, 'touch/touch': 81}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+549,510.00` → after-fee `+412,685.45` (fees `+136,824.55`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+9,170.79` vs `conductor` `+4,302.43`, vs `futures_only` `+6,079.61`, vs `random_entry` `+13,037.86`
- Daily Pearson corr: vs `conductor` `0.193`, vs `futures_only` `0.019`, vs `random_entry` `-0.150`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (86.7%, 412/462 vs 425), `conductor_rt` (86.7%, 412/462 vs 425), `conductor_m` (86.7%, 412/462 vs 425), `conductor_f2` (86.7%, 412/462 vs 425), `conductor_alt` (86.7%, 412/462 vs 425), `conductor_f8` (83.5%, 410/462 vs 439)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 104 | 19.2% | -460,946.08 | -4,432.17 | +26,934.58 |
| `COUNCIL SL` | 61 | 0.0% | -1,145,240.19 | -18,774.43 | +18,546.44 |
| `COUNCIL BE_LOCK` | 56 | 98.2% | +191,111.15 | +3,412.70 | +18,835.60 |
| `COUNCIL STALL_LOCK` | 47 | 100.0% | +287,563.99 | +6,118.38 | +13,369.76 |
| `COUNCIL STALL` | 24 | 45.8% | -6,998.24 | -291.59 | +6,328.74 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +30,850.51 | +1,341.33 | +6,212.49 |
| `COUNCIL TIME` | 15 | 100.0% | +491,326.47 | +32,755.10 | +7,226.78 |
| `COUNCIL TP` | 10 | 100.0% | +637,007.41 | +63,700.74 | +4,276.09 |
| `TAKEOVER by ts_c20_9y` | 6 | 50.0% | +67,515.64 | +11,252.61 | +2,203.36 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -52,680.02 | -10,536.00 | +1,317.02 |
| `STOP (premium -10.2 %)` | 5 | 0.0% | -47,251.77 | -9,450.35 | +1,160.27 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -51,566.26 | -10,313.25 | +1,318.01 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 41 | 147 | 74/73 | +257,284.03 | -41,644.34 | 11 | +199,629.67 |
| `COMPRESSION` | 36 | 84 | 44/40 | +87,591.35 | +2,164.76 | 7 | -63,185.72 |
| `UNCERTAIN` | 25 | 73 | 32/41 | -54,320.98 | -86,285.50 | 5 | -29,970.92 |
| `RANGE` | 33 | 70 | 35/35 | +8,912.24 | -43,319.51 | 9 | +32,601.62 |
| `WARMING` | 29 | 50 | 30/20 | +201,768.38 | +88,225.45 | 3 | +65,550.29 |
| `EXHAUSTION` | 14 | 17 | 7/10 | -9,296.41 | -30,637.74 | 2 | +1,106.85 |
| `BREAKOUT` | 10 | 14 | 6/8 | -94,276.96 | -127,012.39 | 1 | -37,518.11 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 232t, 53%W, +470,910.32, `PE`: 230t, 47%W, -58,224.87
- **Month**: `2026-10`: 96t, 53%W, +139,413.79 (fees +32,436.46), `2026-11`: 189t, 55%W, +573,477.30 (fees +56,720.45), `2026-12`: 177t, 44%W, -300,205.64 (fees +47,667.64)
- **Entry IST**: `09:15-09:44`: 64t, 58%W, +249,515.00, `09:45-10:29`: 92t, 41%W, -60,424.92, `10:30-11:59`: 108t, 45%W, -124,276.76, `12:00-13:59`: 146t, 57%W, +535,472.45, `14:00-14:59`: 52t, 50%W, -187,600.32
- **Hold sec**: `<30s`: 7t, 43%W, -34,836.52, `30-119s`: 53t, 21%W, -499,191.75, `120-599s`: 190t, 48%W, -108,441.87, `600-1799s`: 168t, 59%W, +939,130.41, `>=1800s`: 44t, 64%W, +116,025.18

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+138,806.83`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+137,449.45`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+128,021.21`; 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+81,775.78`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+78,029.79`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-115,528.36`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,999.35`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-39,592.29`; 2026-10-26 `22750CE` 333.0s `COUNCIL SL` `-33,002.44`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-30,350.01`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +397,661.65 | +227,180.81 | -170,480.84 | 16 | -1 | 1/0 | -168,370.85 | -8,991.70 | -161,489.14 | 0/0 | -196,341.58 |
| `failed_followthrough` | early | 22 | +723,507.77 | +557,605.27 | -165,902.50 | 10 | -1 | 1/0 | -162,476.31 | -24,101.14 | -141,801.36 | 0/0 | -191,763.24 |
| `failed_followthrough` | later | 22 | -325,846.12 | -330,424.46 | -4,578.34 | 6 | 0 | 0/0 | -5,894.54 | +15,109.44 | -19,687.78 | 0/0 | -18,267.00 |
| `failed_followthrough` | strict | 31 | +168,213.68 | +92.19 | -168,121.49 | 13 | 0 | 0/0 | -166,018.17 | -15,913.88 | -152,207.61 | 0/0 | -181,810.15 |
| `failed_thrust` | all | 44 | +397,661.65 | +461,472.52 | +63,810.87 | -16 | -3 | 1/0 | +75,684.22 | +64,505.66 | -694.79 | 16/12 | +39,737.39 |
| `failed_thrust` | early | 22 | +723,507.77 | +746,229.42 | +22,721.65 | -10 | -1 | 1/0 | +30,970.03 | +26,105.83 | -3,384.18 | 10/7 | -1,351.83 |
| `failed_thrust` | later | 22 | -325,846.12 | -284,756.90 | +41,089.22 | -6 | -2 | 0/0 | +44,714.19 | +38,399.83 | +2,689.39 | 6/5 | +20,339.84 |
| `failed_thrust` | strict | 31 | +168,213.68 | +208,734.93 | +40,521.25 | -11 | -3 | 0/0 | +48,781.70 | +38,702.51 | +1,818.74 | 11/8 | +18,721.41 |
| `premium_refusal` | all | 44 | +397,661.65 | +363,434.24 | -34,227.41 | 0 | 1 | 0/0 | -32,483.15 | -31,058.37 | -3,169.04 | 0/2 | -34,227.41 |
| `premium_refusal` | early | 22 | +723,507.77 | +689,280.36 | -34,227.41 | 0 | 1 | 0/0 | -32,483.15 | -31,058.37 | -3,169.04 | 0/2 | -34,227.41 |
| `premium_refusal` | later | 22 | -325,846.12 | -325,846.12 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +168,213.68 | +168,213.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +397,661.65 | +397,661.65 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +723,507.77 | +723,507.77 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -325,846.12 | -325,846.12 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +168,213.68 | +168,213.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +397,661.65 | +523,615.18 | +125,953.53 | -36 | -1 | 1/0 | +152,602.06 | +111,996.14 | +13,957.39 | 36/25 | +103,545.22 |
| `trend_conflict` | early | 22 | +723,507.77 | +809,668.54 | +86,160.77 | -17 | -1 | 1/0 | +98,690.83 | +66,350.00 | +19,810.77 | 17/13 | +63,752.46 |
| `trend_conflict` | later | 22 | -325,846.12 | -286,053.36 | +39,792.76 | -19 | 0 | 0/0 | +53,911.23 | +45,646.14 | -5,853.38 | 19/12 | +21,294.12 |
| `trend_conflict` | strict | 31 | +168,213.68 | +246,978.52 | +78,764.84 | -27 | -2 | 1/0 | +98,836.98 | +75,115.70 | +3,649.14 | 27/17 | +56,356.53 |
| `unconfirmed_recovery` | all | 44 | +397,661.65 | +331,829.81 | -65,831.84 | -39 | 4 | 2/0 | -28,443.36 | -76,216.65 | +10,384.81 | 39/42 | -93,173.69 |
| `unconfirmed_recovery` | early | 22 | +723,507.77 | +662,532.67 | -60,975.10 | -21 | 2 | 1/0 | -38,273.62 | -84,743.19 | +23,768.09 | 21/25 | -88,316.95 |
| `unconfirmed_recovery` | later | 22 | -325,846.12 | -330,702.86 | -4,856.74 | -18 | 2 | 1/0 | +9,830.26 | +8,526.54 | -13,383.28 | 18/17 | -29,450.39 |
| `unconfirmed_recovery` | strict | 31 | +168,213.68 | +167,759.84 | -453.84 | -27 | 1 | 2/0 | +21,733.93 | +3,752.33 | -4,206.17 | 27/24 | -27,795.69 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `158` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`82`** (of which `≥+5%`: **`33`**, `≥+10%`: **`8`**, `≥+15%`: **`4`**)
- Closed daily balance went `>0` then ended `<0`: **`7`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 21 | -49,468.25 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 7 | -24,563.98 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+17,191.11`, closed peak `+17,191.11`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-22,062.04**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
