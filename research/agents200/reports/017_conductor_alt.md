<!-- Agent 017 | target=conductor_alt | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:27:35 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`)**

`conductor_alt` has no viable forward edge and is mechanically obsolete. Its entire +₹223,364.20 45-day net profit comes from two outlier sessions (ex-best-2 is **-₹97,175.41**), its out-of-sample/later half imploded by **-₹829,953.64** relative to the early half (`+526,658.92` → `-303,294.72`), strict whole-day accounting is negative (**-₹56,115.57**), and its core `ALT_LEADER` swap became inactive on 2026-12-02 when Regime V4 moved to `ts_c20_9y`. It also shares 100.0% entry overlap with four sibling shadow accounts and was already flagged `Retire: safe now` in Doc 192 §9.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | +223,364.20 | +526,658.92 | -303,294.72 | -106,354.51 | -56,115.57 |
| **Gross P&L (₹)** | +348,253.75 | +593,560.50 | -245,306.75 | -98,803.25 | +25,268.75 |
| **Fees (₹)** | +124,889.55 | +66,901.58 | +57,987.97 | +7,551.26 | +81,384.32 |
| **Avg / Med Day (₹)** | +4,963.65 / -5,458.35 | +23,939.04 / +9,035.67 | -13,186.73 / -13,712.51 | -26,588.63 / -24,450.72 | -1,753.61 / -10,093.43 |
| **Ex-Best-2 Days (₹)** | -97,175.41 | +206,119.31 | -382,720.60 | -103,564.89 | -315,966.64 |
| **Max Drawdown (₹)** | -350,476.69 | -45,923.04 | -350,476.69 | -123,864.09 | -329,736.49 |
| **G / R / Idle Days** | 19 / 25 / 1 | 13 / 9 / 0 | 6 / 16 / 1 | 1 / 3 / 0 | 9 / 22 / 1 |
| **Closes (W/L, Loss%)** | 425 (218/207, 48.7%) | 208 (123/85, 40.9%) | 217 (95/122, 56.2%) | 37 (14/23, 62.2%) | 293 (140/153, 52.2%) |
| **≥20% Runners** | 30 | 16 | 14 | 2 | 21 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Verified directly in `apex/engine/conductor.py` (lines 1435–1449):
- **Swap Mapping (`ALT_LEADER` & `LEADER_SWAP`)**: `ALT_LEADER = {"st15_c20_9y": "c20_9y", "c20_9y": "st15_c20_9y"}` and `LEADER_SWAP["alt"] = lambda lead: ALT_LEADER.get(lead)`. Created on 16 Nov (docs/65) to run the *other* normal-day exit variant alongside whichever of `st15_c20_9y` (15-min stall exit) or `c20_9y` (plain exit) was live.
- **Unverified Hypothesis**: Direct two-way A/B swap between plain and stall exits on identical normal-day entries, checking whether repriced stall exits outperform plain exits.
- **Broken Post-V4 Mechanics**: Since 2026-12-02 (`REGIME_V4_FROM`), the live leader became `ts_c20_9y`. Because `ts_c20_9y` is absent from `ALT_LEADER`, `ALT_LEADER.get("ts_c20_9y")` returns `None`—there has been **no leader swap since 2 Dec**. Moreover, `conductor_alt` carries **no admission rule** (`regime_admit`), leaving it as an ungated legacy pool whose original A/B exit test is now properly isolated under `conductor_cy` (which swaps `c20_9y` for `ts_c20_9y` *inside* `regime_admit`).

---

## 3. 45-Day Replay Stability, Fees & Fill Realism

- **Severe Two-Half Regime Decay**: Early 22d generated `+526,658.92` (`+23,939.04/day`, `40.9%` loss rate, Max DD `-45,923.04`). Later 23d reversed to **`-303,294.72`** (`-13,186.73/day`, `56.2%` loss rate, Max DD **`-350,476.69`**). In `21–24 Dec`, loss rate spiked to `62.2%` (`-26,588.63/day`).
- **Right-Tail Concentration**: Median day over 45d is **`-5,458.35`** (25 red days vs 19 green). Removing just the top 2 days (which contributed `+320,539.61`, led by `2026-11-17` at `+212,308.72`) turns 45d net from `+223,364.20` into **`-97,175.41`**.
- **Strict Whole-Day Failure**: On the 32 strict whole days, gross edge collapses to `+25,268.75`, which `+81,384.32` in fees turns into **`-56,115.57`** (ex-best-2 **`-315,966.64`**). Across all 45d, fees (`+124,889.55`) consume **35.9%** of gross P&L (`+348,253.75`).
- **Touch-Fill Dependency & Data Exclusions**: Excludes defective `2026-10-19` (`+195,042.50`, 15 closes) and records 1 stale exit, 0 gap trades. Only **174 of 425 trades (40.9%)** received `sweep/sweep` fills on both legs (`{'sweep/sweep': 174, 'sweep/touch': 93, 'touch/sweep': 80, 'touch/touch': 78}`); **59.1%** (251 trades) relied on at least one `touch` fill, meaning real slippage would worsen net P&L further.

---

## 4. Trade-Level Forensics

### Exit Reasons
| Exit Reason | N | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL SL` | 57 | 0.0% | -1,044,622.09 | -18,326.70 | +17,020.84 |
| `COUNCIL FWD_TRAIL` | 83 | 16.9% | -385,918.61 | -4,649.62 | +21,538.36 |
| `STOP (premium -10.0 to -10.2%)` | 15 | 0.0% | -151,945.42 | -10,129.69 | +3,803.92 |
| `COUNCIL STALL` | 27 | 44.4% | -11,441.27 | -423.75 | +7,034.27 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +33,215.58 | +1,444.16 | +6,258.92 |
| `TARGET (premium +20.1%)` | 5 | 100.0% | +84,816.90 | +16,963.38 | +1,496.60 |
| `COUNCIL BE_LOCK` | 58 | 98.3% | +207,708.54 | +3,581.18 | +20,090.46 |
| `COUNCIL STALL_LOCK` | 49 | 100.0% | +300,842.03 | +6,139.63 | +14,069.97 |
| `COUNCIL TIME` | 12 | 100.0% | +337,198.92 | +28,099.91 | +4,961.08 |
| `COUNCIL TP` | 10 | 100.0% | +596,378.05 | +59,637.80 | +3,987.95 |

