<!-- Agent 039 | target=conductor_g4 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:32:15 IST -->

# Independent Research Audit — `conductor_g4` (`original_book`, Agent #039)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE`** (Confidence: `HIGH` · Overfitting Risk: `HIGH`).  
`conductor_g4` confirms the prior Doc 192 §9 `Retire: safe now` label. While its 45-day headline net P&L looks strong (`+₹545,471.61`), **100%+ of that profit was earned in the first 22 days** (`+₹645,043.98` through 20 Nov) before collapsing to **`-₹99,572.37`** in the later 23 days (`≥23 Nov`) and **`-₹98,216.80`** in December. Under `Strict whole`-lot accounting excluding the top 2 outlier days, P&L flips deeply negative (**`-₹141,764.33`**) against a **`-₹215,372.05`** maximum drawdown.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (after fees)** | `+₹545,471.61` | `+₹645,043.98` | `-₹99,572.37` | `-₹48,818.79` | `+₹182,623.44` |
| **Gross P&L** | `+₹635,479.00` | `+₹691,515.50` | `-₹56,036.50` | `-₹43,371.25` | `+₹242,368.75` |
| **Fees** | `+₹90,007.39` | `+₹46,471.52` | `+₹43,535.87` | `+₹5,447.54` | `+₹59,745.31` |
| **Avg / Median Day** | `+₹12,121.59` / `+₹7,045.57` | `+₹29,320.18` / `+₹8,975.28` | `-₹4,329.23` / `+₹4,692.16` | `-₹12,204.70` / `-₹4,435.87` | `+₹5,706.98` / `+₹2,900.07` |
| **Ex-Best-2 Net** | `+₹221,083.84` | `+₹320,656.21` | `-₹181,338.96` | `-₹90,879.95` | `-₹141,764.33` |
| **Max Drawdown** | `-₹215,372.05` | `-₹27,524.12` | `-₹215,372.05` | `-₹90,879.95` | `-₹215,372.05` |
| **Closes (W/L/F, Loss%)** | `293 (160/133/0, 45.4%)` | `132 (83/49/0, 37.1%)` | `161 (77/84/0, 52.2%)` | `29 (12/17/0, 58.6%)` | `210 (106/104/0, 49.5%)` |
| **≥20% Runners** | `28` | `14` | `14` | `2` | `20` |
| **G/R/Idle Days** | `27/16/2` | `15/7/0` | `12/9/2` | `2/2/0` | `17/14/1` |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Code Verification (`apex/engine/conductor.py`)**: `GUARDS = {"g1": "R-023", "g2": "R-024", "g3": "R-025", "g4": "R-026"}` (`L1416`). In `AdaptiveConductor.__init__` (`L1775`), shadow guard policies freeze `activation_decisions=[]` as of `2026-11-17`. In `AdaptiveConductor.admit` (`L1915-1919`), when `self.policy in GUARDS`, the guard applies **exclusively to Tier-1 (main family) books** (`if tier_of(m) != 1: return None`): it builds `w = dict(pe.get("weather_trig") or {}, **rules.derived(pe.get("weather_trig")))` and returns `rules.check_rule("R-026", w, ctx, None)`.
- **Structural Side-Effect**: Returning directly inside `if self.policy in GUARDS:` bypasses the trailing `whipsaw pause` check (`L1938-1944`), leaving `conductor_g4` without anti-whipsaw throttling after consecutive opposite-side losses.
- **Hypothesis & Prior Baseline**: The unverified hypothesis sought to separate stationary bids with fresh two-sided depth from "stale quietness" (an old quote), predicting reduced immediate spread losses. However, Doc 192 §9's 30-session sweep (`12 Nov–24 Dec`) already found `101 of 168` losses, `13 of 22` losing days, avg `+0.35`, ex-best-2 `-0.65` (*"Quiet-premium rule leans the right way, not beyond luck"*), and Doc 207/210's `failed_thrust` rule failed later checks.

---

## 3. 45-Day Replay Stability

