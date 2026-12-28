# Agent 117 Evidence Dossier — `premium_momentum`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Option momentum control
- **Code pointer**: `apex/engine/paper.py evaluate_momentum_entry`
- **Exact mechanic (Doc 209/choices)**: A rearmed five-minute premium increase plus a rise in delta can fire without a theta model.
- **Prior candidate hypothesis (treat as unverified)**: Measure the move from the prior offer to the current executable bid so a widened spread cannot create an apparent breakout. | Risk: A real move can begin on a thin book. | Check: Reject if the rate of momentum entries immediately underwater after fees does not fall at matched spread widths.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `270 of 428`, losing days `26 of 30`, avg `-0.87`, ex-best2 `-1.19`, cause: loses before costs; buys after the premium has jumped; skips its partner's market check, prior label: `Retire: only with other changes`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -601,453.78 | -417,387.75 | +184,066.03 | -13,365.64 | -8,647.49 | 10/34/1 | -773,316.68 | -691,639.94 | 659 (264/392/3, 59.5%) | 0 | 0/0 | 2026-11-09 (+101,604.65) / 2026-11-23 (-94,659.77) |
| Early 22d (≤20 Nov) | 22 | -233,544.50 | -139,815.00 | +93,729.50 | -10,615.66 | -10,042.99 | 5/17/0 | -356,555.04 | -279,021.34 | 341 (138/202/1, 59.2%) | 0 | 0/0 | 2026-11-09 (+101,604.65) / 2026-11-03 (-89,235.94) |
| Later 23d (≥23 Nov) | 23 | -367,909.28 | -277,572.75 | +90,336.53 | -15,996.06 | -8,158.54 | 5/17/1 | -475,018.47 | -458,095.44 | 318 (126/190/2, 59.7%) | 0 | 0/0 | 2026-12-22 (+70,258.25) / 2026-11-23 (-94,659.77) |
| 21–24 Dec | 4 | +66,030.23 | +81,087.50 | +15,057.27 | +16,507.56 | +9,963.96 | 2/2/0 | -41,078.96 | -24,155.93 | 56 (25/31/0, 55.4%) | 0 | 0/0 | 2026-12-22 (+70,258.25) / 2026-12-21 (-24,155.93) |
| Strict whole | 32 | -641,910.42 | -508,462.50 | +133,447.92 | -20,059.70 | -12,213.21 | 5/26/1 | -733,574.56 | -695,245.64 | 475 (183/290/2, 61.1%) | 0 | 0/0 | 2026-12-22 (+70,258.25) / 2026-11-23 (-94,659.77) |
- Defective 19 Oct (excluded above): `-45,702.13`, closes `26`
- Stale exits: `0`, gap trades: `33`; fill-basis counts: `{'source/source': 659}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-417,387.75` → after-fee `-601,453.78` (fees `+184,066.03`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-13,365.64` vs `conductor` `-18,234.00`, vs `futures_only` `-16,456.82`, vs `random_entry` `-9,498.57`
- Daily Pearson corr: vs `conductor` `-0.036`, vs `futures_only` `-0.210`, vs `random_entry` `0.254`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 360 | 71.1% | +2,400,066.77 | +6,666.85 | +103,950.98 |
| `STOP` | 291 | 0.0% | -3,075,746.08 | -10,569.57 | +77,471.58 |
| `THESIS-VOID (synchrony flipped)` | 5 | 40.0% | +73,202.08 | +14,640.42 | +1,937.92 |
| `TIME (15:25 flatten)` | 2 | 50.0% | -421.13 | -210.56 | +434.13 |
| `TIME (15:40 flatten)` | 1 | 100.0% | +1,444.58 | +1,444.58 | +271.42 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 43 | 270 | 103/167 | -238,786.44 | -294,041.62 | 10 | -188,319.26 |
| `UNCERTAIN` | 33 | 123 | 51/72 | -8,116.02 | -68,509.64 | 7 | -152,360.57 |
| `RANGE` | 13 | 96 | 43/53 | -28,523.60 | -208,412.46 | 10 | +5,928.32 |
| `COMPRESSION` | 20 | 93 | 36/57 | -232,858.77 | -288,043.15 | 5 | -240,398.09 |
| `BREAKOUT` | 26 | 36 | 9/27 | -116,403.54 | -134,741.16 | 1 | -130,002.48 |
| `EXHAUSTION` | 19 | 35 | 14/21 | +1,519.36 | -42,988.88 | 1 | +45,105.45 |
| `WARMING` | 6 | 6 | 3/3 | +39,676.54 | +15,874.42 | 2 | +46,272.35 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 342t, 40%W, -155,226.07, `PE`: 317t, 38%W, -446,227.71
- **Month**: `2026-10`: 133t, 35%W, -124,033.82 (fees +35,568.82), `2026-11`: 280t, 39%W, -244,078.99 (fees +73,639.24), `2026-12`: 246t, 42%W, -233,340.97 (fees +74,857.97)
- **Entry IST**: `09:15-09:44`: 70t, 49%W, +78,388.88, `09:45-10:29`: 119t, 37%W, -94,801.20, `10:30-11:59`: 152t, 35%W, -226,857.87, `12:00-13:59`: 202t, 45%W, +44,068.77, `14:00-14:59`: 101t, 34%W, -364,520.96, `15:00+`: 15t, 27%W, -37,731.40
- **Hold sec**: `<30s`: 27t, 7%W, -120,613.54, `30-119s`: 204t, 20%W, -1,037,756.17, `120-599s`: 368t, 49%W, +142,969.37, `600-1799s`: 58t, 62%W, +394,033.82, `>=1800s`: 2t, 50%W, +19,912.74

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-15 `25950CE` 685.0s `TRAIL` `+88,779.33`; 2026-12-08 `26050PE` 431.3s `TRAIL` `+80,556.30`; 2026-11-17 `25400CE` 850.7s `TRAIL` `+80,158.74`; 2026-12-08 `26150PE` 1061.3s `TRAIL` `+78,435.38`; 2026-12-08 `26000CE` 386.2s `TRAIL` `+71,840.92`
**Losers**: 2026-12-08 `26000CE` 149.1s `STOP` `-95,851.06`; 2026-12-15 `26000PE` 818.4s `STOP` `-89,739.65`; 2026-12-08 `26000CE` 767.4s `STOP` `-74,068.21`; 2026-12-15 `25950CE` 91.9s `STOP` `-65,484.02`; 2026-12-08 `26000PE` 329.3s `STOP` `-64,965.76`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -583,492.47 | -556,575.46 | +26,917.01 | 6 | -1 | 1/0 | +25,679.95 | +53,700.42 | -26,783.41 | 0/0 | -11,079.90 |
| `failed_followthrough` | early | 22 | -236,369.64 | -216,236.01 | +20,133.63 | 3 | -1 | 1/0 | +19,651.27 | +13,004.24 | +7,129.39 | 0/0 | -17,863.28 |
| `failed_followthrough` | later | 23 | -347,122.83 | -340,339.45 | +6,783.38 | 3 | 0 | 0/0 | +6,028.68 | +40,696.18 | -33,912.80 | 0/0 | -40.79 |
| `failed_followthrough` | strict | 32 | -613,774.28 | -590,145.10 | +23,629.18 | 5 | 0 | 1/0 | +22,279.98 | +45,600.75 | -21,971.57 | 0/0 | -14,367.73 |
| `failed_thrust` | all | 45 | -583,492.47 | -528,620.34 | +54,872.13 | -16 | -2 | 4/0 | +65,813.47 | -31,998.95 | +86,871.08 | 16/12 | -6,779.18 |
| `failed_thrust` | early | 22 | -236,369.64 | -230,940.10 | +5,429.54 | -9 | -2 | 0/0 | +11,311.11 | +21,335.27 | -15,905.73 | 9/5 | -4,624.72 |
| `failed_thrust` | later | 23 | -347,122.83 | -297,680.24 | +49,442.59 | -7 | 0 | 4/0 | +54,502.36 | -53,334.22 | +102,776.81 | 7/7 | -12,208.72 |
| `failed_thrust` | strict | 32 | -613,774.28 | -563,115.83 | +50,658.45 | -12 | -2 | 4/0 | +59,909.47 | -44,697.82 | +95,356.27 | 12/11 | -10,992.86 |
| `premium_refusal` | all | 45 | -583,492.47 | -590,116.33 | -6,623.86 | 0 | 0 | 0/0 | -5,693.45 | -9,884.01 | +3,260.15 | 0/1 | -6,623.86 |
| `premium_refusal` | early | 22 | -236,369.64 | -242,993.50 | -6,623.86 | 0 | 0 | 0/0 | -5,693.45 | -9,884.01 | +3,260.15 | 0/1 | -6,623.86 |
| `premium_refusal` | later | 23 | -347,122.83 | -347,122.83 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -613,774.28 | -620,398.14 | -6,623.86 | 0 | 0 | 0/0 | -5,693.45 | -9,884.01 | +3,260.15 | 0/1 | -6,623.86 |
| `spread_toll` | all | 45 | -583,492.47 | -583,492.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -236,369.64 | -236,369.64 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -347,122.83 | -347,122.83 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -613,774.28 | -613,774.28 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -583,492.47 | -583,492.47 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | -236,369.64 | -236,369.64 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 23 | -347,122.83 | -347,122.83 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | -613,774.28 | -613,774.28 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 45 | -583,492.47 | -470,425.81 | +113,066.66 | -21 | 0 | 2/0 | +118,075.72 | +165,332.95 | -52,266.29 | 21/6 | +39,626.58 |
| `unconfirmed_recovery` | early | 22 | -236,369.64 | -167,549.11 | +68,820.53 | -8 | 0 | 1/0 | +70,747.04 | +55,666.56 | +13,153.97 | 8/3 | -4,619.55 |
| `unconfirmed_recovery` | later | 23 | -347,122.83 | -302,876.70 | +44,246.13 | -13 | 0 | 1/0 | +47,328.68 | +109,666.39 | -65,420.26 | 13/3 | +16,047.88 |
| `unconfirmed_recovery` | strict | 32 | -613,774.28 | -499,080.17 | +114,694.11 | -18 | 0 | 1/0 | +118,554.34 | +182,496.31 | -67,802.20 | 18/4 | +41,254.03 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `273` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`147`** (of which `≥+5%`: **`47`**, `≥+10%`: **`20`**, `≥+15%`: **`9`**)
- Closed daily balance went `>0` then ended `<0`: **`11`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -1,810.25 | +8,076.25 | pnl_rs(gross) |
| 2026-12-17 | 13 | -22,935.25 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 10 | -12,239.50 | +3,740.75 | pnl_rs(gross) |
| 2026-12-21 | 16 | -28,609.75 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 25 | +53,794.00 | +53,794.00 | pnl_rs(gross) |
| 2026-12-23 | 12 | -10,617.75 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -357.50 | +6,077.50 | pnl_rs(gross) |
| 2026-12-28 | 23 | -66,313.00 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (23 closes, day close `-66,313.00`, closed peak `+0.00`, metric `pnl_rs(gross)`)
- 09:26:44→09:28:04 `NIFTY|OPT|2026-12-29|25250|CE` 97.00→85.50 | peak `+3.85 pts (+4.0%)` worst `-11.650000000000006` | `STOP` | **-11,212.50**
- 09:30:24→09:32:13 `NIFTY|OPT|2026-12-29|25250|PE` 98.10→91.65 | peak `+6.80 pts (+6.9%)` worst `-7.099999999999994` | `STOP` | **-5,450.25**
- 09:37:20→09:38:27 `NIFTY|OPT|2026-12-29|25250|CE` 98.15→86.45 | peak `+2.90 pts (+3.0%)` worst `-11.700000000000003` | `STOP` | **-9,886.50**
- 09:40:07→09:41:12 `NIFTY|OPT|2026-12-29|25250|PE` 100.65→85.50 | peak `+0.50 pts (+0.5%)` worst `-15.150000000000006` | `STOP` | **-10,832.25**
- 09:43:45→09:47:03 `NIFTY|OPT|2026-12-29|25250|CE` 93.30→95.80 | peak `+12.70 pts (+13.6%)` worst `-6.1499999999999915` | `TRAIL` | **+1,625.00**
- 09:52:32→09:53:56 `NIFTY|OPT|2026-12-29|25250|CE` 101.10→89.60 | peak `+0.65 pts (+0.6%)` worst `-11.549999999999997` | `STOP` | **-6,727.50**
- 10:01:01→10:06:42 `NIFTY|OPT|2026-12-29|25250|PE` 95.90→99.00 | peak `+11.10 pts (+11.6%)` worst `-3.8500000000000085` | `TRAIL` | **+1,813.50**
- 10:08:09→10:12:47 `NIFTY|OPT|2026-12-29|25250|PE` 101.20→91.00 | peak `+1.95 pts (+1.9%)` worst `-10.200000000000003` | `STOP` | **-5,967.00**
- 10:28:05→10:29:21 `NIFTY|OPT|2026-12-29|25350|PE` 92.85→83.25 | peak `+0.00 pts (+0.0%)` worst `-9.699999999999989` | `STOP` | **-4,992.00**
- 10:44:20→10:53:23 `NIFTY|OPT|2026-12-29|25350|CE` 98.35→109.15 | peak `+20.10 pts (+20.4%)` worst `-7.349999999999994` | `TRAIL` | **+4,914.00**
- 10:54:24→11:14:46 `NIFTY|OPT|2026-12-29|25350|CE` 109.65→99.55 | peak `+7.35 pts (+6.7%)` worst `-13.950000000000003` | `STOP` | **-4,595.50**
- 11:22:05→11:25:24 `NIFTY|OPT|2026-12-29|25400|CE` 85.00→77.60 | peak `+0.45 pts (+0.5%)` worst `-7.400000000000006` | `STOP` | **-3,848.00**
- 11:27:05→11:30:18 `NIFTY|OPT|2026-12-29|25400|PE` 84.30→76.15 | peak `+1.25 pts (+1.5%)` worst `-8.149999999999991` | `STOP` | **-4,238.00**
- 11:40:52→11:46:56 `NIFTY|OPT|2026-12-29|25400|PE` 91.15→90.00 | peak `+8.00 pts (+8.8%)` worst `-3.950000000000003` | `TRAIL` | **-448.50**
- 11:58:56→12:03:41 `NIFTY|OPT|2026-12-29|25400|PE` 102.60→105.60 | peak `+11.55 pts (+11.3%)` worst `-4.599999999999994` | `TRAIL` | **+1,170.00**
- ... (8 more trades on 28 Dec omitted for dossier brevity)
