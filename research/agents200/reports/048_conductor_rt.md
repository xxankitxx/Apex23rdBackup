<!-- Agent 048 | target=conductor_rt | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:32:18 IST -->

# Independent Research Report — Agent #048: `conductor_rt` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` | Overfitting Risk: `HIGH`)**

`conductor_rt` (`rtfirst`) is a structurally obsolete routing shadow that fails every robustness bar. While its 45-day after-fee replay prints `+223,364.20`, **100% of that profit comes from its top 2 days** (`Ex-best-2: -97,175.41`), **strict whole-lot sizing is net negative (`-56,115.57`)**, and its **Later 23d collapses `-303,294.72`** (`-350,476.69` Max DD). Worse, its sole differentiating mechanism—promoting `c20_9t` on same-tick ties via `FIRST_BOOK`—ceased operating when `c20_9t` left the live pool in November (Doc 192 §9), reducing `conductor_rt` to a zombie clone sharing **100.0% exact-entry Jaccard overlap (`425/425`)** with four sibling books and beating baseline `conductor` by an immaterial `+95.29/day` over 45 days.

| Metric (45d Valid Replay, Excl. Defect 19 Oct) | Value |
|---|---:|
| 45d Net / Gross / Fees (₹) | `+223,364.20` / `+348,253.75` / `+124,889.55` |
| Avg/day / Med/day (₹) | `+4,963.65` / `-5,458.35` |
| Green / Red / Idle Days | `19 / 25 / 1` (`42.2%` green) |
| Ex-Best-2 Days / Max DD (₹) | `-97,175.41` / `-350,476.69` |
| Strict Whole-Lot 32d Net / Gross / Ex-Best-2 (₹) | `-56,115.57` / `+25,268.75` / `-315,966.64` |
| Early 22d (≤20 Nov) vs Later 23d (≥23 Nov) Net (₹) | `+526,658.92` vs `-303,294.72` |
| Closes (`W/L/F`, Loss%) / `>=20%` Runners | `425` (`218/207/0`, `48.7%`) / `30` (`7.1%`) |
| Fill Realism (`sweep/sweep` vs any `touch`) | `174` pure sweep (`40.9%`) vs `251` touch-involved (`59.1%`) |
| Doc 192 §9 30-Session Sweep (12 Nov–24 Dec) | Lost `142/252`, `18/28` red days, avg `-0.07`, ex-best2 `-0.74` (`Retire: safe now`) |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Code inspection of `apex/engine/conductor.py` confirms the exact mechanics:
- **Mapping (`line 1405`)**: `FIRST_BOOK = {"rtfirst": "c20_9t"}`.
- **Routing (`shadow_members`, `lines 1737–1743`)**: Keeps the live `pool.json` roster `ms`, searches for `m.get("book") == "c20_9t"`, and if found, moves `hit[0]` to index 0 with `standing="full"` (preserving its existing pool rule, e.g., `R-021` from 17 Nov) so `c20_9t` wins same-tick entry ties (`note=f"{name}: first on a same-tick tie (docs/64)"`), while `tier_of` sorting (`line 1750`) still groups tier-1 before tier-2. Its entry filter (`line 2271`) is a no-op (`lambda ...: None`).
- **Hindsight Origin (`lines 1399–1404`)**: Activated 15 Nov after observing **4 live days** where `c20_9y` won `18/22` ties and `c20_9t` (ranked last in-sample) won `1`, with 4-day rupee returns `c20_9t +64.6%` vs `c20_9y +1.7%` vs Conductor `+43.7%`.
- **Fatal Architectural Flaw**: `shadow_members` never injects `c20_9t` if it is absent from `ms`. Per Doc 192 §9, `c20_9t` **left the pool in November**, so `hit` evaluates to `[]` and `rtfirst` silently degenerates into baseline `conductor`. This also invalidates the unverified dynamic rent-vs-progress tie-breaker hypothesis on every post-exit date lacking a rent-trail pool member.

---

