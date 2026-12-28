<!-- Agent 044 | target=conductor_pf | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:32:22 IST -->

# Agent 044 Forensic Audit — `conductor_pf` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH`) | Overfitting Risk: `HIGH`**

`conductor_pf` is a **98.8% exact-entry clone of `conductor`** (`r = 0.899`) whose sole differentiator—an early `+10%` arm / `+3%` gross profit floor—**destroys `-₹1,262.55/day`** relative to parent `conductor` (`+₹3,605.81/day` vs `+₹4,868.36/day`). By cutting `+10%` pullbacks at `+₹1,779/trade` average (`41` floor exits) while still absorbing `-₹10,337/trade` average stops (`~5.8` floor exits needed per stop), it sacrifices `+₹17.9k` target runners (`+20%`). All net edge evaporated after 20 Nov (`Early 22d: +₹207,207.82` → `Later 23d: -₹44,946.22` → `21–24 Dec: -₹31,010.50` → `Dec live paper: -₹21,944.00`), and `68.6%` of replay trades (`116/169`) rely on `touch` fills on at least one leg.

| Metric | All 45d (Valid) | Early 22d (≤20 Nov) | Later 23d (≥23 Nov) | 21–24 Dec (4d) | Strict Whole (32d) |
|---|---:|---:|---:|---:|---:|
| **Net P&L (₹)** | **+162,261.60** | +207,207.82 | **-44,946.22** | **-31,010.50** | +58,040.62 |
| **Gross P&L / Fees (₹)** | +208,858.00 / 46,596.40 | +231,991.50 / 24,783.68 | -23,133.50 / 21,812.72 | -26,045.50 / 4,965.00 | +89,124.75 / 31,084.13 |
| **Avg / Median Day (₹)** | +3,605.81 / +1,714.38 | +9,418.54 / +6,254.81 | -1,954.18 / -847.60 | -7,752.62 / -3,433.18 | +1,813.77 / +1,551.28 |
| **Ex-Best-2 Net (₹)** | +61,362.23 | +106,308.45 | **-96,613.27** | -31,551.07 | **-18,854.84** |
| **Max Drawdown (₹)** | -133,102.15 | -21,084.16 | -133,102.15 | -32,398.67 | -113,457.06 |
| **G/R/Idle Days · Closes (W/L, Loss%)** | 25/19/1 · 169 (97/72, 42.6%) | 15/7/0 · 87 (52/35, 40.2%) | 10/12/1 · 82 (45/37, 45.1%) | 1/3/0 · 19 (10/9, 47.4%) | 17/14/1 · 115 (64/51, 44.3%) |
| **≥20% Runners · Sweep/Touch Legs** | 6 · 53/165 | 5 · 22/94 | 1 · 31/71 | 0 · 10/11 | 5 · 41/105 |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

- **Code & Architecture**: Implemented in `apex/engine/conductor.py` (`PairConductor._own_exit`, `PAIR_POLICIES["pf"] = tuple(config.PAIR_BOOKS)`), introduced on 23 Dec (`docs/187`). `PAIR_BOOKS` pairs Pullback (`apex_edge`) ahead of Opening Range (`spot_orb45`) in same-step priority order with no entry refusals.
- **Exact Exit Mechanic (`pf`)**: Uses `config.PAIR_FLOOR_ARM_PCT` / `config.PAIR_FLOOR_PCT`. Once an open position reaches a **`+10%` observed peak**, the profit floor arms; thereafter, a **full-size visible bid at the `+3%` line or lower** triggers immediate sale (`FLOOR (+3 % after +10 %)`).
- **Hypothesis & Core Flaw**: The hypothesis tested was that locking `+3%` after `+10%` reduces peak-to-loss reversals without materially hurting expectancy. Doc 192 §9 (`30-sess sweep`: lost `2 of 4`, avg `+0.33`, ex-best2 `-6.07`, cause: *sells winners early*) and the 45-day replay falsify this: using **observed peak and gross `+3%` line** (instead of funded entry and net-of-fee executable bid) both triggers false-positive net losses after fees/slippage and prematurely amputates `+20%` target runners.

---

## 3. 45-Day Replay Stability

