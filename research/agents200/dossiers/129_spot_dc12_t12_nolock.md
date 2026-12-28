# Agent 129 Evidence Dossier — `spot_dc12_t12_nolock`

- **Cluster**: `06_spot_family`
- **Family**: Unlocked spot trail
- **Code pointer**: `apex/engine/paper.py _spot_trail_exit and _premium_lock_exit`
- **Exact mechanic (Doc 209/choices)**: Both premium lock parameters are zero in the retest twin.
- **Prior candidate hypothesis (treat as unverified)**: Arm a profit floor only after the spot breakout fails back through its retested level while the executable premium is still positive after fees. | Risk: A shallow retest can shake out a runner. | Check: Reject if earlier sales on failed breaks reduce net or cut more 20% runners than the locked twin.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `409 of 592`, losing days `21 of 29`, avg `-0.47`, ex-best2 `-0.63`, cause: copy of the parent without the +18 % lock, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -308,180.30 | -55,984.50 | +252,195.80 | -6,848.45 | -9,493.28 | 16/28/1 | -430,007.59 | -411,081.22 | 942 (322/618/2, 65.6%) | 0 | 0/0 | 2026-11-17 (+75,528.05) / 2026-12-08 (-64,375.63) |
| Early 22d (≤20 Nov) | 22 | +26,517.75 | +157,797.25 | +131,279.50 | +1,205.35 | -4,853.94 | 10/12/0 | -95,309.54 | -114,483.87 | 478 (169/307/2, 64.2%) | 0 | 0/0 | 2026-11-17 (+75,528.05) / 2026-11-03 (-39,676.93) |
| Later 23d (≥23 Nov) | 23 | -334,698.05 | -213,781.75 | +120,916.30 | -14,552.09 | -11,418.15 | 6/16/1 | -365,435.10 | -360,910.59 | 464 (153/311/0, 67.0%) | 0 | 0/0 | 2026-12-22 (+18,131.09) / 2026-12-08 (-64,375.63) |
| 21–24 Dec | 4 | +18,402.94 | +41,544.75 | +23,141.81 | +4,600.73 | +4,040.72 | 2/2/0 | -12,334.11 | -7,809.60 | 75 (31/44/0, 58.7%) | 0 | 0/0 | 2026-12-22 (+18,131.09) / 2026-12-21 (-7,809.60) |
| Strict whole | 32 | -409,086.77 | -234,110.50 | +174,976.27 | -12,783.96 | -11,784.43 | 9/22/1 | -502,884.91 | -422,693.35 | 668 (219/447/2, 66.9%) | 0 | 0/0 | 2026-11-17 (+75,528.05) / 2026-12-08 (-64,375.63) |
- Defective 19 Oct (excluded above): `+90,866.58`, closes `13`
- Stale exits: `2`, gap trades: `46`; fill-basis counts: `{'source/source': 942}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-55,984.50` → after-fee `-308,180.30` (fees `+252,195.80`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-6,848.45` vs `conductor` `-11,716.81`, vs `futures_only` `-9,939.63`, vs `random_entry` `-2,981.38`
- Daily Pearson corr: vs `conductor` `0.142`, vs `futures_only` `-0.066`, vs `random_entry` `0.245`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `spot_dc12_t12` (99.9%, 942/942 vs 943), `spot_dc12_t12_1130` (88.5%, 834/942 vs 834), `t28_fill` (32.7%, 405/942 vs 703)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 910 | 34.3% | -174,066.36 | -191.28 | +243,814.61 |
| `STOP` | 30 | 3.3% | -129,866.39 | -4,328.88 | +7,871.14 |
| `TIME (15:40 flatten)` | 1 | 100.0% | +1,372.90 | +1,372.90 | +213.10 |
| `STOP (futures: spot quote 9000000000 s old)` | 1 | 0.0% | -5,620.45 | -5,620.45 | +296.95 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 43 | 276 | 82/194 | -193,252.83 | -232,836.68 | 7 | -125,355.36 |
| `UNCERTAIN` | 43 | 193 | 65/128 | +61,755.76 | -3,087.19 | 6 | -30,808.98 |
| `COMPRESSION` | 42 | 173 | 59/114 | -97,017.16 | -118,373.98 | 3 | -60,206.82 |
| `RANGE` | 42 | 134 | 38/96 | -97,288.16 | -167,737.59 | 5 | -180,144.32 |
| `EXHAUSTION` | 33 | 67 | 26/41 | +918.39 | -44,154.99 | 4 | +21,360.58 |
| `WARMING` | 31 | 60 | 17/43 | -99,341.79 | -108,869.15 | 0 | -66,745.39 |
| `BREAKOUT` | 18 | 23 | 8/15 | -36,571.02 | -56,750.68 | 0 | -37,049.58 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 464t, 33%W, -46,905.01, `PE`: 478t, 33%W, -261,275.29
- **Month**: `2026-10`: 175t, 33%W, -710.95 (fees +48,411.20), `2026-11`: 411t, 34%W, -57,412.40 (fees +109,646.40), `2026-12`: 356t, 33%W, -250,056.95 (fees +94,138.20)
- **Entry IST**: `09:15-09:44`: 67t, 37%W, -5,796.91, `09:45-10:29`: 155t, 25%W, -149,205.09, `10:30-11:59`: 248t, 36%W, -69,811.77, `12:00-13:59`: 308t, 34%W, -9,333.61, `14:00-14:59`: 127t, 33%W, -90,733.22, `15:00+`: 37t, 38%W, +16,700.30
- **Hold sec**: `<30s`: 71t, 3%W, -252,730.46, `30-119s`: 351t, 11%W, -1,119,804.86, `120-599s`: 483t, 51%W, +703,492.42, `600-1799s`: 37t, 78%W, +360,862.60

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25500PE` 392.5s `TRAIL` `+66,892.26`; 2026-10-27 `22700CE` 681.2s `TRAIL` `+58,234.18`; 2026-11-17 `25400CE` 901.6s `TRAIL` `+45,629.84`; 2026-10-27 `22850PE` 680.5s `TRAIL` `+45,559.35`; 2026-12-22 `25400PE` 506.0s `TRAIL` `+45,384.39`
**Losers**: 2026-11-17 `25450PE` 101.6s `TRAIL` `-30,844.12`; 2026-12-15 `25900CE` 80.2s `TRAIL` `-28,615.43`; 2026-10-27 `22700PE` 55.0s `TRAIL` `-25,736.17`; 2026-12-15 `26000PE` 265.2s `TRAIL` `-24,010.11`; 2026-10-27 `22750PE` 75.9s `TRAIL` `-22,900.07`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -460,796.81 | -469,378.36 | -8,581.55 | 12 | -1 | 1/0 | -8,416.34 | -11,006.05 | +2,424.50 | 0/0 | -17,294.76 |
| `failed_followthrough` | early | 22 | -105,506.12 | -94,985.35 | +10,520.77 | 4 | 0 | 0/0 | +9,521.32 | +15,086.74 | -4,565.97 | 0/0 | +1,807.56 |
| `failed_followthrough` | later | 22 | -355,290.69 | -374,393.01 | -19,102.32 | 8 | -1 | 1/0 | -17,937.66 | -26,092.79 | +6,990.47 | 0/0 | -21,022.63 |
| `failed_followthrough` | strict | 31 | -478,949.87 | -497,483.47 | -18,533.60 | 9 | -1 | 1/0 | -17,720.67 | -16,293.39 | -2,240.21 | 0/0 | -22,524.96 |
| `failed_thrust` | all | 44 | -460,796.81 | -405,089.19 | +55,707.62 | -102 | 3 | 6/0 | +121,572.94 | +49,126.57 | +6,581.05 | 102/46 | -18,078.87 |
| `failed_thrust` | early | 22 | -105,506.12 | -65,753.25 | +39,752.87 | -60 | 0 | 3/0 | +73,185.94 | +36,269.98 | +3,482.89 | 60/18 | +10,969.28 |
| `failed_thrust` | later | 22 | -355,290.69 | -339,335.94 | +15,954.75 | -42 | 3 | 3/0 | +48,387.00 | +12,856.59 | +3,098.16 | 42/28 | -57,831.74 |
| `failed_thrust` | strict | 31 | -478,949.87 | -439,780.34 | +39,169.53 | -76 | 3 | 5/0 | +86,517.61 | +45,946.70 | -6,777.17 | 76/35 | -34,616.96 |
| `premium_refusal` | all | 44 | -460,796.81 | -448,879.96 | +11,916.85 | -14 | 1 | 0/0 | +20,530.74 | +7,010.19 | +4,906.66 | 14/8 | -2,233.09 |
| `premium_refusal` | early | 22 | -105,506.12 | -100,214.96 | +5,291.16 | -9 | 1 | 0/0 | +11,230.93 | +1,987.83 | +3,303.33 | 9/6 | -8,858.78 |
| `premium_refusal` | later | 22 | -355,290.69 | -348,665.00 | +6,625.69 | -5 | 0 | 0/0 | +9,299.81 | +5,022.36 | +1,603.33 | 5/2 | +530.87 |
| `premium_refusal` | strict | 31 | -478,949.87 | -497,636.07 | -18,686.20 | -8 | 1 | 0/0 | -11,178.50 | -19,972.74 | +1,286.54 | 8/7 | -24,781.02 |
| `spread_toll` | all | 44 | -460,796.81 | -460,796.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -105,506.12 | -105,506.12 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -355,290.69 | -355,290.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -478,949.87 | -478,949.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -460,796.81 | -460,796.81 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | -105,506.12 | -105,506.12 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 22 | -355,290.69 | -355,290.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 31 | -478,949.87 | -478,949.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 44 | -460,796.81 | -481,854.92 | -21,058.11 | -70 | 0 | 2/0 | +23,488.64 | -23,474.96 | +2,416.85 | 70/38 | -42,438.94 |
| `unconfirmed_recovery` | early | 22 | -105,506.12 | -186,463.65 | -80,957.53 | -36 | 0 | 2/0 | -52,612.92 | -84,158.65 | +3,201.12 | 36/24 | -95,670.38 |
| `unconfirmed_recovery` | later | 22 | -355,290.69 | -295,391.27 | +59,899.42 | -34 | 0 | 0/0 | +76,101.56 | +60,683.69 | -784.27 | 34/14 | +38,518.59 |
| `unconfirmed_recovery` | strict | 31 | -478,949.87 | -449,348.76 | +29,601.11 | -48 | 0 | 1/0 | +57,317.14 | +35,134.14 | -5,533.03 | 48/25 | +8,220.28 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `341` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`215`** (of which `≥+5%`: **`41`**, `≥+10%`: **`12`**, `≥+15%`: **`5`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 19 | -4,026.75 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 15 | -10,279.75 | +11,043.50 | pnl_rs(gross) |
| 2026-12-18 | 21 | +11,336.00 | +21,365.50 | pnl_rs(gross) |
| 2026-12-21 | 17 | -9,636.25 | +2,138.50 | pnl_rs(gross) |
| 2026-12-22 | 21 | +53,059.50 | +129,255.75 | pnl_rs(gross) |
| 2026-12-23 | 20 | +822.25 | +3,659.50 | pnl_rs(gross) |
| 2026-12-24 | 14 | +19,743.75 | +39,721.50 | pnl_rs(gross) |
| 2026-12-28 | 21 | +38,041.25 | +53,686.75 | pnl_rs(gross) |

### 2026-12-28 Trades (21 closes, day close `+38,041.25`, closed peak `+53,686.75`, metric `pnl_rs(gross)`)
- 09:31:30→09:31:41 `NIFTY|OPT|2026-12-29|25300|PE` 129.20→120.15 | peak `+0.05 pts (+0.0%)` worst `-9.049999999999983` | `TRAIL` | **-6,470.75**
- 09:35:54→09:36:29 `NIFTY|OPT|2026-12-29|25200|CE` 126.95→122.15 | peak `+2.00 pts (+1.6%)` worst `-4.799999999999997` | `TRAIL` | **-3,432.00**
- 09:37:49→09:38:19 `NIFTY|OPT|2026-12-29|25200|CE` 127.45→121.55 | peak `+2.45 pts (+1.9%)` worst `-5.900000000000006` | `STOP` | **-3,835.00**
- 09:45:58→09:46:29 `NIFTY|OPT|2026-12-29|25200|CE` 130.60→126.00 | peak `+4.90 pts (+3.8%)` worst `-4.599999999999994` | `TRAIL` | **-2,990.00**
- 09:55:00→10:00:20 `NIFTY|OPT|2026-12-29|25300|PE` 114.75→121.10 | peak `+12.85 pts (+11.2%)` worst `-4.25` | `TRAIL` | **+4,540.25**
- 10:05:40→10:06:42 `NIFTY|OPT|2026-12-29|25300|PE` 136.50→129.35 | peak `+3.00 pts (+2.2%)` worst `-8.099999999999994` | `TRAIL` | **-4,182.75**
- 10:13:20→10:16:28 `NIFTY|OPT|2026-12-29|25150|CE` 126.75→147.70 | peak `+29.25 pts (+23.1%)` worst `-0.3499999999999943` | `TRAIL` | **+13,617.50**
- 10:23:53→10:24:28 `NIFTY|OPT|2026-12-29|25300|CE` 121.00→116.05 | peak `+2.60 pts (+2.1%)` worst `-4.950000000000003` | `TRAIL` | **-3,861.00**
- 10:39:08→10:42:49 `NIFTY|OPT|2026-12-29|25300|CE` 118.35→117.25 | peak `+3.95 pts (+3.3%)` worst `-3.1499999999999915` | `TRAIL` | **-858.00**
- 10:45:19→10:53:10 `NIFTY|OPT|2026-12-29|25300|CE` 128.15→141.55 | peak `+25.25 pts (+19.7%)` worst `-6.0` | `TRAIL` | **+9,581.00**
- 11:23:29→11:25:46 `NIFTY|OPT|2026-12-29|25350|CE` 111.80→104.70 | peak `+2.50 pts (+2.2%)` worst `-7.799999999999997` | `TRAIL` | **-6,461.00**
- 11:39:47→11:45:30 `NIFTY|OPT|2026-12-29|25450|PE` 117.65→124.00 | peak `+13.60 pts (+11.6%)` worst `-6.650000000000006` | `TRAIL` | **+4,953.00**
- 12:00:10→12:03:50 `NIFTY|OPT|2026-12-29|25450|PE` 132.00→139.20 | peak `+16.60 pts (+12.6%)` worst `-1.1500000000000057` | `TRAIL` | **+5,148.00**
- 12:06:45→12:13:21 `NIFTY|OPT|2026-12-29|25400|PE` 115.45→159.00 | peak `+55.25 pts (+47.9%)` worst `-5.150000000000006` | `TRAIL` | **+39,630.50**
- 12:34:52→12:39:07 `NIFTY|OPT|2026-12-29|25250|CE` 118.30→120.40 | peak `+12.70 pts (+10.7%)` worst `0.0` | `TRAIL` | **+2,457.00**
- ... (6 more trades on 28 Dec omitted for dossier brevity)
