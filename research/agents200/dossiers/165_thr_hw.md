# Agent 165 Evidence Dossier — `thr_hw`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Heavyweight thrust
- **Code pointer**: `apex/engine/council/thr_d1.py heavy_thrust and HwStrategy`
- **Exact mechanic (Doc 209/choices)**: The day-before-expiry thrust uses heavyweight constituents.
- **Prior candidate hypothesis (treat as unverified)**: Compute thrust with the largest contributing issuer removed as a diagnostic. On a single-name spike wait for a new participant before buying. | Risk: A legitimate concentrated index move may be missed. | Check: Reject if the removed issuer explains no excess failures or missed single-name profits exceed savings.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `42 of 92`, losing days `5 of 6`, avg `-0.56`, ex-best2 `-1.40`, cause: signal has no information; costs decide, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -140,919.58 | -103,389.00 | +37,530.58 | -3,131.55 | +0.00 | 2/6/37 | -184,632.56 | -151,816.13 | 155 (93/62/0, 40.0%) | 0 | 0/0 | 2026-12-14 (+23,554.91) / 2026-10-26 (-76,603.59) |
| Early 22d (≤20 Nov) | 22 | -151,816.13 | -127,543.00 | +24,273.13 | -6,900.73 | +0.00 | 0/5/17 | -151,816.13 | -151,816.13 | 104 (59/45/0, 43.3%) | 0 | 0/0 | 2026-10-21 (+0.00) / 2026-10-26 (-76,603.59) |
| Later 23d (≥23 Nov) | 23 | +10,896.55 | +24,154.00 | +13,257.45 | +473.76 | +0.00 | 2/1/20 | -32,816.43 | -32,816.43 | 51 (34/17/0, 33.3%) | 0 | 0/0 | 2026-12-14 (+23,554.91) / 2026-12-21 (-32,816.43) |
| 21–24 Dec | 4 | -32,816.43 | -28,570.75 | +4,245.68 | -8,204.11 | +0.00 | 0/1/3 | -32,816.43 | -32,816.43 | 17 (10/7/0, 41.2%) | 0 | 0/0 | 2026-12-22 (+0.00) / 2026-12-21 (-32,816.43) |
| Strict whole | 32 | -48,980.96 | -24,989.25 | +23,991.71 | -1,530.66 | +0.00 | 2/3/27 | -92,693.94 | -59,877.51 | 92 (61/31/0, 33.7%) | 0 | 0/0 | 2026-12-14 (+23,554.91) / 2026-11-16 (-40,375.58) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'source/source': 155}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-103,389.00` → after-fee `-140,919.58` (fees `+37,530.58`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-3,131.55` vs `conductor` `-7,999.91`, vs `futures_only` `-6,222.73`, vs `random_entry` `+735.52`
- Daily Pearson corr: vs `conductor` `-0.004`, vs `futures_only` `0.074`, vs `random_entry` `0.123`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL STALL_LOCK` | 47 | 100.0% | +290,371.87 | +6,178.12 | +11,644.13 |
| `COUNCIL BE_LOCK` | 40 | 90.0% | +53,295.85 | +1,332.40 | +10,072.65 |
| `COUNCIL SL` | 31 | 0.0% | -448,022.32 | -14,452.33 | +7,319.07 |
| `COUNCIL FWD_TRAIL` | 27 | 3.7% | -186,785.45 | -6,917.98 | +5,734.45 |
| `COUNCIL RAMP_LOCK` | 5 | 100.0% | +82,865.25 | +16,573.05 | +1,475.50 |
| `COUNCIL GIVEBACK` | 3 | 100.0% | +81,803.12 | +27,267.71 | +857.38 |
| `TIME (council forced flat)` | 1 | 0.0% | -8,477.13 | -8,477.13 | +189.63 |
| `COUNCIL TIME` | 1 | 0.0% | -5,970.77 | -5,970.77 | +237.77 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 8 | 37 | 21/16 | -103,596.43 | -110,955.27 | 1 | -50,783.59 |
| `COMPRESSION` | 7 | 31 | 21/10 | +41,673.89 | +11,587.64 | 2 | +58,393.45 |
| `WARMING` | 8 | 27 | 16/11 | -26,629.86 | -55,218.00 | 2 | -22,951.09 |
| `DIRECTIONAL` | 7 | 25 | 15/10 | -30,204.70 | -34,309.92 | 0 | -18,209.59 |
| `UNCERTAIN` | 8 | 19 | 12/7 | +33,996.90 | +2,908.57 | 1 | +7,297.80 |
| `EXHAUSTION` | 6 | 12 | 4/8 | -84,191.20 | -91,910.34 | 0 | -38,157.66 |
| `BREAKOUT` | 3 | 4 | 3/1 | -8,538.70 | -14,774.60 | 0 | -14,774.60 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 66t, 65%W, -854.58, `PE`: 89t, 55%W, -140,065.00
- **Month**: `2026-10`: 25t, 36%W, -76,603.59 (fees +3,803.59), `2026-11`: 79t, 62%W, -75,212.54 (fees +20,469.54), `2026-12`: 51t, 67%W, +10,896.55 (fees +13,257.45)
- **Entry IST**: `09:15-09:44`: 23t, 48%W, -26,503.80, `09:45-10:29`: 28t, 54%W, -93,643.49, `10:30-11:59`: 38t, 66%W, -33,412.90, `12:00-13:59`: 47t, 64%W, +5,193.63, `14:00-14:59`: 19t, 58%W, +7,446.98
- **Hold sec**: `30-119s`: 7t, 43%W, -30,556.12, `120-599s`: 85t, 55%W, -237,268.02, `600-1799s`: 46t, 70%W, +52,273.41, `>=1800s`: 17t, 59%W, +74,631.15

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-06 `24650CE` 4012.0s `COUNCIL FWD_TRAIL` `+38,080.53`; 2026-12-21 `25700PE` 1805.0s `COUNCIL GIVEBACK` `+29,620.01`; 2026-12-07 `25750CE` 2030.0s `COUNCIL GIVEBACK` `+27,549.86`; 2026-11-20 `25300CE` 356.0s `COUNCIL RAMP_LOCK` `+25,034.03`; 2026-12-14 `25900PE` 1620.0s `COUNCIL GIVEBACK` `+24,633.25`
**Losers**: 2026-12-14 `25850CE` 984.0s `COUNCIL SL` `-26,286.77`; 2026-11-20 `25500CE` 589.0s `COUNCIL FWD_TRAIL` `-21,085.89`; 2026-11-02 `23200CE` 302.0s `COUNCIL SL` `-19,751.09`; 2026-12-07 `25800PE` 148.0s `COUNCIL SL` `-19,248.94`; 2026-11-02 `23300PE` 289.0s `COUNCIL SL` `-18,309.93`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -177,490.10 | -205,116.09 | -27,625.99 | 6 | 1 | 1/0 | -28,253.19 | +8,975.49 | -36,601.48 | 0/0 | -41,241.87 |
| `failed_followthrough` | early | 22 | -164,037.15 | -142,269.18 | +21,767.97 | 2 | -1 | 0/0 | +20,328.07 | +10,873.09 | +10,894.88 | 0/0 | +8,152.09 |
| `failed_followthrough` | later | 23 | -13,452.95 | -62,846.91 | -49,393.96 | 4 | 2 | 1/0 | -48,581.26 | -1,897.60 | -47,496.36 | 0/0 | -49,393.96 |
| `failed_followthrough` | strict | 32 | -79,185.28 | -134,918.64 | -55,733.36 | 6 | 2 | 1/0 | -54,270.15 | -12,718.77 | -43,014.59 | 0/0 | -55,805.91 |
| `failed_thrust` | all | 45 | -177,490.10 | -182,227.36 | -4,737.26 | -1 | 0 | 1/0 | -750.06 | -21,641.01 | +16,903.75 | 1/3 | -23,601.87 |
| `failed_thrust` | early | 22 | -164,037.15 | -187,639.02 | -23,601.87 | 0 | 0 | 1/0 | -19,342.22 | -32,580.38 | +8,978.51 | 0/3 | -23,601.87 |
| `failed_thrust` | later | 23 | -13,452.95 | +5,411.66 | +18,864.61 | -1 | 0 | 0/0 | +18,592.16 | +10,939.37 | +7,925.24 | 1/0 | +0.00 |
| `failed_thrust` | strict | 32 | -79,185.28 | -81,038.51 | -1,853.23 | -1 | 0 | 1/0 | +1,494.14 | -20,073.66 | +18,220.43 | 1/2 | -20,717.84 |
| `premium_refusal` | all | 45 | -177,490.10 | -178,444.78 | -954.68 | 0 | 0 | 0/0 | -567.75 | -2,140.75 | +1,186.07 | 0/1 | -954.68 |
| `premium_refusal` | early | 22 | -164,037.15 | -164,991.83 | -954.68 | 0 | 0 | 0/0 | -567.75 | -2,140.75 | +1,186.07 | 0/1 | -954.68 |
| `premium_refusal` | later | 23 | -13,452.95 | -13,452.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -79,185.28 | -79,185.28 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -177,490.10 | -177,490.10 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -164,037.15 | -164,037.15 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -13,452.95 | -13,452.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -79,185.28 | -79,185.28 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -177,490.10 | -190,663.77 | -13,173.67 | -1 | 0 | 0/0 | -9,938.80 | -18,284.10 | +5,110.43 | 1/7 | -16,523.36 |
| `trend_conflict` | early | 22 | -164,037.15 | -167,837.88 | -3,800.73 | -1 | 0 | 0/0 | -2,057.35 | -7,156.70 | +3,355.97 | 1/3 | -7,150.42 |
| `trend_conflict` | later | 23 | -13,452.95 | -22,825.89 | -9,372.94 | 0 | 0 | 0/0 | -7,881.45 | -11,127.40 | +1,754.46 | 0/4 | -9,372.94 |
| `trend_conflict` | strict | 32 | -79,185.28 | -88,558.22 | -9,372.94 | 0 | 0 | 0/0 | -7,881.45 | -11,127.40 | +1,754.46 | 0/4 | -9,372.94 |
| `unconfirmed_recovery` | all | 45 | -177,490.10 | -168,363.74 | +9,126.36 | -1 | 0 | 0/0 | +9,490.11 | +13,620.82 | -4,494.46 | 1/1 | -1,335.43 |
| `unconfirmed_recovery` | early | 22 | -164,037.15 | -153,575.36 | +10,461.79 | -1 | 0 | 0/0 | +10,296.37 | +14,956.25 | -4,494.46 | 1/0 | +0.00 |
| `unconfirmed_recovery` | later | 23 | -13,452.95 | -14,788.38 | -1,335.43 | 0 | 0 | 0/0 | -806.26 | -1,335.43 | +0.00 | 0/1 | -1,335.43 |
| `unconfirmed_recovery` | strict | 32 | -79,185.28 | -70,058.92 | +9,126.36 | -1 | 0 | 0/0 | +9,490.11 | +13,620.82 | -4,494.46 | 1/1 | -1,335.43 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `74` across `4` active days
- Trades with positive `peak_pts > 0` that ended negative: **`32`** (of which `≥+5%`: **`8`**, `≥+10%`: **`4`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`4`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 17 | -26,858.00 | +20,549.75 | pnl_rs(gross) |
| 2026-12-22 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 23 | -56,517.50 | +6,717.75 | pnl_rs(gross) |

### 2026-12-28 Trades (23 closes, day close `-56,517.50`, closed peak `+6,717.75`, metric `pnl_rs(gross)`)
- 09:16:03→09:16:42 `NIFTY|OPT|2026-12-29|25300|PE` 114.05→113.25 | peak `+14.55 pts (+12.8%)` worst `-4.049999999999997` | `COUNCIL BE_LOCK` | **-676.00**
- 09:26:30→09:33:24 `NIFTY|OPT|2026-12-29|25300|PE` 114.90→123.65 | peak `+19.95 pts (+17.4%)` worst `-4.75` | `COUNCIL STALL_LOCK` | **+7,393.75**
- 09:36:46→09:41:14 `NIFTY|OPT|2026-12-29|25300|PE` 113.70→111.95 | peak `+17.30 pts (+15.2%)` worst `-13.700000000000003` | `COUNCIL BE_LOCK` | **-1,592.50**
- 09:42:16→09:47:31 `NIFTY|OPT|2026-12-29|25200|CE` 118.85→119.70 | peak `+19.20 pts (+16.2%)` worst `-4.75` | `COUNCIL BE_LOCK` | **+718.25**
- 09:52:21→09:54:16 `NIFTY|OPT|2026-12-29|25250|CE` 97.50→82.60 | peak `+4.35 pts (+4.5%)` worst `-15.450000000000003` | `COUNCIL SL` | **-15,496.00**
- 09:57:08→10:03:10 `NIFTY|OPT|2026-12-29|25250|PE` 90.65→93.40 | peak `+11.35 pts (+12.5%)` worst `-2.8500000000000085` | `COUNCIL BE_LOCK` | **+2,681.25**
- 10:07:48→10:14:53 `NIFTY|OPT|2026-12-29|25250|PE` 101.70→86.35 | peak `+1.30 pts (+1.3%)` worst `-15.400000000000006` | `COUNCIL SL` | **-13,968.50**
- 10:21:57→10:28:12 `NIFTY|OPT|2026-12-29|25400|PE` 111.50→113.80 | peak `+10.50 pts (+9.4%)` worst `-11.549999999999997` | `COUNCIL BE_LOCK` | **+1,495.00**
- 10:34:14→10:44:53 `NIFTY|OPT|2026-12-29|25400|PE` 105.70→91.95 | peak `+2.50 pts (+2.4%)` worst `-16.0` | `COUNCIL SL` | **-9,831.25**
- 10:46:56→10:51:26 `NIFTY|OPT|2026-12-29|25400|PE` 96.25→81.40 | peak `+0.15 pts (+0.2%)` worst `-15.099999999999994` | `COUNCIL SL` | **-10,617.75**
- 10:58:11→11:39:42 `NIFTY|OPT|2026-12-29|25350|CE` 109.35→92.70 | peak `+7.65 pts (+7.0%)` worst `-16.799999999999997` | `COUNCIL SL` | **-8,658.00**
- 11:42:54→11:58:57 `NIFTY|OPT|2026-12-29|25350|CE` 91.40→77.00 | peak `+2.45 pts (+2.7%)` worst `-14.400000000000006` | `COUNCIL SL` | **-7,488.00**
- 12:01:40→12:15:36 `NIFTY|OPT|2026-12-29|25400|PE` 105.95→147.70 | peak `+64.55 pts (+60.9%)` worst `-1.2000000000000028` | `COUNCIL GIVEBACK` | **+16,282.50**
- 12:16:55→12:21:14 `NIFTY|OPT|2026-12-29|25250|CE` 106.55→108.60 | peak `+11.95 pts (+11.2%)` worst `-2.5` | `COUNCIL BE_LOCK` | **+1,066.00**
- 12:22:16→12:31:28 `NIFTY|OPT|2026-12-29|25350|PE` 110.05→93.45 | peak `+3.75 pts (+3.4%)` worst `-16.599999999999994` | `COUNCIL SL` | **-8,632.00**
- ... (8 more trades on 28 Dec omitted for dossier brevity)
