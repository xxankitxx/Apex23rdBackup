<!-- Agent 028 | target=conductor_f5 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:18 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`, Overfitting Risk: `HIGH`).**

`conductor_f5` fails every robustness, execution-realism, and out-of-sample stability check. Although its 45-day headline net is **+₹296,012.73**, **100%+ of that edge is illusory**: excluding the top 2 days drops net to **-₹178,250.79**, enforcing strict whole-lot fills turns it negative (**-₹27,381.27**), and its median session loses **-₹5,458.35** (17 green / 27 red / 1 idle). Worse, performance bifurcates violently between Early 22d (**+₹690,241.50**) and Later 23d (**-₹394,228.77**), consistent with both Doc 192 §9 (`Retire: safe now`) and Doc 207/210 (`NONE — no candidate qualified`).

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net After Fees (₹)** | +296,012.73 | +690,241.50 | -394,228.77 | -110,300.03 | -27,381.27 |
| **Gross P&L (₹)** | +518,180.00 | +794,352.00 | -276,172.00 | -98,553.00 | +132,928.25 |
| **Fees Paid (₹)** | +222,167.27 | +104,110.50 | +118,056.77 | +11,747.03 | +160,309.52 |
| **Avg / Median Day (₹)** | +6,578.06 / -5,458.35 | +31,374.61 / +4,671.33 | -17,140.38 / -13,712.51 | -27,575.01 / -24,450.72 | -855.66 / -7,977.67 |
| **G / R / Idle Days** | 17 / 27 / 1 | 12 / 10 / 0 | 5 / 17 / 1 | 1 / 3 / 0 | 9 / 22 / 1 |
| **Ex-Best-2 Net (₹)** | -178,250.79 | +215,977.98 | -463,533.51 | -107,510.41 | -409,689.74 |
| **Max Drawdown (₹)** | -422,503.80 | -45,923.04 | -422,503.80 | -127,809.61 | -389,409.13 |
| **Closes (W/L/F, Loss%)** | 765 (387/378/0, 49.4%) | 309 (179/130/0, 42.1%) | 456 (208/248/0, 54.4%) | 77 (35/42/0, 54.5%) | 585 (284/301/0, 51.5%) |
| **≥20% Runners** | 31 | 16 | 15 | 2 | 22 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py` (`SHADOW_FILLERS`, line 1426), policy `f5` is defined as:
- `"f5": (("p02_top1",), None)  # the forecast's top 1 % edge, every trigger`

`conductor_f5` appends the tail-forecast book `p02_top1` as an extra filler source behind the pool with **no row-level admission rule** (`None`), taking every `p02_top1` trigger when the slot is open. Unlike `REGIME_SHADOW["p1"]` (`conductor_p1`, lines 1445–1449), `conductor_f5` carries no `regime_admit` filter. Crucially, `conductor.py` lines 1446–1447 explicitly document an unresolved contamination risk on `p02_top1`: *"it is not known whether the forecast model had already seen the replayed days."*

**Unverified prior candidate hypothesis:** require `p02_top1`'s incremental gain to cover forced handover costs using actual recent bid depth, rejecting if it adds no net after pricing displaced main-tier orders. Doc 192 §9 (30-session sweep, 12 Nov–24 Dec) confirms the unvetted filler lost **299 of 531** trades, lost **17 of 27** days, averaged **-0.20** (**-0.51** ex-best-2), and yielded only **0.16%** before costs.

---

## 3. 45-Day Replay Stability & Execution Realism

