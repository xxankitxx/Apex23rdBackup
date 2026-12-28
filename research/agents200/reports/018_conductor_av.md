<!-- Agent 018 | target=conductor_av | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:27:42 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` | Overfitting Risk: `HIGH`)**

`conductor_av` is a redundant, underperforming shadow subset of `conductor` (`-460.67/day` worse than parent, `0.810` daily correlation) whose 5-day anchored VWAP (`avwap`) leader filter lacks out-of-sample stability. All cumulative profitability came from the **Early 22 days (`+233,610.37`)**, while the **Later 23 days collapsed to `-35,264.18` net (`-6,945.25` gross; `-134,015.10` ex-best-2)** and **December lost `-85,862.45`**. Only `33.5%` (`74/221`) of fills have full `sweep/sweep` liquidity depth, `74.0%` (`+146,854.74`) of 45-day net P&L comes from just 2 outlier days, max drawdown (`-136,712.17`) exceeds the ₹1,00,000 daily reset capital, and Doc 207/210 found **no qualifying rule (`NONE`)**.

| Metric | Value (`conductor_av`) | Context / Benchmark |
|---|---:|---|
| 45d Net / Gross (after ₹62,528.06 fees) | `+198,346.19` / `+260,874.25` | Fees = `24.0%` of gross |
| 45d Avg/day / Med/day | `+4,407.69` / `+2,167.40` | vs `conductor` `-460.67/day` |
| Early 22d vs Later 23d Net | `+233,610.37` vs `-35,264.18` | Complete OOS collapse |
| Strict Whole-Day (32d) Net / Med | `+43,778.62` / `-251.96` | Ex-best-2: `-86,537.93` |
| Max Drawdown (45d / Later 23d) | `-136,712.17` | > ₹1,00,000 reset/day |
| Full `sweep/sweep` Fills | `74 / 221` (`33.5%`) | `147/221` rely on `touch` |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/conductor.py` (`AdaptiveConductor.admit`) and `apex/engine/avwap.py` (`levels`, `gap`, `band`, `stale`, lines 1–120), `conductor_av` mirrors the live `conductor` book (`policy tag avwap`) except that entries on the **designated leader** after regime admission are taken **only** when the 5-day anchored VWAP gap falls in the `"near"` band (`0 <= gap <= 40.0` pts):
- **Anchors & Side Mapping**: On 1-minute Nifty futures bars across up to `LOOK = 5` prior same-monthly-expiry sessions plus today's finished bars `[0, b)`, `levels()` computes the AVWAP from the highest high (`hi`, supportive reference for `PE`) and lowest low (`lo`, supportive reference for `CE`).
- **Gating Rule**: `gap = (px - ref) * (+1 if CE else -1)`. `"wrong"` (`gap < 0`) or `"far"` (`gap > 40.0`) refuses leader entry; non-leader triggers bypass this gate completely.
- **Unverified Prior Hypothesis & Study Contradiction**: `avwap.py` notes that while a 2-year historical option study favored `"near"` and lost on `"far"` in both halves, *"the recorded days say the opposite."* Doc 192 §9 (30 sessions, 12 Nov–24 Dec) flagged `conductor_av` as losing `32 of 66` trades (`6 of 14` losing days, avg `+2.50`, ex-best-2 `+0.19`) due to `BREAKOUT (-40%)`, while its few Leader trades won. Additionally, `stale()` invalidates readings when `< 5` same-expiry prior sessions exist (creating structural turnover gaps at monthly contract rollovers).

---

## 3. 45-Day Replay Stability

Excluding defective `2026-10-19` (`+1,841.21`, 4 closes; ₹1,00,000 daily reset, `account_after_fees`):

