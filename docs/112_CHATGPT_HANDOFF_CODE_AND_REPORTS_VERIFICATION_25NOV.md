# Document 112: ChatGPT Independent Verification & Investigation Handoff Pack

> **Date:** 2026-11-25 IST  
> **Purpose:** Self-contained technical handoff enabling ChatGPT to inspect the ApexOptions codebase, audit reports (`Docs 105–111`), live runtime configuration, and every Gemini claim against raw data (`data/paper/2026-*.json`, `data/research/fastlab/*.npz`).  
> **Production Modifications Made During Audit (`Docs 111–112`):** **NONE** (read-only audit + research verification scripts/docs only).  
> **Mandatory Trading & Evaluation Invariants:** Single open position at a time, fresh `₹1,00,000` daily capital reset, strict all-in whole lots `int(capital // (entry * 65)) * 65` (`LOT_SIZE = 65`), no daily drawdown circuit breakers, no loss pauses, no position-size reductions, no time-of-day bans, and zero lookahead.

---

## 1. How to Use This Handoff (Scope & Immediate Verdict Summary)

If you (ChatGPT) are verifying this repository cold:
1. Start with the **truthful production baseline** in Section 2 (what the repo actually runs today when launched).
2. Verify our **500-agent forensic audit of Docs 106–110** (`Agent 001`–`Agent 500` in `research/audits/doc111_500_agents_verify.py` + `docs/111_...md`), where **Document 110's headline claims (`"Code-Implemented"`, `+₹8,11,692.57`, `76.3% WR`, `90W/28L`, `10G/0R`, zero winners compromised) were REFUTED** and collapsed on causal 1-second ticks.
3. Use the **Master 26-Day Ledger** (Section 4), the **Claim-by-Claim Checklist `C1`–`C9`** (Section 5), and the **Reproducible Command Pack** (Section 6) to confirm every number, bug, and SHA-256 checksum independently.

**Document 111 Audit Verdict Distribution (500 programmatic checks):** `VERIFIED: 81`, `REFUTED: 44`, `DISCREPANCY: 111`, `PARTIAL: 7`, `OBSERVED: 257`.

---

## 2. What Is Actually Live / Configured in Production Code Right Now

1. **Host Process State:** No engine process is running right now (`2026-11-25 02:35 IST`); the latest taped run is `data/paper/2026-11-23.json`.
2. **Configured Champion System:** **`conductor`** (`champion_since = 2026-11-09`, persisted in `data/learning/state.json:3-4`; anchored by `CHAMPION_OWNER = ('conductor', '2026-11-09')` in `apex/config.py:590`; `LEARN_DECIDE = False` in `apex/config.py:660` prevents automatic champion swaps).
3. **Active Tier-1 Pool Roster (`Conductor('2026-11-25', VARIANTS)` from `apex/rules/pool.json`):**
   - 1. **`c20_9y`** (`standing=full`, `tier=1`, `ret_per_trade=15.2`, `from=2026-11-21`)
   - 2. **`adv_expand`** (`standing=full`, `tier=1`, `ret_per_trade=14.5`, `from=2026-11-22`)
   - 3. **`t28_fill`** (`standing=full`, `tier=1`, `ret_per_trade=12.8`, `from=2026-11-21`)
   - 4. **`t28_fwd`** (`standing=low`, `tier=1`, `ret_per_trade=9.4`, `from=2026-11-21`)
4. **Active Live Pool Guard (`c_live.describe()`):** `live guards: R-032 on tier 1` (`apex/rules/register.json`: on normal days, vetoes entries when `breadth_dir < 0.35` and `fmv300 < -15.0`). Shadow twin `conductor_rg` (`policy="regime"`) runs the identical 4 books **without** `R-032` (`guards=()`).
5. **Live Session Routing (`apex/engine/conductor.py:639-643, 777-918`):** Since `self.day >= "2026-11-21"`, `Conductor.admit` invokes `regime_admit(day, m, pe, closed=closed, now_s=now_s)` (`enforce_circuit_breakers=False` by default):
   - **Normal Sessions (`DTE >= 1`):** Allows `REGIME_NORMAL_BOOKS = ("t28_fwd", "t28_fill", "adv_expand")` -> priority order `adv_expand` -> `t28_fill` -> `t28_fwd` (`c20_9y` is **blocked**).
   - **Expiry Sessions (`0-DTE`):** Allows `REGIME_EXPIRY_BOOKS = ("c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_8x", "adv_expand")` -> between active pool members, `c20_9y` -> `adv_expand` (`t28_fill` & `t28_fwd` are **blocked**).
   - **Active Quant Gates in `regime_admit` (`enforce_circuit_breakers=False`):** `vwap_z < -2.0` adverse dispersion veto (`conductor.py:844-852`), `ER60 < 0.08` (`c20_*`/`adv_expand`) or `ER60 > 0.20` (`t28_fill`) (`conductor.py:857-866` — note open `er60 == 0.0` bypass bug!), and **Gate 6** (`+/- 5.0` pts same-side rejection for `45 min` after a losing trade, sitting *outside* `enforce_circuit_breakers` at `conductor.py:897-918`).
