# Agent 121 Evidence Dossier — `s01_ctl_cash`

- **Cluster**: `07_micro_flow_clock`
- **Family**: Cash-only control
- **Code pointer**: `apex/engine/gen3.py Gen3.update and apex/engine/paper.py evaluate_gen`
- **Exact mechanic (Doc 209/choices)**: The cash basket movement drives the control. Signal key s01_ctl_cash.
- **Prior candidate hypothesis (treat as unverified)**: Subtract the weighted index move already realized over the cash window to isolate incremental leadership. | Risk: Index adjustment can erase valid market-wide signals. | Check: Reject if positive residuals do not predict greater next-window net premium gains.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `111 of 236`, losing days `18 of 28`, avg `-0.12`, ex-best2 `-0.31`, cause: costs 0.53 % against 0.41 % made before them, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +98,594.47 | +200,911.75 | +102,317.28 | +2,190.99 | +0.00 | 22/21/2 | +9,091.13 | -44,016.60 | 373 (211/162/0, 43.4%) | 0 | 0/0 | 2026-10-27 (+49,863.02) / 2026-12-08 (-17,219.24) |
| Early 22d (≤20 Nov) | 22 | +64,317.34 | +113,090.25 | +48,772.91 | +2,923.52 | +1,201.62 | 12/10/0 | -7,134.92 | -44,016.60 | 177 (104/73/0, 41.2%) | 0 | 0/0 | 2026-10-27 (+49,863.02) / 2026-11-09 (-15,128.32) |
| Later 23d (≥23 Nov) | 23 | +34,277.13 | +87,821.50 | +53,544.37 | +1,490.31 | +0.00 | 10/11/2 | -33,374.19 | -28,966.09 | 196 (107/89/0, 45.4%) | 0 | 0/0 | 2026-12-01 (+39,640.32) / 2026-12-08 (-17,219.24) |
| 21–24 Dec | 4 | -13,336.53 | -7,325.50 | +6,011.03 | -3,334.13 | -3,931.38 | 2/2/0 | -22,984.97 | -22,984.97 | 22 (10/12/0, 54.5%) | 0 | 0/0 | 2026-12-22 (+7,377.16) / 2026-12-24 (-12,850.94) |
| Strict whole | 32 | +59,770.81 | +130,575.25 | +70,804.44 | +1,867.84 | +83.69 | 16/14/2 | -7,880.51 | -32,324.23 | 260 (147/113/0, 43.5%) | 0 | 0/0 | 2026-12-01 (+39,640.32) / 2026-12-08 (-17,219.24) |
- Defective 19 Oct (excluded above): `+2,627.98`, closes `13`
- Stale exits: `1`, gap trades: `2`; fill-basis counts: `{'source/source': 373}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+200,911.75` → after-fee `+98,594.47` (fees `+102,317.28`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+2,190.99` vs `conductor` `-2,677.37`, vs `futures_only` `-900.19`, vs `random_entry` `+6,058.06`
- Daily Pearson corr: vs `conductor` `0.265`, vs `futures_only` `0.201`, vs `random_entry` `0.241`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TARGET` | 180 | 98.3% | +794,222.10 | +4,412.35 | +50,413.90 |
| `STOP` | 126 | 0.8% | -662,189.45 | -5,255.47 | +33,184.45 |
| `HOLD-LIMIT` | 67 | 43.3% | -33,438.18 | -499.08 | +18,718.93 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 36 | 95 | 50/45 | +1,989.65 | -20,764.54 | 0 | +7,266.03 |
| `DIRECTIONAL` | 31 | 92 | 54/38 | -5,462.00 | -18,739.14 | 1 | +6,973.32 |
| `UNCERTAIN` | 29 | 59 | 30/29 | -40,220.44 | -57,737.29 | 0 | -21,559.43 |
| `COMPRESSION` | 22 | 44 | 24/20 | -9,296.17 | -25,358.83 | 0 | -23,780.80 |
| `BREAKOUT` | 23 | 38 | 20/18 | +63,931.97 | +42,845.61 | 1 | +22,467.29 |
| `EXHAUSTION` | 12 | 20 | 15/5 | +23,723.24 | +6,574.75 | 0 | +16,734.77 |
| `WARMING` | 13 | 18 | 8/10 | -11,914.37 | -20,776.01 | 0 | -1,421.32 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 205t, 55%W, +69,530.14, `PE`: 168t, 57%W, +29,064.33
- **Month**: `2026-10`: 84t, 57%W, +50,952.51 (fees +23,735.74), `2026-11`: 172t, 56%W, +9,371.08 (fees +46,093.42), `2026-12`: 117t, 53%W, +38,270.88 (fees +32,488.12)
- **Entry IST**: `09:15-09:44`: 105t, 54%W, -22,836.18, `09:45-10:29`: 105t, 59%W, +21,327.98, `10:30-11:59`: 57t, 47%W, -36,982.94, `12:00-13:59`: 72t, 58%W, +131,617.38, `14:00-14:59`: 25t, 64%W, +18,844.70, `15:00+`: 9t, 33%W, -13,376.47
- **Hold sec**: `<30s`: 120t, 59%W, +18,885.73, `30-119s`: 186t, 58%W, +113,146.92, `120-599s`: 67t, 43%W, -33,438.18

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22650CE` 56.3s `TARGET` `+29,664.72`; 2026-10-27 `22800PE` 78.3s `TARGET` `+27,051.01`; 2026-12-15 `25850CE` 28.2s `TARGET` `+25,360.44`; 2026-12-22 `25400CE` 121.1s `HOLD-LIMIT` `+24,122.43`; 2026-12-01 `25950CE` 60.4s `TARGET` `+18,889.88`
**Losers**: 2026-10-27 `22700CE` 55.3s `STOP` `-29,701.15`; 2026-11-09 `25000CE` 120.8s `HOLD-LIMIT` `-18,666.24`; 2026-12-08 `26050PE` 27.1s `STOP` `-18,458.20`; 2026-11-09 `24850CE` 16.2s `STOP` `-13,466.37`; 2026-11-09 `24950CE` 27.7s `STOP` `-13,051.33`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +22,751.88 | +22,589.69 | -162.19 | 1 | 0 | 0/0 | -161.79 | -162.19 | +0.00 | 0/0 | -4,424.49 |
| `failed_followthrough` | early | 22 | +29,054.40 | +24,629.91 | -4,424.49 | 1 | 0 | 0/0 | -4,413.41 | -4,424.49 | +0.00 | 0/0 | -4,424.49 |
| `failed_followthrough` | later | 22 | -6,302.52 | -2,040.22 | +4,262.30 | 0 | 0 | 0/0 | +4,251.62 | +4,262.30 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | strict | 31 | +6,679.86 | +10,942.16 | +4,262.30 | 0 | 0 | 0/0 | +4,251.62 | +4,262.30 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | all | 44 | +22,751.88 | +22,751.88 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | early | 22 | +29,054.40 | +29,054.40 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 22 | -6,302.52 | -6,302.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | strict | 31 | +6,679.86 | +6,679.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | all | 44 | +22,751.88 | +27,493.18 | +4,741.30 | -1 | 0 | 0/0 | +5,113.91 | +4,246.96 | +494.34 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | +29,054.40 | +33,795.70 | +4,741.30 | -1 | 0 | 0/0 | +5,113.91 | +4,246.96 | +494.34 | 1/0 | +0.00 |
| `premium_refusal` | later | 22 | -6,302.52 | -6,302.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +6,679.86 | +11,421.16 | +4,741.30 | -1 | 0 | 0/0 | +5,113.91 | +4,246.96 | +494.34 | 1/0 | +0.00 |
| `spread_toll` | all | 44 | +22,751.88 | +22,751.88 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +29,054.40 | +29,054.40 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -6,302.52 | -6,302.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +6,679.86 | +6,679.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +22,751.88 | -7,372.06 | -30,123.94 | -2 | 0 | 0/0 | -22,861.69 | -31,930.74 | +1,806.80 | 2/11 | -33,045.64 |
| `trend_conflict` | early | 22 | +29,054.40 | +22,284.57 | -6,769.83 | 0 | 0 | 0/0 | -4,856.86 | -8,336.53 | +1,566.70 | 0/4 | -6,769.83 |
| `trend_conflict` | later | 22 | -6,302.52 | -29,656.63 | -23,354.11 | -2 | 0 | 0/0 | -18,004.83 | -23,594.21 | +240.10 | 2/7 | -26,275.81 |
| `trend_conflict` | strict | 31 | +6,679.86 | -18,772.56 | -25,452.42 | -2 | 0 | 0/0 | -19,600.72 | -25,869.19 | +416.77 | 2/8 | -28,374.12 |
| `unconfirmed_recovery` | all | 44 | +22,751.88 | +24,479.70 | +1,727.82 | -2 | -1 | 0/0 | +3,271.77 | +2,848.13 | -1,120.31 | 2/1 | -2,016.13 |
| `unconfirmed_recovery` | early | 22 | +29,054.40 | +29,054.40 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 22 | -6,302.52 | -4,574.70 | +1,727.82 | -2 | -1 | 0/0 | +3,271.77 | +2,848.13 | -1,120.31 | 2/1 | -2,016.13 |
| `unconfirmed_recovery` | strict | 31 | +6,679.86 | +8,407.68 | +1,727.82 | -2 | -1 | 0/0 | +3,271.77 | +2,848.13 | -1,120.31 | 2/1 | -2,016.13 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `139` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`51`** (of which `≥+5%`: **`3`**, `≥+10%`: **`1`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`4`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 13 | -650.00 | +3,376.75 | pnl_rs(gross) |
| 2026-12-18 | 5 | -1,056.25 | +292.50 | pnl_rs(gross) |
| 2026-12-21 | 5 | +6,389.50 | +10,858.25 | pnl_rs(gross) |
| 2026-12-22 | 9 | +5,131.75 | +5,141.50 | pnl_rs(gross) |
| 2026-12-23 | 7 | -7,982.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -12,343.50 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 8 | +16,724.50 | +21,092.50 | pnl_rs(gross) |

### 2026-12-28 Trades (8 closes, day close `+16,724.50`, closed peak `+21,092.50`, metric `pnl_rs(gross)`)
- 09:25:33→09:26:00 `NIFTY|OPT|2026-12-29|25200|CE` 128.40→126.45 | peak `+2.00 pts (+1.6%)` worst `-4.8500000000000085` | `STOP` | **-1,394.25**
- 09:35:34→09:36:42 `NIFTY|OPT|2026-12-29|25200|CE` 123.10→117.35 | peak `+6.25 pts (+5.1%)` worst `-5.75` | `STOP` | **-4,485.00**
- 09:38:37→09:39:37 `NIFTY|OPT|2026-12-29|25350|PE` 147.50→157.90 | peak `+12.95 pts (+8.8%)` worst `-0.5` | `TARGET` | **+6,084.00**
- 09:40:50→09:41:14 `NIFTY|OPT|2026-12-29|25150|CE` 136.05→146.70 | peak `+12.40 pts (+9.1%)` worst `-1.0500000000000114` | `TARGET` | **+7,614.75**
- 10:15:15→10:15:54 `NIFTY|OPT|2026-12-29|25200|CE` 112.70→115.50 | peak `+3.55 pts (+3.1%)` worst `-2.1000000000000085` | `TARGET` | **+2,548.00**
- 10:17:29→10:17:32 `NIFTY|OPT|2026-12-29|25200|CE` 138.30→152.05 | peak `+13.75 pts (+9.9%)` worst `0.0` | `TARGET` | **+10,725.00**
- 12:05:38→12:06:55 `NIFTY|OPT|2026-12-29|25400|PE` 124.65→112.65 | peak `+0.00 pts (+0.0%)` worst `-12.75` | `STOP` | **-10,920.00**
- 12:12:37→12:12:43 `NIFTY|OPT|2026-12-29|25350|PE` 115.10→122.30 | peak `+8.70 pts (+7.6%)` worst `-2.9499999999999886` | `TARGET` | **+6,552.00**