*Note: Table covers 339 listed exit-reason rows out of 425 total closes.* `COUNCIL SL` and `COUNCIL FWD_TRAIL` combine for **-₹1,430,540.70** across 140 trades, erasing nearly all profit from `COUNCIL TP/TIME/STALL_LOCK/BE_LOCK` (`+1,442,127.54`).

### Regimes, Side, Month, IST & Hold Duration
- **Regimes**: Only `DIRECTIONAL` (`137t, +218,621.94`, strict `+132,337.72`, ex-best `+25,663.85`) and `WARMING` (`49t, +200,888.06`, strict `+59,361.64`, ex-best `+87,345.13`) show robust edge. Massive bleed occurs in `UNCERTAIN` (`65t, -107,036.16`), `BREAKOUT` (`14t, -104,888.91`), `EXHAUSTION` (`12t, -21,993.63`), `RANGE` (`68t, -6,116.10`), and `COMPRESSION` (`73t, +28,865.20` overall, but **`-153,281.97` strict** and `-67,719.07` ex-best).
- **CE vs PE**: Stark directional asymmetry—`CE` earned **`+328,122.75`** (205t, 56%W) while `PE` lost **`-104,758.55`** (220t, 47%W).
- **Monthly Drift**: `2026-10` `+155,563.77` (85t, 55%W) → `2026-11` `+355,268.82` (173t, 57%W) → `2026-12` **`-287,468.39`** (167t, 44%W, fees `+45,122.39`).
- **IST Entry Windows**: `09:15–09:44` (`+249,515.00`, 58%W) and `12:00–13:59` (`+409,261.80`, 58%W) carry the book, while `09:45–10:29` (`-76,989.87`, 42%W), `10:30–11:59` (`-121,898.10`, 48%W), and `14:00–14:59` (`-236,524.63`, 48%W) lose heavily. (Flagged: cutting off arbitrary clock blocks like 09:45–11:59 or 14:00+ is high-overfit risk without a structural market-state driver.)
- **Hold Duration**: Fast failures `<30s` (`6t, 50%W, -35,308.12`), `30–119s` (`51t, 22%W, -467,525.95`), and `120–599s` (`180t, 50%W, -150,780.50`) lose **-₹653,614.57**, whereas holds `600–1799s` (`151t, 60%W, +778,452.15`) and `≥1800s` (`37t, 65%W, +98,526.62`) generate all gains.
- **Top 5 Winners**: `2026-10-27 22700CE` (`686s`, `COUNCIL TP`, `+92,933.46`); `2026-11-17 25450PE` (`270s`, `COUNCIL TP`, `+82,162.68`); `2026-11-17 25400CE` (`900s`, `COUNCIL TIME`, `+82,126.26`); `2026-11-17 25350CE` (`900s`, `COUNCIL TIME`, `+75,200.63`); `2026-12-08 26150PE` (`626s`, `COUNCIL TP`, `+75,031.45`).
- **Top 5 Losers**: `2026-11-17 25450CE` (`390s`, `COUNCIL SL`, `-68,247.53`); `2026-10-27 22750PE` (`32s`, `COUNCIL SL`, `-44,414.85`); `2026-12-01 25900PE` (`81s`, `COUNCIL SL`, `-40,999.35`); `2026-10-27 22650PE` (`17s`, `COUNCIL SL`, `-40,284.69`); `2026-10-27 22700CE` (`75s`, `COUNCIL SL`, `-40,030.53`). Four of five worst losers stopped out in `17s–81s`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `146` December live paper trades (`19` active days):
- **Peak-to-Loss Rate**: **`74` of `146` trades (50.7%)** achieved `peak_pts > 0` and still closed negative—including **`31` reaching `≥+5%`**, **`7` reaching `≥+10%`**, and **`3` reaching `≥+15%`** before turning into losses.
- **Intraday Account Reversals**: **`6` Dec days** saw the closed daily balance rise `>0` and finish `<0`. For example, `2026-12-23` hit a closed peak of `+8,273.40` before finishing `-24,563.98`, `2026-12-24` dropped from `+29,737.73` peak to `+12,058.77`, and `2026-12-22` bled `-63,355.50` across 19 trades (`+0.00` closed peak).
- **2026-12-28 Anatomy (`+17,191.11` net, 4 trades)**: `25300PE` peaked at `+12.80 pts (+10.4%)` yet scraped only `+221.98` via `COUNCIL BE_LOCK`, and `25250PE` peaked at `+6.00 pts (+5.9%)` before collapsing `-17.95 pts` into `COUNCIL SL` (`-22,062.04`). The day was rescued only by `25350PE` (`+16,032.28`) and `25250CE` (`+22,998.89`, `+40.5%` peak).

