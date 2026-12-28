<!-- Agent 023 | target=conductor_d1 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:27:49 IST -->

# Independent Research Audit — `conductor_d1` (Agent #023)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE`** (Confidence: **HIGH** | Overfitting Risk: **HIGH**)

`conductor_d1` (`policy="prexp"`) is a structurally net-negative extension of `conductor`. Although 45-day net P&L appears positive at **+₹100,399.32**, that headline is entirely an artifact of early-sample directional CE tape and a single outlier session (**2026-11-17: +₹212,308.72**, 211% of total 45d net). Excluding the best 2 days yields **-₹220,140.29**, strict whole-day execution yields **-₹79,910.89**, and Later 23d (≥23 Nov) collapses to **-₹295,890.21** with a **-₹343,072.18** max drawdown (3.43× the ₹1,00,000 daily reset capital). Relative to base `conductor` (+₹4,868.36/day), appending `thr_sis` and `thr_hw` destroys **-₹2,637.26/day** of expectancy. This aligns with Doc 192 §9 (`Retire: safe now`) and Doc 207/210 (`NONE — no candidate qualified`).

| Metric / Window | Days | Net ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | Ex-Best-2 ₹ | Max DD ₹ | Loss% (W/L) | ≥20% Runners |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| **All 45d** | 45 | +100,399.32 | +255,414.25 | +155,014.93 | +2,231.10 | -1,158.13 | -220,140.29 | -343,072.18 | 47.3% (289/259) | 36 |
| **Early 22d (≤20 Nov)** | 22 | +396,289.53 | +483,164.50 | +86,874.97 | +18,013.16 | +4,185.35 | +75,749.92 | -45,923.04 | 41.1% (168/117) | 19 |
| **Later 23d (≥23 Nov)** | 23 | -295,890.21 | -227,750.25 | +68,139.96 | -12,864.79 | -13,712.51 | -375,316.09 | -343,072.18 | 54.0% (121/142) | 17 |
| **21–24 Dec** | 4 | -144,465.50 | -134,228.25 | +10,237.25 | -36,116.38 | -43,506.22 | -141,675.88 | -161,975.08 | 60.4% (21/32) | 2 |
| **Strict Whole** | 32 | -79,910.89 | +20,952.75 | +100,863.64 | -2,497.22 | -8,705.17 | -338,357.38 | -322,331.98 | 49.3% (189/184) | 25 |
| **vs `conductor` (45d)** | 45 | — | — | — | **-2,637.26** | — | — | — | — | — |
| **vs `futures_only` (45d)** | 45 | — | — | — | **-860.08** | — | — | — | — | — |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Code & Mechanics (`apex/engine/conductor.py`, lines 1084, 1649–1756, 2258)**: `conductor_d1` belongs to Cluster `02_conductor_and_summit` (Family: Pre-expiry additions) under policy tag `prexp`. In `shadow_members`, `EXTRA_POOL["prexp"] = ("thr_sis", "thr_hw")` appends `thr_sis` and `thr_hw` after the live pool's own fillers as **tier-2 shadow fillers** (`tier=2`, `standing="low"`, `rule=None`, `bench=False`). They enter only while the account is flat, hand over to main-family (tier-1) books on conflict, and sit last on same-tick ties. Crucially, the `prexp` policy callback refuses nothing (`lambda trig, m, t, taken, books: None`).
- **Prior Unverified Hypothesis (Doc 209)**: When `thr_sis` and `thr_hw` coincide, compare heavyweight breadth excluding shared financial exposure and take the cheaper eligible full-size offer on independent confirmation (risk: discarding a genuine sector lead; falsification: reject if collisions do not occur or selection loses on collision dates).
- **Pre-Existing Evidence (Doc 192 §9)**: Across a 30-session sweep (12 Nov–24 Dec), added thrust books lost **198 of 335** trades, **21 of 28** days, averaging **-0.70** (ex-best-2 **-1.21**) before costs — confirming `thr_sis`/`thr_hw` are negative-EV additions rather than benign idle fillers.

---

## 3. 45-Day Replay Stability

Excluding defective 19 Oct (`+₹195,042.50`, 15 closes), `conductor_d1` exhibits severe instability across every out-of-sample and execution-realism lens:

