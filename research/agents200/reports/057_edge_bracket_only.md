<!-- Agent 057 | target=edge_bracket_only | kind=original_book | cluster=01_live_pair_and_edge | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:34:21 IST -->

# Independent Agent #057 Audit — `edge_bracket_only` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: HIGH | Overfitting Risk: HIGH)**

`edge_bracket_only` does not carry standalone live edge. Its headline `+₹375,977.63` 45-day net is a **fee-only rule-price artifact** (`source/source`, zero depth slippage). Under realistic depth-modeled execution (`results_shadow_comparison.csv` `Base ₹`), 45-day net drops **51.15% (`-₹192,320.65`)** to **`+₹183,656.98` (`+₹4,081.27/day`)**, **underperforming** `conductor` (`+₹4,868.36/day`) while bleeding **`-₹103,344.04` (`-₹4,493.22/day`)** in the Later 23d split. Combined with `72.1%` entry overlap against `lvl_trail`, Doc 192's two-year finding (`"about nothing before costs over two years"`), and Doc 207/210 rejecting all 6 isolated entry rules (`NONE`), it should be retired from capital allocation.

| Metric | Fee-Only (No Depth Slippage) | Depth-Modeled (`Base ₹`) |
|---|---:|---:|
| **All 45d Net (avg/day)** | `+₹375,977.63` (`+₹8,355.06/d`) | `+₹183,656.98` (`+₹4,081.27/d`) |
| **Early 22d (≤20 Nov)** | `+₹436,788.29` (`+₹19,854.01/d`) | `+₹287,001.02` (`+₹13,045.50/d`) |
| **Later 23d (≥23 Nov)** | `-₹60,810.66` (`-₹2,643.94/d`) | `-₹103,344.04` (`-₹4,493.22/d`) |
| **Strict Whole 32d** | `+₹150,208.10` (`+₹4,694.00/d`) | `+₹69,003.12` (`+₹2,156.35/d`) |
| **45d Gross / Fees** | `+₹475,783.75` / `+₹99,806.12` | Depth haircut: `-₹192,320.65` |
| **45d Ex-Best-2 / Max DD** | `+₹68,792.41` / `-₹146,440.02` | Strict Ex-Best-2 (FeeOnly): `-₹109,779.27` |
| **Closes / Win% / ≥20%** | `322` (`138W/184L`, `42.9%` W) / `0` (native) | `322` (`135W/187L`, `41.9%` W) / `31` (regimes) |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Cluster & Role**: `01_live_pair_and_edge` — **Bracket control** (`original_book`). Dual entries run with the fixed premium bracket **without** the gamma-vs-theta rent gate (`apex/engine/paper.py` lines 885–889).
- **Code Verification (`apex/engine/paper.py:891–899`, `_premium_book_exit`)**: Evaluates `r = 100.0 * (px / pos["entry"] - 1.0)` strictly on fresh prints (`age <= config.EXIT_QUOTE_STALE_S`). Exits at `TARGET (premium +{r:.1f} %)` when `r >= p["prem_tgt"]` (`+20%`) or `STOP (premium {r:.1f} %)` when `r <= -p["prem_stop"]` (`-10%`), backed by a 30-minute `TIME (max hold 30 min)` ceiling.
- **Structural Defect**: Unlike `_hard_stop_gain_trail` (`paper.py:934–995`), `_premium_book_exit` has **zero** smoothed gain-trail (`gt_arm_pct`/`gt_keep`), **zero** breakeven lock, and **zero** no-progress stall cut (`ts_min_s`). Meanwhile, `46` of `322` trades (`14.3%`) are gap trades: `-10%` stops frequently gap to `-10.3%`–`-12.3%`, while targets are capped near `+20%`.
- **Doc 209 Hypothesis**: Compare target against full-quantity bid after charges while keeping original downside limit. Depth-modeled `Base ₹` proves nominal LTP/source exits overstate reality by `₹192,320.65` (`~₹597/trade`), confirming nominal targets frequently fail to clear in full size.

