# Agent 146 Evidence Dossier — `t28_bidpile`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Bid quantity change
- **Code pointer**: `apex/engine/paper.py flow_veto`
- **Exact mechanic (Doc 209/choices)**: The configured 30-second relative bid quantity threshold is 0.007.
- **Prior candidate hypothesis (treat as unverified)**: Separate replenishment with an improving executable bid from quantity that vanishes on the next update. Do not infer executions from cancellations. | Risk: Waiting for the next update may miss the move. | Check: Reject if retained replenishment events do not earn more than their added spread cost.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `111 of 177`, losing days `23 of 29`, avg `-0.56`, ex-best2 `-0.94`, cause: same as t28_gap; check almost never acts, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +181,136.10 | +264,290.00 | +83,153.90 | +4,025.25 | -7,213.38 | 17/27/1 | -54,466.70 | -268,431.41 | 292 (120/172/0, 58.9%) | 0 | 0/0 | 2026-10-23 (+139,342.48) / 2026-12-01 (-38,242.71) |
| Early 22d (≤20 Nov) | 22 | +399,792.70 | +441,603.50 | +41,810.80 | +18,172.40 | +12,542.76 | 14/8/0 | +164,189.90 | -38,451.25 | 131 (68/63/0, 48.1%) | 0 | 0/0 | 2026-10-23 (+139,342.48) / 2026-10-28 (-23,416.13) |
| Later 23d (≥23 Nov) | 23 | -218,656.60 | -177,313.50 | +41,343.10 | -9,506.81 | -10,315.17 | 3/19/1 | -303,855.79 | -268,431.41 | 161 (52/109/0, 67.7%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-01 (-38,242.71) |
| 21–24 Dec | 4 | -26,776.73 | -18,479.50 | +8,297.23 | -6,694.18 | -6,126.57 | 0/4/0 | -23,995.93 | -26,776.73 | 28 (10/18/0, 64.3%) | 0 | 0/0 | 2026-12-21 (-396.09) / 2026-12-23 (-14,127.51) |
| Strict whole | 32 | -86,318.85 | -28,639.00 | +57,679.85 | -2,697.46 | -9,681.60 | 9/22/1 | -230,840.93 | -256,780.80 | 211 (79/132/0, 62.6%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-01 (-38,242.71) |
- Defective 19 Oct (excluded above): `+153,584.44`, closes `12`
- Stale exits: `0`, gap trades: `35`; fill-basis counts: `{'source/source': 292}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+264,290.00` → after-fee `+181,136.10` (fees `+83,153.90`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,025.25` vs `conductor` `-843.11`, vs `futures_only` `+934.07`, vs `random_entry` `+7,892.32`
- Daily Pearson corr: vs `conductor` `0.529`, vs `futures_only` `-0.075`, vs `random_entry` `-0.024`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `t28_gap_ts` (94.8%, 289/292 vs 302), `t28_gap` (94.4%, 287/292 vs 299), `t28_ts` (93.8%, 289/292 vs 305), `lvl_trail_re` (93.5%, 287/292 vs 302), `t28_mh15` (92.0%, 287/292 vs 307), `t28_tt8` (89.2%, 280/292 vs 302)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 80 | 22.5% | -307,144.50 | -3,839.31 | +22,633.00 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 21 | 0.0% | -198,682.83 | -9,461.09 | +5,645.83 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 8 | 0.0% | -72,874.71 | -9,109.34 | +2,018.21 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 7 | 0.0% | -65,992.46 | -9,427.49 | +1,817.96 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 7 | 0.0% | -69,679.64 | -9,954.23 | +1,803.39 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 5 | 0.0% | -47,529.85 | -9,505.97 | +1,214.10 |
| `TIME (15:00 book flatten)` | 5 | 40.0% | +2,221.84 | +444.37 | +1,268.66 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 5 | 0.0% | -51,056.34 | -10,211.27 | +1,334.59 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 4 | 0.0% | -33,934.29 | -8,483.57 | +865.54 |
| `STOP` | 4 | 0.0% | -19,627.62 | -4,906.90 | +901.12 |
| `TIME (expiry day, max hold 10 min)` | 3 | 66.7% | +46,163.28 | +15,387.76 | +938.97 |
| `STOP (premium -11.2 %, hard stop -10 %)` | 3 | 0.0% | -35,310.58 | -11,770.19 | +850.83 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 108 | 43/65 | +95,223.52 | +16,620.40 | 12 | -5,471.09 |
| `UNCERTAIN` | 23 | 56 | 27/29 | +188,587.38 | +75,106.40 | 6 | +7,427.59 |
| `COMPRESSION` | 26 | 49 | 21/28 | +24,461.98 | +7,236.16 | 3 | +1,500.46 |
| `RANGE` | 19 | 39 | 11/28 | -171,347.94 | -193,740.93 | 1 | -131,854.89 |
| `WARMING` | 15 | 19 | 7/12 | -28,387.57 | -55,311.50 | 0 | -47,683.06 |
| `EXHAUSTION` | 7 | 12 | 3/9 | -53,783.20 | -51,134.41 | 0 | -20,911.24 |
| `BREAKOUT` | 4 | 9 | 2/7 | +51,986.73 | -45,474.95 | 2 | +69,985.15 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 132t, 43%W, +128,783.01, `PE`: 160t, 37%W, +52,353.09
- **Month**: `2026-10`: 50t, 50%W, +180,584.42 (fees +15,276.83), `2026-11`: 115t, 45%W, +235,804.48 (fees +34,667.02), `2026-12`: 127t, 31%W, -235,252.80 (fees +33,210.05)
- **Entry IST**: `09:15-09:44`: 39t, 44%W, +89,007.29, `09:45-10:29`: 43t, 28%W, -125,862.66, `10:30-11:59`: 80t, 40%W, +11,656.27, `12:00-13:59`: 91t, 45%W, +231,029.76, `14:00-14:59`: 39t, 36%W, -24,694.56
- **Hold sec**: `<30s`: 15t, 7%W, -93,629.70, `30-119s`: 85t, 18%W, -369,052.70, `120-599s`: 113t, 50%W, +313,646.39, `600-1799s`: 58t, 60%W, +311,133.10, `>=1800s`: 21t, 38%W, +19,039.01

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25400PE` 76.2s `LOCK (49.20 fell 12.5 % from best 56.25; armed +18 % at 13:08:34)` `+72,209.27`; 2026-11-09 `24950CE` 256.6s `LOCK (73.30 fell 11.1 % from best 82.45; armed +18 % at 14:12:51)` `+64,132.55`; 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-11-17 `25450PE` 298.3s `LOCK (55.65 fell 10.5 % from best 62.20; armed +18 % at 13:03:46)` `+56,357.56`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+52,709.97`
**Losers**: 2026-11-17 `25350CE` 36.0s `STOP (premium -11.3 %, hard stop -10 %)` `-26,758.50`; 2026-11-09 `25100PE` 89.2s `STOP (premium -11.4 %, hard stop -10 %)` `-25,860.54`; 2026-11-17 `25350PE` 10.0s `TRAIL` `-20,836.02`; 2026-12-15 `25950PE` 83.6s `STOP (premium -12.6 %, hard stop -10 %)` `-17,458.05`; 2026-10-27 `22700PE` 30.3s `STOP (premium -10.1 %, hard stop -10 %)` `-16,017.45`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +106,740.90 | +114,609.17 | +7,868.27 | 7 | 0 | 0/0 | +7,866.81 | +1,712.70 | +6,155.57 | 0/0 | -2,804.56 |
| `failed_followthrough` | early | 22 | +339,983.51 | +349,914.83 | +9,931.32 | 3 | 1 | 0/0 | +9,417.86 | +1,446.72 | +8,484.60 | 0/0 | -741.51 |
| `failed_followthrough` | later | 23 | -233,242.61 | -235,305.66 | -2,063.05 | 4 | -1 | 0/0 | -1,551.05 | +265.98 | -2,329.03 | 0/0 | -9,036.13 |
| `failed_followthrough` | strict | 32 | -127,007.08 | -129,875.43 | -2,868.35 | 5 | 0 | 0/0 | -2,260.22 | -6,844.35 | +3,976.00 | 0/0 | -13,541.18 |
| `failed_thrust` | all | 45 | +106,740.90 | +57,547.92 | -49,192.98 | -35 | -3 | 5/0 | -20,887.59 | -13,494.41 | -35,698.57 | 35/21 | -108,583.48 |
| `failed_thrust` | early | 22 | +339,983.51 | +211,885.69 | -128,097.82 | -11 | 0 | 3/0 | -112,750.29 | -83,764.69 | -44,333.13 | 11/13 | -146,830.56 |
| `failed_thrust` | later | 23 | -233,242.61 | -154,337.77 | +78,904.84 | -24 | -3 | 2/0 | +91,862.70 | +70,270.28 | +8,634.56 | 24/8 | +19,514.34 |
| `failed_thrust` | strict | 32 | -127,007.08 | -86,083.04 | +40,924.04 | -29 | -2 | 3/0 | +59,405.90 | +37,179.92 | +3,744.12 | 29/15 | -18,466.46 |
| `premium_refusal` | all | 45 | +106,740.90 | +120,070.18 | +13,329.28 | -1 | 0 | 0/0 | +13,307.36 | +10,579.65 | +2,749.63 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | +339,983.51 | +353,312.79 | +13,329.28 | -1 | 0 | 0/0 | +13,307.36 | +10,579.65 | +2,749.63 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -233,242.61 | -233,242.61 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -127,007.08 | -127,007.08 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +106,740.90 | +106,740.90 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +339,983.51 | +339,983.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -233,242.61 | -233,242.61 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -127,007.08 | -127,007.08 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +106,740.90 | +105,210.52 | -1,530.38 | -36 | -1 | 7/0 | +25,699.36 | +11,363.49 | -12,893.87 | 36/24 | -20,708.86 |
| `trend_conflict` | early | 22 | +339,983.51 | +295,227.08 | -44,756.43 | -14 | 1 | 4/0 | -31,594.69 | -35,931.86 | -8,824.57 | 14/14 | -57,460.27 |
| `trend_conflict` | later | 23 | -233,242.61 | -190,016.56 | +43,226.05 | -22 | -2 | 3/0 | +57,294.05 | +47,295.35 | -4,069.30 | 22/10 | +24,047.57 |
| `trend_conflict` | strict | 32 | -127,007.08 | -122,456.26 | +4,550.82 | -25 | -3 | 4/0 | +22,261.80 | +10,656.55 | -6,105.73 | 25/15 | -14,627.66 |
| `unconfirmed_recovery` | all | 45 | +106,740.90 | +25,185.97 | -81,554.93 | -55 | -5 | 8/0 | -37,373.86 | -53,639.59 | -27,915.34 | 55/44 | -121,909.81 |
| `unconfirmed_recovery` | early | 22 | +339,983.51 | +264,303.80 | -75,679.71 | -25 | -2 | 3/0 | -49,513.91 | -60,808.72 | -14,870.99 | 25/28 | -116,034.59 |
| `unconfirmed_recovery` | later | 23 | -233,242.61 | -239,117.83 | -5,875.22 | -30 | -3 | 5/0 | +12,140.05 | +7,169.13 | -13,044.35 | 30/16 | -21,176.39 |
| `unconfirmed_recovery` | strict | 32 | -127,007.08 | -111,090.86 | +15,916.22 | -40 | -5 | 4/0 | +43,008.12 | +30,117.73 | -14,201.51 | 40/26 | -15,240.25 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `120` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`78`** (of which `≥+5%`: **`36`**, `≥+10%`: **`9`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -24,735.75 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +8,758.75 | +14,872.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -5,716.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 19 | +32,129.50 | +36,166.00 | pnl_rs(gross) |
| 2026-12-23 | 4 | -12,704.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -1,332.50 | +20,520.50 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
