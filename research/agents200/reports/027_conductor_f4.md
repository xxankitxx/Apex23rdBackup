<!-- Agent 027 | target=conductor_f4 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:26 IST -->

# Independent Audit — `conductor_f4` (`original_book`)

## 1. Executive Verdict & Key Metrics Table
**Verdict: `RETIRE_CANDIDATE` (Confidence: HIGH · Overfitting Risk: HIGH).**
`conductor_f4` adds no incremental edge over `conductor` (`-₹780.21/day` worse), fails on funded strict whole-lot fills (`-₹134,713.92` across 32d), depends entirely on two outlier days (`Ex-best-2 = -₹76,481.41`), loses money in its native `RANGE` regime (`-₹92,994.05`), and collapses out-of-sample after 20 Nov (`-₹342,352.38` over 23d). Its core 420 trades are already duplicated inside 425-trade sibling books (`47.8%` Jaccard), while the extra ~449 `R-030` filler trades double fee drag (`₹260,386.23`) and churn capital.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| Net After Fees ₹ | +183,966.77 | +526,319.15 | -342,352.38 | -106,354.51 | -134,713.92 |
| Gross ₹ | +444,353.00 | +673,543.00 | -229,190.00 | -98,803.25 | +39,065.00 |
| Fees ₹ | +260,386.23 | +147,223.85 | +113,162.38 | +7,551.26 | +173,778.92 |
| Avg / Med per Day ₹ | +4,088.15 / -3,657.65 | +23,923.60 / +10,719.71 | -14,884.89 / -20,299.20 | -26,588.63 / -24,450.72 | -4,209.81 / -12,907.08 |
| G / R / Idle | 21 / 23 / 1 | 14 / 8 / 0 | 7 / 15 / 1 | 1 / 3 / 0 | 11 / 20 / 1 |
| Ex-best-2 ₹ | -76,481.41 | +265,870.97 | -444,509.57 | -103,564.89 | -375,344.40 |
| Max DD ₹ | -397,444.73 | -47,914.72 | -397,444.73 | -123,864.09 | -371,450.58 |
| Closes (W/L/F, Loss%) | 874 (439/435/0, 49.8%) | 458 (251/207/0, 45.2%) | 416 (188/228/0, 54.8%) | 37 (14/23/0, 62.2%) | 630 (304/326/0, 51.7%) |
| ≥20% Runners | 30 | 16 | 14 | 2 | 21 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested
- **Cluster & Role**: `02_conductor_and_summit`, family `Range fade filler`, implemented via `SHADOW_FILLERS` / `shadow_members` in `apex/engine/conductor.py` (where shadow accounts apply registered/coded policy rules on top of pool entries/guards).
- **Exact Mechanic (Doc 209/choices)**: `R-030 can add n02_ctl_mr while range mode is on. Policy tag f4.`
- **Doc 192 §9 Baseline (30-sess sweep, 12 Nov–24 Dec)**: Lost `267 of 460`, losing days `18 of 27`, avg `-0.21`, ex-best2 `-0.57`, diagnosed as *"Too many trades: the filler makes 0.17 % before costs"* (`Retire: safe now`).
- **Unverified Candidate Hypothesis**: Exit a fade on confirmed acceptance outside the range using a fresh midpoint and deteriorating counter-leg bid (risk: temporary sweeps mimic real breaks; falsifier: reject if true-break damage saved < false-break profit abandoned).
- **Doc 207/210 Selected Rule**: `failed_thrust` — verdict: `failed later checks`.

---