---

## 3. 45-Day Replay Stability (Excl. Defective 19 Oct `+₹30,095.36`, 16 closes)

| Window | Days | FeeOnly Net ₹ | Gross ₹ | Fees ₹ | Avg/d ₹ | Med/d ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Loss% (W/L) |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| **All 45d** | 45 | `+375,977.63` | `+475,783.75` | `+99,806.12` | `+8,355.06` | `-946.52` | `21/23/1` | `+68,792.41` | `-146,440.02` | `57.1%` (`138/184`) |
| **Early 22d** | 22 | `+436,788.29` | `+483,824.25` | `+47,035.96` | `+19,854.01` | `+5,799.16` | `14/8/0` | `+129,603.07` | `-70,154.24` | `52.6%` (`72/80`) |
| **Later 23d** | 23 | `-60,810.66` | `-8,040.50` | `+52,770.16` | `-2,643.94` | `-5,652.82` | `7/15/1` | `-165,089.49` | `-146,440.02` | `61.2%` (`66/104`) |
| **21–24 Dec** | 4 | `-21,250.01` | `-10,497.50` | `+10,752.51` | `-5,312.50` | `-6,583.27` | `1/3/0` | `-23,073.71` | `-27,053.59` | `62.5%` (`12/20`) |
| **Strict 32d** | 32 | `+150,208.10` | `+220,327.25` | `+70,119.15` | `+4,694.00` | `-4,816.35` | `13/18/1` | `-109,779.27` | `-126,976.00` | `58.7%` (`93/132`) |

1. **Median-Negative & Outlier-Driven**: All-45d median day is **`-₹946.52`** (`21G/23R/1I`). Removing the top 2 days (both in Early 22d, incl. `2026-11-17` `+₹189,366.71`, worth `₹307,185.22` combined) slashes FeeOnly net by `81.7%` to `+₹68,792.41` and turns Strict 32d into **`-₹109,779.27`**.
2. **Total Out-of-Sample Collapse**: Early 22d (`+₹436.8k` FeeOnly / `+₹287.0k` Base) vs Later 23d (**`-₹60.8k` FeeOnly / `-₹103.3k` Base**, `-₹8,040.50` even *before* `₹52.8k` fees, Ex-best-2 `-₹165,089.49`, Max DD `-₹146,440.02`).
3. **21–24 Dec**: `1G/3R`, `-₹21,250.01` (`-₹5,312.50/day`), `62.5%` loss rate.
4. **Doc 192 §9 (30-sess sweep, 12 Nov–24 Dec)**: Lost `114 of 197` (`57.9%`), `16 of 29` losing days, avg `+0.98`, ex-best2 `+0.73` (`"about nothing before costs over two years"`).

---

## 4. Trade-Level Forensics

- **Exit Reasons (FeeOnly)**:
  - `TIME (max hold 30 min)`: `45` trades, `71.1%` W, **`+₹133,636.42`** (`+₹2,969.70/t`, fees `+₹12,223.58`) — `35.5%` of total FeeOnly profit comes from time-expiring survivors.
  - Listed `TARGET (+20.1% to +20.3%)`: `30` trades (`13+9+8`), `100%` W, `+₹651,159.12` (`+₹21,705.30/t`).
  - Listed `STOP (-10.0% to -11.2%)`: `120` trades, `0%` W, `-₹1,412,219.06` (`-₹11,768.49/t`). Negative slippage pushes average stops toward `-11.8k`, eroding the nominal `2:1` reward-to-risk ratio.
