# Agent 131 Evidence Dossier — `spot_dual`

- **Cluster**: `06_spot_family`
- **Family**: Expiry-sensitive pullback
- **Code pointer**: `apex/engine/paper.py evaluate_spot_breakout and evaluate_pullback`
- **Exact mechanic (Doc 209/choices)**: Non-expiry sessions use the pullback. Expiry sessions use the breakout retest.
- **Prior candidate hypothesis (treat as unverified)**: On expiry retests only, choose between the two nearest eligible ITM strikes by estimated net response to a replay of the just-completed extension. | Risk: A lagging ITM quote can look artificially cheap. | Check: Reject if expiry net does not improve on the same retest IDs or any non-expiry entry changes.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `118 of 194`, losing days `20 of 29`, avg `-0.57`, ex-best2 `-1.07`, cause: Entries carry no edge: other-day pullbacks -3.25 % a trade, expiry-day breakouts +1.15 %; no limit on the option, 37 sales at the impulse start average -16.6 %, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -93,335.79 | -3,874.00 | +89,461.79 | -2,074.13 | -9,139.91 | 16/28/1 | -233,358.51 | -298,114.81 | 315 (129/186/0, 59.0%) | 0 | 0/0 | 2026-11-25 (+72,276.86) / 2026-12-08 (-56,278.84) |
| Early 22d (≤20 Nov) | 22 | +141,714.47 | +185,025.75 | +43,311.28 | +6,441.57 | -4,318.80 | 10/12/0 | +19,859.01 | -98,195.00 | 146 (68/78/0, 53.4%) | 0 | 0/0 | 2026-10-23 (+67,745.86) / 2026-10-22 (-54,568.51) |
| Later 23d (≥23 Nov) | 23 | -235,050.26 | -188,899.75 | +46,150.51 | -10,219.58 | -18,359.16 | 6/16/1 | -351,668.85 | -298,114.81 | 169 (61/108/0, 63.9%) | 0 | 0/0 | 2026-11-25 (+72,276.86) / 2026-12-08 (-56,278.84) |
| 21–24 Dec | 4 | -14,126.15 | -3,672.50 | +10,453.65 | -3,531.54 | +3,362.36 | 2/2/0 | -52,635.35 | -52,635.35 | 31 (12/19/0, 61.3%) | 0 | 0/0 | 2026-12-22 (+28,525.26) / 2026-12-23 (-49,376.13) |
| Strict whole | 32 | -247,494.04 | -183,530.75 | +63,963.29 | -7,734.19 | -15,997.92 | 9/22/1 | -373,880.50 | -301,603.64 | 230 (88/142/0, 61.7%) | 0 | 0/0 | 2026-11-25 (+72,276.86) / 2026-12-08 (-56,278.84) |
- Defective 19 Oct (excluded above): `+99,914.60`, closes `13`
- Stale exits: `0`, gap trades: `67`; fill-basis counts: `{'source/source': 315}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-3,874.00` → after-fee `-93,335.79` (fees `+89,461.79`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-2,074.13` vs `conductor` `-6,942.49`, vs `futures_only` `-5,165.31`, vs `random_entry` `+1,792.94`
- Daily Pearson corr: vs `conductor` `0.321`, vs `futures_only` `-0.161`, vs `random_entry` `0.284`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `spot_dual_rg` (95.6%, 301/315 vs 301), `spot_dual_lvl` (92.3%, 300/315 vs 310), `lvl_trail` (87.2%, 299/315 vs 327), `lvl_trail_be` (86.4%, 299/315 vs 330), `lvl_trail_rx_c10` (71.8%, 255/315 vs 295), `t28_st20` (71.5%, 253/315 vs 292)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 135 | 17.8% | -739,695.05 | -5,479.22 | +38,624.55 |
| `TIME (15:00 book flatten)` | 15 | 46.7% | +1,739.38 | +115.96 | +4,302.37 |
| `STOP` | 7 | 0.0% | -53,788.90 | -7,684.13 | +1,723.90 |
| `STOP (impulse origin 25732.2)` | 2 | 0.0% | -25,967.01 | -12,983.51 | +464.26 |
| `STOP (impulse origin 22988.0)` | 1 | 0.0% | -15,321.33 | -15,321.33 | +238.08 |
| `TARGET (22791.8) (locked +18 % at 11:19:20)` | 1 | 100.0% | +50,963.40 | +50,963.40 | +321.60 |
| `LOCK (240.25 fell 10.5 % from best 268.50; armed +18 % at 13:46:07)` | 1 | 100.0% | +13,519.59 | +13,519.59 | +374.16 |
| `LOCK (220.45 fell 11.6 % from best 249.25; armed +18 % at 09:34:32)` | 1 | 100.0% | +5,951.30 | +5,951.30 | +282.20 |
| `STOP (impulse origin 22682.9)` | 1 | 0.0% | -21,113.39 | -21,113.39 | +228.89 |
| `LOCK (228.25 fell 10.5 % from best 255.00; armed +18 % at 11:03:03)` | 1 | 100.0% | +14,158.74 | +14,158.74 | +251.76 |
| `STOP (impulse origin 22676.3)` | 1 | 0.0% | -14,884.55 | -14,884.55 | +246.55 |
| `STOP (impulse origin 22702.5)` | 1 | 0.0% | -16,717.26 | -16,717.26 | +200.76 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 111 | 46/65 | -63,624.16 | -115,458.98 | 12 | -98,792.98 |
| `UNCERTAIN` | 22 | 59 | 26/33 | +179,465.12 | +102,079.78 | 8 | +63,097.16 |
| `COMPRESSION` | 27 | 54 | 24/30 | +30,993.92 | -13,425.33 | 5 | +12,759.62 |
| `RANGE` | 21 | 46 | 14/32 | -182,760.57 | -211,638.29 | 2 | -138,889.89 |
| `WARMING` | 18 | 22 | 8/14 | -104,324.08 | -143,511.74 | 1 | -105,655.70 |
| `EXHAUSTION` | 7 | 14 | 5/9 | +22,307.63 | -22,765.75 | 2 | +33,421.09 |
| `BREAKOUT` | 6 | 9 | 2/7 | -46,405.88 | -58,164.78 | 0 | -39,553.45 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 139t, 41%W, -65,521.44, `PE`: 176t, 40%W, -27,814.35
- **Month**: `2026-10`: 49t, 49%W, +56,005.82 (fees +14,138.93), `2026-11`: 132t, 45%W, +148,773.20 (fees +38,300.05), `2026-12`: 134t, 33%W, -298,114.81 (fees +37,022.81)
- **Entry IST**: `09:15-09:44`: 42t, 45%W, +94,555.12, `09:45-10:29`: 49t, 31%W, -154,836.53, `10:30-11:59`: 85t, 47%W, +100,013.85, `12:00-13:59`: 101t, 36%W, -126,559.56, `14:00-14:59`: 38t, 45%W, -6,508.67
- **Hold sec**: `<30s`: 14t, 7%W, -84,320.28, `30-119s`: 77t, 17%W, -440,604.88, `120-599s`: 105t, 50%W, +245,477.52, `600-1799s`: 57t, 51%W, +119,009.78, `>=1800s`: 62t, 52%W, +67,102.07

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-23 `22850PE` 1524.9s `TARGET (22542.7) (locked +18 % at 09:45:47)` `+77,817.23`; 2026-11-17 `25500PE` 392.5s `TRAIL (locked +18 % at 13:03:58)` `+66,892.26`; 2026-12-03 `25850PE` 1356.5s `TARGET (25630.4) (locked +18 % at 09:39:37)` `+53,393.53`; 2026-10-21 `23050PE` 5241.3s `TARGET (22791.8) (locked +18 % at 11:19:20)` `+50,963.40`; 2026-11-25 `26000PE` 1625.2s `TARGET (25768.3) (locked +18 % at 12:31:01)` `+50,732.45`
**Losers**: 2026-10-23 `22500PE` 2438.5s `STOP (impulse origin 22460.4)` `-37,831.86`; 2026-12-15 `25900CE` 80.2s `TRAIL` `-32,936.80`; 2026-11-02 `23300PE` 1970.8s `STOP (impulse origin 23284.2)` `-32,714.21`; 2026-11-17 `25450PE` 101.6s `TRAIL` `-30,844.12`; 2026-11-19 `25200PE` 800.3s `STOP (impulse origin 25253.1)` `-27,576.71`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -164,348.02 | -151,361.59 | +12,986.43 | 8 | -4 | 1/0 | +13,252.42 | -7,275.73 | +20,262.16 | 0/0 | -6,945.36 |
| `failed_followthrough` | early | 22 | +76,074.85 | +94,423.96 | +18,349.11 | 4 | -3 | 0/0 | +17,414.79 | +2,990.76 | +15,358.35 | 0/0 | -1,582.68 |
| `failed_followthrough` | later | 23 | -240,422.87 | -245,785.55 | -5,362.68 | 4 | -1 | 1/0 | -4,162.37 | -10,266.49 | +4,903.81 | 0/0 | -14,726.77 |
| `failed_followthrough` | strict | 32 | -273,614.15 | -277,648.62 | -4,034.47 | 6 | -1 | 1/0 | -3,111.41 | -16,682.63 | +12,648.16 | 0/0 | -23,966.26 |
| `failed_thrust` | all | 45 | -164,348.02 | -126,131.33 | +38,216.69 | -38 | 0 | 7/0 | +70,615.30 | -5,024.32 | +43,241.01 | 38/22 | -62,386.01 |
| `failed_thrust` | early | 22 | +76,074.85 | -60,338.71 | -136,413.56 | -14 | 1 | 4/0 | -117,605.30 | -160,546.91 | +24,133.35 | 14/16 | -172,562.67 |
| `failed_thrust` | later | 23 | -240,422.87 | -65,792.62 | +174,630.25 | -24 | -1 | 3/0 | +188,220.60 | +155,522.59 | +19,107.66 | 24/6 | +74,027.55 |
| `failed_thrust` | strict | 32 | -273,614.15 | -177,830.83 | +95,783.32 | -30 | 0 | 5/0 | +116,726.03 | +83,472.90 | +12,310.42 | 30/14 | -4,819.38 |
| `premium_refusal` | all | 45 | -164,348.02 | -145,547.89 | +18,800.13 | -2 | -1 | 0/0 | +19,093.53 | +21,026.32 | -2,226.19 | 2/0 | +8,773.73 |
| `premium_refusal` | early | 22 | +76,074.85 | +84,848.58 | +8,773.73 | -1 | -1 | 0/0 | +8,835.78 | +10,053.03 | -1,279.30 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -240,422.87 | -230,396.47 | +10,026.40 | -1 | 0 | 0/0 | +10,257.75 | +10,973.29 | -946.89 | 1/0 | +0.00 |
| `premium_refusal` | strict | 32 | -273,614.15 | -263,587.75 | +10,026.40 | -1 | 0 | 0/0 | +10,257.75 | +10,973.29 | -946.89 | 1/0 | +0.00 |
| `spread_toll` | all | 45 | -164,348.02 | -164,348.02 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +76,074.85 | +76,074.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -240,422.87 | -240,422.87 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -273,614.15 | -273,614.15 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -164,348.02 | -103,014.10 | +61,333.92 | -33 | -4 | 7/0 | +89,167.03 | +76,846.34 | -15,512.42 | 33/27 | +6,239.02 |
| `trend_conflict` | early | 22 | +76,074.85 | +99,217.15 | +23,142.30 | -15 | -2 | 4/0 | +36,456.75 | +36,083.92 | -12,941.62 | 15/13 | -31,952.60 |
| `trend_conflict` | later | 23 | -240,422.87 | -202,231.25 | +38,191.62 | -18 | -2 | 3/0 | +52,710.28 | +40,762.42 | -2,570.80 | 18/14 | +2,957.56 |
| `trend_conflict` | strict | 32 | -273,614.15 | -213,333.42 | +60,280.73 | -24 | -5 | 4/0 | +78,527.40 | +87,077.58 | -26,796.85 | 24/18 | +25,046.67 |
| `unconfirmed_recovery` | all | 45 | -164,348.02 | -105,258.12 | +59,089.90 | -55 | -5 | 10/0 | +102,995.22 | +64,506.02 | -5,416.12 | 55/45 | -20.26 |
| `unconfirmed_recovery` | early | 22 | +76,074.85 | +136,983.87 | +60,909.02 | -29 | -4 | 6/0 | +87,514.25 | +59,823.95 | +1,085.07 | 29/26 | +1,798.86 |
| `unconfirmed_recovery` | later | 23 | -240,422.87 | -242,241.99 | -1,819.12 | -26 | -1 | 4/0 | +15,480.97 | +4,682.07 | -6,501.19 | 26/19 | -25,868.76 |
| `unconfirmed_recovery` | strict | 32 | -273,614.15 | -210,945.44 | +62,668.71 | -40 | -4 | 5/0 | +92,136.22 | +67,845.62 | -5,176.91 | 40/30 | +3,558.55 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `130` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`83`** (of which `≥+5%`: **`47`**, `≥+10%`: **`13`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`7`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | +939.25 | +15,083.25 | pnl_rs(gross) |
| 2026-12-17 | 5 | -16,360.50 | +9,204.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -39,438.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +10,270.00 | +10,270.00 | pnl_rs(gross) |
| 2026-12-22 | 21 | +92,878.50 | +132,450.50 | pnl_rs(gross) |
| 2026-12-23 | 5 | -47,281.00 | +7,228.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -2,535.00 | +26,598.00 | pnl_rs(gross) |
| 2026-12-28 | 3 | -45,929.00 | +6,903.00 | pnl_rs(gross) |

### 2026-12-28 Trades (3 closes, day close `-45,929.00`, closed peak `+6,903.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:50:35 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→129.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `LOCK (129.35 fell 10.1 % from best 143.90; armed +18 % at 09:47:55)` | **+6,903.00**
- 10:14:54→10:17:26 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→88.55 | peak `+0.55 pts (+0.5%)` worst `-21.700000000000003` | `STOP (impulse origin 25241.0)` | **-19,747.00**
- 12:25:00→14:55:54 `NIFTY|OPT|2026-12-29|25400|PE` 126.45→75.55 | peak `+12.45 pts (+9.8%)` worst `-50.900000000000006` | `STOP (impulse origin 25351.8)` | **-33,085.00**
