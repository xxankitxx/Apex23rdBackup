<!-- Agent 025 | target=conductor_f2 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:28:15 IST -->

# Independent Research Audit: `conductor_f2` (Agent #025 / 200)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE`** (Confidence: **HIGH** | Overfitting Risk: **HIGH**)

`conductor_f2` fails on two independent grounds: **(1) Mechanical redundancy**—its defining `orbfade` filler behind `R-029` never fired, leaving a **100.0% exact-entry clone (425/425)** of `conductor_ts`, `conductor_rt`, `conductor_m`, and `conductor_alt` (Doc 192 §9: *"Exact copy: the filler never traded"*); and **(2) Severe out-of-sample decay**—every rupee of 45-day net profit (`+₹223,364.20`) was front-loaded into the Early 22d window (`+₹526,658.92`), followed by a **`-₹303,294.72` collapse** in Later 23d (`-₹350,476.69` max drawdown on a `₹1,00,000` daily reset). Over 45d, median day is **`-₹5,458.35`**, ex-best-2 is **`-₹97,175.41`**, strict whole-day net is **`-₹56,115.57`**, and **59.1%** of trades depend on optimistic `touch` fills.

| Window | Days | Gross ₹ | Fees ₹ | Net ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|
| **All 45d** | 45 | +348,253.75 | +124,889.55 | +223,364.20 | +4,963.65 | -5,458.35 | 19/25/1 | -97,175.41 | -350,476.69 | 425 (218/207/0, 48.7%) | 30 | 174/329 |
| **Early 22d (≤20 Nov)** | 22 | +593,560.50 | +66,901.58 | +526,658.92 | +23,939.04 | +9,035.67 | 13/9/0 | +206,119.31 | -45,923.04 | 208 (123/85/0, 40.9%) | 16 | 73/175 |
| **Later 23d (≥23 Nov)** | 23 | -245,306.75 | +57,987.97 | -303,294.72 | -13,186.73 | -13,712.51 | 6/16/1 | -382,720.60 | -350,476.69 | 217 (95/122/0, 56.2%) | 14 | 101/154 |
| **21–24 Dec** | 4 | -98,803.25 | +7,551.26 | -106,354.51 | -26,588.63 | -24,450.72 | 1/3/0 | -103,564.89 | -123,864.09 | 37 (14/23/0, 62.2%) | 2 | 24/14 |
| **Strict whole** | 32 | +25,268.75 | +81,384.32 | -56,115.57 | -1,753.61 | -10,093.43 | 9/22/1 | -315,966.64 | -329,736.49 | 293 (140/153/0, 52.2%) | 21 | 133/213 |

*Excluded defective 19 Oct: `+₹195,042.50` across `15` closes. Best/Worst days: `2026-11-17` (`+₹212,308.72`) / `2026-12-22` (`-₹74,962.64`).*

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Code verification in `apex/engine/conductor.py` confirms the exact construction:
- **`SHADOW_FILLERS["f2"]`** (line 1423): `(("orbfade",), "R-029")` — `# opening-range fade, account idle 30 minutes`.
- **`shadow_members`** (lines 1733–1736): When `policy in SHADOW_FILLERS`, it retains the full live pool `ms` and appends `orbfade` as a `tier=2`, `standing="low"`, `bench=True` filler behind `rule="R-029"` (`if b in order and all(m.get("book") != b for m in ms)`), sorted as `[tier 1] + [tier 2]`.
- **Doc 209 & Prior Hypothesis**: `R-029` adds `orbfade` under the 30-minute idle requirement. An unverified prior hypothesis proposed replacing elapsed idleness with a failed first-range excursion and opposite premium reclaim (checking whether added fades lose more from tier-1 signal displacement than they earn).
- **Factual Execution Reality**: In Doc 192 §9 (30-session sweep, 12 Nov–24 Dec: lost `147 of 247`, losing days `17 of 27`, avg `-0.05`, ex-best2 `-0.73`), the root cause was **`Exact copy: the filler never traded`** (`Retire: safe now`). Because `orbfade` under `R-029` contributed zero incremental fills in the 45-day replay as well, `conductor_f2` never tested the opening-fade hypothesis; all 425 trades reflect the base shadow pool alone.

---

