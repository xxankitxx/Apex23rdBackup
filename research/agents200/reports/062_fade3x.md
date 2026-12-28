<!-- Agent 062 | target=fade3x | kind=original_book | cluster=08_fade_thr_controls_misc | verdict=TRACK_ONLY | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:34:25 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `TRACK_ONLY` (Confidence: HIGH | Overfitting Risk: HIGH)**

`fade3x` (`original_book`) fails as a standalone strategy across every full-sample and depth-modeled window. Over the 45-day replay (excluding defective 19 Oct), it trades only 10 times on 9 active expiry days (36 idle days), wins 30.0% (3W/7L), and loses **-₹8,232.86** on a rule-price-minus-fees (`source_fee_only`) basis—widening to **-₹12,180.19** under depth-modeled shadow fills (`Base ₹`) and **-₹21,916.51** across the 32 strict whole-day sessions. Removing the top two days collapses 45-day fee-only P&L to **-₹56,286.73**. The codebase's own docstring warns that `fade3x` is *"a lean, not an edge"* (+98 / -46 / +63 / -164 across four prior 83-expiry-day splits) built solely as the `xswitch` (`conductor_xs`) counterpart when `c20_9y` struggles on expiry days. It should receive **zero standalone capital**, remain shadow-tracked solely as a switch diagnostic, and only re-enter contention if a redesigned mean-reversion exit and compression-veto variant clears strict out-of-sample gates.

| Metric | Value (`source_fee_only` / Shadow) | Benchmark / Context |
|---|---|---|
| **45d Net / Gross / Fees** | **-₹8,232.86** / -₹5,554.25 / +₹2,678.61 | Depth-modeled `Base ₹`: **-₹12,180.19** (-₹3,947.33 slippage gap) |
| **45d Avg/day / Max DD** | **-₹182.95** / **-₹38,333.54** | `conductor` +₹4,868.36/d; `futures_only` +₹3,091.18/d |
| **Ex-Best-2 (45d / Strict)** | **-₹56,286.73** / **-₹59,563.28** | Positive tail wholly dependent on 2026-11-23 & 2026-11-09 |
| **Trade Count & Win/Loss** | **10 closes** (3W / 7L / 0F, **70.0% loss**) | G/R/Idle days: **3 / 6 / 36** |
| **Strict Whole (32d)** | **-₹18,343.49** fee-only / **-₹21,916.51** depth | Excludes 2026-11-09 winner (+₹21,437.49) |
| **Doc 207/210 Selected Rule** | **`NONE`** (`no candidate qualified`) | Doc 192 §9: lost 7 of 11 (`Too few trades`) |
| **Dec Paper Peak-to-Loss** | **5 of 8 trades** peaked >0 then lost | 4 reached `>=+5%`, 1 `>=+10%`, **0 `>=+15%`** |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Inspecting `apex/engine/council/fade3x.py` (`Strategy._f3_edge` and `on_second`) reveals why `fade3x` behaves erratically:
- **Expiry-Only Multi-Fade (`EXPIRY_ONLY = True`)**: Inherits `(_FadeMixin, c20_9y.Strategy)`. On non-expiry sessions (`self.fd_dte >= 1`), `on_second` never opens new trades (`return sig if pos is not None else None`), only maintaining `c20_9y` exit management if holding.
- **Three Mean-Reversion Triggers (`_f3_edge`)**: Evaluated at each minute's final second (`self._minute_due(i)`):
  1. **20-minute stretch fade**: `mv = fs[i] - fs[i - 1200]` of `>= 0.6 * em` triggers `PE` (fade up-move) or `<= -0.6 * em` triggers `CE` (fade down-move), with per-`(w, side)` cooldown `W = 1200s` (requires `i >= 1259`, i.e., `>= 09:36` IST).
  2. **60-minute stretch fade**: `mv = fs[i] - fs[i - 3600]` of `>= 0.7 * em` / `<= -0.7 * em`, cooldown `3600s` (requires `i >= 3659`, i.e., `>= 10:16` IST).
  3. **15-minute ORB fade**: Tracks opening range `[f3_lo, f3_hi]` for `i < _ORB["RANGE_S"]` (first 15 minutes); between `_ORB["RANGE_S"]` and `_ORB["UNTIL_S"]` (until 11:45), the first break above `f3_hi` triggers `PE` or below `f3_lo` triggers `CE`, setting `f3_orb_done = True`.
