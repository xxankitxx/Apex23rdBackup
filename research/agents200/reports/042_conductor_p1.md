<!-- Agent 042 | target=conductor_p1 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:31:55 IST -->

# Independent Forensic Audit — `conductor_p1` (Agent 042)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` | Overfitting Risk: `HIGH`)**

`conductor_p1` fails every structural durability test. Although the 45-day replay prints **+₹408,131.83** net after fees (**+₹9,069.60/day**), **134.6%** of total net P&L (**+₹549,340.05**) originates from just two Early-window outlier days (anchored by `2026-11-17` at **+₹392,925.25**). Excluding those two days, the remaining 43 sessions lose **-₹141,208.22** (**-₹3,283.91/day**). Median daily P&L is **-₹5,125.46** (16 green / 28 red / 1 idle), fees consume **37.9%** of 45d gross (**₹248,959.67** of **+₹657,091.50**), and the book suffers a **-₹954,863.03** regime collapse from Early 22d (**+₹681,497.43**) to Later 23d (**-₹273,365.60** net, **-₹121,007.25** gross). In December (`459` trades), the book loses **-₹302,565.53** at a **46%** win rate, confirming Doc 192 §9's prior label (`Retire: safe now`) and Doc 207/210's filter verdict (`NONE — no candidate qualified`).

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | +408,131.83 | +681,497.43 | -273,365.60 | -118,621.34 | +160,265.82 |
| **Gross P&L (₹)** | +657,091.50 | +778,098.75 | -121,007.25 | -100,288.50 | +351,094.25 |
| **Fees (₹)** | +248,959.67 | +96,601.32 | +152,358.35 | +18,332.84 | +190,828.43 |
| **Avg / Med Day (₹)** | +9,069.60 / -5,125.46 | +30,977.16 / +6,368.08 | -11,885.46 / -14,307.20 | -29,655.34 / -18,758.13 | +5,008.31 / -7,365.95 |
| **G / R / Idle Days** | 16 / 28 / 1 | 12 / 10 / 0 | 4 / 18 / 1 | 0 / 4 / 0 | 9 / 22 / 1 |
| **Ex-Best-2 Net (₹)** | -141,208.22 | +132,157.38 | -359,071.10 | -101,138.01 | -281,138.88 |
| **Max Drawdown (₹)** | -349,537.81 | -67,522.33 | -349,537.81 | -118,621.34 | -304,684.75 |
| **Closes (W/L, Loss%)** | 822 (419/403, 49.0%) | 294 (172/122, 41.5%) | 528 (247/281, 53.2%) | 96 (43/53, 55.2%) | 642 (315/327, 50.9%) |
| **≥20% Runners** | 24 | 12 | 12 | 1 | 18 |
| **Sweep / Touch Legs** | 168 / 944 | 67 / 331 | 101 / 613 | 23 / 95 | 130 / 741 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Code & Policy Tag**: Routed via `apex/engine/conductor.py` (`REGIME_SHADOW` and `regime_admit`) in the `02_conductor_and_summit` cluster (`Forecast main tier`).
- **Doc 209 Exact Mechanic**: *"The `p02_top1` source can be added to the main family under its dated route. Policy tag `p1`."* Rather than acting as a filter or tie-breaker, `p1` injects `p02_top1` stand-alone forecast entries directly alongside the core `conductor` entries (`822` total trades vs `339–350` in `conductor_rg/four/fl/cy`).
- **Unverified Hypothesis**: Test the forecast solely as a tie-breaker on same-side conflicts (risk: discarding a stand-alone forecast winner; falsification bar: reject if fewer conflicts fail to compensate for lost stand-alone net).
- **Prior Baseline (Doc 192 §9, 30-session sweep, 12 Nov–24 Dec)**: Lost `103 of 188`, `7 of 9` losing days, avg `-0.52`, ex-best-2 `-1.24`. Explicit root cause cited: `p02_top1` (`124` trades, `66` lost, `-98%`, nothing before costs), prior label: **`Retire: safe now`**.

---

## 3. 45-Day Replay Stability, Drawdowns & Execution Realism

