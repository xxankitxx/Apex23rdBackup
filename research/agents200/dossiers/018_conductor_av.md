# Agent 018 Evidence Dossier — `conductor_av`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Leader AVWAP
- **Code pointer**: `apex/engine/conductor.py AdaptiveConductor.admit and apex/engine/avwap.py refusal`
- **Exact mechanic (Doc 209/choices)**: A five-day anchored VWAP check is applied only to the designated leader after regime admission. Policy tag avwap.
- **Prior candidate hypothesis (treat as unverified)**: At the same gap to the anchor, distinguish an approach from a rejection using the last two completed forward bars and the observed bid response. | Risk: A fast reclaim may be late by the next bar. | Check: Reject if signed approaches and rejections are indistinguishable after spread matching or if nonleader decisions change directly.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `32 of 66`, losing days `6 of 14`, avg `+2.50`, ex-best2 `+0.19`, cause: Breakout (-40 %); its few Leader trades won, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +198,346.19 | +260,874.25 | +62,528.06 | +4,407.69 | +2,167.40 | 23/21/1 | +51,491.45 | -136,712.17 | 221 (117/104/0, 47.1%) | 9 | 74/201 | 2026-10-27 (+77,461.64) / 2026-12-22 (-45,097.05) |
| Early 22d (≤20 Nov) | 22 | +233,610.37 | +267,819.50 | +34,209.13 | +10,618.65 | +4,142.21 | 13/9/0 | +93,820.79 | -46,234.08 | 118 (67/51/0, 43.2%) | 5 | 37/107 | 2026-10-27 (+77,461.64) / 2026-10-22 (-27,551.74) |
| Later 23d (≥23 Nov) | 23 | -35,264.18 | -6,945.25 | +28,318.93 | -1,533.23 | -503.91 | 10/12/1 | -134,015.10 | -136,712.17 | 103 (50/53/0, 51.5%) | 4 | 37/94 | 2026-12-08 (+69,393.10) / 2026-12-22 (-45,097.05) |
| 21–24 Dec | 4 | -60,632.58 | -55,048.50 | +5,584.08 | -15,158.15 | -10,401.56 | 1/3/0 | -65,396.25 | -65,900.16 | 21 (8/13/0, 61.9%) | 1 | 10/14 | 2026-12-24 (+5,267.58) / 2026-12-22 (-45,097.05) |
| Strict whole | 32 | +43,778.62 | +85,263.75 | +41,485.13 | +1,368.08 | -251.96 | 15/16/1 | -86,537.93 | -117,914.68 | 150 (73/77/0, 51.3%) | 7 | 56/134 | 2026-12-08 (+69,393.10) / 2026-12-22 (-45,097.05) |
- Defective 19 Oct (excluded above): `+1,841.21`, closes `4`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 42, 'touch/sweep': 51, 'sweep/sweep': 74, 'touch/touch': 54}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+260,874.25` → after-fee `+198,346.19` (fees `+62,528.06`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,407.69` vs `conductor` `-460.67`, vs `futures_only` `+1,316.51`, vs `random_entry` `+8,274.76`
- Daily Pearson corr: vs `conductor` `0.810`, vs `futures_only` `0.601`, vs `random_entry` `-0.315`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_alpha` (54.3%, 184/221 vs 302), `conductor_rg` (50.3%, 189/221 vs 344), `conductor_four` (50.3%, 189/221 vs 344), `conductor_cy` (50.1%, 187/221 vs 339), `conductor_cxe` (49.5%, 185/221 vs 338), `conductor_fl` (49.1%, 188/221 vs 350)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL STALL_LOCK` | 32 | 100.0% | +209,842.66 | +6,557.58 | +9,295.09 |
| `COUNCIL FWD_TRAIL` | 31 | 3.2% | -266,313.20 | -8,590.75 | +7,954.45 |
| `TIME (max hold 30 min)` | 22 | 63.6% | +43,333.89 | +1,969.72 | +6,348.86 |
| `COUNCIL BE_LOCK` | 15 | 93.3% | +49,170.74 | +3,278.05 | +4,620.01 |
| `STOP (premium -10.1 %)` | 7 | 0.0% | -71,835.69 | -10,262.24 | +1,807.94 |
| `COUNCIL SL` | 7 | 0.0% | -106,918.17 | -15,274.02 | +1,731.92 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 7 | 0.0% | -69,232.36 | -9,890.34 | +1,840.36 |
| `STOP (premium -10.2 %)` | 6 | 0.0% | -61,881.22 | -10,313.54 | +1,531.97 |
| `TARGET (premium +20.2 %)` | 6 | 100.0% | +110,231.01 | +18,371.84 | +1,887.49 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +89,423.34 | +17,884.67 | +1,563.66 |
| `STOP (premium -10.3 %)` | 4 | 0.0% | -39,677.83 | -9,919.46 | +1,038.58 |
| `COUNCIL STALL` | 4 | 50.0% | -988.17 | -247.04 | +906.92 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 36 | 73 | 40/33 | +92,908.23 | +26,871.81 | 2 | -5,576.49 |
| `COMPRESSION` | 25 | 39 | 18/21 | +35,119.97 | +7,965.64 | 2 | +33,154.98 |
| `WARMING` | 24 | 32 | 19/13 | +46,984.91 | +16,288.11 | 1 | +12,195.69 |
| `RANGE` | 22 | 29 | 14/15 | -13,533.57 | -47,759.95 | 1 | -14,951.63 |
| `UNCERTAIN` | 16 | 25 | 15/10 | +86,836.16 | +56,607.90 | 2 | +62,770.17 |
| `EXHAUSTION` | 9 | 10 | 4/6 | -16,556.41 | -33,620.04 | 1 | -17,395.06 |
| `BREAKOUT` | 6 | 7 | 3/4 | -45,577.82 | -51,106.56 | 0 | -38,583.76 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 98t, 56%W, +203,058.77, `PE`: 123t, 50%W, -4,712.58
- **Month**: `2026-10`: 56t, 52%W, +99,710.95 (fees +16,418.05), `2026-11`: 84t, 61%W, +184,497.69 (fees +23,986.56), `2026-12`: 81t, 46%W, -85,862.45 (fees +22,123.45)
- **Entry IST**: `09:15-09:44`: 50t, 58%W, +154,842.43, `09:45-10:29`: 58t, 48%W, +174.96, `10:30-11:59`: 40t, 40%W, -47,644.76, `12:00-13:59`: 53t, 60%W, +78,455.04, `14:00-14:59`: 20t, 60%W, +12,518.52
- **Hold sec**: `<30s`: 2t, 50%W, -9,348.52, `30-119s`: 22t, 27%W, -69,468.62, `120-599s`: 82t, 50%W, +4,412.25, `600-1799s`: 78t, 58%W, +167,431.79, `>=1800s`: 37t, 65%W, +105,319.29

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+66,036.42`; 2026-10-30 `22950CE` 2716.4s `BOOK at 23100 23100.0 (locked +18 % at 11:48:32)` `+31,569.41`; 2026-10-23 `22450CE` 521.5s `TARGET (premium +20.1 %)` `+24,481.04`; 2026-12-15 `25950PE` 558.0s `COUNCIL FWD_TRAIL` `+24,382.37`; 2026-11-20 `25450CE` 1071.2s `TARGET (premium +20.3 %)` `+23,473.98`
**Losers**: 2026-12-08 `26050PE` 17.8s `STOP (premium -10.4 %)` `-22,355.52`; 2026-11-02 `23300CE` 1123.0s `COUNCIL SL` `-19,629.90`; 2026-12-15 `25800CE` 209.0s `COUNCIL SL` `-17,756.39`; 2026-11-02 `23300CE` 389.0s `COUNCIL SL` `-17,571.02`; 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %)` `-16,942.77`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +186,181.47 | +204,414.00 | +18,232.53 | 8 | 1 | 0/0 | +18,075.89 | -2,053.27 | +20,285.80 | 0/0 | +260.97 |
| `failed_followthrough` | early | 22 | +233,610.37 | +249,349.78 | +15,739.41 | 4 | 0 | 0/0 | +15,461.69 | -3.23 | +15,742.64 | 0/0 | -2,232.15 |
| `failed_followthrough` | later | 22 | -47,428.90 | -44,935.78 | +2,493.12 | 4 | 1 | 0/0 | +2,614.20 | -2,050.04 | +4,543.16 | 0/0 | -8,973.86 |
| `failed_followthrough` | strict | 31 | +31,613.90 | +16,741.85 | -14,872.05 | 7 | 2 | 0/0 | -14,806.23 | -26,387.96 | +11,515.91 | 0/0 | -26,600.82 |
| `failed_thrust` | all | 44 | +186,181.47 | +170,005.69 | -16,175.78 | -11 | 0 | 1/0 | -5,680.32 | -20,452.76 | +4,276.98 | 11/11 | -29,753.20 |
| `failed_thrust` | early | 22 | +233,610.37 | +227,139.04 | -6,471.33 | -8 | 0 | 1/0 | +1,147.00 | -8,807.15 | +2,335.82 | 8/7 | -20,048.75 |
| `failed_thrust` | later | 22 | -47,428.90 | -57,133.35 | -9,704.45 | -3 | 0 | 0/0 | -6,827.32 | -11,645.61 | +1,941.16 | 3/4 | -20,692.02 |
| `failed_thrust` | strict | 31 | +31,613.90 | +16,722.31 | -14,891.59 | -8 | 0 | 1/0 | -7,514.93 | -19,176.69 | +4,285.10 | 8/8 | -28,469.01 |
| `premium_refusal` | all | 44 | +186,181.47 | +149,368.52 | -36,812.95 | 0 | 0 | 0/0 | -35,069.57 | -40,492.31 | +3,679.36 | 0/2 | -36,812.95 |
| `premium_refusal` | early | 22 | +233,610.37 | +196,797.42 | -36,812.95 | 0 | 0 | 0/0 | -35,069.57 | -40,492.31 | +3,679.36 | 0/2 | -36,812.95 |
| `premium_refusal` | later | 22 | -47,428.90 | -47,428.90 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +31,613.90 | +31,613.90 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +186,181.47 | +186,181.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +233,610.37 | +233,610.37 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -47,428.90 | -47,428.90 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +31,613.90 | +31,613.90 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +186,181.47 | +224,772.45 | +38,590.98 | -20 | 2 | 0/0 | +54,248.95 | +37,294.55 | +1,296.43 | 20/15 | +20,092.34 |
| `trend_conflict` | early | 22 | +233,610.37 | +261,445.78 | +27,835.41 | -9 | 2 | 0/0 | +34,509.55 | +22,525.22 | +5,310.19 | 9/7 | +10,369.76 |
| `trend_conflict` | later | 22 | -47,428.90 | -36,673.33 | +10,755.57 | -11 | 0 | 0/0 | +19,739.40 | +14,769.33 | -4,013.76 | 11/8 | -7,743.07 |
| `trend_conflict` | strict | 31 | +31,613.90 | +74,513.07 | +42,899.17 | -15 | 1 | 0/0 | +52,509.40 | +39,482.31 | +3,416.86 | 15/8 | +24,400.53 |
| `unconfirmed_recovery` | all | 44 | +186,181.47 | +99,162.67 | -87,018.80 | -23 | 4 | 0/0 | -63,333.90 | -92,761.25 | +5,742.45 | 23/24 | -113,176.01 |
| `unconfirmed_recovery` | early | 22 | +233,610.37 | +167,719.09 | -65,891.28 | -15 | 3 | 0/0 | -50,054.67 | -70,011.64 | +4,120.36 | 15/16 | -92,048.49 |
| `unconfirmed_recovery` | later | 22 | -47,428.90 | -68,556.42 | -21,127.52 | -8 | 1 | 0/0 | -13,279.23 | -22,749.61 | +1,622.09 | 8/8 | -30,093.11 |
| `unconfirmed_recovery` | strict | 31 | +31,613.90 | +10,890.76 | -20,723.14 | -17 | 2 | 0/0 | -6,960.41 | -30,251.36 | +9,528.22 | 17/12 | -46,880.35 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `69` across `15` active days
- Trades with positive `peak_pts > 0` that ended negative: **`31`** (of which `≥+5%`: **`11`**, `≥+10%`: **`3`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`2`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | -16,773.25 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 6 | -16,922.75 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 6 | +33,247.50 | +33,247.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 7 | -20,023.25 | +19,292.00 | pnl_rs(gross) |
| 2026-12-23 | 6 | -16,774.95 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +19,258.81 | +29,737.73 | net_rs |
| 2026-12-28 | 3 | +1,448.02 | +1,448.02 | net_rs |

### 2026-12-28 Trades (3 closes, day close `+1,448.02`, closed peak `+1,448.02`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+20,694.28**