6. **Actual Exit Architecture (Unchanged from Before Doc 110):**
   - `t28_fill` / `t28_fwd`: `paper.check_exit` -> for `SPOT-RETEST-FILL` entries (`pos['fill'] == True`), runs `fill_tgt=10.0% / fill_stop=-7.0%` raw first (`paper.py:1596-1601`), then `_hard_stop_gain_trail` (`prem_hard_stop=-10.0%`, `be_early_arm_pct=4.5% -> +0.5%` on **30-second SMA**, `be_arm_pct=8.0% -> +2.0%`, `stall_time_s=120s`, `gt_arm_pct=20%`). `SPOT-PULLBACK` entries skip `fill_tgt`/`fill_stop` (`paper.py:1611-1633`).
   - `c20_9y` & `adv_expand`: Run `council.Adapter.step` and hit `continue` at `engine_main.py:1788`, **never** calling `paper._hard_stop_gain_trail`. `c20_9y` uses `c20_9x` exits (`sl=-15%`; normal `R_ARM=8% -> +2%` BE & `STALL_TIME=120s`; expiry `BE_ARM=15%`, `GB_ARM=60%`, `ptre +70%`); `adv_expand` uses `NORM` (`sl=-15%`, `be=+9% -> +2%`, `gb=+20%/55%`, `trail=35pt`, `hold=5400s`, **plus active 10:10–10:55 blackout**) or `EXP` (`sl=-15%`, `be=+15% -> +2%`, `gb=+25%/50%`, `trail=25pt`, `hold=1200s`).

---

## 3. Inventory of Reports & Scripts Under Investigation (`Docs 105–111`)

| Document | Claimed Headline | Backing Script(s) | Audit Status | Primary Defect / Finding |
|---|---|---|---|---|
| **Doc 105** | Independent ChatGPT audit of Docs 99–104 + 13 repairs | `verify_master_zero_loss.py`, `doc105_verify.py`, `doc105_ui_probe.cjs` | **Reference Benchmark** | Exposed ₹22.43L oracle hindsight, broken PE VWAP interpretation, Doc 99–104 script mismatches |
| **Doc 106** | Honest reconciliation & 10/10 Doc 105 items fulfilled | `run_loops_1_to_3.py`, `simulate_adv_expand_pillar1.py` | **PARTIAL / FALSE #8** | **Falsely claimed** `CHOP_VETO_T0=0, T1=0` in `adv_expand.py:29-30` (still `3300..6000`); cited stale `conductor.py` hash; `simulate_adv_expand_pillar1.py` omitted `AEI>=70` check (kept 9 `AEI 67-68` trades) |
| **Doc 107 (Multi-Book & Loops)** | Multi-book & iterative loop reports across 26 days | `accurate_current_system_audit.py`, `run_500_agents_iterative_loops.py` | **DISCREPANCY** | Silently applied post-hoc `vwap_z < -2.0` filter to individual books without reporting raw ledgers (`c20_9y +3.34L -> +2.87L`, `adv_expand -57.4k -> +35.4k`) |
| **Doc 108** | Exhaustive Conductor day-by-day report (`+₹1,90,953.75`) | `build_conductor_definitive_report.py` | **DISCREPANCY** | Presented 60-trade post-hoc `vwap_z < -2.0` subset as live Conductor without disclosure; raw live was `74tr +₹2,10,281.50` (`-₹19,327.75` hurt by filter, dropping Nov 17 `+₹20.5k` winner) |
| **Doc 109** | `10G / 0R` causal Adaptive Conductor (`+₹3,25,399.75`, 118tr) | `simulate_adaptive_conductor_10_green.py` | **REFUTED** | Violated `conductor.py:777-822` regime separation (`13` forbidden expiry `t28_fill`, `11` forbidden normal `c20_9y`), dropped `t28_fwd`, ignored `pool.json` dates, misstated `ER60` formula (`60s` vs `3,600s`) |
| **Doc 110** | 500-agent council: `90W/28L (76.3%)`, `+₹8,11,692.57`, `10G/0R` | `run_500_agents_loss_reduction_council.py`, `build_doc110.py` | **REFUTED / INVALID** | Rules not in prod code (`c20_9y`/`adv_expand`), end-of-trade MFE & `ex < floor_px` lookahead, fabricated `-3.0%` prices, causal 1s replay collapses to `-₹18.8k` / `+₹41.9k` and kills 31 (`1s BE`) / 20 (`90s Stall`) winners |
| **Doc 111** | 500-agent adversarial audit package | `doc111_500_agents_verify.py`, `build_doc111.py` | **Primary Audit Evidence** | Verified parity (`prod_regime_24d` = `+₹5,32,129.00` to `₹0.00`), 500 atomic JSON verdicts + 10 parallel LLM audit tracks |

