# Agent 128 Evidence Dossier — `spot_dc12_t12_first_r003`

- **Cluster**: `06_spot_family`
- **Family**: First break with R-003
- **Code pointer**: `apex/engine/paper.py evaluate_spot_breakout and apex/engine/rules.py r003`
- **Exact mechanic (Doc 209/choices)**: The retest extension is zero so the first break can fire. On impulse patterns the guard requires directional breadth of at least 60%.
- **Prior candidate hypothesis (treat as unverified)**: Test breadth using only independent refreshed constituent observations across the initial spot break. Keep the 60% line on the full basket. | Risk: A concentrated leader can break out before the basket updates. | Check: Reject if removing repeated observations fails to reduce failed first breaks or loses paid runner net.
- **Doc 207/210 selected rule**: `unconfirmed_recovery` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `742 of 1128`, losing days `24 of 29`, avg `-0.47`, ex-best2 `-0.55`, cause: near copy of spot_dc12_t12_first; its breadth test refuses almost nothing, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -723,284.85 | -254,972.25 | +468,312.60 | -16,073.00 | -22,566.00 | 9/35/1 | -868,113.93 | -728,269.85 | 1795 (654/1137/4, 63.3%) | 0 | 0/0 | 2026-11-17 (+98,953.59) / 2026-12-21 (-54,505.79) |
| Early 22d (≤20 Nov) | 22 | -226,553.31 | +10,715.25 | +237,268.56 | -10,297.88 | -16,469.85 | 5/17/0 | -371,382.39 | -281,992.37 | 908 (343/562/3, 61.9%) | 0 | 0/0 | 2026-11-17 (+98,953.59) / 2026-10-30 (-54,136.81) |
| Later 23d (≥23 Nov) | 23 | -496,731.54 | -265,687.50 | +231,044.04 | -21,597.02 | -26,219.63 | 4/18/1 | -549,536.16 | -501,716.54 | 887 (311/575/1, 64.8%) | 0 | 0/0 | 2026-12-11 (+30,338.09) / 2026-12-21 (-54,505.79) |
| 21–24 Dec | 4 | -63,285.03 | -24,095.50 | +39,189.53 | -15,821.26 | -15,622.88 | 1/3/0 | -71,987.32 | -68,270.03 | 149 (57/91/1, 61.1%) | 0 | 0/0 | 2026-12-23 (+22,466.53) / 2026-12-21 (-54,505.79) |
| Strict whole | 32 | -622,064.16 | -294,443.50 | +327,620.66 | -19,439.51 | -26,862.33 | 6/25/1 | -751,355.84 | -644,530.69 | 1276 (464/810/2, 63.5%) | 0 | 0/0 | 2026-11-17 (+98,953.59) / 2026-12-21 (-54,505.79) |
- Defective 19 Oct (excluded above): `+53,309.91`, closes `30`
- Stale exits: `1`, gap trades: `87`; fill-basis counts: `{'source/source': 1795}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-254,972.25` → after-fee `-723,284.85` (fees `+468,312.60`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-16,073.00` vs `conductor` `-20,941.36`, vs `futures_only` `-19,164.18`, vs `random_entry` `-12,205.93`
- Daily Pearson corr: vs `conductor` `0.210`, vs `futures_only` `0.121`, vs `random_entry` `0.098`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `spot_dc12_t12_first` (65.2%, 1444/1795 vs 1865)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 1635 | 29.6% | -2,695,717.31 | -1,648.76 | +421,874.31 |
| `STOP` | 23 | 0.0% | -118,311.51 | -5,143.98 | +5,858.26 |
| `STOP (futures: spot quote 9000000000 s old)` | 1 | 100.0% | +6,154.28 | +6,154.28 | +241.72 |
| `TRAIL (locked +18 % at 10:23:59)` | 1 | 100.0% | +8,920.26 | +8,920.26 | +244.74 |
| `TRAIL (locked +18 % at 12:53:06)` | 1 | 100.0% | +12,530.31 | +12,530.31 | +287.69 |
| `TRAIL (locked +18 % at 10:03:03)` | 1 | 100.0% | +13,918.78 | +13,918.78 | +254.47 |
| `TRAIL (locked +18 % at 13:38:57)` | 1 | 100.0% | +22,547.96 | +22,547.96 | +280.04 |
| `TRAIL (locked +18 % at 09:54:15)` | 1 | 100.0% | +19,204.26 | +19,204.26 | +256.74 |
| `TRAIL (locked +18 % at 09:57:41)` | 1 | 100.0% | +25,630.35 | +25,630.35 | +317.65 |
| `TRAIL (locked +18 % at 10:08:35)` | 1 | 100.0% | +16,545.34 | +16,545.34 | +354.66 |
| `TRAIL (locked +18 % at 11:34:30)` | 1 | 100.0% | +12,673.94 | +12,673.94 | +342.31 |
| `TRAIL (locked +18 % at 13:02:54)` | 1 | 100.0% | +7,495.06 | +7,495.06 | +285.44 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 43 | 471 | 163/308 | -102,398.64 | -135,976.53 | 12 | -93,832.44 |
| `COMPRESSION` | 43 | 411 | 133/278 | -162,938.47 | -229,716.95 | 12 | -97,918.30 |
| `UNCERTAIN` | 43 | 319 | 118/201 | -121,995.17 | -168,261.88 | 7 | -243,278.44 |
| `RANGE` | 43 | 271 | 97/174 | +26,826.98 | -37,343.96 | 5 | +41,602.05 |
| `WARMING` | 38 | 130 | 42/88 | -119,860.10 | -139,687.55 | 1 | -63,411.27 |
| `EXHAUSTION` | 40 | 108 | 50/58 | +153,618.34 | +109,308.90 | 4 | +132,437.83 |
| `BREAKOUT` | 26 | 52 | 18/34 | -33,487.68 | -71,405.16 | 0 | -83,107.30 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 886t, 36%W, -43,685.82, `PE`: 909t, 33%W, -679,599.03
- **Month**: `2026-10`: 350t, 35%W, -115,215.20 (fees +92,081.70), `2026-11`: 750t, 35%W, -204,762.27 (fees +195,587.52), `2026-12`: 695t, 34%W, -403,307.38 (fees +180,643.38)
- **Entry IST**: `09:15-09:44`: 133t, 34%W, -52,454.76, `09:45-10:29`: 283t, 36%W, -64,432.29, `10:30-11:59`: 458t, 32%W, -339,750.18, `12:00-13:59`: 580t, 34%W, -278,030.61, `14:00-14:59`: 265t, 41%W, +35,712.54, `15:00+`: 76t, 33%W, -24,329.55
- **Hold sec**: `<30s`: 97t, 6%W, -385,044.93, `30-119s`: 713t, 21%W, -1,462,963.33, `120-599s`: 916t, 45%W, +739,657.75, `600-1799s`: 69t, 78%W, +385,065.66

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `25950CE` 37.2s `TRAIL (locked +18 % at 13:13:24)` `+44,797.20`; 2026-11-17 `25500PE` 440.6s `TRAIL (locked +18 % at 13:04:06)` `+43,988.27`; 2026-11-17 `25350CE` 486.0s `LOCK (113.40 fell 12.1 % from best 128.95; armed +18 % at 13:51:41)` `+39,654.02`; 2026-12-08 `26100PE` 552.5s `LOCK (110.70 fell 10.1 % from best 123.10; armed +18 % at 12:59:36)` `+36,878.94`; 2026-11-09 `24950CE` 53.2s `TRAIL (locked +18 % at 14:16:58)` `+36,539.15`
**Losers**: 2026-11-17 `25400CE` 329.8s `TRAIL` `-34,804.94`; 2026-12-08 `25950CE` 174.9s `TRAIL` `-26,787.33`; 2026-11-17 `25500PE` 137.8s `TRAIL` `-26,051.49`; 2026-11-17 `25350CE` 52.9s `TRAIL` `-25,641.43`; 2026-12-22 `25300CE` 104.0s `TRAIL` `-23,788.71`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -360,234.74 | -330,990.58 | +29,244.16 | 10 | -2 | 1/0 | +23,797.65 | +15,330.05 | +13,914.11 | 0/0 | +11,404.86 |
| `failed_followthrough` | early | 22 | -14,993.72 | +12,736.12 | +27,729.84 | 5 | 0 | 0/0 | +24,692.59 | +6,802.21 | +20,927.63 | 0/0 | +16,926.38 |
| `failed_followthrough` | later | 22 | -345,241.02 | -343,726.70 | +1,514.32 | 5 | -2 | 1/0 | -894.94 | +8,527.84 | -7,013.52 | 0/0 | -16,324.98 |
| `failed_followthrough` | strict | 31 | -407,507.87 | -391,070.99 | +16,436.88 | 7 | -2 | 1/0 | +11,965.64 | +14,969.96 | +1,466.92 | 0/0 | -1,402.42 |
| `failed_thrust` | all | 44 | -360,234.74 | -328,561.16 | +31,673.58 | -34 | -2 | 0/0 | +47,618.79 | +20,787.62 | +10,885.96 | 34/15 | +17,135.80 |
| `failed_thrust` | early | 22 | -14,993.72 | -20,823.91 | -5,830.19 | -13 | 0 | 0/0 | +4,169.09 | -10,182.00 | +4,351.81 | 13/11 | -14,618.67 |
| `failed_thrust` | later | 22 | -345,241.02 | -307,737.25 | +37,503.77 | -21 | -2 | 0/0 | +43,449.70 | +30,969.62 | +6,534.15 | 21/4 | +22,965.99 |
| `failed_thrust` | strict | 31 | -407,507.87 | -367,101.54 | +40,406.33 | -26 | -2 | 0/0 | +50,724.72 | +29,694.56 | +10,711.77 | 26/9 | +25,868.55 |
| `premium_refusal` | all | 44 | -360,234.74 | -344,982.17 | +15,252.57 | -7 | -1 | 0/0 | +16,262.16 | +13,604.17 | +1,648.40 | 7/1 | +6,270.05 |
| `premium_refusal` | early | 22 | -14,993.72 | -14,305.55 | +688.17 | -1 | 0 | 0/0 | +1,026.27 | +688.17 | +0.00 | 1/0 | +0.00 |
| `premium_refusal` | later | 22 | -345,241.02 | -330,676.62 | +14,564.40 | -6 | -1 | 0/0 | +15,235.89 | +12,916.00 | +1,648.40 | 6/1 | +5,581.88 |
| `premium_refusal` | strict | 31 | -407,507.87 | -397,469.95 | +10,037.92 | -4 | -1 | 0/0 | +9,957.92 | +7,864.92 | +2,173.00 | 4/1 | +1,055.40 |
| `spread_toll` | all | 44 | -360,234.74 | -360,234.74 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -14,993.72 | -14,993.72 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -345,241.02 | -345,241.02 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -407,507.87 | -407,507.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -360,234.74 | -360,234.74 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | -14,993.72 | -14,993.72 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 22 | -345,241.02 | -345,241.02 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 31 | -407,507.87 | -407,507.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 44 | -360,234.74 | -362,501.24 | -2,266.50 | -10 | 0 | 0/0 | +4,819.28 | +6,200.14 | -8,466.64 | 10/6 | -7,999.60 |
| `unconfirmed_recovery` | early | 22 | -14,993.72 | -7,242.44 | +7,751.28 | -6 | 0 | 0/0 | +11,812.50 | +10,611.76 | -2,860.48 | 6/3 | +2,806.11 |
| `unconfirmed_recovery` | later | 22 | -345,241.02 | -355,258.80 | -10,017.78 | -4 | 0 | 0/0 | -6,993.22 | -4,411.62 | -5,606.16 | 4/3 | -15,750.88 |
| `unconfirmed_recovery` | strict | 31 | -407,507.87 | -405,249.20 | +2,258.67 | -10 | 0 | 0/0 | +7,669.58 | +10,005.10 | -7,746.43 | 10/4 | -3,474.43 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `681` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`404`** (of which `≥+5%`: **`78`**, `≥+10%`: **`19`**, `≥+15%`: **`4`**)
- Closed daily balance went `>0` then ended `<0`: **`11`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 36 | +6,818.50 | +26,971.75 | pnl_rs(gross) |
| 2026-12-17 | 42 | -22,792.25 | +4,358.25 | pnl_rs(gross) |
| 2026-12-18 | 31 | -8,843.25 | +22,139.00 | pnl_rs(gross) |
| 2026-12-21 | 39 | -51,415.00 | +7,221.50 | pnl_rs(gross) |
| 2026-12-22 | 40 | -20,504.25 | +61,389.25 | pnl_rs(gross) |
| 2026-12-23 | 37 | +35,798.75 | +43,715.75 | pnl_rs(gross) |
| 2026-12-24 | 33 | -8,628.75 | +17,104.75 | pnl_rs(gross) |
| 2026-12-28 | 35 | +50,115.00 | +91,832.00 | pnl_rs(gross) |

### 2026-12-28 Trades (35 closes, day close `+50,115.00`, closed peak `+91,832.00`, metric `pnl_rs(gross)`)
- 09:31:04→09:31:34 `NIFTY|OPT|2026-12-29|25300|PE` 130.35→123.65 | peak `+4.50 pts (+3.5%)` worst `-6.699999999999989` | `TRAIL` | **-4,790.50**
- 09:35:40→09:36:29 `NIFTY|OPT|2026-12-29|25200|CE` 127.85→122.15 | peak `+1.50 pts (+1.2%)` worst `-5.699999999999989` | `TRAIL` | **-4,075.50**
- 09:37:34→09:37:55 `NIFTY|OPT|2026-12-29|25200|CE` 129.80→125.70 | peak `+2.00 pts (+1.5%)` worst `-6.200000000000017` | `TRAIL` | **-2,665.00**
- 09:45:30→09:45:58 `NIFTY|OPT|2026-12-29|25200|CE` 131.55→130.60 | peak `+7.35 pts (+5.6%)` worst `-1.8500000000000227` | `TRAIL` | **-617.50**
- 09:54:16→10:00:20 `NIFTY|OPT|2026-12-29|25350|PE` 145.80→154.60 | peak `+17.45 pts (+12.0%)` worst `-3.3000000000000114` | `TRAIL` | **+5,148.00**
- 10:01:32→10:03:02 `NIFTY|OPT|2026-12-29|25300|PE` 130.85→123.65 | peak `+1.95 pts (+1.5%)` worst `-8.25` | `TRAIL` | **-4,680.00**
- 10:05:24→10:06:42 `NIFTY|OPT|2026-12-29|25300|PE` 136.30→129.35 | peak `+3.20 pts (+2.3%)` worst `-7.900000000000006` | `TRAIL` | **-4,065.75**
- 10:12:22→10:16:28 `NIFTY|OPT|2026-12-29|25150|CE` 125.15→147.70 | peak `+30.85 pts (+24.7%)` worst `-2.8500000000000085` | `TRAIL (locked +18 % at 10:15:25)` | **+14,657.50**
- 10:17:18→10:21:51 `NIFTY|OPT|2026-12-29|25200|CE` 125.00→184.65 | peak `+70.75 pts (+56.6%)` worst `-0.3499999999999943` | `TRAIL (locked +18 % at 10:17:31)` | **+46,527.00**
- 10:23:46→10:24:28 `NIFTY|OPT|2026-12-29|25300|CE` 123.75→116.05 | peak `+1.75 pts (+1.4%)` worst `-7.700000000000003` | `TRAIL` | **-9,009.00**
- 10:31:33→10:35:10 `NIFTY|OPT|2026-12-29|25300|CE` 120.80→112.40 | peak `+3.00 pts (+2.5%)` worst `-8.399999999999991` | `TRAIL` | **-9,282.00**
- 10:37:15→10:42:49 `NIFTY|OPT|2026-12-29|25300|CE` 120.85→117.25 | peak `+2.55 pts (+2.1%)` worst `-7.0` | `TRAIL` | **-3,744.00**
- 10:44:16→10:46:53 `NIFTY|OPT|2026-12-29|25300|CE` 129.55→122.15 | peak `+5.05 pts (+3.9%)` worst `-7.400000000000006` | `TRAIL` | **-6,734.00**
- 10:47:54→10:53:10 `NIFTY|OPT|2026-12-29|25300|CE` 131.65→141.55 | peak `+21.75 pts (+16.5%)` worst `-7.900000000000006` | `TRAIL` | **+8,365.50**
- 11:00:08→11:03:16 `NIFTY|OPT|2026-12-29|25350|CE` 114.40→107.30 | peak `+1.50 pts (+1.3%)` worst `-7.300000000000011` | `TRAIL` | **-7,384.00**
- ... (20 more trades on 28 Dec omitted for dossier brevity)
