<!-- Agent 024 | target=conductor_f1 | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:27:43 IST -->

# Independent Research Audit: `conductor_f1` (Agent #024)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` | Confidence: `HIGH` | Overfitting Risk: `HIGH`**

`conductor_f1` adds negative incremental value to the live `conductor` pool. Across the 45-day valid replay (excluding defective `2026-10-19`: `+₹205,226.82`, 17 closes), `conductor_f1` nets `+₹200,135.85` (`+₹4,447.46/day`), trailing base `conductor` (`+₹4,868.36/day`) by **`-₹420.90/day`** despite executing ~97 more trades and paying `₹153,272.40` in fees (43.4% of gross `+₹353,408.25`). The headline profit collapses under out-of-sample split (`Later 23d`: `-₹393,221.61`), outlier removal (`Ex-best-2`: `-₹213,442.80`), and whole-lot sizing (`Strict 32d`: `-₹71,621.31`). Both Doc 192 §9 (`Retire: safe now`) and Doc 207/210 (`NONE — no candidate qualified`) confirm this book should be retired.

| Metric | All 45d | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | `+200,135.85` | `+593,357.46` | `-393,221.61` | `-110,175.29` | `-71,621.31` |
| **Gross P&L (₹)** | `+353,408.25` | `+679,900.00` | `-326,491.75` | `-101,422.75` | `+30,407.00` |
| **Fees (₹)** | `+153,272.40` | `+86,542.54` | `+66,729.86` | `+8,752.54` | `+102,028.31` |
| **Avg / Med Day (₹)** | `+4,447.46` / `-5,458.35` | `+26,970.79` / `+11,344.48` | `-17,096.59` / `-20,094.19` | `-27,543.82` / `-26,361.11` | `-2,238.17` / `-14,100.92` |
| **Green / Red / Idle** | `19 / 25 / 1` | `14 / 8 / 0` | `5 / 17 / 1` | `1 / 3 / 0` | `9 / 22 / 1` |
| **Ex-Best-2 (₹)** | `-213,442.80` | `+179,778.81` | `-462,526.35` | `-107,385.67` | `-429,193.21` |
| **Max DD (₹)** | `-410,731.19` | `-45,923.04` | `-410,731.19` | `-127,684.87` | `-391,620.72` |
| **Closes (W/L/F, Loss%)** | `521 (250/271/0, 52.0%)` | `262 (143/119/0, 45.4%)` | `259 (107/152/0, 58.7%)` | `43 (16/27/0, 62.8%)` | `367 (165/202/0, 55.0%)` |
| **≥20% Runners** | `35` | `20` | `15` | `2` | `24` |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/conductor.py` (`SHADOW_FILLERS` line 1422; `shadow_members()` lines 1733–1736, 1765), `conductor_f1` is **not** a standalone strategy. It inherits the full live `conductor` pool (`ms`) and appends one tier-2 shadow filler:

- **Filler entry**: `SHADOW_FILLERS["f1"] = (("spot_dc12_t12",), "R-028")`.
- **Priority & gating**: `shadow_members()` appends `row("spot_dc12_t12", ...)` with `rule="R-028"`, `tier=2`, `bench=True` only when `spot_dc12_t12` is present in `order` and absent from `ms`. Tier sorting places all `tier=1` main-family books ahead of `tier=2` fillers on same-tick ties.
- **Hypothesis tested**: Adding 12-minute Donchian breakout retests (`spot_dc12_t12`) gated by `R-028` during idle gaps in the live `conductor` pool would capture incremental breakout follow-through without cannibalizing tier-1 signals.
- **Empirical falsification**: Adding `spot_dc12_t12` inflated closes from ~424–425 (base `conductor` variants) to 521 (+96–97 trades), yet reduced daily net expectancy by `-₹420.90/day` and corroborated Doc 192 §9's 30-session finding (`lost 194 of 318`, `losing days 18 of 27`, `avg +0.03`, `ex-best2 -0.50`: *"Added 12-minute breakouts, no better than random entries"*).

---

## 3. 45-Day Replay Stability & Execution Realism

1. **Severe Half-Split Breakdown**: Performance splits violently between `Early 22d` (`+₹593,357.46`, 14G/8R, 45.4% loss rate, Max DD `-₹45,923.04`) and `Later 23d` (`-₹393,221.61`, 5G/17R/1I, 58.7% loss rate, Max DD `-₹410,731.19`). That is a **`-₹44,067.38/day` collapse** out-of-sample. The final 4-day block (`21–24 Dec`) bled `-₹110,175.29` (`-₹27,543.82/day`, 62.8% loss rate).
2. **Outlier & Strict Whole-Lot Failure**: Removing the top 2 days turns 45d net from `+₹200,135.85` to **`-₹213,442.80`**. On `Strict whole` (32d), gross edge shrinks to `+₹30,407.00` (`+₹950/day`), which `₹102,028.31` in fees turns into **`-₹71,621.31` net** (`-₹2,238.17/day`, median `-₹14,100.92/day`, Max DD `-₹391,620.72`). Fractional sizing masks fee-drag insolvency.
3. **Touch vs Sweep Execution Fragility**: Fill-basis distribution across the 521 closes is `sweep/sweep`: **191 (36.7%)**, `sweep/touch`: **108 (20.7%)**, `touch/sweep`: **107 (20.5%)**, `touch/touch`: **115 (22.1%)** (`445` touch legs total; `1` stale exit, `0` gap trades). **63.3% (330/521)** of trades depend on at least one optimistic `touch` fill, meaning real-world `sweep` slippage would push even the 45d headline negative.

---

## 4. Trade-Level Forensics

### Exit Reasons (`45d non-defect valid fills`)
| Exit Reason | N | Win% | Net ₹ | Avg/Trade ₹ | Fees ₹ |
|---|---:|---:|---:|---:|---:|
| `COUNCIL SL` | 57 | 0.0% | `-1,018,375.93` | `-17,866.24` | `+16,612.18` |
| `COUNCIL FWD_TRAIL` | 83 | 16.9% | `-395,099.63` | `-4,760.24` | `+21,310.63` |
| `TRAIL` | 75 | 17.3% | `-369,868.11` | `-4,931.57` | `+22,430.11` |
| `STOP (premium -10.0% / -10.2%)` | 10 | 0.0% | `-100,379.16` | `-10,037.92` | `+2,485.91` |
| `COUNCIL STALL` | 26 | 46.2% | `-8,390.35` | `-322.71` | `+6,745.85` |
| `TIME (max hold 30 min)` | 23 | 60.9% | `+33,502.70` | `+1,456.64` | `+6,238.30` |
| `TAKEOVER by ts_c20_9y` | 10 | 80.0% | `+117,315.14` | `+11,731.51` | `+3,178.61` |
| `COUNCIL BE_LOCK` | 58 | 98.3% | `+196,297.06` | `+3,384.43` | `+19,158.44` |
| `COUNCIL STALL_LOCK` | 49 | 100.0% | `+297,349.26` | `+6,068.35` | `+13,909.74` |
| `COUNCIL TIME` | 12 | 100.0% | `+375,714.54` | `+31,309.55` | `+5,409.71` |
| `COUNCIL TP` | 10 | 100.0% | `+637,017.09` | `+63,701.71` | `+4,276.16` |

- **Exit pathology**: `COUNCIL FWD_TRAIL` + `TRAIL` account for **158 trades** with ~17% win rate and **`-₹764,967.74`** combined loss, while `COUNCIL SL` + `STOP` lose **`-₹1,118,755.09`** across 67 trades. Profit depends entirely on 22 `COUNCIL TP`/`TIME` outliers (`+₹1,012,731.63`).
- **Regime breakdown**: Only `DIRECTIONAL` (`168t`, `+₹258,555.04`, strict `+₹146,474.27`, ex-best `+₹14,298.96`) and `WARMING` (`57t`, `+₹156,212.00`, strict `+₹39,984.62`) are genuinely positive. `BREAKOUT` (`18t`, `-₹132,560.76`), `UNCERTAIN` (`84t`, `-₹101,561.22`), and `RANGE` (`76t`, `-₹38,412.23`) bleed heavily. `COMPRESSION` (`93t`, `+₹37,696.20` overall) collapses to **`-₹59,179.91` ex-best** and **`-₹157,885.05` strict**.
- **Directional & Monthly Drift**: Extreme `CE` vs `PE` split: `CE` (`253t`, 52%W, `+₹343,412.60`) vs `PE` (`268t`, 44%W, **`-₹143,276.75`**). Monthly P&L decays sharply after November: `2026-10` `+₹88,595.58` (103t, 50%W) → `2026-11` `+₹489,048.23` (213t, 54%W) → `2026-12` **`-₹377,507.96`** (205t, 40%W).
- **Hold Duration & IST Clock**: Sub-2-minute whipsaws annihilate the book: `<30s` (`14t`, 29%W, `-₹70,771.36`) and `30-119s` (`80t`, 18%W, `-₹670,245.10`) lose **`-₹741,016.46`** combined. All edge sits in `600-1799s` (`154t`, 59%W, `+₹795,899.41`) and `>=1800s` (`37t`, 65%W, `+₹98,813.74`). By IST entry window, `09:15-09:44` (`+₹231,849.72`) and `12:00-13:59` (`+₹402,103.00`) carry the book while `09:45-10:29` (`-₹141,512.57`), `10:30-11:59` (`-₹83,559.25`), and `14:00-14:59` (`-₹206,500.72`) bleed; however, hard clock cutoffs would be pure hindsight overfitting.
- **Concentration (Top 5 Winners vs Losers)**: 3 of the Top 5 winners occurred on a single day (`2026-11-17`: `25450PE` `+₹118,387.78`, `25400CE` `+₹101,909.38`, `25350CE` `+₹93,628.88` = `+₹313,926.04`), alongside `2026-10-27 22700CE` (`+₹85,495.01`) and `2026-12-08 26150PE` (`+₹81,028.14`). Top 5 losers were rapid `COUNCIL SL`/`TRAIL` reversals (`17.0s`–`390.0s`): `2026-11-17 25450CE` (`-₹84,949.11`), `2026-11-17 25450PE` (`-₹46,731.48`), and three `2026-10-27` PEs (`-₹41,521.31`, `-₹37,575.23`, `-₹35,747.45`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across 19 active December days (`193` live paper trades):
- **`103` trades (53.4%)** reached `peak_pts > 0` before closing negative: **`37` hit `≥+5%`**, **`9` hit `≥+10%`**, and **`3` hit `≥+15%`** before turning into net losses.
- **`7` December sessions** had a positive closed daily balance (`>0`) before finishing negative (`<0`), e.g., `2026-12-23` peaked at `+₹8,273.40` before closing `-₹24,563.98` (a `-₹32,837.38` giveback). Even green days gave back major peak equity (`2026-12-24`: `+₹29,737.73` → `+₹12,058.77`; `2026-12-28`: `+₹24,102.51` → `+₹9,913.78`).
- **2026-12-28 Autopsy**:
  - `09:21:00 25300PE` reached `+12.80 pts (+10.4%)` yet exited via `COUNCIL BE_LOCK` for just **`+₹221.98`** (barely above zero after fees).
  - `10:02:01 25250PE` reached `+6.00 pts (+5.9%)` before collapsing `-17.95 pts` into `COUNCIL SL` (**`-₹23,358.95`**), erasing the morning's `+₹16,032.28` `TARGET` and `+₹5,818.13` `TRAIL`.
  - Afternoon churn (`13:30:45 25250CE` peak `+1.9%` → `TRAIL -₹7,889.74`; `13:58:01 25300CE` peak `0.0%` → `STOP -₹8,783.52`) bled `-₹16,673.26` of the `+₹22,998.89` `10:19:47 25250CE` (`+40.5%` peak) gain.
- **Root structural cause**: Unprotected `+5%` to `+10%` MFE excursions remain exposed to full `-18%` `COUNCIL SL` or late `TRAIL`/`FWD_TRAIL` stop-outs, while `BE_LOCK` forfeits `+10%` moves for negligible `+₹222` scratches.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Doc 207/210 selected **`NONE` (`no candidate qualified`)**. Auditing the 44-day (`all`), `early` (22d), `later` (22d), and `strict` (31d) windows explains why:

| Rule | All Δ ₹ | Early Δ ₹ | Later Δ ₹ | Strict Δ ₹ | ExBest All Δ ₹ | Lost/Add ≥20% | AvoidedL/RefusedW | Verdict |
|---|---:|---:|---:|---:|---:|---|---|---|
| `spread_toll` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `+0.00` | `0/0` | `0/0` | Inert |
| `failed_followthrough` | `-135,090.85` | `-128,321.44` | `-6,769.41` | `-120,380.07` | `-157,138.70` | `1/0` | `0/0` | Reject (cash-path damage `-139.9k`) |
| `unconfirmed_recovery` | `-127,641.63` | `-119,181.05` | `-8,460.58` | `-85,338.51` | `-154,786.95` | `3/0` | `45/48` | Reject (kills 3 runners, 48W refused) |
| `premium_refusal` | `-27,854.69` | `-27,496.46` | `-358.23` | `+7,390.31` | `-35,603.23` | `0/0` | `3/3` | Reject (hurts early & all) |
| `failed_thrust` | `+98,748.67` | `+36,616.48` | `+62,132.19` | `+64,089.65` | `+66,097.05` | `2/0` | `31/16` | Fails gate (destroys 2 runners, early ExBest `+3,965`) |
| `trend_conflict` | `+131,826.34` | `+88,941.80` | `+42,884.54` | `+80,108.97` | `+113,327.70` | `1/0` | `37/25` | Closest, but fails gate (destroys 1 runner; later `-365k`) |

`trend_conflict` is the only rule that improved all four slices (`+₹88.9k` early, `+₹42.9k` later, `+₹80.1k` strict, `+₹17.3k` positive cash-path), yet it still killed 1 `≥20%` runner and left `Later` at **`-₹365,360.87`** and `Strict` at **`-₹6,536.14`**. Neither `trend_conflict` nor `failed_thrust` rescues the underlying negative expectancy of the `spot_dc12_t12` filler.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Comparison**: `conductor_f1` (`+₹4,447.46/day`) outperforms `futures_only` (`+₹3,091.18/day`, diff `+₹1,356.28/day`, corr `0.059`) and `random_entry` (`-₹3,867.07/day`, diff `+₹8,314.53/day`, corr `-0.168`), **but underperforms `conductor` (`+₹4,868.36/day`) by `-₹420.90/day`** with daily Pearson correlation of only `0.249` due to high-variance filler trades and slot crowding.
- **Clone Overlap**: `conductor_f1` shares **81.2% exact `(day, int_sec, key)` Jaccard overlap** (`424/521 vs 425`) with five sibling shadow books (`conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, `conductor_alt`) and **78.4%** (`422/521 vs 439`) with `conductor_f8`. All positive edge resides in the shared `conductor` core (`~424` trades); the ~97 incremental `spot_dc12_t12` trades are net negative.
- **Overfitting Risk: `HIGH`**. Positive 45d P&L relies on one early trend regime (`Early 22d`), one outlier day (`2026-11-17` `+₹311,434.13` = 156% of 45d net), fractional sizing (strict 32d is `-₹71,621.31`), and 63.3% `touch`-leg fills.

