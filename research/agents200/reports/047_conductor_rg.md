<!-- Agent 047 | target=conductor_rg | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:32:28 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: HIGH | Overfitting Risk: HIGH).**  
`conductor_rg` (`original_book`) fails out-of-sample validation and offers zero unique entry diversification (`100.0%` entry clone of `conductor_four`). Its headline 45-day net profit (`+₹306,272.40`, `+₹6,806.05/day`) is entirely concentrated in the early `≤20 Nov` window (`+₹452,506.53`) and two outlier days (`ex-best-2` is **`-₹39,304.55`**, median day **`-₹3,484.06`**). Out-of-sample (`≥23 Nov`), the book collapsed by **`-₹598,740.66`** to **`-₹146,234.13`** (`-₹6,358.01/day`, `54.0%` loss rate, max drawdown **`-₹245,019.26`** on a ₹1,00,000 daily base), and under strict whole-day accounting (`+₹2,581.81/day`) it underperforms both `conductor` (`+₹4,868.36/day`) and `futures_only` (`+₹3,091.18/day`). This aligns with the prior Doc 192 §9 baseline (`Retire: safe now`: lost `82 of 143`, `15 of 23` losing days, ex-best-2 `-0.93`).

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (after fees)** | **+₹306,272.40** | **+₹452,506.53** | **-₹146,234.13** | **-₹101,150.79** | **+₹82,617.82** |
| **Gross P&L / Fees** | +₹412,165.00 / ₹105,892.60 | +₹510,919.50 / ₹58,412.97 | -₹98,754.50 / ₹47,479.63 | -₹95,478.50 / ₹5,672.29 | +₹151,934.25 / ₹69,316.43 |
| **Avg / Median Day** | +₹6,806.05 / -₹3,484.06 | +₹20,568.48 / +₹4,227.51 | -₹6,358.01 / -₹9,314.75 | -₹25,287.70 / -₹18,108.26 | +₹2,581.81 / -₹7,889.78 |
| **G / R / Idle Days** | 18 / 26 / 1 | 11 / 11 / 0 | 7 / 15 / 1 | 0 / 4 / 0 | 11 / 20 / 1 |
| **Ex-Best-2 Net P&L** | **-₹39,304.55** | **+₹106,929.58** | **-₹223,175.10** | **-₹83,814.09** | **-₹177,233.25** |
| **Max Drawdown** | **-₹245,019.26** | -₹69,912.67 | **-₹245,019.26** | -₹101,150.79 | -₹224,489.40 |
| **Closes (W/L, Loss%)** | 344 (182/162, 47.1%) | 183 (108/75, 41.0%) | 161 (74/87, 54.0%) | 24 (8/16, 66.7%) | 230 (113/117, 50.9%) |
| **≥20% Runners / Sweep-Touch** | 23 / 136-278 | 12 / 65-153 | 11 / 71-125 | 1 / 16-9 | 17 / 98-181 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

`conductor_rg` implements the `"regime"` policy in `apex/engine/conductor.py` (`shadow_members`, lines 1670–1691, and `regime_admit`). Rather than routing a fixed universe, `shadow_members("regime", ...)` mutates the tier-1 book pool across calendar cutoffs: before `"2026-11-22"` it injects `("t28_fwd", "t28_fill")`, then switches sequentially through `ONLY_POOL["regime"]`, `REGIME_V2_FROM` (`REGIME_V2_EXPIRY_BOOKS + REGIME_V2_NORMAL_BOOKS`), `REGIME_V3_FROM` (`REGIME_V3_BOOKS`), and `REGIME_V4_FROM` (`v4_books(day)`), appending non-duplicate books as `tier=1` ahead of tier-2 fillers while `regime_admit` arbitrates expiry vs. normal triggers.

- **Unverified Hypothesis (Doc 209)**: Expiry-sensitive routing across early vs. late regimes adds edge. Because pool membership itself changed by date—early normal/expiry routes differed before converging onto common later books—retrospective pool selection leaks directly into early-sample performance. A routing claim must be rejected unless it survives freezing the same explicit membership within each comparison period.

---

## 3. 45-Day Replay Stability