| Window | Days | Net ₹ | Gross ₹ | Fees ₹ | Avg/d ₹ | Med/d ₹ | G/R/I | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L, Loss%) | ≥20% | Sweep/Touch |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|
| All 45d | 45 | +198,346.19 | +260,874.25 | +62,528.06 | +4,407.69 | +2,167.40 | 23/21/1 | +51,491.45 | -136,712.17 | 221 (117/104, 47.1%) | 9 | 74/201 |
| Early 22d (≤20 Nov) | 22 | +233,610.37 | +267,819.50 | +34,209.13 | +10,618.65 | +4,142.21 | 13/9/0 | +93,820.79 | -46,234.08 | 118 (67/51, 43.2%) | 5 | 37/107 |
| Later 23d (≥23 Nov) | 23 | -35,264.18 | -6,945.25 | +28,318.93 | -1,533.23 | -503.91 | 10/12/1 | -134,015.10 | -136,712.17 | 103 (50/53, 51.5%) | 4 | 37/94 |
| 21–24 Dec | 4 | -60,632.58 | -55,048.50 | +5,584.08 | -15,158.15 | -10,401.56 | 1/3/0 | -65,396.25 | -65,900.16 | 21 (8/13, 61.9%) | 1 | 10/14 |
| Strict whole | 32 | +43,778.62 | +85,263.75 | +41,485.13 | +1,368.08 | -251.96 | 15/16/1 | -86,537.93 | -117,914.68 | 150 (73/77, 51.3%) | 7 | 56/134 |

- **Best / Worst Days**: Early `2026-10-27` (`+77,461.64`) / `2026-10-22` (`-27,551.74`); Later `2026-12-08` (`+69,393.10`) / `2026-12-22` (`-45,097.05`).
- **Outlier & Liquidity Fragility**: The top 2 days (`+77,461.64` + `+69,393.10` = `+146,854.74`) generate `74.0%` of 45d net. Under **Strict whole-day** replay, median day turns negative (`-251.96`), fees eat `48.7%` of gross (`+41,485.13 / +85,263.75`), and ex-best-2 is `-86,537.93`. Fill basis counts (`sweep/sweep: 74`, `sweep/touch: 42`, `touch/sweep: 51`, `touch/touch: 54`; `1` stale exit, `0` gap trades) confirm two-thirds of trades depend on optimistic `touch` fills.

---

## 4. Trade-Level Forensics

- **Exit Reasons (Catastrophic `COUNCIL FWD_TRAIL` & `COUNCIL SL` Bleed)**:
  - Winners cluster in `COUNCIL STALL_LOCK` (`32t, 100.0%W, +209,842.66`), `TARGET +20.2%/+20.1%` (`11t, 100.0%W, +199,654.35`), `COUNCIL BE_LOCK` (`15t, 93.3%W, +49,170.74`), and `TIME 30m` (`22t, 63.6%W, +43,333.89`).
  - **`COUNCIL FWD_TRAIL`** (`31t, 3.2%W, -266,313.20`, `-8,590.75/trade`, fees `+7,954.45`): `30` of `31` exits lost (`-290,695.57` excl. the single Dec 15 `+24,382.37` winner), acting as a destructive slow stop-out rather than a profit trail.
  - **`COUNCIL SL`** (`7t, 0.0%W, -106,918.17`, `-15,274.02/trade`): permits `-17%` to `-20%` losses, far worse than the `-10%` hard premium stops (`24t` across `-10.1%` to `-10.3%`, `0.0%W`, `-242,627.10`, `~-10,109/trade`). `COUNCIL STALL` adds `4t, 50.0%W, -988.17`.
