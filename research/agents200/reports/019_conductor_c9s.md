<!-- Agent 019 | target=conductor_c9s | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:28:33 IST -->

# Independent Research Audit — Agent #019: `conductor_c9s`

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`, Overfitting Risk: `HIGH`).**  
`conductor_c9s` exhibits classic in-sample selection decay, severe outlier dependence, and near-total clone redundancy (`95.4%` Jaccard with `conductor_cxe`). Although the 45-day headline net looks positive (`+₹344,174.11`), `96.3%` of that profit (`+₹331,535.92`) comes from just two days; excluding them leaves `+₹12,638.19` (`+₹293.91/day`) with a negative median day (`-₹2,687.03`). In the out-of-sample Later 23d window, performance collapses to `-₹174,426.46` (`-₹7,583.76/day`), culminating in `-₹105,148.42` (`0/4` green days) during 21–24 Dec.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| Net After-Fee ₹ | +344,174.11 | +518,600.57 | -174,426.46 | -105,148.42 | +91,822.52 |
| Gross ₹ / Fees ₹ | +448,399.25 / +104,225.14 | +575,383.25 / +56,782.68 | -126,984.00 / +47,442.46 | -99,674.25 / +5,474.17 | +160,364.75 / +68,542.23 |
| Avg / Med Day ₹ | +7,648.31 / -2,687.03 | +23,572.75 / +17,934.92 | -7,583.76 / -4,319.36 | -26,287.10 / -18,108.26 | +2,869.45 / -4,184.44 |
| Ex-Best-2 Net ₹ | +12,638.19 | +187,064.65 | -241,284.05 | -87,811.72 | -196,935.39 |
| Max DD ₹ (vs ₹100k cap) | -209,108.70 | -63,625.09 | -209,108.70 | -105,148.42 | -175,562.17 |
| G / R / Idle Days | 20 / 24 / 1 | 13 / 9 / 0 | 7 / 15 / 1 | 0 / 4 / 0 | 11 / 20 / 1 |
| Closes (W/L, Loss%) | 342 (186/156, 45.6%) | 180 (110/70, 38.9%) | 162 (76/86, 53.1%) | 23 (7/16, 69.6%) | 230 (117/113, 49.1%) |
| ≥20% Runners / Sweep-only | 25 / 136 | 14 / — | 11 / — | 1 / — | 17 / — |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/conductor.py` (`REGIME_SHADOW` L1460–1461 and `shadow_kw` L1470–1474), `conductor_c9s` is configured as `REGIME_SHADOW["c9s"] = {"lead": "c20_9s"}`. On every trade evaluation (`L1900`), `shadow_kw` forwards `lead="c20_9s"` to `regime_admit(...)`. Mechanically, `c9s` runs the live `conductor` (`REGIME_V4`) pool and admission framework verbatim, substituting stale-impulse leader `c20_9s` (created 3 Nov) into the leader slot across **all** sessions (unlike `cxe`, which sets `live_lead_on_expiry: True`).

- **Tested hypothesis**: When a stale pullback is declined, testing the next fresh new extreme with a new impulse anchor (`c20_9s`) should improve leader capture over `st15_c20_9y`/`c20_9y`.
- **Structural flaw verified**: As warned in the prior risk note (*"An extreme can be the final thrust of a trend"*), entering late new extremes exposes the account to immediate terminal reversals (`30–119s` SL blowups) and regime-chasing losses in `BREAKOUT` (`-₹104,969.71`). Notably, `conductor.py` L1450–1452 already recorded that `c9s` was selected on 13 Dec (`docs/132`) as the lone winner of a 10-agent in-sample study and was *"weaker on days 19-36"*, while Doc 192 §9 (30-sess sweep, 12 Nov–24 Dec) independently labeled it `Retire: safe now` (`lost 35 of 67`, `losing days 6 of 9`, cause: `Breakout -44%` and `Leader c20_9s -24%`).

---

## 3. 45-Day Replay Stability & Execution Realism

