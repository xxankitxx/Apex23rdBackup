# Agent 135 Evidence Dossier — `spot_orb45`

- **Cluster**: `01_live_pair_and_edge`
- **Family**: Opening range breakout
- **Code pointer**: `apex/engine/paper.py evaluate_orb and check_exit`
- **Exact mechanic (Doc 209/choices)**: The 45-minute range break records its direction in orb_done before the purchase is filled. The premium hard stop is 10%.
- **Prior candidate hypothesis (treat as unverified)**: After a failed unfilled attempt, test a single rearm only on a fresh return inside and a second break within original eligibility. Preserve one filled trade per side. | Risk: The second crossing can be late and more expensive. | Check: Reject if the new orders lose net after displacement or any side can fill twice.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `14 of 32`, losing days `11 of 28`, avg `+1.86`, ex-best2 `-2.22`, cause: entry side wrong from the start (stops); one +92.8 % trade, itself caused by the late range window, carries the record, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +70,314.89 | +83,772.00 | +13,457.11 | +1,562.55 | +0.00 | 21/21/3 | +8,453.80 | -76,751.65 | 49 (25/24/0, 49.0%) | 0 | 0/0 | 2026-10-28 (+32,882.54) / 2026-11-02 (-18,933.44) |
| Early 22d (≤20 Nov) | 22 | +86,312.86 | +93,502.50 | +7,189.64 | +3,923.31 | +6,968.10 | 12/9/1 | +24,451.77 | -58,465.61 | 26 (14/12/0, 46.2%) | 0 | 0/0 | 2026-10-28 (+32,882.54) / 2026-11-02 (-18,933.44) |
| Later 23d (≥23 Nov) | 23 | -15,997.97 | -9,730.50 | +6,267.47 | -695.56 | -4,159.53 | 9/12/2 | -59,552.31 | -57,246.30 | 23 (11/12/0, 52.2%) | 0 | 0/0 | 2026-11-25 (+28,942.02) / 2026-12-22 (-12,003.04) |
| 21–24 Dec | 4 | -16,075.44 | -14,742.00 | +1,333.44 | -4,018.86 | -7,394.69 | 1/3/0 | -22,632.89 | -26,792.42 | 5 (2/3/0, 60.0%) | 0 | 0/0 | 2026-12-24 (+10,716.98) / 2026-12-22 (-12,003.04) |
| Strict whole | 32 | -12,397.77 | -3,711.50 | +8,686.27 | -387.43 | -4,596.64 | 12/17/3 | -63,415.62 | -52,615.39 | 32 (14/18/0, 56.2%) | 0 | 0/0 | 2026-11-25 (+28,942.02) / 2026-12-22 (-12,003.04) |
- Defective 19 Oct (excluded above): `-9,479.38`, closes `1`
- Stale exits: `0`, gap trades: `9`; fill-basis counts: `{'source/source': 49}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+83,772.00` → after-fee `+70,314.89` (fees `+13,457.11`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+1,562.55` vs `conductor` `-3,305.81`, vs `futures_only` `-1,528.63`, vs `random_entry` `+5,429.62`
- Daily Pearson corr: vs `conductor` `0.482`, vs `futures_only` `0.164`, vs `random_entry` `0.046`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `spot_orb45_r005` (100.0%, 49/49 vs 49), `spot_orb45_r003` (89.8%, 44/49 vs 44), `conductor_pp` (28.4%, 44/49 vs 150), `conductor` (27.8%, 47/49 vs 167), `conductor_pf` (27.5%, 47/49 vs 169)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP (premium -10.1 %, hard stop -10 %)` | 8 | 0.0% | -74,807.47 | -9,350.93 | +1,965.22 |
| `STOP (premium -10.8 %, hard stop -10 %)` | 3 | 0.0% | -31,532.50 | -10,510.83 | +758.25 |
| `BOOK at 25600 25600.0` | 3 | 100.0% | +15,793.98 | +5,264.66 | +820.02 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 2 | 0.0% | -19,311.20 | -9,655.60 | +503.45 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 2 | 0.0% | -20,263.83 | -10,131.92 | +510.33 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 2 | 0.0% | -19,857.77 | -9,928.88 | +513.77 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 2 | 0.0% | -20,239.50 | -10,119.75 | +525.00 |
| `LOCK (211.10 fell 10.5 % from best 235.90; armed +18 % at 10:12:39)` | 1 | 100.0% | +9,524.97 | +9,524.97 | +303.03 |
| `BOOK at PDL 22555.1` | 1 | 100.0% | +11,798.84 | +11,798.84 | +291.16 |
| `BOOK at 22700 22700.0 (locked +18 % at 10:08:35)` | 1 | 100.0% | +17,950.73 | +17,950.73 | +301.27 |
| `BOOK at PDH 22794.9 (locked +18 % at 10:01:24)` | 1 | 100.0% | +18,178.98 | +18,178.98 | +307.02 |
| `LOCK (72.70 fell 11.1 % from best 81.75; armed +18 % at 14:15:26)` | 1 | 100.0% | +10,799.57 | +10,799.57 | +344.68 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 14 | 16 | 10/6 | +63,858.65 | +31,301.16 | 2 | +29,039.38 |
| `COMPRESSION` | 9 | 9 | 4/5 | -728.48 | -32,297.89 | 1 | -5,504.55 |
| `EXHAUSTION` | 8 | 8 | 4/4 | +5,215.90 | -13,986.58 | 1 | -5,384.26 |
| `RANGE` | 7 | 7 | 2/5 | -17,638.06 | -32,967.53 | 0 | -17,371.70 |
| `UNCERTAIN` | 6 | 6 | 3/3 | +2,146.57 | -16,425.08 | 0 | -25,248.01 |
| `BREAKOUT` | 3 | 3 | 2/1 | +10,567.03 | -4,149.30 | 0 | +10,567.03 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 23t, 61%W, +131,357.68, `PE`: 26t, 42%W, -61,042.79
- **Month**: `2026-10`: 11t, 82%W, +129,166.59 (fees +3,274.16), `2026-11`: 19t, 42%W, -12,534.26 (fees +5,065.76), `2026-12`: 19t, 42%W, -46,317.44 (fees +5,117.19)
- **Entry IST**: `09:45-10:29`: 29t, 52%W, +27,090.67, `10:30-11:59`: 9t, 44%W, +7,692.90, `12:00-13:59`: 8t, 50%W, +27,213.20, `14:00-14:59`: 3t, 67%W, +8,318.12
- **Hold sec**: `30-119s`: 11t, 45%W, -6,214.73, `120-599s`: 13t, 46%W, -10,100.70, `600-1799s`: 17t, 59%W, +37,747.41, `>=1800s`: 8t, 50%W, +48,882.91

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-30 `22950CE` 2716.4s `BOOK at 23100 23100.0 (locked +18 % at 11:48:32)` `+32,218.28`; 2026-11-25 `25750CE` 2615.8s `BOOK at 25900 25900.0 (locked +18 % at 10:55:11)` `+28,942.02`; 2026-10-28 `22650CE` 973.8s `BOOK at PDC 22762.7 (locked +18 % at 12:59:20)` `+23,383.49`; 2026-11-05 `24400CE` 3341.0s `BOOK at 24500 24500.0 (locked +18 % at 13:20:21)` `+19,699.11`; 2026-10-27 `22700CE` 49.0s `BOOK at PDH 22794.9 (locked +18 % at 10:01:24)` `+18,178.98`
**Losers**: 2026-12-04 `25650CE` 112.4s `STOP (premium -12.4 %, hard stop -10 %)` `-12,927.81`; 2026-12-22 `25500PE` 90.8s `STOP (premium -12.1 %, hard stop -10 %)` `-12,003.04`; 2026-11-17 `25300CE` 59.5s `STOP (premium -11.5 %, hard stop -10 %)` `-11,682.12`; 2026-12-21 `25650PE` 1318.1s `STOP (premium -10.8 %, hard stop -10 %)` `-10,629.85`; 2026-11-23 `25650PE` 382.9s `STOP (premium -10.8 %, hard stop -10 %)` `-10,622.62`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +63,421.61 | +38,349.29 | -25,072.32 | 3 | 3 | 0/0 | -25,067.09 | -29,586.32 | +4,514.00 | 0/0 | -33,958.91 |
| `failed_followthrough` | early | 22 | +84,980.42 | +80,781.68 | -4,198.74 | 1 | 1 | 0/0 | -4,245.79 | -8,712.74 | +4,514.00 | 0/0 | -13,085.33 |
| `failed_followthrough` | later | 23 | -21,558.81 | -42,432.39 | -20,873.58 | 2 | 2 | 0/0 | -20,821.30 | -20,873.58 | +0.00 | 0/0 | -24,247.09 |
| `failed_followthrough` | strict | 32 | -13,902.11 | -32,200.15 | -18,298.04 | 2 | 2 | 0/0 | -18,252.21 | -18,298.04 | +0.00 | 0/0 | -21,671.55 |
| `failed_thrust` | all | 45 | +63,421.61 | +70,441.52 | +7,019.91 | -1 | -1 | 0/0 | +7,478.97 | +7,019.91 | +0.00 | 1/0 | +0.00 |
| `failed_thrust` | early | 22 | +84,980.42 | +92,000.33 | +7,019.91 | -1 | -1 | 0/0 | +7,478.97 | +7,019.91 | +0.00 | 1/0 | +0.00 |
| `failed_thrust` | later | 23 | -21,558.81 | -21,558.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | strict | 32 | -13,902.11 | -6,882.20 | +7,019.91 | -1 | -1 | 0/0 | +7,478.97 | +7,019.91 | +0.00 | 1/0 | +0.00 |
| `premium_refusal` | all | 45 | +63,421.61 | +63,421.61 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | +84,980.42 | +84,980.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -21,558.81 | -21,558.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -13,902.11 | -13,902.11 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +63,421.61 | +63,421.61 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +84,980.42 | +84,980.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -21,558.81 | -21,558.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -13,902.11 | -13,902.11 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +63,421.61 | +63,421.61 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | +84,980.42 | +84,980.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 23 | -21,558.81 | -21,558.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | -13,902.11 | -13,902.11 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 45 | +63,421.61 | +63,421.61 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | early | 22 | +84,980.42 | +84,980.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 23 | -21,558.81 | -21,558.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 32 | -13,902.11 | -13,902.11 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `20` across `17` active days
- Trades with positive `peak_pts > 0` that ended negative: **`8`** (of which `≥+5%`: **`4`**, `≥+10%`: **`3`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 1 | -9,191.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 1 | +8,424.00 | +8,424.00 | pnl_rs(gross) |
| 2026-12-18 | 1 | +11,700.00 | +11,700.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | -10,218.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 1 | -11,651.25 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 2 | -3,636.75 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 1 | +11,082.50 | +11,082.50 | pnl_rs(gross) |
| 2026-12-28 | 2 | +13,494.00 | +13,494.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+13,494.00`, closed peak `+13,494.00`, metric `pnl_rs(gross)`)
- 10:05:26→10:09:23 `NIFTY|OPT|2026-12-29|25300|PE` 137.65→123.25 | peak `+1.85 pts (+1.3%)` worst `-14.400000000000006` | `STOP (premium -10.5 %, hard stop -10 %)` | **-10,296.00**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 136.65→173.25 | peak `+55.65 pts (+40.7%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+23,790.00**
