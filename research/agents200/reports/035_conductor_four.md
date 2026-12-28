<!-- Agent 035 | target=conductor_four | kind=original_book | cluster=02_conductor_and_summit | verdict=TRACK_ONLY | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:04 IST -->

# Independent Research Audit — Agent #035: `conductor_four`

## 1. Executive Verdict & Key Metrics Table

**Verdict: `TRACK_ONLY` (Confidence: `HIGH` | Overfitting Risk: `HIGH`)**

`conductor_four` should **not** receive live capital or be mutated in place. In `apex/engine/conductor.py`, `"four"` is explicitly defined as the frozen pre-15-Dec live baseline (`REGIME_SHADOW["four"] = {}`), and in the 45-day replay it is a **100.0% exact-entry clone of `conductor_rg` (344/344)**. While its 45-day headline net looks positive (`+306,272.40`), that result is an illusion driven by early-sample concentration (`2026-11-17` alone made `+212,308.72`) and touch-assisted fills (`60.5%` of trades use at least one `touch` leg). Excluding the best two days, 45-day net flips to **`-39,304.55`**, median daily P&L is **`-3,484.06`**, and the Later 23d sample collapses to **`-146,234.13`** with a **`-245,019.26`** maximum drawdown on ₹1,00,000 daily reset capital.

