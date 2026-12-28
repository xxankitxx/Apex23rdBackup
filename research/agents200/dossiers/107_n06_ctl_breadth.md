# Agent 107 Evidence Dossier — `n06_ctl_breadth`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Breadth control
- **Code pointer**: `apex/engine/gen2.py Gen2._ctl_breadth and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: Weight moving in one direction supplies the control. Signal key ctl_breadth.
- **Prior candidate hypothesis (treat as unverified)**: Compute a second breadth fraction excluding the largest contributor. Use its crossing only to distinguish single-name shocks. | Risk: Removing a legitimate leader can delay a trend. | Check: Reject if the single-name shock subset has no higher loss rate after spread matching.
- **Doc 207/210 selected rule**: `unconfirmed_recovery` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `1152 of 2180`, losing days `27 of 30`, avg `-0.75`, ex-best2 `-0.77`, cause: costs on 73 trades a day; the option has already moved, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -1,593,440.29 | -755,582.75 | +837,857.54 | -35,409.78 | -31,303.99 | 5/39/1 | -1,645,978.19 | -1,593,440.29 | 3267 (1577/1685/5, 51.6%) | 0 | 0/0 | 2026-10-23 (+30,854.65) / 2026-12-22 (-106,040.89) |
| Early 22d (≤20 Nov) | 22 | -714,999.67 | -294,758.75 | +420,240.92 | -32,499.99 | -27,673.38 | 3/19/0 | -767,537.57 | -714,999.67 | 1642 (797/845/0, 51.5%) | 0 | 0/0 | 2026-10-23 (+30,854.65) / 2026-11-09 (-105,521.94) |
| Later 23d (≥23 Nov) | 23 | -878,440.62 | -460,824.00 | +417,616.62 | -38,193.07 | -31,303.99 | 2/20/1 | -901,885.85 | -878,440.62 | 1625 (780/840/5, 51.7%) | 0 | 0/0 | 2026-12-07 (+13,971.15) / 2026-12-22 (-106,040.89) |
| 21–24 Dec | 4 | -148,624.66 | -62,357.75 | +86,266.91 | -37,156.17 | -26,028.93 | 1/3/0 | -137,344.88 | -158,098.74 | 310 (148/162/0, 52.3%) | 0 | 0/0 | 2026-12-21 (+9,474.08) / 2026-12-22 (-106,040.89) |
| Strict whole | 32 | -1,184,782.40 | -587,505.75 | +597,276.65 | -37,024.45 | -28,809.26 | 3/28/1 | -1,220,436.80 | -1,184,782.40 | 2341 (1131/1206/4, 51.5%) | 0 | 0/0 | 2026-11-17 (+21,683.25) / 2026-12-22 (-106,040.89) |
- Defective 19 Oct (excluded above): `-65,801.41`, closes `28`
- Stale exits: `6`, gap trades: `116`; fill-basis counts: `{'source/source': 3267}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-755,582.75` → after-fee `-1,593,440.29` (fees `+837,857.54`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-35,409.78` vs `conductor` `-40,278.14`, vs `futures_only` `-38,500.96`, vs `random_entry` `-31,542.72`
- Daily Pearson corr: vs `conductor` `0.250`, vs `futures_only` `-0.177`, vs `random_entry` `-0.231`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP` | 1428 | 0.2% | -6,857,107.44 | -4,801.90 | +352,248.69 |
| `TARGET` | 1353 | 99.3% | +5,495,904.17 | +4,062.01 | +360,709.58 |
| `HOLD-LIMIT` | 486 | 42.8% | -232,237.02 | -477.85 | +124,899.27 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `COMPRESSION` | 42 | 781 | 370/411 | -380,984.85 | -426,673.47 | 1 | -154,482.67 |
| `RANGE` | 42 | 710 | 327/383 | -379,093.11 | -423,423.39 | 3 | -270,270.37 |
| `DIRECTIONAL` | 42 | 606 | 284/322 | -373,864.93 | -399,252.55 | 4 | -293,343.90 |
| `EXHAUSTION` | 42 | 490 | 260/230 | -83,921.93 | -107,597.38 | 2 | -105,266.53 |
| `UNCERTAIN` | 42 | 441 | 185/256 | -373,809.44 | -396,607.44 | 2 | -313,644.50 |
| `BREAKOUT` | 34 | 87 | 36/51 | -132,277.65 | -144,272.57 | 0 | -116,589.52 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 1588t, 48%W, -762,869.58, `PE`: 1679t, 48%W, -830,570.71
- **Month**: `2026-10`: 594t, 49%W, -215,016.52 (fees +152,837.52), `2026-11`: 1386t, 48%W, -651,916.04 (fees +353,579.04), `2026-12`: 1287t, 47%W, -726,507.73 (fees +331,440.98)
- **Entry IST**: `09:15-09:44`: 272t, 49%W, -92,010.96, `09:45-10:29`: 469t, 49%W, -224,161.20, `10:30-11:59`: 803t, 49%W, -337,072.74, `12:00-13:59`: 1097t, 47%W, -551,282.70, `14:00-14:59`: 494t, 45%W, -296,499.22, `15:00+`: 132t, 42%W, -92,413.47
- **Hold sec**: `<30s`: 375t, 54%W, +140,190.60, `30-119s`: 1431t, 48%W, -707,449.46, `120-599s`: 1459t, 46%W, -1,007,017.15, `600-1799s`: 1t, 0%W, -2,804.17, `>=1800s`: 1t, 0%W, -16,360.11

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25500PE` 136.1s `TARGET` `+25,076.61`; 2026-12-15 `25850CE` 165.3s `TARGET` `+24,671.75`; 2026-10-27 `22800PE` 75.0s `TARGET` `+21,969.13`; 2026-11-17 `25500PE` 296.3s `TARGET` `+17,976.45`; 2026-11-23 `25500CE` 73.9s `TARGET` `+17,872.77`
**Losers**: 2026-12-01 `25900CE` 112.3s `STOP` `-24,180.25`; 2026-11-09 `24900CE` 214.4s `STOP` `-21,851.93`; 2026-12-01 `26000PE` 264.3s `STOP` `-21,379.58`; 2026-11-09 `25050PE` 156.1s `STOP` `-19,835.69`; 2026-12-08 `26000CE` 120.6s `STOP` `-19,666.39`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 43 | -1,723,951.91 | -1,661,388.67 | +62,563.24 | 29 | -1 | 0/0 | +56,545.30 | +48,795.84 | +13,767.40 | 0/0 | +32,829.84 |
| `failed_followthrough` | early | 22 | -847,668.26 | -803,888.22 | +43,780.04 | 15 | -1 | 0/0 | +38,894.37 | +29,742.02 | +14,038.02 | 0/0 | +14,046.64 |
| `failed_followthrough` | later | 21 | -876,283.65 | -857,500.45 | +18,783.20 | 14 | 0 | 0/0 | +17,650.93 | +19,053.82 | -270.62 | 0/0 | +13,221.63 |
| `failed_followthrough` | strict | 30 | -1,253,597.49 | -1,214,203.64 | +39,393.85 | 21 | -1 | 0/0 | +35,113.79 | +36,077.04 | +3,316.81 | 0/0 | +9,660.45 |
| `failed_thrust` | all | 43 | -1,723,951.91 | -1,614,824.53 | +109,127.38 | -141 | -2 | 3/0 | +187,997.87 | +147,334.05 | -38,206.67 | 141/122 | +82,840.28 |
| `failed_thrust` | early | 22 | -847,668.26 | -800,847.65 | +46,820.61 | -62 | -1 | 2/0 | +84,558.09 | +58,736.86 | -11,916.25 | 62/61 | +20,533.51 |
| `failed_thrust` | later | 21 | -876,283.65 | -813,976.88 | +62,306.77 | -79 | -1 | 1/0 | +103,439.78 | +88,597.19 | -26,290.42 | 79/61 | +46,228.55 |
| `failed_thrust` | strict | 30 | -1,253,597.49 | -1,129,743.89 | +123,853.60 | -111 | -2 | 1/0 | +171,373.93 | +154,337.83 | -30,484.23 | 111/86 | +97,566.50 |
| `premium_refusal` | all | 43 | -1,723,951.91 | -1,729,928.81 | -5,976.90 | -29 | -1 | 0/0 | +20,952.89 | -11,759.09 | +5,782.19 | 29/34 | -21,640.01 |
| `premium_refusal` | early | 22 | -847,668.26 | -849,944.45 | -2,276.19 | -7 | -1 | 0/0 | +8,325.96 | -17,922.53 | +15,646.34 | 7/12 | -17,939.30 |
| `premium_refusal` | later | 21 | -876,283.65 | -879,984.36 | -3,700.71 | -22 | 0 | 0/0 | +12,626.93 | +6,163.44 | -9,864.15 | 22/22 | -8,813.35 |
| `premium_refusal` | strict | 30 | -1,253,597.49 | -1,237,589.51 | +16,007.98 | -22 | -1 | 0/0 | +31,254.56 | +15,345.11 | +662.87 | 22/23 | +344.87 |
| `spread_toll` | all | 43 | -1,723,951.91 | -1,723,951.91 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -847,668.26 | -847,668.26 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 21 | -876,283.65 | -876,283.65 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 30 | -1,253,597.49 | -1,253,597.49 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 43 | -1,723,951.91 | -1,745,214.82 | -21,262.91 | -113 | 0 | 2/0 | +88,641.41 | -18,321.37 | -2,941.54 | 113/153 | -46,560.84 |
| `trend_conflict` | early | 22 | -847,668.26 | -860,358.76 | -12,690.50 | -53 | 0 | 0/0 | +43,399.51 | -22,091.88 | +9,401.38 | 53/76 | -37,988.43 |
| `trend_conflict` | later | 21 | -876,283.65 | -884,856.06 | -8,572.41 | -60 | 0 | 2/0 | +45,241.90 | +3,770.51 | -12,342.92 | 60/77 | -25,985.59 |
| `trend_conflict` | strict | 30 | -1,253,597.49 | -1,289,034.64 | -35,437.15 | -81 | 0 | 2/0 | +40,882.17 | -24,162.32 | -11,274.83 | 81/114 | -52,850.33 |
| `unconfirmed_recovery` | all | 43 | -1,723,951.91 | -1,656,443.65 | +67,508.26 | -71 | -2 | 0/0 | +111,453.26 | +62,365.15 | +5,143.11 | 71/70 | +50,721.43 |
| `unconfirmed_recovery` | early | 22 | -847,668.26 | -798,387.63 | +49,280.63 | -40 | -1 | 0/0 | +66,269.08 | +46,747.33 | +2,533.30 | 40/34 | +32,493.80 |
| `unconfirmed_recovery` | later | 21 | -876,283.65 | -858,056.02 | +18,227.63 | -31 | -1 | 0/0 | +45,184.18 | +15,617.82 | +2,609.81 | 31/36 | +7,751.97 |
| `unconfirmed_recovery` | strict | 30 | -1,253,597.49 | -1,202,357.67 | +51,239.82 | -50 | -2 | 0/0 | +84,543.79 | +35,937.86 | +15,301.96 | 50/56 | +34,452.99 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `1339` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`615`** (of which `≥+5%`: **`57`**, `≥+10%`: **`9`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`8`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 68 | +26,958.75 | +31,843.50 | pnl_rs(gross) |
| 2026-12-17 | 91 | +9,798.75 | +16,129.75 | pnl_rs(gross) |
| 2026-12-18 | 74 | -69,436.25 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 68 | -9,158.50 | +51,431.25 | pnl_rs(gross) |
| 2026-12-22 | 74 | -86,791.25 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 89 | +458.25 | +24,440.00 | pnl_rs(gross) |
| 2026-12-24 | 73 | -13,588.25 | +1,599.00 | pnl_rs(gross) |
| 2026-12-28 | 66 | -38,509.25 | +22,626.50 | pnl_rs(gross) |

### 2026-12-28 Trades (66 closes, day close `-38,509.25`, closed peak `+22,626.50`, metric `pnl_rs(gross)`)
- 09:26:11→09:28:06 `NIFTY|OPT|2026-12-29|25150|CE` 152.75→145.20 | peak `+11.60 pts (+7.6%)` worst `-8.349999999999994` | `STOP` | **-4,907.50**
- 09:29:46→09:32:13 `NIFTY|OPT|2026-12-29|25300|PE` 128.05→120.40 | peak `+6.80 pts (+5.3%)` worst `-10.150000000000006` | `STOP` | **-5,469.75**
- 09:33:40→09:35:11 `NIFTY|OPT|2026-12-29|25150|CE` 142.15→153.65 | peak `+12.80 pts (+9.0%)` worst `-2.1500000000000057` | `TARGET` | **+6,727.50**
- 09:36:26→09:36:44 `NIFTY|OPT|2026-12-29|25200|CE` 127.05→118.20 | peak `+0.00 pts (+0.0%)` worst `-9.700000000000003` | `STOP` | **-6,327.75**
- 09:40:03→09:40:20 `NIFTY|OPT|2026-12-29|25300|PE` 124.20→128.35 | peak `+6.45 pts (+5.2%)` worst `0.0` | `TARGET` | **+2,967.25**
- 09:42:44→09:45:22 `NIFTY|OPT|2026-12-29|25350|PE` 142.70→130.25 | peak `+0.80 pts (+0.6%)` worst `-12.449999999999989` | `STOP` | **-8,092.50**
- 09:55:26→09:58:33 `NIFTY|OPT|2026-12-29|25300|PE` 118.60→121.85 | peak `+6.25 pts (+5.3%)` worst `-8.099999999999994` | `TARGET` | **+2,323.75**
- 09:59:41→10:04:42 `NIFTY|OPT|2026-12-29|25150|CE` 131.80→125.50 | peak `+1.35 pts (+1.0%)` worst `-10.650000000000006` | `HOLD-LIMIT` | **-4,095.00**
- 10:06:31→10:09:36 `NIFTY|OPT|2026-12-29|25150|CE` 117.60→124.50 | peak `+8.20 pts (+7.0%)` worst `-2.799999999999997` | `TARGET` | **+4,485.00**
- 10:11:07→10:12:26 `NIFTY|OPT|2026-12-29|25300|PE` 130.05→122.65 | peak `+2.60 pts (+2.0%)` worst `-8.300000000000011` | `STOP` | **-4,810.00**
- 10:14:21→10:15:11 `NIFTY|OPT|2026-12-29|25150|CE` 129.25→142.95 | peak `+13.70 pts (+10.6%)` worst `-1.9000000000000057` | `TARGET` | **+8,014.50**
- 10:17:20→10:17:27 `NIFTY|OPT|2026-12-29|25200|CE` 124.65→138.75 | peak `+15.00 pts (+12.0%)` worst `0.0` | `TARGET` | **+10,081.50**
- 10:21:26→10:22:02 `NIFTY|OPT|2026-12-29|25450|PE` 144.15→152.60 | peak `+8.45 pts (+5.9%)` worst `-6.849999999999994` | `TARGET` | **+5,492.50**
- 10:24:28→10:24:50 `NIFTY|OPT|2026-12-29|25300|CE` 116.05→107.80 | peak `+0.00 pts (+0.0%)` worst `-8.25` | `STOP` | **-7,507.50**
- 10:25:56→10:29:25 `NIFTY|OPT|2026-12-29|25400|PE` 114.30→105.60 | peak `+7.80 pts (+6.8%)` worst `-8.700000000000003` | `STOP` | **-7,351.50**
- ... (51 more trades on 28 Dec omitted for dossier brevity)