Excluding defective `19 Oct` (`+₹188,675.32`, `14` closes), the 45-day replay (`₹1,00,000/day` reset, `account_after_fees`) exhibits severe temporal decay and skew:
- **Outlier & Mean/Median Divergence**: The best two days contributed `+₹345,576.95` (more than 112% of total net P&L), anchored by `2026-11-17` (`+₹212,308.72`). Removing the top two days flips 45d net to **`-₹39,304.55`**, with `26` red days vs. only `18` green days.
- **Early vs. Later Regime Collapse**: Despite nearly identical `≥20%` runner counts (`12` in Early 22d vs. `11` in Later 23d), loss rate surged by `+13.0` percentage points (`41.0%` → `54.0%`), turning avg/day from `+₹20,568.48` to `-₹6,358.01` and culminating in `0G/4R` during `21–24 Dec` (`-₹25,287.70/day`, `66.7%` loss rate, worst day `2026-12-22` `-₹63,514.89`).
- **Strict Whole-Day & Execution Friction**: Strict whole-day sizing (32d) cuts net P&L by `73.0%` to `+₹82,617.82` (`ex-best-2` `-₹177,233.25`). Total fees of `+₹105,892.60` consume **`25.69%`** of gross P&L (`+₹412,165.00`). Worse, `208/344` trades (**`60.5%`**) rely on optimistic `touch` fills on at least one leg (`71` `sweep/touch`, `67` `touch/sweep`, `70` `touch/touch`) vs. only `136` pure `sweep/sweep` fills (plus `1` stale exit). In `21–24 Dec`, when `sweep` fills dominated (`16/9`), P&L cratered.

---

## 4. Trade-Level Forensics

### Exit Reasons (Top 12 Listed Reasons = 272 of 344 Closes)
- **Catastrophic Bleeders**: `COUNCIL SL` (`36` trades, `0.0%` win, **`-₹767,601.16`**, `-₹21,322.25/trade`) and `COUNCIL FWD_TRAIL` (`68` trades, `13.2%` win, **`-₹368,423.63`**, `-₹5,417.99/trade`) destroy **`-₹1,136,024.79`** across `104` trades. Hard `-10.1%` `STOP` exits (`11` trades combined) lose another **`-₹110,181.46`**.
- **Hyper-Concentrated Profit Engines**: Just `15` trades—`COUNCIL TP` (`7` trades, `+₹460,316.35`, `+₹65,759.48/trade`) and `COUNCIL TIME` (`8` trades, `+₹311,612.27`, `+₹38,951.53/trade`)—generated **`+₹771,928.62`** (`2.52x` total book net). `COUNCIL STALL_LOCK` (`47` trades, `+₹293,427.93`), `COUNCIL BE_LOCK` (`45` trades, `+₹154,333.84`), and `+20.1%/+20.2%` `TARGET` (`10` trades, `+₹176,611.15`) provide secondary support, while `COUNCIL STALL` (`25` trades, `44.0%W`) lost `-₹13,015.62` and `TIME (max hold 30 min)` (`17` trades, `58.8%W`) made `+₹21,415.78`.

