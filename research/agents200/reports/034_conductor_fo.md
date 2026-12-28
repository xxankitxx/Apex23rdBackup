<!-- Agent 034 | target=conductor_fo | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:02 IST -->

# Agent 034 Audit — `conductor_fo` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` · Overfitting Risk: `HIGH`)**

`conductor_fo` is a fade-only Conductor wrapper that restricts entry mirroring to `fade20` and `fade60`. Across the 45-day replay (43 valid sessions, excluding defective 19 Oct), it lost **-137,431.60 ₹** on ₹1,00,000 daily reset capital (**-3,196.08 ₹/day**), suffered a **-165,819.24 ₹** max drawdown, and dropped to **-203,453.96 ₹** ex-best-2. It trails `conductor` by **-8,064.44 ₹/day**, trails `futures_only` by **-6,287.26 ₹/day**, and barely beats `random_entry` (**+670.98 ₹/day**). This matches Doc 192 §9's 30-session sweep (`lost 8 of 9`, `losing days 6 of 6`, prior label `Retire: safe now`): `conductor_fo` adds zero independent edge over standalone `fade20` and `fade60`.

| Metric | Value (45d Valid) | Benchmark / Context |
|---|---:|---|
| Valid Days / Active Days | 43 / 25 (18 Idle) | Green/Red/Idle: `5 / 20 / 18` |
| Net P&L (After Fees) | **-137,431.60 ₹** | Gross `-123,600.75 ₹`, Fees `+13,830.85 ₹` |
| Avg / Median Day | `-3,196.08 ₹` / `+0.00 ₹` | vs `conductor` `-8,064.44 ₹/d`, vs `random_entry` `+670.98 ₹/d` |
| Ex-Best-2 Net P&L | **-203,453.96 ₹** | Top 2 days contributed `+66,022.36 ₹` |
| Max Drawdown | **-165,819.24 ₹** | `1.66x` daily ₹1,00,000 reset capital |
| Trades (W/L/F, Loss%) | `53` (`19/34/0`, `64.2%` loss) | Only `2` trades (`3.8%`) reached `>=20%` |
| Fill Quality | `25` pure `sweep/sweep` | `28` trades (`52.8%`) involve `touch` (`8 s/t, 10 t/t, 10 t/s`) |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

Per `apex/engine/conductor.py` (lines 1–24) and Doc 209 (`ONLY_POOL` / `shadow_members`), Conductor operates a single-position, all-in, buy-only account that mirrors pool triggers (`paper.request_entry`, `paper.try_fill_entry`), inheriting the owner book's contract, fill, hold state machine, and exit price/reason while sizing to its own ₹1,00,000 daily reset capital.

- **Exact `conductor_fo` Restriction**: `ONLY_POOL` restricts eligible books strictly to `fade20` and `fade60` (excluding `orbfade`; policy tag `fadeonly`).
- **Unverified Horizon Hypothesis**: Prefer `fade20` on a local spike (last 20m > 50% of signed 60m move) and `fade60` on full-hour deceleration. As flagged in the dossier, both horizons frequently react to the exact same underlying shock—creating overlapping triggers and double-taps rather than true horizon diversification.

---

## 3. 45-Day Replay Stability

| Window | Days | Net ₹ | Gross ₹ | Fees ₹ | Avg/d ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Closes (Loss%) | ≥20% | Sweep/Touch |
|---|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|
| All 45d | 43 | -137,431.60 | -123,600.75 | +13,830.85 | -3,196.08 | 5/20/18 | -203,453.96 | -165,819.24 | 53 (64.2%) | 2 | 25/38 |
| Early 22d (≤20 Nov) | 22 | -137,777.69 | -129,876.50 | +7,901.19 | -6,262.62 | 2/12/8 | -156,030.47 | -137,777.69 | 31 (71.0%) | 0 | 16/18 |
| Later 23d (≥23 Nov) | 21 | +346.09 | +6,275.75 | +5,929.66 | +16.48 | 3/8/10 | -62,352.87 | -28,041.55 | 22 (54.5%) | 2 | 9/20 |
| 21–24 Dec | 3 | -12,435.30 | -11,501.75 | +933.55 | -4,145.10 | 0/1/2 | -12,435.30 | -12,435.30 | 4 (75.0%) | 1 | 4/0 |
| Strict whole | 32 | -35,903.85 | -26,208.00 | +9,695.85 | -1,122.00 | 5/13/14 | -101,926.21 | -64,291.49 | 36 (61.1%) | 2 | 17/26 |

