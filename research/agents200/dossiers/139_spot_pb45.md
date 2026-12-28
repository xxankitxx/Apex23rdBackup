# Agent 139 Evidence Dossier — `spot_pb45`

- **Cluster**: `06_spot_family`
- **Family**: Impulse pullback
- **Code pointer**: `apex/engine/paper.py evaluate_pullback`
- **Exact mechanic (Doc 209/choices)**: The 45-minute impulse must span at least 60 points. The retracement zone is 50% to 78%.
- **Prior candidate hypothesis (treat as unverified)**: Record whether the premium bid has already bottomed inside the zone. Test buying the first higher bid low while spot is still inside it. | Risk: A V-shaped bounce can leave the zone first. | Check: Reject if the average paid premium saving does not cover missed bounce profits and extra requotes.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `49 of 99`, losing days `20 of 29`, avg `-1.95`, ex-best2 `-2.97`, cause: Stop is an index level: 42 stops averaged -19.2 % against 46 locks at +12.2 %; an ordinary bad stretch for this book, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -198,890.14 | -153,952.50 | +44,937.64 | -4,419.78 | -9,139.91 | 17/27/1 | -338,912.86 | -270,074.21 | 166 (84/82/0, 49.4%) | 0 | 0/0 | 2026-11-25 (+72,276.86) / 2026-10-27 (-90,848.90) |
| Early 22d (≤20 Nov) | 22 | -78,772.07 | -56,238.00 | +22,534.07 | -3,580.55 | -9,000.80 | 9/13/0 | -200,627.53 | -174,887.92 | 82 (43/39/0, 47.6%) | 0 | 0/0 | 2026-10-23 (+67,745.86) / 2026-10-27 (-90,848.90) |
| Later 23d (≥23 Nov) | 23 | -120,118.07 | -97,714.50 | +22,403.57 | -5,222.52 | -13,376.47 | 8/14/1 | -248,754.16 | -237,133.96 | 84 (41/43/0, 51.2%) | 0 | 0/0 | 2026-11-25 (+72,276.86) / 2026-12-01 (-63,617.87) |
| 21–24 Dec | 4 | +3,897.12 | +7,218.25 | +3,321.13 | +974.28 | +3,362.36 | 2/2/0 | -52,635.35 | -52,635.35 | 12 (6/6/0, 50.0%) | 0 | 0/0 | 2026-12-22 (+46,548.53) / 2026-12-23 (-49,376.13) |
| Strict whole | 32 | -165,773.57 | -133,880.50 | +31,893.07 | -5,180.42 | -12,733.65 | 11/20/1 | -294,409.66 | -227,039.51 | 120 (61/59/0, 49.2%) | 0 | 0/0 | 2026-11-25 (+72,276.86) / 2026-12-01 (-63,617.87) |
- Defective 19 Oct (excluded above): `+9,222.79`, closes `4`
- Stale exits: `0`, gap trades: `67`; fill-basis counts: `{'source/source': 166}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-153,952.50` → after-fee `-198,890.14` (fees `+44,937.64`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-4,419.78` vs `conductor` `-9,288.14`, vs `futures_only` `-7,510.96`, vs `random_entry` `-552.71`
- Daily Pearson corr: vs `conductor` `0.155`, vs `futures_only` `-0.155`, vs `random_entry` `0.262`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `edge_gate_only` (43.7%, 87/166 vs 120), `edge_gate_trail` (42.2%, 87/166 vs 127), `apex_edge` (42.2%, 86/166 vs 124), `spot_dual` (36.6%, 129/166 vs 315), `conductor_pl` (36.0%, 85/166 vs 155), `conductor_pf` (34.0%, 85/166 vs 169)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TIME (15:00 book flatten)` | 15 | 46.7% | +1,739.38 | +115.96 | +4,302.37 |
| `STOP (impulse origin 25732.2)` | 2 | 0.0% | -25,967.01 | -12,983.51 | +464.26 |
| `STOP (impulse origin 22988.0)` | 1 | 0.0% | -15,321.33 | -15,321.33 | +238.08 |
| `TARGET (22791.8) (locked +18 % at 11:19:20)` | 1 | 100.0% | +50,963.40 | +50,963.40 | +321.60 |
| `LOCK (240.25 fell 10.5 % from best 268.50; armed +18 % at 13:46:07)` | 1 | 100.0% | +13,519.59 | +13,519.59 | +374.16 |
| `LOCK (220.45 fell 11.6 % from best 249.25; armed +18 % at 09:34:32)` | 1 | 100.0% | +5,951.30 | +5,951.30 | +282.20 |
| `STOP (impulse origin 22682.9)` | 1 | 0.0% | -21,113.39 | -21,113.39 | +228.89 |
| `LOCK (228.25 fell 10.5 % from best 255.00; armed +18 % at 11:03:03)` | 1 | 100.0% | +14,158.74 | +14,158.74 | +251.76 |
| `STOP (impulse origin 22676.3)` | 1 | 0.0% | -14,884.55 | -14,884.55 | +246.55 |
| `STOP (impulse origin 22702.5)` | 1 | 0.0% | -16,717.26 | -16,717.26 | +200.76 |
| `STOP (impulse origin 22610.8)` | 1 | 0.0% | -13,373.24 | -13,373.24 | +171.74 |
| `STOP (impulse origin 22701.3)` | 1 | 0.0% | -8,590.11 | -8,590.11 | +140.11 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 36 | 72 | 35/37 | -155,753.71 | -206,002.05 | 7 | -168,530.38 |
| `COMPRESSION` | 25 | 30 | 18/12 | -73.25 | -44,492.50 | 2 | +19,529.07 |
| `UNCERTAIN` | 19 | 22 | 13/9 | +115,437.75 | +38,052.41 | 3 | +67,238.29 |
| `RANGE` | 16 | 20 | 8/12 | -116,527.08 | -145,404.80 | 2 | -23,815.59 |
| `WARMING` | 17 | 20 | 9/11 | -65,649.28 | -104,836.94 | 2 | -76,727.08 |
| `EXHAUSTION` | 2 | 2 | 1/1 | -5,520.20 | -18,564.82 | 0 | +0.00 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 73t, 51%W, -146,723.77, `PE`: 93t, 51%W, -52,166.37
- **Month**: `2026-10`: 33t, 45%W, -32,560.82 (fees +8,796.82), `2026-11`: 66t, 61%W, +66,907.52 (fees +18,859.98), `2026-12`: 67t, 43%W, -233,236.84 (fees +17,280.84)
- **Entry IST**: `09:15-09:44`: 27t, 56%W, +82,659.75, `09:45-10:29`: 29t, 45%W, -125,231.58, `10:30-11:59`: 42t, 55%W, -43,519.79, `12:00-13:59`: 47t, 47%W, -145,493.71, `14:00-14:59`: 21t, 52%W, +32,695.19
- **Hold sec**: `30-119s`: 3t, 33%W, -50,018.34, `120-599s`: 30t, 47%W, -101,345.41, `600-1799s`: 67t, 54%W, +8,726.86, `>=1800s`: 66t, 50%W, -56,253.25

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-23 `22850PE` 1524.9s `TARGET (22542.7) (locked +18 % at 09:45:47)` `+77,817.23`; 2026-12-03 `25850PE` 1356.5s `TARGET (25630.4) (locked +18 % at 09:39:37)` `+53,393.53`; 2026-10-21 `23050PE` 5241.3s `TARGET (22791.8) (locked +18 % at 11:19:20)` `+50,963.40`; 2026-11-25 `26000PE` 1625.2s `TARGET (25768.3) (locked +18 % at 12:31:01)` `+50,732.45`; 2026-11-25 `25750CE` 3413.0s `TARGET (25892.8) (locked +18 % at 10:39:03)` `+40,112.03`
**Losers**: 2026-11-17 `25450PE` 1684.9s `STOP (impulse origin 25463.2)` `-77,106.14`; 2026-11-09 `24900CE` 4797.9s `STOP (impulse origin 24860.7)` `-74,388.79`; 2026-12-08 `25950CE` 112.2s `STOP (impulse origin 25987.8)` `-47,042.85`; 2026-10-23 `22500PE` 2438.5s `STOP (impulse origin 22460.4)` `-37,831.86`; 2026-12-01 `25900CE` 1447.4s `STOP (impulse origin 25879.2)` `-33,559.04`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -228,085.77 | -229,068.94 | -983.17 | 8 | -2 | 0/0 | -1,289.74 | -12,193.29 | +11,210.12 | 0/0 | -20,914.96 |
| `failed_followthrough` | early | 22 | -99,102.80 | -90,307.47 | +8,795.33 | 4 | -2 | 0/0 | +8,714.78 | -5,290.57 | +14,085.90 | 0/0 | -11,136.46 |
| `failed_followthrough` | later | 23 | -128,982.97 | -138,761.47 | -9,778.50 | 4 | 0 | 0/0 | -10,004.52 | -6,902.72 | -2,875.78 | 0/0 | -19,142.59 |
| `failed_followthrough` | strict | 32 | -182,305.69 | -194,393.30 | -12,087.61 | 6 | 0 | 0/0 | -12,238.41 | -18,242.90 | +6,155.29 | 0/0 | -32,019.40 |
| `failed_thrust` | all | 45 | -228,085.77 | -201,527.96 | +26,557.81 | -23 | -1 | 4/0 | +45,612.62 | +42,824.73 | -16,266.92 | 23/20 | -62,521.88 |
| `failed_thrust` | early | 22 | -99,102.80 | -194,893.92 | -95,791.12 | -10 | 1 | 2/0 | -84,330.62 | -76,149.88 | -19,641.24 | 10/14 | -131,940.23 |
| `failed_thrust` | later | 23 | -128,982.97 | -6,634.04 | +122,348.93 | -13 | -2 | 2/0 | +129,943.24 | +118,974.61 | +3,374.32 | 13/6 | +33,269.24 |
| `failed_thrust` | strict | 32 | -182,305.69 | -125,944.01 | +56,361.68 | -17 | -1 | 3/0 | +68,876.48 | +62,163.07 | -5,801.39 | 17/13 | -32,718.01 |
| `premium_refusal` | all | 45 | -228,085.77 | -218,059.37 | +10,026.40 | -1 | 0 | 0/0 | +10,257.75 | +10,973.29 | -946.89 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | -99,102.80 | -99,102.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -128,982.97 | -118,956.57 | +10,026.40 | -1 | 0 | 0/0 | +10,257.75 | +10,973.29 | -946.89 | 1/0 | +0.00 |
| `premium_refusal` | strict | 32 | -182,305.69 | -172,279.29 | +10,026.40 | -1 | 0 | 0/0 | +10,257.75 | +10,973.29 | -946.89 | 1/0 | +0.00 |
| `spread_toll` | all | 45 | -228,085.77 | -228,085.77 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -99,102.80 | -99,102.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -128,982.97 | -128,982.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -182,305.69 | -182,305.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -228,085.77 | -83,591.98 | +144,493.79 | -37 | -5 | 7/0 | +177,296.07 | +155,753.71 | -11,259.92 | 37/35 | +78,464.71 |
| `trend_conflict` | early | 22 | -99,102.80 | -32,665.71 | +66,437.09 | -17 | -3 | 4/0 | +82,956.88 | +87,549.27 | -21,112.18 | 17/18 | +408.01 |
| `trend_conflict` | later | 23 | -128,982.97 | -50,926.27 | +78,056.70 | -20 | -2 | 3/0 | +94,339.19 | +68,204.44 | +9,852.26 | 20/17 | +42,791.50 |
| `trend_conflict` | strict | 32 | -182,305.69 | -29,790.33 | +152,515.36 | -27 | -6 | 4/0 | +174,131.40 | +168,530.38 | -16,015.02 | 27/23 | +86,486.28 |
| `unconfirmed_recovery` | all | 45 | -228,085.77 | -87,086.60 | +140,999.17 | -46 | -6 | 10/0 | +185,712.41 | +115,628.02 | +25,371.15 | 46/49 | +65,400.22 |
| `unconfirmed_recovery` | early | 22 | -99,102.80 | +100,530.17 | +199,632.97 | -27 | -5 | 5/0 | +222,405.54 | +182,415.46 | +17,217.51 | 27/23 | +124,034.02 |
| `unconfirmed_recovery` | later | 23 | -128,982.97 | -187,616.77 | -58,633.80 | -19 | -1 | 5/0 | -36,693.13 | -66,787.44 | +8,153.64 | 19/26 | -94,178.78 |
| `unconfirmed_recovery` | strict | 32 | -182,305.69 | -71,826.40 | +110,479.29 | -32 | -5 | 5/0 | +141,140.51 | +100,044.74 | +10,434.55 | 32/35 | +34,880.34 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `62` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`34`** (of which `≥+5%`: **`22`**, `≥+10%`: **`8`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`7`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | +939.25 | +15,083.25 | pnl_rs(gross) |
| 2026-12-17 | 5 | -16,360.50 | +9,204.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -39,438.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +10,270.00 | +10,270.00 | pnl_rs(gross) |
| 2026-12-22 | 3 | +31,356.00 | +31,356.00 | pnl_rs(gross) |
| 2026-12-23 | 5 | -47,281.00 | +7,228.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -2,535.00 | +26,598.00 | pnl_rs(gross) |
| 2026-12-28 | 3 | -45,929.00 | +6,903.00 | pnl_rs(gross) |

### 2026-12-28 Trades (3 closes, day close `-45,929.00`, closed peak `+6,903.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:50:35 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→129.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `LOCK (129.35 fell 10.1 % from best 143.90; armed +18 % at 09:47:55)` | **+6,903.00**
- 10:14:54→10:17:26 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→88.55 | peak `+0.55 pts (+0.5%)` worst `-21.700000000000003` | `STOP (impulse origin 25241.0)` | **-19,747.00**
- 12:25:00→14:55:54 `NIFTY|OPT|2026-12-29|25400|PE` 126.45→75.55 | peak `+12.45 pts (+9.8%)` worst `-50.900000000000006` | `STOP (impulse origin 25351.8)` | **-33,085.00**
