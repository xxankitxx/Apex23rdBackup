# Agent 114 Evidence Dossier — `p05_adaptive`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Intraday calibration
- **Code pointer**: `apex/engine/pred.py Pred._mature and Pred._signals and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: Completed 300-second outcomes adjust the forecast edge used by this twin. Signal key p05_adaptive.
- **Prior candidate hypothesis (treat as unverified)**: Shrink each intraday adjustment toward the frozen edge according to the count of non-overlapping matured outcomes. | Risk: Excess shrinkage can hide a real regime shift. | Check: Reject if the later-date probability error or paid net worsens versus both frozen and unshrunk scores.
- **Doc 207/210 selected rule**: `unconfirmed_recovery` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `916 of 1589`, losing days `23 of 30`, avg `-0.34`, ex-best2 `-0.36`, cause: sold on jumps in its own correction table (695 sales, books25dec 17); costs, prior label: `Fixed 24 Dec, judge from 28 Dec`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -451,974.44 | -52,516.75 | +399,457.69 | -10,043.88 | -7,248.20 | 12/28/5 | -517,568.39 | -481,443.67 | 1448 (724/717/7, 49.5%) | 0 | 0/0 | 2026-12-09 (+36,124.72) / 2026-12-17 (-49,519.22) |
| Early 22d (≤20 Nov) | 22 | -163,222.12 | -9,018.75 | +154,203.37 | -7,419.19 | -5,480.41 | 6/12/4 | -206,282.07 | -192,691.35 | 544 (267/271/6, 49.8%) | 0 | 0/0 | 2026-10-27 (+29,469.23) / 2026-11-09 (-47,476.15) |
| Later 23d (≥23 Nov) | 23 | -288,752.32 | -43,498.00 | +245,254.32 | -12,554.45 | -16,128.06 | 6/16/1 | -350,440.26 | -288,752.32 | 904 (457/446/1, 49.3%) | 0 | 0/0 | 2026-12-09 (+36,124.72) / 2026-12-17 (-49,519.22) |
| 21–24 Dec | 4 | -108,735.58 | -72,315.75 | +36,419.83 | -27,183.90 | -29,222.79 | 0/4/0 | -69,577.07 | -108,735.58 | 136 (67/69/0, 50.7%) | 0 | 0/0 | 2026-12-24 (-15,286.67) / 2026-12-23 (-35,003.34) |
| Strict whole | 32 | -412,264.09 | -95,936.75 | +316,327.34 | -12,883.25 | -12,219.32 | 8/21/3 | -454,897.64 | -412,264.09 | 1160 (574/581/5, 50.1%) | 0 | 0/0 | 2026-12-04 (+25,563.22) / 2026-12-17 (-49,519.22) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `6`, gap trades: `42`; fill-basis counts: `{'source/source': 1448}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-52,516.75` → after-fee `-451,974.44` (fees `+399,457.69`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-10,043.88` vs `conductor` `-14,912.24`, vs `futures_only` `-13,135.06`, vs `random_entry` `-6,176.81`
- Daily Pearson corr: vs `conductor` `-0.023`, vs `futures_only` `0.165`, vs `random_entry` `0.006`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP (premium)` | 410 | 0.0% | -2,297,779.72 | -5,604.34 | +110,373.72 |
| `TARGET (premium)` | 353 | 100.0% | +1,882,354.12 | +5,332.45 | +100,581.38 |
| `HOLD-LIMIT` | 109 | 40.4% | -34,605.46 | -317.48 | +28,872.46 |
| `FORECAST GONE (edge -0.059 below -0.058)` | 38 | 57.9% | +6,430.25 | +169.22 | +10,466.50 |
| `FORECAST GONE (edge -0.058 below -0.058)` | 36 | 44.4% | +7,836.57 | +217.68 | +9,996.18 |
| `FORECAST GONE (edge -0.060 below -0.058)` | 33 | 42.4% | +8,274.87 | +250.75 | +8,950.13 |
| `FORECAST GONE (edge -0.062 below -0.058)` | 32 | 53.1% | -3,218.60 | -100.58 | +8,795.60 |
| `FORECAST GONE (edge -0.063 below -0.058)` | 28 | 50.0% | -7,012.46 | -250.45 | +7,724.21 |
| `FORECAST GONE (edge -0.061 below -0.058)` | 27 | 48.1% | +1,785.94 | +66.15 | +7,424.56 |
| `FORECAST GONE (edge -0.064 below -0.058)` | 24 | 79.2% | +32,600.75 | +1,358.36 | +6,171.75 |
| `FORECAST GONE (edge -0.066 below -0.058)` | 19 | 57.9% | +763.98 | +40.21 | +5,073.02 |
| `FORECAST GONE (edge -0.069 below -0.058)` | 19 | 57.9% | +7,914.03 | +416.53 | +5,024.22 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 38 | 344 | 148/196 | -262,610.75 | -273,515.36 | 0 | -217,141.18 |
| `COMPRESSION` | 39 | 313 | 146/167 | -77,360.18 | -107,010.02 | 0 | -81,593.35 |
| `DIRECTIONAL` | 38 | 308 | 134/174 | -122,893.49 | -137,531.56 | 0 | -101,039.89 |
| `UNCERTAIN` | 36 | 211 | 95/116 | -156,143.78 | -165,848.87 | 0 | -156,669.71 |
| `EXHAUSTION` | 32 | 131 | 58/73 | -28,775.80 | -43,977.34 | 0 | +7,977.73 |
| `BREAKOUT` | 19 | 45 | 21/24 | -1,243.12 | -9,620.01 | 0 | -6,735.93 |
| `WARMING` | 14 | 25 | 12/13 | -5,151.16 | -11,554.48 | 0 | +658.45 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 1157t, 48%W, -231,225.51, `PE`: 291t, 42%W, -220,748.93
- **Month**: `2026-10`: 121t, 46%W, -5,074.77 (fees +35,852.27), `2026-11`: 562t, 47%W, -231,031.43 (fees +155,442.93), `2026-12`: 765t, 47%W, -215,868.24 (fees +208,162.49)
- **Entry IST**: `09:15-09:44`: 188t, 49%W, -38,084.47, `09:45-10:29`: 245t, 44%W, -60,715.97, `10:30-11:59`: 366t, 47%W, -135,461.15, `12:00-13:59`: 414t, 46%W, -227,437.16, `14:00-14:59`: 188t, 49%W, +2,538.63, `15:00+`: 47t, 51%W, +7,185.68
- **Hold sec**: `<30s`: 430t, 51%W, -31,907.19, `30-119s`: 605t, 45%W, -293,316.06, `120-599s`: 413t, 46%W, -126,751.19

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22650CE` 9.0s `TARGET (premium)` `+17,084.64`; 2026-12-15 `25900CE` 4.0s `TARGET (premium)` `+13,408.64`; 2026-11-03 `23650CE` 6.2s `TARGET (premium)` `+13,153.34`; 2026-11-17 `25350CE` 6.3s `TARGET (premium)` `+12,855.46`; 2026-12-07 `25700CE` 171.3s `TARGET (premium)` `+12,648.37`
**Losers**: 2026-11-03 `23600CE` 44.0s `STOP (premium)` `-13,593.15`; 2026-11-17 `25450CE` 16.9s `STOP (premium)` `-11,183.47`; 2026-11-17 `25550PE` 14.1s `STOP (premium)` `-11,067.00`; 2026-11-03 `23650CE` 228.1s `STOP (premium)` `-10,221.57`; 2026-11-17 `25450CE` 54.4s `STOP (premium)` `-10,098.40`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -654,178.28 | -639,521.03 | +14,657.25 | 7 | 0 | 0/0 | +12,672.58 | +11,061.20 | +3,596.05 | 0/0 | +7,263.65 |
| `failed_followthrough` | early | 22 | -260,348.81 | -258,816.13 | +1,532.68 | 2 | -1 | 0/0 | +1,080.21 | -557.96 | +2,090.64 | 0/0 | -2,016.67 |
| `failed_followthrough` | later | 22 | -393,829.47 | -380,704.90 | +13,124.57 | 5 | 1 | 0/0 | +11,592.37 | +11,619.16 | +1,505.41 | 0/0 | +5,730.97 |
| `failed_followthrough` | strict | 31 | -554,543.88 | -553,702.92 | +840.96 | 7 | 1 | 0/0 | +525.48 | +2,024.09 | -1,183.13 | 0/0 | -2,708.39 |
| `failed_thrust` | all | 44 | -654,178.28 | -573,077.61 | +81,100.67 | -124 | 0 | 0/0 | +171,753.52 | +78,671.01 | +2,429.66 | 125/99 | +67,215.20 |
| `failed_thrust` | early | 22 | -260,348.81 | -238,283.20 | +22,065.61 | -42 | 0 | 0/0 | +60,161.42 | +22,518.92 | -453.31 | 42/37 | +13,038.18 |
| `failed_thrust` | later | 22 | -393,829.47 | -334,794.41 | +59,035.06 | -82 | 0 | 0/0 | +111,592.10 | +56,152.09 | +2,882.97 | 83/62 | +45,149.59 |
| `failed_thrust` | strict | 31 | -554,543.88 | -462,089.16 | +92,454.72 | -102 | 0 | 0/0 | +155,121.35 | +104,630.08 | -12,175.36 | 102/72 | +78,569.25 |
| `premium_refusal` | all | 44 | -654,178.28 | -632,816.45 | +21,361.83 | -24 | 0 | 0/0 | +39,863.09 | +20,250.79 | +1,111.04 | 24/18 | +15,079.06 |
| `premium_refusal` | early | 22 | -260,348.81 | -248,963.85 | +11,384.96 | -13 | 0 | 0/0 | +20,970.12 | +14,654.65 | -3,269.69 | 13/6 | +5,102.19 |
| `premium_refusal` | later | 22 | -393,829.47 | -383,852.60 | +9,976.87 | -11 | 0 | 0/0 | +18,892.97 | +5,596.14 | +4,380.73 | 11/12 | +5,694.10 |
| `premium_refusal` | strict | 31 | -554,543.88 | -540,842.20 | +13,701.68 | -19 | 0 | 0/0 | +28,778.59 | +13,720.22 | -18.54 | 19/16 | +9,418.91 |
| `spread_toll` | all | 44 | -654,178.28 | -654,178.28 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -260,348.81 | -260,348.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -393,829.47 | -393,829.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -554,543.88 | -554,543.88 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -654,178.28 | -657,534.58 | -3,356.30 | -97 | 2 | 0/0 | +83,593.53 | -13,524.02 | +10,167.72 | 98/101 | -18,467.01 |
| `trend_conflict` | early | 22 | -260,348.81 | -262,198.04 | -1,849.23 | -32 | 0 | 0/0 | +24,946.51 | -1,666.26 | -182.97 | 32/33 | -16,959.94 |
| `trend_conflict` | later | 22 | -393,829.47 | -395,336.54 | -1,507.07 | -65 | 2 | 0/0 | +58,647.02 | -11,857.76 | +10,350.69 | 66/68 | -15,255.44 |
| `trend_conflict` | strict | 31 | -554,543.88 | -549,579.23 | +4,964.65 | -82 | 2 | 0/0 | +73,975.97 | +202.80 | +4,761.85 | 82/82 | -8,783.72 |
| `unconfirmed_recovery` | all | 44 | -654,178.28 | -563,651.43 | +90,526.85 | -173 | 0 | 0/0 | +228,231.77 | +95,966.36 | -5,439.51 | 173/157 | +66,475.87 |
| `unconfirmed_recovery` | early | 22 | -260,348.81 | -234,609.86 | +25,738.95 | -70 | 0 | 0/0 | +83,923.68 | +28,390.85 | -2,651.90 | 70/67 | +1,687.97 |
| `unconfirmed_recovery` | later | 22 | -393,829.47 | -329,041.57 | +64,787.90 | -103 | 0 | 0/0 | +144,308.09 | +67,575.51 | -2,787.61 | 103/90 | +48,377.73 |
| `unconfirmed_recovery` | strict | 31 | -554,543.88 | -468,543.36 | +86,000.52 | -143 | 0 | 0/0 | +196,184.94 | +89,862.47 | -3,861.95 | 143/126 | +69,590.35 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `1101` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`396`** (of which `≥+5%`: **`1`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`8`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 23 | +12,883.00 | +19,864.00 | pnl_rs(gross) |
| 2026-12-17 | 51 | -29,581.50 | +2,392.00 | pnl_rs(gross) |
| 2026-12-18 | 76 | +39,669.50 | +55,688.75 | pnl_rs(gross) |
| 2026-12-21 | 31 | -24,768.25 | +6,175.00 | pnl_rs(gross) |
| 2026-12-22 | 60 | -5,486.00 | +10,783.50 | pnl_rs(gross) |
| 2026-12-23 | 43 | -29,844.75 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 64 | +10,471.50 | +11,037.00 | pnl_rs(gross) |
| 2026-12-28 | 83 | -37,752.00 | +8,781.50 | pnl_rs(gross) |

### 2026-12-28 Trades (83 closes, day close `-37,752.00`, closed peak `+8,781.50`, metric `pnl_rs(gross)`)
- 09:25:01→09:25:23 `NIFTY|OPT|2026-12-29|25350|PE` 150.70→141.95 | peak `+6.70 pts (+4.4%)` worst `-8.75` | `STOP (premium)` | **-5,687.50**
- 09:26:49→09:27:51 `NIFTY|OPT|2026-12-29|25350|PE` 141.40→148.95 | peak `+7.55 pts (+5.3%)` worst `-1.5500000000000114` | `TARGET (premium)` | **+4,907.50**
- 09:29:04→09:29:46 `NIFTY|OPT|2026-12-29|25350|PE` 154.00→161.20 | peak `+7.40 pts (+4.8%)` worst `-3.1999999999999886` | `FORECAST GONE (edge -0.072 below -0.058)` | **+4,212.00**
- 09:31:16→09:31:32 `NIFTY|OPT|2026-12-29|25150|CE` 136.30→138.95 | peak `+2.65 pts (+1.9%)` worst `-3.9000000000000057` | `FORECAST GONE (edge -0.078 below -0.058)` | **+1,894.75**
- 09:33:20→09:33:47 `NIFTY|OPT|2026-12-29|25300|PE` 123.65→124.65 | peak `+1.25 pts (+1.0%)` worst `-3.200000000000003` | `FORECAST GONE (edge -0.074 below -0.058)` | **+845.00**
- 09:35:27→09:35:34 `NIFTY|OPT|2026-12-29|25350|PE` 136.60→140.25 | peak `+3.65 pts (+2.7%)` worst `0.0` | `FORECAST GONE (edge -0.101 below -0.058)` | **+2,609.75**
- 09:37:29→09:38:04 `NIFTY|OPT|2026-12-29|25350|PE` 133.40→132.15 | peak `+5.30 pts (+4.0%)` worst `-4.450000000000017` | `FORECAST GONE (edge -0.076 below -0.058)` | **-975.00**
- 09:39:30→09:39:36 `NIFTY|OPT|2026-12-29|25150|CE` 146.65→135.90 | peak `+0.10 pts (+0.1%)` worst `-11.0` | `STOP (premium)` | **-7,686.25**
- 09:42:00→09:43:07 `NIFTY|OPT|2026-12-29|25200|CE` 117.80→121.10 | peak `+5.50 pts (+4.7%)` worst `-3.8499999999999943` | `FORECAST GONE (edge -0.133 below -0.058)` | **+2,788.50**
- 09:44:07→09:44:44 `NIFTY|OPT|2026-12-29|25350|PE` 136.50→138.00 | peak `+4.30 pts (+3.2%)` worst `-2.6999999999999886` | `FORECAST GONE (edge -0.061 below -0.058)` | **+1,072.50**
- 09:50:21→09:51:19 `NIFTY|OPT|2026-12-29|25200|CE` 119.70→123.45 | peak `+5.55 pts (+4.6%)` worst `-6.6000000000000085` | `FORECAST GONE (edge -0.064 below -0.058)` | **+3,168.75**
- 09:52:26→09:52:45 `NIFTY|OPT|2026-12-29|25350|PE` 124.40→125.70 | peak `+1.65 pts (+1.3%)` worst `-3.9000000000000057` | `FORECAST GONE (edge -0.077 below -0.058)` | **+1,098.50**
- 09:54:49→09:56:33 `NIFTY|OPT|2026-12-29|25150|CE` 142.00→134.30 | peak `+3.70 pts (+2.6%)` worst `-7.699999999999989` | `STOP (premium)` | **-5,505.50**
- 09:58:29→09:59:15 `NIFTY|OPT|2026-12-29|25150|CE` 132.30→132.85 | peak `+1.25 pts (+0.9%)` worst `-3.75` | `FORECAST GONE (edge -0.060 below -0.058)` | **+393.25**
- 10:06:20→10:07:17 `NIFTY|OPT|2026-12-29|25300|PE` 131.95→131.00 | peak `+2.75 pts (+2.1%)` worst `-4.449999999999989` | `FORECAST GONE (edge -0.066 below -0.058)` | **-741.00**
- ... (68 more trades on 28 Dec omitted for dossier brevity)
