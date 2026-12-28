<!-- Agent 053 | target=conductor_wp60 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:34:04 IST -->

# Independent Research Report #053 — `conductor_wp60` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE`** (Confidence: **HIGH** | Overfitting Risk: **HIGH**).  
`conductor_wp60` does not possess an independent, durable edge. Its headline 45-day net profit (`+₹254,023.13`) collapses once the best two days are removed (`Ex-best-2 = -₹66,516.48`), turns negative on strict whole-day execution (`-₹35,490.27`, 9 green vs 22 red days), and disintegrates out-of-sample in the second half (`-₹301,657.37` over 23 days; `-₹100,749.25` in 21–24 Dec). It shares **92.3% exact-entry overlap** (`394/396`) with five sibling books in the `conductor_m` family and adds only `+₹776.60/day` over baseline `conductor` against a `-₹346,365.77` max drawdown.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net (after fees) ₹** | `+254,023.13` | `+555,680.50` | `-301,657.37` | `-100,749.25` | `-35,490.27` |
| **Gross ₹** | `+370,867.25` | `+620,470.50` | `-249,603.25` | `-93,210.00` | `+39,588.25` |
| **Fees ₹** | `+116,844.12` | `+64,790.00` | `+52,054.12` | `+7,539.25` | `+75,078.52` |
| **Avg / Median Day ₹** | `+5,644.96` / `-2,068.34` | `+25,258.20` / `+9,035.67` | `-13,115.54` / `-10,181.34` | `-25,187.31` / `-24,450.72` | `-1,109.07` / `-8,331.57` |
| **G / R / Idle Days** | `19 / 25 / 1` | `13 / 9 / 0` | `6 / 16 / 1` | `1 / 3 / 0` | `9 / 22 / 1` |
| **Ex-Best-2 Net ₹** | `-66,516.48` | `+235,140.89` | `-370,962.11` | `-97,959.63` | `-295,341.34` |
| **Max Drawdown ₹** | `-346,365.77` | `-27,403.07` | `-346,365.77` | `-118,258.83` | `-330,243.26` |
| **Closes (W/L/F, Loss%)** | `396 (205/191/0, 48.2%)` | `199 (120/79/0, 39.7%)` | `197 (85/112/0, 56.9%)` | `36 (14/22/0, 61.1%)` | `271 (130/141/0, 52.0%)` |
| **≥20% Runners / Sweep-Touch** | `29` / `157/313` | `16` / `67/171` | `13` / `90/142` | `2` / `23/14` | `20` / `120/200` |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Code Pointer & Policy (`apex/engine/conductor.py`)**: `AdaptiveConductor.admit` (lines 1890–1947) and `WHIPSAW_S = 900.0` (line 1081).
- **Exact Admission Logic**: Because `policy = "whipsaw"` is not matched by `SUMMIT_POLICIES`, `"regime"`, `"normal_duo"`, `EXTRA_POOL`, `GUARDS`, `"xswitch"`, or `"sidelock"`, it falls into the default tail branch (lines 1938–1946):
  1. Collects non-adjustment closed trades `ts = [t for t in cb.trades if not t.get("adjustment")]`.
  2. If `len(ts) >= 2`, inspects the last two closed trades `a, b = ts[-2], ts[-1]`.
  3. Checks `(a.get("pnl_rs") or 0) < 0 and (b.get("pnl_rs") or 0) < 0 and _side_of(a) != _side_of(b)`.
  4. Computes `left = WHIPSAW_S - ((ctx.get("now_s") or 0.0) - (b.get("t_out") or 0.0))` and blocks all triggers while `left > 0`.
