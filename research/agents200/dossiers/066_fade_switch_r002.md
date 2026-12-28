# Agent 066 Evidence Dossier — `fade_switch_r002`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Follow or fade with R-002
- **Code pointer**: `apex/engine/paper.py evaluate_fade_switch and apex/engine/rules.py r002`
- **Exact mechanic (Doc 209/choices)**: A 10-point impulse is followed or faded according to a 60-point threshold on the 15-minute range. On non-expiry trend patterns the guard needs a full hour of aligned direction with ER60 at least 0.35.
- **Prior candidate hypothesis (treat as unverified)**: For FOLLOW entries evaluate hourly direction just before the switch signal formed. Leave FADE decisions untouched. | Risk: The switch may be the first valid observation of a reversal. | Check: Reject if any FADE trigger changes before the first divergent FOLLOW or changed FOLLOW trades lose net.
- **Doc 207/210 selected rule**: `unconfirmed_recovery` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `472 of 929`, losing days `19 of 30`, avg `-0.17`, ex-best2 `-0.24`, cause: near copy of fade_switch, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -65,917.73 | +335,221.25 | +401,138.98 | -1,464.84 | -6,581.22 | 17/27/1 | -287,807.83 | -347,846.00 | 1427 (709/717/1, 50.2%) | 0 | 0/0 | 2026-12-08 (+124,062.59) / 2026-10-27 (-97,306.92) |
| Early 22d (≤20 Nov) | 22 | -267,752.61 | -81,162.25 | +186,590.36 | -12,170.57 | -4,511.90 | 8/14/0 | -321,901.64 | -303,627.05 | 727 (346/381/0, 52.4%) | 0 | 0/0 | 2026-10-23 (+28,784.36) / 2026-10-27 (-97,306.92) |
| Later 23d (≥23 Nov) | 23 | +201,834.88 | +416,383.50 | +214,548.62 | +8,775.43 | -10,325.54 | 9/13/1 | -20,055.22 | -62,056.25 | 700 (363/336/1, 48.0%) | 0 | 0/0 | 2026-12-08 (+124,062.59) / 2026-12-11 (-30,346.41) |
| 21–24 Dec | 4 | +39,145.38 | +73,966.75 | +34,821.37 | +9,786.34 | +6,587.94 | 2/2/0 | -31,313.78 | -31,313.78 | 113 (59/53/1, 46.9%) | 0 | 0/0 | 2026-12-22 (+47,487.20) / 2026-12-24 (-21,517.70) |
| Strict whole | 32 | +208,241.14 | +505,271.00 | +297,029.86 | +6,507.54 | -196.00 | 15/16/1 | -13,648.96 | -109,390.29 | 999 (520/478/1, 47.8%) | 0 | 0/0 | 2026-12-08 (+124,062.59) / 2026-11-20 (-50,536.97) |
- Defective 19 Oct (excluded above): `+98,249.14`, closes `48`
- Stale exits: `3`, gap trades: `45`; fill-basis counts: `{'source/source': 1427}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+335,221.25` → after-fee `-65,917.73` (fees `+401,138.98`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-1,464.84` vs `conductor` `-6,333.20`, vs `futures_only` `-4,556.02`, vs `random_entry` `+2,402.23`
- Daily Pearson corr: vs `conductor` `-0.239`, vs `futures_only` `-0.002`, vs `random_entry` `-0.050`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `fade_switch` (63.0%, 1357/1427 vs 2083)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP` | 521 | 0.0% | -2,914,889.71 | -5,594.80 | +138,177.46 |
| `TARGET` | 492 | 99.4% | +2,821,019.04 | +5,733.78 | +142,961.46 |
| `HOLD-LIMIT` | 414 | 49.5% | +27,952.94 | +67.52 | +120,000.06 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 42 | 348 | 157/191 | -116,650.56 | -202,576.72 | 0 | +25,007.45 |
| `DIRECTIONAL` | 41 | 283 | 135/148 | -163,051.13 | -196,479.26 | 2 | -104,079.66 |
| `COMPRESSION` | 39 | 257 | 126/131 | -90,917.50 | -173,062.15 | 1 | -17,698.78 |
| `UNCERTAIN` | 41 | 221 | 113/108 | +50,231.78 | -3,021.73 | 1 | +76,731.95 |
| `WARMING` | 31 | 88 | 44/44 | +775.24 | -22,172.78 | 0 | +1,408.10 |
| `EXHAUSTION` | 29 | 63 | 22/41 | -63,998.21 | -70,986.92 | 0 | -52,803.27 |
| `BREAKOUT` | 23 | 51 | 23/28 | -101,096.13 | -126,158.97 | 1 | -62,816.07 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 660t, 50%W, +56,799.47, `PE`: 767t, 48%W, -122,717.20
- **Month**: `2026-10`: 273t, 48%W, -57,822.91 (fees +72,688.41), `2026-11`: 647t, 48%W, -156,321.14 (fees +178,144.89), `2026-12`: 507t, 50%W, +148,226.32 (fees +150,305.68)
- **Entry IST**: `09:15-09:44`: 95t, 45%W, -58,087.47, `09:45-10:29`: 237t, 46%W, -87,810.32, `10:30-11:59`: 374t, 53%W, +222,460.35, `12:00-13:59`: 502t, 49%W, +10,395.67, `14:00-14:59`: 189t, 46%W, -116,160.30, `15:00+`: 30t, 40%W, -36,715.66
- **Hold sec**: `<30s`: 172t, 37%W, -217,394.65, `30-119s`: 605t, 49%W, +34,604.95, `120-599s`: 650t, 51%W, +116,871.97

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26050PE` 87.3s `TARGET` `+93,355.87`; 2026-12-08 `26100PE` 181.1s `HOLD-LIMIT` `+34,439.59`; 2026-12-01 `25850CE` 101.7s `TARGET` `+34,019.60`; 2026-12-22 `25400CE` 21.8s `TARGET` `+30,998.02`; 2026-12-22 `25350CE` 63.9s `TARGET` `+29,517.12`
**Losers**: 2026-12-08 `26050PE` 92.0s `STOP` `-62,835.42`; 2026-12-01 `25950PE` 96.1s `STOP` `-41,272.93`; 2026-12-22 `25450PE` 71.7s `STOP` `-37,240.81`; 2026-12-22 `25350PE` 59.3s `STOP` `-30,683.51`; 2026-11-17 `25450PE` 86.1s `STOP` `-25,147.05`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 43 | -484,706.51 | -540,416.49 | -55,709.98 | 25 | 1 | 0/0 | -49,522.96 | -69,014.22 | +13,304.24 | 0/0 | -65,767.53 |
| `failed_followthrough` | early | 22 | -461,725.95 | -505,252.76 | -43,526.81 | 13 | 1 | 0/0 | -39,751.06 | -47,242.12 | +3,715.31 | 0/0 | -46,057.29 |
| `failed_followthrough` | later | 21 | -22,980.56 | -35,163.73 | -12,183.17 | 12 | 0 | 0/0 | -9,771.90 | -21,772.10 | +9,588.93 | 0/0 | -22,240.72 |
| `failed_followthrough` | strict | 30 | -134,250.28 | -188,774.98 | -54,524.70 | 19 | 0 | 0/0 | -48,454.48 | -66,912.25 | +12,387.55 | 0/0 | -63,154.80 |
| `failed_thrust` | all | 43 | -484,706.51 | -360,997.71 | +123,708.80 | -234 | -1 | 2/0 | +307,726.93 | +166,582.85 | -42,874.05 | 234/204 | +96,911.03 |
| `failed_thrust` | early | 22 | -461,725.95 | -404,557.31 | +57,168.64 | -138 | 1 | 0/0 | +150,804.61 | +93,692.95 | -36,524.31 | 138/109 | +38,715.33 |
| `failed_thrust` | later | 21 | -22,980.56 | +43,559.60 | +66,540.16 | -96 | -2 | 2/0 | +156,922.32 | +72,889.90 | -6,349.74 | 96/95 | +39,742.39 |
| `failed_thrust` | strict | 30 | -134,250.28 | -77,551.83 | +56,698.45 | -147 | -2 | 2/0 | +188,377.19 | +73,635.15 | -16,936.70 | 147/147 | +29,900.68 |
| `premium_refusal` | all | 43 | -484,706.51 | -496,333.05 | -11,626.54 | -3 | 1 | 0/0 | -8,498.65 | -8,575.22 | -3,051.32 | 3/3 | -14,959.35 |
| `premium_refusal` | early | 22 | -461,725.95 | -459,140.82 | +2,585.13 | -2 | 0 | 0/0 | +2,721.71 | +5,098.38 | -2,513.25 | 2/0 | +893.50 |
| `premium_refusal` | later | 21 | -22,980.56 | -37,192.23 | -14,211.67 | -1 | 1 | 0/0 | -11,220.36 | -13,673.60 | -538.07 | 1/3 | -17,544.48 |
| `premium_refusal` | strict | 30 | -134,250.28 | -150,901.26 | -16,650.98 | -1 | 1 | 0/0 | -14,057.68 | -14,163.84 | -2,487.14 | 1/3 | -17,544.48 |
| `spread_toll` | all | 43 | -484,706.51 | -484,706.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -461,725.95 | -461,725.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 21 | -22,980.56 | -22,980.56 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 30 | -134,250.28 | -134,250.28 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 43 | -484,706.51 | -279,419.09 | +205,287.42 | -127 | -3 | 2/0 | +304,665.74 | +162,909.11 | +42,378.31 | 127/117 | +73,522.23 |
| `trend_conflict` | early | 22 | -461,725.95 | -402,155.29 | +59,570.66 | -69 | -3 | 0/0 | +107,925.69 | +80,725.42 | -21,154.76 | 69/62 | +32,071.97 |
| `trend_conflict` | later | 21 | -22,980.56 | +122,736.20 | +145,716.76 | -58 | 0 | 2/0 | +196,740.05 | +82,183.69 | +63,533.07 | 58/55 | +13,951.57 |
| `trend_conflict` | strict | 30 | -134,250.28 | +57,817.02 | +192,067.30 | -86 | -2 | 2/0 | +263,260.77 | +137,905.47 | +54,161.83 | 86/82 | +60,302.11 |
| `unconfirmed_recovery` | all | 43 | -484,706.51 | -356,274.21 | +128,432.30 | -224 | -2 | 2/0 | +320,972.71 | +142,492.38 | -14,060.08 | 224/208 | +84,554.22 |
| `unconfirmed_recovery` | early | 22 | -461,725.95 | -339,846.14 | +121,879.81 | -116 | -2 | 0/0 | +214,357.44 | +129,833.15 | -7,953.34 | 116/113 | +78,001.73 |
| `unconfirmed_recovery` | later | 21 | -22,980.56 | -16,428.07 | +6,552.49 | -108 | 0 | 2/0 | +106,615.27 | +12,659.23 | -6,106.74 | 108/95 | -23,452.06 |
| `unconfirmed_recovery` | strict | 30 | -134,250.28 | -82,975.44 | +51,274.84 | -154 | -1 | 2/0 | +192,815.04 | +54,259.49 | -2,984.65 | 154/149 | +7,396.76 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `540` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`233`** (of which `≥+5%`: **`27`**, `≥+10%`: **`8`**, `≥+15%`: **`5`**)
- Closed daily balance went `>0` then ended `<0`: **`8`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 25 | -10,585.25 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 30 | -11,843.00 | +6,386.25 | pnl_rs(gross) |
| 2026-12-18 | 26 | +8,479.25 | +9,629.75 | pnl_rs(gross) |
| 2026-12-21 | 20 | +27,657.50 | +41,551.25 | pnl_rs(gross) |
| 2026-12-22 | 40 | +40,244.75 | +54,951.00 | pnl_rs(gross) |
| 2026-12-23 | 32 | -2,125.50 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 20 | -16,048.50 | +1,605.50 | pnl_rs(gross) |
| 2026-12-28 | 27 | -18,411.25 | +15,600.00 | pnl_rs(gross) |

### 2026-12-28 Trades (27 closes, day close `-18,411.25`, closed peak `+15,600.00`, metric `pnl_rs(gross)`)
- 09:32:39→09:34:04 `NIFTY|OPT|2026-12-29|25150|CE` 142.00→152.70 | peak `+11.35 pts (+8.0%)` worst `-3.6500000000000057` | `TARGET` | **+6,955.00**
- 09:36:42→09:37:35 `NIFTY|OPT|2026-12-29|25150|CE` 151.00→164.30 | peak `+14.80 pts (+9.8%)` worst `-4.650000000000006` | `TARGET` | **+8,645.00**
- 09:38:36→09:39:37 `NIFTY|OPT|2026-12-29|25150|CE` 146.10→136.40 | peak `+1.00 pts (+0.7%)` worst `-10.449999999999989` | `STOP` | **-7,566.00**
- 09:40:41→09:41:13 `NIFTY|OPT|2026-12-29|25300|PE` 122.00→111.95 | peak `+2.60 pts (+2.1%)` worst `-11.25` | `STOP` | **-8,492.25**
- 09:45:27→09:45:42 `NIFTY|OPT|2026-12-29|25350|PE` 125.20→118.95 | peak `+0.00 pts (+0.0%)` worst `-6.75` | `STOP` | **-4,875.00**
- 09:56:33→09:59:33 `NIFTY|OPT|2026-12-29|25150|CE` 134.85→131.10 | peak `+5.35 pts (+4.0%)` worst `-6.299999999999983` | `HOLD-LIMIT` | **-2,437.50**
- 10:13:09→10:15:14 `NIFTY|OPT|2026-12-29|25300|PE` 119.25→104.55 | peak `+3.35 pts (+2.8%)` worst `-14.700000000000003` | `STOP` | **-10,510.50**
- 10:36:39→10:39:40 `NIFTY|OPT|2026-12-29|25300|CE` 113.30→115.25 | peak `+10.10 pts (+8.9%)` worst `-1.8499999999999943` | `HOLD-LIMIT` | **+1,394.25**
- 10:43:37→10:46:37 `NIFTY|OPT|2026-12-29|25450|PE` 124.15→121.20 | peak `+4.10 pts (+3.3%)` worst `-6.200000000000003` | `HOLD-LIMIT` | **-1,917.50**
- 10:51:39→10:54:39 `NIFTY|OPT|2026-12-29|25500|PE` 137.05→140.10 | peak `+5.20 pts (+3.8%)` worst `-4.75` | `HOLD-LIMIT` | **+1,784.25**
- 11:18:48→11:20:01 `NIFTY|OPT|2026-12-29|25300|CE` 133.30→138.75 | peak `+5.45 pts (+4.1%)` worst `-2.3000000000000114` | `TARGET` | **+3,188.25**
- 11:22:06→11:25:07 `NIFTY|OPT|2026-12-29|25500|PE` 129.10→134.15 | peak `+5.50 pts (+4.3%)` worst `-1.1999999999999886` | `HOLD-LIMIT` | **+3,282.50**
- 11:38:26→11:41:26 `NIFTY|OPT|2026-12-29|25300|CE` 131.55→123.70 | peak `+5.25 pts (+4.0%)` worst `-10.400000000000006` | `HOLD-LIMIT` | **-5,102.50**
- 12:05:35→12:08:36 `NIFTY|OPT|2026-12-29|25250|CE` 121.80→119.15 | peak `+11.20 pts (+9.2%)` worst `-2.6499999999999915` | `HOLD-LIMIT` | **-1,722.50**
- 12:13:51→12:14:39 `NIFTY|OPT|2026-12-29|25350|PE` 128.30→125.50 | peak `+2.20 pts (+1.7%)` worst `-5.6000000000000085` | `STOP` | **-1,638.00**
- ... (12 more trades on 28 Dec omitted for dossier brevity)
