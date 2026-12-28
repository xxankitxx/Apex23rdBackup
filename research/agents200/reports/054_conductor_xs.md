<!-- Agent 054 | target=conductor_xs | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:34:14 IST -->

# Agent 054 Forensic Report — `conductor_xs` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`, Overfitting Risk: `HIGH`)**

`conductor_xs` fails on both structural uniqueness and out-of-sample profitability. Its expiry-switch policy (`xswitch`) remained stuck in default `pool` mode (Doc 192 §9), producing a **96.0% exact-entry Jaccard overlap** (`409/410`) with five sibling `conductor_*` shadows while underperforming `conductor` by **`-₹2,584.27/day`** and `futures_only` by **`-₹807.09/day`**. Headline 45-day profitability (`+₹102,784.16`) is an illusion driven by the first 22 days (`+₹406,078.88`) and a single outlier day (`2026-11-17`, `+₹212,308.72`, >206% of total 45d net). In the second half (`Later 23d`), net P&L collapsed to **`-₹303,294.72`**, `Strict whole` (32d) lost **`-₹56,115.57`**, and `Ex-best-2` sits at **`-₹180,580.46`** against a **`-₹350,476.69`** max drawdown.

| Metric | Value | Benchmark / Context |
|---|---:|---|
| 45d Net P&L (after fees) | `+₹102,784.16` | Gross `+₹218,861.50`; Fees `+₹116,077.34` (53.0% of gross) |
| 45d Avg / Median Day | `+₹2,284.09` / `-₹6,263.21` | `conductor` `+₹4,868.36`; `futures_only` `+₹3,091.18`; `random` `-₹3,867.07` |
| Early 22d vs Later 23d Net | `+₹406,078.88` vs `-₹303,294.72` | `-₹709,373.60` half-to-half collapse (`-₹31,644.86/day` swing) |
| Strict Whole-Day (32d) Net | `-₹56,115.57` | Gross `+₹25,268.75` wiped out by `+₹81,384.32` fees |
| Ex-Best-2 (45d) / Max DD | `-₹180,580.46` / `-₹350,476.69` | G/R/Idle `18/26/1`; 410 closes (`206W/204L`, 49.8% loss) |
| Fill Realism (410 trades) | `170` sweep/sweep (41.5%) | `240` trades (58.5%) use ≥1 `touch` leg (`89` s/t, `78` t/s, `73` t/t) |
| Dec Live Peak-to-Loss Reversals | `74 / 146` trades (50.7%) | `31` ≥+5%, `7` ≥+10%, `3` ≥+15% MFE ended negative; `6` green-to-red days |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Code inspection of `apex/engine/conductor.py` (`xswitch_mode` lines 1623–1639; `AdaptiveConductor.admit` lines 1890–1925) confirms the exact mechanism:
- **Policy (`xswitch`)**: On non-expiry days, `conductor_xs` trades the live shadow pool. On expiry days, `AdaptiveConductor.admit` calls `xswitch_mode(self.day)`, which reads prior expiry records (`d < day`) with non-null `champ` and `fade` scores, slices the most recent `n = XS_N` rows, and:
  1. Defaults to `"pool"` if `len(rows) < n`.
  2. Otherwise compares `sum(champ)` (`c`) vs `sum(fade)` (`f`), returning `"pool"` whenever `c >= f`, and switching to `"fade"` (`XS_BOOK` / `fade3x`) only when `f > c`.
- **Tested Hypothesis vs Reality**: Doc 209 proposed comparing six prior expiry differences with a leave-largest-out vote and retaining the prior choice if evidence is insufficient, noting the risk that regime shifts begin on extreme days. In practice, Doc 192 §9 (`30-sess sweep, 12 Nov–24 Dec`: lost `148 of 248`, `18 of 28` losing days, avg `-0.11`, ex-best2 `-0.79`) documented: *"Exact copy: the switch has stayed in pool mode, prior label: Retire: safe now."* Because the switch never meaningfully activated, `conductor_xs` failed to test an independent expiry-fade edge.