- **Implementation Defects & Hypothesis**:
  - **Parameter vs. Name Mismatch**: Despite the `wp60` identifier, `WHIPSAW_S` is `900.0` seconds (15 minutes), not 60 minutes. In the Doc 192 §9 30-session sweep (12 Nov–24 Dec), this 15-minute cooldown altered only 11 of 30 days relative to `conductor_m` (losing `127 of 220` trades, `18 of 28` losing days, ex-best2 `-0.49`, labeled `Retire: safe now`).
  - **Gross-vs-Net Bug**: Evaluating `pnl_rs < 0` uses **gross** P&L rather than after-fee `net_rs`. Scratches that make `+₹1` to `+₹295` gross (e.g., shallow `BE_LOCK` exits where average fees are `₹295.06/trade`) are net-negative after brokerage/STT/slippage yet fail to trigger the loss flag.
  - **Unverified Hypothesis**: Replacing the arbitrary 900s timer with a price-range breakout beyond the two losing trades' range using `net_rs` was proposed, but structurally `wp60` only fires *after* two alternating stop-outs have already incurred `-₹25k` to `-₹35k` in damage and runs without regime or thrust filtering.

---

## 3. 45-Day Replay Stability

- **Extreme Temporal Decay**: All profitability occurred in the Early 22d window (`+₹555,680.50`, `13G/9R`, `39.7%` loss rate, `Max DD -₹27,403.07`). In the Later 23d window, performance flipped to **`-₹301,657.37`** (`6G/16R/1I`, `56.9%` loss rate, `Max DD -₹346,365.77`), accelerating to **`-₹25,187.31/day`** in 21–24 Dec (`-₹100,749.25`, `61.1%` loss rate).
- **Tail Concentration (`Ex-best-2`)**: Removing just the two best days strips `+₹320,539.61` (126.2% of total 45d P&L), leaving `-₹66,516.48` overall and `-₹370,962.11` in Later 23d. `2026-11-17` alone (`+₹212,308.72`) accounts for 83.6% of total 45d net P&L, and the median day is negative (`-₹2,068.34`).
- **Fees & Fill Realism (`touch` vs `sweep`)**: Gross P&L of `+₹370,867.25` loses **31.5%** to fees (`+₹116,844.12` across 396 trades = `₹295.06/trade`). More critically, fill-basis counts (`sweep/sweep: 157`, `sweep/touch: 87`, `touch/sweep: 78`, `touch/touch: 74`) show that **60.4% of trades (`239/396`) depend on optimistic `touch` fills** on entry, exit, or both. Under `Strict whole` (32 days), gross edge shrinks to `+₹39,588.25`, fees (`+₹75,078.52`) push net to **`-₹35,490.27`** (`9G/22R/1I`, `Ex-best-2 -₹295,341.34`). Defective `19 Oct` (`+₹195,042.50`, 15 closes) is properly excluded; there is 1 stale exit and 0 gap trades.

---

## 4. Trade-Level Forensics

