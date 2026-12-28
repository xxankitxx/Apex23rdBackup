# Agent 110 Evidence Dossier — `orbfade`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Opening range fade
- **Code pointer**: `apex/engine/council/orbfade.py _OrbFadeMixin.on_second`
- **Exact mechanic (Doc 209/choices)**: The non-expiry book fades the first eligible excursion outside its initial range.
- **Prior candidate hypothesis (treat as unverified)**: Test entry only on the first re-entry into the range by a fresh forward quote after that excursion. | Risk: A continuation can postpone the fade indefinitely. | Check: Reject if avoided continuation losses fail to cover missed snapbacks.
- **Doc 207/210 selected rule**: `unconfirmed_recovery` — verdict: `failed later checks`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `10 of 22`, losing days `10 of 22`, avg `+2.34`, ex-best2 `-1.12`, cause: too few trades; most losers are quick trailing stops, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -52,370.89 | -43,059.25 | +9,311.64 | -1,163.80 | +0.00 | 17/18/10 | -93,268.91 | -82,456.31 | 35 (17/18/0, 51.4%) | 0 | 0/0 | 2026-12-10 (+27,028.68) / 2026-10-26 (-15,691.38) |
| Early 22d (≤20 Nov) | 22 | -75,406.10 | -70,710.25 | +4,695.85 | -3,427.55 | -3,565.51 | 7/11/4 | -94,755.27 | -76,756.02 | 18 (7/11/0, 61.1%) | 0 | 0/0 | 2026-10-28 (+11,491.07) / 2026-10-26 (-15,691.38) |
| Later 23d (≥23 Nov) | 23 | +23,035.21 | +27,651.00 | +4,615.79 | +1,001.53 | +0.00 | 10/7/6 | -17,862.81 | -27,825.44 | 17 (10/7/0, 41.2%) | 0 | 0/0 | 2026-12-10 (+27,028.68) / 2026-12-24 (-13,759.06) |
| 21–24 Dec | 4 | -1,679.76 | -858.00 | +821.76 | -419.94 | +1,448.31 | 2/1/1 | -13,759.06 | -13,759.06 | 3 (2/1/0, 33.3%) | 0 | 0/0 | 2026-12-23 (+9,182.68) / 2026-12-24 (-13,759.06) |
| Strict whole | 32 | +13,595.35 | +20,075.25 | +6,479.90 | +424.85 | +0.00 | 14/10/8 | -27,302.67 | -36,231.83 | 24 (14/10/0, 41.7%) | 0 | 0/0 | 2026-12-10 (+27,028.68) / 2026-12-04 (-10,392.82) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'source/source': 35}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-43,059.25` → after-fee `-52,370.89` (fees `+9,311.64`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-1,163.80` vs `conductor` `-6,032.16`, vs `futures_only` `-4,254.98`, vs `random_entry` `+2,703.27`
- Daily Pearson corr: vs `conductor` `-0.151`, vs `futures_only` `0.082`, vs `random_entry` `0.044`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 18 | 5.6% | -128,084.80 | -7,115.82 | +4,607.55 |
| `COUNCIL STALL_LOCK` | 11 | 100.0% | +82,646.78 | +7,513.34 | +3,075.22 |
| `COUNCIL BE_LOCK` | 5 | 100.0% | +7,786.29 | +1,557.26 | +1,378.71 |
| `COUNCIL SL` | 1 | 0.0% | -14,719.16 | -14,719.16 | +250.16 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 16 | 16 | 8/8 | -29,648.75 | -57,064.42 | 1 | +14,158.91 |
| `COMPRESSION` | 8 | 8 | 4/4 | +5,602.19 | -7,402.22 | 0 | +6,009.62 |
| `UNCERTAIN` | 6 | 6 | 3/3 | -11,835.17 | -21,066.72 | 0 | -3,727.20 |
| `EXHAUSTION` | 3 | 3 | 1/2 | -14,211.23 | -16,545.35 | 0 | -14,211.23 |
| `RANGE` | 1 | 1 | 0/1 | -15,264.43 | +0.00 | 0 | +0.00 |
| `WARMING` | 1 | 1 | 1/0 | +7,828.70 | +0.00 | 0 | +7,828.70 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 14t, 50%W, -13,230.90, `PE`: 21t, 48%W, -39,139.99
- **Month**: `2026-10`: 7t, 43%W, -28,078.85 (fees +1,861.10), `2026-11`: 14t, 50%W, -26,552.02 (fees +3,646.02), `2026-12`: 14t, 50%W, +2,259.98 (fees +3,804.52)
- **Entry IST**: `09:15-09:44`: 24t, 46%W, -25,125.93, `09:45-10:29`: 11t, 55%W, -27,244.96
- **Hold sec**: `30-119s`: 2t, 0%W, -26,084.20, `120-599s`: 18t, 39%W, -73,123.76, `600-1799s`: 13t, 62%W, +5,939.05, `>=1800s`: 2t, 100%W, +40,898.02

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-10 `26100PE` 2035.0s `COUNCIL FWD_TRAIL` `+27,028.68`; 2026-11-26 `25700CE` 1947.0s `COUNCIL STALL_LOCK` `+13,869.34`; 2026-12-18 `25550CE` 1445.0s `COUNCIL STALL_LOCK` `+13,254.15`; 2026-10-28 `22500CE` 1567.0s `COUNCIL STALL_LOCK` `+11,491.07`; 2026-12-23 `25550PE` 430.0s `COUNCIL STALL_LOCK` `+9,182.68`
**Losers**: 2026-10-26 `22650PE` 95.0s `COUNCIL FWD_TRAIL` `-15,691.38`; 2026-11-02 `23300PE` 475.0s `COUNCIL SL` `-14,719.16`; 2026-12-24 `25400CE` 926.0s `COUNCIL FWD_TRAIL` `-13,759.06`; 2026-10-23 `22700CE` 331.0s `COUNCIL FWD_TRAIL` `-10,532.15`; 2026-12-04 `25500CE` 77.0s `COUNCIL FWD_TRAIL` `-10,392.82`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -57,528.69 | -41,429.92 | +16,098.77 | 1 | 1 | 0/0 | +16,058.44 | +16,098.77 | +0.00 | 0/0 | +2,520.40 |
| `failed_followthrough` | early | 22 | -77,610.80 | -64,032.43 | +13,578.37 | 0 | 0 | 0/0 | +13,544.36 | +13,578.37 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | later | 23 | +20,082.11 | +22,602.51 | +2,520.40 | 1 | 1 | 0/0 | +2,514.08 | +2,520.40 | +0.00 | 0/0 | -5,313.28 |
| `failed_followthrough` | strict | 32 | +10,058.80 | +4,745.52 | -5,313.28 | 1 | 1 | 0/0 | -5,299.97 | -5,313.28 | +0.00 | 0/0 | -5,313.28 |
| `failed_thrust` | all | 45 | -57,528.69 | -46,886.37 | +10,642.32 | -1 | -1 | 0/0 | +12,028.32 | +10,642.32 | +0.00 | 1/2 | -3,360.22 |
| `failed_thrust` | early | 22 | -77,610.80 | -78,633.08 | -1,022.28 | 0 | 0 | 0/0 | -565.54 | -1,022.28 | +0.00 | 0/1 | -1,022.28 |
| `failed_thrust` | later | 23 | +20,082.11 | +31,746.71 | +11,664.60 | -1 | -1 | 0/0 | +12,593.86 | +11,664.60 | +0.00 | 1/1 | -2,337.94 |
| `failed_thrust` | strict | 32 | +10,058.80 | +6,698.58 | -3,360.22 | 0 | 0 | 0/0 | -2,399.60 | -3,360.22 | +0.00 | 0/2 | -3,360.22 |
| `premium_refusal` | all | 45 | -57,528.69 | -57,528.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | -77,610.80 | -77,610.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | +20,082.11 | +20,082.11 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +10,058.80 | +10,058.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -57,528.69 | -57,528.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -77,610.80 | -77,610.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +20,082.11 | +20,082.11 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +10,058.80 | +10,058.80 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -57,528.69 | -27,879.94 | +29,648.75 | -8 | -8 | 1/0 | +37,072.16 | +29,648.75 | +0.00 | 8/8 | +14,401.44 |
| `trend_conflict` | early | 22 | -77,610.80 | -39,876.53 | +37,734.27 | -4 | -4 | 0/0 | +40,921.45 | +37,734.27 | +0.00 | 4/3 | +22,486.96 |
| `trend_conflict` | later | 23 | +20,082.11 | +11,996.59 | -8,085.52 | -4 | -4 | 1/0 | -3,849.29 | -8,085.52 | +0.00 | 4/5 | -22,088.06 |
| `trend_conflict` | strict | 32 | +10,058.80 | -4,100.11 | -14,158.91 | -4 | -4 | 1/0 | -9,019.83 | -14,158.91 | +0.00 | 4/7 | -24,938.17 |
| `unconfirmed_recovery` | all | 45 | -57,528.69 | -36,932.05 | +20,596.64 | -12 | -12 | 1/0 | +31,252.45 | +20,596.64 | +0.00 | 12/11 | +5,332.21 |
| `unconfirmed_recovery` | early | 22 | -77,610.80 | -7,075.32 | +70,535.48 | -9 | -9 | 0/0 | +76,427.33 | +70,535.48 | +0.00 | 9/4 | +55,271.05 |
| `unconfirmed_recovery` | later | 23 | +20,082.11 | -29,856.73 | -49,938.84 | -3 | -3 | 1/0 | -45,174.88 | -49,938.84 | +0.00 | 3/7 | -60,718.10 |
| `unconfirmed_recovery` | strict | 32 | +10,058.80 | -15,981.96 | -26,040.76 | -7 | -7 | 1/0 | -18,030.86 | -26,040.76 | +0.00 | 7/10 | -36,820.02 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `15` across `15` active days
- Trades with positive `peak_pts > 0` that ended negative: **`6`** (of which `≥+5%`: **`2`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 1 | -8,599.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 1 | +5,460.00 | +5,460.00 | pnl_rs(gross) |
| 2026-12-18 | 1 | +13,542.75 | +13,542.75 | pnl_rs(gross) |
| 2026-12-21 | 1 | +3,185.00 | +3,185.00 | pnl_rs(gross) |
| 2026-12-22 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 1 | +9,477.00 | +9,477.00 | pnl_rs(gross) |
| 2026-12-24 | 1 | -13,520.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 1 | +14,651.00 | +14,651.00 | pnl_rs(gross) |

### 2026-12-28 Trades (1 closes, day close `+14,651.00`, closed peak `+14,651.00`, metric `pnl_rs(gross)`)
- 09:40:00→09:47:31 `NIFTY|OPT|2026-12-29|25200|CE` 103.60→119.70 | peak `+34.45 pts (+33.3%)` worst `-5.049999999999997` | `COUNCIL RAMP_LOCK` | **+14,651.00**
