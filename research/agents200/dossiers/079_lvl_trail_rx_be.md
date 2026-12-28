# Agent 079 Evidence Dossier — `lvl_trail_rx_be`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Repeat with gain floor
- **Code pointer**: `apex/engine/paper.py _hard_stop_gain_trail and reentry_check`
- **Exact mechanic (Doc 209/choices)**: The repeat-entry variant adds an 8% arm and 2% gain floor.
- **Prior candidate hypothesis (treat as unverified)**: After a floor exit reset the comparison anchor to the actual sale bid and test a rebound from a lower ask before re-entering. | Risk: Floor exits can churn in a tight range. | Check: Reject if the sum of floor-exit and repeat-entry P&L fails to rise after both round trips.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `110 of 180`, losing days `22 of 29`, avg `+0.02`, ex-best2 `-0.41`, cause: Copy of lvl_trail_rx with the +8/+2 floor, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +250,638.70 | +337,372.75 | +86,734.05 | +5,569.75 | -4,962.79 | 19/25/1 | +60,208.30 | -193,868.15 | 298 (135/162/1, 54.4%) | 0 | 0/0 | 2026-11-09 (+99,640.90) / 2026-12-08 (-36,156.86) |
| Early 22d (≤20 Nov) | 22 | +366,517.39 | +411,004.75 | +44,487.36 | +16,659.88 | +8,087.09 | 14/8/0 | +176,086.99 | -35,371.06 | 141 (75/65/1, 46.1%) | 0 | 0/0 | 2026-11-09 (+99,640.90) / 2026-10-28 (-29,344.90) |
| Later 23d (≥23 Nov) | 23 | -115,878.69 | -73,632.00 | +42,246.69 | -5,038.20 | -9,562.53 | 5/17/1 | -227,544.52 | -193,868.15 | 157 (60/97/0, 61.8%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-36,156.86) |
| 21–24 Dec | 4 | -45,470.36 | -36,955.75 | +8,514.61 | -11,367.59 | -13,037.91 | 0/4/0 | -33,125.96 | -45,470.36 | 29 (10/19/0, 65.5%) | 0 | 0/0 | 2026-12-21 (-396.09) / 2026-12-24 (-18,998.45) |
| Strict whole | 32 | -6,159.79 | +53,306.50 | +59,466.29 | -192.49 | -8,280.74 | 10/21/1 | -162,854.44 | -169,918.81 | 210 (88/122/0, 58.1%) | 0 | 0/0 | 2026-11-17 (+83,029.12) / 2026-12-08 (-36,156.86) |
- Defective 19 Oct (excluded above): `+94,178.41`, closes `13`
- Stale exits: `0`, gap trades: `34`; fill-basis counts: `{'source/source': 298}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+337,372.75` → after-fee `+250,638.70` (fees `+86,734.05`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+5,569.75` vs `conductor` `+701.39`, vs `futures_only` `+2,478.57`, vs `random_entry` `+9,436.82`
- Daily Pearson corr: vs `conductor` `0.391`, vs `futures_only` `-0.154`, vs `random_entry` `0.004`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `lvl_trail_rx` (98.3%, 294/298 vs 295), `lvl_trail_re` (93.5%, 290/298 vs 302), `t28_gap` (92.0%, 286/298 vs 299), `t28_ts` (91.4%, 288/298 vs 305), `t28_gap_ts` (89.9%, 284/298 vs 302), `t28_tt8` (89.3%, 283/298 vs 302)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 75 | 24.0% | -288,879.81 | -3,851.73 | +21,499.06 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 17 | 0.0% | -178,787.72 | -10,516.92 | +5,013.47 |
| `BREAKEVEN (was +8.0 %, now +1.9 %, 30-s average)` | 12 | 66.7% | +6,013.03 | +501.09 | +3,343.72 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 8 | 0.0% | -75,283.22 | -9,410.40 | +2,057.47 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 8 | 0.0% | -70,642.91 | -8,830.36 | +1,970.41 |
| `BREAKEVEN (was +8.0 %, now +2.0 %, 30-s average)` | 7 | 85.7% | +5,950.37 | +850.05 | +1,875.63 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 7 | 0.0% | -71,033.97 | -10,147.71 | +1,877.22 |
| `TIME (15:00 book flatten)` | 5 | 40.0% | +2,014.55 | +402.91 | +1,329.70 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 4 | 0.0% | -37,956.00 | -9,489.00 | +974.25 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 4 | 0.0% | -38,504.35 | -9,626.09 | +957.10 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 4 | 0.0% | -42,508.15 | -10,627.04 | +1,112.90 |
| `STOP` | 4 | 0.0% | -25,285.89 | -6,321.47 | +933.64 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 108 | 46/62 | +111,865.20 | +30,615.83 | 11 | +28,738.65 |
| `UNCERTAIN` | 23 | 57 | 27/30 | +137,014.63 | +34,789.69 | 5 | +2,430.56 |
| `COMPRESSION` | 28 | 54 | 26/28 | +60,381.82 | +10,198.50 | 3 | +23,351.26 |
| `RANGE` | 19 | 39 | 12/27 | -128,314.29 | -165,215.94 | 2 | -102,356.97 |
| `WARMING` | 16 | 20 | 9/11 | -15,340.68 | -42,264.61 | 0 | -53,705.02 |
| `EXHAUSTION` | 7 | 11 | 3/8 | -45,141.77 | -42,492.98 | 0 | -17,058.91 |
| `BREAKOUT` | 4 | 9 | 2/7 | +55,899.78 | -41,561.90 | 2 | +69,282.17 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 137t, 46%W, +188,489.04, `PE`: 161t, 42%W, +62,149.66
- **Month**: `2026-10`: 57t, 46%W, +99,484.20 (fees +16,839.80), `2026-11`: 113t, 54%W, +333,395.33 (fees +35,430.92), `2026-12`: 128t, 34%W, -182,240.83 (fees +34,463.33)
- **Entry IST**: `09:15-09:44`: 39t, 49%W, +88,913.99, `09:45-10:29`: 45t, 36%W, -83,182.93, `10:30-11:59`: 85t, 45%W, +51,937.81, `12:00-13:59`: 89t, 47%W, +212,089.52, `14:00-14:59`: 40t, 38%W, -19,119.69
- **Hold sec**: `<30s`: 14t, 7%W, -95,782.03, `30-119s`: 85t, 18%W, -378,872.68, `120-599s`: 119t, 53%W, +357,279.63, `600-1799s`: 65t, 66%W, +332,160.81, `>=1800s`: 15t, 53%W, +35,852.97

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25400PE` 76.2s `LOCK (49.20 fell 12.5 % from best 56.25; armed +18 % at 13:08:34)` `+72,209.27`; 2026-11-09 `24900CE` 303.3s `TRAIL (locked +18 % at 14:12:51)` `+62,661.92`; 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-11-17 `25450PE` 298.3s `LOCK (55.65 fell 10.5 % from best 62.20; armed +18 % at 13:03:46)` `+56,357.56`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+40,986.16`
**Losers**: 2026-11-17 `25350CE` 36.0s `STOP (premium -11.3 %, hard stop -10 %)` `-26,758.50`; 2026-11-09 `25100PE` 89.2s `STOP (premium -11.4 %, hard stop -10 %)` `-26,691.71`; 2026-11-17 `25350PE` 10.0s `TRAIL` `-20,836.02`; 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %, hard stop -10 %)` `-18,107.48`; 2026-12-15 `25950PE` 83.6s `STOP (premium -12.6 %, hard stop -10 %)` `-17,458.05`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +176,364.69 | +161,208.74 | -15,155.95 | 7 | 1 | 0/0 | -14,815.70 | -14,931.03 | -224.92 | 0/0 | -24,375.80 |
| `failed_followthrough` | early | 22 | +310,683.64 | +303,622.16 | -7,061.48 | 3 | 1 | 0/0 | -7,351.53 | -13,179.40 | +6,117.92 | 0/0 | -16,281.33 |
| `failed_followthrough` | later | 23 | -134,318.95 | -142,413.42 | -8,094.47 | 4 | 0 | 0/0 | -7,464.17 | -1,751.63 | -6,342.84 | 0/0 | -15,223.90 |
| `failed_followthrough` | strict | 32 | -49,318.26 | -69,183.40 | -19,865.14 | 5 | 0 | 0/0 | -19,038.98 | -13,727.61 | -6,137.53 | 0/0 | -26,994.57 |
| `failed_thrust` | all | 45 | +176,364.69 | +142,189.54 | -34,175.15 | -34 | -2 | 4/0 | -2,523.12 | -11,933.23 | -22,241.92 | 34/27 | -93,565.65 |
| `failed_thrust` | early | 22 | +310,683.64 | +197,234.26 | -113,449.38 | -11 | 0 | 2/0 | -96,051.23 | -77,107.89 | -36,341.49 | 11/17 | -129,360.68 |
| `failed_thrust` | later | 23 | -134,318.95 | -55,044.72 | +79,274.23 | -23 | -2 | 2/0 | +93,528.11 | +65,174.66 | +14,099.57 | 23/10 | +19,883.73 |
| `failed_thrust` | strict | 32 | -49,318.26 | +8,922.78 | +58,241.04 | -27 | -2 | 2/0 | +78,042.82 | +42,094.24 | +16,146.80 | 27/18 | -1,149.46 |
| `premium_refusal` | all | 45 | +176,364.69 | +134,545.34 | -41,819.35 | -1 | 0 | 1/0 | -40,532.33 | -47,258.08 | +5,438.73 | 1/1 | -50,724.70 |
| `premium_refusal` | early | 22 | +310,683.64 | +268,864.29 | -41,819.35 | -1 | 0 | 1/0 | -40,532.33 | -47,258.08 | +5,438.73 | 1/1 | -50,724.70 |
| `premium_refusal` | later | 23 | -134,318.95 | -134,318.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -49,318.26 | -49,318.26 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +176,364.69 | +176,364.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +310,683.64 | +310,683.64 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -134,318.95 | -134,318.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -49,318.26 | -49,318.26 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +176,364.69 | +190,084.46 | +13,719.77 | -36 | -3 | 6/0 | +43,491.98 | +13,541.37 | +178.40 | 36/27 | -9,576.25 |
| `trend_conflict` | early | 22 | +310,683.64 | +331,986.21 | +21,302.57 | -16 | 0 | 3/0 | +35,917.70 | +17,244.31 | +4,058.26 | 16/15 | -1,993.45 |
| `trend_conflict` | later | 23 | -134,318.95 | -141,901.75 | -7,582.80 | -20 | -3 | 3/0 | +7,574.28 | -3,702.94 | -3,879.86 | 20/12 | -25,123.90 |
| `trend_conflict` | strict | 32 | -49,318.26 | -54,868.75 | -5,550.49 | -24 | -4 | 3/0 | +13,243.26 | -143.08 | -5,407.41 | 24/17 | -23,091.59 |
| `unconfirmed_recovery` | all | 45 | +176,364.69 | +68,450.47 | -107,914.22 | -58 | -5 | 8/0 | -60,474.05 | -70,774.01 | -37,140.21 | 58/45 | -141,152.36 |
| `unconfirmed_recovery` | early | 22 | +310,683.64 | +231,411.50 | -79,272.14 | -29 | -3 | 4/0 | -50,800.79 | -57,098.01 | -22,174.13 | 29/29 | -112,510.28 |
| `unconfirmed_recovery` | later | 23 | -134,318.95 | -162,961.03 | -28,642.08 | -29 | -2 | 4/0 | -9,673.26 | -13,676.00 | -14,966.08 | 29/16 | -45,256.13 |
| `unconfirmed_recovery` | strict | 32 | -49,318.26 | -32,148.33 | +17,169.93 | -42 | -6 | 4/0 | +45,539.39 | +31,592.09 | -14,422.16 | 42/25 | -16,068.21 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `123` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`76`** (of which `≥+5%`: **`34`**, `≥+10%`: **`6`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -16,240.25 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +19,158.75 | +19,158.75 | pnl_rs(gross) |
| 2026-12-18 | 3 | -5,716.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 20 | +31,443.75 | +36,166.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | -12,704.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -17,777.50 | +286.00 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
