<!-- Agent 014 | target=ch_break | kind=original_book | cluster=08_fade_thr_controls_misc | verdict=IMPROVE_TEST | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:27:26 IST -->

# Agent 014 Research Report — `ch_break` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `IMPROVE_TEST` (Zero capital allocation; automatic `RETIRE_CANDIDATE` if pre-registered structural tests fail)**  
`ch_break` is a genuinely non-clone (`0` Jaccard overlaps $\ge 25\%$; Pearson correlation `0.050` vs `conductor`), making it structurally worth salvaging *only* if its broken variance/exit mechanics can be repaired. As currently deployed, the apparent 45-day net profit of **+₹115,835.08** is an artifact of **`source_fee_only` optimistic pricing** (`0/0` sweep/touch depth modeling) and **two outlier days** (ex-best-2 = **-₹71,837.91**). When evaluated on the depth-modeled 41-day shadow baseline, the book loses **-₹41,865.64** overall and is negative in **both** the early (`-₹7,754.79`) and later (`-₹34,110.85`) halves.

| Metric | 45d `source_fee_only` | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 41d Depth-Modeled Shadow Base |
|---|---:|---:|---:|---:|
| Net P&L (₹) | **+115,835.08** | +113,863.06 | **+1,972.02** | **-41,865.64** |
| Avg / Day (₹) | +2,574.11 | +5,175.59 | +85.74 | -1,021.11 |
| Fees (₹) / % of Gross | +56,733.42 (32.9%) | +29,582.19 (20.6%) | +27,151.23 (**93.2%**) | Included |
| Ex-Best-2 Net (₹) | **-71,837.91** | -73,809.93 | -75,338.92 | — |
| Max Drawdown (₹) | **-237,119.53** | -117,140.18 | -153,094.87 | — |
| Closes (W/L, Loss%) | 212 (114/98, 46.2%) | 107 (57/50, 46.7%) | 105 (57/48, 45.7%) | — |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/council/ch_break.py` (lines 1–120, *"Experimental breakout/rent entry port, repaired 17 Nov. Shadow observation only"*), `ch_break` belongs to cluster `08_fade_thr_controls_misc` (*Channel and rent* family) and pairs a custom breakout/gamma-rent entry (`_ChBreakMixin`) with the `c20_9y` champion's underlying state and exit suite (`COUNCIL FWD_TRAIL`, `STALL_LOCK`, `BE_LOCK`, `SL`, etc.):

- **Breakout Condition (`_a_break`)**: `_RollExt(B=600)` maintains the rolling high and low of smoothed forward `fs[r-1]` over the preceding 600 rows (10 minutes, excluding current row `i`). `CE` triggers when `fs[i] > hi`; `PE` triggers when `fs[i] < lo`.
- **Realised Variance (`_a_fold`, `_a_rv`)**: Accumulates squared 60-second forward differences `(fs[r] - fs[r-60])^2` over window `RVW=900` seconds (15 minutes). Requires explicit forward freshness (`D.fwd_fresh`), no feed gap within `RVW+RVL=960`s, and at least `MINN=225` observations (3.75 minutes).
- **Gamma Rent Gate (`_a_on`)**: Fetches champion-picked option greeks `(ask, bid, |delta|, gamma, |theta|)` via `_a_opt` and requires `rent = 0.5 * gamma * rv / |theta| >= 1.0` (`RENT=1.0`).
- **Core Flaw Identified in Code**: `_a_fold` pushes `(fs[i] - fs[i-60])^2` **including the current breakout bar** into `_a_sq` before `_a_rv` is evaluated, and `MINN=225` allows firing after just 3.75 minutes of opening print volatility. Thus a single sharp spike inflates `rv`, forcing `rent >= 1.0` right at local exhaustion peaks, while `rent >= 1.0` ignores bid-ask spread and fees (~0.46%/trade per Doc 192 §9).

---

## 3. 45-Day Replay Stability

Excluding defective `2026-10-19` (`-₹3,514.91`, 1 close), all 212 native fills (`source/source`, `fee_only`, **no depth slippage**, 5 stale exits, 0 gap trades) show severe front-loading and tail dependence:

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Best / Worst |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| All 45d | 45 | +115,835.08 | +172,568.50 | +56,733.42 | +2,574.11 | +0.00 | 21/20/4 | **-71,837.91** | **-237,119.53** | 10-21 (+94,965.73) / 12-04 (-47,647.73) |
| Early 22d (≤20 Nov) | 22 | +113,863.06 | +143,445.25 | +29,582.19 | +5,175.59 | +0.00 | 10/10/2 | -73,809.93 | -117,140.18 | 10-21 (+94,964.73) / 11-20 (-45,682.85) |
| Later 23d (≥23 Nov) | 23 | **+1,972.02** | +29,123.25 | +27,151.23 | **+85.74** | +0.00 | 11/10/2 | -75,338.92 | -153,094.87 | 12-15 (+44,195.42) / 12-04 (-47,647.73) |
| 21–24 Dec | 4 | +22,263.46 | +28,626.00 | +6,362.54 | +5,565.87 | +6,813.27 | 3/1/0 | -5,271.30 | -12,019.46 | 12-23 (+20,656.38) / 12-21 (-12,019.46) |
| Strict whole | 32 | +65,975.70 | +107,454.75 | +41,479.05 | +2,061.74 | +1,421.05 | 16/14/2 | -73,184.45 | -167,783.03 | 10-21 (+94,964.73) / 12-04 (-47,647.73) |

- **98.3% of all 45d net** (`+₹113,863.06` of `+₹115,835.08`) and **both top-2 days** (`+₹187,672.99` combined) occurred in the Early 22d window.
- In Later 23d, gross edge collapsed to `+₹29,123.25`, with fees (`+₹27,151.23`) consuming **93.2%** of gross, leaving `+₹85.74/day` against a `-₹153,094.87` max drawdown.
- Native replay logs `0` `≥20%` closes (`results_shadow_regimes.csv` logs 11 across regime-tagged trades) and **zero depth modeling** (`Sweep/Touch = 0/0`). Under depth-modeled shadow execution (41d), baseline net flips to **-₹41,865.64** (`early` 21d `-₹7,754.79`, `later` 20d `-₹34,110.85`, `strict` 31d `+₹5,644.71`).

---

## 4. Trade-Level Forensics

### Exit Reasons (`source_fee_only`, 212 trades)
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL FWD_TRAIL` | **91** | **8.8%** | **-486,381.24** | -5,344.85 | +23,236.74 |
| `COUNCIL STALL_LOCK` | 75 | 100.0% | +453,841.63 | +6,051.22 | +20,489.37 |
| `COUNCIL BE_LOCK` | 22 | 95.5% | +31,079.12 | +1,412.69 | +6,078.13 |
| `COUNCIL SL` | 13 | 0.0% | **-216,657.69** | -16,665.98 | +3,460.94 |
| `COUNCIL GIVEBACK` | 5 | 100.0% | +155,255.98 | +31,051.20 | +1,488.27 |
| `COUNCIL RAMP_LOCK` | 2 | 100.0% | +65,438.28 | +32,719.14 | +731.72 |
| `COUNCIL TIME` | 2 | 100.0% | +53,336.64 | +26,668.32 | +658.86 |
| `COUNCIL PREM_TRAIL` | 1 | 100.0% | +60,313.56 | +60,313.56 | +380.19 |
| `TIME (council forced flat)` | 1 | 0.0% | -391.20 | -391.20 | +209.20 |

