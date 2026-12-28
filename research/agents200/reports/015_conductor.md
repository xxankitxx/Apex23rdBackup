<!-- Agent 015 | target=conductor | kind=original_book | cluster=01_live_pair_and_edge | verdict=IMPROVE_TEST | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:23:24 IST -->

# Independent Research Audit — Agent #015: `conductor` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `IMPROVE_TEST` (Do NOT risk live capital unguarded; halt/shadow until OOS gates pass).**

`conductor` shows a headline 45-day net gain of **+₹219,076.16** (+₹4,868.36/day), beating `futures_only` (+₹3,091.18/day) and `random_entry` (-₹3,867.07/day). However, disaggregated evidence proves this edge did **not** survive out-of-sample transition: **113.1%** of total net profit was earned in the Early 22 days (**+₹247,873.02**), followed by a structural collapse in the Later 23 days (**-₹28,796.86** net, **-₹88,148.63** ex-best-2, **-₹134,979.71** max DD) and December (**-₹109,538.76**, 38% win rate). Furthermore, **+₹230,421.90** was surrendered from positive daily booked peaks across 21 days—exceeding the entire 45-day net profit—and **70.7%** of fills (118/167) depend on `touch` pricing on at least one leg.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | +219,076.16 | +247,873.02 | -28,796.86 | -34,443.60 | +56,931.29 |
| **Gross P&L (₹)** | +266,210.75 | +272,785.50 | -6,574.75 | -29,532.75 | +88,045.75 |
| **Fees (₹)** | +47,134.59 | +24,912.48 | +22,222.11 | +4,910.85 | +31,114.46 |
| **Avg / Med Day (₹)** | +4,868.36 / +2,467.14 | +11,266.96 / +5,781.47 | -1,252.04 / +0.00 | -8,610.90 / -8,191.70 | +1,779.10 / +1,478.22 |
| **Green / Red / Idle** | 25 / 19 / 1 | 14 / 8 / 0 | 11 / 11 / 1 | 1 / 3 / 0 | 17 / 14 / 1 |
| **Ex-Best-2 Days (₹)** | +99,736.16 | +128,533.02 | -88,148.63 | -44,806.89 | **-25,377.25** |
| **Max Drawdown (₹)** | -134,979.71 | -27,693.35 | -134,979.71 | -50,505.20 | -117,879.39 |
| **Closes (W/L/F, Loss%)** | 167 (82/85/0, 50.9%) | 86 (47/39/0, 45.3%) | 81 (35/46/0, 56.8%) | 18 (6/12/0, 66.7%) | 113 (51/62/0, 54.9%) |
| **≥20% Runners** | 10 | 7 | 3 | 1 | 7 |
| **Sweep / Touch** | 49 / 175 | 21 / 97 | 28 / 78 | 9 / 12 | 38 / 111 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

`conductor` is the single-position, all-in, buy-only live execution account (`apex/engine/conductor.py`, `Conductor._step` lines 594–727, `PairConductor._check` line 2005). Across the 45-day tape it cycled through multiple pool definitions (Doc 192 §9 notes `c20/t28`, `Leader` pools, etc., which lost 109/177 trades and -0.22%/trade in a 30-session sweep from 12 Nov–24 Dec) before transitioning to `PairConductor` from `config.PAIR_FROM` (23 Dec evening).

- **Selection & Tie-Breaking (`Conductor._step`, `PairConductor`)**: While flat, `Conductor._step` evaluates fired pool triggers in `self.members` priority order (`apex_edge` ahead of `spot_orb45` on a same-step tie). In `PairConductor._check`, all register rules, `CONDUCTOR_MIN_DELTA` checks, tier benches, and live guards are bypassed (`return self.admit(...)`, which returns `None` for live policy `"pair"`).
- **Lapse & Same-Step Release (`Conductor._step`, lines 645–664)**: If the chosen pending owner's entry lapses, is rejected, or is unaffordable (`_await_fill` releases `cb.ctl["owner"]`), the account becomes flat *on that same step* and remaining triggers fired on that step stay eligible—creating a mechanical chase risk if a rival signal is taken late after the first signal failed to print.
- **Exit Ownership (`PairConductor._follow`)**: `PairConductor` copies `best_prem` and delegates all exits to the source book (`exit_plan = "source"`), implementing zero account-level profit locks, daily loss halts, or time/regime filters.

**Unverified Prior Hypothesis**: Retaining a rival signal only until its original validity expires and requiring a new independently executable offer if the first-choice same-step signal lapses unfilled. Without OOS validation of replacement fill quality and displaced downstream trades, naive late substitution risks adverse selection.

---