---

## 3. 45-Day Replay Stability

*(Excludes defective `2026-10-19`: `+0.00`, `0` closes; ₹1,00,000 daily reset; `account_after_fees`; `1` stale exit, `0` gap trades.)*

| Window | Days | Net ₹ | Gross ₹ | Fees ₹ | Avg/d ₹ | Med/d ₹ | G/R/I | Ex-best-2 ₹ | Max DD ₹ | Loss% | ≥20% |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| All 45d | 45 | +102,784.16 | +218,861.50 | +116,077.34 | +2,284.09 | -6,263.21 | 18/26/1 | -180,580.46 | -350,476.69 | 49.8% | 27 |
| Early 22d (≤20 Nov) | 22 | +406,078.88 | +464,168.25 | +58,089.37 | +18,458.13 | +7,340.81 | 12/10/0 | +122,714.26 | -45,923.04 | 42.5% | 13 |
| Later 23d (≥23 Nov) | 23 | -303,294.72 | -245,306.75 | +57,987.97 | -13,186.73 | -13,712.51 | 6/16/1 | -382,720.60 | -350,476.69 | 56.2% | 14 |
| 21–24 Dec | 4 | -106,354.51 | -98,803.25 | +7,551.26 | -26,588.63 | -24,450.72 | 1/3/0 | -103,564.89 | -123,864.09 | 62.2% | 2 |
| Strict whole | 32 | -56,115.57 | +25,268.75 | +81,384.32 | -1,753.61 | -10,093.43 | 9/22/1 | -315,966.64 | -329,736.49 | 52.2% | 21 |

1. **Severe Regime Decay**: `Early 22d` generated `+₹18,458.13/day` (57.5% trade win rate), whereas `Later 23d` lost `-₹13,186.73/day` (43.8% win rate) and `21–24 Dec` accelerated to `-₹26,588.63/day` (37.8% win rate).
2. **Fee & Touch-Fill Vulnerability**: Fees consumed `53.0%` of 45d gross (`₹283.12/trade`) and flipped `Strict whole` from `+₹25,268.75` gross to `-₹56,115.57` net. Only `41.5%` (`170/410`) of fills were pure `sweep/sweep`; `58.5%` (`240/410`) relied on at least one optimistic `touch` fill (`89` sweep/touch, `78` touch/sweep, `73` touch/touch).
3. **Outlier Dependence**: Top 2 days contributed `+₹283,364.62` (`2026-11-17` `+₹212,308.72`; 2nd best `+₹71,055.90`). Removing them leaves `-₹180,580.46` across 43 days.

---

## 4. Trade-Level Forensics

- **Exit Reasons**: Two exit paths account for **`-₹1,324,737.90`** in losses across 136 trades:
  - `COUNCIL SL` (`53t`, `0.0%` win): **`-₹891,715.14`** (`-₹16,824.81/trade`).
  - `COUNCIL FWD_TRAIL` (`83t`, `15.7%` win): **`-₹433,022.76`** (`-₹5,217.14/trade`) — a trailing exit losing 84.3% of the time is structurally broken.
  - `STOP (premium -10.0/-10.1/-10.2 %)` (`15t`, `0.0%` win): **`-₹151,945.42`**; `COUNCIL STALL` (`27t`, `44.4%` win): `-₹11,441.27`.
  - Profits come from `COUNCIL TP` (`9t`, `100%` win, `+₹503,444.59`), `COUNCIL TIME` (`11t`, `100%` win, `+₹337,188.76`), `COUNCIL STALL_LOCK` (`49t`, `100%` win, `+₹300,842.03`), `COUNCIL BE_LOCK` (`52t`, `98.1%` win, `+₹141,810.88`), `TARGET (+20.1%)` (`5t`, `+₹84,816.90`), and `TIME (30m)` (`23t`, `60.9%` win, `+₹33,215.58`).