- **Exit Reasons**: Losses are dominated by `COUNCIL SL` (`55` trades, `0.0%` W, **`-₹976,984.94`**, avg `-₹17,763.36`) and `COUNCIL FWD_TRAIL` (`71` trades, **`16.9%` W**, **`-₹331,845.76`**, avg `-₹4,673.88`), plus fixed `-10.x%` premium stops (`15` trades, `0%` W, `-₹155,512.92`). Together, `SL` + `FWD_TRAIL` (`31.8%` of trades) bleed `-₹1,308,830.70`. Profits depend on 20 elite tail exits (`COUNCIL TP` `9` trades `+₹504,601.37`; `COUNCIL TIME` `11` trades `+₹332,522.60`) supplemented by `STALL_LOCK` (`+₹300,045.04`, `100%` W) and `BE_LOCK` (`+₹175,425.65`, `98%` W).
- **Regimes**: Profitable in `WARMING` (`+₹220,233.25`, **the only regime positive on both Ex-best `+₹106,690.32` and Strict `+₹70,216.83`**) and `DIRECTIONAL` (`+₹187,079.56`, Strict `+₹116,543.92`, Ex-best `-₹5,878.53`). `COMPRESSION` (`+₹61,069.16`) is a pure `touch`-fill mirage, collapsing to **`-₹121,751.46`** on Strict. `UNCERTAIN` (`-₹136,722.97`), `BREAKOUT` (`-₹110,230.76`), and `EXHAUSTION` (`-₹16,661.23`) destroy `-₹263,614.96` combined.
- **CE vs PE & Monthly Drift**: Extreme directional skew — `CE`: `193t, 55%W, +₹304,888.10` vs `PE`: `203t, 48%W, -₹50,864.97`. Monthly P&L decays monotonically after Nov: `2026-10` `+₹188,944.75` (`59%W`) → `2026-11` `+₹360,899.01` (`57%W`) → `2026-12` **`-₹295,820.63` (`42%W`)**.
- **IST Time-of-Day & Hold Duration**: Gains cluster in `09:15-09:44` (`+₹249,515.00`, `58%W`) and `12:00-13:59` (`+₹445,360.18`, `59%W`), while `09:45-11:59` (`-₹206,829.09`, `45%W`) and `14:00-14:59` (`-₹234,022.96`, `47%W`) lose `-₹440,852.05`. (*Overfit warning: hard clock walls carry high overfitting risk; structural entry/hold filters are strongly preferred.*) By hold time, **all sub-10-minute buckets lose `-₹610,439.05`** (`<30s`: `-₹31,648.57`; `30-119s`: `48t, 23%W, -₹418,069.94`; `120-599s`: `161t, 50%W, -₹160,720.54`), whereas `600-1799s` (`147t, 61%W, +₹770,945.53`) and `>=1800s` (`34t, 62%W, +₹93,516.65`) generate `+₹864,462.18`.
- **Top 5 Winners / Losers**: Winners (`+₹92,933.46` to `+₹73,194.36`, held `270s–900s`, 3 on `2026-11-17`); Losers (`-₹68,247.53` to `-₹37,340.16`, all `COUNCIL SL`, 4 of 5 stopped out in **`17s–81s`**).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `19` active December paper days (`138` trades), **50.7% of all trades (`70` of `138`) achieved `peak_pts > 0` before closing negative**:
- `≥ +5%` peak before turning negative: **`31` trades** (`22.5%` of Dec trades)
- `≥ +10%` peak before turning negative: **`7` trades**
- `≥ +15%` peak before turning negative: **`3` trades**
- **`6` December days** saw closed daily P&L go `>0` then finish `<0` (e.g., `2026-12-23`: closed peak `+₹8,273.40`, closed `-₹24,563.98`; `2026-12-24` also gave back `+₹17,678.96` from its `+₹29,737.73` peak to end `+₹12,058.77`).

**`2026-12-28` Autopsy (4 trades, `+₹17,191.11` net)**:
1. `09:21:00` `25300PE`: Peaked `+12.80 pts (+10.4%)`, reversed to `-12.75`, salvaged `COUNCIL BE_LOCK` at **`+₹221.98`** (barely above zero net despite >10% MFE).
2. `09:45:32` `25350PE`: Peaked `+24.95 pts (+20.0%)`, hit `TARGET (+20.6%)` for **`+₹16,032.28`**.
3. `10:02:01` `25250PE`: Peaked `+6.00 pts (+5.9%)`, reversed violently to `-17.95 pts`, closed `COUNCIL SL` for **`-₹22,062.04`** — wiping out the prior winner plus `₹6k`.
4. `10:19:47` `25250CE`: Entered 5 min after the PE loss (whipsaw did not fire because `25350PE` won prior), peaked `+55.65 pts (+40.5%)`, closed `LOCK` (`-10.1%` off `192.30` after arming `+18%`) at **`+₹22,998.89`**.

The core failure mode is structural: `COUNCIL FWD_TRAIL` (`16.9%` W, `-₹331.8k`) and unprotected `SL` exits (`-₹977.0k`) let `+5%` to `+15%` MFE moves decay all the way to full stops, while `BE_LOCK` (`+₹3,440/trade`) under-monetizes `+10%` spikes.

---

## 6. Audit of Isolated Entry-Rule Tests (`results_shadow_comparison.csv`, 44d Base `+₹238,999.33`)

