<!-- Agent 046 | target=conductor_pp | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:32:34 IST -->

# Independent Research Audit #046 — `conductor_pp` (`original_book`)

## 1. Executive Verdict & Key Metrics Table
**Verdict: `RETIRE_CANDIDATE`** (Confidence: **HIGH** | Overfitting Risk: **HIGH**).

`conductor_pp` exhibits a textbook regime- and fill-assumption mirage. While its 43-day replay headline (`+₹235,694.02`, `+₹5,481.26/day`) edges out base `conductor` by `+₹612.90/day`, that apparent edge is concentrated in the first 21 valid days (`+₹229,385.98`) and two outlier sessions (`+₹148,190.45`, **62.9%** of total net). In the later 22 valid days, net collapses to `+₹6,308.04` (`-₹2,229.29/day` median, `-₹66,485.06` ex-best-2, `-₹104,529.87` max DD), December bleeds `-₹77,037.46`, and **Strict whole-lot** execution yields just `+₹4,599.69` (`+₹148.38/day`, ex-best-2 `-₹85,768.81`). Because `conductor_pp` is an **89.8% Jaccard clone of `conductor`** (`150/150` entries subset of `conductor`, `r = 0.918`) and **0 of 6 isolated rules** passed validation, it should be retired in favor of base `conductor` (or a structurally repaired exit architecture) unless it passes a strict out-of-sample bar.

