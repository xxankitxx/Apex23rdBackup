# Agent 158 Evidence Dossier — `t28_ivfall`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Volatility decline
- **Code pointer**: `apex/engine/paper.py flow_veto`
- **Exact mechanic (Doc 209/choices)**: The contract can be declined after a relative IV fall of at least 2% over 15 minutes.
- **Prior candidate hypothesis (treat as unverified)**: Compare the fixed strike with neighboring same-expiry IV changes. Distinguish one bad quote from a surface-wide fall using the median neighbor change. | Risk: Neighboring strikes can be illiquid too. | Check: Reject if isolated IV declines have no better bid response than broad declines.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `82 of 136`, losing days `17 of 26`, avg `+0.24`, ex-best2 `-0.33`, cause: fewer pullbacks and retests than t28_gap; the rest lose the same way, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +157,983.35 | +222,810.25 | +64,826.90 | +3,510.74 | -3,281.30 | 19/24/2 | +1,996.91 | -193,088.59 | 225 (101/124/0, 55.1%) | 0 | 0/0 | 2026-10-27 (+82,320.91) / 2026-12-04 (-23,327.49) |
| Early 22d (≤20 Nov) | 22 | +254,576.27 | +286,009.75 | +31,433.48 | +11,571.65 | +4,544.01 | 15/7/0 | +129,021.87 | -37,594.00 | 105 (57/48/0, 45.7%) | 0 | 0/0 | 2026-10-27 (+82,320.91) / 2026-10-30 (-18,716.30) |
| Later 23d (≥23 Nov) | 23 | -96,592.92 | -63,199.50 | +33,393.42 | -4,199.69 | -9,348.09 | 4/17/2 | -192,927.65 | -193,088.59 | 120 (44/76/0, 63.3%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-04 (-23,327.49) |
| 21–24 Dec | 4 | +17,003.19 | +23,838.75 | +6,835.56 | +4,250.80 | -1,192.36 | 1/2/1 | -5,666.01 | -5,666.01 | 19 (9/10/0, 52.6%) | 0 | 0/0 | 2026-12-22 (+22,669.20) / 2026-12-23 (-3,281.30) |
| Strict whole | 32 | +366.16 | +46,338.50 | +45,972.34 | +11.44 | -4,643.03 | 12/18/2 | -116,532.86 | -162,019.82 | 163 (68/95/0, 58.3%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-04 (-23,327.49) |
- Defective 19 Oct (excluded above): `+83,370.75`, closes `11`
- Stale exits: `0`, gap trades: `29`; fill-basis counts: `{'source/source': 225}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+222,810.25` → after-fee `+157,983.35` (fees `+64,826.90`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+3,510.74` vs `conductor` `-1,357.62`, vs `futures_only` `+419.56`, vs `random_entry` `+7,377.81`
- Daily Pearson corr: vs `conductor` `0.500`, vs `futures_only` `0.227`, vs `random_entry` `0.076`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `t28_gap` (64.3%, 205/225 vs 299), `lvl_trail_re` (63.2%, 204/225 vs 302), `t28_gap_ts` (62.7%, 203/225 vs 302), `t28_tt8` (62.2%, 202/225 vs 302), `t28_mh15` (61.7%, 203/225 vs 307), `t28_ts` (61.6%, 202/225 vs 305)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 58 | 27.6% | -201,713.34 | -3,477.82 | +16,440.59 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 12 | 0.0% | -129,761.06 | -10,813.42 | +3,339.31 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 6 | 0.0% | -55,016.44 | -9,169.41 | +1,449.94 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 6 | 0.0% | -66,480.13 | -11,080.02 | +1,714.13 |
| `TIME (15:00 book flatten)` | 5 | 40.0% | +2,014.55 | +402.91 | +1,329.70 |
| `TIME (expiry day, max hold 10 min)` | 4 | 75.0% | +78,777.87 | +19,694.47 | +1,419.13 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 4 | 0.0% | -38,681.43 | -9,670.36 | +1,010.68 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 4 | 0.0% | -38,384.84 | -9,596.21 | +983.84 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 4 | 0.0% | -45,554.74 | -11,388.68 | +1,188.99 |
| `STOP (premium -11.2 %, hard stop -10 %)` | 3 | 0.0% | -36,443.57 | -12,147.86 | +872.32 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 3 | 0.0% | -29,297.50 | -9,765.83 | +726.75 |
| `STOP (premium -11.1 %, hard stop -10 %)` | 2 | 0.0% | -27,396.04 | -13,698.02 | +661.54 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 36 | 82 | 31/51 | +7,438.10 | -35,428.11 | 9 | -8,380.15 |
| `COMPRESSION` | 24 | 43 | 21/22 | +60,822.80 | +9,402.32 | 4 | -14,631.03 |
| `UNCERTAIN` | 22 | 43 | 22/21 | +104,778.19 | +45,097.57 | 4 | +44,878.69 |
| `RANGE` | 17 | 34 | 13/21 | -49,638.19 | -97,787.76 | 2 | -47,538.39 |
| `WARMING` | 8 | 10 | 6/4 | +28,800.14 | +1,876.21 | 0 | +736.40 |
| `EXHAUSTION` | 5 | 7 | 0/7 | -63,428.49 | -57,050.26 | 0 | -39,435.81 |
| `BREAKOUT` | 4 | 6 | 2/4 | +10,137.77 | -33,009.90 | 1 | +32,752.22 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 102t, 46%W, +55,991.69, `PE`: 123t, 41%W, +101,991.66
- **Month**: `2026-10`: 45t, 56%W, +179,722.28 (fees +14,520.47), `2026-11`: 85t, 46%W, +109,236.31 (fees +23,184.94), `2026-12`: 95t, 35%W, -130,975.24 (fees +27,121.49)
- **Entry IST**: `09:15-09:44`: 30t, 40%W, +5,136.77, `09:45-10:29`: 27t, 41%W, -30,326.96, `10:30-11:59`: 61t, 46%W, +48,248.68, `12:00-13:59`: 73t, 47%W, +190,384.68, `14:00-14:59`: 34t, 35%W, -55,459.82
- **Hold sec**: `<30s`: 9t, 11%W, -43,548.06, `30-119s`: 58t, 16%W, -371,274.23, `120-599s`: 87t, 53%W, +256,157.92, `600-1799s`: 52t, 62%W, +268,532.22, `>=1800s`: 19t, 47%W, +48,115.50

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22850PE` 600.0s `TIME (expiry day, max hold 10 min)` `+49,448.17`; 2026-11-17 `25450PE` 298.3s `LOCK (55.65 fell 10.5 % from best 62.20; armed +18 % at 13:03:46)` `+44,836.76`; 2026-10-27 `22750PE` 233.8s `LOCK (96.00 fell 10.2 % from best 106.90; armed +18 % at 14:03:31)` `+40,473.84`; 2026-11-25 `25750CE` 3413.0s `TARGET (25892.8) (locked +18 % at 10:39:03)` `+40,112.03`; 2026-12-01 `25850CE` 314.5s `TRAIL (locked +18 % at 12:15:05)` `+36,653.72`
**Losers**: 2026-10-27 `22700PE` 30.3s `STOP (premium -10.1 %, hard stop -10 %)` `-20,765.37`; 2026-12-22 `25300PE` 82.0s `STOP (premium -11.8 %, hard stop -10 %)` `-19,631.68`; 2026-12-01 `25950PE` 114.6s `TRAIL` `-18,880.38`; 2026-12-22 `25400CE` 75.6s `STOP (premium -11.2 %, hard stop -10 %)` `-16,490.81`; 2026-10-27 `22750PE` 72.1s `TRAIL` `-16,100.13`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +98,910.32 | +82,279.07 | -16,631.25 | 7 | -2 | 0/0 | -15,652.37 | -25,077.49 | +8,446.24 | 0/0 | -27,304.08 |
| `failed_followthrough` | early | 22 | +204,665.85 | +190,169.05 | -14,496.80 | 3 | -1 | 0/0 | -14,166.94 | -21,522.33 | +7,025.53 | 0/0 | -25,169.63 |
| `failed_followthrough` | later | 23 | -105,755.53 | -107,889.98 | -2,134.45 | 4 | -1 | 0/0 | -1,485.43 | -3,555.16 | +1,420.71 | 0/0 | -9,263.88 |
| `failed_followthrough` | strict | 32 | -31,618.07 | -40,929.57 | -9,311.50 | 5 | 0 | 0/0 | -8,614.21 | -15,479.21 | +6,167.71 | 0/0 | -19,984.33 |
| `failed_thrust` | all | 45 | +98,910.32 | +163,264.49 | +64,354.17 | -27 | -2 | 3/0 | +83,759.84 | +61,171.26 | +3,182.91 | 27/15 | +26,881.07 |
| `failed_thrust` | early | 22 | +204,665.85 | +215,733.70 | +11,067.85 | -9 | 1 | 1/0 | +19,659.15 | +13,824.83 | -2,756.98 | 9/9 | -11,855.45 |
| `failed_thrust` | later | 23 | -105,755.53 | -52,469.21 | +53,286.32 | -18 | -3 | 2/0 | +64,100.69 | +47,346.43 | +5,939.89 | 18/6 | +15,813.22 |
| `failed_thrust` | strict | 32 | -31,618.07 | -6,244.21 | +25,373.86 | -22 | -2 | 3/0 | +40,053.96 | +24,702.57 | +671.29 | 22/11 | -12,099.24 |
| `premium_refusal` | all | 45 | +98,910.32 | +98,488.94 | -421.38 | 0 | 0 | 0/0 | +49.27 | -783.27 | +361.89 | 0/1 | -421.38 |
| `premium_refusal` | early | 22 | +204,665.85 | +204,665.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -105,755.53 | -106,176.91 | -421.38 | 0 | 0 | 0/0 | +49.27 | -783.27 | +361.89 | 0/1 | -421.38 |
| `premium_refusal` | strict | 32 | -31,618.07 | -32,039.45 | -421.38 | 0 | 0 | 0/0 | +49.27 | -783.27 | +361.89 | 0/1 | -421.38 |
| `spread_toll` | all | 45 | +98,910.32 | +98,910.32 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +204,665.85 | +204,665.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -105,755.53 | -105,755.53 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -31,618.07 | -31,618.07 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +98,910.32 | +97,515.70 | -1,394.62 | -29 | -3 | 6/0 | +21,863.78 | -2,627.71 | +1,233.09 | 29/21 | -24,552.04 |
| `trend_conflict` | early | 22 | +204,665.85 | +168,770.93 | -35,894.92 | -13 | -1 | 4/0 | -23,153.00 | -37,738.22 | +1,843.30 | 13/13 | -59,052.34 |
| `trend_conflict` | later | 23 | -105,755.53 | -71,255.23 | +34,500.30 | -16 | -2 | 2/0 | +45,016.78 | +35,110.51 | -610.21 | 16/8 | +15,321.82 |
| `trend_conflict` | strict | 32 | -31,618.07 | -57,454.53 | -25,836.46 | -19 | -2 | 4/0 | -10,584.76 | -25,673.76 | -162.70 | 19/14 | -45,014.94 |
| `unconfirmed_recovery` | all | 45 | +98,910.32 | +5,844.27 | -93,066.05 | -40 | -7 | 7/0 | -56,946.77 | -80,854.80 | -12,211.25 | 40/36 | -112,578.86 |
| `unconfirmed_recovery` | early | 22 | +204,665.85 | +107,718.66 | -96,947.19 | -20 | -2 | 4/0 | -74,977.91 | -95,575.23 | -1,371.96 | 20/24 | -116,460.00 |
| `unconfirmed_recovery` | later | 23 | -105,755.53 | -101,874.39 | +3,881.14 | -20 | -5 | 3/0 | +18,031.14 | +14,720.43 | -10,839.29 | 20/12 | -12,493.51 |
| `unconfirmed_recovery` | strict | 32 | -31,618.07 | -27,701.33 | +3,916.74 | -29 | -6 | 3/0 | +26,520.83 | +10,760.74 | -6,844.00 | 29/21 | -15,596.07 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `89` across `16` active days
- Trades with positive `peak_pts > 0` that ended negative: **`56`** (of which `≥+5%`: **`21`**, `≥+10%`: **`5`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`4`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | -16,513.25 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +8,758.75 | +14,872.00 | pnl_rs(gross) |
| 2026-12-18 | 2 | +3,630.25 | +5,167.50 | pnl_rs(gross) |
| 2026-12-21 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 12 | +60,664.50 | +71,760.00 | pnl_rs(gross) |
| 2026-12-23 | 3 | -2,460.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -1,332.50 | +20,520.50 | pnl_rs(gross) |
| 2026-12-28 | 0 | +0.00 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (0 closes, day close `+0.00`, closed peak `+0.00`, metric `pnl_rs(gross)`)
