# Agent 036 Evidence Dossier — `conductor_g1`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Room to a level
- **Code pointer**: `apex/engine/conductor.py GUARDS and AdaptiveConductor.admit`
- **Exact mechanic (Doc 209/choices)**: Main-family entries add R-023 for room to the nearest level. Policy tag g1.
- **Prior candidate hypothesis (treat as unverified)**: Convert measured room to estimated premium payoff after order cost at the actual strike before applying the level test. | Risk: Large volatility changes can invalidate a directional approximation. | Check: Reject if level-near entries reclassified as affordable fail to earn positive net.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `123 of 199`, losing days `16 of 25`, avg `+0.07`, ex-best2 `-0.78`, cause: Room-to-level rule separates nothing, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +181,973.35 | +280,267.00 | +98,293.65 | +4,043.85 | -2,639.13 | 20/23/2 | -138,566.26 | -282,823.78 | 333 (164/169/0, 50.8%) | 26 | 137/247 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
| Early 22d (≤20 Nov) | 22 | +448,191.84 | +499,138.25 | +50,946.41 | +20,372.36 | +7,529.55 | 12/10/0 | +127,652.23 | -40,152.35 | 156 (90/66/0, 42.3%) | 13 | 50/136 | 2026-11-17 (+212,308.72) / 2026-10-30 (-28,067.75) |
| Later 23d (≥23 Nov) | 23 | -266,218.49 | -218,871.25 | +47,347.24 | -11,574.72 | -5,782.74 | 8/13/2 | -348,677.22 | -282,823.78 | 177 (74/103/0, 58.2%) | 13 | 87/111 | 2026-12-01 (+43,868.99) / 2026-12-22 (-74,962.64) |
| 21–24 Dec | 4 | -91,438.92 | -85,943.00 | +5,495.92 | -22,859.73 | -12,454.38 | 2/2/0 | -102,697.73 | -102,697.73 | 30 (11/19/0, 63.3%) | 2 | 19/11 | 2026-12-23 (+8,432.47) / 2026-12-22 (-74,962.64) |
| Strict whole | 32 | -38,790.01 | +26,893.75 | +65,683.76 | -1,212.19 | -2,819.55 | 12/18/2 | -297,741.22 | -247,890.37 | 235 (109/126/0, 53.6%) | 18 | 109/159 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
- Defective 19 Oct (excluded above): `+195,042.50`, closes `15`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'touch/sweep': 65, 'sweep/sweep': 137, 'touch/touch': 51, 'sweep/touch': 80}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+280,267.00` → after-fee `+181,973.35` (fees `+98,293.65`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,043.85` vs `conductor` `-824.51`, vs `futures_only` `+952.67`, vs `random_entry` `+7,910.92`
- Daily Pearson corr: vs `conductor` `0.277`, vs `futures_only` `0.131`, vs `random_entry` `-0.169`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_g2` (81.0%, 295/333 vs 326), `conductor_ts` (74.7%, 324/333 vs 425), `conductor_rt` (74.7%, 324/333 vs 425), `conductor_m` (74.7%, 324/333 vs 425), `conductor_f2` (74.7%, 324/333 vs 425), `conductor_alt` (74.7%, 324/333 vs 425)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 66 | 19.7% | -249,963.40 | -3,787.32 | +17,032.65 |
| `COUNCIL SL` | 55 | 0.0% | -995,525.45 | -18,100.46 | +16,254.95 |
| `COUNCIL BE_LOCK` | 50 | 98.0% | +195,780.16 | +3,915.60 | +17,514.09 |
| `COUNCIL STALL_LOCK` | 28 | 100.0% | +164,596.41 | +5,878.44 | +7,640.59 |
| `COUNCIL STALL` | 25 | 40.0% | -14,654.41 | -586.18 | +6,529.41 |
| `TIME (max hold 30 min)` | 21 | 66.7% | +39,102.64 | +1,862.03 | +5,604.36 |
| `COUNCIL TIME` | 12 | 100.0% | +337,198.92 | +28,099.91 | +4,961.08 |
| `COUNCIL TP` | 10 | 100.0% | +596,378.05 | +59,637.80 | +3,987.95 |
| `STOP (premium -10.2 %)` | 5 | 0.0% | -48,738.17 | -9,747.63 | +1,190.67 |
| `TARGET (premium +20.2 %)` | 5 | 100.0% | +93,888.39 | +18,777.68 | +1,583.61 |
| `STOP (premium -10.1 %)` | 4 | 0.0% | -41,835.21 | -10,458.80 | +1,086.71 |
| `STOP (premium -10.0 %)` | 4 | 0.0% | -40,986.65 | -10,246.66 | +1,034.40 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 40 | 111 | 56/55 | +174,839.60 | -18,118.49 | 9 | +161,526.78 |
| `UNCERTAIN` | 25 | 64 | 28/36 | -109,079.27 | -143,767.09 | 4 | -43,991.16 |
| `COMPRESSION` | 29 | 59 | 27/32 | +9,744.55 | -86,839.72 | 3 | -172,201.06 |
| `RANGE` | 28 | 56 | 29/27 | -26,019.69 | -86,157.60 | 6 | -26,947.20 |
| `WARMING` | 20 | 31 | 20/11 | +214,576.31 | +124,725.01 | 3 | +75,965.61 |
| `BREAKOUT` | 6 | 9 | 4/5 | -60,883.36 | -98,295.07 | 1 | -22,712.49 |
| `EXHAUSTION` | 2 | 3 | 0/3 | -21,204.79 | -10,774.30 | 0 | -10,430.49 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 159t, 53%W, +236,005.20, `PE`: 174t, 46%W, -54,031.85
- **Month**: `2026-10`: 60t, 52%W, +92,957.51 (fees +21,075.24), `2026-11`: 138t, 54%W, +316,711.82 (fees +39,969.18), `2026-12`: 135t, 43%W, -227,695.98 (fees +37,249.23)
- **Entry IST**: `09:15-09:44`: 46t, 59%W, +259,394.40, `09:45-10:29`: 60t, 35%W, -106,381.22, `10:30-11:59`: 78t, 47%W, -111,858.45, `12:00-13:59`: 105t, 56%W, +365,631.90, `14:00-14:59`: 44t, 45%W, -224,813.28
- **Hold sec**: `<30s`: 6t, 50%W, -35,308.12, `30-119s`: 44t, 18%W, -443,765.56, `120-599s`: 142t, 48%W, -140,760.16, `600-1799s`: 116t, 59%W, +734,292.40, `>=1800s`: 25t, 68%W, +67,514.79

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,999.35`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-40,284.69`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-40,030.53`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +181,973.35 | +124,539.82 | -57,433.53 | 10 | -1 | 1/0 | -57,226.95 | +48,896.39 | -106,329.92 | 0/0 | -79,835.46 |
| `failed_followthrough` | early | 22 | +448,191.84 | +373,104.02 | -75,087.82 | 6 | -1 | 1/0 | -72,721.54 | +14,363.34 | -89,451.16 | 0/0 | -97,489.75 |
| `failed_followthrough` | later | 23 | -266,218.49 | -248,564.20 | +17,654.29 | 4 | 0 | 0/0 | +15,494.59 | +34,533.05 | -16,878.76 | 0/0 | +3,965.63 |
| `failed_followthrough` | strict | 32 | -38,790.01 | -102,199.25 | -63,409.24 | 8 | 0 | 0/0 | -63,699.30 | +21,687.76 | -85,097.00 | 0/0 | -77,097.90 |
| `failed_thrust` | all | 45 | +181,973.35 | +231,884.13 | +49,910.78 | -13 | 0 | 0/0 | +59,404.70 | +48,369.90 | +1,540.88 | 13/10 | +24,898.16 |
| `failed_thrust` | early | 22 | +448,191.84 | +477,133.72 | +28,941.88 | -8 | -1 | 0/0 | +34,885.41 | +25,701.72 | +3,240.16 | 8/5 | +3,929.26 |
| `failed_thrust` | later | 23 | -266,218.49 | -245,249.59 | +20,968.90 | -5 | 1 | 0/0 | +24,519.29 | +22,668.18 | -1,699.28 | 5/5 | +3,788.39 |
| `failed_thrust` | strict | 32 | -38,790.01 | -26,777.47 | +12,012.54 | -8 | 2 | 0/0 | +18,815.95 | +11,975.39 | +37.15 | 8/8 | -6,818.83 |
| `premium_refusal` | all | 45 | +181,973.35 | +148,528.72 | -33,444.63 | 0 | 0 | 0/0 | -31,580.49 | -32,634.23 | -810.40 | 0/3 | -33,444.63 |
| `premium_refusal` | early | 22 | +448,191.84 | +414,747.21 | -33,444.63 | 0 | 0 | 0/0 | -31,580.49 | -32,634.23 | -810.40 | 0/3 | -33,444.63 |
| `premium_refusal` | later | 23 | -266,218.49 | -266,218.49 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -38,790.01 | -40,365.87 | -1,575.86 | 0 | 0 | 0/0 | -1,266.09 | -1,575.86 | +0.00 | 0/1 | -1,575.86 |
| `spread_toll` | all | 45 | +181,973.35 | +181,973.35 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +448,191.84 | +448,191.84 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -266,218.49 | -266,218.49 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -38,790.01 | -38,790.01 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +181,973.35 | +274,950.19 | +92,976.84 | -33 | -2 | 1/0 | +119,580.74 | +79,887.67 | +13,089.17 | 33/25 | +74,145.47 |
| `trend_conflict` | early | 22 | +448,191.84 | +510,498.82 | +62,306.98 | -16 | -2 | 1/0 | +75,460.74 | +47,819.05 | +14,487.93 | 16/12 | +43,475.61 |
| `trend_conflict` | later | 23 | -266,218.49 | -235,548.63 | +30,669.86 | -17 | 0 | 0/0 | +44,120.00 | +32,068.62 | -1,398.76 | 17/13 | +19,299.00 |
| `trend_conflict` | strict | 32 | -38,790.01 | -6,259.34 | +32,530.67 | -24 | -1 | 1/0 | +53,312.72 | +28,289.68 | +4,240.99 | 24/20 | +13,699.30 |
| `unconfirmed_recovery` | all | 45 | +181,973.35 | +129,634.79 | -52,338.56 | -34 | 4 | 1/0 | -20,500.47 | -69,054.02 | +16,715.46 | 34/39 | -77,625.34 |
| `unconfirmed_recovery` | early | 22 | +448,191.84 | +377,901.14 | -70,290.70 | -19 | 1 | 1/0 | -50,614.96 | -97,378.33 | +27,087.63 | 19/23 | -92,636.02 |
| `unconfirmed_recovery` | later | 23 | -266,218.49 | -248,266.35 | +17,952.14 | -15 | 3 | 0/0 | +30,114.49 | +28,324.31 | -10,372.17 | 15/16 | -7,334.64 |
| `unconfirmed_recovery` | strict | 32 | -38,790.01 | -34,262.40 | +4,527.61 | -25 | 3 | 1/0 | +25,506.05 | +6,843.59 | -2,315.98 | 25/25 | -20,759.17 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `112` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`58`** (of which `≥+5%`: **`22`**, `≥+10%`: **`6`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`7`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | -1,332.50 | +4,719.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | -2,115.75 | +19,578.00 | pnl_rs(gross) |
| 2026-12-18 | 4 | +25,428.00 | +25,428.00 | pnl_rs(gross) |
| 2026-12-21 | 2 | +33,900.75 | +33,900.75 | pnl_rs(gross) |
| 2026-12-22 | 19 | -63,355.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | -5,084.57 | +18,860.02 | net_rs |
| 2026-12-24 | 3 | +6,321.02 | +20,810.44 | net_rs |
| 2026-12-28 | 2 | +1,370.12 | +16,032.28 | net_rs |

### 2026-12-28 Trades (2 closes, day close `+1,370.12`, closed peak `+16,032.28`, metric `net_rs`)
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 113.05→98.30 | peak `+0.55 pts (+0.5%)` worst `-11.650000000000006` | `STOP (premium -10.7 %)` | **-14,662.16**
