# Document 111: 500-Agent Adversarial Forensic Verification of Documents 106–110 and Production Codebase (Audit Package for ChatGPT)

> **Date:** 2026-11-25 IST  
> **Prepared for:** User & Independent ChatGPT Verification  
> **Production Code / Sizing / Deployment Changes Made in This Audit:** **NONE** (read-only audit + research verification artifacts only)  
> **Capital & Sizing Rules Enforced Throughout Verification:** Fresh `₹1,00,000` daily reset, strict `int(capital // (entry * 65)) * 65` whole lots (`LOT_SIZE = 65`), zero daily drawdown halts, zero post-loss cooldowns, zero time-of-day bans.

---

## 1. Executive Audit Verdict

**No — the headline profitability and code-implementation claims in Document 110 are FALSE, and multiple claims across Documents 106–109 fail causal or source-code verification.**

Specifically, Document 110's advertised **"Code-Implemented"** result (`+₹8,11,692.57`, `76.3%` win rate, `90W / 28L`, `10G / 0R`, "zero winners compromised"):
1. **Is NOT implemented in production code** — neither the `+4.0% / +0.5%` early breakeven lock nor the `90s / -3.0%` stagnation cut exists in `c20_8x.py`, `c20_9x.py`, `c20_9y.py`, `c20_9y_st15.py`, or `adv_expand.py`. Council books never run `_hard_stop_gain_trail` (`apex/engine_main.py:1779-1788`), and `t28_fill` / `t28_fwd` use `be_early_arm_pct = 4.5` on a **30-second SMA**, not `4.0%` on raw ticks.
2. **Relies on end-of-trade lookahead and fabricated `-3.0%` exit prices** (`research/audits/run_500_agents_loss_reduction_council.py:49-58`).
3. **Collapses when replayed causally on real 1-second `fastlab` bid/ask ticks** (all 24 active sessions cached in `data/research/fastlab/*.npz`):
   - On Doc 110's exact 10-day trade set without re-timing overlaps (`doc109_pool_10d_causal_1s_no_retime`): **4G / 6R, 116 trades (49W / 67L, 42.2% WR), `-₹18,771.97` gross (`-₹77,385.71` net after 50bp slippage/STT proxy)** — an `-₹8.30 lakh` collapse vs Doc 110's claimed `+₹8,11,692.57`.
   - With full chronological single-position re-timing (`doc109_pool_10d_causal_1s_retime`): **4G / 6R, 129 trades (57W / 72L, 44.2% WR), `+₹41,863.28` gross (`-₹25,352.23` after 50bp)**.
   - With 30s SMA BE + causal 90s stall + re-timing (`doc109_pool_10d_causal_sma30_retime`): **5G / 5R, 128 trades (45W / 83L, 35.2% WR), `+₹56,244.51` gross (`-₹8,195.93` after 50bp)**.
   - **Destroys winning trades:** Causal 1s `4.0% -> +0.5%` BE kills **31 of 54** original Doc 109 winners (even 30s SMA BE kills **11**), and a causal 90s stagnation clock (`peak < +2.5%` at `+90s`) chops **20 of 54** original winners!

### Radical Method Disclosure (How the "500 Agents" Executed)

