<!-- Agent 036 | target=conductor_g1 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:09 IST -->

# Independent Research Report — Agent #036: `conductor_g1` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`, Overfitting Risk: `HIGH`).**  
`conductor_g1` is a tier-1 shadow variant of `conductor` (`02_conductor_and_summit`) that fails every robustness bar: it **underperforms** its unguarded parent `conductor` by **-₹824.51/day**, prints a **negative median day (-₹2,639.13)**, flips deeply **negative ex-best-2 (-₹138,566.26)**, loses **-₹38,790.01 under Strict whole-lot accounting**, and collapses from **+₹448,191.84** in Early 22d to **-₹266,218.49** in Later 23d (and **-₹91,438.92** in 21–24 Dec). This confirms Doc 192 §9's prior assessment (`Retire: safe now` — *"Room-to-level rule separates nothing"*).

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (after fees)** | **+₹181,973.35** | +₹448,191.84 | **-₹266,218.49** | **-₹91,438.92** | **-₹38,790.01** |
| **Gross P&L** | +₹280,267.00 | +₹499,138.25 | -₹218,871.25 | -₹85,943.00 | +₹26,893.75 |
| **Fees** | +₹98,293.65 | +₹50,946.41 | +₹47,347.24 | +₹5,495.92 | +₹65,683.76 |
| **Avg / Med Day** | +₹4,043.85 / **-₹2,639.13** | +₹20,372.36 / +₹7,529.55 | -₹11,574.72 / -₹5,782.74 | -₹22,859.73 / -₹12,454.38 | -₹1,212.19 / -₹2,819.55 |
| **G / R / Idle Days** | 20 / 23 / 2 | 12 / 10 / 0 | 8 / 13 / 2 | 2 / 2 / 0 | 12 / 18 / 2 |
| **Ex-Best-2 P&L** | **-₹138,566.26** | +₹127,652.23 | -₹348,677.22 | -₹102,697.73 | -₹297,741.22 |
| **Max Drawdown** | **-₹282,823.78** | -₹40,152.35 | **-₹282,823.78** | -₹102,697.73 | -₹247,890.37 |
| **Closes (W/L/F, Loss%)** | 333 (164/169/0, 50.8%) | 156 (90/66/0, 42.3%) | 177 (74/103/0, 58.2%) | 30 (11/19/0, 63.3%) | 235 (109/126/0, 53.6%) |
| **≥20% Runners / Sweep:Touch** | 26 / 137:247 | 13 / 50:136 | 13 / 87:111 | 2 / 19:11 | 18 / 109:159 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py`, `GUARDS` maps `"g1": "R-023"` (line 1416), and `AdaptiveConductor.__init__` seeds baseline pool guards as of `2026-11-17` (line 1775). Inside `AdaptiveConductor.admit` (lines 1915–1919):
- The guard applies **exclusively to Tier 1** (`if tier_of(m) != 1: return None`).
- For Tier-1 entries, it builds `w = dict(pe.get("weather_trig") or {}, **rules.derived(pe.get("weather_trig")))` and evaluates `rules.check_rule("R-023", w, ctx, None)`.

**Structural flaw in the tested mechanism:** `R-023` ("room to the nearest level") receives only spot-level trigger weather (`w`) and `ctx` with `None` passed for the strike/trade object. It **never translates spot room-to-level into strike-specific net premium payoff after order cost, delta/gamma sensitivity, and bid-ask sweep slippage**. Thus, the prior unverified hypothesis (*convert measured room to estimated premium payoff after order cost at the actual strike*) has **not** been implemented—and the implemented spot-only proxy degrades performance relative to `conductor`.

---

## 3. 45-Day Replay Stability

- **Extreme Front-Loading & OOS Collapse:** 100% of net profitability occurred in **Early 22d (+₹448,191.84)**; **Later 23d lost -₹266,218.49** (a **-₹714,410.33** half-to-half swing), with **21–24 Dec losing -₹91,438.92** (**63.3% loss rate**).
- **Outlier Concentration:** Removing the top 2 days (`2026-11-17` at **+₹212,308.72** and the second-best day at **+₹108,230.89**, together **+₹320,539.61**) leaves 43-day net at **-₹138,566.26**. Even excluding defective `2026-10-19` (`+₹195,042.50`, 15 closes), `conductor_g1` exhibits severe right-tail dependency alongside a negative median day (`-₹2,639.13`).
- **Strict Whole-Lot Failure:** Across the 32 strict-whole days, gross profit is only **+₹26,893.75**, which **+₹65,683.76** in fees turns into **-₹38,790.01** net (**-₹297,741.22** ex-best-2).
- **Fees & Fill-Basis Fragility:** Fees consume **35.1% of 45d gross profit** (`₹98,293.65 / ₹280,267.00`, averaging `₹295.18/trade`). Moreover, only **137 of 333 trades (41.1%)** are pure `sweep/sweep` fills; **196 trades (58.9%)** rely on optimistic `touch` execution on at least one leg (`sweep/touch`: 80, `touch/sweep`: 65, `touch/touch`: 51). Early 22d had only 50 `sweep` vs 136 `touch` readings, whereas Later 23d shifted to 87 `sweep` vs 111 `touch`—strongly suggesting Early 22d edge was inflated by touch-fill generosity. (Stale exits: `0`, gap trades: `0`.)

---

## 4. Trade-Level Forensics

### Exit Reasons & Hold Duration
- **Toxic Loss Drivers:** `COUNCIL SL` (`55t`, **0.0% win**, **-₹995,525.45**, avg **-₹18,100.46**) and `COUNCIL FWD_TRAIL` (`66t`, **19.7% win**, **-₹249,963.40**, avg **-₹3,787.32**) destroy **-₹1,245,488.85** across 121 trades. Fixed `STOP (premium -10.0% to -10.2%)` adds another **-₹131,560.03** across 13 trades (`0%` win).
- **Profit Concentration:** Nearly all gains stem from `COUNCIL TP` (`10t`, 100% W, **+₹596,378.05**), `COUNCIL TIME` (`12t`, 100% W, **+₹337,198.92**), `COUNCIL BE_LOCK` (`50t`, 98% W, **+₹195,780.16**), `COUNCIL STALL_LOCK` (`28t`, 100% W, **+₹164,596.41**), and `TARGET (+20.2%)` (`5t`, 100% W, **+₹93,888.39**). `COUNCIL STALL` (`25t`, 40% W) loses **-₹14,654.41**; `TIME (max hold 30 min)` (`21t`, 66.7% W) adds **+₹39,102.64**.
- **Hold-Duration Cliff:** Sub-2-minute trades suffer catastrophic adverse selection: `<30s` (`6t`, 50% W, **-₹35,308.12**) and `30–119s` (`44t`, **18% W**, **-₹443,765.56**), totaling **-₹479,073.68** in 50 trades. `120–599s` (`142t`, 48% W) loses **-₹140,760.16**. Only holds `600–1799s` (`116t`, 59% W, **+₹734,292.40**) and `>=1800s` (`25t`, 68% W, **+₹67,514.79**) make money.

### Regimes, Side, Monthly Drift & IST Windows
- **Regimes:** Only `WARMING` (`31t`, 20W/11L, **+₹214,576.31**, ex-best `+₹124,725.01`, strict `+₹75,965.61`) and `DIRECTIONAL` (`111t`, 56W/55L, **+₹174,839.60**, strict `+₹161,526.78`, though **-₹18,118.49 ex-best**) are net positive. `COMPRESSION` (`59t`, `+₹9,744.55`) collapses to **-₹86,839.72 ex-best** and **-₹172,201.06 strict**. `UNCERTAIN` (`64t`, `-₹109,079.27`), `BREAKOUT` (`9t`, `-₹60,883.36`), `RANGE` (`56t`, `-₹26,019.69`), and `EXHAUSTION` (`3t`, `-₹21,204.79`) lose **-₹217,187.11** combined.
- **CE vs PE:** `CE` carries the book (`159t`, 53% W, **+₹236,005.20**), while `PE` bleeds (`174t`, 46% W, **-₹54,031.85**).
- **Monthly Decay:** `2026-10` (`60t`, 52% W, **+₹92,957.51**) -> `2026-11` (`138t`, 54% W, **+₹316,711.82**) -> `2026-12` (`135t`, 43% W, **-₹227,695.98**).
- **IST Time-of-Day (Do Not Hardcode Clock Walls):** `09:15–09:44` (`46t`, 59% W, **+₹259,394.40**) and `12:00–13:59` (`105t`, 56% W, **+₹365,631.90**) make all the money, while `09:45–10:29` (`60t`, 35% W, **-₹106,381.22**), `10:30–11:59` (`78t`, 47% W, **-₹111,858.45**), and `14:00–14:59` (`44t`, 45% W, **-₹224,813.28**) lose **-₹443,052.95**. This bimodal split is a classic overfitting trap if patched with clock cutoffs rather than structural regime/volatility gating.

### Top 5 Winners / Losers (45d)
- **Winners:** `2026-10-27 22700CE` (686s, `COUNCIL TP`) **+₹92,933.46**; `2026-11-17 25450PE` (270s, `COUNCIL TP`) **+₹82,162.68**; `2026-11-17 25400CE` (900s, `COUNCIL TIME`) **+₹82,126.26**; `2026-11-17 25350CE` (900s, `COUNCIL TIME`) **+₹75,200.63**; `2026-12-08 26150PE` (626s, `COUNCIL TP`) **+₹75,031.45**.
- **Losers:** `2026-11-17 25450CE` (390s, `COUNCIL SL`) **-₹68,247.53**; `2026-10-27 22750PE` (32s, `COUNCIL SL`) **-₹44,414.85**; `2026-12-01 25900PE` (81s, `COUNCIL SL`) **-₹40,999.35**; `2026-10-27 22650PE` (17s, `COUNCIL SL`) **-₹40,284.69**; `2026-10-27 22700CE` (75s, `COUNCIL SL`) **-₹40,030.53**. (4 of 5 top losers exited in 17–81 seconds.)

---

## 5. December Live Paper Record & Peak-to-Loss Reversals

Across `data/paper/2026-12-*.json` (**112 trades over 18 active days**), unrealized profit leakage is systemic:
- **58 of 112 trades (51.8%)** had `peak_pts > 0` and closed negative, including **22** reaching `≥+5%`, **6** reaching `≥+10%`, and **3** reaching `≥+15%`.
- **7 of 18 active days (38.9%)** reached a positive closed daily balance and finished red: e.g., `2026-12-16` (`+₹4,719.00` peak -> `-₹1,332.50` gross), `2026-12-17` (`+₹19,578.00` -> `-₹2,115.75` gross), and `2026-12-23` (`+₹18,860.02` -> `-₹5,084.57` net). Even green days suffered severe give-backs: `2026-12-24` (`+₹20,810.44` -> `+₹6,321.02` net) and `2026-12-28` (`25350PE` hit `+20.6%` target for `+₹16,032.28`, then `25300PE` lost `-₹14,662.16` in 65s via `-10.7%` stop after a `+0.5%` peak, leaving `+₹1,370.12`). Meanwhile `2026-12-22` bled **-₹63,355.50** gross (`19t`, `+₹0.00` peak; replay `-₹74,962.64` net).
- **Autopsy:** `BE_LOCK` and `STALL_LOCK` fail to protect `+5%` to `+15%` excursions while `COUNCIL FWD_TRAIL` (19.7% W) and `COUNCIL SL` hold full downside risk until reversal.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

| Rule | 45d Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | Stress Δ ₹ | Lost/Add ≥20% | Avoided L / Refused W | Verdict |
|---|---:|---:|---:|---:|---:|---|---|---|
| `trend_conflict` | **+92,976.84** | +62,306.98 | +30,669.86 | +32,530.67 | +119,580.74 | **1/0** | 33 / 25 | Best filter, but Later still -₹235.5k & Strict -₹6.3k; kills 1 runner |
| `failed_thrust` | **+49,910.78** | +28,941.88 | +20,968.90 | +12,012.54 | +59,404.70 | 0/0 | 13 / 10 | Doc 207 pick; Later still -₹245.2k, Strict ExBest -₹6.8k, +1/+2 red days |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0 / 0 | Inactive (0 triggers) |
| `premium_refusal` | -33,444.63 | -33,444.63 | +0.00 | -1,575.86 | -31,580.49 | 0/0 | 0 / 3 | Purely harmful (0/3) |
| `unconfirmed_recovery` | -52,338.56 | -70,290.70 | +17,952.14 | +4,527.61 | -20,500.47 | 1/0 | 34 / 39 | Destroys early edge; kills 1 runner |
| `failed_followthrough` | -57,433.53 | -75,087.82 | +17,654.29 | -63,409.24 | -57,226.95 | 1/0 | 0 / 0 | Cash-path bleed (-₹106,329.92) |

**Conclusion:** Only `trend_conflict` and `failed_thrust` improved both halves. Neither rescued the book: with `trend_conflict`, Later 23d remained **-₹235,548.63** and Strict remained **-₹6,259.34** (plus it sacrificed `1` `≥20%` runner).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Deficit:** 45d avg/day of **+₹4,043.85** beats `random_entry` (`-₹3,867.07`, Δ `+₹7,910.92`) and `futures_only` (`+₹3,091.18`, Δ `+₹952.67`), but **loses to unguarded `conductor` (`+₹4,868.36`, Δ `-₹824.51/day`)**.
- **Clone Overlap:** `conductor_g1` shares **81.0%** Jaccard exact-entry overlap with `conductor_g2` (`295/333` vs `326`) and **74.7%** with `conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, and `conductor_alt` (`324/333` vs `425`—97.3% of `conductor_g1`'s trades are a subset of those 425-entry books). Daily Pearson correlations are `0.277` (`conductor`), `0.131` (`futures_only`), and `-0.169` (`random_entry`).
- **Overfitting Risk (`HIGH`):** `g1` adds a single uncalibrated spot rule (`R-023`) on top of an already heavily tuned pool (`active_guards` as of 2026-11-17), relied on 58.9% touch-involved fills in Early 22d, and collapsed out-of-sample post-Nov 20.

---

## 8. Ranked Concrete Improvement Proposals

If the *room-to-level* hypothesis is ever revisited in a new candidate (rather than retiring `g1` outright):

1. **Rank 1 — Strike-Payoff-After-Cost `R-023v2` (Fix the Unimplemented Hypothesis):**
   - *Mechanism:* Pass actual strike LTP, delta/gamma, spread, and whole-lot fee drag (`~₹295/trade`) into `rules.check_rule("R-023", ...)` instead of `None`. Refuse Tier-1 entries whose estimated premium gain to the nearest level is `< max(2.5 × [fees + sweep_spread], +12% premium)`.
   - *Expected Benefit & Realism:* Eliminates low-payoff level-near trades that turn Strict gross (`+₹26.9k`) into net loss (`-₹38.8k`).
   - *Runner Risk:* Low–moderate; OTM runners could be clipped if delta expansion isn't modeled dynamically.
2. **Rank 2 — MFE Profit-Protection Ratchet & `COUNCIL FWD_TRAIL` Replacement:**
   - *Mechanism:* At `MFE ≥ +8%` premium, raise hard stop to `+1.5%` (covering fees + sweep exit cost); at `MFE ≥ +12%`, trail at `max(+4%, MFE - 6%)` while preserving `+20%`/`COUNCIL TP`. Audit/replace `COUNCIL FWD_TRAIL` (`19.7%` W, `-₹249,963.40`).
   - *Expected Benefit & Realism:* Targets the `22` `≥+5%` and `6` `≥+10%` Dec peak-to-loss reversals; must be tested on `sweep/sweep` + whole-lot fills to account for exit slippage in fast `<120s` reversals.
   - *Runner Risk:* **High if tightened below +8% MFE or <6% trail**, which would choke `≥20%` runners (`26` total).
3. **Rank 3 — Structural Entry Confirmation + `trend_conflict` Gate (No Clock Cutoffs):**
   - *Mechanism:* Adopt `trend_conflict` (`+₹92,976.84` 45d Δ, `+₹119,580.74` Stress Δ) and block Tier-1 chase entries into `UNCERTAIN`/`BREAKOUT`/`EXHAUSTION` regimes (`-₹191,167.42` net across 76 trades) unless spot + option momentum confirm over a brief post-trigger confirmation window, cutting `<120s` `COUNCIL SL` wipeouts (`-₹479,073.68`).
   - *Runner Risk:* Moderate (`trend_conflict` cost `1/26` `≥20%` runners).

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation:** **`RETIRE_CANDIDATE`**. Keep `conductor` / superior non-degraded variants instead of maintaining a clone that subtracts `-₹824.51/day` and loses `-₹266,218.49` in the second half.
- **Pre-Registered OOS Acceptance Bar (only if `R-023v2` + ratchet are re-tested as a fresh candidate):**
  - **Sample Size:** Minimum **40 non-overlapping OOS sessions** (≥200 closed trades) evaluated strictly on `sweep/sweep` + **whole-lot after-fee** accounting.
  - **Success Metrics:** (1) Avg/day **> parent `conductor` by ≥+₹1,500/day**; (2) Positive median day (`> ₹0`) and positive **Ex-best-2 P&L**; (3) Max DD **≤ 25% of OOS net profit**; (4) `≥20%` runner retention **≥ 85%** of parent `conductor`; (5) Dec-style `≥+5%` peak-to-loss reversals reduced below **10% of trades**.
  - **Kill Criteria:** Immediate retirement if cumulative OOS net drops below `-₹50,000`, if strict whole-lot net lags parent `conductor` after 20 sessions, or if `sweep/sweep` win rate on `<120s` holds remains `< 30%`.
