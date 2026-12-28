# Agent 147 Evidence Dossier — `t28_cheap`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Premium room and recent high
- **Code pointer**: `apex/engine/paper.py flow_veto`
- **Exact mechanic (Doc 209/choices)**: The recent-high and required-move tests both apply.
- **Prior candidate hypothesis (treat as unverified)**: When only the high rule objects, test a cheaper same-expiry contract that independently clears both original tests using the current full ask. | Risk: Strike substitution can sacrifice delta. | Check: Reject if alternative-contract net fails to exceed the original rejection outcome including displaced trades.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `95 of 160`, losing days `19 of 27`, avg `+0.11`, ex-best2 `-0.50`, cause: no entries of its own: t28_req on normal days, nearly t28_nohigh on expiry days, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +238,116.32 | +312,289.25 | +74,172.93 | +5,291.47 | -1,719.45 | 18/24/3 | +51,213.69 | -115,586.32 | 253 (109/144/0, 56.9%) | 0 | 0/0 | 2026-10-23 (+113,237.10) / 2026-12-08 (-30,945.41) |
| Early 22d (≤20 Nov) | 22 | +247,146.46 | +280,523.75 | +33,377.29 | +11,233.93 | +74.17 | 11/10/1 | +69,299.35 | -44,325.84 | 116 (60/56/0, 48.3%) | 0 | 0/0 | 2026-10-23 (+113,237.10) / 2026-11-03 (-21,707.96) |
| Later 23d (≥23 Nov) | 23 | -9,030.14 | +31,765.50 | +40,795.64 | -392.61 | -3,528.67 | 7/14/2 | -120,316.30 | -115,586.32 | 137 (49/88/0, 64.2%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-30,945.41) |
| 21–24 Dec | 4 | +15,750.97 | +23,913.50 | +8,162.53 | +3,937.74 | +3,621.39 | 2/2/0 | -14,523.60 | -14,127.51 | 25 (9/16/0, 64.0%) | 0 | 0/0 | 2026-12-22 (+22,635.70) / 2026-12-23 (-14,127.51) |
| Strict whole | 32 | +30,461.00 | +83,820.75 | +53,359.75 | +951.91 | -4,304.12 | 11/18/3 | -86,438.02 | -123,778.21 | 182 (73/109/0, 59.9%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-30,945.41) |
- Defective 19 Oct (excluded above): `+153,584.44`, closes `12`
- Stale exits: `0`, gap trades: `30`; fill-basis counts: `{'source/source': 253}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+312,289.25` → after-fee `+238,116.32` (fees `+74,172.93`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+5,291.47` vs `conductor` `+423.11`, vs `futures_only` `+2,200.29`, vs `random_entry` `+9,158.54`
- Daily Pearson corr: vs `conductor` `0.633`, vs `futures_only` `-0.015`, vs `random_entry` `0.194`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `t28_nohigh` (89.7%, 252/253 vs 280), `t28_req` (78.8%, 231/253 vs 271), `t28_gap` (70.9%, 229/253 vs 299), `lvl_trail_re` (69.7%, 228/253 vs 302), `t28_gap_ts` (69.2%, 227/253 vs 302), `t28_mh15` (68.7%, 228/253 vs 307)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 74 | 18.9% | -321,893.45 | -4,349.91 | +21,229.45 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 19 | 0.0% | -190,249.47 | -10,013.13 | +4,957.22 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 5 | 0.0% | -57,426.80 | -11,485.36 | +1,504.05 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 5 | 0.0% | -43,161.79 | -8,632.36 | +1,236.79 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 5 | 0.0% | -46,672.16 | -9,334.43 | +1,194.91 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 4 | 0.0% | -36,878.34 | -9,219.58 | +978.84 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 4 | 0.0% | -45,051.21 | -11,262.80 | +1,166.46 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 3 | 0.0% | -32,261.50 | -10,753.83 | +785.25 |
| `STOP` | 3 | 0.0% | -19,662.30 | -6,554.10 | +714.80 |
| `STOP (premium -11.2 %, hard stop -10 %)` | 3 | 0.0% | -46,748.84 | -15,582.95 | +1,112.34 |
| `TIME (expiry day, max hold 10 min)` | 2 | 100.0% | +57,069.79 | +28,534.90 | +666.46 |
| `TIME (15:00 book flatten)` | 2 | 50.0% | +1,636.57 | +818.28 | +540.93 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 36 | 84 | 35/49 | +90,889.61 | +33,709.02 | 9 | +19,254.23 |
| `UNCERTAIN` | 19 | 54 | 28/26 | +231,337.34 | +123,484.38 | 7 | +91,771.08 |
| `COMPRESSION` | 24 | 44 | 22/22 | +91,758.64 | +65,267.78 | 4 | +60,112.25 |
| `RANGE` | 18 | 38 | 10/28 | -136,654.89 | -183,864.45 | 2 | -107,340.19 |
| `WARMING` | 15 | 19 | 7/12 | -43,200.27 | -70,124.20 | 0 | -62,258.36 |
| `EXHAUSTION` | 6 | 9 | 3/6 | -22,817.17 | -35,770.10 | 1 | +7,844.86 |
| `BREAKOUT` | 3 | 5 | 0/5 | -47,408.96 | -38,484.77 | 0 | -26,846.08 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 115t, 45%W, +144,410.08, `PE`: 138t, 38%W, +93,706.24
- **Month**: `2026-10`: 45t, 51%W, +208,848.41 (fees +14,319.34), `2026-11`: 98t, 45%W, +64,211.71 (fees +25,894.54), `2026-12`: 110t, 35%W, -34,943.80 (fees +33,959.05)
- **Entry IST**: `09:15-09:44`: 37t, 49%W, +134,782.46, `09:45-10:29`: 44t, 34%W, -58,525.85, `10:30-11:59`: 66t, 36%W, +14,827.92, `12:00-13:59`: 76t, 49%W, +243,041.54, `14:00-14:59`: 30t, 37%W, -96,009.75
- **Hold sec**: `<30s`: 11t, 9%W, -46,998.28, `30-119s`: 75t, 15%W, -536,074.06, `120-599s`: 97t, 51%W, +400,865.60, `600-1799s`: 54t, 69%W, +379,532.58, `>=1800s`: 16t, 44%W, +40,790.48

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-12-15 `25900PE` 291.9s `LOCK (115.20 fell 10.4 % from best 128.55; armed +18 % at 09:53:06)` `+48,376.54`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+46,848.07`; 2026-12-15 `25900CE` 347.8s `LOCK (104.70 fell 10.9 % from best 117.50; armed +18 % at 13:13:39)` `+46,772.49`; 2026-12-01 `25850CE` 314.5s `TRAIL (locked +18 % at 12:15:05)` `+42,300.02`
**Losers**: 2026-12-15 `25950PE` 83.6s `STOP (premium -12.6 %, hard stop -10 %)` `-26,823.32`; 2026-12-01 `25950PE` 114.6s `TRAIL` `-21,824.98`; 2026-12-15 `25900CE` 56.0s `STOP (premium -11.2 %, hard stop -10 %)` `-20,610.52`; 2026-10-23 `22450CE` 1715.6s `STOP (premium -11.1 %, hard stop -10 %)` `-19,620.60`; 2026-10-27 `22700PE` 30.3s `STOP (premium -10.1 %, hard stop -10 %)` `-18,607.22`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +163,904.30 | +165,370.78 | +1,466.48 | 5 | 0 | 0/0 | +2,319.21 | -765.54 | +2,232.02 | 0/0 | -9,114.00 |
| `failed_followthrough` | early | 22 | +195,316.78 | +209,424.53 | +14,107.75 | 2 | 0 | 0/0 | +13,834.09 | +7,645.54 | +6,462.21 | 0/0 | +3,527.27 |
| `failed_followthrough` | later | 23 | -31,412.48 | -44,053.75 | -12,641.27 | 3 | 0 | 0/0 | -11,514.88 | -8,411.08 | -4,230.19 | 0/0 | -19,170.60 |
| `failed_followthrough` | strict | 32 | -17,462.21 | -26,536.01 | -9,073.80 | 4 | 0 | 0/0 | -7,998.84 | -8,122.39 | -951.41 | 0/0 | -19,654.28 |
| `failed_thrust` | all | 45 | +163,904.30 | +191,272.17 | +27,367.87 | -34 | -2 | 5/0 | +55,370.15 | +32,648.31 | -5,280.44 | 34/20 | -61,940.05 |
| `failed_thrust` | early | 22 | +195,316.78 | +151,410.57 | -43,906.21 | -11 | -2 | 2/0 | -32,230.07 | -24,981.49 | -18,924.72 | 11/11 | -64,700.71 |
| `failed_thrust` | later | 23 | -31,412.48 | +39,861.60 | +71,274.08 | -23 | 0 | 3/0 | +87,600.22 | +57,629.80 | +13,644.28 | 23/9 | -18,033.84 |
| `failed_thrust` | strict | 32 | -17,462.21 | +32,411.89 | +49,874.10 | -29 | -1 | 4/0 | +71,783.62 | +43,250.60 | +6,623.50 | 29/15 | -39,433.82 |
| `premium_refusal` | all | 45 | +163,904.30 | +178,897.56 | +14,993.26 | -1 | 0 | 0/0 | +15,021.76 | +10,053.03 | +4,940.23 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | +195,316.78 | +210,310.04 | +14,993.26 | -1 | 0 | 0/0 | +15,021.76 | +10,053.03 | +4,940.23 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -31,412.48 | -31,412.48 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -17,462.21 | -17,462.21 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +163,904.30 | +163,904.30 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +195,316.78 | +195,316.78 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -31,412.48 | -31,412.48 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -17,462.21 | -17,462.21 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +163,904.30 | +126,207.93 | -37,696.37 | -28 | -5 | 7/0 | -14,348.90 | -31,685.93 | -6,010.44 | 28/22 | -56,874.85 |
| `trend_conflict` | early | 22 | +195,316.78 | +137,246.02 | -58,070.76 | -11 | -1 | 4/0 | -46,378.74 | -53,362.89 | -4,707.87 | 11/13 | -74,547.97 |
| `trend_conflict` | later | 23 | -31,412.48 | -11,038.09 | +20,374.39 | -17 | -4 | 3/0 | +32,029.84 | +21,676.96 | -1,302.57 | 17/9 | +1,195.91 |
| `trend_conflict` | strict | 32 | -17,462.21 | -20,188.95 | -2,726.74 | -22 | -5 | 4/0 | +13,119.76 | +3,091.56 | -5,818.30 | 22/13 | -21,905.22 |
| `unconfirmed_recovery` | all | 45 | +163,904.30 | +16,553.28 | -147,351.02 | -49 | -8 | 10/0 | -104,019.98 | -135,639.10 | -11,711.92 | 49/45 | -169,430.66 |
| `unconfirmed_recovery` | early | 22 | +195,316.78 | +107,497.88 | -87,818.90 | -23 | -3 | 4/0 | -64,106.13 | -80,258.01 | -7,560.89 | 23/28 | -109,898.54 |
| `unconfirmed_recovery` | later | 23 | -31,412.48 | -90,944.60 | -59,532.12 | -26 | -5 | 6/0 | -39,913.85 | -55,381.09 | -4,151.03 | 26/17 | -74,645.45 |
| `unconfirmed_recovery` | strict | 32 | -17,462.21 | -71,884.83 | -54,422.62 | -35 | -7 | 5/0 | -26,217.76 | -52,519.47 | -1,903.15 | 35/27 | -73,750.74 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `107` across `17` active days
- Trades with positive `peak_pts > 0` that ended negative: **`67`** (of which `≥+5%`: **`31`**, `≥+10%`: **`8`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`4`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 2 | -15,970.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 4 | +19,129.50 | +19,129.50 | pnl_rs(gross) |
| 2026-12-18 | 2 | -4,319.25 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 17 | +78,081.25 | +83,287.75 | pnl_rs(gross) |
| 2026-12-23 | 4 | -12,704.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 2 | +8,391.50 | +20,520.50 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
