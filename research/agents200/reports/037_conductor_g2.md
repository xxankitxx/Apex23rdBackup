<!-- Agent 037 | target=conductor_g2 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:08 IST -->

# Agent 037 Audit: `conductor_g2` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`, Overfitting Risk: `HIGH`).**  
`conductor_g2` has no standalone edge. Its 45-day after-fee net profit of **+₹185,937.22** relies entirely on two outlier days (ex-best-2 is **-₹102,192.72**; median day is **-₹2,059.89**), collapses by **-₹29,201.60/day** from Early 22d (**+₹19,057.20/day**) to Later 23d (**-₹10,144.40/day**), suffers a **-₹298,666.98** max drawdown (nearly 3× the ₹1,00,000 daily reset capital), retains only **+₹7,856.47** (**+₹245.51/day**) across 32 Strict whole days, underperforms parent `conductor` by **-₹736.42/day**, and shares **317/326** entries (73.0% Jaccard) with five `conductor_*` clones while running a bugged `R-024` filter.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (After Fees)** | +₹185,937.22 | +₹419,258.49 | -₹233,321.27 | -₹56,071.53 | +₹7,856.47 |
| **Gross P&L / Fees** | +₹277,998.50 / ₹92,061.28 | +₹468,858.00 / ₹49,599.51 | -₹190,859.50 / ₹42,461.77 | -₹48,841.00 / ₹7,230.53 | +₹68,155.75 / ₹60,299.28 |
| **Avg / Median Day** | +₹4,131.94 / -₹2,059.89 | +₹19,057.20 / +₹5,453.12 | -₹10,144.40 / -₹9,185.15 | -₹14,017.88 / -₹11,782.51 | +₹245.51 / -₹6,541.05 |
| **G / R / Idle Days** | 20 / 24 / 1 (44.4% G) | 12 / 10 / 0 (54.5% G) | 8 / 14 / 1 (34.8% G) | 1 / 3 / 0 (25.0% G) | 11 / 20 / 1 (34.4% G) |
| **Ex-Best-2 Net P&L** | -₹102,192.72 | +₹141,233.96 | -₹336,933.97 | -₹57,618.45 | -₹280,273.47 |
| **Max Drawdown** | -₹298,666.98 | -₹38,585.91 | -₹298,666.98 | -₹61,402.54 | -₹279,010.92 |
| **Closes (W/L, Loss%)** | 326 (165/161, 49.4%) | 161 (93/68, 42.2%) | 165 (72/93, 56.4%) | 29 (14/15, 51.7%) | 221 (105/116, 52.5%) |
| **≥20% Runners / Sweep:Touch** | 21 / 135:247 | 12 / 52:139 | 9 / 83:108 | 2 / 18:12 | 14 / 102:157 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Code Architecture (`apex/engine/conductor.py`)**: `GUARDS = {"g1": "R-023", "g2": "R-024", "g3": "R-025", "g4": "R-026"}` (L1416). On initialization (L1775), `g2` inherits the live pool frozen at `2026-11-17` (with `activation_decisions=[]`). In `AdaptiveConductor.admit` (L1915–1919), when `tier_of(m) == 1`, `g2` evaluates `rules.check_rule("R-024", w, ctx, None)` using `weather_trig` and `rules.derived(weather_trig)` ("room to the session extreme"); non-Tier-1 signals bypass `R-024` (`return None`).
- **Prior Baseline & Known Defect (Doc 192 §9)**: Across an earlier 30-session sweep (12 Nov–24 Dec), `g2` lost **116 of 189** trades (17/25 losing days, avg **-0.83**, ex-best-2 **-1.58**) and was labeled **`Retire: safe now`**. Doc 192 §9 identified a structural defect: `R-024` refuses entries that have *just broken* the day's extreme because room to the extreme turns negative.
- **Unverified Hypothesis**: Separating previously rejected extremes from first visits and admitting re-breaks only on expanding fixed-strike bid support remains untested in code; Doc 207/210 tested `failed_thrust` instead, which **`failed later checks`**.

---

## 3. 45-Day Replay Stability

