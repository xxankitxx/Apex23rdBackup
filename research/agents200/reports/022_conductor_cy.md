<!-- Agent 022 | target=conductor_cy | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:27:52 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: HIGH | Overfitting Risk: HIGH)**

`conductor_cy` should be retired rather than promoted or kept as a standalone shadow/live variant. While its 45-day after-fee total appears positive (`+₹266,610.55`), 100%+ of that edge vanishes outside the first 22 days (`+₹425,170.76` early vs `-₹158,560.21` later) and outside its top two sessions (`-₹64,925.37` ex-best-2; `-₹183,632.40` strict whole ex-best-2). Worse, it shares **96.3% exact-entry overlap** with `conductor_rg` and `conductor_four`, underperforms the passive `futures_only` benchmark on strict whole-lot days (`+₹2,867.01/day` vs `+₹3,091.18/day`), and saw its selected Doc 207/210 rule (`trend_conflict`) fail later checks (`+₹3,031.33` later net, `-₹15,467.31` later ex-best).

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (after fees)** | **+₹266,610.55** | +₹425,170.76 | **-₹158,560.21** | **-₹101,150.79** | +₹91,744.41 |
| **Gross P&L** | +₹370,581.25 | +₹482,296.75 | -₹111,715.50 | -₹95,478.50 | +₹160,741.75 |
| **Fees (% of Gross)** | +₹103,970.70 (28.1%) | +₹57,125.99 (11.8%) | +₹46,844.71 (N/A) | +₹5,672.29 (N/A) | +₹68,997.34 (42.9%) |
| **Avg / Median Day** | +₹5,924.68 / -₹419.85 | +₹19,325.94 / +₹5,432.35 | -₹6,893.92 / -₹4,319.36 | -₹25,287.70 / -₹18,108.26 | +₹2,867.01 / -₹2,369.61 |
| **Ex-Best-2 Days** | **-₹64,925.37** | +₹93,634.84 | **-₹225,417.80** | -₹83,814.09 | **-₹183,632.40** |
| **Max Drawdown** | -₹239,649.56 | -₹91,602.04 | -₹239,649.56 | -₹101,150.79 | -₹202,991.48 |
| **Closes (W/L, Loss%)** | 339 (182/157, 46.3%) | 181 (107/74, 40.9%) | 158 (75/83, 52.5%) | 24 (8/16, 66.7%) | 228 (116/112, 49.1%) |
| **≥20% Runners / G-R-I** | 22 / 20-24-1 | 12 / 11-11-0 | 10 / 9-13-1 | 1 / 0-4-0 | 16 / 13-18-1 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py` (`REGIME_SHADOW` line 1460, `shadow_kw` lines 1470–1474, and `regime_admit` dispatch at lines 1898–1900 / 2266), `conductor_cy` is defined as:

```python
REGIME_SHADOW = {"cy": {"lead": "c20_9y"}, ...}
```

When `shadow_kw(REGIME_SHADOW["cy"], day, trade)` executes, it passes `lead="c20_9y"` into `regime_admit(...)`. Thus, `conductor_cy` runs the exact same regime-pool admission logic as the baseline `conductor_four` / `conductor_rg` pool, but replaces the default leader slot (`REGIME_V4_LEAD`) with plain `c20_9y`.

- **Prior unverified hypothesis**: Choosing exit owner at entry from recent bid progress vs. the expected stall band on identical plain and Leader triggers, without look-ahead, could outperform fixed ownership.
- **Doc 192 §9 baseline**: In the 30-session sweep (12 Nov–24 Dec), `cy` lost `35 of 67` trades and `6 of 9` days (`avg -0.29`, `ex-best2 -2.02`), driven by `Breakout (-44 %)` and `"Leader about zero"`, earning the prior label `Retire: safe now`.

---

## 3. 45-Day Replay Stability & Execution Realism

The replay (excluding defective 19 Oct: `+₹164,610.96`, `14` closes; `₹1,00,000` daily capital reset; `1` stale exit, `0` gap trades) shows severe non-stationarity and fill sensitivity:

1. **Structural Regime Collapse**: Early 22d delivered `+₹425,170.76` (`+₹19,325.94/day`, `40.9%` loss rate), whereas Later 23d collapsed to `-₹158,560.21` (`-₹6,893.92/day`, `52.5%` loss rate)—a `-₹26,219.86/day` swing. The final 4 days (21–24 Dec) posted `0` green days out of `4` (`-₹101,150.79`, `66.7%` loss rate, worst day `2026-12-22` `-₹63,514.89`).
2. **Outlier Concentration**: Across 45 days, the median day is negative (`-₹419.85`), green/red days are `20/24` (1 idle), and the top 2 days (`+₹331,535.92`, led by `2026-11-17` `+₹227,834.46`) account for **124.4% of total net P&L**.
3. **Touch-Fill & Whole-Lot Fragility**: Of `339` closes, only `135` (`39.8%`) are pure `sweep/sweep`; `204` (`60.2%`) depend on optimistic `touch` pricing on at least one leg (`69` `sweep/touch`, `63` `touch/sweep`, `72` `touch/touch`; `276` touch leg-fills vs `135` sweep/sweep trades). On **Strict whole** (`32` days), net profit drops by `65.6%` to `+₹91,744.41` (`-₹2,369.61` median day, `-₹183,632.40` ex-best-2, `-₹202,991.48` Max DD), and fees (`+₹68,997.34`) consume **42.9%** of gross P&L (`+₹160,741.75`).

---

## 4. Trade-Level Forensics

### Exit Reasons (`45d` non-defect fills)
| Exit Reason | N | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL SL` | 38 | 0.0% | **-801,019.71** | -21,079.47 | +12,618.46 |
| `COUNCIL FWD_TRAIL` | 75 | 12.0% | **-432,419.65** | -5,765.60 | +20,670.65 |
| `STOP (-10.1% / -10.2%)` | 15 | 0.0% | -144,488.42 | -9,632.56 | +3,747.17 |
| `COUNCIL STALL_LOCK` | 56 | 100.0% | +351,023.98 | +6,268.29 | +16,131.77 |
| `COUNCIL TIME` | 9 | 88.9% | +304,848.65 | +33,872.07 | +4,229.60 |
| `TARGET (+20.1% / +20.2%)` | 10 | 100.0% | +176,611.15 | +17,661.12 | +3,048.85 |
| `COUNCIL GIVEBACK` | 4 | 100.0% | +175,198.21 | +43,799.55 | +1,478.29 |
| `COUNCIL BE_LOCK` | 47 | 100.0% | +151,613.91 | +3,225.83 | +16,511.84 |
| `TIME (max hold 30 min)` | 17 | 58.8% | +21,545.69 | +1,267.39 | +4,863.81 |

