<!-- Agent 051 | target=conductor_ts | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:34:15 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`, Overfitting Risk: `HIGH`).**

`conductor_ts` has no independent justification to remain active. Across 45 valid replay days, it earns only `+₹95.29/day` more than the live `conductor` baseline (`+₹4,963.65/day` vs `+₹4,868.36/day`), carries a negative median day (`-₹5,458.35`), collapses to **`-₹97,175.41`** ex-best-2, turns negative (**`-₹56,115.57`**) on strict whole-lot execution, and suffers a **`-₹829,953.64`** structural regime collapse from the Early 22d (`+₹526,658.92`) to Later 23d (`-₹303,294.72`). Worse, since 2 Dec 2026 (`REGIME_V4_FROM`), `ts_c20_9y` has been the live `conductor` Leader, turning `conductor_ts` into an exact no-op clone.

| Metric | 45d All (Valid) | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | **+223,364.20** | +526,658.92 | **-303,294.72** | -106,354.51 | **-56,115.57** |
| **Gross P&L (₹)** | +348,253.75 | +593,560.50 | -245,306.75 | -98,803.25 | +25,268.75 |
| **Fees (₹)** | +124,889.55 | +66,901.58 | +57,987.97 | +7,551.26 | +81,384.32 |
| **Avg / Med Day (₹)** | +4,963.65 / -5,458.35 | +23,939.04 / +9,035.67 | -13,186.73 / -13,712.51 | -26,588.63 / -24,450.72 | -1,753.61 / -10,093.43 |
| **G / R / Idle** | 19 / 25 / 1 | 13 / 9 / 0 | 6 / 16 / 1 | 1 / 3 / 0 | 9 / 22 / 1 |
| **Ex-best-2 (₹)** | **-97,175.41** | +206,119.31 | **-382,720.60** | -103,564.89 | **-315,966.64** |
| **Max DD (₹)** | -350,476.69 | -45,923.04 | -350,476.69 | -123,864.09 | -329,736.49 |
| **Closes (W/L/F, Loss%)** | 425 (218/207/0, 48.7%) | 208 (123/85/0, 40.9%) | 217 (95/122/0, 56.2%) | 37 (14/23/0, 62.2%) | 293 (140/153/0, 52.2%) |
| **≥20% Runners** | 30 | 16 | 14 | 2 | 21 |
| **Sweep / Touch** | 174 / 329 | 73 / 175 | 101 / 154 | 24 / 14 | 133 / 213 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py`, `LEADER_SWAP` defines `"ts": lambda lead: "ts_c20_9y"` (line 1439). Inside `shadow_members()` (lines 1726–1731), the policy finds `old`, the first tier-1 main-family row in the live pool, and replaces `old` with `ts_c20_9y` (`c20_9y` entries paired with a `+60%` expiry take-profit and a `15`-minute normal-day stall exit), deduplicating any pre-existing `ts_c20_9y` row.

Crucially, `shadow_members()` short-circuits whenever `old is None or new is None or new == old or new not in order: return ms`. Because `ts_c20_9y` (`REGIME_V4_LEAD`, line 1107) became the live Leader on 2 Dec 2026 (`REGIME_V4_FROM`, line 1225), `new == old` holds on every post-1 Dec session—**the swap swaps nothing**. This directly confirms Doc 192 §9 (`ts_c20_9y became the live Leader on 2 Dec, so the swap swaps nothing`, 30-session sweep: lost `153/262`, `16/26` losing days, avg `+0.59`, ex-best-2 `-0.04`, `Retire: safe now`). Moreover, the prior candidate hypothesis (requiring a full-size bid at the `60%` expiry line) explicitly warns to reject if an experiment counts no-difference dates as successes—invalidating any 45-day or December evaluation of `conductor_ts` as a distinct variant.

---

## 3. 45-Day Replay Stability

