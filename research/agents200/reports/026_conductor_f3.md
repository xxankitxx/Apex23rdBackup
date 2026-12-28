<!-- Agent 026 | target=conductor_f3 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:28:06 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` · Overfitting Risk: `HIGH`)**

`conductor_f3` should be retired from active shadow promotion. While its 45-day headline net (`+₹336,027.38`, `+₹7,467.28/day`) beats `conductor` (`+₹4,868.36/day`), that edge is an illusion driven by pre-Nov-21 tailwinds, two outlier days (`+₹411,020.43`), fractional-lot sizing, and `touch` fill assumptions. On strict whole-lot funding (`32d`), the book loses `-₹55,021.83` (`-₹335,580.64` ex-best-2); in the Later 23d (`≥23 Nov`), gross P&L turns deeply negative (`-₹280,439.25` gross, `-₹352,487.86` net); and in Doc 192's 30-session sweep (`12 Nov–24 Dec`), it lost `200 of 339` trades (`19/27` red days) and was labeled **`Retire: safe now`**. Doc 207/210 evaluated six isolated entry rules and concluded **`NONE — no candidate qualified`**.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net After Fees** | **+₹336,027.38** | +₹688,515.24 | **-₹352,487.86** | -₹119,479.62 | **-₹55,021.83** |
| **Gross P&L** | +₹509,843.75 | +₹790,283.00 | -₹280,439.25 | -₹111,078.50 | +₹55,198.00 |
| **Total Fees** | +₹173,816.37 | +₹101,767.76 | +₹72,048.61 | +₹8,401.12 | +₹110,219.83 |
| **Avg / Med Day** | +₹7,467.28 / -₹1,158.13 | +₹31,296.15 / +₹12,932.07 | -₹15,325.56 / -₹16,128.10 | -₹29,869.90 / -₹31,013.28 | -₹1,719.43 / -₹12,724.75 |
| **G / R / Idle Days** | 21 / 23 / 1 | 15 / 7 / 0 | 6 / 16 / 1 | 1 / 3 / 0 | 11 / 20 / 1 |
| **Ex-Best-2 Net** | **-₹74,993.05** | +₹277,494.81 | **-₹423,340.26** | -₹108,386.95 | **-₹335,580.64** |
| **Max Drawdown** | **-₹369,997.44** | -₹47,810.31 | -₹369,997.44 | -₹136,989.20 | -₹352,151.34 |
| **Closes (W/L, Loss%)** | 581 (288/293, 50.4%) | 311 (175/136, 43.7%) | 270 (113/157, 58.1%) | 41 (14/27, 65.9%) | 393 (184/209, 53.2%) |
| **≥20% Runners** | 33 (5.7%) | 18 (5.8%) | 15 (5.6%) | 2 (4.9%) | 22 (5.6%) |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py`, `SHADOW_FILLERS["f3"] = (("t28_fill",), "R-022")` (line 1424). Inside `shadow_members()` (lines 1733–1736, 1755), when `policy == "f3"`, the account inherits the exact live pool `ms` (tier-1 main family + existing tier-2 fillers) and appends `t28_fill` as an additional **tier-2 shadow filler** (`standing="low"`, `tier=2`, `bench=True`, `rule="R-022"`) provided `t28_fill` is in `order` and not already present in `ms`:
- **Role**: Tier-2 VWAP retest filler (`R-022` admits `t28_fill` on the eligible VWAP side) that trades only when the account is flat, hands over priority to tier-1 main-family triggers, and sits behind the live pool's own fillers on tie-breaks.
- **Unverified Doc 209 Hypothesis**: Compare VWAP slope direction with trade side at retest and require an aligned change only on recrossings (acknowledging flat VWAP can accompany legitimate emergence). Doc 207/210 rejected all isolated variants (`NONE` qualified).

---

## 3. 45-Day Replay Stability