- **Two catastrophic exit failures**: `COUNCIL SL` (`-₹21,079.47/trade`, over 2× the `-₹9.6k` loss of standard `-10%` hard stops) and `COUNCIL FWD_TRAIL` (`12.0%` win rate across `75` trades!) jointly destroy **`-₹1,233,439.36`**.
- **Regimes**: Only `DIRECTIONAL` (`110t`, `63/47`, `+₹261,792.86`, strict `+₹201,676.11`, `8` ≥20% runners) and `WARMING` (`44t`, `29/15`, `+₹222,399.76`, strict `+₹93,627.26`, `3` runners) are profitable. `BREAKOUT` (`11t`, `4/7`, `-₹115,088.98`, `0` runners), `RANGE` (`52t`, `-₹51,133.11`, ex-best `-₹104,859.86`), `COMPRESSION` (`58t`, `-₹40,631.34`, **strict `-₹133,521.54`**), `UNCERTAIN` (`49t`, `-₹22,988.46`), and `EXHAUSTION` (`9t`, `-₹2,587.08`) bleed `-₹232,428.97`.
- **CE vs PE & Monthly Drift**: `CE` (`165t`, `57%W`, `+₹285,578.02`) drives all profit; `PE` (`174t`, `51%W`, `-₹18,967.47`) is negative. Monthly net decayed sharply: `2026-10` `+₹166,317.51` (`75t`, `57%W`) → `2026-11` `+₹308,967.12` (`140t`, `59%W`) → `2026-12` **`-₹208,674.08`** (`124t`, `46%W`).
- **Hold Duration & IST Window**: Short holds `<600s` (`179t`) lose **`-₹566,408.64`**, driven by `30–119s` (`35t`, `23%W`, `-₹368,638.62`), whereas `600–1799s` (`118t`, `62%W`, `+₹742,912.65`) and `≥1800s` (`42t`, `64%W`, `+₹90,106.54`) generate `+₹833,019.19`. By IST, `09:15–09:44` (`+₹294,352.14`) and `12:00–13:59` (`+₹260,754.90`) profit while `09:45–11:59` (`-₹109,100.87`) and `14:00–14:59` (`35t`, `-₹179,395.62`) bleed. *(Warning: gating on IST clock windows is high-overfit; fixes must target structural SL/regime mechanics.)*
- **Top 5 Winners vs Losers**: Top 5 winners (`+₹93,168.75`, `+₹87,784.29`, `+₹86,551.76`, `+₹85,031.80`, `+₹79,298.35`; total `+₹431,834.95`) occurred exclusively on just two days (`2026-11-17` and `2026-12-08`) via `COUNCIL PREM_TRAIL` / `COUNCIL TIME` (`308s–900s`). All 5 top losers (`-₹72,251.08`, `-₹39,679.89`, `-₹38,865.24`, `-₹38,627.77`, `-₹32,414.03`; total `-₹221,838.01`) were `COUNCIL SL` exits, 4 of them within `32s–81s`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `70` December paper trades (`10` active days), **`35` trades (50.0%)** reached `peak_pts > 0` before closing negative: **`16` hit `≥+5%`**, **`3` hit `≥+10%`**, and **`1` hit `≥+15%`** prior to reversing into losses. Furthermore, **`3` December sessions** saw closed daily equity turn positive before ending negative (e.g., `2026-12-23` hit a `+₹8,273.40` closed peak before finishing `-₹16,774.95`).

