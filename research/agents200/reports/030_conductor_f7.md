<!-- Agent 030 | target=conductor_f7 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:16 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` | Overfitting Risk: `HIGH`)**

`conductor_f7` is a non-viable shadow book whose apparent 45-day profitability (`+₹412,685.45`) is entirely manufactured by a single outlier session (`2026-11-17`: `+₹424,018.19`). Excluding its top two days, the book loses **`-₹106,336.98`**. Across the second half of the sample (`≥23 Nov`, 23 days), performance collapses to **`-₹310,822.32`** (`-₹13,514.01/day`, `Max DD -₹361,584.21`, worse than `random_entry` at `-₹3,867.07/day`). Furthermore, `conductor_f7` is an **86.7% exact-entry clone** of five other shadow books (`conductor_ts`, `rt`, `m`, `f2`, `alt`) and already failed Doc 207/210 rule selection (`NONE`) and Doc 192 §9 (`Retire: safe now`).

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (after fees)** | **+₹412,685.45** | +₹723,507.77 | **-₹310,822.32** | -₹96,546.42 | +₹183,237.48 |
| **Gross P&L** | +₹549,510.00 | +₹799,740.50 | -₹250,230.50 | -₹88,439.00 | +₹273,276.25 |
| **Fees** | +₹136,824.55 | +₹76,232.73 | +₹60,591.82 | +₹8,107.42 | +₹90,038.77 |
| **Avg / Median Day** | +₹9,170.79 / **-₹7,163.99** | +₹32,886.72 / +₹11,509.90 | **-₹13,514.01 / -₹13,712.51** | -₹24,136.60 / -₹24,450.72 | +₹5,726.17 / -₹11,438.88 |
| **Green / Red / Idle** | 19 / 25 / 1 | 13 / 9 / 0 | **6 / 16 / 1** | 1 / 3 / 0 | 10 / 21 / 1 |
| **Ex-Best-2 Net** | **-₹106,336.98** | +₹204,485.34 | **-₹390,248.20** | -₹93,756.80 | **-₹302,352.08** |
| **Max Drawdown** | **-₹361,584.21** | -₹53,690.30 | **-₹361,584.21** | -₹114,056.00 | -₹339,979.35 |
| **Closes (W/L, Loss%)** | 462 (233/229, 49.6%) | 235 (132/103, 43.8%) | 227 (101/126, 55.5%) | 39 (16/23, 59.0%) | 313 (151/162, 51.8%) |
| **≥20% Runners** | 38 | 23 | 15 | 3 | 26 |
| **Sweep / Touch** | 198 / 345 | 89 / 189 | 109 / 156 | 25 / 15 | 143 / 225 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py` (`SHADOW_FILLERS`, line 1428), `conductor_f7` is registered as:
```python
"f7": (("sq_expand",), None),  # NEW entry: a tight box broken with the day
```
- **Role**: Compression filler (`02_conductor_and_summit` cluster) running alongside the base `ts_c20_9y`-led shadow pool (`shadow_members` appends `sq_expand` without a gating rule).
- **Critical Flaw (`rid = None`)**: Unlike `f1` (`R-028`), `f2` (`R-029`), `f3` (`R-022`), `f4` (`R-030`), and `f6` (`R-031`), `f7` carries **no entry rule**. In `in_scenario(rid, w, reg)` (line 1534), `if not rid: return 1`, meaning every `sq_expand` signal is admitted unconditionally regardless of market regime, spread, or trend conflict.
- **Unverified Prior Hypothesis Mismatch**: Doc 209 proposed testing a single continuous hold instead of redundant sell-and-rebuy when a box break aligns with a pending primary thesis. As coded, `conductor_f7` does **not** implement continuous-hold logic; it merely injects `sq_expand` into a `ts_c20_9y`-led pool (`TAKEOVER by ts_c20_9y`: 6 trades, `+₹67,515.64`).

---

## 3. 45-Day Replay Stability

