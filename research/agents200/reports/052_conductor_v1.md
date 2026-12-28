<!-- Agent 052 | target=conductor_v1 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:34:17 IST -->

# Agent 052 Audit Report — `conductor_v1` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` | Overfitting Risk: `HIGH`)**

`conductor_v1` is a frozen 16 November historical pool snapshot (`V1_DAY = "2026-11-16"`, old five-Leader pool) whose apparent 45-day profitability (`+₹359,057.10`) is an in-sample mirage driven by one outlier day (`2026-11-17`, `+₹273,094.56`, `76.1%` of total net). Excluding the best 2 days, 45d net drops to **`-₹46,749.30`** (`-₹144,053.39` on 32 strict-whole days). Strictly out-of-sample post-freeze (Later 23d `>=23 Nov`), the book loses **`-₹96,965.42` net** and **`-₹53,511.25` gross**—performing worse per day (`-₹4,215.89`) than `random_entry` (`-₹3,867.07`). It duplicates `84.9%–93.3%` of entries in the `c20_9*` / `RAW` cluster, relies on `touch` fills on `52.2%` of trades, and fails every isolated entry-rule rescue test. This aligns with Doc 192 §9 (`Retire: safe now`) and Doc 207/210 (`trend_conflict`: `failed later checks`).

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (after fees)** | **+₹359,057.10** | **+₹456,022.52** | **-₹96,965.42** | **-₹121,223.31** | **+₹199,768.00** |
| Gross P&L | +₹447,694.00 | +₹501,205.25 | -₹53,511.25 | -₹118,059.50 | +₹261,914.25 |
| Fees Paid | +₹88,636.90 | +₹45,182.73 | +₹43,454.17 | +₹3,163.81 | +₹62,146.25 |
| Avg / Median Day | +₹7,979.05 / +₹1,431.39 | +₹20,728.30 / +₹9,538.02 | -₹4,215.89 / +₹0.00 | -₹30,305.83 / -₹21,162.67 | +₹6,242.75 / +₹715.70 |
| Green / Red / Idle Days | 23 / 20 / 2 | 13 / 9 / 0 | 10 / 11 / 2 | 0 / 3 / 1 | 16 / 14 / 2 |
| **Ex-Best-2 Net** | **-₹46,749.30** | **+₹50,216.12** | **-₹202,308.04** | **-₹106,633.07** | **-₹144,053.39** |
| **Max Drawdown** | **-₹130,756.87** | -₹68,475.06 | **-₹130,756.87** | -₹121,223.31 | -₹116,166.63 |
| Closes (W / L / F, Loss%) | 293 (162/131/0, 44.7%) | 140 (90/50/0, 35.7%) | 153 (72/81/0, 52.9%) | 22 (6/16/0, 72.7%) | 211 (112/99/0, 46.9%) |
| `>=20%` Runners | 25 (8.5%) | 13 (9.3%) | 12 (7.8%) | 1 (4.5%) | 17 (8.1%) |
| Best / Worst Day | +₹273,094.56 / -₹82,680.81 | +₹273,094.56 / -₹48,177.93 | +₹60,813.95 / -₹82,680.81 | +₹0.00 / -₹78,897.98 | +₹273,094.56 / -₹82,680.81 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py` (lines 1409 and 1701–1702), `V1_DAY = "2026-11-16"` and `shadow_members(...)` resolves `policy == "v1"` via:
`sorted(active_entries(load_pool(), V1_DAY, ""), key=lambda e: priority_key(e, order))`
This locks the eligible pool to the five-Leader snapshot active on 16 November, ignoring all post-16 Nov pool additions, activations, or demotions.

- **Role**: Historical control book representing the pre-mid-November live pool composition.
- **Unverified prior hypothesis**: Retaining the fixed pool as control while testing a twin that deduplicates same-contract entries and assigns ownership by prior independent exits. Because `conductor_v1` shares `84.9%–93.3%` exact entries with `c20_9*`/`RAW`, the hypothesis flags a real structural risk: most apparent cross-book diversity disappears once duplicate contracts are grouped.

---

## 3. 45-Day Replay Stability

The 45-day replay (excluding defective 19 Oct: `+₹94,490.04`, 15 closes; 0 stale exits, 0 gap trades) reveals a severe regime break between in-sample and out-of-sample windows:

1. **In-Sample Illusion (`Early 22d <= 20 Nov`)**: Generates `+₹456,022.52` net (`35.7%` loss rate, Ex-best-2 `+₹50,216.12`). Even here, `2026-11-17` (`+₹273,094.56`) supplies `59.9%` of early net.
2. **Post-Freeze Collapse (`Later 23d >= 23 Nov`)**: Net plunges by `-₹552,987.94` to **`-₹96,965.42`** (`-₹53,511.25` before fees). Loss rate jumps from `35.7%` to `52.9%`, Ex-best-2 hits **`-₹202,308.04`**, and Max DD reaches **`-₹130,756.87`** (`130.8%` of the ₹1,00,000 daily reset capital). Crucially, `>=20%` runner frequency barely changes (`13` early vs `12` later), proving the collapse comes from base-trade loss inflation and stop-outs, not missing tails.
3. **21–24 Dec Tail-Spin**: `0` green days out of `4`, `-₹121,223.31` net (`72.7%` loss rate across 22 trades, dominated by `2026-12-22` `-₹78,897.98`).
4. **Strict Whole-Lot Reality (`32d`)**: Net falls to `+₹199,768.00` with Ex-best-2 **`-₹144,053.39`**.
5. **Fees & Fill Realism**: Fees consume `₹88,636.90` (`19.8%` of `+₹447,694.00` gross). Worse, only `140` of `293` fills (`47.8%`) are `sweep/sweep`; the remaining `153` (`52.2%`) depend on optimistic `touch` fills (`79` `sweep/touch`, `44` `touch/sweep`, `30` `touch/touch`), meaning realistic full-sweep execution would likely erase even more of the positive early tail.

---

## 4. Trade-Level Forensics

### Exit Reasons (`45d` non-defect valid fills)
Two exit mechanisms account for `144` of `293` trades (`49.1%`) and destroy `-₹1,249,117.23` net:
- **`COUNCIL SL`** (`63` trades, `0.0%` win): **`-₹1,079,388.22`** (`-₹17,133.15`/trade, fees `+₹17,531.97`). Individual stop-outs routinely lose `32%–82%` of the ₹1L daily capital.
- **`COUNCIL FWD_TRAIL`** (`81` trades, **`21.0%` win**): **`-₹169,729.01`** (`-₹2,095.42`/trade, fees `+₹21,171.51`). Despite one top-5 winner (`+₹82,349.56`), the other 80 trades average `-₹3,151` net.
- Profitable exits are concentrated in `COUNCIL PREM_TRAIL` (`6t`, `100%`W, `+₹396,768.08`), `COUNCIL TIME` (`14t`, `92.9%`W, `+₹383,001.34`), `COUNCIL STALL_LOCK` (`51t`, `100%`W, `+₹310,613.63`), `COUNCIL GIVEBACK` (`5t`, `100%`W, `+₹221,627.95`), and `COUNCIL BE_LOCK` (`62t`, `96.8%`W, `+₹214,583.86`), plus `RAMP_LOCK` (`+₹42,863.44`), `RENT_TRAIL` (`+₹32,253.29`), and `LVL_BOOK` (`+₹7,285.64`). `TIME (council forced flat)` lost `-₹822.90` (`2t`).

### Regimes, Side, Month, IST Window & Hold Duration
- **Regimes**: Edge exists only in `DIRECTIONAL` (`89t`, `52/37`, `+₹328,393.88`, ex-best `+₹97,097.78`, strict `+₹283,396.41`) and `WARMING` (`23t`, `17/6`, `+₹243,017.44`, ex-best `+₹128,399.86`, strict `+₹103,909.95`). Non-trending regimes (`UNCERTAIN` `-₹105,617.03`, `COMPRESSION` `-₹49,216.07`, `RANGE` `-₹44,934.55`, `EXHAUSTION` `-₹13,898.82`) bleed `-₹213,666.47` across `174` trades (`59.4%` of volume), yet hold `11` of `25` `>=20%` runners—making naive regime banning dangerous.
- **CE vs PE**: `CE` (`140t`, `57%`W, `+₹241,841.01`) outperforms `PE` (`153t`, `54%`W, `+₹117,216.09`).
- **Monthly Decay**: `2026-10` (`52t`, `73%`W, `+₹207,229.13`) → `2026-11` (`131t`, `53%`W, `+₹196,262.41`, which is `-₹76,832.15` ex-Nov-17) → `2026-12` (`110t`, `50%`W, **`-₹44,434.44`** net / `-₹10,351.25` gross).
- **IST Time-of-Day**: `09:15-09:44` (`+₹174,778.26`, `75%`W), `09:45-10:29` (`-₹79,058.69`, `39%`W), `10:30-11:59` (`+₹140,648.26`, `61%`W), `12:00-13:59` (`+₹404,208.67`, `59%`W), `14:00-14:59` (`-₹281,519.40`, `46%`W). Clock-wall filtering of `14:00-14:59` or `09:45-10:29` is **high overfitting risk** without a structural mechanism.
- **Hold Duration**: Quick stop-outs (`30-119s`: `39t`, `21%`W, **`-₹414,105.24`**) and `120-599s` (`142t`, `51%`W, **`-₹266,414.75`**) lose `-₹680,519.99` combined, whereas `600-1799s` (`85t`, `74%`W, **`+₹850,575.32`**) and `>=1800s` (`23t`, `70%`W, **`+₹173,001.98`**) earn `+₹1,023,577.30` (`<30s`: `4t`, `+₹15,999.79`).
- **Top 5 Winners / Losers**: Winners: `11-17 25450PE` (`308s`, `PREM_TRAIL`, `+₹106,182.22`), `11-17 25400CE` (`900s`, `TIME`, `+₹98,609.74`), `11-17 25350CE` (`900s`, `TIME`, `+₹90,225.60`), `10-26 22450CE` (`705s`, `FWD_TRAIL`, `+₹82,349.56`), `12-08 26150PE` (`754s`, `PREM_TRAIL`, `+₹82,124.95`). Losers: `11-17 25450CE` (`390s`, `SL`, `-₹82,073.19`), `12-01 25900PE` (`81s`, `SL`, `-₹45,878.26`), `12-08 26050PE` (`42s`, `SL`, `-₹37,330.12`), `11-09 24900CE` (`194s`, `SL`, `-₹33,259.45`), `12-01 25950PE` (`174s`, `SL`, `-₹32,549.54`). Four of the five worst losses occurred in `<200s`, and same-day opposing/duplicate-strike churn (`11-17`, `12-01`, `12-08`) is pervasive.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `110` recorded December trades (`17` active days), **`52` trades (`47.3%`) reached `peak_pts > 0` before closing negative** (`21` reached `>=+5%`, `3` reached `>=+10%`, `1` reached `>=+15%`), and **`2` Dec days** went positive on closed P&L before finishing red. Late-Dec closed-day records highlight both givebacks (`12-16`: peak `+₹20,702.50` → close `+₹12,922.00`; `12-17`: peak `+₹8,502.00` → close `+₹2,359.50`) and zero-peak spirals (`12-21`: `-₹27,924.00`; `12-22`: 18 trades, `-₹76,618.75` gross / `-₹78,897.98` net; `12-24`: `-₹14,590.24` net; `12-23`/`12-28`: 0 trades).

**Root cause**: `COUNCIL BE_LOCK` / `STALL_LOCK` fail to arm or cover fees on `+0%` to `+10%` excursions, while `COUNCIL FWD_TRAIL` trails with a negative stop offset (`21%` win rate across 81 trades), allowing `47.3%` of Dec trades that were once green to reverse into full `SL` or losing trails.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

**No isolated rule improved both Early and Later halves without destroying `>=20%` runners:**

- **`trend_conflict`** (Doc 207/210 selected rule): Early **`+₹63,748.75`** (`10L/9W`, 0 `>=20%` lost), **Later `-₹89,263.42`** (`5L/13W`, **lost 1 `>=20%` runner**), All `-₹25,514.67`, Strict `-₹24,380.25`. Classic in-sample overfit that fails OOS.
- **`failed_followthrough`**: Early `-₹194,468.92` (lost 1 `>=20%`), Later `+₹60,871.85`, All **`-₹133,597.07`**, Strict `-₹91,552.23`, adding `13` net losses (`AvoidedL/RefusedW = 0/0`, direct `-₹51.6k`, cashpath `-₹82.0k`).
- **`unconfirmed_recovery`**: Fails everywhere — Early `-₹57,845.18`, Later `-₹70,229.20`, All **`-₹128,074.38`**, Strict `-₹75,050.91` (`13L/30W`, lost 1 `>=20%`).
- **`failed_thrust`**: Early `+₹1,590.73` (`1L/3W`), Later `-₹8,637.33` (`1L/4W`), All `-₹7,046.60`, Strict `-₹13,705.67`.
- **`premium_refusal` & `spread_toll`**: `Δ ₹ = +0.00` across every window (`0/0` trades affected). Completely non-binding.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Comparison (45d avg/day)**: `conductor_v1` (`+₹7,979.05`) beats `conductor` (`+₹4,868.36`, diff `+₹3,110.69`), `futures_only` (`+₹3,091.18`, diff `+₹4,887.87`), and `random_entry` (`-₹3,867.07`, diff `+₹11,846.12`) on headline average—**but loses to `random_entry` in the OOS 23d window (`-₹4,215.89` vs `-₹3,867.07`)** and is negative ex-best-2.
- **Correlations**: Daily Pearson correlations are `-0.015` (`conductor`), `-0.012` (`futures_only`), and `-0.174` (`random_entry`).
- **Clone Overlap (Exact-entry `(day, int_sec, key)` Jaccard)**: **`c20_9v` `93.3%`** (`277/293` vs `281`), **`c20_9x` `92.6%`** (`275/293` vs `279`), **`RAW` `92.6%`** (`275/293` vs `279`), **`c20_9h` `88.9%`** (`273/293` vs `287`), **`c20_9s` `84.9%`** (`254/293` vs `260`), **`pgb_c20_9y` `84.9%`** (`253/293` vs `258`). `conductor_v1` is functionally an outdated clone of `c20_9*`/`RAW`.
- **Overfitting Risk: `HIGH`**. `V1_DAY = 2026-11-16` sits immediately before the `+₹273k` outlier, `trend_conflict` overfit early vs later, and any clock-wall or static regime exclusion would curve-fit a decaying pool.

---

## 8. Ranked Concrete Improvement Proposals

Even though `conductor_v1` should be retired, any structural twin or pool successor must address its three verified failure modes mechanically (no arbitrary IST clock walls):

1. **Same-Contract Entry Deduplication + Prior-Exit Owner Routing** *(tests prior candidate hypothesis)*
   - *Mechanism*: Deduplicate concurrent/same-contract `(day, int_sec, key)` signals across the `c20_9*`/`RAW` overlapping pool before admission, assigning ownership to the member with superior prior independent exit expectancy rather than static `V1_DAY` priority.
   - *Expected Benefit*: Eliminates duplicate-strike churn (`12-01` `25900PE`/`25950PE`, `12-08` `26050PE`/`26150PE`, `12-22`'s 18-trade spiral) and trims the `₹88,636.90` fee drag (`19.8%` of gross).
   - *Runner Risk & Execution Realism*: Low-to-moderate runner risk if an inferior exit manager captures ownership; check common-entry-ID net delta strictly on `strict_whole` lots and `sweep/sweep` fills.
2. **Repair `COUNCIL FWD_TRAIL` + Arm `+0.5%` Net-Positive Ratchet at `>=+5%` MFE**
   - *Mechanism*: Eliminate negative-offset trailing in `COUNCIL FWD_TRAIL` (`81t`, `21%`W, `-₹169,729.01`), and arm a fee-covering breakeven floor (`>=+0.5%` gross, covering `~₹300/trade` fees) only once trade MFE reaches `>=+5%`.
   - *Expected Benefit*: Directly intercepts the `21` Dec trades that reached `>=+5%` before closing negative (out of `52` total Dec peak-to-loss reversals), while converting `FWD_TRAIL` from a net `-₹169.7k` drain to breakeven/positive.
   - *Runner Risk & Execution Realism*: Deferring activation until `+5%` MFE avoids choking noisy `<200s` entries that mature into `>=20%` runners (`PREM_TRAIL` `+₹396.8k`, `TIME` `+₹383.0k`), though `5%–20%` pullback sensitivity must be verified on `sweep/sweep` exits.
3. **Capital-Capped `COUNCIL SL` Sizing & Volatility-Regime Position Scaling**
   - *Mechanism*: Cap worst-case `COUNCIL SL` risk per trade to `<=15%` of daily ₹1L capital (`<=₹15,000`) via lot-count scaling (not tighter stop distance) whenever stop distance is wide or structural market state is `UNCERTAIN`/`COMPRESSION`/`RANGE` (`174t`, `-₹213,666.47`).
   - *Expected Benefit*: Truncates tail SLs (`-₹82,073`, `-₹45,878`, `-₹37,330`) that currently drive `-₹1,079,388.22` in `COUNCIL SL` losses and `-₹130,756.87` Max DD.
   - *Runner Risk & Execution Realism*: Scaling lots rather than tightening stops preserves `>=20%` runner capture rate (`11` of `25` runners occur in non-trending regimes), though whole-lot quantization (`strict_whole`) limits fractional scaling on small positions.

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`**. Decommission `conductor_v1` immediately from active shadow tracking. It is a `92.6%–93.3%` entry clone of `RAW`/`c20_9v` frozen on `2026-11-16`, loses money both gross and net post-freeze (`-₹96,965.42` net over 23d), depends on a single day (`2026-11-17`) for its entire 45d headline profit, and fails every isolated filter test.

**Pre-Registered OOS Acceptance Bar (only if a deduplicated/repaired twin is ever promoted to testing):**
- **Sample Size**: Minimum `>= 30` consecutive forward sessions (`>= 150` closed trades) strictly post-2026-12-28, evaluated on `strict_whole` lots and `sweep/sweep` exit sensitivity.
- **Pass Criteria**: After-fee net `>= +₹3,000/day`, Ex-best-2-days net `> ₹0`, Max DD `< ₹75,000`, `>=20%` runner rate `>= 7.5%`, and `>=+5%` MFE peak-to-loss reversal rate `< 10%`.
- **Kill Criteria**: Immediate permanent retirement if (1) 20-day rolling OOS net `< ₹0`, (2) Ex-best-2 net `< -₹25,000`, (3) `sweep/sweep`-only net turns negative, or (4) deduplicated-owner twin changes `0` owners or lowers net on common entry IDs.
