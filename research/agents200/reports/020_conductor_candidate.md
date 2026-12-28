<!-- Agent 020 | target=conductor_candidate | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:27:58 IST -->

# Agent 020 Forensic Report — `conductor_candidate` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`)**

`conductor_candidate` is an unviable, stale pool snapshot whose `+₹532,899.89` 45-day headline net P&L is an artifact of early-sample tail concentration (`2026-11-17` alone: `+₹282,183.03`; top 2 days: `82.9%` of total net) combined with `60.3%` touch-fill reliance (`216/358` trades). Out-of-sample after its hardcoded `2026-11-17` freeze date, the book implodes (`Later 23d`: `-₹200,697.15`, `58.2%` loss rate; `21–24 Dec`: `-₹119,655.75`, `75.0%` loss rate). Zero isolated entry rules qualified in Doc 207/210, and the book shares `71.3%–72.9%` entry overlap with existing `c20_9*`/`RAW`/`conductor_v1` books.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (After Fees) ₹** | `+532,899.89` | `+733,597.04` | `-200,697.15` | `-119,655.75` | `+160,157.65` |
| **Gross P&L ₹** | `+643,240.00` | `+795,242.50` | `-152,002.50` | `-116,623.00` | `+233,652.25` |
| **Fees ₹** | `+110,340.11` | `+61,645.46` | `+48,694.65` | `+3,032.75` | `+73,494.60` |
| **Avg / Median Day ₹** | `+11,842.22` / `-2,754.84` | `+33,345.32` / `+93.34` | `-8,725.96` / `-8,871.21` | `-29,913.94` / `-21,162.67` | `+5,004.93` / `-4,703.35` |
| **G / R / Idle Days** | `17 / 26 / 2` | `11 / 11 / 0` | `6 / 15 / 2` | `0 / 3 / 1` | `10 / 20 / 2` |
| **Ex-Best-2 Days ₹** | `+90,991.76` | `+291,688.91` | `-299,654.42` | `-105,065.51` | `-211,774.53` |
| **Max Drawdown ₹** | `-203,430.53` | `-45,453.85` | `-203,430.53` | `-119,655.75` | `-162,167.90` |
| **Closes (W/L/F, Loss%)** | `358 (187/171/0, 47.8%)` | `188 (116/72/0, 38.3%)` | `170 (71/99/0, 58.2%)` | `20 (5/15/0, 75.0%)` | `247 (121/126/0, 51.0%)` |
| **≥20% Runners** | `31` | `17` | `14` | `1` | `19` |
| **Sweep / Touch Counts** | `142 / 265` | `61 / 158` | `81 / 107` | `15 / 5` | `110 / 165` |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py` (`shadow_members`, lines `1698–1700`), `policy == "candidate"` executes:
```python
proposed = dict(load_pool(), activation_decisions=[])
return sorted(active_entries(proposed, day, "2026-11-17"), key=lambda e: priority_key(e, order))
```
- **Role**: Shadow candidate-pool evaluator (`Cluster 02_conductor_and_summit`, Family: Candidate pool). It takes the `pool.json` roster, strips all `activation_decisions` (`[]`), and evaluates `active_entries(proposed, day, "2026-11-17")` using a **hardcoded `asof="2026-11-17"`** date, sorted by `priority_key(e, order)`.
- **Structural Flaw / Prior Doc 192 Baseline**: Because `activation_decisions` are cleared and `asof` is frozen at `"2026-11-17"`, the account runs a static mid-November plan regardless of subsequent pool activations/retirements. Doc 192 §9 (30-session sweep, 12 Nov–24 Dec) already flagged it: lost `119 of 204` trades, `19 of 26` losing days, avg `+0.43`, ex-best-2 `-0.39`, prior label `Retire: safe now` (*"Frozen 16 Nov plan; one day (+503 %) carries it"*).
- **Prior Hypothesis (Unverified)**: Doc 209 proposed attributing candidate differences one membership row at a time while holding unchanged member order fixed, rejecting rows that lose net after slot displacement or lack an independent trigger.

---

## 3. 45-Day Replay Stability, Outliers & Execution Realism

- **Severe In-Sample vs. Out-of-Sample Split**:
  - **Early 22d (≤20 Nov, pre-/at-freeze)**: `+₹733,597.04` net (`+₹33,345.32/day`), `38.3%` loss rate, Max DD `-₹45,453.85`. Even here, median day was barely positive (`+₹93.34`), and top 2 days generated `+₹441,908.13` (`60.2%` of Early net).
  - **Later 23d (≥23 Nov, true OOS)**: `-₹200,697.15` net (`-₹8,725.96/day`, median `-₹8,871.21/day`), `58.2%` loss rate, `15/23` red days, Ex-best-2 `-₹299,654.42`, Max DD `-₹203,430.53`. Avg/day collapsed by `-₹42,071.28/day` vs Early 22d despite still catching `14` `≥20%` runners.
  - **21–24 Dec**: `-₹119,655.75` net (`-₹29,913.94/day`), `0` green days (`0/3/1`), `75.0%` loss rate, worst day `2026-12-22` (`-₹77,330.42`).
  - **Strict Whole-Day (32d)**: Net `+₹160,157.65`, median `-₹4,703.35/day`, `10/20/2` G/R/I, and **Ex-best-2 `-₹211,774.53`** — proving the strategy loses money on normal days even when restricted to strict whole sessions.
- **Defects & Fill Quality**: Excludes defective `19 Oct` (`+₹178,826.22` over `17` closes); `0` stale exits, `0` gap trades. However, fill-basis counts reveal heavy touch optimism: only `142/358` (`39.7%`) are `sweep/sweep`; `216/358` (`60.3%`) use `touch` on entry, exit, or both (`touch/sweep: 71`, `sweep/touch: 96`, `touch/touch: 49`). Notice touch contamination was highest in Early 22d (`61/158` Sweep/Touch vs Later `81/107`).
- **Fee Drag**: Total fees `+₹110,340.11` consume `17.2%` of gross (`+₹643,240.00 → +₹532,899.89`). In Later 23d, gross trading already lost `-₹152,002.50` before `+₹48,694.65` in fees pushed net to `-₹200,697.15`.

---

## 4. Trade-Level Forensics

### Exit Reasons (Top 12 Shown: 311 of 358 Closes)
| Exit Reason | N | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL SL` | 54 | 0.0% | `-956,388.49` | `-17,710.90` | `+15,503.74` |
| `COUNCIL FWD_TRAIL` | 73 | 21.9% | `-165,130.51` | `-2,262.06` | `+19,244.51` |
| `TRAIL` | 17 | 11.8% | `-102,955.76` | `-6,056.22` | `+5,215.26` |
| `STOP (-10.1% / -10.0% hard)` | 8 | 0.0% | `-90,568.32` | `-11,321.04` | `+2,295.07` |
| `COUNCIL STALL` | 32 | 37.5% | `-23,709.50` | `-740.92` | `+9,393.25` |
| `COUNCIL PREM_TRAIL` | 6 | 100.0% | `+408,514.98` | `+68,085.83` | `+2,587.27` |
| `COUNCIL TIME` | 13 | 100.0% | `+392,540.47` | `+30,195.42` | `+5,685.28` |
| `COUNCIL STALL_LOCK` | 40 | 100.0% | `+232,701.47` | `+5,817.54` | `+11,409.28` |
| `COUNCIL GIVEBACK` | 5 | 100.0% | `+232,169.05` | `+46,433.81` | `+1,980.45` |
| `COUNCIL BE_LOCK` | 56 | 98.2% | `+202,206.40` | `+3,610.83` | `+19,729.60` |
| `TAKEOVER by st15_c20_9y` | 7 | 85.7% | `+29,666.49` | `+4,238.07` | `+1,852.01` |

