# Agent 074 Evidence Dossier — `itm_vw`

- **Cluster**: `08_fade_thr_controls_misc`
- **Family**: Expiry VWAP
- **Code pointer**: `apex/engine/council/itm_vw.py _ItmMixin.on_second`
- **Exact mechanic (Doc 209/choices)**: ITM calls, puts and the future are compared with their own VWAP on expiry days.
- **Prior candidate hypothesis (treat as unverified)**: At a change of selected strike, evaluate both the old and new ITM contracts before treating a changed VWAP side as a true reversal. | Risk: The old strike may no longer trade actively. | Check: Reject if strike rolls explain no extra reversals or the dual observation loses net.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `9 of 21`, losing days `2 of 3`, avg `-0.54`, ex-best2 `-5.43`, cause: Three days only; one +92 % day pays for two days near -40 %, prior label: `Too few trades`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +205,096.16 | +230,194.25 | +25,098.09 | +4,557.69 | +0.00 | 4/5/36 | -20,565.03 | -80,396.41 | 89 (43/46/0, 51.7%) | 0 | 0/0 | 2026-11-23 (+123,289.66) / 2026-12-15 (-41,091.78) |
| Early 22d (≤20 Nov) | 22 | +13,161.22 | +27,199.25 | +14,038.03 | +598.24 | +0.00 | 1/3/18 | -89,210.31 | -62,190.64 | 53 (23/30/0, 56.6%) | 0 | 0/0 | 2026-11-03 (+102,371.53) / 2026-11-09 (-33,647.32) |
| Later 23d (≥23 Nov) | 23 | +191,934.94 | +202,995.00 | +11,060.06 | +8,345.00 | +0.00 | 3/2/18 | -17,875.41 | -80,396.41 | 36 (20/16/0, 44.4%) | 0 | 0/0 | 2026-11-23 (+123,289.66) / 2026-12-15 (-41,091.78) |
| 21–24 Dec | 4 | +86,520.69 | +88,608.00 | +2,087.31 | +21,630.17 | +0.00 | 1/0/3 | +0.00 | +0.00 | 5 (4/1/0, 20.0%) | 0 | 0/0 | 2026-12-22 (+86,520.69) / 2026-12-21 (+0.00) |
| Strict whole | 32 | +265,763.15 | +283,445.50 | +17,682.35 | +8,305.10 | +0.00 | 4/3/25 | +40,101.96 | -80,396.41 | 54 (31/23/0, 42.6%) | 0 | 0/0 | 2026-11-23 (+123,289.66) / 2026-12-15 (-41,091.78) |
- Defective 19 Oct (excluded above): `-35,857.95`, closes `7`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'source/source': 89}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+230,194.25` → after-fee `+205,096.16` (fees `+25,098.09`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,557.69` vs `conductor` `-310.67`, vs `futures_only` `+1,466.51`, vs `random_entry` `+8,424.76`
- Daily Pearson corr: vs `conductor` `-0.223`, vs `futures_only` `-0.254`, vs `random_entry` `0.273`
- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 28 | 21.4% | -116,919.19 | -4,175.69 | +7,208.94 |
| `COUNCIL SL` | 24 | 0.0% | -355,845.80 | -14,826.91 | +5,661.55 |
| `COUNCIL BE_LOCK` | 20 | 100.0% | +66,453.40 | +3,322.67 | +5,638.10 |
| `COUNCIL TIME` | 10 | 100.0% | +282,054.66 | +28,205.47 | +4,231.34 |
| `COUNCIL GIVEBACK` | 4 | 100.0% | +150,798.70 | +37,699.68 | +1,408.55 |
| `COUNCIL PREM_TRAIL` | 3 | 100.0% | +178,554.39 | +59,518.13 | +949.61 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `RANGE` | 9 | 25 | 17/8 | +192,437.91 | +127,967.09 | 6 | +129,036.36 |
| `WARMING` | 9 | 17 | 6/11 | +80,101.50 | -32,519.49 | 3 | +115,393.74 |
| `COMPRESSION` | 5 | 14 | 4/10 | -33.19 | -35,622.72 | 2 | +36,301.35 |
| `DIRECTIONAL` | 6 | 13 | 4/9 | -33,319.14 | -60,045.89 | 1 | -11,677.96 |
| `UNCERTAIN` | 8 | 13 | 9/4 | -33,168.09 | -59,634.11 | 2 | -38,263.73 |
| `BREAKOUT` | 5 | 7 | 3/4 | -27,167.37 | -51,522.20 | 1 | +14,723.27 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 44t, 55%W, +112,528.54, `PE`: 45t, 42%W, +92,567.62
- **Month**: `2026-10`: 13t, 38%W, -27,019.67 (fees +3,073.67), `2026-11`: 46t, 46%W, +163,470.55 (fees +13,872.20), `2026-12`: 30t, 57%W, +68,645.28 (fees +8,152.22)
- **Entry IST**: `09:15-09:44`: 23t, 39%W, +88,504.47, `09:45-10:29`: 14t, 36%W, -18,539.67, `10:30-11:59`: 18t, 56%W, +132,399.02, `12:00-13:59`: 27t, 52%W, -37,482.89, `14:00-14:59`: 7t, 71%W, +40,215.23
- **Hold sec**: `<30s`: 2t, 0%W, -33,821.56, `30-119s`: 19t, 16%W, -229,264.66, `120-599s`: 51t, 49%W, +123,909.01, `600-1799s`: 17t, 88%W, +344,273.37

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-23 `26000PE` 531.0s `COUNCIL PREM_TRAIL` `+115,689.85`; 2026-12-22 `25500PE` 900.0s `COUNCIL TIME` `+58,205.51`; 2026-11-23 `25700PE` 900.0s `COUNCIL TIME` `+55,472.52`; 2026-12-01 `25950CE` 155.0s `COUNCIL GIVEBACK` `+48,377.94`; 2026-11-03 `23600CE` 900.0s `COUNCIL TIME` `+44,834.44`
**Losers**: 2026-11-03 `23650CE` 105.0s `COUNCIL SL` `-34,869.40`; 2026-11-03 `23600CE` 423.0s `COUNCIL FWD_TRAIL` `-32,169.50`; 2026-12-22 `25500PE` 501.0s `COUNCIL SL` `-24,060.79`; 2026-12-08 `26050PE` 26.0s `COUNCIL SL` `-22,102.48`; 2026-10-27 `22750PE` 48.0s `COUNCIL SL` `-21,448.29`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +178,851.62 | +211,613.99 | +32,762.37 | 1 | 0 | 0/0 | +31,856.05 | +29,706.36 | +3,056.01 | 0/0 | +12,529.19 |
| `failed_followthrough` | early | 22 | +4,096.99 | +16,626.18 | +12,529.19 | 1 | 0 | 0/0 | +11,850.89 | +17,010.29 | -4,481.10 | 0/0 | +3,169.52 |
| `failed_followthrough` | later | 23 | +174,754.63 | +194,987.81 | +20,233.18 | 0 | 0 | 0/0 | +20,005.16 | +12,696.07 | +7,537.11 | 0/0 | +0.00 |
| `failed_followthrough` | strict | 32 | +245,513.03 | +273,342.27 | +27,829.24 | 0 | 0 | 0/0 | +27,429.74 | +19,066.81 | +8,762.43 | 0/0 | +7,596.06 |
| `failed_thrust` | all | 45 | +178,851.62 | +236,030.54 | +57,178.92 | -4 | 0 | 0/0 | +58,324.53 | +35,777.97 | +21,400.95 | 4/1 | +19,579.22 |
| `failed_thrust` | early | 22 | +4,096.99 | +71,023.80 | +66,926.81 | -4 | 0 | 0/0 | +67,353.83 | +51,591.58 | +15,335.23 | 4/0 | +29,327.11 |
| `failed_thrust` | later | 23 | +174,754.63 | +165,006.74 | -9,747.89 | 0 | 0 | 0/0 | -9,029.30 | -15,813.61 | +6,065.72 | 0/1 | -9,747.89 |
| `failed_thrust` | strict | 32 | +245,513.03 | +273,364.84 | +27,851.81 | -1 | 0 | 0/0 | +29,307.22 | +16,039.18 | +11,812.63 | 1/1 | -9,747.89 |
| `premium_refusal` | all | 45 | +178,851.62 | +178,851.62 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | early | 22 | +4,096.99 | +4,096.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | later | 23 | +174,754.63 | +174,754.63 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +245,513.03 | +245,513.03 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +178,851.62 | +178,851.62 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +4,096.99 | +4,096.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | +174,754.63 | +174,754.63 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +245,513.03 | +245,513.03 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +178,851.62 | +180,062.32 | +1,210.70 | -2 | 0 | 0/0 | +3,352.08 | -3,388.99 | +4,599.69 | 2/2 | -10,508.84 |
| `trend_conflict` | early | 22 | +4,096.99 | +5,490.95 | +1,393.96 | -1 | 0 | 0/0 | +2,531.88 | +946.13 | +447.83 | 1/1 | -10,325.58 |
| `trend_conflict` | later | 23 | +174,754.63 | +174,571.37 | -183.26 | -1 | 0 | 0/0 | +820.20 | -4,335.12 | +4,151.86 | 1/1 | -183.26 |
| `trend_conflict` | strict | 32 | +245,513.03 | +246,723.73 | +1,210.70 | -2 | 0 | 0/0 | +3,352.08 | -3,388.99 | +4,599.69 | 2/2 | -10,508.84 |
| `unconfirmed_recovery` | all | 45 | +178,851.62 | +178,851.62 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | early | 22 | +4,096.99 | +4,096.99 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | later | 23 | +174,754.63 | +174,754.63 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `unconfirmed_recovery` | strict | 32 | +245,513.03 | +245,513.03 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `21` across `3` active days
- Trades with positive `peak_pts > 0` that ended negative: **`8`** (of which `≥+5%`: **`4`**, `≥+10%`: **`2`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`2`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 5 | +86,388.25 | +86,388.25 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-28 | 0 | +0.00 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (0 closes, day close `+0.00`, closed peak `+0.00`, metric `pnl_rs(gross)`)
