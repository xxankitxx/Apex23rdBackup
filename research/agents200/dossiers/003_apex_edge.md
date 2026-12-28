# Agent 003 Evidence Dossier — `apex_edge`

- **Cluster**: `01_live_pair_and_edge`
- **Family**: Buyer edge
- **Code pointer**: `apex/engine/paper.py buyer_edge_gate and _premium_book_exit`
- **Exact mechanic (Doc 209/choices)**: Dual entries require half gamma times 30-minute realized variance per minute divided by absolute theta per minute to reach 0.5. The bracket is +20% and −10% with an 1800-second maximum.
- **Prior candidate hypothesis (treat as unverified)**: Retain the ratio and hard stop. Compare the two nearest eligible strikes using delta, gamma, theta and full order costs over the distance back to the trigger extreme. Select the higher net payoff only on fresh depth. | Risk: A volatility collapse can erase the modeled advantage. | Check: Reject if paired realized net at the original source exit times fails to rise before any account-level effects.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `36 of 76`, losing days `7 of 24`, avg `+3.41`, ex-best2 `+2.93`, cause: Made money: its +20 % sales were followed by falls in these weeks; 3 days gave half of it, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +218,138.41 | +252,853.25 | +34,714.84 | +4,847.52 | +3,069.05 | 25/17/3 | +102,515.78 | -90,526.08 | 124 (62/62/0, 50.0%) | 0 | 0/0 | 2026-11-20 (+67,609.81) / 2026-12-22 (-29,073.91) |
| Early 22d (≤20 Nov) | 22 | +194,137.45 | +211,818.75 | +17,681.30 | +8,824.43 | +5,799.16 | 15/7/0 | +78,514.82 | -27,509.07 | 63 (35/28/0, 44.4%) | 0 | 0/0 | 2026-11-20 (+67,609.81) / 2026-10-28 (-20,704.91) |
| Later 23d (≥23 Nov) | 23 | +24,000.96 | +41,034.50 | +17,033.54 | +1,043.52 | +0.00 | 10/10/3 | -33,085.10 | -90,526.08 | 61 (27/34/0, 55.7%) | 0 | 0/0 | 2026-11-25 (+33,658.17) / 2026-12-22 (-29,073.91) |
| 21–24 Dec | 4 | -27,250.21 | -23,185.50 | +4,064.71 | -6,812.55 | -1,989.94 | 1/2/1 | -33,053.79 | -33,053.79 | 15 (5/10/0, 66.7%) | 0 | 0/0 | 2026-12-24 (+5,803.58) / 2026-12-22 (-29,073.91) |
| Strict whole | 32 | +114,931.24 | +138,947.25 | +24,016.01 | +3,591.60 | +432.40 | 16/13/3 | +13,663.26 | -80,278.94 | 86 (41/45/0, 52.3%) | 0 | 0/0 | 2026-11-20 (+67,609.81) / 2026-12-22 (-29,073.91) |
- Defective 19 Oct (excluded above): `+24,828.03`, closes `3`
- Stale exits: `0`, gap trades: `23`; fill-basis counts: `{'source/source': 124}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+252,853.25` → after-fee `+218,138.41` (fees `+34,714.84`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,847.52` vs `conductor` `-20.84`, vs `futures_only` `+1,756.34`, vs `random_entry` `+8,714.59`
- Daily Pearson corr: vs `conductor` `0.807`, vs `futures_only` `0.198`, vs `random_entry` `-0.287`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `edge_gate_trail` (87.3%, 117/124 vs 127), `edge_gate_only` (82.1%, 110/124 vs 120), `conductor_pl` (77.7%, 122/124 vs 155), `conductor_pf` (71.3%, 122/124 vs 169), `conductor` (70.2%, 120/124 vs 167), `conductor_pp` (63.1%, 106/124 vs 150)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TIME (max hold 30 min)` | 37 | 70.3% | +103,749.29 | +2,804.03 | +10,059.21 |
| `STOP (premium -10.1 %)` | 10 | 0.0% | -99,643.45 | -9,964.34 | +2,601.70 |
| `STOP (premium -10.2 %)` | 7 | 0.0% | -67,249.31 | -9,607.04 | +1,761.81 |
| `TARGET (premium +20.2 %)` | 7 | 100.0% | +127,953.75 | +18,279.11 | +2,140.50 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -48,400.15 | -9,680.03 | +1,271.90 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +102,219.49 | +20,443.90 | +1,676.51 |
| `STOP (premium -10.3 %)` | 5 | 0.0% | -50,860.28 | -10,172.06 | +1,323.78 |
| `STOP (premium -10.4 %)` | 4 | 0.0% | -42,786.64 | -10,696.66 | +1,128.14 |
| `TARGET (premium +20.4 %)` | 3 | 100.0% | +54,096.81 | +18,032.27 | +902.94 |
| `TARGET (premium +20.0 %)` | 3 | 100.0% | +52,531.75 | +17,510.58 | +882.00 |
| `STOP (premium -10.5 %)` | 3 | 0.0% | -28,474.16 | -9,491.39 | +715.91 |
| `TARGET (premium +20.3 %)` | 3 | 100.0% | +63,066.10 | +21,022.03 | +1,017.40 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 29 | 52 | 20/32 | -57,399.05 | -84,586.50 | 1 | -37,670.79 |
| `COMPRESSION` | 20 | 26 | 14/12 | +122,049.23 | +96,771.66 | 2 | +80,673.53 |
| `UNCERTAIN` | 12 | 17 | 12/5 | +112,818.69 | +83,320.14 | 2 | +91,631.46 |
| `RANGE` | 12 | 13 | 5/8 | -2,397.16 | -21,687.08 | 1 | -162.35 |
| `WARMING` | 11 | 13 | 9/4 | +35,007.88 | -7,160.34 | 1 | -15,589.94 |
| `EXHAUSTION` | 2 | 2 | 0/2 | -20,426.23 | -10,774.30 | 0 | -9,651.93 |
| `BREAKOUT` | 1 | 1 | 0/1 | -16,497.33 | +0.00 | 0 | -16,497.33 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 55t, 51%W, +154,437.45, `PE`: 69t, 48%W, +63,700.96
- **Month**: `2026-10`: 34t, 47%W, +32,745.82 (fees +9,393.68), `2026-11`: 43t, 65%W, +247,151.46 (fees +12,309.04), `2026-12`: 47t, 36%W, -61,758.87 (fees +13,012.12)
- **Entry IST**: `09:15-09:44`: 41t, 54%W, +163,504.96, `09:45-10:29`: 24t, 38%W, -14,968.94, `10:30-11:59`: 25t, 36%W, -43,561.87, `12:00-13:59`: 24t, 67%W, +111,042.35, `14:00-14:59`: 10t, 50%W, +2,121.91
- **Hold sec**: `<30s`: 1t, 0%W, -15,200.20, `30-119s`: 14t, 14%W, -87,564.91, `120-599s`: 38t, 39%W, +48,605.66, `600-1799s`: 34t, 53%W, +168,548.57, `>=1800s`: 37t, 70%W, +103,749.29

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-20 `25450CE` 1071.2s `TARGET (premium +20.3 %)` `+26,567.49`; 2026-12-08 `26200PE` 133.8s `TARGET (premium +21.1 %)` `+24,921.13`; 2026-10-23 `22450CE` 521.5s `TARGET (premium +20.1 %)` `+23,491.10`; 2026-11-02 `23300PE` 743.9s `TARGET (premium +20.1 %)` `+22,641.22`; 2026-10-23 `22850PE` 168.7s `TARGET (premium +21.0 %)` `+22,494.93`
**Losers**: 2026-12-08 `26050PE` 306.3s `STOP (premium -12.1 %)` `-16,015.54`; 2026-12-08 `26050PE` 17.8s `STOP (premium -10.4 %)` `-15,200.20`; 2026-10-23 `22450CE` 1715.6s `STOP (premium -11.1 %)` `-14,028.20`; 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %)` `-13,592.41`; 2026-12-01 `25950CE` 912.8s `STOP (premium -11.3 %)` `-13,446.20`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +173,156.03 | +190,212.46 | +17,056.43 | 3 | 0 | 0/0 | +16,892.03 | +8,038.03 | +9,018.40 | 0/0 | +5,363.34 |
| `failed_followthrough` | early | 22 | +165,491.52 | +186,732.72 | +21,241.20 | 1 | 0 | 0/0 | +20,936.86 | +12,576.04 | +8,665.16 | 0/0 | +9,548.11 |
| `failed_followthrough` | later | 23 | +7,664.51 | +3,479.74 | -4,184.77 | 2 | 0 | 0/0 | -4,044.83 | -4,538.01 | +353.24 | 0/0 | -11,013.85 |
| `failed_followthrough` | strict | 32 | +92,732.65 | +90,403.61 | -2,329.04 | 3 | 0 | 0/0 | -2,131.46 | -6,270.19 | +3,941.15 | 0/0 | -14,022.13 |
| `failed_thrust` | all | 45 | +173,156.03 | +166,786.52 | -6,369.51 | -15 | 3 | 1/0 | +5,926.39 | -15,887.38 | +9,517.87 | 15/12 | -25,071.07 |
| `failed_thrust` | early | 22 | +165,491.52 | +158,166.71 | -7,324.81 | -9 | 3 | 1/0 | +451.99 | -17,192.60 | +9,867.79 | 9/8 | -26,026.37 |
| `failed_thrust` | later | 23 | +7,664.51 | +8,619.81 | +955.30 | -6 | 0 | 0/0 | +5,474.40 | +1,305.22 | -349.92 | 6/4 | -12,095.08 |
| `failed_thrust` | strict | 32 | +92,732.65 | +70,905.44 | -21,827.21 | -9 | 2 | 1/0 | -13,944.59 | -29,095.65 | +7,268.44 | 9/8 | -34,325.76 |
| `premium_refusal` | all | 45 | +173,156.03 | +152,448.57 | -20,707.46 | 0 | 0 | 0/0 | -20,103.02 | -20,707.46 | +0.00 | 0/1 | -20,707.46 |
| `premium_refusal` | early | 22 | +165,491.52 | +144,784.06 | -20,707.46 | 0 | 0 | 0/0 | -20,103.02 | -20,707.46 | +0.00 | 0/1 | -20,707.46 |
| `premium_refusal` | later | 23 | +7,664.51 | +7,664.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +92,732.65 | +92,732.65 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +173,156.03 | +173,156.03 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +165,491.52 | +165,491.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +7,664.51 | +7,664.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +92,732.65 | +92,732.65 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +173,156.03 | +214,268.85 | +41,112.82 | -27 | -2 | 1/0 | +61,217.11 | +38,648.15 | +2,464.67 | 27/18 | +17,525.40 |
| `trend_conflict` | early | 22 | +165,491.52 | +164,946.08 | -545.44 | -12 | 1 | 1/0 | +8,928.67 | +346.49 | -891.93 | 12/10 | -13,337.38 |
| `trend_conflict` | later | 23 | +7,664.51 | +49,322.77 | +41,658.26 | -15 | -3 | 0/0 | +52,288.44 | +38,301.66 | +3,356.60 | 15/8 | +18,070.84 |
| `trend_conflict` | strict | 32 | +92,732.65 | +117,354.32 | +24,621.67 | -19 | -1 | 1/0 | +38,302.24 | +18,919.89 | +5,701.78 | 19/11 | +1,034.25 |
| `unconfirmed_recovery` | all | 45 | +173,156.03 | +117,604.57 | -55,551.46 | -33 | -5 | 1/0 | -24,878.33 | -60,303.14 | +4,751.68 | 33/31 | -84,130.26 |
| `unconfirmed_recovery` | early | 22 | +165,491.52 | +99,434.37 | -66,057.15 | -18 | -3 | 1/0 | -47,849.23 | -67,351.75 | +1,294.60 | 18/20 | -94,635.95 |
| `unconfirmed_recovery` | later | 23 | +7,664.51 | +18,170.20 | +10,505.69 | -15 | -2 | 0/0 | +22,970.90 | +7,048.61 | +3,457.08 | 15/11 | -9,454.54 |
| `unconfirmed_recovery` | strict | 32 | +92,732.65 | +76,511.62 | -16,221.03 | -23 | -5 | 1/0 | +3,520.12 | -14,604.01 | -1,617.02 | 23/18 | -37,700.89 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `45` across `14` active days
- Trades with positive `peak_pts > 0` that ended negative: **`25`** (of which `≥+5%`: **`13`**, `≥+10%`: **`3`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`2`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 2 | -12,415.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 3 | +2,453.75 | +19,578.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | +14,456.00 | +14,456.00 | pnl_rs(gross) |
| 2026-12-21 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 8 | -250.25 | +19,292.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | -1,985.75 | +18,226.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | +6,639.75 | +20,413.25 | pnl_rs(gross) |
| 2026-12-28 | 2 | +7,098.00 | +19,422.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+7,098.00`, closed peak `+19,422.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→145.75 | peak `+24.95 pts (+20.6%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+19,422.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %)` | **-12,324.00**
