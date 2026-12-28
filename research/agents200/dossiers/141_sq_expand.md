# Agent 141 Evidence Dossier — `sq_expand`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Box expansion
- **Code pointer**: `apex/engine/council/sq_expand.py Strategy._signal`
- **Exact mechanic (Doc 209/choices)**: The book follows a break of a compressed box in the direction of the day.
- **Prior candidate hypothesis (treat as unverified)**: Recompute the box with the breakout observation excluded. Price an alternative first executable retest when the break is entirely a spread jump. | Risk: True expansion can occur on that first wide quote. | Check: Reject if spread-jump cases do not have higher initial adverse marks or the retest reduces net.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `34 of 60`, losing days `15 of 25`, avg `+2.05`, ex-best2 `+0.13`, cause: No proven edge: normal days lose (-0.36 % x 41); profit is 19 expiry trades and one +80.9 % trade, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +29,375.14 | +56,576.00 | +27,200.86 | +652.78 | -3,413.90 | 16/27/2 | -125,224.38 | -97,047.40 | 101 (39/62/0, 61.4%) | 0 | 0/0 | 2026-11-17 (+90,034.14) / 2026-11-23 (-45,770.45) |
| Early 22d (≤20 Nov) | 22 | +100,526.96 | +114,146.50 | +13,619.54 | +4,569.41 | -1,874.00 | 10/12/0 | -16,712.83 | -60,617.59 | 49 (20/29/0, 59.2%) | 0 | 0/0 | 2026-11-17 (+90,034.14) / 2026-11-11 (-20,148.61) |
| Later 23d (≥23 Nov) | 23 | -71,151.82 | -57,570.50 | +13,581.32 | -3,093.56 | -5,413.52 | 6/15/2 | -175,655.25 | -97,047.40 | 52 (19/33/0, 63.5%) | 0 | 0/0 | 2026-12-11 (+64,565.38) / 2026-11-23 (-45,770.45) |
| 21–24 Dec | 4 | -15,202.20 | -12,317.50 | +2,884.70 | -3,800.55 | -3,555.41 | 2/2/0 | -51,944.11 | -51,944.11 | 11 (4/7/0, 63.6%) | 0 | 0/0 | 2026-12-22 (+18,874.07) / 2026-12-23 (-26,965.46) |
| Strict whole | 32 | +99,472.64 | +118,924.00 | +19,451.36 | +3,108.52 | -2,249.60 | 12/18/2 | -55,126.88 | -81,845.20 | 71 (30/41/0, 57.7%) | 0 | 0/0 | 2026-11-17 (+90,034.14) / 2026-11-23 (-45,770.45) |
- Defective 19 Oct (excluded above): `+112,131.27`, closes `3`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'source/source': 101}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+56,576.00` → after-fee `+29,375.14` (fees `+27,200.86`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+652.78` vs `conductor` `-4,215.58`, vs `futures_only` `-2,438.40`, vs `random_entry` `+4,519.85`
- Daily Pearson corr: vs `conductor` `-0.015`, vs `futures_only` `0.024`, vs `random_entry` `-0.103`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 60 | 31.7% | -154,105.00 | -2,568.42 | +15,765.50 |
| `COUNCIL SL` | 15 | 0.0% | -211,954.37 | -14,130.29 | +3,505.87 |
| `COUNCIL GIVEBACK` | 10 | 100.0% | +158,740.51 | +15,874.05 | +2,956.74 |
| `COUNCIL TIME` | 9 | 100.0% | +236,500.36 | +26,277.82 | +3,053.89 |
| `COUNCIL BE` | 6 | 0.0% | -4,729.24 | -788.21 | +1,693.74 |
| `TIME (council forced flat)` | 1 | 100.0% | +4,922.88 | +4,922.88 | +225.12 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 20 | 27 | 7/20 | -38,558.27 | -103,133.32 | 3 | -31,748.55 |
| `COMPRESSION` | 21 | 26 | 12/14 | +44,251.69 | -2,097.45 | 3 | +52,559.57 |
| `UNCERTAIN` | 14 | 17 | 5/12 | -42,848.16 | -80,037.21 | 1 | -24,592.52 |
| `RANGE` | 14 | 14 | 6/8 | +31,246.36 | -424.93 | 2 | +60,859.46 |
| `EXHAUSTION` | 8 | 9 | 5/4 | +1,077.67 | -18,117.99 | 1 | +11,769.72 |
| `WARMING` | 5 | 5 | 3/2 | +22,487.57 | +8,542.02 | 0 | +24,710.98 |
| `BREAKOUT` | 1 | 1 | 0/1 | -14,392.33 | +0.00 | 0 | -14,392.33 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 56t, 45%W, +144,342.39, `PE`: 45t, 31%W, -114,967.25
- **Month**: `2026-10`: 20t, 40%W, +37,439.18 (fees +5,587.57), `2026-11`: 41t, 39%W, +6,821.15 (fees +10,868.60), `2026-12`: 40t, 38%W, -14,885.19 (fees +10,744.69)
- **Entry IST**: `09:45-10:29`: 11t, 36%W, +17,673.49, `10:30-11:59`: 41t, 37%W, -39,289.60, `12:00-13:59`: 40t, 38%W, +31,835.42, `14:00-14:59`: 9t, 56%W, +19,155.83
- **Hold sec**: `30-119s`: 4t, 0%W, -47,150.14, `120-599s`: 27t, 19%W, -104,625.52, `600-1799s`: 44t, 41%W, +19,833.77, `>=1800s`: 26t, 62%W, +161,317.03

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-11 `25700CE` 5400.0s `COUNCIL TIME` `+64,565.38`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+47,020.84`; 2026-12-08 `25950CE` 900.0s `COUNCIL TIME` `+34,972.46`; 2026-11-19 `25350CE` 5082.0s `COUNCIL FWD_TRAIL` `+31,641.68`; 2026-10-29 `22800CE` 5400.0s `COUNCIL TIME` `+30,091.72`
**Losers**: 2026-12-15 `25900PE` 88.0s `COUNCIL SL` `-17,228.74`; 2026-12-14 `25900PE` 420.0s `COUNCIL SL` `-15,698.10`; 2026-10-30 `23050CE` 1295.0s `COUNCIL FWD_TRAIL` `-15,537.83`; 2026-11-02 `23300CE` 892.0s `COUNCIL SL` `-15,327.66`; 2026-11-03 `23600CE` 154.0s `COUNCIL SL` `-15,118.35`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +3,264.53 | -19,418.88 | -22,683.41 | 2 | 2 | 1/0 | -22,742.67 | -22,064.02 | -619.39 | 0/0 | -30,761.80 |
| `failed_followthrough` | early | 21 | +92,923.24 | +49,992.11 | -42,931.13 | 2 | 2 | 1/0 | -42,823.58 | -42,931.13 | +0.00 | 0/0 | -46,324.11 |
| `failed_followthrough` | later | 23 | -89,658.71 | -69,410.99 | +20,247.72 | 0 | 0 | 0/0 | +20,080.91 | +20,867.11 | -619.39 | 0/0 | +12,169.33 |
| `failed_followthrough` | strict | 32 | +79,166.33 | +51,247.49 | -27,918.84 | 2 | 2 | 1/0 | -27,965.00 | -27,299.45 | -619.39 | 0/0 | -35,997.23 |
| `failed_thrust` | all | 44 | +3,264.53 | -13,302.47 | -16,567.00 | 0 | 0 | 1/0 | -15,740.71 | -16,567.00 | +0.00 | 0/2 | -16,567.00 |
| `failed_thrust` | early | 21 | +92,923.24 | +77,721.32 | -15,201.92 | 0 | 0 | 1/0 | -14,801.18 | -15,201.92 | +0.00 | 0/1 | -15,201.92 |
| `failed_thrust` | later | 23 | -89,658.71 | -91,023.79 | -1,365.08 | 0 | 0 | 0/0 | -939.53 | -1,365.08 | +0.00 | 0/1 | -1,365.08 |
| `failed_thrust` | strict | 32 | +79,166.33 | +79,166.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | all | 44 | +3,264.53 | +3,264.53 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 21 | +92,923.24 | +92,923.24 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -89,658.71 | -89,658.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +79,166.33 | +79,166.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +3,264.53 | +3,264.53 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 21 | +92,923.24 | +92,923.24 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -89,658.71 | -89,658.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +79,166.33 | +79,166.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +3,264.53 | +3,264.53 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 21 | +92,923.24 | +92,923.24 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 23 | -89,658.71 | -89,658.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | +79,166.33 | +79,166.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 44 | +3,264.53 | +17,061.17 | +13,796.64 | -2 | 0 | 0/0 | +15,109.21 | +15,222.15 | -1,425.51 | 2/1 | +5,190.38 |
| `unconfirmed_recovery` | early | 21 | +92,923.24 | +101,529.50 | +8,606.26 | -1 | 0 | 0/0 | +9,020.59 | +8,606.26 | +0.00 | 1/0 | +0.00 |
| `unconfirmed_recovery` | later | 23 | -89,658.71 | -84,468.33 | +5,190.38 | -1 | 0 | 0/0 | +6,088.62 | +6,615.89 | -1,425.51 | 1/1 | -2,549.77 |
| `unconfirmed_recovery` | strict | 32 | +79,166.33 | +84,356.71 | +5,190.38 | -1 | 0 | 0/0 | +6,088.62 | +6,615.89 | -1,425.51 | 1/1 | -2,549.77 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `37` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`25`** (of which `≥+5%`: **`14`**, `≥+10%`: **`5`**, `≥+15%`: **`4`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 1 | -5,164.25 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 2 | -17,852.25 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -10,838.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 2 | +17,342.00 | +18,915.00 | pnl_rs(gross) |
| 2026-12-22 | 3 | +19,714.50 | +19,714.50 | pnl_rs(gross) |
| 2026-12-23 | 1 | -9,243.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 1 | -10,530.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 1 | -14,829.75 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (1 closes, day close `-14,829.75`, closed peak `+0.00`, metric `pnl_rs(gross)`)
- 11:22:04→11:38:14 `NIFTY|OPT|2026-12-29|25350|CE` 115.50→97.95 | peak `+0.45 pts (+0.4%)` worst `-17.799999999999997` | `COUNCIL SL` | **-14,829.75**
