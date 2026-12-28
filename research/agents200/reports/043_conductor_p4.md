<!-- Agent 043 | target=conductor_p4 | kind=original_book | cluster=02_conductor_and_summit | verdict=IMPROVE_TEST | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:32:08 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `IMPROVE_TEST` (Do NOT allocate live capital untouched; hold in shadow/paper pending structural fixes).**  
`conductor_p4` delivers `+398,929.62` net over 45 non-defect days (`+8,865.10/day`), outperforming `conductor`, `futures_only`, and `random_entry`. However, the aggregate figure masks severe fragility: **92.7% of total 45d net P&L comes from just 2 days** (`ex-best-2 = +28,976.94`), performance collapsed from `+545,578.57` in Early 22d to **`-146,648.95`** in Later 23d (`-190,231.32` in Dec), `strict whole` ex-best-2 is **`-147,792.42`** (median `-5,983.13/day`), and `64.9%` (`200/308`) of trades depend on `touch` pricing on entry, exit, or both. It also shares `69.7%–71.6%` exact-entry overlap with six `conductor_*` siblings. Because `failed_thrust` has already demonstrated clean, runner-preserving gains across both halves (`+101,612.94` total, `0` runners lost), `conductor_p4` warrants targeted structural improvement testing rather than immediate retirement or untouched deployment.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L ₹** | `+398,929.62` | `+545,578.57` | `-146,648.95` | `-80,565.76` | `+112,058.65` |
| **Gross P&L ₹** | `+492,475.75` | `+601,155.75` | `-108,680.00` | `-74,704.50` | `+171,333.50` |
| **Fees ₹ (% Gross)** | `+93,546.13` (19.0%) | `+55,577.18` (9.2%) | `+37,968.95` (n/a) | `+5,861.26` (n/a) | `+59,274.85` (34.6%) |
| **Avg / Med Day ₹** | `+8,865.10` / `+0.00` | `+24,799.03` / `+4,602.90` | `-6,376.04` / `-10,005.52` | `-20,141.44` / `-24,450.72` | `+3,501.83` / `-5,983.13` |
| **G / R / Idle Days** | `22 / 22 / 1` | `13 / 9 / 0` | `9 / 13 / 1` | `1 / 3 / 0` | `13 / 18 / 1` |
| **Ex-Best-2 ₹** | `+28,976.94` | `+175,625.89` | `-210,672.69` | `-77,776.14` | `-147,792.42` |
| **Max Drawdown ₹** | `-227,596.69` | `-57,668.53` | `-227,596.69` | `-98,075.34` | `-206,880.52` |
| **Closes (W/L, Loss%)** | `308` (`161/147`, `47.7%`) | `173` (`104/69`, `39.9%`) | `135` (`57/78`, `57.8%`) | `22` (`8/14`, `63.6%`) | `202` (`97/105`, `52.0%`) |
| **≥20% Runners / Sweep-Sweep** | `21` / `108` (`35.1%`) | `13` / `56` (pair `56/156`) | `8` / `52` (pair `52/115`) | `1` / `13` (pair `13/10`) | `15` / `77` (pair `77/172`) |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Code inspection of `PairConductor` (`apex/engine/conductor.py:1949–2124`) confirms how `conductor_p4` operates:
- **Source Universe & Slot Priority**: `PairConductor` with policy `"p4"` admits the base two-book Pair plus **Leader** and **Breakout** (ordered after the Pair). It inherits `AdaptiveConductor` single-position slot execution, meaning an active Leader or Breakout trade holds the account slot and blocks concurrent Pair signals (corroborating Doc 192 §9).
- **Zero-Guard Entry & Source-Driven Exits**: `PairConductor._check` (`line 2005`) bypasses line, bench, rule, and guard checks (`"No line, no bench, no rule, no guard"`), delegating strictly to `PairConductor.admit()` (`line 2009`), which calls `pair_rest(m.get("book"), cb.trades)`. Under `_follow` (`line 2028`), `exit_plan` defaults to `"source"`, meaning `conductor_p4` delegates all exits completely to whichever source book opened the trade.
- **Per-Source 2-Loss Rest (`pair_rest`, `line 2117`)**:
  ```python
  lost = sum(1 for t in trades or () if t.get("src") == book and not t.get("adjustment") and (t.get("pnl_rs") or 0) < 0)
  ```
  When `lost >= config.PAIR_P4_MAX_LOSSES` (2), that specific `book` is rested for the remainder of the day. Crucially: (1) it counts **gross** `pnl_rs < 0`, ignoring fees (`net_rs`), so fee-only losers (`pnl_rs >= 0, net_rs < 0`) do not increment the counter; and (2) resting is scoped *per source*, allowing up to **8 source losses/day** (`2 × 4` books) before the account stops trading.

