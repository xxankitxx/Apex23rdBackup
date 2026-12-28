# Agent 016 Evidence Dossier — `conductor_alpha`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Alpha admission
- **Code pointer**: `apex/engine/conductor.py AdaptiveConductor._summit_admit and apex/engine/summit.py ALPHA_RULES`
- **Exact mechanic (Doc 209/choices)**: Alpha has the six original rules including iv_line and lacks the Summit late sale. Policy tag alpha.
- **Prior candidate hypothesis (treat as unverified)**: Test the IV line against the same fixed-strike surface relative to prior intraday volatility. | Risk: Sparse early observations can make an extreme look ordinary. | Check: Reject if the changed volatility decisions lose net after downstream slot effects.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `20 of 37`, losing days `4 of 7`, avg `+0.50`, ex-best2 `-2.49`, cause: Breakout (-24 %); best day carries it, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +831,709.91 | +931,277.75 | +99,567.84 | +18,482.44 | +1,075.95 | 23/21/1 | +432,126.07 | -184,301.50 | 302 (172/130/0, 43.0%) | 26 | 108/256 | 2026-11-17 (+204,392.75) / 2026-12-22 (-52,093.19) |
| Early 22d (≤20 Nov) | 22 | +747,445.27 | +805,668.50 | +58,223.23 | +33,974.79 | +12,370.49 | 14/8/0 | +347,861.43 | -39,388.84 | 166 (104/62/0, 37.3%) | 14 | 56/143 | 2026-11-17 (+204,392.75) / 2026-11-03 (-30,403.94) |
| Later 23d (≥23 Nov) | 23 | +84,264.64 | +125,609.25 | +41,344.61 | +3,663.68 | -2,335.75 | 9/13/1 | -89,933.51 | -184,301.50 | 136 (68/68/0, 50.0%) | 12 | 52/113 | 2026-12-01 (+90,949.09) / 2026-12-22 (-52,093.19) |
| 21–24 Dec | 4 | -67,628.72 | -61,701.25 | +5,927.47 | -16,907.18 | -10,401.56 | 1/3/0 | -72,392.39 | -72,896.30 | 25 (10/15/0, 60.0%) | 2 | 14/13 | 2026-12-24 (+5,267.58) / 2026-12-22 (-52,093.19) |
| Strict whole | 32 | +358,158.62 | +418,720.25 | +60,561.63 | +11,192.46 | -1,643.83 | 13/18/1 | +62,816.78 | -165,504.01 | 197 (103/94/0, 47.7%) | 19 | 78/160 | 2026-11-17 (+204,392.75) / 2026-12-22 (-52,093.19) |
- Defective 19 Oct (excluded above): `+97,520.28`, closes `14`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 64, 'touch/sweep': 68, 'sweep/sweep': 108, 'touch/touch': 62}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+931,277.75` → after-fee `+831,709.91` (fees `+99,567.84`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+18,482.44` vs `conductor` `+13,614.08`, vs `futures_only` `+15,391.26`, vs `random_entry` `+22,349.51`
- Daily Pearson corr: vs `conductor` `0.274`, vs `futures_only` `0.360`, vs `random_entry` `-0.245`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_rg` (74.1%, 275/302 vs 344), `conductor_four` (74.1%, 275/302 vs 344), `conductor_fl` (72.5%, 274/302 vs 350), `conductor_cy` (71.8%, 268/302 vs 339), `conductor_cxe` (69.3%, 262/302 vs 338), `conductor_c9s` (66.0%, 256/302 vs 342)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 50 | 16.0% | -227,170.97 | -4,543.42 | +14,481.22 |
| `COUNCIL BE_LOCK` | 40 | 100.0% | +179,174.96 | +4,479.37 | +16,569.29 |
| `COUNCIL STALL_LOCK` | 38 | 100.0% | +235,588.40 | +6,199.69 | +10,969.60 |
| `COUNCIL SL` | 29 | 0.0% | -690,059.42 | -23,795.15 | +10,897.17 |
| `TIME (max hold 30 min)` | 18 | 55.6% | +37,969.60 | +2,109.42 | +5,209.90 |
| `COUNCIL STALL` | 14 | 50.0% | -7,640.11 | -545.72 | +3,967.61 |
| `COUNCIL TIME` | 7 | 100.0% | +292,948.08 | +41,849.73 | +3,975.17 |
| `COUNCIL TP` | 7 | 100.0% | +557,689.78 | +79,669.97 | +3,656.72 |
| `STOP (premium -10.1 %)` | 6 | 0.0% | -58,434.06 | -9,739.01 | +1,507.06 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +81,876.19 | +16,375.24 | +1,453.81 |
| `TARGET (premium +20.2 %)` | 5 | 100.0% | +96,205.31 | +19,241.06 | +1,616.44 |
| `STOP (premium -10.2 %)` | 4 | 0.0% | -41,481.41 | -10,370.35 | +1,028.66 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 39 | 103 | 62/41 | +485,350.03 | +299,352.14 | 8 | +248,767.00 |
| `COMPRESSION` | 28 | 50 | 26/24 | +69,786.95 | -26,797.32 | 4 | -92,585.63 |
| `RANGE` | 28 | 47 | 28/19 | +117,829.13 | +7,957.03 | 4 | +155,027.82 |
| `UNCERTAIN` | 21 | 40 | 20/20 | -41,807.02 | -80,255.34 | 5 | +13,125.80 |
| `WARMING` | 26 | 37 | 24/13 | +230,665.24 | +117,122.31 | 3 | +80,383.66 |
| `BREAKOUT` | 9 | 11 | 5/6 | -29,282.59 | -113,304.66 | 1 | -44,889.55 |
| `EXHAUSTION` | 8 | 8 | 3/5 | -12,996.55 | -32,199.03 | 1 | -13,835.20 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 144t, 62%W, +548,115.47, `PE`: 158t, 52%W, +283,594.44
- **Month**: `2026-10`: 73t, 56%W, +225,544.80 (fees +26,050.70), `2026-11`: 126t, 66%W, +613,122.32 (fees +42,379.93), `2026-12`: 103t, 47%W, -6,957.21 (fees +31,137.21)
- **Entry IST**: `09:15-09:44`: 57t, 63%W, +312,861.34, `09:45-10:29`: 62t, 47%W, +15,745.04, `10:30-11:59`: 66t, 55%W, +40,684.80, `12:00-13:59`: 88t, 62%W, +533,744.52, `14:00-14:59`: 29t, 55%W, -71,325.79
- **Hold sec**: `<30s`: 4t, 75%W, +8,701.64, `30-119s`: 28t, 29%W, -280,715.05, `120-599s`: 127t, 55%W, +192,047.98, `600-1799s`: 110t, 64%W, +792,862.50, `>=1800s`: 33t, 64%W, +118,812.84

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-09 `25000PE` 409.0s `COUNCIL TP` `+121,766.45`; 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-09 `24900CE` 235.0s `COUNCIL TP` `+84,022.07`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+80,253.28`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+79,913.51`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-66,531.73`; 2026-11-09 `24900CE` 194.0s `COUNCIL SL` `-55,125.75`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-44,707.90`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-08 `26000CE` 34.0s `COUNCIL SL` `-33,093.86`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +819,545.19 | +761,196.17 | -58,349.02 | 12 | -2 | 0/0 | -57,730.32 | -12,138.12 | -46,210.90 | 0/0 | -83,026.01 |
| `failed_followthrough` | early | 22 | +747,445.27 | +670,316.53 | -77,128.74 | 8 | -1 | 0/0 | -75,539.15 | -18,700.25 | -58,428.49 | 0/0 | -94,207.12 |
| `failed_followthrough` | later | 22 | +72,099.92 | +90,879.64 | +18,779.72 | 4 | -1 | 0/0 | +17,808.83 | +6,562.13 | +12,217.59 | 0/0 | -5,897.27 |
| `failed_followthrough` | strict | 31 | +345,993.90 | +276,719.26 | -69,274.64 | 9 | -1 | 0/0 | -68,434.99 | -17,626.58 | -51,648.06 | 0/0 | -93,951.63 |
| `failed_thrust` | all | 44 | +819,545.19 | +714,783.53 | -104,761.66 | -10 | 1 | 2/0 | -91,748.12 | -103,689.14 | -1,072.52 | 10/11 | -118,604.16 |
| `failed_thrust` | early | 22 | +747,445.27 | +715,100.37 | -32,344.90 | -6 | 2 | 1/0 | -25,947.96 | -31,744.62 | -600.28 | 6/6 | -46,187.40 |
| `failed_thrust` | later | 22 | +72,099.92 | -316.84 | -72,416.76 | -4 | -1 | 1/0 | -65,800.16 | -71,944.52 | -472.24 | 4/5 | -82,814.57 |
| `failed_thrust` | strict | 31 | +345,993.90 | +247,312.44 | -98,681.46 | -7 | 0 | 2/0 | -88,367.31 | -96,627.67 | -2,053.79 | 7/9 | -109,463.46 |
| `premium_refusal` | all | 44 | +819,545.19 | +787,796.10 | -31,749.09 | 0 | 1 | 0/0 | -30,154.69 | -32,945.16 | +1,196.07 | 0/2 | -31,749.09 |
| `premium_refusal` | early | 22 | +747,445.27 | +715,696.18 | -31,749.09 | 0 | 1 | 0/0 | -30,154.69 | -32,945.16 | +1,196.07 | 0/2 | -31,749.09 |
| `premium_refusal` | later | 22 | +72,099.92 | +72,099.92 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +345,993.90 | +345,993.90 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +819,545.19 | +819,545.19 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +747,445.27 | +747,445.27 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | +72,099.92 | +72,099.92 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +345,993.90 | +345,993.90 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +819,545.19 | +812,592.74 | -6,952.45 | -27 | -2 | 0/0 | +18,092.83 | +19,444.58 | -26,397.03 | 27/22 | -25,451.09 |
| `trend_conflict` | early | 22 | +747,445.27 | +735,701.76 | -11,743.51 | -14 | -2 | 0/0 | +710.70 | +10,270.19 | -22,013.70 | 14/11 | -29,209.16 |
| `trend_conflict` | later | 22 | +72,099.92 | +76,890.98 | +4,791.06 | -13 | 0 | 0/0 | +17,382.13 | +9,174.39 | -4,383.33 | 13/11 | -13,707.58 |
| `trend_conflict` | strict | 31 | +345,993.90 | +381,793.55 | +35,799.65 | -19 | -1 | 0/0 | +50,773.09 | +31,519.43 | +4,280.22 | 19/13 | +17,301.01 |
| `unconfirmed_recovery` | all | 44 | +819,545.19 | +541,476.78 | -278,068.41 | -23 | 4 | 2/0 | -241,773.76 | -271,530.65 | -6,537.76 | 23/38 | -304,225.62 |
| `unconfirmed_recovery` | early | 22 | +747,445.27 | +595,146.50 | -152,298.77 | -15 | 2 | 0/0 | -130,043.54 | -129,344.41 | -22,954.36 | 15/22 | -178,455.98 |
| `unconfirmed_recovery` | later | 22 | +72,099.92 | -53,669.72 | -125,769.64 | -8 | 2 | 2/0 | -111,730.22 | -142,186.24 | +16,416.60 | 8/16 | -136,388.04 |
| `unconfirmed_recovery` | strict | 31 | +345,993.90 | +199,722.48 | -146,271.42 | -16 | 2 | 2/0 | -125,508.72 | -169,882.30 | +23,610.88 | 16/22 | -172,428.63 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `39` across `8` active days
- Trades with positive `peak_pts > 0` that ended negative: **`20`** (of which `≥+5%`: **`9`**, `≥+10%`: **`2`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`2`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | -16,773.25 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 3 | -28,203.50 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 4 | +14,855.75 | +14,855.75 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 12 | -17,702.75 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 6 | -16,774.95 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +19,258.81 | +29,737.73 | net_rs |
| 2026-12-28 | 2 | -19,246.26 | +221.98 | net_rs |

### 2026-12-28 Trades (2 closes, day close `-19,246.26`, closed peak `+221.98`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
