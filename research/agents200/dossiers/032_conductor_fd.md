# Agent 032 Evidence Dossier — `conductor_fd`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Pool with fades
- **Code pointer**: `apex/engine/conductor.py EXTRA_POOL and shadow_members`
- **Exact mechanic (Doc 209/choices)**: The pool can append 20-minute, 60-minute and opening-range fades. Policy tag fade.
- **Prior candidate hypothesis (treat as unverified)**: When multiple fades compete, compare the net payout to the nearest actual reclaim level and rank only fresh quotes. | Risk: The farther target may offer the better reversal. | Check: Reject if selected fades earn less than the original priority after including takeover costs.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `158 of 265`, losing days `18 of 28`, avg `+0.09`, ex-best2 `-0.54`, cause: Added fades rarely get the account, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 44 | +108,403.88 | +243,893.00 | +135,489.12 | +2,463.72 | -7,951.97 | 17/26/1 | -212,135.73 | -328,089.39 | 467 (234/233/0, 49.9%) | 32 | 196/357 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
| Early 22d (≤20 Nov) | 22 | +432,108.18 | +505,410.75 | +73,302.57 | +19,641.28 | +7,796.28 | 12/10/0 | +111,568.57 | -70,675.97 | 234 (133/101/0, 43.2%) | 16 | 86/191 | 2026-11-17 (+212,308.72) / 2026-10-22 (-32,746.67) |
| Later 23d (≥23 Nov) | 22 | -323,704.30 | -261,517.75 | +62,186.55 | -14,713.83 | -11,348.49 | 5/16/1 | -391,327.11 | -328,089.39 | 233 (101/132/0, 56.7%) | 16 | 110/166 | 2026-12-01 (+43,868.99) / 2026-12-22 (-74,962.64) |
| 21–24 Dec | 3 | -128,652.13 | -122,349.50 | +6,302.63 | -42,884.04 | -28,602.25 | 0/3/0 | -74,962.64 | -128,652.13 | 33 (10/23/0, 69.7%) | 2 | 25/9 | 2026-12-23 (-25,087.24) / 2026-12-22 (-74,962.64) |
| Strict whole | 32 | -74,965.63 | +16,100.50 | +91,066.13 | -2,342.68 | -9,347.01 | 11/20/1 | -334,005.23 | -293,536.19 | 328 (157/171/0, 52.1%) | 23 | 150/237 | 2026-11-17 (+212,308.72) / 2026-12-22 (-74,962.64) |
- Defective 19 Oct (excluded above): `+195,042.50`, closes `15`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 95, 'touch/sweep': 90, 'sweep/sweep': 196, 'touch/touch': 86}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+243,893.00` → after-fee `+108,403.88` (fees `+135,489.12`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+2,463.72` vs `conductor` `-2,404.63`, vs `futures_only` `-627.45`, vs `random_entry` `+6,330.79`
- Daily Pearson corr: vs `conductor` `0.287`, vs `futures_only` `0.197`, vs `random_entry` `-0.189`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (87.0%, 415/467 vs 425), `conductor_rt` (87.0%, 415/467 vs 425), `conductor_m` (87.0%, 415/467 vs 425), `conductor_f2` (87.0%, 415/467 vs 425), `conductor_alt` (87.0%, 415/467 vs 425), `conductor_f8` (83.8%, 413/467 vs 439)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 108 | 14.8% | -560,960.32 | -5,194.08 | +27,999.32 |
| `COUNCIL BE_LOCK` | 59 | 98.3% | +208,308.19 | +3,530.65 | +20,283.81 |
| `COUNCIL SL` | 55 | 0.0% | -1,005,229.32 | -18,276.90 | +16,390.82 |
| `COUNCIL STALL_LOCK` | 53 | 100.0% | +302,768.85 | +5,712.62 | +14,908.90 |
| `COUNCIL STALL` | 27 | 44.4% | -13,443.93 | -497.92 | +7,038.18 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +31,819.66 | +1,383.46 | +6,176.09 |
| `COUNCIL TIME` | 13 | 92.3% | +335,410.32 | +25,800.79 | +5,238.43 |
| `COUNCIL TP` | 10 | 100.0% | +596,378.05 | +59,637.80 | +3,987.95 |
| `TAKEOVER by ts_c20_9y` | 8 | 75.0% | +32,853.58 | +4,106.70 | +2,207.42 |
| `TAKEOVER by apex_edge` | 5 | 100.0% | +72,432.55 | +14,486.51 | +1,508.20 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -50,297.79 | -10,059.56 | +1,268.29 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -54,298.88 | -10,859.78 | +1,369.38 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 40 | 152 | 81/71 | +215,921.57 | +22,963.48 | 11 | +150,711.65 |
| `COMPRESSION` | 34 | 83 | 40/43 | -22,820.38 | -119,404.65 | 4 | -170,167.64 |
| `UNCERTAIN` | 26 | 70 | 31/39 | -117,818.50 | -152,506.32 | 4 | -54,387.97 |
| `RANGE` | 32 | 66 | 34/32 | -1,371.54 | -61,509.45 | 7 | -10,177.91 |
| `WARMING` | 29 | 51 | 29/22 | +181,642.48 | +71,327.49 | 3 | +50,544.73 |
| `BREAKOUT` | 16 | 22 | 9/13 | -108,611.31 | -146,023.02 | 2 | -20,735.06 |
| `EXHAUSTION` | 12 | 14 | 5/9 | -30,785.08 | -47,848.71 | 1 | -13,000.07 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 222t, 55%W, +344,678.73, `PE`: 245t, 46%W, -236,274.85
- **Month**: `2026-10`: 96t, 53%W, +107,561.68 (fees +31,817.82), `2026-11`: 191t, 54%W, +285,062.60 (fees +54,819.15), `2026-12`: 180t, 44%W, -284,220.40 (fees +48,852.15)
- **Entry IST**: `09:15-09:44`: 74t, 55%W, +227,512.25, `09:45-10:29`: 106t, 43%W, -72,623.48, `10:30-11:59`: 97t, 47%W, -123,022.75, `12:00-13:59`: 139t, 55%W, +307,134.71, `14:00-14:59`: 51t, 49%W, -230,596.85
- **Hold sec**: `<30s`: 7t, 43%W, -36,459.42, `30-119s`: 53t, 23%W, -487,758.37, `120-599s`: 204t, 50%W, -149,159.35, `600-1799s`: 164t, 57%W, +680,102.64, `>=1800s`: 39t, 62%W, +101,678.38

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,999.35`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-40,284.69`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-40,030.53`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 43 | +116,157.24 | +37,388.79 | -78,768.45 | 16 | -2 | 1/0 | -78,797.65 | +19,229.00 | -97,997.45 | 0/0 | -100,816.30 |
| `failed_followthrough` | early | 22 | +432,108.18 | +342,656.51 | -89,451.67 | 10 | -2 | 1/0 | -87,283.33 | +6,143.67 | -95,595.34 | 0/0 | -111,499.52 |
| `failed_followthrough` | later | 21 | -315,950.94 | -305,267.72 | +10,683.22 | 6 | 0 | 0/0 | +8,485.68 | +13,085.33 | -2,402.11 | 0/0 | -4,494.29 |
| `failed_followthrough` | strict | 31 | -67,212.27 | -144,379.75 | -77,167.48 | 12 | 0 | 0/0 | -77,275.48 | +3,247.00 | -80,414.48 | 0/0 | -92,344.99 |
| `failed_thrust` | all | 43 | +116,157.24 | +231,591.47 | +115,434.23 | -20 | -2 | 0/0 | +129,346.51 | +109,163.54 | +6,270.69 | 20/12 | +77,656.54 |
| `failed_thrust` | early | 22 | +432,108.18 | +501,456.64 | +69,348.46 | -13 | -1 | 0/0 | +79,365.03 | +68,942.45 | +406.01 | 13/8 | +31,570.77 |
| `failed_thrust` | later | 21 | -315,950.94 | -269,865.17 | +46,085.77 | -7 | -1 | 0/0 | +49,981.48 | +40,221.09 | +5,864.68 | 7/4 | +31,414.97 |
| `failed_thrust` | strict | 31 | -67,212.27 | +18,583.21 | +85,795.48 | -15 | -1 | 0/0 | +97,251.75 | +80,315.07 | +5,480.41 | 15/10 | +48,017.79 |
| `premium_refusal` | all | 43 | +116,157.24 | +85,392.69 | -30,764.55 | 0 | 0 | 0/0 | -28,819.73 | -32,945.16 | +2,180.61 | 0/2 | -30,764.55 |
| `premium_refusal` | early | 22 | +432,108.18 | +401,343.63 | -30,764.55 | 0 | 0 | 0/0 | -28,819.73 | -32,945.16 | +2,180.61 | 0/2 | -30,764.55 |
| `premium_refusal` | later | 21 | -315,950.94 | -315,950.94 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -67,212.27 | -67,212.27 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 43 | +116,157.24 | +116,157.24 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +432,108.18 | +432,108.18 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 21 | -315,950.94 | -315,950.94 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -67,212.27 | -67,212.27 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 43 | +116,157.24 | +261,967.49 | +145,810.25 | -48 | -2 | 3/0 | +183,643.07 | +119,093.30 | +26,716.95 | 48/36 | +105,063.41 |
| `trend_conflict` | early | 22 | +432,108.18 | +549,411.80 | +117,303.62 | -24 | -2 | 1/0 | +135,176.47 | +101,460.97 | +15,842.65 | 24/18 | +76,556.78 |
| `trend_conflict` | later | 21 | -315,950.94 | -287,444.31 | +28,506.63 | -24 | 0 | 2/0 | +48,466.60 | +17,632.33 | +10,874.30 | 24/18 | +2,665.25 |
| `trend_conflict` | strict | 31 | -67,212.27 | -4,235.38 | +62,976.89 | -35 | -1 | 3/0 | +91,326.22 | +43,412.91 | +19,563.98 | 35/26 | +37,135.51 |
| `unconfirmed_recovery` | all | 43 | +116,157.24 | +76,359.78 | -39,797.46 | -50 | 3 | 3/0 | +8,766.52 | -78,277.95 | +38,480.49 | 50/54 | -69,588.58 |
| `unconfirmed_recovery` | early | 22 | +432,108.18 | +389,401.13 | -42,707.05 | -27 | 2 | 1/0 | -14,463.49 | -74,801.01 | +32,093.96 | 27/31 | -72,498.17 |
| `unconfirmed_recovery` | later | 21 | -315,950.94 | -313,041.35 | +2,909.59 | -23 | 1 | 2/0 | +23,230.01 | -3,476.94 | +6,386.53 | 23/23 | -21,684.06 |
| `unconfirmed_recovery` | strict | 31 | -67,212.27 | -74,287.98 | -7,075.71 | -35 | 3 | 3/0 | +25,487.60 | -31,593.13 | +24,517.42 | 35/35 | -36,866.83 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `156` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`79`** (of which `≥+5%`: **`32`**, `≥+10%`: **`7`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`7`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 9 | +51,090.00 | +54,681.25 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 19 | -63,355.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 8 | -11,485.11 | +28,985.15 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 5 | +50,621.22 | +50,621.22 | net_rs |

### 2026-12-28 Trades (5 closes, day close `+50,621.22`, closed peak `+50,621.22`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:40:00→09:45:32 `NIFTY|OPT|2026-12-29|25200|CE` 103.85→136.07 | peak `+28.25 pts (+27.2%)` worst `-5.049999999999997` | `TAKEOVER by apex_edge` | **+28,997.18**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.39 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+20,042.41**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.33→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-28,553.06**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+29,912.71**
