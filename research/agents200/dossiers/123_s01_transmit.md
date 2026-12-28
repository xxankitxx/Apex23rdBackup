# Agent 123 Evidence Dossier — `s01_transmit`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Stock futures transmission
- **Code pointer**: `apex/engine/gen3.py Gen3.update and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: Single-stock futures, constituent cash and the index are compared for transmission. Signal key s01_trans.
- **Prior candidate hypothesis (treat as unverified)**: Align futures and cash by exchange update time before estimating the lead. Keep the original estimate when timing metadata is absent. | Risk: Tighter synchronization can reduce coverage. | Check: Reject if the apparent lead disappears after alignment or paid outcomes fail to improve.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `237 of 411`, losing days `22 of 30`, avg `-0.65`, ex-best2 `-0.71`, cause: lost 57.7 % of 411; sold on "gap reversed" 216 times at -1.27 %; its idea adds nothing (-0.13 % before costs), prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -68,815.28 | +89,804.00 | +158,619.28 | -1,529.23 | -2,576.95 | 16/28/1 | -180,622.90 | -84,877.02 | 559 (274/283/2, 50.6%) | 0 | 0/0 | 2026-11-23 (+73,214.55) / 2026-12-22 (-51,723.03) |
| Early 22d (≤20 Nov) | 22 | -83,070.12 | -10,354.50 | +72,715.62 | -3,775.91 | -4,066.32 | 6/16/0 | -131,928.02 | -84,877.02 | 266 (122/142/2, 53.4%) | 0 | 0/0 | 2026-10-27 (+38,593.07) / 2026-10-26 (-19,422.19) |
| Later 23d (≥23 Nov) | 23 | +14,254.84 | +100,158.50 | +85,903.66 | +619.78 | -1,863.83 | 10/12/1 | -84,596.13 | -70,597.61 | 293 (152/141/0, 48.1%) | 0 | 0/0 | 2026-11-23 (+73,214.55) / 2026-12-22 (-51,723.03) |
| 21–24 Dec | 4 | -46,227.50 | -34,589.75 | +11,637.75 | -11,556.88 | -824.54 | 2/2/0 | -54,231.48 | -54,231.48 | 43 (21/22/0, 51.2%) | 0 | 0/0 | 2026-12-21 (+7,144.61) / 2026-12-22 (-51,723.03) |
| Strict whole | 32 | -51,626.02 | +60,872.50 | +112,498.52 | -1,613.31 | -2,542.70 | 11/20/1 | -150,476.99 | -70,597.61 | 393 (186/206/1, 52.4%) | 0 | 0/0 | 2026-11-23 (+73,214.55) / 2026-12-22 (-51,723.03) |
- Defective 19 Oct (excluded above): `-34,792.60`, closes `7`
- Stale exits: `0`, gap trades: `8`; fill-basis counts: `{'source/source': 559}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+89,804.00` → after-fee `-68,815.28` (fees `+158,619.28`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-1,529.23` vs `conductor` `-6,397.59`, vs `futures_only` `-4,620.41`, vs `random_entry` `+2,337.84`
- Daily Pearson corr: vs `conductor` `0.275`, vs `futures_only` `0.435`, vs `random_entry` `-0.348`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TARGET` | 146 | 96.6% | +594,384.17 | +4,071.12 | +42,612.58 |
| `STOP` | 53 | 0.0% | -302,748.56 | -5,712.24 | +14,701.06 |
| `HOLD-LIMIT` | 33 | 48.5% | -12,471.68 | -377.93 | +9,345.18 |
| `REVERSAL (stock futures now -3.6 pts the other way)` | 21 | 19.0% | -34,323.51 | -1,634.45 | +5,850.26 |
| `REVERSAL (stock futures now +4.0 pts the other way)` | 15 | 40.0% | -11,634.13 | -775.61 | +4,695.38 |
| `REVERSAL (stock futures now +3.6 pts the other way)` | 15 | 33.3% | -20,789.52 | -1,385.97 | +4,386.77 |
| `REVERSAL (stock futures now +3.8 pts the other way)` | 14 | 50.0% | -6,080.06 | -434.29 | +4,078.06 |
| `REVERSAL (stock futures now +3.7 pts the other way)` | 13 | 7.7% | -17,018.93 | -1,309.15 | +3,762.18 |
| `REVERSAL (stock futures now -4.0 pts the other way)` | 10 | 40.0% | +3,094.36 | +309.44 | +2,742.64 |
| `REVERSAL (stock futures now +3.9 pts the other way)` | 9 | 33.3% | -9,148.58 | -1,016.51 | +2,612.83 |
| `REVERSAL (stock futures now -3.7 pts the other way)` | 9 | 44.4% | +7,942.09 | +882.45 | +2,610.66 |
| `REVERSAL (stock futures now -3.5 pts the other way)` | 9 | 33.3% | -11,472.99 | -1,274.78 | +2,613.49 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `COMPRESSION` | 38 | 128 | 51/77 | -57,353.89 | -65,099.78 | 0 | -50,868.98 |
| `DIRECTIONAL` | 40 | 126 | 48/78 | -43,691.94 | -65,901.25 | 0 | -37,594.61 |
| `RANGE` | 36 | 116 | 52/64 | -17,074.07 | -35,244.75 | 0 | -22,497.64 |
| `UNCERTAIN` | 33 | 73 | 31/42 | -58,471.96 | -63,708.99 | 0 | -29,814.54 |
| `EXHAUSTION` | 29 | 65 | 33/32 | +3,175.07 | -4,172.27 | 0 | +11,520.53 |
| `WARMING` | 22 | 35 | 9/26 | -36,374.82 | -42,100.05 | 0 | -23,899.26 |
| `BREAKOUT` | 16 | 16 | 7/9 | +1,901.78 | -13,078.08 | 0 | -8,420.19 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 284t, 42%W, -37,234.72, `PE`: 275t, 48%W, -31,580.56
- **Month**: `2026-10`: 92t, 45%W, -10,524.81 (fees +25,032.81), `2026-11`: 268t, 45%W, -12,809.01 (fees +78,680.01), `2026-12`: 199t, 46%W, -45,481.46 (fees +54,906.46)
- **Entry IST**: `09:15-09:44`: 166t, 43%W, -12,073.21, `09:45-10:29`: 152t, 51%W, -6,433.62, `10:30-11:59`: 100t, 44%W, -13,600.90, `12:00-13:59`: 76t, 42%W, -44,129.01, `14:00-14:59`: 41t, 39%W, +19,706.97, `15:00+`: 24t, 46%W, -12,285.51
- **Hold sec**: `<30s`: 266t, 46%W, -9,112.25, `30-119s`: 259t, 44%W, -50,260.42, `120-599s`: 34t, 50%W, -9,442.61

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26100PE` 17.0s `TARGET` `+21,349.70`; 2026-11-23 `25400CE` 67.9s `REVERSAL (stock futures now -3.7 pts the other way)` `+17,262.21`; 2026-11-23 `25650PE` 62.7s `TARGET` `+15,933.21`; 2026-12-01 `25850CE` 63.3s `TARGET` `+15,709.78`; 2026-11-23 `25750PE` 10.0s `TARGET` `+13,990.20`
**Losers**: 2026-11-23 `25700PE` 16.0s `STOP` `-14,589.89`; 2026-12-01 `26150PE` 7.5s `STOP` `-14,587.18`; 2026-11-09 `25100PE` 41.2s `STOP` `-14,211.94`; 2026-11-23 `25750PE` 64.0s `STOP` `-14,102.59`; 2026-11-23 `25750PE` 40.0s `STOP` `-13,169.09`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -207,889.83 | -210,451.15 | -2,561.32 | 0 | 0 | 0/0 | -2,326.24 | -2,465.26 | -96.06 | 0/0 | -3,099.78 |
| `failed_followthrough` | early | 22 | -134,814.43 | -136,817.82 | -2,003.39 | 0 | 0 | 0/0 | -1,769.70 | -1,907.33 | -96.06 | 0/0 | -2,003.39 |
| `failed_followthrough` | later | 23 | -73,075.40 | -73,633.33 | -557.93 | 0 | 0 | 0/0 | -556.54 | -557.93 | +0.00 | 0/0 | -1,096.39 |
| `failed_followthrough` | strict | 32 | -161,574.69 | -162,132.62 | -557.93 | 0 | 0 | 0/0 | -556.54 | -557.93 | +0.00 | 0/0 | -1,096.39 |
| `failed_thrust` | all | 45 | -207,889.83 | -209,502.81 | -1,612.98 | -22 | 2 | 0/0 | +16,294.35 | -345.68 | -1,267.30 | 22/14 | -7,247.47 |
| `failed_thrust` | early | 22 | -134,814.43 | -117,022.73 | +17,791.70 | -13 | 0 | 0/0 | +25,273.01 | +18,421.27 | -629.57 | 13/4 | +12,157.21 |
| `failed_thrust` | later | 23 | -73,075.40 | -92,480.08 | -19,404.68 | -9 | 2 | 0/0 | -8,978.66 | -18,766.95 | -637.73 | 9/10 | -22,581.87 |
| `failed_thrust` | strict | 32 | -161,574.69 | -164,144.22 | -2,569.53 | -15 | 1 | 0/0 | +10,264.93 | -2,245.59 | -323.94 | 15/10 | -8,204.02 |
| `premium_refusal` | all | 45 | -207,889.83 | -207,889.83 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | -134,814.43 | -134,814.43 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -73,075.40 | -73,075.40 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -161,574.69 | -161,574.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -207,889.83 | -207,967.97 | -78.14 | 0 | 0 | 0/0 | +410.90 | -78.14 | +0.00 | 0/1 | -78.14 |
| `spread_toll` | early | 22 | -134,814.43 | -134,892.57 | -78.14 | 0 | 0 | 0/0 | +410.90 | -78.14 | +0.00 | 0/1 | -78.14 |
| `spread_toll` | later | 23 | -73,075.40 | -73,075.40 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -161,574.69 | -161,574.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -207,889.83 | -189,423.48 | +18,466.35 | -29 | 3 | 0/0 | +37,655.19 | +21,857.11 | -3,390.76 | 29/13 | +8,855.90 |
| `trend_conflict` | early | 22 | -134,814.43 | -138,682.92 | -3,868.49 | -9 | 2 | 0/0 | +2,116.64 | -2,707.38 | -1,161.11 | 9/4 | -6,493.04 |
| `trend_conflict` | later | 23 | -73,075.40 | -50,740.56 | +22,334.84 | -20 | 1 | 0/0 | +35,538.55 | +24,564.49 | -2,229.65 | 20/9 | +12,724.39 |
| `trend_conflict` | strict | 32 | -161,574.69 | -146,722.42 | +14,852.27 | -25 | 3 | 0/0 | +31,228.67 | +17,513.47 | -2,661.20 | 25/11 | +5,241.82 |
| `unconfirmed_recovery` | all | 45 | -207,889.83 | -196,028.34 | +11,861.49 | -39 | 0 | 0/0 | +42,638.51 | +7,062.34 | +4,799.15 | 39/26 | +4,898.12 |
| `unconfirmed_recovery` | early | 22 | -134,814.43 | -134,283.85 | +530.58 | -19 | 0 | 0/0 | +14,755.17 | -2,429.62 | +2,960.20 | 19/10 | -5,296.98 |
| `unconfirmed_recovery` | later | 23 | -73,075.40 | -61,744.49 | +11,330.91 | -20 | 0 | 0/0 | +27,883.34 | +9,491.96 | +1,838.95 | 20/16 | +4,367.54 |
| `unconfirmed_recovery` | strict | 32 | -161,574.69 | -146,139.79 | +15,434.90 | -30 | 0 | 0/0 | +37,749.25 | +12,703.16 | +2,731.74 | 30/18 | +8,471.53 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `243` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`99`** (of which `≥+5%`: **`1`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`9`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 10 | -1,319.50 | +1,183.00 | pnl_rs(gross) |
| 2026-12-17 | 25 | +29,396.25 | +37,947.00 | pnl_rs(gross) |
| 2026-12-18 | 15 | -1,491.75 | +2,314.00 | pnl_rs(gross) |
| 2026-12-21 | 6 | +8,466.25 | +8,466.25 | pnl_rs(gross) |
| 2026-12-22 | 9 | -49,416.25 | +5,850.00 | pnl_rs(gross) |
| 2026-12-23 | 16 | -1,400.75 | +546.00 | pnl_rs(gross) |
| 2026-12-24 | 13 | +4,722.25 | +15,476.50 | pnl_rs(gross) |
| 2026-12-28 | 20 | -7,413.25 | +4,940.00 | pnl_rs(gross) |

### 2026-12-28 Trades (20 closes, day close `-7,413.25`, closed peak `+4,940.00`, metric `pnl_rs(gross)`)
- 09:25:07→09:25:23 `NIFTY|OPT|2026-12-29|25300|PE` 123.25→111.75 | peak `+0.65 pts (+0.5%)` worst `-11.5` | `STOP` | **-8,970.00**
- 09:31:16→09:31:34 `NIFTY|OPT|2026-12-29|25150|CE` 136.30→143.15 | peak `+6.85 pts (+5.0%)` worst `-3.9000000000000057` | `REVERSAL (stock futures now -4.2 pts the other way)` | **+4,452.50**
- 09:32:43→09:33:01 `NIFTY|OPT|2026-12-29|25150|CE` 139.85→142.60 | peak `+4.25 pts (+3.0%)` worst `-1.5` | `REVERSAL (stock futures now -3.6 pts the other way)` | **+1,787.50**
- 09:34:32→09:35:26 `NIFTY|OPT|2026-12-29|25150|CE` 149.15→160.95 | peak `+11.80 pts (+7.9%)` worst `-2.1500000000000057` | `TARGET` | **+7,670.00**
- 09:38:04→09:38:22 `NIFTY|OPT|2026-12-29|25200|CE` 128.40→119.55 | peak `+0.50 pts (+0.4%)` worst `-9.450000000000003` | `STOP` | **-6,903.00**
- 09:56:47→09:56:57 `NIFTY|OPT|2026-12-29|25150|CE` 136.70→135.75 | peak `+1.00 pts (+0.7%)` worst `-1.0999999999999943` | `REVERSAL (stock futures now -3.9 pts the other way)` | **-679.25**
- 10:05:41→10:06:01 `NIFTY|OPT|2026-12-29|25150|CE` 116.70→113.60 | peak `+0.10 pts (+0.1%)` worst `-3.1000000000000085` | `REVERSAL (stock futures now -4.2 pts the other way)` | **-2,418.00**
- 10:07:17→10:07:46 `NIFTY|OPT|2026-12-29|25150|CE` 119.65→117.00 | peak `+0.00 pts (+0.0%)` worst `-3.200000000000003` | `REVERSAL (stock futures now -3.8 pts the other way)` | **-2,067.00**
- 10:17:43→10:17:56 `NIFTY|OPT|2026-12-29|25400|PE` 138.05→136.05 | peak `+0.00 pts (+0.0%)` worst `-6.700000000000017` | `REVERSAL (stock futures now +9.9 pts the other way)` | **-1,300.00**
- 10:23:12→10:23:30 `NIFTY|OPT|2026-12-29|25450|PE` 140.45→139.70 | peak `+2.65 pts (+1.9%)` worst `-1.9499999999999886` | `REVERSAL (stock futures now +5.4 pts the other way)` | **-487.50**
- 10:25:22→10:25:45 `NIFTY|OPT|2026-12-29|25450|PE` 145.30→149.25 | peak `+4.65 pts (+3.2%)` worst `-0.5500000000000114` | `REVERSAL (stock futures now +3.7 pts the other way)` | **+2,310.75**
- 10:39:25→10:39:57 `NIFTY|OPT|2026-12-29|25300|CE` 120.95→118.40 | peak `+0.00 pts (+0.0%)` worst `-5.75` | `REVERSAL (stock futures now -4.3 pts the other way)` | **-1,823.25**
- 10:43:48→10:44:05 `NIFTY|OPT|2026-12-29|25450|PE` 123.90→125.55 | peak `+2.25 pts (+1.8%)` worst `-0.5500000000000114` | `REVERSAL (stock futures now +4.6 pts the other way)` | **+1,179.75**
- 10:54:59→10:55:52 `NIFTY|OPT|2026-12-29|25450|PE` 111.85→110.35 | peak `+0.00 pts (+0.0%)` worst `-3.6499999999999915` | `REVERSAL (stock futures now +5.0 pts the other way)` | **-1,170.00**
- 10:59:08→11:01:09 `NIFTY|OPT|2026-12-29|25300|CE` 142.75→148.80 | peak `+8.45 pts (+5.9%)` worst `-1.4000000000000057` | `HOLD-LIMIT` | **+3,539.25**
- ... (5 more trades on 28 Dec omitted for dossier brevity)