Excluding the defective 19 Oct session (`+₹195,042.50`, `15` closes), `conductor_ts` displays classic bimodal, outlier-dependent decay:

- **Extreme outlier concentration**: Removing just two days (`+₹320,539.61`, anchored by `2026-11-17` at `+₹212,308.72`) flips 45d Net from `+₹223,364.20` to **`-₹97,175.41`**. Only `19` of `45` days are green (`42.2%`), and Max DD (`-₹350,476.69`) is `3.5×` the ₹1,00,000 daily reset capital and `1.57×` cumulative net P&L.
- **Half-split breakdown**: Early 22d (`≤20 Nov`) earned `+₹526,658.92` (`+₹23,939.04/day`, `40.9%` loss rate, Max DD `-₹45,923.04`, ex-best-2 `+₹206,119.31`). Later 23d (`≥23 Nov`) collapsed to **`-₹303,294.72`** (`-₹13,186.73/day`, `56.2%` loss rate, Max DD `-₹350,476.69`, ex-best-2 `-₹382,720.60`), accelerating in `21–24 Dec` to `-₹26,588.63/day` (`62.2%` loss rate; worst day `2026-12-22` at `-₹74,962.64`).
- **Execution & Fee Fragility**: Fees (`+₹124,889.55`) consume `35.9%` of gross P&L (`+₹348,253.75`). Under `strict whole` execution (`32` days), gross falls to `+₹25,268.75`, insufficient to pay `+₹81,384.32` in fees, leaving **`-₹56,115.57`** net (`-₹315,966.64` ex-best-2). Furthermore, only `174/425` (`40.9%`) trades are pure `sweep/sweep`; `251/425` (`59.1%`) depend on at least one `touch` fill (`sweep/touch: 93`, `touch/sweep: 80`, `touch/touch: 78`, stale exits: `1`, gap trades: `0`).

---

## 4. Trade-Level Forensics

### Exit Reasons (Top 12 Listed Buckets = 337 of 425 Closes)
- **Primary bleeders**: `COUNCIL SL` (`57t`, `0.0%` W, **`-₹1,044,622.09`**, avg `-₹18,326.70`) and `COUNCIL FWD_TRAIL` (`83t`, **`16.9%` W**, **`-₹385,918.61`**, avg `-₹4,649.62`) destroy **`-₹1,430,540.70`** combined. Fixed `-10.0%` to `-10.2%` `STOP` exits (`15t`, `0%` W) lose another `-₹151,945.42`, and `COUNCIL STALL` (`27t`, `44.4%` W) loses `-₹11,441.27`.
- **Profit engines**: `COUNCIL TP` (`10t`, `100%` W, `+₹596,378.05`), `COUNCIL TIME` (`12t`, `100%` W, `+₹337,198.92`), `COUNCIL STALL_LOCK` (`49t`, `100%` W, `+₹300,842.03`), `COUNCIL BE_LOCK` (`58t`, `98.3%` W, `+₹207,708.54`), `TARGET +20.1%` (`5t`, `+₹84,816.90`), and `TIME` (`23t`, `60.9%` W, `+₹33,215.58`).

