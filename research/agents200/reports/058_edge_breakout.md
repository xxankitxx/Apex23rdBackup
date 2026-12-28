<!-- Agent 058 | target=edge_breakout | kind=original_book | cluster=01_live_pair_and_edge | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:34:04 IST -->

# Agent #058 Independent Audit: `edge_breakout` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`)**

`edge_breakout` fails both gross and funded execution tests. Over 45 non-defective replay days (`source_fee_only`, excluding defective 19 Oct), it loses **-₹9,116.25 gross** and **-₹75,747.35 after fees** (`-₹1,683.27/day`). Once depth slippage is modeled (`results_shadow_comparison.csv` 43d baseline `Base ₹`), losses deepen to **-₹135,551.79** (`-₹3,152.37/day`), barely edging `random_entry` (`-₹3,867.07/day`) while trailing `futures_only` (`+₹3,091.18/day`) and `conductor` (`+₹4,868.36/day`). Removing the best two days turns every window sharply negative (**-₹187,529.10** all 45d; **-₹55,388.65** even in the winning Later 23d half). Doc 207/210 found **zero** qualifying entry-rule improvements (`NONE`).

| Metric | 45d Replay (`source_fee_only`) | 43d Depth-Modeled (`Base ₹`) |
|---|---:|---:|
| Net P&L | -₹75,747.35 | -₹135,551.79 |
| Gross P&L / Fees | -₹9,116.25 / +₹66,631.10 | — |
| Avg / Median Day | -₹1,683.27 / -₹2,941.25 | -₹3,152.37 / — |
| Ex-Best-2 Days | -₹187,529.10 | — |
| Max Drawdown | -₹183,222.21 | — |
| Closes (W/L/F, Loss%) | 233 (98/135/0, 57.9%) | — |
| Early / Later Split | -₹132,140.45 / +₹56,393.10 | -₹161,466.79 / +₹25,915.00 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Code & Cluster**: `edge_breakout` (`original_book`, Cluster `01_live_pair_and_edge`, Family: Gamma breakout) executes via `apex/engine/paper.py` (`evaluate_spot_breakout` lines 479–546 and `buyer_edge_gate` line 867).
- **Mechanical Flow**: `evaluate_spot_breakout` monitors Nifty **spot** (not futures) breaking its rolling `spot_dc`-minute high/low (`spot_hi`/`spot_lo`). When `retest_ext > 0`, it arms `book.ctl["rt"]` at broken level `L` (`CE` above `spot_hi`, `PE` below `spot_lo`), requires spot to extend by `retest_ext` points beyond `L`, and triggers `SPOT-RETEST` when spot pulls back within `retest_tol` of `L` without violating `-retest_fail` or `retest_window_s`. It enforces `swing_last` (same-direction re-entry requires spot past the prior trade's best spot) and `spot_expiry_end` on expiry days, then filters via `buyer_edge_gate` and exits on a premium bracket (`-10%` stop, `+20%` target, `30 min` max hold).
- **Historical & Unverified Hypotheses**: Doc 192 §9 (30-session sweep, 12 Nov–24 Dec) documented `86` losses in `149` trades (`17/28` losing days, avg `-0.11`, ex-best-2 `-0.39`), driven by `-10%` stops on ordinary days (`75/149`) and expiry duplication with `edge_bracket_only`, labeling it `Retire: only with other changes`. The candidate hypothesis in Doc 209—comparing pre-break variance vs break-inclusive variance and requiring retest bids to hold above the pre-break offer on single-jump gate crossings—remains **unverified**.

---

## 3. 45-Day Replay Stability

> **Fill-Basis Caveat**: Native 45d replay uses `source_fee_only` (`{'source/source': 233}`, `0/0` sweep/touch sweeps in `results_native_daily.csv`), meaning **zero depth slippage** is deducted. Stale exits = `2`; gap trades = `54`; defective 19 Oct (`+₹24,828.03`, 3 closes) is excluded.

| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Closes (Loss%) | Best / Worst |
|---|---:|---:|---:|---:|---:|---|---:|---:|---|---|
| All 45d | 45 | -75,747.35 | -9,116.25 | +66,631.10 | -1,683.27 | 20/24/1 | -187,529.10 | -183,222.21 | 233 (57.9%) | 12-16 (+67,246.65) / 12-04 (-30,726.15) |
| Early 22d (≤20 Nov) | 22 | -132,140.45 | -95,637.75 | +36,502.70 | -6,006.38 | 8/14/0 | -172,259.33 | -153,000.28 | 130 (60.8%) | 10-27 (+21,185.57) / 11-06 (-28,346.81) |
| Later 23d (≥23 Nov) | 23 | +56,393.10 | +86,521.50 | +30,128.40 | +2,451.87 | 12/10/1 | -55,388.65 | -84,403.44 | 103 (54.4%) | 12-16 (+67,246.65) / 12-04 (-30,726.15) |
| 21–24 Dec | 4 | -29,886.30 | -24,462.75 | +5,423.55 | -7,471.57 | 1/3/0 | -51,022.86 | -71,822.31 | 18 (66.7%) | 12-24 (+41,936.01) / 12-21 (-27,279.36) |
| Strict whole | 32 | -52,722.17 | -6,214.00 | +46,508.17 | -1,647.57 | 14/17/1 | -164,503.92 | -118,261.02 | 162 (58.0%) | 12-16 (+67,246.65) / 12-04 (-30,726.15) |

- **Half-Split Instability**: Early 22d bled `-₹132,140.45`; Later 23d recovered `+₹56,393.10` (`+₹25,915.00` depth-modeled), then immediately collapsed `-₹29,886.30` in `21–24 Dec` (plus `-₹25,727.00` gross on `28 Dec`).
- **Outlier & Fee Sensitivity**: Even Later 23d relies completely on two outlier days (`Ex-best-2 = -₹55,388.65`). Fees (`₹66,631.10`, ~₹286/trade) turn near-flat gross (`-₹9,116.25`) into `-₹75,747.35`, and depth slippage erases another `~₹60k` (`Base ₹ = -₹135,551.79` over 43d).

---

## 4. Trade-Level Forensics

- **Exit Reasons (Bimodal Bracket Failure)**:
  - `TIME (max hold 30 min)` (`60` trades): **76.7% win**, **+₹234,327.22** (`+₹3,905.45/trade`, fees `+₹17,739.53`).
  - `TARGET (+20.1% / +20.2% / +20.3%)` (`6 + 5 + 5 = 16` trades in top-12 rows): **100% win**, **+₹299,254.61** (`+₹18,259` to `+₹19,572/trade`).
  - `STOP (-10.0% to -10.7%)` (`94` trades across the 8 listed stop buckets alone): **0% win**, **-₹988,457.22** (`-₹9,005` to `-₹12,069/trade`).
- **Regimes (`results_shadow_regimes.csv`)**: Paradoxically for a breakout strategy, `RANGE` is the only ex-best-positive regime (`30t`, `15W/15L`, `+₹64,387.31`, Ex-best `+₹25,546.88`, `3 ≥20%`, Strict `+₹9,571.48`), alongside `EXHAUSTION` (`19t`, `+₹10,366.09`, Ex-best `-₹12,508.93`). Meanwhile `DIRECTIONAL` (`73t`, `28W/45L`, **-₹112,618.15**, Ex-best `-₹168,670.27`), `WARMING` (`12t`, **-₹60,478.04**), and `BREAKOUT` (`9t`, **-₹20,852.76**) lose **-₹193,948.95** combined.
- **CE vs PE & Monthly Drift**: `CE` (`119t`, `45%`W) earned **+₹73,608.83** while `PE` (`114t`, `38%`W) lost **-₹149,356.18**. Monthly P&L swung violently: `2026-10` `+₹1,575.70` (`57t`, `42%`W), `2026-11` **`-₹144,653.46`** (`89t`, `36%`W), `2026-12` `+₹67,330.41` (`87t`, `47%`W).
- **IST Entry Window & Hold Duration**:
  - `09:15–09:44` (`63t`, `37%`W): `-₹26,667.16`; `09:45–10:29` (`59t`, `39%`W): `-₹16,607.39`; `10:30–11:59` (`48t`, `52%`W): `+₹65,571.39`; `12:00–13:59` (`40t`, `50%`W): `+₹12,638.45`; `14:00–14:59` (`19t`, `26%`W): **`-₹90,960.92`**; `15:00+` (`4t`, `25%`W): `-₹19,721.72`.
  - Hold duration exposes the stop bleed: `<30s` (`1t`, `-₹15,200.20`), `30–119s` (`17t`, `12%`W, **`-₹117,579.90`**), `120–599s` (`69t`, `29%`W, **`-₹157,717.70`**), `600–1799s` (`86t`, `34%`W, `-₹19,576.77`), `>=1800s` (`60t`, `77%`W, **`+₹234,327.22`**). Trades failing under 10 minutes lose `-₹290,497.80`.
- **Top 5 Winners / Losers**: Winners all hit `+20.0%` to `+21.1%` TARGETs (`+₹28,825.53` 2026-12-24 `25400PE`, `+₹26,049.29` 2026-10-30 `23100PE`, `+₹24,921.13` 2026-12-08 `26200PE`, `+₹24,673.10` 2026-12-18 `25700CE`, `+₹24,449.18` 2026-11-19 `25400CE`). Losers all hit `-10.0%` to `-12.1%` STOPs in 180–576s (`-₹19,258.80` 2026-12-24 `25350PE`, `-₹16,287.68` 2026-10-30 `23000CE`, `-₹16,075.62` 2026-12-24 `25350PE`, `-₹16,015.54` 2026-12-08 `26050PE`, `-₹16,001.27` 2026-12-11 `25950CE`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `87` live paper trades over `17` active December days (`pnl_rs(gross)`):
- **51 of 87 trades (58.6%)** printed a positive peak (`peak_pts > 0`) before closing negative: **`19` reached `≥+5%`**, **`7` reached `≥+10%`**, and **`1` reached `≥+15%`**.
- **3 December days** moved from a positive closed balance to a negative close (e.g., `2026-12-22`: closed peak `+₹19,292.00` → close `-₹22,470.50`; `2026-12-18` also gave back over half its peak `+₹35,408.75` → `+₹16,282.50`; `2026-12-24` dropped from `+₹58,743.75` → `+₹21,203.00`).
- **2026-12-28 Autopsy**: All `3` trades occurred within 7 minutes (`09:31:30`–`09:38:29`) and stopped out (`-₹25,727.00` gross, `+₹0.00` peak):
  1. `09:31:30→09:34:01` `25300PE` (129.20→115.50): peak `+0.05 pts (+0.0%)`, `STOP (-10.6%)`, **-₹9,795.50**.
  2. `09:35:54→09:36:52` `25200CE` (126.95→114.50): peak `+2.00 pts (+1.6%)`, `STOP (-10.3%)`, **-₹8,092.50**.
  3. `09:37:49→09:38:29` `25200CE` (127.45→114.05): peak `+2.45 pts (+1.9%)`, `STOP (-10.5%)`, **-₹7,839.00**.
- **Root Causes of Reversals**: (1) **All-or-nothing `+20%` target / `-10%` stop**: no breakeven or MFE ratchet locks in `+5%` to `+15%` moves, so stalled gamma bursts decay back to `-10%`. (2) **Unprotected cross-side/same-side re-arming**: `swing_last` only checks same-direction `d`, enabling a `PE` stop at `09:34:01` to flip straight into two `CE` stops by `09:38:29` during opening chop.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 43d `Base ₹ = -₹135,551.79`)

| Rule | All Δ ₹ (New ₹) | Early 21d Δ ₹ | Later 22d Δ ₹ (ExBest ₹) | Strict 32d Δ ₹ | Lost/Add ≥20% | AvoidedL/RefusedW | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| `failed_followthrough` | +55,507.64 (-80,044.15) | **-5,781.28** | +61,288.92 (+31,310.15) | +68,594.44 | 0/0 | 0/0 | **Reject** (fails early half) |
| `failed_thrust` | +50,882.71 (-84,669.08) | +35,802.85 | +15,079.86 (**-7,346.06**) | +37,075.62 | **2/0** | 21/13 | **Reject** (kills 2 runners; negative later ExBest) |
| `unconfirmed_recovery` | +28,317.83 (-107,233.96) | +47,236.88 | **-18,919.05** (-34,186.91) | +47,065.05 | **2/0** | 15/10 | **Reject** (hurts later half; kills 2 runners) |
| `premium_refusal` | -11,618.25 (-147,170.04) | +0.00 | -11,618.25 (-11,618.25) | -11,618.25 | 0/0 | 0/1 | **Reject** (net harmful) |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0/0 | **No-op** |
| `trend_conflict` | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | 0/0 | **No-op** |

None of the 6 rules improved both halves without sacrificing `≥20%` runners, and none brought the 43d depth-modeled book anywhere near breakeven (`-₹80,044.15` at best).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Comparison (45d avg/day)**: `edge_breakout` (`-₹1,683.27` fee-only; `-₹3,152.37` depth-modeled) trails `conductor` (`+₹4,868.36`, gap `-₹6,551.63/day`) and `futures_only` (`+₹3,091.18`, gap `-₹4,774.45/day`), and only beats `random_entry` (`-₹3,867.07`) by `+₹2,183.79/day` before depth slippage (`~+₹715/day` after depth).
- **Correlation & Clone Status**: Daily Pearson correlation is `0.078` vs `conductor`, `0.341` vs `futures_only`, and `0.069` vs `random_entry`. Exact-entry Jaccard overlap `≥25%` is **none** across the 171 books, though Doc 192 §9 flags expiry trades as duplicates of `edge_bracket_only`.
- **Overfitting Risk: `HIGH`**: Filtering by `RANGE` regime, `10:30–13:59` IST clock windows, or `CE`-only side in hindsight would be severe curve-fitting given massive monthly non-stationarity (`Oct +₹1.6k`, `Nov -₹144.7k`, `Dec +₹67.3k`) and `-₹187.5k` ex-best-2 drawdown.

---

## 8. Ranked Concrete Improvement Proposals (Structural Only)

1. **Asymmetric MFE Profit-Lock Ratchet + Spot-Invalidation Stop (`bracket` redesign)**
   - *Mechanism*: Once option MFE reaches `+7%`, move stop to `+2%` (covering `~₹286/trade` fees + spread); trail at `50%` of MFE above `+12%`, preserving the `+20%` target and `30m` time exit (`+₹234.3k`, `77%` W). Replace the `-10%` premium stop with structural spot invalidation (`spot` breaching `L` by `>retest_fail`) capped by a `-15%` catastrophic premium stop.
   - *Benefit & Runner Risk*: Directly converts the `19` `≥+5%` and `7` `≥+10%` Dec peak-to-loss reversals into scratch/small wins; low-to-medium runner risk since lock-in waits until `+7%` MFE. Must be verified on `sweep` bid fills.
2. **Pre-Break vs Break-Inclusive Variance Check (`buyer_edge_gate`)**
   - *Mechanism*: Implement Doc 209's variance split—if `buyer_edge_gate` clears solely due to the breakout bar's variance jump, require the retest option bid to hold strictly above the pre-break offer.
   - *Benefit & Runner Risk*: Filters single-bar IV-spike air pockets responsible for `30–119s` stop-outs (`-₹117.6k`) without adding turnover; medium runner risk (check DTE/spread-matched crossings).
3. **Post-Stop Structural Reset & ATR-Scaled `retest_ext` (`evaluate_spot_breakout`)**
   - *Mechanism*: Replace cross-side churn (`28 Dec` 3 stops in 7 min) with a mandatory 1× `spot_dc` structural reset after *any* `STOP` exit (regardless of CE/PE), and scale `retest_ext` to recent spot ATR instead of fixed points.
   - *Benefit & Runner Risk*: Eliminates rapid-fire whipsaws and late-day chop mechanically without an overfit IST clock cutoff; low runner risk while cutting fee drag (`+₹66.6k`).

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`** — Retire `edge_breakout` from live allocation immediately. Only test the 3 structural fixes above if run as a single pre-registered shadow experiment:
- **Sample Size & Basis**: `N ≥ 30` OOS trading days (`≥120` trades) evaluated strictly on after-fee **`sweep` depth fills** (never `touch` or `source_fee_only`).
- **Acceptance Metrics**: Net `sweep` P&L `> +₹1,500/day`, positive **Ex-best-2**, `≥+5%` peak-to-loss reversals `<5%` (down from `21.8%`), `≥20%` runners `≥85%` of baseline, and Max DD `< ₹50,000`.
- **Kill Criteria**: Permanent retirement if after `15` OOS days or `60` trades: cumulative `sweep` P&L `< -₹25,000`, Ex-best-2 `< 0`, `≥+5%` reversals `> 10%`, or expiry entries remain `>50%` redundant with `edge_bracket_only` while trailing `futures_only` by `>₹2,000/day`.