---

## 4. Complete 26-Taped-Day Conductor Comparison Ledger (`2026-10-17` to `2026-11-23`)

### 4.1 Daily Ledger Across All Six Models (`₹1,00,000` daily reset, whole lots `int(cap // (entry * 65)) * 65`)

| Date | Sess | Recorded Live `conductor` (`W/L`) | Today Live `conductor` (`+R-032`, Gross / 50bp Net) | Frozen `conductor_rg` (`regime`, Gross / 50bp Net) | Doc 108 Post-Hoc (`vwap_z`) | Doc 109 (Unlawful Mix) | Doc 110 (Non-Causal) | Causal 1s Replay (`Doc109` Retime) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-10-17 | `WKND` | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-10-18 | `WKND` | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-10-19 | `0DTE` | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-10-21 | `NORM` | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-10-22 | `NORM` | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-10-23 | `NORM` | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-10-26 | `NORM` | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-10-27 | `0DTE` | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-10-28 | `NORM` | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-10-29 | `NORM` | 0 / ₹0.00 | 13 (6W) / ₹+2,047.50 (₹-4,020.07) | 13 (6W) / ₹+2,047.50 (₹-4,020.07) | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-10-30 | `NORM` | 0 / ₹0.00 | 23 (14W) / ₹+58,945.25 (₹+43,401.46) | 23 (14W) / ₹+58,945.25 (₹+43,401.46) | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-11-02 | `NORM` | 0 / ₹0.00 | 17 (6W) / ₹-18,479.50 (₹-25,800.38) | 17 (6W) / ₹-18,479.50 (₹-25,800.38) | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-11-03 | `0DTE` | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-11-04 | `NORM` | 0 / ₹0.00 | 18 (10W) / ₹+55,773.25 (₹+44,993.09) | 18 (10W) / ₹+55,773.25 (₹+44,993.09) | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-11-05 | `NORM` | 0 / ₹0.00 | 12 (6W) / ₹-536.25 (₹-6,414.83) | 12 (6W) / ₹-536.25 (₹-6,414.83) | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-11-06 | `NORM` | 0 / ₹0.00 | 19 (8W) / ₹+5,278.00 (₹-3,241.93) | 19 (8W) / ₹+5,278.00 (₹-3,241.93) | 0 / ₹0.00 | 0 / ₹0.00 | 0 / ₹0.00 | — |
| 2026-11-09 | `0DTE` | 12 (6W) / ₹+59,663.50 | 9 (4W) / ₹-318.50 (₹-3,961.36) | 9 (4W) / ₹-318.50 (₹-3,961.36) | 12 / ₹+59,663.50 | 12 / ₹+1,293.50 | 12 / ₹+49,538.79 | 12 / ₹-8,076.25 |
| 2026-11-11 | `NORM` | 4 (2W) / ₹+7,439.25 | 7 (4W) / ₹+1,153.75 (₹-2,444.46) | 7 (4W) / ₹+471.25 (₹-3,125.59) | 4 / ₹+7,439.25 | 10 / ₹+22,776.00 | 10 / ₹+40,913.34 | 11 / ₹-8,320.00 |
| 2026-11-12 | `NORM` | 3 (1W) / ₹+3,675.75 | 4 (3W) / ₹+23,523.50 (₹+21,513.98) | 5 (4W) / ₹+35,600.50 (₹+33,159.52) | 3 / ₹+3,675.75 | 7 / ₹+7,728.50 | 7 / ₹+30,466.95 | 8 / ₹-7,842.25 |
| 2026-11-13 | `NORM` | 3 (0W) / ₹-27,101.75 | 5 (2W) / ₹+26,022.75 (₹+23,571.36) | 5 (2W) / ₹+26,022.75 (₹+23,571.36) | 3 / ₹-27,101.75 | 7 / ₹+11,365.25 | 7 / ₹+50,212.73 | 8 / ₹-9,434.75 |
| 2026-11-16 | `NORM` | 1 (0W) / ₹-14,069.25 | 5 (5W) / ₹+52,133.25 (₹+49,160.26) | 7 (6W) / ₹+48,282.00 (₹+44,052.25) | 1 / ₹-14,069.25 | 7 / ₹+22,564.75 | 7 / ₹+44,880.06 | 9 / ₹+23,240.75 |
| 2026-11-17 | `0DTE` | 10 (5W) / ₹+281,297.25 | 7 (3W) / ₹+197,327.00 (₹+192,490.74) | 7 (3W) / ₹+197,327.00 (₹+192,490.74) | 9 / ₹+223,811.25 | 10 / ₹+226,999.50 | 10 / ₹+240,846.81 | 11 / ₹-4,631.25 |
| 2026-11-18 | `NORM` | 6 (1W) / ₹-22,243.00 | 9 (6W) / ₹+30,498.00 (₹+25,641.38) | 9 (6W) / ₹+30,498.00 (₹+25,641.38) | 6 / ₹-22,243.00 | 14 / ₹+7,767.50 | 14 / ₹+48,676.29 | 15 / ₹+10,019.75 |
| 2026-11-19 | `NORM` | 1 (1W) / ₹+15,236.00 | 7 (6W) / ₹+74,048.00 (₹+69,956.94) | 9 (7W) / ₹+67,808.00 (₹+62,785.73) | 1 / ₹+15,236.00 | 12 / ₹+10,387.00 | 12 / ₹+48,450.58 | 12 / ₹+5,463.25 |
| 2026-11-20 | `NORM` | 4 (0W) / ₹-31,547.75 | 6 (2W) / ₹+477.75 (₹-1,936.64) | 8 (5W) / ₹+32,399.25 (₹+28,394.45) | 3 / ₹-23,357.75 | 12 / ₹+464.75 | 12 / ₹+35,544.63 | 12 / ₹-2,980.25 |
| 2026-11-23 | `0DTE` | 30 (11W) / ₹-62,068.50 | 22 (7W) / ₹-8,989.50 (₹-22,706.98) | 22 (7W) / ₹-8,989.50 (₹-22,706.98) | 18 / ₹-32,100.25 | 27 / ₹+14,053.00 | 27 / ₹+222,162.39 | 31 / ₹+44,424.28 |
| **TOTAL** | **16 act / 10 flat** | **5G/5R, 74tr (27W), ₹+210,281.50** | **12G/4R, 183tr (92W), ₹+498,904.25 (₹+400,202.56)** | **12G/4R, 190tr (98W), ₹+532,129.00 (₹+429,218.84)** | **5G/5R, 60tr, ₹+190,953.75** | **10G/0R, 118tr, ₹+325,399.75** | **10G/0R, 118tr, ₹+811,692.57** | **4G/6R, 129tr (57W), ₹+41,863.28** |

