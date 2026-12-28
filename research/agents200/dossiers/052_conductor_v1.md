# Agent 052 Evidence Dossier — `conductor_v1`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Historical pool
- **Code pointer**: `apex/engine/conductor.py shadow_members and V1_DAY`
- **Exact mechanic (Doc 209/choices)**: This reference resolves the eligible pool as of 16 November. Policy tag v1.
- **Prior candidate hypothesis (treat as unverified)**: Keep the fixed pool as control. Test a twin that deduplicates same-contract entries before assigning the owner by prior independent exits. | Risk: Most apparent diversity may vanish after grouping. | Check: Reject if no owner changes occur or the new ownership lowers net on common entry IDs.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `93 of 169`, losing days `14 of 25`, avg `+0.28`, ex-best2 `-0.71`, cause: Old five-Leader pool; one day carries it, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +359,057.10 | +447,694.00 | +88,636.90 | +7,979.05 | +1,431.39 | 23/20/2 | -46,749.30 | -130,756.87 | 293 (162/131/0, 44.7%) | 25 | 140/183 | 2026-11-17 (+273,094.56) / 2026-11-23 (-82,680.81) |
| Early 22d (≤20 Nov) | 22 | +456,022.52 | +501,205.25 | +45,182.73 | +20,728.30 | +9,538.02 | 13/9/0 | +50,216.12 | -68,475.06 | 140 (90/50/0, 35.7%) | 13 | 59/98 | 2026-11-17 (+273,094.56) / 2026-11-03 (-48,177.93) |
| Later 23d (≥23 Nov) | 23 | -96,965.42 | -53,511.25 | +43,454.17 | -4,215.89 | +0.00 | 10/11/2 | -202,308.04 | -130,756.87 | 153 (72/81/0, 52.9%) | 12 | 81/85 | 2026-12-01 (+60,813.95) / 2026-11-23 (-82,680.81) |
| 21–24 Dec | 4 | -121,223.31 | -118,059.50 | +3,163.81 | -30,305.83 | -21,162.67 | 0/3/1 | -106,633.07 | -121,223.31 | 22 (6/16/0, 72.7%) | 1 | 17/5 | 2026-12-23 (+0.00) / 2026-12-22 (-78,897.98) |
| Strict whole | 32 | +199,768.00 | +261,914.25 | +62,146.25 | +6,242.75 | +715.70 | 16/14/2 | -144,053.39 | -116,166.63 | 211 (112/99/0, 46.9%) | 17 | 108/123 | 2026-11-17 (+273,094.56) / 2026-11-23 (-82,680.81) |
- Defective 19 Oct (excluded above): `+94,490.04`, closes `15`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'touch/sweep': 44, 'touch/touch': 30, 'sweep/touch': 79, 'sweep/sweep': 140}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+447,694.00` → after-fee `+359,057.10` (fees `+88,636.90`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+7,979.05` vs `conductor` `+3,110.69`, vs `futures_only` `+4,887.87`, vs `random_entry` `+11,846.12`
- Daily Pearson corr: vs `conductor` `-0.015`, vs `futures_only` `-0.012`, vs `random_entry` `-0.174`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `c20_9v` (93.3%, 277/293 vs 281), `c20_9x` (92.6%, 275/293 vs 279), `RAW` (92.6%, 275/293 vs 279), `c20_9h` (88.9%, 273/293 vs 287), `c20_9s` (84.9%, 254/293 vs 260), `pgb_c20_9y` (84.9%, 253/293 vs 258)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 81 | 21.0% | -169,729.01 | -2,095.42 | +21,171.51 |
| `COUNCIL SL` | 63 | 0.0% | -1,079,388.22 | -17,133.15 | +17,531.97 |
| `COUNCIL BE_LOCK` | 62 | 96.8% | +214,583.86 | +3,461.03 | +21,405.14 |
| `COUNCIL STALL_LOCK` | 51 | 100.0% | +310,613.63 | +6,090.46 | +14,968.12 |
| `COUNCIL TIME` | 14 | 92.9% | +383,001.34 | +27,357.24 | +5,935.91 |
| `COUNCIL RENT_TRAIL` | 6 | 100.0% | +32,253.29 | +5,375.55 | +1,572.71 |
| `COUNCIL PREM_TRAIL` | 6 | 100.0% | +396,768.08 | +66,128.01 | +2,507.42 |
| `COUNCIL GIVEBACK` | 5 | 100.0% | +221,627.95 | +44,325.59 | +1,897.30 |
| `TIME (council forced flat)` | 2 | 50.0% | -822.90 | -411.45 | +543.40 |
| `COUNCIL RAMP_LOCK` | 2 | 100.0% | +42,863.44 | +21,431.72 | +784.06 |
| `COUNCIL LVL_BOOK` | 1 | 100.0% | +7,285.64 | +7,285.64 | +319.36 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 32 | 89 | 52/37 | +328,393.88 | +97,097.78 | 9 | +283,396.41 |
| `UNCERTAIN` | 27 | 67 | 33/34 | -105,617.03 | -128,859.48 | 3 | -30,295.88 |
| `COMPRESSION` | 24 | 53 | 26/27 | -49,216.07 | -124,484.84 | 3 | -140,912.77 |
| `RANGE` | 27 | 48 | 28/20 | -44,934.55 | -90,198.86 | 5 | -3,533.44 |
| `WARMING` | 16 | 23 | 17/6 | +243,017.44 | +128,399.86 | 4 | +103,909.95 |
| `BREAKOUT` | 5 | 7 | 3/4 | +1,312.25 | -42,068.78 | 1 | -20,726.83 |
| `EXHAUSTION` | 5 | 6 | 3/3 | -13,898.82 | -20,331.10 | 0 | +7,930.56 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 140t, 57%W, +241,841.01, `PE`: 153t, 54%W, +117,216.09
- **Month**: `2026-10`: 52t, 73%W, +207,229.13 (fees +17,144.37), `2026-11`: 131t, 53%W, +196,262.41 (fees +37,409.34), `2026-12`: 110t, 50%W, -44,434.44 (fees +34,083.19)
- **Entry IST**: `09:15-09:44`: 24t, 75%W, +174,778.26, `09:45-10:29`: 49t, 39%W, -79,058.69, `10:30-11:59`: 74t, 61%W, +140,648.26, `12:00-13:59`: 100t, 59%W, +404,208.67, `14:00-14:59`: 46t, 46%W, -281,519.40
- **Hold sec**: `<30s`: 4t, 75%W, +15,999.79, `30-119s`: 39t, 21%W, -414,105.24, `120-599s`: 142t, 51%W, -266,414.75, `600-1799s`: 85t, 74%W, +850,575.32, `>=1800s`: 23t, 70%W, +173,001.98

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25450PE` 308.0s `COUNCIL PREM_TRAIL` `+106,182.22`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+98,609.74`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+90,225.60`; 2026-10-26 `22450CE` 705.0s `COUNCIL FWD_TRAIL` `+82,349.56`; 2026-12-08 `26150PE` 754.0s `COUNCIL PREM_TRAIL` `+82,124.95`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-82,073.19`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-45,878.26`; 2026-12-08 `26050PE` 42.0s `COUNCIL SL` `-37,330.12`; 2026-11-09 `24900CE` 194.0s `COUNCIL SL` `-33,259.45`; 2026-12-01 `25950PE` 174.0s `COUNCIL SL` `-32,549.54`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +359,057.10 | +225,460.03 | -133,597.07 | 13 | 2 | 1/0 | -131,399.78 | -51,627.68 | -81,969.39 | 0/0 | -158,389.73 |
| `failed_followthrough` | early | 22 | +456,022.52 | +261,553.60 | -194,468.92 | 11 | 2 | 1/0 | -190,327.69 | -98,081.54 | -96,387.38 | 0/0 | -204,071.17 |
| `failed_followthrough` | later | 23 | -96,965.42 | -36,093.57 | +60,871.85 | 2 | 0 | 0/0 | +58,927.91 | +46,453.86 | +14,417.99 | 0/0 | +36,079.19 |
| `failed_followthrough` | strict | 32 | +199,768.00 | +108,215.77 | -91,552.23 | 9 | 1 | 0/0 | -90,913.39 | -9,380.96 | -82,171.27 | 0/0 | -116,344.89 |
| `failed_thrust` | all | 45 | +359,057.10 | +352,010.50 | -7,046.60 | -2 | 0 | 0/0 | -2,735.68 | -8,355.63 | +1,309.03 | 2/7 | -21,636.84 |
| `failed_thrust` | early | 22 | +456,022.52 | +457,613.25 | +1,590.73 | -1 | 0 | 0/0 | +3,533.66 | +1,590.73 | +0.00 | 1/3 | -9,324.68 |
| `failed_thrust` | later | 23 | -96,965.42 | -105,602.75 | -8,637.33 | -1 | 0 | 0/0 | -6,269.34 | -9,946.36 | +1,309.03 | 1/4 | -23,227.57 |
| `failed_thrust` | strict | 32 | +199,768.00 | +186,062.33 | -13,705.67 | -1 | 1 | 0/0 | -10,900.49 | -15,014.70 | +1,309.03 | 1/5 | -24,621.08 |
| `premium_refusal` | all | 45 | +359,057.10 | +359,057.10 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | +456,022.52 | +456,022.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | -96,965.42 | -96,965.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +199,768.00 | +199,768.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +359,057.10 | +359,057.10 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +456,022.52 | +456,022.52 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -96,965.42 | -96,965.42 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +199,768.00 | +199,768.00 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +359,057.10 | +333,542.43 | -25,514.67 | -15 | -1 | 1/0 | -7,174.38 | -38,207.24 | +12,692.57 | 15/22 | -48,147.50 |
| `trend_conflict` | early | 22 | +456,022.52 | +519,771.27 | +63,748.75 | -10 | -2 | 0/0 | +72,887.22 | +49,823.02 | +13,925.73 | 10/9 | +41,115.92 |
| `trend_conflict` | later | 23 | -96,965.42 | -186,228.84 | -89,263.42 | -5 | 1 | 1/0 | -80,061.60 | -88,030.26 | -1,233.16 | 5/13 | -101,934.12 |
| `trend_conflict` | strict | 32 | +199,768.00 | +175,387.75 | -24,380.25 | -12 | -1 | 1/0 | -10,960.39 | -37,072.82 | +12,692.57 | 12/17 | -47,013.08 |
| `unconfirmed_recovery` | all | 45 | +359,057.10 | +230,982.72 | -128,074.38 | -13 | 1 | 1/0 | -105,318.07 | -121,004.35 | -7,070.03 | 13/30 | -145,592.54 |
| `unconfirmed_recovery` | early | 22 | +456,022.52 | +398,177.34 | -57,845.18 | -6 | -1 | 0/0 | -45,201.15 | -55,549.33 | -2,295.85 | 6/17 | -75,363.34 |
| `unconfirmed_recovery` | later | 23 | -96,965.42 | -167,194.62 | -70,229.20 | -7 | 2 | 1/0 | -60,116.92 | -65,455.02 | -4,774.18 | 7/13 | -83,335.07 |
| `unconfirmed_recovery` | strict | 32 | +199,768.00 | +124,717.09 | -75,050.91 | -9 | 1 | 1/0 | -61,109.82 | -71,341.99 | -3,708.92 | 9/19 | -92,569.07 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `110` across `17` active days
- Trades with positive `peak_pts > 0` that ended negative: **`52`** (of which `≥+5%`: **`21`**, `≥+10%`: **`3`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`2`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | +12,922.00 | +20,702.50 | pnl_rs(gross) |
| 2026-12-17 | 3 | +2,359.50 | +8,502.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | +4,868.50 | +4,868.50 | pnl_rs(gross) |
| 2026-12-21 | 2 | -27,924.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 18 | -76,618.75 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 1 | -14,590.24 | +0.00 | net_rs |
| 2026-12-28 | 0 | +0.00 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (0 closes, day close `+0.00`, closed peak `+0.00`, metric `pnl_rs(gross)`)