| Rule | All 44d Δ ₹ (Stress Δ) | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | AvoidedL / RefusedW | Lost/Add ≥20% | ExBest Δ ₹ (All) |
|---|---:|---:|---:|---:|---|---|---:|
| **`failed_thrust`** | **`+90,975.39`** (`+101,664.36`) | `+45,949.40` | `+45,025.99` | `+42,863.02` | `16 / 9` | **`0 / 0`** | `+61,896.69` |
| `trend_conflict` | `+127,234.41` (`+154,721.23`) | `+80,587.79` | `+46,646.62` | `+75,377.43` | `36 / 25` | `1 / 0` | `+107,413.55` |
| `unconfirmed_recovery` | `-66,828.72` (`-29,593.22`) | `-65,267.17` | `-1,561.55` | `-7,814.73` | `36 / 41` | `2 / 0` | `-96,082.36` |
| `premium_refusal` | `-37,615.67` (`-35,589.49`) | `-37,615.67` | `+0.00` | `-1,900.48` | `0 / 3` | `0 / 0` | `-37,615.67` |
| `failed_followthrough` | `-128,607.98` (`-126,186.30`) | `-112,637.89` | `-15,970.09` | `-96,508.25` | `0 / 0` | `1 / 0` | `-143,246.80` |
| `spread_toll` | `+0.00` (`+0.00`) | `+0.00` | `+0.00` | `+0.00` | `0 / 0` | `0 / 0` | `+0.00` |

