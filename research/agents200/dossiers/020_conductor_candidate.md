# Agent 020 Evidence Dossier — `conductor_candidate`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Candidate pool
- **Code pointer**: `apex/engine/conductor.py shadow_members and active_entries`
- **Exact mechanic (Doc 209/choices)**: The candidate constructs the proposed pool with activation decisions cleared and a fixed as-of input. Policy tag candidate.
- **Prior candidate hypothesis (treat as unverified)**: Attribute candidate differences to one changed membership row at a time, retaining the original order of all unchanged members. | Risk: A membership change can alter later slot availability. | Check: Reject each row that loses net after displacement or has no independent trigger.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `119 of 204`, losing days `19 of 26`, avg `+0.43`, ex-best2 `-0.39`, cause: Frozen 16 Nov plan; one day (+503 %) carries it, prior label: `Retire: safe now`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +532,899.89 | +643,240.00 | +110,340.11 | +11,842.22 | -2,754.84 | 17/26/2 | +90,991.76 | -203,430.53 | 358 (187/171/0, 47.8%) | 31 | 142/265 | 2026-11-17 (+282,183.03) / 2026-11-23 (-80,108.03) |
| Early 22d (≤20 Nov) | 22 | +733,597.04 | +795,242.50 | +61,645.46 | +33,345.32 | +93.34 | 11/11/0 | +291,688.91 | -45,453.85 | 188 (116/72/0, 38.3%) | 17 | 61/158 | 2026-11-17 (+282,183.03) / 2026-11-04 (-16,516.00) |
| Later 23d (≥23 Nov) | 23 | -200,697.15 | -152,002.50 | +48,694.65 | -8,725.96 | -8,871.21 | 6/15/2 | -299,654.42 | -203,430.53 | 170 (71/99/0, 58.2%) | 14 | 81/107 | 2026-11-25 (+56,582.66) / 2026-11-23 (-80,108.03) |
| 21–24 Dec | 4 | -119,655.75 | -116,623.00 | +3,032.75 | -29,913.94 | -21,162.67 | 0/3/1 | -105,065.51 | -119,655.75 | 20 (5/15/0, 75.0%) | 1 | 15/5 | 2026-12-23 (+0.00) / 2026-12-22 (-77,330.42) |
| Strict whole | 32 | +160,157.65 | +233,652.25 | +73,494.60 | +5,004.93 | -4,703.35 | 10/20/2 | -211,774.53 | -162,167.90 | 247 (121/126/0, 51.0%) | 19 | 110/165 | 2026-11-17 (+282,183.03) / 2026-11-23 (-80,108.03) |
- Defective 19 Oct (excluded above): `+178,826.22`, closes `17`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'touch/sweep': 71, 'sweep/sweep': 142, 'touch/touch': 49, 'sweep/touch': 96}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+643,240.00` → after-fee `+532,899.89` (fees `+110,340.11`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+11,842.22` vs `conductor` `+6,973.86`, vs `futures_only` `+8,751.04`, vs `random_entry` `+15,709.29`
- Daily Pearson corr: vs `conductor` `-0.043`, vs `futures_only` `-0.056`, vs `random_entry` `-0.161`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `st15_c20_9y` (72.9%, 263/358 vs 266), `ts_c20_9y` (72.5%, 263/358 vs 268), `c20_9v` (71.8%, 267/358 vs 281), `c20_9x` (71.7%, 266/358 vs 279), `RAW` (71.7%, 266/358 vs 279), `conductor_v1` (71.3%, 271/358 vs 293)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | 73 | 21.9% | -165,130.51 | -2,262.06 | +19,244.51 |
| `COUNCIL BE_LOCK` | 56 | 98.2% | +202,206.40 | +3,610.83 | +19,729.60 |
| `COUNCIL SL` | 54 | 0.0% | -956,388.49 | -17,710.90 | +15,503.74 |
| `COUNCIL STALL_LOCK` | 40 | 100.0% | +232,701.47 | +5,817.54 | +11,409.28 |
| `COUNCIL STALL` | 32 | 37.5% | -23,709.50 | -740.92 | +9,393.25 |
| `TRAIL` | 17 | 11.8% | -102,955.76 | -6,056.22 | +5,215.26 |
| `COUNCIL TIME` | 13 | 100.0% | +392,540.47 | +30,195.42 | +5,685.28 |
| `TAKEOVER by st15_c20_9y` | 7 | 85.7% | +29,666.49 | +4,238.07 | +1,852.01 |
| `COUNCIL PREM_TRAIL` | 6 | 100.0% | +408,514.98 | +68,085.83 | +2,587.27 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 5 | 0.0% | -56,470.30 | -11,294.06 | +1,360.05 |
| `COUNCIL GIVEBACK` | 5 | 100.0% | +232,169.05 | +46,433.81 | +1,980.45 |
| `STOP (premium -10.0 %, hard stop -10 %)` | 3 | 0.0% | -34,098.02 | -11,366.01 | +935.02 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 36 | 114 | 62/52 | +377,256.42 | +132,330.22 | 12 | +232,217.75 |
| `UNCERTAIN` | 28 | 73 | 35/38 | -10,065.89 | -45,094.44 | 5 | +34,809.94 |
| `COMPRESSION` | 28 | 71 | 36/35 | +13,131.46 | -63,596.03 | 3 | -148,007.25 |
| `RANGE` | 29 | 52 | 30/22 | -27,365.40 | -71,399.12 | 6 | +10,447.13 |
| `WARMING` | 18 | 28 | 19/9 | +247,553.64 | +132,936.06 | 4 | +86,990.20 |
| `BREAKOUT` | 5 | 11 | 3/8 | -54,199.15 | -101,915.87 | 1 | -45,783.01 |
| `EXHAUSTION` | 6 | 9 | 2/7 | -13,411.19 | -19,843.47 | 0 | -10,517.11 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 175t, 55%W, +391,865.77, `PE`: 183t, 50%W, +141,034.12
- **Month**: `2026-10`: 74t, 62%W, +224,335.07 (fees +24,075.43), `2026-11`: 162t, 54%W, +469,620.74 (fees +48,884.26), `2026-12`: 122t, 44%W, -161,055.92 (fees +37,380.42)
- **Entry IST**: `09:15-09:44`: 31t, 65%W, +156,110.93, `09:45-10:29`: 56t, 39%W, -18,610.86, `10:30-11:59`: 99t, 57%W, +112,856.93, `12:00-13:59`: 125t, 57%W, +491,174.65, `14:00-14:59`: 47t, 38%W, -208,631.76
- **Hold sec**: `<30s`: 13t, 38%W, -44,662.63, `30-119s`: 44t, 18%W, -442,029.33, `120-599s`: 170t, 51%W, -128,251.07, `600-1799s`: 123t, 65%W, +964,404.35, `>=1800s`: 8t, 100%W, +183,438.57

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-11-17 `25450PE` 308.0s `COUNCIL PREM_TRAIL` `+108,351.13`; 2026-11-17 `25400CE` 900.0s `COUNCIL TIME` `+100,809.50`; 2026-11-17 `25350CE` 900.0s `COUNCIL TIME` `+93,628.88`; 2026-12-08 `26150PE` 754.0s `COUNCIL PREM_TRAIL` `+93,443.62`; 2026-10-26 `22450CE` 705.0s `COUNCIL FWD_TRAIL` `+82,349.56`
**Losers**: 2026-11-17 `25450CE` 390.0s `COUNCIL SL` `-83,798.74`; 2026-12-08 `26050PE` 42.0s `COUNCIL SL` `-42,860.12`; 2026-12-01 `25900PE` 81.0s `COUNCIL SL` `-40,389.48`; 2026-11-09 `24900CE` 194.0s `COUNCIL SL` `-40,241.56`; 2026-12-08 `26050PE` 315.0s `COUNCIL SL` `-35,288.27`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +532,899.89 | +356,570.84 | -176,329.05 | 13 | 0 | 1/0 | -174,539.74 | -17,727.16 | -158,601.89 | 0/0 | -191,409.91 |
| `failed_followthrough` | early | 22 | +733,597.04 | +506,439.17 | -227,157.87 | 11 | 0 | 1/0 | -223,198.30 | -67,843.23 | -159,314.64 | 0/0 | -238,449.49 |
| `failed_followthrough` | later | 23 | -200,697.15 | -149,868.33 | +50,828.82 | 2 | 0 | 0/0 | +48,658.56 | +50,116.07 | +712.75 | 0/0 | +35,747.96 |
| `failed_followthrough` | strict | 32 | +160,157.65 | +64,958.88 | -95,198.77 | 9 | 1 | 0/0 | -94,665.67 | +2,095.44 | -97,294.21 | 0/0 | -110,279.63 |
| `failed_thrust` | all | 45 | +532,899.89 | +562,437.49 | +29,537.60 | -16 | -6 | 1/0 | +45,752.46 | +61,280.01 | -31,742.41 | 16/12 | +14,947.36 |
| `failed_thrust` | early | 22 | +733,597.04 | +740,353.48 | +6,756.44 | -9 | -3 | 1/0 | +16,292.06 | +39,483.65 | -32,727.21 | 9/8 | -7,675.04 |
| `failed_thrust` | later | 23 | -200,697.15 | -177,915.99 | +22,781.16 | -7 | -3 | 0/0 | +29,460.40 | +21,796.36 | +984.80 | 7/4 | +8,190.92 |
| `failed_thrust` | strict | 32 | +160,157.65 | +193,214.14 | +33,056.49 | -11 | -4 | 0/0 | +43,496.93 | +32,678.23 | +378.26 | 11/9 | +20,162.09 |
| `premium_refusal` | all | 45 | +532,899.89 | +527,673.15 | -5,226.74 | 0 | 0 | 0/0 | -4,294.90 | -4,497.38 | -729.36 | 0/1 | -5,226.74 |
| `premium_refusal` | early | 22 | +733,597.04 | +728,370.30 | -5,226.74 | 0 | 0 | 0/0 | -4,294.90 | -4,497.38 | -729.36 | 0/1 | -5,226.74 |
| `premium_refusal` | later | 23 | -200,697.15 | -200,697.15 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +160,157.65 | +154,930.91 | -5,226.74 | 0 | 0 | 0/0 | -4,294.90 | -4,497.38 | -729.36 | 0/1 | -5,226.74 |
| `spread_toll` | all | 45 | +532,899.89 | +532,899.89 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +733,597.04 | +733,597.04 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -200,697.15 | -200,697.15 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +160,157.65 | +160,157.65 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +532,899.89 | +581,594.61 | +48,694.72 | -26 | -6 | 2/0 | +75,064.54 | +27,513.57 | +21,181.15 | 26/28 | +28,093.18 |
| `trend_conflict` | early | 22 | +733,597.04 | +779,568.36 | +45,971.32 | -17 | -3 | 2/0 | +62,266.82 | +26,787.38 | +19,183.94 | 17/17 | +25,369.78 |
| `trend_conflict` | later | 23 | -200,697.15 | -197,973.75 | +2,723.40 | -9 | -3 | 0/0 | +12,797.72 | +726.19 | +1,997.21 | 9/11 | -11,844.49 |
| `trend_conflict` | strict | 32 | +160,157.65 | +208,469.75 | +48,312.10 | -18 | -6 | 0/0 | +66,642.61 | +30,769.13 | +17,542.97 | 18/21 | +33,744.21 |
| `unconfirmed_recovery` | all | 45 | +532,899.89 | +331,874.30 | -201,025.59 | -25 | -1 | 4/0 | -163,707.90 | -223,731.89 | +22,706.30 | 25/43 | -221,475.69 |
| `unconfirmed_recovery` | early | 22 | +733,597.04 | +572,181.13 | -161,415.91 | -16 | -2 | 2/0 | -135,712.15 | -176,533.87 | +15,117.96 | 16/29 | -181,866.01 |
| `unconfirmed_recovery` | later | 23 | -200,697.15 | -240,306.83 | -39,609.68 | -9 | 1 | 2/0 | -27,995.75 | -47,198.02 | +7,588.34 | 9/14 | -53,722.27 |
| `unconfirmed_recovery` | strict | 32 | +160,157.65 | +113,323.41 | -46,834.24 | -17 | -1 | 2/0 | -26,269.96 | -75,627.98 | +28,793.74 | 17/24 | -67,284.34 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `127` across `17` active days
- Trades with positive `peak_pts > 0` that ended negative: **`64`** (of which `≥+5%`: **`26`**, `≥+10%`: **`5`**, `≥+15%`: **`2`**)
- Closed daily balance went `>0` then ended `<0`: **`5`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | +12,922.00 | +20,702.50 | pnl_rs(gross) |
| 2026-12-17 | 3 | +214.50 | +4,784.00 | pnl_rs(gross) |
| 2026-12-18 | 3 | -2,037.75 | +4,153.50 | pnl_rs(gross) |
| 2026-12-21 | 2 | -27,924.00 | +0.00 | pnl_rs(gross) |
| 2026-12-22 | 16 | -65,305.50 | +0.00 | pnl_rs(gross) |
| 2026-12-23 | 0 | +0.00 | +0.00 | pnl_rs(gross) |
| 2026-12-24 | 1 | -14,590.24 | +0.00 | net_rs |
| 2026-12-28 | 0 | +0.00 | +0.00 | pnl_rs(gross) |

### 2026-12-28 Trades (0 closes, day close `+0.00`, closed peak `+0.00`, metric `pnl_rs(gross)`)
