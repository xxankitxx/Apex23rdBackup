<!-- Agent 066 | target=fade_switch_r002 | kind=original_book | cluster=08_fade_thr_controls_misc | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:35:50 IST -->

# Agent 066 Forensic Audit: `fade_switch_r002` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`)**

`fade_switch_r002` has **no standalone economic edge**. On a zero-slippage `source_fee_only` basis over 45 valid sessions, it nets **`-₹65,917.73`** (`-₹1,464.84/day`, `17G/27R/1I`), paying **`₹401,138.98`** in fees (**119.7%** of `+₹335,221.25` gross) and suffering a **`-₹347,846.00`** max drawdown (`3.48×` its ₹1,00,000 daily reset capital). Under realistic **depth-modeled execution** (`results_shadow_comparison.csv`, 43d), the baseline collapses to **`-₹484,706.51`** (`-₹11,272.24/day`), losing money across **every** sub-sample (`early`, `later`, and `strict`). Worse, **95.1%** of its entries (`1,357 / 1,427`) are exact clones of `fade_switch` (`63.0%` Jaccard overlap).

| Metric | Value (Basis / Sample) | Assessment |
|---|---|---|
| Native Net P&L | **`-₹65,917.73`** (`source_fee_only`, 45d) | Negative even with zero depth slippage |
| Depth-Modeled Base P&L | **`-₹484,706.51`** (43d `results_shadow_comparison.csv`) | Severe adverse-selection/slippage bleed (~₹419k worse than fee-only) |
| Gross P&L / Fees | `+₹335,221.25` / `+₹401,138.98` (45d) | Fees consume 119.7% of gross (`₹281.11/trade`) |
| Ex-Best-2 Days (45d) | **`-₹287,807.83`** | Apparent Dec recovery depends on 2 outlier sessions |
| Max Drawdown (45d) | **`-₹347,846.00`** (`3.48×` ₹1L daily cap) | Unacceptable tail risk for negative expectancy |
| Win / Loss / Flat (45d) | `709 / 717 / 1` (`50.2%` loss rate, 1,427 closes) | Payoff symmetry (`+₹5,734` win vs `-₹5,595` stop) cannot cover fees |
| Clone Overlap | **`63.0%` Jaccard** vs `fade_switch` (`1,357/1,427` vs `2,083`) | Strict near-copy; redundant book |
| Dec Peak-to-Loss Reversals | **`233 / 540` trades (`43.1%`)**; `8` days `>0` to `<0` | Structural lack of profit protection & whipsaw lockouts |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Cluster & Pointer**: `08_fade_thr_controls_misc` (`apex/engine/paper.py evaluate_fade_switch` and `apex/engine/rules.py r002`).
- **Exact Mechanics (Doc 209)**: Evaluates a **10-point impulse** and chooses to **FOLLOW** or **FADE** based on a **60-point threshold** on the **15-minute range**. On non-expiry trend patterns, the `r002` guard requires a **full hour of aligned direction** with **ER60 ≥ 0.35**.
- **Prior Unverified Hypothesis**: Restrict the pre-switch hourly-direction check to **FOLLOW** entries immediately before the switch signal forms while leaving **FADE** decisions untouched (risk: the switch itself may be the first valid reversal signal).
- **Prior Baseline & Rule Verdict**: Doc 192 §9 (30 sessions, 12 Nov–24 Dec) recorded `472` losses of `929`, `19/30` losing days, avg `-0.17`, ex-best-2 `-0.24`, flagging it as a *"near copy of fade_switch"* (`Retire: only with other changes`). Doc 207/210's selected rule (`unconfirmed_recovery`) received verdict **`failed later checks`**.

---

## 3. 45-Day Replay Stability

> **Critical Execution Caveat**: Section 1 uses `source_fee_only` (`feeOnlySameQtyPnl`: rule price minus fees, `0/0` sweep/touch fills, `{'source/source': 1427}`), excluding defective 19 Oct (`+₹98,249.14`, 48 closes; also 3 stale exits, 45 gap trades). Depth-modeled `Base ₹` from Section 4 is included for execution realism.

