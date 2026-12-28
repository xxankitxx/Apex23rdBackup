# Agent 014 Evidence Dossier — `ch_break`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Channel and rent
- **Code pointer**: `apex/engine/council/ch_break.py _a_on and on_second`
- **Exact mechanic (Doc 209/choices)**: A fresh forward must set a ten-minute extreme with adequate estimated gamma rent.
- **Prior candidate hypothesis (treat as unverified)**: Recalculate rent using only pre-break variance to distinguish an old compression from a single outlying print. | Risk: New volatility can invalidate the pre-break estimate. | Check: Reject if removing single-print confirmations cuts net on first breaks.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `46 of 93`, losing days `12 of 21`, avg `-0.88`, ex-best2 `-1.69`, cause: Entry side wrong from the start: 42 of 46 losers were never up 10 %; about 0.46 % a trade is cost, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +115,835.08 | +172,568.50 | +56,733.42 | +2,574.11 | +0.00 | 21/20/4 | -71,837.91 | -237,119.53 | 212 (114/98/0, 46.2%) | 0 | 0/0 | 2026-10-21 (+94,964.73) / 2026-12-04 (-47,647.73) |
| Early 22d (≤20 Nov) | 22 | +113,863.06 | +143,445.25 | +29,582.19 | +5,175.59 | +0.00 | 10/10/2 | -73,809.93 | -117,140.18 | 107 (57/50/0, 46.7%) | 0 | 0/0 | 2026-10-21 (+94,964.73) / 2026-11-20 (-45,682.85) |
| Later 23d (≥23 Nov) | 23 | +1,972.02 | +29,123.25 | +27,151.23 | +85.74 | +0.00 | 11/10/2 | -75,338.92 | -153,094.87 | 105 (57/48/0, 45.7%) | 0 | 0/0 | 2026-12-15 (+44,195.42) / 2026-12-04 (-47,647.73) |
| 21–24 Dec | 4 | +22,263.46 | +28,626.00 | +6,362.54 | +5,565.87 | +6,813.27 | 3/1/0 | -5,271.30 | -12,019.46 | 23 (16/7/0, 30.4%) | 0 | 0/0 | 2026-12-23 (+20,656.38) / 2026-12-21 (-12,019.46) |
| Strict whole | 32 | +65,975.70 | +107,454.75 | +41,479.05 | +2,061.74 | +1,421.05 | 16/14/2 | -73,184.45 | -167,783.03 | 157 (84/73/0, 46.5%) | 0 | 0/0 | 2026-10-21 (+94,964.73) / 2026-12-04 (-47,647.73) |
- Defective 19 Oct (excluded above): `-3,514.91`, closes `1`
- Stale exits: `5`, gap trades: `0`; fill-basis counts: `{'source/source': 212}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+172,568.50` → after-fee `+115,835.08` (fees `+56,733.42`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+2,574.11` vs `conductor` `-2,294.25`, vs `futures_only` `-517.07`, vs `random_entry` `+6,441.18`
- Daily Pearson corr: vs `conductor` `0.050`, vs `futures_only` `-0.061`, vs `random_entry` `0.144`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 91 | 8.8% | -486,381.24 | -5,344.85 | +23,236.74 |
| `COUNCIL STALL_LOCK` | 75 | 100.0% | +453,841.63 | +6,051.22 | +20,489.37 |
| `COUNCIL BE_LOCK` | 22 | 95.5% | +31,079.12 | +1,412.69 | +6,078.13 |
| `COUNCIL SL` | 13 | 0.0% | -216,657.69 | -16,665.98 | +3,460.94 |
| `COUNCIL GIVEBACK` | 5 | 100.0% | +155,255.98 | +31,051.20 | +1,488.27 |
| `COUNCIL RAMP_LOCK` | 2 | 100.0% | +65,438.28 | +32,719.14 | +731.72 |
| `COUNCIL TIME` | 2 | 100.0% | +53,336.64 | +26,668.32 | +658.86 |
| `TIME (council forced flat)` | 1 | 0.0% | -391.20 | -391.20 | +209.20 |
| `COUNCIL PREM_TRAIL` | 1 | 100.0% | +60,313.56 | +60,313.56 | +380.19 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 26 | 59 | 30/29 | -117,429.40 | -140,910.67 | 2 | -110,773.28 |
| `UNCERTAIN` | 16 | 31 | 20/11 | +7,176.86 | -23,188.24 | 2 | +6,380.71 |
| `COMPRESSION` | 20 | 26 | 15/11 | -503.64 | -45,464.10 | 2 | +17,188.00 |
| `WARMING` | 25 | 26 | 13/13 | +45,523.61 | -10,014.25 | 3 | +66,805.40 |
| `RANGE` | 11 | 17 | 8/9 | +40,148.60 | -20,090.05 | 1 | +42,671.20 |
| `EXHAUSTION` | 7 | 12 | 5/7 | -25,868.50 | -32,588.83 | 1 | -19,880.07 |
| `BREAKOUT` | 7 | 10 | 6/4 | +9,086.83 | +454.54 | 0 | +3,252.75 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 117t, 53%W, +3,383.02, `PE`: 95t, 55%W, +112,452.06
- **Month**: `2026-10`: 57t, 54%W, +160,213.01 (fees +16,898.99), `2026-11`: 78t, 47%W, -85,746.38 (fees +19,706.38), `2026-12`: 77t, 60%W, +41,368.45 (fees +20,128.05)
- **Entry IST**: `09:15-09:44`: 72t, 53%W, +21,963.42, `09:45-10:29`: 44t, 66%W, +50,669.83, `10:30-11:59`: 38t, 47%W, +6,354.32, `12:00-13:59`: 43t, 49%W, +50,625.13, `14:00-14:59`: 15t, 53%W, -13,777.62
- **Hold sec**: `<30s`: 1t, 0%W, -27,198.04, `30-119s`: 5t, 20%W, -49,023.31, `120-599s`: 106t, 47%W, -215,361.36, `600-1799s`: 77t, 64%W, +180,068.28, `>=1800s`: 23t, 61%W, +227,349.51

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-21 `23000PE` 4270.0s `COUNCIL FWD_TRAIL` `+78,592.56`; 2026-10-23 `22500CE` 506.0s `COUNCIL FWD_TRAIL` `+64,163.14`; 2026-11-23 `25950PE` 354.0s `COUNCIL PREM_TRAIL` `+60,313.56`; 2026-10-23 `22750PE` 1924.0s `COUNCIL FWD_TRAIL` `+50,701.50`; 2026-12-15 `26050PE` 878.0s `COUNCIL GIVEBACK` `+44,195.42`
**Losers**: 2026-11-23 `25750PE` 19.0s `COUNCIL SL` `-27,198.04`; 2026-10-22 `22700PE` 802.0s `COUNCIL SL` `-26,802.57`; 2026-12-24 `25350PE` 3650.0s `COUNCIL SL` `-19,437.28`; 2026-10-21 `23000CE` 958.0s `COUNCIL FWD_TRAIL` `-18,439.00`; 2026-11-19 `25300PE` 594.0s `COUNCIL FWD_TRAIL` `-17,255.82`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 41 | -41,865.64 | -33,984.15 | +7,881.49 | 8 | -1 | 1/0 | +7,373.68 | +17,957.50 | -10,076.01 | 0/0 | -6,449.28 |
| `failed_followthrough` | early | 21 | -7,754.79 | -30,610.10 | -22,855.31 | 5 | 0 | 1/0 | -22,407.15 | -17,925.01 | -4,930.30 | 0/0 | -34,020.13 |
| `failed_followthrough` | later | 20 | -34,110.85 | -3,374.05 | +30,736.80 | 3 | -1 | 0/0 | +29,780.83 | +35,882.51 | -5,145.71 | 0/0 | +16,406.03 |
| `failed_followthrough` | strict | 31 | +5,644.71 | +5,428.01 | -216.70 | 7 | 0 | 1/0 | -379.24 | +5,546.89 | -5,763.59 | 0/0 | -14,547.47 |
| `failed_thrust` | all | 41 | -41,865.64 | -42,507.95 | -642.31 | -1 | 0 | 0/0 | +571.00 | -1,348.61 | +706.30 | 1/1 | -10,649.83 |
| `failed_thrust` | early | 21 | -7,754.79 | -8,397.10 | -642.31 | -1 | 0 | 0/0 | +571.00 | -1,348.61 | +706.30 | 1/1 | -10,649.83 |
| `failed_thrust` | later | 20 | -34,110.85 | -34,110.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | strict | 31 | +5,644.71 | +5,002.40 | -642.31 | -1 | 0 | 0/0 | +571.00 | -1,348.61 | +706.30 | 1/1 | -10,649.83 |
| `premium_refusal` | all | 41 | -41,865.64 | -41,865.64 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 21 | -7,754.79 | -7,754.79 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 20 | -34,110.85 | -34,110.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +5,644.71 | +5,644.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 41 | -41,865.64 | -41,865.64 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 21 | -7,754.79 | -7,754.79 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 20 | -34,110.85 | -34,110.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +5,644.71 | +5,644.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 41 | -41,865.64 | -41,865.64 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 21 | -7,754.79 | -7,754.79 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 20 | -34,110.85 | -34,110.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 31 | +5,644.71 | +5,644.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 41 | -41,865.64 | -44,096.25 | -2,230.61 | 0 | 0 | 0/0 | -1,794.89 | -4,131.18 | +1,900.57 | 0/1 | -2,230.61 |
| `unconfirmed_recovery` | early | 21 | -7,754.79 | -9,985.40 | -2,230.61 | 0 | 0 | 0/0 | -1,794.89 | -4,131.18 | +1,900.57 | 0/1 | -2,230.61 |
| `unconfirmed_recovery` | later | 20 | -34,110.85 | -34,110.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 31 | +5,644.71 | +3,414.10 | -2,230.61 | 0 | 0 | 0/0 | -1,794.89 | -4,131.18 | +1,900.57 | 0/1 | -2,230.61 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `68` across `16` active days
- Trades with positive `peak_pts > 0` that ended negative: **`28`** (of which `≥+5%`: **`7`**, `≥+10%`: **`1`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`2`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 2 | +13,692.25 | +24,661.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +1,355.25 | +14,062.75 | pnl_rs(gross) |
| 2026-12-18 | 6 | -7,364.50 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | -13,942.50 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 1 | -9,779.25 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 11 | +48,525.75 | +48,525.75 | pnl_rs(gross) |
| 2026-12-24 | 6 | +4,251.00 | +23,390.25 | pnl_rs(gross) |
| 2026-12-28 | 5 | -11,557.00 | +3,555.50 | pnl_rs(gross) |

### 2026-12-28 Trades (5 closes, day close `-11,557.00`, closed peak `+3,555.50`, metric `pnl_rs(gross)`)
- 09:20:57→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 123.45→124.20 | peak `+11.40 pts (+9.2%)` worst `-14.150000000000006` | `COUNCIL BE_LOCK` | **+585.00**
- 09:37:49→09:38:46 `NIFTY|OPT|2026-12-29|25250|CE` 97.55→82.30 | peak `+1.50 pts (+1.5%)` worst `-15.25` | `COUNCIL SL` | **-14,868.75**
- 10:17:40→10:22:05 `NIFTY|OPT|2026-12-29|25250|CE` 113.50→138.45 | peak `+42.60 pts (+37.5%)` worst `-0.15000000000000568` | `COUNCIL RAMP_LOCK` | **+17,839.25**
- 12:13:02→12:15:36 `NIFTY|OPT|2026-12-29|25300|PE` 103.05→86.00 | peak `+1.45 pts (+1.4%)` worst `-17.049999999999997` | `COUNCIL SL` | **-16,623.75**
- 12:24:54→12:39:03 `NIFTY|OPT|2026-12-29|25300|CE` 87.65→89.20 | peak `+10.35 pts (+11.8%)` worst `-11.300000000000011` | `COUNCIL BE_LOCK` | **+1,511.25**
