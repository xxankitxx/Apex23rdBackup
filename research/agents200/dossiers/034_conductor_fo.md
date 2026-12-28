# Agent 034 Evidence Dossier — `conductor_fo`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Fade-only account
- **Code pointer**: `apex/engine/conductor.py ONLY_POOL and shadow_members`
- **Exact mechanic (Doc 209/choices)**: The restricted pool consists of fade20 and fade60. It does not contain orbfade. Policy tag fadeonly.
- **Prior candidate hypothesis (treat as unverified)**: Prefer the shorter fade on a local spike and the hour fade on deceleration of the full hour. Define a local spike as the last 20 minutes accounting for over half the signed hour move. | Risk: The two horizons often share the same underlying shock. | Check: Reject if no divergent horizon decisions exist or matched net falls on conflicts.
- **Doc 207/210 selected rule**: `unconfirmed_recovery` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `8 of 9`, losing days `6 of 6`, avg `-8.39`, ex-best2 `-9.97`, cause: Two fade books that already keep their own records, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 43 | -137,431.60 | -123,600.75 | +13,830.85 | -3,196.08 | +0.00 | 5/20/18 | -203,453.96 | -165,819.24 | 53 (19/34/0, 64.2%) | 2 | 25/38 | 2026-12-04 (+55,807.75) / 2026-10-23 (-30,208.71) |
| Early 22d (≤20 Nov) | 22 | -137,777.69 | -129,876.50 | +7,901.19 | -6,262.62 | -4,792.89 | 2/12/8 | -156,030.47 | -137,777.69 | 31 (9/22/0, 71.0%) | 0 | 16/18 | 2026-11-05 (+10,214.61) / 2026-10-23 (-30,208.71) |
| Later 23d (≥23 Nov) | 21 | +346.09 | +6,275.75 | +5,929.66 | +16.48 | +0.00 | 3/8/10 | -62,352.87 | -28,041.55 | 22 (10/12/0, 54.5%) | 2 | 9/20 | 2026-12-04 (+55,807.75) / 2026-12-18 (-13,446.48) |
| 21–24 Dec | 3 | -12,435.30 | -11,501.75 | +933.55 | -4,145.10 | +0.00 | 0/1/2 | -12,435.30 | -12,435.30 | 4 (1/3/0, 75.0%) | 1 | 4/0 | 2026-12-21 (+0.00) / 2026-12-23 (-12,435.30) |
| Strict whole | 32 | -35,903.85 | -26,208.00 | +9,695.85 | -1,122.00 | +0.00 | 5/13/14 | -101,926.21 | -64,291.49 | 36 (14/22/0, 61.1%) | 2 | 17/26 | 2026-12-04 (+55,807.75) / 2026-10-22 (-13,682.59) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'sweep/sweep': 25, 'sweep/touch': 8, 'touch/touch': 10, 'touch/sweep': 10}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-123,600.75` → after-fee `-137,431.60` (fees `+13,830.85`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-3,196.08` vs `conductor` `-8,064.44`, vs `futures_only` `-6,287.26`, vs `random_entry` `+670.98`
- Daily Pearson corr: vs `conductor` `-0.407`, vs `futures_only` `0.149`, vs `random_entry` `-0.133`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `fade60` (55.0%, 33/53 vs 40), `fade20` (40.7%, 24/53 vs 30)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 36 | 8.3% | -235,924.07 | -6,553.45 | +9,145.57 |
| `COUNCIL STALL_LOCK` | 12 | 100.0% | +75,222.26 | +6,268.52 | +3,375.74 |
| `COUNCIL BE_LOCK` | 3 | 100.0% | +5,751.69 | +1,917.23 | +790.56 |
| `COUNCIL TIME` | 1 | 0.0% | -1,788.60 | -1,788.60 | +277.35 |
| `TIME (council forced flat)` | 1 | 100.0% | +19,307.12 | +19,307.12 | +241.63 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 14 | 17 | 8/9 | -11,780.14 | -26,977.10 | 1 | +15,901.92 |
| `BREAKOUT` | 8 | 12 | 5/7 | +22.80 | -48,964.95 | 1 | +16,449.91 |
| `UNCERTAIN` | 8 | 8 | 1/7 | -44,050.49 | -56,316.43 | 0 | -29,633.92 |
| `COMPRESSION` | 4 | 6 | 1/5 | -50,439.53 | -47,923.23 | 0 | -32,227.40 |
| `EXHAUSTION` | 4 | 4 | 2/2 | -2,635.32 | -14,257.45 | 0 | +4,999.05 |
| `RANGE` | 3 | 3 | 1/2 | -16,426.55 | -19,836.74 | 0 | -8,171.23 |
| `WARMING` | 3 | 3 | 1/2 | -12,122.37 | -19,013.58 | 0 | -3,222.18 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 18t, 39%W, -11,599.09, `PE`: 35t, 34%W, -125,832.51
- **Month**: `2026-10`: 16t, 25%W, -96,719.83 (fees +3,896.58), `2026-11`: 20t, 30%W, -63,674.24 (fees +5,252.24), `2026-12`: 17t, 53%W, +22,962.47 (fees +4,682.03)
- **Entry IST**: `09:15-09:44`: 3t, 33%W, -11,621.92, `09:45-10:29`: 21t, 38%W, -26,612.75, `10:30-11:59`: 10t, 30%W, -39,717.99, `12:00-13:59`: 15t, 27%W, -80,863.12, `14:00-14:59`: 4t, 75%W, +21,384.18
- **Hold sec**: `30-119s`: 3t, 0%W, -35,589.83, `120-599s`: 22t, 32%W, -53,087.78, `600-1799s`: 24t, 42%W, -68,300.47, `>=1800s`: 4t, 50%W, +19,546.48

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-12-04 `25450CE` 164.0s `COUNCIL FWD_TRAIL` `+36,040.88`; 2026-12-23 `25600PE` 3119.0s `TIME (council forced flat)` `+19,307.12`; 2026-11-04 `23950PE` 1041.0s `COUNCIL FWD_TRAIL` `+15,196.96`; 2026-12-04 `25800PE` 327.0s `COUNCIL FWD_TRAIL` `+12,946.87`; 2026-11-05 `24450PE` 1357.0s `COUNCIL STALL_LOCK` `+12,265.94`
**Losers**: 2026-11-06 `24650PE` 766.0s `COUNCIL FWD_TRAIL` `-15,695.83`; 2026-12-18 `25750PE` 537.0s `COUNCIL FWD_TRAIL` `-13,446.48`; 2026-10-23 `22650PE` 95.0s `COUNCIL FWD_TRAIL` `-13,341.83`; 2026-10-26 `22700PE` 54.0s `COUNCIL FWD_TRAIL` `-13,171.40`; 2026-11-04 `23900PE` 1046.0s `COUNCIL FWD_TRAIL` `-12,891.45`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 43 | -137,431.60 | -141,196.98 | -3,765.38 | 2 | 1 | 0/0 | -3,809.38 | -2,475.00 | -1,290.38 | 0/0 | -10,402.75 |
| `failed_followthrough` | early | 22 | -137,777.69 | -131,140.32 | +6,637.37 | 0 | 0 | 0/0 | +6,567.30 | +7,927.75 | -1,290.38 | 0/0 | +0.00 |
| `failed_followthrough` | later | 21 | +346.09 | -10,056.66 | -10,402.75 | 2 | 1 | 0/0 | -10,376.68 | -10,402.75 | +0.00 | 0/0 | -16,179.88 |
| `failed_followthrough` | strict | 32 | -35,903.85 | -41,573.95 | -5,670.10 | 1 | 1 | 0/0 | -5,655.89 | -5,670.10 | +0.00 | 0/0 | -11,447.23 |
| `failed_thrust` | all | 43 | -137,431.60 | -123,739.71 | +13,691.89 | -6 | -2 | 1/0 | +18,045.51 | +16,430.27 | -2,738.38 | 6/4 | +800.44 |
| `failed_thrust` | early | 22 | -137,777.69 | -106,496.66 | +31,281.03 | -4 | -1 | 0/0 | +33,523.04 | +31,281.03 | +0.00 | 4/1 | +18,389.58 |
| `failed_thrust` | later | 21 | +346.09 | -17,243.05 | -17,589.14 | -2 | -1 | 1/0 | -15,477.53 | -14,850.76 | -2,738.38 | 2/3 | -25,443.01 |
| `failed_thrust` | strict | 32 | -35,903.85 | -29,923.86 | +5,979.99 | -5 | -2 | 1/0 | +9,949.35 | +8,718.37 | -2,738.38 | 5/4 | -6,911.46 |
| `premium_refusal` | all | 43 | -137,431.60 | -137,431.60 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | -137,777.69 | -137,777.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 21 | +346.09 | +346.09 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -35,903.85 | -35,903.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 43 | -137,431.60 | -137,431.60 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -137,777.69 | -137,777.69 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 21 | +346.09 | +346.09 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -35,903.85 | -35,903.85 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 43 | -137,431.60 | -121,770.49 | +15,661.11 | -15 | -6 | 2/0 | +27,803.88 | +17,966.08 | -2,304.97 | 15/12 | -14,547.60 |
| `trend_conflict` | early | 22 | -137,777.69 | -80,064.01 | +57,713.68 | -9 | -3 | 0/0 | +63,683.53 | +58,739.69 | -1,026.01 | 9/5 | +27,504.97 |
| `trend_conflict` | later | 21 | +346.09 | -41,706.48 | -42,052.57 | -6 | -3 | 2/0 | -35,879.65 | -40,773.61 | -1,278.96 | 6/7 | -53,603.37 |
| `trend_conflict` | strict | 32 | -35,903.85 | -63,325.90 | -27,422.05 | -10 | -4 | 2/0 | -19,000.33 | -26,143.09 | -1,278.96 | 10/8 | -38,972.85 |
| `unconfirmed_recovery` | all | 43 | -137,431.60 | -22,623.49 | +114,808.11 | -19 | -11 | 0/0 | +127,359.62 | +111,296.41 | +3,511.70 | 19/9 | +87,507.90 |
| `unconfirmed_recovery` | early | 22 | -137,777.69 | -79,496.63 | +58,281.06 | -11 | -6 | 0/0 | +65,792.65 | +61,206.77 | -2,925.71 | 11/6 | +44,598.47 |
| `unconfirmed_recovery` | later | 21 | +346.09 | +56,873.14 | +56,527.05 | -8 | -5 | 0/0 | +61,566.97 | +50,089.64 | +6,437.41 | 8/3 | +29,226.84 |
| `unconfirmed_recovery` | strict | 32 | -35,903.85 | +28,063.19 | +63,967.04 | -12 | -7 | 0/0 | +72,350.43 | +58,439.09 | +5,527.95 | 12/6 | +36,666.83 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `5` across `3` active days
- Trades with positive `peak_pts > 0` that ended negative: **`3`** (of which `≥+5%`: **`1`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`1`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 2 | +2,643.06 | +2,643.06 | net_rs |

### 2026-12-28 Trades (2 closes, day close `+2,643.06`, closed peak `+2,643.06`, metric `net_rs`)
- 10:21:00→10:23:00 `NIFTY|OPT|2026-12-29|25400|PE` 110.85→110.50 | peak `+10.05 pts (+9.1%)` worst `-5.449999999999989` | `COUNCIL BE_LOCK` | **-564.46**
- 10:52:00→10:58:58 `NIFTY|OPT|2026-12-29|25450|PE` 103.17→107.00 | peak `+9.65 pts (+9.4%)` worst `-0.7000000000000028` | `COUNCIL STALL_LOCK` | **+3,207.52**
