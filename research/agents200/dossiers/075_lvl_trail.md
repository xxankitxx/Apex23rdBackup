# Agent 075 Evidence Dossier — `lvl_trail`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Level and gain trail
- **Code pointer**: `apex/engine/paper.py _hard_stop_gain_trail and _level_book_exit`
- **Exact mechanic (Doc 209/choices)**: A 10% hard stop and smoothed premium trail supplement the level exit.
- **Prior candidate hypothesis (treat as unverified)**: Record which of level rejection and gain floor fires first. When only a level fires and bid highs still rise, use the next bid reversal as the sale event. | Risk: The extra quote costs money on fast reversals. | Check: Reject if level-first delays lose net on the exact same entry quantities.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `122 of 197`, losing days `21 of 29`, avg `-0.14`, ex-best2 `-0.60`, cause: Same buys; the -10 % stop shortens the big losses but turned 8 winners into losers and no loser into a winner, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +18,497.14 | +110,227.00 | +91,729.86 | +411.05 | -6,286.73 | 18/26/1 | -145,957.89 | -235,698.63 | 327 (132/195/0, 59.6%) | 0 | 0/0 | 2026-10-23 (+90,789.50) / 2026-12-08 (-45,172.83) |
| Early 22d (≤20 Nov) | 22 | +201,864.28 | +246,977.25 | +45,112.97 | +9,175.65 | +7,358.14 | 14/8/0 | +54,638.35 | -73,783.81 | 154 (74/80/0, 51.9%) | 0 | 0/0 | 2026-10-23 (+90,789.50) / 2026-11-03 (-38,947.74) |
| Later 23d (≥23 Nov) | 23 | -183,367.14 | -136,750.25 | +46,616.89 | -7,972.48 | -12,318.68 | 4/18/1 | -285,969.63 | -235,698.63 | 173 (58/115/0, 66.5%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-45,172.83) |
| 21–24 Dec | 4 | -30,318.02 | -21,333.00 | +8,985.02 | -7,579.51 | -7,897.21 | 0/4/0 | -27,537.22 | -30,318.02 | 31 (11/20/0, 64.5%) | 0 | 0/0 | 2026-12-21 (-396.09) / 2026-12-23 (-14,127.51) |
| Strict whole | 32 | -138,746.15 | -76,358.75 | +62,387.40 | -4,335.82 | -9,574.38 | 10/21/1 | -260,593.11 | -224,048.02 | 229 (86/143/0, 62.4%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-45,172.83) |
- Defective 19 Oct (excluded above): `+104,220.02`, closes `14`
- Stale exits: `0`, gap trades: `40`; fill-basis counts: `{'source/source': 327}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+110,227.00` → after-fee `+18,497.14` (fees `+91,729.86`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+411.05` vs `conductor` `-4,457.31`, vs `futures_only` `-2,680.13`, vs `random_entry` `+4,278.12`
- Daily Pearson corr: vs `conductor` `0.560`, vs `futures_only` `-0.101`, vs `random_entry` `0.082`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `lvl_trail_be` (99.1%, 327/327 vs 330), `spot_dual_lvl` (94.2%, 309/327 vs 310), `spot_dual_rg` (90.9%, 299/327 vs 301), `spot_dual` (87.2%, 299/327 vs 315), `lvl_trail_rx_c10` (81.3%, 279/327 vs 295), `t28_st20` (81.0%, 277/327 vs 292)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 97 | 21.6% | -370,283.80 | -3,817.36 | +26,996.05 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 22 | 0.0% | -220,284.20 | -10,012.92 | +5,754.95 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 8 | 0.0% | -77,080.90 | -9,635.11 | +1,986.40 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 7 | 0.0% | -72,938.02 | -10,419.72 | +2,055.52 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 7 | 0.0% | -73,219.07 | -10,459.87 | +1,891.32 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 7 | 0.0% | -59,758.76 | -8,536.97 | +1,622.76 |
| `STOP` | 7 | 0.0% | -53,685.10 | -7,669.30 | +1,724.10 |
| `TIME (15:00 book flatten)` | 6 | 50.0% | +7,169.78 | +1,194.96 | +1,650.72 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 5 | 0.0% | -49,901.34 | -9,980.27 | +1,278.09 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 4 | 0.0% | -35,058.49 | -8,764.62 | +887.99 |
| `STOP (premium -10.8 %, hard stop -10 %)` | 3 | 0.0% | -41,471.46 | -13,823.82 | +1,044.71 |
| `STOP (premium -11.3 %, hard stop -10 %)` | 3 | 0.0% | -40,730.03 | -13,576.68 | +1,086.53 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 118 | 45/73 | -2,484.34 | -56,212.26 | 12 | -2,959.50 |
| `UNCERTAIN` | 23 | 60 | 29/31 | +237,586.24 | +135,361.30 | 8 | +85,174.24 |
| `COMPRESSION` | 28 | 58 | 25/33 | +34,147.13 | +5,289.67 | 5 | +8,225.79 |
| `RANGE` | 19 | 47 | 13/34 | -174,330.21 | -202,310.14 | 1 | -118,710.74 |
| `WARMING` | 17 | 22 | 8/14 | -52,724.52 | -79,648.45 | 0 | -81,467.88 |
| `EXHAUSTION` | 7 | 14 | 3/11 | -59,516.73 | -63,176.13 | 0 | -23,696.84 |
| `BREAKOUT` | 5 | 8 | 2/6 | -37,087.32 | -48,846.22 | 0 | -33,925.15 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 146t, 42%W, +107,170.30, `PE`: 181t, 36%W, -88,673.16
- **Month**: `2026-10`: 58t, 47%W, +120,827.37 (fees +17,398.38), `2026-11`: 131t, 44%W, +100,189.79 (fees +36,261.46), `2026-12`: 138t, 31%W, -202,520.02 (fees +38,070.02)
- **Entry IST**: `09:15-09:44`: 42t, 45%W, +102,207.94, `09:45-10:29`: 50t, 30%W, -80,658.48, `10:30-11:59`: 88t, 39%W, -41,596.51, `12:00-13:59`: 105t, 43%W, +126,464.18, `14:00-14:59`: 42t, 33%W, -87,919.99
- **Hold sec**: `<30s`: 17t, 6%W, -93,040.61, `30-119s`: 93t, 15%W, -517,074.55, `120-599s`: 128t, 48%W, +277,153.94, `600-1799s`: 65t, 62%W, +333,861.71, `>=1800s`: 24t, 42%W, +17,596.65

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-11-17 `25500PE` 389.3s `BOOK at 25400 25400.0 (best 25399.2 could not break it) (locked +18 % at 13:03:58)` `+49,400.91`; 2026-12-15 `25900CE` 347.8s `LOCK (104.70 fell 10.9 % from best 117.50; armed +18 % at 13:13:39)` `+48,388.59`; 2026-11-09 `24900CE` 335.0s `TRAIL (locked +18 % at 14:12:51)` `+45,279.11`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+40,986.16`
**Losers**: 2026-12-15 `26000PE` 86.1s `STOP (premium -10.8 %, hard stop -10 %)` `-23,799.93`; 2026-12-15 `25900CE` 56.0s `STOP (premium -11.2 %, hard stop -10 %)` `-21,690.31`; 2026-11-17 `25450PE` 101.6s `TRAIL` `-21,655.11`; 2026-11-09 `25100PE` 89.2s `STOP (premium -11.4 %, hard stop -10 %)` `-20,826.35`; 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %, hard stop -10 %)` `-18,107.48`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -54,409.75 | -45,401.20 | +9,008.55 | 7 | 0 | 1/0 | +9,329.89 | -4,959.70 | +13,968.25 | 0/0 | -1,664.28 |
| `failed_followthrough` | early | 22 | +131,839.26 | +145,820.11 | +13,980.85 | 3 | 1 | 0/0 | +13,316.30 | -668.21 | +14,649.06 | 0/0 | +3,308.02 |
| `failed_followthrough` | later | 23 | -186,249.01 | -191,221.31 | -4,972.30 | 4 | -1 | 1/0 | -3,986.41 | -4,291.49 | -680.81 | 0/0 | -11,945.38 |
| `failed_followthrough` | strict | 32 | -167,360.08 | -170,897.57 | -3,537.49 | 5 | 0 | 1/0 | -2,532.38 | -9,994.03 | +6,456.54 | 0/0 | -14,210.32 |
| `failed_thrust` | all | 45 | -54,409.75 | -41,503.03 | +12,906.72 | -41 | -1 | 6/0 | +46,452.38 | +15,725.46 | -2,818.74 | 41/24 | -57,521.98 |
| `failed_thrust` | early | 22 | +131,839.26 | +53,464.16 | -78,375.10 | -17 | 1 | 4/0 | -58,689.32 | -66,024.16 | -12,350.94 | 17/15 | -97,107.84 |
| `failed_thrust` | later | 23 | -186,249.01 | -94,967.19 | +91,281.82 | -24 | -2 | 2/0 | +105,141.70 | +81,749.62 | +9,532.20 | 24/9 | +20,853.12 |
| `failed_thrust` | strict | 32 | -167,360.08 | -134,362.03 | +32,998.05 | -30 | -1 | 4/0 | +54,072.23 | +26,268.72 | +6,729.33 | 30/17 | -37,430.65 |
| `premium_refusal` | all | 45 | -54,409.75 | -43,435.30 | +10,974.45 | -1 | 0 | 0/0 | +10,958.73 | +10,579.65 | +394.80 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | +131,839.26 | +142,813.71 | +10,974.45 | -1 | 0 | 0/0 | +10,958.73 | +10,579.65 | +394.80 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -186,249.01 | -186,249.01 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -167,360.08 | -167,360.08 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -54,409.75 | -54,409.75 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +131,839.26 | +131,839.26 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -186,249.01 | -186,249.01 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -167,360.08 | -167,360.08 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -54,409.75 | -11,723.67 | +42,686.08 | -39 | -2 | 7/0 | +72,576.08 | +45,299.13 | -2,613.05 | 39/26 | +16,749.27 |
| `trend_conflict` | early | 22 | +131,839.26 | +128,579.75 | -3,259.51 | -17 | 0 | 4/0 | +12,573.46 | -3,023.10 | -236.41 | 17/16 | -29,196.32 |
| `trend_conflict` | later | 23 | -186,249.01 | -140,303.42 | +45,945.59 | -22 | -2 | 3/0 | +60,002.62 | +48,322.23 | -2,376.64 | 22/10 | +26,767.11 |
| `trend_conflict` | strict | 32 | -167,360.08 | -164,433.55 | +2,926.53 | -25 | -3 | 4/0 | +21,324.59 | +7,339.60 | -4,413.07 | 25/16 | -16,251.95 |
| `unconfirmed_recovery` | all | 45 | -54,409.75 | -108,644.50 | -54,234.75 | -58 | -5 | 8/0 | -11,091.39 | -30,995.59 | -23,239.16 | 58/44 | -74,119.27 |
| `unconfirmed_recovery` | early | 22 | +131,839.26 | +70,010.48 | -61,828.78 | -28 | -2 | 4/0 | -35,341.13 | -54,467.26 | -7,361.52 | 28/29 | -81,713.30 |
| `unconfirmed_recovery` | later | 23 | -186,249.01 | -178,654.98 | +7,594.03 | -30 | -3 | 4/0 | +24,249.74 | +23,471.67 | -15,877.64 | 30/15 | -7,709.05 |
| `unconfirmed_recovery` | strict | 32 | -167,360.08 | -151,079.18 | +16,280.90 | -40 | -6 | 3/0 | +41,964.88 | +32,828.87 | -16,547.97 | 40/25 | -3,231.91 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `131` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`84`** (of which `≥+5%`: **`40`**, `≥+10%`: **`9`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -24,735.75 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +8,758.75 | +14,872.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -5,716.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 22 | +31,430.75 | +50,524.50 | pnl_rs(gross) |
| 2026-12-23 | 4 | -12,704.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -1,332.50 | +20,520.50 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
