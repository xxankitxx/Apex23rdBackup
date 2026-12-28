# Agent 053 Evidence Dossier — `conductor_wp60`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Alternating losses
- **Code pointer**: `apex/engine/conductor.py AdaptiveConductor.admit and WHIPSAW_S`
- **Exact mechanic (Doc 209/choices)**: The opposite-side two-loss rule uses gross pnl_rs and a 900-second pause despite the name. Policy tag whipsaw.
- **Prior candidate hypothesis (treat as unverified)**: In a copy replace elapsed-time release with a fresh break beyond the two losing trades’ price range, using account net for the loss flags. | Risk: Price can remain inside the range while a profitable reversal develops. | Check: Reject if the new release has lower net or loses more recovery trades than the original.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `127 of 220`, losing days `18 of 28`, avg `+0.27`, ex-best2 `-0.49`, cause: Same pool as conductor_m; the 15-minute pause changed 11 days, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +254,023.13 | +370,867.25 | +116,844.12 | +5,644.96 | -2,068.34 | 19/25/1 | -66,516.48 | -346,365.77 | 396 (205/191/0, 48.2%) | 29 | 157/313 | 2026-11-17 (+212,308.72) / 2026-12-22 (-69,357.38) |
| Early 22d (≤20 Nov) | 22 | +555,680.50 | +620,470.50 | +64,790.00 | +25,258.20 | +9,035.67 | 13/9/0 | +235,140.89 | -27,403.07 | 199 (120/79/0, 39.7%) | 16 | 67/171 | 2026-11-17 (+212,308.72) / 2026-11-03 (-22,672.36) |
| Later 23d (≥23 Nov) | 23 | -301,657.37 | -249,603.25 | +52,054.12 | -13,115.54 | -10,181.34 | 6/16/1 | -370,962.11 | -346,365.77 | 197 (85/112/0, 56.9%) | 13 | 90/142 | 2026-11-26 (+35,556.89) / 2026-12-22 (-69,357.38) |
| 21–24 Dec | 4 | -100,749.25 | -93,210.00 | +7,539.25 | -25,187.31 | -24,450.72 | 1/3/0 | -97,959.63 | -118,258.83 | 36 (14/22/0, 61.1%) | 2 | 23/14 | 2026-12-24 (+17,509.58) / 2026-12-22 (-69,357.38) |
| Strict whole | 32 | -35,490.27 | +39,588.25 | +75,078.52 | -1,109.07 | -8,331.57 | 9/22/1 | -295,341.34 | -330,243.26 | 271 (130/141/0, 52.0%) | 20 | 120/200 | 2026-11-17 (+212,308.72) / 2026-12-22 (-69,357.38) |
- Defective 19 Oct (excluded above): `+195,042.50`, closes `15`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 87, 'touch/sweep': 78, 'sweep/sweep': 157, 'touch/touch': 74}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+370,867.25` → after-fee `+254,023.13` (fees `+116,844.12`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+5,644.96` vs `conductor` `+776.60`, vs `futures_only` `+2,553.78`, vs `random_entry` `+9,512.03`
- Daily Pearson corr: vs `conductor` `0.402`, vs `futures_only` `0.091`, vs `random_entry` `-0.137`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (92.3%, 394/396 vs 425), `conductor_rt` (92.3%, 394/396 vs 425), `conductor_m` (92.3%, 394/396 vs 425), `conductor_f2` (92.3%, 394/396 vs 425), `conductor_alt` (92.3%, 394/396 vs 425), `conductor_f8` (88.5%, 392/396 vs 439)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 71 | 16.9% | -331,845.76 | -4,673.88 | +19,394.01 |
| `COUNCIL SL` | 55 | 0.0% | -976,984.94 | -17,763.36 | +15,761.69 |
| `COUNCIL BE_LOCK` | 51 | 98.0% | +175,425.65 | +3,439.72 | +17,257.10 |
| `COUNCIL STALL_LOCK` | 48 | 100.0% | +300,045.04 | +6,250.94 | +13,927.71 |
| `COUNCIL STALL` | 27 | 48.1% | -5,882.55 | -217.87 | +7,166.30 |
| `TIME (max hold 30 min)` | 21 | 57.1% | +30,565.20 | +1,455.49 | +5,743.80 |
| `COUNCIL TIME` | 11 | 100.0% | +332,522.60 | +30,229.33 | +4,713.65 |
| `COUNCIL TP` | 9 | 100.0% | +504,601.37 | +56,066.82 | +3,393.13 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -51,244.68 | -10,248.94 | +1,288.93 |
| `STOP (premium -10.2 %)` | 5 | 0.0% | -50,620.88 | -10,124.18 | +1,227.38 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -53,647.36 | -10,729.47 | +1,371.11 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +87,757.61 | +17,551.52 | +1,539.39 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 41 | 132 | 70/62 | +187,079.56 | -5,878.53 | 10 | +116,543.92 |
| `COMPRESSION` | 31 | 65 | 34/31 | +61,069.16 | -35,515.11 | 4 | -121,751.46 |
| `RANGE` | 31 | 63 | 33/30 | +34,232.32 | -25,905.59 | 7 | +9,500.19 |
| `UNCERTAIN` | 22 | 60 | 26/34 | -136,722.97 | -171,410.79 | 3 | -80,427.54 |
| `WARMING` | 28 | 46 | 28/18 | +220,233.25 | +106,690.32 | 3 | +70,216.83 |
| `BREAKOUT` | 9 | 13 | 5/8 | -110,230.76 | -142,966.19 | 1 | -34,211.12 |
| `EXHAUSTION` | 9 | 10 | 4/6 | -16,661.23 | -33,724.86 | 1 | -10,384.89 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 193t, 55%W, +304,888.10, `PE`: 203t, 48%W, -50,864.97
- **Month**: `2026-10`: 82t, 59%W, +188,944.75 (fees +28,854.00), `2026-11`: 162t, 57%W, +360,899.01 (fees +48,448.24), `2026-12`: 152t, 42%W, -295,820.63 (fees +39,541.88)
- **Entry IST**: `09:15-09:44`: 64t, 58%W, +249,515.00, `09:45-10:29`: 76t, 45%W, -31,898.44, `10:30-11:59`: 84t, 45%W, -174,930.65, `12:00-13:59`: 123t, 59%W, +445,360.18, `14:00-14:59`: 49t, 47%W, -234,022.96
- **Hold sec**: `<30s`: 6t, 50%W, -31,648.57, `30-119s`: 48t, 23%W, -418,069.94, `120-599s`: 161t, 50%W, -160,720.54, `600-1799s`: 147t, 61%W, +770,945.53, `>=1800s`: 34t, 62%W, +93,516.65

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-10-26 `22450CE` 705.0s `COUNCIL FWD_TRAIL` `+73,194.36`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-40,284.69`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-40,030.53`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-37,340.16`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +238,999.33 | +110,391.35 | -128,607.98 | 15 | -1 | 1/0 | -126,186.30 | -12,310.06 | -116,297.92 | 0/0 | -143,246.80 |
| `failed_followthrough` | early | 22 | +555,680.50 | +443,042.61 | -112,637.89 | 9 | -1 | 1/0 | -110,130.79 | -24,879.64 | -87,758.25 | 0/0 | -127,276.71 |
| `failed_followthrough` | later | 22 | -316,681.17 | -332,651.26 | -15,970.09 | 6 | 0 | 0/0 | -16,055.51 | +12,569.58 | -28,539.67 | 0/0 | -28,432.61 |
| `failed_followthrough` | strict | 31 | -50,514.07 | -147,022.32 | -96,508.25 | 11 | 0 | 0/0 | -95,006.37 | -4,307.71 | -92,200.54 | 0/0 | -109,970.35 |
| `failed_thrust` | all | 44 | +238,999.33 | +329,974.72 | +90,975.39 | -16 | -3 | 0/0 | +101,664.36 | +76,803.16 | +14,172.23 | 16/9 | +61,896.69 |
| `failed_thrust` | early | 22 | +555,680.50 | +601,629.90 | +45,949.40 | -10 | -1 | 0/0 | +53,083.68 | +37,588.42 | +8,360.98 | 10/5 | +16,870.70 |
| `failed_thrust` | later | 22 | -316,681.17 | -271,655.18 | +45,025.99 | -6 | -2 | 0/0 | +48,580.68 | +39,214.74 | +5,811.25 | 6/4 | +24,276.61 |
| `failed_thrust` | strict | 31 | -50,514.07 | -7,651.05 | +42,863.02 | -11 | -2 | 0/0 | +50,908.49 | +36,471.50 | +6,391.52 | 11/7 | +23,042.16 |
| `premium_refusal` | all | 44 | +238,999.33 | +201,383.66 | -37,615.67 | 0 | 1 | 0/0 | -35,589.49 | -34,845.64 | -2,770.03 | 0/3 | -37,615.67 |
| `premium_refusal` | early | 22 | +555,680.50 | +518,064.83 | -37,615.67 | 0 | 1 | 0/0 | -35,589.49 | -34,845.64 | -2,770.03 | 0/3 | -37,615.67 |
| `premium_refusal` | later | 22 | -316,681.17 | -316,681.17 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -50,514.07 | -52,414.55 | -1,900.48 | 0 | 0 | 0/0 | -1,528.76 | -1,900.48 | +0.00 | 0/1 | -1,900.48 |
| `spread_toll` | all | 44 | +238,999.33 | +238,999.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +555,680.50 | +555,680.50 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -316,681.17 | -316,681.17 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -50,514.07 | -50,514.07 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +238,999.33 | +366,233.74 | +127,234.41 | -36 | -2 | 1/0 | +154,721.23 | +108,359.37 | +18,875.04 | 36/25 | +107,413.55 |
| `trend_conflict` | early | 22 | +555,680.50 | +636,268.29 | +80,587.79 | -17 | -1 | 1/0 | +94,079.70 | +58,992.78 | +21,595.01 | 17/14 | +60,766.93 |
| `trend_conflict` | later | 22 | -316,681.17 | -270,034.55 | +46,646.62 | -19 | -1 | 0/0 | +60,641.53 | +49,366.59 | -2,719.97 | 19/11 | +28,147.98 |
| `trend_conflict` | strict | 31 | -50,514.07 | +24,863.36 | +75,377.43 | -27 | -2 | 1/0 | +96,267.40 | +64,654.38 | +10,723.05 | 27/18 | +55,556.57 |
| `unconfirmed_recovery` | all | 44 | +238,999.33 | +172,170.61 | -66,828.72 | -36 | 2 | 2/0 | -29,593.22 | -107,227.52 | +40,398.80 | 36/41 | -96,082.36 |
| `unconfirmed_recovery` | early | 22 | +555,680.50 | +490,413.33 | -65,267.17 | -19 | 1 | 1/0 | -43,024.91 | -111,336.78 | +46,069.61 | 19/25 | -94,520.81 |
| `unconfirmed_recovery` | later | 22 | -316,681.17 | -318,242.72 | -1,561.55 | -17 | 1 | 1/0 | +13,431.69 | +4,109.26 | -5,670.81 | 17/16 | -24,471.49 |
| `unconfirmed_recovery` | strict | 31 | -50,514.07 | -58,328.80 | -7,814.73 | -25 | -1 | 2/0 | +15,349.19 | -17,921.50 | +10,106.77 | 25/24 | -30,882.06 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `138` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`70`** (of which `≥+5%`: **`31`**, `≥+10%`: **`7`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -8,794.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 18 | -58,912.75 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 7 | -24,563.98 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+17,191.11`, closed peak `+17,191.11`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-22,062.04**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