### Regimes, Side, Monthly Drift, IST & Hold Duration
- **Regimes**: Edge exists only in `DIRECTIONAL` (`137t`, `73W/64L`, `+₹218,621.94`, strict `+₹132,337.72`, `10` ≥20%) and `WARMING` (`49t`, `29W/20L`, `+₹200,888.06`, strict `+₹59,361.64`). `UNCERTAIN` (`65t`, `-₹107,036.16`, ex-best `-₹141,723.98`) and `BREAKOUT` (`14t`, `-₹104,888.91`) hemorrhage badly, while `COMPRESSION` (`73t`, `+₹28,865.20`) is illusory (`-₹67,719.07` ex-best; **`-₹153,281.97`** strict). `RANGE` (`68t`, `-₹6,116.10`) and `EXHAUSTION` (`12t`, `-₹21,993.63`) are net drags.
- **CE vs PE**: `CE` earns `+₹328,122.75` (`205t`, `56%` W); `PE` loses **`-₹104,758.55`** (`220t`, `47%` W).
- **Monthly drift**: `2026-10` `+₹155,563.77` (`85t`, `55%` W), `2026-11` `+₹355,268.82` (`173t`, `57%` W), `2026-12` **`-₹287,468.39`** (`167t`, `44%` W, fees `+₹45,122.39`).
- **Entry IST**: `09:15–09:44` (`+₹249,515.00`, `64t`, `58%` W) and `12:00–13:59` (`+₹409,261.80`, `131t`, `58%` W) carry the book, whereas `09:45–10:29` (`-₹76,989.87`, `42%` W), `10:30–11:59` (`-₹121,898.10`, `48%` W), and `14:00–14:59` (`-₹236,524.63`, `48%` W) lose heavily. (Hardcoded clock cutoffs must NOT be added—high overfit risk.)
- **Hold duration**: Short holds `<600s` (`237t`) lose **`-₹653,614.57`**—specifically `30–119s` (`51t`, **`22%` W**, **`-₹467,525.95`**), `<30s` (`6t`, `-₹35,308.12`), and `120–599s` (`180t`, `50%` W, `-₹150,780.50`). Holds `≥600s` (`188t`) earn **`+₹876,978.77`** (`600–1799s`: `151t`, `60%` W, `+₹778,452.15`; `>=1800s`: `37t`, `65%` W, `+₹98,526.62`).
- **Top 5 Winners**: `2026-10-27 22700CE` (`686s`, `COUNCIL TP`, `+₹92,933.46`), `2026-11-17 25450PE` (`270s`, `COUNCIL TP`, `+₹82,162.68`), `2026-11-17 25400CE` (`900s`, `COUNCIL TIME`, `+₹82,126.26`), `2026-11-17 25350CE` (`900s`, `COUNCIL TIME`, `+₹75,200.63`), `2026-12-08 26150PE` (`626s`, `COUNCIL TP`, `+₹75,031.45`).
- **Top 5 Losers**: All five are `COUNCIL SL`, and four died inside `81s`: `2026-11-17 25450CE` (`390s`, `-₹68,247.53`), `2026-10-27 22750PE` (`32s`, `-₹44,414.85`), `2026-12-01 25900PE` (`81s`, `-₹40,999.35`), `2026-10-27 22650PE` (`17s`, `-₹40,284.69`), `2026-10-27 22700CE` (`75s`, `-₹40,030.53`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `162` recorded December paper trades (`19` active days), **`79` trades (`48.8%`)** had `peak_pts > 0` before closing negative: **`34`** reached `≥+5%` MFE, **`8`** reached `≥+10%`, and **`4`** reached `≥+15%` before turning into losses. Furthermore, **`6` December days** moved from a positive closed balance to a negative day close (e.g., `2026-12-23` peaked at `+₹8,273.40` closed P&L before ending at `-₹24,563.98`, a `₹32.8k` reversal; `2026-12-24` peaked at `+₹29,737.73` and closed at `+₹12,058.77`; `2026-12-22` churned `19` trades to `-₹63,355.50` gross with `+₹0.00` closed peak).

The `2026-12-28` trace (`+₹17,191.11` day close) illustrates the exact mechanism: `25250PE` reached `+6.00 pts (+5.9%)` MFE before dropping to `-17.95 pts` and stopping via `COUNCIL SL` for **`-₹22,062.04`**, while `25300PE` reached `+12.80 pts (+10.4%)` yet salvaged only `+₹221.98` via `COUNCIL BE_LOCK`. Trades gaining `+5%` to `+15%` lack intermediate profit protection (or trigger `COUNCIL FWD_TRAIL`, which loses `83.1%` of the time), snapping back into full `-₹18k` to `-₹22k` stop-losses while over-trading extends intraday drawdowns.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 44d Base `+₹208,340.40`)

