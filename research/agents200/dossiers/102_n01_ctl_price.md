# Agent 102 Evidence Dossier — `n01_ctl_price`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Price-turn control
- **Code pointer**: `apex/engine/gen2.py Gen2._ctl_px and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: A 60-second price excursion and reversal supply the price-only control under the model readiness path. Signal key ctl_price.
- **Prior candidate hypothesis (treat as unverified)**: Pair every ready event with its equivalent independent price control and isolate failures that coincide with model warmup. | Risk: Changing readiness can change exposure to quiet periods. | Check: Reject the readiness change if incremental independent events lose net.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `989 of 1762`, losing days `27 of 30`, avg `-0.77`, ex-best2 `-0.81`, cause: costs on 59 trades a day; signal worth nothing, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -1,318,104.16 | -637,357.50 | +680,746.66 | -29,291.20 | -31,583.42 | 8/36/1 | -1,384,417.55 | -1,318,104.16 | 2740 (1240/1498/2, 54.7%) | 0 | 0/0 | 2026-12-21 (+40,307.62) / 2026-12-01 (-87,725.13) |
| Early 22d (≤20 Nov) | 22 | -637,129.31 | -271,245.00 | +365,884.31 | -28,960.42 | -31,012.28 | 5/17/0 | -679,452.43 | -637,129.31 | 1442 (668/774/0, 53.7%) | 0 | 0/0 | 2026-11-13 (+26,005.77) / 2026-11-03 (-80,308.11) |
| Later 23d (≥23 Nov) | 23 | -680,974.85 | -366,112.50 | +314,862.35 | -29,607.60 | -36,411.14 | 3/19/1 | -741,063.73 | -680,974.85 | 1298 (572/724/2, 55.8%) | 0 | 0/0 | 2026-12-21 (+40,307.62) / 2026-12-01 (-87,725.13) |
| 21–24 Dec | 4 | -72,368.26 | -16,032.25 | +56,336.01 | -18,092.06 | -33,141.07 | 1/3/0 | -92,180.17 | -112,675.88 | 217 (96/121/0, 55.8%) | 0 | 0/0 | 2026-12-21 (+40,307.62) / 2026-12-22 (-46,393.74) |
| Strict whole | 32 | -877,422.45 | -401,254.75 | +476,167.70 | -27,419.45 | -27,097.61 | 7/24/1 | -937,511.33 | -877,422.45 | 1923 (879/1043/1, 54.2%) | 0 | 0/0 | 2026-12-21 (+40,307.62) / 2026-12-01 (-87,725.13) |
- Defective 19 Oct (excluded above): `-46,917.32`, closes `30`
- Stale exits: `5`, gap trades: `83`; fill-basis counts: `{'source/source': 2740}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-637,357.50` → after-fee `-1,318,104.16` (fees `+680,746.66`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-29,291.20` vs `conductor` `-34,159.56`, vs `futures_only` `-32,382.38`, vs `random_entry` `-25,424.14`
- Daily Pearson corr: vs `conductor` `-0.088`, vs `futures_only` `-0.055`, vs `random_entry` `-0.254`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `n01_ctl_price_ind` (98.7%, 2728/2740 vs 2753)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP` | 1335 | 0.3% | -5,531,086.74 | -4,143.14 | +323,588.99 |
| `TARGET` | 1061 | 99.8% | +4,252,701.76 | +4,008.20 | +270,124.99 |
| `HOLD-LIMIT` | 344 | 49.1% | -39,719.18 | -115.46 | +87,032.68 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 43 | 670 | 295/375 | -387,545.28 | -415,611.98 | 3 | -283,928.63 |
| `DIRECTIONAL` | 43 | 632 | 267/365 | -559,377.84 | -580,517.29 | 2 | -423,564.68 |
| `COMPRESSION` | 43 | 621 | 280/341 | -258,795.48 | -296,629.83 | 2 | -112,799.28 |
| `UNCERTAIN` | 43 | 474 | 211/263 | -172,744.59 | -214,198.88 | 3 | -72,464.15 |
| `EXHAUSTION` | 41 | 168 | 74/94 | -50,090.34 | -59,516.77 | 0 | -9,733.10 |
| `BREAKOUT` | 37 | 113 | 64/49 | +12,502.13 | -14,620.57 | 1 | -44,012.43 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 1374t, 45%W, -639,603.79, `PE`: 1366t, 45%W, -678,500.37
- **Month**: `2026-10`: 527t, 45%W, -273,907.39 (fees +129,337.64), `2026-11`: 1249t, 46%W, -536,938.66 (fees +313,816.41), `2026-12`: 964t, 44%W, -507,258.11 (fees +237,592.61)
- **Entry IST**: `09:15-09:44`: 314t, 41%W, -283,045.08, `09:45-10:29`: 467t, 45%W, -102,265.22, `10:30-11:59`: 669t, 45%W, -375,348.67, `12:00-13:59`: 839t, 46%W, -328,094.16, `14:00-14:59`: 369t, 47%W, -210,798.07, `15:00+`: 82t, 41%W, -18,552.96
- **Hold sec**: `<30s`: 423t, 36%W, -356,667.77, `30-119s`: 1259t, 43%W, -807,332.84, `120-599s`: 1055t, 50%W, -152,625.48, `600-1799s`: 3t, 33%W, -1,478.07

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26050PE` 123.3s `TARGET` `+49,259.60`; 2026-12-08 `26050PE` 62.2s `TARGET` `+34,141.70`; 2026-12-08 `25950CE` 138.3s `TARGET` `+24,822.19`; 2026-12-08 `26050PE` 300.2s `HOLD-LIMIT` `+23,193.50`; 2026-12-22 `25400PE` 232.3s `TARGET` `+21,832.82`
**Losers**: 2026-12-08 `26000PE` 254.1s `STOP` `-66,629.58`; 2026-12-08 `25950CE` 66.2s `STOP` `-51,910.25`; 2026-12-22 `25350CE` 102.3s `STOP` `-21,465.51`; 2026-12-22 `25400PE` 43.7s `STOP` `-21,409.61`; 2026-11-23 `25500PE` 66.8s `STOP` `-20,782.18`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -1,416,051.40 | -1,417,417.43 | -1,366.03 | 19 | 0 | 1/0 | -3,726.96 | -17,727.12 | +16,361.09 | 0/0 | -8,038.43 |
| `failed_followthrough` | early | 22 | -719,200.08 | -686,805.60 | +32,394.48 | 8 | 0 | 0/0 | +27,585.40 | +25,265.66 | +7,128.82 | 0/0 | +26,207.22 |
| `failed_followthrough` | later | 22 | -696,851.32 | -730,611.83 | -33,760.51 | 11 | 0 | 1/0 | -31,312.36 | -42,992.78 | +9,232.27 | 0/0 | -40,432.91 |
| `failed_followthrough` | strict | 31 | -946,502.27 | -963,935.97 | -17,433.70 | 12 | 0 | 1/0 | -16,942.11 | -31,753.16 | +14,319.46 | 0/0 | -24,106.10 |
| `failed_thrust` | all | 44 | -1,416,051.40 | -1,235,766.03 | +180,285.37 | -219 | -2 | 1/0 | +304,202.10 | +151,094.76 | +29,190.61 | 219/165 | +155,062.89 |
| `failed_thrust` | early | 22 | -719,200.08 | -606,557.29 | +112,642.79 | -118 | -1 | 0/0 | +177,924.82 | +110,571.92 | +2,070.87 | 118/95 | +88,875.24 |
| `failed_thrust` | later | 22 | -696,851.32 | -629,208.74 | +67,642.58 | -101 | -1 | 1/0 | +126,277.28 | +40,522.84 | +27,119.74 | 101/70 | +42,420.10 |
| `failed_thrust` | strict | 31 | -946,502.27 | -836,391.41 | +110,110.86 | -154 | -2 | 1/0 | +202,211.33 | +83,882.61 | +26,228.25 | 154/122 | +84,888.38 |
| `premium_refusal` | all | 44 | -1,416,051.40 | -1,444,442.39 | -28,390.99 | -3 | 0 | 1/0 | -19,885.98 | -36,905.20 | +8,514.21 | 3/12 | -31,809.39 |
| `premium_refusal` | early | 22 | -719,200.08 | -731,992.10 | -12,792.02 | -1 | 0 | 0/0 | -7,033.37 | -18,649.41 | +5,857.39 | 1/7 | -12,792.02 |
| `premium_refusal` | later | 22 | -696,851.32 | -712,450.29 | -15,598.97 | -2 | 0 | 1/0 | -12,852.61 | -18,255.79 | +2,656.82 | 2/5 | -19,017.37 |
| `premium_refusal` | strict | 31 | -946,502.27 | -970,004.14 | -23,501.87 | -2 | 0 | 1/0 | -18,184.32 | -30,290.74 | +6,788.87 | 2/9 | -26,920.27 |
| `spread_toll` | all | 44 | -1,416,051.40 | -1,416,051.40 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -719,200.08 | -719,200.08 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -696,851.32 | -696,851.32 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -946,502.27 | -946,502.27 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -1,416,051.40 | -1,024,791.23 | +391,260.17 | -329 | -2 | 2/0 | +563,457.63 | +444,971.24 | -53,711.07 | 329/274 | +338,903.80 |
| `trend_conflict` | early | 22 | -719,200.08 | -520,087.75 | +199,112.33 | -161 | -3 | 0/0 | +294,792.75 | +202,212.03 | -3,099.70 | 161/148 | +146,755.96 |
| `trend_conflict` | later | 22 | -696,851.32 | -504,703.48 | +192,147.84 | -168 | 1 | 2/0 | +268,664.88 | +242,759.21 | -50,611.37 | 168/126 | +165,853.90 |
| `trend_conflict` | strict | 31 | -946,502.27 | -643,718.19 | +302,784.08 | -233 | -2 | 2/0 | +417,371.98 | +358,073.86 | -55,289.78 | 233/190 | +250,427.71 |
| `unconfirmed_recovery` | all | 44 | -1,416,051.40 | -768,505.53 | +647,545.87 | -841 | -4 | 7/0 | +1,162,252.54 | +744,137.29 | -96,591.42 | 841/690 | +587,590.93 |
| `unconfirmed_recovery` | early | 22 | -719,200.08 | -397,440.22 | +321,759.86 | -453 | -2 | 2/0 | +607,953.34 | +353,874.80 | -32,114.94 | 453/380 | +261,804.92 |
| `unconfirmed_recovery` | later | 22 | -696,851.32 | -371,065.31 | +325,786.01 | -388 | -2 | 5/0 | +554,299.20 | +390,262.49 | -64,476.48 | 388/310 | +289,381.60 |
| `unconfirmed_recovery` | strict | 31 | -946,502.27 | -555,747.30 | +390,754.97 | -572 | -1 | 6/0 | +752,138.17 | +466,115.12 | -75,360.15 | 572/486 | +354,350.56 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `1018` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`504`** (of which `≥+5%`: **`44`**, `≥+10%`: **`14`**, `≥+15%`: **`5`**)
- Closed daily balance went `>0` then ended `<0`: **`12`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 55 | -15,174.25 | +12,431.25 | pnl_rs(gross) |
| 2026-12-17 | 72 | -16,006.25 | +2,603.25 | pnl_rs(gross) |
| 2026-12-18 | 46 | +24,498.50 | +64,831.00 | pnl_rs(gross) |
| 2026-12-21 | 38 | +77,805.00 | +77,805.00 | pnl_rs(gross) |
| 2026-12-22 | 58 | -63,124.75 | +20,351.50 | pnl_rs(gross) |
| 2026-12-23 | 67 | -16,237.00 | +29,578.25 | pnl_rs(gross) |
| 2026-12-24 | 52 | -3,760.25 | +22,256.00 | pnl_rs(gross) |
| 2026-12-28 | 51 | -7,455.50 | +7,247.50 | pnl_rs(gross) |