- **Regimes**: Profitable in `DIRECTIONAL` (`73t, 40/33, +92,908.23`, ex-best `+26,871.81`, **Strict `-5,576.49`**), `UNCERTAIN` (`25t, 15/10, +86,836.16`, Strict `+62,770.17`), `WARMING` (`32t, 19/13, +46,984.91`, Strict `+12,195.69`), `COMPRESSION` (`39t, 18/21, +35,119.97`, Strict `+33,154.98`). Losing in `BREAKOUT` (`7t, 3/4, -45,577.82`, `0` `>=20%` runners, Strict `-38,583.76`), `EXHAUSTION` (`10t, 4/6, -16,556.41`, Strict `-17,395.06`), and `RANGE` (`29t, 14/15, -13,533.57`, Strict `-14,951.63`).
- **Side & Monthly Drift**: `CE` (`98t, 56%W, +203,058.77`) carries the book; `PE` (`123t, 50%W, -4,712.58`, or `-70,749.00` ex-Dec 8 `26150PE`) loses money. Monthly drift shows sharp decay: Oct (`56t, 52%W, +99,710.95`), Nov (`84t, 61%W, +184,497.69`), Dec (`81t, 46%W, -85,862.45`).
- **IST Time-of-Day & Hold Duration**: `09:15-09:44` (`50t, 58%W, +154,842.43`, `78.1%` of 45d net) and `12:00-13:59` (`53t, 60%W, +78,455.04`) contrast with `09:45-10:29` (`58t, 48%W, +174.96`), `10:30-11:59` (`40t, 40%W, -47,644.76`), and `14:00-14:59` (`20t, 60%W, +12,518.52`). Crucially, sub-2-minute holds bleed (`<30s`: `2t, -9,348.52`; `30-119s`: `22t, 27%W, -69,468.62`), while `120-599s` (`82t, 50%W, +4,412.25`), `600-1799s` (`78t, 58%W, +167,431.79`), and `>=1800s` (`37t, 65%W, +105,319.29`) drive all gains.
- **Top 5 Winners**: 12-08 `26150PE` 626s `COUNCIL TP` `+66,036.42`; 10-30 `22950CE` 2716.4s `BOOK +18%` `+31,569.41`; 10-23 `22450CE` 521.5s `TARGET +20.1%` `+24,481.04`; 12-15 `25950PE` 558s `COUNCIL FWD_TRAIL` `+24,382.37`; 11-20 `25450CE` 1071.2s `TARGET +20.3%` `+23,473.98`.
- **Top 5 Losers**: 12-08 `26050PE` 17.8s `STOP -10.4%` `-22,355.52`; 11-02 `23300CE` 1123s `COUNCIL SL` `-19,629.90`; 12-15 `25800CE` 209s `COUNCIL SL` `-17,756.39`; 11-02 `23300CE` 389s `COUNCIL SL` `-17,571.02`; 10-23 `22550PE` 406.1s `STOP -10.1%` `-16,942.77`.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `69` live paper trades over `15` active December days (`data/paper/2026-12-*.json`), **`31` trades (`44.9%`) had `peak_pts > 0` before closing negative**, including **`11` reaching `>= +5%`**, **`3` reaching `>= +10%`**, and **`1` reaching `>= +15%`**. Closed daily balance reversed from `>0` to `<0` on **`2` days**: `2026-12-22` (closed peak `+19,292.00` -> `-20,023.25` gross) and `2026-12-23` (closed peak `+8,273.40` -> `-16,774.95` net).

