# Agent 105 Evidence Dossier — `n02_ctl_mr`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Mean reversion control
- **Code pointer**: `apex/engine/gen2.py Gen2._ctl_mr and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: A 30-second price displacement and one-point turn trigger a fade. Signal key ctl_mr.
- **Prior candidate hypothesis (treat as unverified)**: Scale the required turn by the prevailing futures spread using a minimum of the original one point. | Risk: Widening spreads may coincide with a genuine reversal. | Check: Reject if immediate re-breaks fail to decline after adjusting for missed gains.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `1062 of 1957`, losing days `27 of 30`, avg `-0.37`, ex-best2 `-0.39`, cause: costs on 65 trades a day, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -749,036.66 | +60,921.25 | +809,957.91 | -16,645.26 | -18,732.00 | 10/34/1 | -896,423.22 | -803,248.56 | 3033 (1467/1560/6, 51.4%) | 0 | 0/0 | 2026-11-16 (+92,845.29) / 2026-11-03 (-69,530.08) |
| Early 22d (≤20 Nov) | 22 | -366,748.61 | +57,967.00 | +424,715.61 | -16,670.39 | -19,654.51 | 6/16/0 | -492,266.32 | -376,538.00 | 1604 (780/822/2, 51.2%) | 0 | 0/0 | 2026-11-16 (+92,845.29) / 2026-11-03 (-69,530.08) |
| Later 23d (≥23 Nov) | 23 | -382,288.05 | +2,954.25 | +385,242.30 | -16,621.22 | -18,732.00 | 4/18/1 | -463,226.75 | -426,710.56 | 1429 (687/738/4, 51.6%) | 0 | 0/0 | 2026-12-01 (+54,541.27) / 2026-11-23 (-52,079.95) |
| 21–24 Dec | 4 | +29,065.19 | +107,432.00 | +78,366.81 | +7,266.30 | +9,012.54 | 3/1/0 | -8,227.80 | -15,357.32 | 238 (127/111/0, 46.6%) | 0 | 0/0 | 2026-12-22 (+26,397.43) / 2026-12-21 (-15,357.32) |
| Strict whole | 32 | -563,760.04 | +773.50 | +564,533.54 | -17,617.50 | -22,581.01 | 6/25/1 | -711,146.60 | -607,076.38 | 2106 (1011/1090/5, 51.8%) | 0 | 0/0 | 2026-11-16 (+92,845.29) / 2026-11-03 (-69,530.08) |
- Defective 19 Oct (excluded above): `+28,802.14`, closes `36`
- Stale exits: `3`, gap trades: `48`; fill-basis counts: `{'source/source': 3033}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+60,921.25` → after-fee `-749,036.66` (fees `+809,957.91`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-16,645.26` vs `conductor` `-21,513.62`, vs `futures_only` `-19,736.44`, vs `random_entry` `-12,778.19`
- Daily Pearson corr: vs `conductor` `0.054`, vs `futures_only` `0.019`, vs `random_entry` `0.074`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP` | 1423 | 1.7% | -4,872,622.49 | -3,424.19 | +371,005.24 |
| `TARGET` | 1301 | 96.8% | +4,212,465.56 | +3,237.87 | +354,476.69 |
| `HOLD-LIMIT` | 309 | 44.7% | -88,879.73 | -287.64 | +84,475.98 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 42 | 741 | 340/401 | -288,081.83 | -317,823.75 | 1 | -236,284.04 |
| `COMPRESSION` | 42 | 698 | 309/389 | -305,568.22 | -328,305.97 | 0 | -208,662.35 |
| `DIRECTIONAL` | 42 | 654 | 292/362 | -303,981.59 | -334,803.67 | 1 | -226,435.00 |
| `UNCERTAIN` | 42 | 491 | 224/267 | -220,460.38 | -254,883.47 | 1 | -221,684.06 |
| `EXHAUSTION` | 40 | 188 | 92/96 | +25,368.02 | -9,784.64 | 0 | +51,657.93 |
| `BREAKOUT` | 37 | 122 | 67/55 | +33,309.94 | +2,578.80 | 2 | +50,700.67 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 1480t, 47%W, -307,597.94, `PE`: 1553t, 47%W, -441,438.72
- **Month**: `2026-10`: 594t, 48%W, -101,987.37 (fees +159,440.87), `2026-11`: 1387t, 47%W, -411,462.36 (fees +359,540.36), `2026-12`: 1052t, 47%W, -235,586.93 (fees +290,976.68)
- **Entry IST**: `09:15-09:44`: 348t, 44%W, -144,520.62, `09:45-10:29`: 519t, 45%W, -236,510.60, `10:30-11:59`: 723t, 46%W, -182,582.63, `12:00-13:59`: 955t, 49%W, -50,154.02, `14:00-14:59`: 400t, 47%W, -127,706.64, `15:00+`: 88t, 51%W, -7,562.15
- **Hold sec**: `<30s`: 911t, 45%W, -309,348.42, `30-119s`: 1503t, 47%W, -431,604.33, `120-599s`: 619t, 49%W, -8,083.91

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-22 `25350PE` 92.1s `TARGET` `+31,171.59`; 2026-12-08 `25950CE` 126.9s `TARGET` `+29,762.60`; 2026-12-22 `25400PE` 68.1s `TARGET` `+27,211.67`; 2026-12-22 `25350CE` 154.9s `TARGET` `+27,061.03`; 2026-12-22 `25400CE` 53.9s `TARGET` `+26,385.89`
**Losers**: 2026-12-22 `25350PE` 75.2s `STOP` `-39,441.99`; 2026-12-22 `25350CE` 36.6s `STOP` `-36,293.09`; 2026-12-08 `25950CE` 70.0s `STOP` `-34,494.58`; 2026-12-22 `25250CE` 144.5s `STOP` `-28,695.44`; 2026-12-08 `26050PE` 104.3s `STOP` `-28,526.12`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 43 | -1,059,414.06 | -1,042,504.22 | +16,909.84 | 7 | 0 | 0/0 | +12,416.59 | +25,528.42 | -8,618.58 | 0/0 | +7,196.38 |
| `failed_followthrough` | early | 21 | -532,105.27 | -529,404.76 | +2,700.51 | 5 | 0 | 0/0 | +2,340.96 | +4,424.52 | -1,724.01 | 0/0 | -659.81 |
| `failed_followthrough` | later | 22 | -527,308.79 | -513,099.46 | +14,209.33 | 2 | 0 | 0/0 | +10,075.63 | +21,103.90 | -6,894.57 | 0/0 | +4,495.87 |
| `failed_followthrough` | strict | 31 | -790,706.85 | -775,733.43 | +14,973.42 | 6 | 0 | 0/0 | +10,971.46 | +21,480.21 | -6,506.79 | 0/0 | +5,259.96 |
| `failed_thrust` | all | 43 | -1,059,414.06 | -703,903.29 | +355,510.77 | -553 | -1 | 1/0 | +696,748.79 | +365,988.06 | -10,477.29 | 552/473 | +311,791.64 |
| `failed_thrust` | early | 21 | -532,105.27 | -345,567.54 | +186,537.73 | -292 | -1 | 0/0 | +365,741.96 | +200,665.62 | -14,127.89 | 291/253 | +156,643.00 |
| `failed_thrust` | later | 22 | -527,308.79 | -358,335.75 | +168,973.04 | -261 | 0 | 1/0 | +331,006.83 | +165,322.44 | +3,650.60 | 261/220 | +125,253.91 |
| `failed_thrust` | strict | 31 | -790,706.85 | -575,757.29 | +214,949.56 | -392 | -1 | 1/0 | +470,093.82 | +232,424.21 | -17,474.65 | 392/348 | +171,230.43 |
| `premium_refusal` | all | 43 | -1,059,414.06 | -1,077,670.08 | -18,256.02 | -7 | 1 | 1/0 | -9,311.61 | -18,897.71 | +641.69 | 7/12 | -28,942.34 |
| `premium_refusal` | early | 21 | -532,105.27 | -536,391.42 | -4,286.15 | -5 | 0 | 0/0 | +1,664.28 | -3,803.81 | -482.34 | 5/7 | -9,286.92 |
| `premium_refusal` | later | 22 | -527,308.79 | -541,278.66 | -13,969.87 | -2 | 1 | 1/0 | -10,975.89 | -15,093.90 | +1,124.03 | 2/5 | -24,656.19 |
| `premium_refusal` | strict | 31 | -790,706.85 | -817,903.08 | -27,196.23 | -3 | 1 | 1/0 | -20,913.71 | -23,472.67 | -3,723.56 | 3/10 | -37,882.55 |
| `spread_toll` | all | 43 | -1,059,414.06 | -1,059,414.06 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 21 | -532,105.27 | -532,105.27 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -527,308.79 | -527,308.79 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -790,706.85 | -790,706.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 43 | -1,059,414.06 | -847,516.40 | +211,897.66 | -335 | -2 | 1/0 | +421,680.56 | +230,609.66 | -18,712.00 | 334/298 | +188,881.89 |
| `trend_conflict` | early | 21 | -532,105.27 | -455,569.08 | +76,536.19 | -156 | 0 | 0/0 | +180,091.72 | +88,044.37 | -11,508.18 | 155/158 | +55,997.87 |
| `trend_conflict` | later | 22 | -527,308.79 | -391,947.32 | +135,361.47 | -179 | -2 | 1/0 | +241,588.84 | +142,565.29 | -7,203.82 | 179/140 | +112,345.70 |
| `trend_conflict` | strict | 31 | -790,706.85 | -682,053.40 | +108,653.45 | -234 | -1 | 1/0 | +263,243.36 | +144,184.16 | -35,530.71 | 234/212 | +85,637.68 |
| `unconfirmed_recovery` | all | 43 | -1,059,414.06 | -511,616.75 | +547,797.31 | -667 | -2 | 2/0 | +947,535.81 | +598,036.25 | -50,238.94 | 666/534 | +505,574.29 |
| `unconfirmed_recovery` | early | 21 | -532,105.27 | -258,242.10 | +273,863.17 | -349 | -1 | 1/0 | +480,601.35 | +294,741.48 | -20,878.31 | 349/283 | +235,756.30 |
| `unconfirmed_recovery` | later | 22 | -527,308.79 | -253,374.65 | +273,934.14 | -318 | -1 | 1/0 | +466,934.46 | +303,294.77 | -29,360.63 | 317/251 | +231,711.12 |
| `unconfirmed_recovery` | strict | 31 | -790,706.85 | -349,122.75 | +441,584.10 | -475 | -3 | 1/0 | +713,276.05 | +495,513.39 | -53,929.29 | 474/360 | +399,361.08 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `1113` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`491`** (of which `≥+5%`: **`27`**, `≥+10%`: **`4`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`10`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 64 | -656.50 | +3,835.00 | pnl_rs(gross) |
| 2026-12-17 | 76 | +24,063.00 | +30,426.50 | pnl_rs(gross) |
| 2026-12-18 | 51 | -17,160.00 | +7,429.50 | pnl_rs(gross) |
| 2026-12-21 | 39 | -9,616.75 | +19,233.50 | pnl_rs(gross) |
| 2026-12-22 | 68 | +78,958.75 | +89,544.00 | pnl_rs(gross) |
| 2026-12-23 | 75 | -4,683.25 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 55 | +31,066.75 | +31,066.75 | pnl_rs(gross) |
| 2026-12-28 | 50 | -1,407.25 | +13,497.25 | pnl_rs(gross) |

### 2026-12-28 Trades (50 closes, day close `-1,407.25`, closed peak `+13,497.25`, metric `pnl_rs(gross)`)
- 09:25:35→09:26:11 `NIFTY|OPT|2026-12-29|25350|PE` 140.15→146.50 | peak `+7.90 pts (+5.6%)` worst `0.0` | `TARGET` | **+4,127.50**
- 09:27:14→09:27:49 `NIFTY|OPT|2026-12-29|25350|PE` 145.95→148.75 | peak `+2.80 pts (+1.9%)` worst `-3.9499999999999886` | `TARGET` | **+1,820.00**
- 09:30:01→09:30:15 `NIFTY|OPT|2026-12-29|25150|CE` 139.50→145.35 | peak `+5.85 pts (+4.2%)` worst `0.0` | `TARGET` | **+4,182.75**
- 09:31:50→09:32:38 `NIFTY|OPT|2026-12-29|25300|PE` 120.25→123.95 | peak `+5.35 pts (+4.4%)` worst `-2.200000000000003` | `TARGET` | **+3,367.00**
- 09:34:06→09:35:25 `NIFTY|OPT|2026-12-29|25350|PE` 145.85→142.85 | peak `+5.60 pts (+3.8%)` worst `-3.0` | `STOP` | **-2,145.00**
- 09:36:34→09:36:45 `NIFTY|OPT|2026-12-29|25200|CE` 121.90→117.45 | peak `+0.00 pts (+0.0%)` worst `-4.550000000000011` | `STOP` | **-4,049.50**
- 09:39:05→09:39:37 `NIFTY|OPT|2026-12-29|25150|CE` 142.00→136.40 | peak `+4.75 pts (+3.3%)` worst `-6.349999999999994` | `STOP` | **-4,004.00**
- 09:40:56→09:41:12 `NIFTY|OPT|2026-12-29|25300|PE` 122.50→113.10 | peak `+1.30 pts (+1.1%)` worst `-9.400000000000006` | `STOP` | **-7,332.00**
- 09:42:14→09:45:14 `NIFTY|OPT|2026-12-29|25350|PE` 138.20→135.00 | peak `+5.30 pts (+3.8%)` worst `-6.199999999999989` | `HOLD-LIMIT` | **-2,080.00**
- 09:56:38→09:58:23 `NIFTY|OPT|2026-12-29|25150|CE` 136.45→129.35 | peak `+3.75 pts (+2.7%)` worst `-7.099999999999994` | `STOP` | **-4,615.00**
- 10:01:40→10:04:41 `NIFTY|OPT|2026-12-29|25150|CE` 122.75→125.75 | peak `+8.75 pts (+7.1%)` worst `-1.4500000000000028` | `HOLD-LIMIT` | **+2,145.00**
- 10:05:49→10:08:49 `NIFTY|OPT|2026-12-29|25150|CE` 115.35→115.00 | peak `+7.15 pts (+6.2%)` worst `-1.75` | `HOLD-LIMIT` | **-273.00**
- 10:12:29→10:13:04 `NIFTY|OPT|2026-12-29|25300|PE` 125.15→118.65 | peak `+0.80 pts (+0.6%)` worst `-7.5` | `STOP` | **-4,647.50**
- 10:15:27→10:15:45 `NIFTY|OPT|2026-12-29|25350|PE` 136.80→134.35 | peak `+0.00 pts (+0.0%)` worst `-3.3000000000000114` | `STOP` | **-1,433.25**
- 10:17:39→10:18:13 `NIFTY|OPT|2026-12-29|25400|PE` 138.90→130.90 | peak `+0.00 pts (+0.0%)` worst `-8.0` | `STOP` | **-4,680.00**
- ... (35 more trades on 28 Dec omitted for dossier brevity)