### 4.2 Exact Day-by-Day Diff Between Live `conductor` (`+ R-032`) vs Shadow `conductor_rg` (`policy="regime"`)

Live `R-032` modifies execution on **5 normal sessions** (`190 -> 183` trades, `₹+532,129.00 -> ₹+498,904.25`, net effect `₹-33,224.75`, 50bp cost `₹98,701.69` vs `₹102,910.16`):

| Date | `conductor_rg` (`no R-032`) | Live `conductor` (`+ R-032`) | Net Diff (`R-032` minus `rg`) | Guard Log Note |
|---|---:|---:|---:|---|
| 2026-11-11 | 7tr (4W) / ₹+471.25 | 7tr (4W) / ₹+1,153.75 | **₹+682.50** | `t28_fill [NIFTY|OPT|2026-11-17|25350|CE]: R-032: counter-expansion trap veto (breadth_dir=0.29 < 0.35 and fmv300=-18.9 < -15.0)` |
| 2026-11-12 | 5tr (4W) / ₹+35,600.50 | 4tr (3W) / ₹+23,523.50 | **₹-12,077.00** | `t28_fwd [NIFTY|OPT|2026-11-17|25300|CE]: R-032: counter-expansion trap veto (breadth_dir=0.10 < 0.35 and fmv300=-15.6 < -15.0); t28_fwd [NIFTY|OPT|2026-11-17|25350|PE]: R-032: counter-expansion trap veto (breadth_dir=0.22 < 0.35 and fmv300=-23.0 < -15.0); c20_9y [NIFTY|OPT|2026-11-17|25200|CE]: R-032: counter-expansion trap veto (breadth_dir=0.21 < 0.35 and fmv300=-25.8 < -15.0)` |
| 2026-11-16 | 7tr (6W) / ₹+48,282.00 | 5tr (5W) / ₹+52,133.25 | **₹+3,851.25** | `c20_9y [NIFTY|OPT|2026-11-17|25300|CE]: R-032: counter-expansion trap veto (breadth_dir=0.20 < 0.35 and fmv300=-29.7 < -15.0); t28_fill [NIFTY|OPT|2026-11-17|25350|PE]: R-032: counter-expansion trap veto (breadth_dir=0.07 < 0.35 and fmv300=-20.6 < -15.0); t28_fwd [NIFTY|OPT|2026-11-17|25300|PE]: R-032: counter-expansion trap veto (breadth_dir=0.06 < 0.35 and fmv300=-24.4 < -15.0)` |
| 2026-11-19 | 9tr (7W) / ₹+67,808.00 | 7tr (6W) / ₹+74,048.00 | **₹+6,240.00** | `t28_fill [NIFTY|OPT|2026-11-23|25200|PE]: R-032: counter-expansion trap veto (breadth_dir=0.15 < 0.35 and fmv300=-36.2 < -15.0); t28_fwd [NIFTY|OPT|2026-11-23|25200|PE]: R-032: counter-expansion trap veto (breadth_dir=0.10 < 0.35 and fmv300=-48.3 < -15.0); c20_9y [NIFTY|OPT|2026-11-23|25250|CE]: R-032: counter-expansion trap veto (breadth_dir=0.13 < 0.35 and fmv300=-27.5 < -15.0); t28_fwd [NIFTY|OPT|2026-11-23|25350|CE]: R-032: counter-expansion trap veto (breadth_dir=0.32 < 0.35 and fmv300=-17.6 < -15.0)` |
| 2026-11-20 | 8tr (5W) / ₹+32,399.25 | 6tr (2W) / ₹+477.75 | **₹-31,921.50** | `t28_fill [NIFTY|OPT|2026-11-23|25350|CE]: R-032: counter-expansion trap veto (breadth_dir=0.32 < 0.35 and fmv300=-30.8 < -15.0); t28_fwd [NIFTY|OPT|2026-11-23|25350|CE]: R-032: counter-expansion trap veto (breadth_dir=0.32 < 0.35 and fmv300=-30.8 < -15.0); t28_fwd [NIFTY|OPT|2026-11-23|25400|CE]: R-032: counter-expansion trap veto (breadth_dir=0.22 < 0.35 and fmv300=-24.3 < -15.0); t28_fill [NIFTY|OPT|2026-11-23|25400|CE]: R-032: counter-expansion trap veto (breadth_dir=0.13 < 0.35 and fmv300=-21.9 < -15.0); t28_fwd [NIFTY|OPT|2026-11-23|25450|CE]: R-032: counter-expansion trap veto (breadth_dir=0.10 < 0.35 and fmv300=-36.3 < -15.0)` |