---

## 6. Audit of Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Lost/Add ≥20% | AvoidedL / RefusedW | CashPath (All) ₹ | Assessment |
|---|---:|---:|---:|---:|---|---|---:|---|
| `failed_thrust` | **+93,729.32** | **+47,589.98** | **+46,139.34** | **+46,801.99** | **0 / 0** | 16 / 10 | +17,177.96 | **Only clean pass** |
| `trend_conflict` | +135,652.19 | +91,693.70 | +43,958.49 | +83,068.15 | **1 / 0** | 37 / 25 | +18,376.97 | Destroys 1 runner |
| `failed_followthrough` | -97,155.07 | -98,638.29 | +1,483.22 | -83,748.40 | 1 / 0 | 0 / 0 | -105,335.84 | Destructive |
| `premium_refusal` | -35,245.00 | -35,245.00 | +0.00 | +0.00 | 0 / 0 | 0 / 2 | -2,299.84 | Hurts early |
| `unconfirmed_recovery` | -64,986.89 | -64,129.70 | -857.19 | +7,503.18 | 2 / 0 | 38 / 42 | +19,383.45 | Hurts net & runners |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | 0 / 0 | +0.00 | No-op |

**Critical Qualification**: `failed_thrust` (Doc 207/210 selected) is the sole rule improving all four splits (`+47.6k` early, `+46.1k` later, `+46.8k` strict, `+104.6k` stress, ex-best `+65.8k`) while preserving 100% of `≥20%` runners (`0/0`) and keeping `CashPath` positive in both halves (`+10,825.92` early / `+6,352.04` later). However, **even with `failed_thrust`, Later 22d remains `-272,179.18` and Strict 31d remains `-24,337.38`**, proving entry filtering alone cannot rescue this book.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Comparison**: 45d avg/day `+4,963.65` barely edges `conductor` (`+4,868.36`, diff `+95.29/day`), beats `futures_only` (`+3,091.18`, diff `+1,872.47/day`) and `random_entry` (`-3,867.07`), with daily Pearson correlations of `0.395` (`conductor`), `0.162` (`futures_only`), and `-0.164` (`random_entry`).
- **Extreme Clone Overlap**: `conductor_alt` has **100.0% exact entry overlap** (`425/425 vs 425`) with `conductor_ts`, `conductor_rt`, `conductor_m`, and `conductor_f2`, plus `96.0%` with `conductor_xs` (`409/425`) and `95.9%` with `conductor_f8` (`423/425`). Running it adds virtually zero independent signal diversity.
- **Overfitting Risk: `HIGH`**: (1) All net gains vanish ex-best-2 (`-97,175.41`); (2) Out-of-sample / later 23d is `-303,294.72`; (3) 59.1% of trades depend on `touch` fills; (4) Doc 192 §9 already noted `17/27` losing days in the 30-session sweep (`avg +0.04`, `ex-best2 -0.64`).