`COUNCIL FWD_TRAIL` triggers on **42.9%** of all exits with an **8.8% win rate**, hemorrhaging **-₹486,381.24** (despite capturing 3 of the top 5 winners).

### Regimes, Side, Monthly Drift, IST Time & Hold Duration
- **Regimes (`results_shadow_regimes.csv`)**: `DIRECTIONAL` (26d, 59t, 30W/29L) loses **-₹117,429.40** (ex-best `-₹140,910.67`, strict `-₹110,773.28`), and `EXHAUSTION` (7d, 12t) loses **-₹25,868.50** — a breakout book failing worst on directional and exhaustion days. Profits concentrate in `WARMING` (+₹45,523.61, 26t), `RANGE` (+₹40,148.60, 17t), `BREAKOUT` (+₹9,086.83, 10t, only regime positive ex-best at `+₹454.54`), and `UNCERTAIN` (+₹7,176.86, 31t); `COMPRESSION` is flat (`-₹503.64`, 26t).
- **CE vs PE**: `PE` generates **97.1%** of net profit (95t, 55%W, **+₹112,452.06**); `CE` barely covers fees (117t, 53%W, **+₹3,383.02**).
- **Monthly Drift**: `2026-10` `+₹160,213.01` (57t, 54%W) → `2026-11` **`-₹85,746.38`** (78t, 47%W) → `2026-12` `+₹41,368.45` (77t, 60%W).
- **Entry IST**: `09:15-09:44`: 72t (34% of volume, due to `MINN=225`), 53%W, `+₹21,963.42`; `09:45-10:29`: 44t, 66%W, `+₹50,669.83`; `10:30-11:59`: 38t, 47%W, `+₹6,354.32`; `12:00-13:59`: 43t, 49%W, `+₹50,625.13`; `14:00-14:59`: 15t, 53%W, **`-₹13,777.62`**.
- **Hold Duration**: Trades `<600s` (112t, 52.8% of closes) lose **`-₹291,582.71`** (`<30s`: 1t `-₹27,198.04`; `30-119s`: 5t, 20%W, `-₹49,023.31`; `120-599s`: 106t, 47%W, `-₹215,361.36`). Trades `>=600s` (100t) earn **`+₹407,417.79`** (`600-1799s`: 77t, 64%W, `+₹180,068.28`; `>=1800s`: 23t, 61%W, `+₹227,349.51`).
- **Top 5 Winners**: `10-21 23000PE` 4270s `FWD_TRAIL` `+78,592.56`; `10-23 22500CE` 506s `FWD_TRAIL` `+64,163.14`; `11-23 25950PE` 354s `PREM_TRAIL` `+60,313.56`; `10-23 22750PE` 1924s `FWD_TRAIL` `+50,701.50`; `12-15 26050PE` 878s `GIVEBACK` `+44,195.42`.
- **Top 5 Losers**: `11-23 25750PE` 19s `SL` `-27,198.04`; `10-22 22700PE` 802s `SL` `-26,802.57`; `12-24 25350PE` 3650s `SL` `-19,437.28`; `10-21 23000CE` 958s `FWD_TRAIL` `-18,439.00`; `11-19 25300PE` 594s `FWD_TRAIL` `-17,255.82`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across **68** live paper trades (`16` active Dec days):
- **28 of 68 trades (41.2%)** reached `peak_pts > 0` before closing negative. Of those 28 reversals, only **7** reached `>=+5%`, **1** reached `>=+10%`, and **0** reached `>=+15%` — **75% (21/28)** failed before +5% gain. This matches Doc 192 §9 (*"Entry side wrong from the start: 42 of 46 losers were never up 10%"*).
- **2** Dec days went positive on closed balance then finished negative (e.g., `2026-12-28`: closed peak `+₹3,555.50` → close **`-₹11,557.00`** gross; `12-16` `+24,661` → `+13,692.25`; `12-17` `+14,062.75` → `+1,355.25`; `12-24` `+23,390.25` → `+4,251.00`).
- **`2026-12-28` Autopsy**:
  - `09:37:49→09:38:46` `25250CE` (57s) peaked at `+1.50 pts (+1.5%)`, stopped via `COUNCIL SL` for **`-₹14,868.75`**.
  - `12:13:02→12:15:36` `25300PE` (154s) peaked at `+1.45 pts (+1.4%)`, stopped via `COUNCIL SL` for **`-₹16,623.75`**.
  - Meanwhile, two solid moves (`09:20` `25300PE` peak `+9.2%` and `12:24` `25300CE` peak `+11.8%`) retraced to `BE_LOCK` (`+₹585.00` and `+₹1,511.25`), leaving a single `+37.5%` `RAMP_LOCK` winner (`+₹17,839.25` on `+42.60 pts` peak) unable to overcome the two dead-on-arrival `SL` entries.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Doc 207/210 selected **`NONE` — verdict: `no candidate qualified`**. On the 41-day depth-modeled baseline (`-₹41,865.64`; early `-₹7,754.79`; later `-₹34,110.85`; strict `+₹5,644.71`):