---

## 5. Explicit Gemini Claims Ledger (`C1`–`C9`) for ChatGPT to Verify or Falsify

| ID | Claim Being Made Now | Exact Code / Data Target to Inspect | Expected Verification Outcome |
|---|---|---|---|
| **C1** | Doc 110's `+4.0%/+0.5%` BE & `90s/-3.0%` stall rules are NOT implemented in `c20_*`, `adv_expand`, or council execution; `t28_fill`/`t28_fwd` use `4.5%` on 30s SMA after `10%/7%` filler brackets. | `c20_8x.py:29`, `c20_9x.py:49,57`, `c20_9y_st15.py:19`, `adv_expand.py:36-37`, `config.py:399-426`, `paper.py:751-847, 1594-1605`, `engine_main.py:1779-1788` | **PASS** (rules absent in council; 30s SMA in `t28`) |
| **C2** | Doc 110 script `run_500_agents_loss_reduction_council.py` uses end-of-trade exit/MFE lookahead, fabricates `-3.0%` prices (`ent * 0.97`), skips chronological re-timing, and omits `ER60`/`vwap_z`; causal 1s replay kills `31` (`1s BE`) / `11` (`SMA30`) & `20` (`90s stall`) winners and turns `+₹8.11L` into `-₹18.8k` (`no_retime`) / `+₹41.9k` (`retime`). | `run_500_agents_loss_reduction_council.py:37-63`, `data/research/fastlab/*.npz`, `research/audits/doc111_results/forensic_summary.json` | **PASS** (118/118 ticks matched; exact collapse verified) |
| **C3** | Doc 109 script `simulate_adaptive_conductor_10_green.py` mixes `t28_fill` (13 expiry trades incl. Nov 9 mask) and `c20_9y` (11 normal trades) in violation of `conductor.py:777-822` & tests, ignores `pool.json` dates, and misstates `ER60` (`60s` vs `weather.py:449` `window=3600`). | `conductor.py:777-822`, `tests/test_normal_duo.py:65-92`, `simulate_adaptive_conductor_10_green.py:13-65`, `weather.py:196-210,449` | **PASS** (`24` illegal trades across regime boundary) |
| **C4** | Doc 108 (`+₹1.91L`, 60tr) and Doc 107 silently applied post-hoc `vwap_z < -2.0` filtering; raw live `conductor` was `74tr, +₹2,10,281.50` (`5G/5R`) and the filter hurt net P&L by `-₹19,327.75` (removing Nov 17 `+₹20,540` winner). | `build_conductor_definitive_report.py:57-73`, `accurate_current_system_audit.py`, `data/paper/2026-11-17.json` | **PASS** (`74 -> 60`, Nov 17 `+2.81L -> +2.24L`) |
| **C5** | Doc 106 #8 claim (`CHOP_VETO_T0=0, T1=0`) is FALSE: `10:10–10:55` normal-day blackout (`3300..6000`) is still active and enforced by `test_production_readiness.py`. | `adv_expand.py:29-30, 149-150`, `tests/test_production_readiness.py:104-112` | **PASS** (bug still present in live code) |
| **C6** | Open production bugs remain: `er60==0.0` bypass (`conductor.py:859-860`), Gate 6 `45m` outside `enforce_circuit_breakers` (`897-918`), `edge.py`'s `fut_ofi60` ignored by `trade_conviction.py:79-85`, wrong `holding_plan` (`-10%` vs `-15%`, `EXP`, `c20_9y`, `t28_fill`), tied `p_10/20/30=100.0`, `Voice._trigger` `W=1200/vmin=40` (`voice.py:143`), `app.js` intra-day `REGV` `last[id]` gap. | Exact line numbers listed above across `conductor.py`, `trade_conviction.py`, `edge.py`, `engine_main.py`, `voice.py`, `app.js` | **PASS** (all reproducible via unit probes) |
| **C7** | Genuine repairs remain verified: PE `flow_aligned` symmetry, `_safe_sigmoid`/delta clamp, `weather4.py:551` `vwap_z * d` sign, DD/peak/whipsaw breakers default-off, `app.js` day rollover `last[fid0]=null` fix (`doc105_ui_probe.cjs`), `voice.py` text-only. | `trade_conviction.py:22-84`, `weather4.py:551`, `conductor.py:800,870-895`, `app.js:145-161` | **PASS** (`29 passed` pytest + UI probe pass) |
| **C8** | True causal sensitivity across 24 active days shows tightening BE (`3–6%`) or `90s–300s` stall hurts baseline (`+₹5.32L -> +₹30.5k..+₹2.92L`), while only `BE=10% SMA30` marginally improves baseline (`+₹5,35,785.25` gross / `+₹4,32,781.03` net). | `research/audits/doc111_results/forensic_summary.json` (`sweep_grid`) | **PASS** (32/32 `prod_regime_24d` grid verified) |
| **C9** | Live `conductor` carries `R-032` (`register.json`) on Tier 1 while shadow `conductor_rg` has `guards=()`; across 26 days `R-032` trims `190 -> 183` trades and `+₹5,32,129.00 -> +₹4,98,904.25` (`-₹33,224.75`). | `conductor.py:1220`, `pool.json`, `register.json`, `account_sim.py:234` | **PASS** (`WITH_R032 = +₹4,98,904.25`) |