| Window | Days | Fee-Only Net ₹ | Gross ₹ | Fees ₹ | Avg/d ₹ | Med/d ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Depth-Modeled Base ₹ |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| **All 45d** | 45 | `-65,917.73` | `+335,221.25` | `+401,138.98` | `-1,464.84` | `-6,581.22` | `17/27/1` | `-287,807.83` | `-347,846.00` | **`-484,706.51`** (43d) |
| **Early (≤20 Nov)** | 22 | `-267,752.61` | `-81,162.25` | `+186,590.36` | `-12,170.57` | `-4,511.90` | `8/14/0` | `-321,901.64` | `-303,627.05` | **`-461,725.95`** (22d) |
| **Later (≥23 Nov)** | 23 | `+201,834.88` | `+416,383.50` | `+214,548.62` | `+8,775.43` | **`-10,325.54`** | `9/13/1` | **`-20,055.22`** | `-62,056.25` | **`-22,980.56`** (21d) |
| **21–24 Dec** | 4 | `+39,145.38` | `+73,966.75` | `+34,821.37` | `+9,786.34` | `+6,587.94` | `2/2/0` | `-31,313.78` | `-31,313.78` | — |
| **Strict Whole** | 32 | `+208,241.14` | `+505,271.00` | `+297,029.86` | `+6,507.54` | **`-196.00`** | `15/16/1` | **`-13,648.96`** | `-109,390.29` | **`-134,250.28`** (30d) |