---

## 3. 45-Day Replay Stability & Execution Realism

- **Severe First-Half / Second-Half Decay**: Early 22d generated `+545,578.57` (`39.9%` loss rate, `13` ≥20% runners, Max DD `-57,668.53`). Later 23d reversed to **`-146,648.95`** (`57.8%` loss rate, `8` ≥20% runners, Max DD **`-227,596.69`**)—a `-31,175/day` deterioration. The 4-day 21–24 Dec tail alone lost **`-80,565.76`** (`63.6%` loss rate).
- **Outlier Concentration**: Removing just the best 2 days (`2026-11-17` at `+212,308.72` and one other top day totaling `+369,952.68`) drops 45d net P&L from `+398,929.62` to **`+28,976.94`** (`+674/day`). Under `strict whole` lot sizing (32d), ex-best-2 is deeply negative at **`-147,792.42`** (`-5,983.13/day` median, `13G/18R/1I`), proving the book does not survive realistic whole-lot scaling without its top two tail days.
- **Fees & Fill-Basis Fragility**: Total fees (`+93,546.13`) consume `19.0%` of gross profits across 45d and `34.6%` under `strict whole`. Worse, exact fill-basis breakdown (`sweep/sweep: 108`, `sweep/touch: 64`, `touch/sweep: 65`, `touch/touch: 71`) shows only **`35.1%`** (`108/308`) of trades cleared both legs at `sweep` depth (`1` stale exit, `0` gap trades). Excluding defective 19 Oct (`+131,360.38`, 12 closes) was necessary and proper.

---

## 4. Trade-Level Forensics

- **Exit Reasons (Top 12 = 226 of 308 trades)**:
  - *Profit Drivers*: `COUNCIL TP` (`5t`, 100%W, `+352,854.86`, `+70,570.97/t`), `COUNCIL STALL_LOCK` (`45t`, 100%W, `+284,343.73`), `COUNCIL TIME` (`5t`, 100%W, `+219,343.15`, `+43,868.63/t`), `COUNCIL BE_LOCK` (`26t`, 100%W, `+89,126.32`), and `TARGET +20.1%` (`5t`, 100%W, `+84,816.90`).
  - *Primary Leaks*: `COUNCIL SL` (`19t`, 0%W, **`-424,406.31`**, avg **`-22,337.17/t`**—over double the `-10,249` avg loss of fixed `-10%` `STOP` exits) and `COUNCIL FWD_TRAIL` (`61t`, **`13.1%W`**, **`-315,566.66`**). Together these two council exits lose **`-739,972.97`**.
- **Regimes**: Only `WARMING` (`39t`, 61.5%W, `+232,912.68`) stays solidly positive both ex-best (`+119,369.75`) and under strict whole-lot sizing (`+96,818.50`). `DIRECTIONAL` (`100t`, `+60,300.56`) collapses to **`-132,657.53`** ex-best; `COMPRESSION` (`53t`, `+83,766.42`) reverses to **`-66,520.01`** strict; `EXHAUSTION` (`-12,950.10`) and `BREAKOUT` (`-24,655.65`, `0` runners) are net losers.
- **CE vs PE & Monthly Drift**: `CE` drives all net profit (`147t`, 57%W, **`+417,365.48`**) while `PE` is net negative (`161t`, 48%W, **`-18,435.86`**). Monthly net collapsed from Oct (`+256,861.76`, 59%W) and Nov (`+332,299.18`, 60%W) to Dec (`-190,231.32`, 39%W).
- **IST Time-of-Day & Hold Duration**: Gains cluster in `09:15–09:44` (`+249,515.00`, 58%W) and `12:00–13:59` (`+368,696.70`, 61%W), while `10:30–11:59` (`-175,045.23`, 46%W) and `14:00–14:59` (`-67,917.41`, 48%W) bleed. By duration, `<120s` trades (`26t`) have a `23.1%` win rate and lose **`-211,300.20`** (`30–119s`: `25t`, 24%W, `-196,021.71`), whereas `600–1799s` (`127t`, 56%W, `+504,691.31`) and `>=1800s` (`33t`, 64%W, `+95,653.14`) carry the edge.
- **Extremes**: Top winners (`+73.2k` to `+92.9k`) occurred exclusively on 26–27 Oct and 17 Nov (`270s–900s` holds via `COUNCIL TP/TIME/FWD_TRAIL`). Top losers (`-28.2k` to `-68.2k`) were mostly fast `COUNCIL SL` hits (`32s–390s`), including `-68,247.53` on `25450CE` on 17 Nov.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Live paper (`data/paper/2026-12-*.json`) recorded `10` trades across `2` active days, both finishing green (`surrenderedFromPositivePeak = +0.00`, `0` days ended negative after a positive closed peak):
- **2026-12-24**: `6` trades, closed `+12,058.77` after hitting a closed-day peak of `+29,737.73` (intraday giveback of `17,678.96`, vs `+17,509.58` in replay).
- **2026-12-28**: `4` trades, closed `+17,191.11` (peak `+17,191.11`), driven by `25350PE` (`+20.6%` `TARGET`, `+16,032.28`) and `25250CE` (`+40.5%` peak, `LOCK` exit `+22,998.89`).
- **Peak-to-Loss Trade Reversals**: Across the 10 live trades, **`3` trades** peaked with `peak_pts > 0` before closing negative (`2` reached `≥+5%`, `0` reached `≥+10%`). On 2026-12-28, `25250PE` (10:02:01→10:14:55) reached `+6.00 pts (+5.9%)` before reversing `-17.95 pts` into a `COUNCIL SL` loss of **`-22,062.04`**—illustrating how `COUNCIL SL` lacks an intermediate breakeven/risk-reduction step after a `+5%` favorable excursion.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