- **Extreme Temporal Decay**: Net P&L swung by **`-₹744,616.35`** between Early 22d (`+₹645,043.98`, 37.1% loss rate, `-₹27.5k` DD) and Later 23d (`-₹99,572.37`, 52.2% loss rate, `-₹215.4k` DD). In 21–24 Dec, loss rate spiked to `58.6%` (`-₹12,204.70/day`).
- **Outlier & Capital-Sizing Fragility**: Just two days contributed `₹324,387.77` (`59.5%` of 45d net profit), anchored by `2026-11-17` (`+₹212,308.72`). Under `Strict whole`-lot sizing (`32d`), Ex-best-2 collapses to `-₹141,764.33`, meaning the strategy has negative whole-lot expectancy outside two tail days.
- **Fees & Fill-Basis Illusion**: Total fees consumed `₹90,007.39` (`14.16%` of gross), escalating as turnover rose (`₹43,535.87` fees against `-₹56,036.50` gross loss in Later 23d). Across 293 valid fills (`0` stale exits, `0` gap trades; defective 19 Oct `+₹195,042.50` excluded), fill modes were `sweep/sweep`: `126` (`43.0%`), `sweep/touch`: `66`, `touch/sweep`: `50`, `touch/touch`: `51` (`167/293 = 57.0%` reliant on at least one `touch` fill). As `sweep` share jumped in 21–24 Dec (`21` sweep vs `8` touch legs), net P&L collapsed to `-₹48,818.79`.

---

## 4. Trade-Level Forensics