### Regimes, Side, Monthly Drift, IST Window & Hold Duration
- **Regimes**: Only `WARMING` (`44t`, `28W/16L`, `+₹230,415.09`, ex-best `+₹116,872.16`, strict `+₹96,874.26`) shows robust ex-best edge. `DIRECTIONAL` (`115t`, `+₹198,529.52`) collapses to `+₹5,571.43` ex-best. `COMPRESSION` (`59t`, `+₹13,495.21`) drops to `-₹83,089.06` ex-best and **`-₹123,125.82`** strict. `BREAKOUT` (`11t`, `4W/7L`, **`-₹117,416.73`**, **`0`** `≥20%` runners, `-₹49,001.62` strict) and `UNCERTAIN` (`49t`, `21W/28L`, `-₹43,814.97`, ex-best `-₹86,172.01`) are pure drag; `RANGE` (`+₹14,943.31`, ex-best `-₹43,919.71`) and `EXHAUSTION` (`-₹4,725.93`) fail ex-best.
- **CE vs. PE**: `CE` (`167t`, `57%W`, **`+₹305,924.51`**) accounts for `99.9%` of book profit; `PE` (`177t`, `49%W`, **`+₹347.89`**) generates virtually zero net P&L after fees.
- **Monthly Decay**: `2026-10` (`77t`, `56%W`, `+₹182,217.01`) → `2026-11` (`141t`, `60%W`, `+₹338,047.07`) → **`2026-12` (`126t`, `43%W`, `-₹213,991.68`, fees `+₹36,756.18`)**.
- **IST Entry Window**: Gains cluster in `09:15–09:44` (`57t`, `63%W`, `+₹312,861.34`) and `12:00–13:59` (`101t`, `58%W`, `+₹313,636.54`), while `09:45–10:29` (`-₹42,603.54`), `10:30–11:59` (`-₹110,605.17`), and `14:00–14:59` (`35t`, `51%W`, **`-₹167,016.77`**) hemorrhage capital (clock cutoffs are NOT recommended due to high overfit risk).
- **Hold Duration**: Trades held `<600s` lose heavily—`30–119s` (`36t`, **`22%W`**, **`-₹377,607.47`**) and `120–599s` (`142t`, `52%W`, `-₹108,310.54`), totaling `-₹485,918.01` (`<30s`: `4t`, `+₹5,041.72`). Edge lives exclusively in `600–1799s` (`130t`, `59%W`, **`+₹706,073.63`**) and `>=1800s` (`32t`, `62%W`, `+₹81,075.06`).
- **Top 5 Winners**: `2026-10-27 22700CE` (686s `COUNCIL TP`, `+₹92,933.46`); `2026-11-17 25450PE` (270s `TP`, `+₹82,162.68`); `2026-11-17 25400CE` (900s `TIME`, `+₹82,126.26`); `2026-11-17 25350CE` (900s `TIME`, `+₹75,200.63`); `2026-12-08 26150PE` (626s `TP`, `+₹75,031.45`). Three of the top five came on one day (`2026-11-17`).
- **Top 5 Losers**: `2026-11-17 25450CE` (390s `COUNCIL SL`, `-₹68,247.53`); `2026-10-27 22700CE` (75s `SL`, `-₹44,707.90`); `2026-10-27 22750PE` (32s `SL`, `-₹44,414.85`); `2026-12-01 25900PE` (81s `SL`, `-₹36,730.29`); `2026-10-26 22650CE` (405s `FWD_TRAIL`, `-₹29,558.06`). Three of five stopped out inside `32–81s`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `118` December live paper trades (`19` active days):
- **`61` trades (`51.7%`)** reached positive `peak_pts > 0` before closing negative: **`23` (`19.5%`) hit `≥+5%`**, **`6` hit `≥+10%`**, and **`2` hit `≥+15%`** before reversing into losses.
- **`6` of `19` active days (`31.6%`)** had a positive closed intraday balance before ending negative (e.g., `2026-12-23` hit `+₹8,273.40` peak before closing `-₹16,774.95`, a `-₹25,048.35` reversal; `2026-12-24` fell from `+₹29,737.73` peak to `+₹12,058.77`).
- **`2026-12-28` Autopsy** (`3` trades, `+₹1,448.02` net):
  1. `25300PE` (`09:21→09:31`): Peaked `+12.80 pts (+10.4%)` (worst `-12.75`), exited `COUNCIL BE_LOCK` (`122.81→123.45`) for `+₹221.98`—giving back almost the entire `+10.4%` move.
  2. `25250PE` (`10:02→10:14`): Peaked `+6.00 pts (+5.9%)`, reversed `-17.95 pts` into `COUNCIL SL` (`101.32→81.60`) for **`-₹19,468.24`**.
  3. `25250CE` (`10:19→11:09`): Peaked `+55.65 pts (+40.5%)` (`192.30`), exited `LOCK` (armed only at `+18%` at `10:43:37`, trailed `10.1%` to `172.90`/`173.20`) for `+₹20,694.28`.
