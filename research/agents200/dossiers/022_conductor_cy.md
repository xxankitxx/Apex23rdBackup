# Agent 022 Evidence Dossier — `conductor_cy`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Plain leader
- **Code pointer**: `apex/engine/conductor.py REGIME_SHADOW and shadow_kw`
- **Exact mechanic (Doc 209/choices)**: The plain c20_9y can take the leader row in the regime account. Policy tag cy.
- **Prior candidate hypothesis (treat as unverified)**: On identical plain and Leader triggers, choose the exit owner at entry from recent bid progress versus the expected stall band. Never use a later outcome. | Risk: Identical entry logic can diverge after the first sale. | Check: Reject if the assignment loses net versus both fixed owners after all later entries.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `35 of 67`, losing days `6 of 9`, avg `-0.29`, ex-best2 `-2.02`, cause: Breakout (-44 %), Leader about zero, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +266,610.55 | +370,581.25 | +103,970.70 | +5,924.68 | -419.85 | 20/24/1 | -64,925.37 | -239,649.56 | 339 (182/157/0, 46.3%) | 22 | 135/276 | 2026-11-17 (+227,834.46) / 2026-12-22 (-63,514.89) |
| Early 22d (≤20 Nov) | 22 | +425,170.76 | +482,296.75 | +57,125.99 | +19,325.94 | +5,432.35 | 11/11/0 | +93,634.84 | -91,602.04 | 181 (107/74/0, 40.9%) | 12 | 65/153 | 2026-11-17 (+227,834.46) / 2026-10-22 (-46,341.64) |
| Later 23d (≥23 Nov) | 23 | -158,560.21 | -111,715.50 | +46,844.71 | -6,893.92 | -4,319.36 | 9/13/1 | -225,417.80 | -239,649.56 | 158 (75/83/0, 52.5%) | 10 | 70/123 | 2026-11-26 (+35,556.89) / 2026-12-22 (-63,514.89) |
| 21–24 Dec | 4 | -101,150.79 | -95,478.50 | +5,672.29 | -25,287.70 | -18,108.26 | 0/4/0 | -83,814.09 | -101,150.79 | 24 (8/16/0, 66.7%) | 1 | 16/9 | 2026-12-24 (-1,419.39) / 2026-12-22 (-63,514.89) |
| Strict whole | 32 | +91,744.41 | +160,741.75 | +68,997.34 | +2,867.01 | -2,369.61 | 13/18/1 | -183,632.40 | -202,991.48 | 228 (116/112/0, 49.1%) | 16 | 97/183 | 2026-11-17 (+227,834.46) / 2026-12-22 (-63,514.89) |
- Defective 19 Oct (excluded above): `+164,610.96`, closes `14`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 69, 'touch/sweep': 63, 'sweep/sweep': 135, 'touch/touch': 72}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+370,581.25` → after-fee `+266,610.55` (fees `+103,970.70`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+5,924.68` vs `conductor` `+1,056.32`, vs `futures_only` `+2,833.50`, vs `random_entry` `+9,791.75`
- Daily Pearson corr: vs `conductor` `0.382`, vs `futures_only` `0.281`, vs `random_entry` `-0.189`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_rg` (96.3%, 335/339 vs 344), `conductor_four` (96.3%, 335/339 vs 344), `conductor_fl` (94.1%, 334/339 vs 350), `conductor_cxe` (89.1%, 319/339 vs 338), `conductor_c9s` (86.6%, 316/339 vs 342), `conductor_ts` (76.4%, 331/339 vs 425)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 75 | 12.0% | -432,419.65 | -5,765.60 | +20,670.65 |
| `COUNCIL STALL_LOCK` | 56 | 100.0% | +351,023.98 | +6,268.29 | +16,131.77 |
| `COUNCIL BE_LOCK` | 47 | 100.0% | +151,613.91 | +3,225.83 | +16,511.84 |
| `COUNCIL SL` | 38 | 0.0% | -801,019.71 | -21,079.47 | +12,618.46 |
| `TIME (max hold 30 min)` | 17 | 58.8% | +21,545.69 | +1,267.39 | +4,863.81 |
| `COUNCIL TIME` | 9 | 88.9% | +304,848.65 | +33,872.07 | +4,229.60 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 6 | 0.0% | -59,418.29 | -9,903.05 | +1,581.29 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -46,957.83 | -9,391.57 | +1,204.33 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +80,405.84 | +16,081.17 | +1,432.41 |
| `TARGET (premium +20.2 %)` | 5 | 100.0% | +96,205.31 | +19,241.06 | +1,616.44 |
| `STOP (premium -10.2 %)` | 4 | 0.0% | -38,112.30 | -9,528.08 | +961.55 |
| `COUNCIL GIVEBACK` | 4 | 100.0% | +175,198.21 | +43,799.55 | +1,478.29 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 40 | 110 | 63/47 | +261,792.86 | +53,403.20 | 8 | +201,676.11 |
| `COMPRESSION` | 31 | 58 | 28/30 | -40,631.34 | -105,825.76 | 4 | -133,521.54 |
| `RANGE` | 32 | 52 | 27/25 | -51,133.11 | -104,859.86 | 2 | -57,612.80 |
| `UNCERTAIN` | 23 | 49 | 23/26 | -22,988.46 | -55,895.89 | 4 | +27,449.15 |
| `WARMING` | 28 | 44 | 29/15 | +222,399.76 | +108,856.83 | 3 | +93,627.26 |
| `BREAKOUT` | 9 | 11 | 4/7 | -115,088.98 | -121,135.47 | 0 | -52,516.53 |
| `EXHAUSTION` | 8 | 9 | 4/5 | -2,587.08 | -21,789.56 | 1 | -2,204.14 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 165t, 57%W, +285,578.02, `PE`: 174t, 51%W, -18,967.47
- **Month**: `2026-10`: 75t, 57%W, +166,317.51 (fees +25,481.24), `2026-11`: 140t, 59%W, +308,967.12 (fees +41,867.13), `2026-12`: 124t, 46%W, -208,674.08 (fees +36,622.33)
- **Entry IST**: `09:15-09:44`: 56t, 64%W, +294,352.14, `09:45-10:29`: 80t, 45%W, -19,853.48, `10:30-11:59`: 70t, 50%W, -89,247.39, `12:00-13:59`: 98t, 59%W, +260,754.90, `14:00-14:59`: 35t, 49%W, -179,395.62
- **Hold sec**: `<30s`: 4t, 75%W, -204.94, `30-119s`: 35t, 23%W, -368,638.62, `120-599s`: 140t, 51%W, -197,565.08, `600-1799s`: 118t, 62%W, +742,912.65, `>=1800s`: 42t, 64%W, +90,106.54

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25450PE` 308.0s `COUNCIL PREM_TRAIL` `+93,168.75`; 2026-12-08 `26150PE` 754.0s `COUNCIL PREM_TRAIL` `+87,784.29`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+86,551.76`; 2026-12-08 `25950CE` 844.0s `COUNCIL PREM_TRAIL` `+85,031.80`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+79,298.35`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-72,251.08`; 2026-12-08 `26050PE` 42.0s `COUNCIL SL` `-39,679.89`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-38,865.24`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-38,627.77`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-32,414.03`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +251,763.65 | +174,916.12 | -76,847.53 | 15 | -1 | 0/0 | -76,229.53 | -3,159.38 | -73,688.15 | 0/0 | -94,253.49 |
| `failed_followthrough` | early | 22 | +425,170.76 | +341,477.13 | -83,693.63 | 9 | -2 | 0/0 | -82,264.55 | -2,293.32 | -81,400.31 | 0/0 | -97,477.22 |
| `failed_followthrough` | later | 22 | -173,407.11 | -166,561.01 | +6,846.10 | 6 | 1 | 0/0 | +6,035.02 | -866.06 | +7,712.16 | 0/0 | -10,559.86 |
| `failed_followthrough` | strict | 31 | +76,897.51 | -3,790.70 | -80,688.21 | 11 | 0 | 0/0 | -79,653.42 | -14,934.26 | -65,753.95 | 0/0 | -98,094.17 |
| `failed_thrust` | all | 44 | +251,763.65 | +280,582.99 | +28,819.34 | -9 | -1 | 0/0 | +36,606.15 | +24,745.46 | +4,073.88 | 9/8 | +8,998.48 |
| `failed_thrust` | early | 22 | +425,170.76 | +448,418.74 | +23,247.98 | -7 | 0 | 0/0 | +29,200.23 | +24,172.00 | -924.02 | 7/5 | +3,427.12 |
| `failed_thrust` | later | 22 | -173,407.11 | -167,835.75 | +5,571.36 | -2 | -1 | 0/0 | +7,405.92 | +573.46 | +4,997.90 | 2/3 | -11,513.42 |
| `failed_thrust` | strict | 31 | +76,897.51 | +92,548.35 | +15,650.84 | -7 | 0 | 0/0 | +21,528.86 | +15,107.25 | +543.59 | 7/6 | -4,170.02 |
| `premium_refusal` | all | 44 | +251,763.65 | +222,555.12 | -29,208.53 | 0 | 1 | 0/0 | -27,653.24 | -32,945.16 | +3,736.63 | 0/2 | -29,208.53 |
| `premium_refusal` | early | 22 | +425,170.76 | +395,962.23 | -29,208.53 | 0 | 1 | 0/0 | -27,653.24 | -32,945.16 | +3,736.63 | 0/2 | -29,208.53 |
| `premium_refusal` | later | 22 | -173,407.11 | -173,407.11 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +76,897.51 | +76,897.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +251,763.65 | +251,763.65 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +425,170.76 | +425,170.76 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -173,407.11 | -173,407.11 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +76,897.51 | +76,897.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +251,763.65 | +352,873.96 | +101,110.31 | -28 | -1 | 0/0 | +124,105.88 | +96,162.50 | +4,947.81 | 28/23 | +81,289.45 |
| `trend_conflict` | early | 22 | +425,170.76 | +523,249.74 | +98,078.98 | -15 | -1 | 0/0 | +108,184.82 | +88,451.02 | +9,627.96 | 15/9 | +78,258.12 |
| `trend_conflict` | later | 22 | -173,407.11 | -170,375.78 | +3,031.33 | -13 | 0 | 0/0 | +15,921.06 | +7,711.48 | -4,680.15 | 13/14 | -15,467.31 |
| `trend_conflict` | strict | 31 | +76,897.51 | +156,670.24 | +79,772.73 | -21 | 0 | 0/0 | +96,468.85 | +80,008.43 | -235.70 | 21/16 | +59,951.87 |
| `unconfirmed_recovery` | all | 44 | +251,763.65 | +157,062.34 | -94,701.31 | -30 | 3 | 0/0 | -60,192.81 | -119,053.69 | +24,352.38 | 30/36 | -121,949.42 |
| `unconfirmed_recovery` | early | 22 | +425,170.76 | +351,667.41 | -73,503.35 | -18 | 1 | 0/0 | -52,113.05 | -92,981.54 | +19,478.19 | 18/21 | -100,751.46 |
| `unconfirmed_recovery` | later | 22 | -173,407.11 | -194,605.07 | -21,197.96 | -12 | 2 | 0/0 | -8,079.76 | -26,072.15 | +4,874.19 | 12/15 | -36,611.36 |
| `unconfirmed_recovery` | strict | 31 | +76,897.51 | +52,132.60 | -24,764.91 | -21 | 2 | 0/0 | -3,310.60 | -38,515.55 | +13,750.64 | 21/22 | -52,013.02 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `70` across `10` active days
- Trades with positive `peak_pts > 0` that ended negative: **`35`** (of which `≥+5%`: **`16`**, `≥+10%`: **`3`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`3`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -12,148.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -18,447.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 7 | +27,472.25 | +27,472.25 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 12 | -20,429.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 6 | -16,774.95 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 3 | +1,448.02 | +1,448.02 | net_rs |

### 2026-12-28 Trades (3 closes, day close `+1,448.02`, closed peak `+1,448.02`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+20,694.28**
