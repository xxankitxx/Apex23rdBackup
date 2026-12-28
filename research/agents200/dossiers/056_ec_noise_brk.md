# Agent 056 Evidence Dossier — `ec_noise_brk`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Breakout early cut
- **Code pointer**: `apex/engine/council/noise_brk_ec.py _EarlyCutMixin.on_second`
- **Exact mechanic (Doc 209/choices)**: The ordinary noise exits have priority. A 7% bid loss inside 180 seconds can then cut the position.
- **Prior candidate hypothesis (treat as unverified)**: Separate a widened bid spread from an actual return inside the noise band before an early cut. Keep native hard risk exits. | Risk: A decaying option can lose while the forward holds its breakout. | Check: Reject if losses added by delaying the early cut exceed the profits preserved.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `11 of 18`, losing days `4 of 7`, avg `-3.82`, ex-best2 `-6.57`, cause: The early cut sold two later winners and trimmed two losers, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -112,804.07 | -89,219.00 | +23,585.07 | -2,506.76 | +0.00 | 8/20/17 | -182,238.29 | -127,176.12 | 89 (44/45/0, 50.6%) | 0 | 0/0 | 2026-11-05 (+47,551.88) / 2026-10-26 (-29,119.89) |
| Early 22d (≤20 Nov) | 22 | -36,286.48 | -22,863.75 | +13,422.73 | -1,649.39 | +0.00 | 6/10/6 | -105,720.70 | -72,992.27 | 50 (24/26/0, 52.0%) | 0 | 0/0 | 2026-11-05 (+47,551.88) / 2026-10-26 (-29,119.89) |
| Later 23d (≥23 Nov) | 23 | -76,517.59 | -66,355.25 | +10,162.34 | -3,326.85 | +0.00 | 2/10/11 | -92,125.02 | -90,889.64 | 39 (20/19/0, 48.7%) | 0 | 0/0 | 2026-12-24 (+14,372.05) / 2026-11-27 (-18,290.00) |
| 21–24 Dec | 4 | -9,427.93 | -7,416.50 | +2,011.43 | -2,356.98 | -4,252.90 | 1/2/1 | -23,799.98 | -23,799.98 | 7 (4/3/0, 42.9%) | 0 | 0/0 | 2026-12-24 (+14,372.05) / 2026-12-23 (-15,294.19) |
| Strict whole | 32 | -54,451.95 | -40,092.00 | +14,359.95 | -1,701.62 | +0.00 | 5/14/13 | -123,085.58 | -90,889.64 | 55 (28/27/0, 49.1%) | 0 | 0/0 | 2026-11-05 (+47,551.88) / 2026-10-21 (-21,703.17) |
- Defective 19 Oct (excluded above): `+0.00`, closes `0`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'source/source': 89}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `-89,219.00` → after-fee `-112,804.07` (fees `+23,585.07`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-2,506.76` vs `conductor` `-7,375.12`, vs `futures_only` `-5,597.94`, vs `random_entry` `+1,360.31`
- Daily Pearson corr: vs `conductor` `0.293`, vs `futures_only` `0.139`, vs `random_entry` `-0.042`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `noise_brk` (93.3%, 83/89 vs 83), `conductor_av` (30.8%, 73/89 vs 221)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL STALL_LOCK` | 31 | 100.0% | +204,312.28 | +6,590.72 | +8,783.72 |
| `COUNCIL FWD_TRAIL` | 26 | 3.8% | -186,565.38 | -7,175.59 | +6,456.88 |
| `COUNCIL EARLY_CUT` | 16 | 0.0% | -112,916.06 | -7,057.25 | +4,037.81 |
| `COUNCIL BE_LOCK` | 10 | 100.0% | +11,196.66 | +1,119.67 | +2,554.09 |
| `COUNCIL SL` | 4 | 0.0% | -71,445.87 | -17,861.47 | +1,122.37 |
| `COUNCIL GIVEBACK` | 1 | 100.0% | +40,805.96 | +40,805.96 | +371.54 |
| `TIME (council forced flat)` | 1 | 100.0% | +1,808.34 | +1,808.34 | +258.66 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `WARMING` | 19 | 23 | 11/12 | +16,950.25 | -30,663.22 | 1 | +20,497.73 |
| `DIRECTIONAL` | 17 | 22 | 16/6 | +35,209.96 | +12,714.18 | 1 | +608.86 |
| `RANGE` | 9 | 14 | 6/8 | -53,935.24 | -69,205.29 | 0 | -24,920.00 |
| `COMPRESSION` | 10 | 13 | 3/10 | -82,075.91 | -82,682.44 | 0 | -39,541.39 |
| `UNCERTAIN` | 4 | 5 | 3/2 | +557.66 | -8,713.55 | 0 | +4,880.76 |
| `BREAKOUT` | 4 | 4 | 2/2 | -12,299.36 | -17,828.10 | 0 | -11,619.73 |
| `EXHAUSTION` | 3 | 4 | 1/3 | -19,718.35 | -20,661.21 | 0 | -11,175.20 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 42t, 55%W, -2,392.93, `PE`: 47t, 45%W, -110,411.14
- **Month**: `2026-10`: 24t, 38%W, -55,484.56 (fees +6,250.31), `2026-11`: 36t, 56%W, -636.66 (fees +9,694.41), `2026-12`: 29t, 52%W, -56,682.85 (fees +7,640.35)
- **Entry IST**: `09:15-09:44`: 21t, 43%W, -23,898.28, `09:45-10:29`: 19t, 53%W, -11,464.58, `10:30-11:59`: 9t, 44%W, -34,435.27, `12:00-13:59`: 32t, 47%W, -49,196.31, `14:00-14:59`: 8t, 75%W, +6,190.37
- **Hold sec**: `<30s`: 1t, 0%W, -8,241.13, `30-119s`: 12t, 8%W, -73,105.98, `120-599s`: 34t, 56%W, -41,951.93, `600-1799s`: 31t, 52%W, -58,429.29, `>=1800s`: 11t, 73%W, +68,924.26

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-05 `24450CE` 1979.0s `COUNCIL GIVEBACK` `+40,805.96`; 2026-10-23 `22700PE` 1039.0s `COUNCIL FWD_TRAIL` `+21,882.34`; 2026-11-02 `23200CE` 2341.0s `COUNCIL STALL_LOCK` `+16,063.21`; 2026-12-24 `25400PE` 505.0s `COUNCIL STALL_LOCK` `+13,707.14`; 2026-12-11 `25900CE` 425.0s `COUNCIL STALL_LOCK` `+10,030.66`
**Losers**: 2026-11-02 `23300CE` 1123.0s `COUNCIL SL` `-19,383.23`; 2026-11-02 `23300CE` 389.0s `COUNCIL SL` `-18,531.18`; 2026-12-24 `25400PE` 1200.0s `COUNCIL SL` `-17,995.02`; 2026-12-14 `25850PE` 953.0s `COUNCIL SL` `-15,536.44`; 2026-12-23 `25550CE` 678.0s `COUNCIL FWD_TRAIL` `-15,294.19`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | -115,310.99 | -84,539.64 | +30,771.35 | 3 | -2 | 0/0 | +30,785.52 | +37,510.85 | -6,739.50 | 0/0 | +14,828.28 |
| `failed_followthrough` | early | 22 | -35,613.86 | -19,019.20 | +16,594.66 | 2 | -2 | 0/0 | +16,559.13 | +24,769.34 | -8,174.68 | 0/0 | +651.59 |
| `failed_followthrough` | later | 22 | -79,697.13 | -65,520.44 | +14,176.69 | 1 | 0 | 0/0 | +14,226.39 | +12,741.51 | +1,435.18 | 0/0 | +1,762.82 |
| `failed_followthrough` | strict | 31 | -61,268.97 | -53,820.46 | +7,448.51 | 3 | -1 | 0/0 | +7,595.98 | +12,683.13 | -5,234.62 | 0/0 | -4,965.36 |
| `failed_thrust` | all | 44 | -115,310.99 | -111,988.87 | +3,322.12 | -2 | -1 | 0/0 | +5,135.79 | +2,968.70 | +353.42 | 2/2 | -5,379.00 |
| `failed_thrust` | early | 22 | -35,613.86 | -28,964.09 | +6,649.77 | -1 | 0 | 0/0 | +6,924.14 | +7,018.50 | -368.73 | 1/0 | +0.00 |
| `failed_thrust` | later | 22 | -79,697.13 | -83,024.78 | -3,327.65 | -1 | -1 | 0/0 | -1,788.35 | -4,049.80 | +722.15 | 1/2 | -12,028.77 |
| `failed_thrust` | strict | 31 | -61,268.97 | -49,397.79 | +11,871.18 | -2 | -1 | 0/0 | +12,979.06 | +12,239.91 | -368.73 | 2/1 | +3,170.06 |
| `premium_refusal` | all | 44 | -115,310.99 | -127,996.97 | -12,685.98 | 0 | 0 | 0/0 | -11,780.40 | -16,011.27 | +3,325.29 | 0/1 | -12,685.98 |
| `premium_refusal` | early | 22 | -35,613.86 | -48,299.84 | -12,685.98 | 0 | 0 | 0/0 | -11,780.40 | -16,011.27 | +3,325.29 | 0/1 | -12,685.98 |
| `premium_refusal` | later | 22 | -79,697.13 | -79,697.13 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -61,268.97 | -61,268.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | -115,310.99 | -115,310.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | -35,613.86 | -35,613.86 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -79,697.13 | -79,697.13 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -61,268.97 | -61,268.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | -115,310.99 | -117,256.13 | -1,945.14 | -1 | 1 | 0/0 | -171.81 | -3,880.72 | +1,935.58 | 1/3 | -10,976.79 |
| `trend_conflict` | early | 22 | -35,613.86 | -39,777.55 | -4,163.69 | 0 | 1 | 0/0 | -3,572.02 | -5,436.73 | +1,273.04 | 0/1 | -4,163.69 |
| `trend_conflict` | later | 22 | -79,697.13 | -77,478.58 | +2,218.55 | -1 | 0 | 0/0 | +3,400.21 | +1,556.01 | +662.54 | 1/2 | -6,813.10 |
| `trend_conflict` | strict | 31 | -61,268.97 | -59,050.42 | +2,218.55 | -1 | 0 | 0/0 | +3,400.21 | +1,556.01 | +662.54 | 1/2 | -6,813.10 |
| `unconfirmed_recovery` | all | 44 | -115,310.99 | -109,952.77 | +5,358.22 | -1 | 0 | 0/0 | +5,689.45 | +6,392.84 | -1,034.62 | 1/0 | +0.00 |
| `unconfirmed_recovery` | early | 22 | -35,613.86 | -30,255.64 | +5,358.22 | -1 | 0 | 0/0 | +5,689.45 | +6,392.84 | -1,034.62 | 1/0 | +0.00 |
| `unconfirmed_recovery` | later | 22 | -79,697.13 | -79,697.13 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 31 | -61,268.97 | -61,268.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `20` across `8` active days
- Trades with positive `peak_pts > 0` that ended negative: **`11`** (of which `≥+5%`: **`3`**, `≥+10%`: **`0`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`1`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | -16,773.25 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 3 | -24,680.50 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 1 | +1,521.00 | +1,521.00 | pnl_rs(gross) |
| 2026-12-21 | 4 | +15,752.75 | +22,499.75 | pnl_rs(gross) |
| 2026-12-22 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 3 | -25,194.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | +13,393.25 | +13,393.25 | pnl_rs(gross) |
| 2026-12-28 | 2 | -4,904.25 | +1,677.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `-4,904.25`, closed peak `+1,677.00`, metric `pnl_rs(gross)`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.05→124.20 | peak `+12.80 pts (+10.5%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+1,677.00**
- 10:02:01→10:03:03 `NIFTY|OPT|2026-12-29|25250|PE` 101.00→94.25 | peak `+0.00 pts (+0.0%)` worst `-7.650000000000006` | `COUNCIL EARLY_CUT` | **-6,581.25**
