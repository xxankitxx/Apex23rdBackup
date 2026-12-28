<!-- Agent 002 | target=adv_expand | kind=original_book | cluster=08_fade_thr_controls_misc | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:25:27 IST -->

# Agent 002 Audit — `adv_expand` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE`** (Confidence: **HIGH**)

`adv_expand` is structurally negative-expectancy even **before** trading costs or depth slippage (`-₹158,268.50` gross over 45 valid days), loses in every calendar month, underperforms `random_entry` by **`-₹3,512.62/day`**, and fails in the exact market regimes (`COMPRESSION`, `DIRECTIONAL`, `BREAKOUT`) its expansion-ignition thesis is designed to harvest. Every isolated entry-rule patch in Doc 207/209 either failed out-of-sample checks (`failed_thrust` netted just `+₹5,177.32` in the later 20d with `-₹949.20` ExBest), destroyed runners (`failed_followthrough`), or had zero effect.

| Metric | Value (Basis / Scope) |
|---|---|
| 45d Net (`source_fee_only`, no depth slippage) | **`-₹332,085.86`** (`-₹7,379.69/day`, Med `-₹16,392.46/day`) |
| 45d Gross (before fees) / Fees | **`-₹158,268.50`** / `+₹173,817.36` (`632` closes, `294W/337L/1F`, `53.3%` loss) |
| 45d Ex-Best-2 / Max Drawdown | **`-₹513,936.17`** / **`-₹427,871.22`** (`14G / 30R / 1 Idle`) |
| 41d Depth-Modeled Shadow Base (`Base ₹`) | **`-₹355,206.02`** (`-₹8,663.56/day`; Early 21d `-₹233,415.20`, Later 20d `-₹121,790.82`) |
| Control Gap (45d avg/day) | vs `conductor`: **`-₹12,248.04`** · vs `futures_only`: **`-₹10,470.86`** · vs `random_entry`: **`-₹3,512.62`** |
| Dec Paper Peak-to-Loss Reversals | **`122`** of `258` trades (`41` ≥+5%, `9` ≥+10%, `4` ≥+15%); `7` green-to-red days |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/council/adv_expand.py` (`Strategy`) and Doc 209, `adv_expand` (Cluster `08_fade_thr_controls_misc`, Family `Expansion score`) is an ATM option ignition engine targeting explosive moves via an additive score (threshold `AEI_THRESH = 70.0`) combining four inputs:
1. **Volatility Coil**: 15-minute range `RNG15_MAX = 48.0` pts and 5m/15m compression `COIL_RATIO_MAX = 0.65` (`W_COIL = 900s`, `W_FAST = 300s`).
2. **Institutional Absorption**: LOB depth skew (`SKEW_MIN = 0.03`).
3. **Sister Asset Canary**: Bank Nifty 5m return magnitude (`BN_MIN = 0.0008`, i.e., `0.08%`).
4. **Heavyweight Synchrony**: Weighted constituent basket alignment (`HW_MIN_BPS = 6.0` bps, `HW_ALIGN_MIN = 0.60`).

**Operational Controls & Exits (`adv_expand.py` lines 25–39, 98–104):**
- **Session & Clocks**: Active `09:20:00` (`T0=300s`) to `15:00:00` (`T1=20700s`, `14:15` on expiry `T1X=18000s`), with an **arbitrary hardcoded clock veto** `10:10:00–10:55:00` (`CHOP_VETO_T0=3300s` to `CHOP_VETO_T1=6000s`). `REARM = 600s` (per side), global `COOL = 60s` after any exit, `DMIN = 0.48`.
- **Exit Ladder**:
  - `NORM`: `sl = 15%`, `be = +9%` (locks `1.02 * entry`, i.e. `+2%` gross), `gb = +20%` (locks `55%` of peak gain), `trail = 35.0` forward pts, `hold = 5400s`.
  - `EXP`: `sl = 15%`, `be = +15%`, `gb = +25%` (`50%` keep), `trail = 25.0` forward pts, `hold = 1200s`.

**Structural Flaws in Hypothesis:**
- **Collinearity / Double-Counting**: Bank Nifty (`BN_MIN`) and banking constituents inside `HW` measure the same factor, pushing `AEI` above `70` on narrow bank noise without broad Nifty follow-through.
- **Asymmetric Dead-Zone & Premature Trail**: Between `+9%` (`be`) and `+20%` (`gb`) on `NORM` days, the floor stays flat at `+2%` gross (barely ~`+₹200`–`+₹700` after ₹275/trade fees), while a `35`-pt forward trail fires on small underlying swings before expansion develops.

---

## 3. 45-Day Replay Stability

Note: `results_native_daily.csv` for `adv_expand` uses `source_fee_only` (`{'source/source': 632}`, rule prices minus fees, **zero** depth slippage; `0/0` Sweep/Touch). Section 4's `Base ₹` (`-₹355,206.02` over 41d) reflects depth-modeled slippage. Excluded defective `2026-10-19` lost `-₹64,771.32` (`17` closes); `5` stale exits, `0` gap trades.

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| All 45d | 45 | -332,085.86 | -158,268.50 | +173,817.36 | -7,379.69 | -16,392.46 | 14/30/1 | -513,936.17 | -427,871.22 | 632 (294/337/1, 53.3%) |
| Early 22d (≤20 Nov) | 22 | -212,356.95 | -130,763.75 | +81,593.20 | -9,652.59 | -18,388.71 | 6/16/0 | -339,768.55 | -269,054.87 | 317 (144/172/1, 54.3%) |
| Later 23d (≥23 Nov) | 23 | -119,728.91 | -27,504.75 | +92,224.16 | -5,205.60 | -15,380.63 | 8/14/1 | -262,435.43 | -187,521.11 | 315 (150/165/0, 52.4%) |
| 21–24 Dec | 4 | +39,740.45 | +54,759.25 | +15,018.80 | +9,935.11 | +10,036.59 | 2/2/0 | -48,592.77 | -25,315.14 | 53 (28/25/0, 47.2%) |
| Strict whole | 32 | -149,022.69 | -22,399.00 | +126,623.69 | -4,656.96 | -8,818.34 | 12/19/1 | -291,729.21 | -297,343.62 | 441 (212/228/1, 51.7%) |

**Stability Diagnosis:**
- Both halves are deeply negative: Early `-₹9,652.59/day` (`Med -₹18,388.71`) and Later `-₹5,205.60/day` (`Med -₹15,380.63`). Even `Strict whole` loses `-₹149,022.69` (`-₹22,399.00` gross).
- The `21–24 Dec` positive blip (`+₹39,740.45` across just 4 days) is an illusion driven by `2026-12-22` (`+₹44,982.41`); its Ex-best-2 is **`-₹48,592.77`**, and live paper immediately lost **`-₹70,837.00`** gross on `2026-12-28`.
- Consistent with Doc 192 §9 (`14` all-in trades/day, `18.6%` swings), high turnover (`14.0` trades/day) generates `+₹173,817.36` in fees that turn negative gross edge (`-₹158.3k`) into a `-₹332.1k` wipeout.

---

## 4. Trade-Level Forensics

### Exit Reasons
| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL SL` | 92 | 0.0% | -1,546,953.05 | -16,814.71 | +25,751.55 |
| `COUNCIL GIVEBACK` | 101 | 100.0% | +1,431,179.99 | +14,170.10 | +29,480.51 |
| `COUNCIL FWD_TRAIL` | 295 | 21.4% | -501,687.75 | -1,700.64 | +79,457.50 |
| `COUNCIL BE` | 121 | 85.1% | +136,839.06 | +1,130.90 | +32,823.94 |
| `TIME (council forced flat)` | 14 | 71.4% | +96,902.89 | +6,921.64 | +3,733.36 |
| `COUNCIL TIME` | 9 | 66.7% | +51,633.00 | +5,737.00 | +2,570.50 |

