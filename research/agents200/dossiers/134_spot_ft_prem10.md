# Agent 134 Evidence Dossier — `spot_ft_prem10`

- **Cluster**: `06_spot_family`
- **Family**: First break premium bracket
- **Code pointer**: `apex/engine/paper.py _premium_book_exit`
- **Exact mechanic (Doc 209/choices)**: The first-break source uses symmetric 10% premium target and stop levels.
- **Prior candidate hypothesis (treat as unverified)**: Keep the stop. Extend the target only if the full-size bid clears the target and spot simultaneously extends its extreme. Trail the last completed higher bid low. | Risk: The apparent extension can reverse immediately. | Check: Reject if incremental gain beyond the original target falls short of incremental giveback.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `449 of 890`, losing days `19 of 29`, avg `-0.35`, ex-best2 `-0.42`, cause: costs: about zero before them, 31 trades a day, both sides of a 12-minute range, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -20,356.97 | +422,360.25 | +442,717.22 | -452.38 | -5,694.91 | 19/25/1 | -322,159.08 | -463,740.31 | 1400 (720/680/0, 48.6%) | 0 | 0/0 | 2026-11-09 (+164,567.16) / 2026-11-27 (-75,786.00) |
| Early 22d (≤20 Nov) | 22 | +326,359.99 | +546,432.25 | +220,072.26 | +14,834.55 | +13,755.13 | 12/10/0 | +24,557.88 | -116,428.91 | 698 (373/325/0, 46.6%) | 0 | 0/0 | 2026-11-09 (+164,567.16) / 2026-11-20 (-61,040.82) |
| Later 23d (≥23 Nov) | 23 | -346,716.96 | -124,072.00 | +222,644.96 | -15,074.65 | -17,920.31 | 7/15/1 | -411,395.90 | -353,065.84 | 702 (347/355/0, 50.6%) | 0 | 0/0 | 2026-12-01 (+34,470.59) / 2026-11-27 (-75,786.00) |
| 21–24 Dec | 4 | -90,378.04 | -45,581.25 | +44,796.79 | -22,594.51 | -27,257.47 | 1/3/0 | -90,972.48 | -90,972.48 | 150 (75/75/0, 50.0%) | 0 | 0/0 | 2026-12-23 (+14,767.52) / 2026-12-22 (-50,630.63) |
| Strict whole | 32 | -317,583.34 | +715.00 | +318,298.34 | -9,924.48 | -14,836.65 | 11/20/1 | -489,288.88 | -459,359.38 | 1004 (503/501/0, 49.9%) | 0 | 0/0 | 2026-11-17 (+137,234.95) / 2026-11-27 (-75,786.00) |
- Defective 19 Oct (excluded above): `-49,697.43`, closes `48`
- Stale exits: `2`, gap trades: `165`; fill-basis counts: `{'source/source': 1400}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+422,360.25` → after-fee `-20,356.97` (fees `+442,717.22`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-452.38` vs `conductor` `-5,320.74`, vs `futures_only` `-3,543.56`, vs `random_entry` `+3,414.69`
- Daily Pearson corr: vs `conductor` `0.128`, vs `futures_only` `0.173`, vs `random_entry` `-0.060`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `STOP (premium -10.1 %)` | 123 | 0.0% | -1,334,025.37 | -10,845.73 | +34,951.62 |
| `TARGET (premium +10.1 %)` | 91 | 100.0% | +889,761.05 | +9,777.59 | +28,825.45 |
| `STOP (premium -10.2 %)` | 85 | 0.0% | -962,746.54 | -11,326.43 | +24,861.54 |
| `STOP (premium -10.0 %)` | 75 | 0.0% | -833,399.91 | -11,112.00 | +21,904.16 |
| `TARGET (premium +10.2 %)` | 67 | 100.0% | +675,203.52 | +10,077.66 | +21,726.48 |
| `TARGET (premium +10.0 %)` | 66 | 100.0% | +550,632.19 | +8,342.91 | +18,238.06 |
| `TARGET (premium +10.3 %)` | 63 | 100.0% | +655,285.45 | +10,401.36 | +20,776.30 |
| `STOP (premium -10.3 %)` | 63 | 0.0% | -689,301.67 | -10,941.30 | +17,815.92 |
| `STOP (premium -10.4 %)` | 55 | 0.0% | -600,650.64 | -10,920.92 | +15,042.89 |
| `STOP (premium -10.5 %)` | 43 | 0.0% | -564,802.69 | -13,134.95 | +14,135.69 |
| `TARGET (premium +10.5 %)` | 42 | 100.0% | +439,318.96 | +10,459.98 | +13,451.54 |
| `TARGET (premium +10.4 %)` | 42 | 100.0% | +408,951.14 | +9,736.93 | +12,833.86 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 42 | 555 | 280/275 | -287,325.26 | -352,452.83 | 0 | -198,005.49 |
| `UNCERTAIN` | 40 | 207 | 104/103 | -6,296.35 | -66,700.83 | 1 | -86,799.15 |
| `COMPRESSION` | 41 | 191 | 101/90 | +23,507.22 | -33,001.16 | 0 | -81,493.23 |
| `RANGE` | 35 | 142 | 77/65 | +233,874.66 | +111,037.02 | 1 | +126,869.91 |
| `BREAKOUT` | 30 | 113 | 57/56 | +1,259.25 | -109,231.77 | 0 | -39,518.26 |
| `WARMING` | 34 | 92 | 48/44 | +8,670.70 | -40,658.06 | 0 | -27,748.83 |
| `EXHAUSTION` | 27 | 58 | 29/29 | -28,746.15 | -66,423.79 | 0 | +21,698.87 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 743t, 53%W, +127,534.93, `PE`: 657t, 50%W, -147,891.90
- **Month**: `2026-10`: 258t, 55%W, +150,586.97 (fees +82,083.78), `2026-11`: 573t, 51%W, +69,008.02 (fees +176,802.48), `2026-12`: 569t, 50%W, -239,951.96 (fees +183,830.96)
- **Entry IST**: `09:15-09:44`: 115t, 49%W, -47,205.68, `09:45-10:29`: 212t, 53%W, +91,305.28, `10:30-11:59`: 312t, 54%W, +74,424.97, `12:00-13:59`: 485t, 52%W, +122,711.88, `14:00-14:59`: 244t, 48%W, -216,812.02, `15:00+`: 32t, 41%W, -44,781.40
- **Hold sec**: `<30s`: 128t, 60%W, +307,420.18, `30-119s`: 328t, 58%W, +428,798.95, `120-599s`: 586t, 50%W, -388,493.47, `600-1799s`: 265t, 45%W, -333,016.34, `>=1800s`: 93t, 47%W, -35,066.29

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `25950CE` 20.8s `TARGET (premium +30.0 %)` `+55,996.79`; 2026-11-17 `25500PE` 20.6s `TARGET (premium +11.8 %)` `+43,041.74`; 2026-10-27 `22700CE` 14.9s `TARGET (premium +17.7 %)` `+38,157.47`; 2026-12-08 `26150PE` 98.9s `TARGET (premium +17.3 %)` `+36,983.97`; 2026-11-09 `24950CE` 28.4s `TARGET (premium +16.8 %)` `+34,659.54`
**Losers**: 2026-11-17 `25400CE` 114.1s `STOP (premium -12.9 %)` `-45,449.64`; 2026-11-17 `25500PE` 84.2s `STOP (premium -10.5 %)` `-45,080.53`; 2026-11-17 `25400CE` 127.2s `STOP (premium -12.7 %)` `-43,313.76`; 2026-11-17 `25400CE` 111.3s `STOP (premium -10.1 %)` `-38,709.68`; 2026-10-27 `22700CE` 26.7s `STOP (premium -14.6 %)` `-38,316.39`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 43 | -55,055.93 | -99,745.13 | -44,689.20 | 30 | -3 | 0/0 | -36,339.46 | +40,096.08 | -84,785.28 | 0/0 | -68,114.87 |
| `failed_followthrough` | early | 21 | +250,508.70 | +184,816.56 | -65,692.14 | 21 | -2 | 0/0 | -54,831.65 | -18,187.78 | -47,504.36 | 0/0 | -89,117.81 |
| `failed_followthrough` | later | 22 | -305,564.63 | -284,561.69 | +21,002.94 | 9 | -1 | 0/0 | +18,492.19 | +58,283.86 | -37,280.92 | 0/0 | +2,046.75 |
| `failed_followthrough` | strict | 31 | -284,996.18 | -245,296.07 | +39,700.11 | 18 | -3 | 0/0 | +39,585.12 | +19,102.47 | +20,597.64 | 0/0 | +16,274.44 |
| `failed_thrust` | all | 43 | -55,055.93 | -26,568.29 | +28,487.64 | -15 | 1 | 0/0 | +32,881.34 | +25,570.03 | +2,917.61 | 15/9 | +185.59 |
| `failed_thrust` | early | 21 | +250,508.70 | +292,506.91 | +41,998.21 | -7 | 0 | 0/0 | +41,476.48 | +22,509.20 | +19,489.01 | 7/3 | +13,696.16 |
| `failed_thrust` | later | 22 | -305,564.63 | -319,075.20 | -13,510.57 | -8 | 1 | 0/0 | -8,595.14 | +3,060.83 | -16,571.40 | 8/6 | -21,149.64 |
| `failed_thrust` | strict | 31 | -284,996.18 | -288,051.47 | -3,055.29 | -12 | 1 | 0/0 | +3,525.68 | +19,793.62 | -22,848.91 | 12/8 | -10,694.36 |
| `premium_refusal` | all | 43 | -55,055.93 | -39,683.58 | +15,372.35 | -3 | 0 | 0/0 | +13,037.47 | +15,842.11 | -469.76 | 3/0 | +7,208.15 |
| `premium_refusal` | early | 21 | +250,508.70 | +250,508.70 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 22 | -305,564.63 | -290,192.28 | +15,372.35 | -3 | 0 | 0/0 | +13,037.47 | +15,842.11 | -469.76 | 3/0 | +7,208.15 |
| `premium_refusal` | strict | 31 | -284,996.18 | -269,623.83 | +15,372.35 | -3 | 0 | 0/0 | +13,037.47 | +15,842.11 | -469.76 | 3/0 | +7,208.15 |
| `spread_toll` | all | 43 | -55,055.93 | -55,055.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 21 | +250,508.70 | +250,508.70 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -305,564.63 | -305,564.63 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -284,996.18 | -284,996.18 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 43 | -55,055.93 | -55,055.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 21 | +250,508.70 | +250,508.70 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 22 | -305,564.63 | -305,564.63 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 31 | -284,996.18 | -284,996.18 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 43 | -55,055.93 | -35,626.40 | +19,429.53 | -8 | -1 | 0/0 | +26,378.68 | +30,811.17 | -11,381.64 | 8/6 | -2,811.34 |
| `unconfirmed_recovery` | early | 21 | +250,508.70 | +245,702.65 | -4,806.05 | -4 | -1 | 0/0 | +616.88 | +11,956.47 | -16,762.52 | 4/3 | -27,046.92 |
| `unconfirmed_recovery` | later | 22 | -305,564.63 | -281,329.05 | +24,235.58 | -4 | 0 | 0/0 | +25,761.80 | +18,854.70 | +5,380.88 | 4/3 | +12,391.62 |
| `unconfirmed_recovery` | strict | 31 | -284,996.18 | -261,907.56 | +23,088.62 | -7 | -1 | 0/0 | +27,978.42 | +24,205.56 | -1,116.94 | 7/4 | +11,244.66 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `588` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`266`** (of which `≥+5%`: **`104`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`10`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 15 | +27,543.75 | +53,920.75 | pnl_rs(gross) |
| 2026-12-17 | 18 | -45,841.25 | +5,261.75 | pnl_rs(gross) |
| 2026-12-18 | 22 | +33,052.50 | +79,339.00 | pnl_rs(gross) |
| 2026-12-21 | 28 | -30,098.25 | +46,270.25 | pnl_rs(gross) |
| 2026-12-22 | 79 | -37,131.25 | +110,727.50 | pnl_rs(gross) |
| 2026-12-23 | 24 | +21,160.75 | +23,842.00 | pnl_rs(gross) |
| 2026-12-24 | 20 | -11,706.50 | +28,489.50 | pnl_rs(gross) |
| 2026-12-28 | 40 | -9,594.00 | +51,964.25 | pnl_rs(gross) |

### 2026-12-28 Trades (40 closes, day close `-9,594.00`, closed peak `+51,964.25`, metric `pnl_rs(gross)`)
- 09:29:48→09:34:03 `NIFTY|OPT|2026-12-29|25300|PE` 127.00→112.15 | peak `+7.85 pts (+6.2%)` worst `-14.849999999999994` | `STOP (premium -11.7 %)` | **-11,583.00**
- 09:35:40→09:36:51 `NIFTY|OPT|2026-12-29|25200|CE` 127.85→114.45 | peak `+1.50 pts (+1.2%)` worst `-13.399999999999991` | `STOP (premium -10.5 %)` | **-8,710.00**
- 09:37:34→09:38:25 `NIFTY|OPT|2026-12-29|25200|CE` 129.80→115.75 | peak `+2.00 pts (+1.5%)` worst `-14.050000000000011` | `STOP (premium -10.8 %)` | **-8,219.25**
- 09:45:30→09:47:39 `NIFTY|OPT|2026-12-29|25200|CE` 131.55→116.90 | peak `+7.35 pts (+5.6%)` worst `-14.650000000000006` | `STOP (premium -11.1 %)` | **-7,618.00**
- 09:54:15→09:58:20 `NIFTY|OPT|2026-12-29|25350|PE` 144.60→158.95 | peak `+14.85 pts (+10.3%)` worst `-2.0999999999999943` | `TARGET (premium +10.3 %)` | **+5,596.50**
- 09:58:20→10:05:27 `NIFTY|OPT|2026-12-29|25300|PE` 124.55→137.60 | peak `+13.10 pts (+10.5%)` worst `-4.549999999999997` | `TARGET (premium +10.5 %)` | **+6,786.00**
- 10:05:28→10:09:23 `NIFTY|OPT|2026-12-29|25300|PE` 138.40→123.70 | peak `+1.10 pts (+0.8%)` worst `-14.700000000000003` | `STOP (premium -10.6 %)` | **-7,644.00**
- 10:12:22→10:14:55 `NIFTY|OPT|2026-12-29|25150|CE` 125.15→138.60 | peak `+13.45 pts (+10.7%)` worst `-2.8500000000000085` | `TARGET (premium +10.7 %)` | **+6,994.00**
- 10:14:58→10:15:57 `NIFTY|OPT|2026-12-29|25150|CE` 137.55→150.35 | peak `+13.85 pts (+10.1%)` worst `-0.30000000000001137` | `TARGET (premium +10.1 %)` | **+6,656.00**
- 10:15:58→10:17:23 `NIFTY|OPT|2026-12-29|25200|CE` 117.05→129.45 | peak `+12.40 pts (+10.6%)` worst `-4.049999999999997` | `TARGET (premium +10.6 %)` | **+8,060.00**
- 10:17:24→10:17:31 `NIFTY|OPT|2026-12-29|25200|CE` 129.30→149.90 | peak `+20.60 pts (+15.9%)` worst `0.0` | `TARGET (premium +15.9 %)` | **+13,390.00**
- 10:17:32→10:18:55 `NIFTY|OPT|2026-12-29|25200|CE` 152.05→169.40 | peak `+17.35 pts (+11.4%)` worst `-5.550000000000011` | `TARGET (premium +11.4 %)` | **+11,277.50**
- 10:19:09→10:20:25 `NIFTY|OPT|2026-12-29|25250|CE` 133.15→146.75 | peak `+14.55 pts (+10.9%)` worst `-4.950000000000017` | `TARGET (premium +10.2 %)` | **+11,492.00**
- 10:20:28→10:28:00 `NIFTY|OPT|2026-12-29|25250|CE` 147.90→132.50 | peak `+13.20 pts (+8.9%)` worst `-15.400000000000006` | `STOP (premium -10.4 %)` | **-13,013.00**
- 10:31:33→10:44:24 `NIFTY|OPT|2026-12-29|25300|CE` 120.80→131.55 | peak `+12.20 pts (+10.1%)` worst `-9.349999999999994` | `TARGET (premium +10.1 %)` | **+9,782.50**
- ... (25 more trades on 28 Dec omitted for dossier brevity)
