<!-- Agent 029 | target=conductor_f6 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:10 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` | Overfitting Risk: `HIGH`)**

`conductor_f6` adds no net value over the live `conductor` pool (`-246.50/day`), shares **87.8% exact-entry overlap** (`424/482`) with five sibling `conductor_*` accounts, depends entirely on two outlier sessions (`ex-best-2 = -139,986.00`), fails strict whole-lot execution (`-89,262.64` net on `+4,647.50` gross), and collapses in the second half (`-318,643.13` over Later 23d; `-303,088.88` in Dec). Consistent with Doc 192 §9 (`Retire: safe now`), `conductor_f6` should be retired rather than tuned in production.

| Metric | 45d Replay Value | Diagnostic Implication |
|---|---:|---|
| Net P&L (after fees) | **+207,983.47** | +349,414.00 gross minus +141,430.53 fees (40.5% fee drag) |
| Avg / Median Day | **+4,621.85 / -4,818.76** | Negative median; 19 green vs 25 red, 1 idle |
| Ex-Best-2 Net / Max DD | **-139,986.00 / -356,488.49** | Zero edge outside top 2 days; DD = 1.71× total net |
| Early 22d vs Later 23d | **+526,626.60 vs -318,643.13** | `-845,269.73` collapse (`-37,791.62/day` swing) |
| Strict Whole (32d) | **-89,262.64** | `+4,647.50` gross wiped out by `+93,910.14` fees |
| vs `conductor` / `futures_only` | **-246.50 / +1,530.68 /day** | Actively degrades live `conductor` (`+4,868.36/day`) |
| Fill Basis (`sweep/sweep` vs `touch`-involved) | **184 / 298** (482 total) | Only 38.2% pure sweep; 61.8% rely on ≥1 `touch` leg |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py` (`SHADOW_FILLERS["f6"]` at L1427; `shadow_members` at L1733–1736), `conductor_f6` starts from the live `conductor` pool (`ms`) and appends `n02_relax` as a tier-2 shadow filler (`tier: 2`, `standing: "low"`, `bench: True`, `shadow: True`) gated behind rule **`R-031`** (`# the relaxation fade, only from 13:30`). Per `shadow_members` (L1651–1657), tier-2 fillers only trade while the account is flat and yield priority to tier-1 main-family books (`all(m.get("book") != b for m in ms)`).

- **Prior candidate hypothesis (unverified):** Replace `R-031`'s arbitrary `13:30` clock cutoff with decay in the signed displacement estimate plus a current executable counter-leg bid. **Risk:** A renewed impact burst strands the fade. **Check:** Reject if newly eligible decay events add no net after slot takeover/release.
- **Doc 192 §9 baseline (30-session sweep, 12 Nov–24 Dec):** `n02_relax` lost `163 of 281` trades, `17 of 27` losing days, avg `-0.04`, ex-best-2 `-0.64`, earning only **`0.11%` before costs** (`Retire: safe now`).

---

## 3. 45-Day Replay Stability

*(Excludes defective 19 Oct: `+198,874.67`, 16 closes; ₹1,00,000 reset/day; `account_after_fees`; stale exits `1`, gap trades `0`.)*

