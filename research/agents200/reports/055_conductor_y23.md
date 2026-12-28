<!-- Agent 055 | target=conductor_y23 | kind=original_book | cluster=02_conductor_and_summit | verdict=IMPROVE_TEST | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:34:06 IST -->

# Independent Forensic Audit — `conductor_y23` (Agent #055)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `IMPROVE_TEST`** (Confidence: **HIGH** | Overfitting Risk: **HIGH**).  
`conductor_y23` beats all reference benchmarks across 45 non-defect days (`+1,071,207.20` after fees; `+23,804.60`/day) and maintains positive ex-best-2 net in both halves, so immediate retirement is unwarranted. However, it should **not** receive live capital untouched: median daily P&L collapsed `97.8%` from early to later halves (`+12,684.80` → `+280.65`), `21–24 Dec` went `0/4` green (`-64,986.30`), `61.7%` of trades depend on `touch` fills, and its entry stream is `94.8%–100.0%` identical to `trial_entry`, `trial_summit`, `trial_plan_pressure`, and `conductor_s17`. Because all 6 Doc 207/209 **entry** filters failed (`NONE` qualified), improvement work must target **post-entry invalidation and profit protection** under strict whole-lot and `sweep`-only execution.

| Metric (45d Non-Defect, `account_after_fees`) | Value |
|---|---:|
| Net / Gross / Fees | `+1,071,207.20` / `+1,153,434.75` / `+82,227.55` (`7.13%` of gross) |
| Avg / Median Day | `+23,804.60` / `+5,979.45` (`28G / 16R / 1I`) |
| Ex-Best-2 Days / Max DD | `+591,319.83` (`44.8%` from top 2 days) / `-102,844.95` |
| Closes (`W/L/F`, Loss%) / `≥20%` Runners | `240` (`145/95/0`, `39.6%` loss) / `24` (`10.0%`) |
| Fill Basis (`sweep/sweep` vs touch-involved) | `92` (`38.3%`) vs `148` (`52` t/s, `45` s/t, `51` t/t); Header `92/199` |
| Doc 192 §9 Baseline (30-sess, 12 Nov–24 Dec) | Lost `2 of 4`, `0 of 1` losing days, avg `+5.10`, ex-best2 `-6.07` |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Cluster & Pointer**: `02_conductor_and_summit`, Entry plus managed exits, implemented in `apex/engine/summit_policy.py` (`ManagedSummit._check` and `_own_exit`, policy tag `summit`).
- **Exact Mechanic (Doc 209)**: The Y23 factory enables **entry, plan, and pressure together** under the `summit` policy label.
- **Unverified Candidate Hypothesis**: Carry each admitted entry's measured break-even move into its pressure evaluation, requiring the opposing turn to invalidate that measured move before firing an extra discretionary exit.
- **Structural Risk**: As flagged in the dossier, *"a deteriorating position can remain open longer"*—and the empirical forensics confirm this exact failure mode in rapid `<120s` collapses and December `+5%` peak-to-SL reversals. The prior check requiring Y23 to beat both entry-only (`trial_entry`) and plan-and-pressure (`trial_plan_pressure`) on common triggers after slot effects remains unverified in this dossier.

---

## 3. 45-Day Replay Stability

| Window | Days | Net ₹ | Avg/Day ₹ | Med/Day ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Closes (Loss%) | ≥20% |
|---|---:|---:|---:|---:|---|---:|---:|---|---:|
| All 45d | 45 | +1,071,207.20 | +23,804.60 | +5,979.45 | 28/16/1 | +591,319.83 | -102,844.95 | 240 (39.6%) | 24 |
| Early 22d (≤20 Nov) | 22 | +788,826.54 | +35,855.75 | +12,684.80 | 16/6/0 | +308,939.17 | -49,143.17 | 127 (33.9%) | 13 |
| Later 23d (≥23 Nov) | 23 | +282,380.66 | +12,277.42 | +280.65 | 12/10/1 | +97,069.90 | -102,844.95 | 113 (46.0%) | 11 |
| 21–24 Dec | 4 | -64,986.30 | -16,246.58 | -11,642.26 | 0/4/0 | -54,908.18 | -64,986.30 | 14 (64.3%) | 0 |
| Strict whole | 32 | +670,756.89 | +20,961.15 | +1,191.07 | 18/13/1 | +257,103.91 | -73,662.67 | 155 (43.2%) | 18 |

