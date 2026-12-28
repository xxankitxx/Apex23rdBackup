<!-- Agent 045 | target=conductor_pl | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:32:23 IST -->

# Independent Research Audit — `conductor_pl` (`original_book`, Agent #045)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` | Overfitting Risk: `HIGH`)**

`conductor_pl` fails every durability and portfolio-value test. It is a **90.5% exact-entry clone** of `conductor` (`r = 0.948`) whose sole rule (`pair_late`) **destroys `-₹387.92/day`** relative to parent `conductor`, while suffering a severe out-of-sample regime collapse (`+₹228,124.80` in Early 22d vs `-₹26,504.92` in Later 23d and `-₹121,026.98` in December). On strict whole-lot execution (`32d`), removing the top 2 days leaves **`-₹8,752.34`**, with a **`-₹125,136.29` max drawdown** on a `₹1,00,000` daily capital reset. Furthermore, `71.6%` (`111/155`) of round-trip trades depend on `touch` fills on at least one leg, and Doc 207/210 found **`NONE — no candidate qualified`** across all six isolated entry-rule tests.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | **+201,619.88** | +228,124.80 | **-26,504.92** | -21,553.23 | +89,088.09 |
| **Gross P&L (₹)** | +244,656.75 | +250,484.00 | -5,827.25 | -16,877.25 | +118,722.50 |
| **Fees (₹)** | +43,036.87 | +22,359.20 | +20,677.67 | +4,675.98 | +29,634.41 |
| **Avg / Day (₹)** | +4,480.44 | +10,369.31 | -1,152.39 | -5,388.31 | +2,784.00 |
| **Median / Day (₹)** | +1,899.95 | +5,997.17 | +0.00 | -2,849.16 | +936.59 |
| **G / R / Idle Days** | 26 / 16 / 3 | 16 / 6 / 0 | 10 / 10 / 3 | 1 / 2 / 1 | 17 / 12 / 3 |
| **Ex-Best-2 Days (₹)** | +79,133.96 | +105,638.88 | **-85,856.69** | -37,614.83 | **-8,752.34** |
| **Max Drawdown (₹)** | **-137,854.32** | -18,888.62 | -137,854.32 | -37,614.83 | -125,136.29 |
| **Closes (W/L/F, Loss%)** | 155 (75/80/0, 51.6%) | 79 (43/36/0, 45.6%) | 76 (32/44/0, 57.9%) | 17 (6/11/0, 64.7%) | 108 (50/58/0, 53.7%) |
| **≥20% Runners** | 10 | 7 | 3 | 1 | 7 |
| **Sweep / Touch** | 44 / 164 | 19 / 89 | 25 / 75 | 7 / 13 | 34 / 109 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Code inspection of `apex/engine/conductor.py` (lines 2005–2115) confirms `conductor_pl` runs the `Conductor` paired-account architecture (`self.policy == "pl"`) with a single entry gate:
- **`admit` → `pair_late(book, key, index_move(ctx))`**: Only intercepts signals where `book == PAIR_LATE_SRC` (`"spot_orb45"`). The paired pullback book is untouched.
- **`index_move(ctx)`** (lines 2090–2103): Computes `round(100.0 * (sp / op - 1.0), 3)` from the exchange's own index open (`ctx["_m"].snap["open"][i]`) and current spot `ctx.get("spot")`.
- **`pair_late`** (lines 2106–2114): Computes directional extension `way = move if side == "CE" else -move`. If `way >= config.PAIR_LATE_PCT` (`0.5%`), it declines the `spot_orb45` entry (`"late: Nifty is already ... % from its open in this direction"`).
- **Exits (`_follow`, lines 2028–2047)**: Uses `"source"` exit plan (delegates entirely to `super()._follow`), unlike `conductor_pp` (`"premium"`) or `conductor_pf` (`_own_exit` floor).