- **Negative Risk-Reward Skew**: `92` full stops (`-₹1,546,953.05`, avg `-₹16,814.71`) wipe out all `101` giveback winners (`+₹1,431,179.99`, avg `+₹14,170.10`).
- **`FWD_TRAIL` Bleed**: Nearly half of all exits (`295/632 = 46.7%`) are `COUNCIL FWD_TRAIL` at just `21.4%` win rate (`-₹501,687.75`). Worse, `4` of the Top 5 winners are `FWD_TRAIL` (`+₹416,464.16` combined), meaning the remaining `291` `FWD_TRAIL` exits lost **`-₹918,151.91`** (`-₹3,155/trade`)!

### Regimes (`results_shadow_regimes.csv`)
- **Failure in Target Regimes**: `DIRECTIONAL` (`225t`, `93W/132L`, **`-₹305,513.49`**, Strict `-₹383,894.99`), `COMPRESSION` (`98t`, `44W/54L`, **`-₹301,636.46`**, Strict `-₹224,412.38`), and `BREAKOUT` (`20t`, `6W/14L`, **`-₹94,067.88`**, `0` ≥20% runners) lose **`-₹701,217.83`** combined across `343` trades!
- **Profit Only in Non-Thesis Regimes**: `RANGE` (`52t`, `+₹142,461.28`), `WARMING` (`69t`, `+₹112,000.03`), `EXHAUSTION` (`24t`, `+₹75,377.10`, Ex-best `-₹5,968.90`), and `UNCERTAIN` (`96t`, `+₹16,173.40`, Ex-best `-₹19,975.12`).

