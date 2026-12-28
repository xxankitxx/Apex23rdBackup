<!-- Agent 068 | target=futures_only | kind=original_book | cluster=08_fade_thr_controls_misc | verdict=TRACK_ONLY | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:36:35 IST -->

# Agent 068 Report — `futures_only` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `TRACK_ONLY` (Confidence: `HIGH`)**

`futures_only` should remain **unfunded and frozen as an ablation control benchmark** (comparing raw futures-impulse timing against `conductor`'s stock-synchronized entries and `random_entry`). While it beats `random_entry` by `+6,958.25/day` on optimistic rule-price `source_fee_only` replay, it is **not capital-deployable**: removing just 2 sessions collapses 45-day P&L from `+139,103.06` to **`-120,762.81`**, Oct+Nov combined lost **`-1,207.06`** across 315 trades, fees eat **46.0% of gross**, max drawdown (`-114,873.39`) exceeds the ₹1,00,000 daily reset capital, native daily replay lacks depth-modeled `sweep` fills, and `50.9%` of entries (`<120s` holds) bleed **`-503,493.72`**.

| Metric | Value (Basis / Scope) |
|---|---|
| Native 45d Net / Gross / Fees | `+139,103.06` / `+257,780.25` / `+118,677.19` (`source_fee_only`, 0/0 sweep/touch) |
| Avg / Median Day (45d) | `+3,091.18` / `+907.14` (`24G / 20R / 1 Idle`) |
| Ex-Best-2 Days / Max DD (45d) | **`-120,762.81`** / **`-114,873.39`** |
| Closes / Win-Loss / Loss% (45d) | `430` (`188W / 242L / 0F`, **`56.3%`** loss) |
| Depth-Modeled 44d Base (`results_shadow_comparison`) | `+169,549.32` (Early 22d: `+24,618.23`; Later 22d: `+144,931.09`; Strict 31d: `+63,483.49`) |
| vs `conductor` / `random_entry` (45d avg/d) | `-1,777.18/d` (corr `0.268`) / `+6,958.25/d` (corr `-0.257`) |
| Dec Live Paper (`pnl_rs(gross)`, 19d, 118t) | `59` trades (`50.0%`) peaked `>0` then closed `<0` (`22` `>=+5%`, `6` `>=+10%`) |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/paper.py` (`_sync` lines 1349–1353; `evaluate_entry` lines 1356–1447), `futures_only` passes the standard episode-impulse pipeline:
- **Guards**: No open position/pending entry, inside entry clock window, no data-gap blackout, `REENTRY_COOLDOWN_S` (`60s`) elapsed since `last_exit_s`, daily loss/streak brake clear, active `episode` (`ep`) without gap flag and `ep["id"] not in book.fired_episodes`.
- **Trigger**: Impulse direction aligns with episode (`d == ep["dir"]`), normalized futures impulse `z = dom["z"] * d >= p["m_star"]`, absolute impulse `r15 >= config.MIN_IMPULSE_PTS`, lateness `abs(ctx["fut"] - ep["fut0"]) <= p["L_star"] * dom["sigma15"]`, and ATM IV rise `<= config.IV_RISE_CAP`, followed by `base_gate` and advisor `gates`.
- **Defining Control Mechanic**: `_sync(p, dom, d)` reads `S_up` / `S_dn`, checked against `S >= p["s_star"]` (line 1423). `futures_only` sets **`s_star = 0`**, allowing an episode to fire with **zero constituent stock synchrony** while retaining a separate synchrony-flip threshold at exit.

**Role**: Control benchmark in `08_fade_thr_controls_misc` isolating futures-impulse edge without stock-basket confirmation. **Doc 192 §9** (30-session sweep, 12 Nov–24 Dec) already flagged its core flaw: lost `145 of 236` (`61.4%`), `17 of 30` losing days, avg `+0.07`, ex-best-2 `-0.35` (*"costs; no knowledge of side; skips its partner's market check"*).

---

## 3. 45-Day Replay Stability

> **Basis Warning**: Native 45d numbers below use `source_fee_only` (`{'source/source': 430}`, `0/0` sweep/touch, `1` stale exit, `17` gap trades; excludes defective `2026-10-19` `-35,009.79` over 15 closes). No order-book depth slippage is deducted here.

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/d ₹ | Med/d ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Closes (W/L, Loss%) |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| All 45d | 45 | +139,103.06 | +257,780.25 | +118,677.19 | +3,091.18 | +907.14 | 24/20/1 | -120,762.81 | -114,873.39 | 430 (188/242, 56.3%) |
| Early 22d (≤20 Nov) | 22 | +1,010.09 | +62,556.00 | +61,545.91 | +45.91 | -333.15 | 11/11/0 | -137,508.07 | -114,873.39 | 236 (97/139, 58.9%) |
| Later 23d (≥23 Nov) | 23 | +138,092.97 | +195,224.25 | +57,131.28 | +6,004.04 | +1,988.29 | 13/9/1 | -32,085.15 | -69,642.56 | 194 (91/103, 53.1%) |
| 21–24 Dec | 4 | -10,049.25 | -3,835.00 | +6,214.25 | -2,512.31 | -3,784.01 | 2/2/0 | -37,344.96 | -37,344.96 | 23 (10/13, 56.5%) |
| Strict whole | 32 | +36,041.78 | +116,827.75 | +80,785.97 | +1,126.31 | -786.72 | 15/16/1 | -134,136.34 | -104,219.63 | 291 (126/165, 56.7%) |

1. **Outlier Fragility**: Excluding `2026-12-08` (`+140,565.38`) and `2026-10-27` (`+119,300.49`) turns `+139,103.06` into **`-120,762.81`**. Even the strong Later 23d half is **`-32,085.15`** ex-best-2, and Strict whole (32d) has a negative median day (`-786.72`) and `-134,136.34` ex-best-2.
2. **Half-to-Half Drift**: Early 22d was dead flat (`+45.91/day`, fees absorbed **98.4%** of gross, max DD `-114,873.39`). Nearly all positive P&L materialized in Later 23d (`+138,092.97`), before reversing in 21–24 Dec (`-10,049.25`).
3. **Fee Drag**: `₹118,677.19` across 430 trades (`₹275.99/trade`) consumes **46.0%** of gross (`69.2%` in Strict whole). Adding realistic option bid-ask `sweep` slippage across 430 trades would severely erode or erase the thin `+139k` rule-price surplus.

---

## 4. Trade-Level Forensics

- **Exit Reasons**:
  - `TRAIL`: `247` trades (`57.4%`), `72.5%` win, **`+1,081,609.07`** (`+4,378.98/trade`, fees `+71,253.68`). Note `27.5%` of `TRAIL` exits still lose money.
  - `STOP`: `182` trades (`42.3%`), `0.5%` win, **`-940,759.53`** (`-5,169.01/trade`, fees `+47,133.03`).
  - `THESIS-VOID (synchrony flipped)`: `1` trade (`0.2%`), `0.0%` win, `-1,746.48` (fees `+290.48`). The exit synchrony guard is practically inert (`1/430`).
- **Regimes (`results_shadow_regimes.csv`)**: Profit is concentrated in `RANGE` (`+63,980.50`, 111t, Ex-best `+26,911.17`, Strict `-1,085.56`), `COMPRESSION` (`+60,758.42`, 68t, Ex-best `+7,784.83`, Strict `+38,735.88`, `3` ≥20%), `UNCERTAIN` (`+51,379.27`, 68t, Ex-best `-17,840.93`, Strict `+13,761.21`), and `BREAKOUT` (`+28,219.84`, 26t, Strict `+41,818.14`). It bleeds heavily in `WARMING` (`-41,588.56`, 29t, `31%W`, Ex-best `-59,436.29`, `0` ≥20%) and fails ex-best in `DIRECTIONAL` (`+3,163.91`, 80t, Ex-best **`-77,182.02`**, Strict **`-32,366.10`**) and `EXHAUSTION` (`+3,635.94`, 40t, Ex-best `-26,541.30`).
- **CE vs PE**: Severe directional asymmetry—`CE`: `240t`, `42%W`, **`+133,520.59`** vs `PE`: `190t`, `42%W`, **`+5,582.47`** (near-zero net after fees).
- **Monthly Drift**: `2026-10`: `130t`, `38%W`, `+2,248.82` (fees `33,023.43`); `2026-11`: `185t`, `43%W`, `-3,455.88` (fees `51,880.88`); `2026-12`: `115t`, `44%W`, **`+140,310.12`** (fees `33,772.88`). **100.9%** of 45d net occurred in December.
- **IST Time-of-Day**: `09:15-09:44` (`100t`, `41%W`, `+904.58`), `09:45-10:29` (`118t`, `41%W`, `+103,244.39`), `10:30-11:59` (`76t`, `38%W`, `-3,917.46`), `12:00-13:59` (`100t`, `41%W`, **`-29,661.10`**), `14:00-14:59` (`30t`, `67%W`, `+89,339.68`), `15:00+` (`6t`, `17%W`, **`-20,807.03`**). *(Note: Blocking `12:00-13:59` or `15:00+` via hard clock walls is high-overfit risk; the structural driver is midday low-follow-through churn.)*
- **Hold Duration (Primary Failure Signature)**:
  - `<30s`: `58t`, **`7%W`**, **`-247,508.95`** (`-4,267.40/trade`)
  - `30-119s`: `161t`, `32%W`, **`-255,984.77`** (`-1,589.97/trade`)
  - `120-599s`: `190t`, `56%W`, `+508,588.05`
  - `600-1799s`: `21t`, `81%W`, `+134,008.73`
  - Half of all trades (`219/430 = 50.9%`) exit under 2 minutes and lose **`-503,493.72`**.
- **Top 5 Winners / Losers**:
  - Winners (`+226,606.83` combined = `162.9%` of 45d net): `2026-10-27 22650CE` 316.9s `TRAIL` `+59,034.96`; `2026-12-01 25900CE` 334.2s `TRAIL` `+52,037.63`; `2026-12-08 26000CE` 348.7s `TRAIL` `+51,007.78`; `2026-11-09 24900CE` 688.4s `TRAIL` `+33,577.00`; `2026-12-08 26150PE` 290.4s `TRAIL` `+30,949.46`.
  - Losers (`-96,861.97` combined, all `STOP`, 4/5 held `<110s`): `2026-11-23 25400CE` 62.0s `-28,419.15`; `2026-12-01 25950CE` 43.1s `-22,286.30`; `2026-10-27 22650CE` 291.1s `-16,225.74`; `2026-11-23 25500PE` 108.0s `-15,937.60`; `2026-12-22 25500PE` 107.8s `-13,993.18`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `118` Dec trades (`19` active days, `pnl_rs(gross)`):
- **`59` trades (`50.0%`)** reached `peak_pts > 0` before closing negative: **`22`** hit **`≥+5%`**, **`6`** hit **`≥+10%`**, and **`2`** hit **`≥+15%`** before turning into losses.
- **`4` Dec days** crossed `>0` in closed balance before finishing `<0` (e.g., `2026-12-22` peaked `+4,524.00`, closed `-15,847.00`; `2026-12-21` peaked `+19,100.25`, closed `+10,117.25`; `2026-12-28` peaked `+23,637.25`, closed `+10,351.25`).
- **`2026-12-28` Autopsy** (`6` trades, `+10,351.25` gross vs `+23,637.25` peak):
  - Two winners (`09:41:14 25150CE` `+20.3%` peak -> `+10,120.50` `TRAIL`; `10:17:25 25200CE` `+43.9%` peak -> `+26,204.75` `TRAIL`) carried the session.
  - Three fast `STOP` losses (`09:25:26` 47s `-7,364.50`, `09:31:44` 62s `-5,323.50`, `12:13:22` 26s `-8,918.00`) showed negligible peak (`+0.2%` to `+1.1%`) before dropping `9.8–11.7` pts—classic false futures spikes with zero stock backing.
  - One textbook reversal: `10:23:03→10:24:32 25300CE` (89s, entered 61s after the `+26,204.75` winner closed) reached **`+7.70 pts (+6.5%)`** yet exited `TRAIL` at **`-4,368.00`**, showing trailing mechanics still exit negative after modest impulses fade.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Depth-modeled `Base ₹` (44d): All `+169,549.32` | Early (22d) `+24,618.23` | Later (22d) `+144,931.09` | Strict (31d) `+63,483.49`.

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Lost/Add ≥20% | AvoidL/RefW (All) | ExBest Δ (All / Later) |
|---|---:|---:|---:|---:|---|---|---:|
| `failed_followthrough` | +14,663.48 | +12,099.73 | +2,563.75 | +2,135.57 | 0/0 | 0/0 | +3,260.38 / -430.24 |
| `failed_thrust` | +6,944.54 | +6,944.54 | +0.00 | +0.00 | 0/0 | 2/0 | +0.00 / +0.00 |
| `premium_refusal` | +2,180.96 | +10,846.14 | -8,665.18 | -8,665.18 | 0/0 | 1/1 | -8,665.18 / -8,665.18 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0/0 | +0.00 / +0.00 |
| `trend_conflict` | -71,923.91 | +5,713.17 | -77,637.08 | -69,592.68 | **2/0** | 26/20 | -81,889.47 / -86,609.46 |
| `unconfirmed_recovery` | -2,894.29 | +24,243.32 | -27,137.61 | -16,337.81 | **1/0** | 6/5 | -10,977.48 / -27,137.61 |

**Audit Conclusion**: **Zero rules pass robust OOS validation.**
- `unconfirmed_recovery` (Doc 207/210 candidate) is a clear early-half overfit (`+24,243.32` early -> `-27,137.61` later, `1/5` avoided/refused winners later, killed `1` `>=20%` runner).
- `trend_conflict` destroys `-77,637.08` in later and kills `2` `>=20%` runners.
- `premium_refusal` (`N=2`) and `failed_thrust` (`N=2` early, `0` later/strict) lack sample and/or fail later checks.
- `failed_followthrough` is positive in both halves without killing `>=20%` runners, but `82.5%` of gains come from early (`+12,100`), it adds `+1` losing day (`Loss Δ = 1`), and `ExBest` turns negative in Later (`-430.24`) and Strict (`-858.42`)—too weak (`+69/day` strict) to justify deployment.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Comparison (45d avg/day)**: `futures_only` (`+3,091.18`, rule after fees) trails `conductor` (`+4,868.36`, account after fees) by **`-1,777.18/day`** (`corr = 0.268`), confirming that stripping stock synchrony (`s_star=0`) surrenders substantial risk-adjusted edge even before depth slippage. It beats `random_entry` (`-3,867.07`, `corr = -0.257`) by `+6,958.25/day`, confirming non-random impulse timing.
- **Clone Overlap**: Zero exact-entry Jaccard overlaps `>=25%` among all 171 books—`futures_only` has a distinct entry footprint.
- **Overfitting Risk: `HIGH`**. While the baseline has minimal entry parameters, its `+139.1k` P&L is structurally fragile (2 outlier days = `+259.9k`, ex-best-2 = `-120.8k`, Dec = `100.9%` of P&L), and tested entry filters (`unconfirmed_recovery`, `premium_refusal`) collapsed out-of-sample.

---

## 8. Ranked Concrete Improvement Proposals (Tested on Forked Copies Only)

*(Keep `futures_only` intact as the control; test proposals on an isolated clone.)*

1. **Rank 1 — First Post-Impulse `fut_mid` Pullback Entry Confirmation (Forked Copy)**
   - *Exact Mechanism*: When `evaluate_entry` passes (`s_star=0`), hold entry pending the first micro-pullback resolved at `fut_mid` (bid/ask midpoint) that holds a higher low (e.g., `<=50%` retrace of `r15` over `10–20s`) before `L_star * sigma15` and `IV_RISE_CAP` expire.
   - *Expected Benefit*: Targets the `219` `<120s` snapbacks (`-503,493.72`) and cuts `₹118.7k` fee churn without arbitrary clock cutoffs.
   - *Runner-Destruction Risk*: **MEDIUM-HIGH**. Strong vertical breakouts (`2026-12-08`, `2026-10-27`) may not pull back before hitting `L_star` or `IV_RISE_CAP`, missing `>=20%` runners.
   - *Execution/Fee Realism*: Must compare `sweep` account fills (including missed entries) against `futures_only` on identical `episode["id"]`s; reject `touch` estimates.

2. **Rank 2 — Fee-Adjusted Breakeven Ratchet After `+8%`–`+10%` Option MFE**
   - *Exact Mechanism*: Once option mark gain reaches `+8%` to `+10%`, clamp hard stop to `entry_price + fee_buffer` (`~₹276/trade` round-trip equivalent) instead of allowing `TRAIL` or `STOP` to close negative.
   - *Expected Benefit*: Addresses the `22` Dec trades (`>=+5%`) and `6` (`>=+10%`) that peaked green then lost, plus the `27.5%` of `TRAIL` exits closing red.
   - *Runner-Destruction Risk*: **LOW-MEDIUM** at `+8–10%` (avoids shaking out normal noise; Dec 28 `+20.3%` runner only dipped `-3.70` pts after entry), **HIGH** if triggered `<+5%`.
   - *Execution/Fee Realism*: Ratchet stop exits incur bid-side `sweep` slippage in fast reversals and must be modeled on order-book depth.

3. **Rank 3 — Active Futures-Invalidation `THESIS-VOID` + Structural Vol-Expansion Check**
   - *Exact Mechanism*: Replace the near-inert exit synchrony flip (`1/430` trades) with a futures-invalidation exit if `fut_mid` fully retraces `100%` of the entry impulse within `60s` without option follow-through, and require `r15 / sigma15` structural expansion to filter `WARMING` chop (`-41,588.56`, `31%W`).
   - *Expected Benefit*: Truncates `-5,169/trade` `STOP` losses earlier and reduces `WARMING`/`DIRECTIONAL` whipsaw.
   - *Runner-Destruction Risk*: **MEDIUM**. Quick re-tests could stop out delayed runners (`120-599s` holds earn `+508.6k`).
   - *Execution/Fee Realism*: Faster exits increase turnover sensitivity, requiring full `sweep` depth + fee accounting.

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

- **Recommendation**: **`TRACK_ONLY`** for `futures_only` itself—freeze it in shadow/paper as the pure futures-impulse control benchmark (zero live capital). Run **Rank 1 (midpoint pullback fork)** as a separate experimental book against this control.
- **Pre-Registered OOS Acceptance Bar (for any forked variant)**:
  - **Sample Size**: Minimum **35 consecutive OOS trading days** and **>=150 matched episode opportunities** (`ep["id"]`), including both `CE` and `PE` sessions.
  - **Primary Metric**: **Depth-modeled `sweep` whole-lot net P&L after fees** (no `touch`, no `source_fee_only`), measured across **all triggered impulse IDs including missed entries** vs `futures_only` baseline.
  - **Pass / Kill Criteria**:
    1. Variant must beat frozen `futures_only` on **both** total `sweep` net P&L AND **Ex-best-2 `sweep` net P&L** (must be `> ₹0` Ex-best-2, eliminating the `-120.8k` outlier dependence).
    2. **Kill immediately** if missed-entry opportunity cost on `>=20%` runners causes net P&L to trail `futures_only` on matched episodes, if `<120s` loss share fails to drop by `>=30%`, or if OOS max DD exceeds `₹50,000` (`50%` of ₹1L daily capital).
