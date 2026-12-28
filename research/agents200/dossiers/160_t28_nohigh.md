# Agent 160 Evidence Dossier — `t28_nohigh`

- **Cluster**: `04_t28_and_lvl_trail`
- **Family**: Recent premium high
- **Code pointer**: `apex/engine/paper.py flow_veto`
- **Exact mechanic (Doc 209/choices)**: The recent-high rule checks whether a pullback or retest premium is within 2% of its five-minute high.
- **Prior candidate hypothesis (treat as unverified)**: Separate directional appreciation from richening by marking the same contract at the earlier IV and current forward. Recheck ambiguous highs at a fresh ask. | Risk: Fixed-IV estimates can miss a regime change. | Check: Reject if directional highs released by the test fail to earn net after costs.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `104 of 174`, losing days `22 of 29`, avg `+0.33`, ex-best2 `-0.24`, cause: identical to t28_gap on normal days; its lead comes from a few different expiry trades, not from better choice, prior label: `Keep`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`source_fee_only`)
> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +272,683.90 | +356,333.25 | +83,649.35 | +6,059.64 | -396.09 | 21/23/1 | +43,566.20 | -148,234.33 | 280 (118/162/0, 57.9%) | 0 | 0/0 | 2026-11-17 (+115,880.60) / 2026-11-23 (-35,000.66) |
| Early 22d (≤20 Nov) | 22 | +360,053.03 | +399,746.75 | +39,693.72 | +16,366.05 | +7,050.35 | 15/7/0 | +130,935.33 | -31,315.69 | 130 (67/63/0, 48.5%) | 0 | 0/0 | 2026-11-17 (+115,880.60) / 2026-11-05 (-23,249.45) |
| Later 23d (≥23 Nov) | 23 | -87,369.13 | -43,413.50 | +43,955.63 | -3,798.66 | -9,348.09 | 6/16/1 | -198,655.29 | -148,234.33 | 150 (51/99/0, 66.0%) | 0 | 0/0 | 2026-11-25 (+73,665.53) / 2026-11-23 (-35,000.66) |
| 21–24 Dec | 4 | +5,727.39 | +14,153.75 | +8,426.36 | +1,431.85 | -1,390.40 | 1/3/0 | -16,512.22 | -16,512.22 | 26 (9/17/0, 65.4%) | 0 | 0/0 | 2026-12-22 (+22,635.70) / 2026-12-23 (-14,127.51) |
| Strict whole | 32 | +81,127.54 | +141,098.75 | +59,971.21 | +2,535.24 | -6,750.06 | 12/19/1 | -108,418.59 | -138,968.43 | 199 (79/120/0, 60.3%) | 0 | 0/0 | 2026-11-17 (+115,880.60) / 2026-11-23 (-35,000.66) |
- Defective 19 Oct (excluded above): `+153,584.44`, closes `12`
- Stale exits: `0`, gap trades: `38`; fill-basis counts: `{'source/source': 280}` (pnl mode: `['fee_only']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+356,333.25` → after-fee `+272,683.90` (fees `+83,649.35`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+6,059.64` vs `conductor` `+1,191.28`, vs `futures_only` `+2,968.46`, vs `random_entry` `+9,926.71`
- Daily Pearson corr: vs `conductor` `0.460`, vs `futures_only` `-0.072`, vs `random_entry` `0.134`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `t28_cheap` (89.7%, 252/280 vs 253), `t28_gap` (79.3%, 256/280 vs 299), `lvl_trail_re` (78.0%, 255/280 vs 302), `t28_gap_ts` (77.4%, 254/280 vs 302), `t28_mh15` (76.8%, 255/280 vs 307), `t28_ts` (76.2%, 253/280 vs 305)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TRAIL` | 74 | 18.9% | -334,217.99 | -4,516.46 | +21,941.74 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 20 | 0.0% | -197,817.32 | -9,890.87 | +5,176.82 |
| `STOP (premium -10.3 %, hard stop -10 %)` | 7 | 0.0% | -76,894.40 | -10,984.91 | +1,998.15 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 7 | 0.0% | -62,506.57 | -8,929.51 | +1,744.57 |
| `STOP (premium -10.2 %, hard stop -10 %)` | 6 | 0.0% | -55,016.44 | -9,169.41 | +1,449.94 |
| `STOP (premium -10.5 %, hard stop -10 %)` | 5 | 0.0% | -46,672.16 | -9,334.43 | +1,194.91 |
| `TIME (15:00 book flatten)` | 5 | 40.0% | +2,221.84 | +444.37 | +1,268.66 |
| `STOP (premium -10.4 %, hard stop -10 %)` | 5 | 0.0% | -54,851.88 | -10,970.38 | +1,412.13 |
| `STOP (premium -10.6 %, hard stop -10 %)` | 4 | 0.0% | -41,443.07 | -10,360.77 | +1,016.32 |
| `STOP` | 3 | 0.0% | -19,662.30 | -6,554.10 | +714.80 |
| `STOP (premium -11.2 %, hard stop -10 %)` | 3 | 0.0% | -46,748.84 | -15,582.95 | +1,112.34 |
| `TIME (expiry day, max hold 10 min)` | 2 | 100.0% | +57,069.79 | +28,534.90 | +666.46 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 38 | 96 | 38/58 | +64,229.08 | +7,048.49 | 10 | +650.18 |
| `UNCERTAIN` | 23 | 59 | 29/30 | +205,403.15 | +97,550.19 | 7 | +75,622.21 |
| `COMPRESSION` | 26 | 48 | 23/25 | +65,767.48 | +39,276.62 | 4 | +39,390.48 |
| `RANGE` | 19 | 41 | 12/29 | -142,067.12 | -189,276.68 | 2 | -112,034.06 |
| `WARMING` | 15 | 19 | 7/12 | -43,200.27 | -70,124.20 | 0 | -62,258.36 |
| `EXHAUSTION` | 6 | 9 | 3/6 | -22,817.17 | -35,770.10 | 1 | +7,844.86 |
| `BREAKOUT` | 4 | 8 | 2/6 | +66,548.82 | -45,357.39 | 2 | +85,060.13 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 127t, 44%W, +103,103.52, `PE`: 153t, 38%W, +169,580.38
- **Month**: `2026-10`: 50t, 50%W, +190,332.51 (fees +15,619.99), `2026-11`: 109t, 45%W, +175,206.78 (fees +31,311.22), `2026-12`: 121t, 33%W, -92,855.39 (fees +36,718.14)
- **Entry IST**: `09:15-09:44`: 37t, 49%W, +134,782.46, `09:45-10:29`: 45t, 33%W, -68,326.52, `10:30-11:59`: 73t, 36%W, -25,589.30, `12:00-13:59`: 86t, 48%W, +302,786.33, `14:00-14:59`: 39t, 36%W, -70,969.07
- **Hold sec**: `<30s`: 12t, 8%W, -68,471.46, `30-119s`: 78t, 15%W, -481,011.77, `120-599s`: 107t, 50%W, +468,019.71, `600-1799s`: 60t, 63%W, +341,719.97, `>=1800s`: 23t, 39%W, +12,427.45

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25400PE` 76.2s `LOCK (49.20 fell 12.5 % from best 56.25; armed +18 % at 13:08:34)` `+73,125.10`; 2026-10-23 `22850PE` 1288.7s `BOOK at PDL 22555.1 (best 22555.1 could not break it) (locked +18 % at 09:45:47)` `+61,468.69`; 2026-11-17 `25450PE` 298.3s `LOCK (55.65 fell 10.5 % from best 62.20; armed +18 % at 13:03:46)` `+57,509.65`; 2026-12-15 `25900PE` 291.9s `LOCK (115.20 fell 10.4 % from best 128.55; armed +18 % at 09:53:06)` `+48,376.54`; 2026-10-23 `22450CE` 1792.2s `BOOK at 22500 22500.0 (best 22496.7 could not break it) (locked +18 % at 13:38:41)` `+46,848.07`
**Losers**: 2026-11-17 `25350CE` 36.0s `STOP (premium -11.3 %, hard stop -10 %)` `-27,225.46`; 2026-12-15 `25950PE` 83.6s `STOP (premium -12.6 %, hard stop -10 %)` `-26,823.32`; 2026-12-01 `25950PE` 114.6s `TRAIL` `-21,824.98`; 2026-11-17 `25350PE` 10.0s `TRAIL` `-21,036.48`; 2026-12-15 `25900CE` 56.0s `STOP (premium -11.2 %, hard stop -10 %)` `-20,610.52`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +193,863.97 | +190,186.36 | -3,677.61 | 7 | 0 | 0/0 | -2,988.96 | -7,515.79 | +3,838.18 | 0/0 | -14,350.44 |
| `failed_followthrough` | early | 22 | +303,674.51 | +310,092.82 | +6,418.31 | 3 | 1 | 0/0 | +6,050.71 | -2,076.00 | +8,494.31 | 0/0 | -4,254.52 |
| `failed_followthrough` | later | 23 | -109,810.54 | -119,906.46 | -10,095.92 | 4 | -1 | 0/0 | -9,039.67 | -5,439.79 | -4,656.13 | 0/0 | -17,069.00 |
| `failed_followthrough` | strict | 32 | +34,275.44 | +23,374.22 | -10,901.22 | 5 | 0 | 0/0 | -9,748.84 | -12,550.12 | +1,648.90 | 0/0 | -21,574.05 |
| `failed_thrust` | all | 45 | +193,863.97 | +256,213.06 | +62,349.09 | -38 | -1 | 5/0 | +91,636.51 | +61,699.84 | +649.25 | 38/21 | -26,958.83 |
| `failed_thrust` | early | 22 | +303,674.51 | +274,917.56 | -28,756.95 | -13 | 0 | 2/0 | -16,429.64 | -17,212.00 | -11,544.95 | 13/12 | -49,357.26 |
| `failed_thrust` | later | 23 | -109,810.54 | -18,704.50 | +91,106.04 | -25 | -1 | 3/0 | +108,066.15 | +78,911.84 | +12,194.20 | 25/9 | +1,798.12 |
| `failed_thrust` | strict | 32 | +34,275.44 | +99,993.58 | +65,718.14 | -31 | 0 | 4/0 | +88,271.55 | +54,533.56 | +11,184.58 | 31/16 | -23,589.78 |
| `premium_refusal` | all | 45 | +193,863.97 | +215,948.78 | +22,084.81 | -2 | 0 | 0/0 | +22,374.20 | +20,065.21 | +2,019.60 | 2/0 | +10,012.18 |
| `premium_refusal` | early | 22 | +303,674.51 | +315,747.14 | +12,072.63 | -1 | 0 | 0/0 | +12,037.35 | +10,053.03 | +2,019.60 | 1/0 | +0.00 |
| `premium_refusal` | later | 23 | -109,810.54 | -99,798.36 | +10,012.18 | -1 | 0 | 0/0 | +10,336.85 | +10,012.18 | +0.00 | 1/0 | +0.00 |
| `premium_refusal` | strict | 32 | +34,275.44 | +44,287.62 | +10,012.18 | -1 | 0 | 0/0 | +10,336.85 | +10,012.18 | +0.00 | 1/0 | +0.00 |
| `spread_toll` | all | 45 | +193,863.97 | +193,863.97 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +303,674.51 | +303,674.51 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -109,810.54 | -109,810.54 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +34,275.44 | +34,275.44 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +193,863.97 | +202,175.21 | +8,311.24 | -36 | -1 | 7/0 | +35,585.01 | +14,161.66 | -5,850.42 | 36/24 | -10,867.24 |
| `trend_conflict` | early | 22 | +303,674.51 | +266,040.16 | -37,634.35 | -14 | 1 | 4/0 | -24,417.61 | -34,160.57 | -3,473.78 | 14/14 | -54,111.56 |
| `trend_conflict` | later | 23 | -109,810.54 | -63,864.95 | +45,945.59 | -22 | -2 | 3/0 | +60,002.62 | +48,322.23 | -2,376.64 | 22/10 | +26,767.11 |
| `trend_conflict` | strict | 32 | +34,275.44 | +41,545.80 | +7,270.36 | -25 | -3 | 4/0 | +24,970.37 | +11,683.43 | -4,413.07 | 25/15 | -11,908.12 |
| `unconfirmed_recovery` | all | 45 | +193,863.97 | +97,298.69 | -96,565.28 | -57 | -4 | 10/0 | -48,498.26 | -90,006.31 | -6,558.97 | 57/47 | -122,101.12 |
| `unconfirmed_recovery` | early | 22 | +303,674.51 | +234,915.73 | -68,758.78 | -26 | 0 | 4/0 | -42,421.20 | -60,462.77 | -8,296.01 | 26/30 | -94,294.62 |
| `unconfirmed_recovery` | later | 23 | -109,810.54 | -137,617.04 | -27,806.50 | -31 | -4 | 6/0 | -6,077.06 | -29,543.54 | +1,737.04 | 31/17 | -43,107.67 |
| `unconfirmed_recovery` | strict | 32 | +34,275.44 | +23,279.73 | -10,995.71 | -40 | -6 | 5/0 | +19,443.46 | -11,282.89 | +287.18 | 40/27 | -36,531.55 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `116` across `18` active days
- Trades with positive `peak_pts > 0` that ended negative: **`74`** (of which `≥+5%`: **`34`**, `≥+10%`: **`9`**, `≥+15%`: **`0`**)
- Closed daily balance went `>0` then ended `<0`: **`5`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -24,735.75 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 5 | +8,758.75 | +14,872.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -5,716.75 | +0.00 | pnl_rs(gross) |
| 2026-12-21 | 1 | +130.00 | +130.00 | pnl_rs(gross) |
| 2026-12-22 | 17 | +78,081.25 | +83,287.75 | pnl_rs(gross) |
| 2026-12-23 | 4 | -12,704.25 | +4,680.00 | pnl_rs(gross) |
| 2026-12-24 | 3 | -1,332.50 | +20,520.50 | pnl_rs(gross) |
| 2026-12-28 | 2 | +809.25 | +12,363.00 | pnl_rs(gross) |

### 2026-12-28 Trades (2 closes, day close `+809.25`, closed peak `+12,363.00`, metric `pnl_rs(gross)`)
- 09:45:32→09:49:33 `NIFTY|OPT|2026-12-29|25350|PE` 120.85→136.70 | peak `+23.05 pts (+19.1%)` worst `-2.3999999999999915` | `BOOK at 25200 25200.0 (best 25201.5 could not break it) (locked +18 % at 09:47:55)` | **+12,363.00**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 110.25→98.40 | peak `+0.55 pts (+0.5%)` worst `-11.849999999999994` | `STOP (premium -10.7 %, hard stop -10 %)` | **-11,553.75**