### 2026-12-28 Trades (51 closes, day close `-7,455.50`, closed peak `+7,247.50`, metric `pnl_rs(gross)`)
- 09:25:35→09:26:13 `NIFTY|OPT|2026-12-29|25350|PE` 140.15→151.30 | peak `+12.95 pts (+9.2%)` worst `0.0` | `TARGET` | **+7,247.50**
- 09:28:14→09:29:59 `NIFTY|OPT|2026-12-29|25150|CE` 149.65→139.55 | peak `+2.75 pts (+1.8%)` worst `-10.650000000000006` | `STOP` | **-7,221.50**
- 09:31:34→09:32:13 `NIFTY|OPT|2026-12-29|25150|CE` 143.15→147.45 | peak `+6.30 pts (+4.4%)` worst `-2.3499999999999943` | `TARGET` | **+2,795.00**
- 09:33:42→09:34:01 `NIFTY|OPT|2026-12-29|25300|PE` 122.50→115.50 | peak `+2.25 pts (+1.8%)` worst `-7.349999999999994` | `STOP` | **-5,460.00**
- 09:36:04→09:36:42 `NIFTY|OPT|2026-12-29|25350|PE` 140.05→144.40 | peak `+4.35 pts (+3.1%)` worst `-5.400000000000006` | `TARGET` | **+2,827.50**
- 09:37:56→09:38:24 `NIFTY|OPT|2026-12-29|25350|PE` 136.50→145.80 | peak `+9.30 pts (+6.8%)` worst `-4.349999999999994` | `TARGET` | **+6,649.50**
- 09:39:25→09:40:07 `NIFTY|OPT|2026-12-29|25150|CE` 144.90→132.20 | peak `+1.85 pts (+1.3%)` worst `-13.400000000000006` | `STOP` | **-9,080.50**
- 09:42:36→09:45:22 `NIFTY|OPT|2026-12-29|25350|PE` 142.95→130.25 | peak `+0.55 pts (+0.4%)` worst `-12.699999999999989` | `STOP` | **-8,255.00**
- 09:56:38→09:58:56 `NIFTY|OPT|2026-12-29|25150|CE` 136.45→130.00 | peak `+3.75 pts (+2.7%)` worst `-7.099999999999994` | `STOP` | **-4,192.50**
- 10:03:40→10:05:33 `NIFTY|OPT|2026-12-29|25300|PE` 127.95→137.25 | peak `+10.45 pts (+8.2%)` worst `-2.4000000000000057` | `TARGET` | **+6,045.00**
- 10:06:58→10:11:58 `NIFTY|OPT|2026-12-29|25300|PE` 130.05→130.15 | peak `+4.95 pts (+3.8%)` worst `-7.300000000000011` | `HOLD-LIMIT` | **+65.00**
- 10:13:12→10:15:02 `NIFTY|OPT|2026-12-29|25300|PE` 119.80→109.65 | peak `+2.80 pts (+2.3%)` worst `-11.75` | `STOP` | **-7,257.25**
- 10:16:24→10:17:22 `NIFTY|OPT|2026-12-29|25350|PE` 135.50→122.60 | peak `+0.50 pts (+0.4%)` worst `-12.900000000000006` | `STOP` | **-7,546.50**
- 10:18:24→10:18:55 `NIFTY|OPT|2026-12-29|25400|PE` 131.25→122.35 | peak `+0.25 pts (+0.2%)` worst `-11.299999999999997` | `STOP` | **-4,628.00**
- 10:20:54→10:22:02 `NIFTY|OPT|2026-12-29|25450|PE` 139.45→152.60 | peak `+13.15 pts (+9.4%)` worst `-3.3999999999999773` | `TARGET` | **+5,983.25**
- ... (36 more trades on 28 Dec omitted for dossier brevity)