- **Excluded Defect**: `19 Oct` (`+74,203.24`, `11` closes). Stale exits: `0`; gap trades: `9`.
- **Half-to-Half Decay**: Later 23d avg/day fell `65.8%`, median/day collapsed `97.8%` to `+280.65`, loss rate jumped `+12.1 pp` (`33.9%` → `46.0%`), and Max DD more than doubled (`-49,143.17` → `-102,844.95`). Excluding the best 2 days (`+185,310.76`), the remaining 21 later days averaged just `+4,622.38`/day.
- **Whole-Lot & Cost Sensitivity**: `Strict whole` (32d) retains `+670,756.89`, but median/day drops `80.1%` vs All 45d (`+1,191.07` vs `+5,979.45`), exposing reliance on fractional sizing in low-edge days. Total fees (`+82,227.55`) consume `7.13%` of 45d gross (`+1,153,434.75`), rising to `30.1%` of gross in December (`+28,183.02` fees on `+65,355.23` net). (Note: `results_shadow_comparison.csv` baseline reports `+1,071,194.23`, a ₹12.97 harness delta.)

---

## 4. Trade-Level Forensics

### Exit Reasons (Top 12 Buckets = 182/240 Trades, Net `+425,038.35`; Remaining 58 Trades = `+646,168.85`)
- **Primary Profit Drivers**: `COUNCIL TP` (`6t`, `100%W`, `+418,262.28`, `+69,710.38`/t) and `COUNCIL TIME` (`8t`, `100%W`, `+304,068.29`, `+38,008.54`/t) yield `+722,330.57` from just 14 trades. Supporting locks (`COUNCIL STALL_LOCK` `27t`, `+171,456.15`; `COUNCIL BE_LOCK` `24t`, `+108,910.24`; `SUMMIT take: +3 % from minute 5 from 14:00` `9t`, `+65,240.35`; `TARGET +20.1%` `4t`, `+70,964.23`) add `+416,570.97` at `100%` win rate.
- **Primary Bleed**: `COUNCIL SL` (`25t`, `0%W`, **`-556,671.35`**, `-22,266.85`/t) plus hard `STOP -10.1%/-10.3%` (`7t`, `0%W`, `-73,181.36`) total `-629,852.71`. `COUNCIL FWD_TRAIL` (`37t`, `24.3%W`, `-1,888.23`, fees `+11,114.98`) and `COUNCIL STALL` (`20t`, `40.0%W`, `-19,161.02`, fees `+5,855.52`) burn `₹16,970.50` in fees for negative net P&L.

### Regimes, Side, Monthly Drift, IST Window & Hold Duration
- **Regimes**: Edge concentrates in `DIRECTIONAL` (`+468,374.13`, Strict `+370,654.02`, `10` runners), `WARMING` (`+335,758.20`, Strict `+188,286.38`), and `RANGE` (`+291,351.34`, Strict `+244,889.37`). Conversely, `COMPRESSION` (`40t`, `+57,950.01`) turns **deeply negative** ex-best (`-38,634.26`) and under Strict whole lots (`-95,400.10`), while `BREAKOUT` (`7t`, `-72,697.34`, `0` runners) and `UNCERTAIN` (`33t`, `-11,153.01`, ex-best `-47,468.90`) destroy capital.
- **CE vs PE**: Balanced (`CE`: `118t`, `62%W`, `+541,805.00`; `PE`: `122t`, `59%W`, `+529,402.20`).
- **Monthly Drift**: `2026-10` `57t`, `70%W`, `+411,963.09` (`+7,227.42`/t) → `2026-11` `97t`, `67%W`, `+593,888.88` (`+6,122.57`/t) → `2026-12` `86t`, **`47%W`**, **`+65,355.23`** (`+759.94`/t).
- **IST Time-of-Day**: Bimodal performance—strong at open `09:15–09:44` (`49t`, `71%W`, `+377,689.87`) and afternoon `12:00–13:59` (`74t`, `68%W`, `+564,200.68`) / `14:00–14:59` (`16t`, `75%W`, `+43,505.05`), but flat churn mid-morning (`09:45–10:29`: `52t`, `48%W`, `+79,747.53`; `10:30–11:59`: `49t`, `47%W`, `+6,064.07`). (Note: mid-morning weakness reflects chop/failed follow-through, not a justification for arbitrary clock cutoffs.)
- **Hold Duration**: `<30s` (`4t`, `75%W`, `-1,835.36`) and `30–119s` (`27t`, **`19%W`**, **`-315,192.90`**) are catastrophic; `120–599s` (`97t`, `60%W`, `+259,544.95`), `600–1799s` (`86t`, `70%W`, `+980,968.84`), and `≥1800s` (`26t`, `73%W`, `+147,721.67`) generate the entire edge.
- **Top 5 Winners**: `2026-10-27 22700CE` (`686s`, `COUNCIL TP`, `+92,933.46`); `2026-11-17 25400CE` (`900s`, `COUNCIL TIME`, `+86,551.76`); `2026-11-17 25450PE` (`270s`, `COUNCIL TP`, `+85,981.51`); `2026-10-26 22450CE` (`705s`, `COUNCIL FWD_TRAIL`, `+82,349.56`); `2026-11-17 25350CE` (`900s`, `COUNCIL TIME`, `+79,298.35`).
- **Top 5 Losers**: `2026-10-27 22700CE` (`75s`, `COUNCIL SL`, `-44,707.90`); `2026-10-27 22750PE` (`32s`, `COUNCIL SL`, `-44,414.85`); `2026-12-08 26000CE` (`34s`, `COUNCIL SL`, `-40,305.56`); `2026-12-01 25950PE` (`174s`, `COUNCIL SL`, `-31,896.60`); `2026-12-08 26050PE` (`17.8s`, `STOP -10.4%`, `-31,728.61`). Notice 4 of 5 top losers died in `17.8s–75.0s`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

