# Agent 044 Evidence Dossier — `conductor_pf`

- **Cluster**: `02_conductor_and_summit`
- **Family**: Pair profit floor
- **Code pointer**: `apex/engine/conductor.py PairConductor._own_exit`
- **Exact mechanic (Doc 209/choices)**: The position can arm on a 10% observed peak. A full-size visible bid at the 3% line or lower can then trigger sale. Policy tag pf.
- **Prior candidate hypothesis (treat as unverified)**: Use the funded entry and executable net gain for both arming and the floor, keeping the same 10% and 3% thresholds. | Risk: Some isolated peak prints will never arm the new floor. | Check: Reject if armed-to-loss conversions fail to fall or matched runner profits decline more than total savings.
- **Doc 207/210 selected rule**: `NONE` — verdict: `no candidate qualified`
- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `2 of 4`, losing days `0 of 1`, avg `+0.33`, ex-best2 `-6.07`, cause: sells winners early, prior label: `Keep (checker: one live day only)`

## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`account_after_fees`)

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|
| All 45d | 45 | +162,261.60 | +208,858.00 | +46,596.40 | +3,605.81 | +1,714.38 | 25/19/1 | +61,362.23 | -133,102.15 | 169 (97/72/0, 42.6%) | 6 | 53/165 | 2026-10-23 (+56,370.48) / 2026-12-22 (-25,532.32) |
| Early 22d (≤20 Nov) | 22 | +207,207.82 | +231,991.50 | +24,783.68 | +9,418.54 | +6,254.81 | 15/7/0 | +106,308.45 | -21,084.16 | 87 (52/35/0, 40.2%) | 5 | 22/94 | 2026-10-23 (+56,370.48) / 2026-11-03 (-18,888.62) |
| Later 23d (≥23 Nov) | 23 | -44,946.22 | -23,133.50 | +21,812.72 | -1,954.18 | -847.60 | 10/12/1 | -96,613.27 | -133,102.15 | 82 (45/37/0, 45.1%) | 1 | 31/71 | 2026-11-25 (+32,366.57) / 2026-12-22 (-25,532.32) |
| 21–24 Dec | 4 | -31,010.50 | -26,045.50 | +4,965.00 | -7,752.62 | -3,433.18 | 1/3/0 | -31,551.07 | -32,398.67 | 19 (10/9/0, 47.4%) | 0 | 10/11 | 2026-12-21 (+1,388.17) / 2026-12-22 (-25,532.32) |
| Strict whole | 32 | +58,040.62 | +89,124.75 | +31,084.13 | +1,813.77 | +1,551.28 | 17/14/1 | -18,854.84 | -113,457.06 | 115 (64/51/0, 44.3%) | 5 | 41/105 | 2026-11-20 (+44,528.89) / 2026-12-22 (-25,532.32) |
- Defective 19 Oct (excluded above): `+19,083.36`, closes `4`
- Stale exits: `0`, gap trades: `0`; fill-basis counts: `{'touch/sweep': 50, 'sweep/sweep': 53, 'touch/touch': 49, 'sweep/touch': 17}` (pnl mode: `['net']`)
- Gross vs after-fee total (all valid non-defect fills): gross `+208,858.00` → after-fee `+162,261.60` (fees `+46,596.40`)

## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)
- Reference 45d avg/day: `conductor` `+4,868.36` (account after fees), `futures_only` `+3,091.18` (rule after fees), `random_entry` `-3,867.07` (rule after fees)
- This book avg/day `+3,605.81` vs `conductor` `-1,262.55`, vs `futures_only` `+514.63`, vs `random_entry` `+7,472.88`
- Daily Pearson corr: vs `conductor` `0.899`, vs `futures_only` `0.104`, vs `random_entry` `-0.147`
- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): `conductor` (98.8%, 167/169 vs 167), `conductor_pl` (89.5%, 153/169 vs 155), `conductor_pp` (88.8%, 150/169 vs 150), `apex_edge` (71.3%, 122/169 vs 124), `edge_gate_trail` (63.5%, 115/169 vs 127), `edge_gate_only` (59.7%, 108/169 vs 120)