1. **Extreme Outlier & Right-Tail Dependency**: Excluding defective `2026-10-19` (+₹195,042.50, 15 closes), `2026-11-17` alone generated **+₹219,874.47** (118.2% of the entire 45d net P&L). Removing the top 2 days drops 45d net by **-₹288,129.94** to **-₹102,192.72**, and Strict whole-day ex-best-2 collapses to **-₹280,273.47**.
2. **In-Sample vs Out-of-Sample Collapse**: Early 22d (≤20 Nov, overlapping the `2026-11-17` pool freeze) earned **+₹419,258.49** (57.8% win rate, Max DD **-₹38,585.91**). Later 23d (≥23 Nov) lost **-₹233,321.27** (43.6% win rate, **-₹190,859.50** gross, Max DD **-₹298,666.98**), culminating in **-₹56,071.53** during 21–24 Dec (avg **-₹14,017.88/day**).
3. **Fee & Fill-Quality Fragility**: Fees of **₹92,061.28** consume **33.1%** of 45d gross profit and **88.5%** of Strict 32d gross profit (**₹60,299.28** vs **+₹68,155.75**). Fill-basis audit (`sweep/sweep`: 135, `touch/sweep`: 64, `sweep/touch`: 71, `touch/touch`: 56) shows **58.6% (191/326)** of trades depend on optimistic `touch` fills on at least one leg; only 41.4% are verified `sweep/sweep` fills.

---

## 4. Trade-Level Forensics

- **Exit Reasons**: Two exit buckets bleed catastrophically: `COUNCIL SL` (46t, 0.0%W, **-₹805,489.61**, avg **-₹17,510.64**) and `COUNCIL FWD_TRAIL` (64t, 17.2%W, **-₹289,269.73**, avg **-₹4,519.84**), plus three fixed `-10%` `STOP` buckets (15t, 0.0%W, **-₹150,742.64**) and `COUNCIL STALL` (27t, 44.4%W, **-₹12,475.14**). Profitability is carried by rare tail holds: `COUNCIL TP` (8t, 100%W, **+₹462,362.91**), `COUNCIL TIME` (11t, 100%W, **+₹346,081.02**), `COUNCIL STALL_LOCK` (35t, 100%W, **+₹207,924.11**), `COUNCIL BE_LOCK` (45t, 97.8%W, **+₹153,492.73**), `TARGET +20.1%` (5t, **+₹86,771.36**), and `TIME 30m` (26t, 65.4%W, **+₹47,222.34**).
- **Regimes**: Only `DIRECTIONAL` survives strict and ex-best checks (113t, **+₹212,271.88**, Ex-best **+₹20,700.20**, Strict **+₹182,092.03**, 9 `≥20%` runners). `WARMING` (+₹114,276.44) turns negative on Strict (**-₹17,941.42**); `COMPRESSION` (+₹65,303.78) is negative ex-best (**-₹488.69**) and Strict (**-₹84,674.48**). Major bleeds occur in `UNCERTAIN` (56t, **-₹157,786.12**, Ex-best **-₹179,911.59**), `RANGE` (57t, **-₹23,160.34**, Ex-best **-₹50,436.56**), and `BREAKOUT` (6t, **-₹14,194.12**, Ex-best **-₹51,605.83**).
- **CE vs PE & Monthly Drift**: Trade counts are balanced (`161 CE` at 52%W, **+₹137,384.64** vs `165 PE` at 50%W, **+₹48,552.58**). Monthly P&L decays sharply after November: `2026-10` **+₹36,232.16** (61t, 51%W) → `2026-11` **+₹374,785.56** (136t, 57%W) → `2026-12` **-₹225,080.50** (129t, 44%W, fees ₹34,048.75).
- **IST Time-of-Day & Hold Duration**: `09:15–09:44` (**+₹171,340.70**, 57%W) and `12:00–13:59` (**+₹459,427.53**, 60%W) offset toxic losses in `09:45–10:29` (**-₹155,194.41**, 33%W), `10:30–11:59` (**-₹91,889.02**, 49%W), and `14:00–14:59` (**-₹197,747.58**, 47%W). *Caution: cutting intraday windows based on this bimodal split is high-overfit clock-fitting.* By hold duration, `30–119s` trades suffer a 17% win rate and lose **-₹390,905.85** (36t), whereas `600–1799s` (119t, 60%W) earn **+₹657,582.61**.
- **Top 5 Winners / Losers**: Winners are concentrated on `2026-11-17` (`25400CE` **+₹84,339.01**, `25450PE` **+₹84,072.10**, `25350CE` **+₹77,932.44**), `2026-12-01` (`26050PE` **+₹72,685.56**), and `2026-11-09` (`25000PE` **+₹68,884.15**). All 5 worst losers are rapid `COUNCIL SL` hits: `2026-11-17 25450CE` (390s, **-₹69,963.34**), `2026-12-01 25900PE` (81s, **-₹47,707.86**), `2026-12-01 25950PE` (174s, **-₹33,858.66**), `2026-10-27 22750PE` (32s, **-₹30,911.66**), and `2026-11-09 24900CE` (194s, **-₹30,641.15**).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across **110** December paper trades (18 active days), **56 trades (50.9%)** reached positive `peak_pts > 0` before closing negative — including **22** reaching `≥+5%` MFE, **5** reaching `≥+10%`, and **3** reaching `≥+15%`. At the session level, **7 of 18** active December days flipped from positive closed balance to red (e.g., `2026-12-17`: peak **+₹19,578.00** → close **-₹2,115.75**; `2026-12-22`: peak **+₹19,292.00** → close **-₹12,532.00**; `2026-12-23`: peak **+₹18,860.02** → close **-₹5,084.57**). On `2026-12-28`, `25350PE` hit `+20.6%` (`+₹16,032.28`), after which `25300PE` stopped at `-10.7%` in 65 seconds (**-₹14,662.16**), wiping out 91.5% of the day's peak to finish **+₹1,370.12**.