| Window | Days | Net ₹ | Gross ₹ | Fees ₹ | Avg/d ₹ | Med/d ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Closes (W/L, Loss%) | ≥20% | Best / Worst Day |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|
| **All 45d** | 45 | +207,983.47 | +349,414.00 | +141,430.53 | +4,621.85 | -4,818.76 | 19/25/1 | -139,986.00 | -356,488.49 | 482 (248/234, 48.5%) | 30 | `11-17` (+220,654) / `12-22` (-77,573) |
| **Early 22d** | 22 | +526,626.60 | +605,439.25 | +78,812.65 | +23,937.57 | +5,165.03 | 13/9/0 | +178,657.13 | -42,989.92 | 248 (144/104, 41.9%) | 16 | `11-17` (+220,654) / `11-03` (-33,980) |
| **Later 23d** | 23 | -318,643.13 | -256,025.25 | +62,617.88 | -13,854.05 | -13,712.51 | 6/16/1 | -389,572.44 | -356,488.49 | 234 (104/130, 55.6%) | 14 | `11-26` (+35,557) / `12-22` (-77,573) |
| **21–24 Dec** | 4 | -108,964.86 | -101,188.75 | +7,776.11 | -27,241.22 | -24,450.72 | 1/3/0 | -106,175.24 | -126,474.44 | 39 (15/24, 61.5%) | 2 | `12-24` (+17,510) / `12-22` (-77,573) |
| **Strict whole** | 32 | -89,262.64 | +4,647.50 | +93,910.14 | -2,789.46 | -9,553.76 | 9/22/1 | -351,964.80 | -333,819.94 | 337 (163/174, 51.6%) | 21 | `11-17` (+220,654) / `12-22` (-77,573) |

- **Stability failure:** Top 2 days supply `+347,969.47` (`167.3%` of total net). In **Later 23d**, gross P&L itself turns `-256,025.25` as loss rate jumps from `41.9%` to `55.6%` (`61.5%` in 21–24 Dec).
- **Slippage & fees:** Fill-basis counts are `sweep/sweep: 184`, `sweep/touch: 105`, `touch/sweep: 87`, `touch/touch: 106` (dossier summary `Sweep/Touch: 184/404`). Over half of fills rely on optimistic `touch` execution, yet fees (`+141,430.53`) still consume 40.5% of gross—and **2,020%** of gross (`+93,910.14` vs `+4,647.50`) in Strict whole-lot mode.

---

## 4. Trade-Level Forensics

