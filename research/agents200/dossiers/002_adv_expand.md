# Agent 002 Evidence Dossier — `adv_expand`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Expansion score
- **Code pointer**: `apex/engine/council/adv_expand.py Strategy._signal`
- **Exact mechanic (Doc 209/choices)**: The additive score uses compression, forward break, Bank Nifty and weighted stocks. The configured score line is 70.
- **Prior candidate hypothesis (treat as unverified)**: Before adding constituent support, remove the weighted contribution already explained by the bank basket and rescale the remaining available weight. | Risk: Concentrated sector breakouts can be understated. | Check: Reject if the residual reading does not reduce false expansions on bank-led signals or loses net on other sectors.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `180 of 326`, losing days `16 of 23`, avg `+0.07`, ex-best2 `-0.80`, cause: 14 all-in trades a day with 18.6 % swings: compounding turns +0.07 % a trade into -1.23 %; normal days lose before costs (-0.53 %), prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -332,085.86 | -158,268.50 | +173,817.36 | -7,379.69 | -16,392.46 | 14/30/1 | -513,936.17 | -427,871.22 | 632 (294/337/1, 53.3%) | 0 | 0/0 | 2026-12-08 (+97,724.11) / 2026-11-03 (-72,303.06) |
| Early 22d (≤20 Nov) | 22 | -212,356.95 | -130,763.75 | +81,593.20 | -9,652.59 | -18,388.71 | 6/16/0 | -339,768.55 | -269,054.87 | 317 (144/172/1, 54.3%) | 0 | 0/0 | 2026-11-06 (+84,126.20) / 2026-11-03 (-72,303.06) |
| Later 23d (≥23 Nov) | 23 | -119,728.91 | -27,504.75 | +92,224.16 | -5,205.60 | -15,380.63 | 8/14/1 | -262,435.43 | -187,521.11 | 315 (150/165/0, 52.4%) | 0 | 0/0 | 2026-12-08 (+97,724.11) / 2026-11-23 (-68,300.89) |
| 21–24 Dec | 4 | +39,740.45 | +54,759.25 | +15,018.80 | +9,935.11 | +10,036.59 | 2/2/0 | -48,592.77 | -25,315.14 | 53 (28/25/0, 47.2%) | 0 | 0/0 | 2026-12-22 (+44,982.41) / 2026-12-24 (-25,315.14) |
| Strict whole | 32 | -149,022.69 | -22,399.00 | +126,623.69 | -4,656.96 | -8,818.34 | 12/19/1 | -291,729.21 | -297,343.62 | 441 (212/228/1, 51.7%) | 0 | 0/0 | 2026-12-08 (+97,724.11) / 2026-11-03 (-72,303.06) |
- Defective 19 Oct (excluded above): `-64,771.32`, closes `17`
- Stale exits: `5`, gap trades: `0`; fill-basis counts: `{'source/source': 632}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-158,268.50` → after-fee `-332,085.86` (fees `+173,817.36`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-7,379.69` vs `conductor` `-12,248.04`, vs `futures_only` `-10,470.86`, vs `random_entry` `-3,512.62`
- Daily Pearson corr: vs `conductor` `-0.031`, vs `futures_only` `0.196`, vs `random_entry` `-0.007`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 295 | 21.4% | -501,687.75 | -1,700.64 | +79,457.50 |
| `COUNCIL BE` | 121 | 85.1% | +136,839.06 | +1,130.90 | +32,823.94 |
| `COUNCIL GIVEBACK` | 101 | 100.0% | +1,431,179.99 | +14,170.10 | +29,480.51 |
| `COUNCIL SL` | 92 | 0.0% | -1,546,953.05 | -16,814.71 | +25,751.55 |
| `TIME (council forced flat)` | 14 | 71.4% | +96,902.89 | +6,921.64 | +3,733.36 |
| `COUNCIL TIME` | 9 | 66.7% | +51,633.00 | +5,737.00 | +2,570.50 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 40 | 225 | 93/132 | -305,513.49 | -361,296.17 | 16 | -383,894.99 |
| `COMPRESSION` | 38 | 98 | 44/54 | -301,636.46 | -383,100.66 | 4 | -224,412.38 |
| `UNCERTAIN` | 35 | 96 | 48/48 | +16,173.40 | -19,975.12 | 8 | +80,446.67 |
| `WARMING` | 32 | 69 | 34/35 | +112,000.03 | +30,004.56 | 9 | +156,422.23 |
| `RANGE` | 28 | 52 | 28/24 | +142,461.28 | +70,456.27 | 5 | +164,577.84 |
| `EXHAUSTION` | 17 | 24 | 9/15 | +75,377.10 | -5,968.90 | 5 | +66,181.50 |
| `BREAKOUT` | 14 | 20 | 6/14 | -94,067.88 | -102,738.31 | 0 | -79,967.17 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 330t, 43%W, -442,379.10, `PE`: 302t, 47%W, +110,293.24
- **Month**: `2026-10`: 116t, 47%W, -80,889.44 (fees +31,521.94), `2026-11`: 276t, 43%W, -214,310.58 (fees +70,927.08), `2026-12`: 240t, 46%W, -36,885.84 (fees +71,368.34)
- **Entry IST**: `09:15-09:44`: 95t, 43%W, +6,138.33, `09:45-10:29`: 73t, 45%W, -18,814.03, `10:30-11:59`: 151t, 50%W, +224,873.34, `12:00-13:59`: 219t, 44%W, -334,835.22, `14:00-14:59`: 94t, 40%W, -209,448.28
- **Hold sec**: `<30s`: 3t, 33%W, -19,154.30, `30-119s`: 48t, 15%W, -467,938.11, `120-599s`: 279t, 36%W, -1,003,539.29, `600-1799s`: 225t, 52%W, +182,911.77, `>=1800s`: 77t, 74%W, +975,634.07

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-08 `26150PE` 1380.0s `COUNCIL FWD_TRAIL` `+134,900.98`; 2026-12-22 `25450PE` 4423.0s `COUNCIL FWD_TRAIL` `+112,565.61`; 2026-12-08 `25950CE` 1779.0s `COUNCIL FWD_TRAIL` `+91,240.46`; 2026-10-21 `23000PE` 4936.0s `COUNCIL FWD_TRAIL` `+77,757.11`; 2026-11-06 `24800CE` 3404.0s `TIME (council forced flat)` `+73,250.40`
**Losers**: 2026-12-08 `26000PE` 146.0s `COUNCIL SL` `-45,546.69`; 2026-12-08 `26050PE` 236.0s `COUNCIL SL` `-44,767.77`; 2026-12-08 `26000CE` 173.0s `COUNCIL SL` `-44,196.32`; 2026-12-08 `26000CE` 145.0s `COUNCIL SL` `-39,459.92`; 2026-12-08 `26050PE` 223.0s `COUNCIL SL` `-34,211.66`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 41 | -355,206.02 | -285,143.35 | +70,062.67 | 17 | -1 | 3/0 | +64,567.02 | +62,591.59 | +7,471.08 | 0/0 | +40,458.91 |
| `failed_followthrough` | early | 21 | -233,415.20 | -101,511.60 | +131,903.60 | 8 | -3 | 1/0 | +126,442.11 | +98,746.54 | +33,157.06 | 0/0 | +102,299.84 |
| `failed_followthrough` | later | 20 | -121,790.82 | -183,631.75 | -61,840.93 | 9 | 2 | 2/0 | -61,875.09 | -36,154.95 | -25,685.98 | 0/0 | -75,387.35 |
| `failed_followthrough` | strict | 32 | -220,646.30 | -195,961.64 | +24,684.66 | 13 | -1 | 2/0 | +20,875.70 | +16,011.21 | +8,673.45 | 0/0 | -4,919.10 |
| `failed_thrust` | all | 41 | -355,206.02 | -289,702.92 | +65,503.10 | -11 | -1 | 0/0 | +70,346.08 | +78,655.13 | -13,152.03 | 11/5 | +49,920.26 |
| `failed_thrust` | early | 21 | -233,415.20 | -173,089.42 | +60,325.78 | -8 | -1 | 0/0 | +63,025.10 | +67,942.59 | -7,616.81 | 8/2 | +44,742.94 |
| `failed_thrust` | later | 20 | -121,790.82 | -116,613.50 | +5,177.32 | -3 | 0 | 0/0 | +7,320.98 | +10,712.54 | -5,535.22 | 3/3 | -949.20 |
| `failed_thrust` | strict | 32 | -220,646.30 | -164,862.62 | +55,783.68 | -9 | -1 | 0/0 | +59,954.18 | +74,436.39 | -18,652.71 | 9/4 | +40,200.84 |
| `premium_refusal` | all | 41 | -355,206.02 | -379,457.11 | -24,251.09 | -1 | 0 | 1/0 | -22,740.38 | -13,375.13 | -10,875.96 | 1/1 | -26,638.59 |
| `premium_refusal` | early | 21 | -233,415.20 | -260,053.79 | -26,638.59 | 0 | 0 | 1/0 | -25,152.65 | -23,494.97 | -3,143.62 | 0/1 | -26,638.59 |
| `premium_refusal` | later | 20 | -121,790.82 | -119,403.32 | +2,387.50 | -1 | 0 | 0/0 | +2,412.27 | +10,119.84 | -7,732.34 | 1/0 | +0.00 |
| `premium_refusal` | strict | 32 | -220,646.30 | -244,897.39 | -24,251.09 | -1 | 0 | 1/0 | -22,740.38 | -13,375.13 | -10,875.96 | 1/1 | -26,638.59 |
| `spread_toll` | all | 41 | -355,206.02 | -355,206.02 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 21 | -233,415.20 | -233,415.20 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 20 | -121,790.82 | -121,790.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -220,646.30 | -220,646.30 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 41 | -355,206.02 | -355,206.02 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 21 | -233,415.20 | -233,415.20 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 20 | -121,790.82 | -121,790.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | -220,646.30 | -220,646.30 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 41 | -355,206.02 | -349,129.34 | +6,076.68 | -6 | 0 | 1/0 | +10,369.33 | +7,890.91 | -1,814.23 | 6/4 | -8,807.90 |
| `unconfirmed_recovery` | early | 21 | -233,415.20 | -235,780.42 | -2,365.22 | -5 | 0 | 1/0 | +1,267.60 | +34.62 | -2,399.84 | 5/3 | -10,246.03 |
| `unconfirmed_recovery` | later | 20 | -121,790.82 | -113,348.92 | +8,441.90 | -1 | 0 | 0/0 | +9,101.73 | +7,856.29 | +585.61 | 1/1 | -6,442.68 |
| `unconfirmed_recovery` | strict | 32 | -220,646.30 | -201,567.70 | +19,078.60 | -5 | 0 | 0/0 | +22,064.06 | +21,325.41 | -2,246.81 | 5/2 | +4,194.02 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `258` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`122`** (of which `≥+5%`: **`41`**, `≥+10%`: **`9`**, `≥+15%`: **`4`**)
- Closed daily balance went `>0` then ended `<0`: **`7`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 10 | +15,125.50 | +32,574.75 | pnl_rs(gross) |
| 2026-12-17 | 14 | -24,391.25 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 10 | -32,477.25 | +260.00 | pnl_rs(gross) |
| 2026-12-21 | 13 | -12,054.25 | +17,621.50 | pnl_rs(gross) |
| 2026-12-22 | 19 | +113,847.50 | +113,847.50 | pnl_rs(gross) |
| 2026-12-23 | 9 | +28,769.00 | +28,769.00 | pnl_rs(gross) |
| 2026-12-24 | 9 | -10,955.75 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 17 | -70,837.00 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (17 closes, day close `-70,837.00`, closed peak `+0.00`, metric `pnl_rs(gross)`)
- 09:20:55→09:35:28 `NIFTY|OPT|2026-12-29|25250|PE` 97.90→80.60 | peak `+7.00 pts (+7.2%)` worst `-17.30000000000001` | `COUNCIL SL` | **-16,867.50**
- 09:37:24→09:38:49 `NIFTY|OPT|2026-12-29|25250|CE` 96.95→81.75 | peak `+3.60 pts (+3.7%)` worst `-15.200000000000003` | `COUNCIL SL` | **-12,844.00**
- 09:58:59→10:09:14 `NIFTY|OPT|2026-12-29|25250|PE` 95.45→95.95 | peak `+11.55 pts (+12.1%)` worst `-4.400000000000006` | `COUNCIL BE` | **+357.50**
- 11:00:01→11:14:19 `NIFTY|OPT|2026-12-29|25400|CE` 82.60→69.50 | peak `+3.90 pts (+4.7%)` worst `-13.099999999999994` | `COUNCIL SL` | **-11,069.50**
- 11:27:06→11:47:23 `NIFTY|OPT|2026-12-29|25400|PE` 84.80→86.15 | peak `+14.35 pts (+16.9%)` worst `-11.549999999999997` | `COUNCIL BE` | **+877.50**
- 11:56:00→11:58:54 `NIFTY|OPT|2026-12-29|25350|CE` 91.90→78.15 | peak `+0.00 pts (+0.0%)` worst `-13.800000000000011` | `COUNCIL SL` | **-8,937.50**
- 12:12:04→12:15:36 `NIFTY|OPT|2026-12-29|25350|PE` 98.85→114.35 | peak `+36.30 pts (+36.7%)` worst `-1.5` | `COUNCIL GIVEBACK` | **+8,060.00**
- 12:17:41→12:21:11 `NIFTY|OPT|2026-12-29|25300|CE` 80.20→79.95 | peak `+7.80 pts (+9.7%)` worst `-3.25` | `COUNCIL BE` | **-178.75**
- 12:29:51→12:34:22 `NIFTY|OPT|2026-12-29|25300|PE` 77.75→64.35 | peak `+0.20 pts (+0.3%)` worst `-13.400000000000006` | `COUNCIL SL` | **-9,581.00**
- 12:40:13→13:06:02 `NIFTY|OPT|2026-12-29|25350|PE` 96.15→81.45 | peak `+3.55 pts (+3.7%)` worst `-15.25` | `COUNCIL SL` | **-6,688.50**
- 13:07:02→13:13:04 `NIFTY|OPT|2026-12-29|25350|CE` 85.00→72.55 | peak `+0.00 pts (+0.0%)` worst `-12.950000000000003` | `COUNCIL SL` | **-5,664.75**
- 13:20:40→13:25:33 `NIFTY|OPT|2026-12-29|25350|PE` 92.60→94.30 | peak `+9.50 pts (+10.3%)` worst `-2.8999999999999915` | `COUNCIL BE` | **+663.00**
- 13:28:36→13:31:46 `NIFTY|OPT|2026-12-29|25300|CE` 88.80→90.65 | peak `+11.80 pts (+13.3%)` worst `-1.5499999999999972` | `COUNCIL BE` | **+721.50**
- 13:40:23→13:46:38 `NIFTY|OPT|2026-12-29|25350|PE` 90.60→76.40 | peak `+2.25 pts (+2.5%)` worst `-14.199999999999989` | `COUNCIL SL` | **-5,538.00**
- 13:57:02→14:11:36 `NIFTY|OPT|2026-12-29|25350|CE` 74.55→63.50 | peak `+3.55 pts (+4.8%)` worst `-11.149999999999999` | `COUNCIL SL` | **-4,309.50**
- ... (2 more trades on 28 Dec omitted for dossier brevity)