---

## 6. Exact Verification Commands for ChatGPT

Run these directly from `D:\ApexOptions` to verify everything independently without relying on any precomputed summary:

```powershell
# 1. Re-run the full 500-agent forensic & causal 1-second tick suite (~5-7 min):
& "C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe" d:\ApexOptions\research\audits\doc111_500_agents_verify.py

# 2. Run core regression tests (verified: 29 passed in 132.28s):
& "C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe" -m pytest tests/test_normal_duo.py tests/test_doc71_72_repairs.py tests/test_c20_9y.py tests/test_trade_conviction.py tests/test_production_readiness.py -q

# 3. Verify UI day-rollover tick-cache fix:
node d:\ApexOptions\research\audits\doc105_ui_probe.cjs

# 4. Verify live pool roster + R-032 + Docs 107/108 differences:
& "C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe" d:\ApexOptions\research\audits\accurate_current_system_audit.py
& "C:\Users\Ankit Madhogaria\AppData\Local\Programs\Python\Python313\python.exe" d:\ApexOptions\research\audits\build_doc112.py
```

### Open Decisions Requested from ChatGPT Review
1. Confirm whether `adv_expand.py` lines `29-30` (`CHOP_VETO_T0=3300, T1=6000`) should now be zeroed (updating `tests/test_production_readiness.py:104-112`) vs kept.
2. Confirm fix design for `conductor.py:859-860` (`er60 == 0.0` bypass), Gate 6 placement (`conductor.py:897-918`), `R-032` retention on live `conductor` (`+₹4.99L` vs `+₹5.32L`), and aligning `trade_conviction.py`/`voice.py`/`app.js`.

