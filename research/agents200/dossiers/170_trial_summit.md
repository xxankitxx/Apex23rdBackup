# Agent 170 Evidence Dossier — `trial_summit`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Summit reference
- **Code pointer**: `apex/engine/conductor.py AdaptiveConductor._summit_admit and apex/engine/summit.py take_now`
- **Exact mechanic (Doc 209/choices)**: Summit combines entry refusals with a late sale on trades entered from 14h00. After five minutes the full-size visible bid must reach 3% above entry. Policy tag summit.
- **Prior candidate hypothesis (treat as unverified)**: Test the same 3% late-sale line using the funded purchase and round-trip fees for the entire quantity. Preserve the existing trigger schedule. | Risk: A small realizable gain may disappear before reaching the adjusted target. | Check: Reject if matched late-sale net declines or the revised policy changes earlier purchases before a slot changes.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `10 of 17`, losing days `2 of 4`, avg `-1.56`, ex-best2 `-4.49`, cause: Leader: 6 trades, 5 lost, -56 %, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +1,234,698.28 | +1,320,458.75 | +85,760.47 | +27,437.74 | +8,501.32 | 28/16/1 | +741,148.20 | -114,459.86 | 244 (149/95/0, 38.9%) | 24 | 91/206 | 2026-11-17 (+317,158.88) / 2026-12-22 (-38,990.87) |
| Early 22d (≤20 Nov) | 22 | +968,079.06 | +1,015,933.75 | +47,854.69 | +44,003.59 | +16,093.23 | 17/5/0 | +474,528.98 | -49,143.17 | 130 (89/41/0, 31.5%) | 13 | 44/114 | 2026-11-17 (+317,158.88) / 2026-11-03 (-26,709.47) |
| Later 23d (≥23 Nov) | 23 | +266,619.22 | +304,525.00 | +37,905.78 | +11,592.14 | +0.00 | 11/11/1 | +81,308.46 | -114,459.86 | 114 (60/54/0, 47.4%) | 11 | 47/92 | 2026-12-08 (+96,494.10) / 2026-12-22 (-38,990.87) |
| 21–24 Dec | 4 | -64,986.30 | -61,610.25 | +3,376.05 | -16,246.58 | -11,642.26 | 0/4/0 | -54,908.18 | -64,986.30 | 14 (5/9/0, 64.3%) | 0 | 10/5 | 2026-12-23 (-2,710.91) / 2026-12-22 (-38,990.87) |
| Strict whole | 32 | +657,208.69 | +709,621.25 | +52,412.56 | +20,537.77 | +293.88 | 17/14/1 | +243,555.71 | -85,277.58 | 157 (88/69/0, 43.9%) | 17 | 63/127 | 2026-11-17 (+317,158.88) / 2026-12-22 (-38,990.87) |
- Defective 19 Oct (excluded above): `+74,203.24`, closes `11`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 46, 'touch/sweep': 54, 'touch/touch': 53, 'sweep/sweep': 91}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+1,320,458.75` → after-fee `+1,234,698.28` (fees `+85,760.47`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+27,437.74` vs `conductor` `+22,569.38`, vs `futures_only` `+24,346.56`, vs `random_entry` `+31,304.81`
- Daily Pearson corr: vs `conductor` `0.185`, vs `futures_only` `0.231`, vs `random_entry` `-0.144`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `trial_plan_pressure` (100.0%, 244/244 vs 244), `conductor_s17` (98.8%, 244/244 vs 247), `trial_entry` (96.0%, 237/244 vs 240), `conductor_y23` (96.0%, 237/244 vs 240), `conductor_alpha` (58.3%, 201/244 vs 302), `conductor_rg` (57.6%, 215/244 vs 344)