## 3. 45-Day Replay Stability

The book exhibits a textbook in-sample vs. out-of-sample regime break around 20 Nov:
- **Early 22d vs. Later 23d**: Net swung by **`-₹829,953.64`** (`+₹23,939.04/day` → `-₹13,186.73/day`), green/red days inverted from `13/9` to `6/16` (1 idle), loss rate rose from `40.9%` to `56.2%`, and max drawdown expanded 7.6× from `-₹45,923.04` to `-₹350,476.69`.
- **21–24 Dec**: Accelerated breakdown at **`-₹26,588.63/day`** (`62.2%` loss rate, `1G/3R`, max DD `-₹123,864.09`).
- **Tail Concentration (`Ex-best-2`)**: Removing the top 2 days (`+₹320,539.61`, dominated by `2026-11-17` at `+₹212,308.72`) turns 45d net from `+₹223,364.20` to **`-₹97,175.41`**. In Later 23d, ex-best-2 drops to **`-₹382,720.60`**.
- **Strict Whole-Day Basis (32d)**: Gross edge shrinks to `+₹25,268.75`, which `+₹81,384.32` in fees converts to **`-₹56,115.57`** net (`9G/22R/1I`, median `-₹10,093.43`, ex-best-2 `-₹315,966.64`).
- **Fees & Fill Realism**: Total 45d fees of `+₹124,889.55` consume **`35.9%` of gross profit** (`₹293.86/trade`). Only **174 of 425 closes (`40.9%`)** are true depth-backed `sweep/sweep` fills; **251 (`59.1%`)** rely on optimistic `touch` fills (`93 sweep/touch`, `80 touch/sweep`, `78 touch/touch`), with `1` stale exit and `0` gap trades.

---

## 4. Trade-Level Forensics

