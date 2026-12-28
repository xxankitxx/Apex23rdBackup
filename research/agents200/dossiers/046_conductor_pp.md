# Agent 046 Evidence Dossier — `conductor_pp`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Opening-range premium plan
- **Code pointer**: `apex/engine/conductor.py PairConductor._follow`
- **Exact mechanic (Doc 209/choices)**: Opening Range uses the apex_edge premium exit numbers while the other source keeps its exits. Policy tag pp.
- **Prior candidate hypothesis (treat as unverified)**: Measure the opening-range target and stop against the funded entry and full bid instead of the source premium. Preserve emergency protection. | Risk: Wide spreads can trigger earlier stops. | Check: Reject if matched Opening Range net falls or directly unaffected pullback exit logic changes.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `2 of 4`, losing days `0 of 1`, avg `+7.19`, ex-best2 `-6.07`, cause: cuts the long Opening range winners at +20 %, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 43 | +235,694.02 | +278,593.25 | +42,899.23 | +5,481.26 | +786.79 | 22/20/1 | +87,503.57 | -104,529.87 | 150 (70/80/0, 53.3%) | 13 | 42/150 | 2026-10-27 (+76,143.74) / 2026-12-22 (-34,121.79) |
| Early 22d (≤20 Nov) | 21 | +229,385.98 | +252,011.50 | +22,625.52 | +10,923.14 | +5,217.64 | 12/9/0 | +81,195.53 | -24,660.06 | 77 (41/36/0, 46.8%) | 8 | 20/78 | 2026-10-27 (+76,143.74) / 2026-10-30 (-19,725.31) |
| Later 23d (≥23 Nov) | 22 | +6,308.04 | +26,581.75 | +20,273.71 | +286.73 | -2,229.29 | 10/11/1 | -66,485.06 | -104,529.87 | 73 (29/44/0, 60.3%) | 5 | 22/72 | 2026-11-26 (+40,426.53) / 2026-12-22 (-34,121.79) |
| 21–24 Dec | 4 | -26,039.95 | -21,339.50 | +4,700.45 | -6,509.99 | -8,167.96 | 1/3/0 | -44,806.89 | -50,457.71 | 17 (5/12/0, 70.6%) | 1 | 7/12 | 2026-12-24 (+24,417.76) / 2026-12-22 (-34,121.79) |
| Strict whole | 31 | +4,599.69 | +33,283.25 | +28,683.56 | +148.38 | -5,506.31 | 13/17/1 | -85,768.81 | -98,658.68 | 104 (43/61/0, 58.7%) | 8 | 32/102 | 2026-11-20 (+49,941.97) / 2026-12-22 (-34,121.79) |
- Defective 19 Oct (excluded above): `+1,841.21`, closes `4`
- Stale exits: `0`, gap trades: `6`; fill-basis counts: `{'touch/sweep': 48, 'sweep/sweep': 42, 'touch/touch': 42, 'sweep/touch': 18}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+278,593.25` → after-fee `+235,694.02` (fees `+42,899.23`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+5,481.26` vs `conductor` `+612.90`, vs `futures_only` `+2,390.08`, vs `random_entry` `+9,348.32`
- Daily Pearson corr: vs `conductor` `0.918`, vs `futures_only` `0.306`, vs `random_entry` `-0.151`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor` (89.8%, 150/150 vs 167), `conductor_pf` (88.8%, 150/150 vs 169), `conductor_pl` (81.5%, 137/150 vs 155), `apex_edge` (63.1%, 106/150 vs 124), `edge_gate_trail` (56.5%, 100/150 vs 127), `edge_gate_only` (56.1%, 97/150 vs 120)

## 2b. Full-Engine Account Table (Doc 205/208, 45 non-defect days)
- Net: `+257,428.40`, Trades: `163` (`78W/85L`), Fees: `+46,479.10`, ≥20%: `14`
- Total `surrenderedFromPositivePeak` across all days: `+0.00` (0 days gave back from positive booked peak)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TIME (max hold 30 min)` | 38 | 63.2% | +74,797.83 | +1,968.36 | +10,751.92 |
| `STOP (premium -10.1 %)` | 17 | 0.0% | -175,569.62 | -10,327.62 | +4,557.87 |
| `TARGET (premium +20.2 %)` | 9 | 100.0% | +156,628.28 | +17,403.14 | +2,660.72 |
| `STOP (premium -10.2 %)` | 7 | 0.0% | -73,165.26 | -10,452.18 | +1,769.26 |
| `TARGET (premium +20.1 %)` | 6 | 100.0% | +119,718.83 | +19,953.14 | +2,061.92 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -49,056.25 | -9,811.25 | +1,310.50 |
| `TARGET (premium +20.4 %)` | 5 | 100.0% | +104,983.48 | +20,996.70 | +1,652.27 |
| `STOP (premium -10.3 %)` | 5 | 0.0% | -54,196.84 | -10,839.37 | +1,384.34 |
| `STOP (premium -10.8 %)` | 5 | 0.0% | -56,732.19 | -11,346.44 | +1,345.69 |
| `STOP (premium -10.4 %)` | 5 | 0.0% | -57,521.26 | -11,504.25 | +1,325.51 |
| `TARGET (premium +20.3 %)` | 4 | 100.0% | +88,187.31 | +22,046.83 | +1,402.19 |
| `TARGET (premium +20.0 %)` | 4 | 100.0% | +75,173.17 | +18,793.29 | +1,270.08 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 32 | 53 | 24/29 | +61,105.55 | +36,447.94 | 3 | +9,182.37 |
| `COMPRESSION` | 23 | 32 | 14/18 | +59,773.10 | +34,197.08 | 2 | +11,823.63 |
| `UNCERTAIN` | 13 | 21 | 12/9 | +94,925.51 | +69,587.46 | 3 | +57,103.33 |
| `RANGE` | 15 | 19 | 7/12 | -361.14 | -51,166.83 | 2 | -23,481.85 |
| `WARMING` | 10 | 12 | 8/4 | +32,997.10 | -7,700.77 | 1 | -15,018.01 |
| `EXHAUSTION` | 9 | 9 | 4/5 | +3,161.41 | -19,102.27 | 1 | -19,102.27 |
| `BREAKOUT` | 4 | 4 | 1/3 | -15,907.51 | -35,680.86 | 1 | -15,907.51 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 66t, 50%W, +172,860.90, `PE`: 84t, 44%W, +62,833.12
- **Month**: `2026-10`: 37t, 54%W, +164,769.21 (fees +11,419.79), `2026-11`: 51t, 55%W, +147,962.27 (fees +14,596.23), `2026-12`: 62t, 35%W, -77,037.46 (fees +16,883.21)
- **Entry IST**: `09:15-09:44`: 40t, 52%W, +148,191.56, `09:45-10:29`: 46t, 37%W, +14,114.82, `10:30-11:59`: 28t, 39%W, -37,929.13, `12:00-13:59`: 25t, 64%W, +91,320.66, `14:00-14:59`: 11t, 45%W, +19,996.11
- **Hold sec**: `<30s`: 2t, 50%W, +16,237.28, `30-119s`: 20t, 15%W, -129,807.40, `120-599s`: 45t, 44%W, +112,466.48, `600-1799s`: 45t, 49%W, +161,999.83, `>=1800s`: 38t, 63%W, +74,797.83

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700PE` 25.5s `TARGET (premium +22.1 %)` `+31,515.77`; 2026-10-23 `22700PE` 500.0s `TARGET (premium +20.4 %)` `+31,159.34`; 2026-10-23 `22450CE` 521.5s `TARGET (premium +20.1 %)` `+26,367.82`; 2026-10-27 `22700CE` 186.3s `TARGET (premium +20.3 %)` `+25,338.05`; 2026-11-20 `25450CE` 1071.2s `TARGET (premium +20.3 %)` `+23,473.98`
**Losers**: 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %)` `-18,149.59`; 2026-10-23 `22450CE` 1715.6s `STOP (premium -11.1 %)` `-17,751.19`; 2026-12-08 `26050PE` 17.8s `STOP (premium -10.4 %)` `-15,278.49`; 2026-12-01 `25950CE` 912.8s `STOP (premium -11.3 %)` `-14,944.75`; 2026-12-24 `25400PE` 237.2s `STOP (premium -10.3 %)` `-14,139.81`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 43 | +235,694.02 | +214,603.15 | -21,090.87 | 4 | 1 | 0/0 | -20,832.42 | -21,759.13 | +668.26 | 0/0 | -31,671.35 |
| `failed_followthrough` | early | 21 | +229,385.98 | +223,412.41 | -5,973.57 | 2 | 0 | 0/0 | -5,770.63 | -7,885.58 | +1,912.01 | 0/0 | -16,554.05 |
| `failed_followthrough` | later | 22 | +6,308.04 | -8,809.26 | -15,117.30 | 2 | 1 | 0/0 | -15,061.79 | -13,873.55 | -1,243.75 | 0/0 | -22,277.68 |
| `failed_followthrough` | strict | 31 | +4,599.69 | -9,004.42 | -13,604.11 | 3 | 1 | 0/0 | -13,535.28 | -15,391.65 | +1,787.54 | 0/0 | -24,184.59 |
| `failed_thrust` | all | 43 | +235,694.02 | +248,112.77 | +12,418.75 | -13 | -2 | 1/0 | +24,135.13 | +4,117.17 | +8,301.58 | 13/10 | -4,173.06 |
| `failed_thrust` | early | 21 | +229,385.98 | +227,318.21 | -2,067.77 | -7 | -1 | 1/0 | +5,423.68 | -9,429.74 | +7,361.97 | 7/7 | -14,561.67 |
| `failed_thrust` | later | 22 | +6,308.04 | +20,794.56 | +14,486.52 | -6 | -1 | 0/0 | +18,711.45 | +13,546.91 | +939.61 | 6/3 | -2,105.29 |
| `failed_thrust` | strict | 31 | +4,599.69 | +12,665.86 | +8,066.17 | -9 | -2 | 1/0 | +15,043.27 | -65.03 | +8,131.20 | 9/6 | -3,572.07 |
| `premium_refusal` | all | 43 | +235,694.02 | +209,326.20 | -26,367.82 | 0 | 0 | 0/0 | -25,598.53 | -26,367.82 | +0.00 | 0/1 | -26,367.82 |
| `premium_refusal` | early | 21 | +229,385.98 | +203,018.16 | -26,367.82 | 0 | 0 | 0/0 | -25,598.53 | -26,367.82 | +0.00 | 0/1 | -26,367.82 |
| `premium_refusal` | later | 22 | +6,308.04 | +6,308.04 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +4,599.69 | +4,599.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 43 | +235,694.02 | +235,694.02 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 21 | +229,385.98 | +229,385.98 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | +6,308.04 | +6,308.04 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +4,599.69 | +4,599.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 43 | +235,694.02 | +229,142.90 | -6,551.12 | -20 | 1 | 1/0 | +9,887.07 | -5,167.02 | -1,384.10 | 20/15 | -17,421.76 |
| `trend_conflict` | early | 21 | +229,385.98 | +212,551.88 | -16,834.10 | -9 | 2 | 1/0 | -8,804.48 | -13,754.87 | -3,079.23 | 9/8 | -26,485.61 |
| `trend_conflict` | later | 22 | +6,308.04 | +16,591.02 | +10,282.98 | -11 | -1 | 0/0 | +18,691.55 | +8,587.85 | +1,695.13 | 11/7 | -587.66 |
| `trend_conflict` | strict | 31 | +4,599.69 | -5,867.12 | -10,466.81 | -14 | 0 | 1/0 | +513.83 | -10,734.06 | +267.25 | 14/10 | -21,337.45 |
| `unconfirmed_recovery` | all | 43 | +235,694.02 | +157,081.44 | -78,612.58 | -28 | -1 | 1/0 | -51,101.00 | -76,146.34 | -2,466.24 | 28/26 | -114,285.61 |
| `unconfirmed_recovery` | early | 21 | +229,385.98 | +150,874.71 | -78,511.27 | -16 | 0 | 1/0 | -61,441.60 | -75,988.64 | -2,522.63 | 16/17 | -114,184.30 |
| `unconfirmed_recovery` | later | 22 | +6,308.04 | +6,206.73 | -101.31 | -12 | -1 | 0/0 | +10,340.60 | -157.70 | +56.39 | 12/9 | -23,374.57 |
| `unconfirmed_recovery` | strict | 31 | +4,599.69 | -16,280.78 | -20,880.47 | -20 | -1 | 1/0 | -3,896.28 | -18,872.72 | -2,007.75 | 20/15 | -44,153.73 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `8` across `2` active days
- Trades with positive `peak_pts > 0` that ended negative: **`4`** (of which `≥+5%`: **`1`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-24 | 4 | +27,363.59 | +44,071.40 | net_rs |
| 2026-12-28 | 4 | +8,706.11 | +16,032.28 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+8,706.11`, closed peak `+16,032.28`, metric `net_rs`)
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:05:26→10:09:23 `NIFTY|OPT|2026-12-29|25300|PE` 137.60→123.25 | peak `+1.85 pts (+1.3%)` worst `-14.400000000000006` | `STOP (premium -10.5 %)` | **-11,473.16**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 113.05→98.30 | peak `+0.55 pts (+0.5%)` worst `-11.650000000000006` | `STOP (premium -10.7 %)` | **-13,687.83**
- 10:19:47→10:44:17 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→165.24 | peak `+29.20 pts (+21.3%)` worst `-6.599999999999994` | `TARGET (premium +21.4 %)` | **+17,834.82**
