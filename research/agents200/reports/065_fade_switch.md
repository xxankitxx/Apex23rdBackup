<!-- Agent 065 | target=fade_switch | kind=original_book | cluster=08_fade_thr_controls_misc | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=MEDIUM | model=flash | generated=2026-12-28 19:35:40 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`)**

`fade_switch` generates only **+₹109.02/trade gross** across 2,083 trades (+₹227,093.75 total) while paying **+₹571,452.12 in fees** (2.52× gross profit), ending 45 days at **-₹344,358.37** even *before* depth slippage (`source_fee_only`), and **-₹772,847.32** over 43 days once depth/slippage is modeled (`results_shadow_comparison.csv`). It underperforms `random_entry` by **-₹3,785.34/day** on fee-only pricing and loses across every market regime.

| Metric | 45d Fee-Only (No Slippage) | 43d Depth-Modeled (`Base ₹`) | Dec Live Paper (`pnl_rs` gross) |
|---|---:|---:|---:|
| **Net / Total P&L** | -₹344,358.37 | -₹772,847.32 | — (19 active days, 710 trades) |
| **Gross P&L / Fees** | +₹227,093.75 / +₹571,452.12 | — | Gross only |
| **Avg / Med per Day** | -₹7,652.41 / -₹9,297.51 | -₹17,973.19 / — | 9/19 days went `>0` → `<0` |
| **Early vs Later Half** | -₹444,001.75 (22d) vs +₹99,643.38 (23d) | -₹646,281.91 (22d) vs -₹126,565.41 (21d) | — |
| **Ex-Best-2 / Max DD** | -₹516,552.68 / -₹567,867.14 | — | — |
| **Win Rate / ≥20% Runners** | 49.9% (1,039W/1,043L/1F) / 0 | — / 5 in regime table | 306 peak>0 → loss reversals |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Verified directly in `apex/engine/paper.py` (`evaluate_fade_switch`, lines 1071–1086, D-121):
- **Trigger**: Computes `r15 = ctx["domino"]["r15"]` (15-second futures mid move) and `rng = ctx["range15"]` (last 15-minute high-low futures range). Requires `abs(r15) >= p["imp_pts"]` (**10 pts**).
- **Branching**: `follow = rng >= p["range_follow"]` (**60 pts**). If `range15 >= 60`, it enters *with* the impulse (`CE` if `r15 > 0`, `PE` if `r15 < 0`); if `range15 < 60`, it *fades* the impulse (`PE` if `r15 > 0`, `CE` if `r15 < 0`).
- **Structural Flaws in Code**:
  1. **No episode deduplication**: `fire_id = -(FADE_ID0 + int(ctx["now_s"]))` increments every second. Unlike episode-gated books, any lingering or repeated 10-pt 15-s print immediately re-arms a fresh trade (2,083 closes = **46.3 trades/day**).
  2. **No regime or expansion/contraction awareness**: As the docstring explicitly notes, *"No episode chain, no regime gate."* A 60-pt static range does not distinguish an expanding breakout from a late-stage exhaustion range or a contracting range—hence the unverified candidate hypothesis (*separate expanding vs contracting ranges using the last two completed windows; fade contracting large ranges after a failed fresh extreme*) is completely unimplemented in live code.
  3. **Payoff asymmetry**: Near-50/50 hit rate (`782` `TARGET` vs `781` `STOP`) with `STOP` losses (`-₹5,145.25`) exceeding `TARGET` wins (`+₹4,754.26`) by **₹390.99/trade**.

---

## 3. 45-Day Replay Stability

*(Excludes defective 19 Oct: +₹98,249.14 across 48 closes; 5 stale exits, 61 gap trades; 100% `source/source` `fee_only` basis—meaning zero depth slippage is deducted here).*

| Window | Days | Fee-Only Net ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/I | Ex-best-2 ₹ | Max DD ₹ | Closes (Loss%) |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| **All 45d** | 45 | -344,358.37 | +227,093.75 | +571,452.12 | -7,652.41 | -9,297.51 | 17/27/1 | -516,552.68 | -567,867.14 | 2,083 (50.1%) |
| **Early 22d (≤20 Nov)** | 22 | -444,001.75 | -155,707.50 | +288,294.25 | -20,181.90 | -15,436.20 | 7/15/0 | -504,023.76 | -512,789.19 | 1,124 (51.5%) |
| **Later 23d (≥23 Nov)** | 23 | +99,643.38 | +382,801.25 | +283,157.87 | +4,332.32 | -7,321.45 | 10/12/1 | -72,550.93 | -73,418.77 | 959 (48.4%) |
| **21–24 Dec** | 4 | +25,902.80 | +68,217.50 | +42,314.70 | +6,475.70 | +6,378.86 | 2/2/0 | -56,355.25 | -56,355.25 | 144 (47.9%) |
| **Strict whole** | 32 | +37,212.61 | +441,889.50 | +404,676.89 | +1,162.89 | -2,963.55 | 15/16/1 | -134,981.70 | -211,117.08 | 1,411 (48.2%) |

**Stability Diagnosis**: The apparent turnaround in `Later 23d` (+₹99,643.38) and `Strict whole` (+₹37,212.61) is an illusion driven by **zero depth slippage** and **two outlier days** (chiefly 2026-12-08 at +₹124,062.59):
- Removing the top 2 days turns `Later 23d` to **-₹72,550.93**, `Strict whole` to **-₹134,981.70**, and `21–24 Dec` to **-₹56,355.25**. Median daily P&L remains negative in `Later 23d` (**-₹7,321.45**) and `Strict whole` (**-₹2,963.55**).
- Once realistic depth slippage is modeled in `results_shadow_comparison.csv` (43d), **both halves are net negative**: Early `-₹646,281.91` and Later `-₹126,565.41` (Strict 30d `-₹325,144.26`). Thus the inferred depth-slippage drag is ~₹428k over 43d (~₹450k+ on 45d), completely erasing the thin `Later 23d` fee-only gain.

---

## 4. Trade-Level Forensics

- **Exit Reasons**:
  - `TARGET` (782t, 99.0%W): +₹3,717,829.22 (+₹4,754.26/trade, fees +₹221,109.03)
  - `STOP` (781t, 0.0%W): -₹4,018,438.54 (-₹5,145.25/trade, fees +₹204,404.29)
  - `HOLD-LIMIT` (520t, 47.1%W): -₹43,749.05 (-₹84.13/trade, fees +₹145,938.80)
  - *Takeaway*: A 1:1 `TARGET`/`STOP` split with `STOP` losing ₹391/trade more than `TARGET` wins guarantees negative expectancy before `HOLD-LIMIT` even enters.
- **Regimes (`results_shadow_regimes.csv`)**: No regime is reliably profitable. Worst bleed occurs in `DIRECTIONAL` (439t, 208W/231L, **-₹234,976.93**, strict -₹183,762.72), `COMPRESSION` (362t, 172W/190L, **-₹172,332.23**, strict -₹64,603.71), and `RANGE` (470t, 223W/247L, **-₹151,135.18**, strict +₹4,695.99). `EXHAUSTION` (-₹84,301.07, 52W/74L) and `BREAKOUT` (-₹91,711.94, 47W/47L) also hemorrhage. Only `UNCERTAIN` (-₹5,196.71 all, +₹65,266.44 strict) approaches breakeven.
- **CE vs PE & Monthly Drift**: Symmetrical failure across `CE` (999t, 49%W, -₹156,979.10) and `PE` (1,084t, 49%W, -₹187,379.27). Monthly drift shows heavy Oct/Nov bleed (`2026-10`: 480t, 50%W, -₹104,216.76; `2026-11`: 934t, 47%W, -₹346,731.22) and a fragile fee-only Dec (+₹106,589.61 on 669t, 51%W, fees +₹197,321.14) that fails ex-best-2 and depth checks.
- **IST Time-of-Day & Hold Duration**:
  - Open chop `09:15–09:44` (241t, 46%W, **-₹185,379.14**) and close `15:00+` (33t, 33%W, **-₹43,969.49**) are toxic; only `10:30–11:59` is positive (+₹161,245.89, 52%W, 493t). Note: gating on an arbitrary clock window (e.g., 10:30–12:00) is a **high-overfit risk** unless tied to opening-range formation/liquidity mechanics.
  - Sub-30s holds (`<30s`: 303t, 43%W, **-₹254,602.52**) account for **73.9%** of the entire 45d fee-only net loss (`30–119s`: 958t, 50%W, -₹68,452.90; `120–599s`: 822t, 49%W, -₹21,302.95).
- **Top 5 Winners / Losers**:
  - *Winners*: `2026-12-08 26050PE` 87.3s `TARGET` +₹93,355.87; `2026-12-08 26100PE` 181.1s `HOLD-LIMIT` +₹34,439.59; `2026-12-01 25850CE` 101.7s `TARGET` +₹34,019.60; `2026-12-22 25400CE` 21.8s `TARGET` +₹30,998.02; `2026-12-22 25350CE` 63.9s `TARGET` +₹29,517.12.
  - *Losers*: `2026-12-08 26050PE` 92.0s `STOP` -₹62,835.42; `2026-12-01 25950PE` 96.1s `STOP` -₹41,272.93; `2026-12-22 25450PE` 71.7s `STOP` -₹37,240.81; `2026-12-22 25350PE` 59.3s `STOP` -₹30,683.51; `2026-11-17 25450PE` 86.1s `STOP` -₹25,147.05. Notice top winners and losers occur on the *exact same days and strikes* (`2026-12-08 26050PE`, `2026-12-22 25350`), demonstrating coin-flip variance scaling with lot size.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across **710** recorded December trades (`19` active days, `pnl_rs` gross), **`306` trades (43.1%)** reached a positive `peak_pts > 0` before closing negative—including **`30` trades ≥ +5%**, **`8` ≥ +10%**, and **`5` ≥ +15%**. Furthermore, **`9` of 19 active days** went from positive closed cumulative balance to negative at close (e.g., `2026-12-17`: peak +₹17,082.00 → close -₹7,156.50; `2026-12-28`: peak +₹9,912.50 → close -₹27,010.75; `2026-12-16`: +₹3,909.75 → -₹13,500.50).

**Autopsy of `2026-12-28` (38 closes, peak +₹9,912.50 → close -₹27,010.75)**:
1. **Unprotected intratrade peaks**: `09:52:01 25200CE` rallied to **+9.90 pts (+8.0%)** before reversing to `STOP` **-₹7,182.50**; `09:47:39 25350PE` reached **+5.75 pts (+4.2%)** before `HOLD-LIMIT` **-₹4,485.00**; `09:56:33 25150CE` hit **+5.35 pts (+4.0%)** before `HOLD-LIMIT` **-₹2,193.75**. Static target/hold-limit exits let +4% to +8% gains decay into full stops.
2. **Rapid flip-churn**: Because `fire_id` has no episode lock, the book fired 15 trades in the first 55 minutes (`09:30` to `10:24`), flipping `CE → PE → CE → PE` within 1–2 minutes (`09:38 CE STOP`, `09:40 PE STOP`, `09:45 PE STOP`, `10:22 PE STOP`, `10:23 CE STOP`), compounding spread/slippage on choppy 10-pt impulses.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 43d)

**No isolated rule makes `fade_switch` viable.** Every rule that improves both halves still leaves the 43d depth-modeled book at **-₹573k to -₹696k** AND drops **2 `≥20%` runners** in `later`/`strict`:

| Rule | All Δ ₹ (New ₹) | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | Lost/Add ≥20% | CashPath (E / L) ₹ | ExBest (E / L) ₹ | Verdict |
|---|---:|---:|---:|---:|---|---:|---:|---|
| `trend_conflict` | +199,981.69 (-572,865.63) | +81,914.67 | +118,067.02 | +195,923.71 | **2/0** (L, S) | -20,010 / +63,185 | +54,416 / **-13,698** | Fails ExBest-L & cuts runners |
| `unconfirmed_recovery` | +128,830.99 (-644,016.33) | +96,605.48 | +32,225.51 | +72,675.55 | **2/0** (L, S) | -13,161 / -1,895 | +52,727 / **-2,263** | Doc 210: failed later checks |
| `failed_thrust` | +76,566.47 (-696,280.85) | +35,256.87 | +41,309.60 | +34,893.21 | **2/0** (L, S) | -40,098 / -9,750 | +18,896 / +14,512 | Cuts runners; -₹696k net |
| `failed_followthrough` | -44,615.65 (-817,462.97) | -53,555.20 | +8,939.55 | -37,945.41 | 0/0 | -4,656 / -3,101 | -58,000 / -2,508 | Strictly harmful |
| `premium_refusal` | -5,189.27 (-778,036.59) | +4,539.55 | -9,728.82 | -10,066.53 | 0/0 | -5,121 / +601 | +2,451 / -13,062 | Fails later half |
| `spread_toll` | +0.00 (-772,847.32) | +0.00 | +0.00 | +0.00 | 0/0 | 0 / 0 | 0 / 0 | Zero triggers |

*(All figures above are depth-modeled shadow comparisons, not touch fills; `Stress Δ` looks larger on `trend_conflict` +₹308k and `unconfirmed_recovery` +₹308k solely from trimming trade count/slippage exposure, not from creating positive standalone expectancy).*

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Comparison (45d avg/day, fee-only vs controls)**: `fade_switch` (**-₹7,652.41/day**) trails `conductor` (+₹4,868.36/day) by **-₹12,520.77/day**, `futures_only` (+₹3,091.18/day) by **-₹10,743.59/day**, and **`random_entry` (-₹3,867.07/day) by -₹3,785.34/day**. Entering randomly is statistically superior to `fade_switch`.
- **Correlation**: Daily Pearson correlation is **-0.326** vs `conductor`, **+0.018** vs `futures_only`, and **-0.103** vs `random_entry`. The negative correlation with `conductor` is negative-alpha drift/whipsaw, not hedge value.
- **Clone Overlap**: Shares **63.0%** exact-entry `(day, int_sec, key)` Jaccard overlap with `fade_switch_r002` (`1,357/2,083` vs `1,427`).
- **Overfitting Risk: `MEDIUM`** (low parameter count—only `imp_pts=10` and `range_follow=60`—so current losses are structural rather than overfit; however, **high overfitting risk** if rescued via IST clock filters like `10:30–11:59` or post-hoc regime exclusions).

---

## 8. Ranked Concrete Improvement Proposals (If Not Retired Immediately)

1. **Structural Episode Dedup + Two-Window Range State (`range15[t] < range15[t-1]`)**
   - *Mechanism*: Replace per-second `fire_id` with an impulse-episode lock (minimum 180s cooldown per direction or until `r15` resets below 3 pts) and test the Doc 209 hypothesis: only allow the fade branch when the current completed 15m window is contracting (`range15` shrinking vs prior 15m) after a failed fresh extreme; disable fading in expanding ranges.
   - *Expected Benefit*: Eliminates the sub-30s whipsaw cluster (303t, -₹254,602.52) and cuts ~50% of fee/slippage churn (~₹280k+ fees + depth drag).
   - *Runner Risk*: Low—episode locking removes re-entry churn rather than cutting multi-minute trends; must verify `>=20%` runners are preserved.
   - *Fee/Execution Realism*: Directly reduces 46.3 trades/day toward ~15–20/day, lowering depth impact.
2. **Require `failed_thrust` + `trend_conflict` Jointly Only on the Fade Branch (Structural Side Filter)**
   - *Mechanism*: Do not apply `trend_conflict` blindly to both branches; block `FADE` entries against active higher-timeframe trend (`trend_conflict`) and require a stalled impulse (`failed_thrust`), while leaving `FOLLOW` unconstrained on expanding breakouts.
   - *Expected Benefit*: Doc 192 §9 noted `fade_switch` *"does not know the side"*; isolated `trend_conflict` (+₹199,982) and `failed_thrust` (+₹76,566) improved both halves. Targeting only the counter-trend `FADE` branch avoids clipping `FOLLOW` `>=20%` runners.
   - *Runner Risk*: Medium—must confirm `Lost ≥20%` drops from `2` to `0`.
   - *Fee/Execution Realism*: Tested directly on depth-modeled `Sweep` fills; reduces adverse selection on trend days (`DIRECTIONAL` -₹235k).
3. **Peak-Lock Trailing Protection at +5% MFE (No Clock Cutoffs)**
   - *Mechanism*: Once unrealized option gain hits **+5.0%** (`peak_pts`), raise the hard stop to breakeven + fee buffer (+1.0%) and trail at 50% of peak MFE above +8%.
   - *Expected Benefit*: Targets the **306 December peak>0 → loss reversals** (including **30 trades ≥+5%** and 9 peak-positive days that closed red). Fixes the `STOP` (-₹5,145) > `TARGET` (+₹4,754) payoff inversion.
   - *Runner Risk*: Medium—breakeven stop at +5% can clip noisy pullbacks before +20% runners, so trail only above +5%/+8% rather than tightening initial `TARGET`.
   - *Fee/Execution Realism*: Exits via marketable limit/sweep; saves stop-out losses without adding entry fees.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`RETIRE_CANDIDATE`**. The book fails against `random_entry` (-₹3,785/day worse before slippage), loses -₹772,847 over 43d under depth fills, failed Doc 207/210 later checks, and is duplicated by `fade_switch_r002` (63.0% Jaccard). Do not deploy capital or rescue it with IST clock cutoffs.
- **Pre-Registered OOS Acceptance Bar (only if Proposals #1–#3 are bundled into a single clean variant)**:
  - **Sample Size**: ≥ **30 consecutive unseen trading days** and ≥ **300 trades** evaluated exclusively on depth-modeled **Sweep** fills after all fees.
  - **Primary Pass Metrics**: Net after-fee/slippage P&L **> +₹3,500/day** (beating `futures_only` +₹3,091/day), positive **Ex-best-2** net P&L, positive **median** daily P&L, and profit factor **≥ 1.15** with **≤ 25 trades/day** (eliminating fee-churn dominance).
  - **Immediate Kill Criteria**: Retire permanently if (a) OOS depth-modeled net P&L < ₹0 after 15 days, (b) OOS underperforms `random_entry` or `futures_only` at 30 days, (c) Max DD exceeds **-₹100,000**, or (d) `Lost ≥20%` runners exceeds `0` vs baseline without offsetting positive Ex-best-2 gain.