- **Exit Reasons**: Losses are dominated by `COUNCIL SL` (`53t`, `0.0%W`, **`-₹978,387.61`**, `-₹18,460.14/trade`), `STOP (premium -10.2%/-10.3%)` (`7t`, `0.0%W`, `-₹68,330.45`), and `COUNCIL FWD_TRAIL` (`53t`, `26.4%W`, `-₹39,739.34`). Profits concentrate in `COUNCIL TP` (`10t`, `100%W`, `+₹596,378.05`), `COUNCIL TIME` (`12t`, `100%W`, `+₹337,198.92`), `COUNCIL BE_LOCK` (`54t`, `98.1%W`, `+₹204,583.94`), `COUNCIL STALL_LOCK` (`23t`, `100%W`, `+₹146,998.28`), and `TARGET (+20.1%/+20.2%)` (`8t`, `100%W`, `+₹146,431.54`).
- **Regime Paradox**: Only `DIRECTIONAL` (`90t`, `+₹325,480.14`; strict `+₹230,441.79`) and `WARMING` (`39t`, `+₹234,077.01`; strict `+₹76,203.23`) show durable edge. Tellingly, `COMPRESSION` — the exact regime a premium-quietness rule should master — earned `+₹107,869.97` only via outliers (ex-best `+₹11,285.70`) and lost **`-₹42,329.44`** under `Strict whole`. `UNCERTAIN` (`-₹86,696.73`), `BREAKOUT` (`-₹80,505.65`), and `EXHAUSTION` (`-₹16,006.90`) combined for `76` trades losing **`-₹183,209.28`**.
- **CE/PE & Monthly Drift**: `CE` (`134t`, `60%W`, `+₹335,122.87`) beat `PE` (`159t`, `50%W`, `+₹210,348.74`). Monthly performance deteriorated sharply alongside rising trade count: `2026-10` `55t` (`60%W`, `+₹277,728.75`), `2026-11` `114t` (`59%W`, `+₹365,959.66`), `2026-12` `124t` (`48%W`, **`-₹98,216.80`**, fees `₹34,581.80`).
- **IST Time-of-Day & Hold Duration**: Gains came in `09:15–09:44` (`61t`, `62%W`, `+₹291,981.14`), `10:30–11:59` (`58t`, `59%W`, `+₹91,916.07`), and `12:00–13:59` (`74t`, `59%W`, `+₹416,969.21`), while `09:45–10:29` (`69t`, `42%W`, `-₹48,067.23`) and `14:00–14:59` (`31t`, `48%W`, `-₹207,327.58`) bled heavily — though banning clock windows risks overfitting unless tied to late-day gamma/stale-quote structure. Structurally, **hold duration exposes the true failure mode**: `<30s` (`6t`, `-₹35,308.12`) and `30–119s` (`51t`, **`22%W`**, **`-₹469,835.51`**) lost **`-₹505,143.63`** across 57 trades, `120–599s` (`142t`, `+₹575.31`) churned dead-even, while `600–1799s` (`79t`, `73%W`, `+₹883,443.50`) and `≥1800s` (`15t`, `87%W`, `+₹166,596.43`) generated `+₹1,050,039.93`.
- **Top 5 Winners (`+₹417,980.86`, 76.6% of total net)** vs **Top 5 Losers (`-₹233,976.95`)**: Winners were `2026-10-27 22700CE` (`686s`, `COUNCIL TP`, `+₹92,933.46`), `2026-10-21 23000PE` (`4514s`, `COUNCIL FWD_TRAIL`, `+₹85,557.83`), and three `2026-11-17` runners (`25450PE` `+₹82,162.68`, `25400CE` `+₹82,126.26`, `25350CE` `+₹75,200.63`). Losers were all `COUNCIL SL`, led by `2026-11-17 25450CE` (`390s`, `-₹68,247.53`) and four rapid `<85s` wipeouts (`2026-10-27 22750PE` `32s` `-₹44,414.85`; `2026-12-01 25900PE` `81s` `-₹40,999.35`; `2026-10-27 22650PE` `17s` `-₹40,284.69`; `2026-10-27 22700CE` `75s` `-₹40,030.53`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `105` December live paper trades (`17` active days), **`52` trades (`49.5%`) reached `peak_pts > 0` before closing negative**, including **`24` peaking `≥+5%`**, **`6` peaking `≥+10%`**, and **`3` peaking `≥+15%`**. **`6` of `17` active days (`35.3%`)** went green intraday (`closed balance > 0`) before ending negative — e.g., `2026-12-18` (`+₹1,521.00` peak → `-₹4,878.25` gross) and `2026-12-23` (`+₹8,273.40` peak → `-₹5,547.41` net), while `2026-12-22` churned 19 trades to `-₹63,355.50` gross (`-₹74,962.64` net replay) and `2026-12-24` gave back `+₹20,810.44` peak to `+₹8,382.36` net.

The `2026-12-28` tape (`+₹17,191.11` net across 4 closes) pinpoints the mechanism:
1. `25300 PE` peaked `+12.80 pts (+10.4%)` before stalling to `+₹221.98` (`COUNCIL BE_LOCK`).
2. `25250 PE` peaked `+6.00 pts (+5.9%)` before reversing `-17.95 pts` into `COUNCIL SL` (`-₹22,062.04`).
3. Only `25250 CE` (`+40.5%` peak) triggered `LOCK` because arming sits at **`+18%`** (`10:43:37`), exiting `+₹22,998.89` (`10.1%` off peak).  
Trades peaking between `+5%` and `+17.9%` sit in an unprotected dead zone where `COUNCIL FWD_TRAIL` (`26.4%W`) and unthrottled re-entries convert green excursions into full `COUNCIL SL` losses.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

| Rule | All 45d Δ ₹ | Early 22d Δ ₹ | Later 23d Δ ₹ | Strict 32d Δ ₹ | Lost/Add ≥20% | AvoidedL / RefusedW (All) |
|---|---:|---:|---:|---:|---|---|
| `failed_followthrough` | `-95,185.84` | `-125,623.70` | `+30,437.86` | `-44,528.17` | `1/0` | `0/0` (cash-path `-103k`) |
| `failed_thrust` | `-9,575.20` | `+9,045.42` | **`-18,620.62`** | `-1,406.03` | `0/0` | `6/8` (`3/6` later) |
| `premium_refusal` | `-18,801.32` | `-18,801.32` | `+0.00` | `+0.00` | `0/0` | `0/1` |
| `spread_toll` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `0/0` | `0/0` |
| `trend_conflict` | `-37,222.95` | `+1,141.45` | **`-38,364.40`** | `-35,550.42` | `1/0` | `10/18` |
| `unconfirmed_recovery` | `-159,534.14` | `-118,586.64` | `-40,947.50` | `-68,290.14` | `2/0` | `19/30` |

**Result**: **Zero** rules improved both early and later halves. `failed_thrust` (Doc 207/210 pick) gained `+₹9,045.42` in Early 22d but lost `-₹18,620.62` in Later 23d (`Direct -₹22,068.22`, `ExBest -₹28,236.00`, blocking 6 winners vs 3 losers). `spread_toll` was inert (`+0.00`), and `unconfirmed_recovery` destroyed `-₹159.5k` and 2 `≥20%` runners.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Vs Controls (45d avg/day)**: `conductor_g4` (`+₹12,121.59`) beats `conductor` (`+₹4,868.36`, diff `+₹7,253.23`), `futures_only` (`+₹3,091.18`, diff `+₹9,030.41`), and `random_entry` (`-₹3,867.07`, diff `+₹15,988.66`) on the full 45d mean, **but loses to all three benchmarks in Later 23d (`-₹4,329.23/day`)**.
- **Clone Overlap**: Daily Pearson correlation is `0.339` vs `conductor`, `0.076` vs `futures_only`, `-0.148` vs `random_entry`. Exact-entry `(day, int_sec, key)` Jaccard overlap is **`65.8%`** (`285/293` vs `425`) against `conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, and `conductor_alt`, and `63.8%` (`285/293` vs `439`) against `conductor_f8`. `97.3%` of `conductor_g4`'s trades are shared base-pool entries.
- **Overfitting Risk: `HIGH`** — driven by the `+₹645k → -₹100k` split, `59.5%` reliance on 2 days, `-₹141.8k` Strict Ex-best-2, `57.0%` touch-fill dependency, and total failure of all 6 isolated rule tests out-of-sample.

---

## 8. Ranked Concrete Improvement Proposals

1. **Rank 1 — R-026 Quote-Freshness & Sweep-Depth Gate (Testing the Core Hypothesis)**  
   - *Mechanism*: Modify `R-026` (`conductor.py:1919` → `rules.check_rule`) to require live quote age `≤ 1,000 ms` and two-sided sweepable book depth `≥ 2×` order quantity alongside quietness, evaluated strictly on `sweep/sweep` fills.  
   - *Expected Benefit*: Targets the `-₹505,143.63` bleed in `<120s` trades (`57t`, `22%W` in `30–119s`) caused by stale-quote adverse selection.  
   - *Runner Risk & Realism*: Moderate runner risk (true compression can briefly show thin depth); eliminates the `57%` touch-fill bias and trims `₹90,007.39` fee drag.
2. **Rank 2 — Sub-18% Two-Stage MFE Floor & `COUNCIL FWD_TRAIL` Reform**  
   - *Mechanism*: Insert an intermediate floor between `+8%` and the `+18%` `LOCK` trigger (at `+10%` `sweep`-bid MFE, move stop to `+1%` net of fees; at `+15%`, move to `+6%`), and tighten `COUNCIL FWD_TRAIL` giveback once MFE `≥ +8%`.  
   - *Expected Benefit*: Attacks the `52/105` December peak-to-loss reversals (`24` at `≥+5%`, `6` at `≥+10%`) and `COUNCIL FWD_TRAIL` net loss (`-₹39,739.34`, `26.4%W`).  
   - *Runner Risk & Realism*: Moderate-to-High (`8–10%` normal option pullbacks could clip some of the `28` `≥20%` runners); uses `sweep` bid triggers with zero extra entry fees.
3. **Rank 3 — Restore Whipsaw Pause & Block `BREAKOUT`/`EXHAUSTION`/`UNCERTAIN` Regimes**  
   - *Mechanism*: Remove the `whipsaw pause` bypass for `GUARDS` (`conductor.py:1915-1944`), block Tier-1 R-026 entries during `BREAKOUT`, `EXHAUSTION`, or `UNCERTAIN` regimes (structural volatility-expansion filter, no IST clock walls), and add a daily `-₹25,000` realized+MTM circuit breaker.  
   - *Expected Benefit*: Eliminates `-₹183,209.28` from the 76 toxic-regime trades and prevents 19-trade blowups (`2026-12-22`, `-₹74,962.64`) and the 6 green-to-red December days.  
   - *Runner Risk & Realism*: Low (`BREAKOUT`+`EXHAUSTION`+`UNCERTAIN` held only `5/28` runners vs `12/28` in `DIRECTIONAL`+`WARMING`); cuts ~25% of losing fee turnover (`~₹22k+`).

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation**: **`RETIRE_CANDIDATE`** — retire `conductor_g4` from live/promotion consideration immediately. Do not deploy unless rebuilt under Proposals 1–3 and verified in a pre-registered prospective test:
- **Sample**: `≥ 30` consecutive live/paper sessions (`≥ 120` trades), `Strict whole`-lot sizing, **`sweep/sweep` fills only**.
- **Acceptance Bar**: After-fee expectancy `> +₹2,500/day` and `> +₹500/trade`; `Ex-best-2 > +₹75,000`; `<120s` `COUNCIL SL` bleed cut `≥ 50%`; peak-to-loss reversals on `≥+5%` MFE `< 10%`; `≥20%` runner capture `≥ 8%`; Max DD `< 50%` of 30d net (`< ₹75,000`).
- **Hard Kill Criteria**: 15-day rolling `Strict whole` `sweep/sweep` net `< -₹35,000`, 30-day `Ex-best-2 ≤ ₹0`, any single-day loss `> ₹40,000`, or `<120s` SL frequency `> 15%`.
