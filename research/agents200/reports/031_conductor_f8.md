<!-- Agent 031 | target=conductor_f8 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:29:55 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`)**

`conductor_f8` fails basic robustness, out-of-sample stability, whole-lot feasibility, and diversification tests. While 45-day headline net P&L is **+₹265,610.34**, median daily P&L is **-₹419.85**, red days outnumber green days (`23` vs `21`), ex-best-2 net P&L is **-₹54,929.27**, strict whole-lot replay is **-₹42,896.19**, and the later 23 days lose **-₹254,341.07** with a **-₹301,523.04** max drawdown (`3.0x` daily ₹1,00,000 reset capital). Furthermore, `conductor_f8` shares **95.9%** exact-entry Jaccard overlap (`423/439`) with five sibling conductor books and reproduces the exact same Leader losses (`80 trades, 50 lost, -208%`) documented in Doc 192 §9 (`Retire: safe now`).

| Metric | Value | Assessment |
|---|---:|---|
| 45d Net / Gross / Fees (₹) | +265,610.34 / +394,446.00 / +128,835.66 | Fees consume **32.7%** of gross |
| 45d Avg / Median Day (₹) | +5,902.45 / -419.85 | Skewed; negative median day |
| Early 22d vs Later 23d Net (₹) | +519,951.41 vs -254,341.07 | **-₹34,692.46/day** OOS collapse |
| 45d Ex-Best-2 / Max DD (₹) | -54,929.27 / -301,523.04 | Outlier-dependent; 301.5% DD |
| Strict Whole-Lot 32d Net (₹) | -42,896.19 (Med -8,617.26/d) | **Unprofitable** on whole lots |
| Closes / Win% / ≥20% Runners | 439 / 51.7% (227W/212L) / 33 | 48.3% loss rate; high churn |
| Pure `sweep/sweep` Fills | 177 / 439 (**40.3%**) | 59.7% depend on ≥1 `touch` leg |
| Clone Jaccard Overlap | **95.9%** (423/439 vs 425) | Near-clone of 5 conductor books |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py`:
- **Line 1429 (`SHADOW_FILLERS`)**: `"f8": (("rev_fbreak",), None)` — designates `rev_fbreak` (failed break of the day's extreme) as a shadow filler with **no gating row rule** (`rule=None`).
- **Lines 1733–1736 (`shadow_members`)**: Appends `rev_fbreak` behind all live pool members as `tier=2`, `standing="low"`, `rule=None`, `bench=True` (if present in `order` and not already in `ms`).
- **Role**: `conductor_f8` runs the full live `conductor` pool (main-family tier-1 books + live fillers) and fills flat intervals with `rev_fbreak`, yielding immediately to tier-1 books.
- **Doc 209/207 Hypothesis**: Secondary source adds `rev_fbreak` without a row rule; prior unverified hypothesis proposed delaying opposite-direction takeover until the forward breaks the failed extreme again (risk: forfeiting genuine reversals). Doc 192 §9 already flagged this account `Retire: safe now` due to inherited Leader losses (`154 of 260` trades lost, `18 of 27` losing days in the 30-session sweep).

---

## 3. 45-Day Replay Stability

| Window | Days | Net ₹ | Gross ₹ | Fees ₹ | Avg/d ₹ | Med/d ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Loss% | ≥20% | Sweep/Touch |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| All 45d | 45 | +265,610.34 | +394,446.00 | +128,835.66 | +5,902.45 | -419.85 | 21/23/1 | -54,929.27 | -301,523.04 | 48.3% | 33 | 177/346 |
| Early 22d (≤20 Nov) | 22 | +519,951.41 | +588,412.50 | +68,461.09 | +23,634.15 | +10,601.29 | 13/9/0 | +199,411.80 | -45,923.04 | 40.8% | 16 | 74/182 |
| Later 23d (≥23 Nov) | 23 | -254,341.07 | -193,966.50 | +60,374.57 | -11,058.31 | -10,005.52 | 8/14/1 | -333,766.95 | -301,523.04 | 55.3% | 17 | 103/164 |
| 21–24 Dec | 4 | -58,281.17 | -49,825.75 | +8,455.42 | -14,570.29 | -414.05 | 2/2/0 | -80,420.25 | -80,420.25 | 57.5% | 4 | 26/15 |
| Strict whole | 32 | -42,896.19 | +41,700.75 | +84,596.94 | -1,340.51 | -8,617.26 | 11/20/1 | -302,747.26 | -280,782.84 | 52.1% | 24 | 136/227 |

- **Outlier Fragility**: Top 2 days contributed **+₹320,539.61** (`120.7%` of 45d net P&L); `2026-11-17` alone generated **+₹212,308.72** (`79.9%`). Removing top 2 days leaves **-₹54,929.27** (and **-₹302,747.26** on strict whole-lot).
- **Split-Half Decay**: Win/loss flips from `40.8%` loss rate (`13G/9R`) in Early 22d to `55.3%` (`8G/14R/1I`) in Later 23d, where gross P&L itself is **-₹193,966.50** before **+₹60,374.57** in fees.
- **Execution Realism**: Fill-basis breakdown is `sweep/sweep`: `177`, `sweep/touch`: `93`, `touch/sweep`: `85`, `touch/touch`: `84` (plus `1` stale exit, `0` gap trades). Nearly **60%** (`262/439`) of trades rely on optimistic `touch` fills on entry, exit, or both; in Strict whole-lot mode (where gross is only `+₹41,700.75`), fees of `+₹84,596.94` push net P&L to **-₹42,896.19**. Defective `19 Oct` (`+₹195,042.50`, `15` closes) is properly excluded.

---

## 4. Trade-Level Forensics

- **Exit Reasons**: Two exit paths destroy the book: **`COUNCIL SL`** (`62` trades, `0.0%` W, **-₹1,104,978.73**, `-₹17,822.24`/trade) and **`COUNCIL FWD_TRAIL`** (`82` trades, `17.1%` W, **-₹378,282.93**, `-₹4,613.21`/trade), bleeding **-₹1,483,261.66** across `144` closes. Profit comes from `COUNCIL TP` (`14t`, `100%` W, `+₹670,089.23`), `COUNCIL TIME` (`15t`, `93.3%` W, `+₹348,657.19`), `COUNCIL STALL_LOCK` (`49t`, `100%` W, `+₹301,825.49`), `COUNCIL BE_LOCK` (`58t`, `98.3%` W, `+₹207,708.54`), and `TARGET +20.1%` (`5t`, `+₹84,816.90`). Fixed `STOP (-10.0% to -10.2%)` (`15t`) lost `-₹152,892.31`.
- **Regimes**: Only **`DIRECTIONAL`** (`138t`, `75/63`, Net `+₹251,568.04`, Ex-best `+₹58,609.95`, Strict `+₹157,426.63`) and **`WARMING`** (`50t`, `29/21`, Net `+₹191,193.10`, Ex-best `+₹77,650.17`, Strict `+₹49,666.68`) hold up across all cuts. **`UNCERTAIN`** (`69t`, Net `-₹144,983.29`, Strict `-₹86,013.66`), **`BREAKOUT`** (`15t`, Net `-₹88,690.63`, Strict `-₹22,079.91`), **`RANGE`** (`70t`, Net `-₹13,371.26`, Strict `-₹17,580.89`), and **`COMPRESSION`** (`78t`, Net `+₹52,479.83`, but Ex-best `-₹44,104.44` and Strict **`-₹138,244.42`**) are net drags.
- **CE vs PE & Monthly Drift**: **`CE`** carries the entire edge (`210t`, `56%` W, **+₹349,317.44**), while **`PE`** loses (`229t`, `48%` W, **-₹83,707.10**). Monthly trajectory shows progressive decay: `2026-10` `+₹160,298.11` (`87t`, `56%` W) → `2026-11` `+₹343,826.97` (`176t`, `56%` W) → `2026-12` **`-₹238,514.74`** (`176t`, `45%` W, fees `+₹47,508.99`).
- **IST Time-of-Day & Hold Duration**: Gains cluster in `09:15-09:44` (`+₹249,515.00`, `58%` W) and `12:00-13:59` (`+₹419,738.38`, `58%` W), while `09:45-10:29` (`-₹76,989.87`, `42%` W), `10:30-11:59` (`-₹104,999.58`, `49%` W), and `14:00-14:59` (`-₹221,653.59`, `49%` W) lose heavily. *Caution*: slicing by IST clock hours is high-overfit. Mechanically, **hold duration** explains the damage: trades `<600s` (`245t`) lose **-₹686,371.23** (with `30-119s` at `21%` W, `-₹479,127.14`), whereas holds `>=600s` (`194t`) earn **+₹951,981.57** (`600-1799s`: `61%` W, `+₹823,387.80`; `>=1800s`: `66%` W, `+₹128,593.77`).
- **Top 5 Winners / Losers**: Winners (`686s`, `270s`, `900s`, `900s`, `626s`, all `COUNCIL TP` or `COUNCIL TIME`) range from `+₹75,031.45` to `+₹92,933.46` (`3` occurred on `2026-11-17`). Top 5 Losers (`17s` to `390s`, all `COUNCIL SL`) lost `-₹40,030.53` to `-₹68,247.53` (`4` of `5` stopped out in `17s–81s`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `19` active Dec days (`156` trades in `data/paper/2026-12-*.json`), **`78` trades (`50.0%`)** had `peak_pts > 0` before closing negative:
- `≥ +5%` peak before loss: **`31`** trades
- `≥ +10%` peak before loss: **`7`** trades
- `≥ +15%` peak before loss: **`3`** trades
- **Day-level reversals**: **`6`** Dec days saw closed daily balance go `>0` and end `<0` (e.g., `2026-12-23` hit a `+₹11,747.32` closed peak before finishing at `-₹11,239.86` net across `8` trades; `2026-12-22` bled `-₹63,355.50` gross across `19` trades with `+0.00` closed peak).
- **2026-12-28 Snapshot**: `4` trades closed `+₹17,191.11` net (`+₹16,032.28` on `25350PE` +20.6% target, `+₹22,998.89` on `25250CE` +40.5% peak lock, `+₹221.98` `BE_LOCK` after `+10.4%` peak), nearly offset by a single `-₹22,062.04` `COUNCIL SL` on `25250PE` (which peaked `+5.9%` before reversing `-17.95 pts`).

The autopsy confirms a dual failure: trades frequently reach `+5%` to `+15%` intraday profit only to suffer unmitigated `-10%` to `-18%` `COUNCIL SL` reversals or early `COUNCIL FWD_TRAIL` stop-outs before `BE_LOCK`/`STALL_LOCK` engages.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Base 44d (`+₹250,586.54`; Early `+₹519,951.41`; Later `-₹269,364.87`; Strict `-₹57,919.99`):

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Stress Δ ₹ | Lost/Add ≥20% | ExBest Δ ₹ (All/Later) | Verdict |
|---|---:|---:|---:|---:|---:|---|---|---|
| `failed_thrust` | **+89,928.29** | **+49,795.67** | **+40,132.62** | **+42,523.86** | **+100,265.03** | **0/0** | +60,881.70 / +19,383.24 | **Valid, insufficient** |
| `trend_conflict` | +90,630.18 | +85,825.39 | +4,804.79 | +41,135.49 | +119,385.96 | **3/0** | +70,025.51 / **-15,799.88** | Fails OOS ex-best & kills runners |
| `unconfirmed_recovery` | -59,853.53 | -73,468.32 | +13,614.79 | +18,679.80 | -21,894.41 | 2/0 | -84,447.18 / -10,978.86 | Reject (net harmful) |
| `failed_followthrough` | -80,254.13 | -89,720.98 | +9,466.85 | -73,935.36 | -79,540.05 | 1/0 | -102,301.98 / -5,100.10 | Reject (adds 16 losses) |
| `premium_refusal` | -35,245.00 | -35,245.00 | +0.00 | +0.00 | -33,455.07 | 0/0 | -35,245.00 / +0.00 | Reject (refused 2 winners) |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 / +0.00 | No-op |

Only **`failed_thrust`** genuinely improved both early and later halves, stress (`+₹100,265.03`), and strict (`+₹42,523.86`) without destroying a single `>=20%` runner (`15` losers avoided vs `10` winners refused). Yet even with `failed_thrust`, **Later 22d remains `-₹229,232.25` and Strict 31d remains `-₹15,396.13`**, proving that entry filtering alone cannot salvage this book.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d Avg/Day)**: `conductor_f8` `+₹5,902.45` beats `conductor` (`+₹4,868.36`, diff `+₹1,034.09`), `futures_only` (`+₹3,091.18`, diff `+₹2,811.27`), and `random_entry` (`-₹3,867.07`, diff `+₹9,769.52`), **but** fails on strict whole-lot (`-₹1,340.51`/day) and later-23d (`-₹11,058.31`/day).
- **Correlations**: Daily Pearson correlation is `0.395` vs `conductor`, `0.162` vs `futures_only`, and `-0.198` vs `random_entry`.
- **Clone Overlap**: Exact-entry `(day, int_sec, key)` Jaccard overlap is **`95.9%`** (`423/439` vs `425`) against **five** sibling books (`conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, `conductor_alt`) and **`92.1%`** (`407/439` vs `410`) against `conductor_xs`. `conductor_f8` adds no meaningful independent alpha beyond the shared conductor pool.
- **Overfitting Risk: `HIGH`** — driven by severe split-half decay (`+₹519.95k` → `-₹254.34k`), `-₹54.93k` ex-best-2 reliance, negative strict whole-lot P&L, `59.7%` touch-involved fills, and lack of a gating rule on `rev_fbreak`.

---

## 8. Ranked Concrete Improvement Proposals

Because `conductor_f8` is a `95.9%` clone with negative OOS/strict expectancy, the primary action is retirement; however, if retained for a controlled repair experiment, test these 3 **structural/mechanical** fixes (no arbitrary clock walls):

1. **Enforce `failed_thrust` Entry Gate + Rule-Gate `rev_fbreak` (`SHADOW_FILLERS["f8"]` → dedicated `R-*` rule)**:
   - *Mechanism*: Replace `("rev_fbreak",), None` with the validated `failed_thrust` gate (`+₹89,928.29` 44d, `+₹40,132.62` later 22d, `0/0` runners lost) and require `rev_fbreak` entries to confirm sustained follow-through rather than firing ungated when flat.
   - *Benefit & Risk*: Avoids `15` early-failure stops while adding `+₹100,265.03` on stressed fills; zero runner destruction observed (`0/0`), though it refused `10` smaller winners.
   - *Fee Realism*: Reduces churn and saves transaction fees (`+₹128.8k` baseline drag), though `failed_thrust` alone leaves later 22d at `-₹229.2k`.

2. **Arm Mechanical Break-Even / Ratchet Lock Earlier (at `+8%` Peak) and Audit `COUNCIL FWD_TRAIL` Sensitivity**:
   - *Mechanism*: In Dec paper, `31` of `78` peak-to-loss reversals reached `≥+5%` and `7` reached `≥+10%` before turning negative, while `COUNCIL FWD_TRAIL` (`82t`, `17.1%` W, `-₹378.3k`) and `<120s` stops (`58t`, `-₹514.4k`) destroy capital. Replace immediate aggressive `FWD_TRAIL` triggers in the first `120s` with a volatility-scaled initial buffer and arm a mechanical `+2%` fee-covering lock once premium reaches `+8%`–`+10%`.
   - *Benefit & Risk*: Directly targets the `31` Dec `≥+5%` reversals and `-₹1.48M` `SL + FWD_TRAIL` bleed; *runner-destruction risk is moderate-to-high* because tightening locks before `+18%` can clip `≥20%` winners (`33` runners drive `COUNCIL TP`/`TIME` profits). Must verify `>=20%` runner retention stays ≥90%.

3. **Regime-Structural Suppression of `UNCERTAIN` & `BREAKOUT` (and `COMPRESSION` Whole-Lot Audit)**:
   - *Mechanism*: Block entries (or halve size to strict 1-lot / no-add) when the engine classifies the tape as `UNCERTAIN` (`-₹144,983.29`, strict `-₹86,013.66`) or `BREAKOUT` (`-₹88,690.63`, strict `-₹22,079.91`), focusing risk on `DIRECTIONAL` and `WARMING` (`+₹442,761.14` combined; strict `+₹207,093.31`).
   - *Benefit & Risk*: Removes `-₹233,673.92` (`-₹108,093.57` strict) of negative-expectancy regime drag without time-of-day overfitting; *runner risk*: forfeits `6` of `33` `≥20%` runners (`4` in `UNCERTAIN`, `2` in `BREAKOUT`). Must validate on `sweep/sweep` whole-lot fills to ensure fee savings outweigh lost tail trades.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`RETIRE_CANDIDATE`** — Remove `conductor_f8` from live/paper shadow allocation immediately (`95.9%` clone overlap, `-₹254.3k` later-half loss, `-₹42.9k` strict whole-lot loss, `-₹238.5k` Dec collapse). Only promote a repaired variant (`failed_thrust` + structural `FWD_TRAIL`/regime fixes) if it clears the pre-registered OOS bar below; otherwise archive permanently.
- **Pre-Registered OOS Acceptance Bar**:
  - **Sample Size**: Minimum **30 consecutive trading days** (`≥200` closed trades) live/paper or unseen forward replay, evaluated strictly on **whole-lot `sweep/sweep` after-fee net P&L** (no `touch` fill credit).
  - **Pass Metrics**: (a) Whole-lot `sweep` after-fee Net P&L **> +₹3,000/day** (`>+₹90,000` over 30d); (b) Ex-best-2 Net P&L **> ₹0**; (c) Max Drawdown **< ₹1,00,000** (`<1.0x` daily reset); (d) Peak-to-loss reversal rate on `≥+8%` peak trades **< 15%**; (e) `≥20%` runner retention **≥ 85%** of baseline; (f) Exact-entry Jaccard overlap with active conductor books **< 80%** (must prove non-redundant alpha).
  - **Kill Criteria (Immediate Permanent Retirement)**: Fail any of: cumulative 15-day or 30-day strict whole-lot net `< ₹0`, Max DD `> ₹1,20,000`, `2` consecutive weeks with median daily net `< -₹2,000`, or failure to beat `conductor` baseline after fees.