## 3. 45-Day Replay Stability & Execution Realism

Excluding defective 19 Oct (+₹1,841.21, 4 closes), the 45-day replay splits into two incompatible regimes:
1. **Temporal Decay**: Early 22d delivered +₹11,266.96/day with -₹27,693.35 max DD and 7 `≥20%` runners; Later 23d reversed to -₹1,252.04/day (**-₹6,574.75 gross**, meaning the strategy lost money even *before* ₹22,222.11 in fees), with max DD exploding 4.9x to **-₹134,979.71**. The final 4 days (21–24 Dec) accelerated losses to -₹8,610.90/day (66.7% loss rate).
2. **Tail Fragility & Strict-Day Failure**: On Strict whole days (32d), removing just the best 2 days turns net P&L negative (**-₹25,377.25** vs +₹56,931.29), while max DD reaches **-₹117,879.39**.
3. **Fill-Basis Realism (`sweep` vs `touch`) & Fee Drag**: Zero stale exits and zero gap trades occurred, yet only **49 of 167 (29.3%)** trades were true `sweep/sweep` fills. The remaining **118 trades (70.7%)** relied on `touch` pricing on entry, exit, or both (`touch/touch`: 57, `touch/sweep`: 41, `sweep/touch`: 20). Fees consumed **17.7%** of gross profits over 45d (₹47,134.59 / ₹266,210.75) and pushed Later 23d from -₹6,574.75 gross to -₹28,796.86 net.

---

## 4. Trade-Level Forensics

### Exit Reasons, Regimes, Side, Timing & Duration
- **Exits**: Standard `-10%` hard/premium stops account for 42 listed stop closes totaling **-₹436,126.96** (0% win rate, ~-₹9.4k to -₹11.6k/trade including slippage beyond -10.0%). Listed `+20%` targets (18 closes) returned **+₹331,686.80** (~+₹18.0k to +₹18.9k/trade). `TIME (max hold 30 min)` exits were profitable (**34 trades, 67.6%W, +₹94,250.25**).
- **Regime Dependency (`results_shadow_regimes.csv`)**: Edge exists *only* in **`COMPRESSION`** (+₹124,730.38, ex-best +₹97,576.05, strict +₹81,256.02) and **`UNCERTAIN`** (+₹111,424.09, ex-best +₹88,197.72, strict +₹58,187.56). Every trend/chop regime lost money on strict whole days: `DIRECTIONAL` (-₹5,278.87; strict -₹29,951.09, 65 trades), `RANGE` (-₹21,460.79), `EXHAUSTION` (-₹14,998.93), `WARMING` (+₹29,817.98 but ex-best -₹7,939.18, strict -₹15,173.39), and `BREAKOUT` (-₹5,170.67).
- **CE vs PE & Monthly Drift**: **`CE`** carried 109% of all net gains (74t, 53%W, **+₹238,765.42**); **`PE`** bled net negative despite higher trade count (93t, 46%W, **-₹19,689.26**). Monthly P&L collapsed sequentially: Oct **+₹142,061.67** (44t, 55%W) → Nov **+₹186,553.25** (59t, 58%W) → Dec **-₹109,538.76** (64t, 38%W, ₹17,300.51 fees).
- **IST Time-of-Day & Hold Duration**: Opening 30m (`09:15-09:44`: 41t, 54%W, **+₹150,644.34**) and midday (`12:00-13:59`: 31t, 65%W, **+₹128,049.83**) generated all profits. Mid-morning (`09:45-10:29`: 50t, 44%W, -₹7,156.79; `10:30-11:59`: 32t, 34%W, **-₹63,689.67**) lost **-₹70,846.46**. Sub-2-minute holds were toxic (`<30s`: 1t, -₹15,278.49; `30-119s`: 24t, 29%W, **-₹79,459.45**), whereas holds `≥600s` earned **+₹292,749.30** across 92 trades (58.7%W).

