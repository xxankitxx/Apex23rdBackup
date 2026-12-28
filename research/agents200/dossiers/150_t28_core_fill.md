# Agent 150 Evidence Dossier — `t28_core_fill`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Core plus retest
- **Code pointer**: `apex/engine/paper.py evaluate_spot_breakout`
- **Exact mechanic (Doc 209/choices)**: The core pullback restrictions are combined with a secondary retest entry.
- **Prior candidate hypothesis (treat as unverified)**: Record whether the impulse failed only the duration condition. Test a distinct retest with a new origin after the rejected spike. | Risk: A new origin can delay a genuine breakout. | Check: Reject if secondary entries tied to rejected spikes show no excess loss over independent retests.
- **Doc 207/210 selected rule**: `premium_refusal` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `259 of 426`, losing days `18 of 29`, avg `-0.43`, ex-best2 `-0.61`, cause: costs on 272 fillers plus poor pullbacks; same fillers as t28_d46_fill, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +172,684.68 | +358,735.00 | +186,050.32 | +3,837.44 | -11,289.95 | 20/24/1 | -130,487.05 | -339,926.30 | 657 (270/387/0, 58.9%) | 0 | 0/0 | 2026-10-21 (+206,911.41) / 2026-11-27 (-55,646.29) |
| Early 22d (≤20 Nov) | 22 | +434,503.46 | +532,278.50 | +97,775.04 | +19,750.16 | +5,955.41 | 12/10/0 | +131,331.73 | -156,315.42 | 320 (146/174/0, 54.4%) | 0 | 0/0 | 2026-10-21 (+206,911.41) / 2026-11-02 (-52,644.28) |
| Later 23d (≥23 Nov) | 23 | -261,818.78 | -173,543.50 | +88,275.28 | -11,383.43 | -12,429.47 | 8/14/1 | -360,470.20 | -339,926.30 | 337 (124/213/0, 63.2%) | 0 | 0/0 | 2026-11-25 (+81,552.20) / 2026-11-27 (-55,646.29) |
| 21–24 Dec | 4 | -87,929.71 | -69,605.25 | +18,324.46 | -21,982.43 | -19,536.93 | 1/3/0 | -79,217.48 | -91,165.79 | 64 (21/43/0, 67.2%) | 0 | 0/0 | 2026-12-21 (+3,236.08) / 2026-12-23 (-52,091.93) |
| Strict whole | 32 | +75,276.67 | +207,957.75 | +132,681.08 | +2,352.40 | -10,426.24 | 14/17/1 | -214,663.86 | -298,538.63 | 467 (191/276/0, 59.1%) | 0 | 0/0 | 2026-10-21 (+206,911.41) / 2026-11-27 (-55,646.29) |
- Defective 19 Oct (excluded above): `+104,220.02`, closes `14`
- Stale exits: `0`, gap trades: `66`; fill-basis counts: `{'source/source': 657}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+358,735.00` → after-fee `+172,684.68` (fees `+186,050.32`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+3,837.44` vs `conductor` `-1,030.92`, vs `futures_only` `+746.26`, vs `random_entry` `+7,704.51`
- Daily Pearson corr: vs `conductor` `0.180`, vs `futures_only` `-0.129`, vs `random_entry` `0.048`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `t28_all` (88.7%, 630/657 vs 683), `t28_d46_fill` (80.3%, 595/657 vs 679), `t28_core` (32.8%, 226/657 vs 257), `t28_d46` (30.5%, 225/657 vs 305)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 82 | 23.2% | -325,213.98 | -3,966.02 | +23,555.48 |
| `STOP (filler premium -7.1 %)` | 55 | 0.0% | -368,094.31 | -6,692.62 | +14,039.31 |
| `STOP (filler premium -7.2 %)` | 46 | 0.0% | -339,280.64 | -7,375.67 | +12,483.39 |
| `STOP (filler premium -7.3 %)` | 34 | 0.0% | -250,947.65 | -7,380.81 | +9,189.90 |
| `STOP (filler premium -7.0 %)` | 30 | 0.0% | -185,265.75 | -6,175.52 | +7,269.75 |
| `TARGET (filler premium +10.1 %)` | 24 | 100.0% | +220,993.02 | +9,208.04 | +7,004.23 |
| `TARGET (filler premium +10.2 %)` | 21 | 100.0% | +205,625.18 | +9,791.68 | +6,443.82 |
| `TARGET (filler premium +10.0 %)` | 19 | 100.0% | +176,019.43 | +9,264.18 | +5,668.57 |
| `TARGET (filler premium +10.3 %)` | 18 | 100.0% | +155,017.58 | +8,612.09 | +4,950.67 |
| `STOP (filler premium -7.4 %)` | 18 | 0.0% | -130,132.10 | -7,229.56 | +4,753.60 |
| `TARGET (filler premium +10.4 %)` | 16 | 100.0% | +156,121.38 | +9,757.59 | +4,886.87 |
| `STOP (filler premium -7.5 %)` | 15 | 0.0% | -103,702.51 | -6,913.50 | +3,680.51 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 44 | 235 | 86/149 | -153,092.16 | -231,695.28 | 6 | -97,320.27 |
| `UNCERTAIN` | 40 | 135 | 61/74 | +20,582.41 | -31,766.94 | 4 | -94,441.68 |
| `COMPRESSION` | 34 | 94 | 44/50 | +123,100.31 | +91,472.38 | 4 | +53,745.20 |
| `RANGE` | 38 | 74 | 29/45 | -85,848.62 | -119,208.08 | 2 | -30,926.99 |
| `WARMING` | 26 | 47 | 17/30 | -37,148.82 | -94,004.20 | 0 | -24,350.47 |
| `EXHAUSTION` | 24 | 43 | 17/26 | -24,513.51 | -82,362.97 | 0 | -15,856.34 |
| `BREAKOUT` | 19 | 29 | 12/17 | +84,429.96 | -13,031.72 | 2 | +115,502.27 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 305t, 41%W, +86,282.88, `PE`: 352t, 41%W, +86,401.80
- **Month**: `2026-10`: 118t, 50%W, +282,203.98 (fees +37,973.02), `2026-11`: 265t, 42%W, +174,760.71 (fees +75,840.29), `2026-12`: 274t, 36%W, -284,280.01 (fees +72,237.01)
- **Entry IST**: `09:15-09:44`: 59t, 39%W, -2,204.40, `09:45-10:29`: 119t, 34%W, -189,330.70, `10:30-11:59`: 184t, 42%W, +85,874.60, `12:00-13:59`: 209t, 47%W, +397,791.89, `14:00-14:59`: 86t, 33%W, -119,446.71
- **Hold sec**: `<30s`: 23t, 13%W, -127,435.24, `30-119s`: 172t, 29%W, -392,551.11, `120-599s`: 325t, 47%W, +445,501.36, `600-1799s`: 114t, 47%W, +142,933.68, `>=1800s`: 23t, 43%W, +104,235.99

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25400PE` 76.2s `LOCK (49.20 fell 12.5 % from best 56.25; armed +18 % at 13:08:34)` `+72,209.27`; 2026-11-09 `24950CE` 256.6s `LOCK (73.30 fell 11.1 % from best 82.45; armed +18 % at 14:12:51)` `+64,132.55`; 2026-11-17 `25450PE` 298.3s `LOCK (55.65 fell 10.5 % from best 62.20; armed +18 % at 13:03:46)` `+56,357.56`; 2026-10-21 `22750PE` 2478.3s `BOOK at DAY LOW 22703.3 (best 22705.6 could not break it) (locked +18 % at 13:14:14)` `+44,511.37`; 2026-11-25 `25850CE` 3406.3s `TARGET (25892.8) (locked +18 % at 10:36:23)` `+42,317.32`
**Losers**: 2026-11-17 `25350CE` 36.0s `STOP (premium -11.3 %, hard stop -10 %)` `-26,758.50`; 2026-11-09 `25100PE` 89.2s `STOP (premium -11.4 %, hard stop -10 %)` `-25,860.54`; 2026-10-21 `22650PE` 161.7s `STOP (filler premium -7.2 %)` `-24,592.11`; 2026-11-17 `25350PE` 10.0s `TRAIL` `-20,836.02`; 2026-10-21 `22700PE` 502.3s `STOP (filler premium -7.3 %)` `-18,307.56`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -72,490.43 | -210,629.14 | -138,138.71 | 17 | 4 | 2/0 | -134,926.79 | -65,517.45 | -72,621.26 | 0/0 | -158,457.01 |
| `failed_followthrough` | early | 22 | +266,893.91 | +197,030.73 | -69,863.18 | 8 | 2 | 1/0 | -67,885.06 | -27,760.09 | -42,103.09 | 0/0 | -90,181.48 |
| `failed_followthrough` | later | 23 | -339,384.34 | -407,659.87 | -68,275.53 | 9 | 2 | 1/0 | -67,041.73 | -37,757.36 | -30,518.17 | 0/0 | -76,109.57 |
| `failed_followthrough` | strict | 32 | -93,648.28 | -223,420.61 | -129,772.33 | 14 | 3 | 1/0 | -126,223.58 | -95,810.92 | -33,961.41 | 0/0 | -150,090.63 |
| `failed_thrust` | all | 45 | -72,490.43 | -582.91 | +71,907.52 | -66 | -1 | 3/0 | +118,323.38 | +128,050.65 | -56,143.13 | 66/32 | +12,517.02 |
| `failed_thrust` | early | 22 | +266,893.91 | +164,012.31 | -102,881.60 | -25 | 2 | 2/0 | -75,425.38 | -38,313.05 | -64,568.55 | 25/19 | -121,188.86 |
| `failed_thrust` | later | 23 | -339,384.34 | -164,595.22 | +174,789.12 | -41 | -3 | 1/0 | +193,748.76 | +166,363.70 | +8,425.42 | 41/13 | +115,398.62 |
| `failed_thrust` | strict | 32 | -93,648.28 | -4,396.72 | +89,251.56 | -52 | -1 | 2/0 | +120,825.21 | +114,490.76 | -25,239.20 | 52/22 | +29,861.06 |
| `premium_refusal` | all | 45 | -72,490.43 | -37,549.05 | +34,941.38 | -8 | 0 | 0/0 | +38,230.48 | +31,696.57 | +3,244.81 | 8/3 | +20,773.32 |
| `premium_refusal` | early | 22 | +266,893.91 | +310,372.90 | +43,478.99 | -7 | 0 | 0/0 | +45,524.97 | +42,459.63 | +1,019.36 | 7/1 | +29,310.93 |
| `premium_refusal` | later | 23 | -339,384.34 | -347,921.95 | -8,537.61 | -1 | 0 | 0/0 | -7,294.49 | -10,763.06 | +2,225.45 | 1/2 | -11,392.67 |
| `premium_refusal` | strict | 32 | -93,648.28 | -91,723.59 | +1,924.69 | -3 | 0 | 0/0 | +4,181.04 | -612.06 | +2,536.75 | 3/3 | -12,243.37 |
| `spread_toll` | all | 45 | -72,490.43 | -72,490.43 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +266,893.91 | +266,893.91 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -339,384.34 | -339,384.34 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -93,648.28 | -93,648.28 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -72,490.43 | -33,858.76 | +38,631.67 | -26 | 1 | 1/0 | +55,000.92 | +61,023.47 | -22,391.80 | 26/14 | +17,146.15 |
| `trend_conflict` | early | 22 | +266,893.91 | +244,913.66 | -21,980.25 | -12 | 2 | 1/0 | -11,623.27 | +1,202.15 | -23,182.40 | 12/8 | -36,065.26 |
| `trend_conflict` | later | 23 | -339,384.34 | -278,772.42 | +60,611.92 | -14 | -1 | 0/0 | +66,624.19 | +59,821.32 | +790.60 | 14/6 | +39,126.40 |
| `trend_conflict` | strict | 32 | -93,648.28 | -83,470.04 | +10,178.24 | -16 | 0 | 1/0 | +20,942.82 | +29,230.80 | -19,052.56 | 16/9 | -11,307.28 |
| `unconfirmed_recovery` | all | 45 | -72,490.43 | -44,821.39 | +27,669.04 | -62 | 1 | 4/0 | +68,295.69 | +41,101.44 | -13,432.40 | 62/38 | -5,569.10 |
| `unconfirmed_recovery` | early | 22 | +266,893.91 | +238,564.36 | -28,329.55 | -31 | 1 | 2/0 | -2,866.30 | -30,411.35 | +2,081.80 | 31/25 | -61,567.69 |
| `unconfirmed_recovery` | later | 23 | -339,384.34 | -283,385.75 | +55,998.59 | -31 | 0 | 2/0 | +71,161.99 | +71,512.79 | -15,514.20 | 31/13 | +32,653.44 |
| `unconfirmed_recovery` | strict | 32 | -93,648.28 | -8,036.26 | +85,612.02 | -43 | 1 | 2/0 | +110,560.69 | +87,313.96 | -1,701.94 | 43/23 | +52,373.88 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `271` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`161`** (of which `≥+5%`: **`65`**, `≥+10%`: **`13`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`9`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 11 | +10,247.25 | +33,302.75 | pnl_rs(gross) |
| 2026-12-17 | 14 | +1,319.50 | +15,070.25 | pnl_rs(gross) |
| 2026-12-18 | 11 | -9,158.50 | +12,701.00 | pnl_rs(gross) |
| 2026-12-21 | 18 | +37,544.00 | +68,331.25 | pnl_rs(gross) |
| 2026-12-22 | 20 | +31,443.75 | +36,166.00 | pnl_rs(gross) |
| 2026-12-23 | 14 | -54,999.75 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 8 | -12,486.50 | +24,004.50 | pnl_rs(gross) |
| 2026-12-28 | 20 | +17,241.25 | +25,723.75 | pnl_rs(gross) |

### 2026-12-28 Trades (20 closes, day close `+17,241.25`, closed peak `+25,723.75`, metric `pnl_rs(gross)`)
- 09:31:30→09:31:41 `NIFTY|OPT|2026-12-29|25200|PE` 77.25→70.80 | peak `+0.00 pts (+0.0%)` worst `-6.450000000000003` | `STOP (filler premium -8.3 %)` | **-7,965.75**
- 09:35:54→09:36:35 `NIFTY|OPT|2026-12-29|25300|CE` 71.80→65.70 | peak `+1.10 pts (+1.5%)` worst `-6.099999999999994` | `STOP (filler premium -8.5 %)` | **-7,533.50**
- 09:37:49→09:38:21 `NIFTY|OPT|2026-12-29|25300|CE` 71.30→65.40 | peak `+1.55 pts (+2.2%)` worst `-5.8999999999999915` | `STOP (filler premium -8.3 %)` | **-6,903.00**
- 09:45:58→09:47:22 `NIFTY|OPT|2026-12-29|25300|CE` 72.35→66.95 | peak `+4.00 pts (+5.5%)` worst `-5.549999999999997` | `STOP (filler premium -7.5 %)` | **-5,616.00**
- 09:55:00→09:58:19 `NIFTY|OPT|2026-12-29|25250|PE` 86.70→94.55 | peak `+8.70 pts (+10.0%)` worst `-3.299999999999997` | `TARGET (filler premium +10.0 %)` | **+6,123.00**
- 09:59:03→10:05:23 `NIFTY|OPT|2026-12-29|25200|PE` 71.05→78.70 | peak `+7.65 pts (+10.8%)` worst `-2.950000000000003` | `TARGET (filler premium +10.8 %)` | **+7,956.00**
- 10:05:40→10:06:46 `NIFTY|OPT|2026-12-29|25200|PE` 78.60→72.85 | peak `+1.85 pts (+2.4%)` worst `-5.75` | `STOP (filler premium -7.3 %)` | **-5,980.00**
- 10:13:20→10:14:55 `NIFTY|OPT|2026-12-29|25250|CE` 69.15→77.10 | peak `+7.95 pts (+11.5%)` worst `-0.3500000000000085` | `TARGET (filler premium +11.5 %)` | **+8,784.75**
- 10:14:56→10:15:54 `NIFTY|OPT|2026-12-29|25250|PE` 82.50→74.10 | peak `+0.25 pts (+0.3%)` worst `-8.400000000000006` | `STOP (premium -10.2 %, hard stop -10 %)` | **-8,736.00**
- 10:16:09→10:17:22 `NIFTY|OPT|2026-12-29|25300|CE` 62.55→69.60 | peak `+7.15 pts (+11.4%)` worst `-2.6999999999999957` | `TARGET (filler premium +11.3 %)` | **+8,706.75**
- 10:23:53→10:24:31 `NIFTY|OPT|2026-12-29|25400|CE` 66.35→61.50 | peak `+1.45 pts (+2.2%)` worst `-4.849999999999994` | `STOP (filler premium -7.3 %)` | **-6,305.00**
- 10:39:08→10:43:36 `NIFTY|OPT|2026-12-29|25400|CE` 62.90→68.65 | peak `+6.45 pts (+10.3%)` worst `-1.8999999999999986` | `TARGET (filler premium +10.3 %)` | **+7,475.00**
- 10:45:19→10:51:11 `NIFTY|OPT|2026-12-29|25400|CE` 70.15→77.40 | peak `+7.60 pts (+10.8%)` worst `-4.400000000000006` | `TARGET (filler premium +10.3 %)` | **+8,953.75**
- 10:54:57→11:00:02 `NIFTY|OPT|2026-12-29|25400|CE` 76.55→84.50 | peak `+7.95 pts (+10.4%)` worst `-1.7000000000000028` | `TARGET (filler premium +10.4 %)` | **+9,818.25**
- 11:25:15→11:26:53 `NIFTY|OPT|2026-12-29|25400|CE` 79.50→73.50 | peak `+0.50 pts (+0.6%)` worst `-6.0` | `STOP (filler premium -7.5 %)` | **-8,190.00**
- ... (5 more trades on 28 Dec omitted for dossier brevity)