| Rule | All Δ ₹ (41d) | Early Δ ₹ (21d) | Later Δ ₹ (20d) | Strict Δ ₹ (31d) | Lost/Add ≥20% | AvoidedL/RefusedW | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| `failed_followthrough` | +7,881.49 | **-22,855.31** | +30,736.80 | -216.70 | **1/0** | 0/0 | **FAIL**: Severe early/later split divergence; destroys 1 ≥20% runner; CashPath `-10,076.01` |
| `failed_thrust` | -642.31 | -642.31 | +0.00 | -642.31 | 0/0 | 1/1 | **FAIL**: Net negative |
| `unconfirmed_recovery` | -2,230.61 | -2,230.61 | +0.00 | -2,230.61 | 0/0 | 0/1 | **FAIL**: Net negative (refused a winner) |
| `premium_refusal` / `spread_toll` / `trend_conflict` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0/0 | **INERT**: Zero triggers |

None improved both early and later halves without destroying `>=20%` runners, and none relied on touch fills.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Comparison (45d `source_fee_only`)**: `ch_break` (`+₹2,574.11/day`) underperforms `conductor` (`+₹4,868.36/day` account after fees) by **`-₹2,294.25/day`** and `futures_only` (`+₹3,091.18/day` rule after fees) by **`-₹517.07/day`**. It beats `random_entry` (`-₹3,867.07/day`) on `source_fee_only`, though on depth-modeled 41d (`-₹1,021.11/day`) it remains net negative.
- **Correlation & Clones**: Daily Pearson correlations are `0.050` (`conductor`), `-0.061` (`futures_only`), and `0.144` (`random_entry`). Exact-entry Jaccard overlap $\ge 25\%$ across all 171 books is **none**.
- **Overfitting Risk: `HIGH`**. Cutting `14:00-14:59` (`-₹13.8k`, 15t), banning `CE` (`+₹3.4k`, 117t), or blocking `DIRECTIONAL` days in hindsight would be classic regime/clock overfitting. Worse, `ch_break` already exhibits extreme outlier fragility (2 October days = +₹187.7k vs -₹71.8k ex-best-2) and split-half collapse (+₹113.9k → +₹1.97k).

