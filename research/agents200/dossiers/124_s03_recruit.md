# Agent 124 Evidence Dossier — `s03_recruit`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Breadth recruitment
- **Code pointer**: `apex/engine/gen3.py Gen3.update and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: Successive breadth observations measure names joining the move. Signal key s03_recruit.
- **Prior candidate hypothesis (treat as unverified)**: Track the same constituent set through all four readings, counting only a new contributor that stays aligned on the next observed update. | Risk: Persistence can miss a rapid rotation. | Check: Reject if apparent recruitment caused by disappearing quotes is rare or the delayed branch loses net.
- **Doc 207/210 selected rule**: `unconfirmed_recovery` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `1994 of 2870`, losing days `29 of 30`, avg `-0.53`, ex-best2 `-0.55`, cause: too many trades: 2,870, nothing before costs, about 50 points of cost a day, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -1,265,945.25 | -163,036.25 | +1,102,909.00 | -28,132.12 | -31,308.38 | 3/41/1 | -1,344,540.97 | -1,265,945.25 | 4152 (1701/2418/33, 58.2%) | 0 | 0/0 | 2026-12-22 (+48,826.79) / 2026-12-08 (-68,102.67) |
| Early 22d (≤20 Nov) | 22 | -476,270.50 | +65,695.50 | +541,966.00 | -21,648.66 | -23,569.79 | 1/21/0 | -505,102.90 | -476,270.50 | 1962 (834/1107/21, 56.4%) | 0 | 0/0 | 2026-11-18 (+29,768.93) / 2026-11-17 (-49,230.73) |
| Later 23d (≥23 Nov) | 23 | -789,674.75 | -228,731.75 | +560,943.00 | -34,333.68 | -41,347.74 | 2/20/1 | -841,245.27 | -789,674.75 | 2190 (867/1311/12, 59.9%) | 0 | 0/0 | 2026-12-22 (+48,826.79) / 2026-12-08 (-68,102.67) |
| 21–24 Dec | 4 | -22,068.64 | +88,959.00 | +111,027.64 | -5,517.16 | -15,245.24 | 1/3/0 | -55,762.68 | -55,537.70 | 372 (168/200/4, 53.8%) | 0 | 0/0 | 2026-12-22 (+48,826.79) / 2026-12-23 (-40,404.95) |
| Strict whole | 32 | -917,819.14 | -129,941.50 | +787,877.64 | -28,681.85 | -35,611.90 | 3/28/1 | -996,414.86 | -926,240.98 | 2990 (1214/1753/23, 58.6%) | 0 | 0/0 | 2026-12-22 (+48,826.79) / 2026-12-08 (-68,102.67) |
- Defective 19 Oct (excluded above): `-50,148.28`, closes `41`
- Stale exits: `6`, gap trades: `41`; fill-basis counts: `{'source/source': 4152}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-163,036.25` → after-fee `-1,265,945.25` (fees `+1,102,909.00`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-28,132.12` vs `conductor` `-33,000.48`, vs `futures_only` `-31,223.30`, vs `random_entry` `-24,265.05`
- Daily Pearson corr: vs `conductor` `-0.112`, vs `futures_only` `-0.302`, vs `random_entry` `0.303`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TARGET` | 610 | 97.9% | +2,341,260.35 | +3,838.13 | +165,539.40 |
| `RECRUITMENT REVERSED (breadth +0.21)` | 121 | 33.1% | -61,961.63 | -512.08 | +32,188.38 |
| `RECRUITMENT REVERSED (breadth +0.23)` | 110 | 30.9% | -79,112.18 | -719.20 | +29,572.43 |
| `RECRUITMENT REVERSED (breadth +0.22)` | 106 | 31.1% | -81,350.88 | -767.46 | +28,109.38 |
| `RECRUITMENT REVERSED (breadth -0.22)` | 101 | 22.8% | -90,814.17 | -899.15 | +26,597.42 |
| `RECRUITMENT REVERSED (breadth -0.23)` | 100 | 25.0% | -56,324.86 | -563.25 | +26,814.86 |
| `RECRUITMENT REVERSED (breadth +0.24)` | 99 | 22.2% | -86,257.67 | -871.29 | +26,272.42 |
| `RECRUITMENT REVERSED (breadth -0.21)` | 98 | 29.6% | -50,832.48 | -518.70 | +26,298.23 |
| `RECRUITMENT REVERSED (breadth -0.24)` | 93 | 25.8% | -74,744.80 | -803.71 | +24,863.80 |
| `RECRUITMENT REVERSED (breadth +0.27)` | 88 | 27.3% | -88,124.76 | -1,001.42 | +23,664.26 |
| `RECRUITMENT REVERSED (breadth +0.26)` | 86 | 25.6% | -39,731.25 | -461.99 | +22,431.50 |
| `RECRUITMENT REVERSED (breadth -0.25)` | 85 | 32.9% | -62,037.30 | -729.85 | +22,072.05 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `COMPRESSION` | 42 | 1154 | 364/790 | -423,814.44 | -436,851.84 | 1 | -318,086.89 |
| `RANGE` | 42 | 879 | 283/596 | -327,858.60 | -346,172.59 | 0 | -293,267.27 |
| `DIRECTIONAL` | 42 | 726 | 228/498 | -276,378.39 | -321,721.18 | 1 | -173,912.47 |
| `UNCERTAIN` | 42 | 560 | 171/389 | -272,830.87 | -282,620.91 | 3 | -184,978.69 |
| `EXHAUSTION` | 42 | 399 | 129/270 | -115,757.63 | -128,350.65 | 0 | -68,183.08 |
| `WARMING` | 38 | 174 | 50/124 | -87,901.02 | -93,884.44 | 0 | -45,892.23 |
| `BREAKOUT` | 35 | 97 | 31/66 | +12,347.89 | -33,603.97 | 1 | +22,601.36 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 2025t, 34%W, -508,274.94, `PE`: 2127t, 36%W, -757,670.31
- **Month**: `2026-10`: 711t, 39%W, -140,901.06 (fees +206,876.06), `2026-11`: 1653t, 35%W, -525,909.70 (fees +429,007.70), `2026-12`: 1788t, 34%W, -599,134.49 (fees +467,025.24)
- **Entry IST**: `09:15-09:44`: 149t, 33%W, -86,736.03, `09:45-10:29`: 509t, 37%W, -204,659.84, `10:30-11:59`: 1088t, 35%W, -275,549.44, `12:00-13:59`: 1500t, 35%W, -350,656.24, `14:00-14:59`: 741t, 32%W, -298,829.74, `15:00+`: 165t, 39%W, -49,513.96
- **Hold sec**: `<30s`: 2208t, 22%W, -2,065,175.45, `30-119s`: 1902t, 49%W, +777,038.54, `120-599s`: 41t, 46%W, +20,431.73, `600-1799s`: 1t, 100%W, +1,759.93

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-22 `25350CE` 20.1s `TARGET` `+40,836.74`; 2026-12-22 `25300CE` 51.0s `TARGET` `+27,303.94`; 2026-12-22 `25350CE` 27.0s `TARGET` `+25,975.92`; 2026-12-22 `25300CE` 12.0s `TARGET` `+25,203.76`; 2026-12-22 `25250CE` 56.3s `TARGET` `+24,513.18`
**Losers**: 2026-12-22 `25450PE` 19.3s `RECRUITMENT REVERSED (breadth +0.32)` `-15,803.69`; 2026-12-15 `25950PE` 119.1s `STOP` `-15,438.85`; 2026-10-27 `22800PE` 55.8s `RECRUITMENT REVERSED (breadth +0.42)` `-14,281.42`; 2026-12-22 `25400PE` 20.0s `RECRUITMENT REVERSED (breadth +0.28)` `-13,601.86`; 2026-12-22 `25350CE` 18.0s `RECRUITMENT REVERSED (breadth -0.67)` `-13,456.28`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 43 | -1,492,193.06 | -1,496,116.89 | -3,923.83 | 1 | 0 | 0/0 | -1,500.72 | -5,634.42 | +1,710.59 | 0/0 | -4,684.28 |
| `failed_followthrough` | early | 21 | -626,842.85 | -626,842.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | later | 22 | -865,350.21 | -869,274.04 | -3,923.83 | 1 | 0 | 0/0 | -1,500.72 | -5,634.42 | +1,710.59 | 0/0 | -4,684.28 |
| `failed_followthrough` | strict | 30 | -1,061,719.27 | -1,065,643.10 | -3,923.83 | 1 | 0 | 0/0 | -1,500.72 | -5,634.42 | +1,710.59 | 0/0 | -4,684.28 |
| `failed_thrust` | all | 43 | -1,492,193.06 | -1,469,535.88 | +22,657.18 | -100 | 0 | 0/0 | +73,695.23 | +22,253.81 | +403.37 | 101/54 | +16,182.47 |
| `failed_thrust` | early | 21 | -626,842.85 | -639,602.21 | -12,759.36 | -29 | 0 | 0/0 | +11,361.46 | -20,604.03 | +7,844.67 | 29/26 | -15,534.08 |
| `failed_thrust` | later | 22 | -865,350.21 | -829,933.67 | +35,416.54 | -71 | 0 | 0/0 | +62,333.77 | +42,857.84 | -7,441.30 | 72/28 | +28,941.83 |
| `failed_thrust` | strict | 30 | -1,061,719.27 | -1,044,217.06 | +17,502.21 | -79 | 0 | 0/0 | +57,525.16 | +20,139.70 | -2,637.49 | 80/45 | +11,027.50 |
| `premium_refusal` | all | 43 | -1,492,193.06 | -1,477,132.55 | +15,060.51 | -48 | 0 | 0/0 | +29,431.43 | +37,539.24 | -22,478.73 | 48/15 | +12,653.91 |
| `premium_refusal` | early | 21 | -626,842.85 | -614,311.39 | +12,531.46 | -24 | 0 | 0/0 | +20,980.53 | +16,520.03 | -3,988.57 | 24/8 | +10,124.86 |
| `premium_refusal` | later | 22 | -865,350.21 | -862,821.16 | +2,529.05 | -24 | 0 | 0/0 | +8,450.90 | +21,019.21 | -18,490.16 | 24/7 | +209.63 |
| `premium_refusal` | strict | 30 | -1,061,719.27 | -1,054,630.05 | +7,089.22 | -31 | 0 | 0/0 | +15,821.73 | +27,544.54 | -20,455.32 | 31/9 | +5,265.46 |
| `spread_toll` | all | 43 | -1,492,193.06 | -1,491,710.60 | +482.46 | -1 | 0 | 0/0 | +640.16 | +359.17 | +123.29 | 1/0 | +0.00 |
| `spread_toll` | early | 21 | -626,842.85 | -626,842.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -865,350.21 | -864,867.75 | +482.46 | -1 | 0 | 0/0 | +640.16 | +359.17 | +123.29 | 1/0 | +0.00 |
| `spread_toll` | strict | 30 | -1,061,719.27 | -1,061,236.81 | +482.46 | -1 | 0 | 0/0 | +640.16 | +359.17 | +123.29 | 1/0 | +0.00 |
| `trend_conflict` | all | 43 | -1,492,193.06 | -1,402,082.37 | +90,110.69 | -251 | 1 | 0/0 | +218,030.63 | +106,655.11 | -16,544.42 | 249/139 | +66,577.34 |
| `trend_conflict` | early | 21 | -626,842.85 | -620,775.76 | +6,067.09 | -92 | 1 | 0/0 | +75,537.51 | +2,124.27 | +3,942.82 | 92/71 | -4,040.69 |
| `trend_conflict` | later | 22 | -865,350.21 | -781,306.61 | +84,043.60 | -159 | 0 | 0/0 | +142,493.12 | +104,530.84 | -20,487.24 | 157/68 | +60,510.25 |
| `trend_conflict` | strict | 30 | -1,061,719.27 | -997,476.49 | +64,242.78 | -177 | 1 | 0/0 | +150,241.14 | +81,250.24 | -17,007.46 | 175/98 | +40,709.43 |
| `unconfirmed_recovery` | all | 43 | -1,492,193.06 | -1,255,661.69 | +236,531.37 | -339 | 0 | 1/0 | +356,486.01 | +268,423.88 | -31,892.51 | 339/137 | +186,469.19 |
| `unconfirmed_recovery` | early | 21 | -626,842.85 | -549,727.22 | +77,115.63 | -141 | 0 | 0/0 | +144,826.26 | +83,481.92 | -6,366.29 | 141/69 | +63,197.14 |
| `unconfirmed_recovery` | later | 22 | -865,350.21 | -705,934.47 | +159,415.74 | -198 | 0 | 1/0 | +211,659.75 | +184,941.96 | -25,526.22 | 198/68 | +109,353.56 |
| `unconfirmed_recovery` | strict | 30 | -1,061,719.27 | -880,075.05 | +181,644.22 | -246 | 0 | 1/0 | +258,883.26 | +208,232.69 | -26,588.47 | 246/97 | +131,582.04 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `1836` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`869`** (of which `≥+5%`: **`13`**, `≥+10%`: **`1`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`8`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 109 | +18,138.25 | +26,185.25 | pnl_rs(gross) |
| 2026-12-17 | 111 | -5,346.25 | +4,660.50 | pnl_rs(gross) |
| 2026-12-18 | 93 | +10,247.25 | +17,273.75 | pnl_rs(gross) |
| 2026-12-21 | 93 | +27,735.50 | +35,522.50 | pnl_rs(gross) |
| 2026-12-22 | 93 | +69,803.50 | +116,909.00 | pnl_rs(gross) |
| 2026-12-23 | 79 | -25,106.25 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 94 | -10,351.25 | +2,996.50 | pnl_rs(gross) |
| 2026-12-28 | 90 | +5,362.50 | +10,179.00 | pnl_rs(gross) |

### 2026-12-28 Trades (90 closes, day close `+5,362.50`, closed peak `+10,179.00`, metric `pnl_rs(gross)`)
- 09:26:31→09:26:37 `NIFTY|OPT|2026-12-29|25350|PE` 147.10→145.60 | peak `+0.30 pts (+0.2%)` worst `-3.0` | `RECRUITMENT REVERSED (breadth +0.35)` | **-975.00**
- 09:29:55→09:30:15 `NIFTY|OPT|2026-12-29|25300|PE` 126.85→122.35 | peak `+1.50 pts (+1.2%)` worst `-4.5` | `RECRUITMENT REVERSED (breadth +0.36)` | **-3,510.00**
- 09:33:11→09:33:24 `NIFTY|OPT|2026-12-29|25150|CE` 144.20→141.25 | peak `+0.00 pts (+0.0%)` worst `-4.25` | `RECRUITMENT REVERSED (breadth -0.23)` | **-1,917.50**
- 09:39:58→09:40:20 `NIFTY|OPT|2026-12-29|25300|PE` 124.00→128.35 | peak `+6.65 pts (+5.4%)` worst `-1.0999999999999943` | `TARGET` | **+3,110.25**
- 09:43:11→09:43:54 `NIFTY|OPT|2026-12-29|25200|CE` 121.95→122.05 | peak `+3.30 pts (+2.7%)` worst `-0.5` | `RECRUITMENT REVERSED (breadth -0.48)` | **+78.00**
- 09:49:57→09:50:07 `NIFTY|OPT|2026-12-29|25200|CE` 117.00→116.50 | peak `+0.00 pts (+0.0%)` worst `-3.549999999999997` | `RECRUITMENT REVERSED (breadth -0.28)` | **-390.00**
- 09:51:32→09:51:46 `NIFTY|OPT|2026-12-29|25200|CE` 122.05→119.10 | peak `+1.40 pts (+1.1%)` worst `-3.8499999999999943` | `RECRUITMENT REVERSED (breadth -0.20)` | **-2,301.00**
- 10:00:06→10:00:17 `NIFTY|OPT|2026-12-29|25300|PE` 126.70→120.00 | peak `+0.00 pts (+0.0%)` worst `-6.700000000000003` | `RECRUITMENT REVERSED (breadth +0.62)` | **-4,790.50**
- 10:08:24→10:08:52 `NIFTY|OPT|2026-12-29|25150|CE` 117.85→116.20 | peak `+0.45 pts (+0.4%)` worst `-2.8499999999999943` | `RECRUITMENT REVERSED (breadth -0.26)` | **-1,179.75**
- 10:10:00→10:10:58 `NIFTY|OPT|2026-12-29|25300|PE` 131.10→134.05 | peak `+3.90 pts (+3.0%)` worst `-1.4000000000000057` | `RECRUITMENT REVERSED (breadth +0.23)` | **+1,917.50**
- 10:25:46→10:26:08 `NIFTY|OPT|2026-12-29|25400|PE` 114.55→111.90 | peak `+1.05 pts (+0.9%)` worst `-3.1499999999999915` | `RECRUITMENT REVERSED (breadth +0.68)` | **-2,067.00**
- 10:28:33→10:28:53 `NIFTY|OPT|2026-12-29|25250|CE` 139.65→143.00 | peak `+3.35 pts (+2.4%)` worst `-2.1500000000000057` | `RECRUITMENT REVERSED (breadth -0.21)` | **+1,959.75**
- 10:36:09→10:36:38 `NIFTY|OPT|2026-12-29|25300|CE` 121.70→114.10 | peak `+1.70 pts (+1.4%)` worst `-7.6000000000000085` | `RECRUITMENT REVERSED (breadth -0.27)` | **-5,434.00**
- 10:38:42→10:39:22 `NIFTY|OPT|2026-12-29|25300|CE` 122.60→118.55 | peak `+0.75 pts (+0.6%)` worst `-6.199999999999989` | `RECRUITMENT REVERSED (breadth -0.69)` | **-2,632.50**
- 10:41:03→10:41:20 `NIFTY|OPT|2026-12-29|25450|PE` 130.85→131.40 | peak `+2.35 pts (+1.8%)` worst `0.0` | `RECRUITMENT REVERSED (breadth +0.50)` | **+321.75**
- ... (75 more trades on 28 Dec omitted for dossier brevity)
