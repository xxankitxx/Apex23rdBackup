<!-- Agent 056 | target=ec_noise_brk | kind=original_book | cluster=08_fade_thr_controls_misc | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:33:48 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` | Overfitting Risk: `HIGH`).**  
`ec_noise_brk` fails both absolute and relative viability bars. Even on `source_fee_only` pricing (which **excludes** bid/ask depth slippage), it loses **-₹112,804.07** across 45 days (**-₹115,310.99** depth-modeled over 44 days), underperforms `conductor` by **-₹7,375.12/day**, degrades sharply in the later 23-day out-of-sample half (**-₹3,326.85/d** vs **-₹1,649.39/d**), and collapses completely ex-best-2 (**-₹182,238.29**). Its sole differentiator from `noise_brk` (93.3% entry clone) is a two-parameter early-cut mixin mined from **630 exit settings** whose in-sample "0 winners touched" property already failed out-of-sample.

| Metric | All 45d (Fee-Only) | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | Strict Whole (32d) | Depth-Modeled Base (44d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | -112,804.07 | -36,286.48 | -76,517.59 | -54,451.95 | -115,310.99 |
| **Gross P&L (₹)** | -89,219.00 | -22,863.75 | -66,355.25 | -40,092.00 | — |
| **Fees (₹)** | +23,585.07 | +13,422.73 | +10,162.34 | +14,359.95 | — |
| **Avg / Day (₹)** | -2,506.76 | -1,649.39 | -3,326.85 | -1,701.62 | -2,620.70 |
| **G / R / Idle Days** | 8 / 20 / 17 | 6 / 10 / 6 | 2 / 10 / 11 | 5 / 14 / 13 | — |
| **Ex-Best-2 (₹)** | -182,238.29 | -105,720.70 | -92,125.02 | -123,085.58 | — |
| **Max Drawdown (₹)** | -127,176.12 | -72,992.27 | -90,889.64 | -90,889.64 | — |
| **Closes (W/L, Loss%)** | 89 (44/45, 50.6%) | 50 (24/26, 52.0%) | 39 (20/19, 48.7%) | 55 (28/27, 49.1%) | — |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/council/noise_brk_ec.py` (`_EarlyCutMixin.on_second`), `ec_noise_brk` is a shadow sister of `noise_brk` (`class Strategy(_EarlyCutMixin, _nb.Strategy)`):
1. All native `noise_brk` exits run first via `super().on_second(i, D, pos)`.
2. If no parent exit fires, `_EarlyCutMixin` reads current option bid `b = D.bid[i, pos["j"]]` and triggers `EARLY_CUT` whenever elapsed hold time `D.T[i] - D.T[pos["i_in"]] <= 180` seconds (`EC["WITHIN"] = 180`) **and** `float(b) / pos["entry"] - 1.0 <= -0.07` (`EC["DROP"] = 0.07`).

**Tested Hypothesis & Structural Flaw:**  
Built on 12 Dec 2026 after searching **630 exit settings** on 36 counted days (66 `noise_brk` trades, 52 stand-ins), `(180s, -7%)` was selected solely because it touched 0 winners in-sample while trimming 12 losers. Critically, comparing `D.bid` against `pos["entry"]` (entry ask/fill) conflates normal bid-ask spread width with true forward breakout failure—a momentarily wide spread inside 180s can trigger a -7% bid mark even when the underlying forward holds. As documented in Doc 192 §9 (30-session sweep, 12 Nov–24 Dec: lost 11 of 18, 4 of 7 losing days, avg `-3.82`, ex-best-2 `-6.57`), the out-of-sample `EARLY_CUT` **"sold two later winners and trimmed two losers."**

---

## 3. 45-Day Replay Stability

- **No-Slippage Flattery:** All Section 1 figures are `source_fee_only` (`{'source/source': 89}`, `Sweep/Touch = 0/0`, 1 stale exit, 0 gap trades; 19 Oct excluded as defective `+0.00` / 0 closes). Even without depth slippage, gross rule P&L is **-₹89,219.00** and fees add **+₹23,585.07**, yielding **-₹112,804.07**. Modeled depth (`Base ₹`, 44d) worsens this to **-₹115,310.99**.
- **Severe Half-Split Decay:** Daily loss more than **doubled** from Early 22d (**-₹1,649.39/d**, 6 green / 10 red / 6 idle) to Later 23d (**-₹3,326.85/d**, 2 green / 10 red / 11 idle), with green-day rate dropping from 27.3% to 8.7% and max DD deepening from **-₹72,992.27** to **-₹90,889.64**.
- **21–24 Dec & Strict Whole:** The final 4-day window (21–24 Dec) lost **-₹9,427.93** (**-₹2,356.98/d**, median **-₹4,252.90**, 1G/2R/1I, Max DD **-₹23,799.98**, ex-best-2 **-₹23,799.98**). Even on Strict whole days (32d), the book lost **-₹54,451.95** (**-₹1,701.62/d**, 5G/14R/13I, ex-best-2 **-₹123,085.58**).
- **Outlier Dependency & Zero Big Runners:** Best day (`2026-11-05`, **+₹47,551.88**) and the second-best day together supply **+₹69,434.22**; removing them leaves **-₹182,238.29** across 43 days. Native 45d replay recorded **0** trades `>=20%`.