1. **In-Sample vs Out-of-Sample Collapse**: Early 22d delivered `+₹18,013.16/day` (12G/10R, median `+₹4,185.35`, Max DD `-₹45,923.04`). Later 23d reversed by **-₹30,877.95/day** to `-₹12,864.79/day` (7G/15R/1 Idle, median `-₹13,712.51`), accelerating to `-₹36,116.38/day` during 21–24 Dec.
2. **Tail Dependency**: Over 45d, 19 green vs 25 red days leaves median day negative (`-₹1,158.13`). Removing the best 2 sessions collapses 45d P&L by **-₹320,539.61** (to `-₹220,140.29`), and Later 23d ex-best-2 sinks to `-₹375,316.09`.
3. **Fee & Fill-Realism Fragility**: Total fees of **+₹155,014.93** consume **60.7%** of 45d gross (`+₹255,414.25`). On the 32d Strict Whole window, gross profit is a razor-thin `+₹20,952.75`, which `+₹100,863.64` in fees turns into `-₹79,910.89` net. Furthermore, only **234 of 548 (42.7%)** closes are `sweep/sweep`; **314 (57.3%)** rely on optimistic `touch` pricing on at least one leg (`sweep/touch`: 117, `touch/sweep`: 99, `touch/touch`: 98; summary `234/412`), with 1 stale exit and 0 gap trades.

---

## 4. Trade-Level Forensics

- **Exit Reasons**: Losses are dominated by **`COUNCIL SL`** (78 trades, **0.0% win**, **-₹1,320,766.68**, avg `-₹16,932.91`, fees `+₹21,582.43`) and **`COUNCIL FWD_TRAIL`** (104 trades, **14.4% win**, **-₹587,719.96**, avg `-₹5,651.15`, fees `+₹26,750.46`), alongside hard premium stops (`-10.0%` to `-10.2%`, 16 trades, **-₹169,244.73**). Together these three wipe out `COUNCIL TP` (10t, `+₹596,378.05`), `COUNCIL STALL_LOCK` (85t, `+₹532,520.49`), `COUNCIL TIME` (13t, `+₹331,365.15`), and `COUNCIL BE_LOCK` (80t, 95%W, `+₹224,954.03`). `COUNCIL STALL` lost `-₹13,592.47` (26t, 42.3%W); `TIME (max hold 30 min)` netted `+₹33,012.60` (23t, 60.9%W); `TAKEOVER by ts_c20_9y` netted `+₹32,575.85` (12t, 66.7%W).
- **Regimes**: Only `DIRECTIONAL` (`+₹239,037.82`; ex-best `+₹46,079.73`; strict `+₹187,728.14`; 12 ≥20% runners) and `WARMING` (`+₹126,795.33`; ex-best `+₹25,256.54`; strict `+₹14,645.64`) are genuinely positive. `COMPRESSION` (`+₹35,686.57` gross-of-outliers) turns deeply negative ex-best (`-₹60,897.70`) and strict (`-₹129,309.70`). `UNCERTAIN` (`-₹103,033.38`), `BREAKOUT` (`-₹102,714.30`), `RANGE` (`-₹82,845.80`), and `EXHAUSTION` (`-₹27,550.72`) all bleed across ex-best and strict views.
- **CE vs PE & Monthly Drift**: Extreme directional skew — `CE` (262t, 58%W, **+₹377,429.91**) vs `PE` (286t, 48%W, **-₹277,030.59**). Monthly progression shows uninterrupted degradation post-November: `2026-10` (`+₹103,934.28`, 102t, 55%W) → `2026-11` (`+₹276,528.92`, 233t, 58%W) → `2026-12` (**-₹280,063.88**, 213t, 46%W, fees `+₹55,274.38`).
- **IST Time-of-Day & Hold Duration**: Gains cluster in `12:00–13:59` (`+₹436,186.42`, 167t, 60%W) and `09:15–09:44` (`+₹164,524.73`, 84t, 55%W), while `09:45–10:29` (`-₹147,233.26`, 45%W), `10:30–11:59` (`-₹103,489.45`, 50%W), and `14:00–14:59` (`-₹249,589.12`, 49%W) bleed heavily. Hold duration reveals severe fast-stop adverse selection: `<30s` (`-₹35,308.12`, 6t, 50%W), **`30–119s` (`-₹503,047.79`, 63t, 25%W)**, and `120–599s` (`-₹253,462.14`, 246t, 52%W) lose **-₹791,818.05** combined, whereas `600–1799s` (`+₹790,892.12`, 188t, 61%W) and `>=1800s` (`+₹101,325.25`, 45t, 60%W) generate all profits.
- **Top 5 Winners / Losers**: Top winners (`+₹75,031.45` to `+₹92,933.46`) held 270s–900s via `COUNCIL TP`/`COUNCIL TIME`, with **3 of 5 occurring on 2026-11-17** (`+₹239,489.57`). Top losers (`-₹40,030.53` to `-₹68,247.53`) were all `COUNCIL SL` exits, **4 of 5 dying within 17s–81s** (three on `2026-10-27`, one on `2026-12-01`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across **216 December trades (19 active days)**, **`109` trades (50.5%) reached `peak_pts > 0` before closing negative**, including **`38` reaching `≥+5%`**, **`10` reaching `≥+10%`**, and **`5` reaching `≥+15%`**. Closed daily balance went `>0` and finished `<0` on **8 Dec days**, notably Dec 21 (peak `+₹39,204.75` → close `-₹42,383.25`), Dec 23 (peak `+₹8,273.40` → close `-₹24,563.98`), and Dec 28 (peak `+₹43,063.35` → close `-₹31,226.33`).

**Autopsy of 2026-12-28 (27 closes, ₹74,289.68 intraday peak-to-close giveback)**:
1. **Morning Peak Built by Tier-1 / Targets**: Early trades captured `+₹17,368.99` (`09:45 25350PE`, `+20.6%` target), `+₹13,119.92` (`09:42 25200CE`, `TAKEOVER by apex_edge`), and `+₹39,788.61` (`10:17 25250CE`, peaked `+60.7%` before `COUNCIL GIVEBACK`).
2. **`BE_LOCK` Fee/Slippage Erosion on +10%–15% Peaks**: Five morning trades peaked `+10.4%` to `+15.5%` (`09:16 25300PE`, `09:21 25300PE`, `09:31 25200CE`, `09:36 25300PE`, `09:57 25250PE`) only to exit via `COUNCIL BE_LOCK` for `+₹624.42`, `+₹221.98`, `+₹1,455.73`, **`-₹2,153.52`** (net loss after +15.2% MFE!), and `+₹1,976.45` — capping asymmetric upside while leaving downside uncapped.
3. **Rapid `COUNCIL SL` & Revenge Re-Entry Cluster**: Five stops in 53 minutes (`10:05 25300PE -₹13,377.49`, `10:10 25250PE -₹21,564.57`, `10:34 25400PE -₹18,586.84`, `10:46 25400PE -₹19,284.02`, `10:58 25350CE -₹15,405.52`) bled **-₹88,218.44**, including immediate re-entry into `25400PE` two minutes after an `-₹18.6k` stop-out.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 44d Base `+₹85,375.52`)