The entire book relies on `24` right-tail exits (`PREM_TRAIL` + `TIME` + `GIVEBACK` = `+1,033,224.50`), while `144` stop/trail failures (`COUNCIL SL`, `COUNCIL FWD_TRAIL`, `TRAIL`) hemorrhage `-1,224,474.76`.

### Regimes, Side, Monthly Drift, IST Window & Hold Duration
- **Regimes**: Edge is confined to `DIRECTIONAL` (`114t, 62W/52L, +₹377,256.42`, Ex-best `+₹132,330.22`, Strict `+₹232,217.75`) and `WARMING` (`28t, 19W/9L, +₹247,553.64`, Ex-best `+₹132,936.06`, Strict `+₹86,990.20`). All other 5 regimes lose money or turn negative ex-best: `COMPRESSION` (`71t, +₹13,131.46` net, **`-₹63,596.03` ex-best**, **`-₹148,007.25` strict**), `UNCERTAIN` (`73t, -₹10,065.89`), `RANGE` (`52t, -₹27,365.40`), `BREAKOUT` (`11t, 3W/8L, -₹54,199.15`), `EXHAUSTION` (`9t, 2W/7L, -₹13,411.19`).
- **CE vs PE**: `CE` (`175t, 55%W, +₹391,865.77`) outperforms `PE` (`183t, 50%W, +₹141,034.12`).
- **Monthly Decay**: `2026-10` (`74t, 62%W, +₹224,335.07`) → `2026-11` (`162t, 54%W, +₹469,620.74`) → `2026-12` (`122t, 44%W, -₹161,055.92`, fees `+₹37,380.42`).
- **Hold Duration**: Structural separation — holds `<600s` lose `-₹614,943.03` (`<30s`: `13t, 38%W, -₹44,662.63`; `30–119s`: `44t, 18%W, -₹442,029.33`; `120–599s`: `170t, 51%W, -₹128,251.07`), whereas `600–1799s` (`123t, 65%W, +₹964,404.35`) and `≥1800s` (`8t, 100%W, +₹183,438.57`) generate `+₹1,147,842.92`.
- **Entry IST**: `09:15–09:44` (`31t, 65%W, +₹156,110.93`), `09:45–10:29` (`56t, 39%W, -₹18,610.86`), `10:30–11:59` (`99t, 57%W, +₹112,856.93`), `12:00–13:59` (`125t, 57%W, +₹491,174.65`), `14:00–14:59` (`47t, 38%W, -₹208,631.76`). Late-day `14:00–14:59` losses reflect insufficient remaining session time for `≥600s` trend holds rather than an arbitrary clock anomaly; hard-coding clock walls would be high-overfit.
- **Top 5 Winners**: `2026-11-17 25450PE` (`308s PREM_TRAIL +₹108,351.13`), `2026-11-17 25400CE` (`900s TIME +₹100,809.50`), `2026-11-17 25350CE` (`900s TIME +₹93,628.88`), `2026-12-08 26150PE` (`754s PREM_TRAIL +₹93,443.62`), `2026-10-26 22450CE` (`705s FWD_TRAIL +₹82,349.56`).
- **Top 5 Losers** (all `COUNCIL SL`): `2026-11-17 25450CE` (`390s -₹83,798.74`), `2026-12-08 26050PE` (`42s -₹42,860.12`), `2026-12-01 25900PE` (`81s -₹40,389.48`), `2026-11-09 24900CE` (`194s -₹40,241.56`), `2026-12-08 26050PE` (`315s -₹35,288.27`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `127` Dec trades (`17` active days), **`64` trades (`50.4%`)** had `peak_pts > 0` before closing negative:
- **`26`** reached `≥+5%` peak before reversing to loss (`20.5%` of all Dec trades)
- **`5`** reached `≥+10%` peak before reversing to loss
- **`2`** reached `≥+15%` peak before reversing to loss
- **`5` Dec days** had a closed daily balance `> 0` that ended `< 0`.

In the `16–28 Dec` paper ledger:
- `2026-12-16` (`3t`): peak `+₹20,702.50` → close `+₹12,922.00` (`pnl_rs(gross)`).
- `2026-12-17` (`3t`): peak `+₹4,784.00` → close `+₹214.50` (`95.5%` giveback).
- `2026-12-18` (`3t`): closed peak `+₹4,153.50` → close **`-₹2,037.75`** (closed-day positive-to-negative reversal).
- `2026-12-21` (`2t`, `-₹27,924.00`), `2026-12-22` (`16t`, `-₹65,305.50` gross / `-₹77,330.42` net), `2026-12-24` (`1t`, `-₹14,590.24` net) all had `+₹0.00` closed peak; `2026-12-23` and `2026-12-28` had `0` closes.

**Autopsy**: Two failure modes explain the peak-to-loss bleed: (1) `COUNCIL BE_LOCK` / `STALL_LOCK` failed to arm fast enough on `5%–15%+` spikes, letting `COUNCIL FWD_TRAIL` (`21.9%` W, `-₹165,130.51`) and `COUNCIL SL` (`-₹956,388.49`) ride round-trips back into deep losses; and (2) absence of a daily churn/loss circuit breaker permitted `16` losing trades on `2026-12-22` alone.

---

## 6. Audit of Isolated Rule Tests (Doc 207/209/210)

Doc 207/210 verdict: **`NONE` — `no candidate qualified`**.

| Rule | All Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | Lost/Add ≥20% | Early ExBest Δ / Later ExBest Δ |
|---|---:|---:|---:|---:|---|---:|
| `failed_followthrough` | `-176,329.05` | `-227,157.87` | `+50,828.82` | `-95,198.77` | `1 / 0` | `-238,449.49` / `+35,747.96` |
| `failed_thrust` | `+29,537.60` | `+6,756.44` | `+22,781.16` | `+33,056.49` | `1 / 0` | **`-7,675.04`** / `+8,190.92` |
| `premium_refusal` | `-5,226.74` | `-5,226.74` | `+0.00` | `-5,226.74` | `0 / 0` | `-5,226.74` / `+0.00` |
| `spread_toll` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `0 / 0` | `+0.00` / `+0.00` |
| `trend_conflict` | `+48,694.72` | `+45,971.32` | `+2,723.40` | `+48,312.10` | **`2 / 0`** | `+25,369.78` / **`-11,844.49`** |
| `unconfirmed_recovery` | `-201,025.59` | `-161,415.91` | `-39,609.68` | `-46,834.24` | `4 / 0` | `-181,866.01` / `-53,722.27` |

None passed: `spread_toll` was inert (`0` trades); `failed_followthrough`, `premium_refusal`, and `unconfirmed_recovery` destroyed net P&L (`unconfirmed_recovery` killed `4` runners and refused `43` winners vs `25` losers avoided); `failed_thrust` looked positive on headline Δ but killed `1` `≥20%` runner and worsened Early `ExBest` (`-₹7,675.04`, Early CashPath `-₹32,727.21`); `trend_conflict` killed `2` `≥20%` runners (`AvoidedL/RefusedW = 26/28`) and worsened Later `ExBest` (`-₹11,844.49`).

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day)**: `conductor_candidate` `+₹11,842.22` vs `conductor` `+₹4,868.36` (`+₹6,973.86`), `futures_only` `+₹3,091.18` (`+₹8,751.04`), `random_entry` `-₹3,867.07` (`+₹15,709.29`). **However**, in Later 23d (`-₹8,725.96/day`) and 21–24 Dec (`-₹29,913.94/day`), `conductor_candidate` dramatically trails even `random_entry`.
- **Daily Pearson Correlation**: `-0.043` vs `conductor`, `-0.056` vs `futures_only`, `-0.161` vs `random_entry`.
- **Clone Overlap (`≥25%` exact-entry `(day, int_sec, key)` Jaccard)**: `st15_c20_9y` **`72.9%`** (`263/358` vs `266`), `ts_c20_9y` **`72.5%`** (`263/358` vs `268`), `c20_9v` **`71.8%`** (`267/358` vs `281`), `c20_9x` **`71.7%`** (`266/358` vs `279`), `RAW` **`71.7%`** (`266/358` vs `279`), `conductor_v1` **`71.3%`** (`271/358` vs `293`). It provides almost no independent signal diversity beyond existing `c20_9*` / `conductor_v1` books.
- **Overfitting Risk: `HIGH`** — driven by frozen `"2026-11-17"` as-of selection coinciding with the `+₹282,183.03` peak day, `82.9%` profit concentration in 2 days, `-₹211,774.53` Strict ex-best-2, `60.3%` touch-fill reliance, and total OOS collapse (`-₹200,697.15` Later 23d).