---

## 4. Trade-Level Forensics

### Exit Reason Breakdown (89 Valid Fills)
| Exit Reason | N | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL STALL_LOCK` | 31 | 100.0% | +204,312.28 | +6,590.72 | +8,783.72 |
| `COUNCIL FWD_TRAIL` | 26 | 3.8% | -186,565.38 | -7,175.59 | +6,456.88 |
| `COUNCIL EARLY_CUT` | 16 | 0.0% | -112,916.06 | -7,057.25 | +4,037.81 |
| `COUNCIL BE_LOCK` | 10 | 100.0% | +11,196.66 | +1,119.67 | +2,554.09 |
| `COUNCIL SL` | 4 | 0.0% | -71,445.87 | -17,861.47 | +1,122.37 |
| `COUNCIL GIVEBACK` | 1 | 100.0% | +40,805.96 | +40,805.96 | +371.54 |
| `TIME (council forced flat)` | 1 | 100.0% | +1,808.34 | +1,808.34 | +258.66 |

Two structural failures dominate: `COUNCIL FWD_TRAIL` wins only **1 of 26** trades (25 losers, net **-₹186,565.38**), and `COUNCIL EARLY_CUT` exits 16 trades at **0.0% win rate** for **-₹112,916.06** (avg **-₹7,057.25**), while `COUNCIL SL` delivers four catastrophic losses averaging **-₹17,861.47**.

### Regimes, Side, Monthly Drift, IST & Hold Duration
- **Regimes (`results_shadow_regimes.csv`, 85 mapped trades):** Only `DIRECTIONAL` (22t, 16W/6L, **+₹35,209.96**, Ex-best **+₹12,714.18**, Strict **+₹608.86**, 1 `>=20%`) holds up ex-best. `WARMING` (23t, 11W/12L, **+₹16,950.25**) turns **-₹30,663.22** ex-best. `COMPRESSION` (13t, 3W/10L, **-₹82,075.91**, Strict **-₹39,541.39**) and `RANGE` (14t, 6W/8L, **-₹53,935.24**, Strict **-₹24,920.00**) hemorrhage **-₹136,011.15** combined; `BREAKOUT` (**-₹12,299.36**) and `EXHAUSTION` (**-₹19,718.35**) also lose.
- **CE vs PE:** Losses are heavily skewed to `PE`: `CE` 42t (55%W, **-₹2,392.93**) vs `PE` 47t (45%W, **-₹110,411.14**, 97.9% of total loss).
- **Monthly Drift:** `2026-10` 24t, 38%W, **-₹55,484.56** (fees `+6,250.31`); `2026-11` 36t, 56%W, **-₹636.66** (fees `+9,694.41`); `2026-12` 29t, 52%W, **-₹56,682.85** (fees `+7,640.35`). Even Nov's outlier winner failed to make the month profitable.
- **Entry IST:** Negative in every morning/midday bucket (`09:15-09:44`: 21t, 43%W, **-₹23,898.28**; `09:45-10:29`: 19t, 53%W, **-₹11,464.58**; `10:30-11:59`: 9t, 44%W, **-₹34,435.27**; `12:00-13:59`: 32t, 47%W, **-₹49,196.31**). Only `14:00-14:59` (8t, 75%W, **+₹6,190.37**) is positive, which is far too small (`n=8`) to justify a clock wall.
- **Hold Duration:** `<30s` (1t, 0%W, **-₹8,241.13**) and `30-119s` (12t, 8%W, **-₹73,105.98**) lose **-₹81,347.11** on just 13 fast stops; `120-599s` (34t, 56%W, **-₹41,951.93**) and `600-1799s` (31t, 52%W, **-₹58,429.29**) bleed via `FWD_TRAIL`/`SL`; only `>=1800s` (11t, 73%W, **+₹68,924.26**) is profitable.
- **Top 5 Winners:** `2026-11-05 24450CE` (1979s, `GIVEBACK`, **+₹40,805.96**); `2026-10-23 22700PE` (1039s, `FWD_TRAIL`, **+₹21,882.34**); `2026-11-02 23200CE` (2341s, `STALL_LOCK`, **+₹16,063.21**); `2026-12-24 25400PE` (505s, `STALL_LOCK`, **+₹13,707.14**); `2026-12-11 25900CE` (425s, `STALL_LOCK`, **+₹10,030.66**).
- **Top 5 Losers:** `2026-11-02 23300CE` (1123s, `SL`, **-₹19,383.23**); `2026-11-02 23300CE` (389s, `SL`, **-₹18,531.18**); `2026-12-24 25400PE` (1200s, `SL`, **-₹17,995.02**); `2026-12-14 25850PE` (953s, `SL`, **-₹15,536.44**); `2026-12-23 25550CE` (678s, `FWD_TRAIL`, **-₹15,294.19**).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across **8 active December paper days** (`2026-12-16` to `2026-12-28`; `12-22` had 0 trades), `ec_noise_brk` logged **20 trades** totaling **-₹40,885.00 gross** (`pnl_rs(gross)`): `12-16` (-₹16,773.25), `12-17` (-₹24,680.50), `12-18` (+₹1,521.00), `12-21` (+₹15,752.75, closed peak +₹22,499.75), `12-23` (-₹25,194.00), `12-24` (+₹13,393.25), and `12-28` (-₹4,904.25).

**Peak-to-Loss Autopsy:** **11 of 20 trades (55%)** reached positive `peak_pts > 0` before closing negative (**3** reached `≥+5%`, **0** reached `≥+10%`, **0** `≥+15%`), and **1 day** (`2026-12-28`) flipped from green closed balance (**+₹1,677.00**) to red (**-₹4,904.25**):
- `09:21:00→09:31:36 25300PE` (122.05→124.20) peaked `+12.80 pts (+10.5%)`, dipped `-12.75`, and salvaged only **+₹1,677.00** via `COUNCIL BE_LOCK`.
- `10:02:01→10:03:03 25250PE` (101.00→94.25, 62s) never traded positive (`peak +0.00 pts`, `worst -7.65`) and triggered `COUNCIL EARLY_CUT` for **-₹6,581.25**.  
**Root Cause:** Breakouts frequently pop `+2% to +9%` initially, fail to reach `STALL_LOCK` or `>=+10%`, and then roll over *after* the 180s `EARLY_CUT` window expires—leaving `FWD_TRAIL` (96.2% loss rate) and `SL` to absorb the full downside.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Doc 207/210 verdict: **`NONE — no candidate qualified`**. Depth-modeled baseline across 44 days is **-₹115,310.99**.

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Lost/Add ≥20% | Stress Δ (All) | ExBest Δ (All / Strict) |
|---|---:|---:|---:|---:|---|---|---|
| `failed_followthrough` | +30,771.35 | +16,594.66 | +14,176.69 | +7,448.51 | 0 / 0 | +30,785.52 | +14,828.28 / -4,965.36 |
| `failed_thrust` | +3,322.12 | +6,649.77 | -3,327.65 | +11,871.18 | 0 / 0 | +5,135.79 | -5,379.00 / +3,170.06 |
| `unconfirmed_recovery` | +5,358.22 | +5,358.22 | +0.00 | +0.00 | 0 / 0 | +5,689.45 | +0.00 / +0.00 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | +0.00 | +0.00 / +0.00 |
| `trend_conflict` | -1,945.14 | -4,163.69 | +2,218.55 | +2,218.55 | 0 / 0 | -171.81 | -10,976.79 / -6,813.10 |
| `premium_refusal` | -12,685.98 | -12,685.98 | +0.00 | +0.00 | 0 / 0 | -11,780.40 | -12,685.98 / +0.00 |

Only **`failed_followthrough`** improved both Early (**+₹16,594.66**) and Later (**+₹14,176.69**) halves without touching `>=20%` runners (`0/0`, Direct **+₹37,510.85**, CashPath **-₹6,739.50**, Red Δ `-2`, Stress **+₹30,785.52**). However, it added 3 losing trades (`Loss Δ +3`), went negative on Strict ExBest (**-₹4,965.36**), and left the book deeply negative at **-₹84,539.64** (**-₹65,520.44** in the later half). All other rules either failed half-split consistency (`failed_thrust`, `trend_conflict`), did nothing in the later half (`unconfirmed_recovery`, `spread_toll`), or destroyed returns (`premium_refusal`).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Deficit:** `ec_noise_brk` (**-₹2,506.76/d** fee-only; **-₹2,620.70/d** depth-modeled) trails `conductor` (**+₹4,868.36/d** after fees) by **-₹7,375.12/d** and `futures_only` (**+₹3,091.18/d** after fees) by **-₹5,597.94/d**, barely outperforming `random_entry` (**-₹3,867.07/d**) by **+₹1,360.31/d** even before slippage.
- **Correlation & Clone Redundancy:** Daily Pearson correlation is `0.293` vs `conductor`, `0.139` vs `futures_only`, and `-0.042` vs `random_entry`. Entry `(day, int_sec, key)` Jaccard overlap with **`noise_brk` is 93.3% (83/89 vs 83)** and **30.8% with `conductor_av` (73/89 vs 221)**.
- **Overfitting Risk (`HIGH`):** `EC(180s, -7%)` was selected via a 630-combination parameter sweep on 36 days (52/66 stand-in trades) to match a fragile "0 winners touched" constraint, then immediately failed out-of-sample on live/later days.

---

## 8. Ranked Concrete Improvement Proposals (If Tested on Parent `noise_brk` Family)

1. **Rank 1 — Replace `D.bid / pos["entry"]` in `EARLY_CUT` with Spread-Adjusted Mid/Forward Confirmation (`EC` Redesign):**
   - *Mechanism:* Trigger early cut inside 180s only if **both** option mid-price falls `-7%` from entry mid (eliminating bid-ask spread widening noise) **and** underlying forward drops below the breakout threshold (confirmed failed breakout).
   - *Expected Benefit & Realism:* Directly eliminates false spread-spike stops ("two later winners" cut in Doc 192) while preserving cuts on genuine dead breakouts (`30-119s` holds lost **-₹73,105.98** at 8%W). Zero extra execution turnover; exits use modeled bid depth.
   - *Runner-Destruction Risk:* Low—requires forward failure confirmation before cutting.
2. **Rank 2 — Structural `COMPRESSION` / `RANGE` Entry Gate & Failed-Followthrough Exit Coupling:**
   - *Mechanism:* Suppress `noise_brk`/`ec_noise_brk` entries when the structural regime classifier reads `COMPRESSION` or `RANGE` (not time-of-day walls), and apply `failed_followthrough` time-decay exit on trades stagnant after entry.
   - *Expected Benefit & Realism:* `COMPRESSION` + `RANGE` caused **-₹136,011.15** across 27 trades (9W/18L) vs **+₹35,209.96** in `DIRECTIONAL`. Adding `failed_followthrough` recovered **+₹30,771.35** across both halves with `0/0` `>=20%` runner loss. Reduces fee drag (**+₹23,585.07**).
   - *Runner-Destruction Risk:* Low (`0/0` `>=20%` lost on `failed_followthrough`; `COMPRESSION`+`RANGE` produced `0` `>=20%` trades).
3. **Rank 3 — Overhaul `FWD_TRAIL` & `PE` Breakout Confirmation (Peak-to-Loss Protection):**
   - *Mechanism:* Tighten `FWD_TRAIL` ratchet once option MFE reaches `+5%` to `+9%` (moving stop to entry ask + fee buffer rather than letting `FWD_TRAIL` bleed `-7,175.59`/trade on 25/26 losers), and require stronger underlying negative thrust before triggering `PE` breakouts.
   - *Expected Benefit & Realism:* Addresses the 11/20 Dec peak-to-loss reversals (3 `≥+5%`) and the **-₹186,565.38** `FWD_TRAIL` drain + **-₹110,411.14** `PE` bleed using whole-lot bid fills.
   - *Runner-Destruction Risk:* **Moderate-High**—tightening trails below `+10%` risks choking `>=1800s` runners (**+₹68,924.26**, 73%W) during normal pullbacks.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Retire `ec_noise_brk` immediately as an independent book/candidate. It is a 93.3% entry clone of `noise_brk` whose single differentiating mixin was overfit across 630 settings and proved value-destructive out-of-sample. Any future testing of Proposals 1–3 should occur exclusively on `noise_brk` (`08_fade_thr_controls_misc`) rather than maintaining a separate `ec_noise_brk` clone.

**Pre-Registered OOS Acceptance Bar (Mandatory if Any Variant Is Re-Tested):**
- **Sample Size:** Minimum **40 active OOS trading days** and **≥60 closed trades** post-freeze (zero parameter re-tuning), evaluated strictly on funded whole-lot account fills with modeled `sweep` depth and full fees.
- **Primary Metrics:** Net after-fee expectancy **> +₹1,500/day**, **positive in both chronological 20-day halves**, Ex-best-2 Net **> ₹0**, Max DD **< ₹60,000**, and `>=20%` runner count **≥ baseline `noise_brk`** (must beat `noise_brk` head-to-head on net Sharpe and Max DD).
- **Kill Criteria (Auto-Retire):** Immediate kill if cumulative OOS net P&L breaches **-₹35,000**, if `EARLY_CUT` (or replacement cut) records **≥3 cut-winners** over the first 30 trades, or if either 20-day half finishes net negative.
