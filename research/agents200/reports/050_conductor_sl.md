<!-- Agent 050 | target=conductor_sl | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:32:17 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: HIGH).**
`conductor_sl` has no standalone edge and should be retired from shadow/live consideration. While the 45-day headline shows `+₹190,918.51` (`+₹4,242.63/day`), that figure is completely illusory: **ex-best-2 P&L is `-₹79,922.84`**, **median day is `-₹5,270.21`** (`18G / 26R / 1I`), **strict whole-lot replay is `-₹53,295.26`**, and **max drawdown hits `-₹332,004.98`** (`3.32x` daily reset capital). Worse, `conductor_sl` is a **74.2% Jaccard clone** (`317/319` entries identical) of `conductor_m`, underperforms baseline `conductor` by **`-₹625.73/day`**, relies on optimistic `touch` pricing on **60.8%** of trades (`194/319`), and collapses in **Later 23d (`-₹272,522.18`)** and **December (`-₹298,903.59`, `35%` win rate)**.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (after fees)** | **+₹190,918.51** | +₹463,440.69 | **-₹272,522.18** | -₹84,638.45 | **-₹53,295.26** |
| **Gross P&L** | +₹287,764.75 | +₹519,993.50 | -₹232,228.75 | -₹79,768.00 | +₹7,390.50 |
| **Fees** | +₹96,846.24 | +₹56,552.81 | +₹40,293.43 | +₹4,870.45 | +₹60,685.76 |
| **Avg / Median Day** | +₹4,242.63 / -₹5,270.21 | +₹21,065.49 / +₹4,939.19 | -₹11,848.79 / -₹16,128.10 | -₹21,159.61 / -₹18,108.26 | -₹1,665.48 / -₹14,100.92 |
| **G / R / Idle Days** | 18 / 26 / 1 (40.0% G) | 13 / 9 / 0 (59.1% G) | 5 / 17 / 1 (21.7% G) | 1 / 3 / 0 (25.0% G) | 11 / 20 / 1 (34.4% G) |
| **Ex-Best-2 Net P&L** | **-₹79,922.84** | +₹192,599.34 | **-₹353,532.85** | -₹78,637.78 | **-₹269,973.18** |
| **Max Drawdown** | **-₹332,004.98** | -₹55,333.45 | -₹332,004.98 | -₹94,555.09 | -₹304,639.05 |
| **Closes (W/L, Loss%)** | 319 (164/155, 48.6%) | 176 (107/69, 39.2%) | 143 (57/86, 60.1%) | 19 (6/13, 68.4%) | 209 (99/110, 52.6%) |
| **≥20% Runners** | 23 | 13 | 10 | 1 | 16 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

`conductor_sl` belongs to Cluster `02_conductor_and_summit` (Family: `Same-side history`, `original_book`) and runs the shared `conductor_m` R20-family pool behind `AdaptiveConductor._read_tape` and `admit` (`apex/engine/conductor.py`, lines 1803 and 1929–1937) with `self.policy == "sidelock"`.

Verified admission logic (`conductor.py` L1929–1937 + Doc 209):
1. On each candidate trigger `pe`, `admit` calls `self._read_tape(books)` to load up to **12 closed C20-family gross outcomes per option side** (`sd = key.rsplit("|", 1)[-1]`, i.e., `CE` or `PE`) for the current day.
2. Once `len(tp) >= SIDE_MIN` (**3 observations**), it counts `won = sum(tp)` (positive gross trades) vs `lost = len(tp) - won` (nonpositive gross trades).
3. If `lost > won`, `admit` returns `"side lock: c20 {sd} today {won} won, {lost} lost"`, blocking the entry.