## 3. 45-Day Replay Stability

| Window | Days | Net ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Loss% | `>=20%` | Sweep/Touch |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| All 45d | 45 | +223,364.20 | +348,253.75 | +124,889.55 | +4,963.65 | -5,458.35 | 19/25/1 | -97,175.41 | -350,476.69 | 48.7% | 30 | 174/329 |
| Early 22d (≤20 Nov) | 22 | +526,658.92 | +593,560.50 | +66,901.58 | +23,939.04 | +9,035.67 | 13/9/0 | +206,119.31 | -45,923.04 | 40.9% | 16 | 73/175 |
| Later 23d (≥23 Nov) | 23 | -303,294.72 | -245,306.75 | +57,987.97 | -13,186.73 | -13,712.51 | 6/16/1 | -382,720.60 | -350,476.69 | 56.2% | 14 | 101/154 |
| 21–24 Dec | 4 | -106,354.51 | -98,803.25 | +7,551.26 | -26,588.63 | -24,450.72 | 1/3/0 | -103,564.89 | -123,864.09 | 62.2% | 2 | 24/14 |
| Strict whole | 32 | -56,115.57 | +25,268.75 | +81,384.32 | -1,753.61 | -10,093.43 | 9/22/1 | -315,966.64 | -329,736.49 | 52.2% | 21 | 133/213 |

*(Excluded defective 19 Oct: `+195,042.50`, `15` closes. Fill-basis: `sweep/sweep`: 174, `sweep/touch`: 93, `touch/sweep`: 80, `touch/touch`: 78; stale exits `1`, gap trades `0`.)*

1. **Regime/Sample Collapse (`-₹829,953.64` swing)**: Early 22d earned `+23,939.04/day` (`40.9%` loss rate, `-45.9k` DD), while Later 23d lost `-13,186.73/day` (`56.2%` loss rate, `-350.5k` DD). Dec 21–24 accelerated to `-26,588.63/day` (`62.2%` loss rate).
2. **Whole-Lot & Fee Failure**: Across `32` strict whole-lot days, gross edge is negligible (`+25,268.75`, `+789.65/day`) and `+81,384.32` in fees (`₹277.76/trade`) sinks net P&L to `-56,115.57` (`Ex-best-2: -315,966.64`). Over 45d, fees consume `35.9%` of gross (`+124,889.55 / +348,253.75`).
3. **Touch-Fill Fragility**: `251` of `425` closes (`59.1%`) depend on at least one `touch` fill (`93` `sweep/touch`, `80` `touch/sweep`, `78` `touch/touch`), overstating executable `sweep/sweep` realism.

---

## 4. Trade-Level Forensics

- **Exit Reasons (`425` closes; major buckets below)**:
  - **Core Bleeders**: `COUNCIL SL` (`57t`, `0.0%W`, **`-1,044,622.09`**, avg `-18,326.70`) and `COUNCIL FWD_TRAIL` (`83t`, `16.9%W`, **`-385,918.61`**, avg `-4,649.62`) destroy **`-1,430,540.70`** across `140` trades (`32.9%` of volume). Fixed `STOP (-10.0% to -10.2%)` adds `-151,945.42` (`15t`, `0%W`), and `COUNCIL STALL` adds `-11,441.27` (`27t`, `44.4%W`).
  - **Profit Engines**: `COUNCIL TP` (`10t`, `100%W`, `+596,378.05`), `COUNCIL TIME` (`12t`, `100%W`, `+337,198.92`), `COUNCIL STALL_LOCK` (`49t`, `100%W`, `+300,842.03`), `COUNCIL BE_LOCK` (`58t`, `98.3%W`, `+207,708.54`), `TARGET (+20.1%)` (`5t`, `+84,816.90`), and `TIME (max hold 30 min)` (`23t`, `60.9%W`, `+33,215.58`).