---

## 8. Ranked Concrete Improvement Proposals

1. **Decommission `conductor_alt` and Consolidate Leader A/B Evaluation into `conductor_cy` (Priority 1 — Structural)**:
   - *Mechanism*: Remove `conductor_alt` from active shadow tracking (`ALT_LEADER` has been dead since `ts_c20_9y` launched on 2026-12-02) and rely on `conductor_cy` for plain `c20_9y` vs `ts_c20_9y` exit comparisons under live `regime_admit`.
   - *Expected Benefit*: Eliminates a 100%-entry-cloned, ungated account bleeding `-287,468.39` in Dec (`-106,354.51` in 21–24 Dec) without losing any independent hypothesis.
   - *Runner & Fee Realism*: Zero runner loss; frees research/telemetry surface from un-gated fills where fees already eat 35.9% of gross.
2. **Enforce `failed_thrust` Entry Gate Across Any Surviving `c20_9y`/`ts_c20_9y` Pool (Priority 2 — If Retained for Testing)**:
   - *Mechanism*: Reject entries flagged by `failed_thrust`, directly targeting early momentum-failure entries responsible for `30–119s` `COUNCIL SL` stops (`51t, 22%W, -467,525.95`).
   - *Expected Benefit*: In 44d isolated tests, improved both halves (`+47,589.98` early, `+46,139.34` later), strict (`+46,801.99`), and stress (`+104,558.35`), cutting 26 entries (saving ~₹7.5k+ fees) with positive `CashPath` (`+17,177.96`).
   - *Runner & Fee Realism*: `0/0` `≥20%` runners lost in-sample; must be validated exclusively on `sweep/sweep` depth ticks rather than `touch` estimates.
3. **Repair `COUNCIL FWD_TRAIL` / Arm Cost-Covered Structural Lock After `+10%` MFE, Plus `regime_admit` Gate on `UNCERTAIN`/`BREAKOUT` (Priority 3 — Structural Exit & Regime Fix)**:
   - *Mechanism*: Fix `COUNCIL FWD_TRAIL` (`83t, 16.9%W, -385,918.61`) and add a post-impulse breakeven-plus-fees lock once unrealized premium reaches `+10%` (preventing the 7 trades ≥+10% and 31 trades ≥+5% in Dec from reversing into `-10%` `COUNCIL SL`), paired with `regime_admit` blocking `UNCERTAIN` (`-107.0k`) and `BREAKOUT` (`-104.9k`)—avoiding arbitrary IST clock walls (`09:45–11:59` / `14:00+`).
   - *Expected Benefit*: Addresses the 50.7% (`74/146`) Dec peak-to-loss reversal rate and eliminates non-directional regime bleed without time-of-day overfitting.
   - *Runner & Fee Realism*: High risk of choking `600–1799s` runners (`+778,452.15`) if lock triggers below `+10%` or trails too tightly; requires `sweep`-only exit validation.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Retire `conductor_alt` immediately rather than patching an obsolete `ALT_LEADER` pointer with no `regime_admit` gate.

If the owner ever chooses to test a gated successor before full deletion, it must pass this **pre-registered OOS bar**:
- **Sample Size**: Minimum **30 consecutive live/forward sessions** (≥200 closed trades) evaluated solely on **whole-lot `account_after_fees` with `sweep`-depth fills** (no `touch` credit, no defective/partial-day inclusions).
- **Acceptance Metrics**: (1) Net OOS P&L **> ₹0** and **ex-best-2 days > ₹0**; (2) Win-rate ≥50% with `≥20%` runner retention **≥90%** vs baseline `ts_c20_9y`; (3) Peak-to-loss reversal rate on `≥+10%` MFE trades **<15%**.
- **Hard Kill Criteria**: Immediate permanent retirement if after 15 OOS sessions cumulative net after-fee P&L `< -₹75,000`, `Max DD < -₹120,000`, or strict whole-day median remains negative with zero active swap advantage over `conductor_cy`.