The replay reveals extreme structural fragility across every robustness axis:
1. **In-Sample vs. Post-20 Nov Collapse**: Early 22d (`≤20 Nov`) generated `+₹688,515.24` (`+₹31,296.15/day`, `43.7%` loss rate, max DD `-₹47,810.31`). Later 23d (`≥23 Nov`) collapsed to **`-₹352,487.86`** (`-₹15,325.56/day`, `58.1%` loss rate, `16/22` active days red, max DD **`-₹369,997.44`** — 3.7x the ₹1,00,000 daily reset). Late December (`21–24 Dec`) deteriorated further to `-₹29,869.90/day` (`65.9%` loss rate).
2. **Tail Dependence & Negative Median**: Across all 45 days, median daily P&L is `-₹1,158.13` (`23` red vs `21` green). Removing just the top 2 days (`+₹411,020.43`, anchored by `2026-11-17` `+₹219,709.02`) flips 45d net to **`-₹74,993.05`**.
3. **Strict Whole-Lot Failure**: On the 32 strict whole-lot days, gross P&L is `+₹55,198.00`, which fees (`+₹110,219.83`) crush into a **`-₹55,021.83`** net loss (`-₹1,719.43/day`, `20` red vs `11` green, ex-best-2 `-₹335,580.64`). Thus, `+₹391,049.21` of 45d net P&L occurred on the 13 non-strict/fractional-sizing days.
4. **Fee & Liquidity Drag (`touch` vs `sweep`)**: Fees (`+₹173,816.37`) consumed **34.1%** of gross P&L (`+₹509,843.75`). Only `203/581` (`34.9%`) trades executed `sweep/sweep`; **`378/581` (`65.1%`)** relied on at least one `touch` fill (`129` `sweep/touch`, `123` `touch/sweep`, `126` `touch/touch`). Defective `19 Oct` (`+₹169,246.33`, `17` closes) is excluded; `1` stale exit, `0` gap trades.

---

## 4. Trade-Level Forensics

- **Exit Reasons**: Two tail-win exits (`10 COUNCIL TP` = `+₹652,540.36`, `100%` W; `12 COUNCIL TIME` = `+₹349,174.41`, `100%` W) generated **`+₹1,001,714.77`** across 22 trades, supported by `COUNCIL STALL_LOCK` (`45t`, `+₹278,888.49`, `100%` W) and `COUNCIL BE_LOCK` (`57t`, `+₹208,234.15`, `98.2%` W). These barely offset two catastrophic bleeders: **`COUNCIL SL`** (`56t`, `0.0%` W, **`-₹1,068,147.48`**, `-₹19,074.06/t`) and **`COUNCIL FWD_TRAIL`** (`80t`, `17.5%` W, **`-₹353,367.37`**, `-₹4,417.09/t`), plus `STOP (filler premium -7.1%)` (`11t`, `-₹85,492.02`), `TRAIL` (`9t`, `-₹60,799.28`), and `EARLY_CUSHION` (`19t`, `-₹21,852.51`).
- **Hold Duration (Critical Structural Signal)**: Trades closed inside 2 minutes (`<30s`: `11t`, `27%` W, `-₹51,439.46`; `30–119s`: `86t`, `23%` W, **`-₹630,123.61`**) totaled `97` trades (`16.7%` of volume) and lost **`-₹681,563.07`**. Conversely, `600–1799s` (`174t`, `58%` W) produced `+₹846,137.77` and `>=1800s` (`38t`, `63%` W) added `+₹78,266.09`.
- **Regimes**: Only `DIRECTIONAL` (`191t`, `+₹319,400.63`, ex-best `+₹114,265.91`, strict `+₹132,838.97`) and `WARMING` (`59t`, `+₹175,657.05`, ex-best `+₹62,114.12`, strict `+₹44,473.99`) survived both ex-best and strict checks. `UNCERTAIN` (`91t`, `-₹147,098.95`), `BREAKOUT` (`22t`, `-₹115,608.75`), and `RANGE` (`78t`, `-₹3,360.83`) lost `-₹266,068.53` combined, while `COMPRESSION` (`102t`, `+₹76,101.15` headline) collapsed to `-₹19,316.28` ex-best and **`-₹153,335.21` strict net**.
- **CE vs PE & Monthly Drift**: `CE` (`294t`, `53%` W, `+₹434,943.40`) carried all profit while `PE` (`287t`, `46%` W, `-₹98,916.02`) bled. Monthly P&L decayed sharply: Oct `+₹134,827.37` (`53%` W), Nov `+₹508,589.38` (`54%` W), **Dec `-₹307,389.37` (`42%` W, fees `+₹55,894.62`)**.
- **IST Time-of-Day**: Bimodal split — `09:15–09:44` (`+₹232,208.94`, `55%` W) and `12:00–13:59` (`+₹405,720.33`, `54%` W) made money, while `09:45–11:59` (`258t`, `-₹154,958.56`) and `14:00–14:59` (`67t`, `-₹146,943.33`) bled. *Flagged as HIGH overfit risk — do not apply arbitrary clock walls.*
- **Top 5 Winners / Losers**: Winners (`+₹84.1k` to `+₹97.2k`) all held `270s–900s` (`4 COUNCIL TP`, `1 COUNCIL TIME`). Losers (`-₹37.3k` to `-₹69.9k`) were all `COUNCIL SL`, 4 of 5 dying in `32s–194s`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `19` active Dec paper days (`194` trades), **`104` trades (`53.6%`)** had `peak_pts > 0` before ending negative — including **`42`** reaching `>=+5%`, **`9`** reaching `>=+10%`, and **`3`** reaching `>=+15%`. Furthermore, **`7` Dec days** flipped from positive closed balance to red (e.g., `2026-12-23`: closed peak `+₹8,273.40` → close `-₹43,170.10`, a `-₹51,443.50` reversal; `2026-12-24`: peak `+₹29,737.73` → `+₹12,058.77`).