---

## 8. Ranked Concrete Improvement Proposals

1. **Rank 1 (Immediate Structural Fix) — Remove `f1` (`spot_dc12_t12` / `R-028`) from the Live/Shadow `conductor` Pool**:
   - *Mechanism*: Retire `SHADOW_FILLERS["f1"]` so `spot_dc12_t12` no longer crowds tier-1 `conductor` slots or injects `-₹420.90/day` drag; test `spot_dc12_t12` only as an isolated standalone book.
   - *Expected Benefit*: Immediately restores `+₹420.90/day` (`~₹18,940/45d`) vs `conductor_f1` and removes ~97 excess trades (~`₹28,500` in fee friction).
   - *Runner-Destruction Risk*: Zero to `conductor`'s tier-1 runners; prevents cash-path blocking of valid main-family entries.
   - *Execution/Fee Realism*: Evaluated directly at `sweep/sweep` and `strict` whole-lot sizing.

2. **Rank 2 (Targeted Entry Gate if `spot_dc12_t12` Is Re-tested Standalone) — Apply `trend_conflict` + Forward-Side Hold Exclusively to `R-028` Retests**:
   - *Mechanism*: Gate `spot_dc12_t12` retest triggers with `trend_conflict` (which added `+₹131,826.34` all / `+₹80,108.97` strict by avoiding 37L vs 25W) plus `R-028`'s unimplemented forward check (require underlying forward remains on broken Donchian side at offer arrival, suppressing `BREAKOUT`/`UNCERTAIN` chasing).
   - *Expected Benefit*: Cuts the `-₹132,560.76` `BREAKOUT` and `-₹101,561.22` `UNCERTAIN` losses and mitigates the `PE` side bleed (`-₹143,276.75`).
   - *Runner-Destruction Risk*: Low when scoped solely to `R-028` (globally `trend_conflict` cost 1 `≥20%` runner).
   - *Execution/Fee Realism*: Lower entry frequency (~12% fewer trades) saves fees and limits slippage in choppy bands.