| Rule | All Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | Stress Δ ₹ | ExBest Δ ₹ | Lost/Add ≥20% | AvoidedL / RefusedW |
|---|---:|---:|---:|---:|---:|---:|---|---|
| **`failed_thrust`** | **+93,729.32** | +47,589.98 | **+46,139.34** | **+46,801.99** | **+104,558.35** | +65,835.66 | **0 / 0** | 16 / 10 |
| **`trend_conflict`** | **+135,652.19** | +91,693.70 | **+43,958.49** | **+83,068.15** | **+163,148.98** | +115,831.33 | 1 / 0 | 37 / 25 |
| `failed_followthrough` | -97,155.07 | -98,638.29 | +1,483.22 | -83,748.40 | -96,181.45 | -119,202.92 | 1 / 0 | 0 / 0 |
| `premium_refusal` | -35,245.00 | -35,245.00 | +0.00 | +0.00 | -33,455.07 | -35,245.00 | 0 / 0 | 0 / 2 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | 0 / 0 |
| `unconfirmed_recovery` | -64,986.89 | -64,129.70 | -857.19 | +7,503.18 | -27,329.93 | -89,580.54 | 2 / 0 | 38 / 42 |

Only **`failed_thrust`** and **`trend_conflict`** improve both Early (`+47.6k` / `+91.7k`) and Later (`+46.1k` / `+44.0k`) halves as well as `Strict` (`+46.8k` / `+83.1k`) and `Stress` (`+104.6k` / `+163.1k`). `failed_thrust` is uniquely clean (`0/0` ≥20% runners lost, `-3` red days, `+₹76,551.36` direct + `+₹17,177.96` cash-path). `trend_conflict` turns Strict positive (`+₹11,928.78`) and cuts `37` losses, at the cost of `1` early ≥20% runner. Crucially, neither fixes the Later 22d loss (`-₹272,179.18` with `failed_thrust`; `-₹274,360.03` with `trend_conflict`). All four other rules fail or are no-ops.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Controls (45d avg/day)**: `conductor_ts` (`+₹4,963.65`) beats `conductor` (`+₹4,868.36`) by only **`+₹95.29/day`** (`r = 0.395`), `futures_only` (`+₹3,091.18`) by `+₹1,872.47/day` (`r = 0.162`), and `random_entry` (`-₹3,867.07`) by `+₹8,830.72/day` (`r = -0.164`).
- **Clone Overlap**: Exact-entry `(day, int_sec, key)` Jaccard overlap is **`100.0%` (`425/425`)** against **`conductor_rt`**, **`conductor_m`**, **`conductor_f2`**, and **`conductor_alt`**, plus **`96.0%`** (`409/425` vs `410`) against `conductor_xs` and **`95.9%`** (`423/425` vs `439`) against `conductor_f8`.
- **Overfitting Risk (`HIGH`)**: Positive 45d P&L relies entirely on Early 22d (`+₹526.7k`) and two best days (`-₹97.2k` ex-best-2), fails `strict whole` (`-₹56.1k`), and depends heavily on `touch` fills (`59.1%` of trades).

---

## 8. Ranked Concrete Improvement Proposals (Applied to Live `ts_c20_9y` After Retiring `conductor_ts`)