- **Severe Regime / Time-Split Collapse:** From Early 22d to Later 23d, net P&L swings by **-₹1,084,470.27** (`+₹690,241.50` to `-₹394,228.77`). Trade frequency jumps **+41.1%** per day (`14.05/day` to `19.83/day`), loss rate rises **+12.3 pp** (`42.1%` to `54.4%`), and Max DD explodes 9.2× from `-₹45,923.04` to **-₹422,503.80** (exceeding 4.2× the ₹1,00,000 daily reset capital and exceeding total 45d net). The final 4-day block (`21–24 Dec`) averages **-₹27,575.01/day** (`-₹110,300.03` total).
- **Concentration in 2 Outliers:** Top 2 days supply **+₹474,263.52** (`160.2%` of 45d net), led by `2026-11-17` (`+₹333,829.02`). Removing the best 2 days collapses 45d net to **-₹178,250.79** and Later 23d to **-₹463,533.51**. (Excluded defective `19 Oct` had `+₹195,042.50` across 15 closes.)
- **Fees & Touch-Fill Inflation:** Fees consume **42.87%** of 45d gross (`₹222,167.27` vs `+₹518,180.00`). Under `Strict whole` (32d), gross `+₹132,928.25` is completely erased by `+₹160,309.52` fees, yielding **-₹27,381.27** net (`-₹409,689.74` ex-best-2). Moreover, across all 765 fills (`1 stale exit`, `0 gap trades`), only **192 (25.1%)** are pure `sweep/sweep`; **573 (74.9%)** rely on optimistic `touch` pricing (`241 touch/touch`, `241 sweep/touch`, `91 touch/sweep`; summary `Sweep/Touch: 192/814`).

---

## 4. Trade-Level Forensics

### Exit Reasons (45d Non-Defect Fills)
| Exit Reason | N | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `TARGET (premium)` | 154 | 100.0% | +925,968.21 | +6,012.78 | +48,063.29 |
| `STOP (premium)` | 151 | 0.0% | -904,902.47 | -5,992.73 | +40,155.47 |
| `COUNCIL FWD_TRAIL` | 83 | 16.9% | -388,613.15 | -4,682.09 | +21,109.65 |
| `COUNCIL BE_LOCK` | 56 | 98.2% | +201,858.14 | +3,604.61 | +19,128.86 |
| `COUNCIL SL` | 56 | 0.0% | -1,035,989.96 | -18,499.82 | +16,718.46 |
| `COUNCIL STALL_LOCK` | 48 | 100.0% | +289,928.12 | +6,040.17 | +13,456.13 |
| `COUNCIL STALL` | 27 | 44.4% | -11,090.00 | -410.74 | +6,985.25 |
| `TIME (max hold 30 min)` | 23 | 60.9% | +32,734.90 | +1,423.26 | +6,144.85 |
| `COUNCIL TIME` | 12 | 100.0% | +390,718.77 | +32,559.90 | +5,579.73 |
| `COUNCIL TP` | 10 | 100.0% | +591,638.99 | +59,163.90 | +3,965.76 |
| `STOP (premium -10.2 %)` / `-10.1 %` | 10 | 0.0% | -100,474.21 | -10,047.42 | +2,509.46 |

