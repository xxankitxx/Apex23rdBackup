# Agent 058 Evidence Dossier — `edge_breakout`

- **Cluster**: `01_live_pair_and_edge`
- **Family**: Gamma breakout
- **Code pointer**: `apex/engine/paper.py evaluate_spot_breakout and buyer_edge_gate`
- **Exact mechanic (Doc 209/choices)**: Spot breakout retests use the buyer edge gate and premium bracket.
- **Prior candidate hypothesis (treat as unverified)**: Compare variance generated before the break with variance including the break. If only the break clears the gate, require the retest bid to hold above the pre-break offer. | Risk: The first impulse may start a new volatility regime. | Check: Reject if single-jump gate crossings are no worse than other entries after matching expiry and spread.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `86 of 149`, losing days `17 of 28`, avg `-0.11`, ex-best2 `-0.39`, cause: -10 % stops on ordinary days (75 of 149); its expiry trades are copies of edge_bracket_only, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -75,747.35 | -9,116.25 | +66,631.10 | -1,683.27 | -2,941.25 | 20/24/1 | -187,529.10 | -183,222.21 | 233 (98/135/0, 57.9%) | 0 | 0/0 | 2026-12-16 (+67,246.65) / 2026-12-04 (-30,726.15) |
| Early 22d (≤20 Nov) | 22 | -132,140.45 | -95,637.75 | +36,502.70 | -6,006.38 | -10,442.45 | 8/14/0 | -172,259.33 | -153,000.28 | 130 (51/79/0, 60.8%) | 0 | 0/0 | 2026-10-27 (+21,185.57) / 2026-11-06 (-28,346.81) |
| Later 23d (≥23 Nov) | 23 | +56,393.10 | +86,521.50 | +30,128.40 | +2,451.87 | +638.60 | 12/10/1 | -55,388.65 | -84,403.44 | 103 (47/56/0, 54.4%) | 0 | 0/0 | 2026-12-16 (+67,246.65) / 2026-12-04 (-30,726.15) |
| 21–24 Dec | 4 | -29,886.30 | -24,462.75 | +5,423.55 | -7,471.57 | -22,271.47 | 1/3/0 | -51,022.86 | -71,822.31 | 18 (6/12/0, 66.7%) | 0 | 0/0 | 2026-12-24 (+41,936.01) / 2026-12-21 (-27,279.36) |
| Strict whole | 32 | -52,722.17 | -6,214.00 | +46,508.17 | -1,647.57 | -2,415.18 | 14/17/1 | -164,503.92 | -118,261.02 | 162 (68/94/0, 58.0%) | 0 | 0/0 | 2026-12-16 (+67,246.65) / 2026-12-04 (-30,726.15) |
- Defective 19 Oct (excluded above): `+24,828.03`, closes `3`
- Stale exits: `2`, gap trades: `54`; fill-basis counts: `{'source/source': 233}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-9,116.25` → after-fee `-75,747.35` (fees `+66,631.10`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-1,683.27` vs `conductor` `-6,551.63`, vs `futures_only` `-4,774.45`, vs `random_entry` `+2,183.79`
- Daily Pearson corr: vs `conductor` `0.078`, vs `futures_only` `0.341`, vs `random_entry` `0.069`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TIME (max hold 30 min)` | 60 | 76.7% | +234,327.22 | +3,905.45 | +17,739.53 |
| `STOP (premium -10.1 %)` | 31 | 0.0% | -325,403.40 | -10,496.88 | +8,375.65 |
| `STOP (premium -10.2 %)` | 20 | 0.0% | -200,058.85 | -10,002.94 | +5,159.60 |
| `STOP (premium -10.0 %)` | 13 | 0.0% | -147,229.86 | -11,325.37 | +3,800.86 |
| `STOP (premium -10.3 %)` | 8 | 0.0% | -72,038.51 | -9,004.81 | +1,877.51 |
| `TARGET (premium +20.2 %)` | 6 | 100.0% | +109,554.21 | +18,259.03 | +1,859.04 |
| `STOP (premium -10.6 %)` | 6 | 0.0% | -71,475.93 | -11,912.65 | +1,708.18 |
| `STOP (premium -10.7 %)` | 6 | 0.0% | -64,453.21 | -10,742.20 | +1,555.96 |
| `TARGET (premium +20.3 %)` | 5 | 100.0% | +91,839.20 | +18,367.84 | +1,513.80 |
| `STOP (premium -10.4 %)` | 5 | 0.0% | -60,346.16 | -12,069.23 | +1,511.41 |
| `STOP (premium -10.5 %)` | 5 | 0.0% | -58,451.90 | -11,690.38 | +1,414.40 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +97,861.20 | +19,572.24 | +1,621.30 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 34 | 73 | 28/45 | -112,618.15 | -168,670.27 | 3 | -94,302.59 |
| `COMPRESSION` | 22 | 36 | 15/21 | -5,215.13 | -24,422.33 | 3 | +15,793.57 |
| `UNCERTAIN` | 21 | 36 | 16/20 | -11,141.11 | -40,639.66 | 2 | -42,847.92 |
| `RANGE` | 22 | 30 | 15/15 | +64,387.31 | +25,546.88 | 3 | +9,571.48 |
| `EXHAUSTION` | 14 | 19 | 8/11 | +10,366.09 | -12,508.93 | 1 | +16,426.99 |
| `WARMING` | 10 | 12 | 3/9 | -60,478.04 | -77,120.67 | 0 | -25,925.83 |
| `BREAKOUT` | 8 | 9 | 3/6 | -20,852.76 | -42,404.96 | 1 | +10,578.35 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 119t, 45%W, +73,608.83, `PE`: 114t, 38%W, -149,356.18
- **Month**: `2026-10`: 57t, 42%W, +1,575.70 (fees +16,413.05), `2026-11`: 89t, 36%W, -144,653.46 (fees +24,474.96), `2026-12`: 87t, 47%W, +67,330.41 (fees +25,743.09)
- **Entry IST**: `09:15-09:44`: 63t, 37%W, -26,667.16, `09:45-10:29`: 59t, 39%W, -16,607.39, `10:30-11:59`: 48t, 52%W, +65,571.39, `12:00-13:59`: 40t, 50%W, +12,638.45, `14:00-14:59`: 19t, 26%W, -90,960.92, `15:00+`: 4t, 25%W, -19,721.72
- **Hold sec**: `<30s`: 1t, 0%W, -15,200.20, `30-119s`: 17t, 12%W, -117,579.90, `120-599s`: 69t, 29%W, -157,717.70, `600-1799s`: 86t, 34%W, -19,576.77, `>=1800s`: 60t, 77%W, +234,327.22

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-24 `25400PE` 177.1s `TARGET (premium +21.0 %)` `+28,825.53`; 2026-10-30 `23100PE` 1200.8s `TARGET (premium +20.8 %)` `+26,049.29`; 2026-12-08 `26200PE` 133.8s `TARGET (premium +21.1 %)` `+24,921.13`; 2026-12-18 `25700CE` 1189.3s `TARGET (premium +20.6 %)` `+24,673.10`; 2026-11-19 `25400CE` 961.6s `TARGET (premium +20.0 %)` `+24,449.18`
**Losers**: 2026-12-24 `25350PE` 280.0s `STOP (premium -10.8 %)` `-19,258.80`; 2026-10-30 `23000CE` 180.7s `STOP (premium -10.5 %)` `-16,287.68`; 2026-12-24 `25350PE` 390.2s `STOP (premium -10.1 %)` `-16,075.62`; 2026-12-08 `26050PE` 306.3s `STOP (premium -12.1 %)` `-16,015.54`; 2026-12-11 `25950CE` 576.0s `STOP (premium -10.0 %)` `-16,001.27`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 43 | -135,551.79 | -80,044.15 | +55,507.64 | 6 | 1 | 0/0 | +55,143.62 | +28,596.96 | +26,910.68 | 0/0 | +25,528.87 |
| `failed_followthrough` | early | 21 | -161,466.79 | -167,248.07 | -5,781.28 | 5 | 1 | 0/0 | -5,296.07 | -15,128.90 | +9,347.62 | 0/0 | -14,889.25 |
| `failed_followthrough` | later | 22 | +25,915.00 | +87,203.92 | +61,288.92 | 1 | 0 | 0/0 | +60,439.69 | +43,725.86 | +17,563.06 | 0/0 | +31,310.15 |
| `failed_followthrough` | strict | 32 | -110,705.95 | -42,111.51 | +68,594.44 | 3 | -1 | 0/0 | +67,844.56 | +48,640.15 | +19,954.29 | 0/0 | +38,615.67 |
| `failed_thrust` | all | 43 | -135,551.79 | -84,669.08 | +50,882.71 | -21 | 1 | 2/0 | +69,687.31 | +33,022.44 | +17,860.27 | 21/13 | +19,124.70 |
| `failed_thrust` | early | 21 | -161,466.79 | -125,663.94 | +35,802.85 | -12 | 1 | 1/0 | +46,831.31 | +21,180.90 | +14,621.95 | 12/7 | +4,044.84 |
| `failed_thrust` | later | 22 | +25,915.00 | +40,994.86 | +15,079.86 | -9 | 0 | 1/0 | +22,856.00 | +11,841.54 | +3,238.32 | 9/6 | -7,346.06 |
| `failed_thrust` | strict | 32 | -110,705.95 | -73,630.33 | +37,075.62 | -17 | 1 | 2/0 | +52,419.66 | +17,234.23 | +19,841.39 | 17/11 | +9,784.43 |
| `premium_refusal` | all | 43 | -135,551.79 | -147,170.04 | -11,618.25 | 0 | 0 | 0/0 | -11,015.60 | -11,618.25 | +0.00 | 0/1 | -11,618.25 |
| `premium_refusal` | early | 21 | -161,466.79 | -161,466.79 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 22 | +25,915.00 | +14,296.75 | -11,618.25 | 0 | 0 | 0/0 | -11,015.60 | -11,618.25 | +0.00 | 0/1 | -11,618.25 |
| `premium_refusal` | strict | 32 | -110,705.95 | -122,324.20 | -11,618.25 | 0 | 0 | 0/0 | -11,015.60 | -11,618.25 | +0.00 | 0/1 | -11,618.25 |
| `spread_toll` | all | 43 | -135,551.79 | -135,551.79 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 21 | -161,466.79 | -161,466.79 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | +25,915.00 | +25,915.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -110,705.95 | -110,705.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 43 | -135,551.79 | -135,551.79 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 21 | -161,466.79 | -161,466.79 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 22 | +25,915.00 | +25,915.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | -110,705.95 | -110,705.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 43 | -135,551.79 | -107,233.96 | +28,317.83 | -15 | 0 | 2/0 | +40,401.13 | +22,644.87 | +5,672.96 | 15/10 | +13,049.97 |
| `unconfirmed_recovery` | early | 21 | -161,466.79 | -114,229.91 | +47,236.88 | -8 | -1 | 1/0 | +52,720.91 | +40,966.10 | +6,270.78 | 8/4 | +33,271.07 |
| `unconfirmed_recovery` | later | 22 | +25,915.00 | +6,995.95 | -18,919.05 | -7 | 1 | 1/0 | -12,319.78 | -18,321.23 | -597.82 | 7/6 | -34,186.91 |
| `unconfirmed_recovery` | strict | 32 | -110,705.95 | -63,640.90 | +47,065.05 | -12 | 0 | 1/0 | +55,640.39 | +37,943.49 | +9,121.56 | 12/7 | +31,797.19 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `87` across `17` active days
- Trades with positive `peak_pts > 0` that ended negative: **`51`** (of which `≥+5%`: **`19`**, `≥+10%`: **`7`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`3`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 6 | +48,594.00 | +49,094.50 | pnl_rs(gross) |
| 2026-12-17 | 9 | +48,587.50 | +53,235.00 | pnl_rs(gross) |
| 2026-12-18 | 10 | +16,282.50 | +35,408.75 | pnl_rs(gross) |
| 2026-12-21 | 3 | -26,893.75 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 5 | -22,470.50 | +19,292.00 | pnl_rs(gross) |
| 2026-12-23 | 7 | -24,267.75 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 9 | +21,203.00 | +58,743.75 | pnl_rs(gross) |
| 2026-12-28 | 3 | -25,727.00 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (3 closes, day close `-25,727.00`, closed peak `+0.00`, metric `pnl_rs(gross)`)
- 09:31:30→09:34:01 `NIFTY|OPT|2026-12-29|25300|PE` 129.20→115.50 | peak `+0.05 pts (+0.0%)` worst `-14.049999999999983` | `STOP (premium -10.6 %)` | **-9,795.50**
- 09:35:54→09:36:52 `NIFTY|OPT|2026-12-29|25200|CE` 126.95→114.50 | peak `+2.00 pts (+1.6%)` worst `-13.100000000000009` | `STOP (premium -10.3 %)` | **-8,092.50**
- 09:37:49→09:38:29 `NIFTY|OPT|2026-12-29|25200|CE` 127.45→114.05 | peak `+2.45 pts (+1.9%)` worst `-13.400000000000006` | `STOP (premium -10.5 %)` | **-7,839.00**