1. **Illusory Later-Half Recovery**: Later 23d appears flat (**+346.09 ₹**), but **94.5%** of gross profit (`+6,275.75 ₹`) was consumed by fees (`+5,929.66 ₹`), `8` of `11` active days were red, and excluding the top 2 days drops Later 23d to **-62,352.87 ₹**. A single outlier session (`2026-12-04`, **+55,807.75 ₹**) masks **-55,461.66 ₹** of losses across the other 20 sessions.
2. **21–24 Dec Reality Check**: On `4` trades with **100% pure sweep/sweep** fills (`4/0`), the book lost **-12,435.30 ₹** (`0` green days, `75.0%` loss rate).
3. **Strict Whole-Day & Fee Drag**: Even on 32 clean whole days, the book lost **-35,903.85 ₹** (**-101,926.21 ₹** ex-best-2). Across 45d, `28` of `53` trades relied on at least one `touch` fill (`8 sweep/touch`, `10 touch/touch`, `10 touch/sweep`), meaning real-world sweep execution would worsen realized P&L further.

---

## 4. Trade-Level Forensics

### Exit Reasons & Regimes
- **Exit Mechanism Failure**: `COUNCIL FWD_TRAIL` accounted for `36` of `53` exits (**67.9%**) with an **8.3% win rate** (`3W / 33L`) and **-235,924.07 ₹** net loss (`-6,553.45 ₹/trade`). While its 3 winners generated `+64,184.71 ₹`, its 33 losers bled **-300,108.78 ₹** (`-9,094.21 ₹` avg loss). Conversely, `COUNCIL STALL_LOCK` (`12t`, **100% W**, `+75,222.26 ₹`), `COUNCIL BE_LOCK` (`3t`, **100% W**, `+5,751.69 ₹`), and `TIME (council forced flat)` (`1t`, `+19,307.12 ₹`) were profitable, while `COUNCIL TIME` (`1t`) lost `-1,788.60 ₹`.
- **Regime Breakdown**: Paradoxically for a fade book, the worst bleed occurred in non-trending regimes: `COMPRESSION` (`6t`, `1W/5L`, **-50,439.53 ₹**; strict `-32,227.40 ₹`), `UNCERTAIN` (`8t`, `1W/7L`, **-44,050.49 ₹**; strict `-29,633.92 ₹`), `RANGE` (`3t`, `1W/2L`, **-16,426.55 ₹**), and `WARMING` (`3t`, `1W/2L`, **-12,122.37 ₹**). `DIRECTIONAL` lost **-11,780.14 ₹** (`8W/9L`, though strict `+15,901.92 ₹`), `EXHAUSTION` lost **-2,635.32 ₹**, and `BREAKOUT` (`+22.80 ₹`) was **-48,964.95 ₹** ex-best.