**Autopsy**: `conductor_g2` lacks an intermediate post-MFE fee-covered floor between `+5%` and `+15%` MFE while holding wide `COUNCIL SL` and bleeding `COUNCIL FWD_TRAIL` (17.2%W) exits. In choppy December regimes, initial `+5%` to `+15%` spikes mean-revert through entry into `-10%` / `COUNCIL SL` stops, and subsequent entries give back early session gains.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

| Rule | All 45d Δ ₹ | Early 22d Δ ₹ | Later 23d Δ ₹ | Strict 32d Δ ₹ | Stress Δ (All) | Lost/Add ≥20% | AvoidedL / RefusedW | Verdict |
|---|---:|---:|---:|---:|---:|---|---|---|
| `trend_conflict` | **+114,425.92** | +69,771.91 | +44,654.01 | +68,586.25 | +145,000.62 | **1/0** | 38/29 | Helps both halves; Later still -₹188.7k |
| `failed_thrust` | +52,513.53 | +27,314.70 | +25,198.83 | +12,956.59 | +63,735.41 | 0/0 | 15/12 | Strict ExBest -₹5,874.78; failed later checks |
| `failed_followthrough` | -63,180.84 | -81,649.89 | +18,469.05 | -63,866.16 | -62,061.82 | 1/0 | 0/0 | CashPath -₹104,590.69; net harmful |
| `unconfirmed_recovery` | -89,233.42 | -85,957.97 | -3,275.45 | -17,463.33 | -50,748.07 | 2/0 | 38/46 | Refuses more winners than losers |
| `premium_refusal` | -33,444.63 | -33,444.63 | +0.00 | -1,575.86 | -31,580.49 | 0/0 | 0/3 | Cuts 3 Early winners only |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0/0 | Inactive |