- **Extreme Split Divergence**: Early 22d generated `+₹723,507.77` (`+₹32,886.72/day`, 43.8% loss rate), whereas Later 23d lost **`-₹310,822.32`** (`-₹13,514.01/day`, 55.5% loss rate) — a **`-₹46,400.73/day` regime collapse**. The 4-day tail (`21–24 Dec`) worsened further to **`-₹24,136.60/day`** (`59.0%` losses, worst day `2026-12-22: -₹65,154.55`).
- **Single-Day Dependency & Strict-Whole Weakness**: `2026-11-17` (`+₹424,018.19`) accounts for **102.7%** of all-45d net P&L. On `Strict whole` (32 days), net drops to `+₹183,237.48` with a negative median (`-₹11,438.88`), 21/32 red days, and ex-best-2 of **`-₹302,352.08`**. Defective `19 Oct` (`+₹426,298.48`, 16 closes) is properly excluded; there is `1` stale exit and `0` gap trades.
- **Fees & Fill-Depth Fragility**: Fees of `+₹136,824.55` consume **24.9%** of gross P&L (`+₹549,510.00`). Fill-basis breakdown (`{'sweep/sweep': 198, 'sweep/touch': 96, 'touch/sweep': 87, 'touch/touch': 81}`) shows **264 of 462 trades (57.1%) rely on at least one `touch` fill**, leaving only 42.9% verified at true `sweep` depth. Under live `sweep` slippage across both legs, the marginal `+₹412.7k` net is heavily overstated.

---

## 4. Trade-Level Forensics

