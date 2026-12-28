# Agent 080 Evidence Dossier — `lvl_trail_rx_c10`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Shorter cheap re-entry
- **Code pointer**: `apex/engine/paper.py reentry_check`
- **Exact mechanic (Doc 209/choices)**: The price comparison window after a trailing exit is shortened to 600 seconds.
- **Prior candidate hypothesis (treat as unverified)**: Test keeping the price reference until the original swing is invalidated instead of expiring it by elapsed time alone. | Risk: A persistent old reference can miss a trend leg. | Check: Reject if accepted repeat entries after minute ten do not improve net relative to this twin.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `109 of 181`, losing days `21 of 29`, avg `+0.02`, ex-best2 `-0.43`, cause: Copy of lvl_trail_rx, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +198,686.50 | +283,903.75 | +85,217.25 | +4,415.26 | -396.09 | 21/23/1 | +8,803.83 | -201,134.02 | 295 (127/168/0, 56.9%) | 0 | 0/0 | 2026-11-09 (+99,093.17) / 2026-12-08 (-39,305.93) |
| Early 22d (≤20 Nov) | 22 | +321,831.06 | +363,535.25 | +41,704.19 | +14,628.68 | +11,867.33 | 15/7/0 | +131,948.39 | -44,380.02 | 137 (72/65/0, 47.4%) | 0 | 0/0 | 2026-11-09 (+99,093.17) / 2026-10-28 (-29,344.90) |
| Later 23d (≥23 Nov) | 23 | -123,144.56 | -79,631.50 | +43,513.06 | -5,354.11 | -9,348.09 | 6/16/1 | -221,152.36 | -201,134.02 | 158 (55/103/0, 65.2%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-39,305.93) |
| 21–24 Dec | 4 | -15,320.25 | -6,392.75 | +8,927.50 | -3,830.06 | -1,390.40 | 1/3/0 | -16,512.22 | -16,512.22 | 29 (11/18/0, 62.1%) | 0 | 0/0 | 2026-12-22 (+1,588.06) / 2026-12-23 (-14,127.51) |
| Strict whole | 32 | -42,818.34 | +15,106.00 | +57,924.34 | -1,338.07 | -6,750.06 | 12/19/1 | -154,690.14 | -189,483.41 | 207 (82/125/0, 60.4%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-39,305.93) |
- Defective 19 Oct (excluded above): `+94,178.41`, closes `13`
- Stale exits: `0`, gap trades: `37`; fill-basis counts: `{'source/source': 295}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+283,903.75` → after-fee `+198,686.50` (fees `+85,217.25`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,415.26` vs `conductor` `-453.10`, vs `futures_only` `+1,324.08`, vs `random_entry` `+8,282.32`
- Daily Pearson corr: vs `conductor` `0.503`, vs `futures_only` `-0.042`, vs `random_entry` `0.082`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `lvl_trail_rx` (89.7%, 279/295 vs 295), `lvl_trail_rx_be` (88.3%, 278/295 vs 298), `lvl_trail_re` (84.3%, 273/295 vs 302), `t28_st20` (84.0%, 268/295 vs 292), `t28_gap` (82.8%, 269/295 vs 299), `t28_ts` (82.4%, 271/295 vs 305)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 79 | 26.6% | -298,408.21 | -3,777.32 | +22,847.21 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 22 | 0.0% | -222,010.71 | -10,091.40 | +5,791.46 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 8 | 0.0% | -79,633.45 | -9,954.18 | +2,218.45 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 8 | 0.0% | -71,549.86 | -8,943.73 | +1,990.11 |
| `TIME (15:00 book flatten)` | 6 | 50.0% | +6,670.26 | +1,111.71 | +1,617.24 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 6 | 0.0% | -61,031.37 | -10,171.89 | +1,579.12 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 5 | 0.0% | -47,529.85 | -9,505.97 | +1,214.10 |
| `STOP` | 5 | 0.0% | -33,778.28 | -6,755.66 | +1,262.03 |
| `TIME (expiry day, max hold 10 min)` | 4 | 75.0% | +62,068.79 | +15,517.20 | +1,267.21 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 4 | 0.0% | -37,380.15 | -9,345.04 | +934.65 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 4 | 0.0% | -39,575.34 | -9,893.84 | +1,007.59 |
| `STOP (premium -11.2 %, hard stop -10 %)` | 3 | 0.0% | -42,038.69 | -14,012.90 | +1,023.69 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 107 | 44/63 | +96,692.17 | +30,605.88 | 12 | +24,256.45 |
| `UNCERTAIN` | 23 | 58 | 29/29 | +204,421.24 | +102,196.30 | 6 | +39,682.16 |
| `COMPRESSION` | 27 | 52 | 24/28 | +41,454.90 | +17,269.74 | 4 | +24,426.05 |
| `RANGE` | 19 | 42 | 12/30 | -168,345.45 | -202,885.98 | 2 | -130,766.49 |
| `WARMING` | 16 | 20 | 8/12 | -24,459.52 | -51,383.45 | 0 | -53,202.88 |
| `EXHAUSTION` | 7 | 9 | 2/7 | -53,914.19 | -51,265.40 | 0 | -21,042.23 |
| `BREAKOUT` | 4 | 7 | 2/5 | +10,040.82 | -44,635.56 | 1 | +28,039.24 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 134t, 46%W, +182,107.55, `PE`: 161t, 39%W, +16,578.95
- **Month**: `2026-10`: 54t, 48%W, +140,269.32 (fees +16,315.68), `2026-11`: 112t, 50%W, +226,372.59 (fees +32,879.91), `2026-12`: 129t, 33%W, -167,955.41 (fees +36,021.66)
- **Entry IST**: `09:15-09:44`: 39t, 46%W, +102,995.15, `09:45-10:29`: 46t, 35%W, -71,688.72, `10:30-11:59`: 83t, 40%W, -8,472.78, `12:00-13:59`: 87t, 49%W, +221,169.27, `14:00-14:59`: 40t, 35%W, -45,316.42
- **Hold sec**: `<30s`: 13t, 8%W, -73,860.22, `30-119s`: 82t, 17%W, -465,575.57, `120-599s`: 113t, 53%W, +384,745.85, `600-1799s`: 64t, 62%W, +345,754.95, `>=1800s`: 23t, 39%W, +7,621.49

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-09 `24900CE` 303.3s `TRAIL (locked +18 % at 14:12:51)` `+62,661.92`; 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-11-17 `25500PE` 384.3s `BOOK at 25400 25400.0 (best 25399.2 could not break it) (locked +18 % at 13:03:58)` `+57,737.21`; 2026-12-15 `25900CE` 347.8s `LOCK (104.70 fell 10.9 % from best 117.50; armed +18 % at 13:13:39)` `+41,971.40`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+40,986.16`
**Losers**: 2026-11-09 `25100PE` 89.2s `STOP (premium -11.4 %, hard stop -10 %)` `-26,691.71`; 2026-11-17 `25450PE` 101.6s `TRAIL` `-25,857.67`; 2026-12-15 `25950PE` 83.6s `STOP (premium -12.6 %, hard stop -10 %)` `-23,867.62`; 2026-12-15 `25900CE` 56.0s `STOP (premium -11.2 %, hard stop -10 %)` `-18,450.92`; 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %, hard stop -10 %)` `-18,107.48`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +105,889.97 | +112,952.35 | +7,062.38 | 7 | 0 | 0/0 | +7,176.39 | -885.55 | +7,947.93 | 0/0 | -3,610.45 |
| `failed_followthrough` | early | 22 | +250,040.41 | +261,481.13 | +11,440.72 | 3 | 1 | 0/0 | +10,898.34 | -2,076.00 | +13,516.72 | 0/0 | +767.89 |
| `failed_followthrough` | later | 23 | -144,150.44 | -148,528.78 | -4,378.34 | 4 | -1 | 0/0 | -3,721.95 | +1,190.45 | -5,568.79 | 0/0 | -11,351.42 |
| `failed_followthrough` | strict | 32 | -88,607.70 | -93,791.34 | -5,183.64 | 5 | 0 | 0/0 | -4,431.12 | -5,919.88 | +736.24 | 0/0 | -15,856.47 |
| `failed_thrust` | all | 45 | +105,889.97 | +166,583.81 | +60,693.84 | -40 | -2 | 5/0 | +91,863.43 | +67,597.16 | -6,903.32 | 40/22 | -20,880.19 |
| `failed_thrust` | early | 22 | +250,040.41 | +190,581.23 | -59,459.18 | -15 | 0 | 3/0 | -42,374.87 | -31,397.60 | -28,061.58 | 15/14 | -78,191.92 |
| `failed_thrust` | later | 23 | -144,150.44 | -23,997.42 | +120,153.02 | -25 | -2 | 2/0 | +134,238.30 | +98,994.76 | +21,158.26 | 25/8 | +38,578.99 |
| `failed_thrust` | strict | 32 | -88,607.70 | +18,127.35 | +106,735.05 | -31 | -1 | 3/0 | +126,538.51 | +91,157.33 | +15,577.72 | 31/15 | +25,161.02 |
| `premium_refusal` | all | 45 | +105,889.97 | +73,492.78 | -32,397.19 | -1 | 0 | 1/0 | -31,354.55 | -41,329.42 | +8,932.23 | 1/1 | -45,726.47 |
| `premium_refusal` | early | 22 | +250,040.41 | +217,643.22 | -32,397.19 | -1 | 0 | 1/0 | -31,354.55 | -41,329.42 | +8,932.23 | 1/1 | -45,726.47 |
| `premium_refusal` | later | 23 | -144,150.44 | -144,150.44 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -88,607.70 | -88,607.70 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +105,889.97 | +105,889.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +250,040.41 | +250,040.41 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -144,150.44 | -144,150.44 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -88,607.70 | -88,607.70 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +105,889.97 | +136,751.75 | +30,861.78 | -37 | -2 | 7/0 | +59,071.58 | +33,474.83 | -2,613.05 | 37/25 | +11,683.30 |
| `trend_conflict` | early | 22 | +250,040.41 | +234,956.60 | -15,083.81 | -15 | 0 | 4/0 | -931.04 | -14,847.40 | -236.41 | 15/15 | -31,561.02 |
| `trend_conflict` | later | 23 | -144,150.44 | -98,204.85 | +45,945.59 | -22 | -2 | 3/0 | +60,002.62 | +48,322.23 | -2,376.64 | 22/10 | +26,767.11 |
| `trend_conflict` | strict | 32 | -88,607.70 | -75,994.94 | +12,612.76 | -25 | -3 | 4/0 | +30,271.84 | +17,025.83 | -4,413.07 | 25/15 | -6,565.72 |
| `unconfirmed_recovery` | all | 45 | +105,889.97 | +42,455.48 | -63,434.49 | -55 | -4 | 8/0 | -19,977.10 | -41,667.72 | -21,766.77 | 55/44 | -86,993.92 |
| `unconfirmed_recovery` | early | 22 | +250,040.41 | +176,646.32 | -73,394.09 | -26 | -1 | 4/0 | -47,044.24 | -61,886.07 | -11,508.02 | 26/29 | -96,953.52 |
| `unconfirmed_recovery` | later | 23 | -144,150.44 | -134,190.84 | +9,959.60 | -29 | -3 | 4/0 | +27,067.14 | +20,218.35 | -10,258.75 | 29/15 | -8,929.36 |
| `unconfirmed_recovery` | strict | 32 | -88,607.70 | -55,611.70 | +32,996.00 | -39 | -5 | 3/0 | +58,385.40 | +42,741.00 | -9,745.00 | 39/24 | +9,436.57 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `124` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`78`** (of which `≥+5%`: **`35`**, `≥+10%`: **`8`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -24,735.75 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +8,758.75 | +14,872.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -5,716.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 20 | +46,367.75 | +51,948.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | -12,704.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -1,332.50 | +20,520.50 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
