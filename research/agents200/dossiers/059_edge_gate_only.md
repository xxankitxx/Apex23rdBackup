# Agent 059 Evidence Dossier — `edge_gate_only`

- **Cluster**: `01_live_pair_and_edge`
- **Family**: Gamma gate control
- **Code pointer**: `apex/engine/paper.py buyer_edge_gate`
- **Exact mechanic (Doc 209/choices)**: The buyer edge test is added to the level exit without the premium bracket.
- **Prior candidate hypothesis (treat as unverified)**: Estimate variance using completed one-minute returns with isolated stale-price jumps removed. Keep the original ratio threshold. | Risk: Removing a real directional jump can understate movement. | Check: Reject if decisions that change because of a gap have no smaller net loss on fresh post-gap quotes.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `40 of 77`, losing days `15 of 24`, avg `-0.42`, ex-best2 `-1.12`, cause: Same buys as apex_edge, sold by index levels: 17 impulse stops at -18.1 %, 17 trails at -4.0 %, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +102,632.60 | +136,181.50 | +33,548.90 | +2,280.72 | -3,161.33 | 18/24/3 | -120,802.53 | -183,773.57 | 120 (58/62/0, 51.7%) | 0 | 0/0 | 2026-10-23 (+149,769.60) / 2026-12-04 (-49,502.70) |
| Early 22d (≤20 Nov) | 22 | +165,597.63 | +182,237.25 | +16,639.62 | +7,527.16 | +397.37 | 12/10/0 | -18,981.84 | -70,789.55 | 58 (35/23/0, 39.7%) | 0 | 0/0 | 2026-10-23 (+149,769.60) / 2026-10-30 (-34,757.67) |
| Later 23d (≥23 Nov) | 23 | -62,965.03 | -46,055.75 | +16,909.28 | -2,737.61 | -3,259.22 | 6/14/3 | -170,365.56 | -183,773.57 | 62 (23/39/0, 62.9%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-04 (-49,502.70) |
| 21–24 Dec | 4 | -45,136.47 | -41,252.25 | +3,884.22 | -11,284.12 | -10,066.87 | 0/3/1 | -41,877.25 | -45,136.47 | 14 (4/10/0, 71.4%) | 0 | 0/0 | 2026-12-21 (+0.00) / 2026-12-23 (-25,002.73) |
| Strict whole | 32 | -39,959.54 | -16,815.50 | +23,144.04 | -1,248.74 | -1,854.47 | 12/17/3 | -148,434.94 | -168,961.39 | 86 (39/47/0, 54.7%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-04 (-49,502.70) |
- Defective 19 Oct (excluded above): `+35,112.26`, closes `3`
- Stale exits: `0`, gap trades: `30`; fill-basis counts: `{'source/source': 120}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+136,181.50` → after-fee `+102,632.60` (fees `+33,548.90`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+2,280.72` vs `conductor` `-2,587.63`, vs `futures_only` `-810.45`, vs `random_entry` `+6,147.79`
- Daily Pearson corr: vs `conductor` `0.565`, vs `futures_only` `-0.167`, vs `random_entry` `0.040`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `edge_gate_trail` (94.5%, 120/120 vs 127), `apex_edge` (82.1%, 110/120 vs 124), `conductor_pl` (65.7%, 109/120 vs 155), `conductor_pf` (59.7%, 108/120 vs 169), `conductor` (59.4%, 107/120 vs 167), `conductor_pp` (56.1%, 97/120 vs 150)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 21 | 14.3% | -94,727.96 | -4,510.86 | +5,625.96 |
| `TIME (15:00 book flatten)` | 3 | 33.3% | -6,089.67 | -2,029.89 | +873.42 |
| `STOP (impulse origin 22988.0)` | 1 | 0.0% | -15,321.33 | -15,321.33 | +238.08 |
| `BOOK at PDC 22873.5 (best 22874.8 could not break it) (locked +18 % at 11:19:20)` | 1 | 100.0% | +24,338.63 | +24,338.63 | +270.37 |
| `BOOK at DAY LOW 22703.3 (best 22705.6 could not break it)` | 1 | 100.0% | +12,820.79 | +12,820.79 | +305.96 |
| `LOCK (213.15 fell 10.1 % from best 237.15; armed +18 % at 13:48:11)` | 1 | 100.0% | +8,523.36 | +8,523.36 | +339.39 |
| `BOOK at DAY LOW 22559.0 (best 22555.1 could not break it) (locked +18 % at 09:34:32)` | 1 | 100.0% | +14,988.41 | +14,988.41 | +299.59 |
| `STOP (impulse origin 22682.9)` | 1 | 0.0% | -24,122.84 | -24,122.84 | +254.84 |
| `BOOK at PDC 22738.5 (best 22742.4 could not break it)` | 1 | 100.0% | +10,804.41 | +10,804.41 | +274.84 |
| `BOOK at PDC 22738.5 (best 22735.7 could not break it)` | 1 | 0.0% | -1,572.16 | -1,572.16 | +272.16 |
| `BOOK at PDC 22660.2 (best 22663.8 could not break it) (locked +18 % at 09:31:38)` | 1 | 100.0% | +19,376.14 | +19,376.14 | +305.86 |
| `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` | 1 | 100.0% | +61,468.69 | +61,468.69 | +424.31 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 29 | 49 | 23/26 | -43,565.01 | -82,399.90 | 5 | -39,405.79 |
| `COMPRESSION` | 19 | 23 | 14/9 | +11,134.44 | -6,616.42 | 2 | -3,573.18 |
| `UNCERTAIN` | 12 | 19 | 9/10 | +133,426.80 | +17,131.81 | 3 | +32,008.34 |
| `WARMING` | 11 | 13 | 7/6 | +24,463.67 | -7,932.48 | 1 | -27,726.43 |
| `RANGE` | 11 | 12 | 5/7 | -37,661.55 | -50,640.84 | 0 | -12,240.67 |
| `EXHAUSTION` | 3 | 3 | 2/1 | -2,588.45 | -5,882.36 | 0 | -2,599.64 |
| `BREAKOUT` | 1 | 1 | 0/1 | -7,935.95 | +0.00 | 0 | -7,935.95 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 53t, 51%W, +65,305.15, `PE`: 67t, 45%W, +37,327.45
- **Month**: `2026-10`: 28t, 54%W, +113,887.74 (fees +8,452.01), `2026-11`: 43t, 60%W, +149,046.47 (fees +12,020.28), `2026-12`: 49t, 33%W, -160,301.61 (fees +13,076.61)
- **Entry IST**: `09:15-09:44`: 41t, 46%W, +71,346.01, `09:45-10:29`: 25t, 44%W, -57,397.38, `10:30-11:59`: 23t, 43%W, -3,698.46, `12:00-13:59`: 21t, 62%W, +118,873.23, `14:00-14:59`: 10t, 40%W, -26,490.80
- **Hold sec**: `<30s`: 6t, 0%W, -31,608.34, `30-119s`: 12t, 8%W, -67,319.26, `120-599s`: 31t, 52%W, +16,314.17, `600-1799s`: 43t, 63%W, +199,442.35, `>=1800s`: 28t, 46%W, -14,196.32

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+55,640.93`; 2026-12-03 `25850PE` 1356.5s `TARGET (25630.4) (locked +18 % at 09:39:37)` `+53,393.53`; 2026-11-25 `25750CE` 3413.0s `TARGET (25892.8) (locked +18 % at 10:39:03)` `+40,112.03`; 2026-11-25 `26000PE` 1142.8s `BOOK at 25800 25800.0 (best 25803.0 could not break it) (locked +18 % at 12:31:01)` `+33,553.50`
**Losers**: 2026-11-19 `25200PE` 800.3s `STOP (impulse origin 25253.1)` `-27,576.71`; 2026-10-26 `22600PE` 1440.0s `STOP (impulse origin 22517.0)` `-25,388.04`; 2026-12-18 `25700PE` 3100.9s `STOP (impulse origin 25701.8)` `-25,305.32`; 2026-10-22 `22700PE` 2267.2s `STOP (impulse origin 22682.9)` `-24,122.84`; 2026-12-23 `25400CE` 1681.0s `STOP (impulse origin 25358.1)` `-23,326.06`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +77,273.95 | +123,765.94 | +46,491.99 | 5 | -1 | 0/0 | +46,072.51 | +38,967.26 | +7,524.73 | 0/0 | +26,917.02 |
| `failed_followthrough` | early | 22 | +152,209.94 | +184,878.33 | +32,668.39 | 3 | 0 | 0/0 | +32,601.33 | +19,764.22 | +12,904.17 | 0/0 | +13,093.42 |
| `failed_followthrough` | later | 23 | -74,935.99 | -61,112.39 | +13,823.60 | 2 | -1 | 0/0 | +13,471.18 | +19,203.04 | -5,379.44 | 0/0 | +4,459.51 |
| `failed_followthrough` | strict | 32 | -61,473.32 | -27,792.45 | +33,680.87 | 3 | 0 | 0/0 | +33,447.80 | +24,684.99 | +8,995.88 | 0/0 | +14,105.90 |
| `failed_thrust` | all | 45 | +77,273.95 | +17,060.93 | -60,213.02 | -12 | -3 | 3/0 | -46,495.32 | -37,598.78 | -22,614.24 | 12/15 | -88,613.91 |
| `failed_thrust` | early | 22 | +152,209.94 | +43,561.24 | -108,648.70 | -5 | -1 | 2/0 | -99,789.51 | -90,863.60 | -17,785.10 | 5/11 | -132,097.36 |
| `failed_thrust` | later | 23 | -74,935.99 | -26,500.31 | +48,435.68 | -7 | -2 | 1/0 | +53,294.19 | +53,264.82 | -4,829.14 | 7/4 | +20,034.79 |
| `failed_thrust` | strict | 32 | -61,473.32 | -70,862.64 | -9,389.32 | -8 | -1 | 2/0 | -1,086.70 | -5,843.06 | -3,546.26 | 8/10 | -35,135.42 |
| `premium_refusal` | all | 45 | +77,273.95 | +77,273.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | +152,209.94 | +152,209.94 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -74,935.99 | -74,935.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -61,473.32 | -61,473.32 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +77,273.95 | +77,273.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +152,209.94 | +152,209.94 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -74,935.99 | -74,935.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -61,473.32 | -61,473.32 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +77,273.95 | +86,485.36 | +9,211.41 | -20 | -5 | 5/0 | +29,217.00 | +26,188.13 | -16,976.72 | 20/22 | -21,948.82 |
| `trend_conflict` | early | 22 | +152,209.94 | +174,490.80 | +22,280.86 | -8 | -2 | 2/0 | +31,339.02 | +32,187.02 | -9,906.16 | 8/11 | -8,879.37 |
| `trend_conflict` | later | 23 | -74,935.99 | -88,005.44 | -13,069.45 | -12 | -3 | 3/0 | -2,122.02 | -5,998.89 | -7,070.56 | 12/11 | -38,439.01 |
| `trend_conflict` | strict | 32 | -61,473.32 | -51,222.06 | +10,251.26 | -14 | -4 | 4/0 | +23,726.93 | +22,028.91 | -11,777.65 | 14/16 | -20,908.97 |
| `unconfirmed_recovery` | all | 45 | +77,273.95 | +19,407.79 | -57,866.16 | -28 | -8 | 6/0 | -29,525.11 | -36,346.08 | -21,520.08 | 28/30 | -89,082.22 |
| `unconfirmed_recovery` | early | 22 | +152,209.94 | +178,403.50 | +26,193.56 | -16 | -6 | 2/0 | +42,558.17 | +39,429.16 | -13,235.60 | 16/18 | -5,022.50 |
| `unconfirmed_recovery` | later | 23 | -74,935.99 | -158,995.71 | -84,059.72 | -12 | -2 | 4/0 | -72,083.28 | -75,775.24 | -8,284.48 | 12/12 | -106,665.63 |
| `unconfirmed_recovery` | strict | 32 | -61,473.32 | -65,029.17 | -3,555.85 | -19 | -4 | 3/0 | +13,818.75 | +10,053.88 | -13,609.73 | 19/19 | -34,771.91 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `46` across `14` active days
- Trades with positive `peak_pts > 0` that ended negative: **`29`** (of which `≥+5%`: **`16`**, `≥+10%`: **`4`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`5`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 2 | +11,921.00 | +11,921.00 | pnl_rs(gross) |
| 2026-12-17 | 3 | +3,744.00 | +4,082.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -24,774.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 7 | +17,904.25 | +19,610.50 | pnl_rs(gross) |
| 2026-12-23 | 4 | -23,006.75 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -2,535.00 | +26,598.00 | pnl_rs(gross) |
| 2026-12-28 | 2 | -8,794.50 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `-8,794.50`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:17:26 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→88.55 | peak `+0.55 pts (+0.5%)` worst `-21.700000000000003` | `STOP (impulse origin 25241.0)` | **-21,157.50**
