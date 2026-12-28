# Agent 029 Evidence Dossier — `conductor_f6`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Relaxation filler
- **Code pointer**: `apex/engine/conductor.py SHADOW_FILLERS and shadow_members`
- **Exact mechanic (Doc 209/choices)**: R-031 can append n02_relax under its existing clock restriction. Policy tag f6.
- **Prior candidate hypothesis (treat as unverified)**: In a copy replace that restriction with decay in the signed displacement estimate and a current executable counter-leg bid. | Risk: A renewed impact burst can strand the fade. | Check: Reject if newly eligible decay events add no net after taking over and releasing the slot.
- **Doc 207/210 selected rule**: `failed_thrust` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `163 of 281`, losing days `17 of 27`, avg `-0.04`, ex-best2 `-0.64`, cause: Filler makes 0.11 % before costs, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +207,983.47 | +349,414.00 | +141,430.53 | +4,621.85 | -4,818.76 | 19/25/1 | -139,986.00 | -356,488.49 | 482 (248/234/0, 48.5%) | 30 | 184/404 | 2026-11-17 (+220,654.00) / 2026-12-22 (-77,572.99) |
| Early 22d (≤20 Nov) | 22 | +526,626.60 | +605,439.25 | +78,812.65 | +23,937.57 | +5,165.03 | 13/9/0 | +178,657.13 | -42,989.92 | 248 (144/104/0, 41.9%) | 16 | 79/230 | 2026-11-17 (+220,654.00) / 2026-11-03 (-33,979.96) |
| Later 23d (≥23 Nov) | 23 | -318,643.13 | -256,025.25 | +62,617.88 | -13,854.05 | -13,712.51 | 6/16/1 | -389,572.44 | -356,488.49 | 234 (104/130/0, 55.6%) | 14 | 105/174 | 2026-11-26 (+35,556.89) / 2026-12-22 (-77,572.99) |
| 21–24 Dec | 4 | -108,964.86 | -101,188.75 | +7,776.11 | -27,241.22 | -24,450.72 | 1/3/0 | -106,175.24 | -126,474.44 | 39 (15/24/0, 61.5%) | 2 | 25/15 | 2026-12-24 (+17,509.58) / 2026-12-22 (-77,572.99) |
| Strict whole | 32 | -89,262.64 | +4,647.50 | +93,910.14 | -2,789.46 | -9,553.76 | 9/22/1 | -351,964.80 | -333,819.94 | 337 (163/174/0, 51.6%) | 21 | 142/270 | 2026-11-17 (+220,654.00) / 2026-12-22 (-77,572.99) |
- Defective 19 Oct (excluded above): `+198,874.67`, closes `16`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 105, 'touch/sweep': 87, 'sweep/sweep': 184, 'touch/touch': 106}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+349,414.00` → after-fee `+207,983.47` (fees `+141,430.53`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+4,621.85` vs `conductor` `-246.50`, vs `futures_only` `+1,530.68`, vs `random_entry` `+8,488.92`
- Daily Pearson corr: vs `conductor` `0.412`, vs `futures_only` `0.188`, vs `random_entry` `-0.166`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_ts` (87.8%, 424/482 vs 425), `conductor_rt` (87.8%, 424/482 vs 425), `conductor_m` (87.8%, 424/482 vs 425), `conductor_f2` (87.8%, 424/482 vs 425), `conductor_alt` (87.8%, 424/482 vs 425), `conductor_f8` (84.6%, 422/482 vs 439)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 82 | 17.1% | -381,848.91 | -4,656.69 | +21,180.16 |
| `COUNCIL BE_LOCK` | 58 | 98.3% | +207,708.54 | +3,581.18 | +20,090.46 |
| `COUNCIL SL` | 57 | 0.0% | -1,045,378.58 | -18,339.98 | +17,026.58 |
| `COUNCIL STALL_LOCK` | 49 | 100.0% | +300,842.03 | +6,139.63 | +14,069.97 |
| `TARGET` | 34 | 88.2% | +66,841.08 | +1,965.91 | +10,213.17 |
| `COUNCIL STALL` | 27 | 44.4% | -11,441.27 | -423.75 | +7,034.27 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +33,215.58 | +1,444.16 | +6,258.92 |
| `STOP` | 21 | 0.0% | -81,272.15 | -3,870.10 | +5,816.90 |
| `COUNCIL TIME` | 12 | 100.0% | +337,198.92 | +28,099.91 | +4,961.08 |
| `COUNCIL TP` | 10 | 100.0% | +596,378.05 | +59,637.80 | +3,987.95 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -51,244.68 | -10,248.94 | +1,288.93 |
| `STOP (premium -10.2 %)` | 5 | 0.0% | -50,075.83 | -10,015.17 | +1,215.33 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 41 | 145 | 76/69 | +207,999.93 | +15,041.84 | 10 | +121,715.71 |
| `RANGE` | 36 | 84 | 44/40 | +8,694.62 | -70,527.87 | 7 | -14,605.77 |
| `COMPRESSION` | 35 | 81 | 43/38 | +25,243.70 | -71,340.57 | 4 | -154,506.21 |
| `UNCERTAIN` | 28 | 80 | 36/44 | -115,414.34 | -150,102.16 | 4 | -56,391.81 |
| `WARMING` | 28 | 49 | 29/20 | +200,888.06 | +87,345.13 | 3 | +59,361.64 |
| `BREAKOUT` | 15 | 19 | 9/10 | -112,137.94 | -149,549.65 | 1 | -45,644.50 |
| `EXHAUSTION` | 11 | 17 | 6/11 | -22,314.36 | -39,377.99 | 1 | -14,215.50 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 233t, 55%W, +317,976.72, `PE`: 249t, 49%W, -109,993.25
- **Month**: `2026-10`: 98t, 59%W, +190,874.50 (fees +33,008.25), `2026-11`: 211t, 55%W, +320,197.85 (fees +61,956.65), `2026-12`: 173t, 43%W, -303,088.88 (fees +46,465.63)
- **Entry IST**: `09:15-09:44`: 64t, 58%W, +249,515.00, `09:45-10:29`: 91t, 42%W, -76,989.87, `10:30-11:59`: 89t, 48%W, -121,898.10, `12:00-13:59`: 147t, 58%W, +417,905.30, `14:00-14:59`: 84t, 49%W, -258,797.55, `15:00+`: 7t, 57%W, -1,751.31
- **Hold sec**: `<30s`: 31t, 65%W, -27,759.05, `30-119s`: 76t, 28%W, -492,605.70, `120-599s`: 187t, 50%W, -148,630.55, `600-1799s`: 151t, 60%W, +778,452.15, `>=1800s`: 37t, 65%W, +98,526.62

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,999.35`; 2026-10-27 `22650PE` 17.0s `COUNCIL SL` `-40,284.69`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-40,030.53`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +192,959.67 | +96,922.36 | -96,037.31 | 16 | -2 | 1/0 | -94,569.26 | +8,196.99 | -104,234.30 | 0/0 | -118,607.99 |
| `failed_followthrough` | early | 22 | +526,626.60 | +429,902.53 | -96,724.07 | 10 | -2 | 1/0 | -94,434.49 | -10,558.44 | -86,165.63 | 0/0 | -119,294.75 |
| `failed_followthrough` | later | 22 | -333,666.93 | -332,980.17 | +686.76 | 6 | 0 | 0/0 | -134.77 | +18,755.43 | -18,068.67 | 0/0 | -12,366.89 |
| `failed_followthrough` | strict | 31 | -104,286.44 | -187,671.58 | -83,385.14 | 12 | -1 | 0/0 | -81,921.41 | +2,578.79 | -85,963.93 | 0/0 | -98,425.51 |
| `failed_thrust` | all | 44 | +192,959.67 | +299,847.11 | +106,887.44 | -22 | -4 | 0/0 | +122,851.59 | +89,007.27 | +17,880.17 | 22/14 | +80,159.06 |
| `failed_thrust` | early | 22 | +526,626.60 | +580,441.77 | +53,815.17 | -14 | -2 | 0/0 | +63,971.82 | +42,739.26 | +11,075.91 | 14/8 | +27,086.79 |
| `failed_thrust` | later | 22 | -333,666.93 | -280,594.66 | +53,072.27 | -8 | -2 | 0/0 | +58,879.77 | +46,268.01 | +6,804.26 | 8/6 | +32,322.89 |
| `failed_thrust` | strict | 31 | -104,286.44 | -43,867.38 | +60,419.06 | -15 | -3 | 0/0 | +71,968.23 | +49,697.38 | +10,721.68 | 15/10 | +41,324.46 |
| `premium_refusal` | all | 44 | +192,959.67 | +156,434.44 | -36,525.23 | 0 | 1 | 0/0 | -33,966.45 | -33,695.55 | -2,829.68 | 0/3 | -36,525.23 |
| `premium_refusal` | early | 22 | +526,626.60 | +490,101.37 | -36,525.23 | 0 | 1 | 0/0 | -33,966.45 | -33,695.55 | -2,829.68 | 0/3 | -36,525.23 |
| `premium_refusal` | later | 22 | -333,666.93 | -333,666.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | -104,286.44 | -105,036.83 | -750.39 | 0 | 0 | 0/0 | -377.75 | -750.39 | +0.00 | 0/1 | -750.39 |
| `spread_toll` | all | 44 | +192,959.67 | +192,959.67 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +526,626.60 | +526,626.60 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -333,666.93 | -333,666.93 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | -104,286.44 | -104,286.44 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +192,959.67 | +344,533.42 | +151,573.75 | -44 | -1 | 1/0 | +184,721.45 | +134,389.77 | +17,183.98 | 44/31 | +130,681.75 |
| `trend_conflict` | early | 22 | +526,626.60 | +630,710.01 | +104,083.41 | -24 | -1 | 1/0 | +121,098.47 | +84,104.00 | +19,979.41 | 24/17 | +83,191.41 |
| `trend_conflict` | later | 22 | -333,666.93 | -286,176.59 | +47,490.34 | -20 | 0 | 0/0 | +63,622.98 | +50,285.77 | -2,795.43 | 20/14 | +28,991.70 |
| `trend_conflict` | strict | 31 | -104,286.44 | -5,080.24 | +99,206.20 | -34 | -2 | 1/0 | +124,698.14 | +90,075.00 | +9,131.20 | 34/22 | +78,314.20 |
| `unconfirmed_recovery` | all | 44 | +192,959.67 | +112,047.16 | -80,912.51 | -49 | 4 | 2/0 | -28,809.68 | -98,386.46 | +17,473.95 | 49/59 | -106,594.35 |
| `unconfirmed_recovery` | early | 22 | +526,626.60 | +443,645.37 | -82,981.23 | -27 | 2 | 1/0 | -49,610.91 | -110,937.32 | +27,956.09 | 27/37 | -104,820.62 |
| `unconfirmed_recovery` | later | 22 | -333,666.93 | -331,598.21 | +2,068.72 | -22 | 2 | 1/0 | +20,801.23 | +12,550.86 | -10,482.14 | 22/22 | -23,613.12 |
| `unconfirmed_recovery` | strict | 31 | -104,286.44 | -91,299.63 | +12,986.81 | -37 | 1 | 2/0 | +47,001.21 | +13,243.94 | -257.13 | 37/38 | -12,695.03 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `156` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`78`** (of which `≥+5%`: **`31`**, `≥+10%`: **`7`**, `≥+15%`: **`3`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 22 | -60,726.25 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 7 | -24,563.98 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | net_rs |

### 2026-12-28 Trades (4 closes, day close `+17,191.11`, closed peak `+17,191.11`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 09:45:32→09:54:17 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→145.40 | peak `+24.95 pts (+20.0%)` worst `-2.3999999999999915` | `TARGET (premium +20.6 %)` | **+16,032.28**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-22,062.04**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+22,998.89**