- **Only `failed_thrust` and `trend_conflict` improve both Early and Later halves and Strict 31d**, with Stress Δ exceeding baseline Δ (ruling out `touch`-fill artifacting on the delta itself).
- **`failed_thrust`** is the cleanest rule: `0/0` lost `≥20%` runners, positive Direct P&L in both halves (`+₹37,588.42` early, `+₹39,214.74` later), positive CashPath (`+₹8,360.98` early, `+₹5,811.25` later), and positive ExBest (`+₹16,870.70` early, `+₹24,276.61` later).
- **`trend_conflict`** adds more raw ₹ (`+₹127.2k`, flipping Strict 31d to `+₹24,863.36`) but destroys `1` `≥20%` runner and has negative Later CashPath (`-₹2,719.97`).
- **Crucial Reality Check**: Even with `failed_thrust` or `trend_conflict`, **Later 22d remains deeply unprofitable** (`-₹271,655.18` and `-₹270,034.55` respectively). Neither rule rescues the underlying book from its December regime breakdown.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Comparison (45d Avg/Day)**: `conductor_wp60` (`+₹5,644.96`) beats `conductor` (`+₹4,868.36`) by only **`+₹776.60/day`**, `futures_only` (`+₹3,091.18`) by `+₹2,553.78/day`, and `random_entry` (`-₹3,867.07`) by `+₹9,512.03/day`. A `+₹776.60/day` edge over `conductor` (`r = 0.402`) is noise relative to `-₹346,365.77` Max DD and `-₹66,516.48` Ex-best-2.
- **Clone Overlap**: Exact `(day, int_sec, key)` Jaccard overlap is **92.3%** (`394/396` vs `425`) against **five** books (`conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, `conductor_alt`) and **88.5%** (`392/396` vs `439`) against `conductor_f8`. `conductor_wp60` trades virtually the exact same entries as `conductor_m`, blocking just ~29 signals via the 900s pause.
- **Overfitting Risk: HIGH**. All profits stem from Early-22d `touch`-assisted fills (`Strict = -₹35.5k`) and 2 outlier days (`126%` of P&L). Adding time-of-day cutoffs or regime filters post-hoc onto this 45d sample would compound overfitting.

---

## 8. Ranked Concrete Improvement Proposals

*(If the alternating-loss family is retained for research rather than retired outright, these 3 mechanical changes directly target `wp60`'s verified failure modes without arbitrary IST clock walls:)*

1. **Enforce `failed_thrust` Entry Gate + Fix `net_rs` Loss Flag & Price-Range Release (`admit`)**:
   - *Mechanism*: Enable `failed_thrust` on entry; fix `cb.trades` loss detection in `AdaptiveConductor.admit` from gross `pnl_rs < 0` to `net_rs < 0` (accounting for ~`₹295/trade` fees); replace the arbitrary `WHIPSAW_S = 900.0` (which mismatches `wp60`) with a structural price-range break beyond the high/low of the two opposite-side losing trades (or `1×` 5-min ATR expansion).
   - *Expected Benefit*: `failed_thrust` alone adds `+₹45.9k` (Early) and `+₹45.0k` (Later) with `0` lost `≥20%` runners; `net_rs` stops scratch exits (`+₹1` to `+₹295` gross) from masking consecutive net losses, and range-break release keeps the book paused during dead sideways churn instead of arbitrary 15-min timeouts.
   - *Runner Risk & Execution Realism*: Low runner risk (`0/0` lost `≥20%` on `failed_thrust`; Stress Δ `+₹101.7k` > base Δ `+₹91.0k` confirms robustness against `sweep` fills). Monitor whether range-break blocks legitimate mean-reversion inside a wide stop range.
2. **Replace/Tighten `COUNCIL FWD_TRAIL` and Arm Mechanical Breakeven/Profit Floor at `+8%` MFE**:
   - *Mechanism*: Audit and cap `COUNCIL FWD_TRAIL` (`16.9%` W, `-₹331.8k` across 71 trades) and add a mechanical floor arming at `+8%` premium MFE (locking `+1.5%` to `+2%` net of fees, covering `~₹295/trade` fee drag) rather than letting `+5%` to `+15%` winners (31 of 138 Dec trades) bleed to `-10%` SL.
   - *Expected Benefit*: Directly attacks the `70/138` Dec peak-to-loss reversals (like `2026-12-28` `25250PE` `+5.9%` → `-₹22,062.04`) and cuts the `-₹1.31M` `SL`+`FWD_TRAIL` drain.
   - *Runner Risk & Execution Realism*: **Moderate-to-High runner risk** — tightening too aggressively above `+10%` can clip `+20%` runners (`29` trades) that dip `-4%` to `-6%` mid-trend (e.g., `25250CE` had `-6.60 pts` MAE before `+40.5%`). Must be tested on strict `sweep` exit bids only.
3. **Structural Sub-120s Adverse-Selection Guard & Regime Exclusion (`UNCERTAIN`/`BREAKOUT`)**:
   - *Mechanism*: Restrict `whipsaw` policy from bypassing regime checks by routing it through `regime_admit` / structural volatility-expansion gating that suppresses `UNCERTAIN` (`-₹136.7k`) and `BREAKOUT` (`-₹110.2k`) entries and tightens initial invalidation on signals failing within `30-119s` (`23%` W, `-₹418.1k`).
   - *Expected Benefit*: Eliminates `-₹247k` in toxic-regime bleed and curtails the `30-119s` fast-stop cluster (`-₹40k` to `-₹44k` hits).
   - *Runner Risk & Execution Realism*: Loses `4` of `29` `≥20%` runners (`UNCERTAIN` 3, `BREAKOUT` 1), so net impact must be validated on `sweep`-only OOS data to ensure saved SL bleed outweighs clipped tails.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`RETIRE_CANDIDATE`** (consistent with Doc 192 §9 `Retire: safe now`). Because `conductor_wp60` is a 92.3% clone of `conductor_m`, relies 126% on two outlier days, loses `-₹35,490.27` on strict whole-day fills, and even with its best single rule (`failed_thrust`) loses **`-₹271,655.18`** in Later 23d, capital and engineering bandwidth are better retired from this slot.
- **Pre-Registered OOS Acceptance Bar** *(mandatory if owner chooses to test Proposal #1–#3 on a renamed shadow copy rather than retiring)*:
  - **Sample Size**: Minimum **30 consecutive trading days** (strict whole-lot fills, `≥150` closed trades) strictly post-`2026-12-28` (zero overlap with Oct–Dec tuning data).
  - **Primary Metric (Sweep-Basis After Fees)**: Positive `Strict whole` after-fee net P&L, **`Ex-best-2 > ₹0`**, positive median daily P&L, Profit Factor `≥ 1.25` on pure `sweep/sweep` fills, and **positive incremental Sharpe/expectancy vs `conductor_m` (`> +₹3,000/day` delta)** to justify existing as a non-redundant book.
  - **Kill Criteria (Automatic Retirement)**: Immediate kill if (a) 30-day `Strict whole` net `< ₹0`, (b) `Ex-best-2 < ₹0`, (c) Max DD breaches `-₹150,000` (1.5× daily reset capital), (d) `≥20%` runner capture drops `>15%` vs baseline, or (e) exact-entry Jaccard overlap with `conductor_m` remains `>80%` with `< +₹2,000/day` net outperformance.