- **Structural Implementation Quirks**:
  - **Premature Cooldown/ORB Consumption**: `_f3_edge` evaluates `20m` → `60m` → `ORB` using `edge = edge or (...)`. If `20m` fires, `60m` and `ORB` still execute and mutate `f3_last[(60, side)]` / `f3_orb_done = True` while their signal is silently discarded.
  - **Inherited Champion Time Gate & Exit Mismatch**: `on_second` gates entries by `c20_9y`'s `p["t0"] <= D.hm[i] < p["t1"]` and `last_exit` cooldown, selects strikes via `self._pick(i, D, edge[0], 40.0, p["hold"] / 60.0 * 0.5)`, and overrides `self.pe["hold"]` to **`HOLD_S = 2700` (45 minutes)** inside `c20_9y`'s breakout exit ladder. Because all observed entries occurred in `09:15–10:29` (8 of 10 in `09:15–09:44`), the 60-minute fade (`>= 10:16` IST) is largely starved by `p["t1"]`, leaving `fade3x` effectively as an unconfirmed early-morning ORB/20m fade bolted onto a 45-minute breakout exit ladder.
- **Prior Candidate Hypothesis (Doc 209)**: Deduplicating coincident triggers via a single episode ID and choosing the strike with lower fee-adjusted cost to the reclaim level is **mechanically irrelevant** at `N = 10` trades/45d (and with `60m` starved by `t1`), leaving the core entry/exit mismatch untouched.

---

## 3. 45-Day Replay Stability

`results_native_daily.csv` records `source_fee_only` (`source/source`, `0/0` sweep/touch, `0` stale exits, `0` gap trades), omitting depth slippage. Comparing native `source_fee_only` against Section 4's depth-modeled `Base ₹` exposes a **-₹3,947.33** slippage drag (~₹395/trade) that pushes **every** sub-period negative:

| Window | Days | Fee-Only ₹ | Depth `Base ₹` | Gross ₹ | Fees ₹ | Avg/d (FeeOnly) | G/R/Idle | Ex-Best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| **All 45d** | 45 | -8,232.86 | -12,180.19 | -5,554.25 | +2,678.61 | -182.95 | 3/6/36 | -56,286.73 | -38,333.54 | 10 (3/7/0, 70.0%) |
| **Early 22d (≤20 Nov)** | 22 | -11,119.11 | -12,117.42 | -10,062.00 | +1,057.11 | -505.41 | 1/3/18 | -32,556.60 | -16,489.77 | 4 (1/3/0, 75.0%) |
| **Later 23d (≥23 Nov)** | 23 | +2,886.25 | -62.77 | +4,507.75 | +1,621.50 | +125.49 | 2/3/18 | -38,333.54 | -38,333.54 | 6 (2/4/0, 66.7%) |
| **21–24 Dec** | 4 | -9,325.54 | — | -9,061.00 | +264.54 | -2,331.39 | 0/1/3 | -9,325.54 | -9,325.54 | 1 (0/1/0, 100.0%) |
| **Strict Whole** | 32 | -18,343.49 | -21,916.51 | -16,214.25 | +2,129.24 | -573.23 | 2/5/25 | -59,563.28 | -38,333.54 | 8 (2/6/0, 75.0%) |

Key stability findings:
- **No Half-Split Robustness**: Early 22d lost -₹11,119.11 fee-only (-₹12,117.42 depth). Later 23d looks marginally positive (+₹2,886.25 fee-only) only before depth modeling (`Base ₹ = -₹62.77`) and collapses to **-₹38,333.54** Ex-best-2—followed by three consecutive December losses (Dec 8, Dec 15, Dec 22) that exactly equal the -₹38,333.54 Max DD.
- **Strict-Day Fragility**: Removing non-strict sessions cuts 45d fee-only P&L by **-₹10,110.63** (to -₹18,343.49) because one of the book's only three winners (`2026-11-09`, +₹21,437.49) occurred on a non-strict day.

---

## 4. Trade-Level Forensics

Because `fade3x` took only **10 trades** across 45 days, the dossier's Top 5 Winners + Top 5 Losers lists **every single trade** (sum = -₹8,232.86):