**Hypothesis tested:** Blocking a side (`CE` or `PE`) once its intraday C20 tape is net-losing (`lost > won`, `N >= 3`) prevents chasing a dead/choppy option direction. **Empirical result:** Failed. Multiple C20 shadow books fire on the same underlying market episode, inflating `N` from 1 correlated failure to ≥3 tape losses, locking out subsequent clean trends while failing to block fresh reversals (`Doc 192 §9`: `104 of 171` lost, `18 of 28` red days, ex-best2 `-0.89`, prior label `Retire: safe now`).

---

## 3. 45-Day Replay Stability

- **Extreme outlier dependence:** The best single day (`2026-11-17`, `+₹169,135.57`) and second-best day (`+₹101,705.78` implied) sum to **`+₹270,841.35` (`141.9%` of total 45d net)**. Excluding those 2 days turns 45d net into **`-₹79,922.84`**.
- **Catastrophic early-to-late decay:** Early 22d (`+₹21,065.49/day`, `39.2%` loss rate, `-₹55,333.45` max DD) collapses by **`-₹32,914.28/day`** in Later 23d (`-₹11,848.79/day`, `60.1%` loss rate, `-₹332,004.98` max DD, `17` red days vs `5` green). The final 4 days (`21–24 Dec`) bleed `-₹21,159.61/day` (`68.4%` loss rate).
- **Whole-lot sizing & fees:** Under strict whole-lot sizing (`32d`), gross profit shrinks to `+₹7,390.50` while fees reach `+₹60,685.76` (**`821%` of gross**), leaving `-₹53,295.26` net (`-₹269,973.18` ex-best-2). Across all 45d, fees (`+₹96,846.24`) consume **`33.7%`** of gross (`+₹287,764.75`).
- **Execution sensitivity:** Only **`125/319` (`39.2%`)** trades are full-depth `sweep/sweep`; **`194/319` (`60.8%`)** rely on `touch` pricing (`61` `sweep/touch`, `66` `touch/sweep`, `67` `touch/touch`). Defective `19 Oct` (`+₹112,052.88`, `12` closes) is properly excluded; `1` stale exit, `0` gap trades.

---

## 4. Trade-Level Forensics

- **Exit Reasons (top 12 buckets = 249/319 trades):**
  - *Massive bleeders:* `COUNCIL SL` (`41t`, `0.0%` W, **`-₹851,060.36`**, avg `-₹20,757.57`) and `COUNCIL FWD_TRAIL` (`54t`, **`14.8%` W**, **`-₹257,122.06`**, avg `-₹4,761.52`) destroy `-₹1.108M` combined, plus `STOP -10.0%/-10.2%` (`9t`, `0%` W, `-₹92,899.97`) and `COUNCIL STALL` (`20t`, `40.0%` W, `-₹14,245.39`).
  - *Profit engines:* `COUNCIL TP` (`8t`, `100%` W, **`+₹529,307.33`**, avg `+₹66,163.42`), `COUNCIL STALL_LOCK` (`43t`, `100%` W, `+₹253,627.00`), `COUNCIL TIME` (`8t`, `100%` W, `+₹245,641.03`), `COUNCIL BE_LOCK` (`35t`, `97.1%` W, `+₹114,336.58`), `TARGET +20.1%/+20.2%` (`9t`, `100%` W, `+₹155,251.07`), `TIME 30m` (`22t`, `59.1%` W, `+₹37,543.59`).
