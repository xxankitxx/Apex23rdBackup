# Agent 111 Evidence Dossier — `p02_clock`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Frozen forecast
- **Code pointer**: `apex/engine/pred.py Pred._signals and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: A frozen target-before-adverse edge chooses the eligible strike at the entry line. Signal key p02_clock.
- **Prior candidate hypothesis (treat as unverified)**: Convert the two event probabilities and the unresolved mass to a payoff estimate using actual quotes, target, stop and fees before ranking strikes. | Risk: Thin historical paths may misestimate the unresolved value. | Check: Reject if net expectancy by score bucket fails to improve on later dates.
- **Doc 207/210 selected rule**: `unconfirmed_recovery` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `650 of 1226`, losing days `26 of 30`, avg `-0.44`, ex-best2 `-0.46`, cause: forecast lead has no skill, and its buying line cannot cover charges even if right, prior label: `Keep (checker: twin of p05_adaptive)`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -355,017.48 | +95,761.25 | +450,778.73 | -7,889.28 | -8,680.58 | 13/26/6 | -599,051.50 | -362,795.92 | 1578 (781/793/4, 50.3%) | 0 | 0/0 | 2026-12-01 (+122,299.85) / 2026-12-15 (-81,526.72) |
| Early 22d (≤20 Nov) | 22 | -181,885.93 | -20,556.25 | +161,329.68 | -8,267.54 | -647.39 | 5/12/5 | -327,894.13 | -189,664.37 | 574 (288/284/2, 49.5%) | 0 | 0/0 | 2026-11-03 (+121,734.17) / 2026-10-30 (-59,731.65) |
| Later 23d (≥23 Nov) | 23 | -173,131.55 | +116,317.50 | +289,449.05 | -7,527.46 | -9,558.35 | 8/14/1 | -341,657.81 | -303,503.39 | 1004 (493/509/2, 50.7%) | 0 | 0/0 | 2026-12-01 (+122,299.85) / 2026-12-15 (-81,526.72) |
| 21–24 Dec | 4 | -136,183.46 | -87,340.50 | +48,842.96 | -34,045.86 | -29,150.81 | 0/4/0 | -95,848.81 | -136,183.46 | 210 (97/112/1, 53.3%) | 0 | 0/0 | 2026-12-24 (-12,842.03) / 2026-12-22 (-65,039.82) |
| Strict whole | 32 | -196,795.82 | +164,190.00 | +360,985.82 | -6,149.87 | -7,459.80 | 10/19/3 | -440,829.84 | -281,681.32 | 1250 (615/633/2, 50.6%) | 0 | 0/0 | 2026-12-01 (+122,299.85) / 2026-12-15 (-81,526.72) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `2`, gap trades: `41`; fill-basis counts: `{'source/source': 1578}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+95,761.25` → after-fee `-355,017.48` (fees `+450,778.73`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-7,889.28` vs `conductor` `-12,757.64`, vs `futures_only` `-10,980.46`, vs `random_entry` `-4,022.21`
- Daily Pearson corr: vs `conductor` `-0.072`, vs `futures_only` `-0.160`, vs `random_entry` `0.037`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP (premium)` | 555 | 0.2% | -3,208,899.01 | -5,781.80 | +152,355.26 |
| `TARGET (premium)` | 485 | 100.0% | +2,790,791.09 | +5,754.21 | +147,351.91 |
| `HOLD-LIMIT` | 92 | 31.5% | -67,896.05 | -738.00 | +25,301.55 |
| `FORECAST GONE (edge -0.058 below -0.058)` | 35 | 51.4% | -284.90 | -8.14 | +10,398.90 |
| `FORECAST GONE (edge -0.060 below -0.058)` | 34 | 41.2% | -18,593.94 | -546.88 | +8,551.44 |
| `FORECAST GONE (edge -0.059 below -0.058)` | 32 | 53.1% | +14,062.36 | +439.45 | +8,736.39 |
| `FORECAST GONE (edge -0.061 below -0.058)` | 29 | 65.5% | +35,429.48 | +1,221.71 | +9,014.27 |
| `FORECAST GONE (edge -0.063 below -0.058)` | 23 | 56.5% | +8,425.82 | +366.34 | +6,056.18 |
| `FORECAST GONE (edge -0.064 below -0.058)` | 22 | 54.5% | +11,657.66 | +529.89 | +6,266.09 |
| `FORECAST GONE (edge -0.062 below -0.058)` | 21 | 66.7% | +17,122.95 | +815.38 | +6,143.80 |
| `FORECAST GONE (edge -0.067 below -0.058)` | 16 | 75.0% | +18,552.26 | +1,159.52 | +5,377.49 |
| `FORECAST GONE (edge -0.066 below -0.058)` | 15 | 46.7% | +2,921.42 | +194.76 | +3,945.83 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 38 | 420 | 192/228 | -249,067.05 | -270,266.42 | 0 | -220,242.30 |
| `COMPRESSION` | 36 | 332 | 153/179 | -122,582.24 | -163,398.23 | 1 | -92,757.61 |
| `DIRECTIONAL` | 38 | 292 | 147/145 | -51,741.88 | -81,045.35 | 0 | -29,869.16 |
| `UNCERTAIN` | 37 | 275 | 127/148 | -114,420.81 | -140,431.23 | 0 | -99,945.05 |
| `EXHAUSTION` | 33 | 122 | 59/63 | -62,028.58 | -75,658.98 | 0 | -21,486.95 |
| `BREAKOUT` | 26 | 73 | 36/37 | -15,746.78 | -38,683.77 | 0 | +13,149.01 |
| `WARMING` | 14 | 26 | 13/13 | -14,480.08 | -19,889.22 | 0 | +4,428.90 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 1317t, 48%W, -233,511.68, `PE`: 261t, 48%W, -121,505.80
- **Month**: `2026-10`: 161t, 45%W, -89,035.19 (fees +42,189.69), `2026-11`: 619t, 50%W, -84,778.75 (fees +193,020.00), `2026-12`: 798t, 47%W, -181,203.54 (fees +215,569.04)
- **Entry IST**: `09:15-09:44`: 192t, 52%W, -86,647.50, `09:45-10:29`: 247t, 48%W, -55,841.14, `10:30-11:59`: 364t, 45%W, -105,584.95, `12:00-13:59`: 497t, 52%W, +83,171.02, `14:00-14:59`: 239t, 44%W, -162,434.46, `15:00+`: 39t, 41%W, -27,680.45
- **Hold sec**: `<30s`: 501t, 51%W, -103,589.93, `30-119s`: 742t, 49%W, -52,603.49, `120-599s`: 334t, 43%W, -197,318.63, `600-1799s`: 1t, 0%W, -1,505.43

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `25950CE` 39.9s `TARGET (premium)` `+28,047.17`; 2026-12-01 `25900CE` 4.1s `TARGET (premium)` `+25,903.64`; 2026-11-23 `25450CE` 34.5s `TARGET (premium)` `+20,051.82`; 2026-12-01 `25900CE` 3.9s `TARGET (premium)` `+18,496.12`; 2026-11-03 `23650CE` 81.0s `TARGET (premium)` `+18,137.06`
**Losers**: 2026-12-01 `25900CE` 13.3s `STOP (premium)` `-17,817.27`; 2026-11-23 `25350CE` 27.3s `STOP (premium)` `-17,517.62`; 2026-11-23 `25400CE` 11.4s `STOP (premium)` `-17,254.27`; 2026-12-01 `25850CE` 14.2s `STOP (premium)` `-16,546.10`; 2026-12-01 `25850CE` 6.0s `STOP (premium)` `-16,315.10`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -630,067.42 | -625,071.33 | +4,996.09 | 6 | -1 | 0/0 | +1,434.68 | -1,625.13 | +6,621.22 | 0/0 | +230.24 |
| `failed_followthrough` | early | 22 | -240,258.12 | -235,660.63 | +4,597.49 | 1 | -1 | 0/0 | +3,136.26 | +7,434.69 | -2,837.20 | 0/0 | +1,321.32 |
| `failed_followthrough` | later | 22 | -389,809.30 | -389,410.70 | +398.60 | 5 | 0 | 0/0 | -1,701.58 | -9,059.82 | +9,458.42 | 0/0 | -4,367.25 |
| `failed_followthrough` | strict | 31 | -446,723.16 | -441,832.24 | +4,890.92 | 3 | -1 | 0/0 | +2,326.76 | +6,036.63 | -1,145.71 | 0/0 | +1,614.75 |
| `failed_thrust` | all | 44 | -630,067.42 | -479,021.24 | +151,046.18 | -132 | -1 | 0/0 | +217,958.51 | +187,457.47 | -36,411.29 | 131/100 | +100,019.19 |
| `failed_thrust` | early | 22 | -240,258.12 | -239,926.44 | +331.68 | -48 | -1 | 0/0 | +45,017.91 | +3,927.60 | -3,595.92 | 47/47 | -15,505.12 |
| `failed_thrust` | later | 22 | -389,809.30 | -239,094.80 | +150,714.50 | -84 | 0 | 0/0 | +172,940.60 | +183,529.87 | -32,815.37 | 84/53 | +99,687.51 |
| `failed_thrust` | strict | 31 | -446,723.16 | -313,618.12 | +133,105.04 | -104 | 0 | 0/0 | +180,129.15 | +166,169.64 | -33,064.60 | 103/80 | +82,078.05 |
| `premium_refusal` | all | 44 | -630,067.42 | -622,850.00 | +7,217.42 | -27 | 0 | 0/0 | +30,007.97 | -10,440.38 | +17,657.80 | 27/29 | -7,627.06 |
| `premium_refusal` | early | 22 | -240,258.12 | -244,102.83 | -3,844.71 | -6 | 0 | 0/0 | +1,954.03 | -8,302.19 | +4,457.48 | 6/9 | -11,506.97 |
| `premium_refusal` | later | 22 | -389,809.30 | -378,747.17 | +11,062.13 | -21 | 0 | 0/0 | +28,053.94 | -2,138.19 | +13,200.32 | 21/20 | -3,782.35 |
| `premium_refusal` | strict | 31 | -446,723.16 | -423,676.83 | +23,046.33 | -26 | 0 | 0/0 | +39,979.83 | +10,597.49 | +12,448.84 | 26/21 | +8,201.85 |
| `spread_toll` | all | 44 | -630,067.42 | -630,067.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -240,258.12 | -240,258.12 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -389,809.30 | -389,809.30 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -446,723.16 | -446,723.16 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -630,067.42 | -692,340.76 | -62,273.34 | -84 | 1 | 0/0 | +30,418.56 | -28,789.98 | -33,483.36 | 83/109 | -74,909.07 |
| `trend_conflict` | early | 22 | -240,258.12 | -242,754.82 | -2,496.70 | -35 | -1 | 0/0 | +29,613.99 | +13,982.39 | -16,479.09 | 34/38 | -15,132.43 |
| `trend_conflict` | later | 22 | -389,809.30 | -449,585.94 | -59,776.64 | -49 | 2 | 0/0 | +804.57 | -42,772.37 | -17,004.27 | 49/71 | -71,208.49 |
| `trend_conflict` | strict | 31 | -446,723.16 | -528,351.25 | -81,628.09 | -63 | 1 | 0/0 | -4,824.47 | -47,094.01 | -34,534.08 | 62/89 | -94,263.82 |
| `unconfirmed_recovery` | all | 44 | -630,067.42 | -596,368.63 | +33,698.79 | -155 | 0 | 0/0 | +178,802.77 | +29,851.24 | +3,847.55 | 154/168 | +14,321.64 |
| `unconfirmed_recovery` | early | 22 | -240,258.12 | -235,904.80 | +4,353.32 | -63 | 0 | 0/0 | +65,979.77 | +981.87 | +3,371.45 | 62/68 | -15,023.83 |
| `unconfirmed_recovery` | later | 22 | -389,809.30 | -360,463.83 | +29,345.47 | -92 | 0 | 0/0 | +112,823.00 | +28,869.37 | +476.10 | 92/100 | +13,434.65 |
| `unconfirmed_recovery` | strict | 31 | -446,723.16 | -413,754.13 | +32,969.03 | -119 | 0 | 0/0 | +140,420.79 | +41,039.24 | -8,070.21 | 118/123 | +17,058.21 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `847` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`369`** (of which `≥+5%`: **`9`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`8`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | +4,410.25 | +4,410.25 | pnl_rs(gross) |
| 2026-12-17 | 18 | +48.75 | +7,413.25 | pnl_rs(gross) |
| 2026-12-18 | 31 | +19,532.50 | +41,112.50 | pnl_rs(gross) |
| 2026-12-21 | 21 | -18,372.25 | +12,896.00 | pnl_rs(gross) |
| 2026-12-22 | 109 | -50,885.25 | +1,342.25 | pnl_rs(gross) |
| 2026-12-23 | 30 | -10,296.00 | +965.25 | pnl_rs(gross) |
| 2026-12-24 | 52 | +2,863.25 | +18,876.00 | pnl_rs(gross) |
| 2026-12-28 | 51 | +16,688.75 | +23,572.25 | pnl_rs(gross) |

### 2026-12-28 Trades (51 closes, day close `+16,688.75`, closed peak `+23,572.25`, metric `pnl_rs(gross)`)
- 09:25:01→09:25:23 `NIFTY|OPT|2026-12-29|25350|PE` 150.70→141.95 | peak `+6.70 pts (+4.4%)` worst `-8.75` | `STOP (premium)` | **-5,687.50**
- 09:26:49→09:27:51 `NIFTY|OPT|2026-12-29|25350|PE` 141.40→148.95 | peak `+7.55 pts (+5.3%)` worst `-1.5500000000000114` | `TARGET (premium)` | **+4,907.50**
- 09:29:04→09:29:48 `NIFTY|OPT|2026-12-29|25350|PE` 154.00→160.40 | peak `+7.40 pts (+4.8%)` worst `-3.1999999999999886` | `FORECAST GONE (edge -0.068 below -0.058)` | **+3,744.00**
- 09:31:26→09:31:32 `NIFTY|OPT|2026-12-29|25150|CE` 133.65→138.95 | peak `+5.30 pts (+4.0%)` worst `0.0` | `FORECAST GONE (edge -0.059 below -0.058)` | **+3,789.50**
- 09:32:35→09:33:08 `NIFTY|OPT|2026-12-29|25150|CE` 140.80→144.60 | peak `+4.90 pts (+3.5%)` worst `-2.450000000000017` | `FORECAST GONE (edge -0.063 below -0.058)` | **+2,717.00**
- 09:35:49→09:36:32 `NIFTY|OPT|2026-12-29|25350|PE` 134.35→140.90 | peak `+7.85 pts (+5.8%)` worst `-0.3499999999999943` | `TARGET (premium)` | **+5,109.00**
- 09:39:13→09:40:06 `NIFTY|OPT|2026-12-29|25150|CE` 141.30→131.50 | peak `+5.45 pts (+3.9%)` worst `-9.800000000000011` | `STOP (premium)` | **-7,644.00**
- 09:41:13→09:43:05 `NIFTY|OPT|2026-12-29|25150|CE` 148.45→157.70 | peak `+9.45 pts (+6.4%)` worst `-5.449999999999989` | `TARGET (premium)` | **+6,613.75**
- 09:50:43→09:51:11 `NIFTY|OPT|2026-12-29|25200|CE` 116.10→121.45 | peak `+7.30 pts (+6.3%)` worst `-3.0` | `TARGET (premium)` | **+5,216.25**
- 09:53:20→09:54:02 `NIFTY|OPT|2026-12-29|25200|CE` 123.80→116.80 | peak `+3.00 pts (+2.4%)` worst `-7.0` | `STOP (premium)` | **-6,370.00**
- 09:55:23→09:55:50 `NIFTY|OPT|2026-12-29|25150|CE` 137.60→143.10 | peak `+7.75 pts (+5.6%)` worst `-1.3499999999999943` | `TARGET (premium)` | **+4,290.00**
- 09:58:20→09:59:15 `NIFTY|OPT|2026-12-29|25150|CE` 130.15→132.85 | peak `+3.40 pts (+2.6%)` worst `-1.5999999999999943` | `FORECAST GONE (edge -0.067 below -0.058)` | **+2,281.50**
- 10:03:02→10:03:20 `NIFTY|OPT|2026-12-29|25300|PE` 123.65→128.10 | peak `+4.45 pts (+3.6%)` worst `-2.450000000000003` | `FORECAST GONE (edge -0.062 below -0.058)` | **+4,049.50**
- 10:05:36→10:05:50 `NIFTY|OPT|2026-12-29|25150|CE` 115.55→115.00 | peak `+1.25 pts (+1.1%)` worst `-0.5499999999999972` | `FORECAST GONE (edge -0.067 below -0.058)` | **-572.00**
- 10:12:17→10:12:31 `NIFTY|OPT|2026-12-29|25300|PE` 123.35→124.40 | peak `+2.55 pts (+2.1%)` worst `-1.5999999999999943` | `FORECAST GONE (edge -0.062 below -0.058)` | **+1,023.75**
- ... (36 more trades on 28 Dec omitted for dossier brevity)
