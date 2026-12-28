# Agent 119 Evidence Dossier — `rev_fbreak`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Failed extreme
- **Code pointer**: `apex/engine/council/rev_fbreak.py Strategy._tick and on_second`
- **Exact mechanic (Doc 209/choices)**: The normal-day book buys a reversal following a failed session extreme.
- **Prior candidate hypothesis (treat as unverified)**: Require a fixed-strike counter-leg bid rise while the original premium retreats through its prior bid before buying the reclaim. | Risk: A real reversal may begin with both premiums rising. | Check: Reject if failed reclaims repeat as often after the two-leg check or the extra spread exceeds the saving.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `16 of 27`, losing days `9 of 18`, avg `+1.27`, ex-best2 `-0.35`, cause: 10 of 16 losers were never up 3 %: the reversal simply did not come; one loser (17 Dec) from a false day high, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -18,905.45 | -7,741.50 | +11,163.95 | -420.12 | +0.00 | 12/16/17 | -99,715.09 | -108,975.34 | 41 (15/26/0, 63.4%) | 0 | 0/0 | 2026-12-21 (+48,524.16) / 2026-11-20 (-25,086.86) |
| Early 22d (≤20 Nov) | 22 | -73,717.12 | -68,500.25 | +5,216.87 | -3,350.78 | +0.00 | 4/9/9 | -123,831.46 | -79,615.69 | 20 (6/14/0, 70.0%) | 0 | 0/0 | 2026-11-13 (+32,285.48) / 2026-11-20 (-25,086.86) |
| Later 23d (≥23 Nov) | 23 | +54,811.67 | +60,758.75 | +5,947.08 | +2,383.12 | +0.00 | 8/7/8 | -13,702.76 | -29,359.65 | 21 (9/12/0, 57.1%) | 0 | 0/0 | 2026-12-21 (+48,524.16) / 2026-12-10 (-12,326.58) |
| 21–24 Dec | 4 | +62,436.26 | +63,706.50 | +1,270.24 | +15,609.07 | +9,251.99 | 2/1/1 | -4,591.88 | -4,591.88 | 4 (3/1/0, 25.0%) | 0 | 0/0 | 2026-12-21 (+48,524.16) / 2026-12-24 (-4,591.88) |
| Strict whole | 32 | -58,329.57 | -50,761.75 | +7,567.82 | -1,822.80 | +0.00 | 7/12/13 | -126,844.00 | -144,870.07 | 28 (8/20/0, 71.4%) | 0 | 0/0 | 2026-12-21 (+48,524.16) / 2026-11-20 (-25,086.86) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'source/source': 41}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-7,741.50` → after-fee `-18,905.45` (fees `+11,163.95`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-420.12` vs `conductor` `-5,288.48`, vs `futures_only` `-3,511.30`, vs `random_entry` `+3,446.95`
- Daily Pearson corr: vs `conductor` `-0.252`, vs `futures_only` `-0.043`, vs `random_entry` `-0.121`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL TIME` | 16 | 37.5% | -1,621.24 | -101.33 | +4,373.99 |
| `COUNCIL SL` | 16 | 0.0% | -198,652.65 | -12,415.79 | +3,912.65 |
| `COUNCIL TP` | 9 | 100.0% | +181,368.44 | +20,152.05 | +2,877.31 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `EXHAUSTION` | 9 | 10 | 4/6 | -6,731.31 | -27,434.21 | 1 | -5,696.10 |
| `COMPRESSION` | 7 | 8 | 4/4 | +10,275.33 | -7,923.75 | 0 | -16,024.30 |
| `DIRECTIONAL` | 6 | 7 | 4/3 | +26,253.38 | +5,830.42 | 1 | +13,520.99 |
| `UNCERTAIN` | 7 | 7 | 0/7 | -53,511.35 | -50,764.02 | 0 | -50,764.02 |
| `RANGE` | 5 | 5 | 0/5 | -54,274.16 | -49,701.28 | 0 | -36,710.60 |
| `BREAKOUT` | 3 | 3 | 3/0 | +64,464.07 | +37,698.82 | 1 | +45,954.36 |
| `WARMING` | 1 | 1 | 0/1 | -13,914.29 | +0.00 | 0 | -13,914.29 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 23t, 39%W, +32,942.58, `PE`: 18t, 33%W, -51,848.03
- **Month**: `2026-10`: 7t, 29%W, -27,528.81 (fees +1,821.31), `2026-11`: 16t, 25%W, -75,547.96 (fees +4,125.96), `2026-12`: 18t, 50%W, +84,171.32 (fees +5,216.68)
- **Entry IST**: `09:45-10:29`: 6t, 17%W, -31,854.86, `10:30-11:59`: 11t, 45%W, +1,431.47, `12:00-13:59`: 18t, 28%W, -38,156.75, `14:00-14:59`: 6t, 67%W, +49,674.69
- **Hold sec**: `30-119s`: 1t, 0%W, -12,340.24, `120-599s`: 7t, 43%W, +11,714.42, `600-1799s`: 13t, 38%W, -5,010.59, `>=1800s`: 20t, 35%W, -13,269.04

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-21 `25550CE` 2269.0s `COUNCIL TP` `+27,347.52`; 2026-12-21 `25550CE` 486.0s `COUNCIL TP` `+21,176.64`; 2026-12-18 `25800PE` 650.0s `COUNCIL TP` `+20,491.00`; 2026-12-07 `25650CE` 659.0s `COUNCIL TP` `+19,990.27`; 2026-11-13 `25050CE` 496.0s `COUNCIL TP` `+19,968.49`
**Losers**: 2026-11-19 `25350PE` 1030.0s `COUNCIL SL` `-14,178.90`; 2026-12-14 `25850CE` 390.0s `COUNCIL SL` `-13,914.67`; 2026-11-20 `25550PE` 1290.0s `COUNCIL SL` `-13,643.80`; 2026-11-05 `24450PE` 1890.0s `COUNCIL SL` `-13,385.46`; 2026-11-18 `25150CE` 2020.0s `COUNCIL SL` `-12,914.36`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -27,438.33 | -6,903.21 | +20,535.12 | 1 | 0 | 0/0 | +20,426.54 | +18,732.70 | +1,802.42 | 0/0 | +7,973.15 |
| `failed_followthrough` | early | 22 | -74,380.22 | -65,103.07 | +9,277.15 | 0 | 0 | 0/0 | +9,253.91 | +9,277.15 | +0.00 | 0/0 | +2,578.79 |
| `failed_followthrough` | later | 23 | +46,941.89 | +58,199.86 | +11,257.97 | 1 | 0 | 0/0 | +11,172.63 | +9,455.55 | +1,802.42 | 0/0 | -1,304.00 |
| `failed_followthrough` | strict | 32 | -63,633.96 | -35,793.89 | +27,840.07 | 0 | -1 | 0/0 | +27,713.20 | +26,037.65 | +1,802.42 | 0/0 | +15,278.10 |
| `failed_thrust` | all | 45 | -27,438.33 | -27,438.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | early | 22 | -74,380.22 | -74,380.22 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 23 | +46,941.89 | +46,941.89 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | strict | 32 | -63,633.96 | -63,633.96 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | all | 45 | -27,438.33 | -27,438.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | -74,380.22 | -74,380.22 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | +46,941.89 | +46,941.89 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -63,633.96 | -63,633.96 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -27,438.33 | -27,438.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -74,380.22 | -74,380.22 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +46,941.89 | +46,941.89 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -63,633.96 | -63,633.96 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -27,438.33 | -113,858.08 | -86,419.75 | -3 | 1 | 2/0 | -80,965.18 | -90,717.45 | +4,297.70 | 3/7 | -110,929.06 |
| `trend_conflict` | early | 22 | -74,380.22 | -88,091.05 | -13,710.83 | -2 | -1 | 0/0 | -11,303.33 | -13,710.83 | +0.00 | 2/3 | -38,220.14 |
| `trend_conflict` | later | 23 | +46,941.89 | -25,767.03 | -72,708.92 | -1 | 2 | 2/0 | -69,661.85 | -77,006.62 | +4,297.70 | 1/4 | -79,686.96 |
| `trend_conflict` | strict | 32 | -63,633.96 | -118,811.61 | -55,177.65 | -2 | 1 | 2/0 | -51,845.17 | -59,475.35 | +4,297.70 | 2/4 | -79,686.96 |
| `unconfirmed_recovery` | all | 45 | -27,438.33 | -21,271.36 | +6,166.97 | -2 | -1 | 0/0 | +7,675.99 | +6,166.97 | +0.00 | 2/1 | -7,747.32 |
| `unconfirmed_recovery` | early | 22 | -74,380.22 | -92,889.93 | -18,509.71 | 0 | 0 | 0/0 | -17,989.30 | -18,509.71 | +0.00 | 0/1 | -18,509.71 |
| `unconfirmed_recovery` | later | 23 | +46,941.89 | +71,618.57 | +24,676.68 | -2 | -1 | 0/0 | +25,665.29 | +24,676.68 | +0.00 | 2/0 | +10,762.39 |
| `unconfirmed_recovery` | strict | 32 | -63,633.96 | -38,957.28 | +24,676.68 | -2 | -1 | 0/0 | +25,665.29 | +24,676.68 | +0.00 | 2/0 | +10,762.39 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `19` across `12` active days
- Trades with positive `peak_pts > 0` that ended negative: **`9`** (of which `≥+5%`: **`2`**, `≥+10%`: **`1`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 1 | -5,687.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 3 | -12,535.25 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 2 | +14,140.75 | +21,199.75 | pnl_rs(gross) |
| 2026-12-21 | 2 | +45,506.50 | +45,506.50 | pnl_rs(gross) |
| 2026-12-22 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 1 | +18,807.75 | +18,807.75 | pnl_rs(gross) |
| 2026-12-24 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 2 | -25,106.25 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `-25,106.25`, closed peak `+0.00`, metric `pnl_rs(gross)`)
- 10:03:09→10:05:49 `NIFTY|OPT|2026-12-29|25200|CE` 98.45→85.90 | peak `+0.00 pts (+0.0%)` worst `-12.700000000000003` | `COUNCIL SL` | **-12,236.25**
- 10:22:03→10:23:47 `NIFTY|OPT|2026-12-29|25400|PE` 119.45→101.45 | peak `+1.45 pts (+1.2%)` worst `-18.0` | `COUNCIL SL` | **-12,870.00**