**Zero isolated rules passed Doc 207/210 qualification**:

| Rule | All Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | Lost/Add ≥20% | Ex-Best Δ (All / Later) | Verdict / Failure Mode |
|---|---:|---:|---:|---:|---|---:|---|
| `trend_conflict` | +79,077.81 | +54,198.34 | +24,879.47 | +26,860.76 | **2/0** | +60,579.17 / +6,380.83 | Rejected: clips 2 ≥20% runners; Later still `-286k`, Strict `-68k`, Later CashPath `-2,011.81` |
| `failed_thrust` | +66,305.42 | +17,739.94 | +48,565.48 | +25,949.77 | **1/0** | +34,071.46 / +27,816.10 | Rejected: clips 1 ≥20% runner; Early Ex-Best Δ `-14,494.02`, Strict Ex-Best Δ `-6,284.19`, Later `-262k` |
| `failed_followthrough` | -101,935.66 | -74,364.78 | -27,570.88 | -98,312.09 | 2/0 | -131,516.20 / -41,259.54 | Destructive on all 4 splits; CashPath `-103,992.21` |
| `unconfirmed_recovery` | -59,486.20 | -32,788.35 | -26,697.85 | -894.17 | 2/0 | -84,079.85 / -51,291.50 | Destructive; refuses 44W vs 38L |
| `premium_refusal` | -29,509.84 | -29,509.84 | +0.00 | +0.00 | 0/0 | -29,509.84 / +0.00 | Refused 2 early winners, zero effect later |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 / +0.00 | Inert (no triggers matched) |

