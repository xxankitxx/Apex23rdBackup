<!-- Agent 003 | target=apex_edge | kind=original_book | cluster=01_live_pair_and_edge | verdict=IMPROVE_TEST | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:23:42 IST -->

# Independent Research Report #003 — `apex_edge` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `IMPROVE_TEST` (Shadow-Only / Zero Live Capital Until Pre-Registered OOS Gates Pass; Candidate for Retirement if It Fails to Beat `conductor`)**

`apex_edge` fails independent validation as a deployable standalone book. While its 45-day headline looks attractive (`+₹218,138.41` rule-price after fees; `+₹173,156.03` depth-modeled), **89.0% of fee-only net (`+₹194,137.45`) and 95.6% of depth-modeled net (`+₹165,491.52`) occurred in the Early 22d window (≤20 Nov)**—which contains the 6-day in-sample study (`19–27 Oct`) that calibrated its `0.5` threshold. In the Later 23d window (`≥23 Nov`), depth-modeled P&L collapsed to **`+₹7,664.51` (`+₹333.24/day`)**, fee-only ex-best-2 flipped to **`-₹33,085.10`** with a **`-₹90,526.08`** drawdown, and December (`47` trades) lost **`-₹61,758.87`** (`36%` win rate). Worse, `apex_edge` is an entry clone of `conductor` (`120/124` entries identical, `r = 0.807`) that underperforms `conductor`'s true-fill sweep account (`+₹4,868.36/day`) once depth friction is priced (`+₹3,847.91/day`).

