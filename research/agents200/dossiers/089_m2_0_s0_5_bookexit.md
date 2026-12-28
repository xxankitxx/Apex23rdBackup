# Agent 089 Evidence Dossier — `m2.0_s0.5_bookexit`

- **Cluster**: `05_sync_impulse_m_gap`
- **Family**: Impulse with depth exit
- **Code pointer**: `apex/engine/paper.py evaluate_entry and check_exit`
- **Exact mechanic (Doc 209/choices)**: The 2.0 impulse and 0.5 synchrony variant requests the additional book exit.
- **Prior candidate hypothesis (treat as unverified)**: Compare the exit imbalance at the top level with the cumulative depth needed to sell all lots. Require deterioration through the executable levels before a discretionary sale. | Risk: The top level can move first. | Check: Reject if bid recovery after those deferred exits fails to pay for deeper actual losses.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `13 of 23`, losing days `9 of 16`, avg `+0.48`, ex-best2 `-1.03`, cause: sells after about 25 seconds: cut +41.7 % to +0.5 % on 8 Dec, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +9,724.45 | +22,522.50 | +12,798.05 | +216.10 | +0.00 | 10/16/19 | -34,963.09 | -28,777.50 | 46 (17/28/1, 60.9%) | 0 | 0/0 | 2026-10-27 (+26,118.48) / 2026-12-01 (-11,988.19) |
| Early 22d (≤20 Nov) | 22 | +7,047.46 | +14,257.75 | +7,210.29 | +320.34 | +0.00 | 6/8/8 | -36,123.81 | -14,513.29 | 26 (11/14/1, 53.8%) | 0 | 0/0 | 2026-10-27 (+26,118.48) / 2026-10-23 (-8,052.73) |
| Later 23d (≥23 Nov) | 23 | +2,676.99 | +8,264.75 | +5,587.76 | +116.39 | +0.00 | 4/8/11 | -20,848.42 | -18,443.50 | 20 (6/14/0, 70.0%) | 0 | 0/0 | 2026-12-08 (+18,569.06) / 2026-12-01 (-11,988.19) |
| 21–24 Dec | 4 | +3,421.79 | +3,981.25 | +559.46 | +855.45 | +0.00 | 1/1/2 | -1,534.56 | -1,534.56 | 2 (1/1/0, 50.0%) | 0 | 0/0 | 2026-12-22 (+4,956.35) / 2026-12-21 (-1,534.56) |
| Strict whole | 32 | -24,841.20 | -16,584.75 | +8,256.45 | -776.29 | +0.00 | 5/13/14 | -48,366.61 | -44,713.59 | 30 (7/22/1, 73.3%) | 0 | 0/0 | 2026-12-08 (+18,569.06) / 2026-12-01 (-11,988.19) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `1`; fill-basis counts: `{'source/source': 46}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+22,522.50` → after-fee `+9,724.45` (fees `+12,798.05`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+216.10` vs `conductor` `-4,652.26`, vs `futures_only` `-2,875.08`, vs `random_entry` `+4,083.17`
- Daily Pearson corr: vs `conductor` `0.125`, vs `futures_only` `0.701`, vs `random_entry` `-0.087`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `m2.0_s0.5_tvfast` (97.9%, 46/46 vs 47), `m2.5_s0.5` (97.8%, 45/46 vs 45), `m2.0_s0.5` (97.8%, 45/46 vs 45), `m1.5_s0.5` (97.8%, 45/46 vs 45), `m2.0_s0.5_ivinterp` (95.7%, 45/46 vs 46), `m2.0_s0.5_d20` (91.3%, 42/46 vs 42)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `BOOK (sellers refilled on the held contract)` | 34 | 26.5% | -34,273.02 | -1,008.03 | +9,251.27 |
| `TRAIL` | 10 | 80.0% | +53,769.31 | +5,376.93 | +3,024.44 |
| `STOP` | 2 | 0.0% | -9,771.84 | -4,885.92 | +522.34 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 22 | 34 | 12/22 | +18,012.57 | -870.11 | 1 | -1,984.00 |
| `BREAKOUT` | 11 | 12 | 5/7 | -2,855.71 | -14,993.17 | 0 | -25,936.87 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 24t, 50%W, +34,186.23, `PE`: 22t, 23%W, -24,461.78
- **Month**: `2026-10`: 12t, 58%W, +13,021.35 (fees +3,449.65), `2026-11`: 20t, 20%W, -12,031.83 (fees +5,372.58), `2026-12`: 14t, 43%W, +8,734.93 (fees +3,975.82)
- **Entry IST**: `09:45-10:29`: 12t, 58%W, +30,381.49, `10:30-11:59`: 6t, 33%W, -2,687.87, `12:00-13:59`: 18t, 17%W, -26,377.83, `14:00-14:59`: 8t, 62%W, +15,644.45, `15:00+`: 2t, 0%W, -7,235.79
- **Hold sec**: `<30s`: 31t, 26%W, -36,900.28, `30-119s`: 12t, 50%W, +10,898.54, `120-599s`: 3t, 100%W, +35,726.19

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `25950CE` 144.6s `TRAIL` `+24,242.03`; 2026-11-09 `24950CE` 23.1s `BOOK (sellers refilled on the held contract)` `+16,342.81`; 2026-10-27 `22850PE` 33.8s `TRAIL` `+11,262.72`; 2026-10-27 `22750CE` 172.2s `TRAIL` `+10,717.29`; 2026-11-09 `24950CE` 83.0s `TRAIL` `+9,896.11`
**Losers**: 2026-11-09 `24850CE` 32.1s `BOOK (sellers refilled on the held contract)` `-9,186.13`; 2026-11-03 `23700PE` 27.5s `BOOK (sellers refilled on the held contract)` `-7,647.07`; 2026-12-01 `25950CE` 27.8s `BOOK (sellers refilled on the held contract)` `-7,031.59`; 2026-10-23 `22550CE` 23.1s `STOP` `-6,963.35`; 2026-11-17 `25450PE` 20.8s `BOOK (sellers refilled on the held contract)` `-6,396.29`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +15,156.86 | +15,156.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | early | 22 | +15,265.54 | +15,265.54 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | later | 23 | -108.68 | -108.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | strict | 32 | -27,920.87 | -27,920.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | all | 45 | +15,156.86 | +15,156.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | early | 22 | +15,265.54 | +15,265.54 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 23 | -108.68 | -108.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | strict | 32 | -27,920.87 | -27,920.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | all | 45 | +15,156.86 | +15,156.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | +15,265.54 | +15,265.54 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -108.68 | -108.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -27,920.87 | -27,920.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +15,156.86 | +15,156.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +15,265.54 | +15,265.54 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -108.68 | -108.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -27,920.87 | -27,920.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +15,156.86 | +15,156.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | +15,265.54 | +15,265.54 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 23 | -108.68 | -108.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | -27,920.87 | -27,920.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 45 | +15,156.86 | +15,156.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | early | 22 | +15,265.54 | +15,265.54 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 23 | -108.68 | -108.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 32 | -27,920.87 | -27,920.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `15` across `11` active days
- Trades with positive `peak_pts > 0` that ended negative: **`4`** (of which `≥+5%`: **`2`**, `≥+10%`: **`1`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 1 | -438.75 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 1 | -858.00 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | -1,007.50 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 1 | +5,248.75 | +5,248.75 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 1 | +1,358.50 | +1,358.50 | pnl_rs(gross) |
| 2026-12-28 | 1 | +23,595.00 | +23,595.00 | pnl_rs(gross) |

### 2026-12-28 Trades (1 closes, day close `+23,595.00`, closed peak `+23,595.00`, metric `pnl_rs(gross)`)
- 10:17:26→10:22:02 `NIFTY|OPT|2026-12-29|25200|CE` 139.65→172.65 | peak `+56.10 pts (+40.2%)` worst `-1.3499999999999943` | `TRAIL` | **+23,595.00**
