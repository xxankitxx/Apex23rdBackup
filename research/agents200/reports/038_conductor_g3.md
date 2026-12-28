<!-- Agent 038 | target=conductor_g3 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:19 IST -->

# Independent Research Report #038 — `conductor_g3` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE`** (Confidence: `HIGH` · Overfitting Risk: `HIGH`).  
`conductor_g3` is a near-clone shadow variant (`76.6%` exact-entry Jaccard overlap with five sibling `conductor_*` shadows) whose entire 45-day profit (`+₹477,604.62`) is an Early-22d artifact (`+₹669,457.95`) heavily concentrated in two outlier days (`68.6%` of total P&L) and `touch`-dependent fills (`58.0%` of trades). In the out-of-sample Later 23d it collapsed to **`-₹191,853.33`** (`Max DD -₹307,665.73`, `3.08×` the `₹1,00,000` daily capital), and under **Strict whole-lot** accounting it is net negative (**`-₹17,436.85`**, ex-best-2 **`-₹162,700.72`**). This confirms Doc 192 §9's prior assessment (`"No put after VIX fell: separates nothing"` — `"Retire: safe now"`).

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net (after fees) ₹** | +477,604.62 | +669,457.95 | -191,853.33 | -100,438.06 | -17,436.85 |
| **Gross ₹** | +582,536.50 | +727,870.00 | -145,333.50 | -94,493.75 | +50,358.75 |
| **Fees ₹** | +104,931.88 | +58,412.05 | +46,519.83 | +5,944.31 | +67,795.60 |
| **Avg / Med per day ₹** | +10,613.44 / +2,419.00 | +30,429.91 / +9,876.53 | -8,341.45 / -13,471.02 | -25,109.51 / -27,495.93 | -544.90 / -2,525.38 |
| **Ex-best-2 ₹** | +149,736.68 | +341,590.01 | -276,230.58 | -103,514.70 | -162,700.72 |
| **Max Drawdown ₹** | -307,665.73 | -17,544.67 | -307,665.73 | -123,813.90 | -293,631.48 |
| **G/R/Idle & Loss%** | 23/21/1 (45.9%) | 14/8/0 (36.7%) | 9/13/1 (55.0%) | 1/3/0 (67.7%) | 13/18/1 (50.2%) |
| **Closes / ≥20% Runners** | 338 / 27 | 169 / 14 | 169 / 13 | 31 / 2 | 239 / 19 |
| **Best / Worst Day ₹** | +209,686.37 / -68,822.04 | +209,686.37 / -13,734.10 | +43,046.45 / -68,822.04 | +23,375.84 / -68,822.04 | +97,721.52 / -68,822.04 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py` (`GUARDS` line 1416 and `AdaptiveConductor.admit` lines 1915–1919):
- `GUARDS` maps `"g3": "R-025"`.
- In `AdaptiveConductor.admit`, policies in `GUARDS` act as shadow-only add-on filters on top of the frozen `conductor` pool state (line 1775 freezes live pool guards as of `2026-11-17` with `activation_decisions=[]`).
- Specifically, when `tier_of(m) == 1`, `admit` constructs `w = dict(pe.get("weather_trig") or {}, **rules.derived(pe.get("weather_trig")))` and returns `rules.check_rule("R-025", w, ctx, None)`. Non-tier-1 books return `None` (unfiltered by `g3`).
- **Functional rule (`R-025`)**: Refuses `PE` (put) entries on tier-1 books after a broad VIX fall.
- **Unverified prior hypothesis vs Doc 192 baseline**: A prior candidate hypothesis proposed comparing broad VIX direction against same-expiry fixed-delta put skew (allowing puts only on fresh, rising local skew). However, Doc 192 §9's 30-session sweep (12 Nov–24 Dec) already established that the broad `R-025` rule `"separates nothing"` (`lost 115 of 196`, `15 of 26` losing days, avg `-0.18`, ex-best2 `-1.04`, prior label `"Retire: safe now"`).

---

## 3. 45-Day Replay Stability

Excluding defective `2026-10-19` (`+₹120,814.67`, 13 closes; 1 stale exit, 0 gap trades across valid fills):
1. **Severe Regime/Time Instability**: Early 22d averaged **`+₹30,429.91/day`** (`Max DD -₹17,544.67`, 36.7% trade loss rate); Later 23d flipped to **`-₹8,341.45/day`** (`Max DD -₹307,665.73`, 55.0% loss rate) — a **`-₹38,771.36/day`** structural collapse despite identical trade counts (`169` vs `169`) and nearly identical `>=20%` runner counts (`14` vs `13`). Loss acceleration worsened into `21–24 Dec` (`-₹25,109.51/day`, `67.7%` trade loss rate).
2. **Outlier Concentration**: Removing just the best 2 days (`Ex-best-2`) slashes 45d net from `+₹477,604.62` to `+₹149,736.68` (`-₹327,867.94`, meaning **68.6%** of all net profit came from 2 days). In Later 23d, `Ex-best-2` plunges to **`-₹276,230.58`**.
3. **Strict Whole-Lot & Fill-Basis Fragility**: On **Strict whole** (`32d`), gross profit shrinks to `+₹50,358.75`, which is completely wiped out by **`+₹67,795.60`** in fees to leave **`-₹17,436.85`** net (`Ex-best-2 -₹162,700.72`). Across all 45d fills (`142/259` reported in summary), exact fill-basis counts are `sweep/sweep: 142 (42.0%)`, `sweep/touch: 71 (21.0%)`, `touch/sweep: 62 (18.3%)`, and `touch/touch: 63 (18.6%)` — **58.0% (`196/338`)** of trades rely on at least one `touch` leg rather than sweep depth. Total 45d fees (`+₹104,931.88`) consume **18.0%** of gross profits (`+₹582,536.50`).

---

## 4. Trade-Level Forensics

### Exit Reasons & Risk Asymmetry
Profit relies on a tiny handful of right-tail exits (`COUNCIL TP`: 8 trades, 100%W, `+₹516,218.46`; `COUNCIL TIME`: 12t, 100%W, `+₹303,812.65`; `COUNCIL STALL_LOCK`: 39t, 100%W, `+₹270,634.63`; `COUNCIL BE_LOCK`: 49t, 98.0%W, `+₹214,564.15`; `TARGET +20.2%`: 5t, 100%W, `+₹91,779.12`; `TIME 30m`: 20t, 60.0%W, `+₹36,771.72`). Conversely:
- **`COUNCIL SL`** (43t, 0%W): **`-₹817,240.37`** (`-₹19,005.59/trade` avg loss), plus hard `-10%` `STOP` variants (`11t`, 0%W, `-₹118,059.73`) = **`-₹935,300.10`** across 54 stopped trades.
- **`COUNCIL FWD_TRAIL`** (65t, **20.0%W**): **`-₹257,760.41`** (`-₹3,965.54/trade`), making it a net negative trail mechanism (52 losers vs 13 winners).
- **`COUNCIL STALL`** (20t, 45.0%W): `-₹15,083.39`.

### Regimes (`results_shadow_regimes.csv`)
| Regime | Trades (W/L) | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---:|---:|---:|
| `DIRECTIONAL` | 107 (62/45) | +259,457.60 | +162,999.47 | 8 | +2,037.10 |
| `WARMING` | 38 (23/15) | +210,803.26 | +97,260.33 | 3 | +79,894.10 |
| `COMPRESSION` | 61 (32/29) | +109,648.55 | -1,812.63 | 4 | **-95,652.40** |
| `RANGE` | 51 (29/22) | +29,690.08 | -7,956.77 | 6 | +59,378.64 |
| `UNCERTAIN` | 50 (21/29) | -76,081.81 | -115,178.74 | 4 | -36,597.45 |
| `BREAKOUT` | 13 (6/7) | -68,766.97 | -120,168.60 | 1 | -37,293.74 |
| `EXHAUSTION` | 11 (5/6) | -2,156.92 | -23,498.25 | 1 | -4,213.93 |

Only `WARMING` and `RANGE` remain meaningfully positive in `Strict Net`; `COMPRESSION` collapses by `-₹205.3k` (`+₹109.6k` → `-₹95.7k`), and `DIRECTIONAL` drops to near-zero (`+₹2,037.10`). `UNCERTAIN` + `BREAKOUT` + `EXHAUSTION` lose `-₹147,005.70` net (`-₹78,105.12` strict).

### Side, Monthly Drift, IST Time, Hold Duration & Extremes
- **CE vs PE**: `CE`: `209t, 56%W, +₹304,052.50` (`+₹1,454.80/t`); `PE`: `129t, 52%W, +₹173,552.12` (`+₹1,345.37/t`). Despite `g3` targeting puts, `PE` and `CE` have nearly identical per-trade expectancy.
- **Monthly Decay**: `2026-10`: `67t, 63%W, +₹350,868.91`; `2026-11`: `142t, 61%W, +₹358,138.19`; `2026-12`: `129t, 43%W, -₹231,402.48`.
- **Entry IST**: `09:15-09:44` (`49t, 61%W, +₹270,163.28`), `09:45-10:29` (`73t, 48%W, +₹53,734.91`), `10:30-11:59` (`72t, 47%W, -₹91,051.77`), `12:00-13:59` (`106t, 59%W, +₹403,613.72`), `14:00-14:59` (`38t, 55%W, -₹158,855.52`). *(Flag: mid-morning and 14:00+ losses reflect volatility/theta-crush regimes; imposing arbitrary clock walls would be high-overfit.)*
- **Hold Duration**: `<30s`: `5t, 60%W, +₹18,387.98`; **`30-119s`: `40t, 25%W, -₹360,658.38`** (`-₹9,016.46/t`!); `120-599s`: `143t, 54%W, +₹30,914.01`; **`600-1799s`: `117t, 62%W, +₹681,083.61`**; `>=1800s`: `33t, 64%W, +₹107,877.40`.
- **Top 5 Winners** (sum **`+₹413,141.90`**, **86.5%** of total 45d net): `2026-10-27 22700CE` 686s `COUNCIL TP` `+107,810.37`; `2026-11-09 25000PE` 409s `COUNCIL TP` `+105,289.61`; `2026-10-26 22450CE` 705s `COUNCIL FWD_TRAIL` `+73,194.36`; `2026-12-01 25950CE` 244s `COUNCIL TP` `+65,340.64`; `2026-12-01 26050PE` 900s `COUNCIL TIME` `+61,506.92`.
- **Top 5 Losers** (sum `-₹231,998.07`, all `COUNCIL SL`, 3 within 66–81s): `2026-10-27 22700CE` 75s `-59,963.75`; `2026-11-09 24900CE` 194s `-48,143.64`; `2026-11-17 25450CE` 390s `-43,559.96`; `2026-12-01 25900PE` 81s `-40,389.48`; `2026-11-09 24900CE` 66s `-39,941.24`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `18` active Dec paper days (`113` trades):
- **`60` of `113` trades (`53.1%`)** had `peak_pts > 0` before closing negative: **`28` (`24.8%`)** peaked `>=+5%`, **`8` (`7.1%`)** peaked `>=+10%`, and **`4` (`3.5%`)** peaked `>=+15%` before flipping to a loss.
- **`5` Dec days** saw closed daily balance go `>0` then finish `<0` (e.g., `2026-12-23` peaked `+₹8,273.40` net and closed `-₹24,563.98`, a `-₹32,837.38` intraday reversal; `2026-12-22` bled `-₹58,178.25` gross across 18 trades without ever turning positive).
- **`2026-12-28` Autopsy** (`3` trades, close `+₹1,448.02 net_rs`):
  1. `09:21:00` `25300 PE`: peaked **`+12.80 pts (+10.4%)`**, dropped to `-12.75`, salvaged `COUNCIL BE_LOCK` for `+₹221.98` (near-zero after fees).
  2. `10:02:01` `25250 PE`: peaked **`+6.00 pts (+5.9%)`**, reversed to `-17.95` and `COUNCIL SL` for **`-₹19,468.24`**.
  3. `10:19:47` `25250 CE`: peaked `+55.65 pts (+40.5%)`, exited `LOCK` (`armed +18% at 10:43:37`, fell `10.1%` from best `192.30`) for `+₹20,694.28`.
- **Structural cause**: The account `LOCK` mechanism only arms at **`+18%`**, leaving the entire `+5%` to `+17.9%` zone unprotected against full `COUNCIL SL` (`-₹19k` average) or `FWD_TRAIL` whipsaw.

---

## 6. Audit of Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)

Note: Comparison base uses `44d` (`+₹462,593.79`), `early 22d` (`+₹669,457.95`), `later 22d` (`-₹206,864.16`), `strict 31d` (`-₹32,447.68`).

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Lost/Add ≥20% (All) | AvoidL/RefW (All) | Later ExBest ₹ |
|---|---:|---:|---:|---:|---|---|---:|
| `failed_thrust` | +26,889.39 | +11,819.17 | +15,070.22 | +21,979.83 | 0/0 | 10/6 | +8,328.61 |
| `trend_conflict` | +58,428.06 | +51,332.64 | +7,095.42 | +37,060.52 | 1/0 | 23/18 | -11,403.22 |
| `failed_followthrough` | -167,604.69 | -156,471.20 | -11,133.49 | -73,709.74 | 1/0 | 0/0 | -24,617.79 |
| `premium_refusal` | -29,840.25 | -29,840.25 | +0.00 | +0.00 | 0/0 | 0/2 | +0.00 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0/0 | +0.00 |
| `unconfirmed_recovery` | -82,404.95 | -85,128.43 | +2,723.48 | -25,428.47 | 2/0 | 27/31 | -21,994.63 |

- **`failed_thrust`** (Doc 207/210 selected rule) is the cleanest rule: positive across all four splits without losing a single `>=20%` runner (`0/0`), avoiding `10` losers vs `6` refused winners. However, Early `ExBest ₹` is **`-₹8,092.42`** (meaning early headline gain relied on cash-path/outlier luck), and Later 22d remains deeply negative at **`-₹191,793.94`** (`Strict: -₹10,467.85`).
- **`trend_conflict`** posts `+₹58.4k` overall and turns Strict positive (`+₹4,612.84`), **but** destroys 1 `>=20%` runner (`1/0`), drops to **`-₹11,403.22` Later `ExBest ₹`**, and leaves Later 22d at `-₹199,768.74`.
- All other rules (`failed_followthrough`, `premium_refusal`, `spread_toll`, `unconfirmed_recovery`) are either dead (`0` triggers) or net-destructive. **No isolated entry rule rescues `conductor_g3`.**

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day)**: `conductor` `+₹4,868.36` (account after fees), `futures_only` `+₹3,091.18` (rule after fees), `random_entry` `-₹3,867.07` (rule after fees). While `conductor_g3`'s full-period average (`+₹10,613.44/day`) beats `conductor` by `+₹5,745.08/day`, it underperforms `conductor` and `futures_only` catastrophically in Later 23d (`-₹8,341.45/day`) and Strict whole (`-₹544.90/day`).
- **Clone Overlap**: `conductor_g3` exhibits **`76.6%` exact-entry `(day, int_sec, key)` Jaccard overlap (`331/338` vs `425`)** with five sibling policies (`conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, `conductor_alt`) and **`74.4%` (`319/338` vs `410`)** with `conductor_xs`. Nearly 98% (`331/338`) of its entries are identical core conductor trades; daily Pearson correlation (`0.505` vs `conductor`, `0.308` vs `futures_only`, `-0.043` vs `random_entry`) diverges from `1.0` mainly via cash-path sequencing on single-slot days.
- **Overfitting Risk: `HIGH`**. Early-to-Later decay (`+₹30.4k/day` → `-₹8.3k/day`), extreme 2-day dependence (`68.6%`), `58.0%` touch-fill reliance, strict-whole unprofitability (`-₹17.4k`), and Doc 192's prior finding that `R-025` separates nothing confirm `conductor_g3` lacks durable independent edge.

