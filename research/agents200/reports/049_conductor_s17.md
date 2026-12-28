<!-- Agent 049 | target=conductor_s17 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:31:51 IST -->

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: HIGH · Overfitting Risk: HIGH).**  
`conductor_s17` is a hindsight-mined shadow variant (`98.8%` Jaccard clone of `trial_summit` and `trial_plan_pressure`) whose apparent 45-day edge (`+₹1,264,846.62`) is overwhelmingly concentrated in its in-sample calibration period (21 Oct–20 Nov) and two outlier days (`39.0%` of total net P&L). Once out-of-sample arrives (`21–24 Dec`), performance collapses to **`-₹64,986.30` (`0/4` green days, `64.3%` loss rate, `0` ≥20% runners)**, corroborated by December live paper (`-₹39,803.30` across 6 days, `13/24` peak-to-loss reversals) and Doc 192's prior retirement tag (`Retire: safe now`). All 6 isolated entry-rule rescues in Doc 207/209 failed (`no candidate qualified`).

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (OOS) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (`account_after_fees`)** | **+₹1,264,846.62** | **+₹976,924.97** | **+₹287,921.65** | **-₹64,986.30** | **+₹675,057.96** |
| **Gross P&L / Fees** | +₹1,351,567.75 / +₹86,721.13 | +₹1,025,121.50 / +₹48,196.53 | +₹326,446.25 / +₹38,524.60 | -₹61,610.25 / +₹3,376.05 | +₹727,775.75 / +₹52,717.79 |
| **Avg / Median Daily ₹** | +₹28,107.70 / +₹12,248.16 | +₹44,405.68 / +₹16,965.34 | +₹12,518.33 / **+₹280.65** | -₹16,246.58 / -₹11,642.26 | +₹21,095.56 / **+₹691.53** |
| **G / R / Idle Days** | 29 / 15 / 1 | 17 / 5 / 0 | 12 / 10 / 1 | **0 / 4 / 0** | 18 / 13 / 1 |
| **Ex-Best-2 Days ₹** | +₹771,296.54 | +₹483,374.89 | +₹102,610.89 | -₹54,908.18 | +₹261,404.98 |
| **Max Drawdown ₹** | -₹96,610.59 | -₹49,143.17 | -₹96,610.59 | -₹64,986.30 | -₹84,773.37 |
| **Closes (W/L, Loss%)** | 247 (152/95, 38.5%) | 131 (90/41, 31.3%) | 116 (62/54, 46.6%) | 14 (5/9, **64.3%**) | 158 (89/69, 43.7%) |
| **≥20% Runners** | 24 (9.7%) | 13 (9.9%) | 11 (9.5%) | **0 (0.0%)** | 17 (10.8%) |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/summit.py` (`rules_for`, `exit_rules_for`, `POLICIES["s17"]`), `conductor_s17` is a five-book adaptive account combining `ts_c20_9y` (Leader), `spot_orb45` (Opening range), `apex_edge` (Pullback), `noise_brk` (Breakout), and `spot_pb45` (filler, active only for `60 min` after a losing Leader trade on that side). Under `conductor.regime_admit`, `s17` enforces the 14 `SUMMIT_RULES`:
- **Alpha 6**: `filler` (`60m` window), `rest_all` (`30m` account-wide freeze after 2 consecutive same-family losses), `rest_lead` (`60m` Leader side rest), `iv_line` (Leader IV < `15%`, though disabled when switched in `SUMMIT_RULES_OFF`), `rest_any` (`45m` Leader side rest after any book's loss), `or_open`.
- **Summit +8**: `crowd_won` (`60m` rest if ≥10 of 115 frozen `CROWD_BOOKS` traded and ≥2/3 won), `crowd_lost` (`15m` rest if ≥22 lost), `quiet_start`, `jump` (`9`/`27 pts` in `60s`), `cheaper`, `against` (`25 pts`), `late_put` (post-`14:00`), `high_call` (`pos ≥ 0.9`).
- **Exit rule**: `late_take` (`+3%` from minute 5 on entries ≥`14:00`).

**Crucial distinction**: `s17` freezes the live 17 Dec configuration as a shadow control, intentionally **omitting** the two 17 Dec evening additions given to `conductor_summit`: `rest_brk` (`60m` Breakout rest after a `noise_brk` loss) and universal level-rejection (`SUMMIT_LEVEL_ALL_FROM` in `conductor._summit_admit`). Crucially, `summit.py` explicitly notes that all `SUMMIT_RULES` were chosen in hindsight on the 36 taped days `21 Oct–11 Dec 2026`. Prior unverified hypothesis (comparing repeat failed noise breaks vs new extremes before re-entry) remains untested/unqualified (`Doc 207/210: NONE`).

---

## 3. 45-Day Replay Stability & Execution Realism

- **In-sample vs OOS collapse**: Early 22d generated **`+₹976,924.97` (77.2% of 45d net)** at `+₹44,405.68/day`. Later 23d fell **-71.8%** to `+₹12,518.33/day`, while **median daily P&L imploded -98.3% from `+₹16,965.34` to `+₹280.65`** (loss rate jumped from `31.3%` to `46.6%`). Over the strictly OOS `21–24 Dec` window, `s17` lost `-₹64,986.30` with zero green days (`0/4`), a `64.3%` loss rate, and zero `≥20%` runners.
- **Outlier & Strict whole-day fragility**: Removing the top 2 days (`2026-11-17` at `+₹317,158.88` + second-best) strips **`₹493,550.08` (39.0%)** of 45d net; in Later 23d, ex-best-2 leaves just `+₹102,610.89` (`+₹4,886/day` across 21 days). Strict whole-day (32d) halves total net to `+₹675,057.96` with a near-flat **`+₹691.53` median/day** and `61.3%` of net from its best 2 days (`Ex-best-2: +₹261,404.98`). Max DD (`-₹96,610.59`) nearly wipes out the ₹1,00,000 daily reset capital.
- **Fees & Fill-Basis Realism**: Total fees (`+₹86,721.13`) consumed `6.4%` of 45d gross (`+₹1,351,567.75`), but in December fees (`+₹28,858.85`) consumed **`27.0%`** of gross (`+₹106,814.50`). Execution reliability is weak: across `247` trades (`0` stale, `0` gap), only **`94/247` (38.1%)** are pure `sweep/sweep`; **`153/247` (61.9%)** rely on at least one optimistic `touch` leg (`{'sweep/touch': 46, 'touch/sweep': 54, 'touch/touch': 53, 'sweep/sweep': 94}`, `94/206` in summary). Excluded defective `19 Oct` added `+₹74,203.24` (`11` closes).

---

## 4. Trade-Level Forensics

- **Exit Reasons (`185` trades in top 12 reasons)**: Profits come almost exclusively from rare tail-holds—`COUNCIL TP` (`7t`, 100%W, **`+₹575,414.61`**, `+₹82,202/t`), `COUNCIL TIME` (`8t`, 100%W, `+₹310,734.40`), `COUNCIL STALL_LOCK` (`28t`, 100%W, `+₹179,240.52`), `COUNCIL BE_LOCK` (`23t`, 100%W, `+₹110,892.54`), `SUMMIT take` (`12t`, 100%W, `+₹88,136.35`), and `TARGET +20.1%` (`4t`, `+₹70,964.23`). Losses are dominated by full-size **`COUNCIL SL` (`24t`, 0%W, `-₹597,517.54`, `-₹24,896.56/t`)** plus `STOP -10%/-10.1%/-10.3%` (`7t`, `-₹73,181.36`), while `COUNCIL FWD_TRAIL` (`38t`, 26.3%W, `+₹14,710.99`, fees `+₹11,445.01`) and `COUNCIL STALL` (`19t`, 42.1%W, `-₹13,615.51`) generate high-fee churn.
- **Hold Duration & Top Extremes**: The `30–119s` bucket is catastrophic (`25t`, 20%W, **`-₹342,283.99`**), housing **all 5 worst losers** (`32s–75s` `COUNCIL SL` hits: `-₹51,087.11`, `-₹44,707.90`, `-₹44,414.85`, `-₹40,305.56`, `-₹32,934.92`; `-₹213,450.34` combined). Conversely, `600–1799s` generates `+₹1,012,708.27` (`87t`, 71%W), led by `2026-11-09 25000PE` (`409s`, `+₹121,766.45`) and `2026-10-27 22700CE` (`686s`, `+₹92,933.46`).
- **Regimes**: Edge lives in `DIRECTIONAL` (`82t`, `+₹568,427.02`, strict `+₹341,987.53`), `WARMING` (`33t`, `+₹340,478.15`), and `RANGE` (`40t`, `+₹267,064.98`). Meanwhile, `COMPRESSION` (`41t`, `+₹50,523.94`, **ex-best `-₹46,060.33`, strict `-₹108,168.20`**), `UNCERTAIN` (`35t`, ex-best `-₹21,320.05`), `BREAKOUT` (`8t`, ex-best `-₹72,697.34`, strict `-₹33,518.18`), and `EXHAUSTION` (`8t`, ex-best `-₹5,830.28`) represent `37.2%` of trades (`92/247`) but lose **`-₹145,908.00` ex-best** and **`-₹98,128.91` on Strict whole-day**.
- **Side, Month & IST Clock**: Balanced across `CE` (`125t`, 63%W, `+₹698,733.76`) and `PE` (`122t`, 60%W, `+₹566,112.86`). **Severe monthly decay**: `2026-10` (`57t`, 70%W, `+₹400,653.73`) and `2026-11` (`102t`, 70%W, `+₹786,237.24`) collapsed in **`2026-12` (`88t`, 47%W, `+₹77,955.65`, only `+₹886/t` net)**. By IST bucket, `09:45–10:29` (`53t`, 49%W, `+₹94,431.82`) and `10:30–11:59` (`51t`, 51%W, `+₹123,975.95`) lag `09:15–09:44` (`+₹377,689.87`, 71%W) and `12:00–13:59` (`+₹628,314.37`, 66%W), reflecting mid-morning compression chop rather than a basis for an arbitrary clock ban.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `24` live paper trades on `6` active December days (`18, 21, 22, 23, 24, 28 Dec`; note `18–22 Dec` logged `pnl_rs(gross)` while `23–28 Dec` logged `net_rs`), combined closed P&L was **`-₹39,803.30`** (even worse after fees on `18–22 Dec`):
- `2026-12-18`: 5t, `+₹4,585.75` (peak `+₹6,909.50`) · `2026-12-21`: 3t, **`-₹14,446.25`** (closed peak **`+₹11,456.25`**) · `2026-12-22`: 6t, **`-₹34,411.00`** (peak `+₹0.00`) · `2026-12-23`: 4t, `+₹5,083.38` (peak `+₹8,273.40`) · `2026-12-24`: 4t, `+₹18,631.08` (peak `+₹34,148.74`) · `2026-12-28`: 2t, **`-₹19,246.26`** (peak `+₹221.98`).
- **Peak-to-Loss Reversals**: **`13 of 24` Dec trades (54.2%)** had `peak_pts > 0` before closing negative (`5` reached `≥+5%`, `2` reached `≥+10%`, `1` reached `≥+15%`), and **`2 of 6` days** flipped from positive closed balance to negative (`21 Dec` `-₹25,902.50` giveback; `28 Dec` `-₹19,468.24` giveback).
- **28 Dec Autopsy**: Trade 1 (`09:21:00→09:31:36` `25300PE`, `122.81→123.45`) peaked **`+12.80 pts (+10.4%)`** before retracing to `COUNCIL BE_LOCK` for just **`+₹221.98` net**. Trade 2 (`10:02:01→10:14:55` `25250PE`, `101.32→81.60`) peaked **`+6.00 pts (+5.9%)`** before plunging `-17.95 pts` into `COUNCIL SL` for **`-₹19,468.24` net**. The exit logic fails to lock meaningful gain on `+5%`–`+15%` excursions, leaving positions fully exposed to `-10%`/`COUNCIL SL` reversals.

---

## 6. Audit of Isolated Rule Tests (Doc 207/209)

| Rule | All 45d Δ ₹ | Early 22d Δ ₹ | Later 23d Δ ₹ | Strict Δ ₹ | Stress Δ ₹ | Lost/Add ≥20% | AvoidedL / RefusedW |
|---|---:|---:|---:|---:|---:|---|---|
| `failed_followthrough` | -₹171,425.82 | -₹156,331.09 | -₹15,094.73 | -₹122,851.52 | -₹169,749.22 | 0 / 0 | 0 / 0 (+12L) |
| `failed_thrust` | -₹85,984.73 | -₹9,250.52 | -₹76,734.21 | -₹106,299.51 | -₹73,766.44 | **1 / 0** | 8 / 10 |
| `premium_refusal` | -₹37,038.72 | -₹37,038.72 | +₹0.00 | +₹0.00 | -₹35,538.65 | 0 / 0 | 0 / 2 |
| `spread_toll` | +₹0.00 | +₹0.00 | +₹0.00 | +₹0.00 | +₹0.00 | 0 / 0 | 0 / 0 |
| `trend_conflict` | -₹71,964.10 | -₹21,332.55 | -₹50,631.55 | -₹47,462.52 | -₹48,110.69 | 0 / 0 | 19 / 23 |
| `unconfirmed_recovery` | -₹319,915.53 | -₹150,271.15 | -₹169,644.38 | -₹193,082.24 | -₹284,254.06 | **2 / 0** | 18 / 40 |

**Audit Conclusion**: **Zero rules qualified.** None improved even a single sample window (`All`, `Early`, `Later`, or `Strict`). `trend_conflict` avoided `19` losers (and `-2` red days in `Later`/`Strict`) but refused `23` larger winners (`-₹71,964.10` net). `failed_thrust` and `unconfirmed_recovery` destroyed `1` and `2` `≥20%` runners respectively, while `failed_followthrough` paradoxically added `+12` losses via cash-path re-sequencing (`-₹101,610.40` CashPath).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Vs Controls (45d)**: Outperforms `conductor` (`+₹4,868.36/d`, diff `+₹23,239.34/d`), `futures_only` (`+₹3,091.18/d`, diff `+₹25,016.52/d`), and `random_entry` (`-₹3,867.07/d`, diff `+₹31,974.77/d`) with low daily Pearson correlations (`0.191`, `0.231`, `-0.140`).
- **Clone Overlap**: Near-duplicate of **`trial_summit` (`98.8%` Jaccard, `244/247` vs `244`)** and **`trial_plan_pressure` (`98.8%`)**, plus **`trial_entry` (`94.8%`, `237/247` vs `240`)** and **`conductor_y23` (`94.8%`)**; also overlaps `conductor_alpha` (`58.7%`) and `conductor_rg` (`58.0%`).
- **Overfitting Risk = HIGH**: All 14 `SUMMIT_RULES` + `late_take` were hindsight-selected on `21 Oct–11 Dec` (`summit.py`), turning Early 22d into an in-sample illusion (`+₹976.9k`), while true post-17-Dec OOS (`21–24 Dec`) and Dec paper bled heavily, and `61.9%` of fills depend on `touch` liquidity.

---

## 8. Ranked Concrete Improvement Proposals (If Underlying Architecture Were Ever Re-Tested)

1. **MFE-Gated Trailing Floor at `+6%` to `+10%` Excursion (Stop Peak-to-Loss Reversals)**  
   - *Mechanism*: Once unrealized option MFE reaches `≥ +6.0%` (net of estimated round-trip fees), automatically ratchet the hard stop from `COUNCIL SL` (`-10%`) to `+1.0%` (breakeven+fees), escalating to `+4.0%` at MFE `≥ +12.0%`, replacing late/passive `BE_LOCK` gaps.  
   - *Benefit*: Directly prevents the `13/24` Dec peak-to-loss reversals (e.g., Dec 28 Trade 2 `+5.9%` → `-₹19,468.24` `COUNCIL SL`) and trims the `-₹597,517.54` `COUNCIL SL` tail without arbitrary time walls.  
   - *Runner Risk & Realism*: **Low-to-Medium runner risk** if floor starts at `+1%` only after `+6%` MFE (leaving `≥20%` runners room to breathe); evaluate strictly on `sweep/sweep` fills so `+1%` floor isn't subsidized by `touch` fills.

2. **Structural Regime Admission Gate Blocking `COMPRESSION` and `BREAKOUT` Chop**  
   - *Mechanism*: Suppress entries when `conductor` structural state classifies `COMPRESSION` or `BREAKOUT` (volatility/range compression metrics, zero clock cutoffs).  
   - *Benefit*: `COMPRESSION` (`41t`) + `BREAKOUT` (`8t`) lose **`-₹141,686.38` on Strict whole-day** and **`-₹118,757.67` ex-best-2**, concentrating the `30–119s` immediate stop-outs (`-₹342,283.99`, 20%W) and `09:45–11:59` drag.  
   - *Runner Risk & Realism*: Surrenders only `3` of `24` `≥20%` runners (`2` in `COMPRESSION`, `1` in `BREAKOUT`) while saving ~`20%` of total fees (`49/247` trades).

3. **Leader (`ts_c20_9y`) Rolling Loss-Throttle + Re-Enabling `rest_brk` & Universal Level Rejection**  
   - *Mechanism*: Restore `rest_brk` (`60m` `noise_brk` rest) and `SUMMIT_LEVEL_ALL_FROM` (omitted by `s17`), plus add a structural Leader circuit breaker (pause `ts_c20_9y` after 3 losses in rolling 5 Leader trades until a winning non-Leader trade or next session).  
   - *Benefit*: Directly addresses Doc 192's failure diagnosis (`Leader: 9 trades, 7 lost, -59%`) and December's `47%` win rate without adding arbitrary clock walls.  
   - *Runner Risk & Realism*: **Medium runner risk** (`ts_c20_9y` captures `COUNCIL TP` tails); test strictly on funded `sweep/sweep` net P&L.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`RETIRE_CANDIDATE`**. `conductor_s17` is a hindsight-overfit `98.8%` clone whose only role was an A/B shadow baseline against `conductor_summit`; it failed all 6 Doc 207/209 rescues, already carries Doc 192's `Retire: safe now` label, and failed catastrophically in true OOS (`21–24 Dec: -₹64,986.30`, `0/4` green) and Dec live paper (`-₹39,803.30`). **Do not deploy or waste tuning cycles on `s17`.**
- **Pre-Registered OOS Acceptance Bar (if any salvaged variant with Proposals #1–#3 is ever tested)**:
  - **Sample Size**: `N ≥ 30` consecutive unseen sessions (`≥ 100` closed trades) strictly post-`2026-12-28`, evaluated on **`sweep/sweep` (or live funded) after-fee fills only**.
  - **Pass Hurdles**: `Avg/day ≥ +₹5,000`, `Median/day ≥ +₹2,500`, `Ex-best-2 > +₹0`, `Max DD ≥ -₹40,000` (≤40% of ₹1L daily capital), peak-to-loss reversal rate on `≥+5%` MFE trades `< 25%`, and `≥20%` runner rate `≥ 8%`.
  - **Kill Criteria**: Immediate permanent retirement if 15-session cumulative OOS net `< -₹30,000`, any rolling 10-session window records `≥ 7` red days or `0` `≥20%` runners, or Leader (`ts_c20_9y`) OOS win rate drops `< 40%` over `≥ 15` trades.