## 2b. Full-Engine Account Table (Doc 205/208, 45 non-defect days)
- Net: `+1,234,698.28`, Trades: `244` (`149W/95L`), Fees: `+85,760.47`, ≥20%: `24`
- Total `surrenderedFromPositivePeak` across all days: `+499,504.90` (28 days gave back from positive booked peak)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 38 | 26.3% | +14,710.99 | +387.13 | +11,445.01 |
| `COUNCIL STALL_LOCK` | 27 | 100.0% | +171,456.15 | +6,350.23 | +7,891.85 |
| `COUNCIL SL` | 24 | 0.0% | -597,517.54 | -24,896.56 | +9,495.04 |
| `COUNCIL BE_LOCK` | 23 | 100.0% | +110,892.54 | +4,821.41 | +10,852.46 |
| `COUNCIL STALL` | 19 | 42.1% | -13,615.51 | -716.61 | +5,477.51 |
| `TIME (max hold 30 min)` | 15 | 60.0% | +29,272.73 | +1,951.52 | +4,299.77 |
| `SUMMIT take: +3 % from minute 5 on a trade entered from 14:00` | 10 | 100.0% | +65,772.38 | +6,577.24 | +4,323.62 |
| `COUNCIL TIME` | 8 | 100.0% | +310,734.40 | +38,841.80 | +4,379.10 |
| `COUNCIL TP` | 7 | 100.0% | +575,414.61 | +82,202.09 | +3,761.39 |
| `TARGET (premium +20.1 %)` | 4 | 100.0% | +70,964.23 | +17,741.06 | +1,247.52 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 4 | 0.0% | -44,623.49 | -11,155.87 | +1,128.74 |
| `STOP (premium -10.3 %)` | 3 | 0.0% | -28,557.87 | -9,519.29 | +750.87 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 34 | 81 | 50/31 | +559,581.11 | +343,365.99 | 9 | +341,987.53 |
| `COMPRESSION` | 26 | 41 | 22/19 | +50,523.94 | -46,060.33 | 2 | -108,168.20 |
| `RANGE` | 30 | 40 | 27/13 | +267,064.98 | +157,189.37 | 4 | +244,846.15 |
| `UNCERTAIN` | 21 | 34 | 18/16 | +11,542.68 | -24,773.21 | 3 | +31,155.54 |
| `WARMING` | 25 | 33 | 25/8 | +340,478.15 | +212,938.10 | 4 | +186,340.22 |
| `BREAKOUT` | 7 | 8 | 4/4 | +11,324.73 | -72,697.34 | 1 | -33,518.18 |
| `EXHAUSTION` | 6 | 7 | 3/4 | -5,830.28 | -22,893.91 | 1 | -5,447.34 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 122t, 62%W, +668,585.42, `PE`: 122t, 60%W, +566,112.86
- **Month**: `2026-10`: 57t, 70%W, +400,653.73 (fees +22,551.52), `2026-11`: 101t, 69%W, +777,391.33 (fees +34,968.92), `2026-12`: 86t, 45%W, +56,653.22 (fees +28,240.03)
- **Entry IST**: `09:15-09:44`: 49t, 71%W, +377,689.87, `09:45-10:29`: 53t, 49%W, +94,431.82, `10:30-11:59`: 51t, 51%W, +123,975.95, `12:00-13:59`: 75t, 65%W, +620,530.00, `14:00-14:59`: 16t, 81%W, +18,070.64
- **Hold sec**: `<30s`: 4t, 75%W, +4,286.23, `30-119s`: 25t, 20%W, -342,283.99, `120-599s`: 100t, 61%W, +430,653.25, `600-1799s`: 87t, 71%W, +1,012,708.27, `>=1800s`: 28t, 64%W, +129,334.52

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-09 `25000PE` 409.0s `COUNCIL TP` `+121,766.45`; 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+86,551.76`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+85,981.51`; 2026-11-09 `24900CE` 235.0s `COUNCIL TP` `+84,022.07`
**Losers**: 2026-11-09 `24900CE` 66.0s `COUNCIL SL` `-51,087.11`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-44,707.90`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-08 `26000CE` 34.0s `COUNCIL SL` `-40,305.56`; 2026-11-09 `25050PE` 34.0s `COUNCIL SL` `-32,934.92`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +1,234,685.31 | +1,061,273.15 | -173,412.16 | 12 | 0 | 0/0 | -171,678.23 | -69,815.42 | -103,596.74 | 0/0 | -199,154.75 |
| `failed_followthrough` | early | 22 | +968,079.06 | +811,747.97 | -156,331.09 | 7 | 2 | 0/0 | -154,274.91 | -56,370.03 | -99,961.06 | 0/0 | -163,896.74 |
| `failed_followthrough` | later | 23 | +266,606.25 | +249,525.18 | -17,081.07 | 5 | -2 | 0/0 | -17,403.32 | -13,445.39 | -3,635.68 | 0/0 | -42,823.66 |
| `failed_followthrough` | strict | 32 | +657,195.72 | +532,357.86 | -124,837.86 | 8 | -2 | 0/0 | -123,272.39 | -24,662.33 | -100,175.53 | 0/0 | -150,580.45 |
| `failed_thrust` | all | 45 | +1,234,685.31 | +1,150,686.91 | -83,998.40 | -8 | -1 | 1/0 | -71,837.44 | -95,709.05 | +11,710.65 | 8/10 | -101,965.77 |
| `failed_thrust` | early | 22 | +968,079.06 | +958,828.54 | -9,250.52 | -4 | 1 | 0/0 | -4,231.63 | -10,702.60 | +1,452.08 | 4/5 | -24,819.10 |
| `failed_thrust` | later | 23 | +266,606.25 | +191,858.37 | -74,747.88 | -4 | -2 | 1/0 | -67,605.81 | -85,006.45 | +10,258.57 | 4/5 | -92,715.25 |
| `failed_thrust` | strict | 32 | +657,195.72 | +552,882.54 | -104,313.18 | -4 | -1 | 1/0 | -95,974.64 | -113,164.97 | +8,851.79 | 4/8 | -116,211.16 |
| `premium_refusal` | all | 45 | +1,234,685.31 | +1,197,646.59 | -37,038.72 | 0 | 0 | 0/0 | -35,538.65 | -36,718.73 | -319.99 | 0/2 | -37,038.72 |
| `premium_refusal` | early | 22 | +968,079.06 | +931,040.34 | -37,038.72 | 0 | 0 | 0/0 | -35,538.65 | -36,718.73 | -319.99 | 0/2 | -37,038.72 |
| `premium_refusal` | later | 23 | +266,606.25 | +266,606.25 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +657,195.72 | +657,195.72 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +1,234,685.31 | +1,234,685.31 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +968,079.06 | +968,079.06 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +266,606.25 | +266,606.25 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +657,195.72 | +657,195.72 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +1,234,685.31 | +1,164,169.16 | -70,516.15 | -19 | -2 | 0/0 | -46,787.05 | -57,269.76 | -13,246.39 | 19/23 | -97,081.46 |
| `trend_conflict` | early | 22 | +968,079.06 | +947,808.05 | -20,271.01 | -8 | 0 | 0/0 | -10,100.90 | -6,360.47 | -13,910.54 | 8/10 | -46,115.04 |
| `trend_conflict` | later | 23 | +266,606.25 | +216,361.11 | -50,245.14 | -11 | -2 | 0/0 | -36,686.15 | -50,909.29 | +664.15 | 11/13 | -76,810.45 |
| `trend_conflict` | strict | 32 | +657,195.72 | +609,733.20 | -47,462.52 | -14 | -2 | 0/0 | -32,005.34 | -47,449.82 | -12.70 | 14/15 | -74,027.83 |
| `unconfirmed_recovery` | all | 45 | +1,234,685.31 | +920,152.12 | -314,533.19 | -18 | 8 | 2/0 | -279,550.74 | -313,418.28 | -1,114.91 | 18/39 | -331,547.28 |
| `unconfirmed_recovery` | early | 22 | +968,079.06 | +819,737.09 | -148,341.97 | -9 | 4 | 0/0 | -131,694.40 | -125,894.96 | -22,447.01 | 9/18 | -161,577.15 |
| `unconfirmed_recovery` | later | 23 | +266,606.25 | +100,415.03 | -166,191.22 | -9 | 4 | 2/0 | -147,856.34 | -187,523.32 | +21,332.10 | 9/21 | -183,205.31 |
| `unconfirmed_recovery` | strict | 32 | +657,195.72 | +464,113.48 | -193,082.24 | -13 | 6 | 2/0 | -170,888.09 | -216,686.05 | +23,603.81 | 13/25 | -210,096.33 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `19` across `5` active days
- Trades with positive `peak_pts > 0` that ended negative: **`11`** (of which `≥+5%`: **`5`**, `≥+10%`: **`2`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`2`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-21 | 3 | -14,446.25 | +11,456.25 | pnl_rs(gross) |
| 2026-12-22 | 6 | -34,411.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | +5,083.38 | +8,273.40 | net_rs |
| 2026-12-24 | 4 | +18,631.08 | +34,148.74 | net_rs |
| 2026-12-28 | 2 | -19,246.26 | +221.98 | net_rs |

### 2026-12-28 Trades (2 closes, day close `-19,246.26`, closed peak `+221.98`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