**Hypothesis Tested & Outcome**: Blocking `spot_orb45` entries once Nifty has already moved ≥`0.5%` from open was supposed to filter out exhausted breakouts. Instead, relative to `conductor` (`167` entries, `+₹4,868.36/day`), `conductor_pl` (`155` entries, `+₹4,480.44/day`) drops 14 entries (net 12 after 2 cash-path shifts) and **loses `-₹387.92/day`** (`-₹17,456.40` over 45d). A fixed `0.5%` open-distance cutoff ignores opening-range width and underlying volatility, cutting productive early trend days while admitting mid-morning churn.

---

## 3. 45-Day Replay Stability

- **Extreme Early vs. Later Collapse**: All cumulative profits occurred by `2026-11-20` (`+₹228,124.80`, `16G/6R`, Max DD `-₹18,888.62`, `45.6%` loss rate, `7` runners `≥20%`). From `2026-11-23` onward (`23d`), net P&L fell to **`-₹26,504.92`** (`-₹1,152.39/day`, `57.9%` loss rate, Max DD **`-₹137,854.32`**). During `21–24 Dec`, it lost `-₹21,553.23` (`64.7%` loss rate).
- **Outlier Fragility (Ex-Best-2)**: Across 45d, the top 2 days (`2026-11-20` `+₹65,473.86` and one other Early day) generated `+₹122,485.92` (`60.8%` of total net). In Later 23d, ex-best-2 collapses to **`-₹85,856.69`**. Under **Strict whole-lot** execution (`32d`), net drops to `+₹89,088.09` and **ex-best-2 is `-₹8,752.34`**—meaning 109.8% of strict net came from 2 outlier days.
- **Fees & Fill-Basis Realism**: Total fees (`+₹43,036.87`, `~₹277.66/close`) consume `17.6%` of gross (`+₹244,656.75`). In Later 23d, gross is already negative (`-₹5,827.25`), and fees (`+₹20,677.67`) amplify the loss 4.5x. Execution realism is weak: fill-basis counts across 155 trades are **`sweep/sweep: 44` (`28.4%`)**, `touch/touch: 53` (`34.2%`), `touch/sweep: 39` (`25.2%`), and `sweep/touch: 19` (`12.3%`). Only 28.4% of round trips cleared genuine sweep depth on both legs. (`0` stale exits, `0` gap trades; excluded defective `2026-10-19`: `+₹13,876.51`, 3 closes).

---

## 4. Trade-Level Forensics (45d Non-Defect Valid Fills)

- **Exit Reasons** (top 12 listed buckets = `93/155` closes; remaining `62` sit in `BOOK`/`LOCK`/smaller buckets):
  - `TIME (max hold 30 min)`: `35t`, `68.6%` W, **`+₹91,004.82`** (`+₹2,600.14`/trade).
  - Listed `TARGET (+20.0% to +20.4%)`: `18t`, `100%` W, **`+₹325,803.95`** (`~+₹18,100`/trade).
  - Listed `STOP (-10.0% to -10.5%, incl. hard stop)`: `40t`, `0%` W, **`-₹406,634.70`** (`~-₹10,166`/trade). Average stop loss (`-10.2%` + fees) exceeds half the average `+20%` target, yielding only `1.78:1` net R:R.