### Top 5 Winners & Losers
- **Winners (all CE, all Oct–Nov)**: (1) 2026-10-30 `22950CE` (2716.4s, `BOOK at 23100`, locked +18%) **+₹31,569.41**; (2) 2026-10-23 `22450CE` (521.5s, `TARGET +20.1%`) **+₹24,481.04**; (3) 2026-11-20 `25450CE` (1071.2s, `TARGET +20.3%`) **+₹23,473.98**; (4) 2026-10-27 `22700CE` (49.0s, `BOOK at PDH`, locked +18%) **+₹23,226.37**; (5) 2026-11-20 `25400CE` (254.2s, `TARGET +20.2%`) **+₹22,125.47**.
- **Losers**: (1) 2026-10-23 `22550PE` (406.1s, `STOP -10.1%`) **-₹16,942.77**; (2) 2026-10-23 `22450CE` (1715.6s, `STOP -11.1%`) **-₹16,275.04**; (3) 2026-12-08 `26050PE` (17.8s, `STOP -10.4%`) **-₹15,278.49**; (4) 2026-12-01 `25950CE` (912.8s, `STOP -11.3%`) **-₹14,944.75**; (5) 2026-11-23 `25650PE` (382.9s, `STOP -10.8%`) **-₹13,780.16**.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across 19 active December paper days (**100 trades**):
- **53 trades** had positive MFE (`peak_pts > 0`) yet closed negative, including **17 trades ≥+5%**, **6 trades ≥+10%**, and **2 trades ≥+15%**—which turned straight into `-10%` hard stops because `PairConductor` neither activates a breakeven/profit floor nor trails intraday peaks before the source book's stop triggers.
- **6 December days** crossed positive in closed P&L and ended red (e.g., **2026-12-21** reached **+₹11,456.25** closed peak before ending **-₹14,446.25**; **2026-12-24** gave back nearly half its **+₹34,148.74** peak to close **+₹18,631.08**; **2026-12-18** peaked +₹6,909.50 and closed +₹4,585.75). On **2026-12-28**, an early `25350PE` target (+₹16,032.28) was nearly wiped out by two consecutive `25300PE` rapid stop-outs (-₹11,473.16 in 237s and -₹13,687.83 in 65s, peaking only +1.3% and +0.5%) before a single `+40.5%` CE runner (`25250CE`, LOCK +₹22,998.89) rescued the day to +₹13,870.18.
- Over the 45-day full-engine ledger, total `surrenderedFromPositivePeak` was **+₹230,421.90** across 21 days—confirming that unguarded giveback is the account's primary capital leak.

---

## 6. Audit of Isolated Rule Tests (Doc 207/209/210)

Doc 207/210 selected **`NONE`** (`no candidate qualified`). Re-auditing `results_shadow_comparison.csv` confirms why every isolated entry rule failed the dual-half + runner-preservation standard:

| Rule | All Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | ExBest (All / Early / Later) ₹ | Lost/Add ≥20% | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| `trend_conflict` | +36,887.23 | +4,006.57 | +32,880.66 | +19,272.19 | +15,888 / **-9,955** / +11,881 | **1 / 0** (Early/Strict) | Best candidate, but killed 1 runner & hurt Early ExBest |
| `failed_thrust` | +3,397.72 | +3,143.87 | +253.85 | **-25,554.06** | -23,583 / -23,837 / -15,157 | **1 / 0** | Fails strict (-25.6k) & all ExBest |
| `failed_followthrough` | -4,089.95 | +18,104.76 | **-22,194.71** | -19,626.33 | -20,606 / +1,589 / -29,594 | 0 / 0 | Overfits Early; collapses Later/Strict |
| `unconfirmed_recovery` | -49,821.10 | -48,312.76 | -1,508.34 | -11,974.22 | -85,167 / -83,658 / -19,112 | **1 / 0** | Destroys net edge |
| `premium_refusal` | -24,481.04 | -24,481.04 | +0.00 | +0.00 | -24,481 / -24,481 / +0 | 0 / 0 | Refused 1 winner (0/1) |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 / 0 | 0 / 0 | Zero triggers affected |

None improved ExBest across both halves without losing a `≥20%` runner. Even `trend_conflict` (which improved Later 23d by +₹32,880.66 and Stress Δ by +₹57,179.18) suffered negative Early ExBest (-₹9,954.79) and Strict ExBest (-₹1,727.29) from losing 1 Early runner.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks**: `conductor` (+₹4,868.36/d) leads `futures_only` (+₹3,091.18/d) by **+₹1,777.18/d** and `random_entry` (-₹3,867.07/d) by **+₹8,735.43/d**, with low daily correlation to `futures_only` (`0.268`) and `random_entry` (`-0.175`). However, **all** alpha over `futures_only` occurred before 21 Nov; in Later 23d `conductor` trailed at -₹1,252.04/d.
- **Clone Cluster & Concentration**: `conductor` is virtually indistinguishable from its shadow siblings on exact `(day, int_sec, key)` entry Jaccard: **`conductor_pf` (98.8%, 167/167 vs 169)**, **`conductor_pl` (90.5%, 153/167 vs 155)**, and **`conductor_pp` (89.8%, 150/167 vs 150)**. It is heavily driven by **`apex_edge` (70.2%, 120/167 vs 124)**, `edge_gate_trail` (63.3%), and `edge_gate_only` (59.4%).
- **Overfitting Risk — `HIGH`**: Pool transitions across 45d (Oct–Nov pools → 23 Dec `PairConductor`), reliance on 2–3 outlier Oct/Nov days (Strict ex-best-2 is -₹25,377.25), and 70.7% `touch`-dependent fills indicate severe regime overfitting.

