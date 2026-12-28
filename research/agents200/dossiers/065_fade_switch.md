# Agent 065 Evidence Dossier — `fade_switch`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Follow or fade
- **Code pointer**: `apex/engine/paper.py evaluate_fade_switch`
- **Exact mechanic (Doc 209/choices)**: A 10-point impulse is followed or faded according to a 60-point threshold on the 15-minute range.
- **Prior candidate hypothesis (treat as unverified)**: Separate expanding and contracting ranges using only the last two completed windows. On a contracting large range, test the fade branch after a failed fresh extreme. | Risk: A second trend leg can reverse the fade. | Check: Reject if the switched branch loses net versus following on the same completed-range transitions.
- **Doc 207/210 selected rule**: `unconfirmed_recovery` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `654 of 1271`, losing days `22 of 30`, avg `-0.33`, ex-best2 `-0.38`, cause: costs and too many trades; does not know the side, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -344,358.37 | +227,093.75 | +571,452.12 | -7,652.41 | -9,297.51 | 17/27/1 | -516,552.68 | -567,867.14 | 2083 (1039/1043/1, 50.1%) | 0 | 0/0 | 2026-12-08 (+124,062.59) / 2026-10-27 (-97,306.92) |
| Early 22d (≤20 Nov) | 22 | -444,001.75 | -155,707.50 | +288,294.25 | -20,181.90 | -15,436.20 | 7/15/0 | -504,023.76 | -512,789.19 | 1124 (545/579/0, 51.5%) | 0 | 0/0 | 2026-10-21 (+33,918.61) / 2026-10-27 (-97,306.92) |
| Later 23d (≥23 Nov) | 23 | +99,643.38 | +382,801.25 | +283,157.87 | +4,332.32 | -7,321.45 | 10/12/1 | -72,550.93 | -73,418.77 | 959 (494/464/1, 48.4%) | 0 | 0/0 | 2026-12-08 (+124,062.59) / 2026-12-11 (-45,545.14) |
| 21–24 Dec | 4 | +25,902.80 | +68,217.50 | +42,314.70 | +6,475.70 | +6,378.86 | 2/2/0 | -56,355.25 | -56,355.25 | 144 (74/69/1, 47.9%) | 0 | 0/0 | 2026-12-22 (+47,487.20) / 2026-12-23 (-34,342.13) |
| Strict whole | 32 | +37,212.61 | +441,889.50 | +404,676.89 | +1,162.89 | -2,963.55 | 15/16/1 | -134,981.70 | -211,117.08 | 1411 (730/680/1, 48.2%) | 0 | 0/0 | 2026-12-08 (+124,062.59) / 2026-11-20 (-58,770.63) |
- Defective 19 Oct (excluded above): `+98,249.14`, closes `48`
- Stale exits: `5`, gap trades: `61`; fill-basis counts: `{'source/source': 2083}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+227,093.75` → after-fee `-344,358.37` (fees `+571,452.12`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-7,652.41` vs `conductor` `-12,520.77`, vs `futures_only` `-10,743.59`, vs `random_entry` `-3,785.34`
- Daily Pearson corr: vs `conductor` `-0.326`, vs `futures_only` `0.018`, vs `random_entry` `-0.103`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `fade_switch_r002` (63.0%, 1357/2083 vs 1427)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TARGET` | 782 | 99.0% | +3,717,829.22 | +4,754.26 | +221,109.03 |
| `STOP` | 781 | 0.0% | -4,018,438.54 | -5,145.25 | +204,404.29 |
| `HOLD-LIMIT` | 520 | 47.1% | -43,749.05 | -84.13 | +145,938.80 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 42 | 470 | 223/247 | -151,135.18 | -237,061.34 | 0 | +4,695.99 |
| `DIRECTIONAL` | 42 | 439 | 208/231 | -234,976.93 | -278,935.74 | 2 | -183,762.72 |
| `COMPRESSION` | 40 | 362 | 172/190 | -172,332.23 | -254,476.88 | 1 | -64,603.71 |
| `UNCERTAIN` | 42 | 325 | 165/160 | -5,196.71 | -58,450.22 | 1 | +65,266.44 |
| `WARMING` | 36 | 136 | 67/69 | -33,193.26 | -54,542.27 | 0 | +818.34 |
| `EXHAUSTION` | 36 | 126 | 52/74 | -84,301.07 | -98,051.48 | 0 | -88,912.33 |
| `BREAKOUT` | 34 | 94 | 47/47 | -91,711.94 | -116,774.78 | 1 | -58,646.27 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 999t, 49%W, -156,979.10, `PE`: 1084t, 49%W, -187,379.27
- **Month**: `2026-10`: 480t, 50%W, -104,216.76 (fees +128,952.51), `2026-11`: 934t, 47%W, -346,731.22 (fees +245,178.47), `2026-12`: 669t, 51%W, +106,589.61 (fees +197,321.14)
- **Entry IST**: `09:15-09:44`: 241t, 46%W, -185,379.14, `09:45-10:29`: 439t, 51%W, -61,700.27, `10:30-11:59`: 493t, 52%W, +161,245.89, `12:00-13:59`: 638t, 48%W, -113,989.08, `14:00-14:59`: 239t, 46%W, -100,566.28, `15:00+`: 33t, 33%W, -43,969.49
- **Hold sec**: `<30s`: 303t, 43%W, -254,602.52, `30-119s`: 958t, 50%W, -68,452.90, `120-599s`: 822t, 49%W, -21,302.95

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26050PE` 87.3s `TARGET` `+93,355.87`; 2026-12-08 `26100PE` 181.1s `HOLD-LIMIT` `+34,439.59`; 2026-12-01 `25850CE` 101.7s `TARGET` `+34,019.60`; 2026-12-22 `25400CE` 21.8s `TARGET` `+30,998.02`; 2026-12-22 `25350CE` 63.9s `TARGET` `+29,517.12`
**Losers**: 2026-12-08 `26050PE` 92.0s `STOP` `-62,835.42`; 2026-12-01 `25950PE` 96.1s `STOP` `-41,272.93`; 2026-12-22 `25450PE` 71.7s `STOP` `-37,240.81`; 2026-12-22 `25350PE` 59.3s `STOP` `-30,683.51`; 2026-11-17 `25450PE` 86.1s `STOP` `-25,147.05`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 43 | -772,847.32 | -817,462.97 | -44,615.65 | 26 | 0 | 0/0 | -38,195.11 | -36,858.85 | -7,756.80 | 0/0 | -56,062.99 |
| `failed_followthrough` | early | 22 | -646,281.91 | -699,837.11 | -53,555.20 | 15 | 1 | 0/0 | -48,149.02 | -48,899.70 | -4,655.50 | 0/0 | -57,995.98 |
| `failed_followthrough` | later | 21 | -126,565.41 | -117,625.86 | +8,939.55 | 11 | -1 | 0/0 | +9,953.91 | +12,040.85 | -3,101.30 | 0/0 | -2,507.79 |
| `failed_followthrough` | strict | 30 | -325,144.26 | -363,089.67 | -37,945.41 | 19 | -1 | 0/0 | -32,525.50 | -30,397.25 | -7,548.16 | 0/0 | -47,061.83 |
| `failed_thrust` | all | 43 | -772,847.32 | -696,280.85 | +76,566.47 | -226 | -1 | 2/0 | +244,695.27 | +126,414.09 | -49,847.62 | 226/208 | +49,768.70 |
| `failed_thrust` | early | 22 | -646,281.91 | -611,025.04 | +35,256.87 | -132 | 0 | 0/0 | +116,893.45 | +75,354.86 | -40,097.99 | 132/111 | +18,895.71 |
| `failed_thrust` | later | 21 | -126,565.41 | -85,255.81 | +41,309.60 | -94 | -1 | 2/0 | +127,801.82 | +51,059.23 | -9,749.63 | 94/97 | +14,511.83 |
| `failed_thrust` | strict | 30 | -325,144.26 | -290,251.05 | +34,893.21 | -143 | -1 | 2/0 | +156,831.11 | +53,085.05 | -18,191.84 | 143/149 | +8,095.44 |
| `premium_refusal` | all | 43 | -772,847.32 | -778,036.59 | -5,189.27 | -5 | 1 | 0/0 | -1,684.15 | -669.24 | -4,520.03 | 5/3 | -8,522.08 |
| `premium_refusal` | early | 22 | -646,281.91 | -641,742.36 | +4,539.55 | -3 | 0 | 0/0 | +4,499.88 | +9,660.09 | -5,120.54 | 3/0 | +2,451.41 |
| `premium_refusal` | later | 21 | -126,565.41 | -136,294.23 | -9,728.82 | -2 | 1 | 0/0 | -6,184.03 | -10,329.33 | +600.51 | 2/3 | -13,061.63 |
| `premium_refusal` | strict | 30 | -325,144.26 | -335,210.79 | -10,066.53 | -3 | 1 | 0/0 | -7,045.85 | -6,257.86 | -3,808.67 | 3/3 | -12,901.17 |
| `spread_toll` | all | 43 | -772,847.32 | -772,847.32 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -646,281.91 | -646,281.91 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 21 | -126,565.41 | -126,565.41 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 30 | -325,144.26 | -325,144.26 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 43 | -772,847.32 | -572,865.63 | +199,981.69 | -149 | -3 | 2/0 | +308,496.84 | +156,807.23 | +43,174.46 | 149/144 | +68,216.50 |
| `trend_conflict` | early | 22 | -646,281.91 | -564,367.24 | +81,914.67 | -83 | -2 | 0/0 | +132,246.88 | +101,924.75 | -20,010.08 | 83/75 | +54,415.98 |
| `trend_conflict` | later | 21 | -126,565.41 | -8,498.39 | +118,067.02 | -66 | -1 | 2/0 | +176,249.96 | +54,882.48 | +63,184.54 | 66/69 | -13,698.17 |
| `trend_conflict` | strict | 30 | -325,144.26 | -129,220.55 | +195,923.71 | -106 | -3 | 2/0 | +274,092.96 | +138,470.97 | +57,452.74 | 106/103 | +64,158.52 |
| `unconfirmed_recovery` | all | 43 | -772,847.32 | -644,016.33 | +128,830.99 | -227 | -2 | 2/0 | +308,057.58 | +143,887.16 | -15,056.17 | 227/208 | +84,952.91 |
| `unconfirmed_recovery` | early | 22 | -646,281.91 | -549,676.43 | +96,605.48 | -119 | -1 | 0/0 | +186,164.01 | +109,766.31 | -13,160.83 | 119/117 | +52,727.40 |
| `unconfirmed_recovery` | later | 21 | -126,565.41 | -94,339.90 | +32,225.51 | -108 | -1 | 2/0 | +121,893.57 | +34,120.85 | -1,895.34 | 108/91 | -2,262.56 |
| `unconfirmed_recovery` | strict | 30 | -325,144.26 | -252,468.71 | +72,675.55 | -156 | -1 | 2/0 | +204,076.77 | +72,557.50 | +118.05 | 156/147 | +28,797.47 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `710` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`306`** (of which `≥+5%`: **`30`**, `≥+10%`: **`8`**, `≥+15%`: **`5`**)
- Closed daily balance went `>0` then ended `<0`: **`9`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 35 | -13,500.50 | +3,909.75 | pnl_rs(gross) |
| 2026-12-17 | 43 | -7,156.50 | +17,082.00 | pnl_rs(gross) |
| 2026-12-18 | 30 | +7,696.00 | +13,198.25 | pnl_rs(gross) |
| 2026-12-21 | 24 | +42,614.00 | +57,970.25 | pnl_rs(gross) |
| 2026-12-22 | 40 | +40,244.75 | +54,951.00 | pnl_rs(gross) |
| 2026-12-23 | 50 | -30,439.50 | +3,510.00 | pnl_rs(gross) |
| 2026-12-24 | 29 | -16,490.50 | +1,930.50 | pnl_rs(gross) |
| 2026-12-28 | 38 | -27,010.75 | +9,912.50 | pnl_rs(gross) |

### 2026-12-28 Trades (38 closes, day close `-27,010.75`, closed peak `+9,912.50`, metric `pnl_rs(gross)`)
- 09:30:15→09:31:05 `NIFTY|OPT|2026-12-29|25150|CE` 145.35→136.60 | peak `+0.00 pts (+0.0%)` worst `-8.75` | `STOP` | **-5,687.50**
- 09:32:39→09:34:04 `NIFTY|OPT|2026-12-29|25150|CE` 142.00→152.70 | peak `+11.35 pts (+8.0%)` worst `-3.6500000000000057` | `TARGET` | **+6,955.00**
- 09:36:42→09:37:35 `NIFTY|OPT|2026-12-29|25150|CE` 151.00→164.30 | peak `+14.80 pts (+9.8%)` worst `-4.650000000000006` | `TARGET` | **+8,645.00**
- 09:38:36→09:39:37 `NIFTY|OPT|2026-12-29|25150|CE` 146.10→136.40 | peak `+1.00 pts (+0.7%)` worst `-10.449999999999989` | `STOP` | **-6,935.50**
- 09:40:41→09:41:13 `NIFTY|OPT|2026-12-29|25300|PE` 122.00→111.95 | peak `+2.60 pts (+2.1%)` worst `-11.25` | `STOP` | **-7,839.00**
- 09:45:27→09:45:42 `NIFTY|OPT|2026-12-29|25350|PE` 125.20→118.95 | peak `+0.00 pts (+0.0%)` worst `-6.75` | `STOP` | **-4,468.75**
- 09:47:39→09:50:39 `NIFTY|OPT|2026-12-29|25350|PE` 138.15→131.25 | peak `+5.75 pts (+4.2%)` worst `-9.300000000000011` | `HOLD-LIMIT` | **-4,485.00**
- 09:52:01→09:54:11 `NIFTY|OPT|2026-12-29|25200|CE` 124.10→113.05 | peak `+9.90 pts (+8.0%)` worst `-11.049999999999997` | `STOP` | **-7,182.50**
- 09:56:33→09:59:33 `NIFTY|OPT|2026-12-29|25150|CE` 134.85→131.10 | peak `+5.35 pts (+4.0%)` worst `-6.299999999999983` | `HOLD-LIMIT` | **-2,193.75**
- 10:05:33→10:08:34 `NIFTY|OPT|2026-12-29|25300|PE` 137.25→131.55 | peak `+2.25 pts (+1.6%)` worst `-9.75` | `HOLD-LIMIT` | **-2,964.00**
- 10:13:09→10:15:14 `NIFTY|OPT|2026-12-29|25300|PE` 119.25→104.55 | peak `+3.35 pts (+2.8%)` worst `-14.700000000000003` | `STOP` | **-8,599.50**
- 10:17:24→10:17:27 `NIFTY|OPT|2026-12-29|25200|CE` 129.30→138.75 | peak `+10.35 pts (+8.0%)` worst `0.0` | `TARGET` | **+4,299.75**
- 10:18:40→10:19:40 `NIFTY|OPT|2026-12-29|25250|CE` 127.00→136.40 | peak `+9.40 pts (+7.4%)` worst `-0.5999999999999943` | `TARGET` | **+4,888.00**
- 10:22:03→10:22:59 `NIFTY|OPT|2026-12-29|25400|PE` 119.45→111.15 | peak `+1.45 pts (+1.2%)` worst `-9.049999999999997` | `STOP` | **-4,855.50**
- 10:23:59→10:24:37 `NIFTY|OPT|2026-12-29|25300|CE` 120.65→112.50 | peak `+2.95 pts (+2.4%)` worst `-8.650000000000006` | `STOP` | **-4,238.00**
- ... (23 more trades on 28 Dec omitted for dossier brevity)
