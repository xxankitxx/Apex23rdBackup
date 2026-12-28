<!-- Agent 059 | target=edge_gate_only | kind=original_book | cluster=01_live_pair_and_edge | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:34:11 IST -->

# Independent Research Audit #059: `edge_gate_only` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: HIGH · Overfitting Risk: HIGH)**

`edge_gate_only` fails every out-of-sample, tail-sensitivity, and benchmark test. Its headline 45-day fee-only net (`+102,632.60`) masks severe depth-slippage sensitivity (depth-modeled Base `+77,273.95`), a **negative median day (`-3,161.33`)**, and catastrophic drawdown (`-183,773.57`, 1.84× daily reset capital). Excluding just its best 2 days turns 45d net to **`-120,802.53`**. Worse, its primary outlier (`2026-10-23`, `+149,769.60`) occurred *inside* the 6-day `19–27 Oct` calibration window used to fit `buyer_edge_gate`. Out-of-sample, the book lost **`-62,965.03`** (`-74,935.99` depth-modeled) in the Later 23d, **`-160,301.61`** in December (33% win rate), and **`-39,959.54`** (`-61,473.32` depth-modeled) under strict whole-lot sizing. It is a **94.5% entry subset of `edge_gate_trail`** and trails `conductor` (`-2,587.63/day`) and `futures_only` (`-810.45/day`).

