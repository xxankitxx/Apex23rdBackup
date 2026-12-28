<!-- Agent 032 | target=conductor_fd | kind=original_book | cluster=02_conductor_and_summit | verdict=RETIRE_CANDIDATE | confidence=HIGH | overfitting=HIGH | model=flash | generated=2026-12-28 19:30:25 IST -->

# Agent #032 Independent Research Report — `conductor_fd` (`original_book`)

## 1. Executive Verdict & Key Metrics Table

**Verdict: `RETIRE_CANDIDATE` (Confidence: `HIGH` | Overfitting Risk: `HIGH`).**

`conductor_fd` is a redundant, underperforming fade-augmented clone of the `conductor` family (`87.0%` exact-entry Jaccard overlap with five sibling books). Its headline 45-day after-fee net (`+₹108,403.88`, `+₹2,463.72/day`) hides catastrophic tail fragility: fees consume **55.6%** of gross profit, removing the top two days plunges P&L to **`-₹212,135.73`**, Strict whole days lose **`-₹74,965.63`**, `58.0%` of trades depend on optimistic `touch` fills, and true out-of-sample performance after its 14 Nov design date (`Later 23d ≥23 Nov`) collapsed to **`-₹323,704.30`** (`-₹328,089.39` Max DD). It trails base `conductor` by `-₹2,404.63/day` and `futures_only` by `-₹627.45/day`.

| Metric | Value | Benchmark / Context |
|---|---:|---|
| 45d Net (44 valid days, after fees) | **+₹108,403.88** | Gross `+₹243,893.00` / Fees `+₹135,489.12` (55.6% drag) |
| 45d Avg / Median Day | **+₹2,463.72 / -₹7,951.97** | vs `conductor` `-₹2,404.63/d`; vs `futures_only` `-₹627.45/d` |
| 45d Ex-Best-2 / Max DD | **-₹212,135.73 / -₹328,089.39** | 17G / 26R / 1 Idle (38.6% green days) |
| Early 22d vs Later 23d (22d valid) | **+₹432,108.18 vs -₹323,704.30** | `-₹755,812.48` OOS collapse; Later `5G/16R/1I` |
| Strict Whole Days (32d) | **-₹74,965.63** | Ex-best-2 `-₹334,005.23`; Gross `+₹16,100.50` |
| Fill Quality (`sweep/sweep` vs `touch`) | **196/467 (42.0%) pure sweep** | `271/467` (58.0%) rely on `touch` entry/exit |
| Clone Overlap (Jaccard) / Corr | **87.0% (415/467) / 0.287** | 87% overlap with `conductor_{ts,rt,m,f2,alt}` |
| Dec Peak-to-Loss Reversals | **79 / 156 trades (50.6%)** | `32` peaked `≥+5%`, `7` `≥+10%`, `3` `≥+15%`; 7 days green→red |

---

## 2. Exact Mechanics, Role & Hypothesis Tested

In `apex/engine/conductor.py` (`EXTRA_POOL` line 1084–1085 and `shadow_members()` line 1748), policy `"fade"` (`conductor_fd`, introduced `14 Nov night`, `docs/58`) starts from the champion's pool and appends three fade books:

```python
EXTRA_POOL = {"prexp": ("thr_sis", "thr_hw"),
              "fade": ("fade20", "fade60", "orbfade")}
```

`shadow_members()` iterates `EXTRA_POOL.get(policy, ())` **after the pool sort**, meaning `fade20` (20-min fade), `fade60` (60-min fade), and `orbfade` (opening-range fade) come **last on any same-step tie**.

- **Original Rationale (`docs/58`)**: Cited a 13-month per-second backtest (`708` trades, `+1.4%/trade`, `9/13` months up) claiming fades add profitable counter-trend diversification when the main pool is flat.
- **Unverified Candidate Hypothesis**: *"When multiple fades compete, compare the net payout to the nearest actual reclaim level and rank only fresh quotes."*
- **Observed Reality (Doc 192 §9 & Replay)**: Because fades sit at the bottom of priority, *"Added fades rarely get the account"* (only ~52/467 entries diverge from core `conductor_*` clones). Yet when they do fire—or alter cash/position state across the day—they degrade execution rather than adding edge (Doc 192 §9 30-session sweep: lost `158/265`, `18/28` red days, avg `+0.09`, ex-best2 `-0.54`, labeled `Retire: safe now`).

---

## 3. 45-Day Replay Stability