---

## 7. Complete Cryptographic Inventory (SHA-256 Checksums)

### 7.1 Production Code & Runtime Config (`apex/*`, `data/learning/state.json`)
| File | SHA-256 |
|---|---|
| `apex/config.py` | `d5dcb3e8f42d56d325a17fa84ea58d306d5512d077861c6eae950bff46709b2d` |
| `apex/engine_main.py` | `dac735dad358fa4510ad25a05456aa6df06a045d4a537756f5ac6b97cd74899d` |
| `apex/engine/conductor.py` | `c3ccdef97586a273b6aa0166c74e6393dd6b647be43d3f2eb21bb4bcc81d90ec` |
| `apex/conductor/account_sim.py` | `40e8400b66d7807e9482573e1f809be2295ee305cada76d929e67c1a598fe6da` |
| `apex/engine/paper.py` | `efa875eb64b37a7f28fe506b42a77e4d837d511c799cc8bfa824690c60257d9c` |
| `apex/engine/edge.py` | `49f8775b0b24266d2e6e899ada11085ed85d57f0f9423881f7e373a3cbf4b17b` |
| `apex/engine/trade_conviction.py` | `6d68d84ab2591c592eafa44159dfcad3126f3685287736da56cad99605eb094c` |
| `apex/engine/voice.py` | `95db324ebdce955e9c94ee2512bcc290107dcc28c13654a735c45b97b170aa24` |
| `apex/engine/weather.py` | `01d9e0c83f8037ec6a7d27b2d86a77777cbdb83d87b05dcb7a74f0c2d58006bb` |
| `apex/engine/weather4.py` | `627f31be596624f6d489f867e4314706377d8fb9ff528d68fd5773c0ce5c9d4f` |
| `apex/engine/council/__init__.py` | `9e6ea075b502b348df72b94e60070b1d3a4536ede640d6f7fb34c697e06eaa1f` |
| `apex/engine/council/adv_expand.py` | `82fc93627b6c78ecb487c46b3752edfc103e44517d4eb9622d45ce5e8ee9c488` |
| `apex/engine/council/c20_8x.py` | `ad188521c9fd6903404ccc7b1db5621f0cbff8dd0d2f1cec8dea0272de3f8ad9` |
| `apex/engine/council/c20_9x.py` | `1015711cbcccc7afb4874f09b0274d818c7f64a272286b8c4048a246459726bf` |
| `apex/engine/council/c20_9y.py` | `34141a970eae0985fe51ac7acffd46a5726af36c5b3d18a5981a7642697773b3` |
| `apex/engine/council/c20_9y_st15.py` | `71fa6f317ac3c5d5147403e59e2a9d7131b9da5605284352df07af784819f6b1` |
| `apex/static/app.js` | `8eb4091941e422007d10e7b32bc3521290de2a34b8b401b805d345369a7ab47f` |
| `apex/rules/pool.json` | `bda0b2f441f94e75801968d05c6688bf19be5399d76d58446cc4394aee85a740` |
| `apex/rules/register.json` | `f98af842cbcac2d51f67e15d6c12f8273bbde0e00d10cc74e9c0c5714e8be60f` |
| `data/learning/state.json` | `6b71f8c13dabe5c50bb21cf41820c80bc79916e884fe2ab46428ef5114ddf270` |