The replay excludes defective 19 Oct (`+₹123,675.69`, `15` closes) and assumes a ₹1,00,000 daily capital reset (`account_after_fees`).
1. **Severe Half-Split Decay**: Early 22d delivered `+₹518,600.57` (`+₹23,572.75/day`, `38.9%` loss rate), heavily overlapping `c20_9s` construction and boosted by 2026-11-17 (`+₹227,834.46`). Later 23d reversed by `-₹31,156.51/day` to `-₹174,426.46` (`-₹7,583.76/day`), with gross PnL already negative (`-₹126,984.00`), loss rate jumping `+14.2 pp` to `53.1%`, and `15` red days vs `7` green.
2. **Lottery-Ticket Skew**: Ex-best-2 drops All 45d by `96.3%` (`+₹344,174.11` → `+₹12,638.19`), flips Later 23d to `-₹241,284.05`, and collapses Strict Whole (32d) from `+₹91,822.52` to **`-₹196,935.39`** (with `20` red vs `11` green days and `-₹4,184.44` median day).
3. **Fees & Touch-Fill Reliance**: Fees totaled `+₹104,225.14` (`23.2%` of 45d gross; `42.7%` of Strict Whole gross). Across 342 closes (`1` stale exit, `0` gap trades), only **`136` (`39.8%`)** had `sweep/sweep` depth fills; **`206` (`60.2%`)** relied on at least one `touch` leg (`72` `sweep/touch`, `61` `touch/sweep`, `73` `touch/touch`). Realized sweep execution in thin late-day or fast-SL tape will underperform headline net.

---

## 4. Trade-Level Forensics

