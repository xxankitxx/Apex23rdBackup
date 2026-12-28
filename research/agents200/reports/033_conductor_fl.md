<!-- Agent 033 | target=conductor_fl | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:15 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: HIGH | Overfitting Risk: HIGH)**

`conductor_fl` fails every out-of-sample, distributional, and structural viability test. Its headline 45-day net of **+₹337,631.94** (+₹7,502.93/day) masks a negative median day (**-₹1,419.39**), negative ex-best-2 performance (**-₹7,945.01**), a max drawdown (**-₹248,010.55**) equal to 2.48× the ₹1,00,000 daily reset capital, and a severe out-of-sample collapse from **+₹507,703.60** in the first 22 days to **-₹170,071.66** (**-₹122,395.00 gross before fees**) in the later 23 days. Its incremental `fl` policy (`flip_ok`) was derived from just **4 in-sample events** across 36 days, while **97.7%** of its entry timestamps overlap sibling `conductor_*` books. This aligns with the Doc 192 §9 baseline verdict (`Retire: safe now`) and Doc 207/210 (`trend_conflict` failed later checks).

| Metric | All 45d (excl. 19 Oct) | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net / After-Fee ₹** | +337,631.94 | +507,703.60 | -170,071.66 | -101,150.79 | +120,576.02 |
| **Gross ₹ / Fees ₹** | +445,464.50 / +107,832.56 | +567,859.50 / +60,155.90 | -122,395.00 / +47,676.66 | -95,478.50 / +5,672.29 | +191,571.25 / +70,995.23 |
| **Avg / Median Day ₹** | +7,502.93 / -1,419.39 | +23,077.44 / +10,574.75 | -7,394.42 / -7,807.75 | -25,287.70 / -18,108.26 | +3,768.00 / -4,281.64 |
| **G / R / Idle Days** | 19 / 25 / 1 | 12 / 10 / 0 | 7 / 15 / 1 | 0 / 4 / 0 | 12 / 19 / 1 |
| **Ex-Best-2 ₹** | -7,945.01 | +162,126.65 | -247,012.63 | -83,814.09 | -139,275.05 |
| **Max DD ₹** | -248,010.55 | -69,912.67 | -248,010.55 | -101,150.79 | -227,480.69 |
| **Closes (W/L, Loss%)** | 350 (184/166, 47.4%) | 186 (109/77, 41.4%) | 164 (75/89, 54.3%) | 24 (8/16, 66.7%) | 235 (115/120, 51.1%) |
| **≥20% Runners / Sweep-Touch** | 24 / 138-282 | 13 / 65-156 | 11 / 73-126 | 1 / 16-9 | 18 / 100-183 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Code & Policy (`apex/engine/conductor.py` lines 1475–1493, `FLIP_POLICY = "fl"`):** `conductor_fl` runs the base `conductor` multi-book account with one extra takeover rule implemented in `flip_ok(pos, m, pe, px, lead=None)` and executed by `Conductor._takeover`:
  1. The incoming trigger `m` must come from the leader (`m.get("book") == lead`, default `REGIME_V4_LEAD`);
  2. The currently held position `pos` must **not** be from the leader (`pos.get("src") != lead`);
  3. The incoming leader signal `pe` must be on the **opposite option side** (`_side_of(pos) != _side_of(pe)`, CE vs PE);
  4. The current liquidation quote `px` must be fresh, outside blackouts, wait for the leader's own fill, and satisfy `float(px) < float(pos["entry"])` (any non-zero unrealized loss, with no minimum loss threshold or two-leg friction check).
- **Hypothesis & Sample-Size Origin:** As documented directly in `conductor.py` (lines 1478–1482), `fl` was built on 12 Dec after observing just **4 cases** across 36 counted days (21 Oct, 22 Oct, 26 Nov, 10 Dec), where "one of them [carried] most of the gain," and `account_sim` could not even simulate the switch offline. Evaluating a held non-leader loss against the funded cost of the opposite leader entry is therefore a **post-hoc N=4 hypothesis**, not a statistically validated edge.

---

## 3. 45-Day Replay Stability