- **Hold Duration (Critical Asymmetric Bleed)**:
  - `<30s` (`6t`, `50%W`, `-35,308.12`) and `30–119s` (`51t`, **`22%W`**, **`-467,525.95`**) lose **`-502,834.07`** combined; `120–599s` loses `-150,780.50` (`180t`, `50%W`).
  - Trades surviving `600–1799s` (`151t`, `60%W`, **`+778,452.15`**) and `>=1800s` (`37t`, `65%W`, `+98,526.62`) earn **`+876,978.77`**. Entries fail *immediately* upon adverse thrust rather than from over-holding.
- **Regimes**: Only `DIRECTIONAL` (`137t`, `+218,621.94`, Ex-best `+25,663.85`, Strict `+132,337.72`, `10` `>=20%`) and `WARMING` (`49t`, `+200,888.06`, Ex-best `+87,345.13`, Strict `+59,361.64`) are net profitable. `UNCERTAIN` (`-107,036.16`), `BREAKOUT` (`-104,888.91`), `EXHAUSTION` (`-21,993.63`), and `RANGE` (`-6,116.10`) bleed, while `COMPRESSION` flips from `+28,865.20` to **`-153,281.97` Strict Net** (`Ex-best: -67,719.07`).
- **CE vs PE & Monthly Drift**: `CE` (`205t`, `56%W`, `+328,122.75`) vs `PE` (`220t`, `47%W`, **`-104,758.55`**). Monthly P&L decays monotonically after Nov: `2026-10` `+155,563.77` (`85t`, `55%W`), `2026-11` `+355,268.82` (`173t`, `57%W`), `2026-12` **`-287,468.39`** (`167t`, `44%W`, fees `+45,122.39`).
- **IST Time-of-Day**: Bimodal split—`09:15–09:44` (`+249,515.00`, `58%W`) and `12:00–13:59` (`+409,261.80`, `58%W`) vs `09:45–10:29` (`-76,989.87`, `42%W`), `10:30–11:59` (`-121,898.10`, `48%W`), and `14:00–14:59` (`-236,524.63`, `48%W`). Hard-blocking `09:45–11:59` or `14:00–14:59` would be an arbitrary clock-wall overfit.
- **Top 5 Winners / Losers**:
  - *Winners*: `2026-10-27 22700CE` (686s, `COUNCIL TP`, `+92,933.46`); `2026-11-17 25450PE` (270s, `COUNCIL TP`, `+82,162.68`); `2026-11-17 25400CE` (900s, `COUNCIL TIME`, `+82,126.26`); `2026-11-17 25350CE` (900s, `COUNCIL TIME`, `+75,200.63`); `2026-12-08 26150PE` (626s, `COUNCIL TP`, `+75,031.45`).
  - *Losers*: `2026-11-17 25450CE` (390s, `COUNCIL SL`, `-68,247.53`); `2026-10-27 22750PE` (32s, `COUNCIL SL`, `-44,414.85`); `2026-12-01 25900PE` (81s, `COUNCIL SL`, `-40,999.35`); `2026-10-27 22650PE` (17s, `COUNCIL SL`, `-40,284.69`); `2026-10-27 22700CE` (75s, `COUNCIL SL`, `-40,030.53`). Four of the five worst losses died in `17–81s`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `19` active Dec paper days (`146` trades), **`74` trades (`50.7%`) reached `peak_pts > 0` before closing negative**: `31` reached `>=+5%`, `7` reached `>=+10%`, and `3` reached `>=+15%`. Six Dec sessions saw closed daily balance turn positive then finish red (e.g., `2026-12-23`: closed peak `+8,273.40`, closed `-24,563.98` net; `2026-12-24`: peaked `+29,737.73`, closed `+12,058.77` net; `2026-12-22`: `19` trades, `-63,355.50` gross / `-74,962.64` 45d net with `+0.00` closed peak).