### Exit Reasons (Top Buckets)
| Exit Reason | N | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL SL` | 57 | 0.0% | -1,044,622.09 | -18,326.70 | +17,020.84 |
| `COUNCIL FWD_TRAIL` | 83 | 16.9% | -385,918.61 | -4,649.62 | +21,538.36 |
| `STOP (premium -10.0/-10.1/-10.2%)` | 15 | 0.0% | -151,945.42 | -10,129.69 | +3,803.92 |
| `COUNCIL STALL` | 27 | 44.4% | -11,441.27 | -423.75 | +7,034.27 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +33,215.58 | +1,444.16 | +6,258.92 |
| `TARGET (premium +20.1%)` | 5 | 100.0% | +84,816.90 | +16,963.38 | +1,496.60 |
| `COUNCIL BE_LOCK` | 58 | 98.3% | +207,708.54 | +3,581.18 | +20,090.46 |
| `COUNCIL STALL_LOCK` | 49 | 100.0% | +300,842.03 | +6,139.63 | +14,069.97 |
| `COUNCIL TIME` | 12 | 100.0% | +337,198.92 | +28,099.91 | +4,961.08 |
| `COUNCIL TP` | 10 | 100.0% | +596,378.05 | +59,637.80 | +3,987.95 |

Two exit mechanisms—`COUNCIL SL` (`-₹1.045M`) and `COUNCIL FWD_TRAIL` (`-₹385.9k`, `16.9%` win rate)—destroy **`-₹1,430,540.70`** across 140 trades, nearly wiping out the `+₹1.53M` generated by `TP`, `TIME`, `STALL_LOCK`, and `BE_LOCK`.

### Regimes, Side, Monthly Drift, IST Window & Hold Duration
- **Regimes**: Gains come almost exclusively from `DIRECTIONAL` (`137t`, `+₹218,621.94`, strict `+₹132,337.72`) and `WARMING` (`49t`, `+₹200,888.06`, strict `+₹59,361.64`). `COMPRESSION` looks flat (`+₹28,865.20`) only on non-strict fills—its Strict Net is **`-₹153,281.97`** (ex-best `-₹67,719.07`). `UNCERTAIN` (`-₹107,036.16`), `BREAKOUT` (`-₹104,888.91`), `EXHAUSTION` (`-₹21,993.63`), and `RANGE` (`-₹6,116.10`, ex-best `-₹66,254.01`) are all net losers.
- **CE vs. PE**: Severe directional skew—`CE` earned **`+₹328,122.75`** (`205t`, `56%W`), while `PE` lost **`-₹104,758.55`** (`220t`, `47%W`).
- **Monthly Drift**: `2026-10`: `+₹155,563.77` (`85t`, `55%W`, fees `+₹29,276.73`) → `2026-11`: `+₹355,268.82` (`173t`, `57%W`, fees `+₹50,490.43`) → `2026-12`: **`-₹287,468.39`** (`167t`, `44%W`, fees `+₹45,122.39`).
- **IST Entry Windows** *(descriptive only—arbitrary clock walls carry high overfit risk)*: `09:15-09:44` (`+₹249,515.00`, `64t`, `58%W`) and `12:00-13:59` (`+₹409,261.80`, `131t`, `58%W`) generated all profits, whereas `09:45-10:29` (`-₹76,989.87`, `91t`, `42%W`), `10:30-11:59` (`-₹121,898.10`, `89t`, `48%W`), and `14:00-14:59` (`-₹236,524.63`, `50t`, `48%W`) bled heavily.
- **Hold Duration (Core Structural Diagnostic)**: Short-duration adverse selection is fatal. Trades lasting `30-119s` (`51t`) won just **`22%`** and lost **`-₹467,525.95`**; `<30s` (`6t`, `50%W`) lost `-₹35,308.12`; `120-599s` (`180t`, `50%W`) lost `-₹150,780.50`. Conversely, holds of `600-1799s` (`151t`, `60%W`) made **`+₹778,452.15`** and `>=1800s` (`37t`, `65%W`) made `+₹98,526.62`.

### Top 5 Winners & Top 5 Losers (45d)
- **Winners**: `2026-10-27 22700CE` (686s, `COUNCIL TP`) `+₹92,933.46`; `2026-11-17 25450PE` (270s, `COUNCIL TP`) `+₹82,162.68`; `2026-11-17 25400CE` (900s, `COUNCIL TIME`) `+₹82,126.26`; `2026-11-17 25350CE` (900s, `COUNCIL TIME`) `+₹75,200.63`; `2026-12-08 26150PE` (626s, `COUNCIL TP`) `+₹75,031.45`. *(Three of top five occurred on one day: `2026-11-17`.)*
- **Losers**: `2026-11-17 25450CE` (390s, `COUNCIL SL`) `-₹68,247.53`; `2026-10-27 22750PE` (32s, `COUNCIL SL`) `-₹44,414.85`; `2026-12-01 25900PE` (81s, `COUNCIL SL`) `-₹40,999.35`; `2026-10-27 22650PE` (17s, `COUNCIL SL`) `-₹40,284.69`; `2026-10-27 22700CE` (75s, `COUNCIL SL`) `-₹40,030.53`. *(Four of top five stopped out within 17–81 seconds.)*

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `146` recorded December paper trades (`19` active days in `data/paper/2026-12-*.json`):
- **74 trades (`50.7%`)** reached `peak_pts > 0` before closing negative, including **`31` trades peaking `≥+5%`**, **`7` peaking `≥+10%`**, and **`3` peaking `≥+15%`**.
- **6 December days** saw closed account balance go `>0` intraday and finish `<0` (e.g., `2026-12-23` hit `+₹8,273.40` closed peak before finishing `-₹24,563.98` net across 7 trades; `2026-12-24` peaked at `+₹29,737.73` and closed `+₹12,058.77`). Meanwhile `2026-12-22` bled `-₹63,355.50` across 19 trades (`+₹0.00` peak).
- **2026-12-28 Trade Autopsy** (`4` closes, day close `+₹17,191.11` `net_rs`):
  1. `09:21→09:31 25300PE`: peaked `+12.80 pts (+10.4%)`, worst `-12.75`, closed `COUNCIL BE_LOCK` `+₹221.98` (fees absorbed almost the entire gain).
  2. `09:45→09:54 25350PE`: peaked `+24.95 pts (+20.0%)`, exited `TARGET (+20.6%)` `+₹16,032.28`.
  3. `10:02→10:14 25250PE`: peaked `+6.00 pts (+5.9%)`, reversed `-17.95 pts` to `COUNCIL SL` **`-₹22,062.04`**—because profit-lock only arms far higher (`+18%` on Trade 4), moderate MFE reversals fall straight into full SL.
  4. `10:19→11:09 25250CE`: peaked `+55.65 pts (+40.5%)` after `-6.60 pts` MAE; `LOCK` armed at `+18%` (10:43:37) and exited `-10.1%` off peak (`172.90` vs `192.30`) for `+₹22,998.89`.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 44d Base `+₹208,340.40`)

| Rule | All Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | Stress Δ ₹ | Lost/Add ≥20% | AvoidedL / RefusedW | Verdict |
|---|---:|---:|---:|---:|---:|---|---|---|
| `failed_thrust` | +93,729.32 | +47,589.98 | +46,139.34 | +46,801.99 | +104,558.35 | 0/0 | 16/10 | **Only clean bilateral gain** |
| `trend_conflict` | +135,652.19 | +91,693.70 | +43,958.49 | +83,068.15 | +163,148.98 | 1/0 | 37/25 | Improves both halves; kills 1 runner |
| `failed_followthrough` | -97,155.07 | -98,638.29 | +1,483.22 | -83,748.40 | -96,181.45 | 1/0 | 0/0 | **Reject** (adds 16 losses) |
| `premium_refusal` | -35,245.00 | -35,245.00 | +0.00 | +0.00 | -33,455.07 | 0/0 | 0/2 | **Reject** |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0/0 | **No-op** |
| `unconfirmed_recovery` | -64,986.89 | -64,129.70 | -857.19 | +7,503.18 | -27,329.93 | 2/0 | 38/42 | **Reject** (kills 2 runners) |

`failed_thrust` (Doc 207/210 selection) genuinely improves both halves (`+₹47.6k` early, `+₹46.1k` later), preserves every `≥20%` runner (`0/0`), holds up under stress (`+₹104.6k`) and ex-best (`+₹65.8k`), and has positive Direct (`+₹76.6k`) and CashPath (`+₹17.2k`) effects. **Crucially, however, it does NOT fix the book**: Later 22d remains **`-₹272,179.18`** and Strict 31d remains **`-₹24,337.38`**. `trend_conflict` also helps both halves (`+₹135.7k` total, pushing Strict 31d to `+₹11,928.78`), but loses `1` `≥20%` runner and still leaves Later 22d at `-₹274,360.03`.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Comparison (45d Avg/day)**: `conductor_f2` (`+₹4,963.65`) outperforms `conductor` (`+₹4,868.36`, diff `+₹95.29/day`), `futures_only` (`+₹3,091.18`, diff `+₹1,872.47/day`), and `random_entry` (`-₹3,867.07`, diff `+₹8,830.72/day`) on mean—but its 45d **median is `-₹5,458.35/day`** and its **Later 23d (`-₹13,186.73/day`) is 3.4× worse than `random_entry`**.
- **Correlation & Clone Overlap**: Daily Pearson correlation is `0.395` vs. `conductor`, `0.162` vs. `futures_only`, and `-0.164` vs. `random_entry`. Exact `(day, int_sec, key)` Jaccard overlap is **`100.0%` (`425/425 vs 425`)** with **`conductor_ts`**, **`conductor_rt`**, **`conductor_m`**, and **`conductor_alt`**, **`96.0%`** (`409/425 vs 410`) with **`conductor_xs`**, and **`95.9%`** (`423/425 vs 439`) with **`conductor_f8`**.
- **Overfitting Risk: `HIGH`**: All apparent edge is concentrated in Oct–Nov (`2026-11-17` alone is 95% of 45d net) and vanishes on strict whole-day accounting (`-₹56,115.57`), ex-best-2 (`-₹97,175.41`), and Later 23d (`-₹303,294.72`). Adding post-hoc IST time-of-day walls (e.g., blocking `14:00-14:59` or `09:45-11:59`), CE-only biases, or regime bans on a 45d sample would severely overfit.

---

## 8. Ranked Concrete Improvement Proposals (If Applied to Base Pool / Standalone `orbfade`)

1. **Rank 1 — Structural Admission Gate (`failed_thrust` first, then test `+ trend_conflict`) on Base Pool**
   - *Exact Mechanism*: Require `failed_thrust` clearance at entry before admitting signals (with `trend_conflict` tested as an additive second stage).
   - *Expected Benefit*: Targets the 30–119s instant-reversal `COUNCIL SL` cohort (`51t`, `22%W`, `-₹467.5k`; total `COUNCIL SL` `-₹1.045M`), delivering `+₹93.7k` (`failed_thrust`) or up to `+₹229k` combined across both halves without clock cutoffs.
   - *Runner Risk*: `0/0` `≥20%` runners lost on `failed_thrust`; `1/0` lost on `trend_conflict` (must audit that single runner before stacking).
   - *Execution/Fee Realism*: Reduces turnover and ₹293.86/trade fee drag; must be re-scored strictly on `sweep/sweep` fills (40.9% of current closes).

2. **Rank 2 — Earlier Two-Stage Mechanical Profit Lock & `FWD_TRAIL` Replacement**
   - *Exact Mechanism*: Lower profit-lock arming from `+18%` to a staged ratchet (e.g., arm fee-covered BE floor at `+10%` MFE, trailing lock at `+14%` MFE) and replace/re-parameterize `COUNCIL FWD_TRAIL` (`83t`, `16.9%W`, `-₹385.9k`).
   - *Expected Benefit*: Cuts the `50.7%` Dec peak-to-loss reversal rate (`74/146` trades; `31` `≥+5%`, `7` `≥+10%`) and eliminates `FWD_TRAIL`'s `-₹4,649.62/trade` bleed.
   - *Runner Risk*: **Medium-High.** Setting BE floor too tight (e.g., `+5%`) risks choking `COUNCIL TP`/`TIME` winners that experience `-5%` MAE before running (`2026-12-28` Trade 4 pulled back `-6.6 pts` before reaching `+40.5%`).
   - *Execution/Fee Realism*: Market/stop-market lock exits must clear ~`₹300` round-trip fees and 1–2 ticks sweep slippage (note `2026-12-28` `BE_LOCK` yielded only `+₹221.98` net).

3. **Rank 3 — Retire `conductor_f2` Wrapper; Test `orbfade` Standalone via Structural Failed-Excursion + Reclaim**
   - *Exact Mechanism*: Remove `SHADOW_FILLERS["f2"]`. If the opening-fade thesis is retained, run `orbfade` in an isolated standalone book using a structural failed first-range excursion + opposite premium reclaim trigger instead of `R-029` (30-min idle rule).
   - *Expected Benefit*: Eliminates 100% clone redundancy and cleanly measures `orbfade`'s standalone edge net of tier-1 displacement.
   - *Runner Risk*: Low standalone; Medium if re-pooled (must prove fade P&L > displaced tier-1 P&L).
   - *Execution/Fee Realism*: Opening fades face wider spreads; must be profitable on `sweep/sweep` fills after ₹294/trade fees.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`** — Retire `conductor_f2` immediately. It adds zero trades beyond 4 identical clones, lost `-₹303,294.72` in Later 23d (`-₹287,468.39` in Dec), and fails strict whole-day, ex-best-2, median-day, and depth-fill robustness checks.

**Pre-Registered OOS Acceptance Bar** *(required only if a successor incorporating Rank 1–3 fixes is promoted to shadow test)*:
- **Sample**: Minimum **40 unseen consecutive sessions** (≥200 closed trades) post-2026-12-28, evaluated on **`sweep/sweep`-only** net after-fee fills.
- **Pass Criteria (ALL required)**: (1) Avg net `> +₹4,000/day` and median day `> ₹0`; (2) Ex-best-2 net `> ₹0`; (3) Strict whole-day net `> ₹0` with Max DD `≤ ₹1,50,000`; (4) Dec-style peak-to-loss reversal rate `< 35%` with `≥90%` retention of baseline `≥20%` runners; (5) Entry Jaccard overlap `< 85%` vs. all active/shadow books (and positive marginal P&L if `orbfade` is included).
- **Hard Kill Criteria**: Auto-retire if cumulative OOS `sweep/sweep` net hits **`-₹1,00,000`**, rolling 15-day net `< -₹75,000`, rolling 20-day win rate `< 45%` with PF `< 1.05`, or `orbfade` triggers `< 10` unique trades / `< ₹0` standalone net over 40 sessions.
