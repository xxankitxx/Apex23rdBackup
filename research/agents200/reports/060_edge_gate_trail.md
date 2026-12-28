<!-- Agent 060 | target=edge_gate_trail | kind=original_book | cluster=01_live_pair_and_edge | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:34:23 IST -->

# Agent 060 Forensic Audit — `edge_gate_trail` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`) | Overfitting Risk: `HIGH`**

`edge_gate_trail` should be **retired as a standalone live book**. It has **94.5% exact-entry overlap** with `edge_gate_only` (`120/127` entries), its positive 45-day headline (`+151,923.37` fee-only; `+124,794.82` depth-modeled `Base`) is entirely driven by the early Oct/Nov window (`+206,236.59`) and two outlier days (`Ex-best-2 = -12,531.66`), and its true out-of-sample Later 23d (`-54,313.22` fee-only / `-62,201.91` depth-modeled) and December live/replay records (`-107,408.66`, `31%` win rate) collapse. Once depth slippage (`-₹27,128.55` across 45d) is included, `edge_gate_trail` (`+2,773.22/day`) **underperforms `futures_only` (`+3,091.18/day`)** while taking 127 option trades and `-₹121,076.13` max drawdown.

| Metric | All 45d (Fee-Only) | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) | Depth-Modeled `Base` (45d) |
|---|---:|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | **+151,923.37** | +206,236.59 | **-54,313.22** | **-33,876.54** | +62,157.91 | **+124,794.82** |
| **Gross P&L (₹)** | +187,388.50 | +224,432.00 | -37,043.50 | -29,942.25 | +86,294.00 | — |
| **Fees (₹)** | +35,465.13 | +18,195.41 | +17,269.72 | +3,934.29 | +24,136.09 | — |
| **Avg / Med Day (₹)** | +3,376.07 / -1,331.33 | +9,374.39 / +4,988.95 | -2,361.44 / -6,902.62 | -8,469.14 / -8,256.11 | +1,942.43 / -3,175.68 | +2,773.22 / — |
| **G / R / Idle Days** | 17 / 25 / 3 | 13 / 9 / 0 | 4 / 16 / 3 | 0 / 3 / 1 | 11 / 18 / 3 | — |
| **Ex-Best-2 Days (₹)** | **-12,531.66** | +67,265.66 | **-150,465.14** | -31,491.83 | **-59,689.05** | — |
| **Max Drawdown (₹)** | -121,076.13 | -52,680.70 | -121,076.13 | -33,876.54 | -114,500.00 | — |
| **Closes (W/L/F, Loss%)** | 127 (58/69/0, 54.3%) | 63 (36/27/0, 42.9%) | 64 (22/42/0, 65.6%) | 14 (4/10/0, 71.4%) | 88 (38/50/0, 56.8%) | — |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Inspecting `apex/engine/paper.py` confirms two stacked components on top of the underlying spot book:
1. **`buyer_edge_gate` (`apex/engine/paper.py:867-888`)**: Blocks option buys unless `ratio = 0.5 * gamma * v_min30 / abs(theta_min) >= gt_min`, where `v_min30` is spot's trailing 30-minute realized variance per minute. Crucially, the docstring records that `gt_min >= 0.5` was derived from a **6-day study (`19–27 Oct`, 104 entries)**—making the Oct replay strictly in-sample.
2. **`_hard_stop_gain_trail` (`apex/engine/paper.py:946-986`)**: Sits atop the spot book's exits on fresh prints (`age <= EXIT_QUOTE_STALE_S`), enforcing (a) a hard premium stop `prem_hard_stop` (`-10%`), (b) an optional early-stall timer (`ts_min_s` / `ts_prog_pct`), and (c) a `gt_smooth_s`-second moving-average gain trail (`_GT_BUF`) armed at `gt_arm_pct` (observed in trade exit logs as `+18%` lock/arm).

The **prior unverified hypothesis** proposed tightening only the discretionary floor after the gain trail arms using a drop in `gt_ratio` plus a lower bid high. Doc 192 §9 (30-session sweep, 12 Nov–24 Dec) already flagged that `99 of 102 buys are edge_gate_only's; the stop and trail change little` (lost `44 of 79`, `15 of 24` losing days, ex-best2 `-0.28`, prior label: `Retire: only with other changes`). Doc 207/210 selected **`NONE` (`no candidate qualified`)**.

---

## 3. 45-Day Replay Stability & Execution Realism