### Exit Reasons (Top Buckets)
| Exit Reason | N | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL SL` | 61 | 0.0% | **-1,145,240.19** | -18,774.43 | +18,546.44 |
| `COUNCIL FWD_TRAIL` | 104 | **19.2%** | **-460,946.08** | -4,432.17 | +26,934.58 |
| `STOP (premium -10.0/-10.1/-10.2%)` | 15 | 0.0% | -151,498.05 | -10,099.87 | +3,795.30 |
| `COUNCIL STALL` | 24 | 45.8% | -6,998.24 | -291.59 | +6,328.74 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +30,850.51 | +1,341.33 | +6,212.49 |
| `TAKEOVER by ts_c20_9y` | 6 | 50.0% | +67,515.64 | +11,252.61 | +2,203.36 |
| `COUNCIL BE_LOCK` | 56 | 98.2% | +191,111.15 | +3,412.70 | +18,835.60 |
| `COUNCIL STALL_LOCK` | 47 | 100.0% | +287,563.99 | +6,118.38 | +13,369.76 |
| `COUNCIL TIME` | 15 | 100.0% | +491,326.47 | +32,755.10 | +7,226.78 |
| `COUNCIL TP` | 10 | 100.0% | +637,007.41 | +63,700.74 | +4,276.09 |

`COUNCIL SL` + `COUNCIL FWD_TRAIL` destroy **`-₹1,606,186.27`** across 165 trades, overwhelming all lock/TP gains. Notably, `COUNCIL FWD_TRAIL` loses on **80.8%** of triggers.

### Regimes, Side, Monthly Drift, IST & Hold Duration
- **Regimes**: Gains come from `DIRECTIONAL` (`+₹257,284.03`, 147t, ex-best `-₹41,644.34`), `WARMING` (`+₹201,768.38`, 50t, ex-best `+₹88,225.45`), and `COMPRESSION` (`+₹87,591.35`, 84t, **ex-best `+₹2,164.76`**, **strict net `-₹63,185.72`**). Severe losses hit `BREAKOUT` (`-₹94,276.96`, 14t), `UNCERTAIN` (`-₹54,320.98`, 73t), and `EXHAUSTION` (`-₹9,296.41`, 17t). Even in `COMPRESSION`, the supposed edge vanishes under strict accounting.
- **CE vs PE**: Extreme skew — `CE` (232t, 53%W) earned **`+₹470,910.32`**, while `PE` (230t, 47%W) lost **`-₹58,224.87`**.
- **Monthly Drift**: `2026-10` `+₹139,413.79` (96t, 53%W) → `2026-11` `+₹573,477.30` (189t, 55%W) → `2026-12` **`-₹300,205.64`** (177t, **44%W**, fees `+₹47,667.64`).
- **Entry IST**: `09:15–09:44` (`+₹249,515.00`, 64t, 58%W) and `12:00–13:59` (`+₹535,472.45`, 146t, 57%W) carry the book, while `09:45–11:59` (`-₹184,701.68`, 200t, 43%W) and `14:00–14:59` (`-₹187,600.32`, 52t, 50%W) bleed. Blocking these via clock walls carries **high overfit risk**.
- **Hold Duration**: Short holds `<120s` (60t) lose **`-₹534,028.27`** (`30–119s`: 53t, **21%W**, **`-₹499,191.75`**), whereas `600–1799s` (168t, 59%W) earn **`+₹939,130.41`** and `≥1800s` (44t, 64%W) earn `+₹116,025.18`. Fast adverse-selection stopouts are the core mechanical bleed.
- **Top 5 Winners**: `2026-11-17 25400CE` (`+₹138,806.83`, 900s `COUNCIL TIME`), `2026-11-17 25450PE` (`+₹137,449.45`, 270s `COUNCIL TP`), `2026-11-17 25350CE` (`+₹128,021.21`, 900s `COUNCIL TIME`), `2026-10-27 22700CE` (`+₹81,775.78`, 686s `COUNCIL TP`), `2026-12-08 26150PE` (`+₹78,029.79`, 626s `COUNCIL TP`). The top 3 alone (`+₹404,277.49`) equal 98% of 45d net P&L.
- **Top 5 Losers**: `2026-11-17 25450CE` (`-₹115,528.36`, 390s), `2026-12-01 25900PE` (`-₹40,999.35`, 81s), `2026-10-27 22750PE` (`-₹39,592.29`, 32s), `2026-10-26 22750CE` (`-₹33,002.44`, 333s), `2026-10-27 22650PE` (`-₹30,350.01`, 17s) — all `COUNCIL SL`, 3 within `17s–81s`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `19` active December days (`158` live paper trades):
- **`82` of `158` trades (51.9%)** reached `peak_pts > 0` before closing negative: **`33`** hit `≥+5%`, **`8`** hit `≥+10%`, and **`4`** hit `≥+15%` before reversing into losses.
- **`7` December days** saw closed daily P&L turn positive then finish red (e.g., `2026-12-23`: closed peak `+₹8,273.40` → close `-₹24,563.98`).
- **Autopsy (`2026-12-28` microcosm)**: `25300PE` peaked `+10.4%` (`+12.80 pts`) but exited `COUNCIL BE_LOCK` for just `+₹221.98` net; `25250PE` peaked `+5.9%` (`+6.00 pts`) before hitting `-17.95 pts` worst and dying on `COUNCIL SL` (`-₹22,062.04`). Meanwhile `LOCK` only armed at `+18%` (`25250CE` `+₹22,998.89`). This confirms a **structural `+5% to +17%` profit-protection dead zone**: gains below `+18%` are neither locked with a fee-adjusted floor nor trailed cleanly, allowing `COUNCIL SL` and `COUNCIL FWD_TRAIL` to convert winning excursions into full losses.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Lost/Add ≥20% | Stress Δ ₹ | ExBest (All / Later) ₹ |
|---|---:|---:|---:|---:|---|---:|---:|
| `failed_followthrough` | -170,480.84 | -165,902.50 | -4,578.34 | -168,121.49 | 1/0 | -168,370.85 | -196,341.58 / -18,267.00 |
| `failed_thrust` | +63,810.87 | +22,721.65 | +41,089.22 | +40,521.25 | 1/0 | +75,684.22 | +39,737.39 / +20,339.84 |
| `premium_refusal` | -34,227.41 | -34,227.41 | +0.00 | +0.00 | 0/0 | -32,483.15 | -34,227.41 / +0.00 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 | +0.00 / +0.00 |
| `trend_conflict` | **+125,953.53** | +86,160.77 | +39,792.76 | +78,764.84 | **1/0** | +152,602.06 | +103,545.22 / +21,294.12 |
| `unconfirmed_recovery` | -65,831.84 | -60,975.10 | -4,856.74 | -453.84 | 2/0 | -28,443.36 | -93,173.69 / -29,450.39 |

- **No rule qualified (Doc 207/210: `NONE`)**: `spread_toll` was completely inert (`+0.00`); `failed_followthrough`, `premium_refusal`, and `unconfirmed_recovery` destroyed value.
- Only `trend_conflict` (`+₹125.95k` all, `36` avoided losers vs `25` refused winners) and `failed_thrust` (`+₹63.81k` all, though early ExBest `-₹1,351.83`) improved both halves. Yet both lost `1` `≥20%` runner (`1/0`) and still left Later 22d deeply negative (`-₹286,053.36` and `-₹284,756.90`), proving entry filtering alone cannot salvage this book.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Controls**: 45d avg/day (`+₹9,170.79`) exceeds `conductor` (`+₹4,868.36`, Δ `+₹4,302.43`), `futures_only` (`+₹3,091.18`, Δ `+₹6,079.61`), and `random_entry` (`-₹3,867.07`, Δ `+₹13,037.86`). However, this edge vanishes ex-best-2 (`-₹106,336.98`) and inverts in Later 23d (`-₹13,514.01/day` vs `random_entry` `-₹3,867.07/day`).
- **Clone Overlap**: `conductor_f7` shares **86.7% Jaccard exact-entry overlap (`412/462 vs 425`)** with `conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, and `conductor_alt`, and **83.5% (`410/462 vs 439`)** with `conductor_f8`. Daily P&L Pearson correlation vs `conductor` is `0.193` (and `0.019` vs `futures_only`, `-0.150` vs `random_entry`), driven by cash-path divergence on outlier days rather than independent signal alpha.
- **Overfitting Risk: `HIGH`** — Retaining `f7` based on one 17 Nov windfall, or patching it with post-hoc IST clock blocks (`09:45–11:59` / `14:00–14:59`) or CE-only rules, would curve-fit noise across a 6-way shadow clone cluster.