*(Excludes defective 19 Oct: `+₹19,083.36`, 4 closes; `0` stale exits, `0` gap trades.)*
- **Severe First-Half vs Second-Half Decay**: `Early 22d` generated `+₹207,207.82` (`+₹9,418.54/day`, Max DD `-₹21,084.16`, `5` `≥20%` runners). `Later 23d` collapsed by **`-₹11,372.72/day`** to **`-₹44,946.22`** (`-₹1,954.18/day`, Max DD `-₹133,102.15` — **82.0%** of 45d net P&L, `1` `≥20%` runner). `21–24 Dec` accelerated the bleed to `-₹7,752.62/day` (`-₹31,010.50`, `0` runners).
- **Tail Concentration (`Ex-Best-2`)**: Top 2 days (`2026-10-23` `+₹56,370.48` and `2026-11-20` `+₹44,528.89`) contributed `₹100,899.37` (**62.2%** of total 45d net). Removing top 2 days drops `Strict whole (32d)` from `+₹58,040.62` to **`-₹18,854.84`** (with Max DD `-₹113,457.06`, nearly 2× strict net) and `Later 23d` to **`-₹96,613.27`**.
- **Fees & Fill Realism**: Fees consumed **`+₹46,596.40` (22.3% of `+₹208,858.00` gross)** at `~₹275.72/trade` (`₹169` closes). Only **`53/169` (31.4%)** trades achieved `sweep/sweep` depth (`touch/sweep: 50`, `touch/touch: 49`, `sweep/touch: 17`); `165` of `338` total entry/exit legs (`48.8%`) relied on `touch` pricing, materially inflating simulated edge.

---

## 4. Trade-Level Forensics

- **Exit Reasons**:
  - `FLOOR (+3 % after +10 %)`: `41` trades (`24.3%` of closes), `97.6%` W (`40W/1L`), **`+₹72,947.97`** (`+₹1,779.22/trade`, fees `+₹11,334.28`).
  - `TIME (max hold 30 min)`: `17` trades, `47.1%` W, `+₹24,116.18` (`+₹1,418.60/trade`).
  - `TARGET (+20.1% / +20.2%)`: `8` trades shown, `100%` W, **`+₹142,886.61`** (`+₹17,860.83/trade`).
  - `STOP` buckets (`-10.0%` to `-10.7%` shown, `41` trades): `0%` W, **`-₹423,823.30`** (`-₹10,337.15/trade` avg loss), with slippage reaching `-11.5%`. **Payoff asymmetry: 1 stop erases 5.8 floor wins.**
- **Regimes**: Only `UNCERTAIN` (`22t, 16W/6L, +₹114,987.16`, Strict `+₹64,853.77`) and `COMPRESSION` (`34t, 22W/12L, +₹88,779.51`, Strict `+₹49,174.30`) produced durable gains (`+₹203,766.67` combined). `RANGE` bled **`-₹45,440.31`** (`20t, 8W/12L, 0 ≥20%`, Strict `-₹21,703.87`), `EXHAUSTION` `-₹6,330.57` (`10t`), `BREAKOUT` `-₹3,309.46` (`4t`), `DIRECTIONAL` was flat/negative ex-best (`66t, +₹9,520.59`, Ex-best `-₹15,137.02`, Strict `-₹2,465.03`), and `WARMING` went `-₹22,365.63` Strict (`13t`).
- **CE vs PE & Monthly Drift**: Both sides won `57%`, yet `CE` netted **`+₹179,477.89`** (`75t`) while `PE` netted **`-₹17,216.29`** (`94t`)—more trades, negative skew. Monthly drift collapsed linearly: `2026-10` `+₹113,345.75` (`45t, 60%W`), `2026-11` `+₹147,294.39` (`59t, 64%W`), **`2026-12` `-₹98,378.54`** (`65t, 49%W`, fees `+₹17,138.29`).
- **IST Time & Hold Duration**: `12:00-13:59` (`32t, 69%W`) produced `+₹119,168.80` (73.4% of total net), whereas morning `09:15-11:59` (`124t`) netted just `+₹34,403.05` (`+₹277/trade`; `09:15-09:44` +₹13,481.69, `09:45-10:29` +₹14,489.88, `10:30-11:59` +₹6,431.48; `14:00-14:59` +₹8,689.75). *Note: Filtering by IST clock would be high-overfit cherry-picking.* By hold duration, **`<120s` trades (`26t`) lost `-₹83,373.73`** (`<30s`: `2t, -₹11,062.24`; `30-119s`: `24t, 33%W, -₹72,311.49`), while `600-1799s` (`61t, 74%W`) earned `+₹164,214.63` (`120-599s`: `+₹24,555.89`; `>=1800s`: `+₹56,864.81`).
- **Top 5 Winners / Losers**: Winners were all `TARGET` or `BOOK` exits (`+₹20,727` to `+₹31,569`: e.g., `2026-10-30 22950CE +₹31,569.41`, `2026-10-23 22450CE +₹24,481.04`); zero `FLOOR` exits appeared. Losers were all `-10.1%` to `-11.5%` stops (`-₹12,935` to `-₹16,943`), including `17.8s` (`2026-12-08 26050PE -₹12,935.21`) and `59.5s` (`2026-11-17 25300CE -₹13,802.46`).

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `2` active live-paper days (`8` trades), Dec live P&L totaled **`-₹21,944.00`** (`2026-12-24`: `4t`, close `+₹216.44` after peaking at `+₹13,353.80`; `2026-12-28`: `4t`, close **`-₹22,160.44`**, closed peak `+₹0.00`). Zero days went `>0 → <0` at closed-day balance (45d `surrenderedFromPositivePeak` is `+₹0.00`), **but `5` of `8` trades (`62.5%`) with positive `peak_pts > 0` ended negative** (`2` `≥+5%`, `1` `≥+10%`, `1` `≥+15%`).

