"""
Deterministic builder for Document 112:
ChatGPT Handoff Package for Codebase, Claims & Audit Reports Verification (Docs 105-111).

Computes all live pool members, R-032 diffs, 50bp cost metrics, 26-session ledgers,
and file SHA-256 hashes directly from source files and verified audit JSONs.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from apex import config  # noqa: E402
from apex.conductor import account_sim as AS  # noqa: E402
from apex.engine import conductor as C  # noqa: E402


def sha256_file(rel: str) -> str:
    p = ROOT / rel
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "MISSING"


def fmt_rs(v: float) -> str:
    return f"₹{v:+,.2f}" if v != 0 else "₹0.00"


def main() -> None:
    s = json.loads((ROOT / "research/audits/doc111_results/forensic_summary.json").read_text(encoding="utf-8"))
    verdicts = json.loads((ROOT / "research/audits/doc111_results/500_agents_verdicts.json").read_text(encoding="utf-8"))
    pool = json.loads((ROOT / "apex/rules/pool.json").read_text(encoding="utf-8"))
    state = json.loads((ROOT / "data/learning/state.json").read_text(encoding="utf-8"))
    order = {e["book"]: i for i, e in enumerate(pool.get("entries", []))}

    paper_files = sorted((ROOT / "data/paper").glob("2026-*.json"))
    all_variants = list(config.VARIANTS.keys())

    # Active pool members for live conductor and shadow conductor_rg as of 2026-11-25
    c_live = C.Conductor("2026-11-25", all_variants)
    c_rg = C.AdaptiveConductor("2026-11-25", all_variants, "regime", "conductor_rg")
    guards_live = C.active_guards(pool, "2026-11-25")

    pr_50bp = {r["day"]: r for r in s["causal_benchmarks"]["prod_regime_24d_baseline"]["per_day"]}
    d1s_retime = {r["day"]: r for r in s["causal_benchmarks"]["doc109_pool_10d_causal_1s_retime"]["per_day"]}
    sess_by_day = {r["day"]: r for r in s["session_table"]}

    # Simulate WITH_R032 (live conductor config) across all 26 days, capturing 50bp cost & diff vs conductor_rg
    r032_by_day = {}
    r032_diffs = []
    tot_r032_pnl = 0.0
    tot_r032_cost = 0.0
    tot_r032_n = tot_r032_w = r032_g = r032_r = 0

    for pf in paper_files:
        day = pf.stem
        books = json.loads(pf.read_text(encoding="utf-8"))
        is_exp = any(t.get("expiry") == day for b in books.values() for t in (b.get("trades") or [])[:1])
        sess_lbl = "WKND" if day in ("2026-10-17", "2026-10-18") else ("0DTE" if is_exp else "NORM")
        if sess_lbl == "WKND":
            r032_by_day[day] = {"sess": sess_lbl, "n": 0, "w": 0, "pnl": 0.0, "cost_50bp": 0.0, "net50": 0.0, "raw_w": 0, "raw_srcs": {}, "rg_srcs": {}}
            continue

        r_lg = AS.simulate_day(
            day, books, c_rg.members, order, guards=guards_live,
            admit=lambda trig, m, t, taken, bks, d=day: C.regime_admit(d, m, t, closed=taken, now_s=float(trig)),
        )
        cost50 = sum(round(0.005 * float(t["lots"]) * 65.0 * float(t["entry"]), 2) for t in r_lg.get("trades", []))
        net50 = round(float(r_lg["pnl_rs"]) - cost50, 2)
        tot_r032_pnl += float(r_lg["pnl_rs"])
        tot_r032_cost += cost50
        tot_r032_n += int(r_lg["n"])
        tot_r032_w += int(r_lg["wins"])
        if r_lg["pnl_rs"] > 0:
            r032_g += 1
        elif r_lg["pnl_rs"] < 0:
            r032_r += 1

        raw_c = books.get("conductor", {}).get("trades", [])
        raw_w = sum(1 for t in raw_c if float(t["exit"]) > float(t["entry"]))
        raw_srcs = dict(sorted(Counter(t.get("src") for t in raw_c).items()))

        sr = sess_by_day[day]
        rg_trades = sr.get("prod_regime_trades", [])
        rg_srcs = dict(sorted(Counter(t.get("src") for t in rg_trades).items()))

        r032_by_day[day] = {
            "sess": sess_lbl,
            "n": r_lg["n"],
            "w": r_lg["wins"],
            "pnl": float(r_lg["pnl_rs"]),
            "cost_50bp": round(cost50, 2),
            "net50": net50,
            "raw_w": raw_w,
            "raw_srcs": raw_srcs,
            "rg_srcs": rg_srcs,
        }

        if abs(float(r_lg["pnl_rs"]) - float(sr["prod_regime_pnl"])) > 0.01 or r_lg["n"] != sr["prod_regime_n"]:
            r032_diffs.append({
                "day": day,
                "rg_n": sr["prod_regime_n"],
                "rg_w": sr["prod_regime_w"],
                "rg_pnl": sr["prod_regime_pnl"],
                "lg_n": r_lg["n"],
                "lg_w": r_lg["wins"],
                "lg_pnl": r_lg["pnl_rs"],
                "delta_rs": round(float(r_lg["pnl_rs"]) - float(sr["prod_regime_pnl"]), 2),
                "lg_blocked_notes": [entry for entry in r_lg.get("log", []) if "R-032" in str(entry)],
            })

    v_counts = Counter(a["verdict"] for a in verdicts)

    # Full file SHA-256 inventory
    prod_files = [
        "apex/config.py",
        "apex/engine_main.py",
        "apex/engine/conductor.py",
        "apex/conductor/account_sim.py",
        "apex/engine/paper.py",
        "apex/engine/edge.py",
        "apex/engine/trade_conviction.py",
        "apex/engine/voice.py",
        "apex/engine/weather.py",
        "apex/engine/weather4.py",
        "apex/engine/council/__init__.py",
        "apex/engine/council/adv_expand.py",
        "apex/engine/council/c20_8x.py",
        "apex/engine/council/c20_9x.py",
        "apex/engine/council/c20_9y.py",
        "apex/engine/council/c20_9y_st15.py",
        "apex/static/app.js",
        "apex/rules/pool.json",
        "apex/rules/register.json",
        "data/learning/state.json",
    ]
    audit_files = [
        "research/audits/doc111_500_agents_verify.py",
        "research/audits/build_doc111.py",
        "research/audits/doc111_results/forensic_summary.json",
        "research/audits/doc111_results/500_agents_verdicts.json",
        "research/audits/run_500_agents_loss_reduction_council.py",
        "research/audits/build_doc110.py",
        "research/audits/simulate_adaptive_conductor_10_green.py",
        "research/audits/build_conductor_definitive_report.py",
        "research/audits/accurate_current_system_audit.py",
        "research/audits/simulate_single_live_system.py",
        "research/audits/simulate_adv_expand_pillar1.py",
        "research/audits/verify_master_zero_loss.py",
        "research/audits/run_loops_1_to_3.py",
        "research/audits/run_500_agents_iterative_loops.py",
        "research/audits/doc105_ui_probe.cjs",
    ]
    doc_files = [
        "docs/105_INDEPENDENT_DOC99_104_AUDIT_AND_GEMINI_REPAIR_HANDOFF_24NOV.md",
        "docs/106_FIVE_HUNDRED_AGENTS_HONEST_RECONCILIATION_AND_CAUSAL_SYSTEM_24NOV.md",
        "docs/107_FIVE_HUNDRED_AGENTS_ACCURATE_REPORT_AND_MULTI_BOOK_AUDIT_24NOV.md",
        "docs/107_FIVE_HUNDRED_AGENTS_ITERATIVE_LOOPS_AND_ALL_26_DAYS_DETAILED_REPORT.md",
        "docs/108_CONDUCTOR_EXHAUSTIVE_DAY_BY_DAY_AUDIT_24NOV.md",
        "docs/109_TEN_OUT_OF_TEN_GREEN_DAYS_CAUSAL_ADAPTIVE_CONDUCTOR_24NOV.md",
        "docs/110_FIVE_HUNDRED_AGENTS_INDIVIDUAL_IDEAS_COUNCIL_SYNTHESIS_AND_LOSS_ELIMINATION_24NOV.md",
        "docs/111_500_AGENT_FORENSIC_VERIFICATION_OF_DOC110_AND_CODEBASE_FOR_CHATGPT_25NOV.md",
    ]

    lines: list[str] = []
    add = lines.append

    add("# Document 112: ChatGPT Independent Verification & Investigation Handoff Pack")
    add("")
    add("> **Date:** 2026-11-25 IST  ")
    add("> **Purpose:** Self-contained technical handoff enabling ChatGPT to inspect the ApexOptions codebase, audit reports (`Docs 105–111`), live runtime configuration, and every Gemini claim against raw data (`data/paper/2026-*.json`, `data/research/fastlab/*.npz`).  ")
    add("> **Production Modifications Made During Audit (`Docs 111–112`):** **NONE** (read-only audit + research verification scripts/docs only).  ")
    add("> **Mandatory Trading & Evaluation Invariants:** Single open position at a time, fresh `₹1,00,000` daily capital reset, strict all-in whole lots `int(capital // (entry * 65)) * 65` (`LOT_SIZE = 65`), no daily drawdown circuit breakers, no loss pauses, no position-size reductions, no time-of-day bans, and zero lookahead.")
    add("")
    add("---")
    add("")
    add("## 1. How to Use This Handoff (Scope & Immediate Verdict Summary)")
    add("")
    add("If you (ChatGPT) are verifying this repository cold:")
    add("1. Start with the **truthful production baseline** in Section 2 (what the repo actually runs today when launched).")
    add("2. Verify our **500-agent forensic audit of Docs 106–110** (`Agent 001`–`Agent 500` in `research/audits/doc111_500_agents_verify.py` + `docs/111_...md`), where **Document 110's headline claims (`\"Code-Implemented\"`, `+₹8,11,692.57`, `76.3% WR`, `90W/28L`, `10G/0R`, zero winners compromised) were REFUTED** and collapsed on causal 1-second ticks.")
    add("3. Use the **Master 26-Day Ledger** (Section 4), the **Claim-by-Claim Checklist `C1`–`C9`** (Section 5), and the **Reproducible Command Pack** (Section 6) to confirm every number, bug, and SHA-256 checksum independently.")
    add("")
    add(f"**Document 111 Audit Verdict Distribution (500 programmatic checks):** `VERIFIED: {v_counts['VERIFIED']}`, `REFUTED: {v_counts['REFUTED']}`, `DISCREPANCY: {v_counts['DISCREPANCY']}`, `PARTIAL: {v_counts['PARTIAL']}`, `OBSERVED: {v_counts['OBSERVED']}`.")
    add("")
    add("---")
    add("")
    add("## 2. What Is Actually Live / Configured in Production Code Right Now")
    add("")
    add("1. **Host Process State:** No engine process is running right now (`2026-11-25 02:35 IST`); the latest taped run is `data/paper/2026-11-23.json`.")
    add(f"2. **Configured Champion System:** **`{state['champion']}`** (`champion_since = {state['champion_since']}`, persisted in `data/learning/state.json:3-4`; anchored by `CHAMPION_OWNER = {config.CHAMPION_OWNER}` in `apex/config.py:590`; `LEARN_DECIDE = {config.LEARN_DECIDE}` in `apex/config.py:660` prevents automatic champion swaps).")
    add("3. **Active Tier-1 Pool Roster (`Conductor('2026-11-25', VARIANTS)` from `apex/rules/pool.json`):**")
    for idx_m, m in enumerate(c_live.members, 1):
        add(f"   - {idx_m}. **`{m['book']}`** (`standing={m.get('standing')}`, `tier={m.get('tier')}`, `ret_per_trade={m.get('ret_per_trade')}`, `from={m.get('from')}`)")
    add(f"4. **Active Live Pool Guard (`c_live.describe()`):** `live guards: R-032 on tier 1` (`apex/rules/register.json`: on normal days, vetoes entries when `breadth_dir < 0.35` and `fmv300 < -15.0`). Shadow twin `conductor_rg` (`policy=\"regime\"`) runs the identical 4 books **without** `R-032` (`guards=()`).")
    add("5. **Live Session Routing (`apex/engine/conductor.py:639-643, 777-918`):** Since `self.day >= \"2026-11-21\"`, `Conductor.admit` invokes `regime_admit(day, m, pe, closed=closed, now_s=now_s)` (`enforce_circuit_breakers=False` by default):")
    add("   - **Normal Sessions (`DTE >= 1`):** Allows `REGIME_NORMAL_BOOKS = (\"t28_fwd\", \"t28_fill\", \"adv_expand\")` -> priority order `adv_expand` -> `t28_fill` -> `t28_fwd` (`c20_9y` is **blocked**).")
    add("   - **Expiry Sessions (`0-DTE`):** Allows `REGIME_EXPIRY_BOOKS = (\"c20_9y\", \"c20_9s\", \"c20_9v\", \"c20_9x\", \"c20_9t\", \"c20_8x\", \"adv_expand\")` -> between active pool members, `c20_9y` -> `adv_expand` (`t28_fill` & `t28_fwd` are **blocked**).")
    add("   - **Active Quant Gates in `regime_admit` (`enforce_circuit_breakers=False`):** `vwap_z < -2.0` adverse dispersion veto (`conductor.py:844-852`), `ER60 < 0.08` (`c20_*`/`adv_expand`) or `ER60 > 0.20` (`t28_fill`) (`conductor.py:857-866` — note open `er60 == 0.0` bypass bug!), and **Gate 6** (`+/- 5.0` pts same-side rejection for `45 min` after a losing trade, sitting *outside* `enforce_circuit_breakers` at `conductor.py:897-918`).")
    add("6. **Actual Exit Architecture (Unchanged from Before Doc 110):**")
    add("   - `t28_fill` / `t28_fwd`: `paper.check_exit` -> for `SPOT-RETEST-FILL` entries (`pos['fill'] == True`), runs `fill_tgt=10.0% / fill_stop=-7.0%` raw first (`paper.py:1596-1601`), then `_hard_stop_gain_trail` (`prem_hard_stop=-10.0%`, `be_early_arm_pct=4.5% -> +0.5%` on **30-second SMA**, `be_arm_pct=8.0% -> +2.0%`, `stall_time_s=120s`, `gt_arm_pct=20%`). `SPOT-PULLBACK` entries skip `fill_tgt`/`fill_stop` (`paper.py:1611-1633`).")
    add("   - `c20_9y` & `adv_expand`: Run `council.Adapter.step` and hit `continue` at `engine_main.py:1788`, **never** calling `paper._hard_stop_gain_trail`. `c20_9y` uses `c20_9x` exits (`sl=-15%`; normal `R_ARM=8% -> +2%` BE & `STALL_TIME=120s`; expiry `BE_ARM=15%`, `GB_ARM=60%`, `ptre +70%`); `adv_expand` uses `NORM` (`sl=-15%`, `be=+9% -> +2%`, `gb=+20%/55%`, `trail=35pt`, `hold=5400s`, **plus active 10:10–10:55 blackout**) or `EXP` (`sl=-15%`, `be=+15% -> +2%`, `gb=+25%/50%`, `trail=25pt`, `hold=1200s`).")
    add("")
    add("---")
    add("")
    add("## 3. Inventory of Reports & Scripts Under Investigation (`Docs 105–111`)")
    add("")
    add("| Document | Claimed Headline | Backing Script(s) | Audit Status | Primary Defect / Finding |")
    add("|---|---|---|---|---|")
    add("| **Doc 105** | Independent ChatGPT audit of Docs 99–104 + 13 repairs | `verify_master_zero_loss.py`, `doc105_verify.py`, `doc105_ui_probe.cjs` | **Reference Benchmark** | Exposed ₹22.43L oracle hindsight, broken PE VWAP interpretation, Doc 99–104 script mismatches |")
    add("| **Doc 106** | Honest reconciliation & 10/10 Doc 105 items fulfilled | `run_loops_1_to_3.py`, `simulate_adv_expand_pillar1.py` | **PARTIAL / FALSE #8** | **Falsely claimed** `CHOP_VETO_T0=0, T1=0` in `adv_expand.py:29-30` (still `3300..6000`); cited stale `conductor.py` hash; `simulate_adv_expand_pillar1.py` omitted `AEI>=70` check (kept 9 `AEI 67-68` trades) |")
    add("| **Doc 107 (Multi-Book & Loops)** | Multi-book & iterative loop reports across 26 days | `accurate_current_system_audit.py`, `run_500_agents_iterative_loops.py` | **DISCREPANCY** | Silently applied post-hoc `vwap_z < -2.0` filter to individual books without reporting raw ledgers (`c20_9y +3.34L -> +2.87L`, `adv_expand -57.4k -> +35.4k`) |")
    add("| **Doc 108** | Exhaustive Conductor day-by-day report (`+₹1,90,953.75`) | `build_conductor_definitive_report.py` | **DISCREPANCY** | Presented 60-trade post-hoc `vwap_z < -2.0` subset as live Conductor without disclosure; raw live was `74tr +₹2,10,281.50` (`-₹19,327.75` hurt by filter, dropping Nov 17 `+₹20.5k` winner) |")
    add("| **Doc 109** | `10G / 0R` causal Adaptive Conductor (`+₹3,25,399.75`, 118tr) | `simulate_adaptive_conductor_10_green.py` | **REFUTED** | Violated `conductor.py:777-822` regime separation (`13` forbidden expiry `t28_fill`, `11` forbidden normal `c20_9y`), dropped `t28_fwd`, ignored `pool.json` dates, misstated `ER60` formula (`60s` vs `3,600s`) |")
    add("| **Doc 110** | 500-agent council: `90W/28L (76.3%)`, `+₹8,11,692.57`, `10G/0R` | `run_500_agents_loss_reduction_council.py`, `build_doc110.py` | **REFUTED / INVALID** | Rules not in prod code (`c20_9y`/`adv_expand`), end-of-trade MFE & `ex < floor_px` lookahead, fabricated `-3.0%` prices, causal 1s replay collapses to `-₹18.8k` / `+₹41.9k` and kills 31 (`1s BE`) / 20 (`90s Stall`) winners |")
    add("| **Doc 111** | 500-agent adversarial audit package | `doc111_500_agents_verify.py`, `build_doc111.py` | **Primary Audit Evidence** | Verified parity (`prod_regime_24d` = `+₹5,32,129.00` to `₹0.00`), 500 atomic JSON verdicts + 10 parallel LLM audit tracks |")
    add("")
    add("---")
    add("")
    add("## 4. Complete 26-Taped-Day Conductor Comparison Ledger (`2026-10-17` to `2026-11-23`)")
    add("")
    add("### 4.1 Daily Ledger Across All Six Models (`₹1,00,000` daily reset, whole lots `int(cap // (entry * 65)) * 65`)")
    add("")
    add("| Date | Sess | Recorded Live `conductor` (`W/L`) | Today Live `conductor` (`+R-032`, Gross / 50bp Net) | Frozen `conductor_rg` (`regime`, Gross / 50bp Net) | Doc 108 Post-Hoc (`vwap_z`) | Doc 109 (Unlawful Mix) | Doc 110 (Non-Causal) | Causal 1s Replay (`Doc109` Retime) |")
    add("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for pf in paper_files:
        day = pf.stem
        sr = sess_by_day[day]
        r32 = r032_by_day[day]
        sess_lbl = r32["sess"]
        raw_str = f"{sr['raw_cond_n']} ({r32['raw_w']}W) / {fmt_rs(sr['raw_cond_pnl'])}" if sr["raw_cond_n"] else "0 / ₹0.00"
        lg_str = f"{r32['n']} ({r32['w']}W) / {fmt_rs(r32['pnl'])} ({fmt_rs(r32['net50'])})" if r32["n"] else "0 / ₹0.00"
        pr_pd = pr_50bp.get(day, {"cost_50bp": 0.0})
        pr_net = sr["prod_regime_pnl"] - float(pr_pd.get("cost_50bp", 0.0))
        rg_str = f"{sr['prod_regime_n']} ({sr['prod_regime_w']}W) / {fmt_rs(sr['prod_regime_pnl'])} ({fmt_rs(pr_net)})" if sr["prod_regime_n"] else "0 / ₹0.00"
        d108_str = f"{sr['doc108_n']} / {fmt_rs(sr['doc108_pnl'])}" if sr["doc108_n"] else "0 / ₹0.00"
        d109_str = f"{sr['doc109_n']} / {fmt_rs(sr['doc109_pnl'])}" if sr["doc109_n"] else "0 / ₹0.00"
        d110_str = f"{sr['doc110_n']} / {fmt_rs(sr['doc110_pnl'])}" if sr["doc110_n"] else "0 / ₹0.00"
        d1s = d1s_retime.get(day)
        d1s_str = f"{d1s['trades']} / {fmt_rs(d1s['pnl'])}" if d1s else "—"
        add(f"| {day} | `{sess_lbl}` | {raw_str} | {lg_str} | {rg_str} | {d108_str} | {d109_str} | {d110_str} | {d1s_str} |")

    tot_raw_n = sum(r["raw_cond_n"] for r in s["session_table"])
    tot_raw_w = sum(r032_by_day[r["day"]]["raw_w"] for r in s["session_table"])
    tot_raw_pnl = sum(r["raw_cond_pnl"] for r in s["session_table"])
    tot_d108_n = sum(r["doc108_n"] for r in s["session_table"])
    tot_d108_pnl = sum(r["doc108_pnl"] for r in s["session_table"])
    pr_b = s["causal_benchmarks"]["prod_regime_24d_baseline"]
    d109_1s_b = s["causal_benchmarks"]["doc109_pool_10d_causal_1s_retime"]
    add(
        f"| **TOTAL** | **16 act / 10 flat** | **5G/5R, {tot_raw_n}tr ({tot_raw_w}W), {fmt_rs(tot_raw_pnl)}** | "
        f"**{r032_g}G/{r032_r}R, {tot_r032_n}tr ({tot_r032_w}W), {fmt_rs(tot_r032_pnl)} ({fmt_rs(tot_r032_pnl - tot_r032_cost)})** | "
        f"**{pr_b['green']}G/{pr_b['red']}R, {pr_b['trades']}tr ({pr_b['wins']}W), {fmt_rs(pr_b['pnl'])} ({fmt_rs(pr_b['net_after_50bp'])})** | "
        f"**5G/5R, {tot_d108_n}tr, {fmt_rs(tot_d108_pnl)}** | **10G/0R, 118tr, ₹+325,399.75** | **10G/0R, 118tr, ₹+811,692.57** | "
        f"**4G/6R, {d109_1s_b['trades']}tr ({d109_1s_b['wins']}W), {fmt_rs(d109_1s_b['pnl'])}** |"
    )
    add("")
    add("### 4.2 Exact Day-by-Day Diff Between Live `conductor` (`+ R-032`) vs Shadow `conductor_rg` (`policy=\"regime\"`)")
    add("")
    add(f"Live `R-032` modifies execution on **{len(r032_diffs)} normal sessions** (`{pr_b['trades']} -> {tot_r032_n}` trades, `{fmt_rs(pr_b['pnl'])} -> {fmt_rs(tot_r032_pnl)}`, net effect `{fmt_rs(tot_r032_pnl - pr_b['pnl'])}`, 50bp cost `₹{tot_r032_cost:,.2f}` vs `₹{pr_b['cost_50bp']:,.2f}`):")
    add("")
    add("| Date | `conductor_rg` (`no R-032`) | Live `conductor` (`+ R-032`) | Net Diff (`R-032` minus `rg`) | Guard Log Note |")
    add("|---|---:|---:|---:|---|")
    for df in r032_diffs:
        notes = "; ".join(
            f"{e.get('book')} [{e.get('key')}]: {e.get('why')}" if isinstance(e, dict) else str(e)
            for e in df["lg_blocked_notes"]
        ) if df["lg_blocked_notes"] else "re-timed sequence shift"
        add(
            f"| {df['day']} | {df['rg_n']}tr ({df['rg_w']}W) / {fmt_rs(df['rg_pnl'])} | "
            f"{df['lg_n']}tr ({df['lg_w']}W) / {fmt_rs(df['lg_pnl'])} | **{fmt_rs(df['delta_rs'])}** | `{notes}` |"
        )
    add("")
    add("---")
    add("")
    add("## 5. Explicit Gemini Claims Ledger (`C1`–`C9`) for ChatGPT to Verify or Falsify")
    add("")
    add("| ID | Claim Being Made Now | Exact Code / Data Target to Inspect | Expected Verification Outcome |")
    add("|---|---|---|---|")
    add("| **C1** | Doc 110's `+4.0%/+0.5%` BE & `90s/-3.0%` stall rules are NOT implemented in `c20_*`, `adv_expand`, or council execution; `t28_fill`/`t28_fwd` use `4.5%` on 30s SMA after `10%/7%` filler brackets. | `c20_8x.py:29`, `c20_9x.py:49,57`, `c20_9y_st15.py:19`, `adv_expand.py:36-37`, `config.py:399-426`, `paper.py:751-847, 1594-1605`, `engine_main.py:1779-1788` | **PASS** (rules absent in council; 30s SMA in `t28`) |")
    add("| **C2** | Doc 110 script `run_500_agents_loss_reduction_council.py` uses end-of-trade exit/MFE lookahead, fabricates `-3.0%` prices (`ent * 0.97`), skips chronological re-timing, and omits `ER60`/`vwap_z`; causal 1s replay kills `31` (`1s BE`) / `11` (`SMA30`) & `20` (`90s stall`) winners and turns `+₹8.11L` into `-₹18.8k` (`no_retime`) / `+₹41.9k` (`retime`). | `run_500_agents_loss_reduction_council.py:37-63`, `data/research/fastlab/*.npz`, `research/audits/doc111_results/forensic_summary.json` | **PASS** (118/118 ticks matched; exact collapse verified) |")
    add("| **C3** | Doc 109 script `simulate_adaptive_conductor_10_green.py` mixes `t28_fill` (13 expiry trades incl. Nov 9 mask) and `c20_9y` (11 normal trades) in violation of `conductor.py:777-822` & tests, ignores `pool.json` dates, and misstates `ER60` (`60s` vs `weather.py:449` `window=3600`). | `conductor.py:777-822`, `tests/test_normal_duo.py:65-92`, `simulate_adaptive_conductor_10_green.py:13-65`, `weather.py:196-210,449` | **PASS** (`24` illegal trades across regime boundary) |")
    add("| **C4** | Doc 108 (`+₹1.91L`, 60tr) and Doc 107 silently applied post-hoc `vwap_z < -2.0` filtering; raw live `conductor` was `74tr, +₹2,10,281.50` (`5G/5R`) and the filter hurt net P&L by `-₹19,327.75` (removing Nov 17 `+₹20,540` winner). | `build_conductor_definitive_report.py:57-73`, `accurate_current_system_audit.py`, `data/paper/2026-11-17.json` | **PASS** (`74 -> 60`, Nov 17 `+2.81L -> +2.24L`) |")
    add("| **C5** | Doc 106 #8 claim (`CHOP_VETO_T0=0, T1=0`) is FALSE: `10:10–10:55` normal-day blackout (`3300..6000`) is still active and enforced by `test_production_readiness.py`. | `adv_expand.py:29-30, 149-150`, `tests/test_production_readiness.py:104-112` | **PASS** (bug still present in live code) |")
    add("| **C6** | Open production bugs remain: `er60==0.0` bypass (`conductor.py:859-860`), Gate 6 `45m` outside `enforce_circuit_breakers` (`897-918`), `edge.py`'s `fut_ofi60` ignored by `trade_conviction.py:79-85`, wrong `holding_plan` (`-10%` vs `-15%`, `EXP`, `c20_9y`, `t28_fill`), tied `p_10/20/30=100.0`, `Voice._trigger` `W=1200/vmin=40` (`voice.py:143`), `app.js` intra-day `REGV` `last[id]` gap. | Exact line numbers listed above across `conductor.py`, `trade_conviction.py`, `edge.py`, `engine_main.py`, `voice.py`, `app.js` | **PASS** (all reproducible via unit probes) |")
    add("| **C7** | Genuine repairs remain verified: PE `flow_aligned` symmetry, `_safe_sigmoid`/delta clamp, `weather4.py:551` `vwap_z * d` sign, DD/peak/whipsaw breakers default-off, `app.js` day rollover `last[fid0]=null` fix (`doc105_ui_probe.cjs`), `voice.py` text-only. | `trade_conviction.py:22-84`, `weather4.py:551`, `conductor.py:800,870-895`, `app.js:145-161` | **PASS** (`29 passed` pytest + UI probe pass) |")
    add("| **C8** | True causal sensitivity across 24 active days shows tightening BE (`3–6%`) or `90s–300s` stall hurts baseline (`+₹5.32L -> +₹30.5k..+₹2.92L`), while only `BE=10% SMA30` marginally improves baseline (`+₹5,35,785.25` gross / `+₹4,32,781.03` net). | `research/audits/doc111_results/forensic_summary.json` (`sweep_grid`) | **PASS** (32/32 `prod_regime_24d` grid verified) |")
    add("| **C9** | Live `" + 'conductor' + "` carries `R-032` (`register.json`) on Tier 1 while shadow `conductor_rg` has `guards=()`; across 26 days `R-032` trims `190 -> 183` trades and `+₹5,32,129.00 -> +₹4,98,904.25` (`-₹33,224.75`). | `conductor.py:1220`, `pool.json`, `register.json`, `account_sim.py:234` | **PASS** (`WITH_R032 = +₹4,98,904.25`) |")
    add("")
    add("---")
    add("")
    add("## 6. Exact Verification Commands for ChatGPT")
    add("")
    add("Run these directly from `D:\\ApexOptions` to verify everything independently without relying on any precomputed summary:")
    add("")
    add("```powershell")
    add("# 1. Re-run the full 500-agent forensic & causal 1-second tick suite (~5-7 min):")
    add('& "C:\\Users\\Ankit Madhogaria\\AppData\\Local\\Programs\\Python\\Python313\\python.exe" d:\\ApexOptions\\research\\audits\\doc111_500_agents_verify.py')
    add("")
    add("# 2. Run core regression tests (verified: 29 passed in 132.28s):")
    add('& "C:\\Users\\Ankit Madhogaria\\AppData\\Local\\Programs\\Python\\Python313\\python.exe" -m pytest tests/test_normal_duo.py tests/test_doc71_72_repairs.py tests/test_c20_9y.py tests/test_trade_conviction.py tests/test_production_readiness.py -q')
    add("")
    add("# 3. Verify UI day-rollover tick-cache fix:")
    add("node d:\\ApexOptions\\research\\audits\\doc105_ui_probe.cjs")
    add("")
    add("# 4. Verify live pool roster + R-032 + Docs 107/108 differences:")
    add('& "C:\\Users\\Ankit Madhogaria\\AppData\\Local\\Programs\\Python\\Python313\\python.exe" d:\\ApexOptions\\research\\audits\\accurate_current_system_audit.py')
    add('& "C:\\Users\\Ankit Madhogaria\\AppData\\Local\\Programs\\Python\\Python313\\python.exe" d:\\ApexOptions\\research\\audits\\build_doc112.py')
    add("```")
    add("")
    add("### Open Decisions Requested from ChatGPT Review")
    add("1. Confirm whether `adv_expand.py` lines `29-30` (`CHOP_VETO_T0=3300, T1=6000`) should now be zeroed (updating `tests/test_production_readiness.py:104-112`) vs kept.")
    add("2. Confirm fix design for `conductor.py:859-860` (`er60 == 0.0` bypass), Gate 6 placement (`conductor.py:897-918`), `R-032` retention on live `conductor` (`+₹4.99L` vs `+₹5.32L`), and aligning `trade_conviction.py`/`voice.py`/`app.js`.")
    add("")
    add("---")
    add("")
    add("## 7. Complete Cryptographic Inventory (SHA-256 Checksums)")
    add("")
    add("### 7.1 Production Code & Runtime Config (`apex/*`, `data/learning/state.json`)")
    add("| File | SHA-256 |")
    add("|---|---|")
    for fp in prod_files:
        add(f"| `{fp}` | `{sha256_file(fp)}` |")
    add("")
    add("### 7.2 Audit, Replay & Verification Scripts (`research/audits/*`)")
    add("| File | SHA-256 |")
    add("|---|---|")
    for fp in audit_files:
        add(f"| `{fp}` | `{sha256_file(fp)}` |")
    add("")
    add("### 7.3 Reports Under Review (`docs/105–111`)")
    add("| File | SHA-256 |")
    add("|---|---|")
    for fp in doc_files:
        add(f"| `{fp}` | `{sha256_file(fp)}` |")

    out_path = ROOT / "docs/112_CHATGPT_HANDOFF_CODE_AND_REPORTS_VERIFICATION_25NOV.md"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    doc_sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
    self_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes, {len(lines)} lines)")
    print(f"Doc 112 SHA-256: {doc_sha}")
    print(f"build_doc112.py SHA-256: {self_sha}")
    print(f"WITH_R032 Total: {r032_g}G/{r032_r}R, {tot_r032_n}tr ({tot_r032_w}W), Gross=Rs {tot_r032_pnl:+,.2f}, 50bpCost=Rs {tot_r032_cost:,.2f}, Net50bp=Rs {tot_r032_pnl - tot_r032_cost:+,.2f}")


if __name__ == "__main__":
    main()