---

## 8. Ranked Concrete Improvement Proposals (If Tested on Successor / Base `conductor`)

1. **Rank 1 — Tiered Intermediate Profit-Floor (`+8%` MFE → `+2%` Floor) & `FWD_TRAIL` Re-Calibration**
   - *Mechanism*: Arm a breakeven-plus-fees floor (`+2.0%` premium) once MFE reaches `+8.0%` (bridging the gap before the `+18%` `LOCK`), and tighten/replace `COUNCIL FWD_TRAIL` (20% win rate, `-₹257.8k` net) with structural adverse-excursion capping so early failures exit before `-10%`/`COUNCIL SL`.
   - *Benefit*: Directly addresses the `60/113` Dec peak-to-loss reversals (`28` at `>=+5%`) and `-₹817.2k` `COUNCIL SL` / `-₹360.7k` `30-119s` bleed.
   - *Runner-destruction risk*: `MEDIUM` — a `+2%` floor after `+8%` MFE may clip volatile `>=20%` runners that retrace deeply; track runner retention (`>=24/27`).
   - *Execution/fee realism*: Setting floor at `+2%` rather than `0%` preserves net expectancy after `₹310/trade` average fees on `strict whole` fills.

2. **Rank 2 — Retire `R-025` & Test Local Put-Skew Exception + `failed_thrust` + Structural Regime Gate**
   - *Mechanism*: Drop broad VIX-fall `R-025`; test (a) same-expiry fixed-delta local put-skew comparison (puts allowed only on fresh rising local skew at constant strike) combined with (b) `failed_thrust` entry filter (`+₹26.9k` all, `+₹15.1k` later, `0/0` runners lost) and (c) gating out `UNCERTAIN`/`BREAKOUT` states (`-₹144.8k` net, `-₹73.9k` strict).
   - *Benefit*: Eliminates arbitrary `R-025` cash-path noise while mechanically filtering low-follow-through entries without clock cutoffs.
   - *Runner-destruction risk*: `LOW-TO-MEDIUM` — `failed_thrust` loses `0` runners, though `UNCERTAIN`/`BREAKOUT` blocking sacrifices `5` runners and rising-skew puts carry higher entry IV.
   - *Execution/fee realism*: Reject local-skew rule immediately if it depends on strike shifting or degrades `strict whole` net.

