<!-- Agent 021 | target=conductor_cxe | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:27:45 IST -->

# Independent Audit: `conductor_cxe` (`original_book`) — Agent #021

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` | Overfitting Risk: `HIGH`)**

`conductor_cxe` is an expiry-conditional shadow wrapper added on **15 Dec 2026 (`docs/135`)** that swaps `c20_9s` into the leader slot on non-expiry days while reverting to the live leader (`REGIME_V4_LEAD`) on expiry days. Its headline 45-day net profit (**+₹425,249.64**) is an in-sample illusion driven by two outlier days, pre-cutoff `Early 22d` gains (**+₹565,805.23**), and **60.1%** reliance on `touch`-leg fills. Out-of-sample, it suffered a **-₹706,360.82** half-to-half swing into **-₹140,555.59** (`Later 23d`), went **0/4 green (-₹101,150.79)** in `21–24 Dec`, exhibits a negative median day (**-₹1,419.39**), posts **-₹152,636.79** `Strict whole` Ex-best-2 P&L, and duplicates **95.4%** of `conductor_c9s`'s exact entries. This aligns with the prior **Doc 192 §9** verdict (`Retire: safe now`, ex-best2 `-1.29`, `"nothing but chance: best day carries it"`).

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net After-Fee P&L (₹)** | **+425,249.64** | **+565,805.23** | **-140,555.59** | **-101,150.79** | **+120,595.38** |
| **Gross P&L (₹)** | +529,428.25 | +622,823.50 | -93,395.25 | -95,478.50 | +188,522.75 |
| **Fees Paid (₹)** | +104,178.61 | +57,018.27 | +47,160.34 | +5,672.29 | +67,927.37 |
| **Avg / Median Day (₹)** | +9,449.99 / **-1,419.39** | +25,718.42 / +17,934.92 | -6,111.11 / -3,405.11 | -25,287.70 / -18,108.26 | +3,768.61 / **-3,727.32** |
| **Green / Red / Idle** | **21 / 23 / 1** | 13 / 9 / 0 | **8 / 14 / 1** | **0 / 4 / 0** | **12 / 19 / 1** |
| **Ex-Best-2 P&L (₹)** | **+79,672.69** | +220,228.28 | **-207,140.06** | -83,814.09 | **-152,636.79** |
| **Max Drawdown (₹)** | **-224,927.07** | -55,925.82 | **-224,927.07** | -101,150.79 | **-191,380.54** |
| **Closes (W/L/F, Loss%)** | 338 (186/152/0, 45.0%) | 178 (110/68/0, 38.2%) | 160 (76/84/0, 52.5%) | 24 (8/16/0, **66.7%**) | 227 (117/110/0, 48.5%) |
| **≥20% Runners / Sweep:Touch** | 25 / 135:275 | 14 / 65:150 | 11 / 70:125 | 1 / 16:9 | 17 / 98:181 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Verified directly in `apex/engine/conductor.py` (lines 1453–1474):
- **Policy definition**: `REGIME_SHADOW["cxe"] = {"lead": "c20_9s", "live_lead_on_expiry": True}`.
- **Routing (`shadow_kw` & `shadow_members`)**: On every trade evaluation, `shadow_kw(spec, day, trade)` checks `spec.get("live_lead_on_expiry") and _is_expiry_session(day, trade)`. On expiry sessions, it strips `"lead"` so `regime_admit` uses the default `REGIME_V4_LEAD` (matching live `conductor_four`). On non-expiry sessions, it passes `lead="c20_9s"`. Both books sit in the shadow pool (`shadow_members`), and `regime_admit` suppresses whichever book does not match the day type.
- **Hypothesis & Overfit Warning**: Built on 15 Dec (`docs/135`) over 36 taped days—after `c20_9s` had already been fit on 3 Nov—explicitly claiming that `cxe` beat `four` across 36 days, the last 18, and 10 live days, while noting that *"without its best three days the lead is 1.07 times."* The dossier's prior check warns that relabeling a single expiry can manufacture apparent edge and requires rejecting any benefit that vanishes when roll dates or expiry-only priority swaps are excluded.

---

## 3. 45-Day Replay Stability

Excluding defective 19 Oct (`+₹188,675.32`, 14 closes; ₹1,00,000 daily reset capital, `account_after_fees`):
1. **Severe In-Sample vs Out-of-Sample Decay**: `Early 22d` (`≤20 Nov`, overlapping `c20_9s` creation on 3 Nov) generated **+₹565,805.23** (**13G/9R**, 38.2% loss rate, Max DD **-₹55,925.82**). `Later 23d` (`≥23 Nov`) collapsed to **-₹140,555.59** (**8G/14R/1I**, 52.5% loss rate, Max DD **-₹224,927.07** — **2.25× daily reset capital**). Post-creation `21–24 Dec` (4 days) lost **-₹101,150.79** with **0 green days** and a **66.7%** trade loss rate.
2. **Extreme Tail Concentration**: The best 2 days (`2026-11-17` at **+₹212,308.72** alone) contributed **+₹345,576.95** (**81.3%** of total 45d net P&L). Ex-best-2 collapses All-45d to **+₹79,672.69** (**+₹1,852.85/day**), `Later 23d` to **-₹207,140.06**, and `Strict whole` (32d) to **-₹152,636.79** (from `+₹120,595.38`). Across 45 days, more sessions lost money than made money (**21G / 23R / 1I**, median **-₹1,419.39/day**).
3. **Fees & Fill Realism**: Fees consumed **+₹104,178.61** (**19.7%** of `+₹529,428.25` gross; ~₹308.22/trade). Worse, fill-basis counts show only **135/338 (39.9%)** trades are true `sweep/sweep` fills; **203/338 (60.1%)** use at least one `touch` assumption (`73` `sweep/touch`, `58` `touch/sweep`, `72` `touch/touch`), plus `1` stale exit. Under strict whole-day and sweep-only realism, edge is negative ex-outliers.

---

## 4. Trade-Level Forensics

### Exit Reasons & Hold Duration
| Exit Bucket | N | Win% | Net ₹ | Avg/Trade ₹ | Diagnostic Role |
|---|---:|---:|---:|---:|---|
| `COUNCIL SL` | 38 | 0.0% | **-795,142.62** | -20,924.81 | Primary hemorrhage (11.2% of trades, -₹795k) |
| `COUNCIL FWD_TRAIL` | 70 | **14.3%** | **-347,029.34** | -4,957.56 | Broken trail: 60 losers out of 70 exits |
| `STOP (-10.1% / -10.2%)` | 15 | 0.0% | -154,011.12 | -10,267.41 | Hard-stop premium bleed |
| `COUNCIL STALL_LOCK` + `BE_LOCK` | 103 | 100.0% | +508,604.82 | +4,937.91 | Small positive locks |
| `COUNCIL TP` + `COUNCIL TIME` | 16 | 93.8% | **+765,025.76** | +47,814.11 | Carries the entire book on 4.7% of trades |
| `TARGET (+20.1/+20.2%)` + `TIME (30m)` | 27 | 74.1% | +207,395.40 | +7,681.31 | Secondary winners |

Hold duration exposes a structural bifurcation: rapid failures in `30–119s` (**36t, 22%W, -₹381,807.86**) and `120–599s` (**141t, 51%W, -₹124,220.79**) lose **-₹506,028.65** combined, whereas holds `600–1799s` (**116t, 65%W, +₹794,016.87**) and `>=1800s` (**41t, 68%W, +₹132,219.70**) produce **+₹926,236.57**.

### Regimes, Side, Monthly Drift, IST Windows & Extremes
- **Regimes**: Profit is concentrated in `WARMING` (**+₹244,861.63**, Ex-best `+₹131,318.70`, Strict `+₹87,838.61`, 4 runners) and `DIRECTIONAL` (**+₹235,373.12**, Ex-best `+₹42,415.03`, Strict `+₹165,997.97`, 8 runners). `BREAKOUT` is pure poison (**11t, 4W/7L, -₹116,620.63**, Strict `-₹49,001.62`, **0 runners**). `COMPRESSION` flips from `+₹16,554.93` to **-₹80,029.34** Ex-best and **-₹121,439.78** Strict; `RANGE` flips to **-₹16,538.64** Ex-best (`-₹1,695.05` Strict); `UNCERTAIN` loses **-₹9,558.76** (`-₹51,915.80` Ex-best).
- **CE vs PE & Monthly Drift**: `CE` (**161t, 58%W, +₹338,720.93**) outperforms `PE` (**177t, 52%W, +₹86,528.71**) nearly 4:1. Monthly P&L decays sharply: `2026-10` **+₹219,802.59** (78t, 60%W) → `2026-11` **+₹396,116.51** (134t, 60%W) → `2026-12` **-₹190,669.46** (126t, 46%W, fees `+₹36,937.96`).
- **IST Time-of-Day**: Positive only in `09:15–09:44` (**+₹312,861.34**, 57t, 63%W) and `12:00–13:59` (**+₹373,649.35**, 100t, 60%W); negative in `09:45–10:29` (`-₹40,726.29`), `10:30–11:59` (`-₹83,670.96`), and `14:00–14:59` (`-₹136,863.80`, 34t). (Per anti-overfit discipline, these clock bands are treated as diagnostic of structural failure modes, not targets for arbitrary clock walls.)
- **Top 5 Winners**: `2026-10-27 22700CE` (`+₹92,933.46`, `COUNCIL TP`), `2026-11-17 25450PE` (`+₹82,162.68`, `TP`), `2026-11-17 25400CE` (`+₹82,126.26`, `TIME`), `2026-11-17 25350CE` (`+₹75,200.63`, `TIME`), `2026-12-08 26150PE` (`+₹75,031.45`, `TP`). Note `2026-11-17` alone supplies 3 of the top 5 winners (`+₹239,489.57`) *and* the #1 loser.
- **Top 5 Losers**: `2026-11-17 25450CE` (`-₹68,247.53`, 390s `COUNCIL SL`), `2026-10-27 22700CE` (`-₹44,707.90`, 75s `SL`), `2026-10-27 22750PE` (`-₹44,414.85`, 32s `SL`), `2026-12-01 25900PE` (`-₹36,730.29`, 81s `SL`), `2026-10-26 22650CE` (`-₹29,558.06`, 405s `FWD_TRAIL`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across **50 live paper trades over 8 active Dec days** (`2026-12-16` to `2026-12-28`, mixed gross/net logging: `16–22 Dec` `pnl_rs` gross; `23–28 Dec` `net_rs`), **25 of 50 trades (50.0%)** reached `peak_pts > 0` before closing negative:
- **Reversal severity**: **12 trades (24%)** reached `≥+5%` MFE before turning red; **2 trades** reached `≥+10%`; **1 trade** reached `≥+15%`.
- **Intraday equity reversal**: **1 Dec day (`2026-12-23`)** reached a closed daily peak of **+₹8,273.40** before ending at **-₹16,774.95** (a `-₹25,048.35` giveback). On `2026-12-24`, closed equity peaked at **+₹29,737.73** and surrendered `-₹17,678.96` to close **+₹12,058.77**; `2026-12-22` lost **-₹17,699.50** (gross, 12 trades) with `+₹0.00` peak.
- **Concrete 2026-12-28 autopsy**:
  - `10:02:01→10:14:55 25250PE` (101.32→81.60): reached **+6.00 pts (+5.9%)** MFE, failed to arm any protection (`LOCK` only armed at **+18%** on the subsequent `25250CE` winner), and crashed `-17.95 pts` worst to exit via `COUNCIL SL` at **-₹19,468.24**.
  - `09:21:00→09:31:36 25300PE` (122.81→123.45): reached **+12.80 pts (+10.4%)** MFE, only saved via `COUNCIL BE_LOCK` at **+₹221.98** net.
  - Combined with 45d `COUNCIL FWD_TRAIL` (**70 trades, 14.3% win rate, -₹347,029.34**), the exit stack has a dead-zone between `+5%` and `+18%` MFE where profitable trades routinely reverse into full `-₹19k` to `-₹68k` `COUNCIL SL` losses.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 44d Base `+₹410,347.59`)

| Rule | All Δ ₹ (Direct / CashPath) | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | ExBest Δ ₹ (All / Later) | Lost/Add ≥20% | AvoidedL / RefusedW | Verdict |
|---|---:|---:|---:|---:|---:|---|---|---|
| `trend_conflict` | **+56,253.59** (+51,033 / +5,220) | +69,087.25 | **-12,833.66** | +41,247.98 | +37,755 / **-31,332** | 0/0 | 25/24 (13/15 later) | **Fail (OOS decay)** |
| `failed_thrust` | +12,730.31 (+6,934 / +5,796) | +6,542.69 | +6,187.62 | +1,471.47 (-2,704 Dir) | **-4,354** / **-10,897** | 0/0 | 8/7 | **Fail (ExBest/Strict Dir neg)** |
| `failed_followthrough` | -78,691.43 (-2,585 / -76,106) | -101,485.27 | +22,793.84 | -87,377.41 | -102,857 / +1,418 | 0/0 | 0/0 | **Reject** |
| `premium_refusal` | -38,262.50 (-34,832 / -3,431) | -38,262.50 | +0.00 | +0.00 | -38,263 / +0.00 | 0/0 | 0/2 | **Reject** |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 / +0.00 | 0/0 | 0/0 | **No-op** |
| `unconfirmed_recovery` | -137,811.99 (-159,176 / +21,364) | -111,045.40 | -26,766.59 | -36,070.13 | -167,506 / -42,180 | 0/0 | 27/39 | **Reject** |

**Zero tested rules pass.** `trend_conflict` (Doc 207/210 selected rule, flagged `failed later checks`) loses **-₹12,833.66** (`-₹31,332.30` ExBest) in the later 22d while refusing more winners than losers (`13/15`). `failed_thrust` is superficially positive in both halves (`+₹6,542.69` / `+₹6,187.62`), **but** its `ExBest Δ` is negative in all four slices (`-₹4,354.47` all, `-₹6,034.54` early, `-₹10,897.16` later, `-₹11,105.76` strict), `Strict` `Direct ₹` is **-₹2,703.84**, and sample size is tiny (`8/7`).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Controls (45d avg/day)**: `conductor_cxe` **+₹9,449.99** vs `conductor` **+₹4,868.36** (`+₹4,581.63`), `futures_only` **+₹3,091.18** (`+₹6,358.81`), `random_entry` **-₹3,867.07** (`+₹13,317.06`). Yet on `Later 23d`, `cxe` (**-₹6,111.11/day**) underperforms **`random_entry` (-₹3,867.07/day)**, and its `Strict whole` average (**+₹3,768.61/day**) barely clears `futures_only` while trailing `conductor`.
- **Correlations**: Daily Pearson correlation is `0.454` vs `conductor`, `0.284` vs `futures_only`, and `-0.198` vs `random_entry`.
- **Clone Overlap (`≥25%` Jaccard)**: **`conductor_c9s` 95.4% (332/338 vs 342)**, `conductor_cy` **89.1%** (319/338 vs 339), `conductor_rg` **88.4%** (320/338 vs 344), `conductor_four` **88.4%** (320/338 vs 344), `conductor_fl` **86.4%** (319/338 vs 350), `conductor_ts` **70.3%** (315/338 vs 425). `cxe` is functionally `conductor_c9s` with expiry-day routing swapped back to `REGIME_V4_LEAD`.
- **Overfitting Risk (`HIGH`)**: Combines an in-sample 3 Nov sub-book (`c20_9s`) with a 15 Dec 1-bit calendar split (`_is_expiry_session`) whose prior lead vanished outside its top 3 days (`1.07x`) and immediately failed post-creation (`21–24 Dec` `-₹101,150.79`).

---

## 8. Ranked Concrete Improvement Proposals

1. **Freeze Trigger-Time Expiry Identity & Run Leave-One-Expiry-Out Swap Attribution vs `c9s`/`four`**
   - *Mechanism*: Freeze contract expiry identity at trigger time inside `shadow_kw` and isolate whether swapping from `c20_9s` to `REGIME_V4_LEAD` on `_is_expiry_session` days genuinely improves `Ex-best-1` net P&L on expiry sessions vs running pure `c9s` or `four`. Remove `cxe` if expiry-only attribution is `≤0` ex-`2026-11-17`.
   - *Benefit*: Eliminates the `95.4%` clone redundancy and 1-bit calendar overfit without adding parameters.
   - *Runner Risk & Execution Realism*: Zero runner destruction; zero added fees/slippage; removes maintenance of a redundant shadow account.

2. **Fix `COUNCIL FWD_TRAIL` Bleed & Arm Breakeven+Fee Floor at `+8%`–`+10%` MFE**
   - *Mechanism*: Prevent `COUNCIL FWD_TRAIL` (70t, **14.3%W, -₹347,029.34**) from ratcheting stops below entry before meaningful excursion, and arm a structural breakeven+fee floor (`+1.5%` to `+2.0%` after fees) once unrealized MFE reaches `+8%`–`+10%` (closing the gap between `+5%–10%` Dec reversals and `+18%` `LOCK` arming).
   - *Benefit*: Directly addresses the **50% (25/50)** Dec peak-to-loss reversal rate and `12/50` `≥+5%` reversals (`25250PE` `+5.9% → -₹19,468.24`).
   - *Runner Risk & Execution Realism*: Moderate risk if armed too tight (e.g., `+5%`); arming at `+8%`–`+10%` preserves breathing room for the 25 `≥20%` runners (`+₹646,166` across `TP`/`TARGET`). Must be validated strictly on `sweep/sweep` fills so `+2%` exits clear `~₹308` average fees.

3. **Veto `BREAKOUT` Regime Entries & Enforce Structural Post-Quick-SL Re-Entry Cooldown**
   - *Mechanism*: Block entries in `BREAKOUT` regime (11t, **4W/7L, -₹116,620.63, 0 runners ≥20%**) and impose a price-structure reset (requiring a new swing/regime confirmation rather than clock time) after any `<120s` `COUNCIL SL` (`30–119s` holds: 36t, **22%W, -₹381,807.86**).
   - *Benefit*: Cuts pure dead-weight regime loss (`-₹116.6k`) and stop-cluster chains (`2026-10-27`, `2026-11-17`) without arbitrary time-of-day walls.
   - *Runner Risk & Execution Realism*: **Low** runner risk (`BREAKOUT` produced `0` `≥20%` runners across 45 days); reduces fee drag and adverse slippage on rapid `sweep` stop-outs.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Given `95.4%` overlap with `conductor_c9s`, negative median/later-half/December performance, `Strict Ex-best-2 = -₹152,636.79`, `60.1%` touch-leg fill dependence, and `0/6` passing isolated rules, `conductor_cxe` should be retired rather than promoted or kept untouched.

**Pre-Registered OOS Acceptance Bar (only if Proposals #1–#3 are tested before retirement):**
- **Sample**: ≥ **30 new independent sessions** post-28 Dec (≥8 expiry, ≥22 non-expiry, ≥150 trades) evaluated strictly on `sweep/sweep` whole-lot `account_after_fees`.
- **Pass Criteria**: (1) Net `> +₹3,000/day` AND `Ex-best-2 > +₹1,500/day`; (2) Expiry-subset `Ex-best-1` beats both `conductor_c9s` and `conductor_four` by `> +₹2,000/expiry day`; (3) `≥+5%` MFE peak-to-loss reversal rate drops from `24%` (`12/50`) to `≤ 10%` while retaining `≥ 85%` of `≥20%` runners; (4) Max DD `≤ ₹100,000`.
- **Kill Criteria**: Immediate retirement if after 15 new sessions cumulative `Ex-best-2 < ₹0`, expiry-day incremental alpha vs `c9s ≤ ₹0`, or `sweep/sweep` net/day trails `futures_only`.
