# Agent 144 Evidence Dossier — `summit_turn`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Pressure signal source
- **Code pointer**: `apex/engine/council/summit_turn.py Strategy.confirmed and on_second`
- **Exact mechanic (Doc 209/choices)**: A failed range break needs opposite option moves and futures confirmation. A held source position suppresses further arming.
- **Prior candidate hypothesis (treat as unverified)**: Test an independent observation stream of confirmed turns while the source is occupied. Keep the single paid position rule and deduplicate a previously used level. | Risk: Repeated turns can trigger excess pressure exits in the consuming account. | Check: Reject if newly observed turns fail to improve the managed account's net or increase winner-to-loser flips.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `12 of 19`, losing days `3 of 4`, avg `-1.43`, ex-best2 `-4.21`, cause: Four days; a signal source more than a book, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -54,898.09 | -14,608.75 | +40,289.34 | -1,219.96 | -4,535.85 | 14/28/3 | -188,153.51 | -104,020.78 | 145 (59/86/0, 59.3%) | 0 | 0/0 | 2026-11-23 (+71,447.65) / 2026-12-22 (-34,056.90) |
| Early 22d (≤20 Nov) | 22 | -104,020.78 | -83,482.75 | +20,538.03 | -4,728.22 | -8,010.78 | 6/16/0 | -189,116.96 | -104,020.78 | 76 (28/48/0, 63.2%) | 0 | 0/0 | 2026-11-05 (+59,595.65) / 2026-11-09 (-30,001.65) |
| Later 23d (≥23 Nov) | 23 | +49,122.69 | +68,874.00 | +19,751.31 | +2,135.77 | -2,501.28 | 8/12/3 | -84,132.73 | -59,061.77 | 69 (31/38/0, 55.1%) | 0 | 0/0 | 2026-11-23 (+71,447.65) / 2026-12-22 (-34,056.90) |
| 21–24 Dec | 4 | -20,826.27 | -14,810.25 | +6,016.02 | -5,206.57 | -12,502.43 | 1/3/0 | -55,922.40 | -59,061.77 | 20 (8/12/0, 60.0%) | 0 | 0/0 | 2026-12-21 (+38,235.50) / 2026-12-22 (-34,056.90) |
| Strict whole | 32 | +62,302.90 | +91,279.50 | +28,976.60 | +1,946.97 | -3,187.23 | 11/18/3 | -70,952.52 | -59,453.12 | 101 (44/57/0, 56.4%) | 0 | 0/0 | 2026-11-23 (+71,447.65) / 2026-12-22 (-34,056.90) |
- Defective 19 Oct (excluded above): `-16,959.87`, closes `4`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'source/source': 145}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-14,608.75` → after-fee `-54,898.09` (fees `+40,289.34`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-1,219.96` vs `conductor` `-6,088.32`, vs `futures_only` `-4,311.14`, vs `random_entry` `+2,647.11`
- Daily Pearson corr: vs `conductor` `-0.147`, vs `futures_only` `-0.097`, vs `random_entry` `-0.152`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL SL` | 67 | 0.0% | -695,965.48 | -10,387.54 | +17,589.73 |
| `COUNCIL TIME` | 43 | 65.1% | +140,693.71 | +3,271.95 | +11,663.04 |
| `COUNCIL TP` | 23 | 100.0% | +473,830.23 | +20,601.31 | +7,585.77 |
| `TIME (council forced flat)` | 12 | 58.3% | +26,543.45 | +2,211.95 | +3,450.80 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 32 | 50 | 25/25 | +67,770.22 | +6,288.74 | 6 | +93,368.04 |
| `UNCERTAIN` | 18 | 25 | 9/16 | -5,532.06 | -32,118.49 | 1 | +24,073.83 |
| `RANGE` | 15 | 19 | 5/14 | -93,552.29 | -113,864.87 | 1 | -59,587.58 |
| `EXHAUSTION` | 15 | 17 | 4/13 | -99,047.66 | -117,857.78 | 1 | -87,192.50 |
| `BREAKOUT` | 12 | 14 | 7/7 | +49,451.95 | +24,873.82 | 3 | +56,818.34 |
| `COMPRESSION` | 10 | 13 | 4/9 | +18,000.94 | -6,036.78 | 2 | +30,424.17 |
| `WARMING` | 6 | 7 | 4/3 | -16,087.21 | -21,693.60 | 0 | -16,087.21 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 66t, 44%W, -42,154.74, `PE`: 79t, 37%W, -12,743.35
- **Month**: `2026-10`: 31t, 32%W, -68,717.62 (fees +7,952.37), `2026-11`: 60t, 38%W, -7,590.71 (fees +17,126.21), `2026-12`: 54t, 46%W, +21,410.24 (fees +15,210.76)
- **Entry IST**: `09:15-09:44`: 3t, 67%W, +29,397.01, `09:45-10:29`: 18t, 39%W, +35.88, `10:30-11:59`: 37t, 38%W, +547.56, `12:00-13:59`: 49t, 35%W, -66,333.84, `14:00-14:59`: 28t, 43%W, -49,559.23, `15:00+`: 10t, 60%W, +31,014.53
- **Hold sec**: `<30s`: 3t, 33%W, +1,228.71, `30-119s`: 20t, 20%W, -100,809.75, `120-599s`: 36t, 25%W, -62,315.97, `600-1799s`: 43t, 37%W, -33,694.79, `>=1800s`: 43t, 65%W, +140,693.71

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-23 `25500PE` 425.0s `COUNCIL TP` `+30,396.91`; 2026-11-23 `25550PE` 383.0s `COUNCIL TP` `+30,316.59`; 2026-12-01 `25850CE` 127.0s `COUNCIL TP` `+28,875.79`; 2026-12-01 `25950PE` 238.0s `COUNCIL TP` `+27,311.30`; 2026-11-23 `25450CE` 234.0s `COUNCIL TP` `+24,041.50`
**Losers**: 2026-11-23 `25350CE` 238.0s `COUNCIL SL` `-22,320.90`; 2026-12-22 `25350CE` 37.0s `COUNCIL SL` `-19,490.87`; 2026-12-01 `25950CE` 33.0s `COUNCIL SL` `-14,244.13`; 2026-11-05 `24450PE` 603.0s `COUNCIL SL` `-14,094.74`; 2026-12-21 `25600PE` 434.0s `COUNCIL SL` `-14,062.11`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -78,996.11 | -46,112.69 | +32,883.42 | 1 | -2 | 0/0 | +32,598.65 | +32,067.79 | +815.63 | 0/0 | +23,658.17 |
| `failed_followthrough` | early | 22 | -112,424.05 | -89,341.01 | +23,083.04 | 0 | -1 | 0/0 | +22,943.99 | +23,199.37 | -116.33 | 0/0 | +15,884.69 |
| `failed_followthrough` | later | 23 | +33,427.94 | +43,228.32 | +9,800.38 | 1 | -1 | 0/0 | +9,654.66 | +8,868.42 | +931.96 | 0/0 | +575.13 |
| `failed_followthrough` | strict | 32 | +41,817.09 | +54,213.11 | +12,396.02 | 1 | 0 | 0/0 | +12,306.77 | +13,643.24 | -1,247.22 | 0/0 | +3,170.77 |
| `failed_thrust` | all | 45 | -78,996.11 | -62,462.47 | +16,533.64 | -5 | 1 | 0/0 | +19,086.12 | +16,683.98 | -150.34 | 5/1 | +6,225.76 |
| `failed_thrust` | early | 22 | -112,424.05 | -107,539.64 | +4,884.41 | -3 | 1 | 0/0 | +6,752.80 | +2,135.96 | +2,748.45 | 3/1 | -5,423.47 |
| `failed_thrust` | later | 23 | +33,427.94 | +45,077.17 | +11,649.23 | -2 | 0 | 0/0 | +12,333.32 | +14,548.02 | -2,898.79 | 2/0 | +2,722.60 |
| `failed_thrust` | strict | 32 | +41,817.09 | +49,205.94 | +7,388.85 | -4 | 1 | 0/0 | +9,672.04 | +8,183.50 | -794.65 | 4/1 | -2,919.03 |
| `premium_refusal` | all | 45 | -78,996.11 | -78,996.11 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | -112,424.05 | -112,424.05 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | +33,427.94 | +33,427.94 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +41,817.09 | +41,817.09 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -78,996.11 | -78,996.11 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -112,424.05 | -112,424.05 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +33,427.94 | +33,427.94 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +41,817.09 | +41,817.09 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -78,996.11 | -194,789.83 | -115,793.72 | -32 | -5 | 9/0 | -84,257.19 | -117,222.17 | +1,428.45 | 32/32 | -134,154.46 |
| `trend_conflict` | early | 22 | -112,424.05 | -149,577.41 | -37,153.36 | -16 | -3 | 4/0 | -21,622.25 | -31,605.17 | -5,548.19 | 16/16 | -51,882.36 |
| `trend_conflict` | later | 23 | +33,427.94 | -45,212.42 | -78,640.36 | -16 | -2 | 5/0 | -62,634.94 | -85,617.00 | +6,976.64 | 16/16 | -97,001.10 |
| `trend_conflict` | strict | 32 | +41,817.09 | -106,137.23 | -147,954.32 | -21 | -1 | 8/0 | -124,922.32 | -150,186.38 | +2,232.06 | 21/24 | -166,315.06 |
| `unconfirmed_recovery` | all | 45 | -78,996.11 | -292,319.83 | -213,323.72 | -13 | 0 | 6/0 | -191,861.48 | -215,463.36 | +2,139.64 | 13/25 | -233,176.30 |
| `unconfirmed_recovery` | early | 22 | -112,424.05 | -183,130.69 | -70,706.64 | -6 | 0 | 2/0 | -61,330.16 | -76,084.85 | +5,378.21 | 6/11 | -90,559.22 |
| `unconfirmed_recovery` | later | 23 | +33,427.94 | -109,189.14 | -142,617.08 | -7 | 0 | 4/0 | -130,531.32 | -139,378.51 | -3,238.57 | 7/14 | -151,380.31 |
| `unconfirmed_recovery` | strict | 32 | +41,817.09 | -158,229.25 | -200,046.34 | -8 | 1 | 5/0 | -183,421.67 | -199,992.04 | -54.30 | 8/20 | -219,898.92 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `21` across `5` active days
- Trades with positive `peak_pts > 0` that ended negative: **`12`** (of which `≥+5%`: **`5`**, `≥+10%`: **`3`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`1`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-21 | 5 | +32,012.50 | +36,634.00 | pnl_rs(gross) |
| 2026-12-22 | 7 | -20,354.75 | +15,765.75 | pnl_rs(gross) |
| 2026-12-23 | 4 | -20,549.75 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -7,400.25 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 2 | +7,010.25 | +18,866.25 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+7,010.25`, closed peak `+18,866.25`, metric `pnl_rs(gross)`)
- 11:24:03→11:41:45 `NIFTY|OPT|2026-12-29|25450|PE` 101.45→120.80 | peak `+20.50 pts (+20.2%)` worst `-3.3500000000000085` | `COUNCIL TP` | **+18,866.25**
- 12:06:44→12:10:51 `NIFTY|OPT|2026-12-29|25300|CE` 95.95→86.35 | peak `+3.60 pts (+3.8%)` worst `-10.200000000000003` | `COUNCIL SL` | **-11,856.00**