*(Excludes defective 19 Oct: `+₹188,675.32`, 14 closes; stale exits: `1`; gap trades: `0`.)*

- **Extreme Right-Tail & Whale-Day Dependence:** Two days alone account for **+₹345,576.95** of P&L (`2026-11-17` alone delivered **+₹212,308.72**, 62.9% of total 45d net). Excluding the best 2 days leaves **-₹7,945.01** over 45 days and **-₹139,275.05** over the 32 strict-whole days. More than half of all active sessions are red (**25 red vs 19 green**, median **-₹1,419.39/day**).
- **Severe OOS Decay (Early vs Later):**
  - **Early 22d (≤20 Nov):** +₹23,077.44/day, 41.4% trade loss rate, ex-best-2 +₹162,126.65, Max DD -₹69,912.67.
  - **Later 23d (≥23 Nov):** **-₹7,394.42/day** (median -₹7,807.75), 54.3% trade loss rate, ex-best-2 **-₹247,012.63**, Max DD **-₹248,010.55**. Crucially, it lost **-₹122,395.00 before fees**, proving failure is edge decay rather than fee drag alone.
  - **21–24 Dec:** 4 consecutive red days (**0G/4R**), **-₹101,150.79** net (-₹25,287.70/day), 66.7% loss rate, worst day `2026-12-22` (-₹63,514.89).
- **Fees & Fill Realism (`Touch` vs `Sweep`):** Total fees are **+₹107,832.56** (**24.2%** of gross +₹445,464.50). Fill-basis counts across the 350 trades are `sweep/sweep`: **138** (39.4%), `sweep/touch`: **74** (21.1%), `touch/sweep`: **68** (19.4%), and `touch/touch`: **70** (20.0%) (`138` full-sweep trades vs `282` touch leg events). Thus **60.6%** (212/350) of trades rely on at least one `touch` fill, meaning real-world slippage would worsen results further.

---

## 4. Trade-Level Forensics

### Exit Reasons (Top 12 Listed = 277 of 350 Closes)
- **Profit Engines:** `COUNCIL TP` (`7t`, 100%W, **+₹460,316.35**, +₹65,759.48/t), `COUNCIL STALL_LOCK` (`48t`, 100%W, **+₹301,335.53**), `COUNCIL TIME` (`8t`, 100%W, **+₹294,841.04**), `COUNCIL BE_LOCK` (`45t`, 100%W, **+₹152,268.03**), `TARGET +20.1%` (`5t`, 100%W, **+₹80,405.84**), `TIME 30m` (`14t`, 71.4%W, **+₹30,500.79**).
- **Primary Capital Destroyers:**
  - `COUNCIL SL`: **37t, 0.0%W, -₹767,582.48** (-₹20,745.47/trade) — wipes out the top two profit engines combined.
  - `COUNCIL FWD_TRAIL`: **70t, 14.3%W, -₹332,504.32** (-₹4,750.06/trade, +₹20,150.07 fees) — 60 losers out of 70 exits.
  - Premium/hard stops (`-10.1%`): **10t, 0.0%W, -₹94,949.64**.
  - `TAKEOVER by ts_c20_9y`: **6t, 0.0%W, -₹26,549.41** (-₹4,424.90/trade) — every recorded takeover exit closed negative.
  - `COUNCIL STALL`: **27t, 40.7%W, -₹21,443.43**.

### Regimes (`results_shadow_regimes.csv`)
Only **`WARMING`** (`44t`, 28W/16L, **+₹223,376.02**, ex-best **+₹109,833.09**, strict **+₹89,835.19**) stays positive ex-best trade:
- `DIRECTIONAL`: `117t` (64W/53L), +₹187,407.95, **ex-best -₹5,550.14** (strict +₹118,962.52)
- `COMPRESSION`: `61t` (31W/30L), +₹75,173.87, **ex-best -₹21,410.40**, **strict -₹61,915.74**
- `RANGE`: `50t` (27W/23L), +₹8,553.14, **ex-best -₹50,309.88**
- `UNCERTAIN`: `50t` (21W/29L), **-₹47,550.83**, ex-best -₹95,972.57
- `BREAKOUT`: `11t` (4W/7L), **-₹117,416.73** (0 ≥20% runners, strict -₹49,001.62) — reproduces Doc 192 §9's Breakout bleed (-78%).
- `EXHAUSTION`: `11t` (5W/6L), **-₹6,758.38**, ex-best -₹23,822.01.

