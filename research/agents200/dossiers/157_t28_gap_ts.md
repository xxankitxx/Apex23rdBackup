# Agent 157 Evidence Dossier — `t28_gap_ts`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Post-gap progress
- **Code pointer**: `apex/engine/paper.py _track_gap and _hard_stop_gain_trail`
- **Exact mechanic (Doc 209/choices)**: The gap check is paired with a 240-second progress exit.
- **Prior candidate hypothesis (treat as unverified)**: Charge the discretionary progress clock only for observable premium intervals. Keep emergency and session exits on the original clock. | Risk: A thin option can retain the slot too long. | Check: Reject if affected holds increase occupied time without improving net after including displaced entries.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `116 of 185`, losing days `21 of 29`, avg `-0.18`, ex-best2 `-0.61`, cause: same as t28_ts, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +132,083.12 | +217,746.75 | +85,663.63 | +2,935.18 | -2,682.91 | 18/26/1 | -63,264.67 | -290,520.24 | 302 (118/184/0, 60.9%) | 0 | 0/0 | 2026-10-23 (+99,087.47) / 2026-12-01 (-53,146.22) |
| Early 22d (≤20 Nov) | 22 | +419,424.31 | +463,229.00 | +43,804.69 | +19,064.74 | +12,542.76 | 15/7/0 | +224,076.52 | -27,705.19 | 137 (69/68/0, 49.6%) | 0 | 0/0 | 2026-10-23 (+99,087.47) / 2026-11-05 (-26,907.07) |
| Later 23d (≥23 Nov) | 23 | -287,341.19 | -245,482.25 | +41,858.94 | -12,493.10 | -10,298.78 | 3/19/1 | -310,334.86 | -290,520.24 | 165 (49/116/0, 70.3%) | 0 | 0/0 | 2026-11-25 (+19,940.89) / 2026-12-01 (-53,146.22) |
| 21–24 Dec | 4 | -34,063.72 | -25,535.25 | +8,528.47 | -8,515.93 | -7,166.51 | 0/4/0 | -31,282.92 | -34,063.72 | 29 (9/20/0, 69.0%) | 0 | 0/0 | 2026-12-21 (-396.09) / 2026-12-23 (-19,334.61) |
| Strict whole | 32 | -137,674.23 | -79,075.75 | +58,598.48 | -4,302.32 | -9,455.31 | 9/22/1 | -258,605.08 | -285,175.50 | 216 (75/141/0, 65.3%) | 0 | 0/0 | 2026-11-17 (+77,697.36) / 2026-12-01 (-53,146.22) |
- Defective 19 Oct (excluded above): `+104,220.02`, closes `14`
- Stale exits: `0`, gap trades: `33`; fill-basis counts: `{'source/source': 302}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+217,746.75` → after-fee `+132,083.12` (fees `+85,663.63`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+2,935.18` vs `conductor` `-1,933.18`, vs `futures_only` `-156.00`, vs `random_entry` `+6,802.25`
- Daily Pearson corr: vs `conductor` `0.436`, vs `futures_only` `-0.102`, vs `random_entry` `-0.028`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `t28_ts` (98.4%, 301/302 vs 305), `t28_gap` (97.7%, 297/302 vs 299), `lvl_trail_re` (96.1%, 296/302 vs 302), `t28_mh15` (95.2%, 297/302 vs 307), `t28_bidpile` (94.8%, 289/302 vs 292), `t28_tt8` (92.4%, 290/302 vs 302)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 83 | 22.9% | -314,153.92 | -3,784.99 | +23,395.92 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 16 | 0.0% | -155,671.01 | -9,729.44 | +4,484.26 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 8 | 0.0% | -71,943.76 | -8,992.97 | +1,997.26 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 6 | 0.0% | -58,362.85 | -9,727.14 | +1,500.85 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 5 | 0.0% | -48,359.34 | -9,671.87 | +1,357.84 |
| `TIME (no progress: best +1.2 % in 4 min)` | 4 | 0.0% | -29,809.32 | -7,452.33 | +1,147.57 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 4 | 0.0% | -37,902.75 | -9,475.69 | +973.00 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 4 | 0.0% | -41,255.67 | -10,313.92 | +1,088.92 |
| `STOP` | 3 | 0.0% | -17,888.78 | -5,962.93 | +667.03 |
| `STOP (premium -11.2 %, hard stop -10 %)` | 3 | 0.0% | -35,310.58 | -11,770.19 | +850.83 |
| `STOP (premium -10.8 %, hard stop -10 %)` | 2 | 0.0% | -17,671.53 | -8,835.76 | +440.03 |
| `TIME (no progress: best +1.4 % in 4 min)` | 2 | 0.0% | -8,435.69 | -4,217.85 | +505.69 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 108 | 41/67 | +134,055.14 | +55,452.02 | 13 | -19,971.91 |
| `UNCERTAIN` | 23 | 57 | 25/32 | +91,333.98 | +28,457.97 | 4 | -39,220.84 |
| `COMPRESSION` | 28 | 54 | 23/31 | +44,207.42 | +24,427.90 | 4 | +13,872.96 |
| `RANGE` | 20 | 43 | 13/30 | -163,383.95 | -185,776.94 | 1 | -125,728.45 |
| `WARMING` | 15 | 19 | 6/13 | -45,244.80 | -72,168.73 | 0 | -47,746.75 |
| `EXHAUSTION` | 7 | 12 | 3/9 | -49,487.15 | -47,107.37 | 0 | -20,734.76 |
| `BREAKOUT` | 4 | 9 | 2/7 | +50,805.29 | -44,214.04 | 2 | +68,803.71 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 139t, 40%W, +68,882.56, `PE`: 163t, 37%W, +63,200.56
- **Month**: `2026-10`: 52t, 50%W, +170,269.34 (fees +15,994.66), `2026-11`: 120t, 45%W, +213,646.99 (fees +36,265.01), `2026-12`: 130t, 28%W, -251,833.21 (fees +33,403.96)
- **Entry IST**: `09:15-09:44`: 39t, 41%W, +84,206.52, `09:45-10:29`: 45t, 29%W, -135,232.05, `10:30-11:59`: 82t, 39%W, -6,874.82, `12:00-13:59`: 95t, 43%W, +186,150.01, `14:00-14:59`: 41t, 34%W, +3,833.46
- **Hold sec**: `<30s`: 15t, 7%W, -100,472.04, `30-119s`: 87t, 18%W, -359,538.63, `120-599s`: 131t, 44%W, +281,504.37, `600-1799s`: 51t, 65%W, +271,212.86, `>=1800s`: 18t, 44%W, +39,376.56

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25400PE` 76.2s `LOCK (49.20 fell 12.5 % from best 56.25; armed +18 % at 13:08:34)` `+70,377.60`; 2026-11-09 `24950CE` 256.6s `LOCK (73.30 fell 11.1 % from best 82.45; armed +18 % at 14:12:51)` `+64,132.55`; 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-11-17 `25450PE` 298.3s `LOCK (55.65 fell 10.5 % from best 62.20; armed +18 % at 13:03:46)` `+55,205.49`; 2026-10-23 `22450CE` 1892.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:37:35)` `+47,282.38`
**Losers**: 2026-11-17 `25350CE` 36.0s `STOP (premium -11.3 %, hard stop -10 %)` `-26,291.53`; 2026-11-09 `25100PE` 89.2s `STOP (premium -11.4 %, hard stop -10 %)` `-25,860.54`; 2026-11-17 `25350PE` 10.0s `TRAIL` `-20,234.65`; 2026-10-23 `22450CE` 1715.6s `STOP (premium -11.1 %, hard stop -10 %)` `-19,620.60`; 2026-12-15 `25950PE` 83.6s `STOP (premium -12.6 %, hard stop -10 %)` `-17,458.05`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +62,285.93 | +71,533.40 | +9,247.47 | 3 | 0 | 0/0 | +8,579.44 | +14,856.42 | -5,608.95 | 0/0 | +2,274.39 |
| `failed_followthrough` | early | 22 | +357,959.98 | +349,699.08 | -8,260.90 | 2 | 1 | 0/0 | -8,662.87 | -6,370.73 | -1,890.17 | 0/0 | -14,429.01 |
| `failed_followthrough` | later | 23 | -295,674.05 | -278,165.68 | +17,508.37 | 1 | -1 | 0/0 | +17,242.31 | +21,227.15 | -3,718.78 | 0/0 | +10,535.29 |
| `failed_followthrough` | strict | 32 | -170,726.04 | -161,328.45 | +9,397.59 | 1 | 0 | 0/0 | +9,128.38 | +17,393.02 | -7,995.43 | 0/0 | +5,162.57 |
| `failed_thrust` | all | 45 | +62,285.93 | +24,631.99 | -37,653.94 | -38 | -2 | 6/0 | -7,968.14 | -24,818.96 | -12,834.98 | 38/22 | -97,044.44 |
| `failed_thrust` | early | 22 | +357,959.98 | +209,280.87 | -148,679.11 | -12 | 0 | 4/0 | -131,673.40 | -127,804.65 | -20,874.46 | 12/15 | -166,986.37 |
| `failed_thrust` | later | 23 | -295,674.05 | -184,648.88 | +111,025.17 | -26 | -2 | 2/0 | +123,705.26 | +102,985.69 | +8,039.48 | 26/7 | +51,634.67 |
| `failed_thrust` | strict | 32 | -170,726.04 | -106,955.97 | +63,770.07 | -31 | -1 | 3/0 | +81,935.40 | +63,760.85 | +9.22 | 31/14 | +4,379.57 |
| `premium_refusal` | all | 45 | +62,285.93 | +75,615.21 | +13,329.28 | -1 | 0 | 0/0 | +13,307.36 | +10,579.65 | +2,749.63 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | +357,959.98 | +371,289.26 | +13,329.28 | -1 | 0 | 0/0 | +13,307.36 | +10,579.65 | +2,749.63 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -295,674.05 | -295,674.05 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -170,726.04 | -170,726.04 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +62,285.93 | +62,285.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +357,959.98 | +357,959.98 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -295,674.05 | -295,674.05 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -170,726.04 | -170,726.04 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +62,285.93 | +40,894.28 | -21,391.65 | -39 | -1 | 8/0 | +6,145.25 | -17,332.38 | -4,059.27 | 39/22 | -42,748.58 |
| `trend_conflict` | early | 22 | +357,959.98 | +279,968.50 | -77,991.48 | -15 | 0 | 5/0 | -64,022.99 | -76,748.96 | -1,242.52 | 15/14 | -94,468.69 |
| `trend_conflict` | later | 23 | -295,674.05 | -239,074.22 | +56,599.83 | -24 | -1 | 3/0 | +70,168.24 | +59,416.58 | -2,816.75 | 24/8 | +35,242.90 |
| `trend_conflict` | strict | 32 | -170,726.04 | -140,715.74 | +30,010.30 | -28 | -2 | 4/0 | +47,073.85 | +35,293.12 | -5,282.82 | 28/12 | +8,653.37 |
| `unconfirmed_recovery` | all | 45 | +62,285.93 | +13,900.40 | -48,385.53 | -59 | -3 | 8/0 | -3,040.48 | -34,652.41 | -13,733.12 | 59/43 | -79,847.90 |
| `unconfirmed_recovery` | early | 22 | +357,959.98 | +264,987.35 | -92,972.63 | -27 | -2 | 4/0 | -65,716.49 | -79,660.55 | -13,312.08 | 27/28 | -124,435.00 |
| `unconfirmed_recovery` | later | 23 | -295,674.05 | -251,086.95 | +44,587.10 | -32 | -1 | 4/0 | +62,676.01 | +45,008.14 | -421.04 | 32/15 | +28,066.27 |
| `unconfirmed_recovery` | strict | 32 | -170,726.04 | -112,173.86 | +58,552.18 | -43 | -3 | 3/0 | +85,493.02 | +61,121.16 | -2,568.98 | 43/24 | +27,089.81 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `125` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`84`** (of which `≥+5%`: **`36`**, `≥+10%`: **`9`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`5`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -26,042.25 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +8,157.50 | +25,480.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -5,716.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 20 | +31,443.75 | +36,166.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | -18,245.50 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -1,332.50 | +20,520.50 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