| Rule | All 44d Δ ₹ (Stress Δ) | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | ExBest Δ ₹ | Lost/Add ≥20% | Verdict |
|---|---:|---:|---:|---:|---:|---|---|
| **`failed_thrust`** | **`+101,612.94`** (`+111,809.06`) | **`+55,583.77`** | **`+46,029.17`** | **`+55,144.88`** | **`+74,178.55`** | **`0 / 0`** | **KEEP / INTEGRATE** |
| `trend_conflict` | `+162,048.80` (`+188,399.24`) | `+93,681.58` | `+68,367.22` | `+105,980.74` | `+140,871.94` | **`1 / 0`** | Caution (destroys 1 runner) |
| `unconfirmed_recovery` | `-61,843.02` (`-22,753.38`) | `-74,552.09` | `+12,709.07` | `+17,043.48` | `-85,173.78` | `2 / 0` | Reject |
| `failed_followthrough` | `-79,154.94` (`-77,642.67`) | `-71,806.64` | `-7,348.30` | `-90,584.31` | `-101,202.79` | `0 / 0` | Reject |
| `premium_refusal` | `-37,145.48` (`-34,983.83`) | `-37,145.48` | `+0.00` | `-1,900.48` | `-37,145.48` | `0 / 0` | Reject |
| `spread_toll` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `0 / 0` | No-op |

- **`failed_thrust`** is the clear standout: it improves All (`+101.6k`), Early (`+55.6k`), Later (`+46.0k`, `-1` red day), and Strict (`+55.1k`), avoids `16` losers against `8` refused winners, derives `+83,830.31` (`82.5%`) directly from skipped entries rather than cash-path luck (`+17,782.63`), outperforms under stress (`+111,809.06`), and preserves **100% of `>=20%` runners (`0/0`)**. Note, however, that even with `failed_thrust`, Later 22d remains negative at `-115,643.58`.
- **`trend_conflict`** posts larger headline gains (`+162.0k`), but destroys `1` `>=20%` runner in Early 22d and has negative Later cash-path (`-4,800.55`).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Comparison (45d avg/day)**: `conductor_p4` (`+8,865.10`) leads `conductor` (`+4,868.36`, diff `+3,996.74`), `futures_only` (`+3,091.18`, diff `+5,773.92`), and `random_entry` (`-3,867.07`, diff `+12,732.17`). Daily Pearson correlations are `0.427` vs `conductor`, `0.313` vs `futures_only`, and `-0.050` vs `random_entry`.
- **Clone Overlap**: `conductor_p4` exhibits high redundancy with the conductor cluster—exact-entry `(day, int_sec, key)` Jaccard overlap is **`71.6%`** (`272/308`) with `conductor_rg` (`344t`) and `conductor_four` (`344t`), `70.7%` with `conductor_cy`, `70.5%` with `conductor_fl`, `70.4%` with `conductor_sl`, and `69.7%` with `conductor_ts`.
- **Overfitting Risk: `HIGH`**: (1) `92.7%` of 45d net relies on 2 outlier days (`strict whole` ex-best-2 is `-147.8k`); (2) massive non-stationarity (`+545.6k` early vs `-146.6k` later); (3) `64.9%` touch-fill reliance inflates backtest expectancy; and (4) **explicit warning**: banning `10:30–11:59` / `14:00–14:59` clocks or filtering strictly to `WARMING` would be pure hindsight cherry-picking and must be avoided in favor of structural rules.