### Exit Reasons & Cost Sinks
| Exit Reason | N | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL SL` | 41 | 0.0% | -834,590.42 | -20,355.86 | +13,087.92 |
| `COUNCIL FWD_TRAIL` | 71 | 14.1% | -353,044.65 | -4,972.46 | +19,701.90 |
| `STOP (-10.1%/-10.2%)` (3 tiers) | 15 | 0.0% | -152,098.07 | -10,139.87 | +3,901.32 |
| `COUNCIL STALL_LOCK` | 56 | 100.0% | +352,218.92 | +6,289.62 | +15,876.08 |
| `COUNCIL TIME` | 9 | 88.9% | +302,279.37 | +33,586.60 | +4,208.63 |
| `COUNCIL GIVEBACK` | 5 | 100.0% | +211,319.64 | +42,263.93 | +1,812.11 |
| `TARGET (+20.1%/+20.2%)` | 9 | 100.0% | +165,945.10 | +18,438.34 | +2,840.40 |
| `COUNCIL BE_LOCK` | 49 | 98.0% | +149,356.82 | +3,048.10 | +16,965.18 |
| `TIME (max hold 30 min)` | 17 | 58.8% | +21,545.69 | +1,267.39 | +4,863.81 |

Two council exits destroy the book: **`COUNCIL SL`** (`-₹834,590.42`, losing `~2x` as much per trade as `-10%` hard `STOP` exits) and **`COUNCIL FWD_TRAIL`** (`71` trades = `20.8%` of all trades, **`85.9%` loss rate**, `-₹353,044.65`). Combined, these `112` exits lose `-₹1,187,635.07`. Meanwhile, remaining unlisted exits include `COUNCIL PREM_TRAIL`, which produced 3 of the top 5 individual winners.

### Regimes, Side, Monthly Drift, IST Clock & Hold Duration
- **Regimes (`results_shadow_regimes.csv`, 336t)**: Edge exists solely in `DIRECTIONAL` (`109t`, `57.8%W`, `+₹258,159.85`, strict `+₹198,518.38`, `8` runners) and `WARMING` (`45t`, `64.4%W`, `+₹230,028.97`, strict `+₹73,005.95`, `4` runners). All other 5 regimes lose net (`-₹158,916.76` combined): `BREAKOUT` is catastrophic (`10t`, `4W/6L`, **`-₹104,969.71`**, `0` runners, strict `-₹43,193.36`), followed by `RANGE` (`56t`, `-₹24,359.55`, strict `-₹52,001.39`), `UNCERTAIN` (`50t`, `-₹21,665.27`), `COMPRESSION` (`57t`, `-₹5,335.15`, strict **`-₹111,295.80`**), and `EXHAUSTION` (`9t`, `-₹2,587.08`). Note `COMPRESSION`/`RANGE`/`UNCERTAIN` still hold `12` of the `25` ≥20% runners.
- **CE vs PE**: `CE` (`163t`, `57%W`, `+₹296,560.88`) drives `86.2%` of total net; `PE` (`179t`, `52%W`, `+₹47,613.23`) contributes just `+₹266.00/trade`.
- **Monthly drift**: `2026-10` `+₹190,235.82` (`78t`, `60%W`), `2026-11` `+₹344,369.58` (`140t`, `59%W`), **`2026-12` `-₹190,431.29` (`124t`, `46%W`, fees `+₹36,683.54`)**.
- **IST Time-of-Day**: Gains cluster in `09:15–09:44` (`56t`, `64%W`, `+₹274,916.44`) and `12:00–13:59` (`101t`, `58%W`, `+₹308,948.30`), while `10:30–11:59` (`68t`, `51%W`, `-₹74,407.53`) and `14:00–14:59` (`38t`, `53%W`, `-₹167,559.24`) bleed heavily. *Caution*: hard-coding clock walls (`10:30–11:59` / `14:00+`) is high-overfit risk unless tied to structural expiry/theta mechanics.
- **Hold Duration**: Trades closing `<600s` (`184t`) lost **`-₹632,881.46`** (`30–119s`: `38t`, **`21%W`**, `-₹399,547.54`; `120–599s`: `142t`, `50%W`, `-₹233,128.98`), whereas `600–1799s` (`117t`, `65%W`, `+₹844,835.87`) and `>=1800s` (`41t`, `68%W`, `+₹132,219.70`) carried all profit. Because hold duration is ex-post, the `30–119s` collapse reflects immediate entry-timing failures on terminal thrusts rather than premature exits.
- **Top 5 Winners / Losers**: Winners: `2026-11-17 25450PE` (`308s`, `PREM_TRAIL`, `+₹93,168.75`), `2026-12-08 26150PE` (`754s`, `PREM_TRAIL`, `+₹87,784.29`), `2026-11-17 25400CE` (`900s`, `COUNCIL TIME`, `+₹86,551.76`), `2026-12-08 25950CE` (`844s`, `PREM_TRAIL`, `+₹85,031.80`), `2026-11-17 25350CE` (`900s`, `COUNCIL TIME`, `+₹79,298.35`). Losers (all `COUNCIL SL`, 4 of 5 dying in `32–81s`): `2026-11-17 25450CE` (`390s`, `-₹72,251.08`), `2026-12-08 26050PE` (`42s`, `-₹39,679.89`), `2026-10-27 22700CE` (`75s`, `-₹38,865.24`), `2026-10-27 22750PE` (`32s`, `-₹38,627.77`), `2026-12-01 25900PE` (`81s`, `-₹32,414.03`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `70` December live paper trades (`10` active days), **`35` trades (`50.0%`)** achieved `peak_pts > 0` before closing negative: **`16` (`22.9%`) reached `≥+5%`**, `3` reached `≥+10%`, and `1` reached `≥+15%`. On **`3` Dec days**, closed daily equity went `>0` before finishing `<0` (e.g., `2026-12-23` hit `+₹8,273.40` peak and closed `-₹16,774.95`; `2026-12-24` peaked at `+₹29,737.73` and closed `+₹12,058.77`).

The `2026-12-28` session exposes the exact exit-architecture gap:
- `09:21:00` `25300PE`: peaked `+12.80 pts (+10.4%)`, dropped `-12.75`, saved only at `+₹221.98` via `COUNCIL BE_LOCK`.
- `10:02:01` `25250PE`: peaked **`+6.00 pts (+5.9%)`**, reversed `-17.95 pts` into `COUNCIL SL` for **`-₹19,468.24`**.
- `10:19:47` `25250CE`: peaked `+55.65 pts (+40.5%)`, closed `+₹20,694.28` (`LOCK` armed only at **`+18%`**).

Because `LOCK` requires `+18%` MFE to arm, stale-impulse entries that briefly pop `+5%` to `+15%` fail to lock gains and bleed back through `COUNCIL FWD_TRAIL` (`14.1%` win) or full `COUNCIL SL`.

---

## 6. Audit of Isolated Rule Tests (Doc 207/209)

None of the six isolated rules (`results_shadow_comparison.csv`, 44d base `+₹329,272.06`, Early `+₹518,545.42`, Later `-₹189,273.36`, Strict `+₹76,920.47`) salvaged `conductor_c9s`:
- **`trend_conflict`** (Doc 207/210 selected): Improved All (`+₹56,253.59`), Early (`+₹69,087.25`), and Strict (`+₹41,247.98`) with `0/0` runners lost, **but failed Later 22d (`-₹12,833.66` net; `-₹31,332.30` ex-best; Direct `-₹5,630.32`; AvoidedL/RefusedW `13/15`)**.
- **`failed_thrust`**: Only rule positive in both Early (`+₹6,542.69`), Later (`+₹6,187.62`), Strict (`+₹1,471.47`), and Stress (`+₹19,064.92`) with `0/0` runners lost. **However**, AvoidedL/RefusedW is `8/7` (coin flip), Strict Direct PnL is `-₹2,703.84` (dependent on `+₹4,175.31` CashPath), **ExBest Δ is negative on every single split** (All `-₹4,354.47`, Early `-₹6,034.54`, Later `-₹10,897.16`, Strict `-₹11,105.76`), and Later 22d still loses `-₹183,085.74`.
- **`failed_followthrough`** (`-₹79,361.35` All, `0/0` AvoidedL/RefusedW), **`unconfirmed_recovery`** (`-₹137,811.99` All, `27/39` AvoidedL/RefusedW), **`premium_refusal`** (`-₹38,262.50` All), and **`spread_toll`** (`₹0.00`) all failed or were inert. None verified standalone profitability on `sweep/sweep` fills.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

| Benchmark (45d Avg/day) | Benchmark ₹ | `c9s` Spread ₹ | Daily Pearson Corr |
|---|---:|---:|---:|
| `conductor` (account after fees) | +4,868.36 | +2,779.95 | 0.414 |
| `futures_only` (rule after fees) | +3,091.18 | +4,557.13 | 0.260 |
| `random_entry` (rule after fees) | -3,867.07 | +11,515.38 | -0.226 |

While `c9s` (`+₹7,648.31/day`) beats controls on the 45d mean, that apparent edge evaporates once outlier/execution adjustments are applied: Strict Whole (`+₹2,869.45/day`) trails both `conductor` and `futures_only`, and Later 23d (`-₹7,583.76/day`) loses nearly twice as fast as `random_entry` (`-₹3,867.07/day`).  
**Clone Overlap (`(day, int_sec, key)` Jaccard)**: **`conductor_cxe` (`95.4%`, `332/342`)**, `conductor_cy` (`86.6%`, `316/342`), `conductor_rg` (`84.4%`, `314/342`), `conductor_four` (`84.4%`, `314/342`), `conductor_fl` (`82.6%`, `313/342`), `conductor_ts` (`68.2%`, `311/342`). `c9s` is functionally an unhedged expiry-day twin of `cxe` and shares >84% of its trades with `four`/`cy`/`rg`.

---

## 8. Ranked Concrete Improvement Proposals

1. **Veto `BREAKOUT` Regime Entries in `c9s` (`regime_admit` / `shadow_kw`)**  
   - *Mechanism*: Block `c20_9s` and pool admissions when regime is `BREAKOUT`.  
   - *Expected Benefit*: Eliminates `-₹104,969.71` (`-₹43,193.36` strict) across 10 trades (`-₹10,496.97/trade`), directly removing late-thrust chasers matching Doc 192 §9's `-44%` Breakout diagnosis.  
   - *Runner Risk*: `0` of `25` ≥20% runners occurred in `BREAKOUT` in-sample (low runner-destruction risk, though OOS breakout runners remain possible).  
   - *Execution/Fee Realism*: Pure entry filter; reduces gross turnover and sweep slippage without adding exit complexity.

2. **Intermediate Profit Lock at `+8–10%` MFE + `COUNCIL FWD_TRAIL` Diagnostic**  
   - *Mechanism*: Bridge the dead zone between `+5%` MFE and the `+18%` `LOCK` arming threshold by ratcheting stop floor to `entry + round-trip fees (~1.5%)` once `+9%` MFE is reached, and tighten/replace `COUNCIL FWD_TRAIL` (`14.1%` win, `-₹353,044.65`).  
   - *Expected Benefit*: Targets Dec's `35/70` peak-to-loss reversals (`16` at `≥+5%` MFE) and stops `+6%` pops from becoming `-₹19k` `COUNCIL SL` losses.  
   - *Runner Risk*: **High** — `12` of `25` ≥20% runners occur in `DIRECTIONAL`/`WARMING` where 5–8% option pullbacks are common; premature BE-locks can clip `+20–40%` winners.  
   - *Execution/Fee Realism*: Average fee is `₹304.75/trade`; floor must clear fees + 1-tick sweep exit slippage to avoid scratch-bleed.

3. **Cap Initial Risk at `-10%` Hard Stop & Consolidate `c9s` into `cxe` (Eliminating `30–119s` `COUNCIL SL` Bleed)**  
   - *Mechanism*: Audit why `COUNCIL SL` averages `-₹20,355.86` (`41t`, `-₹834,590.42`) vs `-₹10,139.87` for `-10%` hard `STOP`, enforce `-10%` max premium risk on `c20_9s` entries (and stricter confirmation on `PE`, `+₹266/trade`), and retire redundant `c9s` in favor of `cxe` (`95.4%` overlap) if expiry-day live leader holds up.  
   - *Expected Benefit*: Halving `COUNCIL SL` loss size directly addresses the `32–81s` blowups (`-₹32k` to `-₹40k` each).  
   - *Runner Risk*: Moderate — tighter hard stops risk shaking out entries with initial `-7%` to `-10%` heat (like Dec 28 `25250CE` at `-6.60` pts before `+40.5%` gain).  
   - *Execution/Fee Realism*: Fast market-order SL exits suffer severe sweep slippage; must be validated exclusively on `strict whole` + `sweep/sweep` fills (never touch).

---

## 9. Final Recommendation & Pre-Registered OOS Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Retire `conductor_c9s` from active shadow tracking (consistent with Doc 192 §9 `Retire: safe now`) or, at most, retain it solely if consolidated into a `BREAKOUT`-vetoed test; do **not** promote to live capital.

If any patched variant (e.g., Proposal #1 `BREAKOUT`-vetoed `c9s`) is run as a final pre-registered paper test, it must satisfy **all** criteria below on `strict whole`, `sweep/sweep`-adjusted `account_after_fees`:
- **Sample Size**: `N ≥ 30` consecutive post-2026-12-28 trading days (`≥ 180` closed trades), zero parameter changes mid-test.
- **Acceptance Bar**: (1) Net PnL `> ₹0` **and** Ex-best-2 Net `> +₹50,000`; (2) Median day `≥ ₹0` and beats both `conductor` and `conductor_cxe` by `≥ +₹1,500/day`; (3) `≥20%` runner rate `≥ 7.0%` with Dec-style `≥+5%` peak-to-loss reversals `< 12%` (down from `22.9%`).
- **Hard Kill Criteria**: Terminate permanently if (a) 15-session rolling net `< -₹75,000` or Max DD breaches `-₹100,000`, (b) `COUNCIL SL + FWD_TRAIL` losses exceed lock/trail gains over any 20-trade block, or (c) OOS entry Jaccard with `cxe` stays `> 90%` without statistically outperforming `cxe` after fees.
