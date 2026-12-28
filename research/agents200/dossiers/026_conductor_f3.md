# Agent 026 Evidence Dossier — `conductor_f3`

- **Cluster**: `02_conductor_and_summit`
- **Family**: VWAP retest filler
- **Code pointer**: `apex/engine/conductor.py SHADOW_FILLERS and shadow_members`
- **Exact mechanic (Doc 209/choices)**: R-022 can add t28_fill on the eligible VWAP side. Policy tag f3.
- **Prior candidate hypothesis (treat as unverified)**: Compare the direction of the VWAP slope with the side at the retest and require an aligned change only for recrossings. | Risk: Flat VWAP can accompany a legitimate emergence. | Check: Reject if repeated recrosses retain the same loss rate or the revised account loses net.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `200 of 339`, losing days `19 of 27`, avg `+0.14`, ex-best2 `-0.35`, cause: Added t28_fill, no better than random entries, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +336,027.38 | +509,843.75 | +173,816.37 | +7,467.28 | -1,158.13 | 21/23/1 | -74,993.05 | -369,997.44 | 581 (288/293/0, 50.4%) | 33 | 203/504 | 2026-11-17 (+219,709.02) / 2026-11-23 (-76,964.25) |
| Early 22d (≤20 Nov) | 22 | +688,515.24 | +790,283.00 | +101,767.76 | +31,296.15 | +12,932.07 | 15/7/0 | +277,494.81 | -47,810.31 | 311 (175/136/0, 43.7%) | 18 | 90/299 | 2026-11-17 (+219,709.02) / 2026-11-13 (-39,581.89) |
| Later 23d (≥23 Nov) | 23 | -352,487.86 | -280,439.25 | +72,048.61 | -15,325.56 | -16,128.10 | 6/16/1 | -423,340.26 | -369,997.44 | 270 (113/157/0, 58.1%) | 15 | 113/205 | 2026-11-25 (+38,038.22) / 2026-11-23 (-76,964.25) |
| 21–24 Dec | 4 | -119,479.62 | -111,078.50 | +8,401.12 | -29,869.90 | -31,013.28 | 1/3/0 | -108,386.95 | -136,989.20 | 41 (14/27/0, 65.9%) | 2 | 26/16 | 2026-12-24 (+17,509.58) / 2026-12-22 (-74,962.64) |
| Strict whole | 32 | -55,021.83 | +55,198.00 | +110,219.83 | -1,719.43 | -12,724.75 | 11/20/1 | -335,580.64 | -352,151.34 | 393 (184/209/0, 53.2%) | 22 | 153/315 | 2026-11-17 (+219,709.02) / 2026-11-23 (-76,964.25) |
- Defective 19 Oct (excluded above): `+169,246.33`, closes `17`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 129, 'touch/sweep': 123, 'sweep/sweep': 203, 'touch/touch': 126}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+509,843.75` → after-fee `+336,027.38` (fees `+173,816.37`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+7,467.28` vs `conductor` `+2,598.92`, vs `futures_only` `+4,376.10`, vs `random_entry` `+11,334.34`
- Daily Pearson corr: vs `conductor` `0.285`, vs `futures_only` `0.087`, vs `random_entry` `-0.157`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (69.6%, 413/581 vs 425), `conductor_rt` (69.6%, 413/581 vs 425), `conductor_m` (69.6%, 413/581 vs 425), `conductor_f2` (69.6%, 413/581 vs 425), `conductor_alt` (69.6%, 413/581 vs 425), `conductor_f8` (67.5%, 411/581 vs 439)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 80 | 17.5% | -353,367.37 | -4,417.09 | +20,924.87 |
| `COUNCIL BE_LOCK` | 57 | 98.2% | +208,234.15 | +3,653.23 | +20,117.35 |
| `COUNCIL SL` | 56 | 0.0% | -1,068,147.48 | -19,074.06 | +17,250.23 |
| `COUNCIL STALL_LOCK` | 45 | 100.0% | +278,888.49 | +6,197.52 | +12,893.26 |
| `COUNCIL STALL` | 26 | 42.3% | -14,399.99 | -553.85 | +6,729.99 |
| `TIME (max hold 30 min)` | 24 | 62.5% | +33,544.04 | +1,397.67 | +6,482.96 |
| `COUNCIL TIME` | 12 | 100.0% | +349,174.41 | +29,097.87 | +5,078.84 |
| `EARLY_CUSHION (was +4.5 %, now +0.5 %, 30-s average)` | 11 | 36.4% | -6,210.17 | -564.56 | +3,405.42 |
| `STOP (filler premium -7.1 %)` | 11 | 0.0% | -85,492.02 | -7,772.00 | +3,114.27 |
| `COUNCIL TP` | 10 | 100.0% | +652,540.36 | +65,254.04 | +4,365.89 |
| `TRAIL` | 9 | 22.2% | -60,799.28 | -6,755.48 | +2,588.53 |
| `EARLY_CUSHION (was +4.5 %, now +0.4 %, 30-s average)` | 8 | 0.0% | -15,642.34 | -1,955.29 | +2,405.09 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 41 | 191 | 95/96 | +319,400.63 | +114,265.91 | 12 | +132,838.97 |
| `COMPRESSION` | 34 | 102 | 53/49 | +76,101.15 | -19,316.28 | 4 | -153,335.21 |
| `UNCERTAIN` | 29 | 91 | 38/53 | -147,098.95 | -177,940.92 | 5 | -51,200.81 |
| `RANGE` | 36 | 78 | 42/36 | -3,360.83 | -60,630.07 | 7 | -9,711.85 |
| `WARMING` | 33 | 59 | 33/26 | +175,657.05 | +62,114.12 | 3 | +44,473.99 |
| `EXHAUSTION` | 18 | 31 | 13/18 | +15,916.52 | -10,979.22 | 1 | +11,799.47 |
| `BREAKOUT` | 14 | 22 | 9/13 | -115,608.75 | -162,347.07 | 1 | -44,906.95 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 294t, 53%W, +434,943.40, `PE`: 287t, 46%W, -98,916.02
- **Month**: `2026-10`: 122t, 53%W, +134,827.37 (fees +41,442.88), `2026-11`: 253t, 54%W, +508,589.38 (fees +76,478.87), `2026-12`: 206t, 42%W, -307,389.37 (fees +55,894.62)
- **Entry IST**: `09:15-09:44`: 75t, 55%W, +232,208.94, `09:45-10:29`: 115t, 42%W, -72,567.74, `10:30-11:59`: 143t, 48%W, -82,390.82, `12:00-13:59`: 181t, 54%W, +405,720.33, `14:00-14:59`: 67t, 51%W, -146,943.33
- **Hold sec**: `<30s`: 11t, 27%W, -51,439.46, `30-119s`: 86t, 23%W, -630,123.61, `120-599s`: 272t, 51%W, +93,186.59, `600-1799s`: 174t, 58%W, +846,137.77, `>=1800s`: 38t, 63%W, +78,266.09

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-09 `25000PE` 409.0s `COUNCIL TP` `+97,199.51`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+95,972.64`; 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+85,495.01`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+84,339.01`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+84,072.10`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-69,963.34`; 2026-11-09 `24900CE` 194.0s `COUNCIL SL` `-46,350.92`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-41,521.31`; 2026-11-09 `24900CE` 66.0s `COUNCIL SL` `-39,088.25`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-37,340.16`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +321,006.82 | +252,651.86 | -68,354.96 | 16 | 0 | 1/0 | -68,998.08 | +32,956.61 | -101,311.57 | 0/0 | -92,263.53 |
| `failed_followthrough` | early | 22 | +688,515.24 | +585,850.16 | -102,665.08 | 10 | -1 | 1/0 | -100,505.00 | +14,661.79 | -117,326.87 | 0/0 | -126,573.65 |
| `failed_followthrough` | later | 22 | -367,508.42 | -333,198.30 | +34,310.12 | 6 | 1 | 0/0 | +31,506.92 | +18,294.82 | +16,015.30 | 0/0 | +14,112.71 |
| `failed_followthrough` | strict | 31 | -70,042.39 | -122,292.86 | -52,250.47 | 11 | 1 | 0/0 | -52,962.49 | +16,267.46 | -68,517.93 | 0/0 | -64,712.99 |
| `failed_thrust` | all | 44 | +321,006.82 | +449,788.82 | +128,782.00 | -32 | -3 | 1/0 | +153,283.90 | +147,711.46 | -18,929.46 | 32/18 | +93,791.84 |
| `failed_thrust` | early | 22 | +688,515.24 | +764,220.03 | +75,704.79 | -21 | -2 | 1/0 | +92,743.16 | +110,561.76 | -34,856.97 | 21/12 | +40,714.63 |
| `failed_thrust` | later | 22 | -367,508.42 | -314,431.21 | +53,077.21 | -11 | -1 | 0/0 | +60,540.74 | +37,149.70 | +15,927.51 | 11/6 | +32,327.83 |
| `failed_thrust` | strict | 31 | -70,042.39 | -7,389.80 | +62,652.59 | -21 | -2 | 0/0 | +77,926.48 | +39,164.70 | +23,487.89 | 21/13 | +43,821.22 |
| `premium_refusal` | all | 44 | +321,006.82 | +306,608.65 | -14,398.17 | -4 | 1 | 0/0 | -9,006.25 | -9,659.03 | -4,739.14 | 4/4 | -37,721.62 |
| `premium_refusal` | early | 22 | +688,515.24 | +669,294.13 | -19,221.11 | -3 | 1 | 0/0 | -14,671.61 | -12,402.50 | -6,818.61 | 3/3 | -42,544.56 |
| `premium_refusal` | later | 22 | -367,508.42 | -362,685.48 | +4,822.94 | -1 | 0 | 0/0 | +5,665.36 | +2,743.47 | +2,079.47 | 1/1 | -4,804.14 |
| `premium_refusal` | strict | 31 | -70,042.39 | -46,209.29 | +23,833.10 | -4 | 0 | 0/0 | +26,986.71 | +27,059.70 | -3,226.60 | 4/2 | +509.65 |
| `spread_toll` | all | 44 | +321,006.82 | +321,006.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +688,515.24 | +688,515.24 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -367,508.42 | -367,508.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -70,042.39 | -70,042.39 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +321,006.82 | +464,527.45 | +143,520.63 | -40 | -1 | 1/0 | +169,323.29 | +101,964.17 | +41,556.46 | 40/28 | +117,739.51 |
| `trend_conflict` | early | 22 | +688,515.24 | +781,297.99 | +92,782.75 | -19 | 0 | 1/0 | +105,116.79 | +49,976.91 | +42,805.84 | 19/16 | +67,001.63 |
| `trend_conflict` | later | 22 | -367,508.42 | -316,770.54 | +50,737.88 | -21 | -1 | 0/0 | +64,206.50 | +51,987.26 | -1,249.38 | 21/12 | +35,198.12 |
| `trend_conflict` | strict | 31 | -70,042.39 | +19,353.74 | +89,396.13 | -28 | -1 | 1/0 | +107,228.43 | +63,836.18 | +25,559.95 | 28/19 | +63,615.01 |
| `unconfirmed_recovery` | all | 44 | +321,006.82 | +268,953.30 | -52,053.52 | -51 | 4 | 2/0 | -3,785.91 | -99,632.60 | +47,579.08 | 51/52 | -102,200.32 |
| `unconfirmed_recovery` | early | 22 | +688,515.24 | +644,794.11 | -43,721.13 | -30 | 2 | 1/0 | -10,487.48 | -114,401.64 | +70,680.51 | 30/34 | -93,867.93 |
| `unconfirmed_recovery` | later | 22 | -367,508.42 | -375,840.81 | -8,332.39 | -21 | 2 | 1/0 | +6,701.57 | +14,769.04 | -23,101.43 | 21/18 | -25,817.45 |
| `unconfirmed_recovery` | strict | 31 | -70,042.39 | -12,463.94 | +57,578.45 | -35 | 2 | 2/0 | +83,118.33 | +32,940.79 | +24,637.66 | 35/27 | +7,431.65 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `194` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`104`** (of which `≥+5%`: **`42`**, `≥+10%`: **`9`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`7`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 19 | -63,355.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 11 | -43,170.10 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 9 | +7,950.59 | +9,059.95 | net_rs |

### 2026-12-28 Trades (9 closes, day close `+7,950.59`, closed peak `+9,059.95`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:35:54→09:36:42 `NIFTY|OPT|2026-12-29|25200|CE` 127.21→118.07 | peak `+2.00 pts (+1.6%)` worst `-9.600000000000009` | `STOP (filler premium -7.6 %)` | **-7,399.25**
- 09:37:49→09:38:23 `NIFTY|OPT|2026-12-29|25200|CE` 127.52→117.90 | peak `+2.45 pts (+1.9%)` worst `-9.450000000000003` | `STOP (filler premium -7.5 %)` | **-7,127.16**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+13,352.36**
- 09:55:00→10:00:01 `NIFTY|OPT|2026-12-29|25300|PE` 114.80→127.00 | peak `+12.80 pts (+11.1%)` worst `-4.25` | `TARGET (filler premium +10.7 %)` | **+10,012.02**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-20,765.14**
- 10:15:01→10:16:00 `NIFTY|OPT|2026-12-29|25300|PE` 108.29→96.72 | peak `+1.75 pts (+1.6%)` worst `-11.0` | `STOP (premium -10.3 %, hard stop -10 %)` | **-9,252.13**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+18,389.67**
- 12:06:45→12:10:49 `NIFTY|OPT|2026-12-29|25400|PE` 114.70→127.50 | peak `+12.35 pts (+10.8%)` worst `-5.150000000000006` | `TARGET (filler premium +10.5 %)` | **+10,518.24**