### Side, Month, IST Time-of-Day & Hold Duration
- **CE vs PE**: Severe call bleed — `CE`: `330t`, `43%W`, **`-₹442,379.10`** vs `PE`: `302t`, `47%W`, **`+₹110,293.24`**.
- **Monthly Drift**: Losing in every month — `2026-10`: `116t`, `47%W`, `-₹80,889.44`; `2026-11`: `276t`, `43%W`, `-₹214,310.58`; `2026-12`: `240t`, `46%W`, `-₹36,885.84`.
- **Entry IST**: `09:15–09:44`: `95t`, `+₹6,138.33`; `09:45–10:29`: `73t`, `-₹18,814.03`; `10:30–11:59`: `151t`, `50%W`, `+₹224,873.34`; `12:00–13:59`: `219t`, `44%W`, **`-₹334,835.22`**; `14:00–14:59`: `94t`, `40%W`, **`-₹209,448.28`**. Afternoon entries (`12:00–14:59`, `313t`) lose `-₹544,283.50`, while the hardcoded `10:10–10:55` veto sits adjacent to the only profitable morning transition (`10:30–11:59`).
- **Hold Duration**: Sharp monotonic split — `<30s`: `3t`, `-₹19,154.30`; `30–119s`: `48t`, `15%W`, `-₹467,938.11`; `120–599s`: `279t`, `36%W`, `-₹1,003,539.29`. Trades lasting `<600s` (`330t = 52.2%`) lose **`-₹1,490,631.70`**, whereas `600–1799s` (`225t`, `52%W`, `+₹182,911.77`) and `>=1800s` (`77t`, `74%W`, `+₹975,634.07`) are profitable.
- **Top 5 Winners / Losers**:
  - *Winners*: `2026-12-08 26150PE` (`1380s`, `FWD_TRAIL`, `+₹134,900.98`); `2026-12-22 25450PE` (`4423s`, `FWD_TRAIL`, `+₹112,565.61`); `2026-12-08 25950CE` (`1779s`, `FWD_TRAIL`, `+₹91,240.46`); `2026-10-21 23000PE` (`4936s`, `FWD_TRAIL`, `+₹77,757.11`); `2026-11-06 24800CE` (`3404s`, `TIME`, `+₹73,250.40`).
  - *Losers (ALL 5 on 2026-12-08!)*: `26000PE` (`146s`, `SL`, `-₹45,546.69`); `26050PE` (`236s`, `SL`, `-₹44,767.77`); `26000CE` (`173s`, `SL`, `-₹44,196.32`); `26000CE` (`145s`, `SL`, `-₹39,459.92`); `26050PE` (`223s`, `SL`, `-₹34,211.66`) — `-₹208,182.36` in five 2–4 min whipsaws on the exact same day as two top winners.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `19` active December days (`258` trades):
- **`122` trades (`47.3%`)** reached `peak_pts > 0` and closed negative (`41` reached `≥+5%`, `9` reached `≥+10%`, `4` reached `≥+15%`).
- **`7` Dec days** had closed daily balances `>0` before finishing `<0` (e.g., `2026-12-21` peaked at `+₹17,621.50` before closing `-₹12,054.25`; `2026-12-18` peaked `+₹260.00` before closing `-₹32,477.25`; `2026-12-16` peaked `+₹32,574.75` and gave back half to close `+₹15,125.50`).