Excluding defective `2026-10-19` (`+₹195,042.50`, `15` closes):

| Window | Days | Net ₹ | Gross ₹ | Fees ₹ | Avg/d ₹ | Med/d ₹ | G/R/I | Ex-Best-2 ₹ | Max DD ₹ | Loss% | ≥20% |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| All 45d | 44 | +108,403.88 | +243,893.00 | +135,489.12 | +2,463.72 | -7,951.97 | 17/26/1 | -212,135.73 | -328,089.39 | 49.9% | 32 |
| Early 22d (≤20 Nov) | 22 | +432,108.18 | +505,410.75 | +73,302.57 | +19,641.28 | +7,796.28 | 12/10/0 | +111,568.57 | -70,675.97 | 43.2% | 16 |
| Later 23d (≥23 Nov) | 22 | -323,704.30 | -261,517.75 | +62,186.55 | -14,713.83 | -11,348.49 | 5/16/1 | -391,327.11 | -328,089.39 | 56.7% | 16 |
| 21–24 Dec | 3 | -128,652.13 | -122,349.50 | +6,302.63 | -42,884.04 | -28,602.25 | 0/3/0 | -74,962.64 | -128,652.13 | 69.7% | 2 |
| Strict whole | 32 | -74,965.63 | +16,100.50 | +91,066.13 | -2,342.68 | -9,347.01 | 11/20/1 | -334,005.23 | -293,536.19 | 52.1% | 23 |

Key stability failures:
1. **In-Sample vs OOS Cliff**: Designed `14 Nov`, `conductor_fd` made `+₹432.1k` in Early 22d (`≤20 Nov`), then imploded by **`-₹755,812.48`** (`-₹34,355/day`) in true OOS `Later 23d` (`-₹323.7k`, only 5 green days out of 22, `-₹391.3k` ex-best-2). Notably, `≥20%` runners stayed identical (`16` vs `16`), proving the collapse came from win-rate decay (`56.8%` → `43.3%`) and larger stop losses, not missing tail wins.
2. **Right-Tail / Outlier Illusions**: Removing just two days (`2026-11-17` at `+₹212,308.72` and the second-best `+₹108,230.89`) flips 45d Net by `-₹320,539.61` to **`-₹212,135.73`**.
3. **Strict Whole & Recent Collapse**: On `32` strict whole days, gross edge (`+₹16,100.50`) is completely erased by `₹91,066.13` in fees (`-₹74,965.63` net). In `21–24 Dec`, all 3 days were red (`-₹42,884.04/day`, `69.7%` loss rate).
4. **Fill-Basis Fragility**: `sweep/sweep` accounts for `196` fills (`42.0%`), `sweep/touch` `95` (`20.3%`), `touch/sweep` `90` (`19.3%`), and `touch/touch` `86` (`18.4%`), alongside `1` stale exit. With `58.0%` of trades relying on optimistic `touch` quotes, executable depth-adjusted expectancy is materially worse than `+₹2,464/day`.

---

## 4. Trade-Level Forensics

- **Exit Reasons (`-₹1.57M` Stop/Trail Bleed)**:
  - `COUNCIL SL`: `55t`, `0.0%` W, **`-₹1,005,229.32`** (`-₹18,276.90/trade`)
  - `COUNCIL FWD_TRAIL`: `108t`, `14.8%` W, **`-₹560,960.32`** (`-₹5,194.08/trade`)
  - `STOP (premium -10.0% / -10.1%)`: `10t`, `0.0%` W, **`-₹104,596.67`**
  - `COUNCIL STALL`: `27t`, `44.4%` W, `-₹13,443.93`
  - Offsetting profit came almost solely from `COUNCIL TP` (`10t`, `100%` W, `+₹596,378.05`), `COUNCIL TIME` (`13t`, `92.3%` W, `+₹335,410.32`), `COUNCIL STALL_LOCK` (`53t`, `100%` W, `+₹302,768.85`), `COUNCIL BE_LOCK` (`59t`, `98.3%` W, `+₹208,308.19`), `TAKEOVER by apex_edge` (`5t`, `100%` W, `+₹72,432.55`), and `TAKEOVER by ts_c20_9y` (`8t`, `75.0%` W, `+₹32,853.58`).