The `2026-12-28` trace (`+17,191.11` net across `4` trades) exposes the structural failure mode:
1. `09:21:00` `25300PE`: peaked `+12.80 pts (+10.4%)`, worst `-12.75`, exited `COUNCIL BE_LOCK` for just **`+221.98`** (near-total giveback to fees).
2. `09:45:32` `25350PE`: peaked `+24.95 pts (+20.0%)`, exited `TARGET (+20.6%)` `+16,032.28`.
3. `10:02:01` `25250PE`: peaked **`+6.00 pts (+5.9%)`**, then reversed `-17.95` to `COUNCIL SL` **`-22,062.04`**.
4. `10:19:47` `25250CE`: dipped `-6.60 pts` before peaking `+55.65 pts (+40.5%)`, exiting `LOCK (armed +18% at 10:43:37)` `+22,998.89`.

Because `LOCK` only arms at `+18%`, trades peaking `+5%` to `+15%` sit in an unguarded dead zone where reversals run straight into full `-18.3k` `COUNCIL SL` or `-4.6k` `COUNCIL FWD_TRAIL` losses.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 44d Base `+208,340.40`)

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Stress All Δ ₹ | Lost/Add `>=20%` | AvoidL/RefW | Verdict |
|---|---:|---:|---:|---:|---:|---|---|---|
| `failed_thrust` | `+93,729.32` | `+47,589.98` | `+46,139.34` | `+46,801.99` | `+104,558.35` | `0/0` (all slices) | `16/10` | **Genuine help, insufficient** |
| `trend_conflict` | `+135,652.19` | `+91,693.70` | `+43,958.49` | `+83,068.15` | `+163,148.98` | `1/0` (`0/0` later) | `37/25` | **Strongest filter, clips 1 runner** |
| `failed_followthrough` | `-97,155.07` | `-98,638.29` | `+1,483.22` | `-83,748.40` | `-96,181.45` | `1/0` | `0/0` | **Reject** (CashPath `-105.3k`) |
| `unconfirmed_recovery` | `-64,986.89` | `-64,129.70` | `-857.19` | `+7,503.18` | `-27,329.93` | `2/0` | `38/42` | **Reject** (destroys runners) |
| `premium_refusal` | `-35,245.00` | `-35,245.00` | `+0.00` | `+0.00` | `-33,455.07` | `0/0` | `0/2` | **Reject** |
| `spread_toll` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `0/0` | `0/0` | **Inert** |

`failed_thrust` (Doc 207/210 pick) cleanly improves all four slices (`ExBest +65,835.66`, `Direct +76,551.36`, `0/0` lost `>=20%` runners, `Stress +104,558.35`), and `trend_conflict` turns Strict 31d slightly positive (`+11,928.78`, though costing `1` `>=20%` runner). Crucially, **neither rule rescues the Later 22d collapse**: Later 22d stays deeply underwater at `-272,179.18` (`failed_thrust`) and `-274,360.03` (`trend_conflict`).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Spread (45d avg/day)**: `conductor_rt` `+4,963.65` beats `random_entry` (`-3,867.07`) by `+8,830.72/day` (corr `-0.164`) and `futures_only` (`+3,091.18`) by `+1,872.47/day` (corr `0.162`), but beats baseline `conductor` (`+4,868.36`) by only **`+95.29/day`** (`~₹4,288` over 45d; daily Pearson corr `0.395` reflecting pre-exit `c20_9t` exit-path differences before `c20_9t` left the pool).
- **Clone Overlap**: Exact-entry `(day, int_sec, key)` Jaccard overlap is **100.0% (`425/425`)** with `conductor_ts`, `conductor_m`, `conductor_f2`, and `conductor_alt`; **`96.0%`** (`409/425 vs 410`) with `conductor_xs`; and **`95.9%`** (`423/425 vs 439`) with `conductor_f8`.
- **Overfitting Risk: `HIGH`**: (1) Policy born from a 4-day Nov sample overriding an in-sample priority ranking; (2) `c20_9t` left the pool in Nov, turning `rtfirst` into a dead switch; (3) `Ex-best-2` is `-97,175.41` (`-315,966.64` strict); (4) `59.1%` touch-fill reliance; (5) bimodal IST hours and regime skew invite post-hoc cherry-picking.

