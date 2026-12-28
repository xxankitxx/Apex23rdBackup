<!-- Agent 040 | target=conductor_m | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:32:11 IST -->

# Independent Research Report — `conductor_m` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`, Overfitting Risk: `HIGH`).**  
`conductor_m` does not possess a durable, standalone, fundable edge. Its headline 45-day net profit (`+₹223,364.20`) is an artifact of early-sample tailwinds (`+₹526,658.92` in Early 22d), extreme right-tail concentration (ex-best-2 is **`-₹97,175.41`**), and `touch`-dependent fill assumptions (`59.1%` of trades have at least one `touch` leg). On **strict whole-lot fills (`32d`)**, net P&L is **`-₹56,115.57`**. Out-of-sample performance in **Later 23d** collapses to **`-₹303,294.72`** with a **`-₹350,476.69`** max drawdown on a ₹1,00,000 daily reset. Worse, `conductor_m` is **100.0% entry-identical (`425/425`)** to four other shadow books (`conductor_ts`, `conductor_rt`, `conductor_f2`, `conductor_alt`) and adds just `+₹95.29/day` over live `conductor`.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (after fees)** | **+₹223,364.20** | +₹526,658.92 | **-₹303,294.72** | -₹106,354.51 | **-₹56,115.57** |
| **Gross P&L / Fees** | +₹348,253.75 / ₹124,889.55 | +₹593,560.50 / ₹66,901.58 | -₹245,306.75 / ₹57,987.97 | -₹98,803.25 / ₹7,551.26 | +₹25,268.75 / ₹81,384.32 |
| **Avg / Median Day** | +₹4,963.65 / **-₹5,458.35** | +₹23,939.04 / +₹9,035.67 | -₹13,186.73 / -₹13,712.51 | -₹26,588.63 / -₹24,450.72 | -₹1,753.61 / -₹10,093.43 |
| **Green / Red / Idle** | 19 / 25 / 1 | 13 / 9 / 0 | 6 / 16 / 1 | 1 / 3 / 0 | 9 / 22 / 1 |
| **Ex-Best-2 Net P&L** | **-₹97,175.41** | +₹206,119.31 | **-₹382,720.60** | -₹103,564.89 | **-₹315,966.64** |
| **Max Drawdown** | **-₹350,476.69** | -₹45,923.04 | **-₹350,476.69** | -₹123,864.09 | -₹329,736.49 |
| **Closes (W/L, Loss%)** | 425 (218/207, 48.7%) | 208 (123/85, 40.9%) | 217 (95/122, 56.2%) | 37 (14/23, 62.2%) | 293 (140/153, 52.2%) |
| **≥20% Runners / Sweep-Touch** | 30 / 174-329 | 16 / 73-175 | 14 / 101-154 | 2 / 24-14 | 21 / 133-213 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py` (`shadow_members`, lines 1701–1702; `tier_of` at line 323), `conductor_m` implements `policy == "main"`:
```python
if policy == "main":
    return [m for m in ms if tier_of(m) == 1]
