# Agent 015 Evidence Dossier — `conductor`

- **Cluster**: `01_live_pair_and_edge`
- **Family**: Current pair
- **Code pointer**: `apex/engine/conductor.py PairConductor._check and Conductor._step`
- **Exact mechanic (Doc 209/choices)**: The pair gives apex_edge priority over spot_orb45 on a tie and otherwise takes the first eligible signal. The source owns the exit.
- **Prior candidate hypothesis (treat as unverified)**: If the selected same-step signal lapses unfilled, retain the rival only until its original validity expires and require a new independently executable offer. | Risk: Late substitutions can chase a move after the first choice lapses. | Check: Reject if there are no valid substitute fills or if the entire replacement sequence loses net including later displaced trades.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `109 of 177`, losing days `17 of 30`, avg `-0.22`, ex-best2 `-1.13`, cause: It was several different pools in 30 sessions; the c20/t28 and Leader pools made nothing after costs (177 trades, 109 lost, -0.22 % each), prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +219,076.16 | +266,210.75 | +47,134.59 | +4,868.36 | +2,467.14 | 25/19/1 | +99,736.16 | -134,979.71 | 167 (82/85/0, 50.9%) | 10 | 49/175 | 2026-10-23 (+62,327.94) / 2026-12-22 (-34,121.79) |
| Early 22d (≤20 Nov) | 22 | +247,873.02 | +272,785.50 | +24,912.48 | +11,266.96 | +5,781.47 | 14/8/0 | +128,533.02 | -27,693.35 | 86 (47/39/0, 45.3%) | 7 | 21/97 | 2026-10-23 (+62,327.94) / 2026-11-03 (-18,888.62) |
| Later 23d (≥23 Nov) | 23 | -28,796.86 | -6,574.75 | +22,222.11 | -1,252.04 | +0.00 | 11/11/1 | -88,148.63 | -134,979.71 | 81 (35/46/0, 56.8%) | 3 | 28/78 | 2026-11-25 (+32,366.57) / 2026-12-22 (-34,121.79) |
| 21–24 Dec | 4 | -34,443.60 | -29,532.75 | +4,910.85 | -8,610.90 | -8,191.70 | 1/3/0 | -44,806.89 | -50,505.20 | 18 (6/12/0, 66.7%) | 1 | 9/12 | 2026-12-24 (+16,061.60) / 2026-12-22 (-34,121.79) |
| Strict whole | 32 | +56,931.29 | +88,045.75 | +31,114.46 | +1,779.10 | +1,478.22 | 17/14/1 | -25,377.25 | -117,879.39 | 113 (51/62/0, 54.9%) | 7 | 38/111 | 2026-11-20 (+49,941.97) / 2026-12-22 (-34,121.79) |
- Defective 19 Oct (excluded above): `+1,841.21`, closes `4`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'touch/sweep': 41, 'sweep/sweep': 49, 'touch/touch': 57, 'sweep/touch': 20}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+266,210.75` → after-fee `+219,076.16` (fees `+47,134.59`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,868.36` vs `conductor` `+0.00`, vs `futures_only` `+1,777.18`, vs `random_entry` `+8,735.43`
- Daily Pearson corr: vs `conductor` `1.000`, vs `futures_only` `0.268`, vs `random_entry` `-0.175`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_pf` (98.8%, 167/167 vs 169), `conductor_pl` (90.5%, 153/167 vs 155), `conductor_pp` (89.8%, 150/167 vs 150), `apex_edge` (70.2%, 120/167 vs 124), `edge_gate_trail` (63.3%, 114/167 vs 127), `edge_gate_only` (59.4%, 107/167 vs 120)

## 2b. Full-Engine Account Table (Doc 205/208, 45 non-defect days)
- Net: `+219,076.16`, Trades: `167` (`82W/85L`), Fees: `+47,134.59`, ≥20%: `10`
- Total `surrenderedFromPositivePeak` across all days: `+230,421.90` (21 days gave back from positive booked peak)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TIME (max hold 30 min)` | 34 | 67.6% | +94,250.25 | +2,772.07 | +9,522.25 |
| `STOP (premium -10.1 %)` | 10 | 0.0% | -108,609.37 | -10,860.94 | +2,711.37 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 8 | 0.0% | -74,974.74 | -9,371.84 | +2,005.74 |
| `STOP (premium -10.2 %)` | 7 | 0.0% | -72,903.40 | -10,414.77 | +1,767.40 |
| `TARGET (premium +20.2 %)` | 7 | 100.0% | +128,473.79 | +18,353.40 | +2,172.96 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -52,182.95 | -10,436.59 | +1,307.45 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +94,734.95 | +18,946.99 | +1,640.55 |
| `STOP (premium -10.3 %)` | 5 | 0.0% | -52,375.29 | -10,475.06 | +1,347.04 |
| `STOP (premium -10.4 %)` | 4 | 0.0% | -46,437.78 | -11,609.44 | +1,025.53 |
| `TARGET (premium +20.4 %)` | 3 | 100.0% | +53,894.49 | +17,964.83 | +903.76 |
| `TARGET (premium +20.0 %)` | 3 | 100.0% | +54,583.57 | +18,194.52 | +913.43 |
| `STOP (premium -10.5 %)` | 3 | 0.0% | -28,643.43 | -9,547.81 | +716.18 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 34 | 65 | 29/36 | -5,278.87 | -29,936.48 | 2 | -29,951.09 |
| `COMPRESSION` | 24 | 34 | 18/16 | +124,730.38 | +97,576.05 | 3 | +81,256.02 |
| `UNCERTAIN` | 14 | 22 | 14/8 | +111,424.09 | +88,197.72 | 2 | +58,187.56 |
| `RANGE` | 16 | 20 | 7/13 | -21,460.79 | -55,246.48 | 1 | -15,278.45 |
| `WARMING` | 10 | 12 | 8/4 | +29,817.98 | -7,939.18 | 1 | -15,173.39 |
| `EXHAUSTION` | 10 | 10 | 4/6 | -14,998.93 | -32,062.56 | 1 | -16,951.66 |
| `BREAKOUT` | 4 | 4 | 2/2 | -5,170.67 | -19,887.00 | 0 | -5,170.67 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 74t, 53%W, +238,765.42, `PE`: 93t, 46%W, -19,689.26
- **Month**: `2026-10`: 44t, 55%W, +142,061.67 (fees +13,038.08), `2026-11`: 59t, 58%W, +186,553.25 (fees +16,796.00), `2026-12`: 64t, 38%W, -109,538.76 (fees +17,300.51)
- **Entry IST**: `09:15-09:44`: 41t, 54%W, +150,644.34, `09:45-10:29`: 50t, 44%W, -7,156.79, `10:30-11:59`: 32t, 34%W, -63,689.67, `12:00-13:59`: 31t, 65%W, +128,049.83, `14:00-14:59`: 13t, 54%W, +11,228.45
- **Hold sec**: `<30s`: 1t, 0%W, -15,278.49, `30-119s`: 24t, 29%W, -79,459.45, `120-599s`: 50t, 42%W, +21,064.80, `600-1799s`: 51t, 55%W, +177,164.26, `>=1800s`: 41t, 63%W, +115,585.04

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-30 `22950CE` 2716.4s `BOOK at 23100 23100.0 (locked +18 % at 11:48:32)` `+31,569.41`; 2026-10-23 `22450CE` 521.5s `TARGET (premium +20.1 %)` `+24,481.04`; 2026-11-20 `25450CE` 1071.2s `TARGET (premium +20.3 %)` `+23,473.98`; 2026-10-27 `22700CE` 49.0s `BOOK at PDH 22794.9 (locked +18 % at 10:01:24)` `+23,226.37`; 2026-11-20 `25400CE` 254.2s `TARGET (premium +20.2 %)` `+22,125.47`
**Losers**: 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %)` `-16,942.77`; 2026-10-23 `22450CE` 1715.6s `STOP (premium -11.1 %)` `-16,275.04`; 2026-12-08 `26050PE` 17.8s `STOP (premium -10.4 %)` `-15,278.49`; 2026-12-01 `25950CE` 912.8s `STOP (premium -11.3 %)` `-14,944.75`; 2026-11-23 `25650PE` 382.9s `STOP (premium -10.8 %, hard stop -10 %)` `-13,780.16`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +219,063.19 | +214,973.24 | -4,089.95 | 5 | 0 | 0/0 | -4,188.33 | -7,350.37 | +3,260.42 | 0/0 | -20,605.71 |
| `failed_followthrough` | early | 22 | +247,873.02 | +265,977.78 | +18,104.76 | 2 | -1 | 0/0 | +17,712.97 | +10,152.96 | +7,951.80 | 0/0 | +1,589.00 |
| `failed_followthrough` | later | 23 | -28,809.83 | -51,004.54 | -22,194.71 | 3 | 1 | 0/0 | -21,901.30 | -17,503.33 | -4,691.38 | 0/0 | -29,593.73 |
| `failed_followthrough` | strict | 32 | +56,918.32 | +37,291.99 | -19,626.33 | 4 | 1 | 0/0 | -19,381.86 | -19,362.02 | -264.31 | 0/0 | -31,355.10 |
| `failed_thrust` | all | 45 | +219,063.19 | +222,460.91 | +3,397.72 | -15 | 0 | 1/0 | +16,286.13 | -4,913.22 | +8,310.94 | 15/12 | -23,583.19 |
| `failed_thrust` | early | 22 | +247,873.02 | +251,016.89 | +3,143.87 | -9 | 0 | 1/0 | +11,430.92 | -8,391.85 | +11,535.72 | 9/8 | -23,837.04 |
| `failed_thrust` | later | 23 | -28,809.83 | -28,555.98 | +253.85 | -6 | 0 | 0/0 | +4,855.21 | +3,478.63 | -3,224.78 | 6/4 | -15,157.47 |
| `failed_thrust` | strict | 32 | +56,918.32 | +31,364.26 | -25,554.06 | -9 | 1 | 1/0 | -17,730.16 | -27,279.32 | +1,725.26 | 9/8 | -37,192.30 |
| `premium_refusal` | all | 45 | +219,063.19 | +194,582.15 | -24,481.04 | 0 | 0 | 0/0 | -23,766.70 | -24,481.04 | +0.00 | 0/1 | -24,481.04 |
| `premium_refusal` | early | 22 | +247,873.02 | +223,391.98 | -24,481.04 | 0 | 0 | 0/0 | -23,766.70 | -24,481.04 | +0.00 | 0/1 | -24,481.04 |
| `premium_refusal` | later | 23 | -28,809.83 | -28,809.83 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +56,918.32 | +56,918.32 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +219,063.19 | +219,063.19 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +247,873.02 | +247,873.02 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -28,809.83 | -28,809.83 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +56,918.32 | +56,918.32 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +219,063.19 | +255,950.42 | +36,887.23 | -26 | -1 | 1/0 | +57,179.18 | +37,963.88 | -1,076.65 | 26/18 | +15,887.75 |
| `trend_conflict` | early | 22 | +247,873.02 | +251,879.59 | +4,006.57 | -11 | 0 | 1/0 | +13,625.81 | +1,662.37 | +2,344.20 | 11/10 | -9,954.79 |
| `trend_conflict` | later | 23 | -28,809.83 | +4,070.83 | +32,880.66 | -15 | -1 | 0/0 | +43,553.37 | +36,301.51 | -3,420.85 | 15/8 | +11,881.18 |
| `trend_conflict` | strict | 32 | +56,918.32 | +76,190.51 | +19,272.19 | -18 | 0 | 1/0 | +32,283.74 | +17,900.17 | +1,372.02 | 18/11 | -1,727.29 |
| `unconfirmed_recovery` | all | 45 | +219,063.19 | +169,242.09 | -49,821.10 | -33 | -1 | 1/0 | -18,620.53 | -52,065.28 | +2,244.18 | 33/30 | -85,166.52 |
| `unconfirmed_recovery` | early | 22 | +247,873.02 | +199,560.26 | -48,312.76 | -18 | -1 | 1/0 | -29,766.87 | -56,206.69 | +7,893.93 | 18/19 | -83,658.18 |
| `unconfirmed_recovery` | later | 23 | -28,809.83 | -30,318.17 | -1,508.34 | -15 | 0 | 0/0 | +11,146.34 | +4,141.41 | -5,649.75 | 15/11 | -19,111.76 |
| `unconfirmed_recovery` | strict | 32 | +56,918.32 | +44,944.10 | -11,974.22 | -23 | -1 | 1/0 | +7,309.41 | -10,822.19 | -1,152.03 | 23/17 | -38,131.43 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `100` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`53`** (of which `≥+5%`: **`17`**, `≥+10%`: **`6`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 1 | +1,842.75 | +1,842.75 | pnl_rs(gross) |
| 2026-12-17 | 5 | -37,017.50 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 5 | +4,585.75 | +6,909.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | -14,446.25 | +11,456.25 | pnl_rs(gross) |
| 2026-12-22 | 6 | -34,411.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | +5,083.38 | +8,273.40 | net_rs |
| 2026-12-24 | 4 | +18,631.08 | +34,148.74 | net_rs |
| 2026-12-28 | 4 | +13,870.18 | +16,032.28 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+13,870.18`, closed peak `+16,032.28`, metric `net_rs`)
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:05:26→10:09:23 `NIFTY|OPT|2026-12-29|25300|PE` 137.60→123.25 | peak `+1.85 pts (+1.3%)` worst `-13.950000000000003` | `STOP (premium -10.5 %, hard stop -10 %)` | **-11,473.16**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 113.05→98.30 | peak `+0.55 pts (+0.5%)` worst `-11.650000000000006` | `STOP (premium -10.7 %)` | **-13,687.83**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
