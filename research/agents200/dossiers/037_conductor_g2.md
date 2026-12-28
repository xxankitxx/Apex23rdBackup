# Agent 037 Evidence Dossier — `conductor_g2`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Room to an extreme
- **Code pointer**: `apex/engine/conductor.py GUARDS and AdaptiveConductor.admit`
- **Exact mechanic (Doc 209/choices)**: The main tier adds R-024 using room to the session extreme. Policy tag g2.
- **Prior candidate hypothesis (treat as unverified)**: Tag previously rejected extremes separately from first visits. Admit a new break only on expanding fixed-strike bid support where a repeated rejection formerly blocked it. | Risk: The same level can fail again. | Check: Reject if repeated visits with improved bid support have no higher paid payoff than first visits.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `116 of 189`, losing days `17 of 25`, avg `-0.83`, ex-best2 `-1.58`, cause: Rule also refuses entries that have just broken the day's extreme (negative room), prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +185,937.22 | +277,998.50 | +92,061.28 | +4,131.94 | -2,059.89 | 20/24/1 | -102,192.72 | -298,666.98 | 326 (165/161/0, 49.4%) | 21 | 135/247 | 2026-11-17 (+219,874.47) / 2026-12-15 (-71,909.88) |
| Early 22d (≤20 Nov) | 22 | +419,258.49 | +468,858.00 | +49,599.51 | +19,057.20 | +5,453.12 | 12/10/0 | +141,233.96 | -38,585.91 | 161 (93/68/0, 42.2%) | 12 | 52/139 | 2026-11-17 (+219,874.47) / 2026-10-30 (-28,067.75) |
| Later 23d (≥23 Nov) | 23 | -233,321.27 | -190,859.50 | +42,461.77 | -10,144.40 | -9,185.15 | 8/14/1 | -336,933.97 | -298,666.98 | 165 (72/93/0, 56.4%) | 9 | 83/108 | 2026-12-01 (+68,255.47) / 2026-12-15 (-71,909.88) |
| 21–24 Dec | 4 | -56,071.53 | -48,841.00 | +7,230.53 | -14,017.88 | -11,782.51 | 1/3/0 | -57,618.45 | -61,402.54 | 29 (14/15/0, 51.7%) | 2 | 18/12 | 2026-12-24 (+5,331.01) / 2026-12-22 (-37,837.51) |
| Strict whole | 32 | +7,856.47 | +68,155.75 | +60,299.28 | +245.51 | -6,541.05 | 11/20/1 | -280,273.47 | -279,010.92 | 221 (105/116/0, 52.5%) | 14 | 102/157 | 2026-11-17 (+219,874.47) / 2026-12-15 (-71,909.88) |
- Defective 19 Oct (excluded above): `+195,042.50`, closes `15`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'touch/sweep': 64, 'sweep/sweep': 135, 'touch/touch': 56, 'sweep/touch': 71}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+277,998.50` → after-fee `+185,937.22` (fees `+92,061.28`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,131.94` vs `conductor` `-736.42`, vs `futures_only` `+1,040.76`, vs `random_entry` `+7,999.01`
- Daily Pearson corr: vs `conductor` `0.217`, vs `futures_only` `-0.043`, vs `random_entry` `-0.117`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_g1` (81.0%, 295/326 vs 333), `conductor_ts` (73.0%, 317/326 vs 425), `conductor_rt` (73.0%, 317/326 vs 425), `conductor_m` (73.0%, 317/326 vs 425), `conductor_f2` (73.0%, 317/326 vs 425), `conductor_alt` (73.0%, 317/326 vs 425)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 64 | 17.2% | -289,269.73 | -4,519.84 | +15,606.73 |
| `COUNCIL SL` | 46 | 0.0% | -805,489.61 | -17,510.64 | +13,009.61 |
| `COUNCIL BE_LOCK` | 45 | 97.8% | +153,492.73 | +3,410.95 | +14,308.02 |
| `COUNCIL STALL_LOCK` | 35 | 100.0% | +207,924.11 | +5,940.69 | +9,637.39 |
| `COUNCIL STALL` | 27 | 44.4% | -12,475.14 | -462.04 | +7,122.39 |
| `TIME (max hold 30 min)` | 26 | 65.4% | +47,222.34 | +1,816.24 | +6,942.16 |
| `COUNCIL TIME` | 11 | 100.0% | +346,081.02 | +31,461.91 | +4,749.98 |
| `COUNCIL TP` | 8 | 100.0% | +462,362.91 | +57,795.36 | +3,095.59 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -50,484.09 | -10,096.82 | +1,275.84 |
| `STOP (premium -10.2 %)` | 5 | 0.0% | -48,738.17 | -9,747.63 | +1,190.67 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -51,520.38 | -10,304.08 | +1,324.13 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +86,771.36 | +17,354.27 | +1,524.64 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 42 | 113 | 57/56 | +212,271.88 | +20,700.20 | 9 | +182,092.03 |
| `COMPRESSION` | 31 | 63 | 34/29 | +65,303.78 | -488.69 | 3 | -84,674.48 |
| `RANGE` | 29 | 57 | 29/28 | -23,160.34 | -50,436.56 | 6 | +22,425.23 |
| `UNCERTAIN` | 25 | 56 | 25/31 | -157,786.12 | -179,911.59 | 1 | -67,202.14 |
| `WARMING` | 21 | 30 | 17/13 | +114,276.44 | +24,425.14 | 1 | -17,941.42 |
| `BREAKOUT` | 5 | 6 | 3/3 | -14,194.12 | -51,605.83 | 1 | -26,842.75 |
| `EXHAUSTION` | 1 | 1 | 0/1 | -10,774.30 | +0.00 | 0 | +0.00 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 161t, 52%W, +137,384.64, `PE`: 165t, 50%W, +48,552.58
- **Month**: `2026-10`: 61t, 51%W, +36,232.16 (fees +18,400.34), `2026-11`: 136t, 57%W, +374,785.56 (fees +39,612.19), `2026-12`: 129t, 44%W, -225,080.50 (fees +34,048.75)
- **Entry IST**: `09:15-09:44`: 42t, 57%W, +171,340.70, `09:45-10:29`: 57t, 33%W, -155,194.41, `10:30-11:59`: 74t, 49%W, -91,889.02, `12:00-13:59`: 110t, 60%W, +459,427.53, `14:00-14:59`: 43t, 47%W, -197,747.58
- **Hold sec**: `<30s`: 5t, 60%W, -4,639.07, `30-119s`: 36t, 17%W, -390,905.85, `120-599s`: 135t, 47%W, -153,139.12, `600-1799s`: 119t, 60%W, +657,582.61, `>=1800s`: 31t, 68%W, +77,038.65

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+84,339.01`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+84,072.10`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+77,932.44`; 2026-12-01 `26050PE` 900.0s `COUNCIL TIME` `+72,685.56`; 2026-11-09 `25000PE` 409.0s `COUNCIL TP` `+68,884.15`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-69,963.34`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-47,707.86`; 2026-12-01 `25950PE` 174.0s `COUNCIL SL` `-33,858.66`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-30,911.66`; 2026-11-09 `24900CE` 194.0s `COUNCIL SL` `-30,641.15`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +185,937.22 | +122,756.38 | -63,180.84 | 10 | -2 | 1/0 | -62,061.82 | +41,409.85 | -104,590.69 | 0/0 | -85,582.77 |
| `failed_followthrough` | early | 22 | +419,258.49 | +337,608.60 | -81,649.89 | 7 | -1 | 1/0 | -79,465.90 | +15,826.31 | -97,476.20 | 0/0 | -104,051.82 |
| `failed_followthrough` | later | 23 | -233,321.27 | -214,852.22 | +18,469.05 | 3 | -1 | 0/0 | +17,404.08 | +25,583.54 | -7,114.49 | 0/0 | +2,532.46 |
| `failed_followthrough` | strict | 32 | +7,856.47 | -56,009.69 | -63,866.16 | 7 | -1 | 0/0 | -63,168.23 | +18,862.46 | -82,728.62 | 0/0 | -79,802.75 |
| `failed_thrust` | all | 45 | +185,937.22 | +238,450.75 | +52,513.53 | -15 | -1 | 0/0 | +63,735.41 | +45,335.05 | +7,178.48 | 15/12 | +27,019.85 |
| `failed_thrust` | early | 22 | +419,258.49 | +446,573.19 | +27,314.70 | -9 | -2 | 0/0 | +34,408.10 | +24,068.90 | +3,245.80 | 9/6 | +1,821.02 |
| `failed_thrust` | later | 23 | -233,321.27 | -208,122.44 | +25,198.83 | -6 | 1 | 0/0 | +29,327.31 | +21,266.15 | +3,932.68 | 6/6 | +6,070.02 |
| `failed_thrust` | strict | 32 | +7,856.47 | +20,813.06 | +12,956.59 | -10 | 1 | 0/0 | +21,571.95 | +11,257.46 | +1,699.13 | 10/10 | -5,874.78 |
| `premium_refusal` | all | 45 | +185,937.22 | +152,492.59 | -33,444.63 | 0 | 0 | 0/0 | -31,580.49 | -32,634.23 | -810.40 | 0/3 | -33,444.63 |
| `premium_refusal` | early | 22 | +419,258.49 | +385,813.86 | -33,444.63 | 0 | 0 | 0/0 | -31,580.49 | -32,634.23 | -810.40 | 0/3 | -33,444.63 |
| `premium_refusal` | later | 23 | -233,321.27 | -233,321.27 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +7,856.47 | +6,280.61 | -1,575.86 | 0 | 0 | 0/0 | -1,266.09 | -1,575.86 | +0.00 | 0/1 | -1,575.86 |
| `spread_toll` | all | 45 | +185,937.22 | +185,937.22 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +419,258.49 | +419,258.49 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -233,321.27 | -233,321.27 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +7,856.47 | +7,856.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +185,937.22 | +300,363.14 | +114,425.92 | -38 | -3 | 1/0 | +145,000.62 | +95,560.76 | +18,865.16 | 38/29 | +90,838.50 |
| `trend_conflict` | early | 22 | +419,258.49 | +489,030.40 | +69,771.91 | -18 | -2 | 1/0 | +84,257.49 | +51,651.83 | +18,120.08 | 18/14 | +50,940.54 |
| `trend_conflict` | later | 23 | -233,321.27 | -188,667.26 | +44,654.01 | -20 | -1 | 0/0 | +60,743.13 | +43,908.93 | +745.08 | 20/15 | +21,066.59 |
| `trend_conflict` | strict | 32 | +7,856.47 | +76,442.72 | +68,586.25 | -28 | -3 | 1/0 | +91,433.35 | +59,201.62 | +9,384.63 | 28/21 | +44,998.83 |
| `unconfirmed_recovery` | all | 45 | +185,937.22 | +96,703.80 | -89,233.42 | -38 | 5 | 2/0 | -50,748.07 | -110,856.99 | +21,623.57 | 38/46 | -114,520.20 |
| `unconfirmed_recovery` | early | 22 | +419,258.49 | +333,300.52 | -85,957.97 | -20 | 2 | 1/0 | -63,894.72 | -111,395.16 | +25,437.19 | 20/26 | -108,303.29 |
| `unconfirmed_recovery` | later | 23 | -233,321.27 | -236,596.72 | -3,275.45 | -18 | 3 | 1/0 | +13,146.65 | +538.17 | -3,813.62 | 18/20 | -28,562.23 |
| `unconfirmed_recovery` | strict | 32 | +7,856.47 | -9,606.86 | -17,463.33 | -27 | 2 | 2/0 | +7,469.86 | -21,922.42 | +4,459.09 | 27/29 | -42,750.11 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `110` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`56`** (of which `≥+5%`: **`22`**, `≥+10%`: **`5`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`7`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -12,785.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | -2,115.75 | +19,578.00 | pnl_rs(gross) |
| 2026-12-18 | 6 | +11,358.75 | +13,893.75 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 15 | -12,532.00 | +19,292.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | -5,084.57 | +18,860.02 | net_rs |
| 2026-12-24 | 4 | +4,575.93 | +20,810.44 | net_rs |
| 2026-12-28 | 2 | +1,370.12 | +16,032.28 | net_rs |

### 2026-12-28 Trades (2 closes, day close `+1,370.12`, closed peak `+16,032.28`, metric `net_rs`)
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 113.05→98.30 | peak `+0.55 pts (+0.5%)` worst `-11.650000000000006` | `STOP (premium -10.7 %)` | **-14,662.16**
