# Agent 099 Evidence Dossier — `mem_brk`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Prior premium memory
- **Code pointer**: `apex/engine/council/mem_brk.py Strategy.on_second`
- **Exact mechanic (Doc 209/choices)**: An early option recovery through a prior fall top needs volume confirmation.
- **Prior candidate hypothesis (treat as unverified)**: Compare normalized cumulative volume with this contract's own earlier-session opening pace and require the bid to reclaim the fall top as well. | Risk: Low historical coverage can bias the comparison. | Check: Reject if reclaimed trades fail to beat original net or the apparent lift vanishes when sessions missing prior levels are excluded.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `- of 0`, losing days `- of -`, avg `-`, ex-best2 `-`, cause: no trade: its setup has not come in 6 live days, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +86,958.74 | +89,524.50 | +2,565.76 | +1,932.42 | +0.00 | 4/5/36 | -39,977.64 | -31,663.40 | 9 (4/5/0, 55.6%) | 0 | 0/0 | 2026-11-03 (+105,369.34) / 2026-11-16 (-11,440.03) |
| Early 22d (≤20 Nov) | 22 | +76,650.80 | +78,692.25 | +2,041.45 | +3,484.13 | +0.00 | 2/5/15 | -50,285.58 | -31,663.40 | 7 (2/5/0, 71.4%) | 0 | 0/0 | 2026-11-03 (+105,369.34) / 2026-11-16 (-11,440.03) |
| Later 23d (≥23 Nov) | 23 | +10,307.94 | +10,832.25 | +524.31 | +448.17 | +0.00 | 2/0/21 | +0.00 | +0.00 | 2 (2/0/0, 0.0%) | 0 | 0/0 | 2026-12-02 (+9,367.12) / 2026-11-23 (+0.00) |
| 21–24 Dec | 4 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0/4 | +0.00 | +0.00 | 0 (0/0/0, 0.0%) | 0 | 0/0 | 2026-12-21 (+0.00) / 2026-12-21 (+0.00) |
| Strict whole | 32 | +94,038.22 | +95,563.00 | +1,524.78 | +2,938.69 | +0.00 | 3/2/27 | -20,698.24 | -21,639.06 | 5 (3/2/0, 40.0%) | 0 | 0/0 | 2026-11-03 (+105,369.34) / 2026-11-16 (-11,440.03) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'source/source': 9}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+89,524.50` → after-fee `+86,958.74` (fees `+2,565.76`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+1,932.42` vs `conductor` `-2,935.94`, vs `futures_only` `-1,158.76`, vs `random_entry` `+5,799.48`
- Daily Pearson corr: vs `conductor` `-0.184`, vs `futures_only` `-0.041`, vs `random_entry` `-0.047`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL MEMORY BREAK time: 60 minutes` | 3 | 100.0% | +127,877.20 | +42,625.73 | +1,021.05 |
| `COUNCIL MEMORY BREAK stop: bid 173.80 is 10 % under 194.05` | 1 | 0.0% | -9,838.59 | -9,838.59 | +238.09 |
| `COUNCIL MEMORY BREAK stop: bid 206.05 is 10 % under 229.05` | 1 | 0.0% | -8,783.59 | -8,783.59 | +242.59 |
| `COUNCIL MEMORY BREAK stop: bid 146.35 is 10 % under 162.90` | 1 | 0.0% | -10,199.03 | -10,199.03 | +254.03 |
| `COUNCIL MEMORY BREAK stop: bid 320.65 is 10 % under 356.75` | 1 | 0.0% | -10,024.34 | -10,024.34 | +248.34 |
| `COUNCIL MEMORY BREAK stop: bid 342.05 is 10 % under 380.10` | 1 | 0.0% | -11,440.03 | -11,440.03 | +260.03 |
| `COUNCIL MEMORY BREAK lock: touched +15 %, bid 239.65 back to +10 %` | 1 | 100.0% | +9,367.12 | +9,367.12 | +301.63 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `WARMING` | 9 | 9 | 4/5 | +85,726.38 | -18,042.84 | 2 | +93,067.73 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 7t, 43%W, +86,375.21, `PE`: 2t, 50%W, +583.53
- **Month**: `2026-10`: 2t, 0%W, -18,622.18 (fees +480.68), `2026-11`: 6t, 50%W, +96,213.80 (fees +1,783.45), `2026-12`: 1t, 100%W, +9,367.12 (fees +301.63)
- **Entry IST**: `09:15-09:44`: 9t, 44%W, +86,958.74
- **Hold sec**: `30-119s`: 1t, 0%W, -11,440.03, `120-599s`: 3t, 0%W, -28,646.52, `600-1799s`: 2t, 50%W, -831.91, `>=1800s`: 3t, 100%W, +127,877.20

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-03 `23500CE` 3601.0s `COUNCIL MEMORY BREAK time: 60 minutes` `+105,369.34`; 2026-11-02 `23200CE` 3601.0s `COUNCIL MEMORY BREAK time: 60 minutes` `+21,567.04`; 2026-12-02 `25750PE` 1106.0s `COUNCIL MEMORY BREAK lock: touched +15 %, bid 239.65 back to +10 %` `+9,367.12`; 2026-11-30 `25250CE` 3609.0s `COUNCIL MEMORY BREAK time: 60 minutes` `+940.82`; 2026-10-28 `22600PE` 364.0s `COUNCIL MEMORY BREAK stop: bid 206.05 is 10 % under 229.05` `-8,783.59`
**Losers**: 2026-11-16 `24950CE` 68.0s `COUNCIL MEMORY BREAK stop: bid 342.05 is 10 % under 380.10` `-11,440.03`; 2026-11-05 `24300CE` 1010.0s `COUNCIL MEMORY BREAK stop: bid 146.35 is 10 % under 162.90` `-10,199.03`; 2026-11-11 `25200CE` 339.0s `COUNCIL MEMORY BREAK stop: bid 320.65 is 10 % under 356.75` `-10,024.34`; 2026-10-23 `22750CE` 270.0s `COUNCIL MEMORY BREAK stop: bid 173.80 is 10 % under 194.05` `-9,838.59`; 2026-10-28 `22600PE` 364.0s `COUNCIL MEMORY BREAK stop: bid 206.05 is 10 % under 229.05` `-8,783.59`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +85,726.38 | +85,726.38 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | early | 22 | +76,406.71 | +76,406.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | later | 23 | +9,319.67 | +9,319.67 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_followthrough` | strict | 32 | +93,067.73 | +93,067.73 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | all | 45 | +85,726.38 | +85,726.38 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | early | 22 | +76,406.71 | +76,406.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | later | 23 | +9,319.67 | +9,319.67 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `failed_thrust` | strict | 32 | +93,067.73 | +93,067.73 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | all | 45 | +85,726.38 | +85,726.38 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | +76,406.71 | +76,406.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | +9,319.67 | +9,319.67 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +93,067.73 | +93,067.73 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +85,726.38 | +85,726.38 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +76,406.71 | +76,406.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +9,319.67 | +9,319.67 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +93,067.73 | +93,067.73 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +85,726.38 | +85,726.38 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | early | 22 | +76,406.71 | +76,406.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | later | 23 | +9,319.67 | +9,319.67 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | strict | 32 | +93,067.73 | +93,067.73 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | all | 45 | +85,726.38 | +85,726.38 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | early | 22 | +76,406.71 | +76,406.71 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 23 | +9,319.67 | +9,319.67 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 32 | +93,067.73 | +93,067.73 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `1` across `1` active days
- Trades with positive `peak_pts > 0` that ended negative: **`1`** (of which `≥+5%`: **`1`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-17 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 1 | -11,602.50 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (1 closes, day close `-11,602.50`, closed peak `+0.00`, metric `pnl_rs(gross)`)
- 09:20:00→09:25:23 `NIFTY|OPT|2026-12-29|25250|PE` 98.40→86.50 | peak `+5.10 pts (+5.2%)` worst `-11.900000000000006` | `COUNCIL MEMORY BREAK stop: bid 88.05 is 10 % under 98.40` | **-11,602.50**
