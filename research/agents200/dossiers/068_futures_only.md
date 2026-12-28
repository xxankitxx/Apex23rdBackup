# Agent 068 Evidence Dossier — `futures_only`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Futures control
- **Code pointer**: `apex/engine/paper.py evaluate_entry and _sync`
- **Exact mechanic (Doc 209/choices)**: An episode can pass with zero stock synchrony. A separate synchrony threshold applies at exit.
- **Prior candidate hypothesis (treat as unverified)**: Keep this control intact. Test an otherwise identical copy that resolves the first post-impulse futures pullback at the bid and ask midpoint before buying. | Risk: Entries may slip after a clean impulse. | Check: Reject if the copy loses net against this control on the same impulse IDs after including missed entries.
- **Doc 207/210 selected rule**: `unconfirmed_recovery` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `145 of 236`, losing days `17 of 30`, avg `+0.07`, ex-best2 `-0.35`, cause: costs; no knowledge of side; skips its partner's market check, prior label: `Fix later (not while the trend lead is counted)`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +139,103.06 | +257,780.25 | +118,677.19 | +3,091.18 | +907.14 | 24/20/1 | -120,762.81 | -114,873.39 | 430 (188/242/0, 56.3%) | 0 | 0/0 | 2026-12-08 (+140,565.38) / 2026-10-22 (-36,989.25) |
| Early 22d (≤20 Nov) | 22 | +1,010.09 | +62,556.00 | +61,545.91 | +45.91 | -333.15 | 11/11/0 | -137,508.07 | -114,873.39 | 236 (97/139/0, 58.9%) | 0 | 0/0 | 2026-10-27 (+119,300.49) / 2026-10-22 (-36,989.25) |
| Later 23d (≥23 Nov) | 23 | +138,092.97 | +195,224.25 | +57,131.28 | +6,004.04 | +1,988.29 | 13/9/1 | -32,085.15 | -69,642.56 | 194 (91/103/0, 53.1%) | 0 | 0/0 | 2026-12-08 (+140,565.38) / 2026-11-26 (-27,268.64) |
| 21–24 Dec | 4 | -10,049.25 | -3,835.00 | +6,214.25 | -2,512.31 | -3,784.01 | 2/2/0 | -37,344.96 | -37,344.96 | 23 (10/13/0, 56.5%) | 0 | 0/0 | 2026-12-24 (+21,856.55) / 2026-12-22 (-24,337.79) |
| Strict whole | 32 | +36,041.78 | +116,827.75 | +80,785.97 | +1,126.31 | -786.72 | 15/16/1 | -134,136.34 | -104,219.63 | 291 (126/165/0, 56.7%) | 0 | 0/0 | 2026-12-08 (+140,565.38) / 2026-10-22 (-36,989.25) |
- Defective 19 Oct (excluded above): `-35,009.79`, closes `15`
- Stale exits: `1`, gap trades: `17`; fill-basis counts: `{'source/source': 430}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+257,780.25` → after-fee `+139,103.06` (fees `+118,677.19`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+3,091.18` vs `conductor` `-1,777.18`, vs `futures_only` `+0.00`, vs `random_entry` `+6,958.25`
- Daily Pearson corr: vs `conductor` `0.268`, vs `futures_only` `1.000`, vs `random_entry` `-0.257`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 247 | 72.5% | +1,081,609.07 | +4,378.98 | +71,253.68 |
| `STOP` | 182 | 0.5% | -940,759.53 | -5,169.01 | +47,133.03 |
| `THESIS-VOID (synchrony flipped)` | 1 | 0.0% | -1,746.48 | -1,746.48 | +290.48 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 36 | 111 | 51/60 | +63,980.50 | +26,911.17 | 2 | -1,085.56 |
| `DIRECTIONAL` | 37 | 80 | 34/46 | +3,163.91 | -77,182.02 | 2 | -32,366.10 |
| `COMPRESSION` | 27 | 68 | 29/39 | +60,758.42 | +7,784.83 | 3 | +38,735.88 |
| `UNCERTAIN` | 32 | 68 | 30/38 | +51,379.27 | -17,840.93 | 1 | +13,761.21 |
| `EXHAUSTION` | 21 | 40 | 17/23 | +3,635.94 | -26,541.30 | 2 | +14,621.42 |
| `WARMING` | 18 | 29 | 9/20 | -41,588.56 | -59,436.29 | 0 | -12,001.50 |
| `BREAKOUT` | 15 | 26 | 12/14 | +28,219.84 | -13,304.83 | 2 | +41,818.14 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 240t, 42%W, +133,520.59, `PE`: 190t, 42%W, +5,582.47
- **Month**: `2026-10`: 130t, 38%W, +2,248.82 (fees +33,023.43), `2026-11`: 185t, 43%W, -3,455.88 (fees +51,880.88), `2026-12`: 115t, 44%W, +140,310.12 (fees +33,772.88)
- **Entry IST**: `09:15-09:44`: 100t, 41%W, +904.58, `09:45-10:29`: 118t, 41%W, +103,244.39, `10:30-11:59`: 76t, 38%W, -3,917.46, `12:00-13:59`: 100t, 41%W, -29,661.10, `14:00-14:59`: 30t, 67%W, +89,339.68, `15:00+`: 6t, 17%W, -20,807.03
- **Hold sec**: `<30s`: 58t, 7%W, -247,508.95, `30-119s`: 161t, 32%W, -255,984.77, `120-599s`: 190t, 56%W, +508,588.05, `600-1799s`: 21t, 81%W, +134,008.73

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22650CE` 316.9s `TRAIL` `+59,034.96`; 2026-12-01 `25900CE` 334.2s `TRAIL` `+52,037.63`; 2026-12-08 `26000CE` 348.7s `TRAIL` `+51,007.78`; 2026-11-09 `24900CE` 688.4s `TRAIL` `+33,577.00`; 2026-12-08 `26150PE` 290.4s `TRAIL` `+30,949.46`
**Losers**: 2026-11-23 `25400CE` 62.0s `STOP` `-28,419.15`; 2026-12-01 `25950CE` 43.1s `STOP` `-22,286.30`; 2026-10-27 `22650CE` 291.1s `STOP` `-16,225.74`; 2026-11-23 `25500PE` 108.0s `STOP` `-15,937.60`; 2026-12-22 `25500PE` 107.8s `STOP` `-13,993.18`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +169,549.32 | +184,212.80 | +14,663.48 | 1 | 0 | 0/0 | +14,465.91 | +8,073.74 | +6,589.74 | 0/0 | +3,260.38 |
| `failed_followthrough` | early | 22 | +24,618.23 | +36,717.96 | +12,099.73 | 1 | 0 | 0/0 | +11,864.98 | +6,247.50 | +5,852.23 | 0/0 | +696.63 |
| `failed_followthrough` | later | 22 | +144,931.09 | +147,494.84 | +2,563.75 | 0 | 0 | 0/0 | +2,600.93 | +1,826.24 | +737.51 | 0/0 | -430.24 |
| `failed_followthrough` | strict | 31 | +63,483.49 | +65,619.06 | +2,135.57 | 0 | 0 | 0/0 | +2,173.82 | +1,398.06 | +737.51 | 0/0 | -858.42 |
| `failed_thrust` | all | 44 | +169,549.32 | +176,493.86 | +6,944.54 | -2 | 0 | 0/0 | +7,001.18 | +8,624.09 | -1,679.55 | 2/0 | +0.00 |
| `failed_thrust` | early | 22 | +24,618.23 | +31,562.77 | +6,944.54 | -2 | 0 | 0/0 | +7,001.18 | +8,624.09 | -1,679.55 | 2/0 | +0.00 |
| `failed_thrust` | later | 22 | +144,931.09 | +144,931.09 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | strict | 31 | +63,483.49 | +63,483.49 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | all | 44 | +169,549.32 | +171,730.28 | +2,180.96 | -1 | 0 | 0/0 | +3,109.05 | -683.87 | +2,864.83 | 1/1 | -8,665.18 |
| `premium_refusal` | early | 22 | +24,618.23 | +35,464.37 | +10,846.14 | -1 | 0 | 0/0 | +10,813.30 | +6,047.61 | +4,798.53 | 1/0 | +0.00 |
| `premium_refusal` | later | 22 | +144,931.09 | +136,265.91 | -8,665.18 | 0 | 0 | 0/0 | -7,704.25 | -6,731.48 | -1,933.70 | 0/1 | -8,665.18 |
| `premium_refusal` | strict | 31 | +63,483.49 | +54,818.31 | -8,665.18 | 0 | 0 | 0/0 | -7,704.25 | -6,731.48 | -1,933.70 | 0/1 | -8,665.18 |
| `spread_toll` | all | 44 | +169,549.32 | +169,549.32 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +24,618.23 | +24,618.23 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | +144,931.09 | +144,931.09 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +63,483.49 | +63,483.49 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +169,549.32 | +97,625.41 | -71,923.91 | -26 | 2 | 2/0 | -46,808.28 | -67,750.36 | -4,173.55 | 26/20 | -81,889.47 |
| `trend_conflict` | early | 22 | +24,618.23 | +30,331.40 | +5,713.17 | -15 | 1 | 0/0 | +16,242.02 | +11,445.32 | -5,732.15 | 15/10 | -4,252.39 |
| `trend_conflict` | later | 22 | +144,931.09 | +67,294.01 | -77,637.08 | -11 | 1 | 2/0 | -63,050.30 | -79,195.68 | +1,558.60 | 11/10 | -86,609.46 |
| `trend_conflict` | strict | 31 | +63,483.49 | -6,109.19 | -69,592.68 | -16 | 0 | 2/0 | -51,586.77 | -73,779.40 | +4,186.72 | 16/14 | -79,558.24 |
| `unconfirmed_recovery` | all | 44 | +169,549.32 | +166,655.03 | -2,894.29 | -6 | -1 | 1/0 | +2,354.76 | -12,735.42 | +9,841.13 | 6/5 | -10,977.48 |
| `unconfirmed_recovery` | early | 22 | +24,618.23 | +48,861.55 | +24,243.32 | -5 | -1 | 0/0 | +25,402.84 | +19,156.54 | +5,086.78 | 5/0 | +16,160.13 |
| `unconfirmed_recovery` | later | 22 | +144,931.09 | +117,793.48 | -27,137.61 | -1 | 0 | 1/0 | -23,048.08 | -31,891.96 | +4,754.35 | 1/5 | -27,137.61 |
| `unconfirmed_recovery` | strict | 31 | +63,483.49 | +47,145.68 | -16,337.81 | -3 | 0 | 1/0 | -11,944.25 | -24,995.11 | +8,657.30 | 3/5 | -23,251.16 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `118` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`59`** (of which `≥+5%`: **`22`**, `≥+10%`: **`6`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`4`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -4,429.75 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 7 | -14,482.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 5 | +24,365.25 | +24,365.25 | pnl_rs(gross) |
| 2026-12-21 | 4 | +10,117.25 | +19,100.25 | pnl_rs(gross) |
| 2026-12-22 | 4 | -15,847.00 | +4,524.00 | pnl_rs(gross) |
| 2026-12-23 | 11 | +7,988.50 | +7,988.50 | pnl_rs(gross) |
| 2026-12-24 | 3 | +16,848.00 | +22,308.00 | pnl_rs(gross) |
| 2026-12-28 | 6 | +10,351.25 | +23,637.25 | pnl_rs(gross) |

### 2026-12-28 Trades (6 closes, day close `+10,351.25`, closed peak `+23,637.25`, metric `pnl_rs(gross)`)
- 09:25:26→09:26:13 `NIFTY|OPT|2026-12-29|25200|CE` 129.25→118.95 | peak `+1.45 pts (+1.1%)` worst `-11.700000000000003` | `STOP` | **-7,364.50**
- 09:31:44→09:32:46 `NIFTY|OPT|2026-12-29|25150|CE` 149.10→140.00 | peak `+0.35 pts (+0.2%)` worst `-10.75` | `STOP` | **-5,323.50**
- 09:41:14→09:47:02 `NIFTY|OPT|2026-12-29|25150|CE` 146.70→164.00 | peak `+29.75 pts (+20.3%)` worst `-3.6999999999999886` | `TRAIL` | **+10,120.50**
- 10:17:25→10:22:02 `NIFTY|OPT|2026-12-29|25200|CE` 136.00→172.65 | peak `+59.75 pts (+43.9%)` worst `0.0` | `TRAIL` | **+26,204.75**
- 10:23:03→10:24:32 `NIFTY|OPT|2026-12-29|25300|CE` 117.80→113.60 | peak `+7.70 pts (+6.5%)` worst `-5.950000000000003` | `TRAIL` | **-4,368.00**
- 12:13:22→12:13:48 `NIFTY|OPT|2026-12-29|25200|CE` 130.05→120.25 | peak `+0.75 pts (+0.6%)` worst `-9.800000000000011` | `STOP` | **-8,918.00**