---

## 8. Ranked Concrete Improvement Proposals (If `sq_expand` Is Ever Re-Tested)

1. **Structural Entry Gate — Replace `rid=None` with `trend_conflict` + Box-Break Underlying Alignment (No Clock Walls)**
   - *Mechanism*: Decouple `sq_expand` from the `ts_c20_9y` shadow pool (or test only its marginal 50-trade delta) and enforce `trend_conflict` admission plus underlying directional confirmation before firing `sq_expand`.
   - *Expected Benefit*: `trend_conflict` delivered `+₹125,953.53` (`+₹86.2k` early, `+₹39.8k` later, `36` avoided losers) and directly curtails the `-₹499.2k` `30–119s` false-break bleed.
   - *Runner Risk*: **LOW-TO-MEDIUM** (`1/0` `≥20%` runner lost in replay; must preserve `≥67%` of runners).
   - *Execution/Fee Realism*: Cuts churn and fee drag (`~₹296/trade`), must be scored strictly on `sweep/sweep` fills.

2. **Exit Architecture — Close the `+5% to +17%` Peak-to-Loss Dead Zone & Re-Gate `COUNCIL FWD_TRAIL`**
   - *Mechanism*: Lower profit-lock arming from `+18%` to a fee-buffered `+8%` floor (`entry + round_trip_fees + 2%`) and suppress `COUNCIL FWD_TRAIL` until hold duration `≥120s` or structural box-midpoint breach (replacing raw `BE_LOCK` that nets `+₹221.98` on `+10.4%` peaks).
   - *Expected Benefit*: Directly targets the **82/158 Dec peak-to-loss reversals** (33 at `≥+5%`) and the **`-₹460,946.08` (`19.2%` win)** `COUNCIL FWD_TRAIL` bleed.
   - *Runner Risk*: **HIGH** — premature `+8%` locks can clip `≥20%` runners during normal pullback noise (e.g., `25250CE` dipped `-6.60 pts` before hitting `+40.5%`).
   - *Execution/Fee Realism*: Lock stops must execute at `sweep` bid depth, not `touch`, with slippage buffer.

3. **Adverse-Excursion & Spread-Scaled Risk Cap on `COUNCIL SL`**
   - *Mechanism*: Cap per-trade initial risk at the compression box opposite boundary (or `₹12,000` max loss/trade) and block entry when live bid-ask `sweep` depth cost exceeds `1.5%` of premium (fixing inert `spread_toll`).
   - *Expected Benefit*: Eliminates `-₹30k` to `-₹115.5k` single-trade `COUNCIL SL` blowups (`-₹1,145,240.19` total) and `17s–81s` instant stopouts.
   - *Runner Risk*: **MEDIUM** — tighter stops on volatile breakouts can increase whipsaw rate.
   - *Execution/Fee Realism*: Fast `17s–81s` stops face thin `sweep` liquidity; modeling `sweep` exit depth is mandatory.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Retire `conductor_f7` immediately. It adds zero independent alpha over the `conductor_ts` clone family (`86.7%` overlap), fails ex-best-2 (`-₹106.3k`), collapsed in Later 23d (`-₹310.8k`) and December (`-₹300.2k`), and relies on `57.1%` `touch` fills.

**Pre-Registered OOS Acceptance Bar (Mandatory if `sq_expand` is ever re-tested standalone with Proposals 1–3):**
- **Sample Size**: `N ≥ 30` consecutive new OOS sessions and `≥ 100` `sq_expand` trades (strictly `sweep/sweep` fill valuation).
- **Pass Metrics**: (1) After-fee net > `0` AND **ex-best-2 net > `0`**; (2) median day > `₹0`; (3) incremental net contribution over base `conductor` > `0`; (4) `≥ 67%` retention of `≥20%` runners vs baseline; (5) peak-to-loss reversal rate `< 35%` (vs `51.9%` in Dec).
- **Kill Criteria**: Immediate permanent retirement if rolling 15-session OOS net `< -₹75,000`, ex-best-2 `< ₹0` after 30 sessions, or Jaccard overlap with live `conductor` remains `> 70%`.