To avoid any misrepresentation of tooling or agent counts:
- **500 Individual Deterministic Forensic Verifiers (`Agent 001`–`Agent 500`):** Implemented and executed sequentially in [`research/audits/doc111_500_agents_verify.py`](file:///d:/ApexOptions/research/audits/doc111_500_agents_verify.py), outputting structured machine-readable verdicts for every file hash, production parameter, live session, 1-second tick trajectory, sweep grid cell, and cross-document claim in [`research/audits/doc111_results/500_agents_verdicts.json`](file:///d:/ApexOptions/research/audits/doc111_results/500_agents_verdicts.json) and [`research/audits/doc111_results/forensic_summary.json`](file:///d:/ApexOptions/research/audits/doc111_results/forensic_summary.json).
- **10 Independent Read-Only LLM Code-Audit Subagents (via `run_workflow`):** Independently inspected `conductor.py`, `adv_expand.py`, `c20_*`, `paper.py`, `config.py`, `trade_conviction.py`, `voice.py`, `app.js`, `pool.json`, `weather.py`/`weather4.py`, tests, and Doc 106–110 scripts against exact line numbers.

### Aggregate Verdict Tally (500 Individual Verifiers)

| Verdict | Count | Percentage | Meaning |
|---|---:|---:|---|
| **VERIFIED** | **81** | 16.2% | Claim/hash/probe matches exact production code or empirical data |
| **REFUTED** | **44** | 8.8% | Claim directly contradicted by production code, 1s ticks, or causal replay |
| **DISCREPANCY** | **111** | 22.2% | Material divergence (non-causal filtering, missing guards, edge bug, regime violation, microstructure mismatch) |
| **PARTIAL** | **7** | 1.4% | Part of claim holds, remainder fails verification or has live gaps |
| **OBSERVED** | **257** | 51.4% | Empirical baseline measurement (24d/26d audits, 100 causal sweeps, raw book ledgers) |
| **TOTAL** | **500** | **100.0%** | Complete audit across codebase, Docs 105–110, 26 sessions, and 1s ticks |

<details><summary>Per-Domain Verdict Breakdown across all 500 Checks (click to expand)</summary>

| Audit Domain | Verdicts |
|---|---|
| Hash Audit (Doc 110) | `{'VERIFIED': 6}` |
| Hash Audit (Doc 106) | `{'REFUTED': 1, 'VERIFIED': 9}` |
| Production Code Parity | `{'REFUTED': 5, 'PARTIAL': 1}` |
| Constraint Compliance | `{'REFUTED': 1, 'DISCREPANCY': 1}` |
| Documentation Parity | `{'DISCREPANCY': 1}` |
| Regime Contract Parity | `{'REFUTED': 1}` |
| Edge-Case Bug Check | `{'DISCREPANCY': 1}` |
| Mathematical Formula Check | `{'REFUTED': 1}` |
| Pool Configuration | `{'DISCREPANCY': 1}` |
| Live Session Forensics | `{'OBSERVED': 1}` |
| Conviction Code Audit | `{'VERIFIED': 2}` |
| Conviction Commentary | `{'PARTIAL': 1}` |
| Probe: PE Flow Symmetry | `{'VERIFIED': 1}` |
| Probe: Rounded Prob Ordering | `{'DISCREPANCY': 1}` |
| Probe: Extreme Finite Inputs | `{'VERIFIED': 1}` |
| Probe: Voice._lead & _trigger | `{'PARTIAL': 1}` |
| Probe: UI Day Reset | `{'VERIFIED': 1}` |
| Probe: VWAP Sign Contract | `{'VERIFIED': 1}` |
| Probe: ER60 Edge Cases | `{'DISCREPANCY': 1}` |
| Probe: Account Gates | `{'PARTIAL': 1}` |
| Probe: adv_expand Blackout | `{'REFUTED': 1}` |
| Probe: adv_expand Runner Timeout | `{'VERIFIED': 1}` |
| Script Audit: Loops 1-3 | `{'DISCREPANCY': 1}` |
| Script Audit: 500-Agent Loops | `{'OBSERVED': 1}` |
| Script Audit: Nov 23 AEI Sensitivity | `{'PARTIAL': 1}` |
| Ledger Audit: Doc 108 | `{'DISCREPANCY': 1}` |
| Script Audit: Doc 109 | `{'DISCREPANCY': 1}` |
| Script Audit: Doc 110 | `{'REFUTED': 1}` |
| Forensic Fact Check: Agent 37 | `{'PARTIAL': 1}` |
| Doc 110 Override Breakdown | `{'DISCREPANCY': 1}` |
| Code Check: runtime_admit vs offline_admit | `{'VERIFIED': 1}` |
| Code Check: Missing weather_trig in live replay | `{'VERIFIED': 1}` |
| Code Check: Lot sizing compliance | `{'VERIFIED': 1}` |
| Data Check: Sub-4.5% vs >=4.5% peaks in t28_fill overrides | `{'OBSERVED': 1}` |
| Data Check: Missing weather coverage in paper | `{'OBSERVED': 1}` |
| Test Check: Normal Duo & Doc71/72 parity | `{'VERIFIED': 1}` |
| Doc 105 Check: Audio & WebSocket claim | `{'VERIFIED': 1}` |
| Doc 107 Check: 26-session book deployment dates | `{'VERIFIED': 1}` |
| Doc 106 Check: AEI_THRESH=70 vs recorded 23 Nov entries | `{'PARTIAL': 1}` |
| 26-Session Audit | `{'VERIFIED': 2, 'OBSERVED': 14, 'DISCREPANCY': 10}` |
| 1-Sec Trade Microstructure | `{'DISCREPANCY': 90, 'VERIFIED': 28}` |
| Causal Portfolio Replay | `{'OBSERVED': 12}` |
| Stagnation Price Audit | `{'REFUTED': 8, 'OBSERVED': 5}` |
| Winner Destruction (1s BE) | `{'REFUTED': 10}` |
| Winner Destruction (90s Stall) | `{'REFUTED': 10}` |
| Lookahead Audit Summary | `{'REFUTED': 1}` |
| Causal Sensitivity Sweep | `{'OBSERVED': 100}` |
| Live Conductor Trade Audit | `{'OBSERVED': 74}` |
| Oracle vs Causal Audit | `{'VERIFIED': 1}` |
| Individual Book Truth Audit | `{'VERIFIED': 20}` |
| Cross-Document Audit | `{'VERIFIED': 2, 'DISCREPANCY': 1, 'REFUTED': 4}` |
| Production Regime 24d Trade Audit | `{'OBSERVED': 48}` |

</details>

---

## 2. Forensic Audit of Document 110 (500-Agent Council & Loss-Slashing Claims)

### 2.1 Production Code Contradiction: Doc 110's "Code-Implemented" Rules Do Not Exist

Document 110 (`docs/110_...md:6, 48-57, 79-85`) claims `"Status": "Code-Implemented"` for `+4.0% / +0.5%` early breakeven lock and a `90s` stagnation cut (`-3.0%`). Inspection of every strategy module proves otherwise:

| Module / Book | Claimed in Doc 110 | Exact Code Reality Observed | Verdict |
|---|---|---|---|
| `apex/engine/council/c20_8x.py:29` | `+4.0% -> +0.5%` BE lock | `EXTRA`: `BE_ARM=0.15` (+15%), `BE_LOCK=0.02` (+2%), `MID_KEEP=0.20`, `GB_ARM=0.6` (+60%), `GB_KEEP=0.7`. No 4% BE, no 90s stall cut. | **REFUTED** (`Agent 017`) |
| `apex/engine/council/c20_9x.py:49,57,121-129,206-224` (`c20_9y` exits) | `+4.0% -> +0.5%` BE + `90s/-3%` stall | Normal days (`day >= 2026-11-21`): `R_ARM=0.08` (+8%), `BE_LOCK=0.02`, `STALL_TIME=120`s (`STALL_LOCK=0.55`, **only arms when `g >= +8%`**). Expiry days disable `ramp`, reverting to `BE_ARM=0.15` (+15%), `GB_ARM=0.60`. | **REFUTED** (`Agent 018`) |
| `apex/engine/council/c20_9y_st15.py:7,19,25-34` | `90s / -3.0%` stagnation cut | `ST = dict(AFTER=900, PK=0.08, BAND=0.04)` (15-min band on normal days). Docstring explicitly notes cutting flat trades at 10 min had positive future drift (`+4.6%`). | **REFUTED** (`Agent 019`) |
| `apex/engine/council/adv_expand.py:29-37,149` | `+4.0% -> +0.5%` BE, `90s/-3%` stall, `ZERO` time bans | `NORM = dict(sl=0.15, be=0.09, gb=0.20, keep=0.55, trail=35.0, hold=5400, dt=0.52)`; `EXP = dict(sl=0.15, be=0.15, gb=0.25, keep=0.50, trail=25.0, hold=1200, dt=0.60)`. BE floor is `+2.0%` (`e * 1.02`), NOT `+0.5%`; `CHOP_VETO_T0=3300` (10:10) & `CHOP_VETO_T1=6000` (10:55) still active! | **REFUTED** (`Agent 020, 021, 042`) |
| `apex/config.py:399-401,426` (`t28_fill`, `t28_fwd`) | `be_early_arm_pct=4.0%`, `ts_min_s=90s` | `t28_fill` & `t28_fwd` set `be_early_arm_pct=4.5` (NOT `4.0`), `be_early_floor_pct=0.5`, `be_arm_pct=8.0`, `stall_time_s=120`, `stall_lock_pct=0.55`, `ts_min_s=None`. `c20_9y` has `be_early_arm_pct=None`. | **PARTIAL** (`Agent 023`) |
| `apex/engine/paper.py:741-847, 1594-1605` & `engine_main.py:1779-1788` | Raw-tick BE + 90s stall everywhere | Council books (`c20_9y`, `adv_expand`) hit `continue` at `engine_main.py:1788` and **never** enter `_hard_stop_gain_trail`. Even on `t28_fill`, `be_early_arm_pct=4.5` evaluates **30-second SMA** (`gt_smooth_s=30.0`), runs *after* `fill_tgt=10.0 / fill_stop=7.0`, and `STALL_LOCK` requires `pk >= 8.0%`. | **REFUTED** (`Agent 024`) |

Furthermore, of the **39 `EARLY_BE_LOCK` overrides** in `council_loss_reduction_results.json` (`Agent 051, 055`), **`13` were `t28_fill` trades** that *already* ran live with `be_early_arm_pct=4.5%` (30s SMA) — yet stopped out before a 30s SMA could arm BE (`c20_9y`: `15`, `adv_expand`: `11`). Breakdown of all 118 Doc 110 rows: `ORIGINAL=66`, `EARLY_BE_LOCK=39` (incl. `3` orig winners raised to `+0.5%`), `STAGNATION_CUT=13` (`0` orig winners).

### 2.2 Four Causal & Lookahead Violations in `run_500_agents_loss_reduction_council.py`

Verification of [`research/audits/run_500_agents_loss_reduction_council.py`](file:///d:/ApexOptions/research/audits/run_500_agents_loss_reduction_council.py) (`lines 37–63`) proves how `+₹8,11,692.57` was manufactured from the `118`-trade baseline (`+₹3,25,399.75`, `54W / 64L`):
1. **End-of-Trade Exit Lookahead (`if ex < floor_px:` at lines 49–52):** The script checks `if pk_ret >= 4.0: if ex < floor_px: new_ex = floor_px` using only full-trade `[t_in, t_out]` MFE (`pk_ret`) and final exit (`ex`). Because all `54/54` original winners finished above entry (`51` above `+0.5%`, `3` between `+0.13%` and `+0.23%` which were artificially raised to `+0.5%`), the script **skipped inspecting intra-trade dips on every winner**.
   - **1-Second Tick Reality:** Checking real chronological ticks in `data/research/fastlab/*.npz`, **31 of 54** original winners reached `+4.0%` and subsequently dropped `<= +0.5%` (stopout!). Even smoothing with a 30-second SMA (`gt_smooth_s=30.0`), **11** winners still get stopped out prematurely (`Agent 250`).
2. **Full-Trade MFE Lookahead on `90s` Stagnation (`elif pk_ret < 2.5 and hold_s > 90.0:` at line 55):** Exempts any trade whose *eventual* full-trade peak reached `+2.5%` even if it happened minutes later (`52` of `54` original winners held `> 90s`). On real 1-second ticks at `+90s`, **20 of 54 original winners** had `pk_90s < +2.5%` and would be chopped (`Agent 240–250`). Conversely, **4 of Doc 110's 13 `STAGNATION_CUT` losers** themselves reached a higher 1s peak *after* `90s` than at `<= 90s` (`2026-11-09 09:26:56`: `pk90=-0.08%` -> `1s_pk=+1.13%`, `2026-11-18 14:19:39`: `pk90=-0.03%` -> `1s_pk=+1.56%`, `2026-11-19 10:55:08`: `pk90=+0.41%` -> `1s_pk=+0.57%`, `2026-11-20 10:49:19`: `pk90=+1.66%` -> `1s_pk=+2.38%`).
3. **Hardcoded Synthetic `-3.0%` Exit Price (`stall_px = ent * 0.97` at lines 56–58):** All `13` `STAGNATION_CUT` trades were assigned an artificial `-3.00%` fill whenever `ex < ent * 0.97`, ignoring real market bids at `t_in + 91s` (which were as bad as **`-12.18%`** on Nov 23 `12:37:55` and **`-10.04%`** on Nov 23 `10:07:30`). Worse, 8 of those 13 already breached `-3.0%` by `+91s` (`Agent 217–229`).
4. **No Chronological Single-Position Re-Timing & Omitted Pillar 3 (lines 6, 34–43, 61–63):** Replays the identical 118 timestamps without freeing capital/slot at modified exit times (e.g., on `2026-11-23 14:02:27`, lot count inflates to 51 lots vs 18 baseline), and contains **zero lines implementing claimed Pillar 3** (`ER60 >= 0.08`, `vwap_z >= -2.0` — even though across those exact `118` baseline trades, **`10` have `er60 < 0.08`**, **`62` have `er60 = None`**, and `0` have `vwap_z < -2.0`).

### 2.3 Marquee Winners Destroyed by Causal Replay of Doc 110's Rules (`fastlab` 1s Ticks)

| Day & Time | Book / Strike | Orig Return | Orig Peak (1s) | `90s` Peak | Causal 1s Exit (`BE=4%/0.5%` or `90s Stall`) | What Happened |
|---|---|---:|---:|---:|---:|---|
| 2026-11-17 13:04:22 | c20_9y `25450 PE` | +62.75% | +79.8% | +22.92% | `+0.20%` at `+21s` (`CAUSAL_BE_1S`) | Crossed +4%, wicked <= +0.5% within 21s; killed before +62.8% rally! |
| 2026-11-23 11:33:04 | adv_expand `25650 PE` | +63.63% | +63.8% | +0.36% | `-6.79%` at `+91s` (`CAUSAL_STALL`) / `-2.21%` at `+204s` (`BE_1S`) | Slow-start +63.6% runner killed by BOTH 90s stall AND 1s BE! |
| 2026-11-17 09:40:06 | c20_9y `25300 CE` | +41.56% | +44.0% | +7.75% | `-0.20%` at `+103s` (`CAUSAL_BE_1S`); `+2.8%` at `+128s` (`SMA30`) | Killed by BOTH 1s BE and 30s SMA BE! |
| 2026-11-17 13:29:43 | c20_9y `25350 CE` | +33.97% | +45.3% | +12.04% | `-0.08%` at `+72s` (`CAUSAL_BE_1S`); `-4.9%` at `+82s` (`SMA30`) | Killed by BOTH 1s BE and 30s SMA BE! |
| 2026-11-13 11:09:18 | t28_fill `25250 PE` | +26.48% | +26.8% | +0.43% | `-1.51%` at `+91s` (`CAUSAL_STALL` / `BE_1S` / `SMA30`) | +26.5% winner had 0.43% peak at 90s; chopped by 90s stall & BE! |
| 2026-11-09 11:57:17 | c20_9y `25050 PE` | +23.36% | +46.1% | +0.79% | `-4.02%` at `+91s` (`CAUSAL_STALL`); `+1.7%` at `+175s` (`BE_1S`) | +23.4% winner had +0.79% peak at 90s; killed by BOTH rules! |
| 2026-11-17 14:43:28 | t28_fill `25500 PE` | +17.85% | +30.3% | +9.08% | `+0.40%` at `+39s` (`CAUSAL_BE_1S`) | Crossed +4% early, wicked back <= +0.5% at +39s! |
| 2026-11-09 10:38:12 | c20_9y `24950 PE` | +14.39% | +36.0% | -0.18% | `-12.19%` at `+91s` (`CAUSAL_STALL`) | Chopped at -12.19% at 91s before reversing for +14.4%! |

<details><summary>Complete List of All 31 (1s BE), 11 (SMA30 BE), and 20 (90s Stall) Winners Killed (click to expand)</summary>

**All 11 Winners Killed Even Under 30-Second SMA BE (`4.0% -> +0.5%`):**
- `Agent 101` `2026-11-11 10:00:10 t28_fill 25350CE`: `1s_pk=+7.7% sma30_pk=+7.4% 90s_pk=4.594921402660224 | real_1s_ex=248.85 (CAUSAL_BE_1S) | real_sma_ex=248.45 (CAUSAL_BE_SMA30) | WINNER_KILLED_BY_1S_BE (+5.0%->+0.3% at +143s) ; WINNER_KILLED_BY_SMA30_BE (+5.0%->+0.1% at +1227s)`
- `Agent 104` `2026-11-11 12:12:47 t28_fill 25450PE`: `1s_pk=+9.9% sma30_pk=+8.7% 90s_pk=4.281845023853892 | real_1s_ex=276.05 (CAUSAL_BE_1S) | real_sma_ex=275.30 (CAUSAL_BE_SMA30) | WINNER_KILLED_BY_1S_BE (+10.0%->-0.3% at +242s) ; WINNER_KILLED_BY_SMA30_BE (+10.0%->-0.5% at +255s)`
- `Agent 112` `2026-11-12 11:15:10 t28_fill 25350PE`: `1s_pk=+9.6% sma30_pk=+7.3% 90s_pk=4.343809173640389 | real_1s_ex=217.00 (CAUSAL_BE_1S) | real_sma_ex=211.90 (CAUSAL_BE_SMA30) | WINNER_KILLED_BY_1S_BE (+10.1%->+0.3% at +103s) ; WINNER_KILLED_BY_SMA30_BE (+10.1%->-2.1% at +1207s)`
- `Agent 117` `2026-11-13 09:46:54 t28_fill 25150CE`: `1s_pk=+9.7% sma30_pk=+8.2% 90s_pk=7.43386404854911 | real_1s_ex=189.80 (CAUSAL_BE_1S) | real_sma_ex=188.00 (CAUSAL_BE_SMA30) | WINNER_KILLED_BY_1S_BE (+10.6%->+0.4% at +222s) ; WINNER_KILLED_BY_SMA30_BE (+10.6%->-0.5% at +240s)`
- `Agent 119` `2026-11-13 10:19:25 t28_fill 25150CE`: `1s_pk=+17.3% sma30_pk=+14.9% 90s_pk=1.0125906139889507 | real_1s_ex=180.70 (CAUSAL_STALL) | real_sma_ex=180.70 (CAUSAL_STALL) | WINNER_KILLED_BY_1S_BE (+11.4%->-0.3% at +448s) ; WINNER_KILLED_BY_SMA30_BE (+11.4%->-0.8% at +464s) ; WINNER_KILLED_BY_90S_STALL (90s_pk=+1.0% < 2.5%; orig=+11.4% -> real_90s=-1.1%)`
- `Agent 120` `2026-11-13 11:09:18 t28_fill 25250PE`: `1s_pk=+26.8% sma30_pk=+26.8% 90s_pk=0.43010916761172524 | real_1s_ex=183.20 (CAUSAL_STALL) | real_sma_ex=183.20 (CAUSAL_STALL) | WINNER_KILLED_BY_1S_BE (+26.5%->+0.4% at +797s) ; WINNER_KILLED_BY_SMA30_BE (+26.5%->+0.2% at +812s) ; WINNER_KILLED_BY_90S_STALL (90s_pk=+0.4% < 2.5%; orig=+26.5% -> real_90s=-1.5%)`
- `Agent 131` `2026-11-17 09:40:06 c20_9y 25300CE`: `1s_pk=+44.0% sma30_pk=+38.3% 90s_pk=7.747870061402251 | real_1s_ex=76.00 (CAUSAL_BE_1S) | real_sma_ex=78.30 (CAUSAL_BE_SMA30) | WINNER_KILLED_BY_1S_BE (+41.6%->-0.2% at +103s) ; WINNER_KILLED_BY_SMA30_BE (+41.6%->+2.8% at +128s)`
- `Agent 137` `2026-11-17 13:29:43 c20_9y 25350CE`: `1s_pk=+45.3% sma30_pk=+41.7% 90s_pk=12.036268669814 | real_1s_ex=60.60 (CAUSAL_BE_1S) | real_sma_ex=57.70 (CAUSAL_BE_SMA30) | WINNER_KILLED_BY_1S_BE (+34.0%->-0.1% at +72s) ; WINNER_KILLED_BY_SMA30_BE (+34.0%->-4.9% at +82s)`
- `Agent 164` `2026-11-19 13:38:21 t28_fill 25350CE`: `1s_pk=+9.4% sma30_pk=+7.5% 90s_pk=1.9750854158357978 | real_1s_ex=165.55 (CAUSAL_STALL) | real_sma_ex=165.55 (CAUSAL_STALL) | WINNER_KILLED_BY_1S_BE (+10.5%->+0.2% at +747s) ; WINNER_KILLED_BY_SMA30_BE (+10.5%->+0.7% at +771s) ; WINNER_KILLED_BY_90S_STALL (90s_pk=+2.0% < 2.5%; orig=+10.5% -> real_90s=+0.6%)`
- `Agent 166` `2026-11-20 09:26:19 t28_fill 25350CE`: `1s_pk=+20.2% sma30_pk=+17.9% 90s_pk=6.872412948292839 | real_1s_ex=158.60 (CAUSAL_BE_1S) | real_sma_ex=153.40 (CAUSAL_BE_SMA30) | WINNER_KILLED_BY_1S_BE (+8.3%->+0.9% at +71s) ; WINNER_KILLED_BY_SMA30_BE (+8.3%->-2.4% at +258s)`
- `Agent 176` `2026-11-20 11:42:08 t28_fill 25500CE`: `1s_pk=+9.9% sma30_pk=+8.6% 90s_pk=6.141903355817591 | real_1s_ex=141.20 (CAUSAL_BE_1S) | real_sma_ex=143.15 (CAUSAL_BE_SMA30) | WINNER_KILLED_BY_1S_BE (+10.1%->-0.3% at +277s) ; WINNER_KILLED_BY_SMA30_BE (+10.1%->+1.1% at +296s)`

**All 20 Winners Chopped at 90s by `pk_90s < +2.5%`:**
- `2026-11-09 09:35:29` `c20_9y` `25000PE` | Orig=`+6.67%` | `pk_90s=+0.95%` | `real_91s_ret=-3.34%`
- `2026-11-09 10:38:12` `c20_9y` `24950PE` | Orig=`+14.39%` | `pk_90s=-0.18%` | `real_91s_ret=-12.19%`
- `2026-11-09 11:57:17` `c20_9y` `25050PE` | Orig=`+23.36%` | `pk_90s=+0.79%` | `real_91s_ret=-4.02%`
- `2026-11-11 09:25:33` `t28_fill` `25300CE` | Orig=`+11.94%` | `pk_90s=+0.22%` | `real_91s_ret=-3.11%`
- `2026-11-11 11:55:41` `t28_fill` `25450PE` | Orig=`+10.56%` | `pk_90s=+0.54%` | `real_91s_ret=+0.62%`
- `2026-11-11 13:20:01` `t28_fill` `25400PE` | Orig=`+4.77%` | `pk_90s=+2.38%` | `real_91s_ret=+1.74%`
- `2026-11-11 13:35:33` `t28_fill` `25300PE` | Orig=`+10.18%` | `pk_90s=+1.93%` | `real_91s_ret=+0.95%`
- `2026-11-13 10:19:25` `t28_fill` `25150CE` | Orig=`+11.44%` | `pk_90s=+1.01%` | `real_91s_ret=-1.09%`
- `2026-11-13 11:09:18` `t28_fill` `25250PE` | Orig=`+26.48%` | `pk_90s=+0.43%` | `real_91s_ret=-1.51%`
- `2026-11-16 09:46:20` `t28_fill` `25250CE` | Orig=`+11.11%` | `pk_90s=+1.50%` | `real_91s_ret=-2.38%`
- `2026-11-16 10:24:28` `t28_fill` `25350PE` | Orig=`+9.33%` | `pk_90s=+1.12%` | `real_91s_ret=-4.40%`
- `2026-11-16 14:30:16` `t28_fill` `25300PE` | Orig=`+2.48%` | `pk_90s=+0.68%` | `real_91s_ret=-0.64%`
- `2026-11-18 09:30:53` `t28_fill` `25350PE` | Orig=`+10.23%` | `pk_90s=+1.06%` | `real_91s_ret=-1.18%`
- `2026-11-18 14:15:53` `t28_fill` `25200CE` | Orig=`+11.61%` | `pk_90s=+1.65%` | `real_91s_ret=-0.41%`
- `2026-11-19 09:52:42` `t28_fill` `25200CE` | Orig=`+10.46%` | `pk_90s=+1.19%` | `real_91s_ret=-2.90%`
- `2026-11-19 11:26:50` `t28_fill` `25300CE` | Orig=`+10.02%` | `pk_90s=+1.75%` | `real_91s_ret=+1.75%`
- `2026-11-19 13:38:21` `t28_fill` `25350CE` | Orig=`+10.54%` | `pk_90s=+1.98%` | `real_91s_ret=+0.61%`
- `2026-11-20 10:45:07` `t28_fill` `25500CE` | Orig=`+11.49%` | `pk_90s=+1.08%` | `real_91s_ret=-0.83%`
- `2026-11-23 10:46:40` `c20_9y` `25650PE` | Orig=`+2.26%` | `pk_90s=+0.12%` | `real_91s_ret=-4.29%`
- `2026-11-23 11:33:04` `adv_expand` `25650PE` | Orig=`+63.63%` | `pk_90s=+0.36%` | `real_91s_ret=-6.79%`

</details>

### 2.4 Real Executable Bids (`+91s`) vs Doc 110's Synthetic `-3.0%` across All 13 `STAGNATION_CUT` Trades

| Day & Time | Book / Option | Entry (₹) | Orig Exit (₹) | Doc 110 Synth Exit (`-3.0%`) | Real Bid at `+91s` (₹) | Real `+91s` Return | Synthetic Cushion (pts) |
|---|---|---:|---:|---:|---:|---:|---:|
| 2026-11-09 09:26:56 | `c20_9y` 24850CE | 176.80 | 154.65 | **171.50** | **170.75** | **-3.42%** | +0.75 |
| 2026-11-11 09:46:43 | `t28_fill` 25400CE | 253.00 | 235.85 | **245.41** | **256.65** | **+1.44%** | -11.24 |
| 2026-11-11 14:00:36 | `c20_9y` 25300PE | 265.85 | 241.00 | **257.87** | **255.60** | **-3.86%** | +2.27 |
| 2026-11-12 11:06:27 | `t28_fill` 25350PE | 215.00 | 199.45 | **208.55** | **209.00** | **-2.79%** | -0.45 |
| 2026-11-13 09:57:30 | `t28_fill` 25200CE | 178.85 | 165.20 | **173.48** | **172.95** | **-3.30%** | +0.53 |
| 2026-11-18 14:19:39 | `t28_fill` 25250CE | 186.45 | 172.10 | **180.86** | **181.35** | **-2.74%** | -0.49 |
| 2026-11-19 09:36:40 | `t28_fill` 25200PE | 167.55 | 150.75 | **162.52** | **154.45** | **-7.82%** | +8.07 |
| 2026-11-19 10:02:31 | `t28_fill` 25250CE | 167.40 | 155.05 | **162.38** | **156.00** | **-6.81%** | +6.38 |
| 2026-11-19 10:55:08 | `t28_fill` 25300CE | 158.20 | 146.75 | **153.45** | **158.60** | **+0.25%** | -5.15 |
| 2026-11-20 10:49:19 | `t28_fill` 25500CE | 153.50 | 142.20 | **148.89** | **156.10** | **+1.69%** | -7.21 |
| 2026-11-20 11:24:42 | `t28_fill` 25500CE | 139.00 | 129.40 | **134.83** | **132.55** | **-4.64%** | +2.28 |
| 2026-11-23 10:07:30 | `c20_9y` 25700PE | 156.85 | 134.05 | **152.14** | **141.10** | **-10.04%** | +11.04 |
| 2026-11-23 12:37:55 | `c20_9y` 25550PE | 98.90 | 84.95 | **95.93** | **86.85** | **-12.18%** | +9.08 |

--- 

## 3. Causal vs Non-Causal Portfolio Benchmarks (Gross & Net After 50bp Slippage/STT Proxy)

Every benchmark below enforces strict single-position whole lots (`int(cap // (entry * 65)) * 65`) with fresh `₹1,00,000` daily reset. Aligned `run_causal_tick_portfolio` parity against `apex/conductor/account_sim.py` (`Agent 214`: `prod_regime_24d_baseline`) achieves **exact zero divergence (`190 trades, +₹5,32,129.00`)**.

| Benchmark Configuration | Days (`G/R/F`) | Trades (`W/L`, WR%) | Gross P&L | 50bp Cost Proxy | Net After 50bp |
|---|---:|---:|---:|---:|---:|
| `doc109_pool_10d_baseline` | 10G / 0R / 0F | 118 (54W/64L, 45.8%) | **₹+325,399.75** | ₹63,649.78 | **₹+261,749.97** |
| `doc109_pool_10d_causal_1s_no_retime` | 4G / 6R / 0F | 116 (49W/67L, 42.2%) | **₹-18,771.97** | ₹58,613.74 | **₹-77,385.71** |
| `doc109_pool_10d_causal_1s_retime` | 4G / 6R / 0F | 129 (57W/72L, 44.2%) | **₹+41,863.28** | ₹67,215.51 | **₹-25,352.23** |
| `doc109_pool_10d_causal_sma30_retime` | 5G / 5R / 0F | 128 (45W/83L, 35.2%) | **₹+56,244.51** | ₹64,440.44 | **₹-8,195.93** |
| `doc109_pool_10d_causal_1s_be_only` | 6G / 4R / 0F | 127 (66W/61L, 52.0%) | **₹+90,138.77** | ₹67,225.51 | **₹+22,913.26** |
| `doc109_pool_10d_causal_sma30_be_only` | 9G / 1R / 0F | 123 (54W/69L, 43.9%) | **₹+185,929.25** | ₹65,556.44 | **₹+120,372.81** |
| `prod_regime_10d_baseline` | 8G / 2R / 0F | 88 (48W/40L, 54.5%) | **₹+429,100.75** | ₹48,799.25 | **₹+380,301.50** |
| `prod_regime_10d_causal_1s_retime` | 5G / 5R / 0F | 91 (41W/50L, 45.1%) | **₹+57,203.28** | ₹48,787.90 | **₹+8,415.38** |
| `prod_regime_10d_causal_sma30_be_only` | 9G / 1R / 0F | 89 (43W/46L, 48.3%) | **₹+236,258.75** | ₹48,988.63 | **₹+187,270.12** |
| `prod_regime_24d_baseline` | 12G / 4R / 8F | 190 (98W/92L, 51.6%) | **₹+532,129.00** | ₹102,910.16 | **₹+429,218.84** |
| `prod_regime_24d_causal_1s_retime` | 10G / 6R / 8F | 200 (97W/103L, 48.5%) | **₹+116,697.77** | ₹103,644.66 | **₹+13,053.11** |
| `prod_regime_24d_causal_sma30_be_only` | 12G / 4R / 8F | 190 (88W/102L, 46.3%) | **₹+279,932.25** | ₹100,585.04 | **₹+179,347.21** |
| `doc110_noncausal_claim` *(post-hoc lookahead script)* | 10G / 0R / 0F *(10d)* | 118 (90W/28L, 76.3%) | **₹+811,692.57** *(invalid)* | — | — |

--- 

## 4. Forensic Audit of Documents 106, 107, 108, and 109

### 4.1 Document 109 (`simulate_adaptive_conductor_10_green.py` -> `10G/0R`, `+₹3,25,399.75`)
- **Refuted on Regime Contract (`Agent 025, 048, 447`):** Production `apex/engine/conductor.py:777-822` (and regression tests `tests/test_normal_duo.py:65-92`, `tests/test_doc71_72_repairs.py:98-114`) strictly enforces `REGIME_NORMAL_BOOKS = ("t28_fwd", "t28_fill", "adv_expand")` (forbidding `c20_9y` on normal days) and `REGIME_EXPIRY_BOOKS = ("c20_9y", ..., "adv_expand")` (forbidding `t28_fill` on expiry days). Doc 109 bypassed `regime_admit`, taking:
  - **13 forbidden `t28_fill` trades across all 3 expiry days** (Nov 9: 3 trades `₹+2,951.00`, which flipped Nov 9 green by masking `c20_9y`'s `-₹1,657.50` loss!; Nov 17: 3 trades `+₹18,281.25`; Nov 23: 7 trades `-₹23,140.00`).
  - **11 forbidden `c20_9y` trades across 6 normal days** (Nov 11, 12, 13, 16, 18, 20; 5 of those 6 days lost money on `c20_9y`).
- **Omissions & Pool Violation (`Agent 029, 048, 448`):** Drops `t28_fwd`, ignores `apex/rules/pool.json` activation `from` dates (`t28_fill` `2026-11-21`, `adv_expand` `2026-11-22`), truncates 26 sessions to post-`2026-11-09` (`>= '2026-11-09'`), uses `time_in` string overlap, and omits `delta_block` and Gate 6.
- **Mathematical Formula Mismatch (`Agent 027`):** `docs/109_...md:32` defines `ER60` as a 60-second tick formula (`|Spot_t - Spot_{t-60}| / sum(|Delta tick_i|)`), whereas actual `apex/engine/weather.py:196-210, 449` computes `er_window(window=3600, step=60)` (60 one-minute marks over **1 hour**). In addition, `weather_trig.er60` is `None` in **62 of 118** Doc 109 trades (`adv_expand` 5/27, `c20_9y` 38/62, `t28_fill` 68/116 across all days — `Agent 056`).

### 4.2 Document 108 (`build_conductor_definitive_report.py` -> `+₹1,90,953.75`)
- **Post-Hoc VWAP Filtering Without Disclosure (`Agent 047`):** Doc 108 headlines `+₹1,90,953.75` (`60 trades, 21W/39L, 5G/5R`) as Conductor's audited live record. Actual raw `data/paper/2026-*.json -> conductor` across those 10 live days is **`+₹2,10,281.50` (`74 trades, 27W/47L, 5G/5R`)**. Retroactively filtering `vwap_z < -2.0` removed `14` trades (`6W / 8L`) and made cumulative P&L **`-₹19,327.75` WORSE** — notably dropping Nov 17 Trade #7 (`12:34:13` `25550 PE`, `+₹20,540`) and compounding Nov 17 down from `+₹2,81,297.25` to `+₹2,23,811.25` (`-₹57,486.00`). (Script also contains a sign-formatting bug at lines 104–108 where Raw column sign follows Audited column sign.)
- **Nov 23 Live Mid-Session Restarts (`Agent 030`):** Forensics of `data/paper/conductor_2026-11-23.jsonl` confirm the live Nov 23 Conductor was hot-restarted multiple times: blocked `adv_expand` at `09:20:06`; restarted after `10:13` admitting `adv_expand`; halted by `-20% DD` breaker `10:20–10:46`; restarted removing DD halt and admitting `t28_fwd` at `10:53`.

### 4.3 Document 107 & Research Loops (`accurate_current_system_audit.py`, `run_loops_1_to_3.py`, `run_500_agents_iterative_loops.py`)
- **Silent `vwap_z < -2.0` Filtering on Multi-Book Totals:** Direct execution of `accurate_current_system_audit.py` confirms Doc 107 applied post-hoc `vwap_z < -2.0` filtering to every book without showing raw unfiltered totals:
  - `conductor`: `10d` filtered `60tr +₹1,90,953.75` vs raw **`74tr +₹2,10,281.50`**
  - `c20_9y`: `12d` filtered `58tr +₹2,87,345.50` vs raw **`66tr +₹3,33,882.25`**
  - `c20_8x`: `16d` filtered `95tr +₹3,15,529.50` vs raw **`104tr +₹3,48,523.50`**
  - `c20_9x`: `16d` filtered `84tr +₹2,82,694.75` vs raw **`93tr +₹3,20,820.50`**
  - `conductor_alt`: `5d` filtered `51tr +₹1,80,378.25` vs raw **`66tr +₹1,85,773.25`**
  - `adv_expand`: `1d` filtered `19tr +₹35,353.50` vs raw **`27tr -₹57,440.50`**
- **Loop Scripts Still Bleed on 10–15 Days (`Agent 044, 045`):** Verified output of `run_loops_1_to_3.py` is `L1=+₹3,07,014.50 (9G/15R/2F)`, `L2=+₹2,87,686.75 (9G/15R)`, `L3=+₹3,55,140.50 (10G/14R)`; `run_500_agents_iterative_loops.py` ends at `Loop 4 = +₹3,52,261.00 (10G/10R/6F, 67tr, 44.8% WR)`.

### 4.4 Document 106 Code Claims & Acceptance Checklist Verification

- **VERIFIED Genuine Repairs Kept Intact:**
  - PE futures flow alignment `flow_aligned = flow_imb if d > 0 else -flow_imb` (`apex/engine/trade_conviction.py:81`, `Agent 031, 034`: `PE(-0.8)` score `77.6 / P20 80.1%` vs `PE(+0.8)` score `49.1 / P20 23.7%`), `_safe_sigmoid` `[-30, 30]` + delta `[0.01, 0.99]` (`Agent 032, 036`).
  - `weather4.py:551` pre-multiplies `vwap_z` by `d` (`+1 CE`, `-1 PE`), making `vwap_z < -2.0` symmetric against counter-trend chases while passing `PE(+2.88)` (`Agent 039`).
  - Main Drawdown / Peak Lock / Whipsaw circuit breakers disabled by default (`enforce_circuit_breakers=False`, `conductor.py:800, 870-895`, `Agent 041`).
  - `app.js:145-161` resets `last[fid0]=null` for `NIFTY|FUT` on calendar day transition (`doc105_ui_probe.cjs` passes, `Agent 038`).
  - `adv_expand.py:333-339` runner timeout suppression above `gb` verified (`Agent 043`), though historical peak alone suppresses timeout even if price has stalled back down.
  - Doc 105 `P11` correction confirmed: `voice.py` emits text only, no TTS audio thread (`Agent 058`).
- **REFUTED / OPEN Production Code Bugs:**
  1. **FALSE Claim in Doc 106 (#8 `CHOP_VETO_T0=0, CHOP_VETO_T1=0`):** `apex/engine/council/adv_expand.py:29-30, 149-150` STILL defines and enforces `CHOP_VETO_T0=3300` (10:10) and `CHOP_VETO_T1=6000` (10:55) on all normal days (`Agent 021, 042`), asserted by `tests/test_production_readiness.py:104-112`.
  2. **Hash Mismatch on `conductor.py` (`Agent 007`):** Doc 106 cited `62c53e6...`, Doc 109 cited `564bd39dd...`; live disk `conductor.py` is `c3ccdef97586a273b6aa0166c74e6393dd6b647be43d3f2eb21bb4bcc81d90ec` (reverted to block `c20_9y` on normal days).
  3. **Gate 6 Still Active Outside `enforce_circuit_breakers` (`conductor.py:897-918`, `Agent 028, 041`):** 45-minute level-rejection block (`+/- 5.0` pts) after any loss still vetoes live and offline `account_sim` entries (e.g., blocked `PE at 25522.0 within 5pts of failed trade at 25520.0`, and blocked 2 `adv_expand` Nov 23 entries).
  4. **`er60 == 0.0` Bypass Bug (`conductor.py:859-860`, `Agent 026, 040`):** `er_val = float(w_trig.get('er60') or w_trig.get('eff_ratio') or 0.0)` with `if er_val > 0.0:` causes exact zero directional efficiency (`er60 == 0.0`, worst possible chop) to skip the `< 0.08` breakout veto and return `None`.
  5. **Nov 23 `simulate_adv_expand_pillar1.py` Retains 9 Sub-70 Trades (`Agent 046, 060`):** Script filters only `vwap_z < -2.0` (`+₹35,353.50`, 19tr), keeping 9 entries with `AEI 67–68` (`< AEI_THRESH 70.0`).
  6. **`trade_conviction.py` Context Key Mismatch & Wrong Holding Plan (`Agent 033, 035`):** `engine_main.py:728` passes `'edge'` (with `'fut_ofi60'`, `'fut_tot_imb'`, no depth keys in `edge.py:28-29`), whereas `trade_conviction.py:79-85` checks `'fut_ofi'`/`'ofi'`/`'fut_tot_imb'` and defaults `depth_skew = 0.0`; `holding_plan` still prints `-10.0%` stop for `c20_9y`/`adv_expand` (`-15.0%` actual), wrong `adv_expand EXP` targets (`+25%/50%/25pt`), fake `+4.5%` cushion on `c20_9y`, omits `t28_fill` non-filler pullback path & 30s SMA, and `p_10/20/30` can tie at `100.0, 100.0, 100.0`.
  7. **`Voice._trigger` Mismatch (`voice.py:143`, `Agent 037`):** `Voice._lead` picks `adv_expand` on normal days (`>= 2026-11-22`), but `adv_expand.NORM` lacks `W`/`L`/`vmin`, falling back to `W=1200, L=1200, vmin=40.0`.
  8. **`app.js` Intra-Day `REGV` Cache Leak:** While calendar day rollover resets `last[fid0]=null` for `NIFTY|FUT`, `loadInstruments()` on intra-day `REGV` change (`app.js:46-48, 65-66`) does not clear or remap numeric `id`-keyed `last[id]` entries for other instruments.
  9. **Stale `adv_expand.py:10` Docstring (`Agent 022`):** Claims `+12%` BE / `+22%` GB / `35pt` trail vs actual `NORM` (`+9%` / `+20%` / `35pt`) and `EXP` (`+15%` / `+25%` / `25pt`).

--- 

## 5. Complete 26-Session Truthful Multi-Ledger Audit & 20-Book Breakdown

### 5.1 What the Current Frozen Production Regime Policy Actually Does (Strict `regime_admit` + `delta_block` + `account_sim`)
- **`prod_regime` (frozen current `policy="regime"` across all 26 sessions, ignoring `pool.json` historical `from` dates):** Active on **16 sessions (`10-29`..`11-23`; `11-03` & `10-17`..`10-28` had 0 regime-eligible candidates)** -> **`12G / 4R / 8F` (plus 2 weekend flat), 190 trades (98W / 92L, 51.6% WR), Gross `+₹5,32,129.00`, Net after 50bp `+₹4,29,218.84`**.
  - Source composition (`190` trades): `t28_fill`: 118tr (`₹+219,628.50`), `t28_fwd`: 34tr (`₹+124,481.50`), `c20_9y`: 21tr (`₹+141,628.50`), `adv_expand`: 17tr (`₹+46,390.50`).
  - **Notable Empirical Result:** Without illegal `c20_9y` contamination, **`t28_fill` + `t28_fwd` (`REGIME_NORMAL_BOOKS`) achieved `7/7` consecutive green normal days (`2026-11-11` through `2026-11-20`)**! The 4 red sessions under `prod_regime` are Nov 2 (`-₹18,479.50`), Nov 5 (`-₹536.25`), Nov 9 (`-₹318.50`), and Nov 23 (`-₹8,989.50`).
- **Over Doc 109's exact 10-day window (`11-09`..`11-23`):** `prod_regime` gets **8G / 2R, 88 trades (48W/40L, 54.5% WR), Gross `+₹4,29,100.75`, Net after 50bp `+₹3,80,301.50`** (`+₹1,03,701.00` MORE gross than Doc 109's rule-violating mix!).
- **Honest Chronological Engine Account (`acct_asof` with `pool.json` `from` dates):** **5G / 5R** (10 active days `11-09`..`11-23`), **66 trades (`23W/43L`), `₹+263,360.50`**.

| Date | Raw Live `conductor` | Doc 108 Post-Hoc (`vwap_z`) | Prod `acct_asof` (`pool` dates) | Prod `regime` Frozen (50bp Net) | Doc 109 (Unlawful Mix) | Doc 110 (Non-Causal) | Causal 1s Replay (`Doc109` Retime) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-10-17 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-10-18 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-10-19 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-10-21 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-10-22 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-10-23 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-10-26 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-10-27 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-10-28 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-10-29 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 13tr (6W) / ₹+2,047.50 (₹-4,020.07) | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-10-30 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 23tr (14W) / ₹+58,945.25 (₹+43,401.46) | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-11-02 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 17tr (6W) / ₹-18,479.50 (₹-25,800.38) | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-11-03 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-11-04 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 18tr (10W) / ₹+55,773.25 (₹+44,993.09) | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-11-05 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 12tr (6W) / ₹-536.25 (₹-6,414.83) | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-11-06 | 0tr / ₹0.00 | 0tr / ₹0.00 | 0tr / ₹0.00 | 19tr (8W) / ₹+5,278.00 (₹-3,241.93) | 0tr / ₹0.00 | 0tr / ₹0.00 | — |
| 2026-11-09 | 12tr / ₹+59,663.50 | 12tr / ₹+59,663.50 | 12tr / ₹+59,663.50 | 9tr (4W) / ₹-318.50 (₹-3,961.36) | 12tr / ₹+1,293.50 | 12tr / ₹+49,538.79 | 12tr / ₹-8,076.25 |
| 2026-11-11 | 4tr / ₹+7,439.25 | 4tr / ₹+7,439.25 | 4tr / ₹+7,439.25 | 7tr (4W) / ₹+471.25 (₹-3,125.59) | 10tr / ₹+22,776.00 | 10tr / ₹+40,913.34 | 11tr / ₹-8,320.00 |
| 2026-11-12 | 3tr / ₹+3,675.75 | 3tr / ₹+3,675.75 | 3tr / ₹+3,675.75 | 5tr (4W) / ₹+35,600.50 (₹+33,159.52) | 7tr / ₹+7,728.50 | 7tr / ₹+30,466.95 | 8tr / ₹-7,842.25 |
| 2026-11-13 | 3tr / ₹-27,101.75 | 3tr / ₹-27,101.75 | 3tr / ₹-27,101.75 | 5tr (2W) / ₹+26,022.75 (₹+23,571.36) | 7tr / ₹+11,365.25 | 7tr / ₹+50,212.73 | 8tr / ₹-9,434.75 |
| 2026-11-16 | 1tr / ₹-14,069.25 | 1tr / ₹-14,069.25 | 1tr / ₹-14,069.25 | 7tr (6W) / ₹+48,282.00 (₹+44,052.25) | 7tr / ₹+22,564.75 | 7tr / ₹+44,880.06 | 9tr / ₹+23,240.75 |
| 2026-11-17 | 10tr / ₹+281,297.25 | 9tr / ₹+223,811.25 | 10tr / ₹+281,297.25 | 7tr (3W) / ₹+197,327.00 (₹+192,490.74) | 10tr / ₹+226,999.50 | 10tr / ₹+240,846.81 | 11tr / ₹-4,631.25 |
| 2026-11-18 | 6tr / ₹-22,243.00 | 6tr / ₹-22,243.00 | 6tr / ₹-22,243.00 | 9tr (6W) / ₹+30,498.00 (₹+25,641.38) | 14tr / ₹+7,767.50 | 14tr / ₹+48,676.29 | 15tr / ₹+10,019.75 |
| 2026-11-19 | 1tr / ₹+15,236.00 | 1tr / ₹+15,236.00 | 1tr / ₹+15,236.00 | 9tr (7W) / ₹+67,808.00 (₹+62,785.73) | 12tr / ₹+10,387.00 | 12tr / ₹+48,450.58 | 12tr / ₹+5,463.25 |
| 2026-11-20 | 4tr / ₹-31,547.75 | 3tr / ₹-23,357.75 | 4tr / ₹-31,547.75 | 8tr (5W) / ₹+32,399.25 (₹+28,394.45) | 12tr / ₹+464.75 | 12tr / ₹+35,544.63 | 12tr / ₹-2,980.25 |
| 2026-11-23 | 30tr / ₹-62,068.50 | 18tr / ₹-32,100.25 | 22tr / ₹-8,989.50 | 22tr (7W) / ₹-8,989.50 (₹-22,706.98) | 27tr / ₹+14,053.00 | 27tr / ₹+222,162.39 | 31tr / ₹+44,424.28 |
| **TOTAL** | **5G/5R, 74tr (27W), ₹+210,281.50** | **5G/5R, 60tr (21W), ₹+190,953.75** | **5G/5R, 66tr (23W), ₹+263,360.50** | **12G/4R, 190tr (98W), ₹+532,129.00 (₹+429,218.84)** | **10G/0R, 118tr (54W), ₹+325,399.75** | **10G/0R, 118tr (90W), ₹+811,692.57** | **4G/6R, 129tr (57W), ₹+41,863.28** |

### 5.2 All 20 Individual Books Unfiltered Ground Truth (`data/paper/2026-*.json`, `Agents 426–445`)

| Book | Complete Recorded Record (`ALL26`) & Last-10 Window (`LAST10`) |
|---|---|
| `conductor` | `ALL26: 10d (5G/5R), 74tr (27W), +Rs +210,281.50 | LAST10: 5G/5R, 74tr (27W), Rs +210,281.50` |
| `conductor_rg` | `ALL26: 1d (0G/1R), 2tr (0W), +Rs -25,038.00 | LAST10: 0G/1R, 2tr (0W), Rs -25,038.00` |
| `conductor_nd` | `ALL26: 0d (0G/0R), 0tr (0W), +Rs +0.00 | LAST10: 0G/0R, 0tr (0W), Rs +0.00` |
| `conductor_alt` | `ALL26: 5d (2G/3R), 66tr (23W), +Rs +185,773.25 | LAST10: 2G/3R, 66tr (23W), Rs +185,773.25` |
| `conductor_v1` | `ALL26: 5d (2G/3R), 46tr (16W), +Rs +172,243.50 | LAST10: 2G/3R, 46tr (16W), Rs +172,243.50` |
| `c20_9y` | `ALL26: 12d (5G/7R), 66tr (24W), +Rs +333,882.25 | LAST10: 4G/6R, 62tr (21W), Rs +245,547.25` |
| `c20_8x` | `ALL26: 16d (7G/9R), 104tr (40W), +Rs +348,523.50 | LAST10: 5G/5R, 73tr (27W), Rs +338,864.50` |
| `c20_9x` | `ALL26: 16d (7G/9R), 93tr (37W), +Rs +320,820.50 | LAST10: 5G/5R, 65tr (23W), Rs +262,941.25` |
| `c20_9t` | `ALL26: 15d (7G/8R), 97tr (56W), +Rs +148,889.00 | LAST10: 5G/5R, 71tr (40W), Rs +168,307.75` |
| `c20_9s` | `ALL26: 13d (6G/7R), 70tr (26W), +Rs +330,733.00 | LAST10: 5G/5R, 62tr (22W), Rs +265,430.75` |
| `c20_9v` | `ALL26: 15d (8G/7R), 90tr (37W), +Rs +341,337.75 | LAST10: 5G/5R, 65tr (23W), Rs +260,981.50` |
| `t28_fill` | `ALL26: 17d (13G/4R), 238tr (114W), +Rs +230,626.50 | LAST10: 9G/1R, 116tr (59W), Rs +203,381.75` |
| `t28_fwd` | `ALL26: 17d (10G/7R), 96tr (44W), +Rs +103,899.25 | LAST10: 7G/3R, 61tr (28W), Rs +119,245.75` |
| `t28_gap` | `ALL26: 17d (9G/8R), 83tr (41W), +Rs +75,734.75 | LAST10: 6G/4R, 52tr (25W), Rs +43,225.00` |
| `lvl_trail_re` | `ALL26: 18d (9G/9R), 89tr (44W), +Rs +78,100.75 | LAST10: 6G/4R, 53tr (26W), Rs +54,060.50` |
| `adv_expand` | `ALL26: 1d (0G/1R), 27tr (7W), +Rs -57,440.50 | LAST10: 0G/1R, 27tr (7W), Rs -57,440.50` |
| `sq_expand` | `ALL26: 5d (3G/2R), 16tr (10W), +Rs +105,270.75 | LAST10: 3G/2R, 16tr (10W), Rs +105,270.75` |
| `rev_fbreak` | `ALL26: 3d (0G/3R), 5tr (0W), +Rs -61,561.50 | LAST10: 0G/3R, 5tr (0W), Rs -61,561.50` |
| `ch_break` | `ALL26: 2d (1G/1R), 9tr (1W), +Rs -26,299.00 | LAST10: 1G/1R, 9tr (1W), Rs -26,299.00` |
| `fade60x` | `ALL26: 0d (0G/0R), 0tr (0W), +Rs +0.00 | LAST10: 0G/0R, 0tr (0W), Rs +0.00` |

--- 

## 6. Genuine Causal 1-Second Parameter Sweep (`Agents 251–350`, Zero Lookahead)

Across all **190 trades / 24 active days (`prod_regime_24d`)** and **10-day (`doc109_10d`)** under strict chronological 1s execution (`BE floor = +0.5%`, `stall peak threshold = +2.5%`):

| Universe | Early BE Arm (%) | Mode | Stall Clock (s) | Days (`G/R`) | Trades (`W/L`, WR%) | Gross P&L | Net After 50bp |
|---|---:|---|---:|---:|---:|---:|---:|
| `doc109_10d` | 3.0% | `be_only_1s` | None | 5G/5R | 128 (64W/64L, 50.0%) | ₹+78,841.78 | ₹+12,529.42 |
| `doc109_10d` | 3.0% | `be_only_sma30` | None | 8G/2R | 124 (53W/71L, 42.7%) | ₹+189,371.00 | ₹+123,739.15 |
| `doc109_10d` | 4.0% | `be_only_1s` | None | 6G/4R | 127 (66W/61L, 52.0%) | ₹+90,138.77 | ₹+22,913.26 |
| `doc109_10d` | 4.0% | `be_only_sma30` | None | 9G/1R | 123 (54W/69L, 43.9%) | ₹+185,929.25 | ₹+120,372.81 |
| `doc109_10d` | 4.5% | `be_only_1s` | None | 7G/3R | 126 (66W/60L, 52.4%) | ₹+141,635.03 | ₹+73,634.27 |
| `doc109_10d` | 4.5% | `be_only_sma30` | None | 9G/1R | 123 (53W/70L, 43.1%) | ₹+170,248.00 | ₹+105,207.95 |
| `doc109_10d` | 5.0% | `be_only_1s` | None | 8G/2R | 123 (64W/59L, 52.0%) | ₹+165,652.53 | ₹+97,840.11 |
| `doc109_10d` | 5.0% | `be_only_sma30` | None | 9G/1R | 123 (53W/70L, 43.1%) | ₹+172,539.26 | ₹+107,285.99 |
| `doc109_10d` | 6.0% | `be_only_1s` | None | 7G/3R | 122 (59W/63L, 48.4%) | ₹+203,131.52 | ₹+138,062.16 |
| `doc109_10d` | 6.0% | `be_only_sma30` | None | 8G/2R | 121 (50W/71L, 41.3%) | ₹+140,094.50 | ₹+76,368.58 |
| `doc109_10d` | 8.0% | `be_only_1s` | None | 8G/2R | 119 (54W/65L, 45.4%) | ₹+226,645.23 | ₹+160,901.88 |
| `doc109_10d` | 8.0% | `be_only_sma30` | None | 9G/1R | 120 (52W/68L, 43.3%) | ₹+224,360.50 | ₹+160,133.97 |
| `doc109_10d` | 10.0% | `be_only_1s` | None | 9G/1R | 119 (53W/66L, 44.5%) | ₹+233,005.48 | ₹+167,634.33 |
| `doc109_10d` | 10.0% | `be_only_sma30` | None | 10G/0R | 118 (54W/64L, 45.8%) | ₹+328,974.75 | ₹+265,324.97 |
| `doc109_10d` | 999.0% | `be_only_1s` | None | 10G/0R | 118 (54W/64L, 45.8%) | ₹+325,399.75 | ₹+261,749.97 |
| `doc109_10d` | 999.0% | `be_only_sma30` | None | 10G/0R | 118 (54W/64L, 45.8%) | ₹+325,399.75 | ₹+261,749.97 |
| `doc109_10d` | 4.5% | `sma30_be+stall` | 90 | 5G/5R | 128 (45W/83L, 35.2%) | ₹+43,410.26 | ₹-20,584.19 |
| `doc109_10d` | 4.5% | `sma30_be+stall` | 180 | 8G/2R | 125 (52W/73L, 41.6%) | ₹+158,648.75 | ₹+94,109.67 |
| `doc109_10d` | 4.5% | `sma30_be+stall` | 300 | 9G/1R | 124 (53W/71L, 42.7%) | ₹+164,953.75 | ₹+99,742.71 |
| `doc109_10d` | 4.5% | `sma30_be+stall` | 600 | 9G/1R | 123 (53W/70L, 43.1%) | ₹+158,811.25 | ₹+93,947.17 |
| `doc109_10d` | 4.5% | `sma30_be+stall` | 900 | 9G/1R | 123 (53W/70L, 43.1%) | ₹+172,588.00 | ₹+107,547.95 |
| `doc109_10d` | 6.0% | `sma30_be+stall` | 90 | 5G/5R | 127 (43W/84L, 33.9%) | ₹+20,910.51 | ₹-42,057.26 |
| `doc109_10d` | 6.0% | `sma30_be+stall` | 180 | 7G/3R | 124 (50W/74L, 40.3%) | ₹+131,764.75 | ₹+68,481.56 |
| `doc109_10d` | 6.0% | `sma30_be+stall` | 300 | 8G/2R | 122 (50W/72L, 41.0%) | ₹+137,400.25 | ₹+73,987.55 |
| `doc109_10d` | 6.0% | `sma30_be+stall` | 600 | 8G/2R | 121 (50W/71L, 41.3%) | ₹+127,289.50 | ₹+63,912.82 |
| `doc109_10d` | 6.0% | `sma30_be+stall` | 900 | 8G/2R | 121 (50W/71L, 41.3%) | ₹+142,200.50 | ₹+78,474.58 |
| `doc109_10d` | 8.0% | `sma30_be+stall` | 90 | 5G/5R | 126 (44W/82L, 34.9%) | ₹+63,033.76 | ₹-113.10 |
| `doc109_10d` | 8.0% | `sma30_be+stall` | 180 | 9G/1R | 123 (52W/71L, 42.3%) | ₹+213,226.00 | ₹+149,097.47 |
| `doc109_10d` | 8.0% | `sma30_be+stall` | 300 | 9G/1R | 121 (52W/69L, 43.0%) | ₹+222,085.50 | ₹+157,883.19 |
| `doc109_10d` | 8.0% | `sma30_be+stall` | 600 | 9G/1R | 120 (52W/68L, 43.3%) | ₹+211,116.75 | ₹+147,239.46 |
| `doc109_10d` | 8.0% | `sma30_be+stall` | 900 | 9G/1R | 120 (52W/68L, 43.3%) | ₹+226,232.50 | ₹+162,005.97 |
| `doc109_10d` | 999.0% | `sma30_be+stall` | 90 | 4G/6R | 124 (46W/78L, 37.1%) | ₹+163,868.26 | ₹+101,235.86 |
| `doc109_10d` | 999.0% | `sma30_be+stall` | 180 | 9G/1R | 121 (54W/67L, 44.6%) | ₹+314,304.25 | ₹+250,515.12 |
| `doc109_10d` | 999.0% | `sma30_be+stall` | 300 | 10G/0R | 119 (54W/65L, 45.4%) | ₹+324,207.00 | ₹+260,397.94 |
| `doc109_10d` | 999.0% | `sma30_be+stall` | 600 | 10G/0R | 118 (54W/64L, 45.8%) | ₹+312,156.00 | ₹+248,855.46 |
| `doc109_10d` | 999.0% | `sma30_be+stall` | 900 | 10G/0R | 118 (54W/64L, 45.8%) | ₹+327,271.75 | ₹+263,621.97 |
| `prod_regime_24d` | 3.0% | `be_only_1s` | None | 12G/4R | 196 (111W/85L, 56.6%) | ₹+148,469.76 | ₹+44,322.49 |
| `prod_regime_24d` | 3.0% | `be_only_sma30` | None | 11G/5R | 192 (83W/109L, 43.2%) | ₹+251,933.50 | ₹+151,260.77 |
| `prod_regime_24d` | 4.0% | `be_only_1s` | None | 12G/4R | 196 (106W/90L, 54.1%) | ₹+191,590.75 | ₹+86,609.68 |
| `prod_regime_24d` | 4.0% | `be_only_sma30` | None | 12G/4R | 190 (88W/102L, 46.3%) | ₹+279,932.25 | ₹+179,347.21 |
| `prod_regime_24d` | 4.5% | `be_only_1s` | None | 11G/5R | 193 (106W/87L, 54.9%) | ₹+263,714.75 | ₹+160,595.78 |
| `prod_regime_24d` | 4.5% | `be_only_sma30` | None | 12G/4R | 192 (90W/102L, 46.9%) | ₹+278,619.25 | ₹+174,905.49 |
| `prod_regime_24d` | 5.0% | `be_only_1s` | None | 12G/4R | 192 (104W/88L, 54.2%) | ₹+292,142.52 | ₹+187,461.43 |
| `prod_regime_24d` | 5.0% | `be_only_sma30` | None | 12G/4R | 191 (92W/99L, 48.2%) | ₹+302,461.25 | ₹+199,786.72 |
| `prod_regime_24d` | 6.0% | `be_only_1s` | None | 11G/5R | 189 (99W/90L, 52.4%) | ₹+335,107.50 | ₹+233,186.39 |
| `prod_regime_24d` | 6.0% | `be_only_sma30` | None | 12G/4R | 191 (91W/100L, 47.6%) | ₹+261,764.74 | ₹+160,524.89 |
| `prod_regime_24d` | 8.0% | `be_only_1s` | None | 12G/4R | 189 (95W/94L, 50.3%) | ₹+418,684.48 | ₹+315,800.20 |
| `prod_regime_24d` | 8.0% | `be_only_sma30` | None | 13G/3R | 190 (94W/96L, 49.5%) | ₹+423,998.25 | ₹+321,434.68 |
| `prod_regime_24d` | 10.0% | `be_only_1s` | None | 13G/3R | 189 (98W/91L, 51.9%) | ₹+489,765.23 | ₹+385,117.84 |
| `prod_regime_24d` | 10.0% | `be_only_sma30` | None | 12G/4R | 190 (99W/91L, 52.1%) | ₹+535,785.25 | ₹+432,781.03 |
| `prod_regime_24d` | 999.0% | `be_only_1s` | None | 12G/4R | 190 (98W/92L, 51.6%) | ₹+532,129.00 | ₹+429,218.84 |
| `prod_regime_24d` | 999.0% | `be_only_sma30` | None | 12G/4R | 190 (98W/92L, 51.6%) | ₹+532,129.00 | ₹+429,218.84 |
| `prod_regime_24d` | 4.5% | `sma30_be+stall` | 90 | 8G/8R | 198 (78W/120L, 39.4%) | ₹+30,481.76 | ₹-66,334.06 |
| `prod_regime_24d` | 4.5% | `sma30_be+stall` | 180 | 10G/6R | 193 (80W/113L, 41.5%) | ₹+193,576.50 | ₹+92,524.50 |
| `prod_regime_24d` | 4.5% | `sma30_be+stall` | 300 | 12G/4R | 192 (83W/109L, 43.2%) | ₹+271,755.23 | ₹+168,048.80 |
| `prod_regime_24d` | 4.5% | `sma30_be+stall` | 600 | 10G/6R | 193 (87W/106L, 45.1%) | ₹+231,465.00 | ₹+128,014.70 |
| `prod_regime_24d` | 4.5% | `sma30_be+stall` | 900 | 12G/4R | 193 (88W/105L, 45.6%) | ₹+256,688.25 | ₹+152,837.63 |
| `prod_regime_24d` | 6.0% | `sma30_be+stall` | 90 | 8G/8R | 197 (80W/117L, 40.6%) | ₹+44,339.76 | ₹-50,639.34 |
| `prod_regime_24d` | 6.0% | `sma30_be+stall` | 180 | 11G/5R | 192 (81W/111L, 42.2%) | ₹+177,657.99 | ₹+79,002.76 |
| `prod_regime_24d` | 6.0% | `sma30_be+stall` | 300 | 11G/5R | 191 (83W/108L, 43.5%) | ₹+241,513.98 | ₹+140,492.22 |
| `prod_regime_24d` | 6.0% | `sma30_be+stall` | 600 | 10G/6R | 192 (89W/103L, 46.4%) | ₹+225,553.25 | ₹+124,766.37 |
| `prod_regime_24d` | 6.0% | `sma30_be+stall` | 900 | 12G/4R | 192 (89W/103L, 46.4%) | ₹+239,109.00 | ₹+137,836.16 |
| `prod_regime_24d` | 8.0% | `sma30_be+stall` | 90 | 10G/6R | 196 (82W/114L, 41.8%) | ₹+136,236.76 | ₹+40,315.70 |
| `prod_regime_24d` | 8.0% | `sma30_be+stall` | 180 | 13G/3R | 191 (84W/107L, 44.0%) | ₹+326,351.99 | ₹+226,534.21 |
| `prod_regime_24d` | 8.0% | `sma30_be+stall` | 300 | 12G/4R | 190 (86W/104L, 45.3%) | ₹+396,275.74 | ₹+293,846.58 |
| `prod_regime_24d` | 8.0% | `sma30_be+stall` | 600 | 11G/5R | 191 (92W/99L, 48.2%) | ₹+383,344.00 | ₹+281,174.95 |
| `prod_regime_24d` | 8.0% | `sma30_be+stall` | 900 | 13G/3R | 191 (92W/99L, 48.2%) | ₹+396,899.75 | ₹+294,244.74 |
| `prod_regime_24d` | 999.0% | `sma30_be+stall` | 90 | 10G/6R | 196 (84W/112L, 42.9%) | ₹+231,517.01 | ₹+135,468.01 |
| `prod_regime_24d` | 999.0% | `sma30_be+stall` | 180 | 11G/5R | 191 (88W/103L, 46.1%) | ₹+429,503.74 | ₹+329,234.85 |
| `prod_regime_24d` | 999.0% | `sma30_be+stall` | 300 | 11G/5R | 190 (90W/100L, 47.4%) | ₹+501,188.99 | ₹+398,268.63 |
| `prod_regime_24d` | 999.0% | `sma30_be+stall` | 600 | 11G/5R | 191 (96W/95L, 50.3%) | ₹+491,705.50 | ₹+389,129.42 |
| `prod_regime_24d` | 999.0% | `sma30_be+stall` | 900 | 12G/4R | 191 (96W/95L, 50.3%) | ₹+505,537.50 | ₹+402,535.90 |

**Key Empirical Conclusion from Causal Sweeps:**
- On `prod_regime_24d`, aggressive tight early BE (`3%..6%`) or `90s..300s` stagnation cuts **severely destroy returns**, dropping gross profit from **`+₹5,32,129.00`** (`+₹4,29,218.84` after 50bp) down to **`+₹30,481.76`** (`-₹66,334.06` after 50bp at `BE=4.5% SMA30 + 90s stall`)!
- On `prod_regime_24d`, only **`BE = 10.0%` with `30s SMA` (`be_floor = +0.5%`, no stall cut)** marginally improves upon untouched baseline: **`12G / 4R, 190 trades (99W / 91L, 52.1% WR), +₹5,35,785.25` gross (`+₹4,32,781.03` net after 50bp)** (+0.69% gross / +0.83% net).

--- 

## 7. Test Suite, UI Probe, SHA-256 Hashes & Reproducibility

### 7.1 Fresh Verification Runs Observed in This Session
- **Pytest (`tests/test_normal_duo.py tests/test_doc71_72_repairs.py tests/test_c20_9y.py tests/test_trade_conviction.py tests/test_production_readiness.py`):** **`29 passed in 132.28s`** (observed after all analysis).
- **Node UI Probe (`node d:/ApexOptions/research/audits/doc105_ui_probe.cjs`):**
  ```json
  {
    "fresh_state_only": "H 25550.00  ·  L 25500.00",
    "previous_session_tick_cached": "H 25550.00  ·  L 25500.00",
    "expected": "H 25550.00  ·  L 25500.00"
  }
  ```

### 7.2 Reproducibility Commands for ChatGPT
```powershell
& "C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe" d:\ApexOptions\research\audits\doc111_500_agents_verify.py
& "C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe" -m pytest tests/test_normal_duo.py tests/test_doc71_72_repairs.py tests/test_c20_9y.py tests/test_trade_conviction.py tests/test_production_readiness.py -q
node d:\ApexOptions\research\audits\doc105_ui_probe.cjs
```

### 7.3 Complete Verified SHA-256 Checksums
| File | Observed SHA-256 |
|---|---|
| `apex/engine/conductor.py` | `c3ccdef97586a273b6aa0166c74e6393dd6b647be43d3f2eb21bb4bcc81d90ec` |
| `apex/engine/council/adv_expand.py` | `82fc93627b6c78ecb487c46b3752edfc103e44517d4eb9622d45ce5e8ee9c488` |
| `apex/engine/council/c20_8x.py` | `ad188521c9fd6903404ccc7b1db5621f0cbff8dd0d2f1cec8dea0272de3f8ad9` |
| `apex/engine/council/c20_9x.py` | `1015711cbcccc7afb4874f09b0274d818c7f64a272286b8c4048a246459726bf` |
| `apex/engine/council/c20_9y.py` | `34141a970eae0985fe51ac7acffd46a5726af36c5b3d18a5981a7642697773b3` |
| `apex/engine/council/c20_9y_st15.py` | `71fa6f317ac3c5d5147403e59e2a9d7131b9da5605284352df07af784819f6b1` |
| `apex/engine/paper.py` | `efa875eb64b37a7f28fe506b42a77e4d837d511c799cc8bfa824690c60257d9c` |
| `apex/engine/edge.py` | `49f8775b0b24266d2e6e899ada11085ed85d57f0f9423881f7e373a3cbf4b17b` |
| `apex/engine_main.py` | `dac735dad358fa4510ad25a05456aa6df06a045d4a537756f5ac6b97cd74899d` |
| `apex/config.py` | `d5dcb3e8f42d56d325a17fa84ea58d306d5512d077861c6eae950bff46709b2d` |
| `apex/rules/pool.json` | `bda0b2f441f94e75801968d05c6688bf19be5399d76d58446cc4394aee85a740` |
| `apex/engine/trade_conviction.py` | `6d68d84ab2591c592eafa44159dfcad3126f3685287736da56cad99605eb094c` |
| `apex/engine/voice.py` | `95db324ebdce955e9c94ee2512bcc290107dcc28c13654a735c45b97b170aa24` |
| `apex/engine/weather.py` | `01d9e0c83f8037ec6a7d27b2d86a77777cbdb83d87b05dcb7a74f0c2d58006bb` |
| `apex/engine/weather4.py` | `627f31be596624f6d489f867e4314706377d8fb9ff528d68fd5773c0ce5c9d4f` |
| `apex/static/app.js` | `8eb4091941e422007d10e7b32bc3521290de2a34b8b401b805d345369a7ab47f` |
| `apex/conductor/account_sim.py` | `40e8400b66d7807e9482573e1f809be2295ee305cada76d929e67c1a598fe6da` |
| `research/audits/doc111_500_agents_verify.py` | `9b38e98a231f4c3febb248ffc0523a59ce49b598a05e56c65d0c5d0b66efb17b` |
| `research/audits/doc111_results/forensic_summary.json` | `be10e07716fd2f3a44eec17c8e794c926aeb973f1be4d5eb6836fa066f6681f7` |
| `research/audits/doc111_results/500_agents_verdicts.json` | `d2eb5fa9dc400dfb70a3703d5da5dc8e94d30954791a6ac8e92c815f65625b53` |
| `research/audits/run_500_agents_loss_reduction_council.py` | `2844b48f160696054fe0c2480152b3d5fcc894670b03d0f991c20b01a99b5817` |
| `research/audits/simulate_adaptive_conductor_10_green.py` | `003d8f22d872a02bd8aaadec610fafb7bb649208ab18c2d12e41b8a56542edfc` |
| `research/audits/build_conductor_definitive_report.py` | `3b4e43d502f91369649a4db7e2088a0d847a8d58cda80b074a961bc727480e9e` |
| `research/audits/simulate_adv_expand_pillar1.py` | `3f135ac4bc7c0e15c9e7271573c952f12da89cc78e6f717120598bed730b0a8d` |
| `research/audits/verify_master_zero_loss.py` | `00a36b8523c4a4f5ec329e42ae9b4cd6169fca5dc34bc514752f77eda9e7d351` |
| `research/audits/accurate_current_system_audit.py` | `d5cf6e2d974c3c7fdd934677dc6ff57e0b37d95ae7c34a6628fce7b30d3a1ef8` |
| `research/audits/run_loops_1_to_3.py` | `a3eebb7a82031adf326742103394380afcac26b69aeec324ebe2418eb4a93902` |
| `research/audits/run_500_agents_iterative_loops.py` | `db4513a4d1cbc8d6c31fc7c8327e449f839a152bd462c17de1b204de2fdc3b2a` |
| `docs/105_INDEPENDENT_DOC99_104_AUDIT_AND_GEMINI_REPAIR_HANDOFF_24NOV.md` | `cb15b0541c12283eacf71cba054dcee254617834d2939475049846bfa56010ca` |
| `docs/106_FIVE_HUNDRED_AGENTS_HONEST_RECONCILIATION_AND_CAUSAL_SYSTEM_24NOV.md` | `488c2d9887eaf23482544d2600f9a14d2989f5346d67cc9c79f81accb71eadc6` |
| `docs/107_FIVE_HUNDRED_AGENTS_ACCURATE_REPORT_AND_MULTI_BOOK_AUDIT_24NOV.md` | `c148a63179811a9ac649a2cb5e3676729aed2a3cb487e38785851597d9456ad0` |
| `docs/107_FIVE_HUNDRED_AGENTS_ITERATIVE_LOOPS_AND_ALL_26_DAYS_DETAILED_REPORT.md` | `52b415a39f18e0a20c415a2570be51ecdfbb321477ae340482216e93e7a6de0b` |
| `docs/108_CONDUCTOR_EXHAUSTIVE_DAY_BY_DAY_AUDIT_24NOV.md` | `9504a500711f0b580eda1ce1862de76e34391cd517537bf76b7d1b3a24b50583` |
| `docs/109_TEN_OUT_OF_TEN_GREEN_DAYS_CAUSAL_ADAPTIVE_CONDUCTOR_24NOV.md` | `2774bd3737727cf158aa8c15aa65d440aaf24517b292c95ae038b9fb68e70b59` |
| `docs/110_FIVE_HUNDRED_AGENTS_INDIVIDUAL_IDEAS_COUNCIL_SYNTHESIS_AND_LOSS_ELIMINATION_24NOV.md` | `99a90b79d49ecfbce03a2649e50ff0dbe5ef0f281d5ef85a6b7ff8af606cbd54` |

--- 

## 8. Concrete Prioritized Remediation Checklist (If User Approves Code Edits)
1. **Remove Doc 106/110 Fictions Permanently:** Archive/mark `docs/109` & `docs/110` as superseded non-causal research notes; standardize all future reporting strictly on `account_sim` + causal `fastlab` 1s tick fills.
2. **Resolve `adv_expand.py` Time-Ban & Docstring Conflict:** Set `CHOP_VETO_T0 = 0, CHOP_VETO_T1 = 0` (if adhering to zero time bans — update `tests/test_production_readiness.py:104-112` simultaneously) or explicitly re-verify causal 24d P&L before enabling; align `adv_expand.py:10` docstring to actual `NORM`/`EXP` params.
3. **Fix `conductor.py` `er60 == 0.0` Bypass & Confirm Gate 6 Policy:** Replace `w_trig.get('er60') or ...` / `if er_val > 0.0:` (`conductor.py:859-860`) with explicit `is not None` handling so `er60 == 0.0` chop is vetoed; confirm whether Gate 6 (`conductor.py:897-918`) should remain active or move behind `enforce_circuit_breakers`.
4. **Align `trade_conviction.py`, `edge.py`, `voice.py`, and `app.js`:** Wire `'fut_ofi60'` cleanly into `trade_conviction.py`; generate strategy-exact `holding_plan` (`adv_expand` NORM vs EXP, `c20_9y` normal ramp vs expiry ladder, `t28_fill` filler vs pullback + 30s SMA); clamp/format `p_10 > p_20 > p_30`; give `Voice._trigger` `adv_expand` coil metrics instead of `W=1200/vmin=40`; clear `last` on intra-day `REGV` reloads in `app.js`.
