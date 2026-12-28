# Agent 021 Evidence Dossier — `conductor_cxe`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Expiry-sensitive leader
- **Code pointer**: `apex/engine/conductor.py shadow_members and shadow_kw`
- **Exact mechanic (Doc 209/choices)**: The normal route substitutes c20_9s while retaining the original leader on expiry days. Policy tag cxe.
- **Prior candidate hypothesis (treat as unverified)**: Compare the lead swap specifically in sessions with a contract rolling to the next weekly expiry. Freeze the expiry identity at trigger time. | Risk: An apparent improvement can come from relabeling one expiry. | Check: Reject if any benefit disappears on excluding roll dates or any expiry-only priority changes.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `24 of 47`, losing days `4 of 7`, avg `+1.02`, ex-best2 `-1.29`, cause: nothing but chance: best day carries it, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +425,249.64 | +529,428.25 | +104,178.61 | +9,449.99 | -1,419.39 | 21/23/1 | +79,672.69 | -224,927.07 | 338 (186/152/0, 45.0%) | 25 | 135/275 | 2026-11-17 (+212,308.72) / 2026-12-22 (-63,514.89) |
| Early 22d (≤20 Nov) | 22 | +565,805.23 | +622,823.50 | +57,018.27 | +25,718.42 | +17,934.92 | 13/9/0 | +220,228.28 | -55,925.82 | 178 (110/68/0, 38.2%) | 14 | 65/150 | 2026-11-17 (+212,308.72) / 2026-10-22 (-34,745.13) |
| Later 23d (≥23 Nov) | 23 | -140,555.59 | -93,395.25 | +47,160.34 | -6,111.11 | -3,405.11 | 8/14/1 | -207,140.06 | -224,927.07 | 160 (76/84/0, 52.5%) | 11 | 70/125 | 2026-11-26 (+35,556.89) / 2026-12-22 (-63,514.89) |
| 21–24 Dec | 4 | -101,150.79 | -95,478.50 | +5,672.29 | -25,287.70 | -18,108.26 | 0/4/0 | -83,814.09 | -101,150.79 | 24 (8/16/0, 66.7%) | 1 | 16/9 | 2026-12-24 (-1,419.39) / 2026-12-22 (-63,514.89) |
| Strict whole | 32 | +120,595.38 | +188,522.75 | +67,927.37 | +3,768.61 | -3,727.32 | 12/19/1 | -152,636.79 | -191,380.54 | 227 (117/110/0, 48.5%) | 17 | 98/181 | 2026-11-17 (+212,308.72) / 2026-12-22 (-63,514.89) |
- Defective 19 Oct (excluded above): `+188,675.32`, closes `14`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 73, 'touch/sweep': 58, 'sweep/sweep': 135, 'touch/touch': 72}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+529,428.25` → after-fee `+425,249.64` (fees `+104,178.61`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+9,449.99` vs `conductor` `+4,581.63`, vs `futures_only` `+6,358.81`, vs `random_entry` `+13,317.06`
- Daily Pearson corr: vs `conductor` `0.454`, vs `futures_only` `0.284`, vs `random_entry` `-0.198`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_c9s` (95.4%, 332/338 vs 342), `conductor_cy` (89.1%, 319/338 vs 339), `conductor_rg` (88.4%, 320/338 vs 344), `conductor_four` (88.4%, 320/338 vs 344), `conductor_fl` (86.4%, 319/338 vs 350), `conductor_ts` (70.3%, 315/338 vs 425)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 70 | 14.3% | -347,029.34 | -4,957.56 | +19,689.34 |
| `COUNCIL STALL_LOCK` | 56 | 100.0% | +352,218.92 | +6,289.62 | +15,876.08 |
| `COUNCIL BE_LOCK` | 47 | 100.0% | +156,385.90 | +3,327.36 | +16,705.85 |
| `COUNCIL SL` | 38 | 0.0% | -795,142.62 | -20,924.81 | +12,584.87 |
| `TIME (max hold 30 min)` | 17 | 58.8% | +21,545.69 | +1,267.39 | +4,863.81 |
| `COUNCIL TIME` | 9 | 88.9% | +304,709.41 | +33,856.60 | +4,206.34 |
| `COUNCIL TP` | 7 | 100.0% | +460,316.35 | +65,759.48 | +3,058.90 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 6 | 0.0% | -67,999.64 | -11,333.27 | +1,758.14 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -46,957.83 | -9,391.57 | +1,204.33 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +89,644.40 | +17,928.88 | +1,566.85 |
| `TARGET (premium +20.2 %)` | 5 | 100.0% | +96,205.31 | +19,241.06 | +1,616.44 |
| `STOP (premium -10.2 %)` | 4 | 0.0% | -39,053.65 | -9,763.41 | +979.90 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 39 | 109 | 63/46 | +235,373.12 | +42,415.03 | 8 | +165,997.97 |
| `COMPRESSION` | 29 | 57 | 28/29 | +16,554.93 | -80,029.34 | 5 | -121,439.78 |
| `RANGE` | 30 | 53 | 30/23 | +42,324.38 | -16,538.64 | 3 | -1,695.05 |
| `UNCERTAIN` | 23 | 48 | 24/24 | -9,558.76 | -51,915.80 | 4 | +26,197.34 |
| `WARMING` | 27 | 45 | 29/16 | +244,861.63 | +131,318.70 | 4 | +87,838.61 |
| `BREAKOUT` | 9 | 11 | 4/7 | -116,620.63 | -122,667.12 | 0 | -49,001.62 |
| `EXHAUSTION` | 8 | 9 | 4/5 | -2,587.08 | -21,789.56 | 1 | -2,204.14 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 161t, 58%W, +338,720.93, `PE`: 177t, 52%W, +86,528.71
- **Month**: `2026-10`: 78t, 60%W, +219,802.59 (fees +26,830.16), `2026-11`: 134t, 60%W, +396,116.51 (fees +40,410.49), `2026-12`: 126t, 46%W, -190,669.46 (fees +36,937.96)
- **Entry IST**: `09:15-09:44`: 57t, 63%W, +312,861.34, `09:45-10:29`: 79t, 46%W, -40,726.29, `10:30-11:59`: 68t, 51%W, -83,670.96, `12:00-13:59`: 100t, 60%W, +373,649.35, `14:00-14:59`: 34t, 56%W, -136,863.80
- **Hold sec**: `<30s`: 4t, 75%W, +5,041.72, `30-119s`: 36t, 22%W, -381,807.86, `120-599s`: 141t, 51%W, -124,220.79, `600-1799s`: 116t, 65%W, +794,016.87, `>=1800s`: 41t, 68%W, +132,219.70

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-44,707.90`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-36,730.29`; 2026-10-26 `22650CE` 405.0s `COUNCIL FWD_TRAIL` `-29,558.06`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +410,347.59 | +331,656.16 | -78,691.43 | 18 | -1 | 0/0 | -78,023.60 | -2,585.25 | -76,106.18 | 0/0 | -102,857.46 |
| `failed_followthrough` | early | 22 | +565,750.08 | +464,264.81 | -101,485.27 | 12 | -1 | 0/0 | -99,990.29 | -13,273.46 | -88,211.81 | 0/0 | -125,651.30 |
| `failed_followthrough` | later | 22 | -155,402.49 | -132,608.65 | +22,793.84 | 6 | 0 | 0/0 | +21,966.69 | +10,688.21 | +12,105.63 | 0/0 | +1,417.73 |
| `failed_followthrough` | strict | 31 | +105,693.33 | +18,315.92 | -87,377.41 | 14 | 0 | 0/0 | -86,134.91 | -11,761.88 | -75,615.53 | 0/0 | -108,753.52 |
| `failed_thrust` | all | 44 | +410,347.59 | +423,077.90 | +12,730.31 | -8 | -2 | 0/0 | +19,064.92 | +6,934.37 | +5,795.94 | 8/7 | -4,354.47 |
| `failed_thrust` | early | 22 | +565,750.08 | +572,292.77 | +6,542.69 | -6 | -1 | 0/0 | +10,921.11 | +5,744.65 | +798.04 | 6/4 | -6,034.54 |
| `failed_thrust` | later | 22 | -155,402.49 | -149,214.87 | +6,187.62 | -2 | -1 | 0/0 | +8,143.81 | +1,189.72 | +4,997.90 | 2/3 | -10,897.16 |
| `failed_thrust` | strict | 31 | +105,693.33 | +107,164.80 | +1,471.47 | -6 | -1 | 0/0 | +6,061.82 | -2,703.84 | +4,175.31 | 6/5 | -11,105.76 |
| `premium_refusal` | all | 44 | +410,347.59 | +372,085.09 | -38,262.50 | 0 | 0 | 0/0 | -36,453.00 | -34,831.95 | -3,430.55 | 0/2 | -38,262.50 |
| `premium_refusal` | early | 22 | +565,750.08 | +527,487.58 | -38,262.50 | 0 | 0 | 0/0 | -36,453.00 | -34,831.95 | -3,430.55 | 0/2 | -38,262.50 |
| `premium_refusal` | later | 22 | -155,402.49 | -155,402.49 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +105,693.33 | +105,693.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +410,347.59 | +410,347.59 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +565,750.08 | +565,750.08 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -155,402.49 | -155,402.49 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +105,693.33 | +105,693.33 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +410,347.59 | +466,601.18 | +56,253.59 | -25 | -1 | 0/0 | +77,638.65 | +51,033.22 | +5,220.37 | 25/24 | +37,754.95 |
| `trend_conflict` | early | 22 | +565,750.08 | +634,837.33 | +69,087.25 | -12 | -1 | 0/0 | +77,196.71 | +56,663.54 | +12,423.71 | 12/9 | +51,813.72 |
| `trend_conflict` | later | 22 | -155,402.49 | -168,236.15 | -12,833.66 | -13 | 0 | 0/0 | +441.94 | -5,630.32 | -7,203.34 | 13/15 | -31,332.30 |
| `trend_conflict` | strict | 31 | +105,693.33 | +146,941.31 | +41,247.98 | -19 | -1 | 0/0 | +56,739.06 | +38,613.13 | +2,634.85 | 19/17 | +22,749.34 |
| `unconfirmed_recovery` | all | 44 | +410,347.59 | +272,535.60 | -137,811.99 | -27 | 2 | 0/0 | -103,656.80 | -159,175.91 | +21,363.92 | 27/39 | -167,505.63 |
| `unconfirmed_recovery` | early | 22 | +565,750.08 | +454,704.68 | -111,045.40 | -15 | 2 | 0/0 | -90,113.25 | -130,026.24 | +18,980.84 | 15/24 | -140,739.04 |
| `unconfirmed_recovery` | later | 22 | -155,402.49 | -182,169.08 | -26,766.59 | -12 | 0 | 0/0 | -13,543.55 | -29,149.67 | +2,383.08 | 12/15 | -42,179.99 |
| `unconfirmed_recovery` | strict | 31 | +105,693.33 | +69,623.20 | -36,070.13 | -20 | 0 | 0/0 | -15,445.13 | -50,277.87 | +14,207.74 | 20/23 | -65,763.77 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `50` across `8` active days
- Trades with positive `peak_pts > 0` that ended negative: **`25`** (of which `≥+5%`: **`12`**, `≥+10%`: **`2`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`1`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -6,396.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -18,447.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 7 | +27,472.25 | +27,472.25 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 12 | -17,699.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 6 | -16,774.95 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 3 | +1,448.02 | +1,448.02 | net_rs |

### 2026-12-28 Trades (3 closes, day close `+1,448.02`, closed peak `+1,448.02`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+20,694.28**