The `2026-12-28` session (`net_rs +₹1,448.02`) illustrates the exact failure mechanics:
- `25300PE` peaked `+12.80 pts (+10.4%)` yet exited via `COUNCIL BE_LOCK` for just `+₹221.98` (near-total giveback to fees).
- `25250PE` peaked `+6.00 pts (+5.9%)` without arming any lock, then reversed `-17.95 pts` into `COUNCIL SL` for **`-₹19,468.24`**.
- `25250CE` peaked `+55.65 pts (+40.5%)` and exited `LOCK` (`-10.1%` trail armed at `+18%`) for `+₹20,694.28`, barely covering the `25250PE` SL.

Because profit locks only arm at `+18%` (or scratch via `BE_LOCK`), trades stalling between `+5%` and `+15%` remain fully exposed to un-capped `COUNCIL SL` (`-₹19k` to `-₹72k`) or premature `FWD_TRAIL` stop-outs.

---

## 6. Audit of Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)

| Rule | All Δ ₹ (44d) | Early Δ ₹ (22d) | Later Δ ₹ (22d) | Later ExBest ₹ | Strict Δ ₹ (31d) | AvoidL / RefW (All) | Lost/Add ≥20% |
|---|---:|---:|---:|---:|---:|---|---|
| `trend_conflict` | +101,110.31 | +98,078.98 | **+3,031.33** | **-15,467.31** | +79,772.73 | 28 / 23 | 0 / 0 |
| `failed_thrust` | +28,819.34 | +23,247.98 | +5,571.36 | **-11,513.42** | +15,650.84 | 9 / 8 | 0 / 0 |
| `failed_followthrough` | -76,847.53 | -83,693.63 | +6,846.10 | -10,559.86 | -80,688.21 | 0 / 0 | 0 / 0 |
| `premium_refusal` | -29,208.53 | -29,208.53 | +0.00 | +0.00 | +0.00 | 0 / 2 | 0 / 0 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | 0 / 0 |
| `unconfirmed_recovery` | -94,701.31 | -73,503.35 | -21,197.96 | -36,611.36 | -24,764.91 | 30 / 36 | 0 / 0 |

**Audit Conclusion**: **None** of the six isolated entry rules rescued the later half without overfitting. Although `trend_conflict` and `failed_thrust` preserved all `22` `≥20%` runners (`0/0`) and held up under stress fills (`Stress Δ +124,105.88` and `+36,606.15`), **`trend_conflict` derived 97.0% of its gain from the early 22d** (`+98,078.98`) and collapsed in the later 22d (`+3,031.33` total; `13` avoided losses vs `14` refused winners; `-₹15,467.31` ExBest; `-₹4,680.15` CashPath). Similarly, `failed_thrust` added only `+₹573.46` direct P&L in the later 22d (`-₹11,513.42` ExBest later, `-₹4,170.02` ExBest strict). `failed_followthrough` suffered a `-₹73,688.15` CashPath penalty, and `unconfirmed_recovery` refused `36` winners (`-₹94,701.31`).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day)**: `conductor_cy` (`+₹5,924.68/d`) beats `conductor` (`+₹4,868.36/d`, `+₹1,056.32/d`, Pearson `r=0.382`), `futures_only` (`+₹3,091.18/d`, `+₹2,833.50/d`, `r=0.281`), and `random_entry` (`-₹3,867.07/d`, `+₹9,791.75/d`, `r=-0.189`). However, on **Strict whole (32d)**, `conductor_cy` falls to **`+₹2,867.01/d`**, trailing passive `futures_only` while incurring `-₹202,991.48` Max DD.
- **Clone Overlap (Jaccard)**: `conductor_rg` **96.3%** (`335/339 vs 344`), `conductor_four` **96.3%** (`335/339 vs 344`), `conductor_fl` **94.1%** (`334/339 vs 350`), `conductor_cxe` **89.1%** (`319/339 vs 338`), `conductor_c9s` **86.6%** (`316/339 vs 342`), `conductor_ts` **76.4%** (`331/339 vs 425`).
- **Overfitting Risk: `HIGH`**. Almost zero independent signal exists beyond `conductor_four`/`conductor_rg`, early-to-later decay exceeds `-₹26.2k/day`, ex-best-2 is deeply negative across all windows except early 22d, and `trend_conflict` already failed out-of-sample.