### Side, Monthly Drift, IST Clock & Hold Duration
- **CE vs PE:** Severe side asymmetry: `CE` (`169t`, 57%W, **+₹301,464.03**) generates 89.3% of net P&L, while `PE` (`181t`, 49%W, **+₹36,167.91**) barely exceeds fees (~₹200/trade).
- **Monthly Drift:** `2026-10` (`80t`, 55%W, **+₹237,414.08**), `2026-11` (`141t`, 60%W, **+₹338,047.07**), then **`2026-12` (`129t`, 43%W, -₹237,829.21 net / -₹200,876.00 gross before fees)**.
- **Entry IST (High Overfit Warning):** `09:15-09:44` (`58t`, 64%W, **+₹326,705.40**) and `12:00-13:59` (`101t`, 57%W, **+₹281,246.34**) carry the book, while `09:45-10:29` (-₹44,120.35, 44%W), `10:30-11:59` (-₹67,798.33, 47%W), and `14:00-14:59` (-₹158,401.12, 51%W) bleed. Blocking mid-morning or 14:00+ via arbitrary clock cutoffs would be pure in-sample cherry-picking.
- **Hold Duration:** Trades `<600s` (`185t`) lose **-₹471,866.70** net — driven by `30-119s` rapid stopouts (`37t`, **22%W**, **-₹371,777.06**) and `120-599s` (`144t`, 52%W, -₹105,131.36). Holds `600-1799s` (`135t`, 57%W, **+₹650,898.79**) and `>=1800s` (`30t`, 70%W, **+₹158,599.85**) produce all net gains.
- **Top 5 Winners / Losers:**
  - *Winners:* 2026-10-27 `22700CE` 686s `COUNCIL TP` (+₹92,933.46); 2026-11-17 `25450PE` 270s `COUNCIL TP` (+₹82,162.68); 2026-11-17 `25400CE` 900s `COUNCIL TIME` (+₹82,126.26); 2026-11-17 `25350CE` 900s `COUNCIL TIME` (+₹75,200.63); 2026-12-08 `26150PE` 626s `COUNCIL TP` (+₹75,031.45).
  - *Losers:* 2026-11-17 `25450CE` 390s `COUNCIL SL` (-₹68,247.53); 2026-10-27 `22700CE` 75s `COUNCIL SL` (-₹44,707.90); 2026-10-27 `22750PE` 32s `COUNCIL SL` (-₹44,414.85); 2026-10-26 `22650CE` 405s `COUNCIL FWD_TRAIL` (-₹29,558.06); 2026-12-08 `26100PE` 84s `COUNCIL SL` (-₹28,863.89).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across **74 December paper trades** (`10` active days; mixed `pnl_rs(gross)` through 22 Dec and `net_rs` from 23 Dec), **`41` trades (55.4%) reached positive unrealized `peak_pts > 0` before closing negative**:
- **`15`** reversed from `≥+5%`, **`4`** from `≥+10%`, and **`2`** from `≥+15%`.
- **`4` December days** flipped from a positive closed balance to a negative close (e.g., `2026-12-21`: peaked `+₹11,456.25`, closed `-₹15,070.25`; `2026-12-23`: peaked `+₹8,273.40`, closed `-₹16,774.95`; while `2026-12-24` gave back +₹17,678.96 from +₹29,737.73 to +₹12,058.77, and `12-16`, `12-17`, `12-22` never went positive).
- **2026-12-28 Anatomy:**
  1. `09:21:00` `25300 PE`: peaked `+12.80 pts (+10.4%)`, exited `COUNCIL BE_LOCK` at `+₹221.98` (near-scratch after +10.4% MFE).
  2. `10:02:01` `25250 PE`: peaked `+6.00 pts (+5.9%)`, reversed to `-17.95 pts` worst and exited `COUNCIL SL` at **-₹19,468.24**.
  3. `10:19:47` `25250 CE`: peaked `+55.65 pts (+40.5%)`, saved only because `LOCK` armed at `+18%` (exited at +₹20,694.28).
  - **Root Cause:** Trailing `LOCK` does not arm until `+18%`, leaving `+5%` to `+15%` excursions exposed to full `COUNCIL SL` (-₹20.7k avg) or `COUNCIL FWD_TRAIL` (14.3% win rate) reversals.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Stress Δ (All) | Lost/Add ≥20% | AvoidedL/RefusedW | ExBest Δ (All / Later) |
