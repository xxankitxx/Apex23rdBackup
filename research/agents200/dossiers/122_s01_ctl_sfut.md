# Agent 122 Evidence Dossier — `s01_ctl_sfut`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Stock-futures control
- **Code pointer**: `apex/engine/gen3.py Gen3.update and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: The stock futures basket drives this control. Signal key s01_ctl_sfut.
- **Prior candidate hypothesis (treat as unverified)**: Remove same-name basis jumps at contract changes before constructing the basket move. | Risk: A genuine repricing can be removed with the basis jump. | Check: Reject if corrected events do not reduce sign reversals on contract-change intervals.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `114 of 240`, losing days `15 of 29`, avg `-0.40`, ex-best2 `-0.51`, cause: costs; near copy of s01_ctl_cash (54 % of buys within 3 s), prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -125,209.59 | -17,065.75 | +108,143.84 | -2,782.44 | +233.50 | 23/20/2 | -199,353.31 | -177,969.85 | 408 (207/201/0, 49.3%) | 0 | 0/0 | 2026-12-01 (+46,920.30) / 2026-11-09 (-52,549.48) |
| Early 22d (≤20 Nov) | 22 | -146,256.05 | -93,392.00 | +52,864.05 | -6,648.00 | -1,574.39 | 10/12/0 | -184,818.48 | -169,629.22 | 206 (96/110/0, 53.4%) | 0 | 0/0 | 2026-10-27 (+22,930.45) / 2026-11-09 (-52,549.48) |
| Later 23d (≥23 Nov) | 23 | +21,046.46 | +76,326.25 | +55,279.79 | +915.06 | +417.04 | 13/8/2 | -53,097.26 | -53,003.38 | 202 (111/91/0, 45.0%) | 0 | 0/0 | 2026-12-01 (+46,920.30) / 2026-11-23 (-31,713.80) |
| 21–24 Dec | 4 | -53,003.38 | -47,099.00 | +5,904.38 | -13,250.84 | -10,676.38 | 0/3/1 | -52,923.62 | -53,003.38 | 23 (8/15/0, 65.2%) | 0 | 0/0 | 2026-12-24 (+0.00) / 2026-12-22 (-31,650.62) |
| Strict whole | 32 | -46,323.17 | +29,610.75 | +75,933.92 | -1,447.60 | +790.19 | 17/14/1 | -120,466.89 | -105,751.37 | 283 (146/137/0, 48.4%) | 0 | 0/0 | 2026-12-01 (+46,920.30) / 2026-11-03 (-33,199.39) |
- Defective 19 Oct (excluded above): `+28,330.39`, closes `12`
- Stale exits: `1`, gap trades: `5`; fill-basis counts: `{'source/source': 408}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-17,065.75` → after-fee `-125,209.59` (fees `+108,143.84`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-2,782.44` vs `conductor` `-7,650.79`, vs `futures_only` `-5,873.61`, vs `random_entry` `+1,084.63`
- Daily Pearson corr: vs `conductor` `0.135`, vs `futures_only` `0.359`, vs `random_entry` `-0.060`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TARGET` | 191 | 98.4% | +720,096.95 | +3,770.14 | +52,288.30 |
| `STOP` | 155 | 0.0% | -739,362.05 | -4,770.08 | +39,175.55 |
| `HOLD-LIMIT` | 62 | 25.8% | -105,944.49 | -1,708.78 | +16,679.99 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 37 | 113 | 58/55 | -36,712.10 | -58,989.83 | 1 | -11,850.46 |
| `RANGE` | 31 | 85 | 48/37 | +19,138.16 | -14,452.05 | 0 | +37,761.92 |
| `UNCERTAIN` | 33 | 76 | 33/43 | -60,759.24 | -69,168.65 | 0 | -59,110.66 |
| `COMPRESSION` | 24 | 49 | 25/24 | -27,814.84 | -33,626.41 | 0 | -20,184.92 |
| `BREAKOUT` | 22 | 41 | 15/26 | -55,890.21 | -67,423.97 | 0 | -29,704.64 |
| `WARMING` | 15 | 22 | 11/11 | -17,699.19 | -24,488.07 | 0 | -4,047.46 |
| `EXHAUSTION` | 6 | 15 | 10/5 | +845.43 | -2,505.80 | 0 | -897.50 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 224t, 48%W, -117,298.74, `PE`: 184t, 52%W, -7,910.85
- **Month**: `2026-10`: 97t, 38%W, -82,526.17 (fees +24,565.67), `2026-11`: 188t, 54%W, -79,454.19 (fees +49,326.69), `2026-12`: 123t, 53%W, +36,770.77 (fees +34,251.48)
- **Entry IST**: `09:15-09:44`: 113t, 53%W, -18,503.06, `09:45-10:29`: 119t, 52%W, -45,243.30, `10:30-11:59`: 63t, 38%W, -83,828.79, `12:00-13:59`: 76t, 50%W, +44,327.10, `14:00-14:59`: 30t, 57%W, -9,854.55, `15:00+`: 7t, 43%W, -12,106.99
- **Hold sec**: `<30s`: 138t, 49%W, -64,220.94, `30-119s`: 207t, 58%W, +56,404.32, `120-599s`: 63t, 25%W, -117,392.97

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26100PE` 44.0s `TARGET` `+21,249.85`; 2026-12-01 `25950CE` 60.7s `TARGET` `+19,636.13`; 2026-10-27 `22800PE` 74.4s `TARGET` `+16,969.98`; 2026-12-15 `25900CE` 18.0s `TARGET` `+15,276.15`; 2026-12-08 `26000CE` 7.3s `TARGET` `+14,168.78`
**Losers**: 2026-12-08 `25950CE` 120.7s `HOLD-LIMIT` `-17,336.09`; 2026-12-01 `25800CE` 120.2s `HOLD-LIMIT` `-13,239.23`; 2026-12-22 `25400CE` 51.1s `STOP` `-12,836.33`; 2026-11-09 `24900CE` 75.1s `STOP` `-12,374.29`; 2026-11-09 `24850CE` 16.2s `STOP` `-12,246.45`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -178,891.99 | -185,448.14 | -6,556.15 | 1 | 0 | 0/0 | -6,349.05 | -7,240.08 | +683.93 | 0/0 | -8,697.03 |
| `failed_followthrough` | early | 22 | -167,293.81 | -173,849.96 | -6,556.15 | 1 | 0 | 0/0 | -6,349.05 | -7,240.08 | +683.93 | 0/0 | -8,697.03 |
| `failed_followthrough` | later | 22 | -11,598.18 | -11,598.18 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | strict | 31 | -88,033.72 | -89,999.81 | -1,966.09 | 0 | 0 | 0/0 | -1,831.85 | -2,945.34 | +979.25 | 0/0 | -4,106.97 |
| `failed_thrust` | all | 44 | -178,891.99 | -182,435.58 | -3,543.59 | 0 | 0 | 0/0 | -2,801.60 | -3,807.35 | +263.76 | 0/1 | -3,543.59 |
| `failed_thrust` | early | 22 | -167,293.81 | -167,293.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 22 | -11,598.18 | -15,141.77 | -3,543.59 | 0 | 0 | 0/0 | -2,801.60 | -3,807.35 | +263.76 | 0/1 | -3,543.59 |
| `failed_thrust` | strict | 31 | -88,033.72 | -91,577.31 | -3,543.59 | 0 | 0 | 0/0 | -2,801.60 | -3,807.35 | +263.76 | 0/1 | -3,543.59 |
| `premium_refusal` | all | 44 | -178,891.99 | -178,891.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | -167,293.81 | -167,293.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 22 | -11,598.18 | -11,598.18 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -88,033.72 | -88,033.72 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | -178,891.99 | -178,891.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -167,293.81 | -167,293.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -11,598.18 | -11,598.18 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -88,033.72 | -88,033.72 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -178,891.99 | -178,705.88 | +186.11 | -6 | -1 | 0/0 | +7,670.22 | +6,370.04 | -6,183.93 | 6/12 | -9,972.00 |
| `trend_conflict` | early | 22 | -167,293.81 | -173,135.19 | -5,841.38 | -1 | -1 | 0/0 | -2,536.07 | -8,003.35 | +2,161.97 | 1/6 | -12,087.89 |
| `trend_conflict` | later | 22 | -11,598.18 | -5,570.69 | +6,027.49 | -5 | 0 | 0/0 | +10,206.29 | +14,373.39 | -8,345.90 | 5/6 | -4,130.62 |
| `trend_conflict` | strict | 31 | -88,033.72 | -75,867.06 | +12,166.66 | -6 | -1 | 0/0 | +17,203.63 | +20,512.56 | -8,345.90 | 6/7 | +2,008.55 |
| `unconfirmed_recovery` | all | 44 | -178,891.99 | -180,586.98 | -1,694.99 | 0 | 0 | 0/0 | -1,184.41 | -1,698.41 | +3.42 | 0/1 | -1,694.99 |
| `unconfirmed_recovery` | early | 22 | -167,293.81 | -167,293.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 22 | -11,598.18 | -13,293.17 | -1,694.99 | 0 | 0 | 0/0 | -1,184.41 | -1,698.41 | +3.42 | 0/1 | -1,694.99 |
| `unconfirmed_recovery` | strict | 31 | -88,033.72 | -89,728.71 | -1,694.99 | 0 | 0 | 0/0 | -1,184.41 | -1,698.41 | +3.42 | 0/1 | -1,694.99 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `132` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`47`** (of which `≥+5%`: **`6`**, `≥+10%`: **`3`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`5`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 1 | +487.50 | +487.50 | pnl_rs(gross) |
| 2026-12-17 | 9 | -5,814.25 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 5 | +9,886.50 | +9,886.50 | pnl_rs(gross) |
| 2026-12-21 | 5 | -247.00 | +4,212.00 | pnl_rs(gross) |
| 2026-12-22 | 9 | -34,934.25 | +10,237.50 | pnl_rs(gross) |
| 2026-12-23 | 6 | -17,868.50 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 5 | +4,072.25 | +13,078.00 | pnl_rs(gross) |

### 2026-12-28 Trades (5 closes, day close `+4,072.25`, closed peak `+13,078.00`, metric `pnl_rs(gross)`)
- 09:25:32→09:26:00 `NIFTY|OPT|2026-12-29|25200|CE` 130.70→126.45 | peak `+0.00 pts (+0.0%)` worst `-7.1499999999999915` | `STOP` | **-3,038.75**
- 10:15:17→10:15:54 `NIFTY|OPT|2026-12-29|25200|CE` 111.05→115.50 | peak `+5.20 pts (+4.7%)` worst `0.0` | `TARGET` | **+3,760.25**
- 10:17:33→10:18:12 `NIFTY|OPT|2026-12-29|25250|CE` 116.00→119.80 | peak `+6.65 pts (+5.7%)` worst `-2.700000000000003` | `TARGET` | **+3,211.00**
- 12:12:39→12:12:43 `NIFTY|OPT|2026-12-29|25350|PE` 112.25→122.30 | peak `+11.55 pts (+10.3%)` worst `-0.09999999999999432` | `TARGET` | **+9,145.50**
- 13:34:49→13:36:47 `NIFTY|OPT|2026-12-29|25300|CE` 101.95→93.80 | peak `+0.00 pts (+0.0%)` worst `-9.100000000000009` | `STOP` | **-9,005.75**
