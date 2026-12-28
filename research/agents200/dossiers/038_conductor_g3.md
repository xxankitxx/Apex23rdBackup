# Agent 038 Evidence Dossier — `conductor_g3`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Volatility and puts
- **Code pointer**: `apex/engine/conductor.py GUARDS and AdaptiveConductor.admit`
- **Exact mechanic (Doc 209/choices)**: The main tier adds R-025 for put purchases after a VIX fall. Policy tag g3.
- **Prior candidate hypothesis (treat as unverified)**: Compare broad VIX direction with the same-expiry put skew at a fixed delta. Test a put exception only on a fresh, rising local skew. | Risk: Rising skew can make protection expensive. | Check: Reject if the local-skew exception loses net or depends on changing the sampled strike.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `115 of 196`, losing days `15 of 26`, avg `-0.18`, ex-best2 `-1.04`, cause: No put after VIX fell: separates nothing, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +477,604.62 | +582,536.50 | +104,931.88 | +10,613.44 | +2,419.00 | 23/21/1 | +149,736.68 | -307,665.73 | 338 (183/155/0, 45.9%) | 27 | 142/259 | 2026-10-27 (+209,686.37) / 2026-12-22 (-68,822.04) |
| Early 22d (≤20 Nov) | 22 | +669,457.95 | +727,870.00 | +58,412.05 | +30,429.91 | +9,876.53 | 14/8/0 | +341,590.01 | -17,544.67 | 169 (107/62/0, 36.7%) | 14 | 61/140 | 2026-10-27 (+209,686.37) / 2026-11-02 (-13,734.10) |
| Later 23d (≥23 Nov) | 23 | -191,853.33 | -145,333.50 | +46,519.83 | -8,341.45 | -13,471.02 | 9/13/1 | -276,230.58 | -307,665.73 | 169 (76/93/0, 55.0%) | 13 | 81/119 | 2026-12-01 (+43,046.45) / 2026-12-22 (-68,822.04) |
| 21–24 Dec | 4 | -100,438.06 | -94,493.75 | +5,944.31 | -25,109.51 | -27,495.93 | 1/3/0 | -103,514.70 | -123,813.90 | 31 (10/21/0, 67.7%) | 2 | 22/10 | 2026-12-24 (+23,375.84) / 2026-12-22 (-68,822.04) |
| Strict whole | 32 | -17,436.85 | +50,358.75 | +67,795.60 | -544.90 | -2,525.38 | 13/18/1 | -162,700.72 | -293,631.48 | 239 (119/120/0, 50.2%) | 19 | 110/172 | 2026-11-17 (+97,721.52) / 2026-12-22 (-68,822.04) |
- Defective 19 Oct (excluded above): `+120,814.67`, closes `13`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 71, 'touch/sweep': 62, 'touch/touch': 63, 'sweep/sweep': 142}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+582,536.50` → after-fee `+477,604.62` (fees `+104,931.88`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+10,613.44` vs `conductor` `+5,745.08`, vs `futures_only` `+7,522.26`, vs `random_entry` `+14,480.50`
- Daily Pearson corr: vs `conductor` `0.505`, vs `futures_only` `0.308`, vs `random_entry` `-0.043`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (76.6%, 331/338 vs 425), `conductor_rt` (76.6%, 331/338 vs 425), `conductor_m` (76.6%, 331/338 vs 425), `conductor_f2` (76.6%, 331/338 vs 425), `conductor_alt` (76.6%, 331/338 vs 425), `conductor_xs` (74.4%, 319/338 vs 410)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 65 | 20.0% | -257,760.41 | -3,965.54 | +18,248.41 |
| `COUNCIL BE_LOCK` | 49 | 98.0% | +214,564.15 | +4,378.86 | +19,344.85 |
| `COUNCIL SL` | 43 | 0.0% | -817,240.37 | -19,005.59 | +13,157.87 |
| `COUNCIL STALL_LOCK` | 39 | 100.0% | +270,634.63 | +6,939.35 | +11,858.62 |
| `TIME (max hold 30 min)` | 20 | 60.0% | +36,771.72 | +1,838.59 | +5,390.53 |
| `COUNCIL STALL` | 20 | 45.0% | -15,083.39 | -754.17 | +5,664.89 |
| `COUNCIL TIME` | 12 | 100.0% | +303,812.65 | +25,317.72 | +4,768.35 |
| `COUNCIL TP` | 8 | 100.0% | +516,218.46 | +64,527.31 | +3,365.54 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -55,550.71 | -11,110.14 | +1,373.21 |
| `TARGET (premium +20.2 %)` | 5 | 100.0% | +91,779.12 | +18,355.82 | +1,551.13 |
| `STOP (premium -10.2 %)` | 3 | 0.0% | -31,545.82 | -10,515.27 | +735.82 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 3 | 0.0% | -30,963.20 | -10,321.07 | +777.20 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 39 | 107 | 62/45 | +259,457.60 | +162,999.47 | 8 | +2,037.10 |
| `COMPRESSION` | 30 | 61 | 32/29 | +109,648.55 | -1,812.63 | 4 | -95,652.40 |
| `RANGE` | 28 | 51 | 29/22 | +29,690.08 | -7,956.77 | 6 | +59,378.64 |
| `UNCERTAIN` | 16 | 50 | 21/29 | -76,081.81 | -115,178.74 | 4 | -36,597.45 |
| `WARMING` | 24 | 38 | 23/15 | +210,803.26 | +97,260.33 | 3 | +79,894.10 |
| `BREAKOUT` | 10 | 13 | 6/7 | -68,766.97 | -120,168.60 | 1 | -37,293.74 |
| `EXHAUSTION` | 8 | 11 | 5/6 | -2,156.92 | -23,498.25 | 1 | -4,213.93 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 209t, 56%W, +304,052.50, `PE`: 129t, 52%W, +173,552.12
- **Month**: `2026-10`: 67t, 63%W, +350,868.91 (fees +25,494.09), `2026-11`: 142t, 61%W, +358,138.19 (fees +44,124.06), `2026-12`: 129t, 43%W, -231,402.48 (fees +35,313.73)
- **Entry IST**: `09:15-09:44`: 49t, 61%W, +270,163.28, `09:45-10:29`: 73t, 48%W, +53,734.91, `10:30-11:59`: 72t, 47%W, -91,051.77, `12:00-13:59`: 106t, 59%W, +403,613.72, `14:00-14:59`: 38t, 55%W, -158,855.52
- **Hold sec**: `<30s`: 5t, 60%W, +18,387.98, `30-119s`: 40t, 25%W, -360,658.38, `120-599s`: 143t, 54%W, +30,914.01, `600-1799s`: 117t, 62%W, +681,083.61, `>=1800s`: 33t, 64%W, +107,877.40

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+107,810.37`; 2026-11-09 `25000PE` 409.0s `COUNCIL TP` `+105,289.61`; 2026-10-26 `22450CE` 705.0s `COUNCIL FWD_TRAIL` `+73,194.36`; 2026-12-01 `25950CE` 244.0s `COUNCIL TP` `+65,340.64`; 2026-12-01 `26050PE` 900.0s `COUNCIL TIME` `+61,506.92`
**Losers**: 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-59,963.75`; 2026-11-09 `24900CE` 194.0s `COUNCIL SL` `-48,143.64`; 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-43,559.96`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,389.48`; 2026-11-09 `24900CE` 66.0s `COUNCIL SL` `-39,941.24`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +462,593.79 | +294,989.10 | -167,604.69 | 14 | 0 | 1/0 | -163,109.53 | -84,217.68 | -83,387.01 | 0/0 | -182,951.54 |
| `failed_followthrough` | early | 22 | +669,457.95 | +512,986.75 | -156,471.20 | 10 | -2 | 1/0 | -151,574.67 | -93,897.06 | -62,574.14 | 0/0 | -171,818.05 |
| `failed_followthrough` | later | 22 | -206,864.16 | -217,997.65 | -11,133.49 | 4 | 2 | 0/0 | -11,534.86 | +9,679.38 | -20,812.87 | 0/0 | -24,617.79 |
| `failed_followthrough` | strict | 31 | -32,447.68 | -106,157.42 | -73,709.74 | 10 | 1 | 0/0 | -72,699.73 | -16,526.93 | -57,182.81 | 0/0 | -88,281.23 |
| `failed_thrust` | all | 44 | +462,593.79 | +489,483.18 | +26,889.39 | -10 | -1 | 0/0 | +34,862.95 | +26,481.67 | +407.72 | 10/6 | +6,977.80 |
| `failed_thrust` | early | 22 | +669,457.95 | +681,277.12 | +11,819.17 | -6 | -1 | 0/0 | +17,585.99 | +11,985.04 | -165.87 | 6/4 | -8,092.42 |
| `failed_thrust` | later | 22 | -206,864.16 | -191,793.94 | +15,070.22 | -4 | 0 | 0/0 | +17,276.96 | +14,496.63 | +573.59 | 4/2 | +8,328.61 |
| `failed_thrust` | strict | 31 | -32,447.68 | -10,467.85 | +21,979.83 | -7 | -1 | 0/0 | +27,199.57 | +20,965.78 | +1,014.05 | 7/4 | +2,158.97 |
| `premium_refusal` | all | 44 | +462,593.79 | +432,753.54 | -29,840.25 | 0 | 0 | 0/0 | -28,267.90 | -34,831.95 | +4,991.70 | 0/2 | -29,840.25 |
| `premium_refusal` | early | 22 | +669,457.95 | +639,617.70 | -29,840.25 | 0 | 0 | 0/0 | -28,267.90 | -34,831.95 | +4,991.70 | 0/2 | -29,840.25 |
| `premium_refusal` | later | 22 | -206,864.16 | -206,864.16 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -32,447.68 | -32,447.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +462,593.79 | +462,593.79 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +669,457.95 | +669,457.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -206,864.16 | -206,864.16 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -32,447.68 | -32,447.68 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +462,593.79 | +521,021.85 | +58,428.06 | -23 | 1 | 1/0 | +78,133.87 | +38,995.86 | +19,432.20 | 23/18 | +38,607.20 |
| `trend_conflict` | early | 22 | +669,457.95 | +720,790.59 | +51,332.64 | -14 | 0 | 1/0 | +62,995.86 | +31,215.90 | +20,116.74 | 14/11 | +31,511.78 |
| `trend_conflict` | later | 22 | -206,864.16 | -199,768.74 | +7,095.42 | -9 | 1 | 0/0 | +15,138.01 | +7,779.96 | -684.54 | 9/7 | -11,403.22 |
| `trend_conflict` | strict | 31 | -32,447.68 | +4,612.84 | +37,060.52 | -18 | 0 | 1/0 | +51,831.07 | +26,674.62 | +10,385.90 | 18/12 | +17,239.66 |
| `unconfirmed_recovery` | all | 44 | +462,593.79 | +380,188.84 | -82,404.95 | -27 | 3 | 2/0 | -53,916.33 | -94,012.86 | +11,607.91 | 27/31 | -107,571.09 |
| `unconfirmed_recovery` | early | 22 | +669,457.95 | +584,329.52 | -85,128.43 | -14 | 2 | 1/0 | -67,055.71 | -106,686.70 | +21,558.27 | 14/19 | -110,294.57 |
| `unconfirmed_recovery` | later | 22 | -206,864.16 | -204,140.68 | +2,723.48 | -13 | 1 | 1/0 | +13,139.38 | +12,673.84 | -9,950.36 | 13/12 | -21,994.63 |
| `unconfirmed_recovery` | strict | 31 | -32,447.68 | -57,876.15 | -25,428.47 | -20 | 2 | 2/0 | -7,410.04 | -28,586.46 | +3,157.99 | 20/19 | -50,594.61 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `113` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`60`** (of which `≥+5%`: **`28`**, `≥+10%`: **`8`**, `≥+15%`: **`4`**)
- Closed daily balance went `>0` then ended `<0`: **`5`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | -21,053.50 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 4 | +35,626.50 | +38,795.25 | pnl_rs(gross) |
| 2026-12-21 | 3 | -22,808.50 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 18 | -58,178.25 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 7 | -24,563.98 | +8,273.40 | net_rs |
| 2026-12-24 | 2 | +1,650.89 | +3,395.98 | net_rs |
| 2026-12-28 | 3 | +1,448.02 | +1,448.02 | net_rs |

### 2026-12-28 Trades (3 closes, day close `+1,448.02`, closed peak `+1,448.02`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+20,694.28**
