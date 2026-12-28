# Agent 043 Evidence Dossier — `conductor_p4`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Four-source rest
- **Code pointer**: `apex/engine/conductor.py pair_rest and PairConductor.admit`
- **Exact mechanic (Doc 209/choices)**: The pair adds Leader and Breakout. The two-loss rest counts gross pnl_rs signs grouped by source. Policy tag p4.
- **Prior candidate hypothesis (treat as unverified)**: In a copy change only the sign used by the existing loss count to the paid net_rs sign. Record which source retries differ. | Risk: A small fee-only loss can remove a later major winner. | Check: Reject if gross and net never disagree or the missed source profit exceeds losses prevented.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `2 of 6`, losing days `0 of 1`, avg `+2.48`, ex-best2 `-2.55`, cause: Leader and Breakout hold the slot while the pair signals, prior label: `Keep (checker: one live day only)`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +398,929.62 | +492,475.75 | +93,546.13 | +8,865.10 | +0.00 | 22/22/1 | +28,976.94 | -227,596.69 | 308 (161/147/0, 47.7%) | 21 | 108/271 | 2026-11-17 (+212,308.72) / 2026-12-22 (-49,173.89) |
| Early 22d (≤20 Nov) | 22 | +545,578.57 | +601,155.75 | +55,577.18 | +24,799.03 | +4,602.90 | 13/9/0 | +175,625.89 | -57,668.53 | 173 (104/69/0, 39.9%) | 13 | 56/156 | 2026-11-17 (+212,308.72) / 2026-11-03 (-24,650.50) |
| Later 23d (≥23 Nov) | 23 | -146,648.95 | -108,680.00 | +37,968.95 | -6,376.04 | -10,005.52 | 9/13/1 | -210,672.69 | -227,596.69 | 135 (57/78/0, 57.8%) | 8 | 52/115 | 2026-11-25 (+33,747.85) / 2026-12-22 (-49,173.89) |
| 21–24 Dec | 4 | -80,565.76 | -74,704.50 | +5,861.26 | -20,141.44 | -24,450.72 | 1/3/0 | -77,776.14 | -98,075.34 | 22 (8/14/0, 63.6%) | 1 | 13/10 | 2026-12-24 (+17,509.58) / 2026-12-22 (-49,173.89) |
| Strict whole | 32 | +112,058.65 | +171,333.50 | +59,274.85 | +3,501.83 | -5,983.13 | 13/18/1 | -147,792.42 | -206,880.52 | 202 (97/105/0, 52.0%) | 15 | 77/172 | 2026-11-17 (+212,308.72) / 2026-12-22 (-49,173.89) |
- Defective 19 Oct (excluded above): `+131,360.38`, closes `12`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 64, 'touch/sweep': 65, 'sweep/sweep': 108, 'touch/touch': 71}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+492,475.75` → after-fee `+398,929.62` (fees `+93,546.13`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+8,865.10` vs `conductor` `+3,996.74`, vs `futures_only` `+5,773.92`, vs `random_entry` `+12,732.17`
- Daily Pearson corr: vs `conductor` `0.427`, vs `futures_only` `0.313`, vs `random_entry` `-0.050`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_rg` (71.6%, 272/308 vs 344), `conductor_four` (71.6%, 272/308 vs 344), `conductor_cy` (70.7%, 268/308 vs 339), `conductor_fl` (70.5%, 272/308 vs 350), `conductor_sl` (70.4%, 259/308 vs 319), `conductor_ts` (69.7%, 301/308 vs 425)

## 2b. Full-Engine Account Table (Doc 205/208, 45 non-defect days)
- Net: `+398,929.62`, Trades: `308` (`161W/147L`), Fees: `+93,546.13`, ≥20%: `21`
- Total `surrenderedFromPositivePeak` across all days: `+0.00` (0 days gave back from positive booked peak)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 61 | 13.1% | -315,566.66 | -5,173.22 | +16,963.16 |
| `COUNCIL STALL_LOCK` | 45 | 100.0% | +284,343.73 | +6,318.75 | +13,171.02 |
| `COUNCIL BE_LOCK` | 26 | 100.0% | +89,126.32 | +3,427.94 | +9,829.68 |
| `COUNCIL STALL` | 25 | 48.0% | -8,811.76 | -352.47 | +6,770.76 |
| `TIME (max hold 30 min)` | 20 | 60.0% | +32,701.69 | +1,635.08 | +5,606.06 |
| `COUNCIL SL` | 19 | 0.0% | -424,406.31 | -22,337.17 | +6,615.56 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -51,244.68 | -10,248.94 | +1,288.93 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -51,566.26 | -10,313.25 | +1,318.01 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +84,816.90 | +16,963.38 | +1,496.60 |
| `COUNCIL TIME` | 5 | 100.0% | +219,343.15 | +43,868.63 | +3,008.85 |
| `COUNCIL TP` | 5 | 100.0% | +352,854.86 | +70,570.97 | +2,331.14 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 5 | 0.0% | -49,405.10 | -9,881.02 | +1,321.35 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 39 | 100 | 51/49 | +60,300.56 | -132,657.53 | 6 | +60,817.61 |
| `COMPRESSION` | 29 | 53 | 29/24 | +83,766.42 | -12,817.85 | 3 | -66,520.01 |
| `RANGE` | 30 | 53 | 27/26 | +23,282.94 | -35,580.08 | 4 | -18,533.00 |
| `UNCERTAIN` | 22 | 40 | 18/22 | +21,248.97 | -22,271.14 | 4 | +60,513.80 |
| `WARMING` | 27 | 39 | 24/15 | +232,912.68 | +119,369.75 | 3 | +96,818.50 |
| `EXHAUSTION` | 9 | 10 | 4/6 | -12,950.10 | -30,013.73 | 1 | -6,673.76 |
| `BREAKOUT` | 5 | 6 | 3/3 | -24,655.65 | -30,702.14 | 0 | -29,388.29 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 147t, 57%W, +417,365.48, `PE`: 161t, 48%W, -18,435.86
- **Month**: `2026-10`: 76t, 59%W, +256,861.76 (fees +25,439.74), `2026-11`: 126t, 60%W, +332,299.18 (fees +39,218.07), `2026-12`: 106t, 39%W, -190,231.32 (fees +28,888.32)
- **Entry IST**: `09:15-09:44`: 64t, 58%W, +249,515.00, `09:45-10:29`: 79t, 46%W, +23,680.56, `10:30-11:59`: 63t, 46%W, -175,045.23, `12:00-13:59`: 77t, 61%W, +368,696.70, `14:00-14:59`: 25t, 48%W, -67,917.41
- **Hold sec**: `<30s`: 1t, 0%W, -15,278.49, `30-119s`: 25t, 24%W, -196,021.71, `120-599s`: 122t, 52%W, +9,885.37, `600-1799s`: 127t, 56%W, +504,691.31, `>=1800s`: 33t, 64%W, +95,653.14

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-10-26 `22450CE` 705.0s `COUNCIL FWD_TRAIL` `+73,194.36`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-10-26 `22650CE` 405.0s `COUNCIL FWD_TRAIL` `-29,558.06`; 2026-12-15 `25800CE` 209.0s `COUNCIL SL` `-28,426.79`; 2026-10-27 `22800PE` 81.0s `COUNCIL SL` `-28,176.88`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +383,905.82 | +304,750.88 | -79,154.94 | 13 | 0 | 0/0 | -77,642.67 | -20,727.61 | -58,427.33 | 0/0 | -101,202.79 |
| `failed_followthrough` | early | 22 | +545,578.57 | +473,771.93 | -71,806.64 | 8 | -1 | 0/0 | -70,533.50 | -14,308.22 | -57,498.42 | 0/0 | -93,854.49 |
| `failed_followthrough` | later | 22 | -161,672.75 | -169,021.05 | -7,348.30 | 5 | 1 | 0/0 | -7,109.17 | -6,419.39 | -928.91 | 0/0 | -21,500.17 |
| `failed_followthrough` | strict | 31 | +97,034.85 | +6,450.54 | -90,584.31 | 10 | 1 | 0/0 | -88,475.13 | -23,261.00 | -67,323.31 | 0/0 | -104,736.18 |
| `failed_thrust` | all | 44 | +383,905.82 | +485,518.76 | +101,612.94 | -16 | -1 | 0/0 | +111,809.06 | +83,830.31 | +17,782.63 | 16/8 | +74,178.55 |
| `failed_thrust` | early | 22 | +545,578.57 | +601,162.34 | +55,583.77 | -10 | 0 | 0/0 | +62,889.82 | +41,980.54 | +13,603.23 | 10/6 | +28,149.38 |
| `failed_thrust` | later | 22 | -161,672.75 | -115,643.58 | +46,029.17 | -6 | -1 | 0/0 | +48,919.24 | +41,849.77 | +4,179.40 | 6/2 | +25,279.79 |
| `failed_thrust` | strict | 31 | +97,034.85 | +152,179.73 | +55,144.88 | -11 | -1 | 0/0 | +62,699.66 | +43,498.65 | +11,646.23 | 11/6 | +35,324.02 |
| `premium_refusal` | all | 44 | +383,905.82 | +346,760.34 | -37,145.48 | 0 | 1 | 0/0 | -34,983.83 | -34,845.64 | -2,299.84 | 0/3 | -37,145.48 |
| `premium_refusal` | early | 22 | +545,578.57 | +508,433.09 | -37,145.48 | 0 | 1 | 0/0 | -34,983.83 | -34,845.64 | -2,299.84 | 0/3 | -37,145.48 |
| `premium_refusal` | later | 22 | -161,672.75 | -161,672.75 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +97,034.85 | +95,134.37 | -1,900.48 | 0 | 0 | 0/0 | -1,528.76 | -1,900.48 | +0.00 | 0/1 | -1,900.48 |
| `spread_toll` | all | 44 | +383,905.82 | +383,905.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +545,578.57 | +545,578.57 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -161,672.75 | -161,672.75 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +97,034.85 | +97,034.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +383,905.82 | +545,954.62 | +162,048.80 | -36 | 0 | 1/0 | +188,399.24 | +140,542.79 | +21,506.01 | 36/23 | +140,871.94 |
| `trend_conflict` | early | 22 | +545,578.57 | +639,260.15 | +93,681.58 | -17 | 1 | 1/0 | +106,600.72 | +67,375.02 | +26,306.56 | 17/13 | +72,504.72 |
| `trend_conflict` | later | 22 | -161,672.75 | -93,305.53 | +68,367.22 | -19 | -1 | 0/0 | +81,798.52 | +73,167.77 | -4,800.55 | 19/10 | +48,122.11 |
| `trend_conflict` | strict | 31 | +97,034.85 | +203,015.59 | +105,980.74 | -26 | -1 | 1/0 | +124,973.19 | +95,181.02 | +10,799.72 | 26/16 | +85,735.63 |
| `unconfirmed_recovery` | all | 44 | +383,905.82 | +322,062.80 | -61,843.02 | -35 | 4 | 2/0 | -22,753.38 | -81,836.14 | +19,993.12 | 35/40 | -85,173.78 |
| `unconfirmed_recovery` | early | 22 | +545,578.57 | +471,026.48 | -74,552.09 | -19 | 2 | 1/0 | -51,477.44 | -101,722.51 | +27,170.42 | 19/24 | -97,882.85 |
| `unconfirmed_recovery` | later | 22 | -161,672.75 | -148,963.68 | +12,709.07 | -16 | 2 | 1/0 | +28,724.06 | +19,886.37 | -7,177.30 | 16/16 | -5,568.40 |
| `unconfirmed_recovery` | strict | 31 | +97,034.85 | +114,078.33 | +17,043.48 | -25 | 1 | 2/0 | +40,908.10 | +7,488.23 | +9,555.25 | 25/23 | -6,287.28 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `10` across `2` active days
- Trades with positive `peak_pts > 0` that ended negative: **`3`** (of which `≥+5%`: **`2`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+17,191.11`, closed peak `+17,191.11`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-22,062.04**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