|---|---:|---:|---:|---:|---:|---|---|---:|
| **`trend_conflict`** | +116,084.90 | +102,865.68 | +13,219.22 | +88,277.96 | +140,870.53 | 0/0 | 31/23 | +78,818.71 / **-5,279.42** |
| **`failed_thrust`** | +77,202.03 | +45,574.94 | +31,627.09 | +56,502.51 | +85,286.03 | 0/0 | 12/6 | +57,381.17 / +14,542.31 |
| **`premium_refusal`** | -29,208.53 | -29,208.53 | +0.00 | +0.00 | -27,653.24 | 0/0 | 0/2 | -29,208.53 / +0.00 |
| **`spread_toll`** | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0/0 | +0.00 / +0.00 |
| **`failed_followthrough`** | -76,956.58 | -67,730.98 | -9,225.60 | -89,053.30 | -76,198.34 | 0/0 | 0/0 | -93,371.69 / -25,640.71 |
| **`unconfirmed_recovery`** | -108,257.92 | -72,102.83 | -36,155.09 | -33,034.61 | -70,759.68 | **1/0** | 33/37 | -131,919.13 / -51,568.49 |

- **`trend_conflict` (Doc 207/210 pick):** Improved headline all-44d (+₹116.1k) with 0/0 runner loss and higher stress Δ (+₹140.9k), but **failed later checks**: later-half gain (+₹13,219.22) had negative CashPath (-₹3,579.73), **negative ExBest (-₹5,279.42)**, and still lost **-₹171,699.34** in the later 22 days.
- **`failed_thrust` (Only Consistent Improver):** Improved all 4 slices (`+45.6k` early, `+31.6k` later, `+56.5k` strict), reduced red days by 2 in the later half, lost **0** `>=20%` runners, and posted Stress Δ (+₹85,286.03) > Base Δ (+₹77,202.03), proving it does not rely on touch fills. However, it only filtered 18 triggers (`12/6`) and leaves the later 22d deeply negative (**-₹153,291.47**).
- **`failed_followthrough` & `unconfirmed_recovery`:** Both hurt early, later, and strict slices (`unconfirmed_recovery` also killed one `>=20%` winner). `spread_toll` never fired.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day):** `conductor_fl` (**+₹7,502.93**) beats `conductor` (+₹4,868.36) by +₹2,634.57/day, `futures_only` (+₹3,091.18) by +₹4,411.75/day, and `random_entry` (-₹3,867.07) by +₹11,370.00/day on mean, **but fails on median (-₹1,419.39) and ex-best-2 (-₹7,945.01)**.
- **Clone Overlap:** Exact entry `(day, int_sec, key)` Jaccard overlap is **97.7%** vs `conductor_rg` and `conductor_four` (`343/350` vs `344`), **94.1%** vs `conductor_cy` (`334/350` vs `339`), **86.4%** vs `conductor_cxe`, **82.6%** vs `conductor_c9s`, and **76.9%** vs `conductor_ts`. Daily P&L Pearson correlation is `0.435` vs `conductor`, `0.276` vs `futures_only`, and `-0.154` vs `random_entry` — meaning tiny flip/lockout divergences on whale days drive all P&L separation from its 97.7% clone base.
- **Overfitting Risk: HIGH.** `flip_ok` was designed on N=4 events, relies on 2 early whale days, fails OOS (later 23d -₹170k), and loses before costs in Doc 192 §9.

---

## 8. Ranked Concrete Improvement Proposals (If Ever Re-Tested)