## 3. 45-Day Replay Stability
1. **Regime Breakdown Between Halves**: Early 22d generated `+₹526,319.15` net (`+₹23,923.60/day`, `14G/8R`, `Max DD -₹47,914.72`), whereas Later 23d lost `-₹342,352.38` net (`-₹14,884.89/day`, `7G/15R/1I`, `Max DD -₹397,444.73`). Even gross P&L flipped by `-₹902,733.00` (`+₹673,543.00` → `-₹229,190.00`), accelerating in 21–24 Dec (`-₹106,354.51`, `62.2%` loss rate).
2. **Tail & Outlier Dependency**: Across 45d (excluding defective 19 Oct `+₹241,938.70`, 24 closes), median day is **`-₹3,657.65`** and red days outnumber green days (`23` vs `21`). Removing the top 2 days (`2026-11-17 +₹165,590.01`, etc.) flips 45d P&L from `+₹183,966.77` to **`-₹76,481.41`**. Max DD (`-₹397,444.73`) is **2.16×** cumulative 45d net profit and nearly **4×** the ₹1,00,000 daily reset capital.
3. **Whole-Lot Execution & Fee/Touch Drag**: On **Strict whole (32d)**, gross profit shrinks to `+₹39,065.00` across 630 trades (`₹62/trade`), which `+₹173,778.92` in fees turns into **`-₹134,713.92`** (`Ex-best-2 -₹375,344.40`). Across all 874 closes (`1` stale exit, `0` gap trades), fees eat **58.6%** of gross (`₹260,386.23 / ₹444,353.00`), and only **26.4%** (`231/874`) of trades are pure `sweep/sweep` fills (`sweep/touch`: 192, `touch/sweep`: 159, `touch/touch`: 292; `231/935` sweep/touch legs).

---

## 4. Trade-Level Forensics
- **Exit Reasons (765 tabulated of 874 closes)**:
  - **Loss Engines**: `COUNCIL SL` (`57t`, `0.0%` W, **`-₹1,040,039.75`**, avg **`-₹18,246.31`**), `STOP` (`173t`, `0.6%` W, **`-₹832,248.86`**), `COUNCIL FWD_TRAIL` (`82t`, `17.1%` W, **`-₹379,721.25`** — trail exits firing in negative territory), `HOLD-LIMIT` (`56t`, `35.7%` W, `-₹100,048.70`), `STOP (premium -10.0 %)` (`5t`, `0.0%` W, `-₹52,463.71`).
  - **Profit Engines**: `TARGET` (`217t`, `94.0%` W, `+₹924,096.57`), `COUNCIL TP` (`10t`, `100.0%` W, `+₹599,148.04`, avg `+₹59,914.80`), `COUNCIL TIME` (`12t`, `91.7%` W, `+₹318,478.26`), `COUNCIL STALL_LOCK` (`47t`, `100.0%` W, `+₹295,403.86`), `COUNCIL BE_LOCK` (`58t`, `98.3%` W, `+₹212,237.61`), `TIME (max hold 30 min)` (`23t`, `60.9%` W, `+₹33,239.68`), `COUNCIL STALL` (`25t`, `40.0%` W, `-₹13,992.15`).