## 2b. Full-Engine Account Table (Doc 205/208, 45 non-defect days)
- Net: `+162,261.60`, Trades: `169` (`97W/72L`), Fees: `+46,596.40`, ≥20%: `6`
- Total `surrenderedFromPositivePeak` across all days: `+0.00` (0 days gave back from positive booked peak)

## 3. Trade-Level Forensics (45d non-defect valid fills)
### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `FLOOR (+3 % after +10 %)` | 41 | 97.6% | +72,947.97 | +1,779.22 | +11,334.28 |
| `TIME (max hold 30 min)` | 17 | 47.1% | +24,116.18 | +1,418.60 | +4,695.07 |
| `STOP (premium -10.1 %)` | 8 | 0.0% | -88,633.78 | -11,079.22 | +2,213.03 |
| `STOP (premium -10.1 %, hard stop -10 %)` | 7 | 0.0% | -63,570.38 | -9,081.48 | +1,716.38 |
| `STOP (premium -10.2 %)` | 6 | 0.0% | -63,251.47 | -10,541.91 | +1,511.22 |
| `STOP (premium -10.0 %)` | 5 | 0.0% | -53,401.97 | -10,680.39 | +1,333.72 |
| `TARGET (premium +20.1 %)` | 5 | 100.0% | +91,794.24 | +18,358.85 | +1,597.76 |
| `STOP (premium -10.3 %)` | 5 | 0.0% | -50,362.07 | -10,072.41 | +1,303.32 |
| `STOP (premium -10.4 %)` | 4 | 0.0% | -44,094.50 | -11,023.62 | +983.25 |
| `TARGET (premium +20.2 %)` | 3 | 100.0% | +51,092.37 | +17,030.79 | +888.13 |
| `STOP (premium -10.5 %)` | 3 | 0.0% | -28,643.43 | -9,547.81 | +716.18 |
| `STOP (premium -10.7 %)` | 3 | 0.0% | -31,865.70 | -10,621.90 | +798.95 |

### Regimes (from `results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 34 | 66 | 34/32 | +9,520.59 | -15,137.02 | 2 | -2,465.03 |
| `COMPRESSION` | 24 | 34 | 22/12 | +88,779.51 | +61,625.18 | 2 | +49,174.30 |
| `UNCERTAIN` | 14 | 22 | 16/6 | +114,987.16 | +92,855.11 | 1 | +64,853.77 |
| `RANGE` | 16 | 20 | 8/12 | -45,440.31 | -59,658.68 | 0 | -21,703.87 |
| `WARMING` | 11 | 13 | 10/3 | +4,041.71 | -12,434.53 | 0 | -22,365.63 |
| `EXHAUSTION` | 10 | 10 | 5/5 | -6,330.57 | -23,394.20 | 1 | -6,156.43 |
| `BREAKOUT` | 4 | 4 | 2/2 | -3,309.46 | -16,387.20 | 0 | -3,309.46 |

### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration
- **Side**: `CE`: 75t, 57%W, +179,477.89, `PE`: 94t, 57%W, -17,216.29
- **Month**: `2026-10`: 45t, 60%W, +113,345.75 (fees +13,154.00), `2026-11`: 59t, 64%W, +147,294.39 (fees +16,304.11), `2026-12`: 65t, 49%W, -98,378.54 (fees +17,138.29)
- **Entry IST**: `09:15-09:44`: 41t, 56%W, +13,481.69, `09:45-10:29`: 50t, 52%W, +14,489.88, `10:30-11:59`: 33t, 55%W, +6,431.48, `12:00-13:59`: 32t, 69%W, +119,168.80, `14:00-14:59`: 13t, 62%W, +8,689.75
- **Hold sec**: `<30s`: 2t, 50%W, -11,062.24, `30-119s`: 24t, 33%W, -72,311.49, `120-599s`: 59t, 54%W, +24,555.89, `600-1799s`: 61t, 74%W, +164,214.63, `>=1800s`: 23t, 48%W, +56,864.81