| Metric (45d Non-Defect Replay, `account_after_fees`) | Value |
|---|---:|
| Net P&L / Gross P&L / Fees | `+306,272.40` / `+412,165.00` / `+105,892.60` (25.7% fee drag) |
| Avg / Median Daily Net | `+6,806.05` / `-3,484.06` |
| Green / Red / Idle Days | `18 / 26 / 1` (40.0% green) |
| Ex-Best-2 Days Net | **`-39,304.55`** |
| Max Drawdown | **`-245,019.26`** |
| Closes (W / L / F, Loss%) | `344 (182 / 162 / 0, 47.1%)` |
| `≥20%` Runners | `23` (`6.7%` of closes) |
| Fill Realism (`sweep/sweep` vs any `touch`) | `136` (`39.5%`) full sweep / `208` (`60.5%`) with `touch` (`278` touch legs) |
| Early 22d vs Later 23d Net | `+452,506.53` (`+20,568.48/d`) vs **`-146,234.13`** (`-6,358.01/d`) |
| Strict Whole-Day (32d) Net / Ex-Best-2 | `+82,617.82` / **`-177,233.25`** |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/conductor.py` (`REGIME_SHADOW` at lines 1458–1461 and `shadow_kw` at lines 1470–1474), `"four"` passes an empty override dict `{}` into `regime_admit(...)` with the live pool's default four-book regime routing and leader admission, **without** Summit's extra `summit.refuse` filters or Summit's 14:00 `+3%` exit (`Conductor._own_exit`). Its architectural role is strictly as a **historical regime reference** for the account as it traded up to 15 Dec.

- **Unverified prior hypothesis check**: The dossier cites testing pending-signal index levels and gross-to-net sign flips on repeated-level trades (noting risk of friction-only losses overstating directional failure). However, in the Later 23d OOS window, **gross P&L itself is `-98,754.50`** before `+47,479.63` in fees, proving that post-Nov failure is **directional and structural**, not merely fee drag.

---

## 3. 45-Day Replay Stability

| Window | Days | Net ₹ | Gross ₹ | Fees ₹ | Avg/d ₹ | Med/d ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Loss% | `≥20%` |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| All 45d | 45 | +306,272.40 | +412,165.00 | +105,892.60 | +6,806.05 | -3,484.06 | 18/26/1 | -39,304.55 | -245,019.26 | 47.1% | 23 |
| Early 22d (≤20 Nov) | 22 | +452,506.53 | +510,919.50 | +58,412.97 | +20,568.48 | +4,227.51 | 11/11/0 | +106,929.58 | -69,912.67 | 41.0% | 12 |
| Later 23d (≥23 Nov) | 23 | -146,234.13 | -98,754.50 | +47,479.63 | -6,358.01 | -9,314.75 | 7/15/1 | -223,175.10 | -245,019.26 | 54.0% | 11 |
| 21–24 Dec | 4 | -101,150.79 | -95,478.50 | +5,672.29 | -25,287.70 | -18,108.26 | 0/4/0 | -83,814.09 | -101,150.79 | 66.7% | 1 |
| Strict whole | 32 | +82,617.82 | +151,934.25 | +69,316.43 | +2,581.81 | -7,889.78 | 11/20/1 | -177,233.25 | -224,489.40 | 50.9% | 17 |

*Note: Defective 19 Oct (`+188,675.32`, 14 closes) is properly excluded. 1 stale exit, 0 gap trades.*

1. **Severe Regime/OOS Decay**: Early 22d earned `+20,568.48/day` (`+106,929.58` ex-best-2); Later 23d lost `-6,358.01/day` (`-223,175.10` ex-best-2), accelerating to `-25,287.70/day` across 21–24 Dec (`0/4` green days).
2. **Whole-Lot & Slippage Sensitivity**: Strict whole-day sizing strips 73% of 45d net (`+306.3k` → `+82.6k`) and pushes ex-best-2 to `-177.2k`. Fill counts (`sweep/sweep: 136`, `sweep/touch: 71`, `touch/sweep: 67`, `touch/touch: 70`) reveal heavy reliance on optimistic `touch` fills (`278` touch legs across `208` trades).

---

## 4. Trade-Level Forensics

- **Exit Reasons (Top 12 covering 274/344 trades)**: Losses are overwhelmingly concentrated in two exits:
  - `COUNCIL SL` (`36` trades, `0.0%` win): **`-767,601.16`** (avg `-21,322.25/trade`, fees `+12,141.91`).
  - `COUNCIL FWD_TRAIL` (`68` trades, **`13.2%` win**): **`-368,423.63`** (avg `-5,417.99/trade`, fees `+19,061.63`). A trailing exit winning only 13.2% of the time is functionally acting as a premature stop-out in choppy tape.
  - Hard `-10.1%` stops (`11` trades, `0%` win) add `-110,181.46`.
  - Profits come from `COUNCIL TP` (`7` trades, `+460,316.35`), `COUNCIL TIME` (`8` trades, `+311,612.27`), `COUNCIL STALL_LOCK` (`47` trades, `+293,427.93`), `COUNCIL BE_LOCK` (`45` trades, `+154,333.84`), and `TARGET +20.1/20.2%` (`10` trades, `+176,611.15`).
- **Regimes (`results_shadow_regimes.csv`, 338 trades / `+291,425.50`)**: Edge lives solely in `WARMING` (`+230,415.09`, Ex-best `+116,872.16`, Strict `+96,874.26`) and `DIRECTIONAL` (`+198,529.52`, Ex-best `+5,571.43`, Strict `+129,701.75`). `BREAKOUT` (`11` trades, `4/7` W/L) is toxic (**`-117,416.73`**, **0** `≥20%` runners, Strict `-49,001.62`), matching Doc 192 §9 (`Breakout -26%`). `UNCERTAIN` loses `-43,814.97` (`Ex-best -86,172.01`), while `COMPRESSION` (`+13,495.21` raw, `-83,089.06` ex-best, **`-123,125.82` strict**) and `RANGE` (`+14,943.31` raw, `-43,919.71` ex-best) fail robustness checks.
- **CE vs PE & Monthly Drift**: `CE` (`167t`, `57%W`, **`+305,924.51`**) generates 99.9% of net profit; `PE` (`177t`, `49%W`, **`+347.89`**) is pure fee churn. Monthly P&L degrades sharply: Oct `+182,217.01` (`77t`, `56%W`), Nov `+338,047.07` (`141t`, `60%W`), **Dec `-213,991.68` (`126t`, `43%W`)**.
- **IST Time-of-Day & Hold Duration**: Gains cluster in `09:15–09:44` (`+312,861.34`, `63%W`) and `12:00–13:59` (`+313,636.54`, `58%W`), while `09:45–10:29` (`-42,603.54`), `10:30–11:59` (`-110,605.17`), and `14:00–14:59` (`-167,016.77`) bleed. *Caution*: Blocking arbitrary IST windows is high-overfit data-mining; structural entry/exit filters must be preferred over clock walls. By hold time, `30–119s` (`36t`, `22%W`, **`-377,607.47`**) and `120–599s` (`142t`, `52%W`, `-108,310.54`) lose heavily to fast reversals, whereas `600–1799s` (`130t`, `59%W`, `+706,073.63`) and `≥1800s` (`32t`, `62%W`, `+81,075.06`) capture trend continuation.
- **Top 5 Winners / Losers**: Winners (`+75.0k` to `+92.9k`) are `270s–900s` `COUNCIL TP`/`TIME` exits; top losers (`-29.6k` to `-68.2k`) include instant `32s`–`81s` `COUNCIL SL` blowups (`2026-10-27 22750PE` 32s `-44,414.85`, `2026-10-27 22700CE` 75s `-44,707.90`, `2026-12-01 25900PE` 81s `-36,730.29`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across 8 active Dec paper days (`50` trades; note `16–22 Dec` logged gross `pnl_rs` while `23–28 Dec` logged `net_rs`), **`27` of `50` trades (`54.0%`) went positive (`peak_pts > 0`) before closing negative**, including **`11` trades at `≥+5%`**, **`2` at `≥+10%`**, and **`1` at `≥+15%`**. On `2026-12-23`, closed daily P&L peaked at `+8,273.40` before closing `-16,774.95`.

The `2026-12-28` session (`+1,448.02` net) illustrates the exact failure mechanism:
1. `09:21:00` `25300PE` reached `+12.80 pts (+10.4%)` yet exited via `COUNCIL BE_LOCK` for **`+221.98`** net—effectively zero after fees.
2. `10:02:01` `25250PE` reached `+6.00 pts (+5.9%)`—insufficient to arm the `+18%` `LOCK`—then reversed `-17.95 pts` into `COUNCIL SL` for **`-19,468.24`**.
3. `10:19:47` `25250CE` surged `+55.65 pts (+40.5%)` and locked **`+20,694.28`** (`LOCK` armed at `+18%`, trailed 10.1% from `192.30` to `172.90`).

A single `+5.9%` peak-to-SL reversal erased `94%` of a `+40.5%` runner because there is an unprotected dead zone between `+5%` and the `+18%` lock arming threshold.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Only **two of six** rules improved both Early (`22d`) and Later (`22d`) halves without destroying `≥20%` runners:

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Stress Δ ₹ | Lost/Add `≥20%` | AvoidedL / RefusedW | ExBest ₹ (All / Later) |
|---|---:|---:|---:|---:|---:|---|---|---:|
| **`trend_conflict`** | **`+109,242.80`** | `+85,728.60` | `+23,514.20` | `+83,335.31` | `+133,588.19` | **`0 / 0`** | `31 / 22` | `+89,421.94` / `+5,015.56` |
| **`failed_thrust`** | **`+65,564.21`** | `+33,937.12` | `+31,627.09` | `+44,864.69` | `+73,672.19` | **`0 / 0`** | `12 / 6` | `+45,743.35` / `+14,542.31` |
| `failed_followthrough` | `-78,133.85` | `-71,387.75` | `-6,746.10` | `-86,595.64` | `-77,255.76` | `0 / 0` | `0 / 0` | `-94,548.96` / `-23,161.21` |
| `unconfirmed_recovery` | `-110,096.91` | `-80,160.30` | `-29,936.61` | `-28,274.94` | `-74,127.23` | `1 / 0` | `31 / 37` | `-137,345.02` / `-45,350.01` |
| `premium_refusal` | `-29,208.53` | `-29,208.53` | `+0.00` | `+0.00` | `-27,653.24` | `0 / 0` | `0 / 2` | `-29,208.53` / `+0.00` |
| `spread_toll` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `0 / 0` | `0 / 0` | `+0.00` / `+0.00` |

- `trend_conflict` and `failed_thrust` are both robust under stress (`+133.6k` and `+73.7k`) and strict whole-day (`+83.3k` and `+44.9k`) with **zero** `≥20%` runners lost. However, note that `trend_conflict`'s Later-22d `ExBest` gain shrinks to `+5,015.56` (`CashPath -3,579.73`), and even with it applied, Later 22d remains `-137,566.83`. Neither rule alone rescues the post-Nov breakdown.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks**: `conductor_four` (`+6,806.05/d`, `account_after_fees`) beats `conductor` (`+4,868.36/d`, `r=0.428`) by `+1,937.69/d`, `futures_only` (`+3,091.18/d`, `r=0.298`) by `+3,714.87/d`, and `random_entry` (`-3,867.07/d`, `r=-0.145`) by `+10,673.12/d` on mean—**but fails on median (`-3,484.06/d`) and ex-best-2 (`-39,304.55`)**.
- **Clone Overlap**: `conductor_four` is a **100.0% clone of `conductor_rg` (344/344)** and shares massive overlap with `conductor_fl` (97.7%, 343/344 vs 350; offline `account_sim` omits `fl` switches), `conductor_cy` (96.3%), `conductor_cxe` (88.4%), `conductor_c9s` (84.4%), and `conductor_ts` (77.6%).
- **Overfitting Risk: `HIGH`**. Post-hoc splitting by IST clock or discarding PE/December without structural hypotheses would severely overfit; even the `WARMING`/`DIRECTIONAL` regime advantage (`11` `BREAKOUT` trades) has small-N instability.

---

## 8. Ranked Concrete Improvement Proposals (For a Separate Test Branch)

1. **Apply Structural Entry Gates (`trend_conflict` + `failed_thrust`) & Block `BREAKOUT` Entries**
   - *Mechanism*: Enforce `trend_conflict` and `failed_thrust` admission gates while suppressing entries tagged `BREAKOUT` (`regime_admit` / `results_shadow_regimes`).
   - *Expected Benefit*: `trend_conflict` (`+109.2k`) + `failed_thrust` (`+65.6k`) eliminate 43 losing entries across both halves (`+133.6k` / `+73.7k` under stress); blocking `BREAKOUT` removes `-117.4k` (`4/7` W/L) in failed momentum chases.
   - *Runner Risk*: **Low** — `0/0` `≥20%` runners lost on both isolated rules and `0` `≥20%` runners ever occurred in `BREAKOUT`.
   - *Execution/Fee Realism*: Pure entry refusal saves ~₹300/trade in fees and eliminates sweep/touch entry slippage on refused trades (watch overlap between `trend_conflict` and `failed_thrust` before stacking gains).

2. **Re-architect `COUNCIL FWD_TRAIL` (13.2% Win Rate, `-368.4k`) & Close the `+5%`–`+18%` Peak-Reversal Dead Zone**
   - *Mechanism*: Replace immediate negative-territory trailing in `COUNCIL FWD_TRAIL` with a two-stage mechanical ratchet: (a) keep initial stop at structural SL so normal 30–120s noise is not clipped at `-5.4k` avg unless invalidated, and (b) arm a fee-covering `BE_PLUS` floor (`+1.5%` to `+2.0%` net of ~0.6% round-trip friction) once unrealized peak reaches `+6.0%` to `+8.0%`, bridging the gap before `+18%` `LOCK`.
   - *Expected Benefit*: Directly targets the `27/50` (`54%`) Dec peak-to-loss reversals (especially the `11` trades peaking `≥+5%` like `25250PE`'s `+5.9%` → `-19.5k` collapse) and `BE_LOCK` trades netting only `+222` on `+10.4%` peaks.
   - *Runner Risk*: **Moderate** — tightening a stop to `+1.5%` after a `+6–8%` spike can shake out pullbacks on eventual `+20–40%` winners (`25250CE` had `-6.60 pts` worst excursion). Must test `+6%`/`+8%`/`+10%` arming thresholds on strict whole-lot fills.
   - *Execution/Fee Realism*: Requires `sweep`-tier exit simulation (not `touch`) because post-spike reversals suffer widened bid-ask spreads.

3. **Mitigate `COUNCIL SL` Fast Whipsaws (`30–119s`, `-377.6k`) & `PE`-Side Structural Asymmetry (`+347.89` Net)**
   - *Mechanism*: Audit why `36` `COUNCIL SL` trades average `-21,322.25` (with `32s–81s` blowups reaching `-44.7k` to `-68.2k`, double the `-10%` hard-stop loss of `-9.4k` to `-10.5k`) and tighten `COUNCIL SL` max-risk cap + require higher `PE` thrust confirmation (via `failed_thrust` / delta-velocity gate) rather than banning `PE` outright.
   - *Expected Benefit*: Capping `COUNCIL SL` tail losses toward `-10%` hard-stop levels (`~-10k/trade` vs `-21.3k/trade`) directly attacks the `-767.6k` `COUNCIL SL` sinkhole.
   - *Runner Risk*: **Low-to-Moderate** — capping runaway SL losses rarely harms winners, though tighter initial stops can clip volatile openings (`32s–81s`).
   - *Execution/Fee Realism*: Must be evaluated on `sweep/sweep` fills and `strict` whole-lot sizing, as fast `30–119s` exits experience the worst slippage.

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

- **Recommendation**: **`TRACK_ONLY`** for `conductor_four` itself (zero live capital; redundant 100% clone of `conductor_rg`, keep only if needed as historical pre-Summit reference). Promote Proposals 1–3 only inside a separate candidate variant (`conductor_four_v2`).
- **Pre-Registered OOS Acceptance Bar** (no tuning during evaluation):
  - **Sample Size**: `≥ 30` strict whole-lot live/paper sessions (`≥ 150` closed trades) post-registration, evaluated exclusively on `account_after_fees` with `sweep`-realistic exit pricing (not `touch`).
  - **Primary Metric & Hurdle**:
    1. Positive **Ex-Best-2 Net P&L > ₹0** (must not depend on 1–2 outlier days).
    2. **Avg/day > `+₹5,000`** AND **Median/day > `₹0`**.
    3. **Max Drawdown ≤ `50%` of cumulative OOS net** (and `< ₹100,000` on ₹1,00,000 daily reset).
    4. **Peak-to-Loss Reversal Rate** on `≥+5%` peak trades reduced from `11/50` (`22%`) to `< 10%`, while preserving `≥ 85%` of baseline `≥20%` runner count.
  - **Kill Criteria (Immediate Retirement)**: Retire the variant permanently if after `20` OOS sessions cumulative net is `< -₹50,000`, Ex-Best-2 is `< -₹25,000`, or `≥20%` runner capture drops `> 25%` relative to `conductor_rg`.