**Stability Verdict**: The apparent `Early` → `Later` turnaround (`-₹267.8k` to `+₹201.8k`) is an illusion of zero-slippage pricing and two outlier days:
1. Even in `Later 23d`, **median daily P&L is `-₹10,325.54`** (worse than `Early`'s `-₹4,511.90`), only `9/22` active days are green, and **Ex-best-2 is `-₹20,055.22`** (`2026-12-08` alone contributed `+₹124,062.59`).
2. `Strict Whole` (`+₹208,241.14` fee-only) also collapses to **`-₹13,648.96` ex-best-2** and **`-₹134,250.28`** under depth-modeled execution.
3. `Later 21d` under depth-modeled execution is still **`-₹22,980.56`**. There is **no** positive depth-modeled window. (Native replay logs `0` `≥20%` runners; regime shadow logs 5 across regimes and 43d shadow logs `2` lost by filters.)

---

## 4. Trade-Level Forensics (45d Non-Defect Fills)

### Exit Reasons
| Reason | Trades | Share | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|---:|
| `STOP` | 521 | 36.5% | 0.0% | `-2,914,889.71` | `-5,594.80` | `+138,177.46` |
| `TARGET` | 492 | 34.5% | 99.4% | `+2,821,019.04` | `+5,733.78` | `+142,961.46` |
| `HOLD-LIMIT` | 414 | 29.0% | 49.5% | `+27,952.94` | **`+67.52`** | **`+120,000.06`** |

- **Payoff & Churn Trap**: `TARGET` (`+₹5,733.78`) and `STOP` (`-₹5,594.80`) have near-1:1 payoff (`1.025:1`), yet `STOP` triggers more often (`521` vs `492`, `-₹93,870.67` net). Meanwhile, `29.0%` of trades expire at `HOLD-LIMIT` for `+₹67.52/trade` net while burning `+₹120,000.06` in fees.

### Regimes (`results_shadow_regimes.csv`)
| Regime | Dates | Trades | W/L | Net ₹ | Ex-Best ₹ | ≥20% | Strict Net ₹ |
|---|---:|---:|---|---:|---:|---:|---:|
| `DIRECTIONAL` | 41 | 283 | 135/148 | **`-163,051.13`** | `-196,479.26` | 2 | `-104,079.66` |
| `RANGE` | 42 | 348 | 157/191 | **`-116,650.56`** | `-202,576.72` | 0 | `+25,007.45` |
| `BREAKOUT` | 23 | 51 | 23/28 | **`-101,096.13`** | `-126,158.97` | 1 | `-62,816.07` |
| `COMPRESSION` | 39 | 257 | 126/131 | **`-90,917.50`** | `-173,062.15` | 1 | `-17,698.78` |
| `EXHAUSTION` | 29 | 63 | 22/41 | **`-63,998.21`** | `-70,986.92` | 0 | `-52,803.27` |
| `UNCERTAIN` | 41 | 221 | 113/108 | `+50,231.78` | `-3,021.73` | 1 | `+76,731.95` |
| `WARMING` | 31 | 88 | 44/44 | `+775.24` | `-22,172.78` | 0 | `+1,408.10` |

- **Regime Failure**: Neither side of the switch works—trend regimes (`DIRECTIONAL` + `BREAKOUT` + `EXHAUSTION` = **`-₹328,145.47`**) AND mean-reversion regimes (`RANGE` + `COMPRESSION` = **`-₹207,568.06`**) both lose heavily. Only `UNCERTAIN` is meaningfully positive (`+₹50,231.78`, negative ex-best `-₹3,021.73`).

### Side, Month, Time-of-Day, Hold Duration & Extremes
- **CE vs PE**: `CE` (`660t`, `50%W`, `+₹56,799.47`) vs `PE` (`767t`, `48%W`, **`-₹122,717.20`**). Four of the top 5 losers are `PE` `STOP` exits.
- **Monthly Drift**: `2026-10` (`273t`, `48%W`, `-₹57,822.91`, fees `+₹72,688.41`), `2026-11` (`647t`, `48%W`, **`-₹156,321.14`**, fees `+₹178,144.89`), `2026-12` (`507t`, `50%W`, **`+₹148,226.32`**, fees `+₹150,305.68`). Oct and Nov produced near-zero gross (`+₹14.9k` and `+₹21.8k`) before fees.
- **Entry IST**: `09:15-09:44` (`95t`, `45%W`, `-₹58,087.47`), `09:45-10:29` (`237t`, `46%W`, `-₹87,810.32`), `10:30-11:59` (`374t`, `53%W`, **`+₹222,460.35`**), `12:00-13:59` (`502t`, `49%W`, `+₹10,395.67`), `14:00-14:59` (`189t`, `46%W`, `-₹116,160.30`), `15:00+` (`30t`, `40%W`, `-₹36,715.66`). Open (`<10:30`: `-₹145,897.79`) and Close (`≥14:00`: `-₹152,875.96`) combine for `-₹298,773.75`—pointing to un-warmed 60-min `ER60`/15-min range indicators at open and late-day gamma/theta instability, **not** a license for arbitrary clock walls.
- **Hold Duration**: **`<30s` (`172t`, `37%W`, `-₹217,394.65`, `-₹1,263.92/trade`)** accounts for `3.3×` the entire 45d net loss! By contrast, `30-119s` (`605t`, `49%W`, `+₹34,604.95`) and `120-599s` (`650t`, `51%W`, `+₹116,871.97`) are positive fee-only.
- **Top 5 Winners**: `12-08 26050PE` 87.3s `TARGET` `+₹93,355.87`; `12-08 26100PE` 181.1s `HOLD-LIMIT` `+₹34,439.59`; `12-01 25850CE` 101.7s `TARGET` `+₹34,019.60`; `12-22 25400CE` 21.8s `TARGET` `+₹30,998.02`; `12-22 25350CE` 63.9s `TARGET` `+₹29,517.12`.
- **Top 5 Losers**: `12-08 26050PE` 92.0s `STOP` `-₹62,835.42`; `12-01 25950PE` 96.1s `STOP` `-₹41,272.93`; `12-22 25450PE` 71.7s `STOP` `-₹37,240.81`; `12-22 25350PE` 59.3s `STOP` `-₹30,683.51`; `11-17 25450PE` 86.1s `STOP` `-₹25,147.05`. Note `12-08 26050PE` and `12-22` strikes appear in **both** top winners and top losers—violent bidirectional whipsawing.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `540` recorded December trades (`19` active days, `pnl_rs(gross)`):
- **`233` trades (`43.1%`)** reached `peak_pts > 0` before closing negative, including **`27`** at `≥+5%`, **`8`** at `≥+10%`, and **`5`** at `≥+15%`.
- **`8` December days** had closed daily balance go `>0` and end `<0` (among the Dec 16–28 sample: `2026-12-17` peak `+₹6,386.25` → close `-₹11,843.00`; `2026-12-24` peak `+₹1,605.50` → close `-₹16,048.50`; `2026-12-28` peak `+₹15,600.00` → close `-₹18,411.25`; plus 5 earlier Dec sessions).
- **28 Dec Autopsy** (`27` closes, peak `+₹15,600.00` → close `-₹18,411.25`):
  1. *Whipsaw Re-entry Burst*: After hitting `+₹15,600.00` by `09:37:35` on two `25150CE` targets (`+₹6,955`, `+₹8,645`), three consecutive `STOP` exits in 8 minutes (`09:38` `25150CE` `-₹7,566.00`, `09:40` `25300PE` `-₹8,492.25`, `09:45` `25350PE` `-₹4,875.00`) erased `-₹20,933.25` by flipping CE→PE→PE without cooldown.
  2. *Unprotected MFE Bleed*: Multiple trades reached `+4%` to `+9.2%` MFE only to bleed out at `HOLD-LIMIT` (`180s`) or `STOP` because there is no breakeven/trailing floor: e.g., `12:05:35 25250CE` peaked **`+11.20 pts (+9.2%)`** and closed `-₹1,722.50`; `09:56:33 25150CE` (`+5.35 pts / +4.0%` → `-₹2,437.50`); `11:38:26 25300CE` (`+5.25 pts / +4.0%` → `-₹5,102.50`); `10:43:37 25450PE` (`+4.10 pts / +3.3%` → `-₹1,917.50`); `10:13:09 25300PE` (`+3.35 pts / +2.8%` → `STOP` `-₹10,510.50`).

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 43d Depth-Modeled)