- **Regimes (`results_shadow_regimes.csv`):** Only `WARMING` (`43t`, `27/16`, `+₹218,640.82`, strict `+₹79,442.83`) and `DIRECTIONAL` (`102t`, `54/48`, `+₹181,074.45`, strict `+₹77,089.14`, ex-best `+₹10,639.81`) hold up. `COMPRESSION` (`+₹58,342.59`) turns **`-₹22,852.29` ex-best** and **`-₹95,714.75` strict**. `UNCERTAIN` (`-₹130,483.26`), `BREAKOUT` (`-₹76,993.26`), `RANGE` (`-₹70,506.40`), and `EXHAUSTION` (`-₹6,135.99`) all bleed.
- **CE vs PE & Monthly Drift:** `CE` (`155t`, `57%` W, **`+₹288,055.88`**) vs `PE` (`164t`, `46%` W, **`-₹97,137.37`**) — a `₹385,193` spread, though 2 of the top 3 winners are `PE`. Monthly collapse is monotonic from Nov peak: `2026-10` `+₹108,366.92` (`56%` W) → `2026-11` `+₹381,455.18` (`63%` W) → **`2026-12` `-₹298,903.59` (`35%` W, `113t`)**.
- **IST Time-of-Day & Hold Duration:** `09:15–09:44` (`+₹271,098.89`, `60%` W) and `12:00–13:59` (`+₹220,983.85`, `55%` W) generate all gains, while `10:30–11:59` (`-₹91,700.09`, `47%` W) and `14:00–14:59` (`-₹214,620.52`, `49%` W, `37t`) bleed heavily. Hold duration reveals severe immediate adverse selection: **`30–119s` (`32t`) wins just `19%` and loses `-₹392,368.58` (`-₹12,262/trade`)**; total `<120s` (`37t`) loses **`-₹427,547.53`**, vs `600–1799s` (`117t`, `59%` W, `+₹583,189.46`).
- **Top 5 Winners:** `11-09 25000PE` 409s `TP` (`+₹81,019.30`), `10-27 22700CE` 686s `TP` (`+₹78,056.56`), `12-08 26150PE` 626s `TP` (`+₹75,031.45`), `10-26 22450CE` 705s `FWD_TRAIL` (`+₹73,194.36`), `11-17 25400CE` 900s `TIME` (`+₹71,062.51`).
- **Top 5 Losers (all `COUNCIL SL`):** `11-17 25450CE` 390s (`-₹59,049.38`), `11-09 24900CE` 194s (`-₹36,750.51`), `10-27 22750PE` 32s (`-₹35,734.23`), `10-27 22650PE` 17s (`-₹30,801.59`), `10-27 22700CE` 75s (`-₹30,661.01`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `107` December paper trades (`19` active days):
- **`60` trades (`56.1%`)** went positive (`peak_pts > 0`) before closing negative: **`26` (`24.3%`) reached `≥+5%`**, **`7` (`6.5%`) reached `≥+10%`**, and **`3` (`2.8%`) reached `≥+15%`** before turning into losses.
- **`6` of `19` active days (`31.6%`)** had a positive closed intraday balance before finishing negative (e.g., `2026-12-23`: closed peak `+₹8,273.40` → close `-₹24,563.98`; `2026-12-24` gave back `71.8%` of its `+₹29,737.73` peak to end `+₹8,386.29`; `2026-12-22` lost `-₹53,615.25` gross with `+₹0.00` peak).
- **2026-12-28 Autopsy (`4` closes, `+₹17,191.11` net):** `25350PE` hit `+20.0%` (`+₹16,032.28`) and `25250CE` hit `+40.5%` (`+₹22,998.89` via `LOCK` armed at `+18%`), yet **`25250PE` peaked at `+6.00 pts (+5.9%)` before reversing to `COUNCIL SL` (`-₹22,062.04`)**, erasing more than the entire prior winner, while `25300PE` peaked at `+12.80 pts (+10.4%)` and settled for `+₹221.98` (`COUNCIL BE_LOCK`). Because `LOCK` only arms at `+18%` and `COUNCIL FWD_TRAIL` fails `85.2%` of the time, trades peaking `+5%` to `+15%` are systematically exposed to full SL reversals.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 44d)

