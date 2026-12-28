# Agent 101 Evidence Dossier — `n01_ctl_flow`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Flow-only control
- **Code pointer**: `apex/engine/gen2.py Gen2._controls_1 and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: A 60-second standardized imbalance sets the direction without the absorption decision. Signal key ctl_flow.
- **Prior candidate hypothesis (treat as unverified)**: Normalize imbalance by traded volume at a stable midpoint and compare with the current raw-flow trigger in thin bursts. | Risk: Normalization can exaggerate tiny prints. | Check: Reject if low-volume trigger turnover rises without higher paid net.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `315 of 575`, losing days `20 of 30`, avg `-0.53`, ex-best2 `-0.65`, cause: costs; signal gone after one minute, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -407,793.01 | -196,647.75 | +211,145.26 | -9,062.07 | -7,647.43 | 12/32/1 | -545,565.91 | -422,144.88 | 794 (360/434/0, 54.7%) | 0 | 0/0 | 2026-12-01 (+79,343.61) / 2026-11-09 (-60,436.35) |
| Early 22d (≤20 Nov) | 22 | -241,054.45 | -135,343.00 | +105,711.45 | -10,957.02 | -12,254.42 | 5/17/0 | -311,693.74 | -290,013.28 | 400 (171/229/0, 57.2%) | 0 | 0/0 | 2026-11-17 (+58,429.29) / 2026-11-09 (-60,436.35) |
| Later 23d (≥23 Nov) | 23 | -166,738.56 | -61,304.75 | +105,433.81 | -7,249.50 | -5,361.68 | 7/15/1 | -257,445.63 | -185,531.55 | 394 (189/205/0, 52.0%) | 0 | 0/0 | 2026-12-01 (+79,343.61) / 2026-12-15 (-41,825.83) |
| 21–24 Dec | 4 | -57,461.06 | -35,958.00 | +21,503.06 | -14,365.26 | -19,092.67 | 1/3/0 | -55,961.42 | -68,824.52 | 84 (40/44/0, 52.4%) | 0 | 0/0 | 2026-12-24 (+11,363.46) / 2026-12-22 (-30,639.19) |
| Strict whole | 32 | -216,811.44 | -63,277.50 | +153,533.94 | -6,775.36 | -6,504.56 | 10/21/1 | -354,584.34 | -219,799.85 | 577 (262/315/0, 54.6%) | 0 | 0/0 | 2026-12-01 (+79,343.61) / 2026-12-15 (-41,825.83) |
- Defective 19 Oct (excluded above): `-9,809.85`, closes `6`
- Stale exits: `1`, gap trades: `27`; fill-basis counts: `{'source/source': 794}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-196,647.75` → after-fee `-407,793.01` (fees `+211,145.26`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-9,062.07` vs `conductor` `-13,930.43`, vs `futures_only` `-12,153.25`, vs `random_entry` `-5,195.00`
- Daily Pearson corr: vs `conductor` `-0.072`, vs `futures_only` `-0.169`, vs `random_entry` `-0.006`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP` | 382 | 1.3% | -1,803,121.64 | -4,720.21 | +98,941.89 |
| `TARGET` | 315 | 98.4% | +1,414,608.60 | +4,490.82 | +86,514.40 |
| `HOLD-LIMIT` | 97 | 40.2% | -19,279.97 | -198.76 | +25,688.97 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 42 | 255 | 108/147 | -171,178.64 | -234,221.43 | 2 | -55,617.23 |
| `RANGE` | 42 | 146 | 63/83 | -66,754.31 | -79,926.76 | 0 | -27,085.34 |
| `COMPRESSION` | 42 | 135 | 64/71 | -33,395.96 | -62,275.94 | 0 | -47,981.26 |
| `UNCERTAIN` | 41 | 132 | 57/75 | -125,706.00 | -145,267.76 | 0 | -97,238.66 |
| `BREAKOUT` | 29 | 63 | 25/38 | -52,253.69 | -74,901.06 | 1 | -45,669.57 |
| `EXHAUSTION` | 23 | 46 | 21/25 | -35,417.83 | -44,197.75 | 0 | -19,574.24 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 406t, 47%W, -42,724.44, `PE`: 388t, 42%W, -365,068.57
- **Month**: `2026-10`: 123t, 46%W, -92,358.05 (fees +33,877.55), `2026-11`: 358t, 41%W, -223,055.40 (fees +92,632.90), `2026-12`: 313t, 48%W, -92,379.56 (fees +84,634.81)
- **Entry IST**: `09:15-09:44`: 88t, 56%W, +8,440.84, `09:45-10:29`: 103t, 42%W, -75,388.02, `10:30-11:59`: 170t, 42%W, -128,560.06, `12:00-13:59`: 267t, 43%W, -218,007.40, `14:00-14:59`: 121t, 44%W, +1,191.02, `15:00+`: 45t, 51%W, +4,530.61
- **Hold sec**: `<30s`: 133t, 49%W, -19,367.35, `30-119s`: 355t, 45%W, -247,119.29, `120-599s`: 305t, 42%W, -139,762.75, `600-1799s`: 1t, 0%W, -1,543.62

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-01 `25850CE` 180.4s `TARGET` `+46,725.18`; 2026-12-22 `25350CE` 260.9s `TARGET` `+21,633.17`; 2026-11-17 `25550PE` 242.3s `TARGET` `+19,931.37`; 2026-11-17 `25500PE` 300.1s `HOLD-LIMIT` `+17,003.78`; 2026-12-08 `25950CE` 93.4s `TARGET` `+16,124.23`
**Losers**: 2026-12-15 `26000PE` 110.1s `STOP` `-22,518.37`; 2026-10-27 `22700CE` 25.7s `STOP` `-20,769.84`; 2026-12-08 `26050PE` 24.8s `STOP` `-20,006.42`; 2026-10-27 `22700PE` 208.2s `STOP` `-17,095.05`; 2026-10-27 `22750PE` 70.9s `STOP` `-16,650.11`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -484,706.43 | -515,264.16 | -30,557.73 | 10 | 0 | 0/0 | -29,744.51 | -31,818.02 | +1,260.29 | 0/0 | -35,121.56 |
| `failed_followthrough` | early | 22 | -252,850.92 | -254,201.32 | -1,350.40 | 4 | 0 | 0/0 | -1,444.92 | -570.90 | -779.50 | 0/0 | -5,914.23 |
| `failed_followthrough` | later | 22 | -231,855.51 | -261,062.84 | -29,207.33 | 6 | 0 | 0/0 | -28,299.59 | -31,247.12 | +2,039.79 | 0/0 | -32,016.05 |
| `failed_followthrough` | strict | 31 | -293,166.30 | -320,307.01 | -27,140.71 | 9 | 0 | 0/0 | -25,901.82 | -28,366.64 | +1,225.93 | 0/0 | -31,704.54 |
| `failed_thrust` | all | 44 | -484,706.43 | -507,399.00 | -22,692.57 | -13 | -2 | 1/0 | -15,126.04 | -12,172.73 | -10,519.84 | 13/8 | -33,436.44 |
| `failed_thrust` | early | 22 | -252,850.92 | -248,608.07 | +4,242.85 | -4 | -2 | 0/0 | +7,052.07 | +5,562.64 | -1,319.79 | 4/4 | -3,410.63 |
| `failed_thrust` | later | 22 | -231,855.51 | -258,790.93 | -26,935.42 | -9 | 0 | 1/0 | -22,178.11 | -17,735.37 | -9,200.05 | 9/4 | -37,679.29 |
| `failed_thrust` | strict | 31 | -293,166.30 | -325,247.46 | -32,081.16 | -11 | -1 | 1/0 | -25,999.31 | -20,954.39 | -11,126.77 | 11/6 | -42,825.03 |
| `premium_refusal` | all | 44 | -484,706.43 | -471,520.85 | +13,185.58 | -13 | 0 | 0/0 | +20,999.83 | +15,503.42 | -2,317.84 | 13/6 | +6,926.18 |
| `premium_refusal` | early | 22 | -252,850.92 | -252,888.28 | -37.36 | -4 | 0 | 0/0 | +2,673.14 | +390.98 | -428.34 | 4/3 | -4,777.10 |
| `premium_refusal` | later | 22 | -231,855.51 | -218,632.57 | +13,222.94 | -9 | 0 | 0/0 | +18,326.69 | +15,112.44 | -1,889.50 | 9/3 | +6,963.54 |
| `premium_refusal` | strict | 31 | -293,166.30 | -273,938.85 | +19,227.45 | -11 | 0 | 0/0 | +24,775.19 | +21,549.95 | -2,322.50 | 11/3 | +12,968.05 |
| `spread_toll` | all | 44 | -484,706.43 | -484,706.43 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -252,850.92 | -252,850.92 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -231,855.51 | -231,855.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -293,166.30 | -293,166.30 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -484,706.43 | -442,916.61 | +41,789.82 | -15 | -2 | 0/0 | +52,867.72 | +40,524.48 | +1,265.34 | 15/12 | +26,627.14 |
| `trend_conflict` | early | 22 | -252,850.92 | -232,810.00 | +20,040.92 | -8 | -2 | 0/0 | +25,072.00 | +20,829.48 | -788.56 | 8/4 | +4,878.24 |
| `trend_conflict` | later | 22 | -231,855.51 | -210,106.61 | +21,748.90 | -7 | 0 | 0/0 | +27,795.72 | +19,695.00 | +2,053.90 | 7/8 | +11,947.64 |
| `trend_conflict` | strict | 31 | -293,166.30 | -270,958.41 | +22,207.89 | -11 | -1 | 0/0 | +31,566.90 | +20,409.73 | +1,798.16 | 11/11 | +12,406.63 |
| `unconfirmed_recovery` | all | 44 | -484,706.43 | -457,423.76 | +27,282.67 | -28 | 0 | 0/0 | +50,237.48 | +22,261.22 | +5,021.45 | 28/24 | +17,481.41 |
| `unconfirmed_recovery` | early | 22 | -252,850.92 | -254,468.91 | -1,617.99 | -10 | 0 | 0/0 | +9,512.03 | -4,732.15 | +3,114.16 | 10/12 | -5,765.68 |
| `unconfirmed_recovery` | later | 22 | -231,855.51 | -202,954.85 | +28,900.66 | -18 | 0 | 0/0 | +40,725.45 | +26,993.37 | +1,907.29 | 18/12 | +19,099.40 |
| `unconfirmed_recovery` | strict | 31 | -293,166.30 | -270,914.00 | +22,252.30 | -20 | 0 | 0/0 | +37,958.14 | +18,874.19 | +3,378.11 | 20/16 | +12,451.04 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `352` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`150`** (of which `≥+5%`: **`14`**, `≥+10%`: **`5`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`5`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 26 | +18,599.75 | +22,964.50 | pnl_rs(gross) |
| 2026-12-17 | 24 | +6,158.75 | +14,251.25 | pnl_rs(gross) |
| 2026-12-18 | 19 | -4,481.75 | +14,134.25 | pnl_rs(gross) |
| 2026-12-21 | 16 | -25,080.25 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 21 | +643.50 | +20,377.50 | pnl_rs(gross) |
| 2026-12-23 | 25 | -19,259.50 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 28 | +25,057.50 | +27,072.50 | pnl_rs(gross) |
| 2026-12-28 | 22 | -4,810.00 | +7,328.75 | pnl_rs(gross) |

### 2026-12-28 Trades (22 closes, day close `-4,810.00`, closed peak `+7,328.75`, metric `pnl_rs(gross)`)
- 09:27:11→09:27:53 `NIFTY|OPT|2026-12-29|25200|CE` 124.55→118.30 | peak `+3.75 pts (+3.0%)` worst `-6.25` | `STOP` | **-4,875.00**
- 09:37:04→09:37:10 `NIFTY|OPT|2026-12-29|25350|PE` 143.00→136.80 | peak `+2.20 pts (+1.5%)` worst `-7.550000000000011` | `STOP` | **-4,030.00**
- 09:40:00→09:40:14 `NIFTY|OPT|2026-12-29|25150|CE` 137.20→131.50 | peak `+0.85 pts (+0.6%)` worst `-6.899999999999977` | `STOP` | **-3,705.00**
- 09:41:15→09:42:12 `NIFTY|OPT|2026-12-29|25150|CE` 145.15→152.80 | peak `+7.95 pts (+5.5%)` worst `-2.1500000000000057` | `TARGET` | **+4,475.25**
- 10:05:40→10:09:23 `NIFTY|OPT|2026-12-29|25300|PE` 136.50→123.70 | peak `+3.00 pts (+2.2%)` worst `-12.799999999999997` | `STOP` | **-8,320.00**
- 10:12:29→10:13:09 `NIFTY|OPT|2026-12-29|25150|CE` 122.80→128.50 | peak `+6.60 pts (+5.4%)` worst `-0.5` | `TARGET` | **+3,705.00**
- 10:17:28→10:17:32 `NIFTY|OPT|2026-12-29|25200|CE` 140.35→152.05 | peak `+11.70 pts (+8.3%)` worst `-2.049999999999983` | `TARGET` | **+6,844.50**
- 10:23:54→10:24:32 `NIFTY|OPT|2026-12-29|25300|CE` 121.70→113.60 | peak `+1.90 pts (+1.6%)` worst `-8.549999999999997` | `STOP` | **-5,791.50**
- 10:44:23→10:49:23 `NIFTY|OPT|2026-12-29|25300|CE` 132.45→129.10 | peak `+2.15 pts (+1.6%)` worst `-10.299999999999983` | `HOLD-LIMIT` | **-2,177.50**
- 11:10:52→11:15:52 `NIFTY|OPT|2026-12-29|25450|PE` 111.35→107.70 | peak `+6.10 pts (+5.5%)` worst `-4.549999999999997` | `HOLD-LIMIT` | **-2,609.75**
- 11:19:42→11:21:26 `NIFTY|OPT|2026-12-29|25300|CE` 135.05→143.00 | peak `+7.95 pts (+5.9%)` worst `-0.25` | `TARGET` | **+4,650.75**
- 11:33:45→11:38:45 `NIFTY|OPT|2026-12-29|25450|PE` 109.80→111.55 | peak `+5.50 pts (+5.0%)` worst `-5.75` | `HOLD-LIMIT` | **+1,365.00**
- 11:41:52→11:44:20 `NIFTY|OPT|2026-12-29|25450|PE` 120.25→130.55 | peak `+10.70 pts (+8.9%)` worst `-3.5` | `TARGET` | **+7,364.50**
- 12:10:27→12:12:19 `NIFTY|OPT|2026-12-29|25400|PE` 122.00→131.95 | peak `+10.50 pts (+8.6%)` worst `-1.0` | `TARGET` | **+7,761.00**
- 12:34:39→12:37:17 `NIFTY|OPT|2026-12-29|25250|CE` 124.20→127.35 | peak `+6.25 pts (+5.0%)` worst `-5.950000000000003` | `TARGET` | **+2,457.00**
- ... (7 more trades on 28 Dec omitted for dossier brevity)
