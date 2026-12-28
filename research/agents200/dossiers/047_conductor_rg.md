# Agent 047 Evidence Dossier — `conductor_rg`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Dated routing
- **Code pointer**: `apex/engine/conductor.py regime_admit and shadow_members`
- **Exact mechanic (Doc 209/choices)**: Pool membership changes by date. Early normal and expiry routes differ, then later versions converge on common members. Policy tag regime.
- **Prior candidate hypothesis (treat as unverified)**: Freeze the same explicit membership for each comparison period before testing expiry-sensitive routing against that fixed pool. | Risk: A later pool can leak retrospective selection into early dates. | Check: Reject a routing claim if it disappears after equalizing membership within each historical version.
- **Doc 207/210 selected rule**: `trend_conflict` — verdict: `repeated improvement`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `82 of 143`, losing days `15 of 23`, avg `+0.25`, ex-best2 `-0.93`, cause: Leader (-60 %) and Breakout (-42 %); Pullback and Opening range made +195 %, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +306,272.40 | +412,165.00 | +105,892.60 | +6,806.05 | -3,484.06 | 18/26/1 | -39,304.55 | -245,019.26 | 344 (182/162/0, 47.1%) | 23 | 136/278 | 2026-11-17 (+212,308.72) / 2026-12-22 (-63,514.89) |
| Early 22d (≤20 Nov) | 22 | +452,506.53 | +510,919.50 | +58,412.97 | +20,568.48 | +4,227.51 | 11/11/0 | +106,929.58 | -69,912.67 | 183 (108/75/0, 41.0%) | 12 | 65/153 | 2026-11-17 (+212,308.72) / 2026-10-22 (-46,341.64) |
| Later 23d (≥23 Nov) | 23 | -146,234.13 | -98,754.50 | +47,479.63 | -6,358.01 | -9,314.75 | 7/15/1 | -223,175.10 | -245,019.26 | 161 (74/87/0, 54.0%) | 11 | 71/125 | 2026-11-25 (+41,384.08) / 2026-12-22 (-63,514.89) |
| 21–24 Dec | 4 | -101,150.79 | -95,478.50 | +5,672.29 | -25,287.70 | -18,108.26 | 0/4/0 | -83,814.09 | -101,150.79 | 24 (8/16/0, 66.7%) | 1 | 16/9 | 2026-12-24 (-1,419.39) / 2026-12-22 (-63,514.89) |
| Strict whole | 32 | +82,617.82 | +151,934.25 | +69,316.43 | +2,581.81 | -7,889.78 | 11/20/1 | -177,233.25 | -224,489.40 | 230 (113/117/0, 50.9%) | 17 | 98/181 | 2026-11-17 (+212,308.72) / 2026-12-22 (-63,514.89) |
- Defective 19 Oct (excluded above): `+188,675.32`, closes `14`
- Stale exits: `1`, gap trades: `0`; fill-basis counts: `{'sweep/touch': 71, 'touch/sweep': 67, 'sweep/sweep': 136, 'touch/touch': 70}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+412,165.00` → after-fee `+306,272.40` (fees `+105,892.60`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+6,806.05` vs `conductor` `+1,937.69`, vs `futures_only` `+3,714.87`, vs `random_entry` `+10,673.12`
- Daily Pearson corr: vs `conductor` `0.428`, vs `futures_only` `0.298`, vs `random_entry` `-0.145`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor_four` (100.0%, 344/344 vs 344), `conductor_fl` (97.7%, 343/344 vs 350), `conductor_cy` (96.3%, 335/344 vs 339), `conductor_cxe` (88.4%, 320/344 vs 338), `conductor_c9s` (84.4%, 314/344 vs 342), `conductor_ts` (77.6%, 336/344 vs 425)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 68 | 13.2% | -368,423.63 | -5,417.99 | +19,061.63 |
| `COUNCIL STALL_LOCK` | 47 | 100.0% | +293,427.93 | +6,243.15 | +13,641.82 |
| `COUNCIL BE_LOCK` | 45 | 100.0% | +154,333.84 | +3,429.64 | +16,239.16 |
| `COUNCIL SL` | 36 | 0.0% | -767,601.16 | -21,322.25 | +12,141.91 |
| `COUNCIL STALL` | 25 | 44.0% | -13,015.62 | -520.62 | +6,775.62 |
| `TIME (max hold 30 min)` | 17 | 58.8% | +21,415.78 | +1,259.75 | +4,857.22 |
| `COUNCIL TIME` | 8 | 100.0% | +311,612.27 | +38,951.53 | +3,930.23 |
| `COUNCIL TP` | 7 | 100.0% | +460,316.35 | +65,759.48 | +3,058.90 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 6 | 0.0% | -63,223.63 | -10,537.27 | +1,668.63 |
| `STOP (premium -10.1 %)` | 5 | 0.0% | -46,957.83 | -9,391.57 | +1,204.33 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +80,405.84 | +16,081.17 | +1,432.41 |
| `TARGET (premium +20.2 %)` | 5 | 100.0% | +96,205.31 | +19,241.06 | +1,616.44 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 40 | 115 | 63/52 | +198,529.52 | +5,571.43 | 8 | +129,701.75 |
| `COMPRESSION` | 31 | 59 | 30/29 | +13,495.21 | -83,089.06 | 4 | -123,125.82 |
| `RANGE` | 31 | 51 | 28/23 | +14,943.31 | -43,919.71 | 3 | +6,267.89 |
| `UNCERTAIN` | 23 | 49 | 21/28 | -43,814.97 | -86,172.01 | 4 | +11,397.45 |
| `WARMING` | 28 | 44 | 28/16 | +230,415.09 | +116,872.16 | 3 | +96,874.26 |
| `BREAKOUT` | 9 | 11 | 4/7 | -117,416.73 | -123,463.22 | 0 | -49,001.62 |
| `EXHAUSTION` | 8 | 9 | 4/5 | -4,725.93 | -21,789.56 | 1 | -4,342.99 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 167t, 57%W, +305,924.51, `PE`: 177t, 49%W, +347.89
- **Month**: `2026-10`: 77t, 56%W, +182,217.01 (fees +26,715.74), `2026-11`: 141t, 60%W, +338,047.07 (fees +42,420.68), `2026-12`: 126t, 43%W, -213,991.68 (fees +36,756.18)
- **Entry IST**: `09:15-09:44`: 57t, 63%W, +312,861.34, `09:45-10:29`: 80t, 44%W, -42,603.54, `10:30-11:59`: 71t, 48%W, -110,605.17, `12:00-13:59`: 101t, 58%W, +313,636.54, `14:00-14:59`: 35t, 51%W, -167,016.77
- **Hold sec**: `<30s`: 4t, 75%W, +5,041.72, `30-119s`: 36t, 22%W, -377,607.47, `120-599s`: 142t, 52%W, -108,310.54, `600-1799s`: 130t, 59%W, +706,073.63, `>=1800s`: 32t, 62%W, +81,075.06

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-27 `22700CE` 686.0s `COUNCIL TP` `+92,933.46`; 2026-11-17 `25450PE` 270.0s `COUNCIL TP` `+82,162.68`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+82,126.26`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+75,200.63`; 2026-12-08 `26150PE` 626.0s `COUNCIL TP` `+75,031.45`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-68,247.53`; 2026-10-27 `22700CE` 75.0s `COUNCIL SL` `-44,707.90`; 2026-10-27 `22750PE` 32.0s `COUNCIL SL` `-44,414.85`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-36,730.29`; 2026-10-26 `22650CE` 405.0s `COUNCIL FWD_TRAIL` `-29,558.06`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 44 | +291,425.50 | +213,291.65 | -78,133.85 | 14 | -3 | 0/0 | -77,255.76 | -8,193.69 | -69,940.16 | 0/0 | -94,548.96 |
| `failed_followthrough` | early | 22 | +452,506.53 | +381,118.78 | -71,387.75 | 8 | -3 | 0/0 | -70,059.98 | -6,883.23 | -64,504.52 | 0/0 | -85,171.34 |
| `failed_followthrough` | later | 22 | -161,081.03 | -167,827.13 | -6,746.10 | 6 | 0 | 0/0 | -7,195.78 | -1,310.46 | -5,435.64 | 0/0 | -23,161.21 |
| `failed_followthrough` | strict | 31 | +67,770.92 | -18,824.72 | -86,595.64 | 11 | 0 | 0/0 | -85,204.34 | -16,030.65 | -70,564.99 | 0/0 | -103,010.75 |
| `failed_thrust` | all | 44 | +291,425.50 | +356,989.71 | +65,564.21 | -12 | -2 | 0/0 | +73,672.19 | +60,471.65 | +5,092.56 | 12/6 | +45,743.35 |
| `failed_thrust` | early | 22 | +452,506.53 | +486,443.65 | +33,937.12 | -8 | 0 | 0/0 | +39,898.85 | +32,068.00 | +1,869.12 | 8/4 | +14,116.26 |
| `failed_thrust` | later | 22 | -161,081.03 | -129,453.94 | +31,627.09 | -4 | -2 | 0/0 | +33,773.34 | +28,403.65 | +3,223.44 | 4/2 | +14,542.31 |
| `failed_thrust` | strict | 31 | +67,770.92 | +112,635.61 | +44,864.69 | -9 | -1 | 0/0 | +51,146.48 | +43,541.47 | +1,323.22 | 9/5 | +25,043.83 |
| `premium_refusal` | all | 44 | +291,425.50 | +262,216.97 | -29,208.53 | 0 | 1 | 0/0 | -27,653.24 | -32,945.16 | +3,736.63 | 0/2 | -29,208.53 |
| `premium_refusal` | early | 22 | +452,506.53 | +423,298.00 | -29,208.53 | 0 | 1 | 0/0 | -27,653.24 | -32,945.16 | +3,736.63 | 0/2 | -29,208.53 |
| `premium_refusal` | later | 22 | -161,081.03 | -161,081.03 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 31 | +67,770.92 | +67,770.92 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 44 | +291,425.50 | +291,425.50 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +452,506.53 | +452,506.53 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 22 | -161,081.03 | -161,081.03 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 31 | +67,770.92 | +67,770.92 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 44 | +291,425.50 | +400,668.30 | +109,242.80 | -31 | -2 | 0/0 | +133,588.19 | +100,229.01 | +9,013.79 | 31/22 | +89,421.94 |
| `trend_conflict` | early | 22 | +452,506.53 | +538,235.13 | +85,728.60 | -15 | -1 | 0/0 | +96,502.58 | +73,135.08 | +12,593.52 | 15/10 | +65,907.74 |
| `trend_conflict` | later | 22 | -161,081.03 | -137,566.83 | +23,514.20 | -16 | -1 | 0/0 | +37,085.61 | +27,093.93 | -3,579.73 | 16/12 | +5,015.56 |
| `trend_conflict` | strict | 31 | +67,770.92 | +151,106.23 | +83,335.31 | -24 | -1 | 0/0 | +100,918.08 | +80,551.13 | +2,784.18 | 24/14 | +63,514.45 |
| `unconfirmed_recovery` | all | 44 | +291,425.50 | +181,328.59 | -110,096.91 | -31 | 2 | 1/0 | -74,127.23 | -136,227.99 | +26,131.08 | 31/37 | -137,345.02 |
| `unconfirmed_recovery` | early | 22 | +452,506.53 | +372,346.23 | -80,160.30 | -18 | 1 | 0/0 | -58,162.76 | -101,409.27 | +21,248.97 | 18/22 | -107,408.41 |
| `unconfirmed_recovery` | later | 22 | -161,081.03 | -191,017.64 | -29,936.61 | -13 | 1 | 1/0 | -15,964.47 | -34,818.72 | +4,882.11 | 13/15 | -45,350.01 |
| `unconfirmed_recovery` | strict | 31 | +67,770.92 | +39,495.98 | -28,274.94 | -23 | 1 | 1/0 | -5,966.78 | -45,802.43 | +17,527.49 | 23/21 | -55,523.05 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `118` across `19` active days
- Trades with positive `peak_pts > 0` that ended negative: **`61`** (of which `≥+5%`: **`23`**, `≥+10%`: **`6`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`6`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 4 | -12,148.50 | +0.00 | pnl_rs(gross) |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | pnl_rs(gross) |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | pnl_rs(gross) |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | pnl_rs(gross) |
| 2026-12-22 | 12 | -17,699.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 6 | -16,774.95 | +8,273.40 | net_rs |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | net_rs |
| 2026-12-28 | 3 | +1,448.02 | +1,448.02 | net_rs |

### 2026-12-28 Trades (3 closes, day close `+1,448.02`, closed peak `+1,448.02`, metric `net_rs`)
- 09:21:00→09:31:36 `NIFTY|OPT|2026-12-29|25300|PE` 122.81→123.45 | peak `+12.80 pts (+10.4%)` worst `-12.75` | `COUNCIL BE_LOCK` | **+221.98**
- 10:02:01→10:14:55 `NIFTY|OPT|2026-12-29|25250|PE` 101.32→81.60 | peak `+6.00 pts (+5.9%)` worst `-17.950000000000003` | `COUNCIL SL` | **-19,468.24**
- 10:19:47→11:09:41 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→173.20 | peak `+55.65 pts (+40.5%)` worst `-6.599999999999994` | `LOCK (172.90 fell 10.1 % from best 192.30; armed +18 % at 10:43:37)` | **+20,694.28**