---

## 8. Ranked Concrete Improvement Proposals

All proposals below are strictly mechanical/structural (no clock walls or regime labels) and must be evaluated on **depth-modeled fills**:

1. **Rank 1 — Pre-Break Lagged Variance + Full-Window `MINN` in `_a_rv` (`ch_break.py`)**:
   - *Mechanism*: Lag `_a_sq` inclusion by `RVL=60`s (or `120`s) so `rv` is computed strictly from **pre-break** variance (`r <= i - RVL`), and increase `MINN` from `225` (3.75 min) to `900` (`RVW`, full 15-min baseline).
   - *Expected Benefit*: Stops single breakout impulses from inflating `rv` to force `rent >= 1.0` at exhaustion peaks (`DIRECTIONAL` `-₹117.4k`, `EXHAUSTION` `-₹25.9k`), and eliminates premature `<09:30` entries driven by 4 minutes of opening noise.
   - *Runner-Destruction Risk*: **Moderate-to-High** — if major winners launch out of tight pre-break compressions where pre-break `rv` was `< 2*theta/gamma`, delaying/filtering first breaks could drop true runners (explicit check required on `2026-10-21` / `10-23` / `11-23`).
   - *Fee/Execution Realism*: Must improve depth-modeled 41d P&L in *both* halves and cut `<120s` SL losers (`-₹76.2k` across 6 trades).

2. **Rank 2 — Cost-Adjusted Gamma Rent Hurdle (`_a_on`)**:
   - *Mechanism*: Replace `0.5 * gamma * rv / |theta| >= 1.0` with a friction-aware hurdle accounting for live option spread and fee drag (~0.46%/trade): require `0.5 * gamma * rv * T_hold >= |theta| * T_hold + k * ((ask - bid) + fee_pts)`, or gate extreme relative spreads `(ask - bid) / ask`.
   - *Expected Benefit*: Prevents marginal breakouts (notably `CE` 117t averaging `+₹28.91/trade` before depth slippage) from entering when expected gamma rent barely covers theta and is wiped out by spread + ₹267/trade fees.
   - *Runner-Destruction Risk*: **Low-to-Moderate** — liquid ATM/near-ATM options driving `>=20%` moves typically carry tighter relative spreads and higher net rent; risk is rejecting fast-moving options during momentary book thinning.
   - *Fee/Execution Realism*: Directly targets the `+₹157.7k` gap between `source_fee_only` (`+₹115.8k`) and depth-modeled (`-₹41.9k`).

