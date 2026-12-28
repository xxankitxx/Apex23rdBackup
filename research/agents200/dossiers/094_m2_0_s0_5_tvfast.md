# Agent 094 Evidence Dossier — `m2.0_s0.5_tvfast`

- **Cluster**: `05_sync_impulse_m_gap`
- **Family**: Fast thesis reversal
- **Code pointer**: `apex/engine/paper.py check_exit and _sync`
- **Exact mechanic (Doc 209/choices)**: The thesis test uses volume-free synchrony, an exit threshold of 0.30 and a one-second hold.
- **Prior candidate hypothesis (treat as unverified)**: Require a second independently updated constituent basket before interpreting the same one-second reversal as sustained. | Risk: Extra confirmation can deepen a fast loss. | Check: Reject if preserved winners fail to offset larger losses on delayed sales.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `15 of 23`, losing days `11 of 16`, avg `+0.42`, ex-best2 `-2.63`, cause: 18 of 23 sold by its quick exit after about 1 minute, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +42,061.01 | +55,263.00 | +13,201.99 | +934.69 | +0.00 | 7/19/19 | -46,108.71 | -38,457.86 | 47 (14/33/0, 70.2%) | 0 | 0/0 | 2026-12-08 (+62,486.53) / 2026-10-23 (-9,026.56) |
| Early 22d (≤20 Nov) | 22 | +10,857.54 | +18,242.25 | +7,384.71 | +493.52 | +0.00 | 4/10/8 | -30,282.51 | -17,118.72 | 27 (9/18/0, 66.7%) | 0 | 0/0 | 2026-10-27 (+25,683.19) / 2026-10-23 (-9,026.56) |
| Later 23d (≥23 Nov) | 23 | +31,203.47 | +37,020.75 | +5,817.28 | +1,356.67 | +0.00 | 3/9/11 | -34,478.43 | -24,007.53 | 20 (5/15/0, 75.0%) | 0 | 0/0 | 2026-12-08 (+62,486.53) / 2026-11-25 (-8,984.90) |
| 21–24 Dec | 4 | -2,540.23 | -1,992.25 | +547.98 | -635.06 | -605.09 | 0/2/2 | -2,540.23 | -2,540.23 | 2 (0/2/0, 100.0%) | 0 | 0/0 | 2026-12-23 (+0.00) / 2026-12-22 (-1,330.05) |
| Strict whole | 32 | +5,128.76 | +13,617.50 | +8,488.74 | +160.27 | +0.00 | 3/15/14 | -60,553.14 | -53,239.16 | 30 (7/23/0, 76.7%) | 0 | 0/0 | 2026-12-08 (+62,486.53) / 2026-11-25 (-8,984.90) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `1`; fill-basis counts: `{'source/source': 47}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+55,263.00` → after-fee `+42,061.01` (fees `+13,201.99`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+934.69` vs `conductor` `-3,933.67`, vs `futures_only` `-2,156.49`, vs `random_entry` `+4,801.76`
- Daily Pearson corr: vs `conductor` `0.037`, vs `futures_only` `0.782`, vs `random_entry` `-0.292`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `m2.0_s0.5_bookexit` (97.9%, 46/47 vs 46), `m2.5_s0.5` (95.7%, 45/47 vs 45), `m2.0_s0.5` (95.7%, 45/47 vs 45), `m1.5_s0.5` (95.7%, 45/47 vs 45), `m2.0_s0.5_ivinterp` (93.8%, 45/47 vs 46), `m2.0_s0.5_d20` (89.4%, 42/47 vs 42)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `THESIS-VOID (synchrony flipped)` | 39 | 30.8% | +55,917.93 | +1,433.79 | +10,882.57 |
| `STOP` | 4 | 0.0% | -15,456.99 | -3,864.25 | +1,007.49 |
| `TRAIL` | 4 | 50.0% | +1,600.07 | +400.02 | +1,311.93 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 22 | 34 | 14/20 | +48,555.78 | -12,750.86 | 2 | +29,100.08 |
| `BREAKOUT` | 11 | 13 | 2/11 | -20,010.85 | -31,389.27 | 0 | -32,607.88 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 25t, 40%W, +80,041.71, `PE`: 22t, 18%W, -37,980.70
- **Month**: `2026-10`: 13t, 38%W, +20,626.64 (fees +3,631.36), `2026-11`: 20t, 20%W, -26,229.79 (fees +5,345.29), `2026-12`: 14t, 36%W, +47,664.16 (fees +4,225.34)
- **Entry IST**: `09:45-10:29`: 12t, 50%W, +73,579.70, `10:30-11:59`: 6t, 17%W, -6,599.85, `12:00-13:59`: 19t, 16%W, -47,696.09, `14:00-14:59`: 8t, 50%W, +28,062.85, `15:00+`: 2t, 0%W, -5,285.60
- **Hold sec**: `<30s`: 19t, 5%W, -56,564.01, `30-119s`: 23t, 48%W, +58,459.32, `120-599s`: 5t, 40%W, +40,165.70

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26000CE` 346.7s `THESIS-VOID (synchrony flipped)` `+47,313.14`; 2026-12-08 `25950CE` 75.6s `THESIS-VOID (synchrony flipped)` `+23,950.09`; 2026-11-09 `24950CE` 40.0s `THESIS-VOID (synchrony flipped)` `+13,060.13`; 2026-10-27 `22700CE` 49.3s `THESIS-VOID (synchrony flipped)` `+12,592.23`; 2026-10-26 `22650CE` 80.3s `THESIS-VOID (synchrony flipped)` `+10,678.43`
**Losers**: 2026-12-08 `26000CE` 16.8s `TRAIL` `-8,776.70`; 2026-11-09 `24850CE` 19.2s `THESIS-VOID (synchrony flipped)` `-7,856.19`; 2026-11-23 `25600PE` 110.0s `THESIS-VOID (synchrony flipped)` `-6,354.52`; 2026-12-01 `25950CE` 18.2s `THESIS-VOID (synchrony flipped)` `-6,314.07`; 2026-11-03 `23700PE` 13.4s `THESIS-VOID (synchrony flipped)` `-6,245.77`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +28,544.93 | +29,041.22 | +496.29 | 0 | 0 | 0/0 | +495.05 | +496.29 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | early | 22 | +3,122.23 | +3,122.23 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | later | 23 | +25,422.70 | +25,918.99 | +496.29 | 0 | 0 | 0/0 | +495.05 | +496.29 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | strict | 32 | -3,507.80 | -3,011.51 | +496.29 | 0 | 0 | 0/0 | +495.05 | +496.29 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | all | 45 | +28,544.93 | +28,544.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | early | 22 | +3,122.23 | +3,122.23 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 23 | +25,422.70 | +25,422.70 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | strict | 32 | -3,507.80 | -3,507.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | all | 45 | +28,544.93 | +28,544.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | +3,122.23 | +3,122.23 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | +25,422.70 | +25,422.70 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -3,507.80 | -3,507.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +28,544.93 | +28,544.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +3,122.23 | +3,122.23 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +25,422.70 | +25,422.70 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -3,507.80 | -3,507.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +28,544.93 | +28,544.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | +3,122.23 | +3,122.23 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 23 | +25,422.70 | +25,422.70 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | -3,507.80 | -3,507.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 45 | +28,544.93 | +28,544.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | early | 22 | +3,122.23 | +3,122.23 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 23 | +25,422.70 | +25,422.70 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 32 | -3,507.80 | -3,507.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `15` across `11` active days
- Trades with positive `peak_pts > 0` that ended negative: **`8`** (of which `≥+5%`: **`3`**, `≥+10%`: **`3`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 1 | -5,060.25 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 1 | -1,053.00 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | -1,202.50 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 1 | -1,049.75 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 1 | +5,684.25 | +5,684.25 | pnl_rs(gross) |
| 2026-12-28 | 1 | +33,319.00 | +33,319.00 | pnl_rs(gross) |

### 2026-12-28 Trades (1 closes, day close `+33,319.00`, closed peak `+33,319.00`, metric `pnl_rs(gross)`)
- 10:17:26→10:21:08 `NIFTY|OPT|2026-12-29|25200|CE` 139.65→186.25 | peak `+51.95 pts (+37.2%)` worst `-1.3499999999999943` | `THESIS-VOID (synchrony flipped)` | **+33,319.00**