### Exit Reasons (Top 12 buckets covering 383 of 482 closes)
| Exit Reason | N | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL SL` | 57 | 0.0% | **-1,045,378.58** | -18,339.98 | +17,026.58 |
| `COUNCIL FWD_TRAIL` | 82 | 17.1% | **-381,848.91** | -4,656.69 | +21,180.16 |
| `STOP` / `STOP (-10.0% / -10.2%)` | 31 | 0.0% | **-182,592.66** | -5,890.09 | +8,321.16 |
| `COUNCIL STALL` | 27 | 44.4% | -11,441.27 | -423.75 | +7,034.27 |
| `COUNCIL TP` | 10 | 100.0% | **+596,378.05** | +59,637.80 | +3,987.95 |
| `COUNCIL TIME` | 12 | 100.0% | **+337,198.92** | +28,099.91 | +4,961.08 |
| `COUNCIL STALL_LOCK` | 49 | 100.0% | +300,842.03 | +6,139.63 | +14,069.97 |
| `COUNCIL BE_LOCK` | 58 | 98.3% | +207,708.54 | +3,581.18 | +20,090.46 |
| `TARGET` / `TIME (30m)` | 57 | 77.2% | +100,056.66 | +1,755.38 | +16,472.09 |

Just `22` trades (`COUNCIL TP` + `COUNCIL TIME`) earn `+933,576.97`, barely masking `-1,427,227.49` destroyed by `COUNCIL SL` + `COUNCIL FWD_TRAIL`.

### Regimes (`results_shadow_regimes.csv`)
| Regime | Days | Trades | W/L | Net ₹ | Ex-Best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 41 | 145 | 76/69 | +207,999.93 | +15,041.84 | 10 | **+121,715.71** |
| `WARMING` | 28 | 49 | 29/20 | +200,888.06 | +87,345.13 | 3 | **+59,361.64** |
| `COMPRESSION` | 35 | 81 | 43/38 | +25,243.70 | -71,340.57 | 4 | **-154,506.21** |
| `RANGE` | 36 | 84 | 44/40 | +8,694.62 | -70,527.87 | 7 | -14,605.77 |
| `UNCERTAIN` | 28 | 80 | 36/44 | **-115,414.34** | -150,102.16 | 4 | -56,391.81 |
| `BREAKOUT` | 15 | 19 | 9/10 | **-112,137.94** | -149,549.65 | 1 | -45,644.50 |
| `EXHAUSTION` | 11 | 17 | 6/11 | -22,314.36 | -39,377.99 | 1 | -14,215.50 |

- **CE vs PE:** Extreme directional skew — `CE`: 233t, 55%W, **`+317,976.72`** vs `PE`: 249t, 49%W, **`-109,993.25`**.
- **Monthly drift:** `2026-10` `+190,874.50` (98t, 59%W, fees `+33,008.25`) → `2026-11` `+320,197.85` (211t, 55%W, fees `+61,956.65`) → `2026-12` **`-303,088.88`** (173t, 43%W, fees `+46,465.63`).
- **Entry IST:** `09:15-09:44` `+249,515.00` (64t, 58%W); `09:45-10:29` `-76,989.87` (91t, 42%W); `10:30-11:59` `-121,898.10` (89t, 48%W); `12:00-13:59` `+417,905.30` (147t, 58%W); **`14:00-14:59` `-258,797.55` (84t, 49%W)**; `15:00+` `-1,751.31` (7t, 57%W). Notably, the `14:00-14:59` hour where `R-031` frees `n02_relax` is the worst time bucket.
- **Hold duration:** `<30s` `-27,759.05` (31t, 65%W); **`30-119s` `-492,605.70` (76t, 28%W)**; `120-599s` `-148,630.55` (187t, 50%W); `600-1799s` **`+778,452.15`** (151t, 60%W); `>=1800s` `+98,526.62` (37t, 65%W). Trades held `<600s` lose `-668,995.30` combined.
- **Top 5 Winners:** `10-27` 22700CE 686s `COUNCIL TP` `+92,933.46`; `11-17` 25450PE 270s `COUNCIL TP` `+82,162.68`; `11-17` 25400CE 900s `COUNCIL TIME` `+82,126.26`; `11-17` 25350CE 900s `COUNCIL TIME` `+75,200.63`; `12-08` 26150PE 626s `COUNCIL TP` `+75,031.45` (`+407,454.48` total).
- **Top 5 Losers (all `COUNCIL SL`):** `11-17` 25450CE 390s `-68,247.53`; `10-27` 22750PE 32s `-44,414.85`; `12-01` 25900PE 81s `-40,999.35`; `10-27` 22650PE 17s `-40,284.69`; `10-27` 22700CE 75s `-40,030.53` (`-233,976.95` total; 4 of 5 stopped out in `17–81s`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `19` active Dec days (`156` trades), **`78` trades (`50.0%`) reached `peak_pts > 0` before closing negative**: **`31`** hit `≥+5%`, **`7`** hit `≥+10%`, and **`3`** hit `≥+15%`. Six Dec days went from closed positive balance to negative close.

| Date | Trades | Close P&L ₹ | Closed Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 5 | -18,388.50 | +0.00 | `pnl_rs(gross)` |
| 2026-12-17 | 8 | -20,631.00 | +0.00 | `pnl_rs(gross)` |
| 2026-12-18 | 8 | +25,649.00 | +28,606.50 | `pnl_rs(gross)` |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | `pnl_rs(gross)` |
| 2026-12-22 | 22 | -60,726.25 | +0.00 | `pnl_rs(gross)` |
| 2026-12-23 | 7 | -24,563.98 | +8,273.40 | `net_rs` |
| 2026-12-24 | 6 | +12,058.77 | +29,737.73 | `net_rs` |
| 2026-12-28 | 4 | +17,191.11 | +17,191.11 | `net_rs` |

**Autopsy (including `2026-12-28` micro-record):**
1. **`<+18%` MFE dead-zone:** On `2026-12-28`, `10:02:01` `25250PE` peaked `+6.00 pts (+5.9%)` before reversing `-17.95 pts` into `COUNCIL SL` (`-22,062.04`), while `09:21:00` `25300PE` peaked `+12.80 pts (+10.4%)` and settled at `+221.98` (`COUNCIL BE_LOCK`). Because `LOCK` only arms at `+18%` (seen on `10:19:47` `25250CE`: armed at `+18%`, peaked `+40.5%`, locked `+10.1%` below best for `+22,998.89`), trades peaking `+5%` to `+15%` remain exposed to full `-18.3k` `COUNCIL SL` reversals.
2. **Broken `COUNCIL FWD_TRAIL`:** Exits `82` trades at `17.1%` win rate (`-381,848.91`), turning minor pullbacks into systematic realized losses.
3. **Intraday giveback:** `12-23` hit `+8,273.40` before closing `-24,563.98` (`-32,837.38` reversal); `12-24` surrendered `+17,678.96` from peak.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 44 valid days)

| Rule | All Δ ₹ (44d) | Early Δ ₹ (22d) | Later Δ ₹ (22d) | Strict Δ ₹ (31d) | Stress Δ ₹ | Lost/Add ≥20% | AvoidedL/RefusedW | ExBest Δ ₹ |
|---|---:|---:|---:|---:|---:|---|---|---:|
| `failed_thrust` | **+106,887.44** | **+53,815.17** | **+53,072.27** | **+60,419.06** | +122,851.59 | **0/0** | 22/14 | +80,159.06 |
| `trend_conflict` | +151,573.75 | +104,083.41 | +47,490.34 | +99,206.20 | +184,721.45 | **1/0** | 44/31 | +130,681.75 |
| `unconfirmed_recovery` | -80,912.51 | -82,981.23 | +2,068.72 | +12,986.81 | -28,809.68 | **2/0** | 49/59 | -106,594.35 |
| `failed_followthrough` | -96,037.31 | -96,724.07 | +686.76 | -83,385.14 | -94,569.26 | **1/0** | 0/0 | -118,607.99 |
| `premium_refusal` | -36,525.23 | -36,525.23 | +0.00 | -750.39 | -33,966.45 | 0/0 | 0/3 | -36,525.23 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0/0 | +0.00 |

- **`failed_thrust` is the ONLY rule** that improves Early (`+53.8k`), Later (`+53.1k`), and Strict (`+60.4k`) with **`0/0` ≥20% runners lost** and positive `Stress Δ` (`+122.9k` all; `+58.9k` later; `+72.0k` strict), proving it is not a `touch`-fill artifact.
- **`trend_conflict`** posts larger raw delta (`+151.6k`), but **kills 1 ≥20% runner** (Early/Strict) and halves in Later 22d.
- **`failed_followthrough`, `premium_refusal`, `unconfirmed_recovery`** are net destructive (`CashPath` slot disruption `-104.2k` on `failed_followthrough`; `49/59` adverse selectivity + 2 lost runners on `unconfirmed_recovery`). `spread_toll` never fired.
- **Crucial reality check:** Even *with* `failed_thrust`, Later 22d stays **`-280,594.66`** (`-333,666.93` → `-280,594.66`) and Strict 31d stays **`-43,867.38`**.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark comparison:** Base `conductor` `+4,868.36/day` vs `conductor_f6` `+4,621.85/day` (**`-246.50/day` drag**); `futures_only` `+3,091.18/day` (`+1,530.68/day`); `random_entry` `-3,867.07/day` (`+8,488.92/day`). Daily Pearson correlations: `0.412` (`conductor`), `0.188` (`futures_only`), `-0.166` (`random_entry`).
- **Clone overlap:** `conductor_f6` has **`87.8%` exact `(day, int_sec, key)` Jaccard overlap** (`424/482` vs `425`) with `conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, and `conductor_alt`, plus **`84.6%`** (`422/482` vs `439`) with `conductor_f8`. Only `58` entries distinguish it from the 424-trade core.
- **Overfitting risk (`HIGH`):** `R-031` uses an arbitrary `13:30` IST clock wall (`14:00-14:59` still loses `-258,797.55`), `404` total touch-side counts (`298` touch-involved trades) flatter gross returns, and the 45d net is dominated by `2026-11-17` (`+220,654.00`) plus Early-half regime luck.

