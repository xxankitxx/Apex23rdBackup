# Agent 062 Evidence Dossier — `fade3x`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Expiry multi-fade
- **Code pointer**: `apex/engine/council/fade3x.py Strategy._f3_edge`
- **Exact mechanic (Doc 209/choices)**: The expiry variant combines two horizon fades and an opening range fade.
- **Prior candidate hypothesis (treat as unverified)**: For coincident triggers keep a single episode ID and choose the strike with the lower fee-adjusted cost to the relevant reclaim level. | Risk: A short reversal can be overshadowed by the longer thesis. | Check: Reject if overlapping fades are too scarce to test or chosen fills underperform the original ordering.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `7 of 11`, losing days `3 of 6`, avg `-0.76`, ex-best2 `-9.57`, cause: three winners in eleven, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -8,232.86 | -5,554.25 | +2,678.61 | -182.95 | +0.00 | 3/6/36 | -56,286.73 | -38,333.54 | 10 (3/7/0, 70.0%) | 0 | 0/0 | 2026-11-23 (+26,616.38) / 2026-11-17 (-16,489.77) |
| Early 22d (≤20 Nov) | 22 | -11,119.11 | -10,062.00 | +1,057.11 | -505.41 | +0.00 | 1/3/18 | -32,556.60 | -16,489.77 | 4 (1/3/0, 75.0%) | 0 | 0/0 | 2026-11-09 (+21,437.49) / 2026-11-17 (-16,489.77) |
| Later 23d (≥23 Nov) | 23 | +2,886.25 | +4,507.75 | +1,621.50 | +125.49 | +0.00 | 2/3/18 | -38,333.54 | -38,333.54 | 6 (2/4/0, 66.7%) | 0 | 0/0 | 2026-11-23 (+26,616.38) / 2026-12-08 (-15,452.81) |
| 21–24 Dec | 4 | -9,325.54 | -9,061.00 | +264.54 | -2,331.39 | +0.00 | 0/1/3 | -9,325.54 | -9,325.54 | 1 (0/1/0, 100.0%) | 0 | 0/0 | 2026-12-21 (+0.00) / 2026-12-22 (-9,325.54) |
| Strict whole | 32 | -18,343.49 | -16,214.25 | +2,129.24 | -573.23 | +0.00 | 2/5/25 | -59,563.28 | -38,333.54 | 8 (2/6/0, 75.0%) | 0 | 0/0 | 2026-11-23 (+26,616.38) / 2026-11-17 (-16,489.77) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'source/source': 10}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-5,554.25` → after-fee `-8,232.86` (fees `+2,678.61`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-182.95` vs `conductor` `-5,051.31`, vs `futures_only` `-3,274.13`, vs `random_entry` `+3,684.12`
- Daily Pearson corr: vs `conductor` `-0.002`, vs `futures_only` `-0.276`, vs `random_entry` `-0.098`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 9 | 33.3% | +8,256.91 | +917.43 | +2,432.34 |
| `COUNCIL SL` | 1 | 0.0% | -16,489.77 | -16,489.77 | +246.27 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 4 | 4 | 2/2 | +4,335.39 | -17,750.08 | 1 | -17,750.08 |
| `COMPRESSION` | 2 | 2 | 0/2 | -21,366.53 | -12,349.15 | 0 | -9,017.38 |
| `EXHAUSTION` | 2 | 2 | 1/1 | +23,399.86 | -13,662.47 | 1 | +23,399.86 |
| `UNCERTAIN` | 1 | 1 | 0/1 | -13,526.02 | +0.00 | 0 | -13,526.02 |
| `WARMING` | 1 | 1 | 0/1 | -5,022.89 | +0.00 | 0 | -5,022.89 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 5t, 40%W, +25,173.14, `PE`: 5t, 20%W, -33,406.00
- **Month**: `2026-10`: 1t, 0%W, -11,326.86 (fees +244.36), `2026-11`: 5t, 40%W, +26,824.13 (fees +1,369.62), `2026-12`: 4t, 25%W, -23,730.13 (fees +1,064.63)
- **Entry IST**: `09:15-09:44`: 8t, 38%W, +12,996.88, `09:45-10:29`: 2t, 0%W, -21,229.74
- **Hold sec**: `30-119s`: 1t, 0%W, -13,264.73, `120-599s`: 6t, 50%W, +41,714.42, `600-1799s`: 3t, 0%W, -36,682.55

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-23 `25450CE` 194.0s `COUNCIL FWD_TRAIL` `+39,881.11`; 2026-11-09 `24800CE` 368.0s `COUNCIL FWD_TRAIL` `+21,437.49`; 2026-12-01 `26150PE` 382.0s `COUNCIL FWD_TRAIL` `+14,603.41`; 2026-11-03 `23700PE` 1678.0s `COUNCIL FWD_TRAIL` `-4,739.97`; 2026-12-22 `25400CE` 316.0s `COUNCIL FWD_TRAIL` `-9,325.54`
**Losers**: 2026-11-17 `25400PE` 1156.0s `COUNCIL SL` `-16,489.77`; 2026-12-08 `26000PE` 720.0s `COUNCIL FWD_TRAIL` `-15,452.81`; 2026-12-15 `25900CE` 396.0s `COUNCIL FWD_TRAIL` `-13,555.19`; 2026-11-23 `25500CE` 77.0s `COUNCIL FWD_TRAIL` `-13,264.73`; 2026-10-27 `22850PE` 173.0s `COUNCIL FWD_TRAIL` `-11,326.86`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -12,180.19 | -12,180.19 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | early | 22 | -12,117.42 | -12,117.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | later | 23 | -62.77 | -62.77 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | strict | 32 | -21,916.51 | -21,916.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | all | 45 | -12,180.19 | -3,162.81 | +9,017.38 | -1 | -1 | 0/0 | +9,490.54 | +9,017.38 | +0.00 | 1/0 | +0.00 |
| `failed_thrust` | early | 22 | -12,117.42 | -12,117.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 23 | -62.77 | +8,954.61 | +9,017.38 | -1 | -1 | 0/0 | +9,490.54 | +9,017.38 | +0.00 | 1/0 | +0.00 |
| `failed_thrust` | strict | 32 | -21,916.51 | -12,899.13 | +9,017.38 | -1 | -1 | 0/0 | +9,490.54 | +9,017.38 | +0.00 | 1/0 | +0.00 |
| `premium_refusal` | all | 45 | -12,180.19 | -12,180.19 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | -12,117.42 | -12,117.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -62.77 | -62.77 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -21,916.51 | -21,916.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -12,180.19 | -12,180.19 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -12,117.42 | -12,117.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -62.77 | -62.77 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -21,916.51 | -21,916.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -12,180.19 | -11,217.01 | +963.18 | -2 | -1 | 1/0 | +2,801.76 | -4,335.39 | +5,298.57 | 2/2 | -19,183.33 |
| `trend_conflict` | early | 22 | -12,117.42 | -17,372.04 | -5,254.62 | -1 | -1 | 1/0 | -4,296.20 | -5,254.62 | +0.00 | 1/1 | -22,085.47 |
| `trend_conflict` | later | 23 | -62.77 | +6,155.03 | +6,217.80 | -1 | 0 | 0/0 | +7,097.96 | +919.23 | +5,298.57 | 1/1 | -13,928.71 |
| `trend_conflict` | strict | 32 | -21,916.51 | +1,132.14 | +23,048.65 | -2 | -1 | 0/0 | +24,373.97 | +17,750.08 | +5,298.57 | 2/1 | +2,902.14 |
| `unconfirmed_recovery` | all | 45 | -12,180.19 | +33,343.52 | +45,523.71 | -6 | -5 | 1/0 | +49,135.36 | +40,225.14 | +5,298.57 | 6/2 | +25,377.20 |
| `unconfirmed_recovery` | early | 22 | -12,117.42 | +0.00 | +12,117.42 | -3 | -3 | 1/0 | +13,966.93 | +12,117.42 | +0.00 | 3/1 | -4,713.43 |
| `unconfirmed_recovery` | later | 23 | -62.77 | +33,343.52 | +33,406.29 | -3 | -2 | 0/0 | +35,168.43 | +28,107.72 | +5,298.57 | 3/1 | +13,259.78 |
| `unconfirmed_recovery` | strict | 32 | -21,916.51 | +33,343.52 | +55,260.03 | -5 | -4 | 0/0 | +57,926.94 | +49,961.46 | +5,298.57 | 5/1 | +35,113.52 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `8` across `4` active days
- Trades with positive `peak_pts > 0` that ended negative: **`5`** (of which `≥+5%`: **`4`**, `≥+10%`: **`1`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 2 | -5,421.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 0 | +0.00 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (0 closes, day close `+0.00`, closed peak `+0.00`, metric `pnl_rs(gross)`)
