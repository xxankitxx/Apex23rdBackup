# Agent 050 Evidence Dossier — `conductor_sl`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Same-side history
- **Code pointer**: `apex/engine/conductor.py AdaptiveConductor._read_tape and admit`
- **Exact mechanic (Doc 209/choices)**: The side lock reads up to 12 C20 outcomes per side. From three observations onward it compares nonpositive gross trades with positive ones. Policy tag sidelock.
- **Prior candidate hypothesis (treat as unverified)**: Collapse copies of the same source episode into one directional observation before applying the existing vote. | Risk: Deduplication may leave sparse independent evidence. | Check: Reject if changes in the vote do not reduce false refusals after grouping by source episode.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `104 of 171`, losing days `18 of 28`, avg `+0.05`, ex-best2 `-0.89`, cause: Same pool as conductor_m; the side lock refuses winners and losers alike, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +190,918.51 | +287,764.75 | +96,846.24 | +4,242.63 | -5,270.21 | 18/26/1 | -79,922.84 | -332,004.98 | 319 (164/155/0, 48.6%) | 23 | 125/261 | 2026-11-17 (+169,135.57) / 2026-12-22 (-58,338.58) |
| Early 22d (≤20 Nov) | 22 | +463,440.69 | +519,993.50 | +56,552.81 | +21,065.49 | +4,939.19 | 13/9/0 | +192,599.34 | -55,333.45 | 176 (107/69/0, 39.2%) | 13 | 60/149 | 2026-11-17 (+169,135.57) / 2026-11-03 (-29,008.50) |
| Later 23d (≥23 Nov) | 23 | -272,522.18 | -232,228.75 | +40,293.43 | -11,848.79 | -16,128.10 | 5/17/1 | -353,532.85 | -332,004.98 | 143 (57/86/0, 60.1%) | 10 | 65/112 | 2026-11-25 (+45,453.78) / 2026-12-22 (-58,338.58) |
| 21–24 Dec | 4 | -84,638.45 | -79,768.00 | +4,870.45 | -21,159.61 | -18,108.26 | 1/3/0 | -78,637.78 | -94,555.09 | 19 (6/13/0, 68.4%) | 1 | 15/5 | 2026-12-24 (+9,916.64) / 2026-12-22 (-58,338.58) |
| Strict whole | 32 | -53,295.26 | +7,390.50 | +60,685.76 | -1,665.48 | -14,100.92 | 11/20/1 | -269,973.18 | -304,639.05 | 209 (99/110/0, 52.6%) | 16 | 92/161 | 2026-11-17 (+169,135.57) / 2026-12-22 (-58,338.58) |
- Defective 19 Oct (excluded above): `+112,052.88`, closes `12`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 61, 'touch/sweep': 66, 'sweep/sweep': 125, 'touch/touch': 67}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+287,764.75` → after-fee `+190,918.51` (fees `+96,846.24`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,242.63` vs `conductor` `-625.73`, vs `futures_only` `+1,151.45`, vs `random_entry` `+8,109.70`
- Daily Pearson corr: vs `conductor` `0.344`, vs `futures_only` `0.139`, vs `random_entry` `-0.165`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (74.2%, 317/319 vs 425), `conductor_rt` (74.2%, 317/319 vs 425), `conductor_m` (74.2%, 317/319 vs 425), `conductor_f2` (74.2%, 317/319 vs 425), `conductor_alt` (74.2%, 317/319 vs 425), `conductor_wp60` (74.0%, 304/319 vs 396)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 54 | 14.8% | -257,122.06 | -4,761.52 | +14,919.06 |
| `COUNCIL STALL_LOCK` | 43 | 100.0% | +253,627.00 | +5,898.30 | +12,304.25 |
| `COUNCIL SL` | 41 | 0.0% | -851,060.36 | -20,757.57 | +13,320.86 |
| `COUNCIL BE_LOCK` | 35 | 97.1% | +114,336.58 | +3,266.76 | +12,283.42 |
| `TIME (max hold 30 min)` | 22 | 59.1% | +37,543.59 | +1,706.53 | +5,973.91 |
| `COUNCIL STALL` | 20 | 40.0% | -14,245.39 | -712.27 | +5,473.64 |
| `COUNCIL TIME` | 8 | 100.0% | +245,641.03 | +30,705.13 | +3,523.47 |
| `COUNCIL TP` | 8 | 100.0% | +529,307.33 | +66,163.42 | +3,504.17 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -51,244.68 | -10,248.94 | +1,288.93 |
| `TARGET (premium +20.2 %)` | 5 | 100.0% | +91,779.12 | +18,355.82 | +1,551.13 |
| `STOP (premium -10.2 %)` | 4 | 0.0% | -41,655.29 | -10,413.82 | +997.79 |
| `TARGET (premium +20.1 %)` | 4 | 100.0% | +63,471.95 | +15,867.99 | +1,138.05 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 37 | 102 | 54/48 | +181,074.45 | +10,639.81 | 8 | +77,089.14 |
| `COMPRESSION` | 30 | 56 | 30/26 | +58,342.59 | -22,852.29 | 3 | -95,714.75 |
| `RANGE` | 31 | 49 | 24/25 | -70,506.40 | -115,481.13 | 3 | -36,325.05 |
| `UNCERTAIN` | 20 | 43 | 16/27 | -130,483.26 | -157,744.67 | 4 | -56,345.57 |
| `WARMING` | 28 | 43 | 27/16 | +218,640.82 | +105,097.89 | 3 | +79,442.83 |
| `BREAKOUT` | 10 | 13 | 6/7 | -76,993.26 | -123,731.58 | 1 | -38,561.77 |
| `EXHAUSTION` | 8 | 9 | 4/5 | -6,135.99 | -23,199.62 | 1 | +140.35 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 155t, 57%W, +288,055.88, `PE`: 164t, 46%W, -97,137.37
- **Month**: `2026-10`: 75t, 56%W, +108,366.92 (fees +24,619.83), `2026-11`: 131t, 63%W, +381,455.18 (fees +40,921.32), `2026-12`: 113t, 35%W, -298,903.59 (fees +31,305.09)
- **Entry IST**: `09:15-09:44`: 62t, 60%W, +271,098.89, `09:45-10:29`: 73t, 45%W, +5,156.38, `10:30-11:59`: 60t, 47%W, -91,700.09, `12:00-13:59`: 87t, 55%W, +220,983.85, `14:00-14:59`: 37t, 49%W, -214,620.52
- **Hold sec**: `<30s`: 5t, 40%W, -35,178.95, `30-119s`: 32t, 19%W, -392,368.58, `120-599s`: 132t, 50%W, -72,203.60, `600-1799s`: 117t, 59%W, +583,189.46, `>=1800s`: 33t, 64%W, +107,480.18

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-09 `25000PE` 409.0s `COUNCIL TP` `+81,019.30`; 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+78,056.56`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`; 2026-10-26 `22450CE` 705.0s `COUNCIL FWD_TRAIL` `+73,194.36`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+71,062.51`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-59,049.38`; 2026-11-09 `24900CE` 194.0s `COUNCIL SL` `-36,750.51`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-35,734.23`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-30,801.59`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-30,661.01`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +173,938.95 | +141,414.38 | -32,524.57 | 12 | -3 | 0/0 | -32,684.20 | -16,114.98 | -16,409.59 | 0/0 | -47,086.23 |
| `failed_followthrough` | early | 22 | +463,440.69 | +430,357.12 | -33,083.57 | 7 | -3 | 0/0 | -32,707.18 | -19,858.29 | -13,225.28 | 0/0 | -47,129.88 |
| `failed_followthrough` | later | 22 | -289,501.74 | -288,942.74 | +559.00 | 5 | 0 | 0/0 | +22.98 | +3,743.31 | -3,184.31 | 0/0 | -14,002.66 |
| `failed_followthrough` | strict | 31 | -70,274.82 | -109,250.33 | -38,975.51 | 9 | 1 | 0/0 | -38,596.49 | -12,323.04 | -26,652.47 | 0/0 | -52,437.61 |
| `failed_thrust` | all | 44 | +173,938.95 | +263,618.10 | +89,679.15 | -17 | -3 | 0/0 | +100,901.37 | +80,655.15 | +9,024.00 | 17/8 | +61,785.49 |
| `failed_thrust` | early | 22 | +463,440.69 | +503,988.03 | +40,547.34 | -10 | -2 | 0/0 | +47,962.96 | +36,764.06 | +3,783.28 | 10/6 | +12,653.68 |
| `failed_thrust` | later | 22 | -289,501.74 | -240,369.93 | +49,131.81 | -7 | -1 | 0/0 | +52,938.41 | +43,891.09 | +5,240.72 | 7/2 | +27,575.53 |
| `failed_thrust` | strict | 31 | -70,274.82 | -25,248.10 | +45,026.72 | -11 | -1 | 0/0 | +52,837.80 | +38,219.21 | +6,807.51 | 11/6 | +25,205.86 |
| `premium_refusal` | all | 44 | +173,938.95 | +161,664.31 | -12,274.64 | 0 | 0 | 0/0 | -11,213.89 | -16,011.27 | +3,736.63 | 0/1 | -12,274.64 |
| `premium_refusal` | early | 22 | +463,440.69 | +451,166.05 | -12,274.64 | 0 | 0 | 0/0 | -11,213.89 | -16,011.27 | +3,736.63 | 0/1 | -12,274.64 |
| `premium_refusal` | later | 22 | -289,501.74 | -289,501.74 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -70,274.82 | -70,274.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +173,938.95 | +173,938.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +463,440.69 | +463,440.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -289,501.74 | -289,501.74 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -70,274.82 | -70,274.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +173,938.95 | +311,714.96 | +137,776.01 | -33 | -1 | 0/0 | +160,456.36 | +122,810.23 | +14,965.78 | 33/20 | +117,955.15 |
| `trend_conflict` | early | 22 | +463,440.69 | +548,062.25 | +84,621.56 | -15 | 0 | 0/0 | +95,296.76 | +67,478.90 | +17,142.66 | 15/11 | +64,800.70 |
| `trend_conflict` | later | 22 | -289,501.74 | -236,347.29 | +53,154.45 | -18 | -1 | 0/0 | +65,159.60 | +55,331.33 | -2,176.88 | 18/9 | +34,655.81 |
| `trend_conflict` | strict | 31 | -70,274.82 | +30,359.20 | +100,634.02 | -25 | 0 | 0/0 | +117,152.34 | +91,933.44 | +8,700.58 | 25/13 | +80,813.16 |
| `unconfirmed_recovery` | all | 44 | +173,938.95 | +119,301.03 | -54,637.92 | -31 | 3 | 1/0 | -21,172.49 | -96,771.57 | +42,133.65 | 31/38 | -89,705.89 |
| `unconfirmed_recovery` | early | 22 | +463,440.69 | +428,329.99 | -35,110.70 | -16 | 2 | 0/0 | -15,762.82 | -92,857.71 | +57,747.01 | 16/23 | -70,178.67 |
| `unconfirmed_recovery` | later | 22 | -289,501.74 | -309,028.96 | -19,527.22 | -15 | 1 | 1/0 | -5,409.67 | -3,913.86 | -15,613.36 | 15/15 | -34,940.62 |
| `unconfirmed_recovery` | strict | 31 | -70,274.82 | -67,145.92 | +3,128.90 | -23 | 1 | 1/0 | +24,011.65 | +3,273.46 | -144.56 | 23/21 | -29,501.98 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `107` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`60`** (of which `≥+5%`: **`26`**, `≥+10%`: **`7`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 5 | -53,615.25 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 7 | -24,563.98 | +8,273.40 | net_rs |
| 2026-12-24 | 5 | +8,386.29 | +29,737.73 | net_rs |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+17,191.11`, closed peak `+17,191.11`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-22,062.04**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
