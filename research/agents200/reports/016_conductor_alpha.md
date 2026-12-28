<!-- Agent 016 | target=conductor_alpha | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:27:28 IST -->

# Research Report — Agent #016: `conductor_alpha` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE`** (Confidence: **HIGH** | Overfitting Risk: **HIGH**).  
`conductor_alpha` exhibits severe out-of-sample decay, extreme tail/in-sample concentration, zero qualifying rule upgrades (`NONE`), heavy clone redundancy (`74.1%` Jaccard overlap with `conductor_four` and `conductor_rg`), and acute peak-to-loss bleed in December live paper trading. Its Doc 192 §9 status (`Retire: safe now`) is confirmed by the 45-day and December live evidence.

| Metric | All 45d (ex-19 Oct) | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (OOS) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (after fees)** | **+₹831,709.91** | **+₹747,445.27** | **+₹84,264.64** | **-₹67,628.72** | **+₹358,158.62** |
| **Gross P&L** | +₹931,277.75 | +₹805,668.50 | +₹125,609.25 | -₹61,701.25 | +₹418,720.25 |
| **Fees Paid** | +₹99,567.84 | +₹58,223.23 | +₹41,344.61 | +₹5,927.47 | +₹60,561.63 |
| **Avg / Median Day** | +₹18,482.44 / +₹1,075.95 | +₹33,974.79 / +₹12,370.49 | +₹3,663.68 / -₹2,335.75 | -₹16,907.18 / -₹10,401.56 | +₹11,192.46 / -₹1,643.83 |
| **Green / Red / Idle** | 23 / 21 / 1 | 14 / 8 / 0 | 9 / 13 / 1 | 1 / 3 / 0 | 13 / 18 / 1 |
| **Ex-Best-2 Days Net** | +₹432,126.07 | +₹347,861.43 | **-₹89,933.51** | **-₹72,392.39** | +₹62,816.78 |
| **Max Drawdown** | -₹184,301.50 | -₹39,388.84 | -₹184,301.50 | -₹72,896.30 | -₹165,504.01 |
| **Closes (W/L/F, Loss%)** | 302 (172/130/0, 43.0%) | 166 (104/62/0, 37.3%) | 136 (68/68/0, 50.0%) | 25 (10/15/0, 60.0%) | 197 (103/94/0, 47.7%) |
| **≥20% Runners** | 26 | 14 | 12 | 2 | 19 |
| **Sweep / Touch** | 108 / 256 | 56 / 143 | 52 / 113 | 14 / 13 | 78 / 160 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/summit.py` (`ALPHA_RULES`) and `apex/engine/conductor.py` (`AdaptiveConductor._summit_admit`), `conductor_alpha` trades the 5-book conductor stack—`ts_c20_9y` (Leader), `spot_orb45` (ORB), `apex_edge` (Pullback), `noise_brk` (Breakout), and `spot_pb45` (filler)—first gated by `conductor.regime_admit` and then by the six original Alpha admission filters (`policy="alpha"`):
1. **`filler`** (`filler_min = 60.0`): permits `spot_pb45` only within 60 minutes after a losing Leader (`ts_c20_9y`) trade on that side.
2. **`rest_all`** (`rest_all_min = 30.0`): pauses all books for 30 minutes if one family loses twice consecutively.
3. **`rest_lead`** (`rest_lead_min = 60.0`): rests the Leader for 60 minutes on the side it lost.
4. **`iv_line`** (`iv_line = 15.0`): refuses Leader entries when the option's implied volatility is `< 15.0%` (skipped if quote/IV reading is missing).
5. **`rest_any`** (`rest_any_min = 45.0`): rests the Leader 45 minutes on a side where any account book lost.
6. **`or_open`**: opening-range admission check.

Crucially, `conductor_alpha` is frozen as a historical record (`"alpha is a record and keeps its six"`): it lacks Summit's 8 additional entry filters (`crowd_won`, `crowd_lost`, `quiet_start`, `jump`, `cheaper`, `against`, `late_put`, `high_call`), lacks `rest_brk`, and has **no account-level exit rules** (`EXIT_RULES["alpha"] = ()`, omitting Summit's `late_take`). Per `summit.py`, all six rules were selected **in hindsight on the 36 taped days from 21 Oct to 11 Dec 2026**. The unverified prior hypothesis—comparing `iv_line` against the same fixed-strike surface relative to prior intraday volatility—is rejected unless downstream slot/cash-path effects remain net positive.

---

## 3. 45-Day Replay Stability

*(Excludes defective 19 Oct: +₹97,520.28 across 14 closes; ₹1,00,000 daily reset; `account_after_fees`.)*

1. **In-Sample vs. Out-of-Sample Cliff**: Early 22d (≤20 Nov, fully inside the 21 Oct–11 Dec hindsight design window) generated **+₹747,445.27 (89.9% of total 45d net)** at +₹33,974.79/day with a -₹39,388.84 Max DD. Later 23d (≥23 Nov) collapsed **88.7%** to **+₹84,264.64** (+₹3,663.68/day), flipped median daily P&L negative (**-₹2,335.75**), turned Green/Red negative (**9/13/1**), raised loss rate from 37.3% to 50.0%, and suffered a **-₹184,301.50 Max DD** (1.84x daily reset capital).
2. **Ex-Best-2 & Skew Fragility**: Across 45 days, the best two days (`2026-11-17` +₹204,392.75 plus one other top day) account for **+₹399,583.84 (48.0% of total net)**, leaving mean (+₹18,482) at 17.2x median (+₹1,076). In Later 23d, removing the best 2 days (`2026-12-01` +₹90,949.09, etc.) produces **-₹89,933.51**. In pure OOS **21–24 Dec**, net P&L is **-₹67,628.72** (60.0% loss rate, worst day `2026-12-22` -₹52,093.19).
3. **Strict Whole-Day & Fill/Fee Drag**: On Strict whole days (32d), net drops 56.9% to **+₹358,158.62** with a negative median (**-₹1,643.83**), **13/18/1** G/R/Idle, **-₹165,504.01** Max DD, and only **+₹62,816.78** ex-best-2 (+₹1,963/day). Fees consume **₹99,567.84** (10.7% of gross overall, spiking to **32.9% of gross** in Later 23d: ₹41,344.61 on ₹125,609.25 gross). Fill-basis audit shows only **108/302 (35.8%)** are pure `sweep/sweep` fills; **194/302 (64.2%)** rely on `touch` execution on entry, exit, or both (`sweep/touch`: 64, `touch/sweep`: 68, `touch/touch`: 62), with 1 stale exit and 0 gap trades.

---

## 4. Trade-Level Forensics

- **Exit-Reason Polarization**: Just **14 trades (4.6%)**—`COUNCIL TP` (7t, 100%W, **+₹557,689.78**, avg +₹79,670) and `COUNCIL TIME` (7t, 100%W, **+₹292,948.08**, avg +₹41,850)—generated **+₹850,637.86 (102.3% of total 45d net)**. Conversely, `COUNCIL SL` (29t, 0%W, **-₹690,059.42**, avg -₹23,795) and **`COUNCIL FWD_TRAIL` (50t, 16.0%W, -₹227,170.97, avg -₹4,543)** bled **-₹917,230.39**, compounded by `STOP -10.1%/-10.2%` (10t, -₹99,915.47) and `COUNCIL STALL` (14t, 50%W, -₹7,640.11). `BE_LOCK` (40t, +₹179,174.96) and `STALL_LOCK` (38t, +₹235,588.40) partially cushioned bleed but did not protect `FWD_TRAIL` losers.
- **Regimes**: `DIRECTIONAL` (+₹485,350.03, 103t, 62/41, strict +₹248,767.00) and `WARMING` (+₹230,665.24, 37t, 24/13, strict +₹80,383.66) carry the book. `BREAKOUT` (-₹29,282.59, ex-best -₹113,304.66, strict -₹44,889.55), `UNCERTAIN` (-₹41,807.02, ex-best -₹80,255.34), and `EXHAUSTION` (-₹12,996.55, strict -₹13,835.20) are net losers. `COMPRESSION` (+₹69,786.95) collapses to **-₹26,797.32** ex-best and **-₹92,585.63** on Strict days.
- **Side & Monthly Drift**: `CE` (144t, 62%W, +₹548,115.47) outperforms `PE` (158t, 52%W, +₹283,594.44). Monthly performance decays sharply from in-sample `2026-10` (73t, 56%W, **+₹225,544.80**, fees ₹26,050.70) and `2026-11` (126t, 66%W, **+₹613,122.32**, fees ₹42,379.93) to **`2026-12` (103t, 47%W, -₹6,957.21**, where ₹31,137.21 in fees erased +₹24,180.00 gross).
- **IST Time-of-Day & Hold Duration**: `09:15-09:44` (57t, 63%W, +₹312,861.34) and `12:00-13:59` (88t, 62%W, +₹533,744.52) drive profits, whereas `09:45-10:29` stalls (+₹15,745.04, 47%W) and **`14:00-14:59` loses -₹71,325.79** (29t, 55%W). By duration, **`30-119s` holds (28t, 29%W) bleed -₹280,715.05 (-₹10,025.54/trade)**, while `600-1799s` (110t, 64%W, +₹792,862.50) is the core profitable horizon.
- **Top 5 Winners vs. Losers**: Top 5 winners total +₹458,888.77 (55.2% of 45d net: `25000PE` 409s `TP` +₹121,766.45; `22700CE` 686s `TP` +₹92,933.46; `24900CE` 235s `TP` +₹84,022.07; `25450PE` 270s `TP` +₹80,253.28; `25400CE` 900s `TIME` +₹79,913.51). Top 5 losers total -₹243,874.09, all `COUNCIL SL` (`25450CE` 390s -₹66,531.73; `24900CE` 194s -₹55,125.75; `22700CE` 75s -₹44,707.90; `22750PE` 32s -₹44,414.85; `26000CE` 34s -₹33,093.86)—three occurring within 32–75s.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `39` recorded December live paper trades over `8` active sessions (`2026-12-16` to `2026-12-28`), `conductor_alpha` posted **5 red days vs. 3 green days**, totaling **+₹1,972.75 gross** across the 5 `pnl_rs(gross)` sessions (16–22 Dec) and **-₹16,762.40 net** across the 3 `net_rs` sessions (23–28 Dec; combined unadjusted sum `-₹14,789.65`).

| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |
|---|---:|---:|---:|---|
| 2026-12-16 | 3 | -16,773.25 | +0.00 | `pnl_rs(gross)` |
| 2026-12-17 | 3 | -28,203.50 | +0.00 | `pnl_rs(gross)` |
| 2026-12-18 | 4 | +14,855.75 | +14,855.75 | `pnl_rs(gross)` |
| 2026-12-21 | 3 | +49,796.50 | +49,796.50 | `pnl_rs(gross)` |
| 2026-12-22 | 12 | -17,702.75 | +0.00 | `pnl_rs(gross)` |
| 2026-12-23 | 6 | -16,774.95 | +8,273.40 | `net_rs` |
| 2026-12-24 | 6 | +19,258.81 | +29,737.73 | `net_rs` |
| 2026-12-28 | 2 | -19,246.26 | +221.98 | `net_rs` |

**Peak-to-Loss Autopsy**: **20 of 39 trades (51.3%)** had `peak_pts > 0` before closing negative—**9 reached `>=+5%`**, **2 reached `>=+10%`**, and **1 reached `>=+15%`**. Closed daily balance went positive then ended negative on **2 of 8 days** (`2026-12-23`: +₹8,273.40 peak → -₹16,774.95; `2026-12-28`: +₹221.98 → -₹19,246.26). On `2026-12-28`, `25300 PE` (09:21:00→09:31:36, 122.81→123.45) peaked `+12.80 pts (+10.4%)` yet scratched `+₹221.98` via `COUNCIL BE_LOCK`, and `25250 PE` (10:02:01→10:14:55, 101.32→81.60) peaked `+6.00 pts (+5.9%)` before collapsing `-17.95 pts` into `COUNCIL SL` (-₹19,468.24). Because `alpha` has no `late_take` exit and relies on `COUNCIL BE_LOCK`/`FWD_TRAIL`/`SL`, modest +5–10% MFE surges regularly mean-revert into full stops or fee-eaten scratches.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Doc 207/210 selected **`NONE` (`no candidate qualified`)**. None of the six candidate filters improved both early and later halves while preserving `>=20%` runners and surviving `CashPath` slot effects:

| Rule | All Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | Lost/Add ≥20% | Stress Δ (All/Early/Later) | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| `failed_followthrough` | -58,349.02 | -77,128.74 | +18,779.72 | -69,274.64 | 0 / 0 | -57.7k / -75.5k / +17.8k | **Fail**: +12 losses, ExBest -₹83.0k |
| `failed_thrust` | -104,761.66 | -32,344.90 | -72,416.76 | -98,681.46 | **2 / 0** | -91.7k / -25.9k / -65.8k | **Fail**: clips 2 runners, flips Later negative (-₹317) |
| `premium_refusal` | -31,749.09 | -31,749.09 | +0.00 | +0.00 | 0 / 0 | -30.2k / -30.2k / +0.00 | **Fail**: 0 avoided losses, 2 refused winners |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | +0.00 | **Inert**: zero trades filtered |
| `trend_conflict` | -6,952.45 | -11,743.51 | +4,791.06 | +35,799.65 | 0 / 0 | +18.1k / +0.7k / +17.4k | **Fail**: Direct +₹19.4k wiped by CashPath -₹26.4k; ExBest -₹25.5k all, -₹29.2k early, -₹13.7k later |
| `unconfirmed_recovery` | -278,068.41 | -152,298.77 | -125,769.64 | -146,271.42 | **2 / 0** | -241.8k / -130.0k / -111.7k | **Fail**: refuses 38W vs 23L, clips 2 runners |

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day)**: `conductor_alpha` (+₹18,482.44) outperforms `conductor` (+₹4,868.36, +₹13,614.08/d), `futures_only` (+₹3,091.18, +₹15,391.26/d), and `random_entry` (-₹3,867.07, +₹22,349.51/d). Daily Pearson correlations are `0.274` (`conductor`), `0.360` (`futures_only`), and `-0.245` (`random_entry`). However, almost all outperformance occurred inside the 36-day in-sample rule-selection window; in Later 23d (+₹3,663.68/d), alpha converged toward `futures_only` and turned negative ex-best-2.
- **Clone Overlap**: `conductor_alpha` shares `>=66%` exact-entry `(day, int_sec, key)` Jaccard similarity with six sibling books: **`conductor_rg` (74.1%, 275/302 vs 344)**, **`conductor_four` (74.1%, 275/302 vs 344)**, `conductor_fl` (72.5%, 274/302 vs 350), `conductor_cy` (71.8%, 268/302 vs 339), `conductor_cxe` (69.3%, 262/302 vs 338), and `conductor_c9s` (66.0%, 256/302 vs 342). Because 91.1% of its entries replicate `conductor_four`, it offers minimal portfolio diversification.
- **Overfitting Risk: `HIGH`** — Six rules calibrated in hindsight on 21 Oct–11 Dec collapsed immediately OOS (-88.7% in Later 23d, -₹67.6k in 21–24 Dec, negative Strict median), with 64.2% `touch`-dependent fills and 48.0% of net concentrated in 2 days.

---

## 8. Ranked Concrete Improvement Proposals

*(If `conductor_alpha`'s mechanics are ever refactored rather than retired, prioritize structural fixes over arbitrary clock cutoffs:)*

1. **MFE-Tiered Profit Ratchet & `FWD_TRAIL` Gate (Targets 20/39 Dec Reversals & -₹227k `FWD_TRAIL` Bleed)**
   - *Mechanism*: Replace `alpha`'s empty `EXIT_RULES` with a two-tier MFE floor: at `+8%` option MFE, raise stop floor to `+2%` (covering ~₹330/trade fees); at `+12%` MFE, raise floor to `+5%`; disable `COUNCIL FWD_TRAIL` exits once MFE `>= +6%` unless spot momentum reverses past entry.
   - *Expected Benefit*: Converts the `9` Dec trades that reached `>=+5%` before closing negative into small wins/scratches, cutting `FWD_TRAIL` (-₹227.2k) and SL (-₹690.1k) bleed.
   - *Runner-Destruction Risk*: Medium—test `+8%→+2%` vs `+10%→+3%` and reject if `>=20%` runners drop below 24/26.
   - *Execution/Fee Realism*: Validate on `sweep/sweep` fills so `+2%` locks survive bid-ask spread and statutory charges.
2. **Dynamic Intraday IV-Surface Gate + `BREAKOUT`/`EXHAUSTION` Regime Exclusion (Targets -₹42.3k Regime Bleed & Static `iv_line = 15.0`)**
   - *Mechanism*: (a) Block admissions in `BREAKOUT` (-₹29.3k; -₹113.3k ex-best) and `EXHAUSTION` (-₹13.0k); (b) replace static `iv_line = 15.0` with a prior-session/rolling same-moneyness IV-to-15m-RV ratio gate (`n >= 10` observations floor to avoid sparse early-bar distortion).
   - *Expected Benefit*: Eliminates Doc 192 §9's primary bleed (`BREAKOUT`) and adapts Leader entry to December's lower-edge vol environment while cutting ~₹330/trade fees.
   - *Runner-Destruction Risk*: Low (`BREAKOUT`+`EXHAUSTION` had only 2 of 26 `>=20%` runners), but must verify `CashPath` slot displacement does not mirror `trend_conflict`'s -₹26.4k CashPath penalty.
   - *Execution/Fee Realism*: Reduces fee-to-gross drag (32.9% in Later 23d).
3. **`30-119s` Fast-Failure Structural Invalidation + `rest_brk` Cooldown (Targets -₹280.7k Fast-Stop Cluster)**
   - *Mechanism*: Port Summit's `rest_brk` (60m Breakout cooldown after loss) and add an early invalidation rule during `30-119s`: if option MAE hits `-6%` and underlying spot re-crosses inside entry trigger, exit immediately rather than absorbing a full `-23.8k` `COUNCIL SL`.
   - *Expected Benefit*: Directly targets the 28-trade `30-119s` bucket (29%W, -₹280.7k) and 3 of the top 5 losers (32–75s).
   - *Runner-Destruction Risk*: Moderate—audit how many of the 26 `>=20%` runners dipped `-6%` in `30-119s` before recovering.
   - *Execution/Fee Realism*: Model adverse `sweep` exit slippage on rapid momentum failures.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`RETIRE_CANDIDATE`**. `conductor_alpha` is a superseded 6-rule hindsight benchmark with 74.1% clone overlap to `conductor_four`, negative ex-best-2 and negative median P&L post-23 Nov, zero qualifying isolated rule improvements, and net losses in December replay and live paper. Decommission from capital allocation and track `conductor_summit` / structural exit improvements instead.
- **Pre-Registered OOS Acceptance Bar (Mandatory if any modified branch is ever re-tested)**:
  - **Sample Size**: Minimum **40 consecutive post-cutoff trading sessions** (≥150 closed trades, strict whole-day accounting included, zero in-sample overlap).
  - **Primary Metrics (all evaluated on `sweep/sweep` + actual fees `account_after_fees`)**:
    1. OOS Net P&L `> +₹4,000/day` **and** Median daily P&L `> ₹0`.
    2. Ex-best-2 OOS Net P&L `> +₹2,000/day`.
    3. `>=20%` runner preservation `>= 90%` of baseline rate (`>= 0.50` runners/day).
    4. Peak-to-loss reversal rate on trades reaching `>=+5%` MFE reduced from `9/39 (23.1%)` to `< 10%`.
  - **Kill Criteria**: Immediate permanent retirement if after 20 OOS sessions cumulative net is `< ₹0`, Max DD exceeds `-₹100,000` (1.0x daily reset), or `CashPath` + fee drag erases >35% of gross rule P&L.