- **Root Cause**: Because `LOCK` does not arm until `+18%`, all excursions in the `+5%` to `+17.9%` band sit completely exposed to unbuffered `COUNCIL SL` (`-10%` to `-18%`) and `COUNCIL FWD_TRAIL` (`13.2%W`) reversals.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 44d)

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Lost/Add ≥20% | Stress Δ (All / Later) | Direct / CashPath (All) | AvoidL / RefW |
|---|---:|---:|---:|---:|---|---:|---:|---|
| **`trend_conflict`** | **+109,242.80** | +85,728.60 | **+23,514.20** | +83,335.31 | **0/0** | +133,588.19 / +37,085.61 | +100,229.01 / +9,013.79 | 31 / 22 |
| **`failed_thrust`** | **+65,564.21** | +33,937.12 | **+31,627.09** | +44,864.69 | **0/0** | +73,672.19 / +33,773.34 | +60,471.65 / +5,092.56 | 12 / 6 |
| `failed_followthrough` | -78,133.85 | -71,387.75 | -6,746.10 | -86,595.64 | 0/0 | -77,255.76 / -7,195.78 | -8,193.69 / -69,940.16 | 0 / 0 |
| `unconfirmed_recovery` | -110,096.91 | -80,160.30 | -29,936.61 | -28,274.94 | **1/0** | -74,127.23 / -15,964.47 | -136,227.99 / +26,131.08 | 31 / 37 |
| `premium_refusal` | -29,208.53 | -29,208.53 | +0.00 | +0.00 | 0/0 | -27,653.24 / +0.00 | -32,945.16 / +3,736.63 | 0 / 2 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 / +0.00 | +0.00 / +0.00 | 0 / 0 |

- **`trend_conflict`** and **`failed_thrust`** both improved *all four slices* (`all`, `early`, `later`, `strict`), preserved **`0/0`** `≥20%` runners, gained primarily via `Direct` loser avoidance (`91.7%` and `92.2%` of total Δ), and posted *stronger* `Stress Δ` than base Δ (confirming robustness against adverse fill depth). Note `failed_thrust` achieved higher precision (`12/6`, `66.7%`) and higher `Later` `ExBest Δ` (`+₹14,542.31` vs. `+₹5,015.56` for `trend_conflict`).
- **Critical Caveat**: Even *with* `trend_conflict`, `Later 22d` remains deeply negative at **`-₹137,566.83`** (`failed_thrust`: **`-₹129,453.94`**). Entry filtering alone cannot fix this book. `unconfirmed_recovery` (kills a runner, `-₹110.1k`), `failed_followthrough` (`-₹78.1k`), and `premium_refusal` (`-₹29.2k`) must be rejected.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Deficit**: On 45d `account_after_fees`, `conductor_rg` (`+₹6,806.05/day`) leads `conductor` (`+₹4,868.36/day`), `futures_only` (`+₹3,091.18/day`), and `random_entry` (`-₹3,867.07/day`). That lead evaporates out-of-sample (`≥23 Nov`: `-₹6,358.01/day`, worse than `random_entry`) and under strict whole-day accounting (`+₹2,581.81/day`, trailing both `conductor` and `futures_only`).
- **Cluster Redundancy**: Exact-entry `(day, int_sec, key)` Jaccard overlap is **`100.0%` vs `conductor_four` (`344/344`)**, `97.7%` vs `conductor_fl` (`343/350`), `96.3%` vs `conductor_cy` (`335/339`), `88.4%` vs `conductor_cxe` (`320/338`), `84.4%` vs `conductor_c9s` (`314/342`), and `77.6%` vs `conductor_ts` (`336/425`). Daily Pearson correlations: `0.428` (`conductor`), `0.298` (`futures_only`), `-0.145` (`random_entry`).
- **Overfitting Risk: HIGH**. Driven by: (1) five-stage calendar pool mutation in `shadow_members`, (2) `-₹39,304.55` ex-best-2 dependency, (3) `60.5%` touch-fill reliance, and (4) `BREAKOUT` / `PE` / December collapse.

---

## 8. Ranked Concrete Improvement Proposals