- **Regimes (`results_shadow_regimes.csv`)**: Only `DIRECTIONAL` (`131t`, `+₹221,485.83`, strict `+₹132,337.72`, `9` ≥20%) and `WARMING` (`49t`, `+₹200,888.06`, strict `+₹59,361.64`, `3` ≥20%) are net positive. The remaining 5 regimes (`UNCERTAIN` `-₹141,723.98`, `COMPRESSION` `-₹80,068.22` / strict `-₹153,281.97`, `RANGE` `-₹66,254.01`, `BREAKOUT` `-₹24,573.69`, `EXHAUSTION` `-₹21,993.63`) lose **`-₹334,613.53`** combined across `223` trades.
- **Side & Monthly Drift**: `CE` (`198t`, `55%`W) made `+₹210,876.75`; `PE` (`212t`, `46%`W) lost **`-₹108,092.59`**. Monthly progression deteriorated sharply after Nov: `2026-10` `+₹34,983.73` (`70t`, `50%`W), `2026-11` `+₹355,268.82` (`173t`, `57%`W), `2026-12` **`-₹287,468.39`** (`167t`, `44%`W, fees `+₹45,122.39`).
- **Hold Duration & IST Time-of-Day**: Trades lasting `30-119s` (`46t`) have a **`20%` win rate** and lose **`-₹403,155.33`**, while `120-599s` (`177t`, `49%`W) lose `-₹230,504.24` and `<30s` (`4t`) lose `-₹13,189.24`. Profit comes exclusively from `600-1799s` (`146t`, `58%`W, `+₹651,106.35`) and `>=1800s` (`37t`, `65%`W, `+₹98,526.62`). By IST clock: `09:15-09:44` (`+₹217,875.93`) and `12:00-13:59` (`+₹316,662.15`) are profitable, while `09:45-10:29` (`-₹134,971.24`), `10:30-11:59` (`-₹97,382.19`), and `14:00-14:59` (`-₹199,400.49`) lose `-₹431,753.92`—flagging arbitrary clock walls as high-overfit risk.
- **Top 5 Winners / Losers**: Winners: `2026-11-17 25450PE` (`+₹82,162.68`), `11-17 25400CE` (`+₹82,126.26`), `11-17 25350CE` (`+₹75,200.63`), `12-08 26150PE` (`+₹75,031.45`), `10-26 22450CE` (`+₹73,194.36`). Losers: `2026-11-17 25450CE` (`-₹68,247.53`), `12-01 25900PE` (`-₹40,999.35`), `11-09 24900CE` (`-₹30,641.15`), `10-26 22650CE` (`-₹29,558.06`), `12-01 25950PE` (`-₹29,284.85`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `146` recorded Dec trades (`19` active days), **`74` trades (50.7%)** reached `peak_pts > 0` before closing negative: **`31` reached `≥+5%`**, **`7` reached `≥+10%`**, and **`3` reached `≥+15%`** MFE prior to reversal. Six Dec days saw closed daily equity go positive and finish negative (e.g., `2026-12-23` peaked `+₹8,273.40` before closing `-₹24,563.98`; `2026-12-24` gave back `+₹29,737.73 → +₹12,058.77`; `2026-12-22` bled `-₹63,355.50` across 19 trades at `+0.00` peak).

On `2026-12-28` (`net_rs` `+₹17,191.11`, 4 trades), two structural failure modes are visible:
- `09:21:00` `25300PE` peaked `+12.80 pts (+10.4%)` yet exited via `COUNCIL BE_LOCK` for just `+₹221.98` (`122.81→123.45`).
- `10:02:01` `25250PE` peaked `+6.00 pts (+5.9%)` before plunging `-17.95 pts` into `COUNCIL SL` (`-₹22,062.04`), erasing the prior `25350PE` `+20.6%` target win (`+₹16,032.28`).
- Because `LOCK` only armed at `+18%` (seen on `10:19:47 25250CE` `+40.5%` peak → `+₹22,998.89`) and `COUNCIL FWD_TRAIL` loses 84.3% of the time, trades peaking `+5%` to `+15%` remain exposed to full `-10%` to `-20%` SL whipsaws.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

| Rule | All Δ ₹ (44d) | Early Δ ₹ (22d) | Later Δ ₹ (22d) | Strict Δ ₹ (31d) | Lost/Add ≥20% | Stress Δ ₹ | Direct / CashPath ₹ |
|---|---:|---:|---:|---:|---|---:|---:|
| `trend_conflict` | +135,652.19 | +91,693.70 | +43,958.49 | +83,068.15 | 1/0 | +163,148.98 | +117,275.22 / +18,376.97 |
| `failed_thrust` | +93,729.32 | +47,589.98 | +46,139.34 | +46,801.99 | 0/0 | +104,558.35 | +76,551.36 / +17,177.96 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 | +0.00 / +0.00 |
| `premium_refusal` | -35,245.00 | -35,245.00 | +0.00 | +0.00 | 0/0 | -33,455.07 | -32,945.16 / -2,299.84 |
| `unconfirmed_recovery` | -52,637.74 | -51,780.55 | -857.19 | +7,503.18 | 2/0 | -14,549.30 | -72,021.19 / +19,383.45 |
| `failed_followthrough` | -100,152.55 | -101,635.77 | +1,483.22 | -83,748.40 | 1/0 | -99,000.71 | +4,301.23 / -104,453.78 |

- **`failed_thrust`** (Doc 207/210 pick) is the **only rule** that improves `early` (`+₹47,589.98`), `later` (`+₹46,139.34`), and `strict` (`+₹46,801.99`) with `0/0` ≥20% runners lost, strong `Direct ₹` (`+₹76,551.36`), and positive `Stress Δ` (`+₹104,558.35`), avoiding `16` losers vs `10` winners.
- **`trend_conflict`** gives the largest aggregate gain (`+₹135,652.19`, lifting `strict` from `-₹71.1k` to `+₹11.9k`), but destroys **`1` ≥20% runner**.
- **Crucial failure**: Neither rule saves the strategy in `Later 23d`—new P&L remains **`-₹272,179.18`** (`failed_thrust`) and **`-₹274,360.03`** (`trend_conflict`), and `58.5%` of baseline trades still depend on `touch` fills. `failed_followthrough`, `unconfirmed_recovery`, and `premium_refusal` are net destructive.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day)**: `conductor_xs` (`+₹2,284.09/day`) trails `conductor` (`+₹4,868.36/day`) by **`-₹2,584.27/day`** and `futures_only` (`+₹3,091.18/day`) by **`-₹807.09/day`**, beating only `random_entry` (`-₹3,867.07/day`). Daily Pearson correlations are `0.258` vs `conductor`, `-0.055` vs `futures_only`, and `-0.194` vs `random_entry`.
- **Clone Overlap**: Exact-entry `(day, int_sec, key)` Jaccard overlap is **`96.0%` (`409/410` vs `425`)** with `conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, and `conductor_alt`, and **`92.1%` (`407/410` vs `439`)** with `conductor_f8`. `conductor_xs` is functionally an underperforming clone.
- **Overfitting Risk: `HIGH`**: Filtering by retrospective regimes (`DIRECTIONAL`/`WARMING`) or IST clock windows (`09:15-09:44`, `12:00-13:59`) on 45 sessions—where a single day (`2026-11-17`) accounts for >206% of net P&L—would severely overfit noise.

---

## 8. Ranked Concrete Improvement Proposals

*(Ordered by impact; strictly mechanical/structural—no arbitrary IST clock cutoffs.)*

1. **Retire Clone Slot or Enforce Non-Degenerate `xswitch` + `failed_thrust` Entry Gate**
   - *Mechanism*: Retire `conductor_xs` from live/shadow tracking; if an expiry-switch book is ever rebuilt from scratch, enforce (a) Doc 209's leave-largest-out vote across `≥6` expiries so a single outlier expiry cannot lock `pool` mode indefinitely, and (b) `failed_thrust` entry rejection (`Δ +₹93.7k`, `0/0` ≥20% runners lost).
   - *Expected Benefit*: Eliminates duplicate shadow overhead and avoids `16` false-thrust losers (`Direct ₹ +₹76,551.36`) while preserving all 27 runners.
   - *Runner-Destruction Risk*: **Low** (`0/0` ≥20% lost across 44d).
   - *Execution/Fee Realism*: Cuts ~26 trades (~`₹7,360` fee reduction at `₹283/trade`); survives stress (`+₹104,558.35`).
2. **Overhaul `COUNCIL FWD_TRAIL` & Introduce Structural `+8%`–`+10%` MFE Breakeven-Plus-Fee Floor**
   - *Mechanism*: Fix or disable `COUNCIL FWD_TRAIL` (`83t`, `15.7%` win, `-₹433,022.76`) and arm a mechanical breakeven+fee floor once option premium reaches `+8%` to `+10%` MFE (closing the gap below the `+18%` `LOCK` trigger).
   - *Expected Benefit*: Directly targets the 74/146 Dec peak-to-loss reversals (31 reaching ≥+5% MFE) and `COUNCIL SL` (`-₹891,715.14`).
   - *Runner-Destruction Risk*: **Moderate–High** — premature tightening during normal option noise can clip `≥20%` runners (`25250CE` dipped `-6.60 pts` before rallying `+40.5%` on 28 Dec).
   - *Execution/Fee Realism*: Must be validated strictly on `sweep/sweep` fills with slippage penalty, as fast premium pullbacks gap past `touch` levels.
3. **Microstructure Spot-Alignment & Sweep-Liquidity Gate for `PE` / Short-Hold (`30-119s`) Churn**
   - *Mechanism*: Apply `trend_conflict` alignment (`Δ +₹135,652.19`) paired with minimum ask-depth confirmation so entries do not fire into thin `touch`-only books (`58.5%` of current trades) or counter-trend `PE` traps (`-₹108,092.59`).
   - *Expected Benefit*: Suppresses `30-119s` immediate stop-outs (`46t`, `20%` win, `-₹403,155.33`) and reduces the `₹116,077.34` fee drag.
   - *Runner-Destruction Risk*: **Moderate** (`trend_conflict` dropped `1` ≥20% runner in Early 22d).
   - *Execution/Fee Realism*: Eliminates unfillable touch-assumed entries and cuts fee burn without curve-fitting clock hours.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`**