### 7.2 Audit, Replay & Verification Scripts (`research/audits/*`)
| File | SHA-256 |
|---|---|
| `research/audits/doc111_500_agents_verify.py` | `9b38e98a231f4c3febb248ffc0523a59ce49b598a05e56c65d0c5d0b66efb17b` |
| `research/audits/build_doc111.py` | `8d1adc50dcb7b9c43943da5ab2b892fdb9d8fc1e497ef3922fdc18a6545bfa4b` |
| `research/audits/doc111_results/forensic_summary.json` | `be10e07716fd2f3a44eec17c8e794c926aeb973f1be4d5eb6836fa066f6681f7` |
| `research/audits/doc111_results/500_agents_verdicts.json` | `d2eb5fa9dc400dfb70a3703d5da5dc8e94d30954791a6ac8e92c815f65625b53` |
| `research/audits/run_500_agents_loss_reduction_council.py` | `2844b48f160696054fe0c2480152b3d5fcc894670b03d0f991c20b01a99b5817` |
| `research/audits/build_doc110.py` | `62e09636b64b62cf1969341950bb7ad7f9c31477a30750fee0e40ce4ee916285` |
| `research/audits/simulate_adaptive_conductor_10_green.py` | `003d8f22d872a02bd8aaadec610fafb7bb649208ab18c2d12e41b8a56542edfc` |
| `research/audits/build_conductor_definitive_report.py` | `3b4e43d502f91369649a4db7e2088a0d847a8d58cda80b074a961bc727480e9e` |
| `research/audits/accurate_current_system_audit.py` | `d5cf6e2d974c3c7fdd934677dc6ff57e0b37d95ae7c34a6628fce7b30d3a1ef8` |
| `research/audits/simulate_single_live_system.py` | `e843b289358f648d5f955056c7537a14602cabe3b0730d2116c555c4c2d87c9c` |
| `research/audits/simulate_adv_expand_pillar1.py` | `3f135ac4bc7c0e15c9e7271573c952f12da89cc78e6f717120598bed730b0a8d` |
| `research/audits/verify_master_zero_loss.py` | `00a36b8523c4a4f5ec329e42ae9b4cd6169fca5dc34bc514752f77eda9e7d351` |
| `research/audits/run_loops_1_to_3.py` | `a3eebb7a82031adf326742103394380afcac26b69aeec324ebe2418eb4a93902` |
| `research/audits/run_500_agents_iterative_loops.py` | `db4513a4d1cbc8d6c31fc7c8327e449f839a152bd462c17de1b204de2fdc3b2a` |
| `research/audits/doc105_ui_probe.cjs` | `221221bbb73f27cdcc34f8889b64c7770c7327017153f5ef83348fb5229be304` |

### 7.3 Reports Under Review (`docs/105–111`)
| File | SHA-256 |
|---|---|
| `docs/105_INDEPENDENT_DOC99_104_AUDIT_AND_GEMINI_REPAIR_HANDOFF_24NOV.md` | `cb15b0541c12283eacf71cba054dcee254617834d2939475049846bfa56010ca` |
| `docs/106_FIVE_HUNDRED_AGENTS_HONEST_RECONCILIATION_AND_CAUSAL_SYSTEM_24NOV.md` | `488c2d9887eaf23482544d2600f9a14d2989f5346d67cc9c79f81accb71eadc6` |
| `docs/107_FIVE_HUNDRED_AGENTS_ACCURATE_REPORT_AND_MULTI_BOOK_AUDIT_24NOV.md` | `c148a63179811a9ac649a2cb5e3676729aed2a3cb487e38785851597d9456ad0` |
| `docs/107_FIVE_HUNDRED_AGENTS_ITERATIVE_LOOPS_AND_ALL_26_DAYS_DETAILED_REPORT.md` | `52b415a39f18e0a20c415a2570be51ecdfbb321477ae340482216e93e7a6de0b` |
| `docs/108_CONDUCTOR_EXHAUSTIVE_DAY_BY_DAY_AUDIT_24NOV.md` | `9504a500711f0b580eda1ce1862de76e34391cd517537bf76b7d1b3a24b50583` |
| `docs/109_TEN_OUT_OF_TEN_GREEN_DAYS_CAUSAL_ADAPTIVE_CONDUCTOR_24NOV.md` | `2774bd3737727cf158aa8c15aa65d440aaf24517b292c95ae038b9fb68e70b59` |
| `docs/110_FIVE_HUNDRED_AGENTS_INDIVIDUAL_IDEAS_COUNCIL_SYNTHESIS_AND_LOSS_ELIMINATION_24NOV.md` | `99a90b79d49ecfbce03a2649e50ff0dbe5ef0f281d5ef85a6b7ff8af606cbd54` |
| `docs/111_500_AGENT_FORENSIC_VERIFICATION_OF_DOC110_AND_CODEBASE_FOR_CHATGPT_25NOV.md` | `5fec24121216042dedb7fa1f67302516d28333ba341b3ddd7fb3132e38ce2f01` |