While the 45d replay reported `surrenderedFromPositivePeak = +0.00` (0 days closed negative after a positive closed day balance), live December paper (`data/paper/2026-12-*.json`, `6` trades across `2` active days) exposes severe **open-trade MFE-to-loss reversals**:
- **`3` of `6` trades** had `peak_pts > 0` and ended negative (`2` reached `≥+5%` peak; `0` reached `≥+10%` before closing negative).
- **`1` of `2` Dec days** flipped from a positive closed day balance (`+221.98`) to end negative (`-19,246.26`).
- **2026-12-24**: `4` trades, closed peak `+34,148.74` → close `+18,631.08` (₹15,517.66 giveback, still green).
- **2026-12-28**: `2` trades, close `-19,246.26`:
  1. `09:21:00→09:31:36` `25300PE` (`122.81→123.45`): peaked at `+12.80 pts (+10.4%)`, dipped to `-12.75`, salvaged `+221.98` via `COUNCIL BE_LOCK`.
  2. `10:02:01→10:14:55` `25250PE` (`101.32→81.60`): peaked at `+6.00 pts (+5.9%)`, then collapsed `-17.95 pts` below entry to `COUNCIL SL` for **`-19,468.24`**.  
  **Autopsy**: Because Y23 suppresses discretionary pressure exits until an opposing turn invalidates the entry's measured break-even move, a trade peaking at `+5.9%` (`+6.00 pts`) receives no intermediate stop ratchet and rides full adverse drift down to `-19.5%` (`COUNCIL SL`).

---

## 6. Audit of Isolated Rule Tests (Doc 207/209)

Doc 207/210 selected **`NONE`** (`no candidate qualified`). Every tested entry rule failed to improve both halves or preserve runners:

| Rule | All 45d Δ ₹ | Early 22d Δ ₹ | Later 23d Δ ₹ | Strict 32d Δ ₹ | Lost/Add ≥20% | AvoidedL / RefusedW | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| `failed_followthrough` | -165,282.70 | -147,123.07 | -18,159.63 | -125,549.88 | 0/0 | 0/0 | Reject (hurts both halves via cash/exit path) |
| `failed_thrust` | -82,344.23 | -8,439.58 | -73,904.65 | -103,469.95 | 1/0 | 8/10 | Reject (hurts both halves, kills 1 runner) |
| `premium_refusal` | -37,038.72 | -37,038.72 | +0.00 | +0.00 | 0/0 | 0/2 | Reject (refused 2 early winners, 0 effect later) |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0/0 | Inert |
| `trend_conflict` | -46,988.51 | +24,502.11 | -71,490.62 | -72,619.98 | 1/0 | 17/23 | Reject (early overfit; fails later/strict) |
| `unconfirmed_recovery` | -253,927.10 | -80,093.16 | -173,833.94 | -185,083.97 | 3/0 | 16/37 | Reject (kills 3 runners, +8 red days) |

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Spread (45d avg/day)**: `conductor_y23` `+23,804.60` vs `conductor` `+4,868.36` (`+18,936.25`), `futures_only` `+3,091.18` (`+20,713.43`), and `random_entry` `-3,867.07` (`+27,671.67`). Daily Pearson correlations are low (`0.214` vs `conductor`, `0.249` vs `futures_only`, `-0.134` vs `random_entry`).
- **Clone Overlap**: Exact `(day, int_sec, key)` Jaccard overlap is **`100.0%`** with `trial_entry` (`240/240`), **`96.0%`** with `trial_summit` and `trial_plan_pressure` (`237/240` vs `244`), **`94.8%`** with `conductor_s17` (`237/240` vs `247`), and **`57.8%`** with `conductor_rg` and `conductor_four` (`214/240` vs `344`). `conductor_y23` is strictly an **exit/policy variant on top of the `trial_entry` signal**, not an independent alpha source.
- **Overfitting Risk: `HIGH`**. Evidence: (1) `44.8%` of 45d profit and `65.6%` of later-23d profit sit in the top 2 days; (2) median day fell `97.8%` in the later half (`+280.65`) and `21–24 Dec` lost `-64,986.30`; (3) strict whole-lot sizing cuts net by `37.4%` (`₹670,756.89`) and flips `COMPRESSION` to `-95,400.10`; (4) `61.7%` of round-trips rely on `touch` pricing (`148/240` vs `92/240` `sweep/sweep`); (5) Doc 192 §9 already flagged `-6.07` ex-best-2 on the 30-session sweep.