| Rule | All Δ ₹ (New ₹) | Early Δ ₹ | Later Δ ₹ (ExBest Δ) | Strict Δ ₹ (New ₹) | Lost/Add ≥20% | AvoidedL / RefusedW | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| `failed_followthrough` | `-55,709.98` (`-540,416.49`) | `-43,526.81` | `-12,183.17` (`-22,240.72`) | `-54,524.70` (`-188,774.98`) | `0/0` | `0/0` | **Toxic** |
| `spread_toll` | `+0.00` (`-484,706.51`) | `+0.00` | `+0.00` (`+0.00`) | `+0.00` (`-134,250.28`) | `0/0` | `0/0` | **No-op** |
| `premium_refusal` | `-11,626.54` (`-496,333.05`) | `+2,585.13` | `-14,211.67` (`-17,544.48`) | `-16,650.98` (`-150,901.26`) | `0/0` | `3/3` | **Harmful** |
| `unconfirmed_recovery` | `+128,432.30` (`-356,274.21`) | `+121,879.81` | `+6,552.49` (**`-23,452.06`**) | `+51,274.84` (`-82,975.44`) | **`2/0`** | `224/208` | **Failed later** |
| `failed_thrust` | `+123,708.80` (`-360,997.71`) | `+57,168.64` | `+66,540.16` (`+39,742.39`) | `+56,698.45` (`-77,551.83`) | **`2/0`** | `234/204` | **Insufficient** |
| `trend_conflict` | **`+205,287.42`** (`-279,419.09`) | `+59,570.66` | `+145,716.76` (`+13,951.57`) | `+192,067.30` (`+57,817.02`) | **`2/0`** | `127/117` | **Best, but kills runners & still -₹279k** |

**Audit Answer**: None relied on touch fills, and `trend_conflict` / `failed_thrust` improved both `early` and `later` halves nominally. **However, NO rule passed cleanly without destroying `≥20%` runners**: all three positive rules (`unconfirmed_recovery`, `failed_thrust`, `trend_conflict`) destroyed **`2/2` `≥20%` runners** in `later`, `unconfirmed_recovery` collapsed to `-₹23,452.06` ex-best in `later`, and even `trend_conflict` leaves the 43-day depth-modeled book at **`-₹279,419.09`** (with `later` ex-best-day Δ shrinking from `+₹145.7k` to `+₹14.0k`, and `+₹63.5k` coming from indirect `CashPath` re-entry shifts).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day)**: `conductor` (`+₹4,868.36` account after fees), `futures_only` (`+₹3,091.18` rule after fees), `random_entry` (`-₹3,867.07` rule after fees). `fade_switch_r002` (`-₹1,464.84` fee-only) trails `conductor` by **`-₹6,333.20/day`** and `futures_only` by **`-₹4,556.02/day`**, beating `random_entry` by `+₹2,402.23/day` only on zero-slippage prices while losing **`-₹11,272.24/day`** (`2.9×` worse than `random_entry`) on depth-modeled fills.
- **Correlations**: Daily Pearson `r` vs `conductor` `-0.239`, `futures_only` `-0.002`, `random_entry` `-0.050`.
- **Clone Overlap**: **`63.0%` exact-entry `(day, int_sec, key)` Jaccard overlap with `fade_switch`** (`1,357 / 1,427` vs `2,083` — i.e., **95.1%** of `fade_switch_r002` trades are exact clones of `fade_switch`).
- **Overfitting Risk (`HIGH`)**: Positive gross edge is heavily concentrated in `2026-12` (`+₹298.5k` gross vs `+₹14.9k` Oct and `+₹21.8k` Nov), `Ex-best-2` is `-₹287.8k`, `unconfirmed_recovery` failed out-of-sample in `later`, and filtering by IST window (`10:30–11:59`) or regime (`UNCERTAIN`) would be pure hindsight curve-fitting.

---

## 8. Ranked Concrete Improvement Proposals (If Researched on Parent `fade_switch` or OOS Branch)