3. **Rank 3 — Sweep-Depth Entry Liquidity Gate (Target `COMPRESSION` & `touch` Churn)**
   - *Mechanism*: Require minimum L1+L2 sweep-executable depth at entry (eliminating `touch`-only fills, especially inside `COMPRESSION` where `strict whole` collapses from `+₹109.6k` to `-₹95.7k`).
   - *Benefit*: Closes the `₹495k` gap between native replay (`+₹477.6k`) and strict whole (`-₹17.4k`) and cuts `30-119s` thin-book adverse selection (`-₹360.7k`).
   - *Runner-destruction risk*: `LOW-TO-MEDIUM` (`19/27` runners already survive strict whole).
   - *Execution/fee realism*: Enforces real `sweep/sweep` fills and prevents fee churn (`₹104.9k`) on illiquid entries.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`RETIRE_CANDIDATE`**. Decommission `conductor_g3` (`R-025`) from the live/shadow candidate roster immediately. Do not deploy capital or keep maintaining a `76.6%`-overlap near-clone whose Later 23d (`-₹191.9k`) and Strict whole (`-₹17.4k`) performance are negative. Channel Proposals 1–3 into the parent `conductor` / successor architecture instead.
- **Pre-Registered OOS Acceptance Bar (only if a successor variant incorporating Proposals 1–3 is tested)**:
  - **Sample size**: `>= 30` forward trading days and `>= 200` closed trades, evaluated strictly on **`strict_whole` + `sweep/sweep` `account_after_fees`** basis.
  - **Passing thresholds**: Net `> +₹150,000` (`>= +₹5,000/day`), `Ex-best-2 > ₹0`, win rate `>= 50%`, `Max DD < ₹100,000` (`< 1×` daily capital), Dec-style `>=+5%` peak-to-loss reversal rate `< 15%` of trades, and `+₹3,000/day` incremental alpha over unmodified `conductor` and `futures_only`.
  - **Kill criteria**: Immediate retirement if any rolling 15-session OOS window loses `>= ₹75,000` (`strict_whole`), if `Ex-best-2` is negative after 20 sessions, or if `>=20%` runner capture drops by `> 20%` vs baseline.