`conductor_xs` is a dead-switch clone (`96.0%` Jaccard overlap, `pool`-locked) that trails `conductor` and `futures_only`, loses `-₹303,294.72` in Later 23d, loses `-₹56,115.57` on Strict whole-day, and still loses `-₹272k` in Later 23d even after `failed_thrust`. Retire it immediately.

**Pre-Registered OOS Bar (only if a redesigned expiry-switch successor is ever deployed):**
- **Sample**: `≥ 30` OOS sessions (`≥ 8` expiry days, `≥ 250` closed trades) with `≥ 3` verified `fade` switches and `< 70%` Jaccard entry overlap vs `conductor` siblings.
- **Acceptance Metric (`strict` whole-day, after fees, `sweep/sweep` stress)**: Avg/day `≥ +₹5,000/day` (beating `conductor` `+₹4,868.36`), median day `> +₹0`, Ex-best-2 `> +₹0`, profit factor `≥ 1.35`, and `COUNCIL FWD_TRAIL` win rate `≥ 45%`.
- **Kill Criteria**: Immediate termination if (a) overlap remains `≥ 80%` after 8 expiries, (b) Max DD breaches `-₹1,50,000`, (c) rolling 20-day net drops `< -₹50,000` or Ex-best-2 turns negative, or (d) `≥ 40%` of trades reverse from `≥+5%` MFE into net losses.