| Rule | All Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | Stress Δ ₹ | Direct / CashPath ₹ | AvoidL/RefW | Lost/Add ≥20% | ExBest Δ ₹ | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|---|---:|---|
| **`trend_conflict`** | **+137,776.01** | +84,621.56 | +53,154.45 | +100,634.02 | +160,456.36 | +122,810 / +14,966 | 33 / 20 | **0 / 0** | +117,955.15 | **Genuine (incomplete)** |
| **`failed_thrust`** | **+89,679.15** | +40,547.34 | +49,131.81 | +45,026.72 | +100,901.37 | +80,655 / +9,024 | 17 / 8 | **0 / 0** | +61,785.49 | **Genuine (incomplete)** |
| `failed_followthrough` | -32,524.57 | -33,083.57 | +559.00 | -38,975.51 | -32,684.20 | -16,115 / -16,410 | 0 / 0 | 0 / 0 | -47,086.23 | Reject (harmful) |
| `premium_refusal` | -12,274.64 | -12,274.64 | +0.00 | +0.00 | -11,213.89 | -16,011 / +3,737 | 0 / 1 | 0 / 0 | -12,274.64 | Reject (harmful) |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0 / +0 | 0 / 0 | 0 / 0 | +0.00 | Inert |
| `unconfirmed_recovery` | -54,637.92 | -35,110.70 | -19,527.22 | +3,128.90 | -21,172.49 | -96,772 / +42,134 | 31 / 38 | 1 / 0 | -89,705.89 | Reject (kills edge) |