---

## 8. Ranked Concrete Improvement Proposals (If Re-Tested Post-Retirement)

1. **Dynamic Pool Governance & Sequential Row-Displacement Pruning (Structural Fix)**:
   - *Mechanism*: Remove hardcoded `asof="2026-11-17"` and `activation_decisions=[]` in `apex/engine/conductor.py:1699–1700`, evaluating `asof=day` dynamically and pruning any pool member whose leave-one-out marginal contribution (after slot displacement and fees) is `≤ 0` on rolling ex-best-2 OOS windows.
   - *Expected Benefit*: Eliminates stale post-Nov-17 members driving Later 23d losses (`-₹200,697.15`) and reduces `72.9%` clone redundancy.
   - *Runner Risk & Fee Realism*: Moderate runner risk if an outlier generator is pruned; mitigated by testing on `sweep/sweep` net after fees (`₹110,340.11` baseline fee drag).
2. **MFE-Gated Breakeven Ratchet After `+5%` to `+8%` Peak (Peak-to-Loss Defense)**:
   - *Mechanism*: Address the `64/127` Dec peak-to-loss reversals (`26 ≥+5%`, `5 ≥+10%`) and `COUNCIL FWD_TRAIL` (`-₹165,130.51`) by locking stop to `+0.5%` (covering fees/slippage) once MFE hits `+5%`–`+8%`, while leaving `≥+15%` trailing thresholds wide to preserve `PREM_TRAIL`/`TIME` runners.
   - *Expected Benefit*: Converts full `-₹17.7k` `COUNCIL SL` hits on trades that already proved right directionally into small scratches/wins.
   - *Runner Risk & Fee Realism*: **Moderate–High** — retests near entry before `≥600s` trend expansion (`+₹1.15M` bucket) can get stopped out; must verify `sweep/sweep` fills (touch-triggered BE locks exaggerate fill quality).