- **Exit Asymmetry:** Standard `TARGET (premium)` vs `STOP (premium)` nets just **+₹21,065.74** across 305 trades (`+₹69`/trade). Meanwhile, 56 `COUNCIL SL` exits hemorrhage **-₹1,035,989.96** (`-₹18,499.82`/trade) and 83 `COUNCIL FWD_TRAIL` exits lose **-₹388,613.15** (`16.9%` WR). Total 45d profitability rests on just **22 trades** (`COUNCIL TP` + `COUNCIL TIME` = **+₹982,357.76**).
- **Regimes:** Only `DIRECTIONAL` (`182t`, `+₹312,558.23`, ex-best `+₹58,515.08`, strict `+₹213,630.25`, `10` ≥20%) and `WARMING` (`53t`, `+₹188,016.21`, ex-best `+₹74,473.28`, strict `+₹50,554.05`, `3` ≥20%) hold up. `COMPRESSION` (`156t`, `+₹26,902.27`) collapses to **-₹65,834.66** ex-best and **-₹172,686.12** strict; `UNCERTAIN` (`125t`, **-₹116,588.53**), `BREAKOUT` (`27t`, **-₹56,088.89**), `EXHAUSTION` (`35t`, **-₹41,992.11**), and `RANGE` (`180t`, **-₹31,818.25**) destroy capital.
- **CE vs PE & Monthly Drift:** `CE` (`514t`, 52%W, `+₹299,243.67`) carries all gains while `PE` (`251t`, 47%W, `-₹3,230.94`) is net negative. Monthly results decay monotonically into live December: `2026-10` `+₹190,116.43` (`110t`, 56%W, fees `₹39,977.07`), `2026-11` `+₹480,602.30` (`268t`, 56%W, fees `₹81,134.20`), and `2026-12` **-₹374,706.00** (`387t`, **45%W**, fees **`₹101,056.00`**).
- **IST Time-of-Day & Hold Duration:** `09:15–09:44` (`93t`, `+₹198,683.21`) and `12:00–13:59` (`259t`, `+₹490,958.96`) are positive, while `09:45–11:59` (`291t`, `-₹190,409.18`) and `14:00–14:59` (`121t`, `-₹200,252.67`) bleed heavily (`15:00+`: `1t`, `-₹2,967.59`). *(Note: Blocking `09:45–11:59` or `14:00+` via clock cutoffs would be pure hindsight overfitting.)* By hold duration, **30–599s** (`405t`, 52.9% of all trades) loses **-₹689,580.89** (`30–119s`: `190t`, 42%W, `-₹495,557.25`; `120–599s`: `215t`, 49%W, `-₹194,023.64`), whereas `≥600s` (`186t`, 60–65%W) earns **+₹929,258.84**.
- **Top 5 Winners:** `2026-11-17 25400CE` (`900s`, `COUNCIL TIME`, `+₹110,685.71`); `2026-11-17 25350CE` (`900s`, `COUNCIL TIME`, `+₹103,281.05`); `2026-11-17 25450PE` (`270s`, `COUNCIL TP`, `+₹103,166.19`); `2026-10-27 22700CE` (`686s`, `COUNCIL TP`, `+₹89,214.24`); `2026-12-08 26150PE` (`626s`, `COUNCIL TP`, `+₹75,031.45`).
- **Top 5 Losers:** `2026-11-17 25450CE` (`390s`, `COUNCIL SL`, `-₹92,426.53`); `2026-10-27 22700CE` (`75s`, `COUNCIL SL`, `-₹52,910.33`); `2026-10-27 22750PE` (`32s`, `COUNCIL SL`, `-₹44,414.85`); `2026-10-27 22650PE` (`17s`, `COUNCIL SL`, `-₹42,542.57`); `2026-11-09 24900CE` (`194s`, `COUNCIL SL`, `-₹36,750.51`). All five largest losses are `COUNCIL SL` within 17–390s.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across **390** December paper trades (`19` active days), **181 trades (46.4%)** went positive (`peak_pts > 0`) before closing negative—including **39** reaching **≥+5%**, **7** reaching **≥+10%**, and **3** reaching **≥+15%**. At the session level, **6 of 19** Dec days flipped from positive closed balance to negative close.