On `2026-12-28` (`3` trades, close/peak `+1,448.02` `net_rs`), trade #2 (`10:02:01->10:14:55`, `25250PE`, `101.32->81.60`) exemplifies the structural trap: it reached **`+6.00 pts (+5.9%)`** peak, failed to arm `LOCK` (which only arms at `+18%`, as seen in trade #3's `+40.5%` winner locking at `+18%`), bypassed breakeven protection, and crashed to `-17.95 pts` for **`-19,468.24`** via `COUNCIL SL` (`-19.5%` loss). Meanwhile, `25300PE` (`09:21:00`) peaked `+12.80 pts (+10.4%)` and escaped with just `+221.98` via `COUNCIL BE_LOCK`. The `+5%` to `+17.9%` dead zone combined with uncapped `COUNCIL SL` / `FWD_TRAIL` converts green trades into oversized red exits. Note also the material divergence between paper P&L (e.g., Dec 21 `+49,796.50`, Dec 22 `-20,023.25`) and deterministic 45d replay (Dec 22 `-45,097.05`).

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Doc 207/209 tested 6 entry filters across 44d (`+186,181.47` base; Early 22d `+233,610.37`; Later 22d `-47,428.90`; Strict 31d `+31,613.90`):
- **`trend_conflict`**: Only rule improving all four slices — `all` (`+38,590.98`, Stress Δ `+54,248.95`, ExBest `+20,092.34`), `early` (`+27,835.41`, Stress Δ `+34,509.55`), `later` (`+10,755.57`, Stress Δ `+19,739.40`), and `strict` (`+42,899.17`, Stress Δ `+52,509.40`), with `0/0` `>=20%` runners lost (`AvoidedL/RefusedW`: `20/15` all, `11/8` later). Notably, `Stress Δ > Δ` proves it does **not** rely on `touch` fills. Yet Doc 207/210 rejected it (`NONE`) because Later 22d remained negative (`-36,673.33`), Later `CashPath` was `-4,013.76`, and Later `ExBest` was `-7,743.07`.
- **`failed_followthrough`**: `+18,232.53` (`all`), `+15,739.41` (`early`), `+2,493.12` (`later`), `0/0` runners lost, **but `AvoidedL/RefusedW = 0/0`** (`Direct` `-2,053.27` vs `CashPath` `+20,285.80`) and **`strict` collapsed `-14,872.05`** (`ExBest -26,600.82`). Pure capital-path artifact.
- **Rejected outright**: `failed_thrust` (`-16,175.78` all, `-9,704.45` later, destroys `1` `>=20%` runner), `premium_refusal` (`-36,812.95` all, `0/2` AvoidedL/RefusedW), `spread_toll` (`+0.00`, 0 triggers), and `unconfirmed_recovery` (`-87,018.80` all, `-21,127.52` later, refutes the unverified 2-bar recovery intuition by refusing `24` winners vs `23` losers).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Controls (45d avg/day)**: `conductor_av` (`+4,407.69`) **underperforms parent `conductor` (`+4,868.36`) by `-460.67/day`**, beating only `futures_only` (`+3,091.18`, `+1,316.51/day`) and `random_entry` (`-3,867.07`, `+8,274.76/day`). Daily Pearson correlations: **`0.810` vs `conductor`**, `0.601` vs `futures_only`, `-0.315` vs `random_entry`.
- **Clone Overlap**: Exact `(day, int_sec, key)` Jaccard overlaps `>=25%` show `184–189` of `conductor_av`'s `221` trades (`83%–86%`) are identical to the `conductor` family: `conductor_alpha` `54.3%` (`184/221 vs 302`), `conductor_rg` `50.3%` (`189/221 vs 344`), `conductor_four` `50.3%` (`189/221 vs 344`), `conductor_cy` `50.1%` (`187/221 vs 339`), `conductor_cxe` `49.5%` (`185/221 vs 338`), `conductor_fl` `49.1%` (`188/221 vs 350`).
- **Overfitting Risk (`HIGH`)**: The `BAND = 40.0` AVWAP threshold contradicts recorded data (`avwap.py`), underperforms parent `conductor`, collapses post-Nov 20, and relies on 2 outlier days and `touch` fills. Adding arbitrary `10:30–11:59` clock walls (`-47,644.76`), `PE` bans (`-4,712.58`), or regime label blacklists (`BREAKOUT`/`RANGE`) on a 221-trade sample would be pure hindsight overfitting.

---

## 8. Ranked Concrete Improvement Proposals

*(All proposals are mechanical/structural; none use arbitrary clock cutoffs or regime-name cherry-picking.)*

