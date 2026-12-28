<!-- Agent 074 | target=itm_vw | kind=original_book | cluster=08_fade_thr_controls_misc | verdict=IMPROVE_TEST | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:36:01 IST -->

# Agent 074 Research Report — `itm_vw` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `IMPROVE_TEST` (Shadow/Replay Only — Zero Live Capital)** | **Confidence: `HIGH`** | **Overfitting Risk: `HIGH`**

`itm_vw` is a genuinely distinct, non-clone expiry-day shadow strategy that beats `random_entry` (`+8,424.76/day` fee-only; `+7,841.55/day` depth-modeled) and carries negative daily correlation to `conductor` (`-0.223`) and `futures_only` (`-0.254`). However, its headline `+205,096.16` (`+4,557.69/day`) overstates live economics in two critical ways: (1) native daily figures are `source_fee_only` (no depth slippage, which strips another `₹26,244.54` down to `Base ₹ +178,851.62`), and (2) the entire edge rests on **9 active expiry days** (`4G / 5R / 36 Idle`), with ex-best-2 collapsing to **`-20,565.03`** and max drawdown hitting **`-80,396.41`** (`80.4%` of daily reset capital).

| Metric | Value | Notes / Basis |
|---|---:|---|
| 45d Net (`source_fee_only`) | `+205,096.16` (`+4,557.69/d`) | Gross `+230,194.25` minus Fees `+25,098.09`; **0** depth slippage |
| 45d Depth-Modeled (`Base ₹`) | `+178,851.62` (`+3,974.48/d`) | `₹26,244.54` (~12.8%) execution drag vs fee-only (`~₹294.88/trade`) |
| 45d Ex-Best-2 (`fee_only`) | `-20,565.03` | Top 2 days (`+123,289.66`, `+102,371.53`) = **110.0%** of net |
| 45d Max Drawdown | `-80,396.41` | `80.4%` of ₹1,00,000 daily reset; `4G / 5R / 36 Idle` |
| Closes (`W/L/F`, Loss%) | `89 (43/46/0, 51.7%)` | Defective `19 Oct` excluded (`-35,857.95`, `7` closes); `0` stale/gap |
| Doc 207/210 Qualified Rule | `NONE` | Verdict: `no candidate qualified` |
| Doc 192 §9 (30-sess sweep) | `-0.54` avg / `-5.43` ex-best2 | Lost `9 of 21` trades, `2 of 3` active days |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/council/itm_vw.py` (`_ItmMixin.on_second`, lines 1–91), `itm_vw` is an **expiry-day-only (`iv_dte == 0`)** shadow book (`Strategy(_ItmMixin, _y.Strategy)`):
- **Signal (`reading(i, D)`)**: Evaluated once per minute (minute indices `1..344`, at `_minute_due(i)`). Selects the ITM call `jc` at `floor(f/50)*50 - 100` (100–150 pts below forward `f`) and ITM put `jp` at `ceil(f/50)*50 + 100` (100–150 pts above `f`).
  - Returns `+1` (UP) when `ltp[jc] > avg[jc]` (exchange day VWAP), `ltp[jp] < avg[jp]`, and `fut > fvw[i]`.
  - Returns `-1` (DOWN) on the mirror (`c < ca`, `p > pa`, `fut < fvw`). Otherwise `0` (or `None` if missing).
- **Trigger & Inheritance**: Fires an entry (`CE` for `+1`, `PE` for `-1`) only on a state transition (`s != 0 and s != self.iv_state`), gated by `c20_9y` (`_y.Strategy`) time window `t0 <= hm < t1`, cooldown `cool`, strike picker `_pick(i, D, edge, 40.0, p["hold"]/60.0*0.5)`, and **dummy hardcoded velocity `self._buy_v = 40.0`**. Exit management uses `c20_9y`'s ladder unchanged.
- **Structural Flaws in Code**:
  1. **Strike-roll discontinuity**: When forward `f` crosses a 50-pt boundary, `jc`/`jp` jumps to a new strike whose own day VWAP (`avg`) may sit on the opposite side of `ltp`, creating synthetic `iv_state` flips unrelated to genuine market cross-overs.
  2. **Silent state swallow**: `self.iv_state = s` updates even while holding (`pos is not None`) or during cooldown, swallowing transitions and logging `taken=False`.
  3. **Exit mismatch**: Hardcoded `_buy_v = 40.0` feeds `c20_9y`'s `FWD_TRAIL`/`SL` ladder, which is uncalibrated for 0-DTE expiry gamma/theta decay.

---

## 3. 45-Day Replay Stability

| Window | Days | Fee-Only ₹ | Depth `Base ₹` | Avg/d (FeeOnly) | G/R/Idle | Ex-Best-2 ₹ | Max DD ₹ | Closes (Loss%) | Best / Worst |
|---|---:|---:|---:|---:|---|---:|---:|---|---|
| All 45d | 45 | `+205,096.16` | `+178,851.62` | `+4,557.69` | `4/5/36` | `-20,565.03` | `-80,396.41` | `89 (51.7%)` | `11-23 (+123.3k)` / `12-15 (-41.1k)` |
| Early 22d (≤20 Nov) | 22 | `+13,161.22` | `+4,096.99` | `+598.24` | `1/3/18` | `-89,210.31` | `-62,190.64` | `53 (56.6%)` | `11-03 (+102.4k)` / `11-09 (-33.6k)` |
| Later 23d (≥23 Nov) | 23 | `+191,934.94` | `+174,754.63` | `+8,345.00` | `3/2/18` | `-17,875.41` | `-80,396.41` | `36 (44.4%)` | `11-23 (+123.3k)` / `12-15 (-41.1k)` |
| 21–24 Dec | 4 | `+86,520.69` | n/a | `+21,630.17` | `1/0/3` | `+0.00` | `+0.00` | `5 (20.0%)` | `12-22 (+86.5k)` / `12-21 (+0.00)` |
| Strict whole | 32 | `+265,763.15` | `+245,513.03` | `+8,305.10` | `4/3/25` | `+40,101.96` | `-80,396.41` | `54 (42.6%)` | `11-23 (+123.3k)` / `12-15 (-41.1k)` |

- **Split-Half Instability**: **97.7% of depth-modeled profit (`+174,754.63` of `+178,851.62`) came in Later 23d**; Early 22d was near-breakeven (`+4,096.99`, `+186.23/day`) with 56.6% losing trades and `-89,210.31` ex-best-2. Both halves are **negative ex-best-2**.
- **Strict-Window Selection Bias**: Strict 32d retains all `4` green expiry days while excluding `2` of the `5` red expiry days (`4/3/25` vs `4/5/36`), creating an optical `+40,101.96` ex-best-2 figure that vanishes across all 45 valid days (`-20,565.03`).
- **Fees & Slippage**: Total fees are `+25,098.09` (`10.9%` of gross); modeled depth slippage (`Fee-Only - Base ₹`) removes another `₹26,244.54` (`₹9,064.23` early, `₹17,180.31` later). `Sweep/Touch` flags are `0/0` because native replay only stores `source/source` `fee_only` fills.

---

## 4. Trade-Level Forensics

- **Exit Reasons (`89` trades, fee-only)**:
  - `COUNCIL SL` (`24t`, `0.0%` W): **`-355,845.80`** (`-14,826.91/t`, fees `+5,661.55`)
  - `COUNCIL FWD_TRAIL` (`28t`, `21.4%` W): **`-116,919.19`** (`-4,175.69/t`, fees `+7,208.94`)
  - `COUNCIL BE_LOCK` (`20t`, `100%` W): `+66,453.40` (`+3,322.67/t`)
  - `COUNCIL GIVEBACK` (`4t`, `100%` W): `+150,798.70` (`+37,699.68/t`)
  - `COUNCIL PREM_TRAIL` (`3t`, `100%` W): `+178,554.39` (`+59,518.13/t`)
  - `COUNCIL TIME` (`10t`, `100%` W): `+282,054.66` (`+28,205.47/t`)
  - *Diagnosis*: `SL` + `FWD_TRAIL` (`58.4%` of trades) bleed **`-472,764.99`**, consuming `69.7%` of all winning exits.
- **Hold Duration (Critical Failure Signature)**:
  - `<30s`: `2t`, `0%` W, `-33,821.56` (`-16,910.78/t`)
  - `30–119s`: `19t`, `16%` W, `-229,264.66` (`-12,066.56/t`)
  - `120–599s`: `51t`, `49%` W, `+123,909.01`
  - `600–1799s`: `17t`, `88%` W, `+344,273.37`
  - *Diagnosis*: Holds `<120s` (`21t`, `23.6%`) lose **`-263,086.22`** (~14% win rate) from immediate false crosses/exhaustion snapbacks.
- **Regimes (`results_shadow_regimes.csv`, sum = `+178,851.62` depth-modeled `Base ₹`, `15` trades `≥20%`)**:
  - Profitable **only** in `RANGE` (`9d, 25t, 17/8, +192,437.91`, **ex-best `+127,967.09`**, `6` `≥20%`) and `WARMING` (`9d, 17t, 6/11, +80,101.50`, ex-best `-32,519.49`, `3` `≥20%`).
  - Loses in `DIRECTIONAL` (`-33,319.14`, `4/9`), `UNCERTAIN` (`-33,168.09`, `9/4` — high win rate crushed by tail SLs), `BREAKOUT` (`-27,167.37`, `3/4`), and `COMPRESSION` (`-33.19`, `4/10`). Note: post-hoc regime cherry-picking is high-overfit risk.
- **Side, Monthly & IST Time-of-Day**:
  - **CE vs PE**: Balanced (`CE` `44t, 55%W, +112,528.54`; `PE` `45t, 42%W, +92,567.62`).
  - **Monthly**: `2026-10` `-27,019.67` (`13t, 38%W`) → `2026-11` `+163,470.55` (`46t, 46%W`) → `2026-12` `+68,645.28` (`30t, 57%W`).
  - **IST Entry**: `09:15–09:44` `+88,504.47` (`23t, 39%W`), `09:45–10:29` `-18,539.67` (`14t, 36%W`), `10:30–11:59` `+132,399.02` (`18t, 56%W`), `12:00–13:59` `-37,482.89` (`27t, 52%W`), `14:00–14:59` `+40,215.23` (`7t, 71%W`). Midday `12:00–13:59` churns negatively despite `52%` WR, though clock cutoffs are high-overfit risk and rejected in favor of mechanical fixes.
- **Top 5 Winners / Losers**:
  - *Winners*: `11-23 26000PE` 531s `PREM_TRAIL` `+115,689.85`; `12-22 25500PE` 900s `TIME` `+58,205.51`; `11-23 25700PE` 900s `TIME` `+55,472.52`; `12-01 25950CE` 155s `GIVEBACK` `+48,377.94`; `11-03 23600CE` 900s `TIME` `+44,834.44`.
  - *Losers*: `11-03 23650CE` 105s `SL` `-34,869.40`; `11-03 23600CE` 423s `FWD_TRAIL` `-32,169.50`; `12-22 25500PE` 501s `SL` `-24,060.79`; `12-08 26050PE` 26s `SL` `-22,102.48`; `10-27 22750PE` 48s `SL` `-21,448.29`. Big winning days (`11-03`, `12-22`) simultaneously absorbed massive SL/FWD_TRAIL whipsaws.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across December live paper (`21` trades over `3` active expiry days; `2026-12-22` closed `+86,388.25` gross at peak, `16–21` and `23–28` Dec had `0` trades):
- **`8` of `21` trades (`38.1%`) reached `peak_pts > 0` before ending negative**: **`4`** reached `≥+5%`, **`2`** reached `≥+10%`, and **`0`** reached `≥+15%`.
- **`2` of `3` active Dec days** went positive intraday on closed balance before finishing red (every active Dec day except `2026-12-22` reversed from green to red).
- **Autopsy**: The `≥+15%` tail is protected by `PREM_TRAIL`/`GIVEBACK`/`TIME` (`0` reversals above `+15%`), but the **`+5% to +14.9%` MFE zone is unguarded**. Because `itm_vw` inherits `c20_9y`'s exit ladder with a dummy `_buy_v = 40.0`, `FWD_TRAIL` (21.4% win) and wide `SL` fail to lock gains when 0-DTE option premium spikes `+5–12%` and mean-reverts back across VWAP, turning intraday green days into deep red closes (`12-15` `-41,091.78`).

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

Doc 207/210 selected **`NONE` (`no candidate qualified`)**. Audit against depth-modeled `Base ₹` (`+178,851.62` all / `+4,096.99` early / `+174,754.63` later):
- **`premium_refusal`, `spread_toll`, `unconfirmed_recovery`**: Zero impact (`Δ ₹ = +0.00`, `0/0` across all splits).
- **`trend_conflict`**: Failed later half (`-183.26`), destroyed ExBest (`-10,508.84`), and had `2/2` AvoidedL/RefusedW.
- **`failed_thrust`**: Large all-45d lift (`+57,178.92`, `0/0` ≥20% impact, `4/1` AvoidedL/RefusedW), **100% concentrated in Early 22d (`+66,926.81`)** while **losing in Later 23d (`-9,747.89`, Direct `-15,813.61`, `0/1` AvoidedL/RefusedW)** and Strict ExBest (`-9,747.89`). Classic split-half overfit failure.
- **`failed_followthrough`**: Only rule positive in both Early (`+12,529.19`, Stress `+11,850.89`, ExBest `+3,169.52`) and Later (`+20,233.18`, Stress `+20,005.16`), with `0/0` Lost/Added `≥20%` runners and zero reliance on touch fills. However, it still failed Doc 207/210 qualification because: (a) `AvoidedL/RefusedW = 0/0` while `Loss Δ = +1` (re-timed entries added 1 losing close), (b) Early `CashPath` was `-4,481.10`, (c) Later `ExBest` was `+0.00`, and (d) active expiry days per half (`4` early, `5` later) are too sparse to validate.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Benchmarks (45d avg/day)**: `itm_vw` `+4,557.69` (`fee_only`) / `+3,974.48` (`Base ₹` depth) vs `conductor` `+4,868.36` (`-310.67` fee-only; `-893.88` depth), `futures_only` `+3,091.18` (`+1,466.51` fee-only; `+883.30` depth), and `random_entry` `-3,867.07` (`+8,424.76` fee-only; `+7,841.55` depth).
- **Correlation & Clone Overlap**: Daily Pearson correlation is `-0.223` vs `conductor`, `-0.254` vs `futures_only`, and `+0.273` vs `random_entry`. Exact-entry Jaccard overlap (`≥25%`) is **none** across all 171 books.
- **Overfitting Risk (`HIGH`)**: Only **9 active days** in 45d (and 3 active days in Doc 192 §9 where 2 of 3 lost), negative ex-best-2 in both replay halves, and in-sample origin (`itm5dec` docstring explicitly warned evidence is thin across 31 recorded sessions and 101 minute-bar days with 71% trade loss rate, restricted to expiry days only because normal days lost `-466`).

---

## 8. Ranked Concrete Improvement Proposals

1. **Rank 1 — Dual-Strike Hysteresis on 50-Pt Strike Rolls (Zero-Parameter Bug/Artifact Fix)**
   - *Mechanism*: In `reading(i, D)`, cache `(prev_jc, prev_jp)`. Whenever `floor(f/50)*50 - 100` or `ceil(f/50)*50 + 100` changes contract from the prior minute, require **both** the previous and new ITM strikes to agree on the VWAP side (or require a 2-minute confirmation if the old strike is illiquid/missing) before updating `iv_state` and triggering an entry. Also stop updating `iv_state` during cooldown or open positions unless a confirmed cross occurs cleanly.
   - *Expected Benefit*: Eliminates synthetic `0 -> ±1` flips caused solely by switching onto an option with a different day VWAP, directly targeting the **`-263,086.22`** `<120s` loss bucket (`21` trades, 14% WR) and `SL` bleed (`-355,845.80`).
   - *Runner Risk*: **Low** — genuine expiry trends persist across 50-pt strike steps; at most delays entry by 1 minute on rare step-crossing impulses.
   - *Execution/Fee Realism*: Purely subtractive on noisy churn; saves fees and `~₹295/trade` depth slippage without touch-fill assumptions.

2. **Rank 2 — Mid-Peak (`+5% to +14.9%`) Protection & Option-VWAP Thesis Invalidation**
   - *Mechanism*: Replace dummy `_buy_v = 40.0` with actual entry impulse or decouple `itm_vw` from `c20_9y`'s generic `FWD_TRAIL` (`21.4%` WR, `-116,919.19`). Specifically: once open MFE reaches `+6%` (below the `+15%` runner threshold), arm a tighter breakeven lock (`+1%` to cover fees/slippage) AND trigger an early exit if `fut` crosses back across `fvw[i]` simultaneously with the held option's `ltp` crossing back across its own `avg` for 2 consecutive minutes while open profit `<+15%`. Leave `PREM_TRAIL`/`TIME`/`GIVEBACK` untouched once `≥+15%`.
   - *Expected Benefit*: Directly targets the `8/21` Dec peak-to-loss reversals (`4` at `≥+5%`, `2` at `≥+10%`, `0` at `≥+15%`) and the `2/3` Dec day-level green-to-red collapses.
   - *Runner Risk*: **Moderate** — tightening BE at `+6%` can stop out trades that pull back to flat before reaching `+20%` (`15` shadow runners). Must verify `≥20%` count stays ≥`13/15`.
   - *Execution/Fee Realism*: Must be evaluated strictly under sweep/depth exit fills, as 0-DTE spreads widen on reversals.

3. **Rank 3 — Entry Confirmation (`failed_followthrough` + Over-Extension Cap)**
   - *Mechanism*: Pair `failed_followthrough` entry confirmation (which delivered `+12,529.19` early and `+20,233.18` later with `0/0` `≥20%` loss) with a structural cap rejecting entries when `|fut - fvw[i]|` already exceeds e.g. `1.5×` intraday realized range/VWAP-band at the transition minute.
   - *Expected Benefit*: Prevents buying late-cycle VWAP transitions in `DIRECTIONAL`/`BREAKOUT` (`-60.5k` combined) right before mean-reversion stops out `<120s` trades, while preserving `RANGE`/`WARMING` (`+272.5k`) mid-session expansions.
   - *Runner Risk*: **Low-to-Moderate** — `failed_followthrough` had `0/0` lost runners; VWAP-distance cap must be wide enough not to block `11-23`-style continuation moves.
   - *Execution/Fee Realism*: Reduces adverse selection on `:59`-second minute-close sweeps.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`IMPROVE_TEST`** (strictly offline/shadow; **zero live/account capital**). Do not deploy as-is (`-20.6k` ex-best-2, `-80.4k` max DD, `N=9` active days, `NONE` qualified in Doc 207/210). Keep in shadow only to test Proposals 1–3 under full depth-modeled sweep accounting (including the 101-day historical archive plus forward weekly expiries).
- **Pre-Registered OOS Acceptance Bar**:
  - **Sample Size**: Minimum **`25` out-of-sample expiry sessions** (`≥120` trades) evaluated on **sweep/depth-modeled after-fee P&L** (no `fee_only` or `touch` fills).
  - **Success Metric**: Depth-modeled net **`>+3,500/active-expiry-day`** (or `>+700/all-day`), **positive ex-best-2** across the 25 expiry days, `<120s` loss bleed reduced by `≥40%`, `≥20%` runner capture rate `≥14%`, and daily correlation vs `conductor` `<+0.25`.
  - **Kill Criteria (Immediate `RETIRE_CANDIDATE`)**: If Proposal 1 + 2 fail to raise depth-modeled ex-best-2 above `0` on the existing 45d replay + historical 101 expiry archive, OR if in the first **`15` OOS expiry sessions** depth-modeled net is `<0`, ex-best-2 is `<-25,000`, or peak-to-loss reversals (`≥+5%` MFE ending negative) exceed `25%` of trades, **retire `itm_vw` permanently**.