| Metric | All 45d (Fee-Only) | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net / FeeOnly ₹** | **+218,138.41** | +194,137.45 | +24,000.96 | -27,250.21 | +114,931.24 |
| **Depth-Modeled `Base ₹`** | **+173,156.03** | +165,491.52 | +7,664.51 | — | +92,732.65 |
| **Gross ₹ / Fees ₹** | +252,853.25 / +34,714.84 | +211,818.75 / +17,681.30 | +41,034.50 / +17,033.54 | -23,185.50 / +4,064.71 | +138,947.25 / +24,016.01 |
| **Avg / Med per Day ₹** | +4,847.52 / +3,069.05 | +8,824.43 / +5,799.16 | +1,043.52 / +0.00 | -6,812.55 / -1,989.94 | +3,591.60 / +432.40 |
| **G / R / Idle Days** | 25 / 17 / 3 | 15 / 7 / 0 | 10 / 10 / 3 | 1 / 2 / 1 | 16 / 13 / 3 |
| **Ex-Best-2 ₹** | +102,515.78 | +78,514.82 | **-33,085.10** | -33,053.79 | +13,663.26 |
| **Max DD ₹** | -90,526.08 | -27,509.07 | **-90,526.08** | -33,053.79 | -80,278.94 |
| **Closes (W/L/F, Loss%)** | 124 (62/62/0, 50.0%) | 63 (35/28/0, 44.4%) | 61 (27/34/0, 55.7%) | 15 (5/10/0, 66.7%) | 86 (41/45/0, 52.3%) |
| **≥20% Runners / Sweep-Touch** | 0 / 0-0 (`source/source`) | 0 / 0-0 | 0 / 0-0 | 0 / 0-0 | 0 / 0-0 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/paper.py`, `apex_edge` combines the standard trigger/contract pipeline with two defining components:

1. **Entry Gate — `buyer_edge_gate` (`paper.py:901–921`)**: Computes `ratio = 0.5 * gamma * v_min30 / |theta_min|`, where `v_min30` is spot's 30-minute realized variance per minute (`ctx["edge"]["v_min30"]`). Entries are vetoed if `ratio < 0.5` (`gt_min = 0.5`) or if variance/greeks are missing. The docstring explicitly notes this threshold was fit on **104 entries across just 6 days (`19–27 Oct`)** in `docs/18_BUYER_EDGE.md`.
2. **Exit Bracket — `_premium_book_exit` & `max_hold_s` (`paper.py:924–933, 1894–1950`)**: Evaluates `r = 100.0 * (px / pos["entry"] - 1.0)` on fresh LTP prints (`age <= EXIT_QUOTE_STALE_S`). When `prem_tgt` is set (`+20%`), `_premium_book_exit` overwrites any `_spot_trail_exit` reason and exits strictly at `+20%` target, `-10%` stop (`prem_stop`), or `1800s` max hold (`TIME`). Crucially, `_hard_stop_gain_trail` and `_premium_lock_exit` are skipped whenever `_premium_book_exit` does not fire or is not configured on `apex_edge`—leaving zero breakeven cushion or trailing lock between `-10%` and `+20%`.

**Prior Candidate Hypothesis (Unverified)**: Retain `ratio >= 0.5` and `-10%` hard stop, compare the two nearest eligible strikes using delta, gamma, theta, and full order costs over the distance back to the trigger extreme, and pick the higher net payoff on fresh depth.

---

## 3. 45-Day Replay Stability

- **Basis & Friction Reality**: Native replay reports `source_fee_only` (`fill-basis: {'source/source': 124}`, `0/0` sweep/touch), deducting `₹34,714.84` fees from `+₹252,853.25` gross (`+₹218,138.41` fee-only). Comparing against Section 4's depth-modeled baseline (`+₹173,156.03`) reveals an **additional `₹44,982.38` depth/execution drag** (~₹79,697 total friction = **31.5% of gross P&L**). Gap trades account for `23` of `124` closes (`18.5%`), though stale exits are `0`. Excluded defective `19 Oct` added `+₹24,828.03` (`3` closes).
- **Extreme Front-Loading & Collapse**:
  - **Early 22d (≤20 Nov)**: `+₹8,824.43/day` fee-only, `15G/7R`, Max DD `-₹27,509.07`, ex-best-2 `+₹78,514.82` (`+₹165,491.52` depth-modeled).
  - **Later 23d (≥23 Nov)**: Drops **88.2%** to `+₹1,043.52/day` fee-only (`+₹333.24/day` depth-modeled), median day `₹0.00`, `55.7%` losing trades. Removing the top 2 days (`2026-11-25` `+₹33,658.17` and one other) turns Later 23d deeply negative (**`-₹33,085.10`**) with a **`-₹90,526.08`** Max DD (90.5% of daily ₹1L reset capital).
  - **21–24 Dec**: `-₹27,250.21` (`-₹6,812.55/day`), `66.7%` loss rate, worst day `2026-12-22` (`-₹29,073.91`).
  - **Strict Whole (32d)**: `+₹114,931.24` fee-only (`+₹3,591.60/day`, median `+₹432.40`), ex-best-2 only **`+₹13,663.26`**, Max DD `-₹80,278.94`. Doc 192 §9's `Keep` label (`+3.41`, ex-best2 `+2.93` on 12 Nov–24 Dec) was an artifact of 3 outlier days masking the post-Nov breakdown.

---

## 4. Trade-Level Forensics

### Exit Reasons & Payoff Truncation
- **Top Listed Buckets**: `TIME (max hold 30 min)`: `37` trades (`29.8%`), `70.3%` W, **`+₹103,749.29`** (`+₹2,804.03/t`); `TARGET (+20.0% to +20.4%)`: `21` trades, `100%` W, **`+₹399,857.90`** (`~+₹19,041/t`); `STOP (-10.0% to -10.5%)`: `34` trades, `0%` W, **`-₹337,414.47`** (`~-₹9,924/t`). The remaining `32` trades (other rounded tenths such as `-10.6%..-12.1%` stops and `+20.5%..+21.1%` targets) net `+₹51,945.69`.
- **Structural Ceiling**: Because `_premium_book_exit` sells at `+20%`, native replay records **`0` runners ≥20% beyond the bracket** (the `7` trades flagged `≥20%` in regimes are capped right at `+20.0%` to `+21.1%`, max `+₹26,567.49`). Meanwhile, gap-through slippage pushes stops past `-10%` down to `-12.1%` (`-₹16,015.54`).

### Regimes (`results_shadow_regimes.csv`, depth-modeled sum `+₹173,156.03`)
| Regime | Trades | W/L | Net ₹ | Ex-Best ₹ | Strict Net ₹ |
|---|---:|---|---:|---:|---:|
| `DIRECTIONAL` | 52 | 20/32 | **-57,399.05** | -84,586.50 | -37,670.79 |
| `COMPRESSION` | 26 | 14/12 | **+122,049.23** | +96,771.66 | +80,673.53 |
| `UNCERTAIN` | 17 | 12/5 | **+112,818.69** | +83,320.14 | +91,631.46 |
| `WARMING` | 13 | 9/4 | +35,007.88 | -7,160.34 | -15,589.94 |
| `RANGE` | 13 | 5/8 | -2,397.16 | -21,687.08 | -162.35 |
| `EXHAUSTION` + `BREAKOUT` | 3 | 0/3 | -36,923.56 | -10,774.30 | -26,149.26 |

**Critical Anomaly**: `buyer_edge_gate` is built to buy high-volatility continuation, yet it **hemorrhages in `DIRECTIONAL` (`-₹57,399.05`, `38.5%` W), `EXHAUSTION` (`0/2`), and `BREAKOUT` (`0/1`)**, while earning virtually all its money in `COMPRESSION` and `UNCERTAIN` (`+₹234,867.92` combined).

### Side, Monthly Drift, IST Time-of-Day & Hold Duration
- **CE vs PE**: `CE` (`55t`, `51% W`, `+₹154,437.45`) outperformed `PE` (`69t`, `48% W`, `+₹63,700.96`).
- **Monthly Drift**: `2026-10`: `34t`, `47% W`, `+₹32,745.82`; `2026-11`: `43t`, `65% W`, **`+₹247,151.46`** (outlier month); `2026-12`: `47t`, `36% W`, **`-₹61,758.87`** (fees `+₹13,012.12`).
- **IST Time-of-Day**: Opening `09:15–09:44` (`41t`, `54% W`, `+₹163,504.96`) and afternoon `12:00–13:59` (`24t`, `67% W`, `+₹111,042.35`) carry the book; **mid-morning `09:45–11:59` (`49t`, `36.7% W`) loses `-₹58,530.81`**, and `14:00–14:59` (`10t`, `50% W`) is flat (`+₹2,121.91`).
- **Hold Duration**: Sub-2-minute exits (`<30s`: `1t`, `-₹15,200.20`; `30–119s`: `14t`, `14% W`, `-₹87,564.91`) lose **`-₹102,765.11` (`13.3%` W)**—immediate adverse-selection stops. Profitability concentrates in `600–1799s` (`34t`, `53% W`, `+₹168,548.57`) and `>=1800s` (`37t`, `70% W`, `+₹103,749.29`).
- **Top 5 Winners**: `2026-11-20 25450CE` (`1071.2s`, `+20.3%`, `+₹26,567.49`); `2026-12-08 26200PE` (`133.8s`, `+21.1%`, `+₹24,921.13`); `2026-10-23 22450CE` (`521.5s`, `+20.1%`, `+₹23,491.10`); `2026-11-02 23300PE` (`743.9s`, `+20.1%`, `+₹22,641.22`); `2026-10-23 22850PE` (`168.7s`, `+21.0%`, `+₹22,494.93`).
- **Top 5 Losers**: `2026-12-08 26050PE` (`306.3s`, `-12.1%`, `-₹16,015.54`); `2026-12-08 26050PE` (`17.8s`, `-10.4%`, `-₹15,200.20`); `2026-10-23 22450CE` (`1715.6s`, `-11.1%`, `-₹14,028.20`); `2026-10-23 22550PE` (`406.1s`, `-10.1%`, `-₹13,592.41`); `2026-12-01 25950CE` (`912.8s`, `-11.3%`, `-₹13,446.20`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `45` live paper trades in `14` active December days:
- **`25` trades (`55.6%`) had `peak_pts > 0` and finished negative**: `13` reached `≥+5%`, `3` reached `≥+10%`, and `2` reached `≥+15%` unrealized gain before stopping out red.
- **`2` December days went green intraday then closed red**: `2026-12-22` peaked at `+₹19,292.00` (closed `-₹250.25` gross / `-₹29,073.91` replay net across `8` trades) and `2026-12-23` peaked at `+₹18,226.00` (closed `-₹1,985.75` gross across `4` trades). `2026-12-17` (`+₹19,578.00 → +₹2,453.75`) and `2026-12-24` (`+₹20,413.25 → +₹6,639.75`) also surrendered most of their intraday peaks; on `2026-12-28`, `25350PE` hit `+20.6%` (`+₹19,422.00`) then `25300PE` gave back `-₹12,324.00` (`-10.7%` in `65s`, peak `+0.5%`).
- **Root Cause**: `_premium_book_exit` has zero breakeven/trailing ratchet below `+20%` and no daily profit-giveback brake, forcing trades that stalled at `+10%..+19%` to ride all the way down to `-10%` (`20–30%` peak-to-trough swings).

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

On depth-modeled baseline (`+₹173,156.03` all / `+₹165,491.52` early / `+₹7,664.51` later / `+₹92,732.65` strict):

| Rule | All Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | Lost/Add ≥20% | Stress Δ ₹ (All) | Verdict |
|---|---:|---:|---:|---:|---|---:|---|
| `trend_conflict` | +41,112.82 | **-545.44** | +41,658.26 | +24,621.67 | **1/0** | +61,217.11 | Fails Early & loses 1 ≥20% |
| `failed_followthrough` | +17,056.43 | +21,241.20 | **-4,184.77** | **-2,329.04** | 0/0 | +16,892.03 | Fails Later & Strict |
| `failed_thrust` | -6,369.51 | -7,324.81 | +955.30 | -21,827.21 | 1/0 | +5,926.39 | Net negative |
| `unconfirmed_recovery` | -55,551.46 | -66,057.15 | +10,505.69 | -16,221.03 | 1/0 | -24,878.33 | Destroys Early |
| `premium_refusal` | -20,707.46 | -20,707.46 | +0.00 | +0.00 | 0/0 | -20,103.02 | Refused 1 winner, 0 losers |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 | No-op |

Doc 207/210's **`NONE — no candidate qualified`** is confirmed: zero rules improved both early and later halves without losing a `≥20%` target trade (`trend_conflict` was strongest overall and in Later 23d `+₹41,658.26`, `ExBest +₹18,070.84`, avoiding `27` losers vs `18` winners, but slipped `-₹545.44` / `ExBest -₹13,337.38` in Early 22d and dropped one `≥20%` trade).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks**: Fee-only `apex_edge` (`+₹4,847.52/day`) matches `conductor` (`+₹4,868.36/day` account net) on paper, beats `futures_only` (`+₹3,091.18/day`) by `+₹1,756.34/day`, and beats `random_entry` (`-₹3,867.07/day`) by `+₹8,714.59/day`. However, on depth-modeled P&L (`+₹3,847.91/day`), `apex_edge` lags `conductor` by **`-₹1,020.45/day`** and sits only `+₹756.73/day` above `futures_only`.
- **Clone Overlap & Correlation**: Daily Pearson correlation is `0.807` vs `conductor` (`0.198` vs `futures_only`, `-0.287` vs `random_entry`). Exact-entry `(day, int_sec, key)` Jaccard overlaps are **`87.3%`** with `edge_gate_trail` (`117/124 vs 127`), **`82.1%`** with `edge_gate_only` (`110/124 vs 120`), **`77.7%`** with `conductor_pl` (`122/124 vs 155`), **`71.3%`** with `conductor_pf` (`122/124 vs 169`), **`70.2%`** with `conductor` (`120/124 vs 167`), and **`63.1%`** with `conductor_pp` (`106/124 vs 150`). `apex_edge` is not an independent alpha stream; it is `edge_gate`/`conductor` with a fixed `+20%/-10%/1800s` wrapper.
- **Overfitting Risk: `HIGH`** — `gt_min = 0.5` was tuned on 6 October days; 95.6% of depth-modeled gains are locked in Early 22d; Later 23d ex-best-2 is `-₹33,085.10`.

---

## 8. Ranked Concrete Improvement Proposals

1. **Rank 1 — Smoothed Breakeven Ratchet & Trail (`_hard_stop_gain_trail` Alongside Widened Target)**:
   - *Mechanism*: Enable `be_arm_pct=10.0, be_floor_pct=1.5` and `gt_arm_pct=15.0, gt_keep=0.70, gt_smooth_s=20` while raising `prem_tgt` from `20.0%` to `30.0%` (keep `prem_stop=10.0%`, `max_hold_s=1800`).
   - *Benefit*: Directly addresses the `25/45` December peak-to-loss reversals (`13` at `≥+5%`, `3` at `≥+10%`, `2` at `≥+15%`) by turning stalled `+10%..+19%` surges into `+1.5%` to `+13%` locks instead of `-10%` (`~-₹10,000`) stops.
   - *Runner Risk*: Raising `prem_tgt` to `30%` actually removes the artificial `+20%` cap, though a `1.5%` breakeven floor at `+10%` could clip volatile winners that pull back to `+1%` before running.
   - *Execution/Fee Realism*: A `+1.5%` scratch still pays ~₹280 round-trip fees plus ~1–2 ticks depth spread (`~0.5–1.0%`), netting near break-even while saving `~₹10,000` per avoided stop.

2. **Rank 2 — Regime-Conditioned `trend_conflict` Veto & Mid-Morning Chop Filter**:
   - *Mechanism*: Block entries only when `(regime in ("DIRECTIONAL", "BREAKOUT", "EXHAUSTION") and trend_conflict)` OR during `09:45–11:59` IST unless `gt_ratio >= 0.75`.
   - *Benefit*: Targets the `-₹57,399.05` `DIRECTIONAL` hole (`52t`, `38.5%` W) and `-₹58,530.81` mid-morning bleed (`49t`, `36.7%` W) while capturing `trend_conflict`'s `+₹41,658.26` Later-23d lift without touching `COMPRESSION` (`+₹122.0k`) or `UNCERTAIN` (`+₹112.8k`).
   - *Runner Risk*: Moderate; conditioning `trend_conflict` on `DIRECTIONAL` avoids the Early-22d `-₹545.44` / 1-runner loss seen when applied unconditionally.
   - *Execution/Fee Realism*: Pure entry suppression—saves ~₹280 fees + ~₹360 depth drag per avoided trade with zero order-book impact.

3. **Rank 3 — Depth- & Fee-Adjusted Expected Edge Hurdle + Fresh-Depth Strike Pair Selection (`buyer_edge_gate`)**:
   - *Mechanism*: Replace raw `ratio >= 0.5` with net expected gain over a 10-min horizon: `(0.5 * gamma * v_min30 * 10 - |theta_min| * 10) >= 1.5 * (bid_ask_spread + est_fee_pts)`, evaluate the two nearest eligible strikes on fresh `sweep` quotes (`age < 5s`), and reject `iv_rise_since_onset > 1.0`.
   - *Benefit*: Operationalizes the unverified strike-selection hypothesis while cutting `<120s` instant spread/whipsaw stops (`15t`, `-₹102,765.11`, `13.3%` W) and shrinking the `₹44,982` depth drag.
   - *Runner Risk*: Low-to-moderate; wide-spread options rarely produce clean net `+20%` fills anyway, though overly tight spread limits at `09:15–09:44` could skip fast CE bursts.
   - *Execution/Fee Realism*: Explicitly enforces `truefill`/`depth_net_estimate` sweep quotes and exact statutory/brokerage fees before firing.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`IMPROVE_TEST`** (allocate **₹0 live capital**; run strictly in shadow/replay). Do NOT deploy `apex_edge` untouched.
- **Pre-Registered OOS Acceptance Bar**:
  - **Sample Size**: Minimum **40 non-defect trading days** (`>= 80` closed trades) strictly out-of-sample (post `2026-12-28`), evaluated on **`truefill` / `depth_net_estimate` whole-lot net P&L** (no `source_fee_only`, no `touch`/`ltp` fills).
  - **Primary Metric & Hurdles**:
    1. Positive OOS net expectancy **`>= +₹2,000/day`** AND **ex-best-2 net `> +₹0`**;
    2. Peak-to-loss reversal rate (`peak >= +10%` ending `<0`) **`< 15%`**;
    3. **Incremental value over `conductor`**: Either OOS daily net beats `conductor` by `>= +₹500/day` OR achieves `Sharpe > conductor` with daily correlation `< 0.65`.
  - **Kill Criteria (Immediate `RETIRE_CANDIDATE`)**: Retire `apex_edge` permanently if after 25 OOS days (or 50 trades) cumulative depth-net P&L `< -₹25,000`, OOS ex-best-2 is negative at 40 days, or incremental correlation-adjusted alpha over `conductor` remains `<= 0`.