`trend_conflict` (Doc 207/210 selected) and `failed_thrust` both pass the dual-half, runner-preservation (`0/0` `≥20%` lost), Direct-dominance (`89.1%` / `89.9%` Direct), and Stress-fill tests (no reliance on touch fills). **Crucially, however, neither rescues Later 22d:** `trend_conflict` still leaves Later 22d at **`-₹236,347.29`** and `failed_thrust` leaves it at **`-₹240,369.93`** (and Strict 31d negative at `-₹25,248.10`).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark comparison:** Over 45d, `conductor_sl` (`+₹4,242.63/day`) trails `conductor` (`+₹4,868.36/day`) by **`-₹625.73/day`** (`corr 0.344`), beats `futures_only` (`+₹3,091.18/day`, `corr 0.139`) by `+₹1,151.45/day` only on nominal (not strict/ex-best-2) replay, and beats `random_entry` (`-₹3,867.07/day`, `corr -0.165`) by `+₹8,109.70/day`.
- **Clone redundancy:** `74.2%` exact-entry `(day, int_sec, key)` Jaccard overlap (`317/319` vs `425`) with `conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, and `conductor_alt`, plus `74.0%` (`304/319` vs `396`) with `conductor_wp60`.
- **Overfitting risk (`HIGH`):** Filtering out `10:30–11:59` (`-₹91.7k`) or `14:00–14:59` (`-₹214.6k`), or cherry-picking `WARMING + DIRECTIONAL` regimes from `results_shadow_regimes.csv` or banning `PE`, would severely overfit hindsight 45d noise—especially given the catastrophic regime break after 20 Nov.

---

## 8. Ranked Concrete Improvement Proposals (If Tested on Parent `conductor_m` / `conductor_sl`)

1. **Apply `trend_conflict` + `failed_thrust` entry stack & run clean ablation with `sidelock=OFF` vs `episode-deduped sidelock`:**
   - *Mechanism:* Require `trend_conflict` + `failed_thrust` admission gates (which target the `30–119s` `-₹392k` immediate-reversal entries structurally, avoiding clock cutoffs), and deduplicate `_read_tape` C20 outcomes by source market episode (e.g., 1 vote per distinct time/strike episode rather than 1 per correlated C20 shadow book) vs removing `sidelock` entirely.
   - *Expected benefit:* `trend_conflict` (`+₹137.8k`) and `failed_thrust` (`+₹89.7k`) directly cut `COUNCIL SL` (`-₹851k`) entries; removing/deduping `sidelock` stops false lockouts on correlated single-episode dips.
   - *Runner & fee risk:* Isolated tests lost `0/0` `≥20%` runners, and Stress Δ exceeded Base Δ (`+₹160.5k` / `+₹100.9k`). Risk: stacking both filters together may reduce trade count below statistical power or over-filter shared trades (`Direct` overlap must be measured).
2. **Replace/re-calibrate `COUNCIL FWD_TRAIL` (`14.8%` W, `-₹257,122`) and bridge the `+5%` to `+18%` lock gap:**
   - *Mechanism:* Audit why `COUNCIL FWD_TRAIL` triggers at an `85.2%` loss rate (`-₹4,762/trade`) and introduce a structural trailing floor / partial step-up once MFE clears `+8–10%` (instead of waiting until `+18%` `LOCK` arming or relying on `BE_LOCK` that exits flat after `+10.4%` peak).
   - *Expected benefit:* Directly targets the `26` Dec trades that reached `≥+5%` (`7` `≥+10%`) before closing negative (`6` green-to-red Dec days).
   - *Runner & fee risk:* **HIGH runner-destruction risk** if trailing floor is placed inside normal option noise (`-5%` pullback before a `+40%` run like `12-28 25250CE`); must be tested strictly on `sweep/sweep` fills after whole-lot fees.
3. **Structural entry-velocity / microstructure veto against `<120s` immediate stopouts (`19%` W, `-₹392k`):**
   - *Mechanism:* Instead of a `14:00–14:59` clock cutoff, inspect why `30–119s` trades fail `81%` of the time (e.g., wide bid-ask spread / stale-quote spike / exhausted impulse entering against short-horizon spot/premium deceleration) and gate on objective spread/thrust exhaustion rather than time of day.
   - *Expected benefit:* Cuts `-₹35k` to `-₹59k` instant `COUNCIL SL` hits (`22750PE` 32s, `22650PE` 17s, `22700CE` 75s) and late-day negative-expectancy entries without overfitting IST hours.
   - *Runner & fee risk:* Moderate; top winners (`409s–900s`) take >6 minutes to develop, but tight short-window filters risk clipping fast momentum starts (`sweep/sweep` fills must confirm net gain).

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

- **Recommendation:** **`RETIRE_CANDIDATE`**. `conductor_sl` is an inferior, high-overlap (`74.2%` Jaccard) clone of `conductor_m` whose core `sidelock` rule adds complexity without edge (`-₹625.73/day` vs `conductor`, `-₹79,922.84` ex-best-2, `-₹272,522.18` in Later 23d, `-₹53,295.26` strict whole). Do not deploy or tune `conductor_sl` separately; apply `trend_conflict`/`failed_thrust` and exit repairs to the parent `conductor`/`conductor_m` lineage instead.
- **Pre-Registered OOS Acceptance Bar (strictly required before any reinstatement of `sidelock`):**
  - **Sample size:** Minimum **30 consecutive valid trading days** AND **≥120 closed trades** out-of-sample (zero overlap with Oct–Dec 2026 replay), evaluated under **strict whole-lot sizing** and **`sweep/sweep` (or stressed) fill basis** after all fees.
  - **Primary pass metrics (all must hold):**
    1. Net after-fee P&L **>`+₹2,500/day`** AND **beats `sidelock=OFF` (`conductor_m`) by `≥+₹1,000/day`** with daily win rate ≥48%.
    2. **Ex-best-2 net P&L > `₹0`** (no reliance on 1–2 outlier days).
    3. **Max drawdown ≤ `₹100,000`** (`≤1.0x` daily capital) and `≥20%` runner retention **`≥95%`** of unconstrained baseline.
  - **Hard Kill Criteria (immediate permanent retirement if any triggers):**
    - Cumulative OOS net P&L drops below **`-₹75,000`** at any point after ≥15 trading days; OR
    - `sidelock` underperforms `sidelock=OFF` (`conductor_m` on identical `trend_conflict`+`failed_thrust` entries) after 20 days; OR
    - Peak-to-loss reversals (`≥+5%` MFE closing negative) exceed **`20%`** of trades or `sweep/sweep`-only net P&L is negative over 30 days.
