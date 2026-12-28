# Agent 100 Evidence Dossier — `n01_absorb`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Absorption reversal
- **Code pointer**: `apex/engine/gen2.py Gen2._n01 and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: The reversal trades against signed pressure that price failed to follow. Signal key n01_rev.
- **Prior candidate hypothesis (treat as unverified)**: Require an actual midpoint turn after the absorption episode and compare its offer with the last stalled quote. | Risk: A fast reversal can leave without a retracement. | Check: Reject if the extra turn does not reduce the losing reversal count on the same pressure episodes.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `36 of 49`, losing days `20 of 25`, avg `-1.85`, ex-best2 `-2.80`, cause: entry side wrong from the start: 19 of 36 losers never rose 1 %, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -112,586.25 | -91,786.50 | +20,799.75 | -2,501.92 | -1,294.54 | 10/27/8 | -146,894.25 | -127,517.76 | 78 (24/53/1, 67.9%) | 0 | 0/0 | 2026-11-02 (+21,814.43) / 2026-12-01 (-21,713.64) |
| Early 22d (≤20 Nov) | 22 | -50,298.00 | -39,061.75 | +11,236.25 | -2,286.27 | -2,522.03 | 6/14/2 | -84,606.00 | -65,229.51 | 42 (14/28/0, 66.7%) | 0 | 0/0 | 2026-11-02 (+21,814.43) / 2026-10-27 (-21,459.18) |
| Later 23d (≥23 Nov) | 23 | -62,288.25 | -52,724.75 | +9,563.50 | -2,708.18 | -983.53 | 4/13/6 | -76,167.60 | -66,155.17 | 36 (10/25/1, 69.4%) | 0 | 0/0 | 2026-12-22 (+9,137.26) / 2026-12-01 (-21,713.64) |
| 21–24 Dec | 4 | -8,418.67 | -6,555.25 | +1,863.42 | -2,104.67 | -2,503.85 | 1/3/0 | -15,780.93 | -14,323.24 | 7 (1/6/0, 85.7%) | 0 | 0/0 | 2026-12-22 (+9,137.26) / 2026-12-23 (-12,548.24) |
| Strict whole | 32 | -116,092.70 | -100,984.00 | +15,108.70 | -3,627.90 | -1,639.99 | 6/20/6 | -129,972.05 | -118,858.46 | 57 (16/40/1, 70.2%) | 0 | 0/0 | 2026-12-22 (+9,137.26) / 2026-12-01 (-21,713.64) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `2`; fill-basis counts: `{'source/source': 78}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-91,786.50` → after-fee `-112,586.25` (fees `+20,799.75`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-2,501.92` vs `conductor` `-7,370.28`, vs `futures_only` `-5,593.10`, vs `random_entry` `+1,365.15`
- Daily Pearson corr: vs `conductor` `0.084`, vs `futures_only` `-0.214`, vs `random_entry` `-0.030`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `THESIS (price beyond the zone the signal rested on)` | 27 | 0.0% | -94,125.34 | -3,486.12 | +6,996.09 |
| `TARGET` | 25 | 92.0% | +123,381.79 | +4,935.27 | +6,930.21 |
| `STOP` | 24 | 0.0% | -139,751.35 | -5,822.97 | +6,322.60 |
| `HOLD-LIMIT` | 2 | 50.0% | -2,091.35 | -1,045.68 | +550.85 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `COMPRESSION` | 26 | 36 | 11/25 | -42,844.72 | -51,176.80 | 1 | -42,507.80 |
| `EXHAUSTION` | 11 | 13 | 4/9 | -18,755.80 | -25,737.72 | 0 | -12,534.66 |
| `RANGE` | 12 | 13 | 4/9 | -28,005.65 | -39,169.98 | 0 | -25,170.95 |
| `DIRECTIONAL` | 8 | 8 | 2/6 | -21,490.08 | -34,227.00 | 0 | -28,371.44 |
| `UNCERTAIN` | 5 | 6 | 1/5 | -19,183.12 | -20,336.84 | 0 | -6,328.70 |
| `BREAKOUT` | 2 | 2 | 1/1 | +9,304.98 | -2,235.46 | 0 | +0.00 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 37t, 30%W, -51,904.83, `PE`: 41t, 32%W, -60,681.42
- **Month**: `2026-10`: 15t, 33%W, -25,075.43 (fees +4,025.18), `2026-11`: 37t, 35%W, -29,338.56 (fees +9,936.06), `2026-12`: 26t, 23%W, -58,172.26 (fees +6,838.51)
- **Entry IST**: `09:15-09:44`: 9t, 33%W, -22,050.89, `09:45-10:29`: 6t, 17%W, -15,416.21, `10:30-11:59`: 16t, 44%W, -13,955.02, `12:00-13:59`: 22t, 18%W, -62,935.80, `14:00-14:59`: 18t, 28%W, -10,818.19, `15:00+`: 7t, 57%W, +12,589.86
- **Hold sec**: `<30s`: 12t, 0%W, -40,705.56, `30-119s`: 31t, 32%W, -32,051.66, `120-599s`: 33t, 39%W, -37,737.68, `600-1799s`: 2t, 50%W, -2,091.35

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-15 `25900CE` 76.1s `TARGET` `+15,210.62`; 2026-11-02 `23200CE` 227.4s `TARGET` `+14,385.25`; 2026-11-06 `24900CE` 77.1s `TARGET` `+13,962.63`; 2026-11-09 `25050PE` 164.0s `TARGET` `+9,174.46`; 2026-12-22 `25300CE` 236.1s `TARGET` `+9,137.26`
**Losers**: 2026-12-01 `25900CE` 248.2s `STOP` `-14,014.51`; 2026-12-15 `25900CE` 154.1s `THESIS (price beyond the zone the signal rested on)` `-13,553.06`; 2026-11-17 `25250CE` 411.3s `STOP` `-12,500.65`; 2026-11-03 `23750PE` 89.1s `STOP` `-11,909.13`; 2026-11-09 `24850CE` 13.1s `STOP` `-9,847.84`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -120,974.39 | -116,786.68 | +4,187.71 | 0 | 0 | 0/0 | +4,177.21 | +4,187.71 | +0.00 | 0/0 | +875.82 |
| `failed_followthrough` | early | 22 | -60,476.13 | -56,288.42 | +4,187.71 | 0 | 0 | 0/0 | +4,177.21 | +4,187.71 | +0.00 | 0/0 | +875.82 |
| `failed_followthrough` | later | 23 | -60,498.26 | -60,498.26 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | strict | 32 | -114,913.55 | -111,601.66 | +3,311.89 | 0 | 0 | 0/0 | +3,303.59 | +3,311.89 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | all | 45 | -120,974.39 | -84,897.75 | +36,076.64 | -12 | -2 | 0/0 | +41,889.55 | +36,715.93 | -639.29 | 12/1 | +25,656.17 |
| `failed_thrust` | early | 22 | -60,476.13 | -44,376.19 | +16,099.94 | -6 | -1 | 0/0 | +19,303.45 | +16,497.77 | -397.83 | 6/1 | +5,679.47 |
| `failed_thrust` | later | 23 | -60,498.26 | -40,521.56 | +19,976.70 | -6 | -1 | 0/0 | +22,586.10 | +20,218.16 | -241.46 | 6/0 | +12,890.51 |
| `failed_thrust` | strict | 32 | -114,913.55 | -84,437.94 | +30,475.61 | -10 | -1 | 0/0 | +34,863.52 | +31,114.90 | -639.29 | 10/0 | +23,389.42 |
| `premium_refusal` | all | 45 | -120,974.39 | -118,540.44 | +2,433.95 | -1 | -1 | 0/0 | +2,912.86 | +2,433.95 | +0.00 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | -60,476.13 | -60,476.13 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -60,498.26 | -58,064.31 | +2,433.95 | -1 | -1 | 0/0 | +2,912.86 | +2,433.95 | +0.00 | 1/0 | +0.00 |
| `premium_refusal` | strict | 32 | -114,913.55 | -114,913.55 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -120,974.39 | -120,974.39 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -60,476.13 | -60,476.13 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -60,498.26 | -60,498.26 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -114,913.55 | -114,913.55 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -120,974.39 | -95,477.51 | +25,496.88 | -4 | -1 | 0/0 | +27,601.54 | +23,346.94 | +2,149.94 | 4/1 | +12,324.37 |
| `trend_conflict` | early | 22 | -60,476.13 | -53,690.68 | +6,785.45 | -2 | 0 | 0/0 | +7,671.04 | +6,547.47 | +237.98 | 2/0 | +2,235.46 |
| `trend_conflict` | later | 23 | -60,498.26 | -41,786.83 | +18,711.43 | -2 | -1 | 0/0 | +19,930.50 | +16,799.47 | +1,911.96 | 2/1 | +5,538.92 |
| `trend_conflict` | strict | 32 | -114,913.55 | -91,652.13 | +23,261.42 | -3 | -1 | 0/0 | +24,915.37 | +21,111.48 | +2,149.94 | 3/1 | +10,088.91 |
| `unconfirmed_recovery` | all | 45 | -120,974.39 | -123,807.63 | -2,833.24 | -3 | 0 | 0/0 | -587.30 | -3,208.99 | +375.75 | 3/2 | -6,858.72 |
| `unconfirmed_recovery` | early | 22 | -60,476.13 | -65,840.16 | -5,364.03 | -2 | 0 | 0/0 | -3,520.41 | -5,364.03 | +0.00 | 2/2 | -9,389.51 |
| `unconfirmed_recovery` | later | 23 | -60,498.26 | -57,967.47 | +2,530.79 | -1 | 0 | 0/0 | +2,933.11 | +2,155.04 | +375.75 | 1/0 | +0.00 |
| `unconfirmed_recovery` | strict | 32 | -114,913.55 | -113,154.65 | +1,758.90 | -3 | 0 | 0/0 | +3,549.64 | +1,383.15 | +375.75 | 3/1 | -2,266.58 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `28` across `16` active days
- Trades with positive `peak_pts > 0` that ended negative: **`18`** (of which `≥+5%`: **`3`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`2`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | -2,245.75 | +1,114.75 | pnl_rs(gross) |
| 2026-12-17 | 1 | -2,288.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 2 | -12,587.25 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | -2,574.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 1 | +23,156.25 | +23,156.25 | pnl_rs(gross) |
| 2026-12-23 | 5 | -9,857.25 | +4,124.25 | pnl_rs(gross) |
| 2026-12-24 | 1 | -1,465.75 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 2 | -12,606.75 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `-12,606.75`, closed peak `+0.00`, metric `pnl_rs(gross)`)
- 09:37:36→09:38:22 `NIFTY|OPT|2026-12-29|25200|CE` 129.50→119.55 | peak `+2.30 pts (+1.8%)` worst `-10.549999999999997` | `THESIS (price beyond the zone the signal rested on)` | **-7,114.25**
- 11:36:01→11:38:20 `NIFTY|OPT|2026-12-29|25300|CE` 138.85→130.40 | peak `+2.60 pts (+1.9%)` worst `-8.799999999999983` | `THESIS (price beyond the zone the signal rested on)` | **-5,492.50**