---

## 8. Ranked Concrete Improvement Proposals (If Retested at Pool Level)

1. **Cap `COUNCIL SL` at Hard-Stop Depth & Recalibrate/Disable `COUNCIL FWD_TRAIL` (Highest Priority)**
   - *Mechanism*: Enforce a strict `-10%` to `-12%` spread-aware premium stop cap on all regime entries so `COUNCIL SL` cannot average `-₹21,079.47/trade` (vs `-₹9.6k` on `STOP -10.1%`), and disable or widen `COUNCIL FWD_TRAIL` (`12.0%` win rate, `-₹432,419.65` across `75` trades) so early `<600s` volatility cannot trigger sub-breakeven exits.
   - *Benefit*: Directly targets the `-₹1,233,439.36` bleed (`30–119s` holds lose `-₹368,638.62` at `23%`W while `600–1799s` earn `+₹742,912.65` at `62%`W).
   - *Runner Risk & Realism*: Low-to-Moderate runner loss from hard `-10%` cap; must execute on `sweep` fills (no touch-fill optimism).

2. **Two-Stage Fee-Cleared Profit Ratchet (`+6.5%` → `+1.5%`, `+11%` → `+5%`)**
   - *Mechanism*: Replace the un-armed gap between `0%` and `+18%` with a mechanical MFE ratchet: at `+6.5%` MFE, move stop to `entry + 1.5%` (clearing fees/spread); at `+11%` MFE, trail at `+5%`, independent of clock time.
   - *Benefit*: Targets the `35/70` (`50%`) December peak-to-loss reversals (`16` reaching `≥+5%`, `3` `≥+10%`), preventing trades like Dec 28 `25250PE` (`+5.9%` peak → `-₹19,468.24` SL) and reducing green-to-red day flips (`3` in Dec).
   - *Runner Risk & Realism*: Moderate-to-High risk of shaking out `+20%` runners on pullbacks from `+6.5%`; must evaluate ratchet triggers on bid/sweep depth and verify `≥20%` runner retention `≥85%`.

3. **Structural Regime Gate Suppressing `BREAKOUT` & `COMPRESSION` (Instead of Clock Cutoffs)**
   - *Mechanism*: Rather than arbitrary IST time blocks (e.g., banning `14:00–14:59`), suppress entries in `BREAKOUT` (`11t`, `-₹115,088.98`, `0` runners) and `COMPRESSION` (`58t`, `-₹40,631.34` all / `-₹133,521.54` strict), restricting full-size admission to `DIRECTIONAL` and `WARMING` (`+₹484,192.62` combined).
   - *Benefit*: Removes `-₹155,720.32` (`-₹186,038.07` strict) of chop/false-breakout bleed and `~₹21k` in fees.
   - *Runner Risk & Realism*: Low on `BREAKOUT` (`0/22` runners), Moderate on `COMPRESSION` (`4/22` runners); requires full CashPath verification given `failed_followthrough`'s `-₹73.7k` CashPath failure.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`**. `conductor_cy` is a redundant `96.3%` clone of `conductor_rg`/`conductor_four` whose `c20_9y` leader swap adds negative out-of-sample drift (`-₹158.6k` later 23d, `-₹208.7k` Dec) and trails `futures_only` on strict whole-lot fills.

If the owner tests a repaired `cy` variant (with Proposals 1–3) instead of immediate retirement, enforce this **pre-registered OOS bar**:
- **Sample**: Minimum `25` consecutive unseen live/OOS sessions (`≥120` strict whole-lot trades) evaluated on **after-fee strict sweep fills** (zero touch-fill credit).
- **Pass Criteria**: (1) OOS mean net `≥ +₹4,500/day`, beating `futures_only` and outperforming `conductor_four`/`conductor_rg` by `≥ +₹1,500/day`; (2) OOS ex-best-2 net `> ₹0`; (3) Max DD `≤ -₹100,000`, median day `> ₹0`, and `≥20%` runner capture `≥ 80%` of baseline.
- **Kill Criteria (Immediate Permanent Retirement)**: Kill at `N ≥ 15` sessions (or immediately if breached) if OOS strict-sweep cumulative net `< -₹50,000`, Max DD breaches `-₹120,000`, ex-best-2 net `< -₹25,000`, or incremental daily net vs `conductor_four`/`conductor_rg` is `≤ ₹0`.