1. **Cap `COUNCIL SL`/`FWD_TRAIL` Loss Excursion & Add `+8%` Intermediate Profit Ratchet**
   - *Mechanism*: Enforce the `-10%` hard premium stop strictly above `COUNCIL SL` and `COUNCIL FWD_TRAIL` (eliminating `-17%` to `-20%` overrides like Dec 28's `-19,468.24`), redesign or disable `COUNCIL FWD_TRAIL` when unrealized gain `< +5%` (`30/31` losses, `-290.7k`), and arm a `BE_LOCK` floor (`+1%` above entry, covering fees) once MFE reaches `+8%` (closing the `+5%` to `+17.9%` dead zone before `+18%` `LOCK`).
   - *Expected Benefit*: Attacks `-373,231.37` in `FWD_TRAIL`/`COUNCIL SL` losses and the `11` Dec `>=+5%` peak-to-loss reversals.
   - *Runner-Destruction Risk*: **Low** — `>=+8%` -> `+1%` leaves ample breathing room (`LOCK` at `+18%` on Dec 28 survived `-4.8%` initial heat before `+40.5%`), preserving the `9` `>=20%` runners.
   - *Execution/Fee Realism*: Must be validated under strict `sweep/sweep` fills so `+1%` ratchets do not slip negative on thin spreads.

2. **Ablate Leader-AVWAP Against Parent `conductor` & Deploy `trend_conflict` Gate**
   - *Mechanism*: Run an exact paired ablation (`conductor` vs `conductor_av`, both with `trend_conflict` active) to verify whether removing the `-460.67/day` AVWAP leader gate improves risk-adjusted returns, while retaining `trend_conflict` (which yielded `+54,248.95` Stress Δ across 44d and `+19,739.40` Stress Δ in Later 22d with `0/0` runners lost). Also audit `avwap.py`'s `stale()` expiry-rollover drop (`n_prior < 5`).
   - *Expected Benefit*: Eliminates `20` avoided losers (`-78,817.14` `<120s` stop-out cluster) and removes negative-alpha leader filtering if `conductor` dominates.
   - *Runner-Destruction Risk*: **Low** (`0/0` `>=20%` runners lost in Doc 207/209).
   - *Execution/Fee Realism*: Saves ~35 round-trip fee charges (~₹9,800) and performs *better* under `sweep` stress than baseline.

3. **Structural Volatility-Extension Guard (Replacing Regime Label Filters)**
   - *Mechanism*: Instead of blocking `BREAKOUT`/`EXHAUSTION` labels, gate entries when preceding N-bar 1-min spot expansion exceeds an ATR-normalized extension multiple or option spread widens beyond sweep tolerance, preventing chasing late-spike premiums (e.g., Dec 8 `26050PE` `-22,355.52` in `17.8s`).
   - *Expected Benefit*: Targets the `-78,817.14` `<120s` bleed and `-45,577.82` `BREAKOUT` losses structurally across both `CE` and `PE`.
   - *Runner-Destruction Risk*: **Moderate** — genuine `>=20%` runners begin in directional/compression bursts; any threshold must keep `Lost >=20% = 0`.
   - *Execution/Fee Realism*: Directly cuts `touch`-vs-`sweep` slippage on fast impulse bars.

4. **Reconcile Live Paper vs Replay State & Mandate `sweep/sweep` Promotion Basis**
   - *Mechanism*: Audit why Dec paper logs diverge from deterministic replay (e.g., Dec 22 `-20,023.25` vs `-45,097.05`), and evaluate all future shadow changes strictly on `sweep/sweep` fills.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`**. `conductor_av` adds negative value relative to `conductor` (`-460.67/day`), suffers catastrophic out-of-sample decay (`-35,264.18` Later 23d; `-85,862.45` Dec), and depends on `touch` fills and 2 outlier days. Do **not** fund or prioritize `conductor_av` standalone; fix the shared `COUNCIL FWD_TRAIL` / `COUNCIL SL` exit bugs and `trend_conflict` at the parent `conductor` level.

**Pre-Registered OOS Acceptance Bar (only if retained in shadow after Proposals 1–2):**
- **Sample Size**: Minimum **`40` consecutive unseen trading days** (and `>= 120` closed trades) across at least one full monthly expiry cycle.
- **Primary Metrics (`sweep/sweep` after-fee basis)**:
  1. Net P&L `> +₹2,500/day` **and** beats parent `conductor` (with identical exit fixes) by **`>= +₹500/day`**.
  2. Ex-best-2-days net P&L **`> 0`** (no single-day lottery dependence).
  3. Max drawdown **`< ₹60,000`** (`60%` of daily ₹1,00,000 reset capital) and `>=20%` runner retention `>= 90%` of `conductor`.
- **Kill Criteria (Immediate Retirement)**: Fails if cumulative OOS net `< 0` at 25 days, underperforms `conductor` over 40 days, `Ex-best-2 < -₹25,000`, or `>=+5%` peak-to-loss reversals exceed `20%` of trades.