1. **Retire `conductor_ts` (`LEADER_SWAP["ts"]`) & Deploy `failed_thrust` + `trend_conflict` on Live `ts_c20_9y` (Rank 1 — Highest EV/Risk)**
   - *Mechanism*: Remove the redundant `conductor_ts` shadow slot (`new == old` since 2 Dec) and enforce `failed_thrust` (and test stacking `trend_conflict`) at admission on `ts_c20_9y` to block immediate adverse-selection entries (`30–119s` holds lose `-₹467.5k` at `22%` W).
   - *Expected Benefit*: `failed_thrust` alone adds `+₹93,729` (`+₹46.1k` Later, `+₹46.8k` Strict) and `trend_conflict` adds `+₹135,652` (`+₹44.0k` Later, `+₹83.1k` Strict), directly suppressing `COUNCIL SL` hits.
   - *Runner Risk & Realism*: `failed_thrust` destroys `0` ≥20% runners (`0/0`); `trend_conflict` loses `1` (`1/0`). Both improve `Stress Δ` more than base `Δ` and reduce fee drag by cutting `26–62` trades.

2. **Overhaul `COUNCIL FWD_TRAIL` & Add a Structural `+10%` MFE Floor Ratchet (Rank 2 — Exit Bleed Repair)**
   - *Mechanism*: Audit/replace `COUNCIL FWD_TRAIL` (`83t`, `16.9%` W, `-₹385,919`) and arm a volatility-aware breakeven/profit floor (e.g., lock `+2%` to `+3%` once MFE reaches `+10%`, keeping wide trailing room above `+15%`) instead of binary `BE_LOCK` vs full `COUNCIL SL`.
   - *Expected Benefit*: Addresses the `79` Dec peak-to-loss reversals (`34` ≥`+5%`, `8` ≥`+10%`, `4` ≥`+15%`) without arbitrary time rules.
   - *Runner Risk & Realism*: **Moderate**—must not clip `600–1799s` holds (`+₹778.5k`) or ≥20% runners (`30t`). Must pass `sweep/sweep` and `strict whole` fills so lock exits do not rely on `touch` liquidity.

3. **Intraday Drawdown-From-Peak Throttle & `UNCERTAIN`/`BREAKOUT` Exposure Cap (Rank 3 — Tail & Churn Control)**
   - *Mechanism*: Add a mechanical intraday giveback/churn limit (halt or halve size after a `₹25,000` closed-P&L pullback from intraday peak or `3` consecutive `COUNCIL SL` stops) and restrict sizing in `UNCERTAIN` (`-₹107.0k`) and `BREAKOUT` (`-₹104.9k`) regimes.
   - *Expected Benefit*: Prevents `6` green-to-red December reversals and `19`-trade churn blowouts (`2026-12-22`: `-₹74,962.64`).
   - *Runner Risk & Realism*: **Moderate** on regime suppression (`5` of `30` ≥20% runners occurred in `UNCERTAIN`/`BREAKOUT`), **Low** on an intraday giveback circuit breaker; directly slashes fee burn (`+₹124.9k` over 45d).

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Decommission `conductor_ts` immediately from shadow tracking—it is a 100%-entry clone whose leader swap has been inert since 2 Dec 2026. Any further R&D belongs on live `ts_c20_9y` directly.

**Pre-Registered OOS Acceptance Bar (if testing Proposals 1–3 on live `ts_c20_9y` before re-promoting any variant):**
- **Sample Size**: Minimum **`30` consecutive forward sessions** (≥`200` closed trades), evaluated strictly on **post-2 Dec architecture** (no credit for pre-2 Dec no-op comparisons).
- **Primary Metrics (all required)**:
  1. Net P&L > **`+₹0`** on **`strict whole`** AND **`sweep/sweep` stress** after full fees.
  2. Ex-best-2 Net P&L > **`+₹0`** (eliminating 2-day outlier dependence).
  3. ≥20% runner retention **≥`90%`** of baseline (≤`1` runner lost per `30` runners) and Dec-style `≥+10%` MFE-to-loss reversal rate **<`25%`**.
- **Kill Criteria**: Immediate retirement if `strict whole` OOS P&L < `-₹50,000` at `15` sessions, if `Later/OOS` `COUNCIL SL + FWD_TRAIL` combined loss rate exceeds `50%`, or if entry overlap with live `conductor` remains `>95%` without >`+₹2,500/day` `strict whole` net improvement.