### Top 5 Winners / Top 5 Losers (45d)
**Winners**: 2026-10-30 `22950CE` 2716.4s `BOOK at 23100 23100.0 (locked +18 % at 11:48:32)` `+31,569.41`; 2026-10-23 `22450CE` 521.5s `TARGET (premium +20.1 %)` `+24,481.04`; 2026-11-20 `25450CE` 1071.2s `TARGET (premium +20.3 %)` `+21,667.15`; 2026-10-23 `22850PE` 168.7s `TARGET (premium +21.0 %)` `+21,187.23`; 2026-10-23 `22700PE` 249.5s `BOOK at PDL 22555.1` `+20,727.41`
**Losers**: 2026-10-23 `22550PE` 406.1s `STOP (premium -10.1 %)` `-16,942.77`; 2026-10-23 `22450CE` 1715.6s `STOP (premium -11.1 %)` `-16,275.04`; 2026-11-17 `25300CE` 59.5s `STOP (premium -11.5 %, hard stop -10 %)` `-13,802.46`; 2026-12-03 `25700PE` 137.6s `STOP (premium -10.7 %)` `-13,365.77`; 2026-12-08 `26050PE` 17.8s `STOP (premium -10.4 %)` `-12,935.21`

## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)
| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| `failed_followthrough` | all | 45 | +162,248.63 | +168,436.18 | +6,187.55 | 6 | -1 | 0/0 | +5,901.71 | +2,273.86 | +3,913.69 | 0/0 | -10,542.30 |
| `failed_followthrough` | early | 22 | +207,207.82 | +226,610.09 | +19,402.27 | 2 | 0 | 0/0 | +19,007.21 | +10,892.53 | +8,509.74 | 0/0 | +2,672.42 |
| `failed_followthrough` | later | 23 | -44,959.19 | -58,173.91 | -13,214.72 | 4 | -1 | 0/0 | -13,105.50 | -8,618.67 | -4,596.05 | 0/0 | -20,613.74 |
| `failed_followthrough` | strict | 32 | +58,027.65 | +47,115.32 | -10,912.33 | 5 | 0 | 0/0 | -10,851.38 | -10,743.35 | -168.98 | 0/0 | -22,641.10 |
| `failed_thrust` | all | 45 | +162,248.63 | +156,820.45 | -5,428.18 | -12 | 1 | 1/0 | +8,041.12 | -13,036.13 | +7,607.95 | 12/16 | -32,623.18 |
| `failed_thrust` | early | 22 | +207,207.82 | +200,257.83 | -6,949.99 | -8 | 2 | 1/0 | +2,154.72 | -15,619.81 | +8,669.82 | 8/10 | -34,144.99 |
| `failed_thrust` | later | 23 | -44,959.19 | -43,437.38 | +1,521.81 | -4 | -1 | 0/0 | +5,886.40 | +2,583.68 | -1,061.87 | 4/6 | -11,528.57 |
| `failed_thrust` | strict | 32 | +58,027.65 | +18,211.61 | -39,816.04 | -6 | 2 | 1/0 | -31,307.64 | -41,169.18 | +1,353.14 | 6/12 | -50,404.13 |
| `premium_refusal` | all | 45 | +162,248.63 | +137,767.59 | -24,481.04 | 0 | 0 | 0/0 | -23,766.70 | -24,481.04 | +0.00 | 0/1 | -24,481.04 |
| `premium_refusal` | early | 22 | +207,207.82 | +182,726.78 | -24,481.04 | 0 | 0 | 0/0 | -23,766.70 | -24,481.04 | +0.00 | 0/1 | -24,481.04 |
| `premium_refusal` | later | 23 | -44,959.19 | -44,959.19 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `premium_refusal` | strict | 32 | +58,027.65 | +58,027.65 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | all | 45 | +162,248.63 | +162,248.63 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | early | 22 | +207,207.82 | +207,207.82 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | later | 23 | -44,959.19 | -44,959.19 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `spread_toll` | strict | 32 | +58,027.65 | +58,027.65 | +0.00 | 0 | 0 | 0/0 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 |
| `trend_conflict` | all | 45 | +162,248.63 | +203,947.98 | +41,699.35 | -24 | 0 | 1/0 | +62,225.61 | +36,200.54 | +5,498.81 | 24/21 | +20,549.34 |
| `trend_conflict` | early | 22 | +207,207.82 | +226,557.01 | +19,349.19 | -11 | 1 | 1/0 | +29,439.23 | +12,485.14 | +6,864.05 | 11/11 | +4,942.55 |
| `trend_conflict` | later | 23 | -44,959.19 | -22,609.03 | +22,350.16 | -13 | -1 | 0/0 | +32,786.38 | +23,715.40 | -1,365.24 | 13/10 | +1,200.15 |
| `trend_conflict` | strict | 32 | +58,027.65 | +63,275.29 | +5,247.64 | -16 | 0 | 1/0 | +18,547.20 | +600.99 | +4,646.65 | 16/14 | -15,902.37 |
| `unconfirmed_recovery` | all | 45 | +162,248.63 | +155,002.19 | -7,246.44 | -31 | -4 | 1/0 | +22,820.87 | -7,090.23 | -156.21 | 31/32 | -33,403.65 |
| `unconfirmed_recovery` | early | 22 | +207,207.82 | +177,610.05 | -29,597.77 | -16 | -2 | 1/0 | -11,533.39 | -32,327.60 | +2,729.83 | 16/21 | -55,754.98 |
| `unconfirmed_recovery` | later | 23 | -44,959.19 | -22,607.86 | +22,351.33 | -15 | -2 | 0/0 | +34,354.26 | +25,237.37 | -2,886.04 | 15/11 | +4,676.56 |
| `unconfirmed_recovery` | strict | 32 | +58,027.65 | +78,989.91 | +20,962.26 | -23 | -4 | 1/0 | +39,573.06 | +22,284.22 | -1,321.96 | 23/17 | -5,194.95 |

## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)
- Dec trades recorded: `8` across `2` active days
- Trades with positive `peak_pts > 0` that ended negative: **`5`** (of which `≥+5%`: **`2`**, `≥+10%`: **`1`**, `≥+15%`: **`1`**)
- Closed daily balance went `>0` then ended `<0`: **`0`** Dec days

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-24 | 4 | +216.44 | +13,353.80 | net_rs |
| 2026-12-28 | 4 | -22,160.44 | +0.00 | net_rs |

### 2026-12-28 Trades (4 closes, day close `-22,160.44`, closed peak `+0.00`, metric `net_rs`)
- 09:45:32→09:52:21 `NIFTY|OPT|2026-12-29|25350|PE` 124.45→124.43 | peak `+23.05 pts (+18.5%)` worst `-2.3999999999999915` | `FLOOR (+3 % after +10 %)` | **-293.56**
- 10:05:26→10:09:23 `NIFTY|OPT|2026-12-29|25300|PE` 137.60→123.25 | peak `+1.85 pts (+1.3%)` worst `-13.950000000000003` | `STOP (premium -10.5 %, hard stop -10 %)` | **-10,521.01**
- 10:14:54→10:15:59 `NIFTY|OPT|2026-12-29|25300|PE` 113.05→98.30 | peak `+0.55 pts (+0.5%)` worst `-11.650000000000006` | `STOP (premium -10.7 %)` | **-11,739.17**
- 10:19:47→10:22:01 `NIFTY|OPT|2026-12-29|25250|CE` 137.35→138.53 | peak `+19.45 pts (+14.2%)` worst `-0.6500000000000057` | `FLOOR (+3 % after +10 %)` | **+393.30**
