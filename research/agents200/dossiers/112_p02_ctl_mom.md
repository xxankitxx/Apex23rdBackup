# Agent 112 Evidence Dossier — `p02_ctl_mom`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Forecast momentum control
- **Code pointer**: `apex/engine/pred.py Pred._signals and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: A 30-second futures momentum line replaces forecast ranking at the same sampler. Signal key p02_ctl_mom.
- **Prior candidate hypothesis (treat as unverified)**: Within the momentum side choose the lower full spread among otherwise eligible contracts and retain the original momentum line. | Risk: The narrower contract may have weaker convexity. | Check: Reject if the liquidity choice fails to reduce round trip drag on identical signal times.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `445 of 833`, losing days `22 of 30`, avg `-0.54`, ex-best2 `-0.57`, cause: costs; nothing before them, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -273,714.72 | +43,348.50 | +317,063.22 | -6,082.55 | -5,712.65 | 12/28/5 | -424,640.99 | -367,467.59 | 1174 (565/608/1, 51.8%) | 0 | 0/0 | 2026-11-23 (+90,840.56) / 2026-11-06 (-63,390.38) |
| Early 22d (≤20 Nov) | 22 | -184,337.66 | -45,243.25 | +139,094.41 | -8,378.98 | -4,543.00 | 5/13/4 | -263,279.79 | -278,090.53 | 537 (250/286/1, 53.3%) | 0 | 0/0 | 2026-10-27 (+60,085.71) / 2026-11-06 (-63,390.38) |
| Later 23d (≥23 Nov) | 23 | -89,377.06 | +88,591.75 | +177,968.81 | -3,885.96 | -14,480.45 | 7/15/1 | -210,934.92 | -180,217.62 | 637 (315/322/0, 50.5%) | 0 | 0/0 | 2026-11-23 (+90,840.56) / 2026-11-25 (-38,220.42) |
| 21–24 Dec | 4 | -19,506.92 | +5,564.00 | +25,070.92 | -4,876.73 | -9,318.12 | 1/3/0 | -36,514.81 | -36,514.81 | 95 (45/50/0, 52.6%) | 0 | 0/0 | 2026-12-22 (+19,818.47) / 2026-12-24 (-20,689.15) |
| Strict whole | 32 | -190,612.78 | +41,622.75 | +232,235.53 | -5,956.65 | -14,828.73 | 8/21/3 | -312,170.64 | -206,592.83 | 838 (411/427/0, 51.0%) | 0 | 0/0 | 2026-11-23 (+90,840.56) / 2026-11-25 (-38,220.42) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `1`, gap trades: `38`; fill-basis counts: `{'source/source': 1174}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+43,348.50` → after-fee `-273,714.72` (fees `+317,063.22`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-6,082.55` vs `conductor` `-10,950.91`, vs `futures_only` `-9,173.73`, vs `random_entry` `-2,215.48`
- Daily Pearson corr: vs `conductor` `0.084`, vs `futures_only` `0.282`, vs `random_entry` `0.066`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP (premium)` | 509 | 0.0% | -2,755,899.86 | -5,414.34 | +134,131.36 |
| `TARGET (premium)` | 466 | 100.0% | +2,532,715.96 | +5,435.01 | +133,662.04 |
| `HOLD-LIMIT` | 199 | 45.7% | -50,530.82 | -253.92 | +49,269.82 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 39 | 303 | 144/159 | -144,216.76 | -176,684.60 | 0 | -86,770.23 |
| `RANGE` | 39 | 292 | 132/160 | -178,127.70 | -222,080.48 | 0 | -111,877.39 |
| `UNCERTAIN` | 38 | 234 | 109/125 | -46,190.59 | -78,433.66 | 0 | -22,273.55 |
| `COMPRESSION` | 35 | 202 | 93/109 | -102,530.41 | -148,082.44 | 0 | -48,855.83 |
| `BREAKOUT` | 30 | 73 | 33/40 | -35,496.42 | -55,325.41 | 0 | -37,831.38 |
| `EXHAUSTION` | 20 | 35 | 26/9 | +74,608.96 | +54,051.36 | 0 | +25,988.53 |
| `WARMING` | 10 | 11 | 6/5 | -8,879.94 | -15,388.60 | 0 | -20,810.28 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 623t, 49%W, -61,084.59, `PE`: 551t, 46%W, -212,630.13
- **Month**: `2026-10`: 94t, 55%W, +66,834.86 (fees +27,525.64), `2026-11`: 631t, 45%W, -236,371.08 (fees +170,883.58), `2026-12`: 449t, 49%W, -104,178.50 (fees +118,654.00)
- **Entry IST**: `09:15-09:44`: 181t, 48%W, -71,053.82, `09:45-10:29`: 244t, 45%W, -116,484.69, `10:30-11:59`: 246t, 46%W, -120,627.60, `12:00-13:59`: 342t, 45%W, -102,489.09, `14:00-14:59`: 143t, 59%W, +134,579.89, `15:00+`: 18t, 50%W, +2,360.59
- **Hold sec**: `<30s`: 245t, 52%W, +87,386.67, `30-119s`: 436t, 50%W, -38,987.42, `120-599s`: 493t, 43%W, -322,113.97

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-09 `25100PE` 67.3s `TARGET (premium)` `+18,879.57`; 2026-12-08 `25950CE` 20.0s `TARGET (premium)` `+17,813.11`; 2026-11-23 `25400CE` 21.2s `TARGET (premium)` `+16,429.90`; 2026-11-23 `25350CE` 101.1s `TARGET (premium)` `+14,297.87`; 2026-11-09 `24850CE` 44.0s `TARGET (premium)` `+14,193.91`
**Losers**: 2026-11-09 `24950CE` 14.4s `STOP (premium)` `-16,940.64`; 2026-11-23 `25500PE` 36.9s `STOP (premium)` `-16,561.58`; 2026-11-23 `25550CE` 24.5s `STOP (premium)` `-16,453.33`; 2026-11-23 `25400CE` 19.1s `STOP (premium)` `-15,936.30`; 2026-11-23 `25550PE` 68.7s `STOP (premium)` `-15,160.39`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -440,832.86 | -412,858.36 | +27,974.50 | 10 | -1 | 0/0 | +23,686.01 | +31,720.72 | -3,746.22 | 0/0 | +21,425.78 |
| `failed_followthrough` | early | 22 | -264,693.31 | -249,420.60 | +15,272.71 | 5 | 0 | 0/0 | +13,277.94 | +15,544.07 | -271.36 | 0/0 | +10,888.01 |
| `failed_followthrough` | later | 22 | -176,139.55 | -163,437.76 | +12,701.79 | 5 | -1 | 0/0 | +10,408.07 | +16,176.65 | -3,474.86 | 0/0 | +6,153.07 |
| `failed_followthrough` | strict | 31 | -302,430.13 | -282,705.90 | +19,724.23 | 6 | -1 | 0/0 | +17,110.96 | +19,842.07 | -117.84 | 0/0 | +13,175.51 |
| `failed_thrust` | all | 44 | -440,832.86 | -436,728.51 | +4,104.35 | -1 | 0 | 0/0 | +4,154.11 | +4,433.21 | -328.86 | 1/0 | +0.00 |
| `failed_thrust` | early | 22 | -264,693.31 | -260,588.96 | +4,104.35 | -1 | 0 | 0/0 | +4,154.11 | +4,433.21 | -328.86 | 1/0 | +0.00 |
| `failed_thrust` | later | 22 | -176,139.55 | -176,139.55 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | strict | 31 | -302,430.13 | -298,325.78 | +4,104.35 | -1 | 0 | 0/0 | +4,154.11 | +4,433.21 | -328.86 | 1/0 | +0.00 |
| `premium_refusal` | all | 44 | -440,832.86 | -440,832.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | -264,693.31 | -264,693.31 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 22 | -176,139.55 | -176,139.55 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -302,430.13 | -302,430.13 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | -440,832.86 | -440,832.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -264,693.31 | -264,693.31 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -176,139.55 | -176,139.55 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -302,430.13 | -302,430.13 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -440,832.86 | -457,752.05 | -16,919.19 | -15 | 0 | 0/0 | +5,171.61 | -15,131.13 | -1,788.06 | 15/20 | -23,335.69 |
| `trend_conflict` | early | 22 | -264,693.31 | -264,191.67 | +501.64 | -9 | 0 | 0/0 | +9,096.35 | +5,077.43 | -4,575.79 | 9/7 | -5,914.86 |
| `trend_conflict` | later | 22 | -176,139.55 | -193,560.38 | -17,420.83 | -6 | 0 | 0/0 | -3,924.74 | -20,208.56 | +2,787.73 | 6/13 | -21,527.97 |
| `trend_conflict` | strict | 31 | -302,430.13 | -310,749.08 | -8,318.95 | -10 | 0 | 0/0 | +7,703.69 | -7,119.57 | -1,199.38 | 10/16 | -14,735.45 |
| `unconfirmed_recovery` | all | 44 | -440,832.86 | -440,832.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | early | 22 | -264,693.31 | -264,693.31 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 22 | -176,139.55 | -176,139.55 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 31 | -302,430.13 | -302,430.13 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `478` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`207`** (of which `≥+5%`: **`6`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`4`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 26 | -29,055.00 | +906.75 | pnl_rs(gross) |
| 2026-12-17 | 28 | +39,100.75 | +44,846.75 | pnl_rs(gross) |
| 2026-12-18 | 20 | -17,150.25 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 16 | +3,529.50 | +19,279.00 | pnl_rs(gross) |
| 2026-12-22 | 30 | +29,591.25 | +29,591.25 | pnl_rs(gross) |
| 2026-12-23 | 30 | -12,535.25 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 18 | -17,111.25 | +5,469.75 | pnl_rs(gross) |
| 2026-12-28 | 29 | +2,678.00 | +13,640.25 | pnl_rs(gross) |

### 2026-12-28 Trades (29 closes, day close `+2,678.00`, closed peak `+13,640.25`, metric `pnl_rs(gross)`)
- 09:25:00→09:25:22 `NIFTY|OPT|2026-12-29|25150|CE` 151.10→159.15 | peak `+8.20 pts (+5.4%)` worst `-5.949999999999989` | `TARGET (premium)` | **+5,232.50**
- 09:28:06→09:28:16 `NIFTY|OPT|2026-12-29|25300|PE` 126.10→118.40 | peak `+0.00 pts (+0.0%)` worst `-7.8999999999999915` | `STOP (premium)` | **-6,006.00**
- 09:31:44→09:32:29 `NIFTY|OPT|2026-12-29|25150|CE` 149.10→141.60 | peak `+0.35 pts (+0.2%)` worst `-8.0` | `STOP (premium)` | **-4,875.00**
- 09:34:04→09:35:27 `NIFTY|OPT|2026-12-29|25150|CE` 152.70→161.65 | peak `+8.95 pts (+5.9%)` worst `-6.5` | `TARGET (premium)` | **+5,235.75**
- 09:36:42→09:37:10 `NIFTY|OPT|2026-12-29|25350|PE` 144.40→136.80 | peak `+4.70 pts (+3.3%)` worst `-8.950000000000017` | `STOP (premium)` | **-4,940.00**
- 09:38:19→09:38:29 `NIFTY|OPT|2026-12-29|25350|PE` 139.65→148.15 | peak `+8.50 pts (+6.1%)` worst `0.0` | `TARGET (premium)` | **+5,525.00**
- 09:40:21→09:40:36 `NIFTY|OPT|2026-12-29|25300|PE` 129.35→121.00 | peak `+1.65 pts (+1.3%)` worst `-8.349999999999994` | `STOP (premium)` | **-5,970.25**
- 09:54:03→09:54:42 `NIFTY|OPT|2026-12-29|25350|PE` 139.10→146.35 | peak `+7.45 pts (+5.4%)` worst `-0.09999999999999432` | `TARGET (premium)` | **+4,712.50**
- 10:05:35→10:06:35 `NIFTY|OPT|2026-12-29|25300|PE` 138.00→129.80 | peak `+1.50 pts (+1.1%)` worst `-8.199999999999989` | `STOP (premium)` | **-5,863.00**
- 10:13:09→10:14:54 `NIFTY|OPT|2026-12-29|25150|CE` 128.50→137.75 | peak `+9.25 pts (+7.2%)` worst `-2.0999999999999943` | `TARGET (premium)` | **+6,613.75**
- 10:17:26→10:17:32 `NIFTY|OPT|2026-12-29|25200|CE` 139.65→152.05 | peak `+12.40 pts (+8.9%)` worst `-1.3499999999999943` | `TARGET (premium)` | **+8,060.00**
- 10:18:39→10:19:08 `NIFTY|OPT|2026-12-29|25250|CE` 126.05→133.05 | peak `+7.15 pts (+5.7%)` worst `0.0` | `TARGET (premium)` | **+5,915.00**
- 10:22:04→10:22:59 `NIFTY|OPT|2026-12-29|25400|PE` 117.55→111.15 | peak `+3.35 pts (+2.8%)` worst `-7.1499999999999915` | `STOP (premium)` | **-5,824.00**
- 10:24:05→10:24:31 `NIFTY|OPT|2026-12-29|25300|CE` 121.95→113.15 | peak `+0.30 pts (+0.2%)` worst `-8.799999999999997` | `STOP (premium)` | **-7,436.00**
- 10:30:44→10:35:09 `NIFTY|OPT|2026-12-29|25300|CE` 120.75→112.55 | peak `+3.05 pts (+2.5%)` worst `-8.200000000000003` | `STOP (premium)` | **-6,396.00**
- ... (14 more trades on 28 Dec omitted for dossier brevity)