- **Regimes**: `conductor_f4` **loses in its intended `RANGE` regime** (`183t`, `88/95`, `-₹92,994.05`, Ex-best `-₹125,715.18`, Strict `-₹42,815.17`) as well as `UNCERTAIN` (`135t`, `-₹116,623.79`) and `BREAKOUT` (`34t`, `-₹70,736.63`). `COMPRESSION` (`+₹77,635.42`) flips negative ex-best (`-₹67,281.93`) and on Strict (`-₹164,702.42`). Only `WARMING` (`49t`, `+₹199,842.71`, Ex-best `+₹84,685.81`, Strict `+₹55,231.97`) is robustly positive; `DIRECTIONAL` (`254t`, `+₹163,953.50`, Strict `+₹77,611.90`) is negative ex-best (`-₹17,769.55`).
- **CE vs PE & Monthly Drift**: At identical `50%` win rates, `CE` (`416t`) earns `+₹263,891.88` while `PE` (`458t`) loses **`-₹79,925.11`**. Monthly trajectory shows sharp structural decay: `2026-10` (`185t`, `54%` W, `+₹141,640.31`) → `2026-11` (`389t`, `53%` W, `+₹345,591.41`) → `2026-12` (`300t`, `45%` W, **`-₹303,264.95`**).
- **IST Time-of-Day & Hold Duration**: Gains cluster in `09:15-09:44` (`81t`, `57%` W, `+₹259,763.59`) and `12:00-13:59` (`307t`, `56%` W, `+₹504,915.44`), while `09:45-10:29` (`-₹117,590.19`), `10:30-11:59` (`-₹144,811.21`), and `14:00-14:59` (`131t`, `48%` W, **`-₹322,874.02`**) bleed heavily (`15:00+`: `8t`, `+₹4,563.16`). Hold duration exposes the structural flaw: **all buckets `<600s` (689 trades = 78.8%) lose `-₹676,446.32`** (`<30s`: `147t`, `-₹50,638.09`; `30-119s`: `265t`, **`-₹492,192.84`**; `120-599s`: `277t`, `-₹133,615.39`), while **`>=600s` (185 trades = 21.2%) earns `+₹860,413.09`** (`600-1799s`: `148t`, `58%` W, `+₹761,734.62`; `>=1800s`: `37t`, `65%` W, `+₹98,678.47`).
- **Top 5 Winners / Losers**: Winners: `2026-10-27 22700CE` (`686s`, `COUNCIL TP`, `+₹104,091.14`), `2026-11-17 25450PE` (`270s`, `COUNCIL TP`, `+₹82,162.68`), `2026-11-17 25400CE` (`900s`, `COUNCIL TIME`, `+₹78,807.13`), `2026-12-08 26150PE` (`626s`, `COUNCIL TP`, `+₹75,031.45`), `2026-10-26 22450CE` (`705s`, `COUNCIL FWD_TRAIL`, `+₹73,194.36`). Losers (all `COUNCIL SL`): `2026-11-17 25450CE` (`390s`, `-₹65,387.86`), `2026-10-27 22750PE` (`32s`, `-₹48,272.91`), `2026-12-01 25900PE` (`81s`, `-₹40,389.48`), `2026-11-09 24900CE` (`194s`, `-₹38,496.03`), `2026-10-27 22700CE` (`75s`, `-₹35,952.02`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy
Across `297` Dec paper trades (`19` active days), **`131` trades (44.1%) reached `peak_pts > 0` before closing negative** — including **`39` at `≥+5%`**, **`8` at `≥+10%`**, and **`3` at `≥+15%`**. Closed daily balance went positive then closed negative on **`7` of `19` Dec days** (e.g., `2026-12-23`: closed `-₹24,563.98` after a `+₹8,273.40` peak; `2026-12-24` surrendered `+₹29,737.73` down to `+₹12,058.77`; `2026-12-22` hit `-₹63,355.50` gross with `+₹0.00` peak).

The `2026-12-28` tape (`25` closes, `+₹27,123.02` close vs `+₹36,450.05` peak, `net_rs`) illustrates three recurring failure modes:
1. **Unprotected mid-single-digit MFE turning into `COUNCIL SL`**: `10:02:01 25250PE` hit `+6.00 pts (+5.9%)` MFE before reversing `-17.95 pts` into `COUNCIL SL` for `-₹22,062.04`; `09:21:00 25300PE` reached `+12.80 pts (+10.4%)` yet surrendered almost all gains to `COUNCIL BE_LOCK` (`+₹221.98`).
2. **Rapid re-entry whipsaws & takeovers**: `10:17:39 25400PE` stopped out in 34s (`-₹5,305.19`), immediately re-entered at `10:19:14` and lost `-₹3,949.52` via `TAKEOVER by spot_orb45`; `12:35:33 25400PE` peaked at `+3.4%` before `STOP` (`-₹8,645.75`).
3. **Fee-negative micro-scalps**: `12:13:53 25200CE` closed in 3s via `TARGET` (`125.75→125.70`) for **`-₹318.67`** net after fees.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 44d base `+₹168,942.97`)
| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | ExBest (All / Later) ₹ | Lost/Add ≥20% | Audit Verdict |
|---|---:|---:|---:|---:|---|---|---|
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 / +0.00 | 0/0 | Inert |
| `premium_refusal` | -18,829.68 | -13,655.19 | -5,174.49 | -8,019.17 | -41,386.31 / -5,174.49 | 0/0 | Reject (hurts all) |
| `failed_followthrough` | -89,351.51 | -97,362.04 | +8,010.53 | -64,485.47 | -111,314.29 / -8,248.23 | 1/0 | Reject (destroys runner & early) |
| `unconfirmed_recovery` | +150,325.19 | -26,249.38 | +176,574.57 | +226,038.63 | -9,543.12 / +16,706.26 | 2/0 | Reject (fails early, -ExBest all, +5 Red Δ, -2 runners) |
| `failed_thrust` | +70,382.12 | +46,308.87 | +24,073.25 | +66,279.84 | +39,942.27 / -4,863.66 | 0/0 | Failed later checks (`Direct` +₹2.9k, `ExBest` -₹4.9k in later) |
| `trend_conflict` | +135,010.63 | +73,092.23 | +61,918.40 | +88,554.53 | +110,883.45 / +43,419.76 | 1/0 | Best filter, yet later still `-₹295,457.78` & strict `-₹61,183.19` |