3. **Rank 3 — Decouple Post-Entry `COUNCIL FWD_TRAIL` from `ch_break` Entries**:
   - *Mechanism*: Suppress or widen `c20_9y`'s `COUNCIL FWD_TRAIL` during an initial post-breakout confirmation window (e.g., first `180–300s` while option has not breached `COUNCIL SL` and spot remains inside normal 10-min retest tolerance), preserving hard `COUNCIL SL` and `STALL_LOCK`/`BE_LOCK`.
   - *Expected Benefit*: `COUNCIL FWD_TRAIL` causes **91 of 212 exits at an 8.8% win rate (`-₹486,381.24`)**, and holds `<600s` lose `-₹291,582.71` vs `+₹407,417.79` for `>=600s`. Letting valid breakouts survive initial retests should shift trades toward `STALL_LOCK` (100%W, `+₹6,051/t`).
   - *Runner-Destruction Risk*: **Low on winners, High on tail-loss conversion** — widening `FWD_TRAIL` risks converting `-₹5.3k` exits into full `-₹16.7k` `COUNCIL SL` losses if failed entries are not pruned first (pair with Rank 1/2).
   - *Fee/Execution Realism*: Lowers trade churn and fee burn (32.9% of gross) while testing net impact on `SL + FWD_TRAIL` combined depth-modeled P&L.

4. **Rank 4 — Breakout Confirmation / Persistence Filter Beyond `_RollExt`**:
   - *Mechanism*: Require forward `fs` to hold beyond `hi`/`lo` by a volatility-scaled margin `k * sqrt(rv)` or for `M` consecutive seconds (e.g., `5–10s`) rather than firing on a single-tick poke.
   - *Expected Benefit*: Filters the single-tick false breaks behind the 75% of Dec peak-to-loss reversals that never reached `+5%` (and Doc 192 §9's 42/46 losers never up `+10%`).
   - *Runner-Destruction Risk*: **Moderate** — chasing `M` seconds after break worsens entry ask on explosive moves.
   - *Fee/Execution Realism*: Must be tested strictly under depth sweep fills so delayed entries do not suffer worse ask-side depth impact than the losses avoided.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`IMPROVE_TEST`** (strictly shadow-only; **0 live capital**). Do not tune clock cutoffs or regime filters. Test Proposals 1–3 sequentially on depth-modeled replay first; if they fail to pass the in-sample depth bar, immediately reclassify to **`RETIRE_CANDIDATE`**.
- **Pre-Registered Acceptance Bar**:
  1. **Historical Depth-Modeled Replay (41+ days, sweep/depth fills, after fees)**: Must flip net P&L positive (`> +₹40,000`) **in BOTH early (21d) and later (20d) halves**, maintain **positive Ex-best-2 P&L**, keep `Max DD < ₹100,000`, and retain **`≥ 80%`** of baseline `≥20%` runners.
  2. **Out-of-Sample Shadow Paper Test (Minimum `N >= 30` trading sessions and `>= 80` closed trades)**:
     - Depth-modeled after-fee expectancy **`> +₹1,500/day`** and **`> +₹500/trade`**;
     - Ex-best-2 OOS net **`> ₹0`**;
     - Peak-to-loss rate among trades peaking `< +5%` cut from `41.2%` (`28/68` in Dec) to **`< 25%`**;
     - `COUNCIL FWD_TRAIL` loss bleed reduced by **`>= 50%`** per trade without increasing `COUNCIL SL` frequency above baseline (`6.1%` / 13 of 212).
  3. **Kill Criteria**: Immediate retirement (`RETIRE_CANDIDATE`) if either split-half turns negative on depth-modeled replay, if `>1` `≥20%` runner is destroyed without net Ex-best-2 improvement, or if OOS cumulative depth-modeled DD exceeds **`-₹75,000`** before reaching 30 sessions.
