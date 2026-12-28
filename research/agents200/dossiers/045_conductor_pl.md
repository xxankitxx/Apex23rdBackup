# Agent 045 Evidence Dossier — `conductor_pl`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Opening-range distance
- **Code pointer**: `apex/engine/conductor.py pair_late and index_move`
- **Exact mechanic (Doc 209/choices)**: Opening Range can be declined after a directional move of at least 0.5% from the index open. Policy tag pl.
- **Prior candidate hypothesis (treat as unverified)**: Scale the measured move by the completed opening range to separate a meaningful extension from an ordinary move on a volatile day. | Risk: A very wide initial range can authorize an exhausted chase. | Check: Reject if reclassified breaks fail to improve net across both narrow and wide opening ranges.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `- of 0`, losing days `- of -`, avg `-`, ex-best2 `-`, cause: no trade yet, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +201,619.88 | +244,656.75 | +43,036.87 | +4,480.44 | +1,899.95 | 26/16/3 | +79,133.96 | -137,854.32 | 155 (75/80/0, 51.6%) | 10 | 44/164 | 2026-11-20 (+65,473.86) / 2026-12-22 (-31,916.52) |
| Early 22d (≤20 Nov) | 22 | +228,124.80 | +250,484.00 | +22,359.20 | +10,369.31 | +5,997.17 | 16/6/0 | +105,638.88 | -18,888.62 | 79 (43/36/0, 45.6%) | 7 | 19/89 | 2026-11-20 (+65,473.86) / 2026-11-03 (-18,888.62) |
| Later 23d (≥23 Nov) | 23 | -26,504.92 | -5,827.25 | +20,677.67 | -1,152.39 | +0.00 | 10/10/3 | -85,856.69 | -137,854.32 | 76 (32/44/0, 57.9%) | 3 | 25/75 | 2026-11-25 (+32,366.57) / 2026-12-22 (-31,916.52) |
| 21–24 Dec | 4 | -21,553.23 | -16,877.25 | +4,675.98 | -5,388.31 | -2,849.16 | 1/2/1 | -37,614.83 | -37,614.83 | 17 (6/11/0, 64.7%) | 1 | 7/13 | 2026-12-24 (+16,061.60) / 2026-12-22 (-31,916.52) |
| Strict whole | 32 | +89,088.09 | +118,722.50 | +29,634.41 | +2,784.00 | +936.59 | 17/12/3 | -8,752.34 | -125,136.29 | 108 (50/58/0, 53.7%) | 7 | 34/109 | 2026-11-20 (+65,473.86) / 2026-12-22 (-31,916.52) |
- Defective 19 Oct (excluded above): `+13,876.51`, closes `3`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'touch/sweep': 39, 'sweep/sweep': 44, 'touch/touch': 53, 'sweep/touch': 19}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+244,656.75` → after-fee `+201,619.88` (fees `+43,036.87`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,480.44` vs `conductor` `-387.92`, vs `futures_only` `+1,389.26`, vs `random_entry` `+8,347.51`
- Daily Pearson corr: vs `conductor` `0.948`, vs `futures_only` `0.309`, vs `random_entry` `-0.219`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor` (90.5%, 153/155 vs 167), `conductor_pf` (89.5%, 153/155 vs 169), `conductor_pp` (81.5%, 137/155 vs 150), `apex_edge` (77.7%, 122/155 vs 124), `edge_gate_trail` (69.9%, 116/155 vs 127), `edge_gate_only` (65.7%, 109/155 vs 120)

## 2b. Full-Engine Account Table (Doc 205/208, 45 non-defect days)
- Net: `+201,619.88`, Trades: `155` (`75W/80L`), Fees: `+43,036.87`, ≥20%: `10`
- Total `surrenderedFromPositivePeak` across all days: `+0.00` (0 days gave back from positive booked peak)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TIME (max hold 30 min)` | 35 | 68.6% | +91,004.82 | +2,600.14 | +9,595.68 |
| `STOP (premium -10.1 %)` | 10 | 0.0% | -100,810.58 | -10,081.06 | +2,556.58 |
| `STOP (premium -10.2 %)` | 7 | 0.0% | -72,903.40 | -10,414.77 | +1,767.40 |
| `TARGET (premium +20.2 %)` | 7 | 100.0% | +126,364.52 | +18,052.07 | +2,140.48 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 6 | 0.0% | -54,711.62 | -9,118.60 | +1,492.87 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -50,747.60 | -10,149.52 | +1,279.35 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +90,961.37 | +18,192.27 | +1,585.63 |
| `STOP (premium -10.3 %)` | 5 | 0.0% | -52,375.29 | -10,475.06 | +1,347.04 |
| `STOP (premium -10.4 %)` | 4 | 0.0% | -46,437.78 | -11,609.44 | +1,025.53 |
| `TARGET (premium +20.4 %)` | 3 | 100.0% | +53,894.49 | +17,964.83 | +903.76 |
| `TARGET (premium +20.0 %)` | 3 | 100.0% | +54,583.57 | +18,194.52 | +913.43 |
| `STOP (premium -10.5 %)` | 3 | 0.0% | -28,643.43 | -9,547.81 | +716.18 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 33 | 62 | 26/36 | -43,178.65 | -67,836.26 | 2 | -30,999.74 |
| `COMPRESSION` | 22 | 31 | 17/14 | +150,588.68 | +123,434.35 | 3 | +109,633.93 |
| `UNCERTAIN` | 14 | 21 | 14/7 | +117,395.12 | +94,168.75 | 2 | +72,981.52 |
| `RANGE` | 15 | 18 | 6/12 | -24,413.93 | -58,199.62 | 1 | -15,616.79 |
| `WARMING` | 10 | 12 | 8/4 | +31,013.37 | -6,743.79 | 1 | -15,173.39 |
| `EXHAUSTION` | 8 | 8 | 3/5 | -9,910.68 | -26,974.31 | 1 | -11,863.41 |
| `BREAKOUT` | 3 | 3 | 1/2 | -19,887.00 | -26,890.83 | 0 | -19,887.00 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 70t, 53%W, +221,157.22, `PE`: 85t, 45%W, -19,537.34
- **Month**: `2026-10`: 41t, 51%W, +101,959.36 (fees +11,650.89), `2026-11`: 54t, 61%W, +220,687.50 (fees +15,317.75), `2026-12`: 60t, 35%W, -121,026.98 (fees +16,068.23)
- **Entry IST**: `09:15-09:44`: 41t, 54%W, +150,644.34, `09:45-10:29`: 43t, 40%W, -44,730.33, `10:30-11:59`: 29t, 34%W, -27,285.10, `12:00-13:59`: 30t, 63%W, +105,214.48, `14:00-14:59`: 12t, 58%W, +17,776.49
- **Hold sec**: `<30s`: 1t, 0%W, -15,278.49, `30-119s`: 23t, 26%W, -86,077.11, `120-599s`: 45t, 38%W, -6,357.72, `600-1799s`: 44t, 57%W, +196,993.59, `>=1800s`: 42t, 64%W, +112,339.61

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-30 `22950CE` 2716.4s `BOOK at 23100 23100.0 (locked +18 % at 11:48:32)` `+31,569.41`; 2026-11-20 `25450CE` 1071.2s `TARGET (premium +20.3 %)` `+25,277.57`; 2026-10-27 `22700CE` 49.0s `BOOK at PDH 22794.9 (locked +18 % at 10:01:24)` `+23,226.37`; 2026-11-20 `25400CE` 254.2s `TARGET (premium +20.2 %)` `+22,125.47`; 2026-10-23 `22850PE` 168.7s `TARGET (premium +21.0 %)` `+21,187.23`
**Losers**: 2026-12-08 `26050PE` 17.8s `STOP (premium -10.4 %)` `-15,278.49`; 2026-12-01 `25950CE` 912.8s `STOP (premium -11.3 %)` `-14,944.75`; 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %)` `-14,529.11`; 2026-10-23 `22450CE` 1715.6s `STOP (premium -11.1 %)` `-13,322.76`; 2026-12-24 `25400PE` 237.2s `STOP (premium -10.3 %)` `-13,133.18`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +201,606.91 | +186,506.62 | -15,100.29 | 5 | 1 | 0/0 | -15,097.87 | -20,555.72 | +5,455.43 | 0/0 | -27,598.30 |
| `failed_followthrough` | early | 22 | +228,124.80 | +235,789.16 | +7,664.36 | 2 | 0 | 0/0 | +7,431.55 | -2,234.96 | +9,899.32 | 0/0 | -4,833.65 |
| `failed_followthrough` | later | 23 | -26,517.89 | -49,282.54 | -22,764.65 | 3 | 1 | 0/0 | -22,529.42 | -18,320.76 | -4,443.89 | 0/0 | -29,593.73 |
| `failed_followthrough` | strict | 32 | +89,075.12 | +69,448.79 | -19,626.33 | 4 | 1 | 0/0 | -19,381.86 | -19,362.02 | -264.31 | 0/0 | -31,355.10 |
| `failed_thrust` | all | 45 | +201,606.91 | +201,345.88 | -261.03 | -15 | 2 | 1/0 | +11,965.79 | -10,274.77 | +10,013.74 | 15/12 | -24,274.07 |
| `failed_thrust` | early | 22 | +228,124.80 | +225,447.01 | -2,677.79 | -9 | 1 | 1/0 | +5,057.23 | -13,753.40 | +11,075.61 | 9/8 | -26,690.83 |
| `failed_thrust` | later | 23 | -26,517.89 | -24,101.13 | +2,416.76 | -6 | 1 | 0/0 | +6,908.56 | +3,478.63 | -1,061.87 | 6/4 | -12,994.56 |
| `failed_thrust` | strict | 32 | +89,075.12 | +65,683.97 | -23,391.15 | -9 | 2 | 1/0 | -15,676.81 | -27,279.32 | +3,888.17 | 9/8 | -35,029.39 |
| `premium_refusal` | all | 45 | +201,606.91 | +180,899.45 | -20,707.46 | 0 | 0 | 0/0 | -20,103.02 | -20,707.46 | +0.00 | 0/1 | -20,707.46 |
| `premium_refusal` | early | 22 | +228,124.80 | +207,417.34 | -20,707.46 | 0 | 0 | 0/0 | -20,103.02 | -20,707.46 | +0.00 | 0/1 | -20,707.46 |
| `premium_refusal` | later | 23 | -26,517.89 | -26,517.89 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +89,075.12 | +89,075.12 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +201,606.91 | +201,606.91 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +228,124.80 | +228,124.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -26,517.89 | -26,517.89 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +89,075.12 | +89,075.12 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +201,606.91 | +237,149.23 | +35,542.32 | -26 | 0 | 1/0 | +55,093.66 | +39,245.11 | -3,702.79 | 26/18 | +14,542.84 |
| `trend_conflict` | early | 22 | +228,124.80 | +230,282.56 | +2,157.76 | -11 | 1 | 1/0 | +11,329.81 | +3,128.74 | -970.98 | 11/10 | -11,803.60 |
| `trend_conflict` | later | 23 | -26,517.89 | +6,866.67 | +33,384.56 | -15 | -1 | 0/0 | +43,763.85 | +36,116.37 | -2,731.81 | 15/8 | +12,385.08 |
| `trend_conflict` | strict | 32 | +89,075.12 | +109,395.96 | +20,320.84 | -18 | 0 | 1/0 | +33,228.96 | +18,948.82 | +1,372.02 | 18/11 | -678.64 |
| `unconfirmed_recovery` | all | 45 | +201,606.91 | +146,442.27 | -55,164.64 | -33 | 0 | 1/0 | -24,408.57 | -54,290.39 | -874.25 | 33/31 | -83,743.44 |
| `unconfirmed_recovery` | early | 22 | +228,124.80 | +172,983.67 | -55,141.13 | -18 | 0 | 1/0 | -36,787.73 | -59,727.94 | +4,586.81 | 18/20 | -83,719.93 |
| `unconfirmed_recovery` | later | 23 | -26,517.89 | -26,541.40 | -23.51 | -15 | 0 | 0/0 | +12,379.16 | +5,437.55 | -5,461.06 | 15/11 | -17,626.93 |
| `unconfirmed_recovery` | strict | 32 | +89,075.12 | +72,411.52 | -16,663.60 | -23 | -2 | 1/0 | +2,863.30 | -12,208.24 | -4,455.36 | 23/18 | -42,820.81 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `4` across `1` active days
- Trades with positive `peak_pts > 0` that ended negative: **`2`** (of which `≥+5%`: **`0`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-28 | 4 | +13,870.18 | +16,032.28 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+13,870.18`, closed peak `+16,032.28`, metric `net_rs`)
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:05:26→10:09:23 `NIFTY|OPT|2026-12-29|25300|PE` 137.60→123.25 | peak `+1.85 pts (+1.3%)` worst `-13.950000000000003` | `STOP (premium -10.5 %, hard stop -10 %)` | **-11,473.16**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 113.05→98.30 | peak `+0.55 pts (+0.5%)` worst `-11.650000000000006` | `STOP (premium -10.7 %)` | **-13,687.83**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