**`2026-12-28` Autopsy** reveals both flaws of `pf`:
1. **`09:45:32` `25350 PE` (`124.45→124.43`, peak `+23.05 pts / +18.5%`, `FLOOR`, `-₹293.56`)**: Peaked just shy of `+20%` target, armed the `+10%` floor, then slipped past the gross `+3%` line on exit to fill flat (`-0.02 pts` gross) for a **net loss after fees**—converting an `+18.5%` winner into `-₹293.56`.
2. **`10:19:47` `25250 CE` (`137.35→138.53`, peak `+19.45 pts / +14.2%`, `FLOOR`, `+₹393.30`)**: Another `+14.2%` winner slipped from the `+3%` trigger to `+0.86%` gross, leaving negligible net after fees.
3. **`10:05:26` & `10:14:54` `25300 PE` (`-₹10,521.01` and `-₹11,739.17`)**: Back-to-back stops on the same strike within 10 minutes after tiny `<1.5%` peaks (`+1.3%`, `+0.5%`), proving the floor never protects rapid reversals while serial re-entries compound losses.

---

## 6. Audit of Isolated Rule Tests (Doc 207/209)

Doc 207/210 verdict was **`NONE — no candidate qualified`**:
- **`failed_followthrough`**: `+₹6,187.55` all-45d, but failed `Later 23d` (`-₹13,214.72`), `Strict` (`-₹10,912.33`), and `ExBest` (`-₹10,542.30`)—pure early-sample overfit.
- **`failed_thrust`**: `-₹5,428.18` all-45d, `-₹39,816.04` `Strict`, `-₹32,623.18` `ExBest`, lost `1` `≥20%` runner (`12` avoided L / `16` refused W).
- **`premium_refusal`**: `-₹24,481.04` all/early (killed 1 top `+20%` winner, `0` avoided L), zero impact in later/strict.
- **`spread_toll`**: `0` delta across every slice (non-binding).
- **`unconfirmed_recovery`**: `-₹7,246.44` all-45d, `-₹29,597.77` early, `-₹33,403.65` `ExBest`, lost `1` `≥20%` runner (`31` avoided L / `32` refused W).
- **`trend_conflict`**: Best candidate (`+₹41,699.35` all-45d; Early `+₹19,349.19`; Later `+₹22,350.16`; Strict `+₹5,247.64`; Stress `+₹62,225.61`), **but disqualified** because: (1) it killed `1` `≥20%` runner, (2) `Strict` `ExBest` was `-₹15,902.37` with `88.5%` of strict gains from `CashPath` (`+₹4,646.65`) vs `Direct` (`+₹600.99`), (3) `AvoidedL/RefusedW` was nearly 1:1 (`24/21`), and (4) `Later 23d` still lost `-₹22,609.03`.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Controls (45d avg/day)**: `conductor_pf` (`+₹3,605.81`) **trails parent `conductor` (`+₹4,868.36`) by `-₹1,262.55/day`**, barely beats `futures_only` (`+₹3,091.18`) by `+₹514.63/day` (and loses to `futures_only` in Later 23d), and beats `random_entry` (`-₹3,867.07`) by `+₹7,472.88/day`.
- **Clone Overlap & Correlation**: Exact-entry `(day, int_sec, key)` Jaccard overlaps: **`conductor` 98.8% (`167/169` vs `167`)**, `conductor_pl` 89.5%, `conductor_pp` 88.8%, `apex_edge` 71.3%, `edge_gate_trail` 63.5%, `edge_gate_only` 59.7%. Daily Pearson correlation: **`0.899` vs `conductor`**, `0.104` vs `futures_only`, `-0.147` vs `random_entry`.
- **Overfitting Risk: `HIGH`**: `pf` adds negative value to an existing 98.8% parent (`conductor`), relies on arbitrary `+10%/+3%` constants, loses money over the latest 23 replay days + Dec live, has negative strict ex-best-2 (`-₹18.85k`), and depends on `touch` fills in `68.6%` of trades.

