# Agent 091 Evidence Dossier — `m2.0_s0.5_ivinterp`

- **Cluster**: `05_sync_impulse_m_gap`
- **Family**: Interpolated volatility
- **Code pointer**: `apex/engine/paper.py evaluate_entry`
- **Exact mechanic (Doc 209/choices)**: The impulse book tests the interpolated ATM implied volatility rise since onset.
- **Prior candidate hypothesis (treat as unverified)**: Freeze the onset strike pair and compare fixed-strike variance change with moving ATM change before treating an IV jump as late. | Risk: A fixed strike can become unrepresentative. | Check: Reject if ATM changes explain no excess false refusals or if rescued entries lose net.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `14 of 23`, losing days `9 of 16`, avg `+1.31`, ex-best2 `-1.69`, cause: normal-day trades lose 0.89 % each; all profit is 8 Dec (+34 of +30 points), prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +99,044.81 | +112,524.75 | +13,479.94 | +2,201.00 | +0.00 | 11/15/19 | -8,040.97 | -41,288.78 | 46 (23/23/0, 50.0%) | 0 | 0/0 | 2026-12-08 (+66,473.11) / 2026-10-21 (-11,644.53) |
| Early 22d (≤20 Nov) | 22 | +35,964.27 | +43,550.00 | +7,585.73 | +1,634.74 | +0.00 | 5/9/8 | -43,127.47 | -25,769.20 | 26 (13/13/0, 50.0%) | 0 | 0/0 | 2026-10-27 (+40,612.67) / 2026-10-21 (-11,644.53) |
| Later 23d (≥23 Nov) | 23 | +63,080.54 | +68,974.75 | +5,894.21 | +2,742.63 | +0.00 | 6/6/11 | -15,867.95 | -22,654.51 | 20 (10/10/0, 50.0%) | 0 | 0/0 | 2026-12-08 (+66,473.11) / 2026-11-25 (-10,295.38) |
| 21–24 Dec | 4 | +10,940.82 | +11,514.75 | +573.93 | +2,735.20 | +0.00 | 1/1/2 | -1,534.56 | -1,534.56 | 2 (1/1/0, 50.0%) | 0 | 0/0 | 2026-12-22 (+12,475.38) / 2026-12-21 (-1,534.56) |
| Strict whole | 32 | +9,392.73 | +17,901.00 | +8,508.27 | +293.52 | +0.00 | 6/12/14 | -69,555.76 | -63,508.85 | 30 (12/18/0, 60.0%) | 0 | 0/0 | 2026-12-08 (+66,473.11) / 2026-10-21 (-11,644.53) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `2`; fill-basis counts: `{'source/source': 46}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+112,524.75` → after-fee `+99,044.81` (fees `+13,479.94`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+2,201.00` vs `conductor` `-2,667.36`, vs `futures_only` `-890.18`, vs `random_entry` `+6,068.06`
- Daily Pearson corr: vs `conductor` `0.064`, vs `futures_only` `0.756`, vs `random_entry` `-0.164`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `m2.5_s0.5` (97.8%, 45/46 vs 45), `m2.0_s0.5` (97.8%, 45/46 vs 45), `m1.5_s0.5` (97.8%, 45/46 vs 45), `m2.0_s0.5_bookexit` (95.7%, 45/46 vs 46), `m2.0_s0.5_tvfast` (93.8%, 45/46 vs 47), `m2.0_s0.5_d20` (91.3%, 42/46 vs 42)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 28 | 82.1% | +209,335.61 | +7,476.27 | +8,635.39 |
| `STOP` | 18 | 0.0% | -110,290.80 | -6,127.27 | +4,844.55 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 22 | 33 | 18/15 | +112,311.46 | +49,779.73 | 3 | +53,911.70 |
| `BREAKOUT` | 11 | 13 | 6/7 | +4,053.87 | -24,553.04 | 0 | -44,343.86 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 25t, 64%W, +116,127.46, `PE`: 21t, 33%W, -17,082.65
- **Month**: `2026-10`: 11t, 64%W, +39,070.83 (fees +3,266.92), `2026-11`: 21t, 38%W, -11,392.98 (fees +5,926.48), `2026-12`: 14t, 57%W, +71,366.96 (fees +4,286.54)
- **Entry IST**: `09:45-10:29`: 11t, 55%W, +105,266.51, `10:30-11:59`: 6t, 83%W, +38,779.07, `12:00-13:59`: 18t, 39%W, -48,956.61, `14:00-14:59`: 9t, 56%W, +17,467.26, `15:00+`: 2t, 0%W, -13,511.42
- **Hold sec**: `<30s`: 5t, 0%W, -32,730.54, `30-119s`: 18t, 56%W, -4,494.24, `120-599s`: 20t, 55%W, +130,571.89, `600-1799s`: 3t, 67%W, +5,697.70

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26000CE` 348.7s `TRAIL` `+51,007.78`; 2026-10-27 `22850PE` 154.8s `TRAIL` `+26,700.15`; 2026-12-08 `25950CE` 144.6s `TRAIL` `+24,242.03`; 2026-11-09 `24850CE` 292.6s `TRAIL` `+15,206.93`; 2026-11-09 `24950CE` 83.0s `TRAIL` `+12,879.10`
**Losers**: 2026-12-01 `25950CE` 43.1s `STOP` `-17,838.48`; 2026-11-17 `25450PE` 28.4s `STOP` `-10,807.80`; 2026-11-03 `23700PE` 33.4s `STOP` `-9,878.78`; 2026-12-08 `26000CE` 16.8s `TRAIL` `-8,776.70`; 2026-11-16 `25300PE` 214.8s `STOP` `-7,374.64`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +116,365.33 | +120,705.48 | +4,340.15 | 0 | 0 | 0/0 | +4,329.29 | +4,340.15 | +0.00 | 0/0 | +496.29 |
| `failed_followthrough` | early | 22 | +55,098.36 | +55,098.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | later | 23 | +61,266.97 | +65,607.12 | +4,340.15 | 0 | 0 | 0/0 | +4,329.29 | +4,340.15 | +0.00 | 0/0 | +496.29 |
| `failed_followthrough` | strict | 32 | +9,567.84 | +13,907.99 | +4,340.15 | 0 | 0 | 0/0 | +4,329.29 | +4,340.15 | +0.00 | 0/0 | +496.29 |
| `failed_thrust` | all | 45 | +116,365.33 | +116,365.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | early | 22 | +55,098.36 | +55,098.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 23 | +61,266.97 | +61,266.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | strict | 32 | +9,567.84 | +9,567.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | all | 45 | +116,365.33 | +116,365.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | +55,098.36 | +55,098.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | +61,266.97 | +61,266.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +9,567.84 | +9,567.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +116,365.33 | +116,365.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +55,098.36 | +55,098.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +61,266.97 | +61,266.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +9,567.84 | +9,567.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +116,365.33 | +116,365.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | +55,098.36 | +55,098.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 23 | +61,266.97 | +61,266.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | +9,567.84 | +9,567.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 45 | +116,365.33 | +116,365.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | early | 22 | +55,098.36 | +55,098.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 23 | +61,266.97 | +61,266.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 32 | +9,567.84 | +9,567.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `15` across `11` active days
- Trades with positive `peak_pts > 0` that ended negative: **`7`** (of which `≥+5%`: **`4`**, `≥+10%`: **`2`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 1 | -5,060.25 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 1 | +1,092.00 | +1,092.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | -1,267.50 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 1 | +12,782.25 | +12,782.25 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 1 | +8,973.25 | +8,973.25 | pnl_rs(gross) |
| 2026-12-28 | 1 | +23,595.00 | +23,595.00 | pnl_rs(gross) |

### 2026-12-28 Trades (1 closes, day close `+23,595.00`, closed peak `+23,595.00`, metric `pnl_rs(gross)`)
- 10:17:26→10:22:02 `NIFTY|OPT|2026-12-29|25200|CE` 139.65→172.65 | peak `+56.10 pts (+40.2%)` worst `-1.3499999999999943` | `TRAIL` | **+23,595.00**
