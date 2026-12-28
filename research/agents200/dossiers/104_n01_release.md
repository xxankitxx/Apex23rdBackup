# Agent 104 Evidence Dossier — `n01_release`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Absorption release
- **Code pointer**: `apex/engine/gen2.py Gen2._n01 and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: The release branch follows pressure when the absorbing side gives way. Signal key n01_rel.
- **Prior candidate hypothesis (treat as unverified)**: Distinguish a broken price level with continued signed volume from a quote withdrawal that refills immediately. | Risk: The first genuine breakout may have sparse updates. | Check: Reject if release events with continued volume show no superior net forward mark after the spread.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `15 of 23`, losing days `9 of 16`, avg `-0.36`, ex-best2 `-1.34`, cause: chance; about zero before costs, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -23,545.74 | -15,401.75 | +8,143.99 | -523.24 | +0.00 | 9/14/22 | -33,501.51 | -32,188.18 | 30 (11/19/0, 63.3%) | 0 | 0/0 | 2026-10-22 (+6,052.30) / 2026-12-15 (-8,166.73) |
| Early 22d (≤20 Nov) | 22 | -4,534.96 | -458.25 | +4,076.71 | -206.13 | +0.00 | 4/5/13 | -13,331.36 | -11,024.91 | 15 (5/10/0, 66.7%) | 0 | 0/0 | 2026-10-22 (+6,052.30) / 2026-10-27 (-5,915.10) |
| Later 23d (≥23 Nov) | 23 | -19,010.78 | -14,943.50 | +4,067.28 | -826.56 | +0.00 | 5/9/9 | -26,605.55 | -24,773.56 | 15 (6/9/0, 60.0%) | 0 | 0/0 | 2026-12-21 (+3,903.47) / 2026-12-15 (-8,166.73) |
| 21–24 Dec | 4 | +2,152.49 | +2,983.50 | +831.01 | +538.12 | +0.00 | 1/1/2 | -1,750.98 | -1,750.98 | 3 (2/1/0, 33.3%) | 0 | 0/0 | 2026-12-21 (+3,903.47) / 2026-12-24 (-1,750.98) |
| Strict whole | 32 | -18,880.30 | -13,705.25 | +5,175.05 | -590.01 | +0.00 | 5/10/17 | -28,836.07 | -28,836.07 | 19 (6/13/0, 68.4%) | 0 | 0/0 | 2026-10-22 (+6,052.30) / 2026-12-15 (-8,166.73) |
- Defective 19 Oct (excluded above): `-1,981.72`, closes `1`
- Stale exits: `0`, gap trades: `2`; fill-basis counts: `{'source/source': 30}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-15,401.75` → after-fee `-23,545.74` (fees `+8,143.99`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-523.24` vs `conductor` `-5,391.60`, vs `futures_only` `-3,614.42`, vs `random_entry` `+3,343.83`
- Daily Pearson corr: vs `conductor` `-0.148`, vs `futures_only` `-0.497`, vs `random_entry` `-0.057`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `THESIS (price beyond the zone the signal rested on)` | 18 | 5.6% | -45,301.57 | -2,516.75 | +4,861.82 |
| `TARGET` | 9 | 100.0% | +30,004.52 | +3,333.84 | +2,479.23 |
| `STOP` | 2 | 0.0% | -11,511.99 | -5,756.00 | +530.24 |
| `HOLD-LIMIT` | 1 | 100.0% | +3,263.30 | +3,263.30 | +272.70 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 10 | 10 | 1/9 | -26,859.66 | -29,340.39 | 0 | -17,664.26 |
| `RANGE` | 8 | 8 | 0/8 | -19,054.69 | -18,308.96 | 0 | -15,494.30 |
| `COMPRESSION` | 5 | 5 | 4/1 | +8,167.45 | +4,022.08 | 0 | +1,392.26 |
| `EXHAUSTION` | 3 | 3 | 2/1 | +5,007.92 | +1,103.16 | 0 | +5,007.92 |
| `UNCERTAIN` | 3 | 3 | 2/1 | +3,051.49 | -828.63 | 0 | +3,880.12 |
| `BREAKOUT` | 1 | 1 | 0/1 | -8,990.20 | +0.00 | 0 | -8,990.20 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 19t, 47%W, -7,523.03, `PE`: 11t, 18%W, -16,022.71
- **Month**: `2026-10`: 10t, 40%W, +160.49 (fees +2,758.01), `2026-11`: 8t, 38%W, -1,085.16 (fees +2,125.16), `2026-12`: 12t, 33%W, -22,621.07 (fees +3,260.82)
- **Entry IST**: `09:15-09:44`: 5t, 40%W, +1,183.95, `09:45-10:29`: 4t, 25%W, -6,525.65, `10:30-11:59`: 7t, 43%W, -6,473.80, `12:00-13:59`: 7t, 29%W, -8,303.84, `14:00-14:59`: 7t, 43%W, -3,426.40
- **Hold sec**: `<30s`: 9t, 22%W, -15,503.16, `30-119s`: 12t, 42%W, -13,738.51, `120-599s`: 8t, 38%W, +2,432.63, `600-1799s`: 1t, 100%W, +3,263.30

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-22 `22600CE` 113.2s `TARGET` `+6,602.18`; 2026-10-30 `23000CE` 335.2s `TARGET` `+5,274.87`; 2026-12-21 `25500CE` 20.0s `TARGET` `+3,903.47`; 2026-10-29 `22800CE` 414.7s `TARGET` `+3,841.73`; 2026-11-27 `25700CE` 319.0s `TARGET` `+3,691.30`
**Losers**: 2026-12-15 `25850CE` 15.1s `THESIS (price beyond the zone the signal rested on)` `-8,166.73`; 2026-10-27 `22700CE` 76.4s `STOP` `-5,915.10`; 2026-12-14 `25900PE` 149.1s `STOP` `-5,596.89`; 2026-12-24 `25350CE` 59.1s `THESIS (price beyond the zone the signal rested on)` `-4,624.53`; 2026-12-08 `26100CE` 47.1s `THESIS (price beyond the zone the signal rested on)` `-4,573.07`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -38,677.69 | -38,677.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | early | 22 | -12,406.85 | -12,406.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | later | 23 | -26,270.84 | -26,270.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | strict | 32 | -31,868.46 | -31,868.46 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | all | 45 | -38,677.69 | -33,854.43 | +4,823.26 | -2 | -2 | 0/0 | +5,755.43 | +4,823.26 | +0.00 | 2/0 | +2,070.15 |
| `failed_thrust` | early | 22 | -12,406.85 | -12,406.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 23 | -26,270.84 | -21,447.58 | +4,823.26 | -2 | -2 | 0/0 | +5,755.43 | +4,823.26 | +0.00 | 2/0 | +2,070.15 |
| `failed_thrust` | strict | 32 | -31,868.46 | -27,045.20 | +4,823.26 | -2 | -2 | 0/0 | +5,755.43 | +4,823.26 | +0.00 | 2/0 | +2,070.15 |
| `premium_refusal` | all | 45 | -38,677.69 | -38,677.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | -12,406.85 | -12,406.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -26,270.84 | -26,270.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -31,868.46 | -31,868.46 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -38,677.69 | -38,677.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -12,406.85 | -12,406.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -26,270.84 | -26,270.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -31,868.46 | -31,868.46 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -38,677.69 | -38,677.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | -12,406.85 | -12,406.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 23 | -26,270.84 | -26,270.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | -31,868.46 | -31,868.46 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 45 | -38,677.69 | -38,677.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | early | 22 | -12,406.85 | -12,406.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 23 | -26,270.84 | -26,270.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 32 | -31,868.46 | -31,868.46 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `17` across `12` active days
- Trades with positive `peak_pts > 0` that ended negative: **`8`** (of which `≥+5%`: **`2`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`1`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 2 | -4,550.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 1 | +3,012.75 | +3,012.75 | pnl_rs(gross) |
| 2026-12-21 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 2 | -1,592.50 | +2,762.50 | pnl_rs(gross) |
| 2026-12-28 | 0 | +0.00 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (0 closes, day close `+0.00`, closed peak `+0.00`, metric `pnl_rs(gross)`)