| Metric | All 45d (43d) | Early 22d (21d) | Later 23d (22d) | 21–24 Dec (4d) | Strict Whole (31d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | +235,694.02 | +229,385.98 | +6,308.04 | -26,039.95 | +4,599.69 |
| **Gross / Fees (₹)** | +278,593.25 / +42,899.23 | +252,011.50 / +22,625.52 | +26,581.75 / +20,273.71 | -21,339.50 / +4,700.45 | +33,283.25 / +28,683.56 |
| **Avg / Med Day (₹)** | +5,481.26 / +786.79 | +10,923.14 / +5,217.64 | +286.73 / -2,229.29 | -6,509.99 / -8,167.96 | +148.38 / -5,506.31 |
| **Ex-Best-2 Days (₹)** | +87,503.57 | +81,195.53 | -66,485.06 | -44,806.89 | -85,768.81 |
| **Max Drawdown (₹)** | -104,529.87 | -24,660.06 | -104,529.87 | -50,457.71 | -98,658.68 |
| **Closes (W/L, Loss%)** | 150 (70/80, 53.3%) | 77 (41/36, 46.8%) | 73 (29/44, 60.3%) | 17 (5/12, 70.6%) | 104 (43/61, 58.7%) |
| **≥20% Runners / Sweep** | 13 / 42 of 150 | 8 / 20 of 78 | 5 / 22 of 72 | 1 / 7 of 12 | 8 / 32 of 102 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested
In `apex/engine/conductor.py`, `conductor_pp` runs `PairConductor` with `policy="pp"` over `PAIR_BOOKS` (`spot_orb45` Opening Range and `apex_edge` Pullback), with `self.guards = []`, `self.regime_mode = False`, and `admit()` returning `None` (zero entry refusals).
- **`PairConductor._open` (L2017–2026):** Tags `p["exit_plan"] = "premium"` when `p.get("src") == "spot_orb45"` (`PAIR_PLAN_SRC`), and `"source"` for `apex_edge`.
- **`PairConductor._follow` (L2028–2047):** For `"source"` positions, delegates to `super()._follow` (source book's exit). For `"premium"` (`spot_orb45`) positions, if not `ctx.get("risk_only")`, temporarily swaps `cb.p = config.VARIANTS["apex_edge"]` inside a `try/finally` block and runs `paper.check_exit(cb, ctx)` on the account's position—imposing Pullback's **+20% target, -10% stop, and 30-min (1800s) max-hold clock** while leaving `spot_orb45` itself untouched.

**Hypothesis Tested & Prior Baseline:** Tests whether capping Opening Range exits at Pullback's `-10%/+20%/30m` grid improves pair-account consistency. Doc 192 §9 (30-sess sweep, 12 Nov–24 Dec) already flagged the flaw: cuts long Opening Range winners at `+20%` (`lost 2 of 4`, avg `+7.19`, ex-best-2 `-6.07`). An unverified prior hypothesis proposes measuring ORB target/stop against the funded entry and full visible bid rather than source premium (preserving `risk_only` protection), noting wide-spread early-stop risk.

---

## 3. 45-Day Replay Stability & Execution Reality
Excluding defective `2026-10-19` (`+₹1,841.21`, 4 closes), the 43-day replay (`₹1,00,000` daily reset, `account_after_fees`, 0 stale exits, 6 gap trades) exhibits severe non-stationarity and fill-model fragility:
- **Half-Split Collapse:** Early 22d delivered `+₹229,385.98` (`+₹10,923.14/d`, `12G/9R`, DD `-₹24,660.06`). Later 23d dropped **97.3%** in net P&L to `+₹6,308.04` (`+₹286.73/d`, median `-₹2,229.29/d`, `10G/11R/1I`), with loss rate rising from `46.8%` to `60.3%` and max DD exploding 4.2x to `-₹104,529.87` (>100% of daily ₹1L capital). `21–24 Dec` lost `-₹26,039.95` (`70.6%` loss rate).
- **Touch vs. Sweep & Strict Whole Collapse:** Fill-basis counts are `touch/sweep`: 48, `sweep/sweep`: 42, `touch/touch`: 42, `sweep/touch`: 18. Only **28.0% (42/150)** of trades executed on clean sweep depth at both legs; **72.0%** depended on at least one `touch` fill. On **Strict whole** (31 days), net collapses **98.0%** from `+₹235,694.02` to `+₹4,599.69` (`+₹148.38/d`, median `-₹5,506.31/d`, ex-best-2 **`-₹85,768.81`**, max DD `-₹98,658.68`).
- **Fee Drag:** Fees totaled `+₹42,899.23` (15.4% of gross overall), but consumed **76.3%** of gross in Later 23d (`₹20,273.71 / ₹26,581.75`) and **86.2%** on Strict whole (`₹28,683.56 / ₹33,283.25`).
- *(Note: Doc 205/208 full-engine 45d table reports `+₹257,428.40` net across `163` trades `78W/85L`, fees `+₹46,479.10`, `14` `≥20%` runners.)*

---

## 4. Trade-Level Forensics
- **Exit Reasons:** Every top-12 exit bucket reflects `apex_edge` mechanics: `TIME (max hold 30 min)` (`38t`, `63.2%W`, `+₹74,797.83`, `+₹1,968.36/t`), `TARGET (+20.0% to +20.4%)` (`28t` shown, `100%W`, `+₹544,691.07`, `+₹19,453.25/t`), and `STOP (-10.0% to -10.8%)` (`44t` shown, `0%W`, `-₹466,241.42`, `-₹10,596.40/t`). Slippage pushes stops beyond `-10%` (up to `-11.3%` in top losers), compressing the realized win/loss ratio to `1.84:1`, which fails when win rate drops below `~36–40%`.
- **Hold Duration (Primary Structural Bleed):** `<30s`: `2t`, `50%W`, `+₹16,237.28`; **`30-119s`: `20t`, `15%W` (3W/17L), `-₹129,807.40` (`-₹6,490.37/t`)**; `120-599s`: `45t`, `44%W`, `+₹112,466.48`; `600-1799s`: `45t`, `49%W`, `+₹161,999.83`; `>=1800s`: `38t`, `63%W`, `+₹74,797.83`. Immediate `<2m` stop-outs (`30-119s`) destroy over half the book's total P&L.
- **Monthly Decay & Side Skew:** `2026-10` (`37t`, `54%W`, `+₹164,769.21`) → `2026-11` (`51t`, `55%W`, `+₹147,962.27`) → `2026-12` (`62t`, `35%W`, **`-₹77,037.46`**, fees `+₹16,883.21`). `CE` (`66t`, `50%W`, `+₹172,860.90`) generated `73.3%` of net P&L vs `PE` (`84t`, `44%W`, `+₹62,833.12`).
- **Regimes:** Only `UNCERTAIN` (`21t`, `+₹94,925.51`, ex-best `+₹69,587.46`, strict `+₹57,103.33`), `DIRECTIONAL` (`53t`, `+₹61,105.55`, ex-best `+₹36,447.94`, strict `+₹9,182.37`), and `COMPRESSION` (`32t`, `+₹59,773.10`, ex-best `+₹34,197.08`, strict `+₹11,823.63`) survive ex-best and strict checks. `WARMING` (`+₹32,997.10`, strict `-₹15,018.01`), `EXHAUSTION` (`+₹3,161.41`, strict `-₹19,102.27`), `RANGE` (`-₹361.14`, strict `-₹23,481.85`), and `BREAKOUT` (`-₹15,907.51`, strict `-₹15,907.51`) all lose on strict fills.
- **IST Time-of-Day:** `09:15-09:44` (`40t`, `52%W`, `+₹148,191.56`) and `12:00-13:59` (`25t`, `64%W`, `+₹91,320.66`) carry profits, while `09:45-10:29` (`46t`, `37%W`, `+₹14,114.82`) and `10:30-11:59` (`28t`, `39%W`, `-₹37,929.13`) lag (`14:00-14:59`: `11t`, `45%W`, `+₹19,996.11`). Pruning `10:30-11:59` by clock alone is **high overfit risk**.
- **Extremes:** Top 5 winners are all Oct–Nov `+20.1%` to `+22.1%` targets (`+₹23,473.98` to `+₹31,515.77`); top 5 losers are all `-10.1%` to `-11.3%` stops (`-₹14,139.81` to `-₹18,149.59`), including 3 in Dec (`2026-12-08` `26050PE` stopped in `17.8s` for `-₹15,278.49`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy
In `data/paper/2026-12-*.json`, only `8` trades across `2` active days (`2026-12-24`: `4t`, close `+₹27,363.59`, peak `+₹44,071.40`; `2026-12-28`: `4t`, close `+₹8,706.11`, peak `+₹16,032.28`) were logged—an unrepresentative bright spot compared to December's `-₹77,037.46` replay loss.
- **Peak-to-Loss Findings:** `0` Dec days (and `0` days in Doc 205/208's `surrenderedFromPositivePeak = +₹0.00`) closed negative after a positive closed daily balance, though Dec 24 surrendered `₹16,707.81` and Dec 28 surrendered `₹7,326.17` from intraday closed peaks. Across the 8 Dec trades, `4` peaked `>0` and closed negative, with only **`1` ≥+5%**, **`0` ≥+10%**, and **`0` ≥+15%**.
- **Autopsy (`2026-12-28`):** Trade 1 (`25350PE`) hit `+20.6%` (`+₹16,032.28`) and Trade 4 (`25250CE`) recovered from `-6.60 pts` to hit `+21.4%` (`+₹17,834.82`). Trades 2 & 3 were back-to-back stops on the **same `25300PE` strike** (`10:05:26→10:09:23`, peak `+1.3%`, `-10.5%` stop `-₹11,473.16`; re-entered 5.5m later at `10:14:54→10:15:59`, peak `+0.5%`, `-10.7%` stop `-₹13,687.83`). Losses are **dead-on-arrival adverse entries and rapid same-strike churn**, not late reversals from `+10%/+15%` peaks.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)
| Rule | All 45d Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | ExBest ₹ (All / Later) | Lost/Add ≥20% | Stress Δ ₹ (All) |
|---|---:|---:|---:|---:|---:|---|---:|
| `failed_followthrough` | -21,090.87 | -5,973.57 | -15,117.30 | -13,604.11 | -31,671.35 / -22,277.68 | 0/0 | -20,832.42 |
| `failed_thrust` | +12,418.75 | -2,067.77 | +14,486.52 | +8,066.17 | -4,173.06 / -2,105.29 | **1/0** | +24,135.13 |
| `premium_refusal` | -26,367.82 | -26,367.82 | +0.00 | +0.00 | -26,367.82 / +0.00 | 0/0 | -25,598.53 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 / +0.00 | 0/0 | +0.00 |
| `trend_conflict` | -6,551.12 | -16,834.10 | +10,282.98 | -10,466.81 | -17,421.76 / -587.66 | **1/0** | +9,887.07 |
| `unconfirmed_recovery` | -78,612.58 | -78,511.27 | -101.31 | -20,880.47 | -114,285.61 / -23,374.57 | **1/0** | -51,101.00 |

**Audit Conclusion:** **Zero rules** improved both early and later halves. `failed_thrust` (`+₹12,418.75` all) was negative in Early (`-₹2,067.77`, Direct `-₹9,429.74`), destroyed 1 `≥20%` runner, depended on CashPath (`+₹8,131.20` of Strict's `+₹8,066.17`), and posted negative `ExBest ₹` in all 4 windows. Doc 207/210 properly scored `NONE — no candidate qualified`.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk
- **Controls (45d avg/day):** `conductor_pp` `+₹5,481.26` vs `conductor` `+₹4,868.36` (`+₹612.90/d`), `futures_only` `+₹3,091.18` (`+₹2,390.08/d`), `random_entry` `-₹3,867.07` (`+₹9,348.32/d`). Daily Pearson correlations: **`0.918`** vs `conductor`, `0.306` vs `futures_only`, `-0.151` vs `random_entry`.
- **Clone Overlap:** `conductor` **89.8%** (`150/150 vs 167`), `conductor_pf` **88.8%** (`150/150 vs 169`), `conductor_pl` **81.5%** (`137/150 vs 155`), `apex_edge` **63.1%** (`106/150 vs 124`), `edge_gate_trail` **56.5%**, `edge_gate_only` **56.1%**. Every single `conductor_pp` entry is inside `conductor`.
- **Overfitting Risk (`HIGH`):** Severe Nov→Dec regime decay, 62.9% reliance on 2 days, 72% `touch`-fill dependence (`+₹235.7k` vs `+₹4.6k` Strict whole), and zero standalone structural edge over `conductor`.

---

## 8. Ranked Concrete Improvement Proposals (Structural Only, No Clock Walls)
1. **Same-Side / Same-Strike Rapid-Stop Cooldown in `PairConductor.admit()`:** After any `-10%` stop-out (especially `<120s` stops, where `30-119s` is `15%W / -₹129,807.40`), block re-entry on the same `(strike, side)` or same `(src, side)` for `15 min` (or until a fresh structural swing resets). *Benefit:* Eliminates Dec 28 `25300PE`-style double stops and fee churn (`76.3%` of Later-23d gross) without arbitrary time-of-day walls. *Runner risk:* Low if scoped to same `CE/PE` side (Dec 28's `+₹17.8k` `25250CE` flip stays intact). *Realism:* Directly cuts `touch`-dependent churn.
2. **Full-Lot Sweep-Depth Spread Gate + Funded-Entry/Full-Bid Exit Basis:** Because `spread_toll` had `0` triggers and `72%` of trades used `touch` fills, enforce a visible order-book full-qty spread gate (`visible_ask - visible_bid <= 2.0%` of ask) in `admit()`, and evaluate the prior hypothesis: measure `pp`'s `spot_orb45` target/stop on funded entry & full `visible_bid` (preserving `risk_only` protection). *Benefit:* Directly addresses the `+₹235.7k` → `+₹4.6k` Strict-whole collapse and `-10.8%/-11.3%` stop slippage. *Runner risk:* Moderate—wide-spread full-bid checks can trigger earlier stops on temporary dips (e.g., Dec 28 `25250CE`'s `-4.8%` dip). *Realism:* Must be judged strictly on `sweep/sweep` whole-lot net P&L.
3. **Armed Trailing Extension Past +20% + Structural `RANGE`/`BREAKOUT` Guard on `pp`:** Rather than hard-capping `spot_orb45` winners at `+20%` (Doc 192 §9), arm a full-bid floor at `+17%` once `+20%` is reached (`PairConductor._own_exit`-style) while keeping `TIME (30m)` (`+₹74,797.83`, `63.2%W`), and test blocking `pp` ORB overrides in `RANGE`/`BREAKOUT` regimes (`-₹39,389.36` combined Strict Net). *Benefit:* Restores right-tail ORB convexity in `DIRECTIONAL`/`UNCERTAIN` trends and cuts chop bleed. *Runner risk:* Modest (`~2–3%` giveback near `+20%` vs `3` runners in `RANGE`/`BREAKOUT`). *Realism:* Validated after full fees on `sweep/sweep` fills.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar
**Final Recommendation:** **`RETIRE_CANDIDATE`** as an independent or live-funded book. Keep base `conductor` instead; do not allocate capital to `conductor_pp`. If any repaired variant (Proposals 1–3) is retained in shadow paper (`TRACK_ONLY`), require it to clear this **pre-registered OOS bar** before promotion:
- **Sample Size:** `≥40` consecutive OOS trading days and `≥80` closed trades across both `CE` and `PE`.
- **Execution & Benchmark Metrics:** Positive net after-fee expectancy on **`sweep/sweep` whole-lot fills** (`Strict whole` avg `≥+₹1,500/day`, median `>₹0/day`, ex-best-2 `>₹0`), profit factor `≥1.35`, and **statistically significant outperformance vs. base `conductor` on matched `spot_orb45` trades** (`>+₹1,000/day` incremental uplift).
- **Kill Criteria:** Immediate retirement if (a) OOS `Strict whole` net falls below `-₹35,000` or max DD exceeds `-₹50,000`, (b) `30-119s` stop-out rate remains `>55%` of `<120s` exits, or (c) incremental uplift over `conductor` turns negative over any rolling 20-day OOS block.