### Side, Month, IST Time-of-Day & Hold Duration
- **PE Skew Disaster**: `PE` trades comprised **66.0%** of volume (`35t`, `34% W`) and generated **-125,832.51 ₹** (**91.6%** of total net losses), versus `CE` (`18t`, `39% W`, `-11,599.09 ₹`).
- **Monthly Drift**: `2026-10` (`16t`, `25% W`, **-96,719.83 ₹**), `2026-11` (`20t`, `30% W`, **-63,674.24 ₹**), `2026-12` (`17t`, `53% W`, **+22,962.47 ₹**—entirely reliant on `2026-12-04`'s `+48,987.75 ₹` across two trades).
- **IST Entry Window**: All buckets before 14:00 lost heavily—worst at `12:00-13:59` (`15t`, `27% W`, **-80,863.12 ₹**) and `10:30-11:59` (`10t`, `30% W`, **-39,717.99 ₹**), with `09:45-10:29` at `-26,612.75 ₹` (`21t`, `38% W`) and `09:15-09:44` at `-11,621.92 ₹` (`3t`, `33% W`). Only `14:00-14:59` (`4t`, `75% W`, `+21,384.18 ₹`) was green—a tiny `N=4` artifact unsuitable for a clock cutoff.
- **Hold Duration**: Instant blowups in `30-119s` (`3t`, `0% W`, **-35,589.83 ₹**, `-11,863.28 ₹/trade`), heavy bleed in `120-599s` (`22t`, `32% W`, `-53,087.78 ₹`) and `600-1799s` (`24t`, `42% W`, `-68,300.47 ₹`), and `>=1800s` (`4t`, `50% W`, `+19,546.48 ₹`).

### Top 5 Winners vs Top 5 Losers
- **Winners**: `2026-12-04 25450CE` (`164s`, `FWD_TRAIL`, **+36,040.88 ₹**); `2026-12-23 25600PE` (`3119s`, `TIME forced flat`, **+19,307.12 ₹**); `2026-11-04 23950PE` (`1041s`, `FWD_TRAIL`, **+15,196.96 ₹**); `2026-12-04 25800PE` (`327s`, `FWD_TRAIL`, **+12,946.87 ₹**); `2026-11-05 24450PE` (`1357s`, `STALL_LOCK`, **+12,265.94 ₹**).
- **Losers**: All 5 are PEs exiting via `COUNCIL FWD_TRAIL`: `2026-11-06 24650PE` (`766s`, **-15,695.83 ₹**); `2026-12-18 25750PE` (`537s`, **-13,446.48 ₹**); `2026-10-23 22650PE` (`95s`, **-13,341.83 ₹**); `2026-10-26 22700PE` (`54s`, **-13,171.40 ₹**); `2026-11-04 23900PE` (`1046s`, **-12,891.45 ₹**). Note `2026-11-04` took both a `+15.2k` winner and `-12.9k` loser on adjacent PE strikes—churning the same session.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `data/paper/2026-12-*.json`, `5` trades were recorded across `3` active days (`16–24 Dec` show `0` live paper trades despite `4` replay trades on `21–24 Dec` and `2026-12-18`; `2026-12-28` recorded `2` trades closing `+2,643.06 ₹` `net_rs`).

- **Reversal Rate**: **3 of 5** Dec trades (`60%`) reached `peak_pts > 0` before closing negative (`1` reached `>=+5%`, `0` reached `>=+10%`), and **1 of 3** active Dec days flipped from positive closed balance to negative.
- **`2026-12-28` Autopsy**:
  - `10:21:00→10:23:00 25400PE` (`110.85→110.50`): Reached **+10.05 pts (+9.1% MFE)** (worst `-5.45`), yet exited via `COUNCIL BE_LOCK` for **-564.46 ₹ net**. Because `BE_LOCK` sets the floor near raw entry without a fee/slippage buffer, a `-0.35 pt` exit slip plus transaction costs guaranteed a net loss after a `+9.1%` unrealized gain.
  - `10:52:00→10:58:58 25450PE` (`103.17→107.00`): Reached **+9.65 pts (+9.4% MFE)** (worst `-0.70`), exiting via `COUNCIL STALL_LOCK` for **+3,207.52 ₹** (~40% peak capture).

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`)

| Rule | All 43d Δ ₹ | Early 22d Δ ₹ | Later 21d Δ ₹ | Strict 32d Δ ₹ | Lost/Add ≥20% | AvoidedL/RefusedW | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| `failed_followthrough` | -3,765.38 | +6,637.37 | -10,402.75 | -5,670.10 | `0/0` | `0/0` | Fail (OOS drop) |
| `failed_thrust` | +13,691.89 | +31,281.03 | -17,589.14 | +5,979.99 | `1/0` | `6/4` (`2/3` Later) | Fail (OOS + kills runner) |
| `premium_refusal` | +0.00 | +0.00 | +0.00 | +0.00 | `0/0` | `0/0` | No-op |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | `0/0` | `0/0` | No-op |
| `trend_conflict` | +15,661.11 | +57,713.68 | -42,052.57 | -27,422.05 | `2/0` | `15/12` (`6/7` Later) | Severe early overfit |
| `unconfirmed_recovery` | **+114,808.11** | **+58,281.06** | **+56,527.05** | **+63,967.04** | **`0/0`** | `19/9` | Only dual-half gain |

- **`unconfirmed_recovery` Critical Caveat**: It is the only rule that improved both halves, strict (`+28,063.19 ₹`), and stress (`+127,359.62 ₹`) without touching either `>=20%` runner. However, **even with `unconfirmed_recovery`, full 45d net P&L remains negative at `-22,623.49 ₹`** (`Early 22d = -79,496.63 ₹`), it blocks `52.8%` (`28/53`) of trades, Later 21d still remains negative ex-best-2 (`-62,352.87 + 29,226.84 = -33,126.03 ₹`), and `+6,437.41 ₹` of Later improvement relies on `CashPath` alongside `9/20` touch-involved base fills.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Control Comparison**: `conductor_fo` (`-3,196.08 ₹/d`) underperforms `conductor` (`+4,868.36 ₹/d`) by **-8,064.44 ₹/d** and `futures_only` (`+3,091.18 ₹/d`) by **-6,287.26 ₹/d**, while beating `random_entry` (`-3,867.07 ₹/d`) by just **+670.98 ₹/d** (and losing to `random_entry` in Early 22d at `-6,262.62 ₹/d`).
- **Correlation**: Daily Pearson correlation vs `conductor` is **`-0.407`**, vs `futures_only` **`0.149`**, vs `random_entry` **`-0.133`**. The negative correlation to `conductor` is destructive—`conductor_fo` takes fade losses during trending sessions when `conductor` captures winners.
- **Clone Overlap**: Exact-entry `(day, int_sec, key)` Jaccard overlap is **`55.0%`** with `fade60` (`33/53` vs `40`) and **`40.7%`** with `fade20` (`24/53` vs `30`). Virtually every trade is a direct clone of two standalone books.
- **Overfitting Risk (`HIGH`)**: Carving out `14:00-14:59` (`N=4`), `BREAKOUT` (`+22.80 ₹`), or Early-tuned filters (`trend_conflict`, `failed_thrust`) is pure curve-fitting. Even `unconfirmed_recovery` leaves 45d net negative and Ex-best-2 negative in both halves.

---

## 8. Ranked Concrete Improvement Proposals (If Ever Re-Tested in Shadow)

1. **Apply `unconfirmed_recovery` + Shared-Shock Horizon Arbitration (No Double-Taps)**
   - *Mechanism*: Require `unconfirmed_recovery` on all triggers AND enforce the Doc 209 horizon rule (`fade20` only when `|Δ20m| > 0.5 * |Δ60m|` same-sign; else `fade60` only on deceleration), with a same-direction session cooldown after a shared-shock trade (preventing `2026-11-04` PE churn).
   - *Expected Benefit*: Preserves `unconfirmed_recovery`'s `+114,808.11 ₹` 45d lift (`+58.3k` Early / `+56.5k` Later) while cutting redundant shock re-entries.
   - *Runner Risk*: Low (`0/0` `>=20%` runners lost under `unconfirmed_recovery`).
   - *Execution/Fee Realism*: Cuts trades ~53% (saving ~`7,300 ₹` fees), but Later 21d still depends on `2026-12-04` and touch-heavy fills.

2. **Net-of-Cost `BE_LOCK` Floor + Structural Early-Invalidation Stop (Fix `FWD_TRAIL`)**
   - *Mechanism*: Set `COUNCIL BE_LOCK` stop floor to `entry + roundtrip_fees_pts + 0.5 pt` (rather than raw entry) once MFE >= `+6%`; replace lagging initial `FWD_TRAIL` stop with a structural underlying invalidation (exit if spot breaks faded 20m/60m extreme by `0.25x` ATR within first 180s).
   - *Expected Benefit*: Eliminates fee-negative `BE_LOCK` reversals like `2026-12-28 25400PE` (`+9.1%` peak -> `-564.46 ₹`) and truncates `30-119s` `-11.9k ₹` blowups (`2026-10-23`, `2026-10-26`).
   - *Runner Risk*: **Medium-High**—tightening early stops risks shaking out volatile `FWD_TRAIL` winners (`2026-12-04 25450CE` `+36,040.88 ₹` in 164s).
   - *Execution/Fee Realism*: Must model `1.0–1.5 pts` adverse sweep slippage on stop-outs.

3. **Realized-Expansion & PE-Asymmetry Filter (Structural Replacement for Regime/Clock Walls)**
   - *Mechanism*: Block fade entries (especially `PE` fades, `91.6%` of total loss) unless 60m underlying range exceeds a trailing multi-day median ATR threshold (suppressing low-volatility `COMPRESSION`/`UNCERTAIN` theta-bleed without hardcoding regime labels or IST hours).
   - *Expected Benefit*: Targets `-94,490.02 ₹` combined loss across `COMPRESSION` (`1W/5L`) and `UNCERTAIN` (`1W/7L`).
   - *Runner Risk*: Low (`0` `>=20%` runners occurred in `COMPRESSION` or `UNCERTAIN`).
   - *Execution/Fee Realism*: Saves ~`3,500 ₹` fees; requires strict OOS test given `trend_conflict`'s Later-half collapse (`-42,052.57 ₹`).

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Bar

**Recommendation: `RETIRE_CANDIDATE`**. `conductor_fo` has no standalone edge (`-137,431.60 ₹` 45d net; `-22,623.49 ₹` even with `unconfirmed_recovery`), duplicates `fade60` (`55.0%`) and `fade20` (`40.7%`), and actively harms portfolio construction (`-0.407` corr vs `conductor`). Retire from live/paper capital; track constituent `fade20`/`fade60` independently.

**Pre-Registered OOS Acceptance Bar (Required to Ever Re-Admit from Shadow)**:
- **Sample**: `>= 40` consecutive valid sessions AND `>= 30` closed trades post-`2026-12-28`, evaluated strictly on `sweep/sweep` fills (zero touch-fill credit).
- **Pass Criteria (all required)**: (1) Net after-fee P&L `> +1,500 ₹/day`; (2) `Ex-best-2` net P&L `> +0 ₹`; (3) Max DD `<= 35%` (`<= -35,000 ₹`); (4) `>=20%` runner rate `>= 8%`; (5) Positive net alpha over standalone `fade20` + `fade60`.
- **Kill Criteria (immediate permanent retirement)**: Cumulative OOS net `< -25,000 ₹`, OR loss rate `> 60%` after `20` trades, OR `ex-best-2 < -15,000 ₹` at `30` trades, OR `> 2` trades with MFE `>= +5%` closing red via `BE_LOCK`/trail friction.
