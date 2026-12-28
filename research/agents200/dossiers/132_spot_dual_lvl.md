# Agent 132 Evidence Dossier — `spot_dual_lvl`

- **Cluster**: `06_spot_family`
- **Family**: Level rejection
- **Code pointer**: `apex/engine/paper.py _level_book_exit`
- **Exact mechanic (Doc 209/choices)**: Near a watched level the book can exit after a 10-point reversal from its best spot mark.
- **Prior candidate hypothesis (treat as unverified)**: Track a fresh premium bid high on each level test. Defer the rejection sale for one new quote only when the option makes a new paid bid high. | Risk: The premium can turn after the spot reversal. | Check: Reject if delayed sales at those levels yield lower net or worsen the worst matched loss.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `113 of 192`, losing days `21 of 29`, avg `-0.25`, ex-best2 `-0.73`, cause: Same buys; the level sale changes 46 trades, 23 better and 23 worse, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | -52,857.78 | +33,432.75 | +86,290.53 | -1,174.62 | -10,703.39 | 17/27/1 | -276,292.91 | -237,535.07 | 310 (130/180/0, 58.1%) | 0 | 0/0 | 2026-10-23 (+149,769.60) / 2026-12-08 (-53,425.45) |
| Early 22d (≤20 Nov) | 22 | +116,984.77 | +158,268.50 | +41,283.73 | +5,317.49 | +397.37 | 12/10/0 | -88,896.89 | -136,602.26 | 142 (69/73/0, 51.4%) | 0 | 0/0 | 2026-10-23 (+149,769.60) / 2026-11-03 (-39,472.58) |
| Later 23d (≥23 Nov) | 23 | -169,842.55 | -124,835.75 | +45,006.80 | -7,384.46 | -15,167.39 | 5/17/1 | -294,750.84 | -235,180.47 | 168 (61/107/0, 63.7%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-53,425.45) |
| 21–24 Dec | 4 | -32,396.88 | -23,182.25 | +9,214.63 | -8,099.22 | -3,499.03 | 0/4/0 | -28,741.57 | -32,396.88 | 31 (11/20/0, 64.5%) | 0 | 0/0 | 2026-12-21 (-396.09) / 2026-12-23 (-25,002.73) |
| Strict whole | 32 | -216,598.40 | -157,085.50 | +59,512.90 | -6,768.70 | -12,852.89 | 10/21/1 | -341,506.69 | -251,506.09 | 222 (87/135/0, 60.8%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-12-08 (-53,425.45) |
- Defective 19 Oct (excluded above): `+104,220.02`, closes `14`
- Stale exits: `0`, gap trades: `47`; fill-basis counts: `{'source/source': 310}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+33,432.75` → after-fee `-52,857.78` (fees `+86,290.53`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `-1,174.62` vs `conductor` `-6,042.98`, vs `futures_only` `-4,265.80`, vs `random_entry` `+2,692.45`
- Daily Pearson corr: vs `conductor` `0.522`, vs `futures_only` `-0.204`, vs `random_entry` `0.224`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `spot_dual_rg` (96.5%, 300/310 vs 301), `lvl_trail` (94.2%, 309/310 vs 327), `lvl_trail_be` (93.4%, 309/310 vs 330), `spot_dual` (92.3%, 300/310 vs 315), `lvl_trail_rx_c10` (76.9%, 263/310 vs 295), `t28_st20` (76.5%, 261/310 vs 292)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 116 | 18.1% | -634,143.02 | -5,466.75 | +32,451.02 |
| `TIME (15:00 book flatten)` | 8 | 37.5% | -9,033.97 | -1,129.25 | +2,065.97 |
| `STOP` | 7 | 0.0% | -53,788.90 | -7,684.13 | +1,723.90 |
| `STOP (impulse origin 25732.2)` | 2 | 0.0% | -25,967.01 | -12,983.51 | +464.26 |
| `STOP (impulse origin 22988.0)` | 1 | 0.0% | -15,321.33 | -15,321.33 | +238.08 |
| `BOOK at PDC 22873.5 (best 22874.8 could not break it) (locked +18 % at 11:19:20)` | 1 | 100.0% | +24,338.63 | +24,338.63 | +270.37 |
| `BOOK at DAY LOW 22703.3 (best 22705.6 could not break it)` | 1 | 100.0% | +12,820.79 | +12,820.79 | +305.96 |
| `LOCK (213.15 fell 10.1 % from best 237.15; armed +18 % at 13:48:11)` | 1 | 100.0% | +8,523.36 | +8,523.36 | +339.39 |
| `BOOK at DAY LOW 22559.0 (best 22555.1 could not break it) (locked +18 % at 09:34:32)` | 1 | 100.0% | +14,988.41 | +14,988.41 | +299.59 |
| `STOP (impulse origin 22682.9)` | 1 | 0.0% | -24,122.84 | -24,122.84 | +254.84 |
| `BOOK at PDC 22738.5 (best 22742.4 could not break it)` | 1 | 100.0% | +10,804.41 | +10,804.41 | +274.84 |
| `BOOK at PDC 22738.5 (best 22735.7 could not break it)` | 1 | 0.0% | -1,572.16 | -1,572.16 | +272.16 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 111 | 48/63 | -14,310.55 | -68,038.47 | 11 | -20,496.36 |
| `UNCERTAIN` | 22 | 59 | 29/30 | +241,830.89 | +125,535.90 | 9 | +80,437.81 |
| `COMPRESSION` | 26 | 52 | 23/29 | -5,118.11 | -33,975.57 | 4 | -29,032.46 |
| `RANGE` | 18 | 44 | 11/33 | -193,519.18 | -222,124.74 | 1 | -123,538.54 |
| `WARMING` | 17 | 21 | 9/12 | -40,471.39 | -69,096.43 | 1 | -79,144.20 |
| `EXHAUSTION` | 7 | 14 | 4/10 | -49,209.78 | -52,869.18 | 0 | -24,859.54 |
| `BREAKOUT` | 6 | 9 | 2/7 | -45,623.20 | -57,382.10 | 0 | -37,342.76 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 139t, 42%W, +6,346.19, `PE`: 171t, 40%W, -59,203.97
- **Month**: `2026-10`: 48t, 50%W, +112,355.69 (fees +14,394.31), `2026-11`: 126t, 45%W, +69,967.00 (fees +35,017.75), `2026-12`: 136t, 34%W, -235,180.47 (fees +36,878.47)
- **Entry IST**: `09:15-09:44`: 42t, 48%W, +81,545.19, `09:45-10:29`: 50t, 34%W, -122,949.42, `10:30-11:59`: 85t, 41%W, -44,714.04, `12:00-13:59`: 96t, 42%W, +66,642.85, `14:00-14:59`: 37t, 41%W, -33,382.36
- **Hold sec**: `<30s`: 16t, 6%W, -85,215.87, `30-119s`: 83t, 17%W, -427,380.08, `120-599s`: 116t, 54%W, +334,569.85, `600-1799s`: 57t, 56%W, +157,118.95, `>=1800s`: 38t, 45%W, -31,950.63

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+55,640.93`; 2026-12-03 `25850PE` 1356.5s `TARGET (25630.4) (locked +18 % at 09:39:37)` `+53,393.53`; 2026-11-17 `25500PE` 389.3s `BOOK at 25400 25400.0 (best 25399.2 could not break it) (locked +18 % at 13:03:58)` `+49,400.91`; 2026-12-15 `25900CE` 347.8s `LOCK (104.70 fell 10.9 % from best 117.50; armed +18 % at 13:13:39)` `+48,388.59`
**Losers**: 2026-12-15 `25900CE` 80.2s `TRAIL` `-33,801.07`; 2026-11-02 `23300PE` 1970.8s `STOP (impulse origin 23284.2)` `-30,380.85`; 2026-12-15 `26000PE` 265.2s `TRAIL` `-28,746.66`; 2026-11-19 `25200PE` 800.3s `STOP (impulse origin 25253.1)` `-27,576.71`; 2026-12-07 `25700CE` 1094.7s `STOP (impulse origin 25694.7)` `-26,205.88`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | -106,421.32 | -67,173.87 | +39,247.45 | 8 | 0 | 1/0 | +39,528.38 | +19,949.12 | +19,298.33 | 0/0 | +19,672.48 |
| `failed_followthrough` | early | 22 | +59,936.25 | +121,880.89 | +61,944.64 | 3 | 0 | 0/0 | +61,142.72 | +43,401.49 | +18,543.15 | 0/0 | +42,369.67 |
| `failed_followthrough` | later | 23 | -166,357.57 | -189,054.76 | -22,697.19 | 5 | 0 | 1/0 | -21,614.34 | -23,452.37 | +755.18 | 0/0 | -32,061.28 |
| `failed_followthrough` | strict | 32 | -233,976.05 | -235,409.84 | -1,433.79 | 6 | 1 | 1/0 | -348.17 | -16,562.63 | +15,128.84 | 0/0 | -21,008.76 |
| `failed_thrust` | all | 45 | -106,421.32 | -34,079.59 | +72,341.73 | -36 | -2 | 6/0 | +103,485.58 | +53,162.65 | +19,179.08 | 36/25 | -29,828.94 |
| `failed_thrust` | early | 22 | +59,936.25 | -51,700.02 | -111,636.27 | -13 | 0 | 4/0 | -92,968.76 | -108,246.07 | -3,390.20 | 13/17 | -147,785.38 |
| `failed_thrust` | later | 23 | -166,357.57 | +17,620.43 | +183,978.00 | -23 | -2 | 2/0 | +196,454.34 | +161,408.72 | +22,569.28 | 23/8 | +81,807.33 |
| `failed_thrust` | strict | 32 | -233,976.05 | -97,363.50 | +136,612.55 | -29 | -2 | 4/0 | +155,795.99 | +111,397.27 | +25,215.28 | 29/16 | +34,441.88 |
| `premium_refusal` | all | 45 | -106,421.32 | -96,283.49 | +10,137.83 | -1 | 0 | 0/0 | +10,172.67 | +10,579.65 | -441.82 | 1/0 | +0.00 |
| `premium_refusal` | early | 22 | +59,936.25 | +70,074.08 | +10,137.83 | -1 | 0 | 0/0 | +10,172.67 | +10,579.65 | -441.82 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -166,357.57 | -166,357.57 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | -233,976.05 | -233,976.05 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | -106,421.32 | -106,421.32 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +59,936.25 | +59,936.25 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -166,357.57 | -166,357.57 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | -233,976.05 | -233,976.05 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | -106,421.32 | -62,161.49 | +44,259.83 | -30 | -4 | 6/0 | +71,220.57 | +50,101.15 | -5,841.32 | 30/28 | -4,510.99 |
| `trend_conflict` | early | 22 | +59,936.25 | +107,924.50 | +47,988.25 | -12 | -2 | 3/0 | +60,748.38 | +52,601.46 | -4,613.21 | 12/15 | -782.57 |
| `trend_conflict` | later | 23 | -166,357.57 | -170,085.99 | -3,728.42 | -18 | -2 | 3/0 | +10,472.19 | -2,500.31 | -1,228.11 | 18/13 | -29,097.98 |
| `trend_conflict` | strict | 32 | -233,976.05 | -216,813.69 | +17,162.36 | -20 | -4 | 4/0 | +34,105.26 | +23,097.56 | -5,935.20 | 20/19 | -13,997.87 |
| `unconfirmed_recovery` | all | 45 | -106,421.32 | -77,272.44 | +29,148.88 | -51 | -8 | 7/0 | +68,002.67 | +46,049.00 | -16,900.12 | 51/41 | -2,251.88 |
| `unconfirmed_recovery` | early | 22 | +59,936.25 | +111,833.09 | +51,896.84 | -24 | -5 | 3/0 | +74,305.89 | +62,767.84 | -10,871.00 | 24/25 | +20,496.08 |
| `unconfirmed_recovery` | later | 23 | -166,357.57 | -189,105.53 | -22,747.96 | -27 | -3 | 4/0 | -6,303.22 | -16,718.84 | -6,029.12 | 27/16 | -45,862.64 |
| `unconfirmed_recovery` | strict | 32 | -233,976.05 | -165,609.63 | +68,366.42 | -36 | -7 | 3/0 | +91,798.62 | +77,029.76 | -8,663.34 | 36/25 | +36,965.66 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `130` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`80`** (of which `≥+5%`: **`42`**, `≥+10%`: **`11`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`9`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -672.75 | +11,921.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | -1,690.00 | +4,082.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -24,774.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 22 | +46,338.50 | +67,697.50 | pnl_rs(gross) |
| 2026-12-23 | 4 | -23,006.75 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -2,535.00 | +26,598.00 | pnl_rs(gross) |
| 2026-12-28 | 2 | -8,794.50 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `-8,794.50`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:17:26 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→88.55 | peak `+0.55 pts (+0.5%)` worst `-21.700000000000003` | `STOP (impulse origin 25241.0)` | **-21,157.50**