---

## 8. Ranked Concrete Improvement Proposals

1. **Early-Failure Velocity Invalidation Guard (`20–120s` Window)**: Override Y23's break-even invalidation hold-off during `t ∈ [20s, 120s]` when MFE `< +3%` and opposing pressure aligns with a `-6%` option drawdown (exiting before full `-10%` `STOP`/`COUNCIL SL`).
   - *Mechanism of Benefit*: Directly attacks the `30–119s` collapse bucket (`27t`, `19%W`, `-315,192.90`) and `COUNCIL SL` (`-556,671.35`).
   - *Runner Risk*: Low if gated strictly by `MFE < +3%` and `t ≤ 120s` (top winners held `270s–900s`).
   - *Execution/Fee Realism*: Reduces adverse slippage vs late SL exits; validate exclusively on `sweep/sweep` and `strict` whole-lot fills.
2. **MFE-Triggered Intermediate Stop Ratchet (`+5.5%` / `+8.5%`)**: Once a trade reaches MFE `≥ +5.5%`, ratchet hard stop from `-10%` to `-2.5%` (and to `0% + fees` at `≥ +8.5%`), independent of Y23's opposing-turn check.
   - *Mechanism of Benefit*: Prevents Dec 28 `25250PE`-style reversals (`+5.9%` peak → `-19,468.24` SL) and addresses the `3/6` Dec positive-peak reversals without clock cutoffs.
   - *Runner Risk*: Moderate—setting the first step at `-2.5%` (not `0%`) preserves pullback room for `≥20%` runners (note Dec 28 `25300PE` peaked `+10.4%` after dipping `-12.75 pts`).
   - *Execution/Fee Realism*: Requires realistic `sweep` market exits; must net out any extra stopped-out trades after `~₹340`/trade fees.
3. **Structural `COMPRESSION` / `BREAKOUT` Regime Gate & `COUNCIL FWD_TRAIL` / `STALL` Reform**: (a) Gate or half-size entries during causal `COMPRESSION` and `BREAKOUT` regime states (`-95,400.10` strict and `-72,697.34` respectively); (b) audit replacing `COUNCIL STALL` (`20t`, `40%W`, `-19,161.02`) and tuning `COUNCIL FWD_TRAIL` (`37t`, `24.3%W`, `-1,888.23`, `₹11,114.98` fees) while preserving `FWD_TRAIL`'s tail winners (`2026-10-26 +82,349.56`).
   - *Runner Risk*: Low for `BREAKOUT` (`0` runners) and `COMPRESSION` (`2` runners, negative strict net); moderate for `FWD_TRAIL` (must not kill trend trails).
   - *Execution/Fee Realism*: Cuts `~₹17k` in dead-weight fees and removes fractional-sizing artifacts in `COMPRESSION`.
4. **Head-to-Head `sweep`-Only Ablation vs `trial_entry`, `trial_plan_pressure`, and `trial_summit`**: Execute the unverified Y23 hypothesis check across identical triggers to select a single non-redundant winner.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`IMPROVE_TEST`** — keep `conductor_y23` gated in shadow/paper while testing Proposals 1–3; do **not** allocate live capital alongside `trial_entry`/`trial_summit`/`trial_plan_pressure`/`conductor_s17`.
- **Pre-Registered OOS Acceptance Bar**:
  - **Sample Size**: Minimum **30 new OOS trading sessions** and **≥120 closed trades** under **strict whole-lot sizing** and **`sweep/sweep` exit pricing** (no `touch` rescue).
  - **Pass Metrics**: (1) Positive OOS net **and** positive ex-best-2 net (`> ₹0`); (2) Median daily P&L `≥ +₹3,000/day` (reversing the `₹280.65` collapse); (3) `≥20%` runner capture rate `≥ 8.5%` of trades; (4) `≥+5%` MFE-to-negative-close reversal rate `< 15%`; (5) Must outperform `trial_entry` and `trial_plan_pressure` on common-trigger after-fee Sharpe.
  - **Kill Criteria**: Immediately **`RETIRE_CANDIDATE`** in favor of its highest-performing `trial_*` sibling if OOS 30-session ex-best-2 net `< ₹0`, strict max DD exceeds `-₹80,000`, `30–119s` win rate remains `< 30%`, or `sweep`-adjusted net fails to beat `trial_plan_pressure`.