**Key takeaway**: **Zero** isolated entry rules rescue `conductor_f4`. Even `trend_conflict` (which outperforms `failed_thrust` with positive `Direct ₹` in both halves: `+₹63.1k` early, `+₹67.4k` later) leaves Later 22d at **`-₹295,457.78`** and Strict 31d at **`-₹61,183.19`**, while sacrificing 1 runner (`1/0`) and 81 winners. Meanwhile, `failed_thrust` derived 87.9% of its later gain from `CashPath` (`+₹21,148.45` vs `Direct +₹2,924.80`) and failed `ExBest` in later (`-₹4,863.66`).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk
- **Benchmarks (45d avg/day)**: `conductor_f4` (`+₹4,088.15` account after fees) **lags `conductor` (`+₹4,868.36`) by `-₹780.21/day`**. It beats `futures_only` (`+₹3,091.18`, delta `+₹996.97`) and `random_entry` (`-₹3,867.07`, delta `+₹7,955.22`) only on the non-strict 45d replay; on **Strict whole 32d (`-₹4,209.81/day`)**, `conductor_f4` performs *worse* than `random_entry`.
- **Correlation & Clone Overlap**: Daily Pearson correlation is `0.356` vs `conductor`, `0.102` vs `futures_only`, `-0.173` vs `random_entry`. Exact-entry `(day, int_sec, key)` Jaccard overlap is **`47.8%` (`420/874` vs `425`)** against five siblings (`conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, `conductor_alt`) and **`46.7%` (`418/874` vs `439`)** against `conductor_f8`. Thus `98.8%` of those 425-trade books are already inside `conductor_f4`; `R-030` simply bolts on ~449 net-destructive filler trades.
- **Overfitting Risk: HIGH**. Fitting arbitrary IST clock bans (`09:45-11:59`, `14:00-14:59`) or cherry-picking `WARMING` (`49t`) on a post-collapse book already contradicted by 23d OOS and 32d whole-lot results would be pure hindsight curve-fitting.

---

## 8. Ranked Concrete Improvement Proposals (If Retained for Shadow R&D Only)
1. **Rank 1 — Implement Structural Range-Acceptance Break Exit on `R-030` Fades (Directly tests the unverified hypothesis)**:
   - *Mechanism*: Exit `n02_ctl_mr` fade positions immediately when spot/futures achieves confirmed multi-bar acceptance outside the active range boundary (re-anchored to a fresh range midpoint) *and* the counter-leg bid deteriorates, rather than holding until `COUNCIL SL`.
   - *Expected Benefit*: Attacks the `57` `COUNCIL SL` blowups (`-₹1,040,039.75`) and `RANGE`/`BREAKOUT` fade losses (`-₹163,730.63`), directly addressing the Dec breakdown (`-₹303,264.95`).
   - *Runner-Destruction Risk*: **High** if acceptance confirmation is too brief — false-break sweeps often reverse into the `>=600s` (`+₹860.4k`) and `>=20%` (`30` trades) winners.
   - *Execution/Fee Realism*: Must be evaluated on `sweep/sweep` fills and strict 32d; extra sweep exits increase friction and only help if `COUNCIL SL` savings exceed premature exit slippage + lost mean-reversion profit.
2. **Rank 2 — Gate `R-030` with `trend_conflict` + Post-Stop Structural Cooldown (vs Disabling `R-030`)**:
   - *Mechanism*: Require `trend_conflict` clearance before `R-030` can add `n02_ctl_mr` in range mode, plus a structural cooldown (requiring a fresh range swing/midpoint reset after `STOP`/`COUNCIL SL` before re-fading the same side). Benchmark against disabling `R-030` altogether.
   - *Expected Benefit*: Cuts the `30-119s` churn (`265t`, `-₹492,192.84`), halves fee bleed (`₹260.4k`), and builds on `trend_conflict`'s consistent `ExBest` gains (`+₹48,965` early, `+₹43,420` later, `+₹66,698` strict).
   - *Runner-Destruction Risk*: **Low-to-Moderate** (`trend_conflict` lost `1/30` `>=20%` runners; cooldown could miss an immediate second-leg reversal).
   - *Execution/Fee Realism*: Robust to slippage (`Stress Δ +₹214,819.02`) because it subtracts low-expectancy trades rather than relying on faster exits.
3. **Rank 3 — Fix `COUNCIL FWD_TRAIL` Negative-Territory Exits & Gate MFE Retreats Above Fee Break-Even**:
   - *Mechanism*: Prevent `COUNCIL FWD_TRAIL` (`82t`, `17.1%` W, `-₹379,721.25`) from triggering below entry + spread/fee break-even, and test a structural profit-protection ratchet only once MFE clears `≥+6%` with stalling counter-leg confirmation (preventing `+5.9% → -₹22k` reversals like Dec 28 `25250PE`).
   - *Expected Benefit*: Recovers part of the `39` `≥+5%` Dec peak-to-loss reversals and closes the `-₹379.7k` `FWD_TRAIL` leak.
   - *Runner-Destruction Risk*: **Moderate-to-High** — tightening locks near `+5%`–`+6%` risks choking `>=20%` runners during normal option pullbacks (`-6.6 pts` MAE before `+40.5%` on Dec 28 `25250CE`).
   - *Execution/Fee Realism*: Any lock floor below `+2.5%` gross fails after round-trip fees (`~₹298/trade`) and `sweep/sweep` slippage (as seen in Dec 28's `-₹318.67` net `TARGET`).

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar
**Final Recommendation: `RETIRE_CANDIDATE`.**
`conductor_f4` should be retired from capital consideration immediately: it underperforms parent `conductor` (`-₹780.21/day`), duplicates 98.8% of 425-trade sibling entries while adding negative-EV `R-030` noise, loses `-₹134,713.92` on strict whole-lot days, and has zero isolated entry rules capable of making the post-20 Nov period profitable.

**Pre-Registered OOS Acceptance Bar (only if shadow-testing Proposals 1+2 before permanent deletion)**:
- **Sample Size**: Minimum **30 consecutive live/shadow trading days** and **≥200 closed trades** under **strict whole-lot, `sweep/sweep` (or actual paper fill) accounting**, with **0** changes to time-of-day walls or regime whitelists.
- **Pass Bar**:
  1. Net after-fee expectancy **> +₹3,000/day** *and* **outperforms `conductor` by ≥ +₹1,000/day** on the same 30d window.
  2. **Ex-best-2 net > ₹0** (no outlier-day dependency) and **Max DD ≤ ₹100,000** (1× daily capital).
  3. **`RANGE` regime net > ₹0** and `>=20%` runner capture rate preserved at **≥ 3.0%** of trades.
- **Kill Criteria**: Auto-retire permanently if at any point after 15 OOS days cumulative strict net is **< -₹50,000**, `RANGE` net is **< -₹25,000**, or incremental avg/day vs `conductor` is **< +₹0**.