- **Severe Half-Split Decay**: Trade frequency jumps **+71.8%** per day from Early 22d (`13.4/day`, `294` trades) to Later 23d (`23.0/day`, `528` trades), driving fees from **₹4,390.97/day** to **₹6,624.28/day**. Simultaneously, win rate drops from **58.5%** to **46.8%**, gross P&L flips from **+₹778,098.75** to **-₹121,007.25**, and Max DD expands **5.18×** from **-₹67,522.33** to **-₹349,537.81**. Even though `≥20%` runners stay at `12` in both halves, over-trading and small-loss churn erase all edge in Later 23d (**4/23** green days, **17.4%**).
- **21–24 Dec & Strict Whole**: Late December records **0/4** green days (**-₹118,621.34** net, **-₹29,655.34/day**, `24.0` trades/day). Strict whole-day filtering (32d) slashes net by **60.7%** to **+₹160,265.82** with **-₹281,138.88** ex-best-2 and **-₹304,684.75** Max DD.
- **Defective Day Exclusion**: `2026-10-19` (`+₹188,675.32`, `14` closes) is excluded as defective; stale exits = `1`, gap trades = `0`.
- **Touch-Fill Illusion**: Across `822` trades, fill basis is `touch/touch`: **290 (35.3%)**, `sweep/touch`: **285 (34.7%)**, `touch/sweep`: **79 (9.6%)**, and `sweep/sweep`: **168 (20.4%)**. Thus **79.6%** of trades rely on at least one `touch` fill (944 touch legs vs 168 pure sweep trades), understating live impact costs on top of **₹302.87/trade** average brokerage/taxes.

---

## 4. Trade-Level Forensics

### Exit Reasons (688 of 822 trades shown in exit breakdown)
- **Negative Expectancy Core**: `STOP (premium)` (`212t`, `0% W`, **-₹1,398,632.87**, avg **-₹6,597.32**) exceeds `TARGET (premium)` (`207t`, `100% W`, **+₹1,221,174.49**, avg **+₹5,899.39**) by **-₹177,458.38** net despite near-50% win rate—fees (**₹125,026.13** combined) and adverse slippage guarantee negative expectancy on the base scalp bracket.
- **Council Tail Risk vs Extreme Concentration**: `COUNCIL SL` (`33t`, `0% W`, **-₹668,020.97**, avg **-₹20,243.06**—3.1× a normal premium stop), `COUNCIL FWD_TRAIL` (`68t`, **14.7% W**, **-₹337,455.18**, avg **-₹4,962.58**), `STOP (-10.1% / hard -10%)` (`6t`, **-₹63,090.69**), `COUNCIL STALL` (`25t`, `44% W`, **-₹12,783.97**), and `HOLD-LIMIT` (`15t`, `53.3% W`, **-₹6,305.76**) bleed relentlessly. Conversely, just **17 trades** (`2.1%` of book)—`COUNCIL TP` (`8t`, **+₹508,414.34**, avg **+₹63,551.79**) and `COUNCIL TIME` (`9t`, **+₹392,941.48**, avg **+₹43,660.16**)—generate **+₹901,355.82**, while all other `805` trades lose **-₹493,223.99**. `COUNCIL STALL_LOCK` (`46t`, **+₹285,701.74**) and `COUNCIL BE_LOCK` (`42t`, **+₹153,803.20**) partially cushion losses.

