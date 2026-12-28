# Agent 148 Evidence Dossier — `t28_cheapK`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Expiry lag chooser
- **Code pointer**: `apex/engine/paper.py cheap_strike and lag_cheapness`
- **Exact mechanic (Doc 209/choices)**: The expiry chooser compares 60-second premium lag across eligible strikes from ATM through two ITM steps and the baseline pick.
- **Prior candidate hypothesis (treat as unverified)**: Subtract entry sweep and exit spread costs from the estimated lag before switching strikes. | Risk: A genuine lag can disappear while repricing. | Check: Reject if switched strikes do not outperform the original pick on synchronized exits.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `107 of 176`, losing days `21 of 29`, avg `+0.12`, ex-best2 `-0.43`, cause: same as t28_gap on normal days; the other strike on expiry days changes little, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +212,581.91 | +297,843.00 | +85,261.09 | +4,724.04 | -2,384.71 | 20/24/1 | +25,679.28 | -217,652.55 | 291 (126/165/0, 56.7%) | 0 | 0/0 | 2026-10-23 (+113,237.10) / 2026-12-01 (-52,054.07) |
| Early 22d (≤20 Nov) | 22 | +360,257.57 | +401,696.75 | +41,439.18 | +16,375.34 | +7,050.35 | 15/7/0 | +182,061.83 | -38,451.25 | 131 (71/60/0, 45.8%) | 0 | 0/0 | 2026-10-23 (+113,237.10) / 2026-10-28 (-23,416.13) |
| Later 23d (≥23 Nov) | 23 | -147,675.66 | -103,853.75 | +43,821.91 | -6,420.68 | -9,476.78 | 5/17/1 | -256,407.92 | -217,652.55 | 160 (55/105/0, 65.6%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-01 (-52,054.07) |
| 21–24 Dec | 4 | -8,130.90 | +770.25 | +8,901.15 | -2,032.73 | -1,390.40 | 1/3/0 | -16,512.22 | -16,512.22 | 28 (10/18/0, 64.3%) | 0 | 0/0 | 2026-12-22 (+8,777.41) / 2026-12-23 (-14,127.51) |
| Strict whole | 32 | -24,180.27 | +34,229.00 | +58,409.27 | -755.63 | -6,750.06 | 11/20/1 | -150,399.09 | -208,386.65 | 207 (82/125/0, 60.4%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-01 (-52,054.07) |
- Defective 19 Oct (excluded above): `+118,340.29`, closes `14`
- Stale exits: `0`, gap trades: `38`; fill-basis counts: `{'source/source': 291}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+297,843.00` → after-fee `+212,581.91` (fees `+85,261.09`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,724.04` vs `conductor` `-144.32`, vs `futures_only` `+1,632.86`, vs `random_entry` `+8,591.11`
- Daily Pearson corr: vs `conductor` `0.532`, vs `futures_only` `-0.032`, vs `random_entry` `0.095`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `t28_gap_ts` (47.1%, 190/291 vs 302), `t28_gap` (47.1%, 189/291 vs 299), `lvl_trail_rx_be` (46.9%, 188/291 vs 298), `lvl_trail_rx` (46.9%, 187/291 vs 295), `t28_ts` (46.4%, 189/291 vs 305), `lvl_trail_re` (46.4%, 188/291 vs 302)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 72 | 25.0% | -260,579.80 | -3,619.16 | +21,568.30 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 20 | 0.0% | -185,631.49 | -9,281.57 | +4,918.49 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 10 | 0.0% | -104,534.80 | -10,453.48 | +2,904.05 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 8 | 0.0% | -85,923.49 | -10,740.44 | +2,252.24 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 7 | 0.0% | -67,296.30 | -9,613.76 | +1,834.80 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 5 | 0.0% | -48,816.39 | -9,763.28 | +1,242.89 |
| `TIME (15:00 book flatten)` | 5 | 40.0% | +2,221.84 | +444.37 | +1,268.66 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 5 | 0.0% | -59,078.55 | -11,815.71 | +1,563.30 |
| `STOP` | 5 | 0.0% | -34,157.12 | -6,831.42 | +1,211.87 |
| `STOP (premium -10.7 %, hard stop -10 %)` | 4 | 0.0% | -42,604.33 | -10,651.08 | +1,075.83 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 3 | 0.0% | -27,465.85 | -9,155.28 | +689.10 |
| `STOP (premium -11.2 %, hard stop -10 %)` | 3 | 0.0% | -36,020.04 | -12,006.68 | +864.79 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 104 | 42/62 | +78,954.00 | +39,247.34 | 12 | +15,726.64 |
| `UNCERTAIN` | 23 | 56 | 28/28 | +278,500.84 | +170,647.88 | 7 | +102,285.74 |
| `COMPRESSION` | 27 | 52 | 22/30 | +22,320.80 | +2,541.28 | 3 | -5,960.82 |
| `RANGE` | 19 | 43 | 14/29 | -165,033.25 | -181,963.21 | 1 | -121,427.66 |
| `WARMING` | 14 | 18 | 7/11 | -24,101.34 | -51,025.27 | 0 | -42,336.25 |
| `EXHAUSTION` | 7 | 12 | 3/9 | -32,204.52 | -42,774.92 | 1 | -9,896.45 |
| `BREAKOUT` | 4 | 6 | 1/5 | +3,059.89 | -55,269.89 | 1 | +24,930.30 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 133t, 44%W, +102,107.80, `PE`: 158t, 39%W, +110,474.11
- **Month**: `2026-10`: 52t, 52%W, +185,421.33 (fees +16,117.67), `2026-11`: 110t, 49%W, +205,846.38 (fees +33,282.12), `2026-12`: 129t, 31%W, -178,685.80 (fees +35,861.30)
- **Entry IST**: `09:15-09:44`: 39t, 44%W, +88,489.76, `09:45-10:29`: 43t, 37%W, -40,967.58, `10:30-11:59`: 81t, 38%W, +6,557.17, `12:00-13:59`: 90t, 48%W, +228,362.81, `14:00-14:59`: 38t, 37%W, -69,860.25
- **Hold sec**: `<30s`: 14t, 7%W, -103,592.58, `30-119s`: 83t, 19%W, -389,422.37, `120-599s`: 110t, 53%W, +390,533.80, `600-1799s`: 61t, 61%W, +302,635.61, `>=1800s`: 23t, 39%W, +12,427.45

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-11-17 `25450PE` 298.3s `LOCK (55.65 fell 10.5 % from best 62.20; armed +18 % at 13:03:46)` `+59,813.81`; 2026-12-15 `25950CE` 223.1s `LOCK (63.65 fell 11.2 % from best 71.65; armed +18 % at 13:13:02)` `+57,515.73`; 2026-12-15 `25850PE` 265.8s `LOCK (85.90 fell 11.0 % from best 96.55; armed +18 % at 09:52:58)` `+54,246.45`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+46,848.07`
**Losers**: 2026-12-15 `26000PE` 86.1s `STOP (premium -10.8 %, hard stop -10 %)` `-20,262.15`; 2026-10-27 `22650PE` 29.3s `STOP (premium -11.4 %, hard stop -10 %)` `-20,235.85`; 2026-10-23 `22450CE` 1715.6s `STOP (premium -11.1 %, hard stop -10 %)` `-19,620.60`; 2026-11-17 `25400PE` 84.6s `STOP (premium -10.4 %, hard stop -10 %)` `-19,503.21`; 2026-12-15 `26000CE` 53.6s `STOP (premium -10.2 %, hard stop -10 %)` `-18,835.17`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +161,496.42 | +181,741.26 | +20,244.84 | 6 | 0 | 0/0 | +19,448.75 | +15,278.10 | +4,966.74 | 0/0 | +9,572.01 |
| `failed_followthrough` | early | 22 | +308,113.10 | +312,706.92 | +4,593.82 | 3 | 1 | 0/0 | +4,378.24 | -2,468.49 | +7,062.31 | 0/0 | -6,079.01 |
| `failed_followthrough` | later | 23 | -146,616.68 | -130,965.66 | +15,651.02 | 3 | -1 | 0/0 | +15,070.51 | +17,746.59 | -2,095.57 | 0/0 | +8,677.94 |
| `failed_followthrough` | strict | 32 | -36,678.50 | -21,832.78 | +14,845.72 | 4 | 0 | 0/0 | +14,361.34 | +10,636.26 | +4,209.46 | 0/0 | +4,172.89 |
| `failed_thrust` | all | 45 | +161,496.42 | +176,440.96 | +14,944.54 | -38 | 0 | 5/0 | +46,322.05 | +28,608.23 | -13,663.69 | 38/22 | -59,936.14 |
| `failed_thrust` | early | 22 | +308,113.10 | +228,441.20 | -79,671.90 | -14 | 1 | 3/0 | -62,091.95 | -54,999.96 | -24,671.94 | 14/14 | -101,851.15 |
| `failed_thrust` | later | 23 | -146,616.68 | -52,000.24 | +94,616.44 | -24 | -1 | 2/0 | +108,414.00 | +83,608.19 | +11,008.25 | 24/8 | +19,735.76 |
| `failed_thrust` | strict | 32 | -36,678.50 | +35,640.99 | +72,319.49 | -30 | -1 | 3/0 | +92,478.95 | +68,484.74 | +3,834.75 | 30/15 | -2,561.19 |
| `premium_refusal` | all | 45 | +161,496.42 | +166,905.03 | +5,408.61 | -1 | 0 | 0/0 | +5,770.80 | +3,611.78 | +1,796.83 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | +308,113.10 | +313,521.71 | +5,408.61 | -1 | 0 | 0/0 | +5,770.80 | +3,611.78 | +1,796.83 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -146,616.68 | -146,616.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -36,678.50 | -36,678.50 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +161,496.42 | +161,496.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +308,113.10 | +308,113.10 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -146,616.68 | -146,616.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -36,678.50 | -36,678.50 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +161,496.42 | +168,616.55 | +7,120.13 | -36 | -1 | 7/0 | +34,333.87 | +14,161.66 | -7,041.53 | 36/24 | -12,058.35 |
| `trend_conflict` | early | 22 | +308,113.10 | +269,287.64 | -38,825.46 | -14 | 1 | 4/0 | -25,668.75 | -34,160.57 | -4,664.89 | 14/14 | -55,302.67 |
| `trend_conflict` | later | 23 | -146,616.68 | -100,671.09 | +45,945.59 | -22 | -2 | 3/0 | +60,002.62 | +48,322.23 | -2,376.64 | 22/10 | +26,767.11 |
| `trend_conflict` | strict | 32 | -36,678.50 | -29,408.14 | +7,270.36 | -25 | -3 | 4/0 | +24,970.37 | +11,683.43 | -4,413.07 | 25/15 | -11,908.12 |
| `unconfirmed_recovery` | all | 45 | +161,496.42 | +72,357.22 | -89,139.20 | -54 | -3 | 9/0 | -43,785.95 | -85,808.76 | -3,330.44 | 54/46 | -113,773.41 |
| `unconfirmed_recovery` | early | 22 | +308,113.10 | +238,704.57 | -69,408.53 | -25 | -1 | 4/0 | -43,009.73 | -74,850.10 | +5,441.57 | 25/29 | -94,042.74 |
| `unconfirmed_recovery` | later | 23 | -146,616.68 | -166,347.35 | -19,730.67 | -29 | -2 | 5/0 | -776.22 | -10,958.66 | -8,772.01 | 29/17 | -35,031.84 |
| `unconfirmed_recovery` | strict | 32 | -36,678.50 | -50,620.71 | -13,942.21 | -39 | -4 | 4/0 | +14,554.04 | -5,454.79 | -8,487.42 | 39/27 | -38,576.42 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `120` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`76`** (of which `≥+5%`: **`37`**, `≥+10%`: **`11`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -24,735.75 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +8,758.75 | +14,872.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -5,716.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 19 | +55,926.00 | +91,841.75 | pnl_rs(gross) |
| 2026-12-23 | 4 | -12,704.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -1,332.50 | +20,520.50 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
