# Agent 127 Evidence Dossier — `spot_dc12_t12_first`

- **Cluster**: `06_spot_family`
- **Family**: First break
- **Code pointer**: `apex/engine/paper.py evaluate_spot_breakout`
- **Exact mechanic (Doc 209/choices)**: The retest extension is zero so the first break can fire.
- **Prior candidate hypothesis (treat as unverified)**: At the first print beyond the band, compare the aligned futures midpoint with the last midpoint inside the band. On divergence, wait for the next independent update. | Risk: Cash may lead futures. | Check: Reject if divergent first breaks do not reverse more often than aligned ones or if the delay costs net.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `768 of 1166`, losing days `22 of 29`, avg `-0.43`, ex-best2 `-0.51`, cause: same as parent with twice the trades, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -680,573.65 | -192,988.25 | +487,585.40 | -15,123.86 | -24,792.39 | 10/34/1 | -860,759.52 | -697,483.92 | 1865 (684/1179/2, 63.2%) | 0 | 0/0 | 2026-10-27 (+93,290.88) / 2026-11-03 (-63,766.40) |
| Early 22d (≤20 Nov) | 22 | -158,949.10 | +90,723.75 | +249,672.85 | -7,224.96 | -15,135.68 | 6/16/0 | -339,134.97 | -222,412.85 | 948 (360/587/1, 61.9%) | 0 | 0/0 | 2026-10-27 (+93,290.88) / 2026-11-03 (-63,766.40) |
| Later 23d (≥23 Nov) | 23 | -521,624.55 | -283,712.00 | +237,912.55 | -22,679.33 | -28,738.13 | 4/18/1 | -563,262.55 | -526,660.87 | 917 (324/592/1, 64.6%) | 0 | 0/0 | 2026-12-23 (+21,144.38) / 2026-12-21 (-58,463.81) |
| 21–24 Dec | 4 | -79,400.84 | -40,400.75 | +39,000.09 | -19,850.21 | -21,040.70 | 1/3/0 | -84,437.16 | -84,437.16 | 153 (56/96/1, 62.7%) | 0 | 0/0 | 2026-12-23 (+21,144.38) / 2026-12-21 (-58,463.81) |
| Strict whole | 32 | -645,058.47 | -304,333.25 | +340,725.22 | -20,158.08 | -28,203.24 | 7/24/1 | -753,097.84 | -666,202.85 | 1327 (485/841/1, 63.4%) | 0 | 0/0 | 2026-11-17 (+86,894.99) / 2026-11-03 (-63,766.40) |
- Defective 19 Oct (excluded above): `+74,724.78`, closes `30`
- Stale exits: `1`, gap trades: `90`; fill-basis counts: `{'source/source': 1865}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-192,988.25` → after-fee `-680,573.65` (fees `+487,585.40`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-15,123.86` vs `conductor` `-19,992.22`, vs `futures_only` `-18,215.04`, vs `random_entry` `-11,256.79`
- Daily Pearson corr: vs `conductor` `0.320`, vs `futures_only` `0.257`, vs `random_entry` `0.053`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `spot_dc12_t12_first_r003` (65.2%, 1444/1865 vs 1795)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 1694 | 29.7% | -2,754,630.24 | -1,626.11 | +438,527.49 |
| `STOP` | 26 | 0.0% | -126,098.53 | -4,849.94 | +6,417.28 |
| `STOP (futures: spot quote 9000000000 s old)` | 1 | 100.0% | +5,088.18 | +5,088.18 | +209.32 |
| `TRAIL (locked +18 % at 10:23:59)` | 1 | 100.0% | +8,920.26 | +8,920.26 | +244.74 |
| `TRAIL (locked +18 % at 12:53:06)` | 1 | 100.0% | +12,530.31 | +12,530.31 | +287.69 |
| `TRAIL (locked +18 % at 10:03:03)` | 1 | 100.0% | +13,918.78 | +13,918.78 | +254.47 |
| `TRAIL (locked +18 % at 13:38:57)` | 1 | 100.0% | +25,372.35 | +25,372.35 | +309.15 |
| `TRAIL (locked +18 % at 09:54:15)` | 1 | 100.0% | +19,574.93 | +19,574.93 | +256.57 |
| `TRAIL (locked +18 % at 09:57:41)` | 1 | 100.0% | +25,630.35 | +25,630.35 | +317.65 |
| `TRAIL (locked +18 % at 10:08:35)` | 1 | 100.0% | +18,490.73 | +18,490.73 | +385.27 |
| `TRAIL (locked +18 % at 11:34:30)` | 1 | 100.0% | +12,673.94 | +12,673.94 | +342.31 |
| `TRAIL (locked +18 % at 13:02:54)` | 1 | 100.0% | +7,495.06 | +7,495.06 | +285.44 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `COMPRESSION` | 43 | 455 | 157/298 | -80,389.40 | -148,241.42 | 13 | -27,880.49 |
| `DIRECTIONAL` | 43 | 445 | 154/291 | -94,618.53 | -134,200.19 | 11 | -86,670.46 |
| `RANGE` | 43 | 336 | 125/211 | +22,213.51 | -69,036.58 | 7 | -66,178.79 |
| `UNCERTAIN` | 43 | 293 | 105/188 | -87,725.21 | -144,644.97 | 6 | -221,877.79 |
| `WARMING` | 38 | 136 | 42/94 | -126,684.37 | -145,806.39 | 1 | -78,378.85 |
| `EXHAUSTION` | 41 | 114 | 52/62 | +168,377.68 | +117,827.67 | 5 | +163,469.99 |
| `BREAKOUT` | 26 | 51 | 18/33 | -10,789.85 | -58,867.96 | 0 | -77,658.53 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 933t, 36%W, -29,999.87, `PE`: 932t, 33%W, -650,573.78
- **Month**: `2026-10`: 365t, 35%W, -83,153.41 (fees +96,179.41), `2026-11`: 777t, 35%W, -162,471.87 (fees +205,105.37), `2026-12`: 723t, 34%W, -434,948.37 (fees +186,300.62)
- **Entry IST**: `09:15-09:44`: 144t, 34%W, -51,644.71, `09:45-10:29`: 292t, 35%W, -76,412.07, `10:30-11:59`: 474t, 32%W, -340,828.24, `12:00-13:59`: 604t, 34%W, -263,520.75, `14:00-14:59`: 272t, 41%W, +73,475.26, `15:00+`: 79t, 37%W, -21,643.14
- **Hold sec**: `<30s`: 98t, 7%W, -371,752.36, `30-119s`: 732t, 20%W, -1,488,351.94, `120-599s`: 966t, 45%W, +800,469.05, `600-1799s`: 69t, 78%W, +379,061.60

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25350CE` 532.8s `LOCK (113.40 fell 12.1 % from best 128.95; armed +18 % at 13:51:06)` `+47,800.15`; 2026-12-08 `25950CE` 37.2s `TRAIL (locked +18 % at 13:13:24)` `+44,797.20`; 2026-11-09 `24950CE` 53.2s `TRAIL (locked +18 % at 14:16:58)` `+42,027.10`; 2026-11-17 `25500PE` 440.6s `TRAIL (locked +18 % at 13:04:06)` `+40,318.64`; 2026-12-08 `26000CE` 361.7s `TRAIL (locked +18 % at 10:25:04)` `+38,572.96`
**Losers**: 2026-11-17 `25400CE` 329.8s `TRAIL` `-32,589.37`; 2026-12-08 `25950CE` 174.9s `TRAIL` `-27,740.65`; 2026-12-15 `25900CE` 157.0s `TRAIL` `-24,566.91`; 2026-11-17 `25500PE` 137.8s `TRAIL` `-24,524.60`; 2026-11-09 `25000CE` 30.5s `TRAIL` `-23,196.83`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -209,616.17 | -191,046.90 | +18,569.27 | 10 | -2 | 1/0 | +14,352.39 | +2,520.40 | +16,048.87 | 0/0 | +1,447.31 |
| `failed_followthrough` | early | 22 | +138,014.58 | +157,897.66 | +19,883.08 | 4 | 0 | 0/0 | +17,587.63 | +5,773.90 | +14,109.18 | 0/0 | +2,761.12 |
| `failed_followthrough` | later | 22 | -347,630.75 | -348,944.56 | -1,313.81 | 6 | -2 | 1/0 | -3,235.24 | -3,253.50 | +1,939.69 | 0/0 | -16,198.88 |
| `failed_followthrough` | strict | 31 | -395,174.92 | -400,369.20 | -5,194.28 | 7 | -2 | 1/0 | -7,844.45 | -2,218.74 | -2,975.54 | 0/0 | -20,079.35 |
| `failed_thrust` | all | 44 | -209,616.17 | -139,076.89 | +70,539.28 | -36 | -3 | 0/0 | +81,840.22 | +80,075.93 | -9,536.65 | 36/10 | +59,802.24 |
| `failed_thrust` | early | 22 | +138,014.58 | +157,852.54 | +19,837.96 | -14 | -1 | 0/0 | +26,709.27 | +17,136.86 | +2,701.10 | 14/7 | +12,350.93 |
| `failed_thrust` | later | 22 | -347,630.75 | -296,929.43 | +50,701.32 | -22 | -2 | 0/0 | +55,130.95 | +62,939.07 | -12,237.75 | 22/3 | +39,964.28 |
| `failed_thrust` | strict | 31 | -395,174.92 | -327,261.91 | +67,913.01 | -28 | -2 | 0/0 | +74,188.60 | +76,535.67 | -8,622.66 | 28/5 | +57,175.97 |
| `premium_refusal` | all | 44 | -209,616.17 | -202,160.69 | +7,455.48 | -5 | 0 | 0/0 | +7,798.54 | +8,872.26 | -1,416.78 | 5/1 | +263.95 |
| `premium_refusal` | early | 22 | +138,014.58 | +138,014.58 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 22 | -347,630.75 | -340,175.27 | +7,455.48 | -5 | 0 | 0/0 | +7,798.54 | +8,872.26 | -1,416.78 | 5/1 | +263.95 |
| `premium_refusal` | strict | 31 | -395,174.92 | -387,719.44 | +7,455.48 | -5 | 0 | 0/0 | +7,798.54 | +8,872.26 | -1,416.78 | 5/1 | +263.95 |
| `spread_toll` | all | 44 | -209,616.17 | -209,616.17 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +138,014.58 | +138,014.58 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -347,630.75 | -347,630.75 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -395,174.92 | -395,174.92 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -209,616.17 | -209,616.17 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | +138,014.58 | +138,014.58 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 22 | -347,630.75 | -347,630.75 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 31 | -395,174.92 | -395,174.92 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 44 | -209,616.17 | -280,797.36 | -71,181.19 | -15 | -1 | 1/0 | -58,982.73 | -51,913.42 | -19,267.77 | 15/9 | -76,513.55 |
| `unconfirmed_recovery` | early | 22 | +138,014.58 | +66,627.74 | -71,386.84 | -10 | -1 | 1/0 | -61,688.63 | -51,814.14 | -19,572.70 | 10/6 | -76,540.59 |
| `unconfirmed_recovery` | later | 22 | -347,630.75 | -347,425.10 | +205.65 | -5 | 0 | 0/0 | +2,705.90 | -99.28 | +304.93 | 5/3 | -5,126.71 |
| `unconfirmed_recovery` | strict | 31 | -395,174.92 | -440,974.52 | -45,799.60 | -13 | 0 | 1/0 | -37,356.69 | -43,742.12 | -2,057.48 | 13/6 | -51,131.96 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `704` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`416`** (of which `≥+5%`: **`82`**, `≥+10%`: **`18`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`11`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 38 | +17,485.00 | +29,220.75 | pnl_rs(gross) |
| 2026-12-17 | 42 | -20,302.75 | +4,413.50 | pnl_rs(gross) |
| 2026-12-18 | 33 | -7,738.25 | +28,304.25 | pnl_rs(gross) |
| 2026-12-21 | 39 | -48,321.00 | +7,221.50 | pnl_rs(gross) |
| 2026-12-22 | 41 | -30,654.00 | +58,113.25 | pnl_rs(gross) |
| 2026-12-23 | 38 | +33,806.50 | +41,723.50 | pnl_rs(gross) |
| 2026-12-24 | 33 | -6,656.00 | +18,856.50 | pnl_rs(gross) |
| 2026-12-28 | 38 | +34,911.50 | +66,196.00 | pnl_rs(gross) |

### 2026-12-28 Trades (38 closes, day close `+34,911.50`, closed peak `+66,196.00`, metric `pnl_rs(gross)`)
- 09:29:48→09:30:14 `NIFTY|OPT|2026-12-29|25300|PE` 127.00→123.10 | peak `+1.35 pts (+1.1%)` worst `-4.400000000000006` | `TRAIL` | **-3,042.00**
- 09:31:04→09:31:34 `NIFTY|OPT|2026-12-29|25300|PE` 130.35→123.65 | peak `+4.50 pts (+3.5%)` worst `-6.699999999999989` | `TRAIL` | **-4,790.50**
- 09:35:40→09:36:29 `NIFTY|OPT|2026-12-29|25200|CE` 127.85→122.15 | peak `+1.50 pts (+1.2%)` worst `-5.699999999999989` | `TRAIL` | **-4,075.50**
- 09:37:34→09:37:55 `NIFTY|OPT|2026-12-29|25200|CE` 129.80→125.70 | peak `+2.00 pts (+1.5%)` worst `-6.200000000000017` | `TRAIL` | **-2,665.00**
- 09:45:30→09:45:58 `NIFTY|OPT|2026-12-29|25200|CE` 131.55→130.60 | peak `+7.35 pts (+5.6%)` worst `-1.8500000000000227` | `TRAIL` | **-555.75**
- 09:54:15→10:00:20 `NIFTY|OPT|2026-12-29|25350|PE` 144.60→154.60 | peak `+18.65 pts (+12.9%)` worst `-2.0999999999999943` | `TRAIL` | **+5,850.00**
- 10:01:32→10:03:02 `NIFTY|OPT|2026-12-29|25300|PE` 130.85→123.65 | peak `+1.95 pts (+1.5%)` worst `-8.25` | `TRAIL` | **-4,680.00**
- 10:05:24→10:06:42 `NIFTY|OPT|2026-12-29|25300|PE` 136.30→129.35 | peak `+3.20 pts (+2.3%)` worst `-7.900000000000006` | `TRAIL` | **-4,065.75**
- 10:12:22→10:16:28 `NIFTY|OPT|2026-12-29|25150|CE` 125.15→147.70 | peak `+30.85 pts (+24.7%)` worst `-2.8500000000000085` | `TRAIL (locked +18 % at 10:15:25)` | **+14,657.50**
- 10:17:18→10:21:51 `NIFTY|OPT|2026-12-29|25200|CE` 125.00→184.65 | peak `+70.75 pts (+56.6%)` worst `-0.3499999999999943` | `TRAIL (locked +18 % at 10:17:31)` | **+42,649.75**
- 10:23:46→10:24:28 `NIFTY|OPT|2026-12-29|25300|CE` 123.75→116.05 | peak `+1.75 pts (+1.4%)` worst `-7.700000000000003` | `TRAIL` | **-8,508.50**
- 10:31:33→10:35:10 `NIFTY|OPT|2026-12-29|25300|CE` 120.80→112.40 | peak `+3.00 pts (+2.5%)` worst `-8.399999999999991` | `TRAIL` | **-8,736.00**
- 10:36:03→10:42:49 `NIFTY|OPT|2026-12-29|25300|CE` 120.20→117.25 | peak `+3.20 pts (+2.7%)` worst `-8.75` | `TRAIL` | **-2,876.25**
- 10:44:03→10:46:53 `NIFTY|OPT|2026-12-29|25300|CE` 124.20→122.15 | peak `+10.40 pts (+8.4%)` worst `-2.049999999999997` | `TRAIL` | **-1,865.50**
- 10:47:54→10:53:10 `NIFTY|OPT|2026-12-29|25300|CE` 131.65→141.55 | peak `+21.75 pts (+16.5%)` worst `-7.900000000000006` | `TRAIL` | **+8,365.50**
- ... (23 more trades on 28 Dec omitted for dossier brevity)