**`2026-12-28` Autopsy (`17` trades, `-₹70,837.00` gross, closed peak `+₹0.00`):**
1. **Flat BE Dead-Zone**: Five trades reached `+9.7%` to `+16.9%` peak (`+7.80` to `+14.35 pts`) and exited via `COUNCIL BE` for only `+₹357.50`, `+₹877.50`, **`-₹178.75`** (`12:17:41 25300CE`), `+₹663.00`, and `+₹721.50` — just **`+₹2,440.75` gross total** (~`+₹1,000` net after fees) for five double-digit rallies, because `gb` sits at `+20%` while `be` locks only `+2%` gross.
2. **Pre-BE SL Reversals**: Nine listed `COUNCIL SL` hits lost `-₹4,309.50` to `-₹16,867.50`, with early-day peaks of `+2.5%` to `+7.2%` (`09:20:55 25250PE` `+7.2% -> -17.3 pts`, `-₹16,867.50`) reversing straight to `-15%` SL.
3. **60-Second Ping-Pong Churn**: Because `REARM=600s` is per-side while `COOL=60s` is global, `adv_expand` repeatedly flipped CE↔PE within 1–2 minutes after exits (`09:35:28 PE SL -> 09:37:24 CE SL`; `13:06:02 PE SL -> 13:07:02 CE SL`; `13:25:33 PE BE -> 13:28:36 CE BE -> 13:40:23 PE SL -> 13:57:02 CE SL`), compounding bilateral whipsaws.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

| Rule | All 41d Δ ₹ | Early 21d Δ ₹ | Later 20d Δ ₹ | Strict 32d Δ ₹ | Lost/Add ≥20% | ExBest ₹ | Verdict |
|---|---:|---:|---:|---:|---|---:|---|
| `failed_thrust` | +65,503.10 | +60,325.78 | **+5,177.32** | +55,783.68 | 0/0 | +49,920.26 (Later **-949.20**) | Failed later checks; book still `-₹289,702.92` |
| `failed_followthrough` | +70,062.67 | +131,903.60 | **-61,840.93** | +24,684.66 | **3/0** | +40,458.91 (Later **-75,387.35**) | Overfit to early half; destroys 3 runners |
| `unconfirmed_recovery` | +6,076.68 | **-2,365.22** | +8,441.90 | +19,078.60 | 1/0 | -8,807.90 | Inconsistent; destroys 1 runner |
| `premium_refusal` | **-24,251.09** | -26,638.59 | +2,387.50 | -24,251.09 | 1/0 | -26,638.59 | Net harmful |
| `spread_toll` / `trend_conflict` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | +0.00 | Completely inert |

**No rule** improved both halves cleanly or rescued `adv_expand` above breakeven. Even Doc 207/210's selected `failed_thrust` relied `92.1%` on the early half (`+₹60.3k` vs `+₹5.2k` later, negative `-₹949.20` ExBest later, CashPath `-₹5,535.22` later) and left the book at `-₹289,702.92`.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Comparison (45d avg/day)**: `adv_expand` (`-₹7,379.69` rule-only, zero depth slippage) trails `conductor` (`+₹4,868.36`, gap `-₹12,248.04`), `futures_only` (`+₹3,091.18`, gap `-₹10,470.86`), and even `random_entry` (`-₹3,867.07`, gap **`-₹3,512.62`**).
- **Clone Overlap & Correlation**: Zero exact-entry Jaccard overlaps `≥25%` across all `171` books; daily Pearson correlations are `-0.031` (`conductor`), `0.196` (`futures_only`), and `-0.007` (`random_entry`). This is a unique entry set whose losses are purely its own.
- **Overfitting Risk: HIGH** — `adv_expand.py` already carries an arbitrary `10:10–10:55` clock veto (`CHOP_VETO_T0/T1`) that failed to stop losses while cutting part of `10:30–11:59`. Any attempt to salvage this book by adding a `12:00` clock cutoff or cherry-picking the 4-day `21–24 Dec` window (`+₹39.7k`) would be severe hindsight overfitting.

---

## 8. Ranked Concrete Improvement Proposals (If Re-Tested Before Retirement)