- **Regimes (`results_shadow_regimes.csv`, Depth-Modeled `Base ₹` = `+₹183,656.98`)**:
  - Profitable: `COMPRESSION` (`57t`, `26W/31L`, `+₹123,965.74`, ex-best `+₹98,688.17`, strict `+₹55,934.97`, `7` `≥20%`) and `UNCERTAIN` (`55t`, `26W/29L`, `+₹95,971.03`, ex-best `+₹55,560.79`, strict `+₹42,592.89`, `5` `≥20%`).
  - Bleeders: `DIRECTIONAL` (`117t` = `36.3%` of book, `48W/69L`, `-₹13,356.07`, ex-best **`-₹124,974.65`**, strict **`-₹77,233.10`**), `BREAKOUT` (`16t`, `3W/13L`, `-₹68,886.61`, strict `-₹28,051.85`), `RANGE` (`43t`, `15W/28L`, `-₹39,835.81`, ex-best `-₹78,149.01`). `WARMING` (`+₹27,331.16`, ex-best `-₹23,747.03`) and `EXHAUSTION` (`+₹58,467.54`, ex-best `-₹19,641.89`) rely on single-day outliers.
- **CE vs PE**: `CE` `146t`, `45%` W, `+₹220,620.59` (`+₹1,511/t`); `PE` `176t`, `40%` W, `+₹155,357.04` (`+₹883/t`).
- **Monthly Drift**: `2026-10` `58t`, `43%` W, `+₹24,031.62` (fees `+₹16,456.88`); `2026-11` `128t`, `47%` W, **`+₹421,961.79`** (fees `+₹40,227.21`); `2026-12` `136t`, `38%` W, **`-₹70,015.78`** (fees `+₹43,122.03`, negative even before fees!).
- **Entry IST (Jagged — High Overfit Warning)**: `09:15-09:44` (`43t`, `53%` W, `+₹170,058.41`), `09:45-10:29` (`46t`, `30%` W, `-₹101,137.75`), `10:30-11:59` (`83t`, `41%` W, `+₹83,113.00`), `12:00-13:59` (`102t`, `47%` W, `+₹314,195.23`), `14:00-14:59` (`48t`, `35%` W, `-₹90,251.26`). Blocking `09:45-10:29` or `14:00-14:59` via clock cutoffs would be pure hindsight curve-fitting.
- **Hold Duration (Structural Finding)**: `<30s` (`5t`, `20%` W, `-₹12,773.70`) + `30-119s` (`78t`, `27%` W, `-₹214,456.17`) = **`83` trades losing `-₹227,229.87`** (`25.8%` of trades). Trades surviving `≥120s` (`239t`: `120-599s` `+₹218,283.33`, `600-1799s` `+₹251,287.75`, `>=1800s` `+₹133,636.42`) earn **`+₹603,207.50`** (`+₹2,524/t`).
- **Top 5 Winners / Losers**: Concentrated heavily on `2026-11-17` (3 winners `+₹50,764.39`, `+₹45,508.13`, `+₹44,741.09`; 2 losers `-₹29,560.27`, `-₹29,546.96`), `2026-11-09` (`+₹53,109.74` / `-₹35,803.21`), and `2026-12-01` (`+₹46,674.19` / `-₹32,982.21`, `-₹29,650.36`). Worst losers gapped `-10.6%` to `-12.3%`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `131` Dec trades (`18` active days), **`79` trades (`60.3%`)** achieved `peak_pts > 0` before closing negative:
- **`40` (`30.5%`)** reached `≥+5%` peak before reversing to a loss.
- **`16` (`12.2%`)** reached `≥+10%` peak before reversing to a loss.
- **`9` (`6.9%`)** reached `≥+15%` peak before reversing to a loss.
- **`5` Dec days** flipped from positive closed balance to negative close (e.g., `2026-12-17`: peak `+₹19,578.00` → close `-₹16,292.25`; `2026-12-23`: peak `+₹18,226.00` → close `-₹1,985.75`; `2026-12-22`: peak `+₹65,575.25` across 26 trades → close `+₹3,006.25` gross, negative after fees). On `2026-12-28`, Trade 1 hit `TARGET (+20.6%)` (`+₹19,422.00`), then Trade 2 stopped `-10.7%` in `65s` (`-₹12,324.00`), erasing `63.5%` of the gain.

