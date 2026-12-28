# Agent 057 Evidence Dossier — `edge_bracket_only`

- **Cluster**: `01_live_pair_and_edge`
- **Family**: Bracket control
- **Code pointer**: `apex/engine/paper.py _premium_book_exit`
- **Exact mechanic (Doc 209/choices)**: Dual entries use the fixed premium bracket without the gamma gate.
- **Prior candidate hypothesis (treat as unverified)**: Compare the target against the full quantity bid after charges. Keep the trigger's original downside limit. | Risk: A nominal target may never be sellable in size. | Check: Reject if executable target exits fail to improve net on identical entries.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `114 of 197`, losing days `16 of 29`, avg `+0.98`, ex-best2 `+0.73`, cause: Costs and unpicked expiry-day buys; about nothing before costs over two years, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +375,977.63 | +475,783.75 | +99,806.12 | +8,355.06 | -946.52 | 21/23/1 | +68,792.41 | -146,440.02 | 322 (138/184/0, 57.1%) | 0 | 0/0 | 2026-11-17 (+189,366.71) / 2026-11-03 (-69,585.27) |
| Early 22d (≤20 Nov) | 22 | +436,788.29 | +483,824.25 | +47,035.96 | +19,854.01 | +5,799.16 | 14/8/0 | +129,603.07 | -70,154.24 | 152 (72/80/0, 52.6%) | 0 | 0/0 | 2026-11-17 (+189,366.71) / 2026-11-03 (-69,585.27) |
| Later 23d (≥23 Nov) | 23 | -60,810.66 | -8,040.50 | +52,770.16 | -2,643.94 | -5,652.82 | 7/15/1 | -165,089.49 | -146,440.02 | 170 (66/104/0, 61.2%) | 0 | 0/0 | 2026-12-01 (+70,620.66) / 2026-12-08 (-29,193.14) |
| 21–24 Dec | 4 | -21,250.01 | -10,497.50 | +10,752.51 | -5,312.50 | -6,583.27 | 1/3/0 | -23,073.71 | -27,053.59 | 32 (12/20/0, 62.5%) | 0 | 0/0 | 2026-12-24 (+5,803.58) / 2026-12-22 (-13,887.04) |
| Strict whole | 32 | +150,208.10 | +220,327.25 | +70,119.15 | +4,694.00 | -4,816.35 | 13/18/1 | -109,779.27 | -126,976.00 | 225 (93/132/0, 58.7%) | 0 | 0/0 | 2026-11-17 (+189,366.71) / 2026-11-03 (-69,585.27) |
- Defective 19 Oct (excluded above): `+30,095.36`, closes `16`
- Stale exits: `0`, gap trades: `46`; fill-basis counts: `{'source/source': 322}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+475,783.75` → after-fee `+375,977.63` (fees `+99,806.12`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+8,355.06` vs `conductor` `+3,486.70`, vs `futures_only` `+5,263.88`, vs `random_entry` `+12,222.13`
- Daily Pearson corr: vs `conductor` `0.245`, vs `futures_only` `-0.096`, vs `random_entry` `-0.052`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `lvl_trail` (72.1%, 272/322 vs 327), `lvl_trail_be` (72.0%, 273/322 vs 330), `spot_dual_rg` (67.9%, 252/322 vs 301), `spot_dual_lvl` (67.6%, 255/322 vs 310), `t28_st20` (66.8%, 246/322 vs 292), `spot_dual` (65.5%, 252/322 vs 315)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TIME (max hold 30 min)` | 45 | 71.1% | +133,636.42 | +2,969.70 | +12,223.58 |
| `STOP (premium -10.1 %)` | 30 | 0.0% | -310,985.36 | -10,366.18 | +8,283.61 |
| `STOP (premium -10.3 %)` | 19 | 0.0% | -220,801.68 | -11,621.14 | +5,658.18 |
| `STOP (premium -10.0 %)` | 15 | 0.0% | -134,881.29 | -8,992.09 | +3,662.54 |
| `STOP (premium -10.2 %)` | 15 | 0.0% | -161,009.61 | -10,733.97 | +4,275.11 |
| `TARGET (premium +20.1 %)` | 13 | 100.0% | +284,024.77 | +21,848.06 | +4,763.73 |
| `STOP (premium -10.5 %)` | 13 | 0.0% | -147,387.00 | -11,337.46 | +3,688.25 |
| `STOP (premium -10.6 %)` | 10 | 0.0% | -130,975.36 | -13,097.54 | +3,208.11 |
| `TARGET (premium +20.2 %)` | 9 | 100.0% | +165,163.71 | +18,351.52 | +2,754.04 |
| `STOP (premium -10.4 %)` | 9 | 0.0% | -96,680.76 | -10,742.31 | +2,512.01 |
| `STOP (premium -11.2 %)` | 9 | 0.0% | -109,498.79 | -12,166.53 | +2,622.54 |
| `TARGET (premium +20.3 %)` | 8 | 100.0% | +201,970.64 | +25,246.33 | +3,266.86 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 117 | 48/69 | -13,356.07 | -124,974.65 | 7 | -77,233.10 |
| `COMPRESSION` | 29 | 57 | 26/31 | +123,965.74 | +98,688.17 | 7 | +55,934.97 |
| `UNCERTAIN` | 22 | 55 | 26/29 | +95,971.03 | +55,560.79 | 5 | +42,592.89 |
| `RANGE` | 20 | 43 | 15/28 | -39,835.81 | -78,149.01 | 7 | -3,990.23 |
| `WARMING` | 15 | 23 | 12/11 | +27,331.16 | -23,747.03 | 1 | -24,737.02 |
| `BREAKOUT` | 8 | 16 | 3/13 | -68,886.61 | -108,363.40 | 1 | -28,051.85 |
| `EXHAUSTION` | 6 | 11 | 5/6 | +58,467.54 | -19,641.89 | 3 | +104,487.46 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 146t, 45%W, +220,620.59, `PE`: 176t, 40%W, +155,357.04
- **Month**: `2026-10`: 58t, 43%W, +24,031.62 (fees +16,456.88), `2026-11`: 128t, 47%W, +421,961.79 (fees +40,227.21), `2026-12`: 136t, 38%W, -70,015.78 (fees +43,122.03)
- **Entry IST**: `09:15-09:44`: 43t, 53%W, +170,058.41, `09:45-10:29`: 46t, 30%W, -101,137.75, `10:30-11:59`: 83t, 41%W, +83,113.00, `12:00-13:59`: 102t, 47%W, +314,195.23, `14:00-14:59`: 48t, 35%W, -90,251.26
- **Hold sec**: `<30s`: 5t, 20%W, -12,773.70, `30-119s`: 78t, 27%W, -214,456.17, `120-599s`: 121t, 40%W, +218,283.33, `600-1799s`: 73t, 47%W, +251,287.75, `>=1800s`: 45t, 71%W, +133,636.42

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-09 `24950CE` 101.6s `TARGET (premium +22.8 %)` `+53,109.74`; 2026-11-17 `25500PE` 527.2s `TARGET (premium +21.1 %)` `+50,764.39`; 2026-12-01 `25900CE` 35.9s `TARGET (premium +29.6 %)` `+46,674.19`; 2026-11-17 `25450PE` 85.0s `TARGET (premium +22.0 %)` `+45,508.13`; 2026-11-17 `25350CE` 448.3s `TARGET (premium +20.3 %)` `+44,741.09`
**Losers**: 2026-11-09 `24950CE` 373.7s `STOP (premium -12.3 %)` `-35,803.21`; 2026-12-01 `25950PE` 115.4s `STOP (premium -12.2 %)` `-32,982.21`; 2026-12-01 `25850CE` 204.9s `STOP (premium -11.3 %)` `-29,650.36`; 2026-11-17 `25350CE` 36.0s `STOP (premium -11.3 %)` `-29,560.27`; 2026-11-17 `25400CE` 345.0s `STOP (premium -10.6 %)` `-29,546.96`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +183,656.98 | +205,707.09 | +22,050.11 | 7 | -4 | 1/1 | +22,854.29 | +27,069.19 | -5,019.08 | 0/0 | +5,763.94 |
| `failed_followthrough` | early | 22 | +287,001.02 | +326,006.55 | +39,005.53 | 2 | -2 | 0/0 | +37,855.27 | +26,692.89 | +12,312.64 | 0/0 | +22,719.36 |
| `failed_followthrough` | later | 23 | -103,344.04 | -120,299.46 | -16,955.42 | 5 | -2 | 1/1 | -15,000.98 | +376.30 | -17,331.72 | 0/0 | -31,300.24 |
| `failed_followthrough` | strict | 32 | +69,003.12 | +75,984.82 | +6,981.70 | 6 | -2 | 1/1 | +7,937.67 | +21,807.80 | -14,826.10 | 0/0 | -9,304.47 |
| `failed_thrust` | all | 45 | +183,656.98 | +280,786.17 | +97,129.19 | -39 | 0 | 5/1 | +122,404.94 | +102,464.98 | -5,335.79 | 39/20 | +39,161.81 |
| `failed_thrust` | early | 22 | +287,001.02 | +294,378.10 | +7,377.08 | -21 | 0 | 3/0 | +23,333.50 | +14,740.11 | -7,363.03 | 21/13 | -43,696.79 |
| `failed_thrust` | later | 23 | -103,344.04 | -13,591.93 | +89,752.11 | -18 | 0 | 2/1 | +99,071.44 | +87,724.87 | +2,027.24 | 18/7 | +31,784.73 |
| `failed_thrust` | strict | 32 | +69,003.12 | +129,156.55 | +60,153.43 | -25 | 1 | 4/1 | +75,188.34 | +55,148.58 | +5,004.85 | 25/13 | +2,186.05 |
| `premium_refusal` | all | 45 | +183,656.98 | +175,006.10 | -8,650.88 | -1 | -1 | 0/0 | -8,108.23 | -9,076.78 | +425.90 | 1/1 | -20,707.46 |
| `premium_refusal` | early | 22 | +287,001.02 | +266,293.56 | -20,707.46 | 0 | 0 | 0/0 | -20,103.02 | -20,707.46 | +0.00 | 0/1 | -20,707.46 |
| `premium_refusal` | later | 23 | -103,344.04 | -91,287.46 | +12,056.58 | -1 | -1 | 0/0 | +11,994.79 | +11,630.68 | +425.90 | 1/0 | +0.00 |
| `premium_refusal` | strict | 32 | +69,003.12 | +81,059.70 | +12,056.58 | -1 | -1 | 0/0 | +11,994.79 | +11,630.68 | +425.90 | 1/0 | +0.00 |
| `spread_toll` | all | 45 | +183,656.98 | +183,656.98 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +287,001.02 | +287,001.02 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -103,344.04 | -103,344.04 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +69,003.12 | +69,003.12 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +183,656.98 | +291,826.48 | +108,169.50 | -40 | -7 | 2/0 | +136,621.93 | +106,125.19 | +2,044.31 | 40/24 | +84,582.08 |
| `trend_conflict` | early | 22 | +287,001.02 | +309,156.19 | +22,155.17 | -20 | -1 | 2/0 | +37,239.16 | +21,604.89 | +550.28 | 20/13 | +1,226.72 |
| `trend_conflict` | later | 23 | -103,344.04 | -17,329.71 | +86,014.33 | -20 | -6 | 0/0 | +99,382.77 | +84,520.30 | +1,494.03 | 20/11 | +62,426.91 |
| `trend_conflict` | strict | 32 | +69,003.12 | +133,141.42 | +64,138.30 | -25 | -4 | 1/0 | +81,411.76 | +60,299.09 | +3,839.21 | 25/15 | +40,550.88 |
| `unconfirmed_recovery` | all | 45 | +183,656.98 | +206,498.35 | +22,841.37 | -57 | -9 | 3/1 | +66,475.10 | -5,345.07 | +28,186.44 | 57/45 | -10,086.10 |
| `unconfirmed_recovery` | early | 22 | +287,001.02 | +202,360.27 | -84,640.75 | -27 | -3 | 3/0 | -57,826.33 | -85,126.15 | +485.40 | 27/28 | -115,737.79 |
| `unconfirmed_recovery` | later | 23 | -103,344.04 | +4,138.08 | +107,482.12 | -30 | -6 | 0/1 | +124,301.43 | +79,781.08 | +27,701.04 | 30/17 | +74,554.65 |
| `unconfirmed_recovery` | strict | 32 | +69,003.12 | +172,294.52 | +103,291.40 | -41 | -8 | 1/1 | +129,051.26 | +76,999.68 | +26,291.72 | 41/26 | +70,363.93 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `131` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`79`** (of which `≥+5%`: **`40`**, `≥+10%`: **`16`**, `≥+15%`: **`9`**)
- Closed daily balance went `>0` then ended `<0`: **`5`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -20,273.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | -16,292.25 | +19,578.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | +14,456.00 | +14,456.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | -9,100.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 26 | +3,006.25 | +65,575.25 | pnl_rs(gross) |
| 2026-12-23 | 4 | -1,985.75 | +18,226.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | +6,639.75 | +20,413.25 | pnl_rs(gross) |
| 2026-12-28 | 2 | +7,098.00 | +19,422.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+7,098.00`, closed peak `+19,422.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→145.75 | peak `+24.95 pts (+20.6%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+19,422.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %)` | **-12,324.00**