The `2026-12-28` log (`9` closes, `+₹7,950.59` close vs `+₹9,059.95` peak) exposes two exact live failure modes:
1. **Rapid Same-Side Re-Entry Whip-outs**: `09:35:54` `25200CE` (`-7.6%` filler STOP in 48s, `-₹7,399.25`) was followed 67s later by `09:37:49` `25200CE` (`-7.5%` filler STOP in 34s, `-₹7,127.16`). Likewise, `10:02:01` `25250PE` (`COUNCIL SL`, `-₹20,765.14`) was followed 6s later by `10:15:01` `25300PE` (`-10.3%` hard STOP in 59s, `-₹9,252.13`).
2. **Mid-Single-Digit Peak Givebacks**: `10:02:01` `25250PE` reached `+6.00 pts (+5.9%)` before reversing `-17.95 pts` into `COUNCIL SL` (`-₹20,765.14`), while `09:21:00` `25300PE` reached `+12.80 pts (+10.4%)` yet exited `COUNCIL BE_LOCK` for just `+₹221.98` net.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

None of the six isolated Doc 207/209 rules rescued `conductor_f3` across both halves without runner damage or still-losing OOS totals:

| Rule | All (44d) Δ ₹ | Early (22d) Δ ₹ | Later (22d) Δ ₹ | Strict (31d) Δ ₹ | Lost/Add ≥20% | AvoidedL / RefusedW | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| `trend_conflict` | **+143,520.63** | +92,782.75 | +50,737.88 | +89,396.13 | **1 / 0** | 40 / 28 | Best Δ, but Later still `-₹316,770.54`; Strict only `+₹19,353.74`; loses 1 runner |
| `failed_thrust` | **+128,782.00** | +75,704.79 | +53,077.21 | +62,652.59 | **1 / 0** | 32 / 18 | CashPath `-₹18,929.46`; Later still `-₹314,431.21`; Strict still `-₹7,389.80` |
| `premium_refusal` | -14,398.17 | -19,221.11 | +4,822.94 | +23,833.10 | 0 / 0 | 4 / 4 | Hurts Early/All; 1:1 L/W filter |
| `unconfirmed_recovery` | -52,053.52 | -43,721.13 | -8,332.39 | +57,578.45 | **2 / 0** | 51 / 52 | Destroys 2 runners; negative in both halves |
| `failed_followthrough` | -68,354.96 | -102,665.08 | +34,310.12 | -52,250.47 | **1 / 0** | 0 / 0 | CashPath `-₹101,311.57`; hurts All/Early/Strict |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | 0 / 0 | Inactive no-op |