---

## 8. Ranked Concrete Improvement Proposals

1. **Rank 1 — Replace Gross `+10%/+3%` Floor with Two-Stage Funded-Net Breakeven & Trail (`+10% net → +1.0% net`, `+15% net → +8.0% net`)**:
   - *Mechanism*: Arm and trigger strictly off **funded entry price and `sweep`-depth executable bid net of ~₹280 fees**. At `+10%` net peak, set floor at `+1.0%` net (fee-covered breakeven) instead of `+3%` gross; tighten to `+8.0%` net only after `+15%` net peak.
   - *Expected Benefit*: Stops chopping `+10%–14%` pullbacks that go on to hit `+20%` (`+₹17.9k` avg), closing the `-₹1,262.55/day` lag vs `conductor`, while preventing `+18.5%` peak trades (`2026-12-28 25350 PE`) from settling at `-₹293.56`.
   - *Runner-Destruction Risk*: **Low-Medium** (strictly lower than current `pf`; must match `conductor`'s `≥20%` runner count).
   - *Execution/Fee Realism*: Requires `sweep` bid depth (eliminating `touch`-trigger phantom fills) and embeds round-trip fees in the trigger price.

2. **Rank 2 — Add `trend_conflict` Entry Gate + Same-Strike Post-Stop Cooldown**:
   - *Mechanism*: Apply `trend_conflict` refusal (Early `+₹19.3k`, Later `+₹22.4k`, Stress `+₹62.2k`) alongside a mechanical `15-min` / session-structure cooldown on the same strike/side after any `STOP` exit.
   - *Expected Benefit*: Cuts `-₹10.3k` stops (`-24` losses from `trend_conflict` alone) and eliminates back-to-back whip-saws like `2026-12-28 25300 PE` (`-₹10,521` then `-₹11,739` 5.5 min later).
   - *Runner-Destruction Risk*: **Medium-High** (`trend_conflict` refused `21` winners and `1` `≥20%` runner, and `Strict ExBest` was `-₹15,902`). Must verify direct P&L gain without relying on `CashPath` routing.
   - *Execution/Fee Realism*: Saves `~₹12.4k` in fees across `45` skipped trades and remains positive under stress slippage (`+₹62,226`).

3. **Rank 3 — `Sweep`-Only Entry Depth Gate & Slippage-Capped Stop Audit**:
   - *Mechanism*: Require `sweep` depth at entry (eliminating thin-book `touch` entries responsible for `116/169` non-`sweep/sweep` trades and `<120s` `-₹83.4k` fast-stop losses) and investigate `PE` negative skew (`94t, -₹17,216` vs `CE +₹179,478`) via spread/liquidity checks rather than arbitrary time or PE bans.
   - *Expected Benefit*: Filters illiquid `30–119s` stop-outs (`33%` win rate, `-₹72,311`) and aligns replay P&L with live fills.
   - *Runner-Destruction Risk*: **Low-Medium** (`<120s` failures rarely become `20%` runners, though `sweep`-only entry may miss fast thin breakouts).
   - *Execution/Fee Realism*: Directly removes `touch` optimism (`48.8%` of all legs).

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

- **Recommendation**: **`RETIRE_CANDIDATE`**. Retire `conductor_pf` in its current form; retain parent `conductor` (which beats `conductor_pf` by `+₹1,262.55/day` on 98.8% identical entries) and only shadow-test a redesigned `pf_v2` (Proposal 1 + Proposal 2) offline/paper—never deploy live capital to current `conductor_pf`.
- **Pre-Registered OOS Acceptance Bar (for any redesigned `pf_v2` shadow candidate)**:
  - **Sample Size**: Minimum **`30` consecutive OOS trading sessions** and **`≥80` closed trades**, evaluated strictly on `sweep/sweep`-verified (or live paper) net-of-fee fills.
  - **Promotion Metrics**: (1) Beat parent `conductor` net/day by **`≥+₹500/day`**; (2) positive `Ex-Best-2` net P&L; (3) `0` trades with `≥+10%` peak closing net-negative; (4) `≥20%` runner capture rate `≥90%` of parent `conductor`.
  - **Kill Criteria (Automatic Retirement)**: Immediately kill if after `15` sessions or `40` trades: (a) cumulative OOS net P&L `< ₹0` or trails `conductor` by `> ₹15,000`, (b) any `≥+10%` peak `FLOOR` exit closes net-negative, or (c) Max DD exceeds `-₹45,000`.
