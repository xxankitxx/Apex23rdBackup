# Agent 077 Evidence Dossier — `lvl_trail_re`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Trail re-entry
- **Code pointer**: `apex/engine/paper.py reentry_check`
- **Exact mechanic (Doc 209/choices)**: A quick repeat needs a stronger trigger and a trailing exit can require a cheaper option.
- **Prior candidate hypothesis (treat as unverified)**: Compare re-entry offers against the prior realizable sale after both fees. For a different strike, normalize the price gap by its delta exposure. | Risk: Delta normalization can favor thin strikes. | Check: Reject if re-entry cost per unit of delta fails to fall or repeat losses rise.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `113 of 184`, losing days `22 of 29`, avg `-0.27`, ex-best2 `-0.69`, cause: Same buys less the ones its re-buy rules refuse, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +187,923.85 | +274,914.25 | +86,990.40 | +4,176.09 | -6,286.73 | 18/26/1 | +874.03 | -252,162.15 | 302 (126/176/0, 58.3%) | 0 | 0/0 | 2026-11-09 (+96,260.32) / 2026-12-08 (-41,772.15) |
| Early 22d (≤20 Nov) | 22 | +383,182.31 | +427,518.00 | +44,335.69 | +17,417.38 | +11,867.33 | 15/7/0 | +196,132.49 | -44,380.02 | 139 (72/67/0, 48.2%) | 0 | 0/0 | 2026-11-09 (+96,260.32) / 2026-10-28 (-29,344.90) |
| Later 23d (≥23 Nov) | 23 | -195,258.46 | -152,603.75 | +42,654.71 | -8,489.50 | -11,948.31 | 3/19/1 | -280,457.65 | -252,162.15 | 163 (54/109/0, 66.9%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-41,772.15) |
| 21–24 Dec | 4 | -28,856.62 | -20,241.00 | +8,615.62 | -7,214.15 | -7,166.51 | 0/4/0 | -26,075.82 | -28,856.62 | 29 (10/19/0, 65.5%) | 0 | 0/0 | 2026-12-21 (-396.09) / 2026-12-23 (-14,127.51) |
| Strict whole | 32 | -50,748.14 | +8,778.25 | +59,526.39 | -1,585.88 | -9,681.60 | 9/22/1 | -207,442.79 | -240,511.54 | 214 (82/132/0, 61.7%) | 0 | 0/0 | 2026-11-17 (+83,029.12) / 2026-12-08 (-41,772.15) |
- Defective 19 Oct (excluded above): `+104,220.02`, closes `14`
- Stale exits: `0`, gap trades: `38`; fill-basis counts: `{'source/source': 302}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+274,914.25` → after-fee `+187,923.85` (fees `+86,990.40`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,176.09` vs `conductor` `-692.27`, vs `futures_only` `+1,084.91`, vs `random_entry` `+8,043.15`
- Daily Pearson corr: vs `conductor` `0.470`, vs `futures_only` `-0.074`, vs `random_entry` `-0.022`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `t28_gap` (98.3%, 298/302 vs 299), `t28_ts` (97.7%, 300/302 vs 305), `t28_gap_ts` (96.1%, 296/302 vs 302), `t28_mh15` (94.6%, 296/302 vs 307), `lvl_trail_rx` (93.8%, 289/302 vs 295), `lvl_trail_rx_be` (93.5%, 290/302 vs 298)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 82 | 23.2% | -325,213.98 | -3,966.02 | +23,555.48 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 23 | 0.0% | -228,299.87 | -9,926.08 | +6,376.87 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 8 | 0.0% | -70,618.91 | -8,827.36 | +1,969.16 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 7 | 0.0% | -65,992.46 | -9,427.49 | +1,817.96 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 7 | 0.0% | -71,877.11 | -10,268.16 | +1,894.86 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 5 | 0.0% | -47,529.85 | -9,505.97 | +1,214.10 |
| `TIME (15:00 book flatten)` | 5 | 40.0% | +2,221.84 | +444.37 | +1,268.66 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 5 | 0.0% | -51,056.34 | -10,211.27 | +1,334.59 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 4 | 0.0% | -37,380.15 | -9,345.04 | +934.65 |
| `TIME (expiry day, max hold 10 min)` | 3 | 66.7% | +46,163.28 | +15,387.76 | +938.97 |
| `STOP` | 3 | 0.0% | -17,888.78 | -5,962.93 | +667.03 |
| `STOP (premium -11.2 %, hard stop -10 %)` | 3 | 0.0% | -35,310.58 | -11,770.19 | +850.83 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 109 | 44/65 | +93,076.49 | +14,473.37 | 12 | +8,123.94 |
| `UNCERTAIN` | 23 | 58 | 27/31 | +156,760.47 | +54,535.53 | 6 | -13,143.28 |
| `COMPRESSION` | 27 | 54 | 24/30 | +28,983.08 | +9,203.56 | 4 | +11,954.23 |
| `RANGE` | 19 | 40 | 12/28 | -151,870.48 | -185,229.94 | 2 | -102,330.77 |
| `WARMING` | 16 | 20 | 8/12 | -19,974.78 | -46,898.71 | 0 | -48,718.14 |
| `EXHAUSTION` | 7 | 12 | 3/9 | -53,875.73 | -51,226.94 | 0 | -21,003.77 |
| `BREAKOUT` | 4 | 9 | 2/7 | +53,247.64 | -44,214.04 | 2 | +71,246.06 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 138t, 44%W, +140,089.98, `PE`: 164t, 37%W, +47,833.87
- **Month**: `2026-10`: 54t, 48%W, +145,296.54 (fees +16,338.96), `2026-11`: 119t, 47%W, +261,610.85 (fees +36,469.40), `2026-12`: 129t, 31%W, -218,983.54 (fees +34,182.04)
- **Entry IST**: `09:15-09:44`: 40t, 45%W, +98,725.10, `09:45-10:29`: 45t, 33%W, -102,453.83, `10:30-11:59`: 84t, 39%W, -14,129.13, `12:00-13:59`: 93t, 45%W, +242,125.56, `14:00-14:59`: 40t, 35%W, -36,343.85
- **Hold sec**: `<30s`: 15t, 7%W, -101,073.41, `30-119s`: 85t, 18%W, -384,984.60, `120-599s`: 116t, 50%W, +331,483.71, `600-1799s`: 63t, 62%W, +329,849.44, `>=1800s`: 23t, 39%W, +12,648.71

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25400PE` 76.2s `LOCK (49.20 fell 12.5 % from best 56.25; armed +18 % at 13:08:34)` `+72,209.27`; 2026-11-09 `24950CE` 256.6s `LOCK (73.30 fell 11.1 % from best 82.45; armed +18 % at 14:12:51)` `+64,132.55`; 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-11-17 `25450PE` 298.3s `LOCK (55.65 fell 10.5 % from best 62.20; armed +18 % at 13:03:46)` `+56,357.56`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+40,986.16`
**Losers**: 2026-11-17 `25350CE` 36.0s `STOP (premium -11.3 %, hard stop -10 %)` `-26,758.50`; 2026-11-09 `25100PE` 89.2s `STOP (premium -11.4 %, hard stop -10 %)` `-25,860.54`; 2026-11-17 `25350PE` 10.0s `TRAIL` `-20,836.02`; 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %, hard stop -10 %)` `-18,107.48`; 2026-12-15 `25950PE` 83.6s `STOP (premium -12.6 %, hard stop -10 %)` `-17,458.05`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +106,346.69 | +112,985.36 | +6,638.67 | 7 | 0 | 0/0 | +6,718.36 | -1,209.92 | +7,848.59 | 0/0 | -4,034.16 |
| `failed_followthrough` | early | 22 | +317,548.54 | +328,989.26 | +11,440.72 | 3 | 1 | 0/0 | +10,898.34 | -2,076.00 | +13,516.72 | 0/0 | +767.89 |
| `failed_followthrough` | later | 23 | -211,201.85 | -216,003.90 | -4,802.05 | 4 | -1 | 0/0 | -4,179.98 | +866.08 | -5,668.13 | 0/0 | -11,775.13 |
| `failed_followthrough` | strict | 32 | -93,871.73 | -99,479.08 | -5,607.35 | 5 | 0 | 0/0 | -4,889.15 | -6,244.25 | +636.90 | 0/0 | -16,280.18 |
| `failed_thrust` | all | 45 | +106,346.69 | +107,931.91 | +1,585.22 | -38 | -3 | 5/0 | +31,900.31 | +20,819.76 | -19,234.54 | 38/22 | -57,805.28 |
| `failed_thrust` | early | 22 | +317,548.54 | +228,577.24 | -88,971.30 | -13 | 0 | 3/0 | -72,136.25 | -57,236.12 | -31,735.18 | 13/14 | -107,704.04 |
| `failed_thrust` | later | 23 | -211,201.85 | -120,645.33 | +90,556.52 | -25 | -3 | 2/0 | +104,036.56 | +78,055.88 | +12,500.64 | 25/8 | +31,166.02 |
| `failed_thrust` | strict | 32 | -93,871.73 | -41,556.22 | +52,315.51 | -30 | -2 | 3/0 | +71,339.25 | +44,965.52 | +7,349.99 | 30/15 | -7,074.99 |
| `premium_refusal` | all | 45 | +106,346.69 | +119,675.97 | +13,329.28 | -1 | 0 | 0/0 | +13,307.36 | +10,579.65 | +2,749.63 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | +317,548.54 | +330,877.82 | +13,329.28 | -1 | 0 | 0/0 | +13,307.36 | +10,579.65 | +2,749.63 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -211,201.85 | -211,201.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -93,871.73 | -93,871.73 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +106,346.69 | +106,346.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +317,548.54 | +317,548.54 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -211,201.85 | -211,201.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -93,871.73 | -93,871.73 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +106,346.69 | +131,866.07 | +25,519.38 | -37 | -2 | 7/0 | +53,770.11 | +28,132.43 | -2,613.05 | 37/25 | +6,340.90 |
| `trend_conflict` | early | 22 | +317,548.54 | +297,122.33 | -20,426.21 | -15 | 0 | 4/0 | -6,232.51 | -20,189.80 | -236.41 | 15/15 | -36,903.42 |
| `trend_conflict` | later | 23 | -211,201.85 | -165,256.26 | +45,945.59 | -22 | -2 | 3/0 | +60,002.62 | +48,322.23 | -2,376.64 | 22/10 | +26,767.11 |
| `trend_conflict` | strict | 32 | -93,871.73 | -86,601.37 | +7,270.36 | -25 | -3 | 4/0 | +24,970.37 | +11,683.43 | -4,413.07 | 25/15 | -11,908.12 |
| `unconfirmed_recovery` | all | 45 | +106,346.69 | +14,633.93 | -91,712.76 | -56 | -4 | 9/0 | -45,787.77 | -69,487.16 | -22,225.60 | 56/46 | -124,950.90 |
| `unconfirmed_recovery` | early | 22 | +317,548.54 | +231,424.20 | -86,124.34 | -26 | -1 | 4/0 | -58,579.77 | -74,578.51 | -11,545.83 | 26/30 | -119,362.48 |
| `unconfirmed_recovery` | later | 23 | -211,201.85 | -216,790.27 | -5,588.42 | -30 | -3 | 5/0 | +12,792.00 | +5,091.35 | -10,679.77 | 30/16 | -20,889.59 |
| `unconfirmed_recovery` | strict | 32 | -93,871.73 | -75,587.04 | +18,284.69 | -40 | -5 | 4/0 | +45,584.11 | +28,039.95 | -9,755.26 | 40/26 | -14,953.45 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `125` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`81`** (of which `≥+5%`: **`38`**, `≥+10%`: **`9`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`7`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -24,735.75 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +8,758.75 | +14,872.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -5,716.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 20 | +31,443.75 | +36,166.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | -12,704.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -1,332.50 | +20,520.50 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
