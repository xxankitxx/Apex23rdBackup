# Agent 078 Evidence Dossier — `lvl_trail_rx`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Repeat after any exit
- **Code pointer**: `apex/engine/paper.py reentry_check`
- **Exact mechanic (Doc 209/choices)**: The repeat-entry variant extends its re-entry checks beyond trailing exits.
- **Prior candidate hypothesis (treat as unverified)**: Tag the previous exit reason. After a stop require a new impulse extreme before measuring stronger re-entry evidence. | Risk: The first recovery can occur below the old extreme. | Check: Reject if post-stop repeat losses fail to fall on matched impulses.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `110 of 180`, losing days `22 of 29`, avg `-0.16`, ex-best2 `-0.60`, cause: Copy of lvl_trail_re, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +212,978.27 | +298,502.75 | +85,524.48 | +4,732.85 | -4,962.79 | 19/25/1 | +22,547.87 | -246,546.86 | 295 (125/170/0, 57.6%) | 0 | 0/0 | 2026-11-09 (+99,640.90) / 2026-12-08 (-36,156.86) |
| Early 22d (≤20 Nov) | 22 | +381,535.67 | +425,382.75 | +43,847.08 | +17,342.53 | +11,867.33 | 15/7/0 | +191,105.27 | -44,380.02 | 138 (72/66/0, 47.8%) | 0 | 0/0 | 2026-11-09 (+99,640.90) / 2026-10-28 (-29,344.90) |
| Later 23d (≥23 Nov) | 23 | -168,557.40 | -126,880.00 | +41,677.40 | -7,328.58 | -10,315.17 | 4/18/1 | -253,756.59 | -246,546.86 | 157 (53/104/0, 66.2%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-36,156.86) |
| 21–24 Dec | 4 | -28,856.62 | -20,241.00 | +8,615.62 | -7,214.15 | -7,166.51 | 0/4/0 | -26,075.82 | -28,856.62 | 29 (10/19/0, 65.5%) | 0 | 0/0 | 2026-12-21 (-396.09) / 2026-12-23 (-14,127.51) |
| Strict whole | 32 | -29,074.30 | +29,451.50 | +58,525.80 | -908.57 | -9,455.31 | 10/21/1 | -185,768.95 | -234,896.25 | 208 (81/127/0, 61.1%) | 0 | 0/0 | 2026-11-17 (+83,029.12) / 2026-12-08 (-36,156.86) |
- Defective 19 Oct (excluded above): `+94,178.41`, closes `13`
- Stale exits: `0`, gap trades: `37`; fill-basis counts: `{'source/source': 295}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+298,502.75` → after-fee `+212,978.27` (fees `+85,524.48`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,732.85` vs `conductor` `-135.51`, vs `futures_only` `+1,641.67`, vs `random_entry` `+8,599.92`
- Daily Pearson corr: vs `conductor` `0.476`, vs `futures_only` `-0.044`, vs `random_entry` `-0.036`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `lvl_trail_rx_be` (98.3%, 294/295 vs 298), `lvl_trail_re` (93.8%, 289/295 vs 302), `t28_gap` (92.2%, 285/295 vs 299), `t28_ts` (91.7%, 287/295 vs 305), `t28_gap_ts` (90.1%, 283/295 vs 302), `lvl_trail_rx_c10` (89.7%, 279/295 vs 295)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 77 | 24.7% | -297,221.41 | -3,860.02 | +22,222.66 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 23 | 0.0% | -228,299.87 | -9,926.08 | +6,376.87 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 8 | 0.0% | -71,549.86 | -8,943.73 | +1,990.11 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 7 | 0.0% | -65,992.46 | -9,427.49 | +1,817.96 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 7 | 0.0% | -71,877.11 | -10,268.16 | +1,894.86 |
| `TIME (15:00 book flatten)` | 6 | 50.0% | +6,670.26 | +1,111.71 | +1,617.24 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 5 | 0.0% | -47,529.85 | -9,505.97 | +1,214.10 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 5 | 0.0% | -51,056.34 | -10,211.27 | +1,334.59 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 4 | 0.0% | -37,380.15 | -9,345.04 | +934.65 |
| `STOP` | 4 | 0.0% | -25,285.89 | -6,321.47 | +933.64 |
| `TIME (expiry day, max hold 10 min)` | 3 | 66.7% | +46,163.28 | +15,387.76 | +938.97 |
| `STOP (premium -11.2 %, hard stop -10 %)` | 3 | 0.0% | -35,310.58 | -11,770.19 | +850.83 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 107 | 44/63 | +99,752.20 | +18,502.83 | 12 | +12,153.40 |
| `UNCERTAIN` | 23 | 57 | 27/30 | +164,814.88 | +62,589.94 | 6 | -5,088.87 |
| `COMPRESSION` | 27 | 52 | 24/28 | +38,226.61 | +18,447.09 | 4 | +21,197.76 |
| `RANGE` | 19 | 39 | 12/27 | -141,261.35 | -174,620.81 | 2 | -101,571.10 |
| `WARMING` | 16 | 20 | 8/12 | -19,974.78 | -46,898.71 | 0 | -48,718.14 |
| `EXHAUSTION` | 7 | 11 | 3/8 | -49,930.87 | -47,282.08 | 0 | -17,058.91 |
| `BREAKOUT` | 4 | 9 | 2/7 | +51,283.75 | -46,177.93 | 2 | +69,282.17 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 135t, 45%W, +155,860.96, `PE`: 160t, 38%W, +57,117.31
- **Month**: `2026-10`: 54t, 48%W, +140,269.32 (fees +16,315.68), `2026-11`: 113t, 50%W, +286,077.20 (fees +35,022.80), `2026-12`: 128t, 31%W, -213,368.25 (fees +34,186.00)
- **Entry IST**: `09:15-09:44`: 39t, 46%W, +102,995.15, `09:45-10:29`: 45t, 33%W, -101,518.53, `10:30-11:59`: 83t, 40%W, -5,252.81, `12:00-13:59`: 88t, 48%W, +251,299.74, `14:00-14:59`: 40t, 35%W, -34,545.28
- **Hold sec**: `<30s`: 14t, 7%W, -94,908.61, `30-119s`: 84t, 18%W, -381,200.66, `120-599s`: 111t, 52%W, +351,616.61, `600-1799s`: 63t, 62%W, +329,849.44, `>=1800s`: 23t, 39%W, +7,621.49

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25400PE` 76.2s `LOCK (49.20 fell 12.5 % from best 56.25; armed +18 % at 13:08:34)` `+72,209.27`; 2026-11-09 `24900CE` 303.3s `TRAIL (locked +18 % at 14:12:51)` `+62,661.92`; 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-11-17 `25450PE` 298.3s `LOCK (55.65 fell 10.5 % from best 62.20; armed +18 % at 13:03:46)` `+56,357.56`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+40,986.16`
**Losers**: 2026-11-17 `25350CE` 36.0s `STOP (premium -11.3 %, hard stop -10 %)` `-26,758.50`; 2026-11-09 `25100PE` 89.2s `STOP (premium -11.4 %, hard stop -10 %)` `-26,691.71`; 2026-11-17 `25350PE` 10.0s `TRAIL` `-20,836.02`; 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %, hard stop -10 %)` `-18,107.48`; 2026-12-15 `25950PE` 83.6s `STOP (premium -12.6 %, hard stop -10 %)` `-17,458.05`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +142,910.44 | +149,549.11 | +6,638.67 | 7 | 0 | 0/0 | +6,718.36 | -1,209.92 | +7,848.59 | 0/0 | -4,034.16 |
| `failed_followthrough` | early | 22 | +324,701.85 | +336,142.57 | +11,440.72 | 3 | 1 | 0/0 | +10,898.34 | -2,076.00 | +13,516.72 | 0/0 | +767.89 |
| `failed_followthrough` | later | 23 | -181,791.41 | -186,593.46 | -4,802.05 | 4 | -1 | 0/0 | -4,179.98 | +866.08 | -5,668.13 | 0/0 | -11,775.13 |
| `failed_followthrough` | strict | 32 | -69,803.69 | -75,411.04 | -5,607.35 | 5 | 0 | 0/0 | -4,889.15 | -6,244.25 | +636.90 | 0/0 | -16,280.18 |
| `failed_thrust` | all | 45 | +142,910.44 | +147,175.25 | +4,264.81 | -38 | -3 | 5/0 | +34,799.81 | +22,085.29 | -17,820.48 | 38/22 | -55,125.69 |
| `failed_thrust` | early | 22 | +324,701.85 | +233,214.04 | -91,487.81 | -13 | 0 | 3/0 | -74,946.44 | -57,236.12 | -34,251.69 | 13/14 | -110,220.55 |
| `failed_thrust` | later | 23 | -181,791.41 | -86,038.79 | +95,752.62 | -25 | -3 | 2/0 | +109,746.25 | +79,321.41 | +16,431.21 | 25/8 | +36,362.12 |
| `failed_thrust` | strict | 32 | -69,803.69 | -10,379.00 | +59,424.69 | -30 | -2 | 3/0 | +78,900.86 | +46,231.05 | +13,193.64 | 30/15 | +34.19 |
| `premium_refusal` | all | 45 | +142,910.44 | +105,515.02 | -37,395.42 | -1 | 0 | 1/0 | -36,223.44 | -47,258.08 | +9,862.66 | 1/1 | -50,724.70 |
| `premium_refusal` | early | 22 | +324,701.85 | +287,306.43 | -37,395.42 | -1 | 0 | 1/0 | -36,223.44 | -47,258.08 | +9,862.66 | 1/1 | -50,724.70 |
| `premium_refusal` | later | 23 | -181,791.41 | -181,791.41 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -69,803.69 | -69,803.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +142,910.44 | +142,910.44 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +324,701.85 | +324,701.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -181,791.41 | -181,791.41 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -69,803.69 | -69,803.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +142,910.44 | +173,772.22 | +30,861.78 | -37 | -2 | 7/0 | +59,071.58 | +33,474.83 | -2,613.05 | 37/25 | +11,683.30 |
| `trend_conflict` | early | 22 | +324,701.85 | +309,618.04 | -15,083.81 | -15 | 0 | 4/0 | -931.04 | -14,847.40 | -236.41 | 15/15 | -31,561.02 |
| `trend_conflict` | later | 23 | -181,791.41 | -135,845.82 | +45,945.59 | -22 | -2 | 3/0 | +60,002.62 | +48,322.23 | -2,376.64 | 22/10 | +26,767.11 |
| `trend_conflict` | strict | 32 | -69,803.69 | -57,190.93 | +12,612.76 | -25 | -3 | 4/0 | +30,271.84 | +17,025.83 | -4,413.07 | 25/15 | -6,565.72 |
| `unconfirmed_recovery` | all | 45 | +142,910.44 | +52,966.63 | -89,943.81 | -55 | -3 | 9/0 | -44,873.18 | -62,557.35 | -27,386.46 | 55/45 | -123,181.95 |
| `unconfirmed_recovery` | early | 22 | +324,701.85 | +242,945.72 | -81,756.13 | -26 | -1 | 4/0 | -55,026.20 | -65,330.09 | -16,426.04 | 26/29 | -114,994.27 |
| `unconfirmed_recovery` | later | 23 | -181,791.41 | -189,979.09 | -8,187.68 | -29 | -2 | 5/0 | +10,153.02 | +2,772.74 | -10,960.42 | 29/16 | -23,488.85 |
| `unconfirmed_recovery` | strict | 32 | -69,803.69 | -44,869.84 | +24,933.85 | -39 | -4 | 4/0 | +51,524.37 | +34,969.76 | -10,035.91 | 39/25 | -8,304.29 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `123` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`79`** (of which `≥+5%`: **`37`**, `≥+10%`: **`8`**, `≥+15%`: **`0`**)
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