---

## 8. Ranked Concrete Improvement Proposals

1. **Account-Level Peak-Giveback Lock & Daily Drawdown Circuit Breaker (`PairConductor._own_exit` + `admit`)**
   - *Mechanism*: Arm a visible-bid VWAP floor (`visible_bid(ctx, o, pos["qty"])`) once MFE reaches `+10%` to exit at `+2%` (protecting the 6 `≥+10%` and 17 `≥+5%` peak-to-loss Dec reversals without clipping `+20%` targets), plus a daily account stop halting new entries once daily closed P&L drops `-₹10,000` below intraday closed peak or after 2 consecutive stops.
   - *Expected Benefit*: Directly targets the **+₹230,421.90** surrendered peak and the 6 Dec positive-to-negative days.
   - *Runner Risk*: Low if floor arms at `≥+10%` and exits at `+2%` (allows normal pullbacks up to `+10%` and keeps `≥20%` runners intact unless they retrace >80% of MFE).
   - *Execution/Fee Realism*: Must execute only on `visible_bid` depth (no `touch`/LTP triggers) and factor ~₹280/trade round-trip fees into the breakeven line (`+2%`).

2. **Mid-Morning Chop Gate (`09:45–11:59` IST) + `PE` Side Restriction**
   - *Mechanism*: Block or half-size `09:45–11:59` entries (`82t, -₹70,846.46`, especially `10:30–11:59` at `34%W, -₹63,689.67`), and require stricter confirmation (e.g., `COMPRESSION`/`UNCERTAIN` regime or `trend_conflict` pass) specifically on `PE` trades (`93t, 46%W, -₹19,689.26` vs `CE` `+₹238,765.42`).
   - *Expected Benefit*: Eliminates the worst time-of-day bleed and asymmetric `PE` stop-outs (including the `17.8s` `26050PE` loss) while preserving the `09:15–09:44` (+₹150.6k) and `12:00–13:59` (+₹128.0k) windows.
   - *Runner Risk*: Moderate—must verify OOS that `09:45–11:59` `CE` runners (like 2026-10-27 `22700CE` at 10:01) are not excluded without offsetting loss savings.
   - *Execution/Fee Realism*: Reduces turnover by ~35–45%, saving ~₹15k–₹20k in fees across 45 days.

3. **Same-Step Lapse Substitution Guard (`Conductor._step` lines 660–664)**
   - *Mechanism*: When an `owner` entry lapses/releases on a step, log and quarantine same-step rival triggers (`spot_orb45`) unless a fresh quote + visible ask depth check confirms <1% premium chase since trigger and zero `trend_conflict`.
   - *Expected Benefit*: Prevents chasing stale secondary breakouts on thin/gapping options after `apex_edge` fails to print.
   - *Runner Risk*: Low; only filters secondary fallback entries on lapsed ticks.
   - *Execution/Fee Realism*: Enforces `sweep` ask-depth verification prior to committing capital.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`IMPROVE_TEST`** — do **not** run unguarded `PairConductor` live with real capital; shadow/pause live risk until a modified configuration passes the pre-registered OOS bar below.
- **Pre-Registered OOS Acceptance Bar**:
  - **Sample Size**: Minimum **30 consecutive live/shadow trading sessions** (≥60 closed trades) strictly post-modification (no overlap with Oct–Dec 2026 data).
  - **Primary Pass Metrics**:
    1. **After-fee `sweep/sweep` net P&L > +₹1,500/day** (annualized > +₹3.75L on ₹1L/day reset) **and** positive **Ex-Best-2 day net P&L > ₹0**.
    2. **Max Drawdown < ₹45,000** (45% of daily capital base; < 1/3 of current -₹134,980 DD).
    3. **Peak-to-Loss Reversal Rate** for trades reaching `≥+5%` MFE reduced from 17% (17/100) to **≤5%**, and `surrenderedFromPositivePeak` **< 40%** of gross profit.
    4. **Runner Retention**: Preserve `≥20%` runner capture rate at **≥6%** of closed trades (matching 45d 10/167 baseline).
  - **Kill Criteria (Immediate Retirement to `RETIRE_CANDIDATE`)**: Fail if 30-session OOS **Ex-Best-2 net P&L ≤ ₹0**, **cumulative 20-session drawdown exceeds -₹50,000**, or `touch`-only vs `sweep/sweep` P&L divergence exceeds **30%**.
