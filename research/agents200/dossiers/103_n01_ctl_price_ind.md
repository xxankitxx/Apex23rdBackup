# Agent 103 Evidence Dossier — `n01_ctl_price_ind`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Independent turn control
- **Code pointer**: `apex/engine/gen2.py Gen2._ctl_px and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: The price-only event runs independently of flow-model readiness. Signal key ctl_price_ind.
- **Prior candidate hypothesis (treat as unverified)**: Build a separate price-only twin using midpoint extremes with two distinct quote updates at the turn. | Risk: Sparse quotes can postpone the response. | Check: Reject if the new turn rule loses net in periods when the flow model has no reading.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `990 of 1770`, losing days `27 of 30`, avg `-0.75`, ex-best2 `-0.79`, cause: copy of n01_ctl_price, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -1,292,213.62 | -606,593.00 | +685,620.62 | -28,715.86 | -30,441.13 | 8/36/1 | -1,358,527.01 | -1,292,213.62 | 2753 (1249/1502/2, 54.6%) | 0 | 0/0 | 2026-12-21 (+40,307.62) / 2026-12-01 (-87,412.14) |
| Early 22d (≤20 Nov) | 22 | -640,158.34 | -273,952.25 | +366,206.09 | -29,098.11 | -31,012.28 | 5/17/0 | -682,481.46 | -640,158.34 | 1444 (668/776/0, 53.7%) | 0 | 0/0 | 2026-11-13 (+26,005.77) / 2026-11-03 (-80,308.11) |
| Later 23d (≥23 Nov) | 23 | -652,055.28 | -332,640.75 | +319,414.53 | -28,350.23 | -30,102.23 | 3/19/1 | -712,144.16 | -652,055.28 | 1309 (581/726/2, 55.5%) | 0 | 0/0 | 2026-12-21 (+40,307.62) / 2026-12-01 (-87,412.14) |
| 21–24 Dec | 4 | -47,842.00 | +11,904.75 | +59,746.75 | -11,960.50 | -22,272.93 | 1/3/0 | -73,705.99 | -88,149.62 | 223 (102/121/0, 54.3%) | 0 | 0/0 | 2026-12-21 (+40,307.62) / 2026-12-23 (-43,603.76) |
| Strict whole | 32 | -856,684.86 | -377,822.25 | +478,862.61 | -26,771.40 | -26,928.15 | 7/24/1 | -916,773.74 | -856,684.86 | 1929 (884/1044/1, 54.1%) | 0 | 0/0 | 2026-12-21 (+40,307.62) / 2026-12-01 (-87,412.14) |
- Defective 19 Oct (excluded above): `-46,917.32`, closes `30`
- Stale exits: `5`, gap trades: `84`; fill-basis counts: `{'source/source': 2753}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-606,593.00` → after-fee `-1,292,213.62` (fees `+685,620.62`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-28,715.86` vs `conductor` `-33,584.22`, vs `futures_only` `-31,807.04`, vs `random_entry` `-24,848.79`
- Daily Pearson corr: vs `conductor` `-0.123`, vs `futures_only` `-0.061`, vs `random_entry` `-0.208`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `n01_ctl_price` (98.7%, 2728/2753 vs 2740)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP` | 1339 | 0.3% | -5,581,826.94 | -4,168.65 | +325,137.19 |
| `TARGET` | 1065 | 99.8% | +4,319,565.86 | +4,055.93 | +271,991.89 |
| `HOLD-LIMIT` | 349 | 49.6% | -29,952.54 | -85.82 | +88,491.54 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 43 | 671 | 295/376 | -390,101.87 | -418,168.57 | 3 | -284,068.13 |
| `DIRECTIONAL` | 43 | 629 | 268/361 | -540,578.50 | -561,717.95 | 2 | -421,983.81 |
| `COMPRESSION` | 43 | 624 | 283/341 | -242,602.05 | -280,436.40 | 2 | -101,737.37 |
| `UNCERTAIN` | 43 | 478 | 213/265 | -173,680.75 | -215,135.04 | 4 | -70,608.65 |
| `EXHAUSTION` | 41 | 172 | 77/95 | -46,771.64 | -56,198.07 | 0 | -2,964.85 |
| `BREAKOUT` | 37 | 116 | 64/52 | -269.38 | -27,392.08 | 1 | -47,699.94 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 1379t, 45%W, -610,416.90, `PE`: 1374t, 45%W, -681,796.72
- **Month**: `2026-10`: 528t, 45%W, -276,448.31 (fees +129,434.56), `2026-11`: 1250t, 46%W, -537,426.77 (fees +314,041.27), `2026-12`: 975t, 44%W, -478,338.54 (fees +242,144.79)
- **Entry IST**: `09:15-09:44`: 316t, 41%W, -282,408.71, `09:45-10:29`: 467t, 45%W, -101,841.26, `10:30-11:59`: 671t, 45%W, -375,310.04, `12:00-13:59`: 846t, 46%W, -301,804.69, `14:00-14:59`: 370t, 47%W, -212,478.21, `15:00+`: 83t, 42%W, -18,370.71
- **Hold sec**: `<30s`: 424t, 36%W, -357,643.88, `30-119s`: 1260t, 43%W, -814,796.77, `120-599s`: 1066t, 50%W, -118,294.90, `600-1799s`: 3t, 33%W, -1,478.07

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26050PE` 123.3s `TARGET` `+49,259.60`; 2026-12-08 `26050PE` 62.2s `TARGET` `+34,141.70`; 2026-12-22 `25400PE` 232.3s `TARGET` `+27,590.72`; 2026-12-22 `25250CE` 156.8s `TARGET` `+27,145.07`; 2026-12-22 `25400CE` 222.9s `TARGET` `+25,929.89`
**Losers**: 2026-12-08 `26000PE` 254.1s `STOP` `-66,629.58`; 2026-12-08 `25950CE` 66.2s `STOP` `-51,910.25`; 2026-12-22 `25350CE` 102.3s `STOP` `-27,241.48`; 2026-12-22 `25400PE` 43.7s `STOP` `-26,383.16`; 2026-12-22 `25400PE` 245.0s `STOP` `-25,242.00`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -1,394,004.19 | -1,404,067.59 | -10,063.40 | 20 | 0 | 1/0 | -11,627.25 | -23,776.74 | +13,713.34 | 0/0 | -17,696.92 |
| `failed_followthrough` | early | 22 | -720,338.99 | -691,733.95 | +28,605.04 | 8 | 0 | 0/0 | +24,166.90 | +24,117.36 | +4,487.68 | 0/0 | +22,417.78 |
| `failed_followthrough` | later | 22 | -673,665.20 | -712,333.64 | -38,668.44 | 12 | 0 | 1/0 | -35,794.15 | -47,894.10 | +9,225.66 | 0/0 | -46,301.96 |
| `failed_followthrough` | strict | 31 | -929,062.75 | -953,744.57 | -24,681.82 | 13 | 0 | 1/0 | -23,555.82 | -39,690.64 | +15,008.82 | 0/0 | -32,315.34 |
| `failed_thrust` | all | 44 | -1,394,004.19 | -1,220,124.78 | +173,879.41 | -219 | -2 | 2/0 | +299,856.31 | +141,486.54 | +32,392.87 | 219/166 | +148,656.93 |
| `failed_thrust` | early | 22 | -720,338.99 | -606,478.26 | +113,860.73 | -119 | -1 | 0/0 | +179,878.96 | +113,617.27 | +243.46 | 119/95 | +90,093.18 |
| `failed_thrust` | later | 22 | -673,665.20 | -613,646.52 | +60,018.68 | -100 | -1 | 2/0 | +119,977.35 | +27,869.27 | +32,149.41 | 100/71 | +34,796.20 |
| `failed_thrust` | strict | 31 | -929,062.75 | -821,811.89 | +107,250.86 | -154 | -2 | 2/0 | +200,003.48 | +75,557.50 | +31,693.36 | 154/122 | +82,028.38 |
| `premium_refusal` | all | 44 | -1,394,004.19 | -1,422,677.81 | -28,673.62 | -3 | 0 | 1/0 | -20,442.35 | -36,905.20 | +8,231.58 | 3/12 | -32,092.02 |
| `premium_refusal` | early | 22 | -720,338.99 | -733,131.01 | -12,792.02 | -1 | 0 | 0/0 | -7,033.37 | -18,649.41 | +5,857.39 | 1/7 | -12,792.02 |
| `premium_refusal` | later | 22 | -673,665.20 | -689,546.80 | -15,881.60 | -2 | 0 | 1/0 | -13,408.98 | -18,255.79 | +2,374.19 | 2/5 | -19,300.00 |
| `premium_refusal` | strict | 31 | -929,062.75 | -952,847.25 | -23,784.50 | -2 | 0 | 1/0 | -18,740.69 | -30,290.74 | +6,506.24 | 2/9 | -27,202.90 |
| `spread_toll` | all | 44 | -1,394,004.19 | -1,394,004.19 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -720,338.99 | -720,338.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -673,665.20 | -673,665.20 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -929,062.75 | -929,062.75 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -1,394,004.19 | -1,004,545.79 | +389,458.40 | -329 | -3 | 2/0 | +565,781.86 | +442,208.93 | -52,750.53 | 329/275 | +337,102.03 |
| `trend_conflict` | early | 22 | -720,338.99 | -527,289.56 | +193,049.43 | -160 | -3 | 0/0 | +290,419.00 | +197,922.98 | -4,873.55 | 160/148 | +140,693.06 |
| `trend_conflict` | later | 22 | -673,665.20 | -477,256.23 | +196,408.97 | -169 | 0 | 2/0 | +275,362.86 | +244,285.95 | -47,876.98 | 169/127 | +169,255.27 |
| `trend_conflict` | strict | 31 | -929,062.75 | -618,533.16 | +310,529.59 | -234 | -3 | 2/0 | +426,591.73 | +360,667.67 | -50,138.08 | 234/190 | +258,173.22 |
| `unconfirmed_recovery` | all | 44 | -1,394,004.19 | -764,243.76 | +629,760.43 | -840 | -4 | 7/0 | +1,149,711.93 | +724,446.79 | -94,686.36 | 840/695 | +569,805.49 |
| `unconfirmed_recovery` | early | 22 | -720,338.99 | -407,167.96 | +313,171.03 | -451 | -2 | 2/0 | +599,702.87 | +343,382.79 | -30,211.76 | 451/380 | +253,216.09 |
| `unconfirmed_recovery` | later | 22 | -673,665.20 | -357,075.80 | +316,589.40 | -389 | -2 | 5/0 | +550,009.06 | +381,064.00 | -64,474.60 | 389/315 | +280,184.99 |
| `unconfirmed_recovery` | strict | 31 | -929,062.75 | -548,177.40 | +380,885.35 | -571 | -1 | 6/0 | +745,126.60 | +456,461.57 | -75,576.22 | 571/489 | +344,480.94 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `1026` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`506`** (of which `≥+5%`: **`45`**, `≥+10%`: **`14`**, `≥+15%`: **`5`**)
- Closed daily balance went `>0` then ended `<0`: **`10`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 55 | -15,174.25 | +12,431.25 | pnl_rs(gross) |
| 2026-12-17 | 72 | -16,006.25 | +2,603.25 | pnl_rs(gross) |
| 2026-12-18 | 46 | +24,498.50 | +64,831.00 | pnl_rs(gross) |
| 2026-12-21 | 38 | +77,805.00 | +77,805.00 | pnl_rs(gross) |
| 2026-12-22 | 59 | -59,962.50 | +33,244.25 | pnl_rs(gross) |
| 2026-12-23 | 68 | -13,341.25 | +35,181.25 | pnl_rs(gross) |
| 2026-12-24 | 56 | +4,208.75 | +22,256.00 | pnl_rs(gross) |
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