3. **Structural Runway, Regime & Daily Churn Circuit Breaker (No Arbitrary Clock Walls)**:
   - *Mechanism*: Replace any ad-hoc `14:00–14:59` cutoff with (a) a structural EOD-runway gate requiring enough remaining session time for `≥600s` median runner maturation, (b) suppression of `BREAKOUT`, `EXHAUSTION`, `RANGE`, and unconfirmed `COMPRESSION` entries (`-₹148,007.25` strict `COMPRESSION` drag), and (c) a daily `3`-consecutive-`SL` or `-2R` halt to prevent `2026-12-22`-style `16`-trade `-₹77,330.42` spirals.
   - *Expected Benefit*: Cuts `-₹208,631.76` late-session bleed and `-₹48,694.65` Later-23d fee churn via structural risk controls.
   - *Runner Risk & Fee Realism*: Low in `BREAKOUT`/`EXHAUSTION` (`1` runner in `20` trades), moderate in `RANGE`/`COMPRESSION` (`9` runners); reduces real exchange/slippage fees directly.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Do not allocate live capital or keep `conductor_candidate` active in shadow evaluation as a frozen `2026-11-17` snapshot. Its `72.9%` overlap with `st15_c20_9y` and `71.3%` overlap with `conductor_v1` make it redundant, and its true OOS record (`-₹200,697.15` Later 23d, `-₹119,655.75` Dec 21–24) fails every durability check.

**Pre-Registered OOS Acceptance Bar (if a structurally rebuilt replacement is ever re-submitted)**:
- **Sample**: `≥ 30` consecutive strict whole trading days and `≥ 150` trades post-freeze, settled strictly on **`sweep/sweep` account-after-fees** (zero touch-fill credit).
- **Pass Criteria (all required)**: (1) Net OOS `> ₹0` **and** Ex-best-2 Net `> ₹0`; (2) Median daily P&L `> ₹0` with `≥ 48%` green days; (3) Max DD `< 50%` of Ex-best-2 Net and `< ₹75,000`; (4) `≥ 85%` retention of `≥20%` runner rate, outperforming `conductor` (`+₹4,868.36/day`) with Jaccard overlap `< 50%` vs `st15_c20_9y`/`conductor_v1`.
- **Kill Criteria**: Immediate permanent retirement if any rolling 15-day OOS window breaches `-₹50,000`, loss rate exceeds `52%`, or any proposed rule fails to improve `Ex-best-2` on both halves.