---

## 8. Ranked Concrete Improvement Proposals

1. **Integrate `failed_thrust` Entry Filter (Pre-Validated, Zero-Runner-Loss)**
   - *Mechanism*: Gate `PairConductor.admit()` on `failed_thrust` prior to admitting any of the 4 sources.
   - *Expected Benefit*: Already demonstrated `+101,612.94` across 44d (`+55.6k` early, `+46.0k` later, `+55.1k` strict) via `16` avoided losers vs `8` refused winners.
   - *Runner Risk & Realism*: **Zero** (`0/0` `>=20%` runners lost); `82.5%` direct P&L gain and higher stress Δ (`+111.8k`) confirm robustness against slippage.

2. **Test `pair_rest` `net_rs < 0` + Cap `Leader`/`Breakout` Losses & Slot Contention**
   - *Mechanism*: (a) Test changing `pair_rest` (`apex/engine/conductor.py:2120`) from gross `pnl_rs < 0` to paid `net_rs < 0`, logging every divergence where a fee-only loss rests a source; (b) Cap `Leader` and `Breakout` at `1` loss/day (or add an account-wide `4`-loss daily circuit breaker across all 4 books instead of `2 × 4 = 8`), preventing Leader/Breakout from consuming the single slot while the Pair signals (Doc 192 §9).
   - *Expected Benefit*: Curbs Later-23d multi-source churn (`-146.6k`, `13` red days) and cuts fee burn (`₹93.5k`).
   - *Runner Risk & Realism*: **Moderate** on `net_rs` (per prior hypothesis: reject if missed source winner profit exceeds prevented losses); **Low-Moderate** on capping secondary sources at `1` loss/day. Purely structural, zero touch-fill bias.

3. **Audit & Structurally Fix `COUNCIL FWD_TRAIL` and `COUNCIL SL` Exit Bleed**
   - *Mechanism*: Decouple `PairConductor._follow` from blindly inheriting `COUNCIL FWD_TRAIL` (`61t`, `13.1%W`, `-315,566.66`) and unhedged `COUNCIL SL` (`19t`, `-22,337/t` avg loss, `-424,406.31`). Specifically test: (a) requiring positive MFE confirmation before `FWD_TRAIL` arms (preventing `30–119s` `-196k` whipsaws without a clock filter); and (b) adding a breakeven/cost-floor step once a trade reaches `+5%–+8%` MFE (addressing Dec `25250PE`'s `+5.9%` to `-22k` reversal) while enforcing a hard `-10%` premium cap (`-10.2k` avg loss vs `-22.3k` `COUNCIL SL`).
   - *Expected Benefit*: Directly targets the `-740k` exit leak that turns positive regimes negative.
   - *Runner Risk & Realism*: **High if over-tightened**—must verify `>=20%` runners (`21`, including `705s` `COUNCIL FWD_TRAIL` `+73.2k`) remain ≥19 and evaluate exits strictly at `visible_bid_vwap` (`sweep`) depth.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`IMPROVE_TEST`** — Keep `conductor_p4` **zero-weighted in live capital** while deploying Proposal #1 (`failed_thrust`) + Proposal #2 (`net_rs`/secondary-source `1`-loss cap) and shadow-testing Proposal #3 (`COUNCIL FWD_TRAIL`/`SL` fix).
- **Pre-Registered OOS Acceptance Bar**:
  - **Sample Size**: Minimum **`30` non-defect OOS trading days** (and `≥150` closed trades) evaluated on **strict whole-lot** sizing and **`sweep`-depth** exit modeling (`visible_bid_vwap`).
  - **Pass Metrics**: (1) Positive OOS net P&L (`> +₹3,000/day` after fees) AND positive **ex-best-2** net P&L (`> ₹0`); (2) Max DD `≤ 1.5×` Early-22d DD (`≤ ₹86,500` on ₹1L daily capital); (3) Retain `≥90%` of `>=20%` runner frequency (`≥0.40` runners/day); and (4) Beat `conductor` baseline OOS avg/day by `≥ +₹1,500/day` without increasing Jaccard clone overlap above `75%`.
  - **Kill Criteria**: Immediately **`RETIRE_CANDIDATE`** if after `20` OOS days with `failed_thrust` + `pair_rest` fixes, cumulative OOS net is `< -₹50,000`, `ex-best-2` remains negative after `30` days, or `net_rs` rest blocks more runner profit than it prevents in losses.