- **Fee-only vs Depth-Modeled Reality**: Native replay (`results_native_daily.csv`) uses `source_fee_only` (`127` fills `source/source`, `0/0` Sweep/Touch, `0` stale exits, **`24` gap trades [18.9%]**, excl. defective 19 Oct `+35,112.26` over 3 closes). Comparing fee-only (`+151,923.37`) to depth-modeled `Base` in Section 4 (`+124,794.82`) reveals a **`₹27,128.55` (`₹213.61/trade`) depth-slippage haircut**, alongside **`₹35,465.13` (`18.9%` of gross)** in fees.
- **Severe In-Sample vs OOS Decay**:
  - **Early 22d (≤20 Nov)**: `+206,236.59` fee-only (`+186,996.73` depth `Base`), `57.1%` win rate, Ex-best-2 `+67,265.66`—anchored by 23 Oct (`+90,789.50`, best day, inside the 19–27 Oct calibration window).
  - **Later 23d (≥23 Nov)**: **`-54,313.22`** fee-only (`-62,201.91` depth `Base`), **`4G/16R/3I`**, win rate drops to **`34.4%`**, median day **`-6,902.62`**, Ex-best-2 **`-150,465.14`**, Max DD **`-121,076.13`**. Without the single 25 Nov outlier (`+73,665.53`), Later 23d loses **`-127,978.75`** on fee-only!
  - **21–24 Dec (4d)**: **`-33,876.54`** (`0G/3R/1I`, `71.4%` loss rate, median `-8,256.11`).
  - **Strict whole (32d)**: `+62,157.91` fee-only (`+43,074.17` depth `Base`), median day `-3,175.68`, Ex-best-2 **`-59,689.05`**.
- **Tail Reliance**: Only `2` outlier days (`2026-10-23` `+90,789.50` and `2026-11-25` `+73,665.53`) keep the 45d fee-only total positive; Ex-best-2 is negative across All 45d (`-12,531.66`), Later 23d (`-150,465.14`), and Strict 32d (`-59,689.05`). (Note: native summary reports `0` `≥20%` days/entries, whereas `results_shadow_regimes.csv` logs `11` trade-level `≥20%` premium runners.)

---

## 4. Trade-Level Forensics

- **Exit Reasons (`45d`)**: The `-10%` hard stop dominates losses—the top printed `STOP (premium -10.X %, hard stop -10 %)` rows alone represent `35` trades at **`0.0%` win rate and `-340,240.84`** (`~-9,721/trade`), slipping up to `-13.2%` (`-11,767.22` on 27 Nov `25900PE`). Worse, `TRAIL` exits (`18` trades) win only **`16.7%`** (`-61,728.82`, `-3,429.38/trade`). Profit capture comes almost exclusively from structural spot exits (`BOOK at PDL`, `BOOK at 22500/25800`, `BOOK at PDC`, `BOOK at DAY LOW`, `TARGET`) armed at `+18%`.
- **Regime Concentration (`results_shadow_regimes.csv`, depth-modeled)**:
  - `UNCERTAIN` (`13d`, `20t`, `9W/11L`): **`+135,457.74`** (Ex-best `+33,232.80`, `3` `≥20%`) — **108.5% of total 45d depth-modeled net (`+124,794.82`)**!
  - `DIRECTIONAL` (`29d`, `53t`, `22W/31L`): **`-6,783.95`** (Ex-best `-40,051.21`, `6` `≥20%`) — net negative in the book's largest regime.
  - `COMPRESSION` (`20d`, `25t`): `+13,537.66` (Ex-best `+1,331.78`, `2` `≥20%`); `WARMING` (`11d`, `13t`): `+28,328.15` (Strict `-10,161.39`); `RANGE` (`12t`): **`-24,434.89`**; `EXHAUSTION` (`3t`): `-13,373.94`; `BREAKOUT` (`1t`): `-7,935.95`.
