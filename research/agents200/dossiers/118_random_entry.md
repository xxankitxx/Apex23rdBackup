# Agent 118 Evidence Dossier — `random_entry`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Random control
- **Code pointer**: `apex/engine/paper.py random_schedule and evaluate_random_entry`
- **Exact mechanic (Doc 209/choices)**: A day and book seeded schedule supplies the baseline entries.
- **Prior candidate hypothesis (treat as unverified)**: Preserve the original null. Add a separately seeded, quote-eligible control matching the evaluated strategy’s option side and expiry mix using prior days only. | Risk: Matching on the same day would leak the opportunities being evaluated. | Check: Reject the claimed edge if the candidate fails to beat the 95th percentile of the preregistered control seeds across held-out sessions.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `107 of 164`, losing days `19 of 30`, avg `-0.68`, ex-best2 `-1.57`, cause: costs plus chance; side is not random (buys with the last minute), prior label: `Keep until a fair yardstick is built`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -174,018.08 | -108,059.25 | +65,958.83 | -3,867.07 | -4,389.84 | 17/28/0 | -280,825.09 | -237,480.38 | 248 (92/156/0, 62.9%) | 0 | 0/0 | 2026-12-22 (+71,403.02) / 2026-12-21 (-50,689.97) |
| Early 22d (≤20 Nov) | 22 | -129,852.33 | -95,046.25 | +34,806.08 | -5,902.38 | -6,377.23 | 7/15/0 | -164,265.29 | -139,133.52 | 132 (51/81/0, 61.4%) | 0 | 0/0 | 2026-11-11 (+21,555.03) / 2026-11-02 (-42,261.19) |
| Later 23d (≥23 Nov) | 23 | -44,165.75 | -13,013.00 | +31,152.75 | -1,920.25 | -1,113.47 | 10/13/0 | -150,972.76 | -98,346.86 | 116 (41/75/0, 64.7%) | 0 | 0/0 | 2026-12-22 (+71,403.02) / 2026-12-21 (-50,689.97) |
| 21–24 Dec | 4 | -4,963.77 | +2,141.75 | +7,105.52 | -1,240.94 | -12,838.41 | 1/3/0 | -71,976.95 | -50,689.97 | 28 (7/21/0, 75.0%) | 0 | 0/0 | 2026-12-22 (+71,403.02) / 2026-12-21 (-50,689.97) |
| Strict whole | 32 | -141,250.54 | -95,979.00 | +45,271.54 | -4,414.08 | -5,238.47 | 11/21/0 | -248,057.55 | -199,821.49 | 171 (57/114/0, 66.7%) | 0 | 0/0 | 2026-12-22 (+71,403.02) / 2026-12-21 (-50,689.97) |
- Defective 19 Oct (excluded above): `+9,382.48`, closes `6`
- Stale exits: `1`, gap trades: `18`; fill-basis counts: `{'source/source': 248}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-108,059.25` → after-fee `-174,018.08` (fees `+65,958.83`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-3,867.07` vs `conductor` `-8,735.43`, vs `futures_only` `-6,958.25`, vs `random_entry` `+0.00`
- Daily Pearson corr: vs `conductor` `-0.175`, vs `futures_only` `-0.257`, vs `random_entry` `1.000`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP` | 125 | 0.0% | -740,433.80 | -5,923.47 | +31,995.55 |
| `TRAIL` | 119 | 72.3% | +563,914.30 | +4,738.78 | +32,870.20 |
| `TIME (15:25 flatten)` | 3 | 66.7% | -995.77 | -331.92 | +820.27 |
| `TIME (15:40 flatten)` | 1 | 100.0% | +3,497.19 | +3,497.19 | +272.81 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `COMPRESSION` | 35 | 60 | 26/34 | +42,483.74 | -31,384.04 | 3 | +79,747.52 |
| `DIRECTIONAL` | 31 | 46 | 19/27 | -29,260.82 | -56,140.90 | 1 | -51,572.39 |
| `RANGE` | 28 | 46 | 11/35 | -80,571.49 | -92,607.27 | 0 | -65,456.13 |
| `UNCERTAIN` | 23 | 36 | 12/24 | -34,180.24 | -82,215.80 | 1 | -70,963.85 |
| `WARMING` | 23 | 28 | 9/19 | -48,296.53 | -57,118.97 | 0 | -13,437.86 |
| `EXHAUSTION` | 18 | 22 | 6/16 | -18,816.05 | -55,141.99 | 1 | +2,179.61 |
| `BREAKOUT` | 9 | 9 | 4/5 | -9,285.03 | -18,414.08 | 0 | -18,414.08 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 118t, 35%W, -88,805.22, `PE`: 130t, 37%W, -85,212.86
- **Month**: `2026-10`: 48t, 42%W, -17,121.30 (fees +12,603.80), `2026-11`: 103t, 34%W, -123,588.22 (fees +27,352.47), `2026-12`: 97t, 35%W, -33,308.56 (fees +26,002.56)
- **Entry IST**: `09:15-09:44`: 18t, 33%W, -32,164.11, `09:45-10:29`: 39t, 46%W, -16,827.97, `10:30-11:59`: 51t, 43%W, -33,463.54, `12:00-13:59`: 88t, 25%W, -123,100.50, `14:00-14:59`: 36t, 33%W, +12,065.51, `15:00+`: 16t, 56%W, +19,472.53
- **Hold sec**: `<30s`: 11t, 9%W, -45,676.01, `30-119s`: 56t, 12%W, -253,914.12, `120-599s`: 144t, 40%W, -136,931.20, `600-1799s`: 35t, 66%W, +267,548.33, `>=1800s`: 2t, 0%W, -5,045.08

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-22 `25300CE` 605.4s `TRAIL` `+72,437.44`; 2026-12-15 `25900CE` 859.0s `TRAIL` `+53,344.29`; 2026-10-27 `22700CE` 679.1s `TRAIL` `+38,445.43`; 2026-11-03 `23750PE` 272.1s `TRAIL` `+37,259.03`; 2026-11-17 `25550PE` 773.8s `TRAIL` `+27,401.92`
**Losers**: 2026-12-08 `25950CE` 422.2s `STOP` `-29,922.72`; 2026-12-01 `25950CE` 52.1s `STOP` `-18,808.47`; 2026-10-27 `22750PE` 100.0s `STOP` `-15,667.92`; 2026-11-03 `23700PE` 54.0s `STOP` `-15,219.31`; 2026-11-17 `25400CE` 181.4s `STOP` `-14,950.53`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -177,926.42 | -206,951.70 | -29,025.28 | 5 | 2 | 1/0 | -28,541.98 | -36,735.55 | +7,710.27 | 0/0 | -35,553.45 |
| `failed_followthrough` | early | 22 | -131,846.27 | -168,891.85 | -37,045.58 | 5 | 2 | 1/0 | -36,456.79 | -43,453.38 | +6,407.80 | 0/0 | -43,075.73 |
| `failed_followthrough` | later | 22 | -46,080.15 | -38,059.85 | +8,020.30 | 0 | 0 | 0/0 | +7,914.81 | +6,717.83 | +1,302.47 | 0/0 | +1,492.13 |
| `failed_followthrough` | strict | 31 | -137,917.18 | -153,215.50 | -15,298.32 | 3 | 1 | 1/0 | -14,946.60 | -23,776.74 | +8,478.42 | 0/0 | -21,826.49 |
| `failed_thrust` | all | 44 | -177,926.42 | -175,639.82 | +2,286.60 | -8 | 0 | 0/0 | +8,112.51 | +3,567.55 | -1,280.95 | 8/6 | -3,835.64 |
| `failed_thrust` | early | 22 | -131,846.27 | -141,429.99 | -9,583.72 | -4 | 0 | 0/0 | -5,914.52 | -9,883.60 | +299.88 | 4/4 | -13,914.77 |
| `failed_thrust` | later | 22 | -46,080.15 | -34,209.83 | +11,870.32 | -4 | 0 | 0/0 | +14,027.03 | +13,451.15 | -1,580.83 | 4/2 | +5,748.08 |
| `failed_thrust` | strict | 31 | -137,917.18 | -127,381.97 | +10,535.21 | -6 | 0 | 0/0 | +14,139.03 | +11,241.80 | -706.59 | 6/3 | +4,412.97 |
| `premium_refusal` | all | 44 | -177,926.42 | -173,316.62 | +4,609.80 | -4 | 0 | 0/0 | +7,125.03 | +3,813.57 | +796.23 | 4/2 | -1,369.74 |
| `premium_refusal` | early | 22 | -131,846.27 | -129,327.56 | +2,518.71 | -1 | 0 | 0/0 | +3,343.98 | +876.27 | +1,642.44 | 1/1 | -3,460.83 |
| `premium_refusal` | later | 22 | -46,080.15 | -43,989.06 | +2,091.09 | -3 | 0 | 0/0 | +3,781.05 | +2,937.30 | -846.21 | 3/1 | -1,009.02 |
| `premium_refusal` | strict | 31 | -137,917.18 | -139,286.92 | -1,369.74 | -3 | 0 | 0/0 | +812.09 | -1,341.42 | -28.32 | 3/2 | -4,469.85 |
| `spread_toll` | all | 44 | -177,926.42 | -177,926.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -131,846.27 | -131,846.27 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -46,080.15 | -46,080.15 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -137,917.18 | -137,917.18 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -177,926.42 | -188,750.80 | -10,824.38 | -9 | 0 | 1/0 | -4,102.57 | -5,148.53 | -5,675.85 | 9/7 | -18,939.43 |
| `trend_conflict` | early | 22 | -131,846.27 | -134,283.64 | -2,437.37 | -4 | 0 | 0/0 | +355.32 | +619.93 | -3,057.30 | 4/3 | -10,552.42 |
| `trend_conflict` | later | 22 | -46,080.15 | -54,467.16 | -8,387.01 | -5 | 0 | 1/0 | -4,457.89 | -5,768.46 | -2,618.55 | 5/4 | -13,272.16 |
| `trend_conflict` | strict | 31 | -137,917.18 | -144,984.25 | -7,067.07 | -8 | 0 | 1/0 | -1,036.95 | -3,999.44 | -3,067.63 | 8/6 | -15,182.12 |
| `unconfirmed_recovery` | all | 44 | -177,926.42 | -160,070.83 | +17,855.59 | -5 | -1 | 0/0 | +20,149.08 | +20,091.27 | -2,235.68 | 5/1 | +11,389.80 |
| `unconfirmed_recovery` | early | 22 | -131,846.27 | -133,374.36 | -1,528.09 | 0 | 0 | 0/0 | -1,069.65 | -1,528.09 | +0.00 | 0/1 | -1,528.09 |
| `unconfirmed_recovery` | later | 22 | -46,080.15 | -26,696.47 | +19,383.68 | -5 | -1 | 0/0 | +21,218.73 | +21,619.36 | -2,235.68 | 5/0 | +12,917.89 |
| `unconfirmed_recovery` | strict | 31 | -137,917.18 | -120,061.59 | +17,855.59 | -5 | -1 | 0/0 | +20,149.08 | +20,091.27 | -2,235.68 | 5/1 | +11,389.80 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `98` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`60`** (of which `≥+5%`: **`11`**, `≥+10%`: **`3`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`4`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | +3,344.25 | +3,344.25 | pnl_rs(gross) |
| 2026-12-17 | 2 | -455.00 | +1,820.00 | pnl_rs(gross) |
| 2026-12-18 | 10 | +12,246.00 | +15,522.00 | pnl_rs(gross) |
| 2026-12-21 | 14 | -46,592.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 4 | +72,670.00 | +72,670.00 | pnl_rs(gross) |
| 2026-12-23 | 5 | -20,218.25 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 5 | -3,380.00 | +14,040.00 | pnl_rs(gross) |
| 2026-12-28 | 1 | -7,579.00 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (1 closes, day close `-7,579.00`, closed peak `+0.00`, metric `pnl_rs(gross)`)
- 09:52:41→09:53:56 `NIFTY|OPT|2026-12-29|25200|CE` 130.10→119.50 | peak `+0.35 pts (+0.3%)` worst `-10.599999999999994` | `STOP` | **-7,579.00**