1. **Replace `flip_ok` naive `px < entry` check with Friction-Adjusted Net-EV Gate (plus `failed_thrust` Entry Filter):**
   - *Mechanism:* Require held non-leader loss to exceed minimum structural noise/friction (`px <= entry * 0.97` or confirmed thrust invalidation) AND require leader bid-ask/depth-verified net expected edge over two round-trips (~₹616/trade avg fees + sweep slippage) before firing `_takeover`; apply `failed_thrust` at entry.
   - *Expected Benefit:* Eliminates churn flips (all 6 `TAKEOVER` closes lost -₹4,424.90/trade avg) and blocks `failed_thrust` entries (+₹77.2k across 45d, +₹31.6k in later 22d).
   - *Runner Risk & Execution Realism:* Low runner risk (`failed_thrust` lost 0/0 `>=20%` runners); uses sweep-depth quotes on both exit and re-entry legs so late double-depth fills are rejected rather than chasing touch quotes.
2. **Audit/Tighten `COUNCIL FWD_TRAIL` & Introduce +8% Partial/Step-Lock Before +18% `LOCK`:**
   - *Mechanism:* Replace or step-tighten `COUNCIL FWD_TRAIL` (70t, **14.3%W, -₹332,504.32**) and arm a trailing breakeven-plus-fees floor at **+8% MFE** (not waiting until +18% `LOCK`) when option momentum stalls.
   - *Expected Benefit:* Directly targets the **41 Dec peak-to-loss reversals** (`15 ≥ +5%`, `4 ≥ +10%`) and the `30-119s` rapid reversal bucket (-₹371,777.06).
   - *Runner Risk & Execution Realism:* Moderate runner risk—if step-lock is placed too tight (e.g., at +3–5%), normal pullbacks inside `COUNCIL TP` (+₹65.8k/t) could get shaken out; must verify ≥20% runner retention ≥90% under `sweep/sweep` fills.
3. **Structural `BREAKOUT` Regime Gate & Volatility-Scaled `COUNCIL SL` Cap:**
   - *Mechanism:* Block entries during `BREAKOUT` regime (`11t`, -₹117,416.73, 0 runners) and cap fast `<120s` adverse excursion by tightening initial `COUNCIL SL` (37t, -₹767,582.48, -₹20,745.47/t) relative to underlying ATR rather than fixed wide premium room.
   - *Expected Benefit:* Cuts the two largest structural bleeds without any clock-time cherry-picking.
   - *Runner Risk & Execution Realism:* Low runner risk on `BREAKOUT` block (0 ≥20% runners observed); moderate risk on tighter SL if option spread noise triggers premature sweeps.

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Do not run `conductor_fl` live or allocate further tuning budget ahead of cleaner base `conductor` architecture. The `fl` flip wrapper adds complexity and double-leg fee/slippage exposure on top of an N=4 hypothesis, while the underlying book collapses out-of-sample (-₹170,071.66 in later 23d, -₹237,829.21 in Dec, -₹101,150.79 in 21–24 Dec).

**Pre-Registered OOS Acceptance Bar (strictly required if a repaired variant is ever re-tested):**
- **Sample Size:** Minimum **40 non-defective OOS trading days** and **≥150 closed trades** under `sweep/sweep` or stress-fill accounting (`account_after_fees`, ₹1,00,000 reset).
- **Pass Metrics:**
  1. Net after-fee expectancy **>+₹3,500/day** AND **median day >₹0**;
  2. **Ex-best-2 net >₹0** (no whale-day illusion);
  3. **Peak-to-loss reversal rate** on `≥+5%` MFE trades **<20%**;
  4. Must beat base `conductor` on **after-fee Sharpe and Max DD** on matched OOS days (`flip_ok` events must show positive counterfactual Δ vs unchanged hold in **≥60% of ≥15 flips**).
- **Kill Criteria (Immediate Retirement):** Any rolling 15-day OOS window with **<-₹40,000 net**, **>60% red days**, **negative gross P&L before fees**, or counterfactual flip Δ `< ₹0` across ≥10 flip events.