1. **Intraday-Only `r002` Warm-Up & Pre-Switch FOLLOW Direction Gate** *(Targets `DIRECTIONAL`/`BREAKOUT` `-₹264k` & `<10:30` `-₹146k` structurally without clock cutoffs)*
   - **Mechanism**: Require `ER60 ≥ 0.35` and the 15-min range threshold to compute strictly on completed same-session bars (natural 60-min warm-up) and evaluate hourly direction *immediately prior* to the switch signal for **FOLLOW** entries only (leaving **FADE** untouched).
   - **Expected Benefit**: Directly implements the `trend_conflict` mechanism (`+₹205.3k` delta) and eliminates un-warmed open whipsaws without arbitrary time walls.
   - **Runner Risk & Realism**: **Medium-High** (`trend_conflict` killed `2/2` `≥20%` runners); must verify `FADE` triggers remain invariant and depth-modeled `CashPath + Direct` improves without cutting `≥20%` runners.

2. **Two-Stage MFE Profit-Protection Floor (`+4%` BE+Fees / `+8%` 50% Trail)** *(Targets 233 Dec peak-to-loss reversals & 414 `HOLD-LIMIT` churn)*
   - **Mechanism**: Once an open trade reaches `+4%` MFE (clearing ~`₹575` combined fee + depth slippage), tighten stop to breakeven + fee buffer (`+0.75 pts`); once MFE reaches `+8%`, trail stop at `50%` of peak MFE while keeping `TARGET` open/trailed.
   - **Expected Benefit**: Stops winners like `12-28 12:05 25250CE` (`+9.2%` peak → `-₹1,722.50`) from bleeding to `HOLD-LIMIT` or `STOP`, attacking the 27 `≥+5%` and 8 `≥+10%` Dec reversals.
   - **Runner Risk & Realism**: **Low** if armed only at `≥+4%`/`+8%` (allows `2–4%` pullbacks on `≥20%` runners), with zero added order churn.

3. **2-Tick Impulse Persistence & 2-Stop Whipsaw Lockout** *(Targets `<30s` `-₹217.4k` bleed & 8 peak-to-loss Dec sessions)*
   - **Mechanism**: Require the 10-pt impulse to hold ≥70% of its move across 2 consecutive sub-second ticks/updates before entry (filtering instant adverse-selection spikes), and impose a mechanical cooldown (15-min pause or session halt after 2 consecutive `STOP` losses within 15 min, or >50% intraday peak giveback above `+₹5k`).
   - **Expected Benefit**: Directly prunes `<30s` instant stops (`37%` win rate, `-₹1,264/trade`) and prevents rapid CE/PE flip spirals like `12-28 09:38–09:45` (`-₹20,933` in 8 min).
   - **Runner Risk & Realism**: **Low-Medium** (2-tick delay can worsen entry price by 0.5–1.5 pts on explosive moves like `12-22 25400CE` 21.8s `+₹31k`, so it must be validated on depth-modeled sweep fills).

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

- **Recommendation**: **`RETIRE_CANDIDATE`**. Because `fade_switch_r002` is a `95.1%`-subset clone of `fade_switch` that loses **`-₹484,706.51`** depth-modeled over 43 days (and `-₹65,917.73` fee-only over 45 days), it should be **retired from active paper/live allocation**. Any structural fix from Section 8 should be tested cleanly on parent `fade_switch` (or in an isolated shadow sandbox) rather than maintaining a redundant `r002` fork.
- **Pre-Registered OOS Acceptance Bar (Mandatory to Un-Retire)**:
  - **Sample**: Minimum **30 consecutive unseen whole trading sessions** (`N ≥ 600` trades), evaluated strictly on **account depth-modeled sweep fills after all fees** (never `fee_only` or `touch`).
  - **Pass Criteria**: (1) Net depth-modeled P&L **> +₹1,500/day** (`>+₹45,000` over 30d), (2) **Ex-best-2-day P&L > ₹0**, (3) Max DD **< ₹1,00,000** (`<1×` daily cap), (4) Positive expectancy in **both** 15-day halves, (5) `≥20%` runner capture preserved or improved vs baseline, and (6) **Distinctness** vs `fade_switch` (`Jaccard < 50%` or statistically significant net P&L outperformance over `fade_switch` on matched days).
  - **Kill Criteria**: Immediate retirement if rolling 15-day depth-modeled P&L `< -₹30,000`, if Ex-best-2 remains negative after 20 days, or if peak-to-loss reversals (`≥+5%` peak closing negative) exceed `10%` of trades with `≥+5%` MFE.
