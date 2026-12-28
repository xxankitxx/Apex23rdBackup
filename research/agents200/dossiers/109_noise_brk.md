# Agent 109 Evidence Dossier — `noise_brk`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Noise breakout
- **Code pointer**: `apex/engine/council/noise_brk.py _NoiseMixin.on_second`
- **Exact mechanic (Doc 209/choices)**: A non-expiry forward crossing of the prior-session minute profile can fire on a change of side.
- **Prior candidate hypothesis (treat as unverified)**: Compare the average absolute move profile with a median profile from the same earlier dates. Keep the original decision when evidence is sparse. | Risk: A robust center can ignore a persistent new volatility state. | Check: Reject if incremental breakouts lose money or disappear when the largest historical day is omitted.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `11 of 26`, losing days `4 of 11`, avg `-0.89`, ex-best2 `-2.85`, cause: Buys after the move and is turned out by the index trail; opening price wrong on many days (docs/191), prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -84,259.32 | -62,084.75 | +22,174.57 | -1,872.43 | +0.00 | 11/17/17 | -153,693.54 | -105,106.82 | 83 (46/37/0, 44.6%) | 0 | 0/0 | 2026-11-05 (+47,551.88) / 2026-10-26 (-29,440.51) |
| Early 22d (≤20 Nov) | 22 | -20,202.90 | -7,692.75 | +12,510.15 | -918.31 | +0.00 | 6/10/6 | -89,637.12 | -61,747.88 | 46 (25/21/0, 45.7%) | 0 | 0/0 | 2026-11-05 (+47,551.88) / 2026-10-26 (-29,440.51) |
| Later 23d (≥23 Nov) | 23 | -64,056.42 | -54,392.00 | +9,664.42 | -2,785.06 | +0.00 | 5/7/11 | -89,823.14 | -89,073.86 | 37 (21/16/0, 43.2%) | 0 | 0/0 | 2026-12-24 (+14,372.05) / 2026-11-27 (-23,217.27) |
| 21–24 Dec | 4 | +10,472.53 | +12,522.25 | +2,049.72 | +2,618.13 | +5,697.34 | 2/1/1 | -15,294.19 | -15,294.19 | 7 (5/2/0, 28.6%) | 0 | 0/0 | 2026-12-24 (+14,372.05) / 2026-12-23 (-15,294.19) |
| Strict whole | 32 | -23,950.32 | -10,705.50 | +13,244.82 | -748.45 | +0.00 | 8/11/13 | -92,583.95 | -89,073.86 | 50 (29/21/0, 42.0%) | 0 | 0/0 | 2026-11-05 (+47,551.88) / 2026-11-27 (-23,217.27) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'source/source': 83}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-62,084.75` → after-fee `-84,259.32` (fees `+22,174.57`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-1,872.43` vs `conductor` `-6,740.79`, vs `futures_only` `-4,963.61`, vs `random_entry` `+1,994.64`
- Daily Pearson corr: vs `conductor` `0.297`, vs `futures_only` `0.132`, vs `random_entry` `-0.121`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `ec_noise_brk` (93.3%, 83/83 vs 89), `conductor_av` (31.6%, 73/83 vs 221)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 33 | 3.0% | -272,181.17 | -8,247.91 | +8,238.92 |
| `COUNCIL STALL_LOCK` | 31 | 100.0% | +205,120.41 | +6,616.79 | +8,823.84 |
| `COUNCIL BE_LOCK` | 11 | 100.0% | +12,407.34 | +1,127.94 | +2,844.91 |
| `COUNCIL SL` | 5 | 0.0% | -83,614.87 | -16,722.97 | +1,331.37 |
| `COUNCIL GIVEBACK` | 1 | 100.0% | +40,805.96 | +40,805.96 | +371.54 |
| `TIME (council forced flat)` | 1 | 100.0% | +1,808.34 | +1,808.34 | +258.66 |
| `COUNCIL RAMP_LOCK` | 1 | 100.0% | +11,394.67 | +11,394.67 | +305.33 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `WARMING` | 19 | 23 | 13/10 | +42,666.78 | -4,946.69 | 1 | +39,382.90 |
| `DIRECTIONAL` | 17 | 22 | 16/6 | +29,744.79 | +7,249.01 | 1 | -1,722.84 |
| `RANGE` | 9 | 13 | 6/7 | -47,890.76 | -63,160.81 | 0 | -18,875.52 |
| `COMPRESSION` | 7 | 9 | 2/7 | -64,392.23 | -64,998.76 | 0 | -29,242.73 |
| `UNCERTAIN` | 4 | 5 | 3/2 | -10,702.78 | -19,973.99 | 0 | +4,880.76 |
| `BREAKOUT` | 4 | 4 | 2/2 | -17,479.64 | -23,008.38 | 0 | -11,619.73 |
| `EXHAUSTION` | 3 | 4 | 1/3 | -21,276.87 | -22,078.29 | 0 | -13,948.82 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 39t, 62%W, +12,520.49, `PE`: 44t, 50%W, -96,779.81
- **Month**: `2026-10`: 21t, 48%W, -43,858.24 (fees +5,573.24), `2026-11`: 34t, 59%W, +11,083.46 (fees +9,222.54), `2026-12`: 28t, 57%W, -51,484.54 (fees +7,378.79)
- **Entry IST**: `09:15-09:44`: 19t, 53%W, -7,351.49, `09:45-10:29`: 18t, 61%W, +5,252.84, `10:30-11:59`: 9t, 44%W, -43,201.28, `12:00-13:59`: 29t, 52%W, -39,959.75, `14:00-14:59`: 8t, 75%W, +1,000.36
- **Hold sec**: `30-119s`: 3t, 67%W, -10,407.57, `120-599s`: 36t, 56%W, -62,833.10, `600-1799s`: 33t, 48%W, -73,761.84, `>=1800s`: 11t, 73%W, +62,743.19

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-05 `24450CE` 1979.0s `COUNCIL GIVEBACK` `+40,805.96`; 2026-10-23 `22700PE` 1039.0s `COUNCIL FWD_TRAIL` `+21,882.34`; 2026-11-02 `23200CE` 2341.0s `COUNCIL STALL_LOCK` `+16,063.21`; 2026-12-24 `25400PE` 505.0s `COUNCIL STALL_LOCK` `+13,707.14`; 2026-12-21 `25650PE` 499.0s `COUNCIL RAMP_LOCK` `+11,394.67`
**Losers**: 2026-11-02 `23300CE` 1123.0s `COUNCIL SL` `-19,383.23`; 2026-11-02 `23300CE` 389.0s `COUNCIL SL` `-18,531.18`; 2026-12-24 `25400PE` 1200.0s `COUNCIL SL` `-17,995.02`; 2026-12-14 `25850PE` 953.0s `COUNCIL SL` `-15,536.44`; 2026-12-23 `25550CE` 678.0s `COUNCIL FWD_TRAIL` `-15,294.19`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -89,330.71 | -53,212.09 | +36,118.62 | 3 | -2 | 0/0 | +36,204.85 | +43,083.61 | -6,964.99 | 0/0 | +20,175.55 |
| `failed_followthrough` | early | 22 | -20,548.57 | -3,104.03 | +17,444.54 | 2 | -2 | 0/0 | +17,406.88 | +26,426.90 | -8,982.36 | 0/0 | +1,501.47 |
| `failed_followthrough` | later | 22 | -68,782.14 | -50,108.06 | +18,674.08 | 1 | 0 | 0/0 | +18,797.97 | +16,656.71 | +2,017.37 | 0/0 | +6,260.21 |
| `failed_followthrough` | strict | 31 | -31,145.98 | -18,350.20 | +12,795.78 | 3 | -1 | 0/0 | +13,015.31 | +18,255.89 | -5,460.11 | 0/0 | +381.91 |
| `failed_thrust` | all | 44 | -89,330.71 | -103,773.14 | -14,442.43 | -1 | 0 | 0/0 | -12,451.02 | -15,640.11 | +1,197.68 | 1/3 | -23,101.60 |
| `failed_thrust` | early | 22 | -20,548.57 | -11,889.40 | +8,659.17 | -1 | 0 | 0/0 | +9,061.75 | +8,183.64 | +475.53 | 1/0 | +0.00 |
| `failed_thrust` | later | 22 | -68,782.14 | -91,883.74 | -23,101.60 | 0 | 0 | 0/0 | -21,512.77 | -23,823.75 | +722.15 | 0/3 | -23,101.60 |
| `failed_thrust` | strict | 31 | -31,145.98 | -37,039.35 | -5,893.37 | -1 | 0 | 0/0 | -4,607.75 | -6,368.90 | +475.53 | 1/2 | -14,552.54 |
| `premium_refusal` | all | 44 | -89,330.71 | -102,016.69 | -12,685.98 | 0 | 0 | 0/0 | -11,780.40 | -16,011.27 | +3,325.29 | 0/1 | -12,685.98 |
| `premium_refusal` | early | 22 | -20,548.57 | -33,234.55 | -12,685.98 | 0 | 0 | 0/0 | -11,780.40 | -16,011.27 | +3,325.29 | 0/1 | -12,685.98 |
| `premium_refusal` | later | 22 | -68,782.14 | -68,782.14 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -31,145.98 | -31,145.98 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | -89,330.71 | -89,330.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -20,548.57 | -20,548.57 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -68,782.14 | -68,782.14 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -31,145.98 | -31,145.98 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -89,330.71 | -93,127.24 | -3,796.53 | -1 | 1 | 0/0 | -2,016.87 | -5,069.57 | +1,273.04 | 1/3 | -10,976.79 |
| `trend_conflict` | early | 22 | -20,548.57 | -24,712.26 | -4,163.69 | 0 | 1 | 0/0 | -3,572.02 | -5,436.73 | +1,273.04 | 0/1 | -4,163.69 |
| `trend_conflict` | later | 22 | -68,782.14 | -68,414.98 | +367.16 | -1 | 0 | 0/0 | +1,555.15 | +367.16 | +0.00 | 1/2 | -6,813.10 |
| `trend_conflict` | strict | 31 | -31,145.98 | -30,778.82 | +367.16 | -1 | 0 | 0/0 | +1,555.15 | +367.16 | +0.00 | 1/2 | -6,813.10 |
| `unconfirmed_recovery` | all | 44 | -89,330.71 | -83,972.49 | +5,358.22 | -1 | 0 | 0/0 | +5,689.45 | +6,392.84 | -1,034.62 | 1/0 | +0.00 |
| `unconfirmed_recovery` | early | 22 | -20,548.57 | -15,190.35 | +5,358.22 | -1 | 0 | 0/0 | +5,689.45 | +6,392.84 | -1,034.62 | 1/0 | +0.00 |
| `unconfirmed_recovery` | later | 22 | -68,782.14 | -68,782.14 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 31 | -31,145.98 | -31,145.98 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `28` across `12` active days
- Trades with positive `peak_pts > 0` that ended negative: **`12`** (of which `≥+5%`: **`4`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`1`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | -16,773.25 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 3 | -30,777.50 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 1 | +1,521.00 | +1,521.00 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 3 | -28,886.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | +13,393.25 | +13,393.25 | pnl_rs(gross) |
| 2026-12-28 | 2 | -16,701.75 | +1,677.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `-16,701.75`, closed peak `+1,677.00`, metric `pnl_rs(gross)`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.05→124.20 | peak `+12.80 pts (+10.5%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+1,677.00**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.00→82.15 | peak `+6.00 pts (+5.9%)` worst `-18.849999999999994` | `COUNCIL SL` | **-18,378.75**