1. `2026-11-23` `25450CE` 194.0s `COUNCIL FWD_TRAIL` **+₹39,881.11** (Win)
2. `2026-11-09` `24800CE` 368.0s `COUNCIL FWD_TRAIL` **+₹21,437.49** (Win)
3. `2026-12-01` `26150PE` 382.0s `COUNCIL FWD_TRAIL` **+₹14,603.41** (Win)
4. `2026-11-03` `23700PE` 1678.0s `COUNCIL FWD_TRAIL` **-₹4,739.97** (Loss)
5. `2026-12-22` `25400CE` 316.0s `COUNCIL FWD_TRAIL` **-₹9,325.54** (Loss)
6. `2026-10-27` `22850PE` 173.0s `COUNCIL FWD_TRAIL` **-₹11,326.86** (Loss)
7. `2026-11-23` `25500CE` 77.0s `COUNCIL FWD_TRAIL` **-₹13,264.73** (Loss)
8. `2026-12-15` `25900CE` 396.0s `COUNCIL FWD_TRAIL` **-₹13,555.19** (Loss)
9. `2026-12-08` `26000PE` 720.0s `COUNCIL FWD_TRAIL` **-₹15,452.81** (Loss)
10. `2026-11-17` `25400PE` 1156.0s `COUNCIL SL` **-₹16,489.77** (Loss)

- **Exit Reasons**: 9 of 10 trades exited via `COUNCIL FWD_TRAIL` (33.3% W, net +₹8,256.91, avg +₹917.43, fees +₹2,432.34) and 1 via `COUNCIL SL` (-₹16,489.77, fees +₹246.27). Crucially, **6 of 9 `FWD_TRAIL` exits were heavy losers** (-₹4.7k to -₹15.5k), proving the champion's trailing ladder permits massive giveback or exits below entry after weak bounces.
- **Hold Duration vs `HOLD_S = 2700`**:
  - `30–119s`: 1t, 0% W, **-₹13,264.73** (immediate stop-out on `25500CE`).
  - `120–599s`: 6t, **50% W**, **+₹41,714.42** — **all 3 winners** resolved between 194s and 382s (3.2–6.4 min).
  - `600–1799s`: **3t, 0% W, -₹36,682.55** (720s, 1156s, 1678s). Lengthening the clock to 45 minutes (`2700s`) added zero winners and trapped three stalled fades into deep losses.
- **Regimes (`results_shadow_regimes.csv`, depth-modeled `Base ₹` = -₹12,180.19)**:
  - `EXHAUSTION`: 2t (1/1), **+₹23,399.86** (1 `>=20%` runner; Ex-best -₹13,662.47; Strict +₹23,399.86).
  - `DIRECTIONAL`: 4t (2/2), **+₹4,335.39** (1 `>=20%` runner; Ex-best -₹17,750.08; Strict **-₹17,750.08**).
  - `COMPRESSION`: 2t (0/2), **-₹21,366.53** (Strict -₹9,017.38) — fading ORB breaks out of compression fails structurally.
  - `UNCERTAIN`: 1t (0/1), **-₹13,526.02**; `WARMING`: 1t (0/1), **-₹5,022.89**.
- **Side, Month & IST Time**: `CE` (5t, 40% W, +₹25,173.14) outperformed `PE` (5t, 20% W, -₹33,406.00). Monthly P&L swung from `2026-10` (-₹11,326.86, 0/1) to `2026-11` (+₹26,824.13, 2/5) before collapsing in `2026-12` (**-₹23,730.13**, 1/4, 25% W). By IST, `09:15–09:44` posted 8t (38% W, +₹12,996.88) while `09:45–10:29` posted 2t (0% W, -₹21,229.74)—too small (`n=2`) to justify an arbitrary 09:45 clock cutoff.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

In `data/paper/2026-12-*.json`, `fade3x` logged **8 trades across 4 active December days** (vs 4 trades in the replay, reflecting live paper vs replay fill/leg differences; on `2026-12-22`, paper closed 2 trades at **-₹5,421.00** gross with **+₹0.00** closed day peak vs -₹9,325.54 net in replay).