- **Regimes (Hypothesis Failure)**: Only trending `DIRECTIONAL` (`152t`, `+₹215,921.57`; ex-best `+₹22,963.48`) and `WARMING` (`51t`, `+₹181,642.48`) made money. Every non-trending or volatile regime where fades are expected to help lost heavily: `UNCERTAIN` (`-₹117,818.50`), `BREAKOUT` (`-₹108,611.31`), `EXHAUSTION` (`-₹30,785.08`), `COMPRESSION` (`-₹22,820.38`; **`-₹170,167.64`** on Strict days), and `RANGE` (`-₹1,371.54`; ex-best `-₹61,509.45`).
- **CE vs PE & Monthly Drift**: Extreme asymmetry: `CE` (`222t`, `55%` W) earned **`+₹344,678.73`**, while `PE` (`245t`, `46%` W) lost **`-₹236,274.85`** (a `₹580,953.58` spread). Monthly trajectory decayed sharply: Oct (`96t`, `53%` W, `+₹107,561.68`) → Nov (`191t`, `54%` W, `+₹285,062.60`) → Dec (`180t`, `44%` W, **`-₹284,220.40`**).
- **IST Time-of-Day & Hold Duration**: `09:15–09:44` (`+₹227,512.25`) and `12:00–13:59` (`+₹307,134.71`) carried the book, whereas mid-morning (`09:45–11:59`: `203t`, `-₹195,646.23`) and `14:00–14:59` (`51t`, **`-₹230,596.85`**, `-₹4,521.51/trade`) bled `-₹426,243.08`. By hold time, `<30s` (`7t`, `-₹36,459.42`), `30–119s` (`53t`, `23%` W, **`-₹487,758.37`**), and `120–599s` (`204t`, `-₹149,159.35`) lost **`-₹673,377.14`**, while `≥600s` (`203t`) generated **`+₹781,781.02`**.
- **Top 5 Winners / Losers**:
  - *Winners*: `10-27 22700CE` 686s `COUNCIL TP` (`+₹92,933.46`); `11-17 25450PE` 270s `COUNCIL TP` (`+₹82,162.68`); `11-17 25400CE` 900s `COUNCIL TIME` (`+₹82,126.26`); `11-17 25350CE` 900s `COUNCIL TIME` (`+₹75,200.63`); `12-08 26150PE` 626s `COUNCIL TP` (`+₹75,031.45`).
  - *Losers*: `11-17 25450CE` 390s `COUNCIL SL` (`-₹68,247.53`); `10-27 22750PE` 32s `COUNCIL SL` (`-₹44,414.85`); `12-01 25900PE` 81s `COUNCIL SL` (`-₹40,999.35`); `10-27 22650PE` 17s `COUNCIL SL` (`-₹40,284.69`); `10-27 22700CE` 75s `COUNCIL SL` (`-₹40,030.53`). Four of the five worst losses are sub-90s `COUNCIL SL` hits; `2026-10-27` alone suffered three top-5 SL losses (`-₹124.7k`) alongside one `#1` winner.

---

## 5. December Live Paper Record & Peak-to-Loss Reversal Autopsy

Across `156` Dec live paper trades (`19` active days):
- **`79` of `156` trades (50.6%)** had `peak_pts > 0` before closing negative: **`32`** (`20.5%`) peaked **`≥+5%`**, **`7`** peaked **`≥+10%`**, and **`3`** peaked **`≥+15%`**.
- **`7` Dec days** saw closed daily balance go positive and finish negative (e.g., `2026-12-23` hit `+₹28,985.15` peak before closing `-₹11,485.11`, a `-₹40,470.26` giveback; `12-16`, `12-17`, and `12-22` never even went positive, closing `-₹18.4k`, `-₹20.6k`, and `-₹63.4k`).
- **Mechanism of Reversal** (evidenced on `2026-12-28`, `+₹50,621.22` net): `LOCK` does not arm until **`+18%`** (`25250CE` armed `+18%` at `10:43:37` en route to `+40.5%` / `+₹29,912.71`), leaving a **wide `+5%` to `+17%` unguarded dead zone**. Thus `25300PE` (`09:21:00`) peaked `+12.80 pts (+10.4%)`, reversed `-12.75`, and scraped `+₹221.98` via `COUNCIL BE_LOCK`, while `25250PE` (`10:02:01`) peaked `+6.00 pts (+5.9%)` and crashed `-17.95 pts` into `COUNCIL SL` (`-₹28,553.06`), erasing a full winning trade. Combined with `COUNCIL FWD_TRAIL` (`14.8%` W) failing to protect modest MFE, half of December's trades round-tripped winners into full stops.

---

## 6. Audit of Isolated Rule Tests (`results_shadow_comparison.csv`, 43d)