1. **Residualize BankNifty Out of Heavyweight Basket & Tighten Coil Compression (`Strategy._signal`)**
   - *Mechanism*: Remove the `BN`-explained component (or exclude banking constituents) from `HW` before computing `AEI`, tighten `RNG15_MAX` from `48.0 -> 32.0` pts and `COIL_RATIO_MAX` from `0.65 -> 0.50`, and strip the arbitrary `10:10–10:55` clock veto.
   - *Expected Benefit*: Stops wide-box midday churn and single-sector bank spikes that generate `-₹301.6k` `COMPRESSION` losses and `330` sub-600s whipsaws (`-₹14.91L`), cutting trade count and `+₹173.8k` fees by >50%.
   - *Runner Risk*: Moderate — could exclude pure Financials breakouts (e.g., Dec 08/22 bank-led surges).
   - *Execution Realism*: Lower entry frequency directly reduces depth-slippage (`-₹23.1k` Base gap) and fee drag.

2. **Gate `FWD_TRAIL` Behind Profit Activation & Eliminate the `+9%..+19.9%` BE Dead-Zone**
   - *Mechanism*: Activate `COUNCIL FWD_TRAIL` (`35` pts) **only once** unrealized option gain reaches `>= be` (`+9%`), and add an intermediate step-lock at `+14% -> +7%` gross before the `+20% -> 55%` giveback tier.
   - *Expected Benefit*: Stops `291` losing `FWD_TRAIL` exits (`-₹918.2k`) during the first 10 minutes of normal noise while preserving long-hold `FWD_TRAIL` runners (`>=1380s`), and converts the `41` (`≥+5%`) / `9` (`≥+10%`) / `4` (`≥+15%`) Dec peak-to-loss reversals and `+₹2.4k`-on-5-BE-trades outcomes into real net gains.
   - *Runner Risk*: Low-to-moderate — gating `FWD_TRAIL` preserves true trend runners; the `+14% -> +7%` ratchet may clip choppy pullbacks that dip to `+7%` before extending.
   - *Execution Realism*: `+7%` floor (~`+₹6` on `₹85` option) provides real buffer over ~`₹275`/trade fees and tick slippage, unlike the current `+2%` BE lock.

3. **Global Cross-Side Hysteresis (`COOL` / Opposite-Side Lockout) + `failed_thrust` Filter**
   - *Mechanism*: Enforce a `300s` global cooldown after any `COUNCIL SL` before either `CE` or `PE` can re-enter (fixing `REARM` being per-side while `COOL=60s` permits 1-minute side-flips), combined with the `failed_thrust` ignition veto.
   - *Expected Benefit*: Eliminates bilateral whipsaw chains like `2026-12-08` (5 SLs = `-₹208.2k`) and `2026-12-28` (`13:06 PE SL -> 13:07 CE SL`).
   - *Runner Risk*: Moderate — a 5-minute lockout after an SL can miss sharp V-shaped opposite-side reversals.
   - *Execution Realism*: Prevents compounding slippage during rapid-fire churn.

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

- **Recommendation**: **`RETIRE_CANDIDATE`**. With negative gross expectancy (`-₹158.3k`), negative performance across both halves and all 3 months, `-₹3,512.62/day` underperformance vs `random_entry`, and failure in `DIRECTIONAL`/`COMPRESSION`/`BREAKOUT` regimes, `adv_expand` does not justify live capital or incremental parameter tweaks.
- **Pre-Registered OOS Test Bar (only if Proposals #1–#3 are jointly tested before final archival)**:
  - *Sample*: Minimum **`40` consecutive non-defective OOS sessions** (and minimum `120` trades) with full depth-modeled (`sweep`) fills and no clock vetoes.
  - *Acceptance Bar*: Net after-fee & slippage expectancy **>`+₹1,500/day`**, beating `random_entry` by **>`+₹5,000/day`**, positive in **both** 20-day halves, `Ex-best-2 > ₹0`, and net positive in `DIRECTIONAL + COMPRESSION` regimes combined.
  - *Kill Criteria*: Immediately retire permanently if cumulative OOS net falls below **`-₹50,000`**, if `<600s` trades remain negative by `> ₹1,500/trade`, or if `Ex-best-2` is negative after `40` sessions.