- **Regimes (`results_shadow_regimes.csv`)**: Edge is hyper-concentrated in `COMPRESSION` (`31t`, `17W/14L`, `+₹150,588.68`, strict `+₹109,633.93`) and `UNCERTAIN` (`21t`, `14W/7L`, `+₹117,395.12`, strict `+₹72,981.52`). Those two regimes (`52t`, 33.5% of volume) produced `+₹267,983.80` (`132.9%` of 45d net). Meanwhile, `DIRECTIONAL` (`62t`, 40% of volume) lost **`-₹43,178.65`** (ex-best `-₹67,836.26`, strict `-₹30,999.74`), `RANGE` lost `-₹24,413.93`, `BREAKOUT` lost `-₹19,887.00`, `EXHAUSTION` lost `-₹9,910.68`, and `WARMING` (`+₹31,013.37`) turns negative ex-best (`-₹6,743.79`) and strict (`-₹15,173.39`). Ironically, a directional opening-range policy bleeds hardest in `DIRECTIONAL` and `BREAKOUT`.
- **CE vs. PE & Monthly Drift**: `CE` (`70t`, `53%W`) generated **`+₹221,157.22`**, while `PE` (`85t`, `45%W`) **lost `-₹19,537.34`**. Monthly drift is catastrophic: `2026-10` `+₹101,959.36` (`41t`, `51%W`), `2026-11` `+₹220,687.50` (`54t`, `61%W`), **`2026-12` `-₹121,026.98`** (`60t`, `35%W`, fees `+₹16,068.23`).
- **Entry IST & Hold Duration**: `09:15-09:44` (`41t`, `54%W`, `+₹150,644.34`), `12:00-13:59` (`30t`, `63%W`, `+₹105,214.48`), and `14:00-14:59` (`12t`, `58%W`, `+₹17,776.49`) made money, whereas `09:45-11:59` (`72t`, `46.5%` of trades) lost **`-₹72,015.43`** (`09:45-10:29`: `-₹44,730.33`, `40%W`; `10:30-11:59`: `-₹27,285.10`, `34%W`). Note: banning `09:45-11:59` via a clock wall is high-overfit risk. By hold duration, `<120s` (`24t`) lost **`-₹101,355.60`** (`25%W`: `<30s` `-₹15,278.49`, `30-119s` `-₹86,077.11`) from instant stop-outs, `120-599s` lost `-₹6,357.72`, and `>=600s` (`86t`) earned `+₹309,333.20` (`60.5%W`).
- **Top 5 Winners / Losers**: Winners: `2026-10-30 22950CE` (`+₹31,569.41`, `BOOK at 23100`), `2026-11-20 25450CE` (`+₹25,277.57`, `TARGET +20.3%`), `2026-10-27 22700CE` (`+₹23,226.37`, `49.0s`, `BOOK at PDH`), `2026-11-20 25400CE` (`+₹22,125.47`, `TARGET +20.2%`), `2026-10-23 22850PE` (`+₹21,187.23`, `TARGET +21.0%`). Losers: `2026-12-08 26050PE` (`-₹15,278.49`, `17.8s`, `STOP -10.4%`), `2026-12-01 25950CE` (`-₹14,944.75`, `STOP -11.3%`), `2026-10-23 22550PE` (`-₹14,529.11`), `2026-10-23 22450CE` (`-₹13,322.76`), `2026-12-24 25400PE` (`-₹13,133.18`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

- **Doc 192 §9 Baseline (12 Nov–24 Dec)**: `0` trades recorded (`no trade yet`).
- **Live Paper (`data/paper/2026-12-*.json`)**: Only `1` active day (`2026-12-28`, `4` closes), finishing `+₹13,870.18` (closed day peak `+₹16,032.28`). `0` Dec days went `>0` then closed `<0`, matching the 45d replay's `surrenderedFromPositivePeak = +0.00`.
- **Peak-to-Loss Trades**: `2` of `4` trades had `peak_pts > 0` before ending negative, **both `<+5%`** (`0` reached `+5%`, `+10%`, or `+15%`):
  - `10:05:26→10:09:23 25300PE`: peaked `+1.85 pts (+1.3%)`, stopped `-10.5%` for `-₹11,473.16`.
  - `10:14:54→10:15:59 25300PE`: peaked `+0.55 pts (+0.5%)`, stopped `-10.7%` for `-₹13,687.83`.
  These are micro-tick noise peaks before immediate 1–4 min stop-outs—not failed profit-protection reversals. The day was rescued by `25350PE` (`+20.6%` target, `+₹16,032.28`) and `25250CE` (`LOCK` after `+40.5%` peak, `+₹22,998.89`). At `n=4`, Dec live paper is statistically uninformative.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Doc 207/210 verdict: **`NONE — no candidate qualified`**. (Shadow base is `+₹201,606.91` vs native `+₹201,619.88`.)
- `spread_toll`: `0` triggers across all cuts (`Δ = +₹0.00`).
- `premium_refusal`: Refused 1 Early winner (`-₹20,707.46`), zero Later/Strict impact.
- `failed_followthrough`: `-₹15,100.29` all, `+₹7,664.36` early (purely cash-path `+₹9,899.32`; Direct `-₹2,234.96`, `0/0` avoided/refused), `-₹22,764.65` later, `-₹19,626.33` strict. Failed both halves.
- `failed_thrust`: `-₹261.03` all, `-₹2,677.79` early, `+₹2,416.76` later, `-₹23,391.15` strict; destroyed `1` `≥20%` runner.
- `unconfirmed_recovery`: `-₹55,164.64` all (`-₹55,141.13` early, `-₹23.51` later, `-₹16,663.60` strict), blocked 33 losers vs 31 winners, killed `1` `≥20%` runner.
- `trend_conflict`: Improved all 4 cuts (**all `+₹35,542.32`**, **early `+₹2,157.76`**, **later `+₹33,384.56`**, **strict `+₹20,320.84`**; Stress Δ `+₹55,093.66`, Direct `+₹39,245.11`; `26` avoided losers vs `18` refused winners). **Disqualified because**: (1) it killed **`1` `≥20%` runner** in Early/Strict (`1/0`), (2) Early `ExBest` was **`-₹11,803.60`** and `Red Δ = +1`, (3) Strict `ExBest` was **`-₹678.64`**, and (4) Later 23d remained weak (`+₹6,866.67` total, heavily negative ex-best-2).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

| Benchmark | 45d Avg/Day (₹) | `conductor_pl` Spread (₹/d) | Daily Pearson `r` | Exact-Entry Jaccard |
|---|---:|---:|---:|---:|
| **`conductor`** | +4,868.36 | **-387.92** | **0.948** | **90.5%** (`153/155` vs `167`) |
| **`futures_only`** | +3,091.18 | +1,389.26 | 0.309 | — |
| **`random_entry`** | -3,867.07 | +8,347.51 | -0.219 | — |

Other high Jaccard clones: `conductor_pf` (`89.5%`), `conductor_pp` (`81.5%`), `apex_edge` (`77.7%`), `edge_gate_trail` (`69.9%`), `edge_gate_only` (`65.7%`). **`conductor_pl` is strictly dominated by `conductor`**: it takes 90.5% of the same entries, tracks `conductor` at `r = 0.948`, and gives back `-₹387.92/day` for zero diversification. **Overfitting risk is `HIGH`**: profitability depends on 2 early outliers (strict ex-best-2 `-₹8,752.34`), Oct–Nov `COMPRESSION`/`UNCERTAIN` regimes, and `CE` bias, while collapsing in December (`-₹121,026.98`). Adding clock cutoffs (`09:45-11:59`) or regime filters would be pure hindsight fitting.

---

## 8. Ranked Concrete Improvement Proposals

If `pair_late` is ever re-tested rather than retired, test these 3 **mechanical** changes independently against **both** `conductor_pl` and parent `conductor`:

1. **OR-Width-Normalized Extension Ratio (`index_move / OR_width`) in `pair_late`**:
   - *Mechanism*: Replace fixed `PAIR_LATE_PCT = 0.5%` in `apex/engine/conductor.py` with a dimensionless extension `way_pts / OR_width_pts >= k` (e.g., `k = 1.0`, testing `0.75–1.25`), separating true over-extension on narrow-OR days from ordinary movement on wide-OR days.
   - *Expected Benefit*: Eliminates the `-₹387.92/day` drag vs `conductor` by stopping premature blocking of early `09:15-09:44` `CE` breakouts on wide-OR days while catching late narrow-OR chases.
   - *Runner Risk*: Medium — wide-OR chases can still stop out; narrow-OR `k` too tight can block `≥20%` runners. Verify net improvement across *both* narrow and wide OR halves.
   - *Execution/Fee Realism*: Must hold on strict whole-lot `sweep/sweep` fills net of `~₹278/close` fees.

2. **Asymmetric Higher-Timeframe / Futures-Lead Alignment Gate (Replacing `trend_conflict`'s Blanket Cut)**:
   - *Mechanism*: Instead of `trend_conflict`'s blanket veto (which killed 1 `≥20%` runner and had negative `ExBest`), gate counter-trend `spot_orb45` **`PE`** entries (`85t`, `45%W`, `-₹19,537.34`) when Nifty futures / VWAP slope is positively aligned, targeting the `-₹43,178.65` `DIRECTIONAL` bleed.
   - *Expected Benefit*: Captures `trend_conflict`'s `+₹33,384.56` Later-23d recovery and avoids ~20–26 counter-trend losers without sacrificing aligned `CE` compression runners.
   - *Runner Risk*: High (`trend_conflict` lost `1` `≥20%` runner); requires `Lost >=20% = 0` and positive `ExBest` in both Early and Later cuts.
   - *Execution/Fee Realism*: Cuts ~30–40 low-expectancy trades, saving ~`₹8,000–11,000` in fees and reducing `PE` touch-fill slippage.

3. **Sweep-Depth Liquidity & Underlying-Hold Micro-Confirmation at Entry**:
   - *Mechanism*: Require visible sweep-depth quote stability (`visible_ask` within spread tolerance and `spot_orb45` breakout holding for 2 consecutive ticks / ~5s) before firing IOC entry, targeting the `24` `<120s` instant stop-outs (`-₹101,355.60`, `25%W`, e.g., `2026-12-08` `17.8s` `-₹15,278.49`). Do **not** tighten the `-10%` premium stop (winners like `2026-12-28 25250CE` dipped `-4.8%` before running `+40.5%`).
   - *Expected Benefit*: Filters instant adverse-selection spikes and mid-morning (`09:45-11:59`) fakeouts mechanically without a clock wall.
   - *Runner Risk*: Low–Medium — could delay fast runners (`2026-10-27 22700CE` won `+₹23,226.37` in `49.0s`), so fast-runner retention must be measured explicitly.
   - *Execution/Fee Realism*: Directly addresses the `71.6%` (`111/155`) touch-fill dependency by enforcing sweep-executable entry quotes.

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Retire `conductor_pl` from live paper and portfolio allocation; keep parent `conductor` as the sole representative of this pair unless a redesigned OR-scaled rule proves genuine incremental alpha.

**Pre-Registered OOS Acceptance Bar (only if re-testing a revised `pl` rule):**
- **Sample Size**: Minimum **45–60 unseen OOS trading days** and **≥100 closed trades** across multiple volatility regimes (must include ≥15 `DIRECTIONAL` and ≥15 `COMPRESSION` days).
- **Primary Metrics (Strict Whole-Lot, Sweep-Only / Realistic Slippage, After Fees)**:
  1. Beat parent `conductor` by **≥+₹750/day** net after fees (reversing the current `-₹387.92/day` deficit) with daily spread `t-stat ≥ 1.5` or Jaccard divergence sufficient to justify a separate book (`<75%` or strict positive delta in both halves).
  2. Positive **Ex-Best-2 Net > ₹0** in both halves (Early and Later) and overall.
  3. **Max Drawdown ≤ 50% of daily capital (`-₹50,000` on `₹1L`)**; `≥20%` runner retention **≥90%** of `conductor`.
- **Hard Kill Criteria**: Immediate retirement if OOS net vs `conductor` is `≤ +₹0/day` over 30 sessions, if strict ex-best-2 turns negative, if `≥2` `≥20%` runners are lost, or if monthly win rate drops `<40%` with `DD > -₹60,000`.