**Autopsy**: A rigid `+20% / -10%` bracket forces a trade reaching `+15%`–`+19.9%` to absorb a full `-25%`–`-30%` adverse reversal before exiting at `-10%`. Zero trailing or breakeven protection guarantees massive giveback in mean-reverting December sessions.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Doc 207/210 selected **`NONE — no candidate qualified`**:

| Rule | All Δ ₹ (ExBest) | Early Δ ₹ (ExBest) | Later Δ ₹ (ExBest) | Strict Δ ₹ | Lost/Add ≥20% (All/Early/Later) | Verdict |
|---|---:|---:|---:|---:|---|---|
| `failed_followthrough` | `+22,050.11` (`+5,763.94`) | `+39,005.53` (`+22,719.36`) | `-16,955.42` (`-31,300.24`) | `+6,981.70` | `1/1`, `0/0`, `1/1` | **Fail** (hurts Later & CashPath) |
| `failed_thrust` | `+97,129.19` (`+39,161.81`) | `+7,377.08` (`-43,696.79`) | `+89,752.11` (`+31,784.73`) | `+60,153.43` | `5/1`, `3/0`, `2/1` | **Fail** (Early ExBest `-₹43.7k`, kills 5 runners) |
| `premium_refusal` | `-8,650.88` (`-20,707.46`) | `-20,707.46` (`-20,707.46`) | `+12,056.58` (`+0.00`) | `+12,056.58` | `0/0` | **Fail** (only 2 trades, net negative) |
| `spread_toll` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `0/0` | **Inert** |
| `trend_conflict` | `+108,169.50` (`+84,582.08`) | `+22,155.17` (`+1,226.72`) | `+86,014.33` (`+62,426.91`) | `+64,138.30` | `2/0`, `2/0`, `0/0` | **Best Filter, Still Unqualified** (Later still `-₹17.3k`; kills 2 Early runners) |
| `unconfirmed_recovery` | `+22,841.37` (`-10,086.10`) | `-84,640.75` (`-115,737.79`) | `+107,482.12` (`+74,554.65`) | `+103,291.40` | `3/1`, `3/0`, `0/1` | **Fail** (destroys Early `-₹84.6k`) |

`trend_conflict` is the sole rule improving both halves (`+₹22.2k` Early, `+₹86.0k` Later, Stress Δ `+₹136.6k`, avoiding `40` losers vs `24` winners), yet even it leaves Later 23d negative (`-₹17,329.71`) and clips `2` Early `≥20%` runners.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day)**: `conductor` `+₹4,868.36` (acct), `futures_only` `+₹3,091.18`, `random_entry` `-₹3,867.07`. `edge_bracket_only` depth-modeled `Base ₹` (`+₹4,081.27/day`) **trails `conductor` by `-₹787.09/day`** despite higher FeeOnly numbers (`+₹8,355.06/day`). Daily Pearson correlation: `0.245` (`conductor`), `-0.096` (`futures_only`), `-0.052` (`random_entry`).
- **Clone Overlap**: Shares `65.5%–72.1%` exact `(day, int_sec, key)` entries with `lvl_trail` (**72.1%**, `272/322`), `lvl_trail_be` (**72.0%**, `273/322`), `spot_dual_rg` (**67.9%**), `spot_dual_lvl` (**67.6%**), `t28_st20` (**66.8%**), and `spot_dual` (**65.5%**).
- **Overfitting Risk: HIGH** — Driven by Nov 2026 (`+₹422k`) and 2 outlier days, negative OOS Later 23d (`-₹103.3k`), and near-zero 2-year pre-cost edge (Doc 192).

---

## 8. Ranked Concrete Improvement Proposals

