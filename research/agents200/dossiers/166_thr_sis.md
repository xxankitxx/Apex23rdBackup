# Agent 166 Evidence Dossier — `thr_sis`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Sister index thrust
- **Code pointer**: `apex/engine/council/thr_d1.py sister_thrust and SisStrategy`
- **Exact mechanic (Doc 209/choices)**: A day-before-expiry thrust from Bank Nifty and FINNIFTY supplies the entry.
- **Prior candidate hypothesis (treat as unverified)**: Remove the overlapping financial-stock contribution from the second confirmation and retain its residual direction. | Risk: The real lead may be in the shared component. | Check: Reject if independent confirmation adds no net over the common-bank component alone.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `51 of 95`, losing days `5 of 6`, avg `-2.54`, ex-best2 `-4.02`, cause: signal has no information: 16 trades a day, half of them stopped or trailed out at a loss, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +114,058.01 | +160,465.50 | +46,407.49 | +2,534.62 | +0.00 | 2/6/37 | -268,505.02 | -268,316.09 | 150 (89/61/0, 40.7%) | 0 | 0/0 | 2026-10-26 (+382,374.10) / 2026-11-20 (-66,198.25) |
| Early 22d (≤20 Nov) | 22 | +208,462.33 | +243,070.75 | +34,608.42 | +9,475.56 | +0.00 | 1/4/17 | -173,911.77 | -173,911.77 | 99 (59/40/0, 40.4%) | 0 | 0/0 | 2026-10-26 (+382,374.10) / 2026-11-20 (-66,198.25) |
| Later 23d (≥23 Nov) | 23 | -94,404.32 | -82,605.25 | +11,799.07 | -4,104.54 | +0.00 | 1/2/20 | -94,593.25 | -94,593.25 | 51 (30/21/0, 41.2%) | 0 | 0/0 | 2026-12-07 (+188.93) / 2026-12-14 (-51,812.71) |
| 21–24 Dec | 4 | -42,780.54 | -39,013.00 | +3,767.54 | -10,695.14 | +0.00 | 0/1/3 | -42,780.54 | -42,780.54 | 16 (8/8/0, 50.0%) | 0 | 0/0 | 2026-12-22 (+0.00) / 2026-12-21 (-42,780.54) |
| Strict whole | 32 | -211,856.86 | -192,244.00 | +19,612.86 | -6,620.53 | +0.00 | 1/4/27 | -212,045.79 | -211,856.86 | 90 (49/41/0, 45.6%) | 0 | 0/0 | 2026-12-07 (+188.93) / 2026-11-20 (-66,198.25) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'source/source': 150}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+160,465.50` → after-fee `+114,058.01` (fees `+46,407.49`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+2,534.62` vs `conductor` `-2,333.74`, vs `futures_only` `-556.56`, vs `random_entry` `+6,401.69`
- Daily Pearson corr: vs `conductor` `-0.104`, vs `futures_only` `-0.070`, vs `random_entry` `0.169`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL STALL_LOCK` | 45 | 100.0% | +338,270.00 | +7,517.11 | +14,176.25 |
| `COUNCIL BE_LOCK` | 36 | 91.7% | +49,721.22 | +1,381.15 | +14,758.78 |
| `COUNCIL SL` | 36 | 0.0% | -452,264.46 | -12,562.90 | +7,654.71 |
| `COUNCIL FWD_TRAIL` | 22 | 4.5% | -107,833.29 | -4,901.51 | +5,734.54 |
| `COUNCIL RAMP_LOCK` | 9 | 100.0% | +268,052.52 | +29,783.61 | +3,627.98 |
| `TIME (council forced flat)` | 1 | 0.0% | -7,649.29 | -7,649.29 | +213.29 |
| `COUNCIL GIVEBACK` | 1 | 100.0% | +25,761.31 | +25,761.31 | +241.94 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 8 | 38 | 21/17 | -79,439.90 | -112,103.39 | 1 | -74,826.91 |
| `COMPRESSION` | 8 | 32 | 23/9 | +141,624.63 | -7,607.64 | 3 | -14,721.18 |
| `UNCERTAIN` | 8 | 27 | 13/14 | -31,155.25 | -63,042.82 | 1 | -61,764.32 |
| `DIRECTIONAL` | 7 | 24 | 14/10 | -30,650.37 | -53,839.19 | 1 | -24,464.75 |
| `WARMING` | 8 | 19 | 11/8 | +90,245.50 | -45,244.58 | 3 | -43,017.88 |
| `EXHAUSTION` | 6 | 8 | 6/2 | -3,299.53 | -6,498.47 | 0 | +2,977.67 |
| `BREAKOUT` | 2 | 2 | 1/1 | -4,747.17 | -8,117.07 | 0 | +3,369.90 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 72t, 64%W, +174,099.79, `PE`: 78t, 55%W, -60,041.78
- **Month**: `2026-10`: 24t, 88%W, +382,374.10 (fees +19,023.65), `2026-11`: 75t, 51%W, -173,911.77 (fees +15,584.77), `2026-12`: 51t, 59%W, -94,404.32 (fees +11,799.07)
- **Entry IST**: `09:15-09:44`: 23t, 57%W, -64,288.94, `09:45-10:29`: 20t, 45%W, +51,682.75, `10:30-11:59`: 38t, 68%W, +64,446.33, `12:00-13:59`: 45t, 64%W, +86,912.61, `14:00-14:59`: 24t, 50%W, -24,694.74
- **Hold sec**: `<30s`: 1t, 0%W, -9,946.37, `30-119s`: 8t, 25%W, -67,759.27, `120-599s`: 77t, 61%W, -54,661.27, `600-1799s`: 55t, 69%W, +292,612.32, `>=1800s`: 9t, 22%W, -46,187.40

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-26 `22500CE` 689.0s `COUNCIL FWD_TRAIL` `+118,192.57`; 2026-10-26 `22700CE` 799.0s `COUNCIL RAMP_LOCK` `+95,162.10`; 2026-10-26 `22800PE` 382.0s `COUNCIL RAMP_LOCK` `+46,698.23`; 2026-10-26 `22700PE` 1421.0s `COUNCIL STALL_LOCK` `+44,104.93`; 2026-10-26 `22650PE` 248.0s `COUNCIL STALL_LOCK` `+25,853.11`
**Losers**: 2026-10-26 `22700PE` 1288.0s `COUNCIL FWD_TRAIL` `-42,069.78`; 2026-10-26 `22700PE` 243.0s `COUNCIL FWD_TRAIL` `-32,785.01`; 2026-12-14 `25900CE` 418.0s `COUNCIL SL` `-16,864.37`; 2026-12-21 `25600CE` 399.0s `COUNCIL SL` `-16,822.53`; 2026-11-02 `23300PE` 768.0s `COUNCIL SL` `-16,650.74`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +82,577.91 | +18,565.13 | -64,012.78 | 6 | -1 | 1/0 | -64,138.02 | +49,211.06 | -113,223.84 | 0/0 | -87,001.48 |
| `failed_followthrough` | early | 22 | +180,273.95 | +67,043.74 | -113,230.21 | 6 | 0 | 1/0 | -111,355.26 | +21,240.12 | -134,470.33 | 0/0 | -122,138.38 |
| `failed_followthrough` | later | 23 | -97,696.04 | -48,478.61 | +49,217.43 | 0 | -1 | 0/0 | +47,217.24 | +27,970.94 | +21,246.49 | 0/0 | +26,228.73 |
| `failed_followthrough` | strict | 32 | -212,447.47 | -157,822.09 | +54,625.38 | 2 | -1 | 0/0 | +52,749.82 | +35,937.61 | +18,687.77 | 0/0 | +31,636.68 |
| `failed_thrust` | all | 45 | +82,577.91 | +80,504.64 | -2,073.27 | -3 | 0 | 1/0 | +2,316.01 | -5,587.97 | +3,514.70 | 3/4 | -12,776.66 |
| `failed_thrust` | early | 22 | +180,273.95 | +170,865.63 | -9,408.32 | -2 | 0 | 1/0 | -5,276.09 | -14,250.06 | +4,841.74 | 2/3 | -20,111.71 |
| `failed_thrust` | later | 23 | -97,696.04 | -90,360.99 | +7,335.05 | -1 | 0 | 0/0 | +7,592.10 | +8,662.09 | -1,327.04 | 1/1 | +0.00 |
| `failed_thrust` | strict | 32 | -212,447.47 | -209,886.09 | +2,561.38 | -3 | 0 | 1/0 | +4,198.51 | -1,965.47 | +4,526.85 | 3/2 | -8,142.01 |
| `premium_refusal` | all | 45 | +82,577.91 | +82,577.91 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | +180,273.95 | +180,273.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -97,696.04 | -97,696.04 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -212,447.47 | -212,447.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +82,577.91 | +82,577.91 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +180,273.95 | +180,273.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -97,696.04 | -97,696.04 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -212,447.47 | -212,447.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +82,577.91 | +72,367.40 | -10,210.51 | -3 | 0 | 1/0 | -5,767.90 | -23,605.57 | +13,395.06 | 3/7 | -18,327.58 |
| `trend_conflict` | early | 22 | +180,273.95 | +168,306.42 | -11,967.53 | -2 | 0 | 1/0 | -8,873.36 | -23,299.61 | +11,332.08 | 2/4 | -20,084.60 |
| `trend_conflict` | later | 23 | -97,696.04 | -95,939.02 | +1,757.02 | -1 | 0 | 0/0 | +3,105.46 | -305.96 | +2,062.98 | 1/3 | +0.00 |
| `trend_conflict` | strict | 32 | -212,447.47 | -227,864.05 | -15,416.58 | -1 | 0 | 1/0 | -12,486.99 | -28,043.48 | +12,626.90 | 1/5 | -17,173.60 |
| `unconfirmed_recovery` | all | 45 | +82,577.91 | +76,891.99 | -5,685.92 | 0 | 0 | 0/0 | -4,363.25 | -7,932.72 | +2,246.80 | 0/2 | -5,685.92 |
| `unconfirmed_recovery` | early | 22 | +180,273.95 | +176,846.97 | -3,426.98 | 0 | 0 | 0/0 | -2,781.63 | -3,719.38 | +292.40 | 0/1 | -3,426.98 |
| `unconfirmed_recovery` | later | 23 | -97,696.04 | -99,954.98 | -2,258.94 | 0 | 0 | 0/0 | -1,581.62 | -4,213.34 | +1,954.40 | 0/1 | -2,258.94 |
| `unconfirmed_recovery` | strict | 32 | -212,447.47 | -214,706.41 | -2,258.94 | 0 | 0 | 0/0 | -1,581.62 | -4,213.34 | +1,954.40 | 0/1 | -2,258.94 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `75` across `4` active days
- Trades with positive `peak_pts > 0` that ended negative: **`29`** (of which `≥+5%`: **`7`**, `≥+10%`: **`1`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`4`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 16 | -44,820.75 | +6,721.00 | pnl_rs(gross) |
| 2026-12-22 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 24 | -21,050.25 | +55,857.75 | pnl_rs(gross) |

### 2026-12-28 Trades (24 closes, day close `-21,050.25`, closed peak `+55,857.75`, metric `pnl_rs(gross)`)
- 09:16:02→09:16:42 `NIFTY|OPT|2026-12-29|25300|PE` 111.25→113.25 | peak `+17.35 pts (+15.6%)` worst `-1.25` | `COUNCIL BE_LOCK` | **+1,690.00**
- 09:20:26→09:26:13 `NIFTY|OPT|2026-12-29|25200|CE` 119.55→117.85 | peak `+11.15 pts (+9.3%)` worst `-11.75` | `COUNCIL BE_LOCK` | **-1,436.50**
- 09:31:45→09:36:44 `NIFTY|OPT|2026-12-29|25200|CE` 116.10→118.20 | peak `+13.25 pts (+11.4%)` worst `-8.649999999999991` | `COUNCIL BE_LOCK` | **+1,774.50**
- 09:42:23→09:47:29 `NIFTY|OPT|2026-12-29|25200|CE` 119.55→121.85 | peak `+18.50 pts (+15.5%)` worst `-5.450000000000003` | `COUNCIL BE_LOCK` | **+1,943.50**
- 09:53:12→09:54:23 `NIFTY|OPT|2026-12-29|25250|CE` 95.95→82.80 | peak `+1.20 pts (+1.3%)` worst `-14.350000000000009` | `COUNCIL SL` | **-13,676.00**
- 09:58:23→10:08:03 `NIFTY|OPT|2026-12-29|25250|PE` 94.75→100.85 | peak `+12.25 pts (+12.9%)` worst `-3.700000000000003` | `COUNCIL STALL_LOCK` | **+5,551.00**
- 10:10:20→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 100.80→82.15 | peak `+2.20 pts (+2.2%)` worst `-18.64999999999999` | `COUNCIL SL` | **-16,971.50**
- 10:17:23→10:22:05 `NIFTY|OPT|2026-12-29|25250|CE` 97.15→138.45 | peak `+58.95 pts (+60.7%)` worst `-0.05000000000001137` | `COUNCIL GIVEBACK` | **+32,214.00**
- 10:29:02→10:34:03 `NIFTY|OPT|2026-12-29|25300|CE` 110.95→115.70 | peak `+12.85 pts (+11.6%)` worst `-5.150000000000006` | `COUNCIL STALL_LOCK` | **+4,631.25**
- 10:36:41→10:44:39 `NIFTY|OPT|2026-12-29|25400|PE` 106.45→90.45 | peak `+1.45 pts (+1.4%)` worst `-16.0` | `COUNCIL SL` | **-16,640.00**
- 10:46:49→10:51:30 `NIFTY|OPT|2026-12-29|25400|PE` 95.25→80.80 | peak `+1.20 pts (+1.3%)` worst `-15.25` | `COUNCIL SL` | **-15,028.00**
- 11:01:29→11:16:20 `NIFTY|OPT|2026-12-29|25450|PE` 103.70→108.70 | peak `+13.65 pts (+13.2%)` worst `-5.049999999999997` | `COUNCIL STALL_LOCK` | **+3,900.00**
- 11:27:21→11:46:25 `NIFTY|OPT|2026-12-29|25450|PE` 112.00→122.90 | peak `+18.95 pts (+16.9%)` worst `-12.5` | `COUNCIL STALL_LOCK` | **+8,502.00**
- 11:51:00→12:15:37 `NIFTY|OPT|2026-12-29|25400|PE` 92.45→146.75 | peak `+78.05 pts (+84.4%)` worst `-5.25` | `COUNCIL GIVEBACK` | **+56,472.00**
- 12:16:43→12:21:25 `NIFTY|OPT|2026-12-29|25250|CE` 103.85→105.90 | peak `+14.65 pts (+14.1%)` worst `-0.14999999999999147` | `COUNCIL BE_LOCK` | **+2,931.50**
- ... (9 more trades on 28 Dec omitted for dossier brevity)