| Rule | All Δ ₹ (43d) | Early Δ ₹ (22d) | Later Δ ₹ (21d) | Strict Δ ₹ (31d) | Lost/Add ≥20% | Direct / CashPath ₹ | Stress Δ ₹ |
|---|---:|---:|---:|---:|---|---:|---:|
| `failed_thrust` | **+115,434.23** | **+69,348.46** | **+46,085.77** | **+85,795.48** | **0 / 0** | +109,163.54 / +6,270.69 | +129,346.51 |
| `trend_conflict` | +145,810.25 | +117,303.62 | +28,506.63 | +62,976.89 | **3 / 0** | +119,093.30 / +26,716.95 | +183,643.07 |
| `failed_followthrough` | -78,768.45 | -89,451.67 | +10,683.22 | -77,167.48 | 1 / 0 | +19,229.00 / -97,997.45 | -78,797.65 |
| `unconfirmed_recovery` | -39,797.46 | -42,707.05 | +2,909.59 | -7,075.71 | 3 / 0 | -78,277.95 / +38,480.49 | +8,766.52 |
| `premium_refusal` | -30,764.55 | -30,764.55 | +0.00 | +0.00 | 0 / 0 | -32,945.16 / +2,180.61 | -28,819.73 |
| `spread_toll` | +0.00 | +0.00 | +0.00 | +0.00 | 0 / 0 | +0.00 / +0.00 | +0.00 |

- **`failed_thrust`** is the *only* clean rule: improved both halves (`+69.3k` early, `+46.1k` later) and Strict (`+85.8k`), lost `0/0` `≥20%` runners, avoided `20L/12W`, relied on Direct trade removal (`+109.2k`) rather than CashPath luck (`+6.3k`), and held under Stress (`+129.3k`). **Yet even with `failed_thrust`, Later 21d still loses `-₹269,865.17`** (`-₹12,850/day`) and Strict 31d is barely flat (`+₹18,583.21`).
- **`trend_conflict`** appears largest in headline Δ (`+₹145.8k`), but **destroyed 3 `≥20%` runners (`3/0`)**, refused 36 winners vs 48 losers, added just `+₹2,665.25` ExBest in Later 21d, and still left Later 21d at `-₹287,444.31`.
- **`failed_followthrough`**, **`unconfirmed_recovery`**, **`premium_refusal`**, and **`spread_toll`** either lost money, broke cash paths, killed runners, or never fired.

---

## 7. Controls, Correlation, Clone Overlap & Overfitting Risk

- **Benchmark Deficit**: `conductor_fd` (`+₹2,463.72/d`) underperforms base `conductor` (`+₹4,868.36/d`) by **`-₹2,404.63/d`** and simple `futures_only` (`+₹3,091.18/d`) by **`-₹627.45/d`**, beating only `random_entry` (`-₹3,867.07/d`).
- **Clone Redundancy**: Exact-entry `(day, int_sec, key)` Jaccard overlap is **87.0%** (`415/467` vs `425`) against five siblings (`conductor_ts`, `conductor_rt`, `conductor_m`, `conductor_f2`, `conductor_alt`) and **83.8%** (`413/467` vs `439`) against `conductor_f8`. Thus `88.9%` of entries merely duplicate the core `conductor` pool, while the remaining `52` fade/state-shifted entries create destructive P&L dispersion (explaining why daily P&L correlation with `conductor` drops to `0.287` despite `87%` entry overlap).
- **Overfitting Risk (`HIGH`)**: Designed `14 Nov` on a 13-month backtest, immediately failed in post-design OOS (`Later 23d: -₹323.7k`), fails `Ex-best-2` (`-₹212.1k`) and `Strict whole` (`-₹75.0k`), and rests on `58.0%` `touch` fills. Clock-wall patches (e.g., banning `14:00–14:59` `-₹230.6k`) would be pure hindsight curve-fitting.

---

## 8. Ranked Concrete Improvement Proposals (If Not Retired Immediately)

1. **Rank 1 — Structural Fade Gating (`failed_thrust` + Non-Trending Bleed Veto)**:
   - *Mechanism*: Apply Doc 207/210 `failed_thrust` universally and restrict `EXTRA_POOL["fade"]` (`fade20`, `fade60`, `orbfade`) admissions exclusively to confirmed thrust failures outside `BREAKOUT`/`UNCERTAIN` volatility expansions (or remove `EXTRA_POOL["fade"]` altogether to revert toward `conductor`).
   - *Benefit*: Captures `+₹115.4k` (`+₹69.3k` early / `+₹46.1k` later) and targets the `-₹226.4k` `BREAKOUT`/`UNCERTAIN` bleed and sub-90s `COUNCIL SL` blowups.
   - *Runner Risk*: Low (`0/0` `≥20%` runners lost under `failed_thrust`).
   - *Execution/Fee Realism*: Cuts low-expectancy churn (`467` trades, `₹135.5k` fees), improving net-of-sweep efficiency.

