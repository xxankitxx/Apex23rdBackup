# Agent 133 Evidence Dossier — `spot_dual_rg`

- **Cluster**: `06_spot_family`
- **Family**: Pullback with range state
- **Code pointer**: `apex/engine/paper.py _pullback_closed and evaluate_pullback`
- **Exact mechanic (Doc 209/choices)**: An active day range state closes the pullback branch.
- **Prior candidate hypothesis (treat as unverified)**: After the range flag clears, rebuild the impulse origin at the last rejection before using the pullback zone again. | Risk: Rebuilding can delay the first continuation. | Check: Reject if post-range retracements measured from the old origin show no excess loss versus the rebuilt origin.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `113 of 188`, losing days `20 of 29`, avg `-0.33`, ex-best2 `-0.84`, cause: Same as spot_dual; the range gate refused only 6 of 194 trades, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -56,111.43 | +29,484.00 | +85,595.43 | -1,246.92 | -8,861.69 | 16/28/1 | -214,701.77 | -288,215.34 | 301 (125/176/0, 58.5%) | 0 | 0/0 | 2026-11-25 (+90,844.48) / 2026-12-08 (-56,278.84) |
| Early 22d (≤20 Nov) | 22 | +142,509.14 | +183,072.50 | +40,563.36 | +6,477.69 | -4,318.80 | 10/12/0 | +20,653.68 | -98,195.00 | 136 (65/71/0, 52.2%) | 0 | 0/0 | 2026-10-23 (+67,745.86) / 2026-10-30 (-45,712.79) |
| Later 23d (≥23 Nov) | 23 | -198,620.57 | -153,588.50 | +45,032.07 | -8,635.68 | -18,359.16 | 6/16/1 | -333,806.78 | -288,215.34 | 165 (60/105/0, 63.6%) | 0 | 0/0 | 2026-11-25 (+90,844.48) / 2026-12-08 (-56,278.84) |
| 21–24 Dec | 4 | -4,226.68 | +6,077.50 | +10,304.18 | -1,056.67 | +3,362.36 | 2/2/0 | -42,735.88 | -42,735.88 | 30 (12/18/0, 60.0%) | 0 | 0/0 | 2026-12-22 (+28,525.26) / 2026-12-23 (-39,476.66) |
| Strict whole | 32 | -177,518.83 | -117,003.25 | +60,515.58 | -5,547.46 | -13,768.56 | 10/21/1 | -322,472.91 | -271,304.33 | 217 (85/132/0, 60.8%) | 0 | 0/0 | 2026-11-25 (+90,844.48) / 2026-12-08 (-56,278.84) |
- Defective 19 Oct (excluded above): `+99,914.60`, closes `13`
- Stale exits: `0`, gap trades: `59`; fill-basis counts: `{'source/source': 301}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+29,484.00` → after-fee `-56,111.43` (fees `+85,595.43`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-1,246.92` vs `conductor` `-6,115.28`, vs `futures_only` `-4,338.10`, vs `random_entry` `+2,620.15`
- Daily Pearson corr: vs `conductor` `0.357`, vs `futures_only` `-0.202`, vs `random_entry` `0.301`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `spot_dual_lvl` (96.5%, 300/301 vs 310), `spot_dual` (95.6%, 301/301 vs 315), `lvl_trail` (90.9%, 299/301 vs 327), `lvl_trail_be` (90.1%, 299/301 vs 330), `lvl_trail_rx_c10` (74.8%, 255/301 vs 295), `t28_st20` (74.4%, 253/301 vs 292)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 135 | 17.8% | -739,695.05 | -5,479.22 | +38,624.55 |
| `TIME (15:00 book flatten)` | 13 | 46.2% | +3,907.89 | +300.61 | +3,433.86 |
| `STOP` | 7 | 0.0% | -53,788.90 | -7,684.13 | +1,723.90 |
| `STOP (impulse origin 25732.2)` | 2 | 0.0% | -25,967.01 | -12,983.51 | +464.26 |
| `STOP (impulse origin 22988.0)` | 1 | 0.0% | -15,321.33 | -15,321.33 | +238.08 |
| `TARGET (22791.8) (locked +18 % at 11:19:20)` | 1 | 100.0% | +50,963.40 | +50,963.40 | +321.60 |
| `LOCK (240.25 fell 10.5 % from best 268.50; armed +18 % at 13:46:07)` | 1 | 100.0% | +13,519.59 | +13,519.59 | +374.16 |
| `LOCK (220.45 fell 11.6 % from best 249.25; armed +18 % at 09:34:32)` | 1 | 100.0% | +5,951.30 | +5,951.30 | +282.20 |
| `STOP (impulse origin 22682.9)` | 1 | 0.0% | -21,113.39 | -21,113.39 | +228.89 |
| `LOCK (228.25 fell 10.5 % from best 255.00; armed +18 % at 11:03:03)` | 1 | 100.0% | +14,158.74 | +14,158.74 | +251.76 |
| `STOP (impulse origin 22676.3)` | 1 | 0.0% | -14,884.55 | -14,884.55 | +246.55 |
| `LOCK (204.30 fell 10.2 % from best 227.60; armed +18 % at 09:31:38)` | 1 | 100.0% | +13,303.82 | +13,303.82 | +294.18 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 37 | 105 | 45/60 | -36,360.39 | -88,195.21 | 11 | -38,612.90 |
| `UNCERTAIN` | 22 | 58 | 26/32 | +197,194.69 | +119,809.35 | 8 | +80,826.73 |
| `COMPRESSION` | 25 | 51 | 22/29 | -266.74 | -27,915.03 | 4 | -18,501.04 |
| `RANGE` | 18 | 43 | 13/30 | -169,222.11 | -198,099.83 | 2 | -125,351.43 |
| `WARMING` | 17 | 21 | 8/13 | -95,918.38 | -135,106.04 | 1 | -97,250.00 |
| `EXHAUSTION` | 7 | 14 | 5/9 | +22,307.63 | -22,765.75 | 2 | +33,421.09 |
| `BREAKOUT` | 6 | 9 | 2/7 | -46,405.88 | -58,164.78 | 0 | -39,553.45 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 135t, 41%W, -95,804.15, `PE`: 166t, 41%W, +39,692.72
- **Month**: `2026-10`: 45t, 51%W, +61,935.58 (fees +13,207.67), `2026-11`: 123t, 46%W, +170,168.33 (fees +35,514.42), `2026-12`: 133t, 33%W, -288,215.34 (fees +36,873.34)
- **Entry IST**: `09:15-09:44`: 42t, 45%W, +94,555.12, `09:45-10:29`: 49t, 31%W, -154,836.53, `10:30-11:59`: 82t, 48%W, +92,767.36, `12:00-13:59`: 92t, 37%W, -79,533.18, `14:00-14:59`: 36t, 44%W, -9,064.20
- **Hold sec**: `<30s`: 14t, 7%W, -84,320.28, `30-119s`: 77t, 17%W, -440,604.88, `120-599s`: 103t, 50%W, +271,129.29, `600-1799s`: 54t, 52%W, +138,063.92, `>=1800s`: 53t, 55%W, +59,620.52

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-23 `22850PE` 1524.9s `TARGET (22542.7) (locked +18 % at 09:45:47)` `+77,817.23`; 2026-11-17 `25500PE` 392.5s `TRAIL (locked +18 % at 13:03:58)` `+66,892.26`; 2026-12-03 `25850PE` 1356.5s `TARGET (25630.4) (locked +18 % at 09:39:37)` `+53,393.53`; 2026-10-21 `23050PE` 5241.3s `TARGET (22791.8) (locked +18 % at 11:19:20)` `+50,963.40`; 2026-11-25 `26000PE` 1625.2s `TARGET (25768.3) (locked +18 % at 12:31:01)` `+50,732.45`
**Losers**: 2026-10-23 `22500PE` 2438.5s `STOP (impulse origin 22460.4)` `-37,831.86`; 2026-12-15 `25900CE` 80.2s `TRAIL` `-32,936.80`; 2026-11-02 `23300PE` 1970.8s `STOP (impulse origin 23284.2)` `-32,714.21`; 2026-11-17 `25450PE` 101.6s `TRAIL` `-30,844.12`; 2026-11-19 `25200PE` 800.3s `STOP (impulse origin 25253.1)` `-27,576.71`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -128,671.18 | -100,398.80 | +28,272.38 | 7 | -4 | 1/0 | +28,400.35 | +8,592.73 | +19,679.65 | 0/0 | +8,340.59 |
| `failed_followthrough` | early | 22 | +75,852.77 | +115,382.04 | +39,529.27 | 3 | -3 | 0/0 | +38,476.96 | +18,859.22 | +20,670.05 | 0/0 | +19,597.48 |
| `failed_followthrough` | later | 23 | -204,523.95 | -215,780.84 | -11,256.89 | 4 | -1 | 1/0 | -10,076.61 | -10,266.49 | -990.40 | 0/0 | -23,752.14 |
| `failed_followthrough` | strict | 32 | -205,021.00 | -199,081.22 | +5,939.78 | 5 | -1 | 1/0 | +6,803.07 | -814.17 | +6,753.95 | 0/0 | -13,992.01 |
| `failed_thrust` | all | 45 | -128,671.18 | -100,879.22 | +27,791.96 | -37 | 0 | 7/0 | +59,413.69 | -17,648.48 | +45,440.44 | 37/22 | -72,810.74 |
| `failed_thrust` | early | 22 | +75,852.77 | -65,736.30 | -141,589.07 | -13 | 1 | 4/0 | -123,322.53 | -173,171.07 | +31,582.00 | 13/16 | -177,738.18 |
| `failed_thrust` | later | 23 | -204,523.95 | -35,142.92 | +169,381.03 | -24 | -1 | 3/0 | +182,736.22 | +155,522.59 | +13,858.44 | 24/6 | +68,778.33 |
| `failed_thrust` | strict | 32 | -205,021.00 | -120,755.65 | +84,265.35 | -29 | 0 | 5/0 | +104,693.95 | +75,067.20 | +9,198.15 | 29/14 | -16,337.35 |
| `premium_refusal` | all | 45 | -128,671.18 | -119,897.45 | +8,773.73 | -1 | -1 | 0/0 | +8,835.78 | +10,053.03 | -1,279.30 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | +75,852.77 | +84,626.50 | +8,773.73 | -1 | -1 | 0/0 | +8,835.78 | +10,053.03 | -1,279.30 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -204,523.95 | -204,523.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -205,021.00 | -205,021.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -128,671.18 | -128,671.18 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +75,852.77 | +75,852.77 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -204,523.95 | -204,523.95 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -205,021.00 | -205,021.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -128,671.18 | -86,427.49 | +42,243.69 | -28 | -4 | 6/0 | +67,015.13 | +49,582.57 | -7,338.88 | 28/26 | -12,851.21 |
| `trend_conflict` | early | 22 | +75,852.77 | +112,252.11 | +36,399.34 | -12 | -2 | 3/0 | +47,578.50 | +35,918.20 | +481.14 | 12/12 | -18,695.56 |
| `trend_conflict` | later | 23 | -204,523.95 | -198,679.60 | +5,844.35 | -16 | -2 | 3/0 | +19,436.63 | +13,664.37 | -7,820.02 | 16/14 | -19,363.31 |
| `trend_conflict` | strict | 32 | -205,021.00 | -196,746.81 | +8,274.19 | -19 | -4 | 4/0 | +24,191.47 | +26,897.50 | -18,623.31 | 19/18 | -23,599.67 |
| `unconfirmed_recovery` | all | 45 | -128,671.18 | -110,430.05 | +18,241.13 | -48 | -6 | 9/0 | +57,483.99 | +33,021.43 | -14,780.30 | 48/42 | -13,632.73 |
| `unconfirmed_recovery` | early | 22 | +75,852.77 | +108,557.33 | +32,704.56 | -23 | -5 | 5/0 | +55,841.46 | +33,985.79 | -1,281.23 | 23/24 | +830.70 |
| `unconfirmed_recovery` | later | 23 | -204,523.95 | -218,987.38 | -14,463.43 | -25 | -1 | 4/0 | +1,642.53 | -964.36 | -13,499.07 | 25/18 | -38,513.07 |
| `unconfirmed_recovery` | strict | 32 | -205,021.00 | -177,889.34 | +27,131.66 | -33 | -4 | 4/0 | +51,858.46 | +36,361.03 | -9,229.37 | 33/27 | -4,742.20 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `128` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`81`** (of which `≥+5%`: **`45`**, `≥+10%`: **`13`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`7`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | +939.25 | +15,083.25 | pnl_rs(gross) |
| 2026-12-17 | 5 | -16,360.50 | +9,204.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -39,438.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +10,270.00 | +10,270.00 | pnl_rs(gross) |
| 2026-12-22 | 21 | +92,878.50 | +132,450.50 | pnl_rs(gross) |
| 2026-12-23 | 4 | -37,531.00 | +7,228.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -2,535.00 | +26,598.00 | pnl_rs(gross) |
| 2026-12-28 | 2 | -12,844.00 | +6,903.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `-12,844.00`, closed peak `+6,903.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:50:35 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→129.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `LOCK (129.35 fell 10.1 % from best 143.90; armed +18 % at 09:47:55)` | **+6,903.00**
- 10:14:54→10:17:26 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→88.55 | peak `+0.55 pts (+0.5%)` worst `-21.700000000000003` | `STOP (impulse origin 25241.0)` | **-19,747.00**