- **Side & Monthly Drift**: `CE` (`55t`, `51%W`, `+104,045.64`) materially outperforms `PE` (`72t`, `39%W`, `+47,877.73`; 4 of top 5 losers are PEs). Monthly P&L collapsed sequentially: `2026-10` `+100,956.23` (`48%W`) → `2026-11` `+158,375.80` (`56%W`) → **`2026-12` `-107,408.66` (`49t`, `31%W`, fees `+13,226.91`)**.
- **IST Time & Hold Duration**: Mid-morning `09:45-11:59` (`50t`) lost **`-51,324.20`** (`32%-40%W`) and `14:00-14:59` (`11t`) lost `-11,093.21`, vs `09:15-09:44` (`+92,008.76`) and `12:00-13:59` (`+122,332.02`). Structurally, hold duration is the sharpest split: **`<120s` trades (`23t`) went `1W/22L` (`-125,660.37`)**, `<600s` (`64t`) went `18W/46L` (`-159,450.44`), whereas **`>=600s` (`63t`) went `38W/25L` (`+311,373.81`)**. Trailing 30-min variance `v_min30` admits entries into dead/reversing micro-regimes that stop out inside 2 minutes.
- **Top 5 Winners / Losers**: Winners all held `1,142s–3,413s` (`+61,468.69` `22850PE` PDL; `+40,986.16` `22450CE` `22500`; `+40,112.03` `25750CE` Target; `+33,553.50` `26000PE` `25800`; `+28,402.93` `23050PE` PDC). Losers were `-10.1%` to `-13.2%` hard stops (`-18,107.48` down to `-11,767.22`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `46` Dec live paper trades (`14` active days), **`30` trades (`65.2%`) had `peak_pts > 0` before ending negative**: **`16` reached `≥+5%`**, **`4` reached `≥+10%`**, and **`0` reached `≥+15%`**. Moreover, **`3` Dec days went positive in closed balance and finished red**:
- `2026-12-23`: closed peak `+4,680.00` → close **`-12,704.25`**
- `2026-12-24`: closed peak `+20,520.50` → close **`-1,332.50`**
- `2026-12-28`: closed peak `+12,363.00` (`25350PE` locked `+18%`, `BOOK at 25200`) → close **`+809.25`** after `25300PE` peaked at `+0.5%` and hit `-10.7%` hard stop (`-11,553.75`) in 65s.

**Autopsy**: Because the lock/gain-trail only arms at **`+18%`** while the hard stop sits at **`-10%`**, every trade peaking between `+5%` and `+17.9%` (`16` Dec reversals!) sits unprotected in a **18-point dead zone** and rides all the way down to a full `-10%` hard stop. Notably, **zero** Dec reversals reached `+15%`, meaning the prior hypothesis (tightening after `+18%` arming) misses the actual Dec failure mode completely.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Every Doc 207/209 rule failed on depth-modeled tests:

| Rule | All 45d Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | Later ExBest Δ ₹ | Strict ExBest Δ ₹ | Lost/Add ≥20% | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `failed_followthrough` | +14,546.10 | +11,953.35 | +2,592.75 | +918.42 | **-3,883.14** | **-9,662.06** | 0/0 | Fail (cash-path/strict fail) |
| `failed_thrust` | -57,151.66 | -70,861.00 | +13,709.34 | -60,065.88 | -8,571.48 | -77,565.82 | **3/0** | Fail (destroys runners) |
| `premium_refusal` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | Inert |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | Inert |
| `trend_conflict` | -15,688.49 | -34,036.64 | +18,348.15 | -31,796.95 | -1,963.28 | -52,108.38 | **6/0** | Fail (destroys 6 runners) |
| `unconfirmed_recovery` | -101,638.87 | -51,006.75 | -50,632.12 | -53,087.51 | -65,963.51 | -72,415.63 | **6/0** | Fail (all windows negative) |

Only `failed_followthrough` had positive overall delta (`+14,546.10`), but `0/0` avoided-loss/refused-win entries, negative `Direct ₹` (`-1,994.93`) and `ExBest` (`-9,662.06`) in Strict 32d, and negative `ExBest` (`-3,883.14`) in Later 23d—pure cash-path artifact.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmarks**: 45d avg/day fee-only `+3,376.07` vs `conductor` (`+4,868.36` account after fees; `-1,492.28/day`), `futures_only` (`+3,091.18` rule after fees; `+284.90/day`), `random_entry` (`-3,867.07`). On depth-modeled `Base` (`+2,773.22/day`), `edge_gate_trail` **loses to `futures_only` by `-317.96/day`**.
- **Clones**: Jaccard exact-entry overlap is **`94.5%` with `edge_gate_only` (`120/127 vs 120`)**, **`87.3%` with `apex_edge` (`117/127 vs 124`)**, `69.9%` `conductor_pl`, `63.5%` `conductor_pf`, **`63.3%` `conductor` (`114/127 vs 167`, daily Pearson `r=0.580`)**, `56.5%` `conductor_pp`. Daily correlation vs `futures_only` is `-0.128` and vs `random_entry` is `-0.046`.
- **Overfitting Risk (`HIGH`)**: The gate parameter (`gt_min`) was fit on `19–27 Oct` (which contains the best single day, 23 Oct `+90.8k`), profits are concentrated in `UNCERTAIN` (`108.5%` of total) and two outlier days, and out-of-sample Later 23d (`-62.2k` depth) and Dec (`-107.4k`) broke down. Filtering by IST clock (`09:45-11:59`) or regime (`UNCERTAIN` only) would compound overfit risk and is rejected.

---

## 8. Ranked Concrete Improvement Proposals (If Exit Mechanics Are Salvaged Elsewhere)

1. **+10% MFE Breakeven Floor to Close the `+5%–+17.9%` Dead Zone (Do NOT tighten post-`+18%` trail via `gt_ratio`)**
   - *Mechanism*: In `_hard_stop_gain_trail`, once `ts_best >= +10.0%` (raw or 5s peak), raise `prem_hard_stop` from `-10%` to `+0.5%` entry+fee floor; leave post-`+18%` lock/trail untouched.
   - *Expected Benefit*: Targets the `4` Dec `≥+10%` peak-to-loss reversals and caps `-10%` givebacks without touching `BOOK`/`TARGET` runs above `+18%`.
   - *Runner-Destruction Risk*: Moderate; must verify how many of the `11` `≥20%` runners retrace below `+0.5%` after touching `+10%`.
   - *Execution/Fee Realism*: On sweep fills (`~₹214/trade` depth cost), a `+0.5%` trigger nets roughly `-1%` to `-2%` after fees/slippage instead of `-10.1%` to `-13.2%`.

2. **Activate Mechanical Early-Stall Time Stop (`ts_min_s = 120`, `ts_prog_pct = +2.0%`, `r < -2.0%`)**
   - *Mechanism*: Use the existing `ts_min_s` / `ts_prog_pct` branch in `_hard_stop_gain_trail` (`paper.py:965-968`), adding `r < -2.0%` so flat consolidations aren't killed. No arbitrary time-of-day cutoff.
   - *Expected Benefit*: Directly attacks the `23` `<120s` trades (`1W/22L`, `-125,660.37`) before they bleed to `-10%` hard stops.
   - *Runner-Destruction Risk*: Low (`<120s` had `4.3%` win rate); requiring `r < -2%` protects slow-burn `>=1800s` trades (`45%W`, `+34.3k`).
   - *Execution/Fee Realism*: Cuts loss per dud from `~-9.7k` to `~-3.5k` including depth slippage, with zero added entry turnover.

3. **Replace Stale `v_min30` in `buyer_edge_gate` with `min(v_min10, v_min30)` (Short-Horizon Variance Confirmation)**
   - *Mechanism*: Compute `ratio` using `min(v_min10, v_min30)` so post-open variance collapse immediately closes the gate rather than staying open for 30 minutes on morning `v_min30` memory (fixes mid-morning `-51.3k` bleed structurally without clock walls).
   - *Expected Benefit*: Blocks dead-tape `RANGE` (`-24.4k`) and `DIRECTIONAL` (`-6.8k`) entries that currently trigger `-10%` stops and `16.7%W` `TRAIL` exits.
   - *Runner-Destruction Risk*: High during sudden `COMPRESSION` breakouts (`+13.5k`, `2` `≥20%` runners) where `v_min10` lags initial expansion.
   - *Execution/Fee Realism*: Directly saves `~₹493/trade` combined fee (`₹279`) and depth slippage (`₹214`) per blocked entry.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation**: **`RETIRE_CANDIDATE`**. Keep `edge_gate_trail` retired rather than maintaining a 94.5% duplicate of `edge_gate_only`. Only if Proposals #1–#3 are tested on `edge_gate_only` / `conductor` and pass the pre-registered OOS bar below should the modified exit/gate mechanics be promoted:

- **Pre-Registered OOS Sample**: Minimum **`30` strict whole trading days** and **`>=60` closed trades**, evaluated strictly on **funded whole-lot `sweep` fills after all fees** (no `fee_only` or `touch` assumptions).
- **Primary Acceptance Criteria (ALL must hold)**:
  1. **Outperform `futures_only` after fees** (`>+3,100/day` or positive delta vs concurrent `futures_only` benchmark) and **positive Ex-best-2 P&L**.
  2. **Runner preservation**: Lose `<=1` of `>=20%` premium runners vs baseline (`>=90%` retention).
  3. **Peak-to-loss reduction**: `>=+5%` peak-to-negative reversal rate drops from `34.8%` (`16/46` in Dec) to **`<15%`**, and `TRAIL` win rate rises above **`45%`**.
  4. **Regime & side balance**: Net positive in `DIRECTIONAL` regime (`>0`) and `PE` side win rate `>=45%`.
- **Automatic Kill Criteria**: Terminate immediately if rolling 15-day OOS sweep P&L hits `<-₹35,000`, `Ex-best-2` turns negative over 20+ days, or `>=2` `>=20%` runners are clipped early.