2. **Rank 2 — Exit Redesign (`COUNCIL FWD_TRAIL` Replacement + `+10%` Fee-Buffered BE Ratchet)**:
   - *Mechanism*: Replace or tighten `COUNCIL FWD_TRAIL` (`108t`, `14.8%` W, `-₹560,960.32`) and introduce an intermediate BE ratchet at `+10%` MFE (setting floor at `+1.5%` gross instead of waiting until `+18%` `LOCK`), plus a `<120s` momentum-failure guard on `30–119s` holds (`-₹487.8k`, `23%` W).
   - *Benefit*: Directly addresses the `32` Dec trades (`≥+5%`) and `7` trades (`≥+10%`) that reversed to losses.
   - *Runner Risk*: **Medium-High** — tightening the BE arm from `+18%` to `+10%` may prematurely stop out noisy `≥20%` runners (`32t`) before the `600–1799s` sweet spot (`+₹680.1k`).
   - *Execution/Fee Realism*: Must be stress-tested strictly on `sweep/sweep` exit fills (`181/467` exits currently use `touch`), as fast reversals slip `-2%` to `-4%` past tight BE triggers.

3. **Rank 3 — PE Confirmation Filter & Intraday Loss-Velocity Circuit Breaker**:
   - *Mechanism*: Require spot-structure confirmation (failed VWAP/prior-level reclaim) on `PE` entries (`245t`, `46%` W, `-₹236,274.85`) and halt new admissions for the session after `-₹30,000` realized+MTM drawdown or `2` consecutive `<120s` `COUNCIL SL` stops (a structural alternative to an arbitrary `14:00` IST cutoff).
   - *Benefit*: Prevents multi-SL cluster days like `2026-10-27` (`3` top-5 SL hits `-₹124.7k`) and `2026-12-22` (`-₹74,962.64`), reducing `Max DD` from `-₹328.1k`.
   - *Runner Risk*: Low-Medium (could cap rare late-session turnarounds after early whipsaws).
   - *Execution/Fee Realism*: Avoids degraded afternoon liquidity (`14:00–14:59` `-₹230.6k`) without hardcoded clock overfitting.

---

## 9. Final Recommendation & Pre-Registered Out-of-Sample Acceptance Bar

**Recommendation: `RETIRE_CANDIDATE`.** Do not invest live capital or patch cycles into `conductor_fd`. It shares `87.0%` of its entries with `conductor` clones, underperforms both `conductor` (`-₹2,404.63/d`) and `futures_only` (`-₹627.45/d`), failed OOS (`-₹323.7k`), fails `Ex-best-2` (`-₹212.1k`) and `Strict whole` (`-₹75.0k`), and still loses `-₹269.9k` in Later 21d even with `failed_thrust`.

**Pre-Registered OOS Acceptance Bar (strict gate if any modified fade-pool variant is ever re-tested):**
- **Sample Size**: `≥30` consecutive trading sessions (`≥250` closed trades) strictly OOS (`≥2026-12-29`), scored **100% on `sweep/sweep` funded after-fee whole-lot fills**.
- **Acceptance Metrics**: (1) After-fee Net `>+₹3,500/day` AND `Ex-best-2 >+₹1,000/day`; (2) Strict whole-day net `>0`, beating both `conductor` and `futures_only` on Calmar (`Net / Max DD ≥0.8`, `Max DD ≤₹125,000`); (3) `≥20%` runner rate preserved `≥6.0%` (`≥85%` retention) and `≥+5%` peak-to-loss reversals `<10%` of trades (down from `20.5%`).
- **Kill Criteria**: Immediate permanent retirement if at 15 sessions (or anytime): (a) cumulative `sweep/sweep` net `< -₹75,000`, (b) `Ex-best-2 < -₹50,000` at 30 sessions, (c) trails base `conductor` by `>₹1,000/day` over 20 sessions, or (d) fade-sourced trades (`fade20`/`fade60`/`orbfade`) have negative cumulative after-fee P&L.
