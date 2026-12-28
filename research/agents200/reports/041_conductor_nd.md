<!-- Agent 041 | target=conductor_nd | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:32:15 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`)**

`conductor_nd` fails every viability test: it loses money **before fees** (`-₹128,654.50` gross), loses **`-₹193,204.09` net** over just `17` active trading days (`23` days post-activation), has an even worse ex-best-2 P&L of **`-₹249,218.80`**, and underperforms `random_entry` (`-₹4,293.42/day` vs `-₹3,867.07/day` over 45d; `-₹8,400.18/day` in its active window). Its `2026-11-21` activation cutoff leaves zero early-half data, `80.1%` (`205/256`) of trades involve at least one optimistic `touch` fill, and **none** of the Doc 207/209 isolated rules qualified (`NONE`). Aligns with Doc 192 §9 (`Retire: safe now`).

| Metric | 45d All (23d Active Window) | Later 23d (`>=23 Nov`) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|
| **Net P&L (after fees)** | **-₹193,204.09** | **-₹193,204.09** | **-₹61,482.79** | **-₹183,009.17** |
| **Gross P&L** | -₹128,654.50 | -₹128,654.50 | -₹48,698.00 | -₹129,782.25 |
| **Fees** | +₹64,549.59 | +₹64,549.59 | +₹12,784.79 | +₹53,226.92 |
| **Avg / Day** | -₹4,293.42 | -₹8,400.18 | -₹15,370.70 | -₹5,719.04 |
| **G / R / Idle Days** | 6 / 11 / 28 | 6 / 11 / 6 | 0 / 3 / 1 | 5 / 9 / 18 |
| **Ex-Best-2 Net P&L** | -₹249,218.80 | -₹249,218.80 | -₹60,662.30 | -₹239,023.88 |
| **Max Drawdown** | -₹221,836.98 | -₹221,836.98 | -₹61,482.79 | -₹211,642.06 |
| **Closes (W/L/F, Loss%)** | 256 (98/158/0, 61.7%) | 256 (98/158/0, 61.7%) | 48 (16/32/0, 66.7%) | 218 (83/135/0, 61.9%) |
| **Runners (`>=20%`)** | 2 | 2 | 0 | 1 |
| **Sweep / Touch Counts** | 51 / 285 | 51 / 285 | 13 / 47 | 43 / 244 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Verified directly in `apex/engine/conductor.py` (`L1152–1154`, `L1382–1391`, `L1772`):
- **Pool Definition**: `ONLY_POOL["normal_duo"] = ("t28_fwd", "t28_fill")`. Line `1772` confirms `normal_duo` is an independent frozen shadow pool with **no inherited live champion pool** (`c20_*`) and **no `regime_admit` gate**.
- **Admission Gate (`normal_duo_block(day, trade)`, `L1382–1391`)**:
  1. Rejects all sessions prior to `NORMAL_DUO_FROM = "2026-11-21"` (`"normal duo: before its forward observation window"`).
  2. Parses `_expiry_of(trade)` and `day` (`%Y-%m-%d`); invalid/missing expiry fails closed (`"normal duo: unknown contract expiry"`).
  3. Admits only contracts where `exp_date > session_date` (`None`), blocking expiry-day sessions (`"normal duo: expiry session or expired contract"`).
- **Unverified Prior Hypothesis**: Proposed breaking concurrent ties toward `t28_fill` (retest) only when spot confirms the basis-adjusted parity break, retaining `t28_fwd` priority on missing data. In practice, `209/256` (`81.6%`) of executed entries match `t28_fill`, meaning `t28_fill` dominates the book's all-day trades without any regime filter—explaining Doc 192 §9's diagnosis (`two t28 books traded all day: loses before costs`, `167 of 262` lost, `10 of 17` losing days, avg `-0.82`, ex-best-2 `-1.00`).

---

## 3. 45-Day Replay Stability & Execution Realism

- **Early 22d (`<=20 Nov`) vs Later 23d (`>=23 Nov`)**: Early 22d is strictly **`+₹0.00`** (`0` closes, `0/0/22` idle) due to `NORMAL_DUO_FROM = "2026-11-21"`. Consequently, the 45d daily average (`-₹4,293.42`) artificially dilutes the active-window bleed by ~50%: across the **Later 23d**, net loss is **`-₹8,400.18/day`** (`6` green / `11` red / `6` blocked expiry days; **`-₹11,364.95` per active normal day**).
- **Dec Acceleration (`21–24 Dec`)**: Over 4 days (`1` idle expiry day on `2026-12-22`), the book lost **`-₹61,482.79`** (`-₹15,370.70/day`, `0/3/1`, `66.7%` trade loss rate, worst day `2026-12-23` at **`-₹37,905.68`**) with **`0` runners >=20%**.
- **Strict Whole-Day Consistency**: Filtering to `32` strict whole days yields **`-₹183,009.17`** (`-₹5,719.04/day`, `5/9/18`, ex-best-2 `-₹239,023.88`, max DD `-₹211,642.06`, `1` runner `>=20%`). Removing the two best days (`2026-11-25` `+₹28,632.89` and the next best) drops 45d P&L from `-₹193,204.09` to **`-₹249,218.80`**.
- **Fees & Fill-Basis Fragility**: Fees (`+₹64,549.59`, `₹252.15/trade`) expand a gross loss of `-₹128,654.50` by `50.2%`. Worse, fill-basis counts are `sweep/sweep: 51`, `touch/sweep: 73`, `sweep/touch: 52`, `touch/touch: 80` (`0` stale exits, `0` gap trades). Only **`19.9%` (`51/256`)** of trades have realistic `sweep/sweep` fills on both legs; **`80.1%` (`205/256`)** rely on at least one optimistic `touch` fill. Live `sweep` slippage would push losses materially deeper.

---

## 4. Trade-Level Forensics

### Exit Reasons & Structural R:R Mismatch
- **Filler Stops (`-7.0%` to `-7.5%`)**: The 6 listed stop buckets (`16` @ `-7.2%`, `16` @ `-7.1%`, `15` @ `-7.0%`, `9` @ `-7.5%`, `8` @ `-7.4%`, `8` @ `-7.3%`) account for `72` trades (`0%` win) losing **`-₹487,168.79`** (`-₹6,766.23` avg net loss).
- **Filler Targets (`+10.0%` to `+10.3%`)**: The 4 listed target buckets (`14` @ `+10.1%`, `8` @ `+10.0%`, `7` @ `+10.2%`, `6` @ `+10.3%`) account for `35` trades (`100%` win) gaining **`+₹293,513.57`** (`+₹8,386.10` avg net win).
- **`EARLY_CUSHION` Fee Trap**: `37` trades peaked at `+4.5%` and exited at `+0.5%` (`19`t, `21.1%` win, `-₹11,260.61`) or `+0.4%` (`18`t, `0.0%` win, `-₹22,607.43`), totaling **`-₹33,868.04`** (`-₹915.35/trade`). Fees (`~₹252/trade`) plus slippage turn a `+0.4%/+0.5%` exit into an almost guaranteed net loss.
- With a `1.24:1` reward-to-risk ratio (`+₹8,386 / ₹6,766`) on filler exits and `38.3%` overall win rate (below the `~44.6%` breakeven win rate), expectancy is structurally negative.

### Regimes, Side, Drift, IST Clock & Hold Duration
| Dimension | Breakdown & Key Figures |
|---|---|
| **Regimes** | `DIRECTIONAL`: 98t, 30/68, **`-₹190,006.62`** (Ex-best `-₹202,375.19`, Strict `-₹176,751.04`, 1 `>=20%`)<br>`EXHAUSTION`: 14t, 4/10, **`-₹45,868.63`** · `WARMING`: 27t, 12/15, `-₹17,809.60` · `UNCERTAIN`: 43t, 20/23, `-₹2,585.52`<br>`COMPRESSION`: 33t, 14/19, **`+₹47,438.84`** (Ex-best `+₹20,383.95`, Strict `+₹45,089.09`, 1 `>=20%`)<br>`RANGE`: 31t, 14/17, `+₹13,992.90` (Ex-best **`-₹2,531.96`**) · `BREAKOUT`: 10t, 4/6, `+₹1,634.54` (Ex-best `-₹9,635.85`) |
| **CE vs PE** | `CE`: 111t, 39%W, `-₹73,357.17` (`-₹660.88/t`) · `PE`: 145t, 38%W, `-₹119,846.92` (`-₹826.53/t`) |
| **Monthly Drift** | `2026-11`: 45t, 38%W, `-₹29,989.09` (`-₹666.42/t`, fees `+₹11,522.59`)<br>`2026-12`: 211t, 38%W, `-₹163,215.00` (`-₹773.53/t`, fees `+₹53,027.00`) |
| **Entry IST** | `09:15-09:44`: 29t, 41%W, `+₹6,833.28` · `09:45-10:29`: 45t, 44%W, `-₹22,999.10` · `10:30-11:59`: 65t, 38%W, `-₹58,474.53`<br>`12:00-13:59`: 84t, 38%W, `-₹7,523.08` · `14:00-14:59`: 33t, 27%W, **`-₹111,040.66`** (`-₹3,364.87/t`) |
| **Hold Duration** | `<30s`: 4t, 50%W, `-₹1,251.03` · `30-119s`: 32t, 31%W, `-₹51,550.01` · `120-599s`: 143t, 35%W, **`-₹183,361.58`**<br>`600-1799s`: 72t, 46%W, **`+₹27,002.79`** · `>=1800s`: 5t, 60%W, **`+₹15,955.74`** |

- **Key Concentration**: `DIRECTIONAL` (`-₹190.0k`) and `EXHAUSTION` (`-₹45.9k`) explain `122%` of total net losses. Entries between `14:00–14:59` (`33`t) lost `-₹111,040.66`, yet even excluding `14:00–14:59` entirely, `09:15–13:59` (`223`t) still loses **`-₹82,163.43`**. Short holds (`30–599s`, `175`t) lost **`-₹234,911.59`**, whereas holds `>=600s` (`77`t) made `+₹42,958.53`.
- **Top 5 Winners**: `2026-12-03 25850PE` (`989.4s`, `TRAIL +28.6%` of `+36.0%` peak, `locked +18%`, **`+₹26,323.85`**); `2026-11-25 25650CE` (`439.7s`, `BOOK at 25800`, `locked +18%`, `+₹16,090.40`); `2026-11-27 25800PE` (`812.7s`, `TRAIL +25.1%` of `+31.7%` peak, `locked +18%`, `+₹15,747.67`); `2026-12-07 25650CE` (`727.5s`, `BOOK at DAY HIGH`, `+₹12,257.00`); `2026-12-16 25700CE` (`1774.2s`, `TARGET +10.3%`, `+₹12,048.61`).
- **Top 5 Losers**: All five are `t28_fwd`-style `-10%` hard stops (`-10.1%` to `-10.7%`) held `124.3s–700.8s`: `2026-12-03 25700PE` (`-₹13,365.77`), `2026-12-24 25400PE` (`-₹12,126.57`), `2026-12-07 25800PE` (`-₹11,975.53`), `2026-12-07 25850PE` (`-₹11,831.93`), `2026-12-21 25550CE` (`-₹11,454.86`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `204` recorded Dec trades (`14` active days) in `data/paper/2026-12-*.json`:
- **`115` of `204` trades (`56.4%`)** reached `peak_pts > 0` before closing negative.
- **`38` trades (`18.6%` of all Dec trades)** hit **`>=+5%`** unrealized gain and still reversed into a loss, while **`0`** hit `>=+10%` or `>=+15%` before reversing.
- **Mechanical Root Cause**: `t28_fill` caps exits at `TARGET +10%`, while `EARLY_CUSHION` only triggers after `+4.5%` fades back to `+0.4%/+0.5%` (which loses money net of fees) and profit lock does not engage until `+18%`. Thus, any trade peaking between `+5.0%` and `+9.9%` has **zero profit-protection floor** and rides reversals straight down to `-₹915` `EARLY_CUSHION` losses or `-7%/-10%` stops.
- **Daily Peak-to-Loss Reversals**: `4` Dec days went `>0` in closed balance and finished `<0`. Note that Dec 16–21 paper logs track `pnl_rs(gross)` (e.g., Dec 21 closed `+₹43,007.25` gross from `+₹79,904.50` peak), whereas Dec 23–28 track `net_rs`. On **`2026-12-23`**, closed net balance peaked at **`+₹7,940.15`** before collapsing to **`-₹46,572.14`** (`-₹54,512.29` swing across `15` trades). On **`2026-12-28`** (`14` trades, `+₹24,122.95` net, peak `+₹24,122.95`), all `6` losers had `peak_pts > 0`, including trade #11 (`10:53:25 25300CE`), which peaked at **`+8.65 pts (+6.0%)`** before hitting `STOP (filler premium -8.3%)` for **`-₹8,425.30`**.

---

## 6. Audit of Isolated Rule Tests (Doc 207/209)

Because Early 22d has `0` trades (`+₹0.00` across all rules), **no rule can pass two-half out-of-sample validation**. Even on Later 23d alone:

| Rule | Later 23d Δ ₹ | New Net ₹ | AvoidedL / RefusedW | Lost/Add `>=20%` | Stress Δ ₹ | ExBest Δ ₹ | Verdict |
|---|---:|---:|---|---:|---:|---:|---|
| `trend_conflict` | +₹67,242.96 | -₹125,961.13 | 22 / 7 | **1 / 0** | +₹77,906.00 | +₹52,117.38 | Fails: still -₹126k, kills 50% runners |
| `unconfirmed_recovery` | +₹54,740.66 | -₹138,463.43 | 39 / 16 | **1 / 0** | +₹77,988.16 | +₹38,442.60 | Fails: still -₹138k, kills 50% runners |
| `failed_followthrough` | +₹3,313.02 | -₹189,891.07 | 0 / 0 (`LossΔ +10`) | 0 / 0 | +₹2,361.75 | -₹13,671.46 | Fails: noise, negative ExBest |
| `failed_thrust` | -₹9,851.02 | -₹203,055.11 | 22 / 19 | **1 / 0** | +₹7,715.43 | -₹26,829.40 | Fails: worsens P&L |
| `premium_refusal` | -₹1,737.98 | -₹194,942.07 | 1 / 2 | 0 / 0 | -₹448.72 | -₹14,113.24 | Fails |
| `spread_toll` | +₹0.00 | -₹193,204.09 | 0 / 0 | 0 / 0 | +₹0.00 | +₹0.00 | No effect |

Doc 207/210's selection of **`NONE` (`no candidate qualified`)** is fully validated: the top rule leaves `-₹125,961.13` net loss while destroying half (`1/2`) of the book's `>=20%` runners.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks**: `conductor` (`+₹4,868.36/day`), `futures_only` (`+₹3,091.18/day`), `random_entry` (`-₹3,867.07/day`). `conductor_nd` (`-₹4,293.42/day` over 45d; `-₹8,400.18/day` over 23d) trails `conductor` by **`-₹9,161.78/day`**, `futures_only` by **`-₹7,384.60/day`**, and **`random_entry` by `-₹426.36/day`**.
- **Correlation & Clone Overlap**: Daily Pearson correlations are low (`0.200` vs `conductor`, `0.113` vs `futures_only`, `0.136` vs `random_entry`), confirming it adds uncorrelated **losses**. Exact-entry `(day, int_sec, key)` Jaccard overlap with **`t28_fill`** is **`27.9%`** (`209/256` entries match `t28_fill` vs `703` total), confirming `conductor_nd` is primarily a date-gated, normal-day subset of `t28_fill` + `t28_fwd`.
- **Overfitting Risk: `HIGH`**: Zero early-half trades, `80.1%` non-`sweep/sweep` fills, and heavy regime (`COMPRESSION` `+₹47.4k` on only `33` trades; `RANGE` `+₹14.0k` collapses to `-₹2.5k` ex-best) and clock (`14:00–14:59` `-₹111.0k`) skewness. Banning `14:00–14:59` via an arbitrary clock wall would be pure hindsight overfitting—and still leave `-₹82.2k` net losses.

---

## 8. Ranked Concrete Improvement Proposals (If Ever Re-Tested)

1. **Decouple `t28_fill` from `DIRECTIONAL`/`EXHAUSTION` Impulse Regimes (Retaining `t28_fwd` Runners)**
   - *Mechanism*: Replace unguarded `normal_duo_block` with a causal directional-impulse/trend-conflict block applied specifically to `t28_fill` (`81.6%` of trades) while preserving `t28_fwd` trailing entries.
   - *Expected Benefit & Runner Risk*: Directly targets the `-₹235,875.25` combined `DIRECTIONAL + EXHAUSTION` bleed where `trend_conflict` improved Direct P&L by `+₹71,981.95`. Applying the gate to `t28_fill` rather than `t28_fwd` aims to avoid killing the `TRAIL`/`BOOK` `>=20%` runners that `trend_conflict` refused (`1/0`).
   - *Execution/Fee Realism*: Cutting counter-trend filler churn saves `₹252/trade` in fees and avoids `touch`-fill traps, though remaining `COMPRESSION`/`RANGE` sample (`64` trades, `~₹61k`) is thin.
2. **Eliminate the `EARLY_CUSHION` (`+4.5% -> +0.4%/+0.5%`) Fee Trap & `+5%–9.9%` Dead-Zone**
   - *Mechanism*: Remove the `+0.4%/+0.5%` exit floor (`37`t, `-₹33,868.04`, `0–21.1%` win) and replace it with a cost-aware ratchet: once MFE reaches `>=+5.5%`, raise stop to `+1.5%` (covering round-trip fees + `1`-tick slippage), leaving `+18%` lock and `+20%+` trails untouched.
   - *Expected Benefit & Runner Risk*: Directly targets the `38` Dec trades that hit `>=+5%` before reversing into `-7%/-10%` stops or `-₹915` cushion leaks. **Runner risk: LOW–MEDIUM** (only `4%` pullback room from `+5.5%`, so choppy `t28_fwd` runners must be verified not to get stopped before `+10%`).
   - *Execution/Fee Realism*: Must be tested exclusively on `sweep/sweep` fills; on a `₹125` option, `+1.5%` is `+1.9 pts`, easily erased by `touch` spread.
3. **Test Spot-Confirmed Parity-Break Tie-Breaking & Align `-10%` vs `-7%` Risk Asymmetry**
   - *Mechanism*: Evaluate the unverified parity-break hypothesis on post-21-Nov concurrent triggers (`t28_fill` priority only when spot confirms basis-adjusted parity break; `t28_fwd` priority otherwise) and cap `t28_fwd` hard stops at `-7.5%` instead of `-10%` (`-₹11.5k to -₹13.4k` top losers).
   - *Expected Benefit & Runner Risk*: Caps tail losses (`-₹13.4k` single-trade hits) and reduces `t28_fill` over-trading (`1.24:1` R:R at `38%` win). **Runner risk: LOW** if `t28_fwd`'s trailing exit remains uncapped.
   - *Execution/Fee Realism*: Quote synchronization delays entries in fast moves; backtest must enforce `sweep/sweep` fills + quote-sync latency penalty.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Bar

**Recommendation: `RETIRE_CANDIDATE`**. `conductor_nd` should be retired immediately (consistent with Doc 192 §9 `Retire: safe now` and Doc 207/210 `NONE`). Do not promote or allocate shadow tracking cycles to the raw `t28_fwd + t28_fill` duo.

**Pre-Registered OOS Acceptance Bar** (required before any modified `normal_duo` variant could ever re-enter testing):
- **Sample Size**: Minimum **`30` active normal sessions** (`>=200` closed trades) strictly post-freeze, zero arbitrary IST clock cutoffs.
- **Execution Basis**: Evaluated on **`sweep/sweep` after-fee fills** (not `touch` or gross prices).
- **Acceptance Hurdle**: Positive net expectancy (`>= +₹2,500/active-day`), positive **`ex-best-2` net P&L**, win-day rate `>=50%`, beats `random_entry` by `> +₹5,000/day`, and retains `>=67%` (`>=2/3`) of baseline `>=20%` runners.
- **Kill Criteria**: Immediate permanent retirement if cumulative net drawdown breaches **`-₹50,000`** or active-session gross expectancy is `< ₹0` at the 15-session checkpoint.