| Metric | All 45d (Fee-Only) | All 45d (Depth Base) | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | Dec Live Paper (14d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | +102,632.60 | +77,273.95 | +165,597.63 *(Base +152,209.94)* | -62,965.03 *(Base -74,935.99)* | -160,301.61 *(45d Dec)* | -39,959.54 *(Base -61,473.32)* |
| **Gross / Fees (₹)** | +136,181.50 / +33,548.90 | — | +182,237.25 / +16,639.62 | -46,055.75 / +16,909.28 | Fees +13,076.61 | -16,815.50 / +23,144.04 |
| **Avg / Med Day (₹)** | +2,280.72 / -3,161.33 | +1,717.20 / — | +7,527.16 / +397.37 | -2,737.61 / -3,259.22 | — | -1,248.74 / -1,854.47 |
| **Ex-Best-2 Days (₹)** | -120,802.53 | — | -18,981.84 | -170,365.56 | — | -148,434.94 |
| **Max Drawdown (₹)** | -183,773.57 | — | -70,789.55 | -183,773.57 | — | -168,961.39 |
| **Closes (W/L, Loss%)** | 120 (58/62, 51.7%) | — | 58 (35/23, 39.7%) | 62 (23/39, 62.9%) | 49 (33% W) | 86 (39/47, 54.7%) |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Code & Role**: `apex/engine/paper.py` → `buyer_edge_gate` (lines 867–887), Cluster `01_live_pair_and_edge`, Family `Gamma gate control`. Adds the gamma-to-theta buyer edge filter onto the spot-level exit book **without** a premium bracket (`_premium_book_exit` / `_hard_stop_gain_trail` absent).
- **Exact Gate Equation**: Reads `gt_min = book.p.get("gt_min") or 0.0`, 30-min spot realised variance per minute `v = ctx["edge"]["v_min30"]`, `gamma`, and `theta_min`. Rejects entry if:
  $$\text{ratio} = \frac{0.5 \times \gamma \times v_{\text{min30}}}{|\theta_{\min}|} < \text{gt\_min}$$
- **Calibration Origin (In-Sample Bias)**: The docstring in `paper.py` explicitly documents that `ratio >= 0.5` was fit on a **6-day study (`19–27 Oct`, 104 entries)** *under the bracket exit* (`+3.5%` mean; LODO `>= +3.0%`), not under index-level exits.
- **Prior Unverified Hypothesis**: Replace `v_min30` with completed 1-minute spot returns removing isolated stale-price jumps while keeping `gt_min` fixed. **Doc 207/210 selected rule**: `NONE — no candidate qualified`.
- **Doc 192 §9 Baseline (30-sess, 12 Nov–24 Dec)**: Lost `40 of 77` trades (`15 of 24` losing days), avg `-0.42`, ex-best2 `-1.12`; same buys as `apex_edge` exited via index levels (`17` impulse stops at `-18.1%`, `17` trails at `-4.0%`).

---

## 3. 45-Day Replay Stability

- **Execution Basis Warning**: Native 45d replay (`results_native_daily.csv`) uses `source/source` fills (`fee_only`, `Sweep/Touch = 0/0`), excluding depth slippage. Comparing fee-only (`+102,632.60`) against depth-modeled `Base` (`+77,273.95`) reveals a **`-25,358.65` slippage drag (`~₹211.32/trade`)**, on top of **`+33,548.90` in fees** (24.6% of gross). *(Note: Defective `19 Oct` `+35,112.26`, 3 closes, is properly excluded; `0` stale exits; `30` gap trades.)*
- **Half-Split Collapse**:
  - **Early 22d (≤20 Nov)**: `+165,597.63` (`12G/10R/0I`, 39.7% loss), driven overwhelmingly by `2026-10-23` (`+149,769.60`, **90.4%** of Early net and **145.9%** of 45d net). Ex-best-2 is already negative (`-18,981.84`).
  - **Later 23d (≥23 Nov)**: Collapses to **`-62,965.03`** (`6G/14R/3I`, **62.9% loss**, Max DD **`-183,773.57`**, ex-best-2 **`-170,365.56`**). Even the lone big day (`2026-11-25`, `+73,665.53`) could not arrest the bleed.
  - **21–24 Dec (4d)**: **`-45,136.47`** (`-11,284.12/day`, `0G/3R/1I`, **71.4% loss**; worst `2026-12-23` `-25,002.73`).
  - **Strict Whole (32d)**: **`-39,959.54`** (`-61,473.32` depth-modeled), `12G/17R/3I`, `54.7%` loss, Max DD `-168,961.39`, ex-best-2 `-148,434.94`.

---

## 4. Trade-Level Forensics

- **Exit Reasons**:
  - **`TRAIL` (21t, 14.3%W)**: **`-94,727.96`** (`-4,510.86/t`). Massive structural leak—trailing exits stop out losers late while failing to protect mid-sized gains.
  - **`STOP (impulse origin ...)`**: Because there is no premium hard stop, single stops bleed `-23k` to `-27.6k`. The **top 5 losers are all impulse-origin stops**, totaling **`-125,718.97`**: `2026-11-19 25200PE` (`-27,576.71`), `2026-10-26 22600PE` (`-25,388.04`), `2026-12-18 25700PE` (`-25,305.32`), `2026-10-22 22700PE` (`-24,122.84`), `2026-12-23 25400CE` (`-23,326.06`).
  - **`TIME (15:00 book flatten)` (3t, 33.3%W)**: `-6,089.67`.
  - **`BOOK` / `TARGET` / `LOCK +18%`**: Account for all top 5 winners (`2026-10-23 22850PE` `+61,468.69` at PDL; `2026-10-23 22450CE` `+55,640.93` at 22500; `2026-12-03 25850PE` `+53,393.53` target; `2026-11-25 25750CE` `+40,112.03` target; `2026-11-25 26000PE` `+33,553.50` at 25800)—every one armed `locked +18%` before hitting a spot target/level.
- **Regimes (`results_shadow_regimes.csv`)**: *(Note: native daily summary reports `0` `>=20%` fills due to `source_before_fees` mode, whereas depth-modeled shadow regimes log `11` `>=20%` trades.)* Profit is hyper-concentrated in **`UNCERTAIN`** (`19t, 9W/10L, +133,426.80`; Strict `+32,008.34`, `3` `>=20%`). The book **loses** in `DIRECTIONAL` (`49t, 23W/26L, -43,565.01`, Ex-best `-82,399.90`, Strict `-39,405.79` despite `5` `>=20%` runners) and `RANGE` (`12t, 5W/7L, -37,661.55`). In Strict Whole replay, **every regime except `UNCERTAIN` is negative** (`COMPRESSION -3,573.18`, `WARMING -27,726.43`, `EXHAUSTION -2,599.64`, `BREAKOUT -7,935.95`).
- **Side & Monthly Drift**: `CE` (`53t, 51%W, +65,305.15`) outperforms `PE` (`67t, 45%W, +37,327.45`). Monthly P&L decays sharply: `2026-10` `+113,887.74` (28t, 54%W) → `2026-11` `+149,046.47` (43t, 60%W) → **`2026-12` `-160,301.61` (49t, 33%W)**.
- **IST Time-of-Day & Hold Duration**:
  - IST: `09:15–09:44` (`+71,346.01`, 41t, 46%W) and `12:00–13:59` (`+118,873.23`, 21t, 62%W) carry the book, while `09:45–10:29` (`-57,397.38`, 25t, 44%W), `10:30–11:59` (`-3,698.46`, 23t), and `14:00–14:59` (`-26,490.80`, 10t, 40%W) bleed. **Overfit warning**: Filtering by clock windows (`09:45–10:29` or `14:00+`) is arbitrary hindsight overfitting; only structural fixes (e.g., `v_min30` open-spike bias) are valid.
  - Hold Duration: Trades `<120s` are catastrophic—`<30s` (`6t, 0%W, -31,608.34`) + `30–119s` (`12t, 8%W, -67,319.26`) = **`18t, 5.6%W, -98,927.60`**. Profits come strictly from `600–1799s` (`43t, 63%W, +199,442.35`), while `>=1800s` (`28t, 46%W, -14,196.32`) bleeds theta into stops/15:00 flatten.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `46` recorded Dec trades (`14` active days, `pnl_rs(gross)`):
- **`29` of `46` trades (63.0%)** reached `peak_pts > 0` and ended negative: **`16`** reached `>=+5%`, **`4`** reached `>=+10%`, and **`0`** reached `>=+15%`.
- **`5` of `14` Dec days** had a closed positive balance before ending red—e.g., `2026-12-23` (`+4,680.00` peak → `-23,006.75` close), `2026-12-24` (`+26,598.00` peak → `-2,535.00` close, a ₹29,133 reversal), and `2026-12-28` (`+12,363.00` peak → `-8,794.50` close).
- **2026-12-28 Autopsy**: Trade 1 (`09:45:32` `25350PE`) hit `+19.1%` peak, armed `LOCK +18%`, and exited `BOOK at 25200` for `+12,363.00`. Trade 2 (`10:14:54` `25300PE`, same PE side 25 min later) peaked at `+0.55 pts (+0.5%)` and hit `STOP (impulse origin 25241.0)` in 152s for **`-21,157.50`**.
- **Root Cause**: An unprotected **`+5%` to `+17.9%` dead zone**. Because `LOCK` only arms at `+18%` and there is no `_hard_stop_gain_trail` or `_premium_book_exit`, trades gaining `+5%` to `+14.9%` (`16` trades in Dec) sit unprotected until `TRAIL` or a `-20k` impulse-origin stop reverses them into full losses.

---

## 6. Audit of Isolated Rule Tests (Doc 207/209)

Depth-modeled `Base`: All `+77,273.95`, Early `+152,209.94`, Later `-74,935.99`, Strict `-61,473.32`.

| Rule | All 45d Δ ₹ | Early 22d Δ ₹ | Later 23d Δ ₹ | Strict 32d Δ ₹ | Stress Δ ₹ (All) | Lost/Add ≥20% | ExBest Δ ₹ (All) | Verdict |
|---|---:|---:|---:|---:|---:|---|---:|---|
| `failed_followthrough` | **+46,491.99** | **+32,668.39** | **+13,823.60** | **+33,680.87** | **+46,072.51** | **0/0** | **+26,917.02** | Best rule, still loses Later/Strict |
| `failed_thrust` | -60,213.02 | -108,648.70 | +48,435.68 | -9,389.32 | -46,495.32 | 3/0 | -88,613.91 | Reject (destroys Early & runners) |
| `trend_conflict` | +9,211.41 | +22,280.86 | -13,069.45 | +10,251.26 | +29,217.00 | 5/0 | -21,948.82 | Reject (fails Later, -5 runners) |
| `unconfirmed_recovery` | -57,866.16 | +26,193.56 | -84,059.72 | -3,555.85 | -29,525.11 | 6/0 | -89,082.22 | Reject (collapses Later, -6 runners) |
| `premium_refusal` / `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 | Non-binding (0 impact) |

Only **`failed_followthrough`** (`AvoidedL/RefusedW = 0/0`, `Direct +38,967.26`, `CashPath +7,524.73`) improved both Early (`+32.7k`) and Later (`+13.8k`) and Strict (`+33.7k`) without losing `>=20%` runners (`0/0`) and held up under stress (`+46.1k`). Yet even with `failed_followthrough`, **Later 23d remained `-61,112.39`** and **Strict 32d remained `-27,792.45`**, justifying Doc 207/210's `no candidate qualified`.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Comparison (45d avg/day)**: `edge_gate_only` (`+2,280.72/d` fee-only; `+1,717.20/d` depth) vs `conductor` (`+4,868.36/d` account after fees → **`-2,587.63/d`**), `futures_only` (`+3,091.18/d` → **`-810.45/d`**), `random_entry` (`-3,867.07/d` → `+6,147.79/d`). Ex-best-2 (`-120,802.53` over 43d = `-2,809.36/d`), `edge_gate_only` performs near `random_entry`.
- **Daily Correlations**: `0.565` vs `conductor`, `-0.167` vs `futures_only`, `0.040` vs `random_entry`.
- **Clone Overlap (Jaccard ≥25%)**: **`edge_gate_trail` 94.5%** (`120/120` vs `127` — exact entry subset!), `apex_edge` **82.1%** (`110/120` vs `124`), `conductor_pl` **65.7%**, `conductor_pf` **59.7%**, `conductor` **59.4%**, `conductor_pp` **56.1%**.
- **Overfitting Risk: HIGH**. `gt_min` was fit on 6 days (`19–27 Oct`) under a different exit; 1 day inside that sample (`2026-10-23`) exceeds total 45d profit; OOS collapses (`-63k` Later, `-160k` Dec).

---

## 8. Ranked Concrete Improvement Proposals (If Re-Tested in Shadow)

1. **Close the `+5%`–`+17.9%` Reversal Gap & Cap Impulse-Origin Stops (Structural Exit Overlay)**
   - *Mechanism*: Add a hard premium stop at `-13%` (capping `-18%` to `-27.6k` impulse-origin stops) and a 20s-smoothed stepped profit lock (`+1%` floor once smoothed MFE reaches `+8%`; `+5%` floor at `+12%`), retaining `BOOK`/`TARGET` and `+18%` lock above `+18%`.
   - *Benefit*: Directly addresses `29/46` Dec peak-to-loss reversals (`16` at `>=+5%`, `4` at `>=+10%`, `0` at `>=+15%`) and the `-125.7k` top-5 impulse-stop tail.
   - *Runner-Destruction Risk*: **Medium** — tight breakeven stops can cut slow runners that retest entry before expanding. Mitigated by 20s smoothing; must lose `<= 1` `>=20%` runner.
   - *Execution Realism*: Must be evaluated on `sweep` depth fills (not `fee_only` or `touch`), as higher stop frequency incurs `~₹211/trade` slippage + `~₹280` fees.

2. **Adopt `failed_followthrough` + Post-Impulse-Stop Same-Side Structural Cooldown**
   - *Mechanism*: Enable `failed_followthrough` (`+46.5k` 45d, `0/0` lost `>=20%` runners) and enforce a structural cooldown blocking same-direction re-entry after a `STOP (impulse origin)` until spot forms a new swing/level (no clock cutoffs).
   - *Benefit*: Targets the `<120s` instant-stop cluster (`18t, 5.6%W, -98.9k`) and prevents `2026-12-28`-style same-side blowups (`+12.4k` → `-21.2k`) and `5` Dec green-to-red day flips.
   - *Runner-Destruction Risk*: **Low** (`failed_followthrough` lost `0` `>=20%` runners; cooldown applies only after an impulse stop on the failed side).
   - *Execution Realism*: Verified `+46,072.51` Stress Δ under depth-modeled fills; reduces fee/slippage churn.

3. **Stale-Tick & Gap-Winsorized `v_min30` Estimator in `buyer_edge_gate`**
   - *Mechanism*: Compute `v_min30` exclusively from completed 1-minute spot bars with isolated gap/stale-quote jumps (>3σ single-bar spikes) excluded, keeping `gt_min` fixed.
   - *Benefit*: Stops artificial `v_min30` inflation after gaps (`30` gap trades) or opening noise from green-lighting `RANGE` (`-37.7k`) and `DIRECTIONAL` (`-43.6k`) losers.
   - *Runner-Destruction Risk*: **Medium** — clipping genuine breakout bars can understate variance and block `09:15–09:44` / `UNCERTAIN` winners; reject unless flipped decisions show net positive P&L on fresh post-gap quotes.
   - *Execution Realism*: Pure entry filter; saves ~₹490/trade in fees + depth slippage on skipped trades.

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`**
Retire `edge_gate_only` from live/paper capital allocation immediately. It is structurally dominated by `conductor` and `edge_gate_trail` (94.5% overlap), shows severe OOS decay (`-160k` Dec, `-63k` Later 23d, `-40k` Strict whole), and has no qualifying isolated rule in Doc 207/210.

**Pre-Registered OOS Acceptance Bar (Required to Un-Retire Any Improved Variant)**:
- **Sample**: Minimum **30 consecutive forward trading days** (`>= 60` valid closes), **strict whole-lot sizing**, evaluated strictly on **depth-modeled `sweep` fills after fees** (no `touch` or `fee_only` scoring).
- **Pass Criteria (ALL required)**:
  1. Net after-fee `sweep` P&L `> +₹2,500/day` **and** beats `futures_only` (`+3,091.18/d`) or adds uncorrelated alpha (`daily corr < 0.45` vs `conductor` with positive marginal Sharpe).
  2. **Ex-best-2 days P&L `> 0`** (eliminating 2-day lottery dependency).
  3. **Max DD `> -₹60,000`** (`< 0.6×` daily capital) and **Median day `> 0`**.
  4. **Runner retention**: `>=20%` runner loss `<= 1` vs baseline; Dec-style peak-to-loss reversals (`>=+5%` peak ending negative) `< 15%` of trades.
- **Kill Criteria**: Immediate permanent retirement if after 15 OOS days cumulative `sweep` net `< -₹30,000`, Ex-best-2 `< -₹25,000`, or Jaccard overlap with `edge_gate_trail` remains `> 85%` without outperforming it after fees.