- **Intraday Giveback Examples:** On `2026-12-23` (`7t`), closed balance peaked at **+₹8,273.40** (`net_rs`) before ending **-₹24,563.98** (`-₹32,837.38` reversal). On `2026-12-24` (`6t`), peak **+₹29,737.73** faded 59.4% to **+₹12,058.77**. On `2026-12-22`, extreme filler churn (`58` trades) produced **-₹73,342.75** (`pnl_rs(gross)`).
- **2026-12-28 Autopsy (`4t`, `+₹17,191.11` net):** `25350PE` (`+20.0%` peak, `+₹16,032.28`) and `25250CE` (`+40.5%` peak, `+₹22,998.89`, locked at `+18%` arming) carried the day, while `25300PE` peaked at `+12.80 pts (+10.4%)` and was rescued only at **+₹221.98** by `COUNCIL BE_LOCK`. Crucially, `25250PE` reached **+6.00 pts (+5.9%)**—sitting in the unguarded `+5%` to `+10%` dead zone below `BE_LOCK`—before reversing to **-₹22,062.04** (`COUNCIL SL`).
- **Root Cause:** Because `p02_top1` enters low-conviction noise (`0.16%` pre-cost edge) without regime/depth gating, scalps frequently tick `+1%` to `+9%` green (`181` trades, `32` in the `+5%–10%` band) and then mean-revert straight through `COUNCIL FWD_TRAIL` or full `-₹18.5k` `COUNCIL SL` before any lock arms.

---

## 6. Audit of Isolated Rule Tests (Doc 207/209)

| Rule | All Δ ₹ (44d) | Early Δ ₹ (22d) | Later Δ ₹ (22d) | Strict Δ ₹ (31d) | Lost/Add ≥20% | Stress Δ (All) |
|---|---:|---:|---:|---:|---|---:|
| `failed_followthrough` | -163,779.34 | -155,298.25 | -8,481.09 | -131,597.55 | 1 / 0 | -163,170.07 |
| `failed_thrust` | +68,174.70 | -32,721.51 | +100,896.21 | +41,545.89 | 0 / 0 | +97,450.20 |
| `premium_refusal` | -12,309.91 | -31,116.90 | +18,806.99 | +18,806.99 | 0 / 0 | -6,809.87 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | +0.00 |
| `trend_conflict` | +48,291.06 | -7,536.90 | +55,827.96 | +12,692.89 | 1 / 0 | +89,782.96 |
| `unconfirmed_recovery` | -98,616.78 | -105,916.78 | +7,300.00 | -20,880.36 | 2 / 0 | -27,605.97 |