Even `trend_conflict` and `failed_thrust`, which improved both halves (`+₹50.7k` and `+₹53.1k` in Later 22d), left Later 22d bleeding `>₹314,000` (`~-₹14,300/day`) and destroyed a `≥20%` runner (`1/0`).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day)**: `conductor_f3` (`+₹7,467.28`) outperforms `conductor` (`+₹4,868.36`, `+₹2,598.92`), `futures_only` (`+₹3,091.18`, `+₹4,376.10`), and `random_entry` (`-₹3,867.07`, `+₹11,334.34`) on 45d headline—**but underperforms `futures_only` by `-₹4,810.61/day` on strict whole-lot (`-₹1,719.43` vs `+₹3,091.18`)**, and matched `random_entry` noise in Doc 192's 30-session OOS sweep.
- **Clone Overlap**: `conductor_f3` has **`69.6%` exact-entry `(day, int_sec, key)` Jaccard overlap** (`413/581 vs 425`) with five sibling books (`conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, `conductor_alt`) and **`67.5%`** (`411/581 vs 439`) with `conductor_f8`. Daily Pearson correlations are low (`0.285` vs `conductor`, `0.087` vs `futures_only`, `-0.157` vs `random_entry`) because the ~156–168 extra `t28_fill` trades inject severe late-sample drawdown variance without durable alpha.
- **Overfitting Risk: `HIGH`**. Evidence: `+₹688.5k` Early vs `-₹352.5k` Later flip, negative ex-best-2 (`-₹74.99k`), negative strict whole-lot (`-₹55.02k`), `65.1%` touch-fill reliance, and bimodal IST clock effects.

---

## 8. Ranked Concrete Improvement Proposals (If Tested Further)

1. **Same-(Side, Strike) Post-Stop Structural Cooldown + VWAP-Slope Alignment on Recrosses (`trend_conflict` + Doc 209)**:
   - *Mechanism*: Enforce a post-stop cooldown (block `R-022` `t28_fill` re-entries on the same `(side, strike)` for `>=180s` or until a fresh non-overlapping VWAP cross completes) AND require VWAP-slope alignment on repeated recrosses.
   - *Expected Benefit*: Targets the `-₹681,563.07` bleed in `<120s` holds (`97` trades, `23.7%` W), eliminates `12-28`-style back-to-back whip-outs (`-₹14.5k` CE, `-₹30.0k` PE), and builds on `trend_conflict` (`+₹143.5k` Δ).
   - *Runner Risk*: Medium-low (recross-only slope check preserves first-emergence flat-VWAP runners; `trend_conflict` lost `1` `>=20%` runner).
   - *Execution/Fee Realism*: Directly cuts churn fees (`₹173.8k` total) and touch-slippage entries on choppy bars.
2. **MFE `>=+5%` VWAP-Loss De-Risking + Removal of `COUNCIL FWD_TRAIL` Sub-10% Trigger**:
   - *Mechanism*: Once MFE reaches `>=+5%` (capturing `42` of `104` Dec peak-to-loss reversals), replace full `COUNCIL SL` (`-₹1,068,147.48` across `56t`) with a breakeven-plus-fee floor (`+1.0%`) triggered only on structural VWAP reclaim failure, and disable `COUNCIL FWD_TRAIL` (`80t`, `17.5%` W, `-₹353,367.37`) below `+10%` gain.
   - *Expected Benefit*: Prevents `+5.9%` peaks (`12-28 25250PE`) from becoming `-₹20.8k` `COUNCIL SL` hits.
   - *Runner Risk*: **High if floor is tight** — `2026-12-28 10:19` `25250CE` suffered `-6.60 pts` worst drawdown before hitting `+40.5%`. Must audit `>=20%` runner survival (`33` baseline).
   - *Execution/Fee Realism*: Must be evaluated strictly on `sweep/sweep` fills; `BE_LOCK` (`+₹221.98` gross/net on `12-28`) becomes negative under sweep bid-ask slippage + fees.
3. **Strict Whole-Lot + `sweep/sweep` Liquidity Gate (Suppressing `R-022` in `UNCERTAIN` / `BREAKOUT`)**:
   - *Mechanism*: Suspend `R-022` `t28_fill` admissions during `UNCERTAIN` (`-₹147.1k`) and `BREAKOUT` (`-₹115.6k`) states and require whole-lot funding on ₹1,00,000 capital with `sweep/sweep` entry depth.
   - *Expected Benefit*: Cuts `-₹262,707.70` in structural negative-EV regimes (`113` trades) without arbitrary IST clock walls.
   - *Runner Risk*: Medium (`6` of `33` `>=20%` runners occur in `UNCERTAIN`+`BREAKOUT`; expanding exclusion to `RANGE`+`COMPRESSION` would sacrifice `17/33` runners).
   - *Execution/Fee Realism*: Forces honest validation free of `touch` fills (`378/581`) and fractional sizing artifacts (`+₹391.0k` non-strict boost).

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`**. `conductor_f3` is redundant with its `69.6%` Jaccard clone cluster, loses money on strict whole-lot (`-₹55,021.83`), loses money ex-best-2 (`-₹74,993.05`), bled `-₹352,487.86` over the last 23 days and `-₹307,389.37` in December, and had zero qualifying rule fixes in Doc 207/210.

**Pre-Registered OOS Acceptance Bar (required only if owner chooses to test Proposals 1–3 before permanent retirement)**:
- **Sample Size**: Minimum `30` consecutive forward trading sessions AND `>=200` closed trades under live/strict whole-lot ₹1,00,000 reset sizing on `sweep/sweep` execution basis.
- **Pass Metrics (all mandatory)**:
  1. After-fee strict whole-lot net P&L `> +₹1,500/day` AND exceeding `futures_only` (`+₹3,091.18/day` benchmark) on incremental marginal contribution vs base `conductor`.
  2. Ex-best-2 OOS net `> ₹0` with `>=55%` green active days and max drawdown `<= ₹100,000` (`1.0x` daily capital).
  3. Peak-to-loss reversal rate on `>=+5%` MFE trades reduced from `42/194` (`21.6%`) to `<10%`, while retaining `>=85%` of baseline `>=20%` runner capture rate (`>=5%` of trades).
- **Kill Criteria (immediate permanent retirement)**: Any rolling 15-session OOS drawdown `> ₹125,000`, `sweep/sweep` strict whole-lot net `< ₹0` at `N >= 100` trades, or marginal OOS Sharpe/P&L below base `conductor` (`+₹4,868.36/day` reference).