1. **Composite `trend_conflict` + `failed_thrust` Entry Veto (Priority 1)**  
   - *Mechanism*: Enable both gates jointly in `regime_admit()` across all sessions to block counter-trend and exhausted-thrust entries.  
   - *Expected Benefit*: Targets the `30–119s` instant-SL cluster (`22%W`, `-₹377,607.47`) and `COUNCIL SL` (`-₹767,601.16`). Individually, they add `+₹109,242.80` (`trend_conflict`) and `+₹65,564.21` (`failed_thrust`), saving `₹3.7k–₹9.5k` in direct fees.  
   - *Runner Risk*: **Low** (`0/0` lost `≥20%` runners in both rules). *Execution*: Improves `Stress Δ` (`+₹133.6k` / `+₹73.7k`), insensitive to touch fills.
2. **Tiered Mid-Excursion Profit Lock at `+8%` / `+12%` MFE (Priority 2)**  
   - *Mechanism*: Arm a fee-buffered breakeven stop (`+1.0%`) once MFE hits `+8%` (and raise floor to `+4.0%` at `+12%` MFE) instead of leaving trades unprotected until the `+18%` `LOCK` arms.  
   - *Expected Benefit*: Directly arrests the `61/118` Dec peak-to-loss reversals (`23` at `≥+5%`, `6` at `≥+10%`) and `COUNCIL FWD_TRAIL` (`-₹368,423.63`) / `COUNCIL SL` (`-₹767,601.16`) givebacks.  
   - *Runner Risk*: **Moderate**—tightening at `+8%` can shake out volatile `≥20%` runners during normal pullbacks (`15` `TP`/`TIME` trades made `+₹771.9k`). *Execution*: Must be calibrated on `sweep` bid/depth exits so spread noise does not trigger false stop-outs.
3. **Hard `BREAKOUT` Regime Veto + Static Frozen Pool Membership (Priority 3)**  
   - *Mechanism*: Veto `BREAKOUT` regime entries (`4W/7L`, `-₹117,416.73`, `0` runners) and freeze a single explicit book list in `shadow_members("regime", ...)` without calendar splices (`<2026-11-22`, `V2`, `V3`, `V4`).  
   - *Expected Benefit*: Removes negative-expectancy breakout chases (`-₹10,674/trade`, Doc 192 §9 `-42%`) and eliminates retrospective pool-selection leakage (Doc 209).  
   - *Runner Risk*: **Zero on `BREAKOUT`** (`0` `≥20%` runners). *Execution*: Cuts ~`₹3.4k` in high-slippage breakout fees; prevents backtest-to-live drift.
4. **Deduplicate Against `conductor_four` & Audit `PE` Expectancy (Priority 4)**  
   - *Mechanism*: Retire `conductor_rg` into a single canonical variant with `conductor_four` (`100.0%` clone) and test structural `PE` spread/delta asymmetry (`177t`, `+₹347.89` net) rather than arbitrary IST clock walls (`14:00–14:59` `-₹167.0k` is likely a structural gamma/expiry symptom, not a valid standalone cutoff).

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Retire `conductor_rg` (`original_book`) immediately from live and paper allocation: it duplicates `conductor_four` (`100.0%`), bleeds out-of-sample (`-₹146,234.13`), fails ex-best-2 (`-₹39,304.55`), and stays deeply negative in the later half even with `trend_conflict` (`-₹137,566.83`).

**Pre-Registered OOS Acceptance Bar (only if rebuilt with Proposals 1–3 on a frozen pool; `0` retrospective edits permitted):**
- **Sample Size**: Minimum **`40` consecutive OOS trading days** and **`≥120` closed trades**, evaluated strictly on **whole-day `sweep`-only `account_after_fees`** (`₹1,00,000` daily capital).
- **Pass Metrics**: (1) OOS avg/day `≥ +₹5,000` (beating `conductor` and `futures_only`), (2) `Ex-best-2` net P&L `> +₹0`, (3) `≥20%` runner capture rate `≥ 6.0%` of closes, (4) `≥+5%` peak-to-loss reversal rate cut from `19.5%` (`23/118`) to `≤ 8.0%`, and (5) `Jaccard` overlap vs. `conductor_four` `< 75%` (otherwise merge/discard).
- **Hard Kill Criteria**: Permanent retirement if cumulative OOS drawdown breaches **`-₹100,000`**, if `20`-day rolling `sweep` net P&L is `< ₹0`, or if `Ex-best-2` remains negative at day `40`.