The reversal telemetry is decisive:
- **5 of 8 December trades (62.5%) reached a positive intraday peak (`peak_pts > 0`) before closing negative.**
- Of those 5 reversals, **4 reached `>= +5%`**, **1 reached `>= +10%`**, and **0 reached `>= +15%`**.
- **0 December days** saw closed daily balance go `>0` then end `<0`, confirming the damage happens **intra-trade** before any profit is booked.

**Autopsy**: Opening-range and stretch fades on expiry days frequently capture a brief 2–5 minute mean-reversion snap (`+5%` to `+10%` MFE). However, `fade3x` uses `c20_9y`'s breakout ladder (`HOLD_S = 2700`), which holds out for `>= +15–20%` trend extensions. Because expiry fades rarely sustain `>= +15%` follow-through in December, `4` trades that were up `>= +5%` (and `1` up `>= +10%`) were held until the bounce died and stopped out via `COUNCIL FWD_TRAIL` or `COUNCIL SL`.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Doc 207/210 selected `NONE` (`no candidate qualified`). Every isolated rule test confirms why:

| Rule | All 45d Δ ₹ | Early 22d Δ ₹ | Later 23d Δ ₹ | Strict 32d Δ ₹ | AvoidedL / RefusedW | Lost/Add ≥20% | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| `failed_followthrough` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | 0 / 0 | Zero triggers |
| `premium_refusal` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | 0 / 0 | Zero triggers |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | 0 / 0 | Zero triggers |
| `failed_thrust` | +9,017.38 | +0.00 | +9,017.38 | +9,017.38 | 1 / 0 | 0 / 0 | Single-trade filter; New ₹ still -₹3,162.81 |
| `trend_conflict` | +963.18 | -5,254.62 | +6,217.80 | +23,048.65 | 2 / 2 | **1 / 0** | Fails early half (-₹5.3k), kills ≥20% runner; `Direct ₹` = -₹4,335.39 |
| `unconfirmed_recovery` | +45,523.71 | +12,117.42 | +33,406.29 | +55,260.03 | **6 / 2** | **1 / 0** | Starves book (blocks 8/10 trades, 0 early trades left), kills ≥20% runner |

No rule improved both halves without either firing on `n=1` (`failed_thrust`) or destroying `>=20%` runners (`trend_conflict`, `unconfirmed_recovery`). Notably, `unconfirmed_recovery`'s +₹45,523.71 headline delta is a classic overfitting mirage: it vetoes **80% of the book (8 of 10 trades)**, reduces the early 22d sample to **0 trades (+₹0.00)**, destroys an early `>=20%` runner (early `ExBest Δ = -₹4,713.43`), and leaves just **2 surviving trades** in the later half plus +₹5,298.57 `CashPath` spillover. (Note: `Sweep/Touch` is `0/0` in native replay; Section 4 uses depth-modeled `Base ₹` and `Stress Δ`.)

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Underperformance**: `fade3x` (-₹182.95/day fee-only) trails `conductor` (+₹4,868.36/d) by **-₹5,051.31/d** and `futures_only` (+₹3,091.18/d) by **-₹3,274.13/d**. It beats `random_entry` (-₹3,867.07/d) by +₹3,684.12/d solely by sitting idle 36 of 45 days.
- **Diversification Profile**: Daily Pearson correlations are `-0.002` vs `conductor`, `-0.276` vs `futures_only`, and `-0.098` vs `random_entry`, with **zero exact-entry Jaccard overlaps `>=25%`** across all 171 books. Its counter-trend expiry timing is genuinely distinct—the problem is negative expectancy, not redundancy.
- **Overfitting Risk (`HIGH`)**: With only 10 trades (3 winners), any post-hoc filter (e.g., blocking `>=09:45` on `n=2`, or `unconfirmed_recovery` leaving `n=2`) or clock-based rule risks fitting noise. Moreover, `fade3x` already failed its prior holdout year in `docs/60` (`-164`).

---

## 8. Ranked Concrete Improvement Proposals