**Zero rules qualified.** None improved both halves: `failed_thrust` and `trend_conflict` helped `later` (`+₹100,896.21` and `+₹55,827.96`) but hurt `early` (`-₹32,721.51` and `-₹7,536.90`; ex-best `-₹66,942.81` and `-₹25,938.55`). Moreover, `trend_conflict` sacrificed 1 `>=20%` runner, and even under the best rule (`failed_thrust`), `later` still lost **-₹308,356.36** and `strict` remained negative (**-₹859.18**).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Comparison:** 45d headline `+₹6,578.06/day` beats `conductor` (`+₹4,868.36/day`, `+₹1,709.70`), `futures_only` (`+₹3,091.18/day`, `+₹3,486.88`), and `random_entry` (`-₹3,867.07/day`, `+₹10,445.13`), with low daily Pearson correlations (`0.260`, `0.082`, `-0.122`). However, under `Strict whole` (`-₹855.66/day`) and `Later 23d` (`-₹17,140.38/day`), `conductor_f5` underperforms **all three controls**, including `random_entry`.
- **Clone Overlap:** `conductor_f5` has **72.3%** exact-entry Jaccard overlap with **`conductor_p1`** (`666/765` vs `822`) and **54.5%** with `conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, and `conductor_alt` (`420/765` vs `425`). Thus, `54.9%` of its trades (`420/765`) are the shared baseline pool core, and `87.1%` (`666/765`) are duplicated by `conductor_p1` (which at least wraps `p02_top1` in `regime_admit`).
- **Overfitting Risk (`HIGH`):** Combining `conductor.py` L1446–1447's explicit warning of unknown training/replay overlap, the `+₹690.2k` → `-₹394.2k` half-split collapse, `-₹178.3k` ex-best-2, and `-₹27.4k` strict whole-lot net, the Oct/Nov edge is almost certainly non-stationary or leaked in-sample fit.

---

## 8. Ranked Concrete Improvement Proposals

*(If `p02_top1` filler research is ever reopened, any resurrection must replace `conductor_f5` with these structural changes—never arbitrary IST clock cutoffs.)*

1. **Rank 1 — Regime + L2 Depth-Adjusted Handover Gate (Replace `rule=None`):** Restrict `p02_top1` admission to `DIRECTIONAL` and `WARMING` regimes (`+₹312.6k` and `+₹188.0k`, both strict- and ex-best-positive) and require `p02_top1` expected edge > `2 × (half_spread + sweep_impact + round_trip_fees)` on live bid/ask depth, blocking tier-1 displacement. *Benefit:* Cuts `UNCERTAIN`/`RANGE`/`EXHAUSTION` bleed (`-₹246.5k`) and Dec fee churn (`₹101k`). *Runner risk:* Moderate—sacrifices `13/31` ≥20% trades from excluded regimes (including 4 in `COMPRESSION`, though `COMPRESSION` strict net is `-₹172.7k`). *Execution realism:* Evaluated on `sweep/sweep` whole-lot fills only.
2. **Rank 2 — Asymmetric Tail-Loss Cap & Cost-Covered `+7%` Break-Even Floor:** Cap `p02_top1` trades' `COUNCIL SL` at `-10%` premium (preventing `-₹36k` to `-₹92k` outlier stops), remove `COUNCIL FWD_TRAIL` (`16.9%` WR, `-₹388.6k`), and arm a `+1.5%` (fee-covered) stop once MFE hits `+7%`. *Benefit:* Directly targets `30–599s` bleed (`-₹689.6k`) and the `32` Dec trades that peaked `+5%–10%` before dying. *Runner risk:* High—tightening break-even can clip runners with `-5%` to `-7%` pullbacks (e.g., 28 Dec `25250CE` had `-6.60 pts` MAE before `+40.5%`), so ≥67% runner retention must be verified. *Execution realism:* Price break-even exits at bid sweep depth, not touch.
3. **Rank 3 — Clean-Room Leakage Audit + `failed_thrust` Filter:** Re-train/freeze `p02_top1` strictly prior to a fresh out-of-sample block to eliminate L1446–1447 leakage risk, and apply `failed_thrust` (`0/0` ≥20% runners lost, `later +₹100.9k`, `strict +₹41.5k`). *Benefit:* Eliminates late-session reversal traps without touching runners. *Runner risk:* Very low (`0/0` lost in Doc 207/209). *Execution realism:* `failed_thrust` alone still leaves `later` at `-₹308.4k` and `strict` at `-₹859.18`, so it must be paired with Proposals 1–2.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation:** **`RETIRE_CANDIDATE` immediately.** Do not allocate live capital or keep `conductor_f5` running as an ungated shadow book; any future `p02_top1` evaluation should occur solely via `conductor_p1` or a clean-room v2 after fixing forecast leakage.

**Pre-Registered OOS Acceptance Bar (required if a revised `p02_top1` filler is ever re-tested):**
- **Sample Size:** Minimum **40 consecutive post-freeze live/strict-whole sessions** (`>= 200` filler-triggered trades) with verified zero forecast look-ahead.
- **Primary Metric (Strict Whole-Lot, `sweep/sweep` + actual fees):** Positive net P&L (`> +₹1,500/day` incremental over `conductor`), **positive ex-best-2 net**, **positive median session**, and **Max DD < 1.5× daily capital** (`< ₹150,000`).
- **Runner Preservation & Reversal Cap:** Retain `>= 75%` of baseline `>=20%` runners, keep `>=+5%` peak-to-loss reversals `< 15%` of trades, and beat `conductor_p1` net after fees.
- **Kill Criteria (Auto-Retire Immediately):** Halt test if (a) cumulative strict whole-lot net falls below **-₹100,000** at any point, (b) ex-best-2 net is **<= ₹0** at session 20 or 40, or (c) incremental net over `conductor` is **<= ₹0** after session 20.
