# Agent 106 Evidence Dossier — `n02_relax`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Transient impact decay
- **Code pointer**: `apex/engine/gen2.py Gen2._n02 and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: The entry opposes a modeled transient displacement as its peak decays. Signal key n02_relax.
- **Prior candidate hypothesis (treat as unverified)**: Separate impact decay from a reversal in order flow by recomputing the residual after the latest flow impulse. | Risk: Re-estimating the residual can delay the fade. | Check: Reject if residual fades do not outperform the plain mean-reversion control on common displacements.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `249 of 479`, losing days `22 of 30`, avg `-0.47`, ex-best2 `-0.52`, cause: costs; does not beat the plain fade, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -173,147.20 | +5,677.75 | +178,824.95 | -3,847.72 | -3,856.99 | 16/28/1 | -236,198.21 | -202,874.45 | 668 (373/293/2, 43.9%) | 0 | 0/0 | 2026-12-08 (+46,174.53) / 2026-12-01 (-42,417.03) |
| Early 22d (≤20 Nov) | 22 | -102,108.18 | -6,610.50 | +95,497.68 | -4,641.28 | -2,150.61 | 9/13/0 | -127,892.41 | -118,231.01 | 360 (205/153/2, 42.5%) | 0 | 0/0 | 2026-11-13 (+16,668.78) / 2026-11-04 (-27,642.76) |
| Later 23d (≥23 Nov) | 23 | -71,039.02 | +12,288.25 | +83,327.27 | -3,088.65 | -4,199.51 | 7/15/1 | -134,090.03 | -96,854.14 | 308 (168/140/0, 45.5%) | 0 | 0/0 | 2026-12-08 (+46,174.53) / 2026-12-01 (-42,417.03) |
| 21–24 Dec | 4 | +19,462.24 | +33,426.25 | +13,964.01 | +4,865.56 | +3,392.64 | 3/1/0 | -2,096.55 | -4,199.51 | 48 (29/19/0, 39.6%) | 0 | 0/0 | 2026-12-23 (+16,876.48) / 2026-12-24 (-4,199.51) |
| Strict whole | 32 | -119,800.77 | +9,798.75 | +129,599.52 | -3,743.77 | -3,588.97 | 12/19/1 | -182,851.78 | -160,635.72 | 481 (270/210/1, 43.7%) | 0 | 0/0 | 2026-12-08 (+46,174.53) / 2026-12-01 (-42,417.03) |
- Defective 19 Oct (excluded above): `-12,593.61`, closes `6`
- Stale exits: `1`, gap trades: `8`; fill-basis counts: `{'source/source': 668}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+5,677.75` → after-fee `-173,147.20` (fees `+178,824.95`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-3,847.72` vs `conductor` `-8,716.07`, vs `futures_only` `-6,938.89`, vs `random_entry` `+19.35`
- Daily Pearson corr: vs `conductor` `-0.004`, vs `futures_only` `0.249`, vs `random_entry` `-0.256`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TARGET` | 373 | 85.3% | +651,201.05 | +1,745.85 | +101,414.45 |
| `STOP` | 237 | 2.5% | -776,792.35 | -3,277.60 | +61,652.60 |
| `HOLD-LIMIT` | 37 | 37.8% | -18,926.72 | -511.53 | +10,086.72 |
| `REBUILD (transient impact -9.1 pts, beyond its 6.4-pt peak)` | 1 | 100.0% | +1,233.89 | +1,233.89 | +267.61 |
| `REBUILD (transient impact +7.3 pts, beyond its 5.9-pt peak)` | 1 | 0.0% | -163.41 | -163.41 | +293.41 |
| `REBUILD (transient impact +10.0 pts, beyond its 8.0-pt peak)` | 1 | 0.0% | -2,606.14 | -2,606.14 | +266.14 |
| `REBUILD (transient impact -8.8 pts, beyond its 6.5-pt peak)` | 1 | 0.0% | -3,745.26 | -3,745.26 | +264.51 |
| `REBUILD (transient impact -11.0 pts, beyond its 8.4-pt peak)` | 1 | 0.0% | -1,437.98 | -1,437.98 | +251.73 |
| `REBUILD (transient impact -7.9 pts, beyond its 6.1-pt peak)` | 1 | 100.0% | +813.81 | +813.81 | +242.44 |
| `REBUILD (transient impact -6.4 pts, beyond its 5.0-pt peak)` | 1 | 0.0% | -942.49 | -942.49 | +279.49 |
| `REBUILD (transient impact -12.8 pts, beyond its 8.4-pt peak)` | 1 | 0.0% | -969.90 | -969.90 | +287.40 |
| `REBUILD (transient impact -6.9 pts, beyond its 5.5-pt peak)` | 1 | 0.0% | -1,690.91 | -1,690.91 | +280.41 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 40 | 173 | 81/92 | -83,955.02 | -100,329.45 | 0 | -92,336.82 |
| `COMPRESSION` | 40 | 170 | 86/84 | -56,956.21 | -66,419.27 | 0 | -36,512.19 |
| `UNCERTAIN` | 41 | 127 | 66/61 | -40,295.83 | -65,315.79 | 0 | -3,923.62 |
| `DIRECTIONAL` | 37 | 115 | 48/67 | -91,308.39 | -112,660.63 | 0 | -70,326.57 |
| `EXHAUSTION` | 28 | 46 | 25/21 | -4,332.12 | -9,737.26 | 0 | +5,086.89 |
| `BREAKOUT` | 20 | 25 | 12/13 | -29,642.82 | -33,964.96 | 0 | -16,782.94 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 338t, 53%W, -54,556.78, `PE`: 330t, 50%W, -118,590.42
- **Month**: `2026-10`: 100t, 54%W, -5,912.28 (fees +26,978.78), `2026-11`: 336t, 53%W, -96,208.10 (fees +89,327.85), `2026-12`: 232t, 49%W, -71,026.82 (fees +62,518.32)
- **Entry IST**: `09:15-09:44`: 104t, 45%W, -57,472.97, `09:45-10:29`: 119t, 46%W, -83,496.89, `10:30-11:59`: 147t, 55%W, -10,526.60, `12:00-13:59`: 181t, 54%W, +6,049.33, `14:00-14:59`: 93t, 56%W, -18,404.09, `15:00+`: 24t, 50%W, -9,295.98
- **Hold sec**: `<30s`: 332t, 52%W, -94,488.51, `30-119s`: 268t, 52%W, -63,484.95, `120-599s`: 67t, 48%W, -14,280.41, `600-1799s`: 1t, 0%W, -893.33

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26100PE` 97.2s `TARGET` `+15,042.09`; 2026-12-22 `25450PE` 45.0s `TARGET` `+12,527.29`; 2026-12-22 `25450PE` 5.2s `TARGET` `+10,302.64`; 2026-12-08 `25950CE` 37.0s `TARGET` `+9,851.41`; 2026-12-08 `26150PE` 180.1s `HOLD-LIMIT` `+9,147.28`
**Losers**: 2026-12-22 `25500PE` 49.5s `STOP` `-18,376.82`; 2026-11-23 `25350CE` 34.4s `STOP` `-17,708.82`; 2026-12-15 `26000PE` 11.9s `STOP` `-14,570.30`; 2026-12-15 `26000PE` 12.0s `STOP` `-14,545.38`; 2026-11-03 `23750PE` 44.0s `STOP` `-13,838.01`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -306,490.39 | -338,554.00 | -32,063.61 | 3 | 1 | 0/0 | -31,837.43 | -33,203.11 | +1,139.50 | 0/0 | -35,755.00 |
| `failed_followthrough` | early | 22 | -167,024.89 | -165,642.56 | +1,382.33 | 0 | 0 | 0/0 | +1,284.02 | +1,537.54 | -155.21 | 0/0 | +603.34 |
| `failed_followthrough` | later | 22 | -139,465.50 | -172,911.44 | -33,445.94 | 3 | 1 | 0/0 | -33,121.45 | -34,740.65 | +1,294.71 | 0/0 | -37,137.33 |
| `failed_followthrough` | strict | 31 | -214,795.25 | -247,783.34 | -32,988.09 | 3 | 1 | 0/0 | -32,759.59 | -34,127.59 | +1,139.50 | 0/0 | -36,679.48 |
| `failed_thrust` | all | 44 | -306,490.39 | -258,260.41 | +48,229.98 | -30 | 1 | 0/0 | +73,488.18 | +48,284.78 | -54.80 | 30/32 | +35,587.46 |
| `failed_thrust` | early | 22 | -167,024.89 | -150,314.29 | +16,710.60 | -18 | 2 | 0/0 | +33,142.33 | +16,067.09 | +643.51 | 18/22 | +5,326.16 |
| `failed_thrust` | later | 22 | -139,465.50 | -107,946.12 | +31,519.38 | -12 | -1 | 0/0 | +40,345.85 | +32,217.69 | -698.31 | 12/10 | +18,876.86 |
| `failed_thrust` | strict | 31 | -214,795.25 | -181,166.45 | +33,628.80 | -18 | 0 | 0/0 | +51,012.29 | +34,053.79 | -424.99 | 18/23 | +20,986.28 |
| `premium_refusal` | all | 44 | -306,490.39 | -309,321.64 | -2,831.25 | 0 | 0 | 0/0 | -1,286.13 | -3,326.08 | +494.83 | 0/3 | -2,831.25 |
| `premium_refusal` | early | 22 | -167,024.89 | -168,872.97 | -1,848.08 | 0 | 0 | 0/0 | -794.23 | -1,851.76 | +3.68 | 0/2 | -1,848.08 |
| `premium_refusal` | later | 22 | -139,465.50 | -140,448.67 | -983.17 | 0 | 0 | 0/0 | -491.90 | -1,474.32 | +491.15 | 0/1 | -983.17 |
| `premium_refusal` | strict | 31 | -214,795.25 | -216,643.33 | -1,848.08 | 0 | 0 | 0/0 | -794.23 | -1,851.76 | +3.68 | 0/2 | -1,848.08 |
| `spread_toll` | all | 44 | -306,490.39 | -306,490.39 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -167,024.89 | -167,024.89 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -139,465.50 | -139,465.50 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -214,795.25 | -214,795.25 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -306,490.39 | -186,857.95 | +119,632.44 | -80 | 2 | 0/0 | +176,193.68 | +126,679.59 | -7,047.15 | 80/58 | +101,188.88 |
| `trend_conflict` | early | 22 | -167,024.89 | -104,535.03 | +62,489.86 | -38 | 3 | 0/0 | +91,627.85 | +66,505.69 | -4,015.83 | 38/34 | +50,093.59 |
| `trend_conflict` | later | 22 | -139,465.50 | -82,322.92 | +57,142.58 | -42 | -1 | 0/0 | +84,565.83 | +60,173.90 | -3,031.32 | 42/24 | +38,699.02 |
| `trend_conflict` | strict | 31 | -214,795.25 | -130,694.20 | +84,101.05 | -63 | 1 | 0/0 | +125,782.47 | +92,837.89 | -8,736.84 | 63/39 | +65,657.49 |
| `unconfirmed_recovery` | all | 44 | -306,490.39 | -144,905.42 | +161,584.97 | -170 | 3 | 0/0 | +303,272.13 | +175,827.31 | -14,242.34 | 170/158 | +137,024.20 |
| `unconfirmed_recovery` | early | 22 | -167,024.89 | -104,562.23 | +62,462.66 | -82 | 3 | 0/0 | +132,639.73 | +65,583.15 | -3,120.49 | 82/83 | +42,031.82 |
| `unconfirmed_recovery` | later | 22 | -139,465.50 | -40,343.19 | +99,122.31 | -88 | 0 | 0/0 | +170,632.40 | +110,244.16 | -11,121.85 | 88/75 | +74,561.54 |
| `unconfirmed_recovery` | strict | 31 | -214,795.25 | -96,780.60 | +118,014.65 | -120 | 2 | 0/0 | +217,606.09 | +130,052.32 | -12,037.67 | 120/109 | +93,453.88 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `265` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`104`** (of which `≥+5%`: **`3`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`8`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 16 | +5,434.00 | +6,045.00 | pnl_rs(gross) |
| 2026-12-17 | 21 | -4,485.00 | +5,463.25 | pnl_rs(gross) |
| 2026-12-18 | 20 | -11,547.25 | +87.75 | pnl_rs(gross) |
| 2026-12-21 | 6 | +2,057.25 | +2,057.25 | pnl_rs(gross) |
| 2026-12-22 | 16 | +29,503.50 | +38,756.25 | pnl_rs(gross) |
| 2026-12-23 | 9 | +11,680.50 | +14,150.50 | pnl_rs(gross) |
| 2026-12-24 | 12 | -5,216.25 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 18 | -2,723.50 | +8,011.25 | pnl_rs(gross) |

### 2026-12-28 Trades (18 closes, day close `-2,723.50`, closed peak `+8,011.25`, metric `pnl_rs(gross)`)
- 09:26:32→09:26:46 `NIFTY|OPT|2026-12-29|25350|PE` 147.40→143.55 | peak `+0.00 pts (+0.0%)` worst `-5.300000000000011` | `STOP` | **-2,502.50**
- 09:36:57→09:37:07 `NIFTY|OPT|2026-12-29|25150|CE` 153.25→154.10 | peak `+0.85 pts (+0.6%)` worst `-4.650000000000006` | `REBUILD (transient impact -9.7 pts, beyond its 7.8-pt peak)` | **+497.25**
- 09:39:38→09:40:06 `NIFTY|OPT|2026-12-29|25300|PE` 124.60→130.65 | peak `+6.05 pts (+4.9%)` worst `-2.049999999999997` | `TARGET` | **+4,719.00**
- 09:41:24→09:42:11 `NIFTY|OPT|2026-12-29|25300|PE` 113.30→108.00 | peak `+0.00 pts (+0.0%)` worst `-6.549999999999997` | `STOP` | **-4,478.50**
- 10:06:03→10:06:40 `NIFTY|OPT|2026-12-29|25150|CE` 113.65→119.80 | peak `+8.05 pts (+7.1%)` worst `0.0` | `TARGET` | **+5,196.75**
- 10:12:12→10:12:16 `NIFTY|OPT|2026-12-29|25150|CE` 121.85→125.25 | peak `+3.40 pts (+2.8%)` worst `-0.3499999999999943` | `TARGET` | **+2,873.00**
- 10:18:10→10:18:55 `NIFTY|OPT|2026-12-29|25400|PE` 133.35→122.35 | peak `+0.75 pts (+0.6%)` worst `-13.399999999999991` | `STOP` | **-8,580.00**
- 10:24:14→10:24:29 `NIFTY|OPT|2026-12-29|25450|PE` 136.40→138.45 | peak `+2.40 pts (+1.8%)` worst `-2.5` | `TARGET` | **+1,465.75**
- 10:26:33→10:27:17 `NIFTY|OPT|2026-12-29|25400|PE` 112.20→117.90 | peak `+5.70 pts (+5.1%)` worst `0.0` | `TARGET` | **+4,816.50**
- 10:31:13→10:32:02 `NIFTY|OPT|2026-12-29|25450|PE` 132.45→135.65 | peak `+4.05 pts (+3.1%)` worst `-1.0` | `TARGET` | **+2,496.00**
- 10:44:33→10:47:33 `NIFTY|OPT|2026-12-29|25450|PE` 121.05→118.35 | peak `+5.85 pts (+4.8%)` worst `-4.1499999999999915` | `HOLD-LIMIT` | **-2,281.50**
- 11:34:53→11:36:15 `NIFTY|OPT|2026-12-29|25300|CE` 134.75→140.05 | peak `+5.55 pts (+4.1%)` worst `-0.9499999999999886` | `TARGET` | **+3,789.50**
- 12:11:14→12:12:19 `NIFTY|OPT|2026-12-29|25250|CE` 117.80→113.25 | peak `+1.40 pts (+1.2%)` worst `-5.25` | `STOP` | **-4,140.50**
- 12:40:33→12:41:01 `NIFTY|OPT|2026-12-29|25250|CE` 117.45→117.85 | peak `+2.55 pts (+2.2%)` worst `-0.29999999999999716` | `TARGET` | **+338.00**
- 13:02:01→13:02:25 `NIFTY|OPT|2026-12-29|25250|CE` 125.00→127.20 | peak `+2.95 pts (+2.4%)` worst `-1.9000000000000057` | `TARGET` | **+1,716.00**
- ... (3 more trades on 28 Dec omitted for dossier brevity)