---

## 8. Ranked Concrete Improvement Proposals

*(If `n02_relax` / `conductor_f6` is ever re-tested before retirement; no arbitrary time-of-day walls.)*

1. **Replace `R-031` clock wall with `failed_thrust` + structural displacement-decay/counter-bid gate + `BREAKOUT`/`UNCERTAIN` block:**
   - *Mechanism:* Remove `13:30` cutoff; require Doc 207/210 `failed_thrust` confirmation, measurable decay in signed displacement, and a live executable counter-leg bid, while blocking tier-2 `n02_relax` entries during `BREAKOUT` (`-112,138`) and `UNCERTAIN` (`-115,414`) regimes.
   - *Expected benefit:* Eliminates `-227,552` combined `BREAKOUT`/`UNCERTAIN` bleed and adds `+106,887` (`failed_thrust` verified across Early/Later/Strict).
   - *Runner & fee risk:* `failed_thrust` lost `0/0` ≥20% runners; structural regime/counter-bid filtering prevents chasing renewed impact bursts and avoids `n02_relax`'s sub-cost `0.11%` churn.
2. **Tiered early-MFE protection (`+8%` break-even / step-lock) & overhaul `COUNCIL FWD_TRAIL`:**
   - *Mechanism:* Arm fee-adjusted break-even at `+8%` MFE (bridging the `<+18%` dead-zone) and tighten/replace `COUNCIL FWD_TRAIL` (82 trades, `17.1%` win, `-381,848.91`) so it cannot trail below cost once MFE clears fee+spread (~`+3–4%`).
   - *Expected benefit:* Directly cuts Dec's `31` `≥+5%` peak-to-loss reversals (and `7` `≥+10%` reversals) plus `COUNCIL SL` hits like `2026-12-28` `25250PE` (`+5.9%` → `-22,062.04`).
   - *Runner & fee risk:* Moderate risk of clipping `20%` runners that dip back to flat before expanding (must verify `≥20%` count stays ≥90% of baseline); reduces net loss per stopped trade on strict sweep fills.