3. **Rank 3 (Mechanical Exit Repair) — Replace Sub-120s `TRAIL` Whipsaws & `BE_LOCK` Scratches with a Fee-Cleared Step-Lock (`+6%` MFE → `+2%` Floor)**:
   - *Mechanism*: Suppress premature `TRAIL`/`COUNCIL FWD_TRAIL` triggers (158 trades, 17%W, `-₹764,967.74`) inside initial noise, and replace `BE_LOCK` (which closed a `+10.4%` peak at `+₹221.98` on 28 Dec) with a structural profit-floor arming at `+6%` MFE that locks `+2.0%` (clearing `~2.5%` round-trip fee/slippage hurdle) before engaging a wider runner trail above `+12%`.
   - *Expected Benefit*: Directly targets the `103` Dec peak-to-loss reversals (`37` reaching `≥+5%`) and `7` green-to-red days.
   - *Runner-Destruction Risk*: **HIGH**—option premium regularly dips `-2%` to `-6%` even on `+20%`–`+40%` winners (e.g., `2026-12-28 25250CE` dipped `-6.60 pts` before `+40.5%`). Must verify `≥20%` runner count stays ≥ baseline.
   - *Execution/Fee Realism*: Simulate exit fills on `sweep` bid depth so `+2.0%` triggers do not settle below breakeven after fees.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** `conductor_f1` is a strictly dominated, 81.2%-overlap variant of `conductor` whose incremental `spot_dc12_t12` (`R-028`) filler loses money out-of-sample, under whole-lot sizing, and ex-outliers. Retire `f1` rather than tuning filters onto an unviable filler.

**Pre-Registered OOS Acceptance Bar (Mandatory only if a rebuilt standalone `spot_dc12_t12` or `R-028` retest is ever re-submitted):**
- **Sample Size**: `N ≥ 30` consecutive whole-lot (`strict`) OOS sessions (`≥ 150` closed trades) post-`2026-12-28`, scored exclusively on `sweep/sweep` fills and `account_after_fees`.
- **Acceptance Criteria**: Must beat `conductor` by `> +₹1,000/day` net (or standalone incremental expectancy `> +₹1,500/trade` after fees), achieve `Ex-best-2 > ₹0`, keep `Max DD < ₹1,50,000` (1.5× daily reset), and hold `peak ≥ +5%` reversal rate `< 25%`.
- **Kill Criteria**: Permanent retirement if (1) 15-day rolling delta vs `conductor` `< ₹0/day`, (2) OOS loss rate `> 52%`, or (3) `≥20%` runner count drops `> 10%` below `conductor`.