Even `trend_conflict` and `failed_thrust` (which improve both halves nominally) fail because they destroy ≥20% runners, rely heavily on path effects (`+22.3k` and `+26.8k` CashPath), and still leave Later 22d at `-₹286,034.54` and `-₹262,348.53`.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Drag**: `conductor_d1` (`+₹2,231.10/day`) underperforms `conductor` (`+₹4,868.36/day`) by **-₹2,637.26/day** and `futures_only` (`+₹3,091.18/day`) by **-₹860.08/day**, beating only `random_entry` (`-₹3,867.07/day`, by `+₹6,098.16/day`) solely because it inherits the live `conductor` core.
- **Clone Overlap**: Exact-entry `(day, int_sec, key)` Jaccard overlap is **74.4%** (`415/548` vs `425`) against `conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, and `conductor_alt`, and **72.3%** (`414/548` vs `439`) against `conductor_f8`. Daily Pearson correlation vs `conductor` is only **0.347** (`0.172` vs `futures_only`, `-0.098` vs `random_entry`). Thus, the ~133 non-overlapping `thr_sis`/`thr_hw` entries plus induced cash-path divergence explain the entire `-₹2,637/day` performance destruction.
- **Overfitting Risk: HIGH**. Filtering post-hoc by clock window (`12:00–13:59`), CE-only, or regime (`DIRECTIONAL`/`WARMING`) would severely overfit 45 days of noisy regime drift.

---

## 8. Ranked Concrete Improvement Proposals

1. **Retire `EXTRA_POOL["prexp"]` (`thr_sis`/`thr_hw` Removal — Structural Fix)**
   - *Mechanism*: Clear `EXTRA_POOL["prexp"] = ()` (retire `conductor_d1` into base `conductor`).
   - *Expected Benefit*: Immediately recovers **+₹2,637.26/day** vs `conductor_d1` by eliminating negative-EV tier-2 thrust trades (Doc 192 §9: `-0.70` avg before costs).
   - *Runner Risk*: Zero destruction of tier-1 `conductor` runners.
   - *Execution/Fee Realism*: Removes ~133 marginal trades (~₹38k in fees at ₹282.87/trade) and touch-dependent filler churn.
2. **Scope `trend_conflict` + `failed_thrust` + Doc 209 Breadth Tie-Breaker Strictly to `EXTRA_POOL` Tier-2 Rows (Falsifiable Alternative to Retirement)**
   - *Mechanism*: Keep `prexp` non-interfering on tier-1 `conductor` books, but gate *only* `thr_sis`/`thr_hw` rows behind `(not trend_conflict) and (not failed_thrust)` plus the Doc 209 non-financial heavyweight-breadth selector on collisions (blocking simultaneous double-thrust entries).
   - *Expected Benefit*: Targets the `0% win` `COUNCIL SL` (`-₹1.32M`) and `30–119s` snap-backs (`-₹503k`, 25%W) on un-gated thrust fillers *without* clipping tier-1 ≥20% runners that caused account-wide `trend_conflict`/`failed_thrust` to fail Doc 207.
   - *Runner Risk*: Moderate; could miss sector-led pre-expiry financial breakouts.
   - *Execution/Fee Realism*: Pair with a `sweep`-depth entry requirement on tier-2 thrust fills so touch-only triggers (57.3% of current trades) are never entered.
3. **Mechanical Same-Strike `COUNCIL SL` Cooldown & `BE_LOCK` Fee-Adjusted Floor**
   - *Mechanism*: (a) Block re-entry on the same option strike/side after a `COUNCIL SL` on a thrust filler until a fresh tier-1 signal occurs (stopping Dec 28-style `25400PE` back-to-back `-₹18.6k`/`-₹19.3k` churn); (b) replace zero-margin `BE_LOCK` on `≥+10%` MFE moves with `entry + fee_buffer + 25% × MFE`, and audit `COUNCIL FWD_TRAIL` (14.4%W, `-₹587.7k`) for overly tight initial trail activation.
   - *Expected Benefit*: Directly cuts the 109 Dec peak-to-loss reversals (including 10 trades ≥+10% MFE) and eliminates net-loss `BE_LOCK` exits like Dec 28 `09:36 25300PE` (`-₹2,153.52` after +15.2% MFE).
   - *Runner Risk*: Low for strike cooldown; moderate for trailing floor (requires MFE ≥+10% threshold to avoid choking early runners).

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`**. `conductor_d1` adds negative expectancy (`-₹2,637.26/day` vs `conductor`), high drawdown (`-₹343,072.18`), and 50.5% December peak-to-loss reversals on top of a 74.4% `conductor` clone core.

**Pre-Registered OOS Acceptance Bar (only if Proposal #2/#3 are tested instead of immediate retirement)**:
- **Sample**: ≥30 fresh OOS sessions (≥2 expiry cycles, ≥120 incremental non-`conductor` thrust fills).
- **Primary Metric**: Incremental `sweep/sweep` net after-fee P&L of `conductor_d1 − conductor` > **+₹1,000/day** AND incremental ex-best-2 > **₹0**.
- **Risk/Runner Gates**: Max DD ≤ **₹100,000** (1.0× capital), ≥+10% MFE peak-to-loss reversal rate < **15%**, and zero net reduction in `≥20%` runners vs `conductor`.
- **Kill Criteria**: Permanently retire if after 15 OOS sessions incremental `sweep/sweep` P&L vs `conductor` is ≤ **₹0/day**, rolling 10-day DD exceeds **₹100,000**, or standalone `thr_sis`/`thr_hw` after-fee expectancy remains `< 0`.