### Regimes, Side, Monthly Drift, Time-of-Day & Hold Duration
- **Regimes (`results_shadow_regimes.csv`, 811t, 44d base +₹369,491.60)**: Profitable only in `DIRECTIONAL` (`194t`, `101/93`, **+₹307,926.08**, strict **+₹244,313.48**, `8` ≥20%), `WARMING` (`50t`, `30/20`, **+₹203,341.29**, strict **+₹74,435.88**), and `RANGE` (`202t`, `106/96`, **+₹137,348.98**, strict **+₹123,332.68**). Destroyed in `UNCERTAIN` (`125t`, `56/69`, **-₹160,196.79**, ex-best **-₹213,591.13**), `BREAKOUT` (`32t`, `14/18`, **-₹88,025.29**, `0` ≥20%), `EXHAUSTION` (`46t`, `22/24`, **-₹28,003.52**), and `COMPRESSION` (`162t`, `81/81`, **-₹2,899.15**, strict **-₹152,287.21**).
- **CE vs PE**: `CE` (`597t`, `52% W`, **+₹352,412.03**, `+₹590.30/t`) vastly outperforms `PE` (`225t`, `48% W`, **+₹55,719.80**, `+₹247.64/t`).
- **Monthly Drift**: `2026-10` (`105t`, `56% W`, **+₹205,940.30**, fees ₹39,561.45) → `2026-11` (`258t`, `58% W`, **+₹504,757.06**, fees ₹77,490.19) → `2026-12` (`459t`, **46% W**, **-₹302,565.53**, fees **₹131,908.03**). Volume more than quadrupled from Oct to Dec as edge inverted.
- **IST Time-of-Day** *(descriptive only—clock cutoffs carry high overfit risk)*: `09:15-09:44` (`108t`, `54% W`, **+₹232,267.70**), `09:45-10:29` (`138t`, `50% W`, **+₹5,500.45**), `10:30-11:59` (`164t`, `46% W`, **-₹126,138.57**), `12:00-13:59` (`279t`, `55% W`, **+₹443,526.22**), `14:00-14:59` (`126t`, `48% W`, **-₹129,786.94**), `15:00+` (`7t`, `29% W`, **-₹17,237.03**).
- **Hold Duration (Core Structural Signal)**: Trades `<600s` (`663t`, **80.7%** of book) lose **-₹532,382.08**: `<30s` (`210t`, `52% W`, **+₹3,292.63** — pure fee churn), `30-119s` (`241t`, **43% W**, **-₹488,884.37**), `120-599s` (`212t`, `51% W`, **-₹46,790.34**). Holds `≥600s` (`159t`, `19.3%`) generate **+₹940,513.91** (`600-1799s`: `127t`, `61% W`, **+₹856,672.24**; `>=1800s`: `32t`, `62% W`, **+₹83,841.67**).
- **Top 5 Winners** (`+₹479,541.55`): `2026-11-17 25400CE` (900s, `COUNCIL TIME`, `+₹110,685.71`); `2026-11-17 25350CE` (900s, `COUNCIL TIME`, `+₹103,281.05`); `2026-11-17 25450PE` (270s, `COUNCIL TP`, `+₹103,166.19`); `2026-10-27 22700CE` (686s, `COUNCIL TP`, `+₹89,214.24`); `2026-10-26 22450CE` (705s, `COUNCIL FWD_TRAIL`, `+₹73,194.36`).
- **Top 5 Losers** (`-₹202,550.10`): `2026-10-27 22700CE` (75s, `COUNCIL SL`, `-₹56,428.91`); `2026-10-27 22750PE` (32s, `COUNCIL SL`, `-₹44,414.85`); `2026-10-27 22700CE` (19.1s, `STOP (premium)`, `-₹35,587.01`); `2026-11-17 25450CE` (9.5s, `STOP (premium)`, `-₹34,875.66`); `2026-12-01 25950PE` (174s, `COUNCIL SL`, `-₹31,243.67`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `200` recorded December paper trades (`10` active days), **89 trades (44.5%)** reached `peak_pts > 0` before closing negative: **18** hit `≥+5%`, **3** hit `≥+10%`, and **1** hit `≥+15%` before reversing. Four of 10 active days turned from a positive closed balance to a red close (`2026-12-23`: `+₹11,427.77` → `-₹11,559.41`; `2026-12-24`: `+₹22,464.33` → `-₹2,436.30`; `2026-12-28`: `+₹520.40` → `-₹22,388.56`; plus 1 additional active day outside the 8-row summary), while `2026-12-22` exploded to `57` trades with `+₹0.00` peak (`-₹51,678.25` gross).

The `2026-12-28` tape (`12` trades, `net_rs`, closed `-₹22,388.56`) exposes three concrete reversal mechanisms:
1. **Unprotected +5% to +17% Dead-Zone**: The `LOCK` mechanism only arms at **+18%** (seen on `10:19:47 25250CE`, armed at `+18%` and exited `+₹16,085.06` after `+40.5%` peak). Meanwhile, `10:02:01 25250PE` peaked at **`+6.00 pts (+5.9%)`**—just shy of `TARGET (premium)` (+5.5%–5.9% on CE winners)—failed to arm protection, then collapsed to `-17.95 pts` via `COUNCIL SL` for **`-₹18,171.33`**.
2. **Post-SL Revenge Re-Entry Cascades**: `25250PE` stopped at `10:14:55`; **2 seconds later** (`10:14:57`) the book entered `25300PE` (`-₹5,230.07` in 18s), then `25350PE` at `10:17:22` (`-₹5,942.14` in **4s**), then `25400PE` at `10:18:29` (`-₹3,654.46` in 26s)—losing **-₹32,997.90** across four consecutive PE stops in 17 minutes.
3. **Sub-Minute Stop Churn**: Six of seven losing trades on Dec 28 had positive peaks (`+0.10` to `+6.00 pts`) before hitting `STOP (premium)` or `COUNCIL SL` in 4s–75s.

---

## 6. Audit of Isolated Rule Tests (Doc 207/209)

None of the six isolated entry filters passed Doc 207/210's dual-half stability and runner-preservation bar (`Base 44d = +₹369,491.60`, Early = `+₹681,497.43`, Later = `-₹312,005.83`):

| Rule | All 44d Δ ₹ | Early 22d Δ ₹ | Later 22d Δ ₹ | Strict 31d Δ ₹ | Ex-Best Δ ₹ | Lost/Add ≥20% | Assessment |
|---|---:|---:|---:|---:|---:|---|---|
| `failed_thrust` | +90,086.71 | **-46,075.31** | +136,162.02 | +87,392.11 | +45,729.46 | 0/0 | Fails Early half (`-₹80.3k` ex-best); Later still `-₹175.8k` |
| `trend_conflict` | +61,526.17 | **-1,459.36** | +62,985.53 | +35,283.60 | +43,124.52 | 0/0 | Hurts Early (`-₹19.9k` ex-best); Later still `-₹249.0k` |
| `premium_refusal` | +10,928.99 | **-33,501.45** | +44,430.44 | +41,818.25 | **-17,220.67** | 0/0 | Hurts Early (+2 red days) & negative ex-best |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | 0/0 | Inert (zero triggers) |
| `failed_followthrough` | **-132,277.66** | **-140,016.81** | +7,739.15 | **-131,531.43** | **-151,633.39** | 0/0 | Severe cash-path destruction (`-₹106.2k`) |
| `unconfirmed_recovery` | **-162,066.62** | **-129,322.17** | **-32,744.45** | **-72,394.88** | **-189,314.73** | **1/0** | Fails both halves & destroys 1 runner |

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks**: On raw 45d avg/day (`+₹9,069.60`), `conductor_p1` beats `conductor` (`+₹4,868.36`, diff `+₹4,201.24`), `futures_only` (`+₹3,091.18`, diff `+₹5,978.42`), and `random_entry` (`-₹3,867.07`, diff `+₹12,936.66`). However, ex-best-2 (**-₹3,283.91/day**) trails `conductor` and `futures_only` and barely beats `random_entry`, while Later 23d (**-₹11,885.46/day**) underperforms `random_entry` by ~**₹8,018/day**. Daily Pearson correlation is low (`0.243` vs `conductor`, `0.116` vs `futures_only`, `-0.132` vs `random_entry`).
- **Clone / Dependency Overlap**: Exact-entry `(day, int_sec, key)` Jaccard overlaps reveal `conductor_p1` is a derivative hybrid: **`conductor_f5` 72.3%** (`666/822` vs `765`), **`p02_top1` 50.1%** (`487/822` vs `638`), **`conductor_rg` 39.5%** (`330/822` vs `344`), **`conductor_four` 39.5%** (`330/822` vs `344`), **`conductor_fl` 39.0%** (`329/822` vs `350`), and **`conductor_cy` 38.2%** (`321/822` vs `339`). It captures ~95% of base `conductor` entries while grafting on ~487 `p02_top1` entries already proven toxic in Doc 192 §9.
- **Overfitting Risk: `HIGH`**. Salvaging this book via IST clock bans (`10:30-11:59` or `14:00+`) or post-hoc regime exclusions (`UNCERTAIN`/`BREAKOUT`/`COMPRESSION`) would curve-fit `45` noisy days dominated by 2 November outliers.

---

## 8. Ranked Concrete Improvement Proposals (If Re-Tested Only as Research Variant)

1. **Remove Stand-Alone `p02_top1` Injection; Restrict `p02_top1` Strictly to Same-Side Tie-Breaker (`regime_admit`)**:
   - *Mechanism*: Stop admitting standalone `p02_top1` trades (`487` overlapping entries) under tag `p1`; allow `p02_top1` only to break ties/select strikes when `conductor` already has an active signal.
   - *Expected Benefit*: Eliminates the `p02_top1` sub-book (`-98%`, `66/124` losses in Doc 192 §9) responsible for December's `23–24 trades/day` fee explosion (`₹152.4k` Later-23d fees) and `2026-12-22`'s `57`-trade meltdown.
   - *Runner Risk & Execution Realism*: Low risk to genuine `conductor` runners (`conductor_rg/four` retain base entries), though stand-alone `p02_top1` runners (e.g., if `2026-11-17` had a `p02_top1`-only entry) would be forfeited—must be verified directly. Cuts fee drag and touch-fill exposure by ~55%.

2. **Post-Stop Strike/Direction Cooldown + Mid-Tier Peak Protection (`+6%`–`+18%` Gap Fix)**:
   - *Mechanism*: Enforce a mechanical post-`STOP`/`COUNCIL SL` cooldown (e.g., block re-entry on the same option side until a new swing structure or minimum 120s reset) AND lower partial breakeven/trail arming from `+18%` to `+6%`–`+8%` (or cap `COUNCIL SL` loss at the standard `STOP (premium)` threshold so `COUNCIL SL` cannot average `-₹20,243/trade`).
   - *Expected Benefit*: Directly attacks the `89/200` Dec peak-to-loss reversals (specifically the `18` trades reaching `≥+5%` that ended red, like Dec 28 `25250PE` `+5.9%` → `-₹18,171.33`) and eliminates revenge-cascade clusters (Dec 28's 4 PE stops in 17 min for `-₹33k`).
   - *Runner Risk & Execution Realism*: Tightening `LOCK` below `+10%` risks shaking out early `≥20%` runners (`24` in 45d) on normal pullbacks; therefore arming only breakeven (`+0.5%` net of fees) at `+7%` while keeping the `10.1%` trailing stop at `+18%` protects `COUNCIL SL` disasters without capping `600s+` winners. Requires `sweep/sweep` slippage testing because tighter stops increase market-exit sensitivity.

3. **Replace `COUNCIL FWD_TRAIL` / Sub-Minute Premature Entries with Confirmation & Sweep-Depth Gate**:
   - *Mechanism*: Audit why `COUNCIL FWD_TRAIL` wins only `14.7%` (`-₹337,455.18` across `68` trades) and why `30-119s` holds lose `-₹488,884.37` (`43% W`), requiring entry liquidity verification (`sweep`-available size) and higher forecast edge margin above round-trip fee cost (`~₹303/trade`).
   - *Expected Benefit*: Eliminates `-₹489k` in premature 30–119s reversals and converts `touch/touch` phantom fills (`35.3%` of book) into realistic fillable entries.
   - *Runner Risk & Execution Realism*: Filtering thin-edge/low-depth entries may miss fast breakout fills (`10:19:47` types), so runner retention (`≥20%` count) must be tracked explicitly under `sweep/sweep` pricing.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Retire `conductor_p1` from live/paper allocation immediately. Its `72.3%` overlap with `conductor_f5` and `50.1%` overlap with the already-retired `p02_top1` add massive fee drag (`₹249k`), tail `COUNCIL SL` losses (`-₹20.2k/trade`), and `-₹302.6k` December bleed for no durable ex-outlier edge.

**Pre-Registered OOS Acceptance Bar (Mandatory if any tie-breaker/cooldown derivative is ever re-tested):**
- **Sample Size**: Minimum **40 consecutive out-of-sample sessions** (≥400 closed trades) with zero overlap with Oct–Dec 2026 in-sample data, evaluated strictly under **`sweep/sweep` (or worst-bid/ask)** net-after-fee fills.
- **Pass Metrics**:
  1. Net P&L > **+₹3,500/day** AND **Ex-Best-2 Net > ₹0** (no single-day >35% dependency).
  2. Median daily P&L **> ₹0**, green days **≥ 50%**, and profit factor **≥ 1.25** after fees.
  3. **Peak-to-loss reversal rate** for trades reaching `≥+5%` MFE reduced to **≤ 15%** (vs `18` trades in Dec), while preserving **≥ 85%** of `≥20%` runners vs base `conductor`.
- **Automatic Kill Criteria**: Immediate permanent retirement if rolling 15-day OOS Max DD breaches **-₹100,000**, rolling 20-day net after fees is **< ₹0**, or daily trade frequency exceeds `18/day` with fee-to-gross ratio `> 30%`.