1. **Rank 1 — Replace 45-Min Breakout Ladder with Mean-Reversion Time-Stop (`<=600s`) & Ratcheting Profit Lock**
   - *Mechanism*: Override `HOLD_S = 2700` down to `600s` (since `600–1799s` was `0/3, -₹36,682.55` while all winners resolved in `194–382s`), and replace `c20_9y`'s `FWD_TRAIL` below-entry bleed with a breakeven stop (`cost + fees`) triggered at `+5%` MFE plus a `50%` peak-giveback trail active from `+8%` MFE.
   - *Expected Benefit*: Directly targets the **5/8 December peak-to-loss reversals** (`4 >=+5%`, `1 >=+10%`) and eliminates slow-bleed `FWD_TRAIL` losses (-₹4.7k to -₹15.5k).
   - *Runner-Destruction Risk*: **Low-to-Medium** — unlike a hard `+5%` TP cap, a breakeven/50%-giveback ratchet preserves `>=20%` tails (`25450CE` +₹39.9k, `24800CE` +₹21.4k) while capping post-bounce reversals.
   - *Execution/Fee Realism*: Zero added turnover; must be validated against depth-modeled `sweep` fills (current -₹395/trade slippage + ~₹268/trade fees).

2. **Rank 2 — Structural Compression-Expansion Veto on ORB Fades**
   - *Mechanism*: In `_f3_edge`, block the 15-min ORB fade (`f > f3_hi` / `f < f3_lo`) when opening-range width `(f3_hi - f3_lo) / em` falls below a mechanical compression threshold (instead of any clock rule).
   - *Expected Benefit*: `COMPRESSION` (`0/2`, -₹21,366.53) and `WARMING`/`UNCERTAIN` (`0/2`, -₹18,548.91) accounted for **-₹39,915.44** of depth-modeled losses with zero winners; fading an initial breakout out of tight compression structurally fights volatility expansion.
   - *Runner-Destruction Risk*: **Low** — `0` of the book's `>=20%` runners occurred in `COMPRESSION`, `WARMING`, or `UNCERTAIN` (both occurred in `DIRECTIONAL` and `EXHAUSTION`).
   - *Execution/Fee Realism*: Reduces adverse selection on thin early-expiry option books where compression breakouts widen spreads.

3. **Rank 3 — Fix `_f3_edge` Priority Consumption & Decouple from `c20_9y`'s `t1` Cutoff**
   - *Mechanism*: Stop mutating `f3_last[(60, side)]` and `f3_orb_done` when a `20m` trigger preempts `edge` or `p["t1"]` blocks entry; test decoupling `fade3x` from `c20_9y`'s `p["t1"]` so the `60m` fade (`>= 10:16` IST) can actually operate across expiry sessions, increasing sample size from `N=10` without arbitrary clock exclusions. (Reject the Doc 209 coincident-trigger strike tie-breaker as low-leverage at `N=10`.)
   - *Expected Benefit*: Increases valid expiry trigger density (`Too few trades` in Doc 192) and fixes silent signal loss in `_f3_edge`.
   - *Runner-Destruction Risk*: **Low** (additive/bug-fix), though mid-day expiry gamma expansion increases stop-out speed, requiring Proposal 1's `600s` cap and `sweep` fill testing.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`TRACK_ONLY`**. Do not trade `fade3x` (`original_book`) standalone in live or paper accounts. Keep shadow logging active solely to support `xswitch` diagnostics while running an offline ablation of Proposals 1–3.
- **Pre-Registered OOS Acceptance Bar (for any reactivated `fade3x_v2` candidate)**:
  - **Minimum Sample**: `>= 40` expiry sessions and `>= 25` closed trades on strictly held-out expiry days (zero overlap with Oct–Dec 2026 tuning data).
  - **Execution Basis**: Account-level **depth-modeled `sweep` fills after all fees** (no `source_fee_only` or `touch` assumptions).
  - **Pass Criteria**: (1) Positive net expectancy in **both** half-splits (`>= +₹1,000`/trade), (2) Ex-best-2 net P&L `> 0`, (3) Peak-to-loss reversal rate on `>= +5%` MFE trades `<= 25%` (down from 50% in Dec paper), and (4) `>= 20%` runner capture rate preserved (`>= 15%` of trades).
  - **Kill Criteria**: Immediate **`RETIRE_CANDIDATE`** if OOS depth-modeled net P&L `< 0`, strict whole-day Ex-best-2 `< -₹5,000`, or trade count remains `< 0.3` trades/expiry session.
