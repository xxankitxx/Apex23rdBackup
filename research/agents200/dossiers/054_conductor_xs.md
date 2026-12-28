# Agent 054 Evidence Dossier — `conductor_xs`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Expiry switch
- **Code pointer**: `apex/engine/conductor.py xswitch_mode and AdaptiveConductor.admit`
- **Exact mechanic (Doc 209/choices)**: On expiry sessions prior expiry outcomes can select the pool or fade3x. Policy tag xswitch.
- **Prior candidate hypothesis (treat as unverified)**: Compare the six prior expiry differences with a leave-largest-out vote. Retain the current choice if the evidence is insufficient. | Risk: A real regime change may first appear on an extreme day. | Check: Reject if switches still depend on a single prior expiry or lose on later expiry dates.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `148 of 248`, losing days `18 of 28`, avg `-0.11`, ex-best2 `-0.79`, cause: Exact copy: the switch has stayed in pool mode, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +102,784.16 | +218,861.50 | +116,077.34 | +2,284.09 | -6,263.21 | 18/26/1 | -180,580.46 | -350,476.69 | 410 (206/204/0, 49.8%) | 27 | 170/313 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
| Early 22d (≤20 Nov) | 22 | +406,078.88 | +464,168.25 | +58,089.37 | +18,458.13 | +7,340.81 | 12/10/0 | +122,714.26 | -45,923.04 | 193 (111/82/0, 42.5%) | 13 | 69/159 | 2026-11-17 (+212,308.72) / 2026-10-22 (-24,742.35) |
| Later 23d (≥23 Nov) | 23 | -303,294.72 | -245,306.75 | +57,987.97 | -13,186.73 | -13,712.51 | 6/16/1 | -382,720.60 | -350,476.69 | 217 (95/122/0, 56.2%) | 14 | 101/154 | 2026-12-01 (+43,868.99) / 2026-12-22 (-74,962.64) |
| 21–24 Dec | 4 | -106,354.51 | -98,803.25 | +7,551.26 | -26,588.63 | -24,450.72 | 1/3/0 | -103,564.89 | -123,864.09 | 37 (14/23/0, 62.2%) | 2 | 24/14 | 2026-12-24 (+17,509.58) / 2026-12-22 (-74,962.64) |
| Strict whole | 32 | -56,115.57 | +25,268.75 | +81,384.32 | -1,753.61 | -10,093.43 | 9/22/1 | -315,966.64 | -329,736.49 | 293 (140/153/0, 52.2%) | 21 | 133/213 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 89, 'touch/sweep': 78, 'sweep/sweep': 170, 'touch/touch': 73}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+218,861.50` → after-fee `+102,784.16` (fees `+116,077.34`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+2,284.09` vs `conductor` `-2,584.27`, vs `futures_only` `-807.09`, vs `random_entry` `+6,151.16`
- Daily Pearson corr: vs `conductor` `0.258`, vs `futures_only` `-0.055`, vs `random_entry` `-0.194`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (96.0%, 409/410 vs 425), `conductor_rt` (96.0%, 409/410 vs 425), `conductor_m` (96.0%, 409/410 vs 425), `conductor_f2` (96.0%, 409/410 vs 425), `conductor_alt` (96.0%, 409/410 vs 425), `conductor_f8` (92.1%, 407/410 vs 439)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 83 | 15.7% | -433,022.76 | -5,217.14 | +21,342.01 |
| `COUNCIL SL` | 53 | 0.0% | -891,715.14 | -16,824.81 | +14,731.89 |
| `COUNCIL BE_LOCK` | 52 | 98.1% | +141,810.88 | +2,727.13 | +16,220.37 |
| `COUNCIL STALL_LOCK` | 49 | 100.0% | +300,842.03 | +6,139.63 | +14,069.97 |
| `COUNCIL STALL` | 27 | 44.4% | -11,441.27 | -423.75 | +7,034.27 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +33,215.58 | +1,444.16 | +6,258.92 |
| `COUNCIL TIME` | 11 | 100.0% | +337,188.76 | +30,653.52 | +4,490.24 |
| `COUNCIL TP` | 9 | 100.0% | +503,444.59 | +55,938.29 | +3,402.66 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -51,244.68 | -10,248.94 | +1,288.93 |
| `STOP (premium -10.2 %)` | 5 | 0.0% | -49,134.48 | -9,826.90 | +1,196.98 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -51,566.26 | -10,313.25 | +1,318.01 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +84,816.90 | +16,963.38 | +1,496.60 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 40 | 131 | 69/62 | +221,485.83 | +28,527.74 | 9 | +132,337.72 |
| `COMPRESSION` | 32 | 72 | 35/37 | -80,068.22 | -116,647.40 | 3 | -153,281.97 |
| `RANGE` | 32 | 64 | 31/33 | -66,254.01 | -93,591.59 | 6 | -6,915.84 |
| `UNCERTAIN` | 21 | 63 | 27/36 | -141,723.98 | -160,639.34 | 4 | -48,645.44 |
| `WARMING` | 28 | 49 | 29/20 | +200,888.06 | +87,345.13 | 3 | +59,361.64 |
| `BREAKOUT` | 9 | 12 | 6/6 | -24,573.69 | -61,985.40 | 1 | -38,278.19 |
| `EXHAUSTION` | 10 | 12 | 4/8 | -21,993.63 | -39,057.26 | 1 | -15,717.29 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 198t, 55%W, +210,876.75, `PE`: 212t, 46%W, -108,092.59
- **Month**: `2026-10`: 70t, 50%W, +34,983.73 (fees +20,464.52), `2026-11`: 173t, 57%W, +355,268.82 (fees +50,490.43), `2026-12`: 167t, 44%W, -287,468.39 (fees +45,122.39)
- **Entry IST**: `09:15-09:44`: 64t, 56%W, +217,875.93, `09:45-10:29`: 89t, 40%W, -134,971.24, `10:30-11:59`: 86t, 48%W, -97,382.19, `12:00-13:59`: 125t, 57%W, +316,662.15, `14:00-14:59`: 46t, 48%W, -199,400.49
- **Hold sec**: `<30s`: 4t, 50%W, -13,189.24, `30-119s`: 46t, 20%W, -403,155.33, `120-599s`: 177t, 49%W, -230,504.24, `600-1799s`: 146t, 58%W, +651,106.35, `>=1800s`: 37t, 65%W, +98,526.62

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`; 2026-10-26 `22450CE` 705.0s `COUNCIL FWD_TRAIL` `+73,194.36`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,999.35`; 2026-11-09 `24900CE` 194.0s `COUNCIL SL` `-30,641.15`; 2026-10-26 `22650CE` 405.0s `COUNCIL FWD_TRAIL` `-29,558.06`; 2026-12-01 `25950PE` 174.0s `COUNCIL SL` `-29,284.85`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +87,760.36 | -12,392.19 | -100,152.55 | 16 | -1 | 1/0 | -99,000.71 | +4,301.23 | -104,453.78 | 0/0 | -122,200.40 |
| `failed_followthrough` | early | 22 | +406,078.88 | +304,443.11 | -101,635.77 | 10 | -1 | 1/0 | -99,280.52 | -14,437.98 | -87,197.79 | 0/0 | -123,683.62 |
| `failed_followthrough` | later | 22 | -318,318.52 | -316,835.30 | +1,483.22 | 6 | 0 | 0/0 | +279.81 | +18,739.21 | -17,255.99 | 0/0 | -12,205.44 |
| `failed_followthrough` | strict | 31 | -71,139.37 | -154,887.77 | -83,748.40 | 12 | 0 | 0/0 | -83,037.14 | +2,562.57 | -86,310.97 | 0/0 | -97,437.06 |
| `failed_thrust` | all | 44 | +87,760.36 | +181,489.68 | +93,729.32 | -16 | -3 | 0/0 | +104,558.35 | +76,551.36 | +17,177.96 | 16/10 | +65,835.66 |
| `failed_thrust` | early | 22 | +406,078.88 | +453,668.86 | +47,589.98 | -10 | -1 | 0/0 | +55,098.45 | +36,764.06 | +10,825.92 | 10/6 | +19,696.32 |
| `failed_thrust` | later | 22 | -318,318.52 | -272,179.18 | +46,139.34 | -6 | -2 | 0/0 | +49,459.90 | +39,787.30 | +6,352.04 | 6/4 | +25,389.96 |
| `failed_thrust` | strict | 31 | -71,139.37 | -24,337.38 | +46,801.99 | -11 | -2 | 0/0 | +55,116.95 | +36,219.70 | +10,582.29 | 11/8 | +26,981.13 |
| `premium_refusal` | all | 44 | +87,760.36 | +52,515.36 | -35,245.00 | 0 | 1 | 0/0 | -33,455.07 | -32,945.16 | -2,299.84 | 0/2 | -35,245.00 |
| `premium_refusal` | early | 22 | +406,078.88 | +370,833.88 | -35,245.00 | 0 | 1 | 0/0 | -33,455.07 | -32,945.16 | -2,299.84 | 0/2 | -35,245.00 |
| `premium_refusal` | later | 22 | -318,318.52 | -318,318.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -71,139.37 | -71,139.37 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +87,760.36 | +87,760.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +406,078.88 | +406,078.88 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -318,318.52 | -318,318.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -71,139.37 | -71,139.37 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +87,760.36 | +223,412.55 | +135,652.19 | -37 | -1 | 1/0 | +163,148.98 | +117,275.22 | +18,376.97 | 37/25 | +115,831.33 |
| `trend_conflict` | early | 22 | +406,078.88 | +497,772.58 | +91,693.70 | -18 | 0 | 1/0 | +104,957.67 | +70,147.80 | +21,545.90 | 18/13 | +71,872.84 |
| `trend_conflict` | later | 22 | -318,318.52 | -274,360.03 | +43,958.49 | -19 | -1 | 0/0 | +58,191.31 | +47,127.42 | -3,168.93 | 19/12 | +25,459.85 |
| `trend_conflict` | strict | 31 | -71,139.37 | +11,928.78 | +83,068.15 | -27 | -1 | 1/0 | +103,099.61 | +72,843.17 | +10,224.98 | 27/17 | +63,247.29 |
| `unconfirmed_recovery` | all | 44 | +87,760.36 | +35,122.62 | -52,637.74 | -39 | 3 | 2/0 | -14,549.30 | -72,021.19 | +19,383.45 | 39/42 | -77,231.39 |
| `unconfirmed_recovery` | early | 22 | +406,078.88 | +354,298.33 | -51,780.55 | -21 | 1 | 1/0 | -28,656.70 | -80,547.73 | +28,767.18 | 21/25 | -74,847.88 |
| `unconfirmed_recovery` | later | 22 | -318,318.52 | -319,175.71 | -857.19 | -18 | 2 | 1/0 | +14,107.40 | +8,526.54 | -9,383.73 | 18/17 | -25,450.84 |
| `unconfirmed_recovery` | strict | 31 | -71,139.37 | -63,636.19 | +7,503.18 | -27 | 1 | 2/0 | +30,239.74 | +5,635.04 | +1,868.14 | 27/24 | -17,090.47 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `146` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`74`** (of which `≥+5%`: **`31`**, `≥+10%`: **`7`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 19 | -63,355.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 7 | -24,563.98 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+17,191.11`, closed peak `+17,191.11`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-22,062.04**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