```
It strips all tier-2 filler books from the live pool `ms` so only tier-1 (main-family) members compete for the single active slot. Its baseline role is an ablation control testing whether removing tier-2 fillers improves the live `conductor` pool.

- **Unverified prior hypothesis** (not yet active in `conductor_m`): when a main-tier owner lapses, retest another still-valid tier-1 signal at the next fresh quote without opening a second position (risk: delayed orders worsen fills).
- **Doc 192 §9 baseline (30-session sweep, 12 Nov–24 Dec)**: lost `147 of 247` trades (`17 of 27` losing days), `+0.34%`/trade gross vs `-0.05%` after costs (`-0.73%` ex-best-2) due to "the pool with no refusals."

---

## 3. 45-Day Replay Stability

1. **Severe Regime Collapse (Early vs. Later):** Early 22d generated `+₹526,658.92` (`59.1%` win rate, `-₹45,923.04` max DD), whereas Later 23d lost **`-₹303,294.72`** (`43.8%` win rate, `6/16/1` G/R/I) — an **`-₹829,953.64`** half-to-half swing. `21–24 Dec` accelerated the bleed at `-₹26,588.63/day` (`62.2%` loss rate).
2. **Outlier & Defect Dependency:** Best 2 days contributed `+₹320,539.61` (`2026-11-17` alone was `+₹212,308.72`), leaving the remaining 43 days at `-₹97,175.41`. Defective `19 Oct` (`+₹195,042.50`, `15` closes) is excluded; `1` stale exit and `0` gap trades remain.
3. **Fees & Fill-Basis Fragility:** Fees (`₹124,889.55`) consume **35.86%** of gross P&L (`+₹348,253.75`). Only `174/425` (**40.9%**) trades had `sweep/sweep` depth fills (`sweep/touch`: `93`, `touch/sweep`: `80`, `touch/touch`: `78`), meaning `59.1%` rely on `touch` pricing on ≥1 leg. On **strict whole-lot (`32d`)**, gross `+₹25,268.75` is wiped out by `₹81,384.32` fees to **`-₹56,115.57`** (`-₹315,966.64` ex-best-2).

---

## 4. Trade-Level Forensics

| Dimension | Breakdown (45d Valid Fills) |
|---|---|
| **Top Bleed Exits** | `COUNCIL SL`: 57t, 0.0%W, **-₹1,044,622.09** (-₹18,326.70/t); `COUNCIL FWD_TRAIL`: 83t, 16.9%W, **-₹385,918.61** (-₹4,649.62/t); 3×`STOP (-10.0 to -10.2%)`: 15t, 0.0%W, **-₹151,945.42**; `COUNCIL STALL`: 27t, 44.4%W, -₹11,441.27 |
| **Profit Exit Engines** | `COUNCIL TP`: 10t, 100%W, **+₹596,378.05** (+₹59,637.80/t); `COUNCIL TIME`: 12t, 100%W, +₹337,198.92; `COUNCIL STALL_LOCK`: 49t, 100%W, +₹300,842.03; `COUNCIL BE_LOCK`: 58t, 98.3%W, +₹207,708.54; `TARGET (+20.1%)`: 5t, 100%W, +₹84,816.90; `TIME (30m)`: 23t, 60.9%W, +₹33,215.58 |
| **Regimes** | `DIRECTIONAL`: 137t (73/64), +₹218,621.94 (Strict +₹132,337.72); `WARMING`: 49t (29/20), +₹200,888.06 (Strict +₹59,361.64); `COMPRESSION`: 73t, +₹28,865.20 (Ex-best -₹67,719.07, **Strict -₹153,281.97**); `RANGE`: 68t, -₹6,116.10; `UNCERTAIN`: 65t, **-₹107,036.16**; `BREAKOUT`: 14t, **-₹104,888.91**; `EXHAUSTION`: 12t, -₹21,993.63 |
| **CE vs PE** | `CE`: 205t, 56%W, **+₹328,122.75** \| `PE`: 220t, 47%W, **-₹104,758.55** |
| **Monthly Drift** | `2026-10`: 85t, 55%W, +₹155,563.77 \| `2026-11`: 173t, 57%W, +₹355,268.82 \| `2026-12`: 167t, 44%W, **-₹287,468.39** |
| **Entry IST** | `09:15-09:44`: 64t, +₹249,515.00 \| `09:45-10:29`: 91t, -₹76,989.87 \| `10:30-11:59`: 89t, -₹121,898.10 \| `12:00-13:59`: 131t, +₹409,261.80 \| `14:00-14:59`: 50t, -₹236,524.63 |
| **Hold Duration** | `<30s`: 6t (50%W), -₹35,308.12 \| `30-119s`: 51t (22%W), **-₹467,525.95** \| `120-599s`: 180t (50%W), -₹150,780.50 \| `600-1799s`: 151t (60%W), **+₹778,452.15** \| `>=1800s`: 37t (65%W), +₹98,526.62 |

- **Top 5 Winners:** `2026-10-27 22700CE` (686s, `COUNCIL TP`, `+₹92,933.46`); `2026-11-17 25450PE` (270s, `COUNCIL TP`, `+₹82,162.68`); `2026-11-17 25400CE` (900s, `COUNCIL TIME`, `+₹82,126.26`); `2026-11-17 25350CE` (900s, `COUNCIL TIME`, `+₹75,200.63`); `2026-12-08 26150PE` (626s, `COUNCIL TP`, `+₹75,031.45`).
- **Top 5 Losers:** `2026-11-17 25450CE` (390s, `COUNCIL SL`, `-₹68,247.53`); `2026-10-27 22750PE` (32s, `COUNCIL SL`, `-₹44,414.85`); `2026-12-01 25900PE` (81s, `COUNCIL SL`, `-₹40,999.35`); `2026-10-27 22650PE` (17s, `COUNCIL SL`, `-₹40,284.69`); `2026-10-27 22700CE` (75s, `COUNCIL SL`, `-₹40,030.53`).

**Key Structural Diagnosis:** Four of the top 5 losers died in `17–81s` via `COUNCIL SL`, and sub-120s holds (`57t`) lost **`-₹502,834.07`** (`30–119s` has just `22%` win rate), while `>=600s` holds (`188t`) made **`+₹876,978.77`**. Meanwhile, `PE` entries lost `-₹104,758.55` across `220` trades, and `FWD_TRAIL` bled `-₹385,918.61` at a `16.9%` win rate.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `146` recorded December trades (`19` active days):
- **`74` trades (`50.7%`) had `peak_pts > 0` before closing negative**, including **`31`** reaching `>=+5%`, **`7`** reaching `>=+10%`, and **`3`** reaching `>=+15%`.
- **`6` December days** crossed `>0` on closed daily balance and finished `<0` (e.g., `2026-12-23`: closed peak `+₹8,273.40` → close `-₹24,563.98`). On `2026-12-22`, `19` trades lost `-₹63,355.50` gross (`-₹74,962.64` net) with `+₹0.00` closed peak.
- **Reversal Mechanism (2026-12-28 forensics):** On `2026-12-28` (`4` trades, net `+₹17,191.11`), trade 3 (`25250PE`, `10:02:01→10:14:55`) peaked at `+6.00 pts (+5.9%)` before collapsing to `COUNCIL SL` (`-₹22,062.04`). Meanwhile, trade 1 (`25300PE`) peaked at `+12.80 pts (+10.4%)` and settled for `+₹221.98` via `COUNCIL BE_LOCK`, and trade 4 (`25250CE`, `+40.5%` peak) required **`+18%`** to arm `LOCK`. The wide gap between small-profit protection (`BE_LOCK` barely covers fees) and `LOCK` arming (`+18%`) leaves `+5%` to `+15%` winners unprotected against full `-₹18k+` `COUNCIL SL` or `FWD_TRAIL` reversals.

---

## 6. Audit of Isolated Entry-Rule Tests (`results_shadow_comparison.csv`, 44d)

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Lost/Add ≥20% | Stress Δ ₹ | Verdict |
|---|---:|---:|---:|---:|---|---:|---|
| **`failed_thrust`** | **+93,729.32** | **+47,589.98** | **+46,139.34** | **+46,801.99** | **0 / 0** | +104,558.35 | **Pass (best clean filter)** |
| **`trend_conflict`** | **+135,652.19** | +91,693.70 | +43,958.49 | **+83,068.15** | 1 / 0 | +163,148.98 | Mixed (kills 1 runner) |
| `failed_followthrough` | -97,155.07 | -98,638.29 | +1,483.22 | -83,748.40 | 1 / 0 | -96,181.45 | Reject |
| `premium_refusal` | -35,245.00 | -35,245.00 | +0.00 | +0.00 | 0 / 0 | -33,455.07 | Reject |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | +0.00 | No-op |
| `unconfirmed_recovery` | -64,986.89 | -64,129.70 | -857.19 | +7,503.18 | 2 / 0 | -27,329.93 | Reject |

Only `failed_thrust` (`AvoidedL/RefusedW: 16/10`, `-3` red days, `CashPath +₹17,177.96`, `ExBest +₹65,835.66`, `0/0` `>=20%` runners lost) and `trend_conflict` (`37/25`, turns Strict 31d slightly positive `+₹11,928.78`, `ExBest +₹115,831.33`, but sacrifices `1` `>=20%` runner) improve both halves. Crucially, **neither rule rescues Later 22d**, which stays deeply negative at `-₹272,179.18` (`failed_thrust`) and `-₹274,360.03` (`trend_conflict`).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day):** `conductor_m` (`+₹4,963.65`) beats `random_entry` (`-₹3,867.07`, corr `-0.164`) by `+₹8,830.72/day` and `futures_only` (`+₹3,091.18`, corr `0.162`) by `+₹1,872.47/day`, but beats live `conductor` (`+₹4,868.36`, corr `0.395`) by just **`+₹95.29/day`** — statistically indistinguishable noise given a `-₹350k` drawdown.
- **Clone Cluster Overlap:** Exact-entry `(day, int_sec, key)` Jaccard overlap is **`100.0%` (`425/425`)** with `conductor_ts`, `conductor_rt`, `conductor_f2`, and `conductor_alt`; **`96.0%`** (`409/425 vs 410`) with `conductor_xs`; and **`95.9%`** (`423/425 vs 439`) with `conductor_f8`. Five books run identical entries.
- **Overfitting Risk (`HIGH`):** Filtering out `14:00–14:59` (`-₹236.5k`) or `09:45–11:59` (`-₹198.9k`) via arbitrary IST clock walls, or cherry-picking `DIRECTIONAL`+`WARMING` on 45 days across a 5-way clone cluster, is pure in-sample curve-fitting.

---

## 8. Ranked Concrete Improvement Proposals (If Tested on a Clean Successor)

1. **Structural Peak-Protection Tier (`+10%` Soft Floor / Fix `COUNCIL FWD_TRAIL` Bleed):**  
   *Mechanism:* Replace/tighten the `+18%` `LOCK` arming gap with a stepped mechanical floor once MFE reaches `+8%` to `+10%` (locking `+2%` to `+3%` net of fees, instead of `+0%` `BE_LOCK`), and audit why `COUNCIL FWD_TRAIL` loses `-₹4,649.62/trade` at `16.9%` win rate (`83t`).  
   *Expected Benefit & Risk:* Targets the `31` Dec trades that reversed from `>=+5%` (`7` from `>=+10%`) and the `-₹385.9k` `FWD_TRAIL` bleed. *Runner risk:* Moderate—tight stops at `+8%` can clip `20%+` runners if trailed too tightly on pullbacks; requires testing `>=20%` runner retention (`<=1` lost). *Execution:* Must use `sweep` exit depth with whole-lot rounding.
2. **Deploy `failed_thrust` (+ Optional `trend_conflict`) Entry Gating + Structural `PE` / Microstructure Audit:**  
   *Mechanism:* Activate `failed_thrust` (proven `+₹47.6k` early / `+₹46.1k` later / `+₹46.8k` strict, `0/0` runners lost) as a mechanical anti-whipsaw entry filter rather than clock cutoffs, and investigate why `30–119s` holds (`51t`, `22%W`, `-₹467.5k`) and `PE` triggers (`220t`, `-₹104.8k`) fail immediately on entry.  
   *Expected Benefit & Risk:* Cuts fast `COUNCIL SL` stop-outs (`-₹1.04M` total) without time-of-day overfitting. *Runner risk:* Zero for `failed_thrust` (`0/0` lost); `trend_conflict` risks losing ~1 runner per 44d. *Execution:* Evaluated strictly on whole-lot `sweep` fills.
3. **Daily Loss / Consecutive-SL Circuit Breaker & Clone De-Duplication:**  
   *Mechanism:* Cap intraday damage after `2` consecutive `COUNCIL SL` hits or `-₹25,000` realized closed loss (targeting days like `2026-12-22`: `19` trades, `-₹74,962.64` net) and retire redundant 100%-overlap clone tags (`conductor_m/ts/rt/f2/alt` consolidated to at most one control).  
   *Expected Benefit & Risk:* Prevents the `6` Dec positive-peak-to-loss day reversals and caps `-₹350k` multi-week drawdowns. *Runner risk:* Low if triggered only after realized SL damage, though misses late-day rebounds. *Execution:* Account-level state gate, zero extra slippage/fees.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation: `RETIRE_CANDIDATE`.** Retire `conductor_m` from capital consideration and collapse the 5-way 100% clone cluster (`conductor_m`, `ts`, `rt`, `f2`, `alt`). If retained in shadow logs at all, treat it strictly as a zero-capital diagnostic tag (`main`-tier vs live `conductor`).
- **Pre-Registered OOS Acceptance Bar (required for any successor variant testing Proposals 1–3):**
  - **Sample Size:** Minimum **`30` consecutive trading days** (`>=200` closed trades) strictly out-of-sample (post-`2026-12-28`).
  - **Execution & Accounting Basis:** **`strict whole-lot`**, `account_after_fees`, **`sweep/sweep` depth** (no `touch`-only credit).
  - **Primary Pass Criteria (ALL must hold):** (1) Net P&L `> +₹1,500/day` **and** `ex-best-2 > ₹0`; (2) Green days `>= 50%` with positive median day; (3) Max DD `<= ₹1,00,000` (`1.0x` daily capital); (4) Peak-to-loss reversals from `>=+10%` reduced by `>= 60%` while preserving `>= 85%` of `>=+20%` runners; (5) Outperforms live `conductor` by `>= +₹1,000/day` net of fees.
  - **Kill Criteria:** Auto-terminate immediately if running 15-day OOS strict whole-lot net P&L `< -₹40,000` or Max DD breaches `-₹1,20,000`.
