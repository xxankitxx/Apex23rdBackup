# Agent 143 Evidence Dossier — `straddle_spike`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Straddle expansion
- **Code pointer**: `apex/engine/paper.py evaluate_spike_entry`
- **Exact mechanic (Doc 209/choices)**: The anchored straddle must beat theta and the leading leg must gain delta.
- **Prior candidate hypothesis (treat as unverified)**: Measure both legs at their bids. Confirm that the directional leg gained more than the round trip cost after subtracting common volatility expansion. | Risk: A volatility shock can precede direction. | Check: Reject if the proportion of paid round trips that never reach fee break-even fails to fall.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `53 of 89`, losing days `9 of 14`, avg `+0.27`, ex-best2 `-1.23`, cause: expiry-day decay counted 3.84 times too fast; buys after the jump; big stops, prior label: `Fix (no profit expected)`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -107,343.44 | -66,238.25 | +41,105.19 | -2,385.41 | +0.00 | 8/15/22 | -233,387.50 | -159,372.65 | 137 (55/82/0, 59.9%) | 0 | 0/0 | 2026-11-17 (+109,499.54) / 2026-11-03 (-57,448.82) |
| Early 22d (≤20 Nov) | 22 | -55,826.37 | -37,696.75 | +18,129.62 | -2,537.56 | +0.00 | 3/10/9 | -167,712.83 | -159,372.65 | 66 (24/42/0, 63.6%) | 0 | 0/0 | 2026-11-17 (+109,499.54) / 2026-11-03 (-57,448.82) |
| Later 23d (≥23 Nov) | 23 | -51,517.07 | -28,541.50 | +22,975.57 | -2,239.87 | +0.00 | 5/5/13 | -79,444.94 | -83,830.70 | 71 (31/40/0, 56.3%) | 0 | 0/0 | 2026-12-15 (+16,544.52) / 2026-12-01 (-46,693.72) |
| 21–24 Dec | 4 | +15,769.11 | +20,556.25 | +4,787.14 | +3,942.28 | +4,350.55 | 2/1/1 | -4,315.33 | -4,315.33 | 17 (8/9/0, 52.9%) | 0 | 0/0 | 2026-12-22 (+11,383.35) / 2026-12-21 (-4,315.33) |
| Strict whole | 32 | -41,871.98 | -12,311.00 | +29,560.98 | -1,308.50 | +0.00 | 5/10/17 | -167,916.04 | -92,170.88 | 94 (38/56/0, 59.6%) | 0 | 0/0 | 2026-11-17 (+109,499.54) / 2026-11-03 (-57,448.82) |
- Defective 19 Oct (excluded above): `-17,504.59`, closes `12`
- Stale exits: `0`, gap trades: `4`; fill-basis counts: `{'source/source': 137}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-66,238.25` → after-fee `-107,343.44` (fees `+41,105.19`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-2,385.41` vs `conductor` `-7,253.77`, vs `futures_only` `-5,476.59`, vs `random_entry` `+1,481.66`
- Daily Pearson corr: vs `conductor` `0.024`, vs `futures_only` `-0.089`, vs `random_entry` `0.073`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 71 | 74.6% | +827,809.14 | +11,659.28 | +22,511.11 |
| `STOP` | 65 | 0.0% | -955,379.23 | -14,698.14 | +18,118.23 |
| `THESIS-VOID (synchrony flipped)` | 1 | 100.0% | +20,226.65 | +20,226.65 | +475.85 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 19 | 94 | 40/54 | -5,836.09 | -53,202.15 | 13 | +24,421.92 |
| `BREAKOUT` | 17 | 43 | 15/28 | -109,733.72 | -160,559.82 | 4 | -85,103.06 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 68t, 37%W, -63,672.22, `PE`: 69t, 42%W, -43,671.22
- **Month**: `2026-10`: 20t, 35%W, -13,406.86 (fees +5,704.36), `2026-11`: 55t, 35%W, -74,614.25 (fees +14,638.75), `2026-12`: 62t, 45%W, -19,322.33 (fees +20,762.08)
- **Entry IST**: `09:15-09:44`: 3t, 33%W, -6,382.21, `09:45-10:29`: 19t, 42%W, +30,498.93, `10:30-11:59`: 29t, 45%W, -62,084.21, `12:00-13:59`: 65t, 37%W, +28,017.73, `14:00-14:59`: 20t, 35%W, -101,895.00, `15:00+`: 1t, 100%W, +4,501.32
- **Hold sec**: `<30s`: 8t, 12%W, -74,019.91, `30-119s`: 52t, 29%W, -264,359.98, `120-599s`: 72t, 49%W, +133,106.36, `600-1799s`: 5t, 60%W, +97,930.09

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26000CE` 532.3s `TRAIL` `+79,203.26`; 2026-12-01 `25900CE` 417.1s `TRAIL` `+53,406.62`; 2026-12-15 `25950CE` 414.9s `TRAIL` `+51,258.58`; 2026-11-17 `25500PE` 1430.2s `TRAIL` `+48,920.06`; 2026-12-22 `25350CE` 243.0s `TRAIL` `+39,918.01`
**Losers**: 2026-12-08 `26100CE` 96.7s `STOP` `-51,247.92`; 2026-12-15 `25950CE` 465.6s `STOP` `-41,536.56`; 2026-12-08 `26000PE` 181.2s `STOP` `-34,222.10`; 2026-12-08 `26050PE` 301.8s `STOP` `-31,530.89`; 2026-12-08 `26100CE` 327.2s `STOP` `-31,269.34`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -115,569.81 | -127,043.74 | -11,473.93 | 2 | 0 | 0/0 | -11,077.06 | -20,419.46 | +8,945.53 | 0/0 | -19,306.68 |
| `failed_followthrough` | early | 22 | -57,947.46 | -67,228.77 | -9,281.31 | 1 | 0 | 0/0 | -8,677.90 | -14,149.27 | +4,867.96 | 0/0 | -13,845.28 |
| `failed_followthrough` | later | 23 | -57,622.35 | -59,814.97 | -2,192.62 | 1 | 0 | 0/0 | -2,399.16 | -6,270.19 | +4,077.57 | 0/0 | -10,025.37 |
| `failed_followthrough` | strict | 32 | -60,681.14 | -58,309.79 | +2,371.35 | 1 | 0 | 0/0 | +2,153.37 | -1,706.22 | +4,077.57 | 0/0 | -5,461.40 |
| `failed_thrust` | all | 45 | -115,569.81 | -89,783.32 | +25,786.49 | -2 | 0 | 0/0 | +26,317.48 | +33,922.89 | -8,136.40 | 2/0 | +11,785.57 |
| `failed_thrust` | early | 22 | -57,947.46 | -57,947.46 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 23 | -57,622.35 | -31,835.86 | +25,786.49 | -2 | 0 | 0/0 | +26,317.48 | +33,922.89 | -8,136.40 | 2/0 | +11,785.57 |
| `failed_thrust` | strict | 32 | -60,681.14 | -34,894.65 | +25,786.49 | -2 | 0 | 0/0 | +26,317.48 | +33,922.89 | -8,136.40 | 2/0 | +11,785.57 |
| `premium_refusal` | all | 45 | -115,569.81 | -115,569.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | -57,947.46 | -57,947.46 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -57,622.35 | -57,622.35 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -60,681.14 | -60,681.14 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -115,569.81 | -115,569.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -57,947.46 | -57,947.46 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -57,622.35 | -57,622.35 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -60,681.14 | -60,681.14 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -115,569.81 | -115,569.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | -57,947.46 | -57,947.46 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 23 | -57,622.35 | -57,622.35 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | -60,681.14 | -60,681.14 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 45 | -115,569.81 | -137,014.15 | -21,444.34 | -1 | 1 | 1/0 | -18,604.62 | -22,848.51 | +1,404.17 | 1/2 | -28,109.44 |
| `unconfirmed_recovery` | early | 22 | -57,947.46 | -59,187.80 | -1,240.34 | 0 | 0 | 0/0 | -716.07 | -1,868.29 | +627.95 | 0/1 | -1,240.34 |
| `unconfirmed_recovery` | later | 23 | -57,622.35 | -77,826.35 | -20,204.00 | -1 | 1 | 1/0 | -17,888.55 | -20,980.22 | +776.22 | 1/1 | -26,869.10 |
| `unconfirmed_recovery` | strict | 32 | -60,681.14 | -80,885.14 | -20,204.00 | -1 | 1 | 1/0 | -17,888.55 | -20,980.22 | +776.22 | 1/1 | -26,869.10 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `70` across `9` active days
- Trades with positive `peak_pts > 0` that ended negative: **`34`** (of which `≥+5%`: **`16`**, `≥+10%`: **`7`**, `≥+15%`: **`4`**)
- Closed daily balance went `>0` then ended `<0`: **`1`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | -4,046.25 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 17 | +25,086.75 | +41,067.00 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 3 | +53,709.50 | +68,978.00 | pnl_rs(gross) |

### 2026-12-28 Trades (3 closes, day close `+53,709.50`, closed peak `+68,978.00`, metric `pnl_rs(gross)`)
- 10:17:28→10:22:02 `NIFTY|OPT|2026-12-29|25250|CE` 106.60→136.00 | peak `+49.50 pts (+46.4%)` worst `-1.0` | `TRAIL` | **+26,754.00**
- 12:05:33→12:13:21 `NIFTY|OPT|2026-12-29|25400|PE` 118.40→159.00 | peak `+52.30 pts (+44.2%)` worst `-8.100000000000009` | `TRAIL` | **+42,224.00**
- 14:55:54→14:59:53 `NIFTY|OPT|2026-12-29|25350|CE` 95.00→86.30 | peak `+2.35 pts (+2.5%)` worst `-9.099999999999994` | `STOP` | **-15,268.50**