Only `trend_conflict` improved Early, Later, Strict, and Stress deltas (+₹114.4k total, ExBest +₹90,838.50, Direct +₹95,560.76, CashPath +₹18,865.16), though it clipped 1 `≥20%` runner and still left Later 23d at **-₹188,667.26**. `failed_thrust` added positive deltas in both halves without losing `≥20%` runners, but had marginal selectivity in Later (`6/6`) and Strict (`10/10`), added +1 red day in both Later and Strict, posted negative Strict ExBest (**-₹5,874.78**), and was already rejected by Doc 207/210.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks**: `conductor_g2` (**+₹4,131.94/day**) trails parent `conductor` (**+₹4,868.36/day**) by **-₹736.42/day**, while beating `futures_only` (+₹3,091.18/day, **+₹1,040.76/day**) and `random_entry` (-₹3,867.07/day, **+₹7,999.01/day**). Daily Pearson correlations are `0.217` vs `conductor`, `-0.043` vs `futures_only`, and `-0.117` vs `random_entry`.
- **Clone Overlap**: `conductor_g2` is a redundant subset of the main conductor cluster, sharing **81.0%** Jaccard overlap with `conductor_g1` (295/326 vs 333) and **73.0%** with `conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, and `conductor_alt` (317/326 vs 425 — **97.2%** of `g2`'s trades come from that identical 425-trade pool).
- **Overfitting Risk (`HIGH`)**: Positive full-sample P&L hinges on 2 outlier days (ex-best-2 **-₹102.2k**), collapses out-of-sample after the `2026-11-17` pool freeze (**-₹233.3k** Later 23d), evaporates on Strict whole days (**+₹7.9k**), relies 58.6% on `touch` fills, and embeds an inverted `R-024` rule.

---

## 8. Ranked Concrete Improvement Proposals

1. **Repair `R-024` Negative-Room Inversion (Fresh Break vs Rejected Extreme Tagging)**: Modify `R-024` in `rules.check_rule` so negative room immediately after a fresh session-extreme break is *not* refused when `sweep` bid depth expands, restricting the room guard solely to re-tests of previously rejected extremes without bid-depth growth. *Expected benefit*: stops blocking valid momentum breaks (`BREAKOUT` -₹14.2k; Doc 192 §9 root cause). *Runner risk*: Low (admits early breakouts feeding `COUNCIL TP`/`TIME`). *Execution realism*: Bid-depth expansion must be measured on `sweep` book depth, not `touch` top-of-book ticks.
2. **Enforce `trend_conflict` Gate on Tier-1 Admissions**: Wire `trend_conflict` into `g2`'s `admit` path to block counter-trend trades in `UNCERTAIN` (**-₹157.8k**) and `30–119s` fast-stop clusters (**-₹390.9k**). *Expected benefit*: +₹114.4k replay lift (+₹44.7k Later, +₹145.0k Stress Δ, -67 trades saving ~₹18.9k in fees). *Runner risk*: Moderate (cost 1 `≥20%` runner). *Execution realism*: Stress Δ > Base Δ confirms robustness under worse fills.
3. **Replace `COUNCIL FWD_TRAIL` Bleed with an `+8%`–`+10%` MFE Fee-Covered Ratchet**: Once bid MFE reaches `+8%` to `+10%`, raise the hard exit floor to `+1%` net-of-fees rather than letting `COUNCIL FWD_TRAIL` (17.2%W, **-₹289.3k**) or `COUNCIL SL` swallow `≥+5%` spikes (56/110 Dec peak-to-loss trades, 22 at `≥+5%`). *Expected benefit*: cuts Dec-style peak reversals and `7/18` green-to-red day flips. *Runner risk*: High if armed too early (`+5%`); arming at `+8–10%` protects `≥20%` runners (`+808k` from `TP`/`TIME`). *Execution realism*: Evaluate ratchet and exit fills strictly against `sweep` bid depth.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** `conductor_g2` should be retired immediately from promotion consideration. It is a high-overlap (97.2% shared entries), lower-expectancy (-₹736.42/day) subset of `conductor` with a broken `R-024` rule, negative ex-best-2 (-₹102.2k), and severe OOS decay (-₹233.3k).

If the underlying hypothesis (Proposals #1 + #2 + #3) is ever re-tested as a new shadow, it must pass a **pre-registered OOS bar** on **≥30 fresh Strict whole-day sessions** using **100% `sweep/sweep` fills after fees**:
- **Pass criteria**: Net avg/day ≥ **+₹3,000/day** AND beats parent `conductor` by ≥ **+₹500/day**; Ex-best-2 net **> ₹0**; Max DD **< ₹1,00,000**; retention of **≥85%** of parent `≥20%` runners.
- **Hard kill criteria**: Retire permanently if cumulative OOS net falls below **-₹75,000** at any point, `30–119s` hold win rate stays **<25%**, or Later-half OOS ex-best-2 is negative.
