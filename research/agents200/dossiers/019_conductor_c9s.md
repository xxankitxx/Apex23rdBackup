# Agent 019 Evidence Dossier — `conductor_c9s`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Stale-impulse leader
- **Code pointer**: `apex/engine/conductor.py REGIME_SHADOW and shadow_kw`
- **Exact mechanic (Doc 209/choices)**: The regime account substitutes c20_9s for the usual leader. Policy tag c9s.
- **Prior candidate hypothesis (treat as unverified)**: When a stale pullback is declined, test the next fresh new extreme as a distinct signal with a new impulse anchor. | Risk: An extreme can be the final thrust of a trend. | Check: Reject if this recovery loses net or the underlying stale-arm classification is unchanged.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `35 of 67`, losing days `6 of 9`, avg `-0.57`, ex-best2 `-2.30`, cause: Breakout (-44 %) and Leader c20_9s (-24 %), prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +344,174.11 | +448,399.25 | +104,225.14 | +7,648.31 | -2,687.03 | 20/24/1 | +12,638.19 | -209,108.70 | 342 (186/156/0, 45.6%) | 25 | 136/279 | 2026-11-17 (+227,834.46) / 2026-12-22 (-67,512.52) |
| Early 22d (≤20 Nov) | 22 | +518,600.57 | +575,383.25 | +56,782.68 | +23,572.75 | +17,934.92 | 13/9/0 | +187,064.65 | -63,625.09 | 180 (110/70/0, 38.9%) | 14 | 65/152 | 2026-11-17 (+227,834.46) / 2026-11-09 (-42,736.06) |
| Later 23d (≥23 Nov) | 23 | -174,426.46 | -126,984.00 | +47,442.46 | -7,583.76 | -4,319.36 | 7/15/1 | -241,284.05 | -209,108.70 | 162 (76/86/0, 53.1%) | 11 | 71/127 | 2026-11-26 (+35,556.89) / 2026-12-22 (-67,512.52) |
| 21–24 Dec | 4 | -105,148.42 | -99,674.25 | +5,474.17 | -26,287.10 | -18,108.26 | 0/4/0 | -87,811.72 | -105,148.42 | 23 (7/16/0, 69.6%) | 1 | 15/9 | 2026-12-24 (-1,419.39) / 2026-12-22 (-67,512.52) |
| Strict whole | 32 | +91,822.52 | +160,364.75 | +68,542.23 | +2,869.45 | -4,184.44 | 11/20/1 | -196,935.39 | -175,562.17 | 230 (117/113/0, 49.1%) | 17 | 99/185 | 2026-11-17 (+227,834.46) / 2026-12-22 (-67,512.52) |
- Defective 19 Oct (excluded above): `+123,675.69`, closes `15`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 72, 'touch/sweep': 61, 'sweep/sweep': 136, 'touch/touch': 73}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+448,399.25` → after-fee `+344,174.11` (fees `+104,225.14`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+7,648.31` vs `conductor` `+2,779.95`, vs `futures_only` `+4,557.13`, vs `random_entry` `+11,515.38`
- Daily Pearson corr: vs `conductor` `0.414`, vs `futures_only` `0.260`, vs `random_entry` `-0.226`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_cxe` (95.4%, 332/342 vs 338), `conductor_cy` (86.6%, 316/342 vs 339), `conductor_rg` (84.4%, 314/342 vs 344), `conductor_four` (84.4%, 314/342 vs 344), `conductor_fl` (82.6%, 313/342 vs 350), `conductor_ts` (68.2%, 311/342 vs 425)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 71 | 14.1% | -353,044.65 | -4,972.46 | +19,701.90 |
| `COUNCIL STALL_LOCK` | 56 | 100.0% | +352,218.92 | +6,289.62 | +15,876.08 |
| `COUNCIL BE_LOCK` | 49 | 98.0% | +149,356.82 | +3,048.10 | +16,965.18 |
| `COUNCIL SL` | 41 | 0.0% | -834,590.42 | -20,355.86 | +13,087.92 |
| `TIME (max hold 30 min)` | 17 | 58.8% | +21,545.69 | +1,267.39 | +4,863.81 |
| `COUNCIL TIME` | 9 | 88.9% | +302,279.37 | +33,586.60 | +4,208.63 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 6 | 0.0% | -66,086.59 | -11,014.43 | +1,717.09 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -46,957.83 | -9,391.57 | +1,204.33 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +89,644.40 | +17,928.88 | +1,566.85 |
| `COUNCIL GIVEBACK` | 5 | 100.0% | +211,319.64 | +42,263.93 | +1,812.11 |
| `STOP (premium -10.2 %)` | 4 | 0.0% | -39,053.65 | -9,763.41 | +979.90 |
| `TARGET (premium +20.2 %)` | 4 | 100.0% | +76,300.70 | +19,075.18 | +1,273.55 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 39 | 109 | 63/46 | +258,159.85 | +49,770.19 | 8 | +198,518.38 |
| `COMPRESSION` | 29 | 57 | 28/29 | -5,335.15 | -70,529.57 | 5 | -111,295.80 |
| `RANGE` | 33 | 56 | 30/26 | -24,359.55 | -78,086.30 | 3 | -52,001.39 |
| `UNCERTAIN` | 23 | 50 | 24/26 | -21,665.27 | -48,788.02 | 4 | +14,090.83 |
| `WARMING` | 27 | 45 | 29/16 | +230,028.97 | +116,486.04 | 4 | +73,005.95 |
| `BREAKOUT` | 9 | 10 | 4/6 | -104,969.71 | -111,016.20 | 0 | -43,193.36 |
| `EXHAUSTION` | 8 | 9 | 4/5 | -2,587.08 | -21,789.56 | 1 | -2,204.14 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 163t, 57%W, +296,560.88, `PE`: 179t, 52%W, +47,613.23
- **Month**: `2026-10`: 78t, 60%W, +190,235.82 (fees +26,165.43), `2026-11`: 140t, 59%W, +344,369.58 (fees +41,376.17), `2026-12`: 124t, 46%W, -190,431.29 (fees +36,683.54)
- **Entry IST**: `09:15-09:44`: 56t, 64%W, +274,916.44, `09:45-10:29`: 79t, 46%W, +2,276.14, `10:30-11:59`: 68t, 51%W, -74,407.53, `12:00-13:59`: 101t, 58%W, +308,948.30, `14:00-14:59`: 38t, 53%W, -167,559.24
- **Hold sec**: `<30s`: 4t, 75%W, -204.94, `30-119s`: 38t, 21%W, -399,547.54, `120-599s`: 142t, 50%W, -233,128.98, `600-1799s`: 117t, 65%W, +844,835.87, `>=1800s`: 41t, 68%W, +132,219.70

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25450PE` 308.0s `COUNCIL PREM_TRAIL` `+93,168.75`; 2026-12-08 `26150PE` 754.0s `COUNCIL PREM_TRAIL` `+87,784.29`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+86,551.76`; 2026-12-08 `25950CE` 844.0s `COUNCIL PREM_TRAIL` `+85,031.80`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+79,298.35`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-72,251.08`; 2026-12-08 `26050PE` 42.0s `COUNCIL SL` `-39,679.89`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-38,865.24`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-38,627.77`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-32,414.03`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +329,272.06 | +249,910.71 | -79,361.35 | 18 | -2 | 0/0 | -78,599.92 | -5,637.64 | -73,723.71 | 0/0 | -103,527.38 |
| `failed_followthrough` | early | 22 | +518,545.42 | +411,852.76 | -106,692.66 | 12 | -1 | 0/0 | -105,125.45 | -13,273.46 | -93,419.20 | 0/0 | -130,858.69 |
| `failed_followthrough` | later | 22 | -189,273.36 | -161,942.05 | +27,331.31 | 6 | -1 | 0/0 | +26,525.53 | +7,635.82 | +19,695.49 | 0/0 | +5,955.20 |
| `failed_followthrough` | strict | 31 | +76,920.47 | -10,082.91 | -87,003.38 | 14 | -1 | 0/0 | -85,657.36 | -14,814.27 | -72,189.11 | 0/0 | -108,379.49 |
| `failed_thrust` | all | 44 | +329,272.06 | +342,002.37 | +12,730.31 | -8 | -2 | 0/0 | +19,064.92 | +6,934.37 | +5,795.94 | 8/7 | -4,354.47 |
| `failed_thrust` | early | 22 | +518,545.42 | +525,088.11 | +6,542.69 | -6 | -1 | 0/0 | +10,921.11 | +5,744.65 | +798.04 | 6/4 | -6,034.54 |
| `failed_thrust` | later | 22 | -189,273.36 | -183,085.74 | +6,187.62 | -2 | -1 | 0/0 | +8,143.81 | +1,189.72 | +4,997.90 | 2/3 | -10,897.16 |
| `failed_thrust` | strict | 31 | +76,920.47 | +78,391.94 | +1,471.47 | -6 | -1 | 0/0 | +6,061.82 | -2,703.84 | +4,175.31 | 6/5 | -11,105.76 |
| `premium_refusal` | all | 44 | +329,272.06 | +291,009.56 | -38,262.50 | 0 | 0 | 0/0 | -36,453.00 | -34,831.95 | -3,430.55 | 0/2 | -38,262.50 |
| `premium_refusal` | early | 22 | +518,545.42 | +480,282.92 | -38,262.50 | 0 | 0 | 0/0 | -36,453.00 | -34,831.95 | -3,430.55 | 0/2 | -38,262.50 |
| `premium_refusal` | later | 22 | -189,273.36 | -189,273.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +76,920.47 | +76,920.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +329,272.06 | +329,272.06 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +518,545.42 | +518,545.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -189,273.36 | -189,273.36 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +76,920.47 | +76,920.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +329,272.06 | +385,525.65 | +56,253.59 | -25 | -1 | 0/0 | +77,638.65 | +51,033.22 | +5,220.37 | 25/24 | +37,754.95 |
| `trend_conflict` | early | 22 | +518,545.42 | +587,632.67 | +69,087.25 | -12 | -1 | 0/0 | +77,196.71 | +56,663.54 | +12,423.71 | 12/9 | +51,813.72 |
| `trend_conflict` | later | 22 | -189,273.36 | -202,107.02 | -12,833.66 | -13 | 0 | 0/0 | +441.94 | -5,630.32 | -7,203.34 | 13/15 | -31,332.30 |
| `trend_conflict` | strict | 31 | +76,920.47 | +118,168.45 | +41,247.98 | -19 | -1 | 0/0 | +56,739.06 | +38,613.13 | +2,634.85 | 19/17 | +22,749.34 |
| `unconfirmed_recovery` | all | 44 | +329,272.06 | +191,460.07 | -137,811.99 | -27 | 2 | 0/0 | -103,656.80 | -159,175.91 | +21,363.92 | 27/39 | -167,505.63 |
| `unconfirmed_recovery` | early | 22 | +518,545.42 | +407,500.02 | -111,045.40 | -15 | 2 | 0/0 | -90,113.25 | -130,026.24 | +18,980.84 | 15/24 | -140,739.04 |
| `unconfirmed_recovery` | later | 22 | -189,273.36 | -216,039.95 | -26,766.59 | -12 | 0 | 0/0 | -13,543.55 | -29,149.67 | +2,383.08 | 12/15 | -42,179.99 |
| `unconfirmed_recovery` | strict | 31 | +76,920.47 | +40,850.34 | -36,070.13 | -20 | 0 | 0/0 | -15,445.13 | -50,277.87 | +14,207.74 | 20/23 | -65,763.77 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `70` across `10` active days
- Trades with positive `peak_pts > 0` that ended negative: **`35`** (of which `≥+5%`: **`16`**, `≥+10%`: **`3`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`3`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -6,396.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -18,447.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 7 | +27,472.25 | +27,472.25 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 11 | -33,926.75 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 6 | -16,774.95 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 3 | +1,448.02 | +1,448.02 | net_rs |

### 2026-12-28 Trades (3 closes, day close `+1,448.02`, closed peak `+1,448.02`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+20,694.28**