1. **Replace Static `+20%/-10%` Bracket with Smoothed Breakeven Ratchet + Uncapped Gain-Trail (Fixes 79 Dec Peak-to-Loss Reversals)**
   - *Mechanism*: Port `_hard_stop_gain_trail` (`paper.py:934`) into `_premium_book_exit`: once `gt_smooth_s = 15–20s` average gain hits `+10.0%` (`16` Dec reversals), raise stop from `-10%` to `+1.5%` (covering `~₹310/trade` fees + spread); once smoothed gain hits `+15.0%` (`9` Dec reversals), engage `gt_keep = 0.65` trailing floor and remove/raise the `+20%` cap (e.g., `+35%`).
   - *Benefit*: Directly rescues the `16` `≥+10%` and `40` `≥+5%` peak-to-loss reversals without relying on `touch` fills.
   - *Runner Risk*: **LOW-MEDIUM** — smoothing over `15–20s` avoids 1s noise exits while uncapping `+20%` adds tail runners.
   - *Execution Realism*: Evaluate trigger on executable bid-depth (`sweep`), with `+1.5%` floor covering round-trip charges.

2. **Enforce `trend_conflict` Entry Gate (Eliminates Counter-Trend Bleed)**
   - *Mechanism*: Apply the Doc 207 `trend_conflict` filter to dual entries before bracket submission.
   - *Benefit*: Tested across 45d (`+₹108,169.50` depth-modeled, `+₹22,155.17` Early, `+₹86,014.33` Later, `-64` trades saving `~₹19.8k` fees), targeting `DIRECTIONAL` (`-₹13.4k`, ex-best `-₹125.0k`) and `<120s` stop-outs (`-₹227.2k`).
   - *Runner Risk*: **MODERATE** — clipped `2` Early `≥20%` runners; must pair with Proposal 1's uncapped trail.
   - *Execution Realism*: Reduces turnover by `19.9%`, lowering depth slippage exposure.

3. **Restore Gamma-vs-Theta Rent Gate + Conservative Early Stall Exit (Fixes `-₹227.2k` Sub-120s Sink)**
   - *Mechanism*: Re-enable `buyer edge: gamma pays >= gmin x theta rent` (`paper.py:885–889`) and add a conservative stall exit (`ts_min_s = 240s`, `ts_best < +1.0%` AND current `r <= -3.0%`).
   - *Benefit*: Blocks low-velocity entries in `DIRECTIONAL`/`BREAKOUT` that stop out in `30–119s` (`27%` W, `-₹214,456.17`), cutting losses at `-3%` instead of `-10%` to `-12.3%`.
   - *Runner Risk*: **MEDIUM-HIGH** if `ts_min_s` is set too tight (since `120–1799s` holds earn `+₹469.6k`); requires `240s` buffer + negative-drift condition.
   - *Execution Realism*: Stall exits cross the spread, so net gain must exceed `sweep` slippage vs waiting for `-10%` stop.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation: `RETIRE_CANDIDATE`**. Retire `edge_bracket_only` from live capital immediately; keep zero capital on it given `-₹103,344.04` depth-modeled Later-23d loss, `72.1%` clone overlap with `lvl_trail`, and zero 2-year pre-cost edge.
- **Pre-Registered OOS Test (only if testing Proposal 1 + Proposal 2 jointly in shadow)**:
  - **Sample**: `≥40` consecutive forward trading days (`≥200` closed trades) evaluated strictly on **full-quantity depth-modeled `sweep` net after fees** (zero `touch` or `fee_only` scoring).
  - **Acceptance Bar**: (1) Depth-modeled net/day `>+₹5,500` (beating `conductor`'s `+₹4,868.36/day` by `>+13%`); (2) Profit Factor `≥1.30` and positive median day (`>₹0`); (3) Peak-to-loss reversals (`peak ≥+10%` closing `<0`) reduced by `≥60%` (from `12.2%` to `<5%`); (4) Positive ex-best-2-days net in both halves (`20d` / `20d`).
  - **Kill Criteria**: Terminate permanently if after `20` forward days depth-modeled net is `≤₹0`, Max DD exceeds `-₹75,000`, or `≥20%` runner count falls below baseline without net-after-fee improvement.