---

## 8. Ranked Concrete Improvement Proposals

1. **Retire Static `FIRST_BOOK["rtfirst"]` & Test Pool-Agnostic Rent-vs-Progress Tie-Breaker (or Decommission)**:
   - *Mechanism*: Remove hardcoded `"c20_9t"` lookup in `conductor.py` (`FIRST_BOOK`). If rent-first routing is retained for research, route ties to an active pool rent-trail book *only* when current option rent estimate exceeds signed forward progress, and auto-fail/flag `pool_member_absent` rather than silently cloning `conductor`.
   - *Benefit / Runner Risk / Realism*: Eliminates zombie clone overlap; **Medium-High runner risk** (rent exits can cut consolidating `>=20%` runners); must beat baseline `conductor` net after `~₹294/trade` fees on `sweep/sweep` same-trigger pairs.
2. **Apply `failed_thrust` Entry Gate (and Test Stacking `trend_conflict`) on Active Conductor Architecture**:
   - *Mechanism*: Reject entries flagged by `failed_thrust` (`+93.7k` 44d, `+46.1k` later, `0/0` lost runners) to purge `30–119s` `COUNCIL SL` reversals (`22%W`, `-467.5k`). Evaluate `trend_conflict` (`+135.7k` 44d) only if `1` runner loss is offset by net `sweep/sweep` gains.
   - *Benefit / Runner Risk / Realism*: Cuts `16–37` losing entries and saves `₹4.7k–₹10.9k` fees; **Low risk** (`failed_thrust`) / **Moderate risk** (`trend_conflict`); requires `Stress Δ > 0` on `sweep/sweep` fills.
3. **Structural Overhaul of `COUNCIL FWD_TRAIL` & Sub-18% MFE Bleed Zone**:
   - *Mechanism*: Audit why `COUNCIL FWD_TRAIL` wins just `16.9%` (`-385.9k`) and test replacing immediate trailing with a momentum-stall-triggered cost-plus-fee stop once MFE reaches `+8%–10%` (instead of waiting for `+18%` `LOCK`), specifically targeting the `31` Dec `>=+5%` peak-to-loss reversals without using clock cutoffs.
   - *Benefit / Runner Risk / Realism*: Prevents `+5%–15%` winners (e.g., `12-28 25250PE`) from flipping to `-22k` SLs; **HIGH runner-destruction risk** (e.g., `12-28 25250CE` dipped `-6.60 pts` before `+40.5%` run); must maintain `>=20%` runner count and clear `₹294/trade` fees (`BE_LOCK` yielded just `+221.98` net on `12-28`).

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`RETIRE_CANDIDATE`**. `conductor_rt` is a 100% entry-clone of four sibling accounts whose defining book (`c20_9t`) exited the pool in November, leaving no edge over `conductor` (`+95.29/day`), negative strict whole-lot P&L (`-56,115.57`), negative ex-best-2 (`-97,175.41`), and severe Later-23d decay (`-303,294.72`). Do not deploy live capital.
- **Pre-Registered OOS Bar (Required ONLY if a non-zombie replacement is re-tested)**:
  - *Sample*: `N >= 30` consecutive OOS trading sessions (`>= 200` trades) with active rent-trail pool membership on `>= 80%` of sessions.
  - *Primary Metric*: Strict whole-lot `sweep/sweep`-only net after-fee P&L > `₹0` AND beats baseline `conductor` by `>= +₹2,500/day` on non-cloned exit paths, with `Ex-Best-2 > ₹0`, `Max DD < 50%` of cumulative net, and `>=20%` runner capture `>= 90%` of baseline.
  - *Kill Criteria*: Immediate retirement if `Ex-Best-2 <= ₹0` at `30` sessions, if active pool-member tie diffs occur on `<10%` of trades, or if rolling 15-session `sweep/sweep` net P&L breaches `-₹75,000`.