3. **Adverse-selection fast-cut for `30–119s` bleed & `PE`-side asymmetry audit:**
   - *Mechanism:* Require spread/depth-adjusted confirmation before `PE` fade/filler admission and enforce a structural thesis-invalidation exit (renewed counter-thrust / spot break) before full `-18.3k` `COUNCIL SL` hits in the `30–119s` window (`-492,605.70`, `28%` WR).
   - *Expected benefit:* Targets the single worst hold-duration bucket (`-492.6k`) and `PE` net drag (`-109,993.25` vs `CE` `+317,976.72`).
   - *Runner & fee risk:* Low runner risk (`28%` WR bucket rarely births `600–1799s` winners); reduces tail `COUNCIL SL` slippage on thin sweep books.

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

- **Recommendation:** **`RETIRE_CANDIDATE`**. `conductor_f6` destroys `-246.50/day` relative to live `conductor`, is an 87.8% clone of sibling shadow books, and exhibits severe out-of-sample decay (`-318,643.13` in Later 23d). Retire `f6` immediately; redirect research to `failed_thrust` and early-MFE lock fixes on the parent `conductor` pool.
- **Pre-Registered OOS Acceptance Bar (if a revised `n02_relax` variant is ever re-tested):**
  - **Sample size:** Minimum **`30` consecutive out-of-sample trading days** and **`≥40` standalone `n02_relax` filler trades** under strict whole-lot `sweep` fills.
  - **Required metrics:** Incremental net P&L vs live `conductor` **≥ `+1,500/day`** after all fees; `ex-best-2` net **> `₹0`**; positive net in **both halves** (first 15d and second 15d); ≥20% runner retention **≥ `95%`** vs base `conductor`.
  - **Kill criteria (immediate retirement):** Cumulative incremental contribution vs `conductor` `< ₹0` after day 15, standalone `n02_relax` net `< ₹0` over 30 trades, or peak-to-loss reversal rate on `≥+5%` MFE trades exceeding `15%`.
